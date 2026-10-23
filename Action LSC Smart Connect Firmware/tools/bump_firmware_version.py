#!/usr/bin/env python3
"""Count `firmware_version_base` in lib/core/firmware.yaml up, so every build gets a new number.

    firmware_version_base: 2.0.0   ->   2.0.1

The version of a firmware is baked in while ESPHome reads the YAML, long before
PlatformIO starts building. So the number is raised AFTER a firmware was built
successfully, and the next build picks up the new one:

    build #1  ->  firmware 2.0.0, file says 2.0.1 afterwards
    build #2  ->  firmware 2.0.1, file says 2.0.2 afterwards

Nothing happens if the build fails, or if nothing had to be built again.

Two ways to use it:

1. As a build step. Add tools/auto_version_bump.yaml to your device file, it
   hands this file to PlatformIO as an extra script and tells it where the
   project is (see that file for the setup).

2. On the command line, e.g. to prepare a release:

       python tools/bump_firmware_version.py                 # 2.0.0 -> 2.0.1
       python tools/bump_firmware_version.py --part minor    # 2.0.1 -> 2.1.0
       python tools/bump_firmware_version.py --dry-run

Only the standard library is used.
"""

import argparse
import os
import re
import sys
import tempfile
from pathlib import Path

# The line that holds the version, e.g. `  firmware_version_base: 2.0.0`.
# Quotes around the number and a trailing comment are kept as they are.
VERSION_LINE = re.compile(
    r"^(?P<prefix>[ \t]*firmware_version_base:[ \t]*)"
    r"(?P<quote>[\"']?)(?P<version>\d+\.\d+\.\d+)(?P=quote)"
    r"(?P<suffix>[ \t]*(?:#[^\r\n]*)?)(?=\r?$)",
    re.MULTILINE,
)

PARTS = ("major", "minor", "patch")

# Environment variables, mainly for the build step.
ENV_PROJECT_DIR = "LSC_PROJECT_DIR"

# Where the version lives, relative to the project folder.
VERSION_FILE = Path("lib") / "core" / "firmware.yaml"
ENV_SKIP = "LSC_SKIP_VERSION_BUMP"


class VersionFileError(Exception):
    """The version line could not be found or changed."""


def bump_version(version, part="patch"):
    """Return `version` with its `part` counted up, lower parts reset to zero."""
    if part not in PARTS:
        raise ValueError(f"part must be one of {', '.join(PARTS)}, not {part!r}")

    numbers = version.split(".")
    if len(numbers) != 3 or not all(number.isdigit() for number in numbers):
        raise ValueError(f"expected a version like 2.1.0, got {version!r}")

    major, minor, patch = (int(number) for number in numbers)
    if part == "major":
        major, minor, patch = major + 1, 0, 0
    elif part == "minor":
        minor, patch = minor + 1, 0
    else:
        patch += 1

    return f"{major}.{minor}.{patch}"


def bump_file(path, part="patch", dry_run=False):
    """Count the version in the YAML file `path` up. Returns (old, new)."""
    path = Path(path)

    # newline="" keeps Windows line endings as they are.
    with open(path, encoding="utf-8", newline="") as handle:
        text = handle.read()

    matches = list(VERSION_LINE.finditer(text))
    if len(matches) != 1:
        raise VersionFileError(
            f"expected exactly one 'firmware_version_base: x.y.z' line in {path}, found {len(matches)}"
        )

    match = matches[0]
    old = match.group("version")
    new = bump_version(old, part)
    if dry_run:
        return old, new

    quote = match.group("quote")
    replacement = f"{match.group('prefix')}{quote}{new}{quote}{match.group('suffix')}"
    updated = text[: match.start()] + replacement + text[match.end() :]

    # Write to a temporary file first, a build that is aborted halfway through
    # must not leave a truncated version file behind.
    handle, temporary_name = tempfile.mkstemp(dir=path.parent, prefix=path.name, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="") as temporary:
            temporary.write(updated)
        os.replace(temporary_name, path)
    except BaseException:
        if os.path.exists(temporary_name):
            os.unlink(temporary_name)
        raise

    return old, new


def locate_version_file(environ=None):
    """Find lib/core/firmware.yaml of this project during a build, or return None.

    PlatformIO runs the script from the build folder, far away from the
    project, and an extra script does not know where it is stored. So the
    project has to be named: LSC_PROJECT_DIR is its absolute path.
    """
    environ = os.environ if environ is None else environ

    configured = environ.get(ENV_PROJECT_DIR, "").strip()
    if not configured:
        return None

    version_file = Path(configured) / VERSION_FILE
    return version_file if version_file.is_file() else None


def bump_after_build(environ=None):
    """The build step. Never raises: a firmware that was built is not worth failing over."""
    environ = os.environ if environ is None else environ

    if environ.get(ENV_SKIP):
        print(f"[version bump] skipped, {ENV_SKIP} is set")
        return

    version_file = locate_version_file(environ)
    if version_file is None:
        print(
            f"[version bump] skipped, {VERSION_FILE} not found. {ENV_PROJECT_DIR} must be the absolute path "
            f"of the \"Action LSC Smart Connect Firmware\" folder (tools/auto_version_bump.yaml sets it), it is: "
            f"{environ.get(ENV_PROJECT_DIR) or 'not set'}"
        )
        return

    try:
        old, new = bump_file(version_file)
    except (OSError, ValueError, VersionFileError) as error:
        print(f"[version bump] failed: {error}")
        return

    print(f"[version bump] firmware_version_base {old} -> {new} in {version_file}")


def register_build_step(env):
    """Hook into PlatformIO: run after the firmware file was linked successfully."""

    def after_link(source, target, env):
        bump_after_build()

    env.AddPostAction("$PROGPATH", after_link)


def main(argv=None):
    parser = argparse.ArgumentParser(description=f"Count firmware_version_base in {VERSION_FILE} up.")
    parser.add_argument(
        "--file",
        type=Path,
        default=Path(__file__).resolve().parent.parent / VERSION_FILE,
        help=f"YAML file with the version (default: {VERSION_FILE} of this project)",
    )
    parser.add_argument("--part", choices=PARTS, default="patch", help="which part to count up (default: patch)")
    parser.add_argument("--dry-run", action="store_true", help="only show the new version, change nothing")
    arguments = parser.parse_args(argv)

    try:
        old, new = bump_file(arguments.file, arguments.part, arguments.dry_run)
    except (OSError, VersionFileError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    print(f"firmware_version_base {old} -> {new}{' (dry run)' if arguments.dry_run else ''}")
    return 0


# PlatformIO executes this file as an extra script and provides `Import`. Anywhere
# else (command line, tests) the name does not exist and nothing is registered.
if "Import" in globals():
    Import("env")  # noqa: F821
    register_build_step(env)  # noqa: F821
elif __name__ == "__main__":
    sys.exit(main())
