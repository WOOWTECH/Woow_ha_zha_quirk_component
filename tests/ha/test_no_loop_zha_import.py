"""No hook may import ZHA in the event loop.

Up to 1.4.4 every runtime hook reached the ZHA gateway with a lazy
``from homeassistant.components.zha.helpers import get_zha_gateway`` inside its
coroutine. While ZHA is not loaded yet that statement imports ZHA itself, which pulls in
homeassistant_hardware and aiohasupervisor, in the event loop. Home Assistant then logs
``Detected blocking call`` WARNINGs with a traceback each, and the shipping checks fail on
any ``Traceback`` -- at random, because it depends on whether ZHA beat the hook.

These tests swap the ZHA modules the hooks use for stubs that record which thread
imported them, so the verdict does not depend on timing:

* ZHA not loaded: nothing is imported at all, and the hook reports "not ready" so its
  retry / backoff tries again later;
* ZHA loaded but a module not imported yet: it is imported, but not on the loop thread;
* ZHA set up and its gateway up: the hook does its normal work, as before.
"""

from __future__ import annotations

import importlib
import importlib.abc
import importlib.util
import inspect
import sys
import threading
from types import ModuleType, SimpleNamespace
from typing import Any
from unittest.mock import patch

import pytest
from homeassistant.core import HomeAssistant

from custom_components.woow_zha_quirks import (
    knob_rebind,
    orphan_sweep,
    presence_defaults,
    quirk_heal,
    relay_resync,
    scene_activate,
)
# Bound at collection time, before the autouse `no_quirk_heal` stub replaces it.
from custom_components.woow_zha_quirks.quirk_heal import _async_heal as REAL_HEAL

# Every module a hook imports lazily, and the ones they pull in on the way.
STUBBED_PACKAGES = ("homeassistant.components.zha",)
STUBBED_MODULES = (
    "homeassistant.components.zha.helpers",
    "homeassistant.components.zha.websocket_api",
    "zha.zigbee.group",
)


def _stubbed(name: str) -> bool:
    return name in STUBBED_MODULES or any(
        name == pkg or name.startswith(pkg + ".") for pkg in STUBBED_PACKAGES
    )


class _ZhaStub(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    """Serve stubs for the ZHA modules and record the thread that imported each."""

    def __init__(self, loop_thread: int) -> None:
        self.loop_thread = loop_thread
        self.imports: list[tuple[str, bool]] = []  # (module, imported on the loop thread)
        self.gateway: Any = None  # None -> get_zha_gateway raises, as ZHA does

    def find_spec(self, name, path=None, target=None):
        if not _stubbed(name):
            return None
        return importlib.util.spec_from_loader(
            name, self, is_package=name in STUBBED_PACKAGES
        )

    def create_module(self, spec):
        return None

    def exec_module(self, module: ModuleType) -> None:
        self.imports.append(
            (module.__name__, threading.get_ident() == self.loop_thread)
        )
        module.get_zha_gateway = self._get_zha_gateway
        module.ClusterBinding = lambda **kw: SimpleNamespace(**kw)
        module.GroupMemberReference = lambda **kw: SimpleNamespace(**kw)

    def _get_zha_gateway(self, _hass: HomeAssistant) -> Any:
        if self.gateway is None:
            raise ValueError("No gateway object exists")
        return self.gateway

    @property
    def on_loop(self) -> list[str]:
        return [name for name, on_loop in self.imports if on_loop]


@pytest.fixture
def zha_stub(hass: HomeAssistant):
    """Make the ZHA modules not-yet-imported, and serve stubs if anything imports them."""
    stub = _ZhaStub(threading.get_ident())  # fixtures run on the loop thread
    names = [n for n in sys.modules if _stubbed(n)]
    # An imported module is also an attribute of its parent package, and
    # `from zha.zigbee import group` would find it there: take those away as well, and
    # put them back afterwards, or the real zha.zigbee would keep pointing at a stub.
    parents: list[tuple[ModuleType, str, Any]] = []
    for name in (*STUBBED_PACKAGES, *STUBBED_MODULES):
        parent_name, _, child = name.rpartition(".")
        parent = sys.modules.get(parent_name)
        if parent is not None:
            parents.append((parent, child, parent.__dict__.get(child, _MISSING)))
    with patch.dict(sys.modules), patch.object(sys, "meta_path", [stub, *sys.meta_path]):
        for name in names:
            del sys.modules[name]
        for parent, child, _value in parents:
            parent.__dict__.pop(child, None)
        try:
            yield stub
        finally:
            for parent, child, value in parents:
                if value is _MISSING:
                    parent.__dict__.pop(child, None)
                else:
                    setattr(parent, child, value)


_MISSING = object()


def _gateway() -> SimpleNamespace:
    """A ZHA gateway that is up, with no devices paired."""
    return SimpleNamespace(
        devices={},
        coordinator_zha_device=SimpleNamespace(ieee="00:11", device=None),
        get_group=lambda _gid: None,
    )


async def _await(result: Any) -> Any:
    return await result if inspect.isawaitable(result) else result


async def _heal(hass: HomeAssistant) -> bool:
    """Run the real heal with its gateway wait cut to one attempt; True once it is done."""
    with (
        patch.object(quirk_heal, "GATEWAY_RETRY_ATTEMPTS", 1),
        patch.object(quirk_heal, "GATEWAY_RETRY_DELAY", 0),
    ):
        await REAL_HEAL(hass)
    return bool(hass.data.get(quirk_heal.DATA_HEAL_DONE))


async def _sweep(hass: HomeAssistant) -> bool:
    """Run one orphan sweep; True if it got as far as looking at the entities."""
    await orphan_sweep._async_sweep(hass)
    return orphan_sweep.DATA_SWEEP_SEEN in hass.data


# hook name -> (run it, "not ready, retry later" result, "nothing left to do" result)
HOOKS = {
    "knob_rebind": (lambda h: knob_rebind._async_rebind(h), 1, 0),
    "relay_resync": (lambda h: relay_resync._async_resync(h), -1, 0),
    "presence_defaults": (lambda h: presence_defaults._async_apply(h), 1, 0),
    "scene_activate": (
        lambda h: scene_activate._async_activate(h),
        [scene_activate._ZHA_NOT_READY],
        [],
    ),
    "orphan_sweep": (_sweep, False, True),
    "quirk_heal": (_heal, False, True),
}


@pytest.mark.real_quirk_heal
@pytest.mark.parametrize("hook", HOOKS)
async def test_zha_not_loaded_imports_nothing(
    hass: HomeAssistant, zha_stub: _ZhaStub, hook: str
) -> None:
    """Before ZHA is loaded a hook must not import it, and must ask to be retried."""
    run, not_ready, _done = HOOKS[hook]
    assert "zha" not in hass.config.components

    assert await _await(run(hass)) == not_ready
    assert zha_stub.imports == []


@pytest.mark.real_quirk_heal
@pytest.mark.parametrize("hook", HOOKS)
async def test_zha_loaded_imports_off_the_loop(
    hass: HomeAssistant, zha_stub: _ZhaStub, hook: str
) -> None:
    """Once ZHA is loaded, a module that still needs importing is imported in the executor."""
    run, not_ready, _done = HOOKS[hook]
    hass.config.components.add("zha")

    assert await _await(run(hass)) == not_ready  # gateway not up yet
    assert zha_stub.imports, "the hook never reached ZHA"
    assert zha_stub.on_loop == []


@pytest.mark.real_quirk_heal
@pytest.mark.parametrize("hook", HOOKS)
async def test_zha_up_hook_runs_as_before(
    hass: HomeAssistant, zha_stub: _ZhaStub, hook: str
) -> None:
    """With ZHA set up and its gateway up, each hook does its normal work.

    This is the state a box is in once ZHA has loaded: ZHA's own setup has imported
    every module the hooks use. Passes before and after the 1.4.5 fix alike.
    """
    run, _not_ready, done = HOOKS[hook]
    for name in STUBBED_MODULES:  # what loading ZHA does
        await hass.async_add_executor_job(importlib.import_module, name)
    zha_stub.imports.clear()
    hass.config.components.add("zha")
    zha_stub.gateway = _gateway()

    assert await _await(run(hass)) == done
    assert zha_stub.imports == []
