"""binary_sensor platform: the VRV Indoor Units' fault entities. See vrv_entities.py."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .vrv_entities import VrvFault


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add one entity per Indoor Unit, now and as units are found."""
    entry.runtime_data.async_add_platform(lambda unit: async_add_entities([VrvFault(unit)]))
