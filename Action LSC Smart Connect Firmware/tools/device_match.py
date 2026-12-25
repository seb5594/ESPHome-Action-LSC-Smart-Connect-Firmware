#!/usr/bin/env python3
"""Which device is this? The deterministic procedure of the Action Smart-Home Custom Firmware, as a reference implementation.

    python device_match.py --chip bk7231n --file upk.txt            the decision and the plan
    python device_match.py --chip bk7238 '{module:T1-U-HL,mosi:16,LedNum:18,...}'
    python device_match.py --chip bk7231n --file upk.txt --stub     ... and a device file to start from
    python device_match.py --chip bk7231n --file upk.txt --json

The rules, in this order (nothing is random, the same keys give the same answer):

  1. THE CHIP COMES FIRST. A device is only ever compared with the devices of the SAME chip (the chip that runs the
     firmware; `--chip`). Never with all devices: a pin set that exists on a BK7231N plug says nothing about a BK7238.
     Without a chip the procedure names no device at all (it may name a class).
  2. EXACT. Among the devices of that chip, one matches when no pin it knows contradicts the configuration:
        - a role both sides have must be the same pins (relays in the same order, other roles as sets),
        - a device that knows FEWER pins of a role than the configuration (two buttons of three) is fine,
        - a device that knows MORE pins of a role than the configuration is wrong,
        - the LED count has to be equal where both know it,
        - at least two pins agree (a lone button pin is no evidence).
     Exactly one winner -> EXACT. The device is named and its firmware is the answer.
  3. SAME HARDWARE. Several winners with the same pins and LED count -> the firmware of any of them runs the device
     (they are one hardware under several article numbers); the lowest article number is proposed.
  4. CLOSEST. Winners with different pins: the one with the most agreeing pins is proposed, the others are listed;
     nothing is installed by itself.
  5. NEW. Nobody matches: the device is not named. What is certain stays certain (class, driver, the keys), and
     what is not is ESTIMATED OPTIMISTICALLY and said so: a device file for the universal firmware is drafted from the
     pins (`--stub`), with the colour order and the white channels read the most likely way.

The pins and the function of a NEW device are guesses on purpose; the identity of a known device never is.
"""

import argparse
import collections
import json
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from user_param_keys import Table, classify, parse_upk  # noqa: E402

CANDIDATES = HERE.parent / "lib" / "custom_firmware" / "candidates.yaml"
ENV_CHIPS = {"bk7231n": "bk7231n", "t1": "bk7238", "bk7231s_2m": "bk7231t", "bk7231t": "bk7231t", "bk7238": "bk7238"}
MODULE_CHIPS = [("WBR", "rtl8720cf"), ("CB", "bk7231n"), ("WB", "bk7231t"), ("T1", "bk7238")]
# Tuya's colour order. 0 and 1 are confirmed by other devices; 2 and up are read as the next permutations (a guess).
COLOR_ORDER = {"0": "RGB", "1": "RBG", "2": "GRB", "3": "GBR", "4": "BRG", "5": "BGR"}
ORDER_SURE = {"0", "1"}


def candidates(path=CANDIDATES):
    return yaml.safe_load(Path(path).read_text(encoding="utf-8")) or []


def pins_by_role(values, table):
    """The pins of a configuration as {role: [pin, ...]} in the names of candidates.yaml."""
    roles = collections.defaultdict(list)
    ordered = sorted(values, key=lambda key: (re.sub(r"\d+", "", key), int(re.search(r"\d+", key).group(0)) if re.search(r"\d+", key) else 0))
    for key in ordered:
        entry = table.lookup(key)
        value = values[key]
        if not entry or entry["kind"] != "pin" or not str(value).lstrip("-").isdigit():
            continue
        role = (entry.get("role") or "").lower()
        if re.match(r"net_?led", key):
            role = "status_led"
        if role == "led" and key.startswith(("netled", "net_led")):
            role = "status_led"
        if role:
            roles[role].append(int(value))
    return dict(roles)


def chip_of(values, env=None):
    """(chip, how) from the storage: em_sys_env first, then the module name (a reading: 4 of 73 WB3S are BK7231N)."""
    if env and env.lower() in ENV_CHIPS:
        return ENV_CHIPS[env.lower()], "em_sys_env"
    module = str(values.get("module", "")).upper()
    for prefix, chip in MODULE_CHIPS:
        if module.startswith(prefix):
            return chip, "module name (a reading, the running chip decides)"
    return None, ""


def compare(have, known, config_leds, device_leds):
    """(mismatches, agreeing pins, partial roles) of a configuration against what a device knows."""
    mismatches, agree, partial = [], 0, []
    for role, pins in known.items():
        if role in ("tuya_mcu",):
            continue
        mine = have.get(role)
        if mine is None:
            continue  # the configuration has no such role: the device file knows more than the backup says, e.g. a pin from a teardown
        if role == "relay":
            if pins != mine:
                mismatches.append(f"{role}: {pins} against {mine}")
            else:
                agree += len(pins)
            continue
        if role in ("cold", "warm") and False:
            continue
        if set(pins) <= set(mine):
            agree += len(pins)
            if set(pins) != set(mine):
                partial.append(f"{role}: the device file knows {sorted(pins)} of {sorted(mine)}")
        else:
            mismatches.append(f"{role}: {sorted(pins)} against {sorted(mine)}")
    # a white channel that the device file calls `white` is the one white pin of the configuration
    if "white" in known and "white" not in have:
        single = have.get("cold") or have.get("warm")
        if single and set(known["white"]) == set(single):
            agree += len(single)
            mismatches = [m for m in mismatches if not m.startswith("white")]
    if config_leds and device_leds and config_leds != device_leds:
        mismatches.append(f"LED count: {device_leds} against {config_leds}")
    elif config_leds and device_leds:
        agree += 1
    return mismatches, agree, partial


def decide(values, chip, table=None, pool=None, env=None):
    table = table or Table()
    pool = pool if pool is not None else candidates()
    have = pins_by_role(values, table)
    kind, details = classify(values)
    config_leds = int(values["LedNum"]) if str(values.get("LedNum", values.get("lednum", ""))).isdigit() else 0
    result = {"chip": chip, "class": kind, "details": details, "pins": have, "leds": config_leds, "decision": "new", "device": None, "also": [],
              "notes": [], "compared": 0}
    if not chip:
        chip, how = chip_of(values, env)
        result["chip"] = chip
        if chip:
            result["notes"].append(f"chip not given: read from the {how}, so any answer is a reading")
    if not chip:
        result["decision"] = "class-only"
        result["notes"].append("no chip: no device is named")
        return result
    same_chip = [c for c in pool if c.get("chip") == chip and c.get("kind", "light") == ("light" if kind == "light" else "socket" if kind == "switch" else c.get("kind"))]
    result["compared"] = len(same_chip)
    winners = []
    for candidate in same_chip:
        if "tuya_mcu" in candidate:
            continue  # decided by the datapoints of the MCU, not by pins
        mismatches, agree, partial = compare(have, candidate.get("pins", {}), config_leds, candidate.get("leds", 0))
        if not mismatches and agree >= 2:
            winners.append((agree, candidate, partial))
    winners.sort(key=lambda item: (-item[0], item[1]["build"]))
    if winners:
        best = winners[0][0]
        top = [w for w in winners if w[0] == best]
        signatures = {json.dumps([w[1].get("pins"), w[1].get("leds", 0)], sort_keys=True) for w in top}
        result["device"] = top[0][1]["build"]
        result["name"] = top[0][1]["name"]
        result["also"] = [w[1]["build"] for w in winners if w[1]["build"] != result["device"]]
        if len(top) == 1 and len(winners) == 1:
            result["decision"] = "exact"
        elif len(signatures) == 1:
            result["decision"] = "same-hardware"
            result["notes"].append("several articles share this hardware: the firmware of any of them runs it")
        else:
            result["decision"] = "closest"
            result["notes"].append("more than one device fits with different pins: nothing is installed by itself")
        result["partial"] = top[0][2]
        return result
    result["notes"].append(f"none of the {len(same_chip)} {chip} devices of this kind fits")
    result["plan"] = plan(values, have, config_leds)
    return result


def plan(values, have, leds):
    """The optimistic draft for a device nobody knows: pins and function, said to be a guess where it is one."""
    subs, notes = {}, []
    package = None
    if "mosi" in values or "iicscl" in values:
        package = "lib/light/addressable/led_strip.yaml"
        if "mosi" in values:
            order = str(values.get("colororder", "0"))
            subs["device_led_count"] = leds or "?"
            subs["device_led_channel_colors"] = COLOR_ORDER.get(order, "GRB")
            if order not in ORDER_SURE:
                notes.append(f"colororder {order} is read as {COLOR_ORDER.get(order, 'GRB')} (only 0 = RGB and 1 = RBG are confirmed)")
        cold, warm = have.get("cold"), have.get("warm")
        if cold and warm:
            subs.update(device_led_driver="rgb_cct", device_pin_cold_white=f"P{cold[0]}", device_pin_warm_white=f"P{warm[0]}")
            notes.append("cold white is the c_pin and warm white the w_pin, as the Tuya configuration says")
        elif cold or warm:
            subs["device_pin_cold_white"] = f"P{(cold or warm)[0]}"
            notes.append("one white PWM channel: add lib/light/addressable/white_channel.yaml as a package")
    elif have.get("red") and have.get("green") and have.get("blue"):
        has_c, has_w = have.get("cold"), have.get("warm")
        package = "lib/light/pwm/rgbww.yaml" if has_c and has_w else "lib/light/pwm/rgbw.yaml" if (has_c or has_w) else "lib/light/pwm/rgb.yaml"
        subs.update(device_pin_red=f"P{have['red'][0]}", device_pin_green=f"P{have['green'][0]}", device_pin_blue=f"P{have['blue'][0]}")
        if has_c and has_w:
            subs.update(device_pin_cold_white=f"P{has_c[0]}", device_pin_warm_white=f"P{has_w[0]}")
        elif has_c or has_w:
            subs["device_pin_white"] = f"P{(has_c or has_w)[0]}"
    elif have.get("cold") or have.get("warm"):
        package = "lib/light/pwm/cwww.yaml"
        subs.update(device_pin_cold_white=f"P{(have.get('cold') or have.get('warm'))[0]}")
        if have.get("cold") and have.get("warm"):
            subs["device_pin_warm_white"] = f"P{have['warm'][0]}"
    for role, name in (("power", "device_pin_power_supply"), ("button", "device_pin_power_button"), ("ir", "device_pin_ir_receiver"), ("mic", "device_pin_microphone")):
        if have.get(role):
            subs[name] = f"P{have[role][0]}"
    if len(have.get("button", [])) > 1:
        subs["device_pin_mode_button"] = f"P{have['button'][1]}"
        notes.append("a second key is read as the mode key")
    if have.get("ir"):
        notes.append("the IR codes go into the log first: the keys of the remote are not decoded")
    return {"package": package, "substitutions": subs, "notes": notes}


def stub(result, chip):
    plan_ = result.get("plan") or {}
    lines = [f"# Draft from a Tuya configuration, UNTESTED: pins and function are estimated, see the notes.", "#"]
    lines += [f"#   {n}" for n in plan_.get("notes", [])]
    kind = plan_.get("package", "lib/light/addressable/led_strip.yaml").removeprefix("lib/").removesuffix(".yaml")
    lines += ["", "packages:", "  device: !include ../../lib/device.yaml", "",
              "substitutions:", f"  device_chip: {chip}", f"  device_type: {kind}", "", "  device_product_name: TODO", "  device_product_id: TODO", "  device_researched_by: TODO"]
    lines += [f"  {key}: {value}" for key, value in plan_.get("substitutions", {}).items()]
    return "\n".join(lines) + "\n"


def report(result):
    out = [f"chip: {result['chip']} (compared with {result['compared']} devices of this chip and kind)", f"class: {result['class']}"]
    out += [f"  {line}" for line in result["details"]]
    out.append(f"decision: {result['decision']}" + (f" -> {result['device']} {result.get('name', '')}" if result["device"] else ""))
    if result["also"]:
        out.append("  also fit: " + ", ".join(result["also"]))
    out += [f"  note: {n}" for n in result["notes"]]
    out += [f"  partial: {p}" for p in result.get("partial", [])]
    if "plan" in result:
        out.append(f"plan (estimated): {result['plan']['package']}")
        out += [f"  {k}: {v}" for k, v in result["plan"]["substitutions"].items()]
        out += [f"  guess: {n}" for n in result["plan"]["notes"]]
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("upk", nargs="?", default="")
    parser.add_argument("--file")
    parser.add_argument("--chip", default="", help="the chip that runs the firmware: bk7231n, bk7231t, bk7238, rtl8710bn, ln882h")
    parser.add_argument("--env", default="", help="em_sys_env of the storage, when the chip is not given")
    parser.add_argument("--stub", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    values = parse_upk(Path(args.file).read_text(encoding="utf-8") if args.file else args.upk)
    result = decide(values, args.chip.lower(), env=args.env)
    if args.json:
        print(json.dumps(result, indent=1))
    else:
        print(report(result))
        if args.stub and "plan" in result:
            print()
            print(stub(result, result["chip"]))


if __name__ == "__main__":
    main()
