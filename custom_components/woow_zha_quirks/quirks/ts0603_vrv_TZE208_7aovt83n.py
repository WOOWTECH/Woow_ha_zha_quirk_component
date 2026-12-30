"""VRV-To-Zigbee-Controller: Maisi ProAir X10 (``_TZE208_7aovt83n`` / ``TS0603``).

One Zigbee device in front of a whole VRV system. TS0603 is Tuya's "three-level" model: the
Indoor Units share one endpoint and one 0xEF00 cluster, and every frame names the unit it is
about. Everything below was read from a Tuya gateway pairing and driving this controller.

All payloads start ``seq(2) 01 AA BB``, where AA-BB is the Indoor Unit Address:

  0x31  controller -> us   + pid(8)       "this unit exists"; repeated every second until accepted
  0x32  us -> controller   + 01           accept it; only then is the next unit announced
  0x35  us -> controller   + datapoints   control
  0x36  controller -> us   + datapoints   status, sent unprompted on every change
  0x03  us -> controller   (empty)        report everything: a full round of 0x36, ~2.5 s per unit

A datapoint is ``id(1) type(1) length(2, big endian) value``. Note the two-byte length: the
upstream Tuya clusters parse the usual one-byte form and cannot be used here.

This quirk only speaks the protocol. ZHA maps one Zigbee device to one Home Assistant device and
quirks cannot create climate entities, so the Indoor Units are built by ``vrv.py``, which listens
to this cluster. See docs/adr/0009-vrv-indoor-units-bypass-zha-entities.md.
"""

from __future__ import annotations

from typing import Any, Final

import zigpy.types as t
from zigpy.quirks import CustomCluster
from zigpy.quirks.v2 import CustomDeviceV2, QuirkBuilder
from zigpy.zcl.foundation import BaseAttributeDefs, BaseCommandDefs, ZCLCommandDef

from zhaquirks.tuya import BaseEnchantedDevice

# Basic attributes of the Tuya Spell. Without it the controller never announces a unit.
SPELL_ATTRIBUTES = [0x0004, 0x0000, 0x0001, 0x0005, 0x0007, 0xFFFE]

CMD_ANNOUNCE = 0x31
CMD_ACCEPT = 0x32
CMD_CONTROL = 0x35
CMD_REPORT = 0x36

Address = tuple[int, int]


def parse_datapoints(data: bytes) -> dict[int, bytes]:
    """Split ``id type length(2) value`` records. Raises ValueError on a truncated one."""
    out: dict[int, bytes] = {}
    while data:
        if len(data) < 4:
            raise ValueError("truncated datapoint header")
        length = int.from_bytes(data[2:4], "big")
        value = data[4 : 4 + length]
        if len(value) != length:
            raise ValueError("truncated datapoint value")
        out[data[0]] = value
        data = data[4 + length :]
    return out


class VrvTunnelCluster(CustomCluster):
    """0xEF00 as a TS0603 speaks it."""

    cluster_id = 0xEF00
    name = "WOOW VRV Tunnel"
    ep_attribute = "woow_vrv"

    class AttributeDefs(BaseAttributeDefs):
        """No attributes: everything travels in commands."""

    class ServerCommandDefs(BaseCommandDefs):
        """Commands sent as ordinary ZCL commands."""

        sync: Final = ZCLCommandDef(id=0x03, schema={}, manufacturer_code=None)

    class ClientCommandDefs(BaseCommandDefs):
        """None declared, so incoming frames arrive undecoded, as bytes."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Init."""
        super().__init__(*args, **kwargs)
        # Last raw value of every datapoint, per unit. Kept here because the controller may
        # report before anything in Home Assistant is listening.
        self.vrv_units: dict[Address, dict[int, bytes]] = {}
        self._vrv_seq = 0

    def handle_cluster_request(
        self, hdr: Any, args: Any, *, dst_addressing: Any = None
    ) -> None:
        """Accept announcements and take in status reports."""
        if hdr.command_id not in (CMD_ANNOUNCE, CMD_REPORT):
            self.debug("VRV: unhandled command 0x%02x: %s", hdr.command_id, args)
            return
        # Byte 2 was 01 in every frame ever captured. Its meaning is unknown, so a frame with
        # anything else there is not guessed at.
        if not isinstance(args, bytes) or len(args) < 5 or args[2] != 1:
            self.debug("VRV: unexpected 0x%02x payload: %s", hdr.command_id, args)
            return
        address = (args[3], args[4])
        if hdr.command_id == CMD_ANNOUNCE:
            self.vrv_units.setdefault(address, {})
            self.create_catching_task(self._send(CMD_ACCEPT, address, b"\x01"))
            return
        try:
            datapoints = parse_datapoints(args[5:])
        except ValueError as exc:
            self.debug("VRV: bad report %s: %s", args.hex(" "), exc)
            return
        self.vrv_units.setdefault(address, {}).update(datapoints)
        self.listener_event("vrv_report", address, datapoints)

    async def send_datapoint(
        self, address: Address, dp: int, dp_type: int, value: bytes
    ) -> None:
        """Send one datapoint to one Indoor Unit. Raises if it is not delivered."""
        record = bytes([dp, dp_type]) + len(value).to_bytes(2, "big") + value
        await self._send(CMD_CONTROL, address, record)

    async def _send(self, command_id: int, address: Address, body: bytes) -> None:
        self._vrv_seq = (self._vrv_seq + 1) & 0xFFFF
        tsn = self.endpoint.device.get_sequence()
        payload = self._vrv_seq.to_bytes(2, "big") + bytes([1, *address]) + body
        self.debug("VRV: sending 0x%02x %s", command_id, payload.hex(" "))
        # Frame control 0x11, as the gateway sends it: cluster command, no default response.
        await self.endpoint.request(
            cluster=self.cluster_id,
            sequence=t.uint8_t(tsn),
            data=bytes([0x11, tsn, command_id]) + payload,
            command_id=t.uint8_t(command_id),
            expect_reply=False,
        )


class VrvControllerDevice(CustomDeviceV2, BaseEnchantedDevice):
    """On join and on Reconfigure: the Tuya Spell as one unsplit request, then a status request."""

    async def apply_custom_configuration(self, *args: Any, **kwargs: Any) -> None:
        """After the spell, have every unit report. That also brings back a deleted one."""
        await super().apply_custom_configuration(*args, **kwargs)
        try:
            await self.endpoints[1].in_clusters[VrvTunnelCluster.cluster_id].sync(
                expect_reply=False
            )
        except Exception as exc:  # noqa: BLE001 - a bonus: Reconfigure must not fail over it
            self.debug("VRV: status request failed: %r", exc)

    async def spell_attribute_reads(self) -> None:
        """See EnchantedDeviceV2 in ts0002_switch_TZ3000_denobasq.py for why it is raw."""
        await self.endpoints[1].basic.read_attributes_raw(SPELL_ATTRIBUTES)


(
    QuirkBuilder("_TZE208_7aovt83n", "TS0603")
    .device_class(VrvControllerDevice)
    .replaces(VrvTunnelCluster)
    # Redundant firmware/OTA update entity (no ZHA-distributable image).
    .prevent_default_entity_creation(unique_id_suffix="firmware_update")
    .add_to_registry()
)
