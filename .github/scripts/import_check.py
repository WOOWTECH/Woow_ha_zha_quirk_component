#!/usr/bin/env python3
"""Import every module of the integration against the pinned Home Assistant.

`python -m compileall` only proves the files parse. This goes one step further: each
runtime module must import, and every quirk under quirks/ must register. The package
swallows a failing quirk import (it logs and carries on, so one bad quirk cannot stop
Home Assistant from starting), which is right on a customer box and wrong in CI -- so
any ERROR logged while importing fails the check here, as does a quirk count that does
not match the number of quirk files.

Run from the repository root with requirements-test.txt installed.
"""

from __future__ import annotations

import importlib
import logging
import pkgutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = "custom_components.woow_zha_quirks"


class _Collect(logging.Handler):
    def __init__(self) -> None:
        super().__init__(logging.ERROR)
        self.records: list[logging.LogRecord] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.records.append(record)


def main() -> int:
    sys.path.insert(0, str(ROOT))
    errors = _Collect()
    logging.getLogger().addHandler(errors)
    logging.getLogger().setLevel(logging.INFO)

    failures: list[str] = []
    pkg = importlib.import_module(PACKAGE)
    pkg_dir = Path(pkg.__file__).parent

    for info in pkgutil.iter_modules([str(pkg_dir)]):
        if info.ispkg:
            continue
        name = f"{PACKAGE}.{info.name}"
        try:
            importlib.import_module(name)
        except Exception as exc:  # noqa: BLE001 - report every module, not the first
            failures.append(f"{name}: {type(exc).__name__}: {exc}")

    quirk_files = sorted(
        p.stem for p in (pkg_dir / "quirks").glob("*.py") if p.stem != "__init__"
    )
    loaded = sorted(
        m.rsplit(".", 1)[1] for m in sys.modules if m.startswith("woow_zha_quirks.quirks.")
    )
    missing = sorted(set(quirk_files) - set(loaded))
    if not pkg._QUIRKS_LOADED:
        failures.append("import-time quirk registration did not complete")
    for name in missing:
        failures.append(f"quirk did not load: quirks/{name}.py")
    for rec in errors.records:
        failures.append(f"ERROR logged by {rec.name}: {rec.getMessage()}")

    # A quirk that raises is still left in sys.modules by the loader, so `missing` only
    # catches a quirk that was never picked up; a failing one shows as a logged ERROR.
    print(f"{len(quirk_files)} quirk files, {len(missing)} not picked up, "
          f"{len(errors.records)} ERROR(s) logged while importing")
    for f in failures:
        print(f"::error::{f}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
