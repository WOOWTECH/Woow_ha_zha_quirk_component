"""ZHA Quirk for WOOW WO_50802_5 — Tuya TS0601 2-gang wiring module.

Device info:
  - Model:        TS0601
  - Manufacturer: _TZE200_fwowfefu
  - Firmware:     0x00000041 (app_version 65), MCU 1.0.0
  - WOOW product: WO_50802_5 (2 迴路開關模組)

Tuya MCU device: everything rides 0xEF00. Endpoint 1 also has Basic, Groups and
Scenes; endpoint 242 is Green Power.

DP map (verified on hardware 2026-12-30, HA 2026.7.2 / zha-quirks 2.1.1):
  DP 1, 2 : Gang 1, 2 on/off  (bool)
  DP 14   : Power-on state    (enum: 0=off, 1=on, 2=last state; 0xFF=never set).
            Shared by both gangs. Each option was checked by cutting the mains.
  DP 19   : Inching           (string, base64; "AAABAAAB" = both gangs disabled, 1 s).
            Deliberately not exposed, and writing it is untested.

The module never volunteers its state after a boot (a Silent Boot, see CONTEXT.md): it
sends its MCU version and stops, so HA would go on showing the state from before the
power cut. It does answer a data query (0x03) with every DP, so this quirk asks:
  - when the MCU version arrives, i.e. after a power cycle;
  - when ZHA really reads the cluster, i.e. when Home Assistant starts;
  - on join and on Reconfigure (the data query spell).

Every on/off change makes the module report both gangs, so when both are commanded at
once the second one can briefly show its old state (about half a second).
"""

from __future__ import annotations

from typing import Any

from zhaquirks.tuya import TUYA_QUERY_DATA, PowerOnState
from zhaquirks.tuya.builder import TuyaQuirkBuilder
from zhaquirks.tuya.mcu import MCUVersion, TuyaMCUCluster
from zigpy.quirks.v2 import EntityType
from zigpy.zcl import foundation


class QueryStateCluster(TuyaMCUCluster):
    """Tuya MCU cluster that asks for the DPs the module does not volunteer."""

    def handle_mcu_version_response(self, payload: MCUVersion) -> foundation.Status:
        """Query the state after a boot, which the module announces only this way."""
        status = super().handle_mcu_version_response(payload)
        self.create_catching_task(self.command(TUYA_QUERY_DATA, expect_reply=False))
        return status

    async def read_attributes(self, attributes: list[Any], **kwargs: Any) -> Any:
        """Turn a real read into a data query.

        Upstream answers every read from the cache. This still returns the cached
        values; the reports that follow the query correct them.
        """
        if not kwargs.get("only_cache", False):
            await self.command(TUYA_QUERY_DATA, expect_reply=False)
        return await super().read_attributes(attributes, **kwargs)


(
    TuyaQuirkBuilder("_TZE200_fwowfefu", "TS0601")
    # ── Gangs (DP 1-2) ──
    .tuya_switch(
        dp_id=1,
        attribute_name="on_off_1",
        entity_type=EntityType.STANDARD,
        translation_key="on_off_1",
        fallback_name="Switch 1",
    )
    .tuya_switch(
        dp_id=2,
        attribute_name="on_off_2",
        entity_type=EntityType.STANDARD,
        translation_key="on_off_2",
        fallback_name="Switch 2",
    )
    # ── Power-on state (DP 14), shared by both gangs ──
    .tuya_enum(
        dp_id=14,
        attribute_name="power_on_state",
        enum_class=PowerOnState,
        entity_type=EntityType.CONFIG,
        translation_key="power_on_state",
        fallback_name="Power On State",
    )
    .tuya_enchantment(read_attr_spell=True, data_query_spell=True)
    # ── Redundant firmware/OTA update entity ──
    .prevent_default_entity_creation(unique_id_suffix="firmware_update")
    .add_to_registry(replacement_cluster=QueryStateCluster)
)
