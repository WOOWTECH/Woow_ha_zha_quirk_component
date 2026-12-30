"""WO_50802_5 (_TZE200_fwowfefu): decoding, commands, and the query after a Silent Boot.

After a power cycle the module sends its MCU version and nothing else, so without a
query Home Assistant keeps the state from before the cut. All frames below were captured
from the real module.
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
from zhaquirks.tuya import PowerOnState  # noqa: E402
from zigpy.device import Device  # noqa: E402

QUIRK = (
    Path(__file__).resolve().parent.parent.parent
    / "custom_components"
    / "woow_zha_quirks"
    / "quirks"
    / "ts0601_switch_TZE200_fwowfefu.py"
)
_spec = importlib.util.spec_from_file_location("_fwowfefu_under_test", QUIRK)
_module = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = _module
_spec.loader.exec_module(_module)

BOOT = "09 7b 11 00 03 40"
SET_DATA, QUERY_DATA = 0x00, 0x03


class Module:
    """The quirked device, with what it sends to the radio recorded."""

    def __init__(self) -> None:
        device = Device(
            MagicMock(), t.EUI64.convert("00:11:22:33:44:55:66:77"), 0x1234
        )
        device.application.get_sequence = MagicMock(return_value=1)
        device.manufacturer = "_TZE200_fwowfefu"
        device.model = "TS0601"
        endpoint = device.add_endpoint(1)
        endpoint.profile_id = 0x0104
        endpoint.device_type = 0x0051
        for cluster_id in (0x0000, 0x0004, 0x0005, 0xEF00):
            endpoint.add_input_cluster(cluster_id)

        quirked = DEVICE_REGISTRY.resolve(device)
        self.cluster = quirked.endpoints[1].in_clusters[0xEF00]
        self.sent: list[bytes] = []

        async def request(*_args, **kwargs):
            self.sent.append(kwargs["data"])

        quirked.request = request

    def receive(self, frame: str) -> None:
        self.cluster.handle_message(*self.cluster.deserialize(bytes.fromhex(frame)))

    def commands(self) -> list[tuple[int, bytes]]:
        """(command id, payload) of the cluster commands sent, without ZCL acks."""
        return [(data[2], data[3:]) for data in self.sent if data[0] & 0b11 == 1]


async def _settle() -> None:
    for _ in range(5):
        await asyncio.sleep(0)


def test_reports_set_only_their_own_attribute():
    async def run():
        module = Module()
        module.receive("09 7c 02 00 03 01 01 00 01 01")
        module.receive("09 7d 02 00 04 02 01 00 01 00")
        module.receive("09 7e 02 00 05 0e 04 00 01 02")
        module.receive("09 7f 02 00 06 13 03 00 08 41 41 41 42 41 41 41 42")
        assert module.cluster.get("on_off_1") == 1
        assert module.cluster.get("on_off_2") == 0
        assert module.cluster.get("power_on_state") == PowerOnState.LastState

    asyncio.run(run())


def test_boot_triggers_one_query():
    async def run():
        module = Module()
        module.receive(BOOT)
        await _settle()
        assert module.commands() == [(QUERY_DATA, b"")]

    asyncio.run(run())


def test_a_report_does_not_trigger_a_query():
    async def run():
        module = Module()
        module.receive("09 7c 02 00 03 01 01 00 01 01")
        await _settle()
        assert module.commands() == []

    asyncio.run(run())


@pytest.mark.parametrize(
    ("only_cache", "expected"), [(False, [(QUERY_DATA, b"")]), (True, [])]
)
def test_only_a_real_read_queries(only_cache, expected):
    """ZHA reads with only_cache=False when it polls mains devices at startup."""

    async def run():
        module = Module()
        await module.cluster.read_attributes(
            ["on_off_1", "on_off_2"], allow_cache=True, only_cache=only_cache
        )
        assert module.commands() == expected

    asyncio.run(run())


@pytest.mark.parametrize(
    ("attribute", "value", "datapoint"),
    [
        ("on_off_1", 1, "01 01 00 01 01"),
        ("on_off_2", 0, "02 01 00 01 00"),
        ("power_on_state", PowerOnState.LastState, "0e 04 00 01 02"),
    ],
)
def test_write_sends_only_its_own_dp(attribute, value, datapoint):
    async def run():
        module = Module()
        await module.cluster.write_attributes({attribute: value})
        await _settle()
        # The first two payload bytes are the status and Tuya's own sequence number.
        assert [(cmd, payload[2:]) for cmd, payload in module.commands()] == [
            (SET_DATA, bytes.fromhex(datapoint))
        ]

    asyncio.run(run())
