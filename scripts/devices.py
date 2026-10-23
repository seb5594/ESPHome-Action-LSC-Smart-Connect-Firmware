#!/usr/bin/env python3
"""Device overview of the project, read from the device files.

    python scripts/devices.py docs           update README.md, docs/devices.md and the device
                                             finder (Action LSC Smart Connect Firmware/device.yaml)
    python scripts/devices.py docs --check   only check that both are up to date (CI)
    python scripts/devices.py matrix         build list for the release firmware as JSON

What a device is, which chip and pins it has, comes from devices/**/*.yaml.
What the files can't know (WiFi module, since when the device is around, other
numbers on the label, devices without a file) comes from docs/catalog.yaml.
"""

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote

import yaml

ROOT = Path(__file__).resolve().parent.parent
FIRMWARE_DIR = ROOT / "Action LSC Smart Connect Firmware"
DEVICES_DIR = FIRMWARE_DIR / "devices"
CATALOG_FILE = ROOT / "docs" / "catalog.yaml"
README_FILE = ROOT / "README.md"
DETAILS_FILE = ROOT / "docs" / "devices.md"
HELPER_FILE = FIRMWARE_DIR / "device.yaml"

DEFAULT_BRAND = "LSC Smart Connect"
KINDS = {"light": "Lights", "socket": "Plugs and power strips", "siren": "Sirens", "other": "Other"}
CHIPS = {
    "bk7231n": "BK7231N",
    "bk7231t": "BK7231T",
    "bk7238": "BK7238",
    "rtl8710bn": "RTL8710BN",
    "ln882hki": "LN882H",
    "esp8266": "ESP8266",
}
LIGHT_TYPES = {
    "pwm/rgbww": "RGB + CCT",
    "pwm/rgbw": "RGBW",
    "pwm/rgb": "RGB",
    "pwm/cwww": "CCT",
    "tuya_mcu/light": "RGB + CCT (Tuya MCU)",
}

# Marks in README.md between which the generated parts go.
TOC_MARKS = ("<!-- toc:begin -->", "<!-- toc:end -->")
OVERVIEW_MARKS = ("<!-- devices:begin -->", "<!-- devices:end -->")
NOT_TESTED = "not tested with this project yet"


class TolerantLoader(yaml.SafeLoader):
    """Reads ESPHome YAML: !include becomes the included path, other tags their plain value."""


def _construct_tagged(loader, suffix, node):
    if suffix == "include":
        value = loader.construct_scalar(node) if isinstance(node, yaml.ScalarNode) else loader.construct_mapping(node)["file"]
        return {"!include": value}
    if isinstance(node, yaml.ScalarNode):
        return loader.construct_scalar(node)
    if isinstance(node, yaml.SequenceNode):
        return loader.construct_sequence(node)
    return loader.construct_mapping(node)


TolerantLoader.add_multi_constructor("!", _construct_tagged)


@dataclass
class Device:
    path: Path
    kind: str
    substitutions: dict
    includes: list
    header: str
    variant_names: list = field(default_factory=list)

    @property
    def incomplete(self):
        return "incomplete" in self.path.parts

    @property
    def tested(self):
        return not self.incomplete and NOT_TESTED not in " ".join(self.header.split())

    @property
    def article(self):
        raw = str(self.substitutions.get("device_product_id", "-"))
        return raw.split("[")[0].strip() or "-"

    @property
    def released(self):
        """The [MM/YY] some device files put after the article number."""
        match = re.search(r"\[(\d{2})/(\d{2,4})\]", str(self.substitutions.get("device_product_id", "")))
        if not match:
            return None
        year = match.group(2) if len(match.group(2)) == 4 else "20" + match.group(2)
        return f"{year}-{match.group(1)}"

    @property
    def name(self):
        brand = self.substitutions.get("device_product_brand", DEFAULT_BRAND)
        return f"{brand} {self.substitutions.get('device_product_name', 'Unknown Device')}"

    @property
    def relative_path(self):
        """Path from the repository root, the firmware folder included."""
        return self.path.relative_to(ROOT).as_posix()

    @property
    def short_path(self):
        """Path inside the firmware folder, as a device file includes it."""
        return self.path.relative_to(FIRMWARE_DIR).as_posix()

    @property
    def link(self):
        """relative_path for Markdown links, which break on spaces."""
        return quote(self.relative_path)

    def values(self, key):
        """All values a substitution can take, one per variant if it depends on the variant."""
        value = self.substitutions.get(key)
        if value is None:
            return []
        if isinstance(value, list):
            return [" ".join(self._resolve(str(item))[0] for item in value)] if value else []
        return self._resolve(str(value))

    def has(self, key):
        return any(value not in ("", "NONE", "[]") for value in self.values(key))

    def _resolve(self, text):
        match = re.fullmatch(r"\$\{\s*device_variants\[device_variant\]\.(\w+)\s*\}", text.strip())
        if not match:
            return [text]
        variants = self.substitutions.get("device_variants", {})
        return [str(variant.get(match.group(1), "NONE")) for variant in variants.values()]

    @property
    def chip(self):
        """The chip of the board file, all of them for devices whose variants differ in the chip."""
        chips = []
        for include in self.includes:
            match = re.search(r"boards/(.+)\.yaml", include)
            if not match:
                continue
            if "device_variants" in match.group(1):
                chips += [variant.get("chip", "?") for variant in self.substitutions.get("device_variants", {}).values()]
            else:
                chips.append(match.group(1))
        chip = " / ".join(dict.fromkeys(CHIPS.get(name, name) for name in chips))
        if any("tuya_mcu" in include for include in self.includes):
            chip += " + Tuya MCU"
        return chip

    @property
    def light_type(self):
        for include in self.includes:
            for key, label in LIGHT_TYPES.items():
                if f"light/{key}.yaml" in include:
                    return label
            if "addressable/led_strip.yaml" in include:
                driver = self.substitutions.get("device_led_driver", "beken_spi")
                if driver == "rgb_cct" and self.has("device_pin_cold_white"):
                    return "addressable RGB + white LEDs"
                if driver == "rgb_cct":
                    return "RGBIC + CCTIC"
                return "addressable"
        return None

    @property
    def features(self):
        """Short list of what the device has, in the order a buyer cares about."""
        found = []
        if self.kind == "light":
            found.append(self.light_type or "LED driver missing")
        if self.kind == "socket":
            relays = len(self.substitutions.get("device_pin_socket_relays", []))
            found.append(f"{relays} sockets" if relays > 1 else "1 socket")
            if self.has("device_pin_bl0937_cf"):
                found.append("energy monitoring")
        if self.kind == "siren":
            found.append("alarm sounds, light, melodies")
        if self.has("device_pin_microphone"):
            found.append("microphone")
        if self.has("device_pin_ir_receiver"):
            found.append("IR")
        buttons = [key for key in self.substitutions if key.startswith("device_pin_") and key.endswith("button")]
        buttons = [key for key in buttons if self.has(key)]
        if len(buttons) > 1:
            found.append(f"{len(buttons)} buttons")
        elif buttons:
            found.append("button")
        if self.variant_names:
            found.append(f"{len(self.variant_names)} variants")
        return found


def load_yaml(path):
    with open(path, encoding="utf-8") as handle:
        return yaml.load(handle, Loader=TolerantLoader) or {}


def header_of(path):
    """The comment block at the top of a file, without the # marks."""
    lines = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("#"):
            break
        lines.append(line.lstrip("#").strip())
    return "\n".join(lines).strip()


def read_device(path):
    data = load_yaml(path)
    packages = data.get("packages", {}) or {}
    includes = [str(value["!include"]) for value in packages.values() if isinstance(value, dict) and "!include" in value]
    substitutions = {}

    # A device that is another one under a new number: its own values win.
    for include in includes:
        if include.endswith(".yaml") and "lib/" not in include:
            parent = read_device((path.parent / include).resolve())
            substitutions.update(parent.substitutions)
            includes = parent.includes + includes
    substitutions.update(data.get("substitutions", {}) or {})

    relative = path.relative_to(DEVICES_DIR).parts
    kind = relative[1] if relative[0] == "incomplete" else relative[0]
    variants = substitutions.get("device_variants", {})
    return Device(path, kind if kind in KINDS else "other", substitutions, includes, header_of(path), list(variants))


def read_devices():
    devices = [read_device(path) for path in sorted(DEVICES_DIR.rglob("*.yaml"))]
    return sorted(devices, key=lambda device: (list(KINDS).index(device.kind), device.incomplete, device.name, device.article))


def read_catalog():
    catalog = load_yaml(CATALOG_FILE)
    return {str(key): value for key, value in (catalog.get("devices") or {}).items()}, catalog.get("undocumented") or []


def since_of(device, info):
    return device.released or str(info.get("since", "")) or "-"


def status_of(device):
    if device.incomplete:
        return "◐"
    return "✓" if device.tested else "○"


def article_cell(device, info, link_prefix=""):
    cell = f"[{device.article}]({link_prefix}{device.link})"
    aliases = info.get("aliases")
    if aliases:
        cell += "<br><sub>" + ", ".join(str(alias) for alias in aliases) + "</sub>"
    return cell


def overview(devices, catalog, undocumented):
    """The device tables of README.md."""
    out = [
        "✓ runs on the author's devices · ○ written from the research of others, not tested with this project yet:"
        " tell us how it goes · ◐ unfinished. Small numbers under the article: other numbers on the box or label.",
        "",
    ]
    for kind, title in KINDS.items():
        rows = [device for device in devices if device.kind == kind]
        if not rows:
            continue
        out += [f"**{title}**", "", "| Article | Device | Chip | Module | Since | What it has | |", "|---|---|---|---|---|---|---|"]
        for device in rows:
            info = catalog.get(device.article, {})
            features = ", ".join(device.features)
            if info.get("note"):
                features += f" - {info['note']}"
            out.append(
                f"| {article_cell(device, info)} | {device.name} | {info.get('chip', device.chip)} | {info.get('module', '-')} "
                f"| {since_of(device, info)} | {features} | {status_of(device)} |"
            )
        out.append("")

    out += [
        "<details>",
        f"  <summary><b>Known devices without a device file ({len(undocumented)})</b></summary>",
        "",
        "Found in teardowns, Tasmota templates and device pages, not written for this project yet. A source with",
        "pins is half the work, see [Adding a device](docs/adding_a_device.md).",
        "",
        "| Article | Device | Chip | Module | Since | Source |",
        "|---|---|---|---|---|---|",
    ]
    for entry in sorted(undocumented, key=lambda item: (list(KINDS).index(item.get("kind", "other")), str(item.get("name")))):
        article = str(entry.get("id", "-"))
        if entry.get("aliases"):
            article += "<br><sub>" + ", ".join(str(alias) for alias in entry["aliases"]) + "</sub>"
        name = entry["name"] + (f" - {entry['note']}" if entry.get("note") else "")
        source = entry.get("source", "")
        host = re.sub(r"^https?://(www\.)?([^/]+).*$", r"\2", source)
        out.append(
            f"| {article} | {name} | {entry.get('chip', '-')} | {entry.get('module', '-')} "
            f"| {entry.get('since', '-')} | [{host}]({source}) |"
        )
    out += ["", "</details>"]
    return "\n".join(out)


def details(devices, catalog):
    """docs/devices.md: everything about every device, the pins folded away."""
    out = [
        "# Devices",
        "",
        "Generated by `python scripts/devices.py docs` from the device files and [catalog.yaml](catalog.yaml), do",
        "not edit by hand. The overview is in the [README](../README.md#find-your-device).",
        "",
    ]
    for kind, title in KINDS.items():
        rows = [device for device in devices if device.kind == kind]
        if not rows:
            continue
        out += [f"## {title}", ""]
        for device in rows:
            info = catalog.get(device.article, {})
            out += [f"### {device.article} - {device.name}", ""]
            facts = [
                ("Device file", f"[{device.short_path}](../{device.link})"),
                ("Chip", info.get("chip", device.chip)),
                ("Module", info.get("module", "-")),
                ("Since", since_of(device, info)),
                ("Other numbers", ", ".join(str(alias) for alias in info.get("aliases", [])) or "-"),
                ("What it has", ", ".join(device.features)),
                ("Status", {"◐": "unfinished", "✓": "runs on the author's devices", "○": "not tested yet"}[status_of(device)]),
                ("Researched by", device.substitutions.get("device_researched_by") or "-"),
                ("Source", device.substitutions.get("device_reference") or "-"),
            ]
            if info.get("note"):
                facts.append(("Note", info["note"].replace("](docs/", "](")))
            out += ["| | |", "|---|---|"] + [f"| {label} | {value} |" for label, value in facts] + [""]

            settings = {
                key: value
                for key, value in device.substitutions.items()
                if key.startswith(("device_pin_", "device_led_", "device_tuya_dp_")) and key != "device_variants"
            }
            if settings:
                out += ["<details>", "  <summary>Pins and settings</summary>", "", "| Substitution | Value |", "|---|---|"]
                out += [f"| `{key}` | `{json.dumps(value) if isinstance(value, list) else value}` |" for key, value in settings.items()]
                out += ["", "</details>", ""]
            if device.variant_names:
                variants = device.substitutions["device_variants"]
                columns = list(dict.fromkeys(column for variant in variants.values() for column in variant))
                out += ["<details>", f"  <summary>Variants ({', '.join(map(str, device.variant_names))})</summary>", ""]
                out += ["| `device_variant` | " + " | ".join(columns) + " |", "|---" * (len(columns) + 1) + "|"]
                out += [f"| `{name}` | " + " | ".join(str(variant.get(c, "-")) for c in columns) + " |" for name, variant in variants.items()]
                out += ["", "</details>", ""]
    return "\n".join(out).rstrip() + "\n"


HELPER_HEADER = """\
# Device finder: picks the device file by article number or name.
#
#   packages:
#     device: !include
#       file: Action LSC Smart Connect Firmware/device.yaml
#       vars: { device: Ceiling Skyscape }
#
# `device` is an article number (3224757), a part of it, or a part of the
# product name in English or German ("skyscape", "Deckenleuchte Skyscape"),
# upper or lower case alike. An article number that matches exactly wins,
# otherwise exactly one device has to match: several matches or none stop
# the build, the message names the candidates.
#
# Include it once: a second include brings a second device file, and the
# build stops with duplicate entities.
#
# The list below is written by `python scripts/devices.py docs` from the
# device files, do not edit it by hand.

"""

HELPER_BODY = """
packages:
  device: !include >-
    <%- set query = device | string | lower | trim -%>
    <%- set exact = device_index | selectattr('article', 'equalto', query) | list -%>
    <%- set found = [] -%>
    <%- for entry in device_index %><%- if query and query in entry.search %><%- do found.append(entry) %><%- endif -%><%- endfor -%>
    ${ exact[0].file if exact
       else found[0].file if found | length == 1
       else 'devices/NO DEVICE MATCHES ' ~ query ~ ', see the list in device.yaml.yaml' if not found
       else 'devices/SEVERAL DEVICES MATCH ' ~ query ~ ' - ' ~ (found | map(attribute='article') | join(', ')) ~ '.yaml' }
"""


def helper(devices, catalog):
    """Action LSC Smart Connect Firmware/device.yaml: the device finder with its list."""
    lines = ["substitutions:", "  device: \"\"", "  device_index:"]
    for device in devices:
        if device.article == "-":
            continue
        info = catalog.get(device.article, {})
        local = device.substitutions.get("device_product_names") or {}
        words = [device.article, device.name, *map(str, info.get("aliases", [])), *map(str, local.values())]
        search = " ".join(dict.fromkeys(word.lower() for word in words))
        lines.append(f"    - {{ article: \"{device.article}\", file: \"{device.short_path}\", search: \"{search}\" }}")
    return HELPER_HEADER + "\n".join(lines) + "\n" + HELPER_BODY


def table_of_contents(readme):
    """Clickable list of the ## and ### headings of README.md, outside of code blocks."""
    lines, in_code = [], False
    for line in readme.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        if in_code or not line.startswith(("## ", "### ")) or line.strip() == "## Contents":
            continue
        title = line.lstrip("#").strip()
        anchor = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
        indent = "  " if line.startswith("### ") else ""
        lines.append(f"{indent}- [{title}](#{anchor})")
    return "\n".join(lines)


def replace_between(text, marks, content):
    begin, end = marks
    pattern = re.compile(re.escape(begin) + r".*?" + re.escape(end), re.S)
    if not pattern.search(text):
        sys.exit(f"README.md misses the marks {begin} ... {end}")
    return pattern.sub(lambda _: f"{begin}\n{content}\n{end}", text)


def command_docs(check):
    devices = read_devices()
    catalog, undocumented = read_catalog()
    unknown = sorted(set(catalog) - {device.article for device in devices})
    if unknown:
        sys.exit(f"docs/catalog.yaml lists devices without a device file: {', '.join(unknown)}")

    readme = README_FILE.read_text(encoding="utf-8")
    readme = replace_between(readme, OVERVIEW_MARKS, overview(devices, catalog, undocumented))
    readme = replace_between(readme, TOC_MARKS, table_of_contents(readme))
    outputs = {README_FILE: readme, DETAILS_FILE: details(devices, catalog), HELPER_FILE: helper(devices, catalog)}

    stale = [path for path, text in outputs.items() if not path.exists() or path.read_text(encoding="utf-8") != text]
    if check:
        if stale:
            sys.exit("out of date, run `python scripts/devices.py docs`: " + ", ".join(p.relative_to(ROOT).as_posix() for p in stale))
        print("device overview is up to date")
        return
    for path in stale:
        path.write_text(outputs[path], encoding="utf-8")
        print(f"updated {path.relative_to(ROOT).as_posix()}")
    if not stale:
        print("nothing to update")


def firmware_version_base():
    text = (FIRMWARE_DIR / "lib" / "core" / "firmware.yaml").read_text(encoding="utf-8")
    return re.search(r"^  firmware_version_base: *(\S+)", text, re.M).group(1)


def board_of(device, variant):
    """The board file name (= chip id of the update manifests) of a device, per variant."""
    for include in device.includes:
        match = re.search(r"boards/(.+)\.yaml", include)
        if match and "device_variants" in match.group(1):
            return device.substitutions["device_variants"][variant]["chip"]
        if match:
            return {"ln882hki": "ln882h"}.get(match.group(1), match.group(1))
    return ""


def command_matrix():
    """Every finished device, every variant: what the release workflow builds."""
    base = firmware_version_base()
    builds = []
    for device in read_devices():
        if device.incomplete:
            continue
        build = device.substitutions.get("device_firmware_build", 1)
        for variant in device.variant_names or [None]:
            name = device.article + (f"-{variant}" if variant else "")
            builds.append({
                "device": device.relative_path,
                "variant": "" if variant is None else str(variant),
                "name": name,
                "version": f"{base}.{build}",
                "chip": board_of(device, variant),
                "title": device.name,
            })
    print(json.dumps(builds))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    docs = sub.add_parser("docs", help="update README.md and docs/devices.md")
    docs.add_argument("--check", action="store_true", help="only check, change nothing")
    sub.add_parser("matrix", help="release builds as JSON")
    args = parser.parse_args(argv)

    if args.command == "docs":
        command_docs(args.check)
    else:
        command_matrix()


if __name__ == "__main__":
    main()
