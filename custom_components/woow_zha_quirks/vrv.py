"""Indoor Units behind a VRV-To-Zigbee-Controller.

The quirk (quirks/ts0603_vrv_TZE208_7aovt83n.py) speaks the protocol; this module knows which
Indoor Units exist, what state they are in, and whether they can be reached. The entities in
climate / binary_sensor / sensor only read from and write to it.

Why this does not go through ZHA entities like climate.py does:
docs/adr/0009-vrv-indoor-units-bypass-zha-entities.md.
"""

from __future__ import annotations

import asyncio
import logging
import re
import time
from collections.abc import Callable
from datetime import timedelta
from typing import Any, Final

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import CALLBACK_TYPE, Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_call_later, async_track_time_interval
from homeassistant.helpers.start import async_at_start

from .const import DOMAIN
from .zha_import import async_get_zha

_LOGGER = logging.getLogger(__name__)

MANUFACTURER = "_TZE208_7aovt83n"
MODEL = "TS0603"
ENDPOINT = 1
CLUSTER = 0xEF00

# Datapoints. 108 and 109 are also reported; they never changed in any capture and their
# meaning is unknown, so they are only visible in the debug log.
DP_POWER: Final = 101
DP_ROOM_TEMPERATURE: Final = 102  # read as such; not yet seen to change on hardware
DP_SETPOINT: Final = 103
DP_FAN: Final = 104
DP_MODE: Final = 105
DP_FAULT: Final = 106

_WRITE_TYPE = {DP_POWER: (1, 1), DP_SETPOINT: (2, 4), DP_FAN: (4, 1), DP_MODE: (4, 1)}
_INT_DPS = {DP_POWER, DP_ROOM_TEMPERATURE, DP_SETPOINT, DP_FAN, DP_MODE}
_FULL_STATUS_DPS = _INT_DPS | {DP_FAULT}

# The controller has ONE report queue for all its units, sends one report every 0.5 s, and sends
# each of them twice. After a burst it goes on reporting old values, even going backwards: ~4 s
# for a few setpoints on one unit, ~20 s after switching eight units. So the requested value is
# shown for HOLD_SECONDS after the last command and then until the queue has run dry, seen as
# QUIET_SECONDS without a report. After that the device's own word counts. MAX_HOLD_SECONDS
# only guards against a controller that never stops talking.
HOLD_SECONDS = 5.0
QUIET_SECONDS = 1.5
MAX_HOLD_SECONDS = 60.0
# Only the last setpoint of a burst is sent. This keeps that queue short in the first place.
SETPOINT_DEBOUNCE_SECONDS = 0.5

POLL_INTERVAL = timedelta(seconds=60)
# Past this silence the controller is asked for a sign of life. ZHA itself waits two hours.
PROBE_AFTER_SECONDS = 300
OFFLINE_AFTER_SECONDS = 600

Address = tuple[int, int]

_IDENTIFIER = re.compile(r"^((?:[0-9a-f]{2}:){7}[0-9a-f]{2})_(\d+)-(\d+)$")


def _parse_identifier(device: dr.DeviceEntry) -> tuple[str, Address] | None:
    """(controller IEEE, address) of an Indoor Unit's device entry, or None."""
    for identifier in device.identifiers:
        if identifier[0] == DOMAIN and (m := _IDENTIFIER.match(identifier[1])):
            return m[1], (int(m[2]), int(m[3]))
    return None


class IndoorUnit:
    """State of one Indoor Unit, and the only way to command it."""

    def __init__(self, controller: VrvController, address: Address) -> None:
        self.controller = controller
        self.address = address
        self.label = f"{address[0]}-{address[1]}"
        self.unique_id = f"{controller.ieee}_{self.label}"
        self.device_info = DeviceInfo(
            identifiers={(DOMAIN, self.unique_id)},
            translation_key="indoor_unit",
            translation_placeholders={"address": self.label},
            manufacturer="Maisi",
            model="ProAir X10",
            via_device=("zha", controller.ieee),
        )
        self._reported: dict[int, int | bytes] = {}
        self._held: dict[int, int] = {}
        self._generation: dict[int, int] = {}
        self._release: CALLBACK_TYPE | None = None
        self._last_command = 0.0
        self._deleted = False
        self._listeners: set[Callable[[], None]] = set()

    @property
    def available(self) -> bool:
        """Reachable, and heard from since Home Assistant started.

        A single unit dropping off the VRV line cannot be detected yet: how the controller
        reports that has not been captured.
        """
        return self.controller.reachable and bool(self._reported)

    def value(self, dp: int) -> Any:
        """What to show for a datapoint: a just-requested value, else the reported one."""
        return self._held.get(dp, self._reported.get(dp))

    @callback
    def add_listener(self, listener: Callable[[], None]) -> CALLBACK_TYPE:
        """Call `listener` on every change; returns the unsubscribe function."""
        self._listeners.add(listener)
        return lambda: self._listeners.discard(listener)

    @callback
    def notify(self) -> None:
        """Tell the entities to write their state."""
        for listener in list(self._listeners):
            listener()

    @callback
    def handle_report(self, datapoints: dict[int, bytes]) -> None:
        """Take in reported datapoints. Held ones are recorded but not shown yet."""
        for dp, raw in datapoints.items():
            if dp in _INT_DPS:
                self._reported[dp] = int.from_bytes(raw, "big", signed=len(raw) == 4)
            elif dp == DP_FAULT:
                self._reported[dp] = raw
            else:
                _LOGGER.debug("%s: unknown datapoint %s = %s", self.unique_id, dp, raw.hex())
        self.notify()

    async def async_command(self, *settings: tuple[int, int], debounce: float = 0) -> None:
        """Send settings in order, showing them at once.

        With `debounce`, a setting that is changed again in the meantime is not sent.
        """
        mine: dict[int, int] = {}
        for dp, value in settings:
            self._held[dp] = value
            mine[dp] = self._generation[dp] = self._generation.get(dp, 0) + 1
        self._arm_release()
        self.notify()

        if debounce:
            await asyncio.sleep(debounce)
        try:
            for dp, value in settings:
                await self.controller.async_send(
                    self,
                    dp,
                    value,
                    lambda dp=dp: not self._deleted and self._generation[dp] == mine[dp],
                )
        except Exception as exc:
            # Do not go on showing something the unit was never told.
            for dp, generation in mine.items():
                if self._generation[dp] == generation:
                    self._held.pop(dp, None)
            self.notify()
            raise HomeAssistantError(
                f"Indoor unit {self.label} did not receive the command: {exc!r}"
            ) from exc
        self._arm_release()

    @callback
    def _arm_release(self) -> None:
        """(Re)start the hold: it covers every held value and counts from the last command."""
        if self._deleted:
            return
        self._last_command = self.controller.hub.hass.loop.time()
        self._release_in(HOLD_SECONDS)

    @callback
    def _release_in(self, seconds: float) -> None:
        self.cancel_release()
        self._release = async_call_later(
            self.controller.hub.hass, seconds, self._on_release
        )

    @callback
    def _on_release(self, _now: Any) -> None:
        self._release = None
        now = self.controller.hub.hass.loop.time()
        if (
            now - self.controller.last_report < QUIET_SECONDS
            and now - self._last_command < MAX_HOLD_SECONDS
        ):
            self._release_in(QUIET_SECONDS)
            return
        self._held.clear()
        self.notify()

    @callback
    def cancel_release(self) -> None:
        """Stop the hold timer."""
        if self._release is not None:
            self._release()
            self._release = None

    @callback
    def delete(self) -> None:
        """Nothing is sent or held any more, not even by a command already under way."""
        self._deleted = True
        self.cancel_release()


class VrvController:
    """One VRV-To-Zigbee-Controller; also the zigpy listener on its tunnel cluster."""

    def __init__(self, hub: VrvHub, ieee: str) -> None:
        self.hub = hub
        self.ieee = ieee
        self.units: dict[Address, IndoorUnit] = {}
        self.reachable = False
        self.last_report = float("-inf")  # loop time, any unit
        self._sync_due = False  # every unit's status is still to be asked for
        self._cluster: Any = None  # the one we listen to
        self._last_cluster: Any = None  # kept after `detach`, for `forget`
        self._forgotten: set[Address] = set()  # while not listening to any cluster
        self._send_lock = asyncio.Lock()

    @callback
    def attach(self, cluster: Any) -> None:
        """Listen to this cluster object, unless we already do (ZHA reloads replace it)."""
        if cluster is self._cluster:
            return
        self.detach()
        self._cluster = self._last_cluster = cluster
        cluster.add_listener(self)
        self._sync_due = True
        for address in self._forgotten:
            cluster.vrv_units.pop(address, None)
        self._forgotten.clear()
        # Whatever was reported before we were listening.
        for address, datapoints in list(cluster.vrv_units.items()):
            if datapoints:
                self._unit(address).handle_report(datapoints)

    @callback
    def detach(self) -> None:
        """Stop listening."""
        if self._cluster is not None:
            self._cluster.remove_listener(self)
            self._cluster = None

    @callback
    def vrv_report(self, address: Address, datapoints: dict[int, bytes]) -> None:
        """Handle a status report; called by the quirk's cluster."""
        self.set_reachable(True)
        self.last_report = self.hub.hass.loop.time()
        if address not in self.units:
            # A new unit starts from everything the cluster has collected, not just this frame.
            datapoints = self._cluster.vrv_units[address]
            if not datapoints.keys() >= _FULL_STATUS_DPS:
                self._sync_due = True  # deleted and back: a change report holds only the change
        self._unit(address).handle_report(datapoints)

    @callback
    def _unit(self, address: Address) -> IndoorUnit:
        if (unit := self.units.get(address)) is None:
            unit = self.units[address] = IndoorUnit(self, address)
            self.hub.unit_added(unit)
        return unit

    @callback
    def add_known(self, address: Address) -> None:
        """Bring back a unit from the device registry; unavailable until it reports."""
        self._unit(address)

    @callback
    def forget(self, address: Address) -> None:
        """Drop a unit, and what the cluster remembers of it: `attach` would bring it back."""
        if (unit := self.units.pop(address, None)) is not None:
            unit.delete()
        if self._last_cluster is not None:
            self._last_cluster.vrv_units.pop(address, None)
        if self._cluster is None:
            self._forgotten.add(address)  # the next cluster may know it as well

    @callback
    def set_reachable(self, reachable: bool) -> None:
        """Update reachability and pass it on to the units."""
        if reachable != self.reachable:
            self.reachable = reachable
            if reachable:
                self._sync_due = True  # whatever the units did meanwhile went unheard
            _LOGGER.debug("%s: reachable=%s", self.ieee, reachable)
            for unit in self.units.values():
                unit.notify()

    async def async_send(
        self, unit: IndoorUnit, dp: int, value: int, wanted: Callable[[], bool]
    ) -> None:
        """Send one datapoint, one at a time per controller, unless it was superseded."""
        async with self._send_lock:
            if not wanted():
                return
            if self._cluster is None:
                raise HomeAssistantError("the controller is not available in ZHA")
            dp_type, length = _WRITE_TYPE[dp]
            await self._cluster.send_datapoint(
                unit.address, dp, dp_type, value.to_bytes(length, "big")
            )

    async def async_check(self, zigpy_device: Any) -> None:
        """Decide whether the controller is reachable; ask all units for status if it is back."""
        reachable = self._silence(zigpy_device) <= PROBE_AFTER_SECONDS
        if not reachable:
            try:
                await self._cluster.endpoint.basic.read_attributes(
                    ["app_version"], allow_cache=False
                )
            except Exception as exc:  # noqa: BLE001 - silence is the answer we test for
                _LOGGER.debug("%s: no answer: %r", self.ieee, exc)
            # Any frame refreshes last_seen, so this also covers a report arriving meanwhile.
            limit = OFFLINE_AFTER_SECONDS if self.reachable else PROBE_AFTER_SECONDS
            reachable = self._silence(zigpy_device) <= limit
        self.set_reachable(reachable)
        if reachable and self._sync_due:
            await self.async_sync()

    @staticmethod
    def _silence(zigpy_device: Any) -> float:
        last_seen = zigpy_device.last_seen
        return float("inf") if last_seen is None else time.time() - last_seen

    async def async_sync(self) -> None:
        """Ask for a full round of reports. If that fails, the next check tries again."""
        if self._cluster is None:
            return
        # Cleared first: what makes it due again while we are sending must not be lost.
        self._sync_due = False
        try:
            await self._cluster.sync(expect_reply=False)
        except Exception as exc:  # noqa: BLE001
            self._sync_due = True
            _LOGGER.debug("%s: sync request failed: %r", self.ieee, exc)


class VrvHub:
    """Finds the controllers in ZHA and keeps the Indoor Unit list."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.controllers: dict[str, VrvController] = {}
        self._adders: list[Callable[[IndoorUnit], None]] = []
        self._refresh_lock = asyncio.Lock()

    @callback
    def async_restore(self) -> None:
        """Recreate the units known from earlier runs, from the device registry."""
        for device in dr.async_entries_for_config_entry(
            dr.async_get(self.hass), self.entry.entry_id
        ):
            if parsed := _parse_identifier(device):
                self._controller(parsed[0]).add_known(parsed[1])

    @callback
    def async_start(self) -> None:
        """Register the triggers. Called after the platforms are set up."""
        self._remove_orphans()

        @callback
        def _kick(*_: Any) -> None:
            self.entry.async_create_background_task(
                self.hass, self._async_refresh(), "woow_zha_quirks vrv refresh"
            )

        @callback
        def _on_device_event(event: Event) -> None:
            if event.data["action"] == "remove":
                self._remove_orphans()
            else:
                _kick()

        self.entry.async_on_unload(async_at_start(self.hass, _kick))
        self.entry.async_on_unload(
            self.hass.bus.async_listen(dr.EVENT_DEVICE_REGISTRY_UPDATED, _on_device_event)
        )
        self.entry.async_on_unload(
            async_track_time_interval(self.hass, _kick, POLL_INTERVAL)
        )

    @callback
    def async_stop(self) -> None:
        """Let go of zigpy and of every timer."""
        for controller in self.controllers.values():
            controller.detach()
            for unit in controller.units.values():
                unit.cancel_release()

    @callback
    def async_add_platform(self, adder: Callable[[IndoorUnit], None]) -> None:
        """Call `adder` for every unit, those known now and those found later."""
        self._adders.append(adder)
        for controller in self.controllers.values():
            for unit in controller.units.values():
                adder(unit)

    @callback
    def unit_added(self, unit: IndoorUnit) -> None:
        """Create the entities of a new unit."""
        for adder in self._adders:
            adder(unit)

    @callback
    def async_remove_device(self, device: dr.DeviceEntry) -> bool:
        """The user deletes an Indoor Unit.

        Never refused: a unit that was taken out cannot be told from one that is merely quiet.
        One that still exists comes back with its next report.
        """
        if (parsed := _parse_identifier(device)) is None:
            return False
        ieee, address = parsed
        if controller := self.controllers.get(ieee):
            controller.forget(address)
        return True

    @callback
    def _controller(self, ieee: str) -> VrvController:
        if ieee not in self.controllers:
            self.controllers[ieee] = VrvController(self, ieee)
        return self.controllers[ieee]

    @callback
    def _remove_orphans(self) -> None:
        """Remove the units of a controller that was deleted from ZHA.

        Judged by ZHA's device registry entry, which outlives ZHA being unloaded or the
        controller being offline, so only a real deletion counts.
        """
        dev_reg = dr.async_get(self.hass)
        for device in dr.async_entries_for_config_entry(dev_reg, self.entry.entry_id):
            if (parsed := _parse_identifier(device)) is None:
                continue
            ieee, address = parsed
            if dev_reg.async_get_device(connections={(dr.CONNECTION_ZIGBEE, ieee)}):
                continue
            if controller := self.controllers.get(ieee):
                controller.detach()
                controller.reachable = False
                controller.forget(address)
            _LOGGER.info("VRV controller %s was deleted; removing its unit %s", ieee, address)
            dev_reg.async_remove_device(device.id)

    async def _async_refresh(self) -> None:
        """Attach to every controller ZHA has, and update who is reachable."""
        if self._refresh_lock.locked():
            return
        async with self._refresh_lock:
            present: set[str] = set()
            for zha_device in await self._async_zha_devices():
                ieee = str(zha_device.ieee)
                try:
                    cluster = zha_device.device.endpoints[ENDPOINT].in_clusters[CLUSTER]
                except (KeyError, AttributeError):
                    continue
                if not hasattr(cluster, "vrv_units"):
                    continue  # our quirk is not applied (yet)
                present.add(ieee)
                controller = self._controller(ieee)
                controller.attach(cluster)
                await controller.async_check(zha_device.device)
            for ieee, controller in self.controllers.items():
                if ieee not in present:
                    controller.detach()
                    controller.set_reachable(False)

    async def _async_zha_devices(self) -> list[Any]:
        try:
            zha = await async_get_zha(self.hass)
        except ImportError:
            return []
        if zha is None:
            return []
        try:
            gateway = zha.helpers.get_zha_gateway(self.hass)
        except (ValueError, KeyError):
            return []
        return [
            d
            for d in gateway.devices.values()
            if d.manufacturer == MANUFACTURER and d.model == MODEL
        ]
