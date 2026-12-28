"""ZHA Quirk for WOOW WO_50802_8 — Tuya TS0003 3-gang wiring module.

Device info:
  - Model:        TS0003
  - Manufacturer: _TZ3000_e5iaacsp
  - Firmware:     0x00000056 (app_version 86)
  - IEEE:         a4:c1:38:17:21:cd:c2:47
  - WOOW product: WO_50802_8 (Zigbee3.0 永恆3路模組)

Standard ZCL (OnOff 0x0006 on EP1/2/3, one per gang), NOT a Tuya MCU (0xEF00)
device. Endpoint 242 is Green Power.

Under the upstream `zhaquirks.tuya.ts000x.Switch_3G_GPP` each gang is a `light`,
and commanding one gang switches all three relays.

This quirk:
  1. Overrides each gang's device_type ON_OFF_LIGHT (0x0100) → ON_OFF_SWITCH
     (0x0004) so HA exposes `switch` entities.
  2. Casts the Tuya Spell as a single request (see EnchantedDeviceV2).
  3. Exposes Power On State (0x8002) on EP1. It is device-global: EP2 and EP3 return
     no value for it. Off / On / LastState each verified across a mains power cycle.
  4. Suppresses the firmware/OTA update entity (no ZHA-distributable image).

Deliberately not exposed:
  - Switch Type (0xE001/0xD030). It is applied, but only Toggle (0) is useful: State
    (1) acted like Toggle, and Momentary (2) flips the relay twice per press. With the
    board's slide switch on 點動 that chattered a relay for over a minute.
  - Indicator Mode (0x8001). The only LED is the pairing indicator, which stays dark
    in the mode that should light it.

The board's slide switch sets the output style, for HA commands as well as the wall
inputs: 自鎖 latches, 點動 releases the relay about 0.6 s after it closes.

`on_off` reads lag the relay by about 5 s; attribute reports are immediate. Do not
poll it right after a command, or HA briefly shows the old state.
"""

from zigpy.profiles import zha
from zigpy.quirks.v2 import CustomDeviceV2, EntityType, QuirkBuilder

from zhaquirks.tuya import (
    BaseEnchantedDevice,
    PowerOnState,
    TuyaZBOnOffAttributeCluster,
)

ONOFF = TuyaZBOnOffAttributeCluster.cluster_id  # 0x0006

# Basic attributes of the Tuya Spell, in the order zhaquirks reads them.
SPELL_ATTRIBUTES = [0x0004, 0x0000, 0x0001, 0x0005, 0x0007, 0xFFFE]


class EnchantedDeviceV2(CustomDeviceV2, BaseEnchantedDevice):
    """v2 device class that casts the Tuya Spell on join and on Reconfigure.

    The spell only works as ONE Read Attributes request. zigpy's
    `read_attributes()` sends at most 5 attributes per request, and zha-quirks
    before 2.3.0 casts this 6-attribute spell through it, so there it goes out as
    two requests (fixed upstream in zha-device-handlers #5307).
    `read_attributes_raw()` never splits, whichever version HA ships.
    """

    async def spell_attribute_reads(self) -> None:
        """Cast the 'attribute read' spell as a single, unsplit request."""
        await self.endpoints[1].basic.read_attributes_raw(SPELL_ATTRIBUTES)


(
    QuirkBuilder("_TZ3000_e5iaacsp", "TS0003")
    .device_class(EnchantedDeviceV2)
    # ── device_type per gang → ON_OFF_SWITCH (0x0004): switch, not light. ──
    .replaces_endpoint(endpoint_id=1, device_type=zha.DeviceType.ON_OFF_SWITCH)
    .replaces_endpoint(endpoint_id=2, device_type=zha.DeviceType.ON_OFF_SWITCH)
    .replaces_endpoint(endpoint_id=3, device_type=zha.DeviceType.ON_OFF_SWITCH)
    .replaces(TuyaZBOnOffAttributeCluster, endpoint_id=1)
    .replaces(TuyaZBOnOffAttributeCluster, endpoint_id=2)
    .replaces(TuyaZBOnOffAttributeCluster, endpoint_id=3)
    # ── EP1: power-on state (device-global) ──
    .enum(
        TuyaZBOnOffAttributeCluster.AttributeDefs.power_on_state.name,
        PowerOnState,
        ONOFF,
        endpoint_id=1,
        entity_type=EntityType.CONFIG,
        translation_key="power_on_state",
        fallback_name="Power On State",
    )
    # ── Redundant firmware/OTA update entity ──
    .prevent_default_entity_creation(unique_id_suffix="firmware_update")
    .add_to_registry()
)
