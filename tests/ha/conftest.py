"""Fixtures for the tests that run against a real Home Assistant.

These need `requirements-test.txt` installed. They are deliberately kept apart from
`tests/standalone/`, whose conftest stubs `homeassistant.*` into `sys.modules` at
collection time -- the two cannot share a process.
"""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

import pytest

pytest_plugins = "pytest_homeassistant_custom_component"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(hass, enable_custom_integrations):
    """Let Home Assistant find custom_components/woow_zha_quirks.

    `hass` has to be requested here as well: `enable_custom_integrations` reaches into
    `hass.data`, and without the dependency it is handed the un-awaited async generator.
    """
    yield


@pytest.fixture(autouse=True)
def no_quirk_heal(request):
    """Keep quirk_heal's minute-long wait for a ZHA gateway out of unrelated tests.

    Since 1.4.3 the heal runs as an entry background task, so block-till-done no longer
    waits on it; it is stubbed only so it does not run in tests that are not about it.
    (orphan_sweep still schedules a plain task, but its sweep has no await and finishes
    at once.) Tests marked `real_quirk_heal` get the real one.
    """
    if request.node.get_closest_marker("real_quirk_heal"):
        yield
        return
    with patch(
        "custom_components.woow_zha_quirks.quirk_heal._async_heal",
        new=AsyncMock(return_value=None),
    ):
        yield
