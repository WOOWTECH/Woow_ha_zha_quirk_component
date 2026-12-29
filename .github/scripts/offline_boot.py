#!/usr/bin/env python3
"""Boot Home Assistant offline in a container and judge its startup log.

The point is the failure 1.4.2 shipped with: a startup-time task that Home Assistant
waits on while wrapping up the start phase. HA gives such tasks 15 s, then logs

    Something is blocking Home Assistant from wrapping up the start up phase ...

and carries on, so nothing looks broken except a slower boot and that WARNING. This
script reproduces the conditions it needs -- no network, no ZHA, the integration set up
from a pre-placed config entry (the way a shipped box is) -- and reports what happened.

Stdlib only; needs docker. Two subcommands:

    run    one boot, print a JSON summary
           --mode none   integration not installed at all
           --mode off    integration in custom_components, no config entry
           --mode on     integration in custom_components plus its config entry
    check  boot `none` as the offline baseline, then `on`, and fail (exit 1) if the
           `on` boot logs any ERROR or CRITICAL line the baseline did not (numbers and
           ids masked), logs the blocking WARNING, or never shows the entry being set up.

Offline HA logs a handful of ERRORs of its own (zeroconf/ssdp/cloud need a network
interface, and default_config fails with them). Those are the baseline, not failures;
comparing against a baseline booted in the same job keeps that list from going stale.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

DOMAIN = "woow_zha_quirks"
DEFAULT_IMAGE = "ghcr.io/home-assistant/generic-x86-64-homeassistant:2026.7.2"
BLOCKING = "Something is blocking Home Assistant from wrapping up the start up phase"
STARTED_MARK = "WOOW-CI started"
# Logged by the integration's __init__ when its quirks register at import time.
IMPORTED_MARK = "WOOW ZHA Quirks:"
# Logged from async_setup_entry (light_effects runs unconditionally there, ZHA or not),
# so it proves the pre-placed entry was set up, not merely that the module was imported.
SETUP_LOGGER = f"custom_components.{DOMAIN}.light_effects"
SETUP_MARK = "dreamlight scenes as light effects"
# Levels that count as failures when the baseline does not have them.
FAIL_LEVELS = ("ERROR", "CRITICAL")

CONFIGURATION_YAML = f"""\
default_config:
# default_config itself fails offline (its cloud/ssdp/zeroconf dependencies need a network
# interface), so the two integrations the started-marker below needs are named directly.
system_log:

logger:
  default: warning
  logs:
    homeassistant.core: info
    homeassistant.bootstrap: info
    woow_ci.boot: info
    custom_components.{DOMAIN}: info

# Marks the moment HA leaves the start phase, so the boot can be timed from the log.
# Automations only attach their triggers once HA has started, so the `start` trigger
# fires right then (an event trigger on homeassistant_started would attach too late).
automation:
  - id: woow_ci_started
    alias: woow ci started
    triggers:
      - trigger: homeassistant
        event: start
    actions:
      - action: system_log.write
        data:
          logger: woow_ci.boot
          level: info
          message: "{STARTED_MARK}"
"""

# Shape copied from a core.config_entries file HA 2026.7.2 writes itself.
STORAGE_VERSION = {"version": 1, "minor_version": 5, "key": "core.config_entries"}

_ANSI = re.compile(r"\x1b\[[0-9;]*m")
# Task ids, object addresses, ports, timings... differ between two boots of the same
# config; they are masked so the baseline comparison is about the message, not the run.
_HEXISH = re.compile(
    r"\b0x[0-9a-fA-F]+\b"                       # addresses
    r"|\b(?=[0-9a-fA-F]*\d)[0-9a-fA-F]{8,}\b"   # hex ids / hashes
    r"|\b(?=[0-9A-Za-z]*\d)[0-9A-Za-z]{16,}\b"  # ULIDs and other generated ids
)
_DIGITS = re.compile(r"\d+")
_LINE = re.compile(
    r"^(?P<ts>\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3}) (?P<level>[A-Z]+) "
    r"\((?P<thread>[^)]*)\) \[(?P<logger>[^\]]*)\] (?P<msg>.*)$"
)


def _entry() -> dict:
    now = datetime.now(timezone.utc).isoformat()
    return {
        "created_at": now,
        "data": {},
        "disabled_by": None,
        "discovery_keys": {},
        "domain": DOMAIN,
        "entry_id": uuid.uuid4().hex[:26].upper(),
        "minor_version": 1,
        "modified_at": now,
        "options": {},
        "pref_disable_new_entities": False,
        "pref_disable_polling": False,
        "source": "user",
        "subentries": [],
        "title": "WOOW ZHA Quirks",
        "unique_id": None,
        "version": 1,
    }


def prepare(config: Path, mode: str, component: Path) -> None:
    config.mkdir(parents=True)
    (config / "configuration.yaml").write_text(CONFIGURATION_YAML)
    for name in ("automations.yaml", "scripts.yaml", "scenes.yaml"):
        (config / name).write_text("[]\n")
    if mode == "none":
        return
    shutil.copytree(
        component,
        config / "custom_components" / DOMAIN,
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    if mode == "on":
        storage = config / ".storage"
        storage.mkdir()
        body = dict(STORAGE_VERSION, data={"entries": [_entry()]})
        (storage / "core.config_entries").write_text(json.dumps(body, indent=2))


def parse(log: str) -> list[dict]:
    out = []
    for raw in log.splitlines():
        m = _LINE.match(_ANSI.sub("", raw).rstrip())
        if m:
            out.append(m.groupdict())
    return out


def normalise(message: str) -> str:
    """Mask the run-specific numbers in a log message (see _HEXISH)."""
    return _DIGITS.sub("N", _HEXISH.sub("H", message))


def _ts(value: str) -> datetime:
    return datetime.strptime(value, "%Y-%m-%d %H:%M:%S.%f").replace(tzinfo=timezone.utc)


def _docker(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["docker", *args], capture_output=True, text=True, check=check)


def boot(mode: str, component: Path, image: str, settle: int, timeout: int,
         workdir: Path, keep_log: Path | None) -> dict:
    config = workdir / f"config-{mode}"
    prepare(config, mode, component)
    name = f"woow-ci-boot-{mode}-{uuid.uuid4().hex[:8]}"
    uid = subprocess.run(["id", "-u"], capture_output=True, text=True).stdout.strip()
    gid = subprocess.run(["id", "-g"], capture_output=True, text=True).stdout.strip()
    _docker(
        "run", "-d", "--name", name, "--network", "none",
        "--user", f"{uid}:{gid}", "-e", "HOME=/config",
        "-v", f"{config}:/config",
        "--entrypoint", "python3", image, "-m", "homeassistant", "-c", "/config",
    )
    try:
        started_at = _docker("inspect", "-f", "{{.State.StartedAt}}", name).stdout.strip()
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            logs = _docker("logs", name, check=False)
            if STARTED_MARK in logs.stdout + logs.stderr:
                break
            if _docker("inspect", "-f", "{{.State.Running}}", name).stdout.strip() != "true":
                break
            time.sleep(1)
        # Let background work (quirk_heal's bounded 6 x 10 s gateway wait, the first
        # orphan sweep) run to its end, so an ERROR it would log lands in this boot.
        time.sleep(settle)
        _docker("stop", "-t", "30", name, check=False)
        logs = _docker("logs", name, check=False)
        log = logs.stdout + logs.stderr
    finally:
        _docker("rm", "-f", name, check=False)
    if keep_log:
        keep_log.write_text(log)

    lines = parse(log)
    starting = next((l for l in lines if l["msg"].startswith("Starting Home Assistant")), None)
    started = next((l for l in lines if STARTED_MARK in l["msg"]), None)
    init = next((l for l in lines if l["msg"].startswith("Home Assistant initialized in")), None)
    # Docker's StartedAt carries nanoseconds; datetime takes microseconds.
    container_start = datetime.fromisoformat(started_at[:26].rstrip("Z") + "+00:00")
    errors = [
        f"{l['level']} [{l['logger']}] {l['msg']}" for l in lines if l["level"] in FAIL_LEVELS
    ]
    warnings = [f"[{l['logger']}] {l['msg']}" for l in lines if l["level"] == "WARNING"]
    return {
        "mode": mode,
        "initialized_s": float(init["msg"].split()[-1].rstrip("s")) if init else None,
        "wrap_up_s": round((_ts(started["ts"]) - _ts(starting["ts"])).total_seconds(), 2)
        if started and starting else None,
        "boot_to_started_s": round((_ts(started["ts"]) - container_start).total_seconds(), 2)
        if started else None,
        "started": started is not None,
        "blocking_warning": any(BLOCKING in w for w in warnings),
        "integration_imported": any(
            l["logger"] == f"custom_components.{DOMAIN}" and IMPORTED_MARK in l["msg"]
            for l in lines
        ),
        "entry_set_up": any(
            l["logger"] == SETUP_LOGGER and SETUP_MARK in l["msg"] for l in lines
        ),
        "error_count": sum(1 for l in lines if l["level"] == "ERROR"),
        "critical_count": sum(1 for l in lines if l["level"] == "CRITICAL"),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
    }


def _args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("run", "check"):
        s = sub.add_parser(name)
        s.add_argument("--component", type=Path,
                       default=Path(__file__).resolve().parents[2] / "custom_components" / DOMAIN)
        s.add_argument("--image", default=DEFAULT_IMAGE)
        s.add_argument("--settle", type=int, default=70,
                       help="seconds to keep HA running after it has started")
        s.add_argument("--timeout", type=int, default=240,
                       help="seconds to wait for homeassistant_started")
        s.add_argument("--log-dir", type=Path, help="keep each boot's full log here")
        if name == "run":
            s.add_argument("--mode", choices=("none", "off", "on"), required=True)
    return p.parse_args()


def main() -> int:
    args = _args()
    if args.log_dir:
        args.log_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="woow-ci-boot-", dir=args.log_dir) as tmp:
        work = Path(tmp)

        def one(mode: str) -> dict:
            log = args.log_dir / f"boot-{mode}.log" if args.log_dir else None
            return boot(mode, args.component.resolve(), args.image, args.settle,
                        args.timeout, work, log)

        if args.cmd == "run":
            print(json.dumps(one(args.mode), indent=2, ensure_ascii=False))
            return 0

        base, on = one("none"), one("on")

    baseline = {normalise(e) for e in base["errors"]}
    new_errors = sorted({e for e in on["errors"] if normalise(e) not in baseline})
    summary = {k: v for k, v in on.items() if k not in ("errors", "warnings")}
    summary["baseline"] = {k: v for k, v in base.items() if k not in ("errors", "warnings")}
    summary["new_errors"] = new_errors
    print(json.dumps(summary, indent=2, ensure_ascii=False))

    failures = []
    if not base["started"] or not on["started"]:
        failures.append("Home Assistant never reached homeassistant_started")
    if not on["integration_imported"]:
        failures.append(f"{DOMAIN} was never imported")
    if not on["entry_set_up"]:
        failures.append(f"{DOMAIN} was not set up from the pre-placed config entry")
    if on["blocking_warning"]:
        failures.append(f"startup was blocked: '{BLOCKING}'")
    for err in new_errors:
        failures.append(f"ERROR not in the offline baseline: {err}")
    for f in failures:
        print(f"::error::{f}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
