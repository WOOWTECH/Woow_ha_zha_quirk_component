"""Home Assistant's start phase must not wait on any woow startup hook.

HA waits up to 15 s for the tasks scheduled while it starts, then logs "Something is
blocking Home Assistant from wrapping up the start up phase" and carries on. 1.4.2 did
exactly that on every boot: quirk_heal's bounded gateway wait (6 x 10 s) ran as a
foreground task, so a box without a ready ZHA gateway -- or without ZHA at all -- spent
15 s blocked and logged the WARNING. The hooks are best-effort and run for minutes;
none of them is something startup should wait for.
"""

from __future__ import annotations

import asyncio
from unittest.mock import MagicMock, patch

import pytest
from homeassistant.config_entries import ConfigEntryState, ConfigFlow
from homeassistant.core import CoreState, HomeAssistant
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    MockModule,
    mock_config_flow,
    mock_integration,
    mock_platform,
)

from custom_components.woow_zha_quirks.const import DOMAIN
# Bound at collection time, before the autouse `no_quirk_heal` stub replaces it.
from custom_components.woow_zha_quirks.quirk_heal import _async_heal as REAL_HEAL

BLOCKING = "Something is blocking Home Assistant from wrapping up the start up phase"


@pytest.mark.real_quirk_heal
async def test_start_phase_does_not_wait_for_the_startup_hooks(
    hass: HomeAssistant, caplog: pytest.LogCaptureFixture
) -> None:
    """Set the entry up before HA starts (as a real boot does), then start HA.

    No ZHA is configured, so quirk_heal waits the full bounded minute for a gateway.
    HA's 15 s wait is shortened to 1 s to keep the test fast; the verdict is the same.
    """
    hass.set_state(CoreState.not_running)
    entry = MockConfigEntry(domain=DOMAIN, title="WOOW ZHA Quirks")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)

    with patch("homeassistant.core.TIMEOUT_EVENT_START", 1):
        await hass.async_start()

    assert hass.state is CoreState.running
    assert BLOCKING not in caplog.text
    # The heal is still scheduled -- in the background, where it belongs.
    assert any(
        t.get_name() == "woow_zha_quirks quirk_heal" for t in hass._background_tasks
    )


@pytest.mark.real_quirk_heal
async def test_block_till_done_does_not_wait_for_quirk_heal(hass: HomeAssistant) -> None:
    """The same property as seen from tests: block-till-done returns promptly."""
    entry = MockConfigEntry(domain=DOMAIN, title="WOOW ZHA Quirks")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)

    await asyncio.wait_for(hass.async_block_till_done(), timeout=5)


HEAL_TASK = "woow_zha_quirks quirk_heal"


def _live_heal_tasks(hass: HomeAssistant) -> list[asyncio.Task]:
    return [
        t for t in hass._background_tasks if t.get_name() == HEAL_TASK and not t.done()
    ]


@pytest.mark.real_quirk_heal
async def test_reload_during_the_heal_wait_leaves_one_heal(hass: HomeAssistant) -> None:
    """A reload inside the heal's minute-long gateway wait must not leave two heals.

    The heal is tied to the config entry, so unloading cancels it; the setup that
    follows starts the one that remains. Two live heals could each reload ZHA.
    """
    entry = MockConfigEntry(domain=DOMAIN, title="WOOW ZHA Quirks")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    [first] = _live_heal_tasks(hass)

    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()

    assert first.cancelled()
    assert len(_live_heal_tasks(hass)) == 1

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert _live_heal_tasks(hass) == []


async def test_heal_stops_if_another_heal_finished_while_it_waited(
    hass: HomeAssistant,
) -> None:
    """The one-shot guard is re-read after the gateway wait, not only before it."""
    from custom_components.woow_zha_quirks import quirk_heal

    async def _gateway_after_the_other_heal_ran(_hass):
        _hass.data[quirk_heal.DATA_HEAL_DONE] = True
        return MagicMock()

    with (
        patch.object(quirk_heal, "_get_gateway", _gateway_after_the_other_heal_ran),
        patch.object(quirk_heal, "_find_unquirked") as find_unquirked,
    ):
        await REAL_HEAL(hass)

    find_unquirked.assert_not_called()


@pytest.mark.real_quirk_heal
@pytest.mark.parametrize("reload_woow_during", ["unload", "setup"])
async def test_reloading_woow_does_not_abort_the_heals_zha_reload(
    hass: HomeAssistant, reload_woow_during: str
) -> None:
    """Reloading woow while the heal is reloading ZHA must still leave ZHA loaded.

    Only the heal itself belongs to the woow entry. A ZHA reload cut off halfway
    leaves ZHA down, and the one-shot guard means no later heal would bring it back.
    """
    from custom_components.woow_zha_quirks import quirk_heal

    reached = asyncio.Event()
    release = asyncio.Event()
    healing = False

    async def _pause(phase: str) -> bool:
        if healing and phase == reload_woow_during:
            reached.set()
            await release.wait()
        return True

    async def _setup_zha(_hass, _entry) -> bool:
        return await _pause("setup")

    async def _unload_zha(_hass, _entry) -> bool:
        return await _pause("unload")

    mock_integration(
        hass,
        MockModule("zha", async_setup_entry=_setup_zha, async_unload_entry=_unload_zha),
    )
    mock_platform(hass, "zha.config_flow")
    zha = MockConfigEntry(domain="zha")
    zha.add_to_hass(hass)
    with mock_config_flow("zha", ConfigFlow):
        assert await hass.config_entries.async_setup(zha.entry_id)
    healing = True

    woow = MockConfigEntry(domain=DOMAIN, title="WOOW ZHA Quirks")
    woow.add_to_hass(hass)
    with (
        mock_config_flow("zha", ConfigFlow),
        patch.object(quirk_heal, "_get_gateway", return_value=MagicMock()),
        patch.object(quirk_heal, "_find_unquirked", return_value=["00:11"]),
        patch.object(quirk_heal, "_zha_healthy", return_value=True),
    ):
        assert await hass.config_entries.async_setup(woow.entry_id)
        await asyncio.wait_for(reached.wait(), timeout=5)

        assert await hass.config_entries.async_reload(woow.entry_id)
        release.set()
        # ZHA's setup lock is held until its reload is over, however that ended.
        async with asyncio.timeout(5), zha.setup_lock:
            pass

    assert zha.state is ConfigEntryState.LOADED
