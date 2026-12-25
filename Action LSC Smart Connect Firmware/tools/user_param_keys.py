#!/usr/bin/env python3
"""The lookup table of the user_param_key keys (lib/custom_firmware/user_param_keys.yaml) and what can be checked with it.

    python user_param_keys.py check                      the table itself (patterns, duplicates, fields)
    python user_param_keys.py explain '{Jsonver:1.0.0,module:CB2S,...}'
                                                         every key of a configuration, with its meaning
    python user_param_keys.py explain --file upk.txt
    python user_param_keys.py coverage --db DEVICES      keys of the Cloudcutter database the table does not know
    python user_param_keys.py chips --db DEVICES         module prefix -> chip, against the database

DEVICES is the folder `devices` of the Tuya Cloudcutter database
(https://github.com/tuya-cloudcutter/tuya-cloudcutter.github.io), its profiles
are read for the keys and for the chip of the module. `--action` limits
coverage and chips to the devices of Action (LSC Smart Connect, Battletron, Eurodomest).
"""

import argparse
import collections
import json
import re
import sys
from pathlib import Path

import yaml

TABLE = Path(__file__).resolve().parent.parent / "lib" / "custom_firmware" / "user_param_keys.yaml"
ACTION = re.compile(r"lsc|action|battletron|eurodomest", re.I)
CONFIDENCE = ("sure", "likely", "guess", "unknown")
KINDS = ("pin", "level", "number", "enum", "flag", "text", "list", "object")
USES = ("identify", "pin", "tuning", "datapoint", "ignore")
CHIP = re.compile(r"(bk7231n|bk7231t|bk7231s|bk7238|rtlbn|rtl8720cf|ln882h)")


class Table:
    def __init__(self, path=TABLE):
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        self.exact = {}
        self.patterns = []
        self.problems = []
        for entry in data["keys"]:
            for field in ("group", "kind", "use", "confidence", "meaning"):
                if field not in entry:
                    self.problems.append(f"{entry.get('key') or entry.get('pattern')}: no {field}")
            if entry.get("confidence") not in CONFIDENCE:
                self.problems.append(f"{entry.get('key') or entry.get('pattern')}: confidence {entry.get('confidence')}")
            if entry.get("kind") not in KINDS:
                self.problems.append(f"{entry.get('key') or entry.get('pattern')}: kind {entry.get('kind')}")
            if entry.get("use") not in USES:
                self.problems.append(f"{entry.get('key') or entry.get('pattern')}: use {entry.get('use')}")
            if "key" in entry:
                if entry["key"] in self.exact:
                    self.problems.append(f"{entry['key']}: twice")
                self.exact[entry["key"]] = entry
            elif "pattern" in entry:
                try:
                    self.patterns.append((re.compile(entry["pattern"]), entry))
                except re.error as error:
                    self.problems.append(f"{entry['pattern']}: {error}")
            else:
                self.problems.append(f"entry without key or pattern: {entry}")
        self.module_chips = sorted(data.get("module_chips", []), key=lambda e: -len(e["prefix"]))

    def lookup(self, key):
        if key in self.exact:
            return self.exact[key]
        for pattern, entry in self.patterns:
            if pattern.search(key):
                return entry
        return None

    def chip_of(self, module):
        for entry in self.module_chips:
            if module.upper().startswith(entry["prefix"]):
                return entry["chip"]
        return None


def parse_upk(text):
    """{Jsonver:1.0.0,module:CB2S,...} (unquoted, as the flash keeps it) or plain JSON -> dict."""
    text = text.strip()
    try:
        return json.loads(text)
    except ValueError:
        pass
    body = text.strip("{}")
    values, depth, start = {}, 0, 0
    parts = []
    for index, char in enumerate(body):
        if char in "[{":
            depth += 1
        elif char in "]}":
            depth -= 1
        elif char == "," and depth == 0:
            parts.append(body[start:index])
            start = index + 1
    parts.append(body[start:])
    for part in parts:
        if ":" in part:
            key, value = part.split(":", 1)
            values[key.strip().strip('"')] = value.strip().strip('"')
    return values


def devices(folder, only_action):
    for path in sorted(Path(folder).glob("*.json")):
        device = json.loads(path.read_text(encoding="utf-8"))
        configuration = device.get("device_configuration") or {}
        if not configuration:
            continue
        action = bool(ACTION.search(device.get("name", "") + " " + device.get("manufacturer", "")))
        if only_action and not action:
            continue
        yield path, device, configuration, action


def command_check(table, args):
    for problem in table.problems:
        print("PROBLEM", problem)
    kinds = collections.Counter(entry["confidence"] for entry in list(table.exact.values()) + [e for _, e in table.patterns])
    print(f"{len(table.exact)} keys, {len(table.patterns)} patterns, confidence: " + ", ".join(f"{k} {kinds[k]}" for k in CONFIDENCE))
    return 1 if table.problems else 0


def command_explain(table, args):
    text = Path(args.file).read_text(encoding="utf-8") if args.file else args.upk
    values = parse_upk(text)
    unknown = []
    for key, value in values.items():
        entry = table.lookup(key)
        if entry is None:
            unknown.append(key)
            print(f"{key:24} {str(value)[:30]:30} ?  not in the table")
        else:
            print(f"{key:24} {str(value)[:30]:30} {entry['confidence'][0]}  [{entry['use']}] {entry['meaning']}")
    module = values.get("module")
    if module:
        print(f"\nModule {module}: chip {table.chip_of(module) or 'unknown'}")
    print(f"{len(values)} keys, {len(unknown)} not in the table")
    return 0


def command_coverage(table, args):
    count = collections.Counter()
    action = collections.Counter()
    examples = {}
    total = 0
    for _, _, configuration, is_action in devices(args.db, args.action):
        total += 1
        for key, value in configuration.items():
            if table.lookup(key) is None:
                count[key] += 1
                action[key] += is_action
                examples.setdefault(key, str(value)[:40])
    print(f"{total} devices, {len(count)} keys the table does not know")
    for key, number in count.most_common():
        print(f"  {key:28} {number:4} ({action[key]} Action)  e.g. {examples[key]}")
    return 0


def command_chips(table, args):
    seen = collections.defaultdict(collections.Counter)
    for _, device, configuration, _ in devices(args.db, args.action):
        module = str(configuration.get("module", ""))
        for profile in device.get("profiles", []):
            chip = CHIP.search(str(profile))
            if module and chip:
                seen[module][chip.group(1)] += 1
    wrong = 0
    for module, chips in sorted(seen.items()):
        expected = table.chip_of(module)
        same = {"bk7231s": "bk7231t"}
        ok = expected is not None and {same.get(chip, chip) for chip in chips} == {expected}
        wrong += not ok
        print(f"{'ok ' if ok else 'XX '} {module:12} {dict(chips)}  table: {expected}")
    print(f"{len(seen)} modules, {wrong} where the table disagrees")
    return 0


# --- the class of a device, from the combination of its keys ----------------------------------------------------------

COLOUR_MODES = {"c": "one colour", "cw": "cold + warm white", "rgb": "RGB", "rgbc": "RGB + cold white", "rgbcw": "RGB + cold + warm white"}


def has(values, *patterns):
    return any(re.fullmatch(pattern, key) for key in values for pattern in patterns)


def classify(values):
    """The kind of device a user_param_key describes, as (class, details). Deterministic: the same keys, the same answer.

    class     light | switch | sensor | cover | unknown
    details   what the combination says: driver, channels, extras. Every line names the keys it comes from.
    """
    details = []
    relays = sorted({k for k in values if re.fullmatch(r"rl[0-9]+_pin|rlypin|relay_pin|rl_on[0-9]_pin", k)})
    colour = str(values.get("cmod", "")) or ""
    light_keys = has(values, r"category", r"cmod", r"[rgbcw]_pin", r"iicscl", r"mosi", r"LedNum|lednum", r"dmod")
    if light_keys and not relays:
        kind = "light"
        category = str(values.get("category", ""))
        if category.startswith("05") or colour:
            details.append(f"colours: {COLOUR_MODES.get(colour, colour or '?')} (cmod {colour or '-'}, category {category or '-'})")
        if "iicscl" in values:
            details.append(f"driver: chip on two wires, dmod {values.get('dmod', '?')} (iicscl {values['iicscl']}, iicsda {values.get('iicsda', '?')})")
        elif "mosi" in values:
            white = [name for name, key in (("cold", "c_pin"), ("warm", "w_pin")) if key in values]
            details.append(f"driver: addressable strip on SPI (mosi {values['mosi']}), {values.get('LedNum', values.get('lednum', '?'))} LEDs, order {values.get('colororder', '?')}"
                           + (f", plus {' and '.join(white)} white on PWM pins" if white else ""))
        elif has(values, r"[rgbcw]_pin"):
            pins = [k[0] for k in sorted(values) if re.fullmatch(r"[rgbcw]_pin", k)]
            details.append(f"driver: PWM on pins ({', '.join(pins)}), {values.get('pwmhz', '?')} Hz")
        else:
            details.append("driver: none in the configuration (built into the firmware or a Tuya MCU)")
        for name, keys in (("IR receiver", ("irpin", "ir", "infrr")), ("microphone", ("micpin",)), ("key", ("key_pin", "total_bt_pin", "bt1_pin")),
                           ("LED supply enable", ("ctrl_pin",))):
            for key in keys:
                if key in values:
                    details.append(f"{name}: P{values[key]} ({key})")
                    break
        return kind, details
    if relays:
        kind = "switch"
        count = len(relays)
        energy = [k for k in ("ele_pin", "vi_pin", "sel_pin_pin") if k in values]
        details.append(f"{count} relay{'s' if count != 1 else ''} ({', '.join(relays)}), ch_num {values.get('ch_num', '?')}")
        details.append("energy meter (BL0937: " + ", ".join(energy) + ")" if len(energy) == 3 else "no energy meter" if not energy else "partial energy keys: " + ", ".join(energy))
        shape = "plug or single switch" if count == 1 else "dual switch" if count == 2 else "power strip"
        details.append(f"shape by relay count: {shape} (a reading: the key set does not tell a plug from a switch)")
        if "total_bt_pin" in values:
            details.append(f"common button P{values['total_bt_pin']}")
        return kind, details
    sensor = r"pir.*|door.*|.*sense.*|hum_.*|tmp_.*|samp_.*|basic_pin_pin|tamper.*|sound_pin|bz_pin_pin"
    if has(values, sensor):
        battery = has(values, r"samp_pin", r"samp_sw_pin")
        return "sensor", [("battery sensor (samp_pin: the supply is measured) " if battery else "sensor ") + "keys: " + ", ".join(k for k in values if re.fullmatch(sensor, k))]
    if has(values, r"travel.*|trav_.*|dev_ctrl.*|percent_ctrl.*"):
        return "cover", ["curtain / blind keys"]
    return "unknown", ["no relay, light or sensor keys"]


def command_classify(table, args):
    text = Path(args.file).read_text(encoding="utf-8") if args.file else args.upk
    kind, details = classify(parse_upk(text))
    print(kind)
    for line in details:
        print("  " + line)
    return 0


def command_classes(table, args):
    """How the combinations are spread over the database: class, then the driver line of the details."""
    counts = collections.Counter()
    for _, _, configuration, is_action in devices(args.db, args.action):
        kind, details = classify(configuration)
        driver = next((d.split(",")[0].split("(")[0].strip() for d in details if d.startswith(("driver", "colours"))), "")
        shape = next((d for d in details if d.startswith("shape")), "").split(" (")[0]
        kind_driver = ("two wires" if "iicscl" in configuration else "SPI strip" if "mosi" in configuration else "PWM pins" if has(configuration, r"[rgbcw]_pin") else "none")
        counts[(kind, f"{driver.replace('colours: ', '')} | {kind_driver}" if kind == "light" else shape)] += 1
    for (kind, sub), number in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
        print(f"{number:4}  {kind:8} {sub}")
    print(sum(counts.values()), "devices")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check")
    classify_parser = sub.add_parser("classify")
    classify_parser.add_argument("upk", nargs="?", default="")
    classify_parser.add_argument("--file")
    explain = sub.add_parser("explain")
    explain.add_argument("upk", nargs="?", default="")
    explain.add_argument("--file")
    for name in ("coverage", "chips", "classes"):
        command = sub.add_parser(name)
        command.add_argument("--db", required=True)
        command.add_argument("--action", action="store_true")
    args = parser.parse_args()
    table = Table()
    sys.exit({"check": command_check, "explain": command_explain, "coverage": command_coverage, "chips": command_chips, "classify": command_classify, "classes": command_classes}[args.command](table, args))


if __name__ == "__main__":
    main()
