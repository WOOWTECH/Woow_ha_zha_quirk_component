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
from unittest.mock import patch

import pytest
from homeassistant.core import CoreState, HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.woow_zha_quirks.const import DOMAIN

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
