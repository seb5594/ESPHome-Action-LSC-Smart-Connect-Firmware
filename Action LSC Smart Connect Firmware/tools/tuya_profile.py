#!/usr/bin/env python3
"""Reads the Tuya configuration out of a flash dump and writes a device file for it.

    python tuya_profile.py flash.bin                  the configuration
    python tuya_profile.py flash.bin --device-file    ... and a device file to start from

The same as the starter firmware reads and logs (components/tuya_profile):
the pins of user_param_key, product key and firmware version of the device
info, and the datapoint schema a device keeps once it was paired with the
Tuya cloud. Nothing secret is printed: not the device ID, the keys or the
WiFi credentials that sit in the same storage.

A dump: `ltchiptool flash read` or `bk7231tools read_flash`, or the backup
the flasher website saves before it writes. Needs pycryptodome
(pip install pycryptodome).
"""

import argparse
import json
import re
import struct
import sys

try:
    from Crypto.Cipher import AES
except ImportError:
    sys.exit("needs pycryptodome: pip install pycryptodome")

KEY_MASTER = b"qwertyuiopasdfgh"
KEY_PART_1 = b"8710_2M"
KEY_PART_2 = b"HHRRQbyemofrtytf"
MAGIC_KEY = 0x13579753
MAGIC_DATA = (0x98761234, 0x135726AB)
BLOCK, PAGE = 4096, 128

# Keys of user_param_key -> role, as OpenBeken's template importer reads them.
NAMED_ROLES = {
    "r_pin": "red", "g_pin": "green", "b_pin": "blue", "c_pin": "cold", "w_pin": "warm",
    "ele_pin": "cf", "vi_pin": "cf1", "sel_pin_pin": "sel", "infrr": "ir", "mic": "mic", "buzzer_io": "buzzer",
    "key_pin": "button", "total_bt_pin": "button", "reset_pin": "button", "wfst_pin": "status_led",
    "netled_pin": "status_led", "iicscl": "clock", "iicsda": "data",
    # the firmware of addressable strips: LED supply, data line, microphone, IR receiver
    "ctrl_pin": "power", "mosi": "data", "micpin": "mic", "irpin": "ir",
}
NUMBERED_ROLES = {"rl": "relay", "led": "led", "netled": "status_led", "bt": "button"}

# The chip of a Tuya module, by the start of its name.
MODULE_CHIPS = [("CB", "bk7231n"), ("WB", "bk7231t"), ("T1", "bk7238"), ("WR", "rtl8710bn"), ("T34", "bk7231n")]


# --- the storage ---------------------------------------------------------------------

class Storage:
    """The key-value storage of the Tuya firmware (bk7231tools, analysis/kvstorage.py)."""

    def __init__(self, flash):
        self.flash = flash
        self.address = None
        self.blocks = {}
        master = AES.new(KEY_MASTER, AES.MODE_ECB)
        for address in range(0, len(flash) - BLOCK + 1, BLOCK):
            head = master.decrypt(flash[address:address + 32])
            magic, checksum = struct.unpack("<II", head[:8])
            if magic != MAGIC_KEY or checksum != sum(head[8:24]):
                continue
            key = bytes((KEY_PART_1[i & 3] + KEY_PART_2[i] + head[8 + i]) % 256 for i in range(16))
            self.aes = AES.new(key, AES.MODE_ECB)
            block_address = address + BLOCK
            while block_address + BLOCK <= len(flash):
                block = self.block(block_address)
                if block is None:
                    break
                self.blocks.setdefault(struct.unpack("<H", block[8:10])[0], block_address)
                block_address += BLOCK
            if self.blocks:
                self.address = address
                return

    def block(self, address):
        block = self.aes.decrypt(self.flash[address:address + BLOCK])
        magic, checksum = struct.unpack("<II", block[:8])
        if magic not in MAGIC_DATA or checksum != sum(block[8:]) & 0xFFFFFFFF:
            return None
        return block

    def value(self, name):
        """A value of the storage, None when it is missing."""
        for block_address in self.blocks.values():
            block = self.block(block_address)
            bitmap = block[15:15 + block[14]]
            for page in range(1, BLOCK // PAGE):
                if page // 8 >= len(bitmap) or not bitmap[page // 8] & (1 << page % 8):
                    continue
                index = block[page * PAGE:(page + 1) * PAGE]
                length, parts, name_length = struct.unpack("<I", index[4:8])[0], struct.unpack("<H", index[11:13])[0], index[17]
                if index[18:18 + name_length] != name.encode() + b"\0":
                    continue
                data = b""
                for part in range(parts):
                    part_block, first, last = struct.unpack("<HBB", index[18 + name_length + 4 * part:22 + name_length + 4 * part])
                    source = self.block(self.blocks[part_block])
                    for data_page in range(first, last + 1):
                        data += source[data_page * PAGE:(data_page + 1) * PAGE]
                return data[:length].split(b"\0")[0].decode(errors="replace")
        return None


def parse_tuya_json(text):
    """{a:1,b:CB2S} -> {"a": "1", "b": "CB2S"}: Tuya's JSON without quotes, flat."""
    values = {}
    for item in re.sub(r"[{}\"]", "", text or "").split(","):
        if ":" in item:
            key, value = item.split(":", 1)
            values[key.strip()] = value.strip()
    return values


def pins_of(values):
    pins = []
    for key, value in values.items():
        if not value.isdigit():
            continue
        role, order = NAMED_ROLES.get(key), 0
        match = re.fullmatch(r"(rl|led|netled|bt)(\d+)_pin", key)
        if match:
            role, order = NUMBERED_ROLES[match.group(1)], int(match.group(2))
        match = re.fullmatch(r"k(\d+)pin_pin", key)
        if match:
            role, order = "button", int(match.group(1))
        if role is None:
            continue
        level = values.get(re.sub(r"_pin$", "", key) + "_lv")
        pins.append({"key": key, "pin": int(value), "role": role, "order": order,
                     "level": None if level is None else int(level != "0")})
    return sorted(pins, key=lambda pin: (pin["role"], pin["order"]))


def read_profile(flash):
    storage = Storage(flash)
    if storage.address is None:
        return None
    upk = storage.value("user_param_key") or ""
    values = parse_tuya_json(upk)
    profile = {"address": storage.address, "user_param_key": upk, "values": values, "pins": pins_of(values)}
    profile["leds"] = int(values["LedNum"]) if values.get("LedNum", "").isdigit() else 0

    # The baud rate of a Tuya MCU: in user_param_key, or in baud_cfg on firmware with the pins built in.
    try:
        baud = values.get("baud") or json.loads(storage.value("baud_cfg") or "{}").get("baud")
    except json.JSONDecodeError:
        baud = None
    profile["mcu_baud"] = baud

    # Only whether a WiFi network is set up, not which one.
    try:
        profile["has_wifi"] = bool(json.loads(storage.value("gw_wsm") or "{}").get("ssid"))
    except json.JSONDecodeError:
        profile["has_wifi"] = False

    # Only product and versions of the device info: ID and keys stay where they are.
    try:
        info = json.loads(storage.value("gw_di") or "{}")
    except json.JSONDecodeError:
        info = {}
    profile["product_key"] = info.get("pk", "")
    profile["firmware"] = info.get("swv", "")
    profile["schema_id"] = info.get("s_id", "")
    profile["datapoints"] = []
    if profile["schema_id"]:
        try:
            schema = json.loads(storage.value(profile["schema_id"]) or "[]")
        except json.JSONDecodeError:
            schema = []
        for entry in sorted(schema, key=lambda e: e.get("id", 0)):
            prop = entry.get("property", {})
            profile["datapoints"].append({"id": entry.get("id"), "mode": entry.get("mode", ""),
                                          "type": prop.get("type", entry.get("type", "")), "property": prop})
    return profile


# --- output ----------------------------------------------------------------------------

def describe(profile):
    lines = [f"Tuya storage at 0x{profile['address']:06X}"]
    if profile["product_key"]:
        lines.append(f"Product key: {profile['product_key']}")
    if profile["firmware"]:
        lines.append(f"Original firmware: {profile['firmware']}")
    if profile["user_param_key"]:
        lines.append(f"user_param_key: {profile['user_param_key']}")
        for pin in profile["pins"]:
            level = {None: "", 1: ", active high", 0: ", active low"}[pin["level"]]
            order = f" {pin['order']}" if pin["order"] else ""
            lines.append(f"  P{pin['pin']}  {pin['role']}{order}{level}  ({pin['key']})")
    else:
        lines.append("No user_param_key: the pins are built into the original firmware itself.")
    if profile["leds"]:
        lines.append(f"Addressable LEDs: {profile['leds']} (LedNum)")
    if profile["mcu_baud"]:
        lines.append(f"A Tuya MCU does the work, at {profile['mcu_baud']} baud.")
    lines.append("WiFi: the original firmware was set up for a network" if profile["has_wifi"]
                 else "WiFi: the original firmware was never set up for a network")
    if profile["datapoints"]:
        lines.append(f"Datapoints (schema {profile['schema_id']}): {len(profile['datapoints'])}")
        for dp in profile["datapoints"]:
            prop, text = dp["property"], f"  DP {dp['id']:3}  {dp['type']:<6} {dp['mode']}"
            if dp["type"] == "value":
                text += f"  {prop.get('min')}..{prop.get('max')} step {prop.get('step')} scale {prop.get('scale')}"
            if prop.get("range"):
                text += "  [" + ", ".join(prop["range"]) + "]"
            lines.append(text)
    elif profile["has_wifi"]:
        lines.append("No datapoint schema stored.")
    else:
        lines.append("No datapoint schema: the device was never paired with the Tuya cloud.")
    return lines


def device_file(profile):
    """A device file for this project to start from, from the pins."""
    by_role = {}
    for pin in profile["pins"]:
        by_role.setdefault(pin["role"], []).append(pin)
    module = profile["values"].get("module", "")
    chip = next((chip for prefix, chip in MODULE_CHIPS if module.upper().startswith(prefix)), "bk7231n")
    names = lambda role: [f"P{pin['pin']}" for pin in by_role.get(role, [])]

    if by_role.get("relay"):
        kind = "socket"
        package = "../../lib/socket/power_socket.yaml"
        subs = [f"  device_pin_socket_relays: [{', '.join(names('relay'))}]"]
        if by_role.get("led"):
            subs.append(f"  device_pin_socket_leds: [{', '.join(names('led'))}]")
        for role, key in [("button", "device_pin_button"), ("status_led", "device_pin_status_led"),
                          ("sel", "device_pin_bl0937_sel"), ("cf", "device_pin_bl0937_cf"), ("cf1", "device_pin_bl0937_cf1")]:
            if by_role.get(role):
                subs.append(f"  {key}: {names(role)[0]}")
    elif profile["leds"] and any(pin["key"] == "mosi" for pin in profile["pins"]):
        kind = "light"
        package = "../../lib/light/addressable/led_strip.yaml"
        subs = [f"  device_led_count: {profile['leds']}"]
        buttons = {pin["key"]: f"P{pin['pin']}" for pin in by_role.get("button", [])}
        functions = {"4": "device_pin_mode_button", "6": "device_pin_music_button"}
        if "key_pin" in buttons:
            subs.append(f"  device_pin_power_button: {buttons['key_pin']}")
        for key, pin in buttons.items():
            function = profile["values"].get(key[:-len("pin_pin")] + "sfunc")
            if key != "key_pin" and function in functions:
                subs.append(f"  {functions[function]}: {pin}")
        for role, key in [("power", "device_pin_power_supply"), ("mic", "device_pin_microphone"),
                          ("ir", "device_pin_ir_receiver")]:
            if by_role.get(role):
                subs.append(f"  {key}: {names(role)[0]}")
    else:
        kind = "light"
        colours = {role for role in ("red", "green", "blue", "cold", "warm") if role in by_role}
        if {"red", "green", "blue"} <= colours:
            light = "rgbww" if {"cold", "warm"} <= colours else "rgbw" if colours & {"cold", "warm"} else "rgb"
        elif colours:
            light = "cwww"
        else:
            return None
        package = f"../../lib/light/pwm/{light}.yaml"
        keys = {"red": "device_pin_red", "green": "device_pin_green", "blue": "device_pin_blue",
                "cold": "device_pin_cold_white" if light != "rgbw" else "device_pin_white",
                "warm": "device_pin_warm_white" if light != "rgbw" else "device_pin_white"}
        subs = [f"  {keys[role]}: {names(role)[0]}" for role in ("red", "green", "blue", "cold", "warm") if role in colours]
        if by_role.get("button"):
            subs.append(f"  device_pin_power_button: {names('button')[0]}")
        if by_role.get("ir"):
            subs.append(f"  device_pin_ir_receiver: {names('ir')[0]}")

    return "\n".join([
        f"# <brand and name> (Action <article number>)",
        f"# {module or 'unknown'} module, from the Tuya configuration of the original firmware"
        + (f", product key {profile['product_key']}" if profile["product_key"] else "") + ".",
        "",
        "packages:",
        f"  board: !include ../../lib/boards/{chip}.yaml",
        f"  {kind}: !include {package}",
        "",
        "substitutions:",
        "  device_product_name: <name>",
        "  device_product_id: <article number>",
        "",
        *subs,
    ]) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("dump", help="flash dump of the device")
    parser.add_argument("--device-file", action="store_true", help="also write a device file to start from")
    args = parser.parse_args(argv)
    with open(args.dump, "rb") as handle:
        profile = read_profile(handle.read())
    if profile is None:
        print("No Tuya storage in the flash (erased, or never written by the original firmware).")
        return 1
    print("\n".join(describe(profile)))
    if args.device_file:
        text = device_file(profile)
        print("\n--- device file " + "-" * 60)
        print(text if text else "Nothing in the pins this project has a device type for (Tuya MCU, built-in pins).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
