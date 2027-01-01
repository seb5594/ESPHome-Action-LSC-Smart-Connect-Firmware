#!/usr/bin/env python3
"""Checks that every firmware of this project still builds its configuration, with the ESPHome that is installed.

    python scripts/validate.py                      everything: devices, custom firmware, pin test and dump firmware
    python scripts/validate.py 3207958 starter      only the targets whose name contains one of the words
    python scripts/validate.py --write "light/3207958 - Battletron Light Bar.yaml" --out ci-test.yaml
                                                    the device file a user would write for one target, e.g. to compile it
    python scripts/validate.py --matrix             the targets worth compiling (COMPILE below) as JSON, for the workflows

A target is a file in devices/ ("light/3207958 - ....yaml"), "starter <chip>" for the Action Smart-Home Custom
Firmware, "dump <board>" for the dump firmware, or "pin-test". New device files are picked up by themselves.

A device file may ask for a newer ESPHome than the project does (its own `min_version`): it is skipped while the
installed one is older, so the check with the oldest supported ESPHome does not trip over it.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIRMWARE = "Action LSC Smart Connect Firmware"
DEVICES_DIR = ROOT / FIRMWARE / "devices"

STARTER_CHIPS = ("bk7231n", "bk7231t", "bk7238", "rtl8710bn")
DUMP_BOARDS = ("bk7231n", "bk7231t", "bk7238", "rtl8710bn", "ln882hki")

# One build per kind of device is enough to catch C++ errors in the lambdas and in the project's own components.
COMPILE = (
    "light/3207958 - Battletron Light Bar.yaml",               # addressable strip on SPI, buttons, microphone
    "light/3202086.3 - XXL LED Strip (10 m).yaml",             # RGB + CCT strip, white ICs
    "light/3202086 - XXL LED Strip (10 m).yaml",               # RGB + CCT strip, white on PWM
    "light/3200654.1 - Neon LED Strip.yaml",                   # LN882H strip driver
    "light/3017060 - Eurodomest HDMI Sync Box.yaml",           # UART strip driver, TV backlight
    "light/3225765 - Eurodomest HDMI Sync Box (2nd generation).yaml",  # TV backlight behind a Tuya MCU
    "light/3007213.2 - Ceiling Light.yaml",                    # PWM RGBCCT
    "light/3225182 - Aurora Desk Lamp.yaml",                   # PWM RGBW, sub-devices
    "light/2578539 - RGBCT Bulb.yaml",                         # BP5758D driver, BK7231T
    "light/3224757 - Ceiling Skyscape Light.yaml",             # Tuya MCU light, BK7238
    "heater/3207853 - Convector Heater 2000 W.yaml",           # Tuya MCU heater
    "socket/3211131 - Power Strip (3 Sockets + 2 USB).yaml",   # power strip with energy monitoring
    "siren/970772 - Siren.yaml",                               # siren, RTL8710BN
    "starter bk7238",                                          # device detection, universal firmware
    "dump ln882hki",                                           # flash reader, LN882H
)


def targets():
    """Every target of the project: the device files, unfinished ones included, then the firmware without a device."""
    devices = sorted(path.relative_to(DEVICES_DIR).as_posix() for path in DEVICES_DIR.rglob("*.yaml"))
    return devices + [f"starter {chip}" for chip in STARTER_CHIPS] + [f"dump {board}" for board in DUMP_BOARDS] + ["pin-test"]


def build_file(target, settings=None):
    """The YAML a user would write for a target, relative to the folder that holds the firmware folder.

    `settings` are substitutions on top of the ones every build needs.
    """
    kind, _, name = target.partition(" ")
    includes = {"starter": "lib/custom_firmware/custom_firmware.yaml", "dump": "lib/dump/dump.yaml", "pin-test": "lib/dump/pin_test.yaml"}
    extra = {"starter": {"starter_chip": name}, "dump": {"dump_board": name}}
    is_device = target.endswith(".yaml")

    path = f"devices/{target}" if is_device else includes[kind]
    substitutions = {"device_hostname": "ci-test"} if is_device else extra.get(kind, {})
    lines = ["packages:", f'  firmware: !include "{FIRMWARE}/{path}"', "substitutions:"]
    substitutions = {**substitutions, "firmware_components_source": f"{FIRMWARE}/components", **(settings or {})}
    lines += [f"  {key}: {value}" for key, value in substitutions.items()]
    if is_device:
        lines += ["wifi:", "  ssid: ci-network", "  password: ci-password"]
    return "\n".join(lines) + "\n"


def version_tuple(text):
    return tuple(int(number) for number in re.findall(r"\d+", text)[:3])


def own_min_version(target):
    """The `min_version` of a device file, None for the many that take the one of the project (lib/core/core.yaml)."""
    if not target.endswith(".yaml"):
        return None
    match = re.search(r"^\s+min_version:\s*([\d.]+)", (DEVICES_DIR / target).read_text(encoding="utf-8"), re.MULTILINE)
    return match.group(1) if match else None


def installed_version():
    output = subprocess.run(["esphome", "version"], capture_output=True, text=True, check=True).stdout
    return re.search(r"\d+\.\d+\.\d+", output).group(0)


@contextmanager
def build_folder(target, settings=None):
    """A temporary ESPHome folder with the firmware folder and the build file of a target in it, `ci-test.yaml`."""
    with tempfile.TemporaryDirectory(prefix="validate-") as folder:
        (Path(folder) / FIRMWARE).symlink_to(ROOT / FIRMWARE, target_is_directory=True)
        (Path(folder) / "ci-test.yaml").write_text(build_file(target, settings), encoding="utf-8")
        yield Path(folder)


def check(target, installed):
    """-> (result, output): "ok", "skipped" or "FAILED", and what ESPHome said when it refused the configuration."""
    needed = own_min_version(target)
    if needed and version_tuple(needed) > version_tuple(installed):
        return "skipped", f"needs ESPHome {needed}"

    with build_folder(target) as folder:
        run = subprocess.run(["esphome", "config", "ci-test.yaml"], cwd=folder, capture_output=True, text=True)
    return ("ok", "") if run.returncode == 0 else ("FAILED", problem(run.stdout, run.stderr))


def problem(stdout, stderr):
    """The part of the output that names the error: ESPHome prints it in front of the configuration it could read."""
    start = stdout.find("Failed config")
    return (stdout[start:] if start >= 0 else stdout[-2000:]).strip() + "\n" + stderr.strip()


def validate(selected, jobs):
    if shutil.which("esphome") is None:
        raise SystemExit("esphome is not installed: pip install esphome")
    installed = installed_version()
    print(f"ESPHome {installed}, {len(selected)} targets", flush=True)

    failed = 0
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for target, (result, output) in zip(selected, pool.map(lambda name: check(name, installed), selected)):
            note = f"  ({output})" if result == "skipped" else ""
            print(f"{result:8} {target}{note}", flush=True)
            if result == "FAILED":
                failed += 1
                print(output, flush=True)
    print(f"{failed} failed" if failed else "all fine")
    return 1 if failed else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("words", nargs="*", help="only targets whose name contains one of these words")
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 1, help="how many run side by side")
    parser.add_argument("--write", metavar="TARGET", help="write the build file of one target instead of checking")
    parser.add_argument("--out", default="ci-test.yaml", help="where --write puts it")
    parser.add_argument("--matrix", action="store_true", help="print the targets to compile as JSON")
    args = parser.parse_args(argv)

    if args.matrix:
        print(json.dumps(COMPILE))
        return 0
    if args.write:
        if args.write not in targets():
            parser.error(f"no such target: {args.write}")
        Path(args.out).write_text(build_file(args.write), encoding="utf-8")
        return 0

    selected = [target for target in targets() if not args.words or any(word.lower() in target.lower() for word in args.words)]
    if not selected:
        parser.error("no target matches")
    return validate(selected, args.jobs)


if __name__ == "__main__":
    sys.exit(main())
