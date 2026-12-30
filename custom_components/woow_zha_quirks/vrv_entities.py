"""Home Assistant entities of a VRV Indoor Unit. State and commands live in vrv.py."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.components.climate import (
    ATTR_HVAC_MODE,
    FAN_AUTO,
    FAN_HIGH,
    FAN_LOW,
    FAN_MEDIUM,
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.components.sensor import SensorEntity
from homeassistant.const import ATTR_TEMPERATURE, EntityCategory, UnitOfTemperature
from homeassistant.helpers.entity import Entity

from .vrv import (
    DP_FAN,
    DP_FAULT,
    DP_MODE,
    DP_POWER,
    DP_ROOM_TEMPERATURE,
    DP_SETPOINT,
    SETPOINT_DEBOUNCE_SECONDS,
    IndoorUnit,
)

MODE_TO_HVAC = {
    1: HVACMode.COOL,
    2: HVACMode.DRY,
    4: HVACMode.FAN_ONLY,
    8: HVACMode.HEAT,
}
HVAC_TO_MODE = {v: k for k, v in MODE_TO_HVAC.items()}
FAN_TO_HA = {0: FAN_AUTO, 1: FAN_HIGH, 2: FAN_MEDIUM, 4: FAN_LOW}
HA_TO_FAN = {v: k for k, v in FAN_TO_HA.items()}


class _UnitEntity(Entity):
    """Common part: one unit, pushed updates."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, unit: IndoorUnit, key: str) -> None:
        self._unit = unit
        self._attr_unique_id = f"{unit.unique_id}-{key}"
        self._attr_device_info = unit.device_info

    async def async_added_to_hass(self) -> None:
        """Follow the unit."""
        self.async_on_remove(self._unit.add_listener(self.async_write_ha_state))

    @property
    def available(self) -> bool:
        """Reachability only: a faulted unit stays available."""
        return self._unit.available


class VrvClimate(_UnitEntity, ClimateEntity):
    """The climate card of one Indoor Unit."""

    _attr_name = None
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_target_temperature_step = 1
    _attr_min_temp = 16
    _attr_max_temp = 32
    # The controller has no automatic mode.
    _attr_hvac_modes = [
        HVACMode.OFF,
        HVACMode.COOL,
        HVACMode.HEAT,
        HVACMode.DRY,
        HVACMode.FAN_ONLY,
    ]
    _attr_fan_modes = [FAN_AUTO, FAN_LOW, FAN_MEDIUM, FAN_HIGH]
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE
        | ClimateEntityFeature.FAN_MODE
        | ClimateEntityFeature.TURN_ON
        | ClimateEntityFeature.TURN_OFF
    )

    def __init__(self, unit: IndoorUnit) -> None:
        super().__init__(unit, "climate")

    @property
    def hvac_mode(self) -> HVACMode | None:
        """Off comes from the power datapoint alone, never from the mode."""
        power = self._unit.value(DP_POWER)
        if power is None:
            return None
        if not power:
            return HVACMode.OFF
        return MODE_TO_HVAC.get(self._unit.value(DP_MODE))

    @property
    def fan_mode(self) -> str | None:
        """Fan speed."""
        return FAN_TO_HA.get(self._unit.value(DP_FAN))

    @property
    def target_temperature(self) -> float | None:
        """Setpoint, whole degrees."""
        return self._unit.value(DP_SETPOINT)

    @property
    def current_temperature(self) -> float | None:
        """Room temperature."""
        return self._unit.value(DP_ROOM_TEMPERATURE)

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Choosing a mode also switches the unit on: mode first, then power."""
        if hvac_mode is HVACMode.OFF:
            await self.async_turn_off()
        else:
            await self._unit.async_command(
                (DP_MODE, HVAC_TO_MODE[hvac_mode]), (DP_POWER, 1)
            )

    async def async_set_fan_mode(self, fan_mode: str) -> None:
        """Set the fan speed."""
        await self._unit.async_command((DP_FAN, HA_TO_FAN[fan_mode]))

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Set the setpoint, and the mode if one is given along with it."""
        if (hvac_mode := kwargs.get(ATTR_HVAC_MODE)) is not None:
            await self.async_set_hvac_mode(hvac_mode)
        if (temperature := kwargs.get(ATTR_TEMPERATURE)) is not None:
            await self._unit.async_command(
                (DP_SETPOINT, round(temperature)), debounce=SETPOINT_DEBOUNCE_SECONDS
            )

    async def async_turn_on(self) -> None:
        """Switch on in whatever mode the unit was last in."""
        await self._unit.async_command((DP_POWER, 1))

    async def async_turn_off(self) -> None:
        """Switch off."""
        await self._unit.async_command((DP_POWER, 0))


class VrvFault(_UnitEntity, BinarySensorEntity):
    """On while the unit reports a Fault Code."""

    _attr_translation_key = "vrv_fault"
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, unit: IndoorUnit) -> None:
        super().__init__(unit, "fault")

    @property
    def is_on(self) -> bool | None:
        """All zero bytes means no fault."""
        raw = self._unit.value(DP_FAULT)
        return None if raw is None else any(raw)


class VrvFaultCode(_UnitEntity, SensorEntity):
    """The Fault Code as reported: hexadecimal, untranslated, 00 when there is none."""

    _attr_translation_key = "vrv_fault_code"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, unit: IndoorUnit) -> None:
        super().__init__(unit, "fault_code")

    @property
    def native_value(self) -> str | None:
        """For example 5E."""
        raw = self._unit.value(DP_FAULT)
        return None if raw is None else raw.hex().upper()
