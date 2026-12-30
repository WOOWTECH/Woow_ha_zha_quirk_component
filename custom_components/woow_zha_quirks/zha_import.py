"""Reach ZHA's modules from a hook without importing anything in the event loop.

The hooks (knob_rebind, relay_resync, scene_activate, presence_defaults, quirk_heal,
orphan_sweep) need ``homeassistant.components.zha.helpers`` and a few other ZHA modules,
but the manifest deliberately does not declare ``zha`` (see
docs/adr/0005-config-entry-setup.md), so a hook can run before ZHA is loaded. Up to 1.4.4
each hook imported those modules inline. When ZHA was not loaded yet, that import loaded
ZHA itself -- and with it homeassistant_hardware and aiohasupervisor -- in the event loop,
and Home Assistant logged ``Detected blocking call`` WARNINGs with tracebacks.

``async_get_zha`` returns ``None`` until ZHA is in ``hass.config.components``; every
caller treats that as "not ready" and lets its own retry, trigger or backstop try again.
After that the modules are imported once, in Home Assistant's import executor (ZHA's own
setup has normally imported them already, so this is only a lookup), and cached.

The import statements below are real on purpose: they are what hassfest reports as the
accepted "Using component zha" finding that CI checks for (ADR 0005).
"""

from __future__ import annotations

from types import ModuleType
from typing import NamedTuple

from homeassistant.core import HomeAssistant

ZHA_DOMAIN = "zha"
DATA_ZHA_MODULES = "woow_zha_quirks_zha_modules"


class ZhaModules(NamedTuple):
    """The ZHA modules the hooks use."""

    helpers: ModuleType  # homeassistant.components.zha.helpers
    websocket_api: ModuleType  # homeassistant.components.zha.websocket_api
    group: ModuleType  # zha.zigbee.group


def _import_zha_modules() -> ZhaModules:
    """Import the modules. Runs in the import executor, never in the event loop."""
    from homeassistant.components.zha import helpers, websocket_api
    from zha.zigbee import group

    return ZhaModules(helpers, websocket_api, group)


async def async_get_zha(hass: HomeAssistant) -> ZhaModules | None:
    """Return the ZHA modules, or ``None`` while ZHA is not loaded.

    Never imports in the event loop. Raises ``ImportError`` if ZHA is not installed.
    """
    if ZHA_DOMAIN not in hass.config.components:
        return None
    modules: ZhaModules | None = hass.data.get(DATA_ZHA_MODULES)
    if modules is None:
        modules = await hass.async_add_import_executor_job(_import_zha_modules)
        hass.data[DATA_ZHA_MODULES] = modules
    return modules
