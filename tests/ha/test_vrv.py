"""VRV Indoor Units: from radio frames to climate entities and back.

The frames are the ones a Tuya gateway and the controller exchanged on 2026-12-30. Only the radio
is replaced: a real zigpy device carries the real quirk, and `endpoint.request` records what
would go on the air.
"""

from __future__ import annotations

import asyncio
import time
from contextlib import asynccontextmanager
from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import zigpy.types as t
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import area_registry as ar
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)
from zha.quirks import DEVICE_REGISTRY
from zigpy.device import Device

import custom_components.woow_zha_quirks  # noqa: F401 - registers the quirks
from custom_components.woow_zha_quirks import vrv
from custom_components.woow_zha_quirks.const import DOMAIN

IEEE = "00:11:22:33:44:55:66:77"

ANNOUNCE_1_1 = "19 90 31 00 d1 01 01 01 6d 76 63 76 73 39 39 6e"
REPORT_1_1_FAULT = "19 fa 36 00 12 01 01 01 6a 03 00 01 5e"
REPORT_1_2_ALL = (
    "19 be 36 00 ed 01 01 02 65 01 00 01 00 67 02 00 04 00 00 00 13 69 04 00 01 04"
    " 68 04 00 01 02 66 02 00 04 00 00 00 17 6a 03 00 01 00"
)
REPORT_1_2_UNKNOWN_DPS = "19 c4 36 00 ef 01 01 02 6d 00 00 02 00 4b"


def report_1_2(dp: str) -> str:
    return f"19 01 36 00 01 01 01 02 {dp}"


def setpoint(value: int) -> str:
    return f"67 02 00 04 00 00 00 {value:02x}"


class Radio:
    """The controller as seen from the coordinator."""

    def __init__(self) -> None:
        raw = Device(MagicMock(), t.EUI64.convert(IEEE), 0xB123)
        raw.manufacturer, raw.model = vrv.MANUFACTURER, vrv.MODEL
        endpoint = raw.add_endpoint(1)
        endpoint.profile_id, endpoint.device_type = 0x0104, 0x0051
        for cluster_id in (0x0000, 0x0004, 0x0005, 0xEB00, 0xEF00):
            endpoint.add_input_cluster(cluster_id)
        self.device = DEVICE_REGISTRY.resolve(raw)
        self.device.last_seen = time.time()
        self.cluster = self.device.endpoints[1].in_clusters[0xEF00]
        self.sent: list[str] = []
        self.error: Exception | None = None
        self.device.endpoints[1].request = self._request
        self.zha_device = SimpleNamespace(
            ieee=self.device.ieee, device=self.device
        )

    async def _request(self, *_args, data: bytes, **_kwargs):
        if self.error:
            raise self.error
        self.sent.append(data.hex(" "))

    def receive(self, frame: str) -> None:
        self.device.last_seen = time.time()
        hdr, args = self.cluster.deserialize(bytes.fromhex(frame))
        self.cluster.handle_message(hdr, args)

    def payloads(self, command: int) -> list[str]:
        """Sent frames of one command, without ZCL header and sequence number."""
        frames = [f.split(" ") for f in self.sent]
        return [" ".join(f[5:]) for f in frames if int(f[2], 16) == command]

    def syncs(self) -> int:
        """How often every unit was asked for its status (0x03)."""
        return sum(f.split(" ")[2] == "03" for f in self.sent)


@pytest.fixture
def radio() -> Radio:
    return Radio()


@pytest.fixture
async def entry(hass: HomeAssistant, radio: Radio):
    """The integration, running, with the controller known to ZHA."""
    zha_entry = MockConfigEntry(domain="zha")
    zha_entry.add_to_hass(hass)
    dr.async_get(hass).async_get_or_create(
        config_entry_id=zha_entry.entry_id,
        connections={(dr.CONNECTION_ZIGBEE, IEEE)},
        identifiers={("zha", IEEE)},
    )
    entry = MockConfigEntry(domain=DOMAIN, title="WOOW ZHA Quirks")
    entry.add_to_hass(hass)
    with patch.object(
        vrv.VrvHub, "_async_zha_devices", AsyncMock(return_value=[radio.zha_device])
    ) as devices:
        assert await hass.config_entries.async_setup(entry.entry_id)
        await settle(hass)
        entry.zha_devices = devices  # so a test can take the controller away
        yield entry
        await hass.config_entries.async_unload(entry.entry_id)


async def settle(hass: HomeAssistant) -> None:
    """Block till done, including our refresh.

    Not `wait_background_tasks`: the other hooks keep minute-long ZHA retry loops there.
    """
    await hass.async_block_till_done()
    while tasks := [
        t for t in hass._background_tasks | vrv_entry_tasks(hass)
        if t.get_name() == "woow_zha_quirks vrv refresh" and not t.done()
    ]:
        await asyncio.wait(tasks)
        await hass.async_block_till_done()


@asynccontextmanager
async def silence(hass: HomeAssistant, radio: Radio):
    """The controller has been silent for so long that it is given up."""
    radio.device.last_seen = time.time() - vrv.OFFLINE_AFTER_SECONDS - 1
    basic = radio.device.endpoints[1].basic
    with patch.object(basic, "read_attributes", AsyncMock(side_effect=TimeoutError)):
        await tick(hass, 61)
        yield


def vrv_entry_tasks(hass: HomeAssistant) -> set[asyncio.Task]:
    return {
        t for e in hass.config_entries.async_entries(DOMAIN) for t in e._background_tasks
    }


async def tick(hass: HomeAssistant, seconds: float) -> None:
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=seconds))
    await settle(hass)


def entity_id(hass: HomeAssistant, domain: str, unit: str, key: str) -> str | None:
    return er.async_get(hass).async_get_entity_id(domain, DOMAIN, f"{IEEE}_{unit}-{key}")


def climate(hass: HomeAssistant, unit: str = "1-2"):
    return hass.states.get(entity_id(hass, "climate", unit, "climate"))


def unit_device(hass: HomeAssistant, unit: str = "1-2") -> dr.DeviceEntry | None:
    return dr.async_get(hass).async_get_device(identifiers={(DOMAIN, f"{IEEE}_{unit}")})


async def call(hass: HomeAssistant, service: str, **data) -> None:
    await hass.services.async_call(
        "climate",
        service,
        {"entity_id": entity_id(hass, "climate", "1-2", "climate"), **data},
        blocking=True,
    )


@pytest.fixture
async def unit(hass: HomeAssistant, entry, radio: Radio):
    """1-2 as it was in the capture: off, 19 degrees, fan only, medium."""
    radio.receive(REPORT_1_2_ALL)
    await settle(hass)
    radio.sent.clear()


# ── quirk ─────────────────────────────────────────────────────────────


async def test_pairing_casts_the_spell_as_one_request(radio: Radio) -> None:
    read = AsyncMock()
    with patch.object(radio.device.endpoints[1].basic, "read_attributes_raw", read):
        await radio.device.apply_custom_configuration()
    read.assert_awaited_once_with([4, 0, 1, 5, 7, 0xFFFE])


async def test_reconfigure_asks_for_the_status_of_every_unit_after_the_spell(
    radio: Radio,
) -> None:
    syncs_before_spell = []

    async def spell(*_args) -> None:
        syncs_before_spell.append(radio.syncs())

    with patch.object(radio.device.endpoints[1].basic, "read_attributes_raw", spell):
        await radio.device.apply_custom_configuration()
    assert syncs_before_spell == [0]
    assert radio.syncs() == 1


async def test_reconfigure_succeeds_even_if_the_status_request_fails(radio: Radio) -> None:
    radio.error = TimeoutError()
    with patch.object(
        radio.device.endpoints[1].basic, "read_attributes_raw", AsyncMock()
    ) as spell:
        await radio.device.apply_custom_configuration()
    spell.assert_awaited_once()


async def test_an_announcement_is_accepted_as_the_gateway_does(
    hass: HomeAssistant, radio: Radio
) -> None:
    """Gateway: 11 43 32 | 00 57 | 01 01 01 01. The five replies tried before all failed."""
    radio.receive(ANNOUNCE_1_1)
    await settle(hass)
    assert radio.payloads(0x32) == ["01 01 01 01"]
    assert radio.sent[0].startswith("11 ")


@pytest.mark.parametrize(
    "frame",
    [
        "19 01 36 00 01 01 01 02 67 02 00 04 00 00",  # value cut short
        "19 01 36 00 01 01 01 02 67 02",  # header cut short
        "19 01 36 00 01 02 01 02 65 01 00 01 01",  # unknown byte is not 01
        "19 01 36 00",
        "19 01 31 00",
        "19 01 77 00 01",
    ],
)
async def test_malformed_frames_are_ignored(
    hass: HomeAssistant, unit, radio: Radio, frame: str
) -> None:
    before = climate(hass)
    radio.receive(frame)
    await settle(hass)
    assert climate(hass) == before
    assert radio.sent == []


# ── units and their state ─────────────────────────────────────────────


async def test_a_report_creates_a_device_with_its_entities(
    hass: HomeAssistant, entry, radio: Radio
) -> None:
    radio.receive(REPORT_1_2_ALL)
    radio.receive(REPORT_1_2_UNKNOWN_DPS)
    await settle(hass)

    state = climate(hass)
    assert state.state == "off"
    assert state.attributes["temperature"] == 19
    assert state.attributes["current_temperature"] == 23
    assert state.attributes["fan_mode"] == "medium"
    assert (state.attributes["min_temp"], state.attributes["max_temp"]) == (16, 32)
    assert state.attributes["hvac_modes"] == ["off", "cool", "heat", "dry", "fan_only"]

    registry = dr.async_get(hass)
    device = registry.async_get_device(identifiers={(DOMAIN, f"{IEEE}_1-2")})
    assert device.name == "Indoor unit 1-2"
    parent = registry.async_get_device(identifiers={("zha", IEEE)})
    assert device.via_device_id == parent.id


async def test_units_reported_before_anyone_listened_are_picked_up(
    hass: HomeAssistant, radio: Radio
) -> None:
    radio.receive(REPORT_1_2_ALL)
    entry = MockConfigEntry(domain=DOMAIN)
    entry.add_to_hass(hass)
    with patch.object(
        vrv.VrvHub, "_async_zha_devices", AsyncMock(return_value=[radio.zha_device])
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await settle(hass)
        assert climate(hass).state == "off"
        assert await hass.config_entries.async_unload(entry.entry_id)


@pytest.mark.parametrize(
    ("raw", "mode"), [(1, "cool"), (2, "dry"), (4, "fan_only"), (8, "heat")]
)
async def test_reported_modes(
    hass: HomeAssistant, unit, radio: Radio, raw: int, mode: str
) -> None:
    radio.receive(report_1_2(f"65 01 00 01 01 69 04 00 01 {raw:02x}"))
    assert climate(hass).state == mode


@pytest.mark.parametrize(
    ("raw", "fan"), [(0, "auto"), (1, "high"), (2, "medium"), (4, "low")]
)
async def test_fan_both_ways(
    hass: HomeAssistant, unit, radio: Radio, raw: int, fan: str
) -> None:
    radio.receive(report_1_2(f"68 04 00 01 {raw:02x}"))
    assert climate(hass).attributes["fan_mode"] == fan
    await call(hass, "set_fan_mode", fan_mode=fan)
    assert radio.payloads(0x35) == [f"01 01 02 68 04 00 01 {raw:02x}"]


async def test_a_fault_shows_its_raw_code_and_keeps_the_unit_available(
    hass: HomeAssistant, entry, radio: Radio
) -> None:
    radio.receive(REPORT_1_1_FAULT)
    await settle(hass)
    fault = entity_id(hass, "binary_sensor", "1-1", "fault")
    code = entity_id(hass, "sensor", "1-1", "fault_code")
    assert hass.states.get(fault).state == "on"
    assert hass.states.get(code).state == "5E"
    assert climate(hass, "1-1").state != "unavailable"

    radio.receive(REPORT_1_1_FAULT.replace("5e", "00"))
    assert hass.states.get(fault).state == "off"
    assert hass.states.get(code).state == "00"


# ── commands ──────────────────────────────────────────────────────────


async def test_choosing_a_mode_switches_the_unit_on_afterwards(
    hass: HomeAssistant, unit, radio: Radio
) -> None:
    await call(hass, "set_hvac_mode", hvac_mode="cool")
    assert radio.payloads(0x35) == [
        "01 01 02 69 04 00 01 01",
        "01 01 02 65 01 00 01 01",
    ]
    assert climate(hass).state == "cool"


async def test_off_sends_power_only(hass: HomeAssistant, unit, radio: Radio) -> None:
    await call(hass, "set_hvac_mode", hvac_mode="off")
    assert radio.payloads(0x35) == ["01 01 02 65 01 00 01 00"]


async def test_a_burst_of_setpoints_sends_only_the_last(
    hass: HomeAssistant, unit, radio: Radio
) -> None:
    """Payload checked against the captured one for 26 degrees."""
    await asyncio.gather(
        *(call(hass, "set_temperature", temperature=v) for v in (22, 23, 24, 25, 26))
    )
    assert radio.payloads(0x35) == ["01 01 02 67 02 00 04 00 00 00 1a"]


async def test_stale_reports_do_not_move_the_card(
    hass: HomeAssistant, unit, radio: Radio
) -> None:
    """After a command the device kept reporting old values, even going backwards."""
    await call(hass, "set_temperature", temperature=24)
    for value in (22, 23, 22, 24, 23):
        radio.receive(report_1_2(setpoint(value)))
        assert climate(hass).attributes["temperature"] == 24
    radio.receive(report_1_2(setpoint(24)))
    await tick(hass, vrv.HOLD_SECONDS + 1)
    assert climate(hass).attributes["temperature"] == 24


async def test_the_hold_lasts_until_the_report_queue_is_dry(
    hass: HomeAssistant, entry, unit, radio: Radio
) -> None:
    """Seen live: after switching all eight units, old values kept coming for ~20 s."""
    await call(hass, "set_hvac_mode", hvac_mode="cool")
    radio.receive(REPORT_1_1_FAULT)  # any unit: the queue is shared
    await tick(hass, vrv.HOLD_SECONDS + 1)
    radio.receive(report_1_2("65 01 00 01 00"))
    assert climate(hass).state == "cool"

    # ... but not forever.
    unit_ = entry.runtime_data.controllers[IEEE].units[(1, 2)]
    unit_._last_command -= vrv.MAX_HOLD_SECONDS
    await tick(hass, 2 * vrv.HOLD_SECONDS + 2)
    assert climate(hass).state == "off"


async def test_a_command_the_unit_did_not_follow_is_undone(
    hass: HomeAssistant, entry, unit, radio: Radio
) -> None:
    await call(hass, "set_temperature", temperature=24)
    assert climate(hass).attributes["temperature"] == 24
    entry.runtime_data.controllers[IEEE].last_report -= vrv.QUIET_SECONDS
    await tick(hass, vrv.HOLD_SECONDS + 1)
    assert climate(hass).attributes["temperature"] == 19


async def test_a_failed_send_raises_and_restores_the_card(
    hass: HomeAssistant, unit, radio: Radio
) -> None:
    radio.error = TimeoutError()
    with pytest.raises(HomeAssistantError, match="1-2"):
        await call(hass, "set_hvac_mode", hvac_mode="cool")
    assert climate(hass).state == "off"


async def test_a_change_made_elsewhere_is_shown_at_once(
    hass: HomeAssistant, unit, radio: Radio
) -> None:
    radio.receive(report_1_2("65 01 00 01 01"))
    assert climate(hass).state == "fan_only"


# ── reachability and lifecycle ────────────────────────────────────────


async def test_a_silent_controller_makes_its_units_unavailable_and_recovers(
    hass: HomeAssistant, unit, radio: Radio
) -> None:
    basic = radio.device.endpoints[1].basic
    radio.device.last_seen = time.time() - vrv.OFFLINE_AFTER_SECONDS - 1
    with patch.object(basic, "read_attributes", AsyncMock(side_effect=TimeoutError)):
        await tick(hass, 61)
        assert climate(hass).state == "unavailable"

    radio.device.last_seen = time.time()
    await tick(hass, 122)
    assert climate(hass).state == "off"
    assert any(f.split(" ")[2] == "03" for f in radio.sent)  # asked for fresh status


async def test_a_quiet_controller_that_answers_stays_available(
    hass: HomeAssistant, unit, radio: Radio
) -> None:
    async def answer(*_args, **_kwargs):
        radio.device.last_seen = time.time()

    radio.device.last_seen = time.time() - vrv.OFFLINE_AFTER_SECONDS - 1
    with patch.object(radio.device.endpoints[1].basic, "read_attributes", answer):
        await tick(hass, 61)
    assert climate(hass).state == "off"


async def test_units_survive_a_reload_and_wait_for_a_report(
    hass: HomeAssistant, entry, unit, radio: Radio
) -> None:
    radio.cluster.vrv_units.clear()  # as after a Home Assistant restart
    assert await hass.config_entries.async_reload(entry.entry_id)
    await settle(hass)
    assert climate(hass).state == "unavailable"

    radio.receive(REPORT_1_2_ALL)
    assert climate(hass).state == "off"
    assert len(er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)) == 3


async def test_a_new_zigpy_device_after_a_zha_reload_is_followed(
    hass: HomeAssistant, entry, unit, radio: Radio
) -> None:
    replacement = Radio()
    entry.zha_devices.return_value = [replacement.zha_device]
    await tick(hass, 61)
    replacement.receive(report_1_2("65 01 00 01 01"))
    assert climate(hass).state == "fan_only"


async def test_controller_gone_from_zha_keeps_the_units(
    hass: HomeAssistant, entry, unit
) -> None:
    """ZHA unloaded or still starting: not a deletion."""
    entry.zha_devices.return_value = []
    await tick(hass, 61)
    assert climate(hass).state == "unavailable"


async def test_deleting_the_controller_removes_its_units(
    hass: HomeAssistant, entry, unit
) -> None:
    registry = dr.async_get(hass)
    registry.async_remove_device(
        registry.async_get_device(identifiers={("zha", IEEE)}).id
    )
    await settle(hass)
    assert registry.async_get_device(identifiers={(DOMAIN, f"{IEEE}_1-2")}) is None
    assert entity_id(hass, "climate", "1-2", "climate") is None


@pytest.fixture
def delete_unit(hass: HomeAssistant, entry, hass_ws_client):
    """Delete 1-2 the way the Delete button on its device page does."""

    async def _delete() -> None:
        assert await async_setup_component(hass, "config", {})
        client = await hass_ws_client(hass)
        await client.send_json_auto_id(
            {
                "type": "config/device_registry/remove_config_entry",
                "config_entry_id": entry.entry_id,
                "device_id": unit_device(hass).id,
            }
        )
        response = await client.receive_json()
        assert response["success"], response
        await settle(hass)
        assert unit_device(hass) is None
        assert entity_id(hass, "climate", "1-2", "climate") is None

    return _delete


async def test_a_deleted_unit_that_still_reports_comes_back_as_it_was(
    hass: HomeAssistant, unit, radio: Radio, delete_unit
) -> None:
    """Deleted by mistake while available: the user's own settings are not lost."""
    area = ar.async_get(hass).async_create("Bedroom")
    dr.async_get(hass).async_update_device(
        unit_device(hass).id, area_id=area.id, name_by_user="My AC"
    )
    er.async_get(hass).async_update_entity(
        entity_id(hass, "climate", "1-2", "climate"), new_entity_id="climate.my_ac"
    )
    assert climate(hass).state == "off"
    await delete_unit()

    radio.receive(REPORT_1_2_ALL)
    await settle(hass)
    assert hass.states.get("climate.my_ac").state == "off"
    assert unit_device(hass).area_id == area.id
    assert unit_device(hass).name_by_user == "My AC"


async def test_a_deleted_unit_returns_after_a_reload_only_if_it_reports(
    hass: HomeAssistant, entry, unit, radio: Radio, delete_unit
) -> None:
    await delete_unit()
    radio.sent.clear()
    assert await hass.config_entries.async_reload(entry.entry_id)
    await settle(hass)
    assert radio.syncs() == 1
    assert unit_device(hass) is None

    radio.receive(REPORT_1_2_ALL)
    await settle(hass)
    assert climate(hass).state == "off"


async def test_a_unit_deleted_while_the_controller_is_gone_stays_deleted(
    hass: HomeAssistant, entry, unit, radio: Radio, delete_unit
) -> None:
    entry.zha_devices.return_value = []
    await tick(hass, 61)
    assert climate(hass).state == "unavailable"
    await delete_unit()

    entry.zha_devices.return_value = [radio.zha_device]
    await tick(hass, 122)
    assert unit_device(hass) is None
    assert await hass.config_entries.async_reload(entry.entry_id)
    await settle(hass)
    assert unit_device(hass) is None


async def test_a_unit_deleted_while_the_controller_is_silent_stays_deleted(
    hass: HomeAssistant, entry, unit, radio: Radio, delete_unit
) -> None:
    async with silence(hass, radio):
        assert climate(hass).state == "unavailable"
        await delete_unit()
        assert await hass.config_entries.async_reload(entry.entry_id)
        await settle(hass)
        assert unit_device(hass) is None


# ── asking for the status of every unit (0x03) ────────────────────────


async def test_a_failed_status_request_is_repeated_until_it_is_sent(
    hass: HomeAssistant, unit, radio: Radio
) -> None:
    async with silence(hass, radio):
        pass
    radio.device.last_seen = time.time()
    radio.error = TimeoutError()
    await tick(hass, 122)
    assert radio.syncs() == 0

    radio.error = None
    await tick(hass, 183)
    assert radio.syncs() == 1
    await tick(hass, 244)
    assert radio.syncs() == 1


async def test_status_is_asked_for_even_if_a_unit_reports_first_after_an_outage(
    hass: HomeAssistant, unit, radio: Radio
) -> None:
    """1-3 speaking up says nothing about 1-2, whose card is from before the outage."""
    async with silence(hass, radio):
        pass
    radio.receive(REPORT_1_2_ALL.replace("01 01 02", "01 01 03", 1))
    await settle(hass)
    assert climate(hass, "1-3").state == "off"
    await tick(hass, 122)
    assert radio.syncs() == 1


async def test_status_is_asked_for_again_after_a_zha_reload_even_if_it_fails_once(
    hass: HomeAssistant, entry, unit
) -> None:
    replacement = Radio()
    replacement.error = TimeoutError()
    entry.zha_devices.return_value = [replacement.zha_device]
    await tick(hass, 61)
    replacement.error = None
    await tick(hass, 122)
    await tick(hass, 183)
    assert replacement.syncs() == 1


async def test_a_unit_that_comes_back_with_a_partial_report_is_completed(
    hass: HomeAssistant, unit, radio: Radio, delete_unit
) -> None:
    """Someone pressed its remote: that report holds the power only, not the setpoint."""
    await delete_unit()
    radio.receive(report_1_2("65 01 00 01 01"))
    await settle(hass)
    assert climate(hass).attributes["temperature"] is None
    await tick(hass, 61)
    assert radio.syncs() == 1


async def test_a_unit_deleted_before_the_controller_is_found_stays_deleted(
    hass: HomeAssistant, entry, unit, radio: Radio, delete_unit
) -> None:
    """Restored from the registry, deleted, and only then does ZHA offer the controller."""
    entry.zha_devices.return_value = []
    assert await hass.config_entries.async_reload(entry.entry_id)
    await settle(hass)
    await delete_unit()

    entry.zha_devices.return_value = [radio.zha_device]
    await tick(hass, 61)
    assert unit_device(hass) is None
    assert radio.syncs() == 1  # so it returns if it does exist


async def test_deleting_a_unit_drops_the_command_still_waiting_to_be_sent(
    hass: HomeAssistant, unit, radio: Radio, delete_unit
) -> None:
    """Its answer would bring the unit straight back."""
    command = hass.async_create_task(call(hass, "set_temperature", temperature=24))
    while climate(hass).attributes["temperature"] != 24:
        await asyncio.sleep(0)
    await delete_unit()
    await command
    assert radio.payloads(0x35) == []
