#!/usr/bin/env python3
"""Collects what ESPHome / LibreTiny built into the files of a release, and writes the update manifest.

    python scripts/collect_firmware.py --build-dir .esphome/build/lsc-3207958 --out out \\
        --file lsc-3207958 --chip bk7231n --version 2.0.0.3 --title "LSC Battletron Light Bar" \\
        --download-url https://gitea.example/owner/repo/releases/download/devices \\
        --release-url https://gitea.example/owner/repo/releases/tag/devices

Writes out/files/ (what goes into the release) and out/manifests/ (what the
"Firmware" update entity of a device reads, kept apart from the files).

The files, by what they are for (<file> is action-lsc-smart-custom-firmware-<chip> or lsc-<build>):

  <file>.esphome-ota.uf2                  UF2 package: UART flashing with ltchiptool and
                                             updates over WiFi (web page of the device, update entity)
  <file>.app-partition-0x11000.bin           Beken: the app partition, written to flash at 0x11000
  <file>.openbeken-ota.rbl                   Beken: OTA package, for devices that run OpenBeken
  <file>.tuya-cloudcutter-ota.ug.bin         Beken: OTA package for tuya-cloudcutter
  <file>.app-partition-0xb000.bin           Realtek AmebaZ: the OTA 1 image, written at 0xB000
"""

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

# The file the update entity downloads, and what tells that a build exists.
UPDATE_SUFFIX = "esphome-ota.uf2"


def find(build_dir, pattern):
    """The first file in the build folder that matches, searched in all subfolders."""
    return next(iter(sorted(Path(build_dir).rglob(pattern))), None)


def address(path):
    """image_bk7238_app.0x011000.rbl -> 0x11000"""
    match = re.search(r"\.0x0*([0-9A-Fa-f]+)\.", path.name)
    return "0x" + match.group(1).upper() if match else None


def collect(build_dir, file):
    """-> {published name: source path} for everything this build has."""
    found = {}

    uf2 = find(build_dir, "firmware.uf2")
    if uf2 is None:
        raise SystemExit(f"no firmware.uf2 in {build_dir}")
    found[f"{file}.{UPDATE_SUFFIX}"] = uf2

    # Beken: the app partition (the .crc next to it is encrypted and not for flashing)
    partition = find(build_dir, "image_*_app.0x*.rbl")
    if partition is not None:
        found[f"{file}.app-partition-{address(partition).lower()}.bin"] = partition
    ota = find(build_dir, "image_*_app.ota.rbl")
    if ota is not None:
        found[f"{file}.openbeken-ota.rbl"] = ota
    tuya = find(build_dir, "image_*_app.ota.ug.bin")
    if tuya is not None:
        found[f"{file}.tuya-cloudcutter-ota.ug.bin"] = tuya

    # Realtek AmebaZ: OTA 1 image
    ota1 = find(build_dir, "image_ota1.0x*.bin")
    if ota1 is not None:
        found[f"{file}.app-partition-{address(ota1).lower()}.bin"] = ota1

    return found


def manifest(file, title, version, chip, download_url, release_url, md5):
    """`file` is the name of the firmware file the manifest points to (without the suffix)."""
    return {
        "name": title,
        "version": version,
        "builds": [{
            "chipFamily": chip,
            "ota": {
                # A full URL: the manifest is kept apart from the file.
                "path": f"{download_url}/{file}.{UPDATE_SUFFIX}",
                "md5": md5,
                "release_url": release_url,
            },
        }],
    }


def entry(file, title, version, chip, tag, md5):
    """What the manifest of all devices (manifest.json) holds for one device."""
    return {
        "name": title, "version": version, "chip": chip, "tag": tag,
        "file": f"{file}.{UPDATE_SUFFIX}", "md5": md5,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--build-dir", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--file", required=True, help="name without suffix, e.g. lsc-3207958")
    parser.add_argument("--manifest", help="name of the manifest without .json (default: the same as --file)")
    parser.add_argument("--tag", help="a device: the release (tag) of the device; writes its entry for manifest.json "
                                      "(entries/<--manifest>.json) instead of a manifest of its own")
    parser.add_argument("--chip", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--download-url", required=True, help="where the files will be, without the file name")
    parser.add_argument("--release-url", required=True)
    args = parser.parse_args(argv)

    out = Path(args.out)
    (out / "files").mkdir(parents=True, exist_ok=True)
    (out / "manifests").mkdir(parents=True, exist_ok=True)

    for name, source in collect(args.build_dir, args.file).items():
        shutil.copyfile(source, out / "files" / name)
        print(f"{name}  <-  {source.name}")

    md5 = hashlib.md5((out / "files" / f"{args.file}.{UPDATE_SUFFIX}").read_bytes(), usedforsecurity=False).hexdigest()
    if args.tag:
        (out / "entries").mkdir(parents=True, exist_ok=True)
        name = args.manifest or args.file
        (out / "entries" / f"{name}.json").write_text(
            json.dumps(entry(args.file, args.title, args.version, args.chip, args.tag, md5), indent=1), encoding="utf-8")
        print(f"{name}.json (entry for manifest.json)")
        return 0
    document = manifest(args.file, args.title, args.version, args.chip, args.download_url, args.release_url, md5)
    manifest_name = args.manifest or args.file
    (out / "manifests" / f"{manifest_name}.json").write_text(json.dumps(document, indent=1), encoding="utf-8")
    print(f"{manifest_name}.json (manifest)")


if __name__ == "__main__":
    sys.exit(main())
