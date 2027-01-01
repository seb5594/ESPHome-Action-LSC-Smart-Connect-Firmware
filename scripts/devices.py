#!/usr/bin/env python3
"""Device overview of the project, read from the device files.

    python scripts/devices.py docs           update README.md, README.de.md, docs/devices.md, the device finder
                                             (Action LSC Smart Connect Firmware/device.yaml), the
                                             device list of the Action Smart-Home Custom Firmware (lib/custom_firmware/candidates.yaml)
                                             and of the flasher website (docs/devices.json)
    python scripts/devices.py docs --check   only check that they are up to date (CI)
    python scripts/devices.py matrix --starters                 the Action Smart-Home Custom Firmware of every chip (release)
    python scripts/devices.py matrix --dumps                    the dump firmware of every chip (release)
    python scripts/devices.py matrix --devices all|3207958,...  the firmware of devices (devices workflow)
    python scripts/devices.py matrix --devices missing --existing names.txt   only those without published firmware
    python scripts/devices.py matrix --changed <commit>         the devices whose file changed since <commit>

What a device is, which chip and pins it has, comes from devices/**/*.yaml.
What the files can't know (WiFi module, since when the device is around, other
numbers on the label, devices without a file) comes from docs/catalog.yaml.
"""

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote

import yaml

ROOT = Path(__file__).resolve().parent.parent
FIRMWARE_DIR = ROOT / "Action LSC Smart Connect Firmware"
DEVICES_DIR = FIRMWARE_DIR / "devices"
CATALOG_FILE = ROOT / "docs" / "catalog.yaml"
README_FILES = {"en": ROOT / "README.md", "de": ROOT / "README.de.md"}
DETAILS_FILE = ROOT / "docs" / "devices.md"
HELPER_FILE = FIRMWARE_DIR / "device.yaml"
CANDIDATES_FILE = FIRMWARE_DIR / "lib" / "custom_firmware" / "candidates.yaml"
SITE_FILE = ROOT / "docs" / "devices.json"
REPOSITORY = "https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware"

DEFAULT_BRAND = "LSC Smart Connect"
KINDS = {"light": "Lights", "socket": "Plugs and power strips", "heater": "Heaters", "siren": "Sirens", "other": "Other"}
CHIPS = {
    "bk7231n": "BK7231N",
    "bk7231t": "BK7231T",
    "bk7238": "BK7238",
    "rtl8710bn": "RTL8710BN",
    "rtl8720cf": "RTL8720CF",
    "ln882hki": "LN882H",
    "esp8266": "ESP8266",
}
LIGHT_TYPES = {
    "pwm/rgbww": "RGB + CCT",
    "pwm/rgbw": "RGBW",
    "pwm/rgb": "RGB",
    "pwm/cwww": "CCT",
    "bp5758d/rgbww": "RGB + CCT (BP5758D)",
    "tuya_mcu/light": "RGB + CCT (Tuya MCU)",
}

# Marks in the READMEs between which the generated parts go.
TOC_MARKS = ("<!-- toc:begin -->", "<!-- toc:end -->")
OVERVIEW_MARKS = ("<!-- devices:begin -->", "<!-- devices:end -->")
NOT_TESTED = "not tested with this project yet"

# ${ device_variants[device_variant].relay } or ${ device_variants[device_variant | string].relay }
VARIANT_VALUE = re.compile(r"\$\{\s*device_variants\[device_variant(?:\s*\|\s*string)?\]\.(\w+)\s*\}")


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
        match = VARIANT_VALUE.fullmatch(text.strip())
        if not match:
            return [text]
        variants = self.substitutions.get("device_variants", {})
        return [str(variant.get(match.group(1), "NONE")) for variant in variants.values()]

    def value(self, key, variant=None, default="NONE"):
        """A substitution as one build sees it: the value of its variant, lists stay lists."""
        value = self.substitutions.get(key, default)
        if isinstance(value, list):
            return [self.value_of(item, variant) for item in value]
        return self.value_of(value, variant)

    def value_of(self, value, variant):
        match = VARIANT_VALUE.fullmatch(str(value).strip())
        if not match or variant is None:
            return str(value)
        return str(self.substitutions["device_variants"][variant].get(match.group(1), "NONE"))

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

        # A strip with a driver of its own instead of led_strip.yaml (the LN882H Neon LED Strip).
        if self.has("device_pin_led_data"):
            return "addressable RGB + white LEDs" if self.has("device_pin_white") else "addressable"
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
        if self.kind == "heater":
            found.append("thermostat, heating modes, timer")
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
        return yaml.load(handle, Loader=TolerantLoader) or {}  # nosec B506 - TolerantLoader is a SafeLoader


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

    # Board and kind come from lib/device.yaml, picked by device_chip and device_type.
    if substitutions.get("device_chip") and substitutions.get("device_type"):
        picked = [f"lib/boards/{substitutions['device_chip']}.yaml", f"lib/{substitutions['device_type']}.yaml"]
        includes = picked + [include for include in includes if include not in picked and "lib/boards/" not in include]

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


# The product photos are the ones of the Tuya Cloudcutter database (images/ of its website), hotlinked, none is kept
# here. Only photos of the packaging: a catalog entry names the file with `image` once someone has looked at it.
IMAGE_URL = "https://tuya-cloudcutter.github.io/images/"


def image_url(info):
    image = info.get("image", "")
    return image if image.startswith("https://") else IMAGE_URL + image if image else ""


def article_cell(device, info, link_prefix=""):
    cell = f"[{device.article}]({link_prefix}{device.link})"
    aliases = info.get("aliases")
    if aliases:
        cell += "<br><sub>" + ", ".join(str(alias) for alias in aliases) + "</sub>"
    return cell


# --- when a device came out and until when it was sold: dates of the catalog, otherwise ESTIMATES ---------------------------------
#
# docs/catalog.yaml has `since` (first public trace) and `until` (end of the sale) where a person settled on them. For the
# rest the dates are estimated and shown with a `~`, in two steps:
#   released   Action numbers its products as they come, within one number range (25xxxxx, 30xxxxx, 32xxxxx, the old LSC model numbers
#              97xxxx): the mean of the dates of the two nearest articles that have one (variants like .2 don't count as anchors).
#   sold until released + the usual time such a product stays in the range (lights 3, plugs 3.5 years); a product that would
#              still be on sale by ASOF is shown as "on sale".
# Only the year is shown for an estimate: the numbers are not better than that. ASOF is fixed, so the pages do not change by themselves.
ASOF = 2026.8  # October 2026
LIFE_YEARS = {"light": 3.0, "socket": 3.5, "siren": 3.0, "heater": 3.0, "other": 3.0}


def date_value(text):
    """'2024-08' -> 2024.62, '~2024' -> 2024.5, anything else None."""
    match = re.fullmatch(r"~?(\d{4})(?:-(\d{2}))?", str(text or "").strip())
    if not match:
        return None
    return int(match.group(1)) + ((int(match.group(2)) - 0.5) / 12 if match.group(2) else 0.5)


def number_family(article):
    match = re.fullmatch(r"(\d{6,7})(?:\.\d+)?(?:-.*)?", str(article))
    return (int(match.group(1)) // 100000 if len(match.group(1)) == 7 else 9, int(match.group(1))) if match else None


def estimate_dates(entries):
    """entries: {article: (kind, since, until)} -> {article: (released, sold_until, how)} as shown texts."""
    anchors = {}
    for article, (kind, since, _) in entries.items():
        family = number_family(article)
        value = date_value(since)
        if family and value is not None and "." not in str(article).split("-")[0]:
            anchors.setdefault(family[0], []).append((family[1], value))
    result = {}
    for article, (kind, since, until) in entries.items():
        family = number_family(article)
        released = since if date_value(since) is not None else ""
        how = "catalog" if released else ""
        value = date_value(released)
        if value is None and family and anchors.get(family[0]):
            near = sorted(anchors[family[0]], key=lambda a: abs(a[0] - family[1]))[:2]
            value = sum(v for _, v in near) / len(near)
            released = f"~{int(value)}"
            how = "estimate from the nearest article numbers"
        if value is None:
            result[article] = ("-", "", "")
            continue
        if until:
            ended = str(until)
        else:
            end = value + LIFE_YEARS.get(kind, 3.0)
            ended = "on sale" if end >= ASOF else f"~{int(end)}"
        result[article] = (released, ended, how)
    return result


def article_order(article):
    """3202653.1 -> (3202653, 1): by the number, the variants after the product."""
    match = re.match(r"(\d+)(?:\.(\d+))?", str(article))
    return (int(match.group(1)), int(match.group(2) or 0)) if match else (10**15, 0)


def chronology(devices, catalog, undocumented):
    """Every device by article number: Action numbers its products as they come, so the order is the order of release.

    The dates: `since` (first public trace) and `until` (end of the sale) are written into docs/catalog.yaml by a person.
    docs/availability.json (tools/availability.py) adds when the product page of the Action website was first and last
    captured by the Internet Archive: a late bound for the launch and an early bound for the end of the sale.
    """
    path = ROOT / "docs" / "availability.json"
    seen = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    rows = []
    for device in devices:
        info = catalog.get(device.article, {})
        rows.append((device.article, device.name, device.kind, info.get("chip", device.chip), since_of(device, info), info,
                     status_of(device), f"[{device.article}](../{device.link})"))
    for entry in undocumented:
        rows.append((str(entry.get("id", "-")), entry["name"], entry.get("kind", "other"), entry.get("chip", "-"),
                     str(entry.get("since", "-")), entry, "no file", str(entry.get("id", "-"))))
    out = [
        "## Chronology",
        "",
        f"All {sum(1 for row in rows if article_order(row[0])[0] < 10**15)} devices with an article number, oldest first. "
        "Dates marked `~` are estimates (how: the comment above `estimate_dates` in scripts/devices.py).",
        "",
        "Action numbers its products as they come, so the article number is the order of release (the articles of one",
        "product line have close numbers). **Released**: first public trace (teardown, template, device page; `~` = estimate).",
        "**Sold until**: the end of the sale, empty while the product is still on sale or the end is not known.",
        "**Product page online** (Internet Archive): first and last capture of the page on action.com, a late bound for the",
        "launch and an early bound for the end of the sale; `-` = never captured. Evidence, not a date.",
        "",
        "| Article | Device | Kind | Chip | Released | Sold until | Product page online | Status |",
        "|---|---|---|---|---|---|---|---|",
    ]
    dates = all_dates(devices, catalog, undocumented)
    for article, name, kind, chip, since, info, status, cell in sorted(rows, key=lambda row: article_order(row[0])):
        if article_order(article)[0] >= 10**15:
            continue
        base = re.match(r"\d+", str(article))
        archive = seen.get(base.group(0) if base else "", {})
        online = f"{archive['first']} to {archive['last']}" if archive.get("first") else "-"
        released, sold_until, _ = dates.get(article, (since, "", ""))
        out.append(f"| {cell} | {name} | {kind} | {chip} | {released} | {sold_until} | {online} | {status} |")
    return "\n".join(out)


def all_dates(devices, catalog, undocumented):
    entries = {d.article: (d.kind, since_of(d, catalog.get(d.article, {})), catalog.get(d.article, {}).get("until", "")) for d in devices}
    for entry in undocumented:
        entries.setdefault(str(entry.get("id")), (entry.get("kind", "other"), str(entry.get("since", "")), entry.get("until", "")))
    return estimate_dates(entries)


# The words of the overview, one README per language.
OVERVIEW_TEXT = {
    "en": {
        "legend": "✓ runs on the author's devices · ○ written from the research of others, not tried with this project yet"
                  " (tell us how it goes) · ◐ unfinished. Small numbers: other numbers on the box or the label.",
        "columns": ("Article", "Device", "Chip", "What it has", ""),
        "kinds": KINDS,
    },
    "de": {
        "legend": "✓ läuft auf den Geräten des Autors · ○ nach der Vorarbeit anderer geschrieben, mit diesem Projekt noch nicht"
                  " ausprobiert (Rückmeldung willkommen) · ◐ unfertig. Kleine Nummern: weitere Nummern auf Karton oder Typenschild.",
        "columns": ("Artikel", "Gerät", "Chip", ""),
        "kinds": {"light": "Lampen und LED-Streifen", "socket": "Steckdosen und Steckdosenleisten", "heater": "Heizgeräte",
                  "siren": "Sirenen", "other": "Sonstige"},
    },
}


def local_name(device, language):
    """The name of a device in a language, the English one when the device file has no other."""
    name = (device.substitutions.get("device_product_names") or {}).get(language)
    return f"{device.substitutions.get('device_product_brand', DEFAULT_BRAND)} {name}" if name else device.name


def overview(devices, catalog, language="en"):
    """The device tables of a README. What a device has is in the English one only: the words come from the device files."""
    text = OVERVIEW_TEXT[language]
    out = [text["legend"], ""]
    for kind, title in text["kinds"].items():
        rows = [device for device in devices if device.kind == kind]
        if not rows:
            continue
        out += [f"**{title}**", "", "| " + " | ".join(text["columns"]) + " |", "|" + "---|" * len(text["columns"])]
        for device in rows:
            info = catalog.get(device.article, {})
            cells = [article_cell(device, info), local_name(device, language), info.get("chip", device.chip)]
            if language == "en":
                cells.append(", ".join(device.features))
            out.append("| " + " | ".join([*cells, status_of(device)]) + " |")
        out.append("")
    return "\n".join(out).rstrip()


def without_a_file(undocumented):
    """The part of docs/devices.md with the devices nobody has written a file for yet."""
    out = [
        "## Known devices without a device file",
        "",
        f"{len(undocumented)} devices from teardowns, Tasmota templates and device pages, not written for this project yet. A source with",
        "pins is half the work, see [Adding a device](adding_a_device.md).",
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
    return "\n".join(out)


def details(devices, catalog, undocumented):
    """docs/devices.md: everything about every device, the pins folded away, then the ones without a file and all by age."""
    dates = all_dates(devices, catalog, undocumented)
    out = [
        "# Devices",
        "",
        "Generated by `python scripts/devices.py docs` from the device files and [catalog.yaml](catalog.yaml), do",
        "not edit by hand. The short list is in the [README](../README.md#supported-devices).",
        "",
        "Contents: " + " · ".join(f"[{title}](#{anchor(title)})" for title in [
            *(title for kind, title in KINDS.items() if any(device.kind == kind for device in devices)),
            "Known devices without a device file", "Chronology"]),
        "",
        "Photos of the boxes: [Tuya Cloudcutter database](https://tuya-cloudcutter.github.io/).",
        "",
    ]
    for kind, title in KINDS.items():
        rows = [device for device in devices if device.kind == kind]
        if not rows:
            continue
        out += [f"## {title}", ""]
        for device in rows:
            info = catalog.get(device.article, {})
            released, sold_until, _ = dates.get(device.article, (since_of(device, info), "", ""))
            out += [f"### {device.article} - {device.name}", ""]
            if image_url(info):
                out += [f'<img src="{image_url(info)}" alt="{device.name}" width="240">', ""]
            facts = [
                ("Device file", f"[{device.short_path}](../{device.link})"),
                ("Chip", info.get("chip", device.chip)),
                ("Module", info.get("module", "-")),
                ("Released", released),
                ("Sold until", sold_until or "-"),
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
    out += [without_a_file(undocumented), "", chronology(devices, catalog, undocumented)]
    return "\n".join(out).rstrip() + "\n"


HELPER_HEADER = """\
# Device finder: picks the device file by article number or name.
#
#   packages:
#     lsc: !include Action LSC Smart Connect Firmware/device.yaml
#   substitutions:
#     device_identifier: Ceiling Skyscape
#     device_hostname: lsc-ceiling-skyscape-light
#
# `device_identifier` is an article number (3224757), a part of it, or a part
# of the product name in English or German ("skyscape", "Deckenleuchte
# Skyscape"), upper or lower case alike. (`device` is the same, and can be
# given as `vars: { device: ... }` of the include as before.) An article number that matches exactly wins,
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
    <%- set query = (device_identifier if device_identifier else device) | string | lower | trim -%>
    <%- set exact = device_index | selectattr('article', 'equalto', query) | list -%>
    <%- set found = [] -%>
    <%- for entry in device_index %><%- if query and query in entry.search %><%- do found.append(entry) %><%- endif -%><%- endfor -%>
    ${ exact[0].file if exact
       else found[0].file if found | length == 1
       else 'devices/device_identifier IS EMPTY - set it under substitutions, see the list in device.yaml' if not query
       else 'devices/NO DEVICE MATCHES ' ~ query ~ ', see the list in device.yaml' if not found
       else 'devices/SEVERAL DEVICES MATCH ' ~ query ~ ' - ' ~ (found | map(attribute='article') | join(', ')) ~ '.yaml' }
"""


def helper(devices, catalog):
    """Action LSC Smart Connect Firmware/device.yaml: the device finder with its list."""
    lines = ["substitutions:", "  device_identifier: \"\"", "  device: \"\"", "  device_index:"]
    for device in devices:
        if device.article == "-":
            continue
        info = catalog.get(device.article, {})
        local = device.substitutions.get("device_product_names") or {}
        words = [device.article, device.name, *map(str, info.get("aliases", [])), *map(str, local.values())]
        search = " ".join(dict.fromkeys(word.lower() for word in words))
        lines.append(f"    - {{ article: \"{device.article}\", file: \"{device.short_path}\", search: \"{search}\" }}")
    return HELPER_HEADER + "\n".join(lines) + "\n" + HELPER_BODY


def anchor(title):
    """The anchor GitHub and Gitea give a heading."""
    return re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")


def table_of_contents(readme):
    """Clickable list of the ## headings of a README, outside of code blocks."""
    lines, in_code = [], False
    for line in readme.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        if not in_code and line.startswith("## "):
            title = line.lstrip("#").strip()
            lines.append(f"[{title}](#{anchor(title)})")
    return " · ".join(lines)


def replace_between(text, marks, content):
    begin, end = marks
    pattern = re.compile(re.escape(begin) + r".*?" + re.escape(end), re.S)
    if not pattern.search(text):
        sys.exit(f"a README misses the marks {begin} ... {end}")
    return pattern.sub(lambda _: f"{begin}\n{content}\n{end}", text)


def site_devices(devices, catalog, undocumented):
    """docs/devices.json: what the flasher website shows and flashes (Action-LSC-Smart-Flasher-Website)."""
    builds = {}
    for device, variant, name in release_builds(devices):
        builds.setdefault(device.path, []).append({"build": name, "chip": board_of(device, variant), "variant": variant})
    entries = []
    dates = all_dates(devices, catalog, undocumented)
    for device in devices:
        info = catalog.get(device.article, {})
        local = device.substitutions.get("device_product_names") or {}
        entries.append({
            "article": device.article,
            "name": device.name,
            "names": {language: f"{device.substitutions.get('device_product_brand', DEFAULT_BRAND)} {text}"
                      for language, text in local.items()},
            "kind": device.kind,
            "chip": info.get("chip", device.chip),
            "module": info.get("module", ""),
            "since": since_of(device, info),
            "released": dates.get(device.article, ("", "", ""))[0],
            "sold_until": dates.get(device.article, ("", "", ""))[1],
            "aliases": [str(alias) for alias in info.get("aliases", [])],
            "image": image_url(info),
            "features": device.features,
            "note": re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", info.get("note", "")),
            "status": {"◐": "unfinished", "✓": "tested", "○": "untested"}[status_of(device)],
            "file": f"{REPOSITORY}/src/branch/main/{device.link}",
            "builds": builds.get(device.path, []),
        })
    others = [
        {key: str(entry[key]) for key in ("id", "kind", "name", "chip", "source") if key in entry}
        for entry in undocumented
    ]
    data = {"starters": STARTER_CHIPS, "devices": entries, "undocumented": others}
    return json.dumps(data, ensure_ascii=False, indent=1) + "\n"


def command_docs(check):
    devices = read_devices()
    catalog, undocumented = read_catalog()
    unknown = sorted(set(catalog) - {device.article for device in devices})
    if unknown:
        sys.exit(f"docs/catalog.yaml lists devices without a device file: {', '.join(unknown)}")

    readmes = {}
    for language, path in README_FILES.items():
        readme = replace_between(path.read_text(encoding="utf-8"), OVERVIEW_MARKS, overview(devices, catalog, language))
        readmes[path] = replace_between(readme, TOC_MARKS, table_of_contents(readme))
    outputs = {
        **readmes,
        DETAILS_FILE: details(devices, catalog, undocumented),
        HELPER_FILE: helper(devices, catalog),
        CANDIDATES_FILE: candidates(devices),
        SITE_FILE: site_devices(devices, catalog, undocumented),
    }

    stale = [path for path, text in outputs.items() if not path.exists() or path.read_text(encoding="utf-8") != text]
    if check:
        if stale:
            sys.exit("out of date, run `python scripts/devices.py docs`: " + ", ".join(p.relative_to(ROOT).as_posix() for p in stale))
        print("device overview is up to date")
        return
    for path in stale:
        path.parent.mkdir(parents=True, exist_ok=True)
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


NO_RELEASE_CHIPS = {"esp8266", "rtl8720cf"}


def release_builds(devices):
    """Every finished device, every variant: (device, variant, build name) of what the release workflow builds."""
    for device in devices:
        if device.incomplete:
            continue
        for variant in device.variant_names or [None]:
            # Not in the release pipeline: an ESP8266 has no LibreTiny uf2, and the update manifests and the Action
            # Smart-Home Custom Firmware know no RTL8720CF yet. Such devices are built by hand with esphome.
            if board_of(device, variant) in NO_RELEASE_CHIPS:
                continue
            yield device, variant, device.article + (f"-{variant}" if variant else "")


# The chips that get an Action Smart-Home Custom Firmware: those with ready-made firmware that
# release_update can install.
STARTER_CHIPS = ["bk7231n", "bk7231t", "bk7238", "rtl8710bn"]

# The dump firmware (lib/dump/dump.yaml) for the general diagnosis of a device: chip -> board file in lib/boards.
# It reads the Tuya configuration out of the flash and logs it; every release carries one per chip family.
DUMP_BOARDS = {"bk7238": "bk7238", "bk7231n": "bk7231n", "bk7231t": "bk7231t", "rtl8710bn": "rtl8710bn", "ln882h": "ln882hki"}
DUMP_FILE = "tuya-dump-firmware-{chip}"


# What the Action Smart-Home Custom Firmware of a chip is called: action-lsc-smart-custom-firmware-<chip>.
# The firmware of a device lives in its own release (tag <build>-<product name>) and is called
# <chip>-<build>-action-<product name>-esphome-firmware-<version>-by-seb5594,
# e.g. bk7231n-3207958-action-lsc-battletron-light-bar-esphome-firmware-2.0.1.2-by-seb5594. The
# devices find theirs in manifest.json (one entry per build), nothing else.
STARTER_FILE = "action-lsc-smart-custom-firmware-{chip}"
DEVICE_FILE = "{chip}-{name}-action-{product}-esphome-firmware-{version}-by-seb5594"


def product_slug(title):
    """LSC Smart Connect Power Strip (3 Sockets + 2 USB) -> lsc-smart-connect-power-strip-3-sockets-2-usb"""
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def changed_files(base):
    """The files that differ between the commit `base` and the working tree."""
    result = subprocess.run(
        ["git", "diff", "--name-only", base, "HEAD", "--", str(DEVICES_DIR.relative_to(ROOT))],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    return {line.strip() for line in result.stdout.splitlines() if line.strip()}


def dump_builds():
    """The dump firmware of every chip."""
    return [{
        "device": "", "variant": "", "starter": "", "dump": board, "name": f"dump-{chip}",
        "file": DUMP_FILE.format(chip=chip), "manifest": "", "tag": "",
        "version": f"{firmware_version_base()}.1", "chip": chip, "title": f"Dump {chip.upper()}",
    } for chip, board in DUMP_BOARDS.items()]


def starter_builds():
    """The Action Smart-Home Custom Firmware of every chip."""
    return [{
        "device": "", "variant": "", "starter": chip, "dump": "", "name": f"starter-{chip}",
        "file": STARTER_FILE.format(chip=chip), "manifest": STARTER_FILE.format(chip=chip), "tag": "",
        "version": f"{firmware_version_base()}.1", "chip": chip, "title": f"Action Smart-Home Custom Firmware {CHIPS[chip]}",
    } for chip in STARTER_CHIPS]


def command_matrix(starters=False, devices=None, changed=None, existing=None, limit=0, dumps=False):
    """Builds as JSON, for the matrix of a workflow.

    starters   the Action Smart-Home Custom Firmware of every chip (what a release builds)
    dumps      the dump firmware of every chip (a release builds it too, first: it is what reads the configuration)
    devices    "all", "missing", or build names (3207958, 2578685-wb2s) separated by commas
    changed    a commit: the devices whose device file differs from it
    limit      at most this many devices (0: no limit), to spread a long list over several runs
    existing   a file with the build names that manifest.json already holds, one per line:
               "missing" leaves out the devices that are in it
    """
    base = firmware_version_base()
    builds = (dump_builds() if dumps else []) + (starter_builds() if starters else [])
    missing = devices == "missing"
    wanted = None if devices in (None, "", "all", "missing") else {name.strip() for name in devices.split(",") if name.strip()}
    files = changed_files(changed) if changed else None
    present = set()
    if missing:
        if not existing:
            raise SystemExit("--devices missing needs --existing, the list of the devices already published")
        present = {line.strip() for line in Path(existing).read_text(encoding="utf-8").splitlines() if line.strip()}
    if devices or changed:
        for device, variant, name in release_builds(read_devices()):
            if wanted is not None and name not in wanted and device.article not in wanted:
                continue
            if files is not None and device.relative_path not in files:
                continue
            build = device.substitutions.get("device_firmware_build", 1)
            chip = board_of(device, variant)
            if missing and name in present:
                continue
            builds.append({
                "device": device.relative_path,
                "variant": "" if variant is None else str(variant),
                "starter": "",
                "dump": "",
                "name": name,
                "file": DEVICE_FILE.format(chip=chip, name=name, product=product_slug(device.name), version=f"{base}.{build}"),
                "manifest": name,
                # One release per device: <article>-<product name>, e.g. 3207958-lsc-battletron-light-bar
                "tag": f"{name}-{product_slug(device.name)}",
                "version": f"{base}.{build}",
                "chip": chip,
                "title": device.name,
            })
    if limit:
        builds = [build for build in builds if build["starter"] or build["dump"]] + [build for build in builds if not (build["starter"] or build["dump"])][:limit]
    print(json.dumps(builds))


# What a pin does on a device, by the substitution that names it. The Action Smart-Home Custom
# firmware compares these roles with the pins of the Tuya configuration.
PIN_ROLES = {
    "device_pin_socket_relays": "relay",
    "device_pin_socket_leds": "led",
    "device_pin_status_led": "status_led",
    "device_pin_button": "button",
    "device_pin_power_button": "button",
    "device_pin_mode_button": "button",
    "device_pin_music_button": "button",
    "device_pin_pair_button": "button",
    "device_pin_mode_switch": "button",
    "device_pin_red": "red",
    "device_pin_green": "green",
    "device_pin_blue": "blue",
    "device_pin_cold_white": "cold",
    "device_pin_warm_white": "warm",
    "device_pin_white": "white",
    "device_pin_bl0937_sel": "sel",
    "device_pin_bl0937_cf": "cf",
    "device_pin_bl0937_cf1": "cf1",
    "device_pin_ir_receiver": "ir",
    "device_pin_microphone": "mic",
    "device_pin_power_supply": "power",
    "device_pin_led_clock": "clock",
    "device_pin_clock": "clock",  # LED driver on two wires (lib/light/bp5758d)
    "device_pin_data": "data",
    "device_pin_led_data": "data",  # LED strip with a driver of its own (LN882H Neon LED Strip)
    "device_pin_buzzer": "buzzer",
    "device_pin_siren_light": "light",
}

# Datapoints of the Tuya MCU light (lib/light/tuya_mcu/light.yaml), with its defaults.
TUYA_MCU_DATAPOINTS = {
    "device_tuya_dp_switch": 20,
    "device_tuya_dp_work_mode": None,
    "device_tuya_dp_brightness": 22,
    "device_tuya_dp_color_temperature": 23,
    "device_tuya_dp_color": 24,
    "device_tuya_dp_scene": None,
    "device_tuya_dp_colour_channel": None,
    "device_tuya_dp_white_channel": None,
}

# Datapoints of the Tuya MCU heater (lib/heater/tuya_mcu_heater.yaml), with its defaults.
TUYA_MCU_HEATER_DATAPOINTS = {
    "device_tuya_dp_switch": 1,
    "device_tuya_dp_target_temperature": 2,
    "device_tuya_dp_current_temperature": 3,
    "device_tuya_dp_heating_mode": 4,
    "device_tuya_dp_eco": 5,
    "device_tuya_dp_child_lock": 6,
    "device_tuya_dp_timer": 19,
}


def pin_number(name):
    """P08, PA05, GPIO4 -> 8, 5, 4. None for NONE and the like."""
    match = re.fullmatch(r"(?:P|PA|GPIO)0*(\d+)", str(name).strip().strip('"'))
    return int(match.group(1)) if match else None


def hardware_of(device, variant):
    """Pins by role and Tuya MCU datapoints of one build."""
    pins = {}
    for key, role in PIN_ROLES.items():
        values = device.value(key, variant)
        for value in values if isinstance(values, list) else [values]:
            number = pin_number(value)
            if number is not None:
                pins.setdefault(role, []).append(number)

    # The data line of addressable LED strips: SPI (P16) or a UART.
    if any("addressable/led_strip.yaml" in include for include in device.includes):
        driver = device.value("device_led_driver", variant, "beken_spi")
        key, default = ("device_led_uart_tx_pin", "P0") if driver == "uart" else ("device_led_pin", "P16")
        pins.setdefault("data", []).append(pin_number(device.value(key, variant, default)))

    datapoints = []
    heater = any("heater/tuya_mcu_heater.yaml" in include for include in device.includes)
    if any("tuya_mcu" in include for include in device.includes):
        for key, default in (TUYA_MCU_HEATER_DATAPOINTS if heater else TUYA_MCU_DATAPOINTS).items():
            value = device.value(key, variant, default)
            if str(value).isdigit():
                datapoints.append(int(value))
    return pins, sorted(set(datapoints))


CANDIDATES_HEADER = """\
# The release builds and their hardware, for the device detection of the
# Action Smart-Home Custom Firmware (components/device_detect). Kind of device, pins by role,
# the datapoints a Tuya MCU reports, the LEDs of an addressable strip, the
# name shown in the device list.
#
# Written by `python scripts/devices.py docs` from the device files, do not
# edit it by hand.

"""


# The kinds the device detection asks about (components/device_detect, enum class Kind); the rest are "other".
DETECTION_KINDS = ("light", "socket", "siren", "other")


def candidates(devices):
    """lib/custom_firmware/candidates.yaml: every release build with its pins."""
    lines = []
    for device, variant, name in release_builds(devices):
        pins, datapoints = hardware_of(device, variant)
        roles = ", ".join(f"{role}: [{', '.join(map(str, numbers))}]" for role, numbers in pins.items())
        title = device.name.removeprefix(DEFAULT_BRAND + " ")
        kind = device.kind if device.kind in DETECTION_KINDS else "other"
        entry = (
            f'- {{ build: "{name}", chip: {board_of(device, variant)}, kind: {kind}, name: "{name} {title}", '
            f"pins: {{ {roles} }}"
        )
        if datapoints:
            entry += f", tuya_mcu: [{', '.join(map(str, datapoints))}]"
        led_count = str(device.value("device_led_count", variant, ""))
        if any("addressable/led_strip.yaml" in include for include in device.includes) and led_count.isdigit():
            entry += f", leds: {led_count}"
        lines.append(entry + " }")
    return CANDIDATES_HEADER + "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    docs = sub.add_parser("docs", help="update README.md and docs/devices.md")
    docs.add_argument("--check", action="store_true", help="only check, change nothing")
    matrix = sub.add_parser("matrix", help="builds as JSON")
    matrix.add_argument("--starters", action="store_true", help="the Action Smart-Home Custom Firmware of every chip")
    matrix.add_argument("--dumps", action="store_true", help="the dump firmware of every chip")
    matrix.add_argument("--devices", help="all, missing, or build names separated by commas")
    matrix.add_argument("--changed", help="devices whose file differs from this commit")
    matrix.add_argument("--limit", type=int, default=0, help="at most this many devices")
    matrix.add_argument("--existing", help="file with the build names already in manifest.json (for --devices missing)")
    args = parser.parse_args(argv)

    if args.command == "docs":
        command_docs(args.check)
    else:
        command_matrix(args.starters, args.devices, args.changed, args.existing, args.limit, args.dumps)


if __name__ == "__main__":
    main()
