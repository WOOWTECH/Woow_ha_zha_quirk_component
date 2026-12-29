"""The Tuya Spell must leave as ONE Read Attributes request (issue #10).

zigpy's read_attributes() sends at most 5 attributes per request and the spell has 6.
Split in two it does nothing, silently: every read succeeds, and commanding one gang
goes on switching the relays of all of them. The device cannot tell us, so this does.

Whether a firmware honours the spell is not testable here; that was settled on hardware.
"""

from __future__ import annotations

import asyncio
import importlib.util
import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

pytest.importorskip("zhaquirks", reason="needs zha-quirks (requirements-test.txt)")
pytest.importorskip("zha", reason="needs zha (requirements-test.txt)")

import zigpy.types as t  # noqa: E402
from zha.quirks import DEVICE_REGISTRY  # noqa: E402
from zigpy.device import Device  # noqa: E402
from zigpy.zcl import foundation  # noqa: E402

QUIRKS = (
    Path(__file__).resolve().parent.parent.parent
    / "custom_components"
    / "woow_zha_quirks"
    / "quirks"
)
SPELL = [0x0004, 0x0000, 0x0001, 0x0005, 0x0007, 0xFFFE]

for _name in (
    "ts0002_switch_TZ3000_denobasq",
    "ts0003_switch_TZ3000_ip6y7jj0",
    "ts0003_switch_TZ3000_e5iaacsp",
):
    _spec = importlib.util.spec_from_file_location(
        f"_spell_{_name}", QUIRKS / f"{_name}.py"
    )
    _module = importlib.util.module_from_spec(_spec)
    sys.modules[_spec.name] = _module
    _spec.loader.exec_module(_module)


@pytest.mark.parametrize(
    ("manufacturer", "model", "gangs"),
    [
        ("_TZ3000_denobasq", "TS0002", 2),
        ("_TZ3000_vnzfigh4", "TS0002", 2),
        ("_TZ3000_zbzxnuaq", "TS0002", 2),
        ("_TZ3000_ip6y7jj0", "TS0003", 3),
        ("_TZ3000_dqf2oiyz", "TS0013", 3),
        ("_TZ3000_e5iaacsp", "TS0003", 3),
    ],
)
def test_configuring_casts_the_spell_in_one_request(manufacturer, model, gangs):
    device = Device(MagicMock(), t.EUI64.convert("00:11:22:33:44:55:66:77"), 0x1234)
    device.manufacturer = manufacturer
    device.model = model
    for endpoint_id in range(1, gangs + 1):
        endpoint = device.add_endpoint(endpoint_id)
        endpoint.profile_id = 0x0104
        endpoint.device_type = 0x0100
        for cluster_id in (0x0000, 0x0003, 0x0004, 0x0005, 0x0006):
            endpoint.add_input_cluster(cluster_id)

    quirked = DEVICE_REGISTRY.resolve(device)
    requests = []

    async def record(attributes, *args, **kwargs):
        requests.append([int(attribute) for attribute in attributes])
        return [
            [
                foundation.ReadAttributeRecord(
                    attribute, foundation.Status.UNSUPPORTED_ATTRIBUTE
                )
                for attribute in attributes
            ]
        ]

    # Below both read_attributes() and read_attributes_raw(): one call is one request.
    quirked.endpoints[1].basic._read_attributes = record

    # What ZHA awaits on join and on Reconfigure.
    asyncio.run(quirked.apply_custom_configuration())

    assert requests == [SPELL]
