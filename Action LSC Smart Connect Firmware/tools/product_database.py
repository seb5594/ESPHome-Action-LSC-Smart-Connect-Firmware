#!/usr/bin/env python3
"""The database of Action smart home products, built from what the Tuya storage of the devices says.

    python product_database.py snapshot --cloudcutter DEVICES   docs/products/cloudcutter.yaml from the Cloudcutter database
    python product_database.py build                            docs/products/products.yaml, docs/products.md, docs/user_param_keys.md
    python product_database.py build --check                    fails when one of them is out of date

Three layers, in the order of how much they are trusted:

  1. docs/products/dumps.yaml       first-hand backups of devices in our hands: CONFIRMED
  2. docs/products/cloudcutter.yaml Action entries of the Tuya Cloudcutter database: probable (somebody else's device)
  3. docs/devices.json              what this project knows (device files, docs/catalog.yaml): name, kind, status

The layers are not mixed up: a product keeps one entry per source, so a value is always traceable. Where a
dump and a database entry differ, both are shown and the dump counts.

No secrets: the product key, the schema and the versions are public, the keys and IDs of the Tuya cloud and the WiFi of a
backup are never read into any of these files (docs/products/dumps.yaml says what stays out).
"""

import argparse
import ast
import collections
import json
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
from user_param_keys import ACTION, Table, devices as cloudcutter_devices  # noqa: E402

DUMPS = ROOT / "docs" / "products" / "dumps.yaml"
CLOUDCUTTER = ROOT / "docs" / "products" / "cloudcutter.yaml"
PRODUCTS = ROOT / "docs" / "products" / "products.yaml"
LEXICON = ROOT / "docs" / "products.md"
KEYS_LEXICON = ROOT / "docs" / "user_param_keys.md"
DEVICES = ROOT / "docs" / "devices.json"

CHIP_NAMES = {"bk7231n": "BK7231N", "bk7231t": "BK7231T", "bk7231s": "BK7231T", "bk7238": "BK7238", "rtlbn": "RTL8710BN",
              "rtl8720cf": "RTL8720CF", "ln882h": "LN882H"}
KINDS = {"light": "Lights", "socket": "Sockets and power strips", "siren": "Sirens", "heater": "Heaters", "other": "Other"}
HEADER = "# Written by tools/product_database.py, do not edit by hand.\n"


# --- datapoints -------------------------------------------------------------------------------------

def datapoint_text(entry):
    """A datapoint of a Tuya schema as one line: 21 enum rw [white, colour]."""
    prop = entry.get("property") or {}
    kind = prop.get("type") or entry.get("type") or "?"
    if kind == "obj":
        kind = prop.get("type", "?")
    text = f"{entry.get('id')} {kind} {entry.get('mode', '?')}"
    if "range" in prop:
        text += " [" + ", ".join(str(item) for item in prop["range"]) + "]"
    elif "min" in prop:
        text += f" {prop['min']}..{prop['max']} step {prop.get('step', 1)} scale {prop.get('scale', 0)}"
    elif "maxlen" in prop:
        text += f" maxlen {prop['maxlen']}"
    if entry.get("trigger"):
        text += f" trigger {entry['trigger']}"
    return text


def parse_schema(value):
    if isinstance(value, list):
        return value
    try:
        return ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return json.loads(value)


# --- snapshot of the Cloudcutter database ---------------------------------------------------------------

def command_snapshot(args):
    entries = []
    for path, device, configuration, _ in cloudcutter_devices(args.cloudcutter, False):
        text = device.get("name", "") + " " + device.get("manufacturer", "") + " " + path.stem
        if not ACTION.search(text):
            continue
        schemas = {}
        for schema_id, schema in (device.get("schemas") or {}).items():
            schemas[schema_id] = [datapoint_text(entry) for entry in sorted(parse_schema(schema), key=lambda e: e.get("id", 0))]
        chips = sorted({CHIP_NAMES.get(m.group(1), m.group(1)) for profile in device.get("profiles", [])
                        for m in [re.search(r"(bk7231[nts]|bk7238|rtlbn|rtl8720cf|ln882h)", profile)] if m})
        versions = sorted({m.group(1) for profile in device.get("profiles", []) for m in [re.search(r"-(\d+\.\d+\.\d+)-sdk", profile)] if m})
        article = re.match(r"(?:lsc-)?(\d{6,13})", path.stem)
        entries.append({
            "id": path.stem,
            "article": article.group(1) if article else "",
            "name": device.get("name", ""),
            "manufacturer": device.get("manufacturer", ""),
            "product_key": device.get("key", ""),
            "original_ap": device.get("ap_ssid", ""),
            "chips": chips,
            "original_firmware": versions,
            "profiles": device.get("profiles", []),
            "schemas": schemas,
            "user_param_key": {key: configuration[key] for key in sorted(configuration)},
        })
    header = ("# Action entries of the Tuya Cloudcutter database (https://github.com/tuya-cloudcutter/tuya-cloudcutter.github.io,\n"
              "# folder devices): somebody else's devices, so PROBABLE, not confirmed. The product key, the schema, the\n"
              "# hardware configuration and the firmware profiles of every entry that names LSC, Action, Battletron or Eurodomest.\n"
              "#\n" + HEADER + "# Refresh with: python tools/product_database.py snapshot --cloudcutter <database>/devices\n")
    CLOUDCUTTER.write_text(header + yaml.safe_dump({"cloudcutter": entries}, sort_keys=False, allow_unicode=True, width=200), encoding="utf-8")
    print(f"{len(entries)} entries")
    return 0


# --- merging ------------------------------------------------------------------------------------------

def brand_of(name, fallback=""):
    for brand in ("Battletron", "Eurodomest"):
        if brand.lower() in name.lower():
            return brand
    return fallback or "LSC Smart Connect"


def load():
    project = json.loads(DEVICES.read_text(encoding="utf-8"))
    dumps = yaml.safe_load(DUMPS.read_text(encoding="utf-8"))["dumps"]
    cloud = yaml.safe_load(CLOUDCUTTER.read_text(encoding="utf-8"))["cloudcutter"] if CLOUDCUTTER.exists() else []
    return project, dumps, cloud


def merge(project, dumps, cloud):
    products = collections.OrderedDict()

    def product(article, name=""):
        key = article or f"unnumbered:{name}"
        if key not in products:
            products[key] = {"article": article, "name": name, "brand": "", "kind": "", "status": "", "sources": [], "variants": []}
        return products[key]

    for device in project["devices"]:
        item = product(device["article"], device["name"])
        item.update(name=device["name"], names=device.get("names", {}), kind=device["kind"], status=device["status"],
                    brand=brand_of(device["name"]), image=device.get("image", ""), project_file=device["file"],
                    module=device.get("module", ""), chip=device["chip"], since=device.get("since", ""),
                    aliases=device.get("aliases", []), note=device.get("note", ""), features=device.get("features", []))
        item["sources"].append("project")
    for device in project["undocumented"]:
        item = product(device["id"], device["name"])
        item.update(name=item["name"] or device["name"], kind=device["kind"], brand=brand_of(device["name"]),
                    status=item["status"] or "no device file", chip=device.get("chip", ""), note=device.get("note", ""))
        item["sources"].append("catalog")

    for dump in dumps:
        item = product(dump.get("article", ""), dump["name"] + (f" (generation {dump['gen']})" if dump.get("gen") else ""))
        if not item["name"]:
            item["name"] = dump["name"]
        item["brand"] = item["brand"] or dump.get("brand", "")
        variant = {k: v for k, v in dump.items() if k not in ("article", "name", "brand")}
        variant.update(source="dump", confidence="confirmed")
        item["variants"].append(variant)
        item["sources"].append("dump")

    for entry in cloud:
        item = product(entry["article"], entry["name"])
        if not item["name"]:
            item["name"] = entry["name"]
            item["brand"] = brand_of(entry["name"], entry["manufacturer"])
        variant = {"label": entry["name"], "source": "cloudcutter", "confidence": "probable", "chip": " / ".join(entry["chips"]),
                   "module": entry["user_param_key"].get("module", ""), "product_key": entry["product_key"],
                   "schema_id": ", ".join(entry["schemas"]), "original_firmware": entry["original_firmware"],
                   "user_param_key": entry["user_param_key"], "original_ap": entry["original_ap"],
                   "datapoints": [line for lines in entry["schemas"].values() for line in lines]}
        item["variants"].append(variant)
        if "cloudcutter" not in item["sources"]:
            item["sources"].append("cloudcutter")

    def order(item):
        article = item["article"]
        return (list(KINDS).index(item["kind"]) if item["kind"] in KINDS else 9, article == "", article)

    return [item for item in sorted(products.values(), key=order)]


# --- the lexicon ---------------------------------------------------------------------------------------

def pin_rows(table, upk):
    rows = []
    for key, value in upk.items():
        entry = table.lookup(key)
        if entry and entry["use"] == "pin" and entry["kind"] == "pin" and str(value).lstrip("-").isdigit():
            level = upk.get(key[:-4] + "_lv") if key.endswith("_pin") else None
            rows.append((int(value), entry.get("role", "?"), key, "" if level is None else ("high" if str(level) == "1" else "low")))
    return sorted(rows)


def variant_markdown(table, variant):
    out = []
    confidence = variant["confidence"]
    label = variant.get("label") or variant.get("source")
    origin = {"openbeken": " from the OpenBeken project"}.get(variant.get("origin", ""), "")
    out.append(f"**{'First-hand dump' + origin if variant['source'] == 'dump' else 'Cloudcutter database'}** ({confidence})" +
               (f", {label}" if variant["source"] == "cloudcutter" else ""))
    facts = []
    for title, key in (("Chip", "chip"), ("Module", "module"), ("Product key", "product_key"), ("Firmware key", "firmware_key"), ("Factory product", "factory_product"),
                       ("Schema", "schema_id"), ("Original hotspot", "original_ap")):
        if variant.get(key):
            facts.append(f"{title}: `{variant[key]}`" if key in ("product_key", "firmware_key", "factory_product", "schema_id") else f"{title}: {variant[key]}")
    versions = variant.get("versions") or {}
    if versions:
        text = ", ".join(f"{name} {value}" for name, value in versions.items() if name != "mcu")
        for mcu in versions.get("mcu", []):
            text += f", sub-MCU type {mcu['type']} version {mcu['version']}"
        facts.append("Versions: " + text)
    if variant.get("original_firmware"):
        facts.append("Original firmware: " + ", ".join(variant["original_firmware"]))
    if variant.get("tuya_mcu"):
        facts.append(f"Tuya MCU at {variant['tuya_mcu'].get('baud')} baud")
    if "wifi_set_up" in variant:
        facts.append("WiFi of the original firmware: " + ("was set up" if variant["wifi_set_up"] else "never set up"))
    out.append("")
    out.extend(f"- {fact}" for fact in facts)

    upk = variant.get("user_param_key")
    if upk:
        pins = pin_rows(table, upk)
        if pins:
            out += ["", "| Pin | Role | Key | Active |", "|---|---|---|---|"]
            out += [f"| P{number} | {role} | `{key}` | {level} |" for number, role, key, level in pins]
        interesting = [k for k in ("category", "cmod", "dmod", "LedNum", "totallen", "colororder", "pwmhz", "module", "Jsonver", "jv")
                       if k in upk]
        if interesting:
            out += ["", "Configuration: " + ", ".join(f"`{k}` = {upk[k]}" for k in interesting)]
        out += ["", "<details><summary>All keys of the configuration</summary>", "", "```"]
        out += [f"{key}: {value}" for key, value in upk.items()]
        out += ["```", "", "</details>"]
    elif variant["source"] == "dump":
        out += ["", "No `user_param_key` in this backup: the pins are built into the firmware of the device."]
    if variant.get("datapoints"):
        out += ["", "<details><summary>Datapoints (" + str(len(variant["datapoints"])) + ")</summary>", "", "```"]
        names = variant.get("datapoint_names") or {}
        for line in variant["datapoints"]:
            number = int(line.split()[0])
            out.append(line + (f"    # {names[number]}" if number in names else ""))
        out += ["```", "", "</details>"]
    for note in variant.get("notes", []):
        out.append(f"\n> {note}")
    if variant.get("storage"):
        out.append("\nOther keys of the storage: " + ", ".join(f"`{k}`" for k in variant["storage"]))
    return out


def lexicon(table, products):
    out = ["<!-- Written by tools/product_database.py, do not edit by hand. -->", "",
           "# Lexicon of Action smart home products", "",
           "Every product of Action's smart home brands (LSC Smart Connect, Battletron, Eurodomest) that this project knows,",
           "with what its Tuya storage says: product key, schema, firmware versions, pins, datapoints. Sources, best first:",
           "", "1. **First-hand dump**: a backup of a device in our hands (confirmed)",
           "2. **Cloudcutter database**: entries of the [Tuya Cloudcutter database](https://github.com/tuya-cloudcutter/tuya-cloudcutter.github.io) (probable)",
           "3. **Project**: the device files of this firmware (`docs/devices.md` has the list with status and downloads)", "",
           "The meaning of the configuration keys is in the [lexicon of the keys](user_param_keys.md). Nothing secret is part of the",
           "database: no keys or IDs of the Tuya cloud, no WiFi network.", ""]
    counts = collections.Counter(item["kind"] or "other" for item in products)
    out.append(f"{len(products)} products: " + ", ".join(f"{counts[k]} {KINDS[k].lower()}" for k in KINDS if counts[k]) + ".")
    out.append("")
    out.append("| Article | Product | Kind | Chip | Product key | Sources |")
    out.append("|---|---|---|---|---|---|")
    for item in products:
        keys = sorted({v["product_key"] for v in item["variants"] if v.get("product_key")})
        out.append(f"| {item['article'] or '?'} | {item['name']} | {item['kind'] or '?'} | {item.get('chip', '')} | " +
                   ("<br>".join(f"`{k}`" for k in keys)) + f" | {', '.join(item['sources'])} |")
    for kind, title in KINDS.items():
        group = [item for item in products if (item["kind"] or "other") == kind]
        if not group:
            continue
        out += ["", f"## {title}", ""]
        for item in group:
            out.append(f"### {item['article'] or 'unnumbered'} - {item['name']}")
            out.append("")
            if item.get("image"):
                out.append(f"<img src=\"https://tuya-cloudcutter.github.io/images/{item['image']}\" height=\"120\" align=\"right\">\n"
                           if not item["image"].startswith("http") else f"<img src=\"{item['image']}\" height=\"120\" align=\"right\">\n")
            facts = [f"Brand: {item['brand']}"] if item["brand"] else []
            if item.get("status"):
                facts.append(f"Status in this project: {item['status']}")
            if item.get("module"):
                facts.append(f"Module: {item['module']}")
            if item.get("chip"):
                facts.append(f"Chip: {item['chip']}")
            if item.get("since"):
                facts.append(f"Known since: {item['since']}")
            if item.get("aliases"):
                facts.append("Other numbers: " + ", ".join(str(a) for a in item["aliases"]))
            if item.get("note"):
                facts.append(item["note"])
            out.extend(f"- {fact}" for fact in facts)
            if item.get("project_file"):
                out.append(f"- [Device file]({item['project_file']})")
            for variant in item["variants"]:
                out += [""] + variant_markdown(table, variant)
            out.append("")
    return "\n".join(out).rstrip() + "\n"


def keys_lexicon(table):
    out = ["<!-- Written by tools/product_database.py from lib/custom_firmware/user_param_keys.yaml, do not edit by hand. -->", "",
           "# Lexicon of the `user_param_key` keys", "",
           "The hardware configuration the original Tuya firmware keeps in the flash. How sure each meaning is: **sure** (the data leaves no",
           "doubt), **likely** (name and values fit), **unknown** (no meaning derivable). The table is",
           "`Action LSC Smart Connect Firmware/lib/custom_firmware/user_param_keys.yaml`, the findings are in [device detection](device_detection.md).", ""]
    entries = [(e.get("key") or e.get("pattern"), e, "key" in e) for e in list(table.exact.values()) + [e for _, e in table.patterns]]
    groups = collections.OrderedDict()
    for name, entry, exact in entries:
        groups.setdefault(entry["group"], []).append((name, entry, exact))
    for group, items in groups.items():
        out += [f"## {group}", "", "| Key | Kind | Use | Sure | Meaning |", "|---|---|---|---|---|"]
        for name, entry, exact in items:
            shown = f"`{name}`" if exact else f"pattern `{name}`"
            meaning = entry["meaning"] + (f" ({entry['note']})" if entry.get("note") else "")
            out.append(f"| {shown} | {entry['kind']} | {entry['use']} | {entry['confidence']} | {meaning.replace('|', '/')} |")
        out.append("")
    out += ["## Module prefix and chip", "", "| Prefix | Chip | Sure | Note |", "|---|---|---|---|"]
    out += [f"| {m['prefix']} | {m['chip']} | {m['confidence']} | {m.get('note', '')} |" for m in table.module_chips]
    return "\n".join(out) + "\n"


def command_build(args):
    table = Table()
    project, dumps, cloud = load()
    products = merge(project, dumps, cloud)
    outputs = {
        PRODUCTS: HEADER + yaml.safe_dump({"products": products}, sort_keys=False, allow_unicode=True, width=200),
        LEXICON: lexicon(table, products),
        KEYS_LEXICON: keys_lexicon(table),
    }
    stale = []
    for path, text in outputs.items():
        current = path.read_text(encoding="utf-8").replace("\r\n", "\n") if path.exists() else None
        if current != text:
            stale.append(path)
            if not args.check:
                path.write_text(text, encoding="utf-8", newline="\n")
    if args.check and stale:
        print("out of date: " + ", ".join(str(p.relative_to(ROOT)) for p in stale) + " (python tools/product_database.py build)")
        return 1
    print(f"{len(products)} products, " + ("up to date" if args.check else "written"))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    snapshot = sub.add_parser("snapshot")
    snapshot.add_argument("--cloudcutter", required=True, help="the folder devices of the Cloudcutter database")
    build = sub.add_parser("build")
    build.add_argument("--check", action="store_true")
    args = parser.parse_args()
    sys.exit({"snapshot": command_snapshot, "build": command_build}[args.command](args))


if __name__ == "__main__":
    main()
