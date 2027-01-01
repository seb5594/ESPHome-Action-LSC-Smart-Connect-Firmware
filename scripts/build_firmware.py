#!/usr/bin/env python3
"""Builds firmware with the ESPHome that is installed: to see that it compiles, and for the releases on GitHub.

    python scripts/build_firmware.py list                     every build as JSON, for the workflow
    python scripts/build_firmware.py build "starter bk7238"   compiles one; what a release needs of it goes to dist/
    python scripts/build_firmware.py archive                  dist/Action-LSC-Smart-Connect-Firmware.zip: the firmware folder
                                                              and the examples, ready to unpack into the ESPHome folder

A build is a target of validate.py. `when` says when it is worth the time: "always" for one per kind of device, "release"
for those only a release needs. A release holds the Action Smart-Home Custom Firmware and the dump firmware of every
chip. The firmware of the single devices has a repository of its own, the Collection.
"""

import argparse
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import collect_firmware
import devices
import validate

ARCHIVE = "Action-LSC-Smart-Connect-Firmware.zip"

# A firmware looks for updates in the place it came from.
RELEASES = "https://github.com/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/releases"
COLLECTION = "https://raw.githubusercontent.com/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection/main"


def release_builds():
    """-> {target: build} for everything a release holds as a file to flash."""
    return {**{f"starter {build['starter']}": build for build in devices.starter_builds()},
            **{f"dump {build['dump']}": build for build in devices.dump_builds()}}


def listing():
    extra = [target for target in release_builds() if target not in validate.COMPILE]
    return [{"name": target, "when": "always"} for target in validate.COMPILE] + [{"name": target, "when": "release"} for target in extra]


def release_settings(build):
    settings = {"device_hostname": f"lsc-{build['name']}"}
    if build["starter"]:
        settings.update(prebuilt_build=build["name"], prebuilt_manifests=COLLECTION, prebuilt_starter_manifests=f"{RELEASES}/latest/download")
    return settings


def collect(build, folder, out):
    """Copies what came out of a build to `out`, with the manifest its update entity reads."""
    tag = f"v{devices.firmware_version_base()}"
    out.mkdir(parents=True, exist_ok=True)
    for name, source in collect_firmware.collect(folder, build["file"]).items():
        (out / name).write_bytes(source.read_bytes())
    if build["manifest"]:
        md5 = hashlib.md5((out / f"{build['file']}.{collect_firmware.UPDATE_SUFFIX}").read_bytes(), usedforsecurity=False).hexdigest()
        manifest = collect_firmware.manifest(build["file"], build["title"], build["version"], build["chip"],
                                             f"{RELEASES}/download/{tag}", f"{RELEASES}/tag/{tag}", md5)
        (out / f"{build['manifest']}.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")


def compile_target(target, out):
    build = release_builds().get(target)
    with validate.build_folder(target, release_settings(build) if build else None) as folder:
        status = subprocess.run(["esphome", "compile", "ci-test.yaml"], cwd=folder).returncode
        if status == 0 and build:
            collect(build, folder / ".esphome" / "build", out)
    return status


def archive(out):
    """Only files Git knows, so nothing of a local build gets in."""
    tracked = subprocess.run(["git", "ls-files", "-z", "--", validate.FIRMWARE, "examples", "README.md", "LICENSE"],
                             cwd=validate.ROOT, capture_output=True, text=True, check=True).stdout.split("\0")
    out.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out / ARCHIVE, "w", zipfile.ZIP_DEFLATED) as file:
        for name in filter(None, tracked):
            file.write(validate.ROOT / name, name.removeprefix("examples/"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("list", "build", "archive"))
    parser.add_argument("target", nargs="?", help="what to build, a name of the list")
    parser.add_argument("--out", type=Path, default=Path("dist"), help="folder for the files of a release")
    args = parser.parse_args(argv)

    if args.command == "list":
        print(json.dumps(listing()))
    elif args.command == "archive":
        archive(args.out)
    elif args.target not in validate.targets():
        parser.error(f"no such target: {args.target}")
    else:
        return compile_target(args.target, args.out.resolve())
    return 0


if __name__ == "__main__":
    sys.exit(main())
