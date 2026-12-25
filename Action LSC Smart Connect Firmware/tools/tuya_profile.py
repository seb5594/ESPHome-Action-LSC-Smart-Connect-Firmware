#!/usr/bin/env python3
"""Reads the Tuya configuration out of a flash dump and writes a device file for it.

    python tuya_profile.py flash.bin                  the configuration
    python tuya_profile.py flash.bin --device-file    ... and a device file to start from
    python tuya_profile.py flash.bin --esphome        ... and a plain ESPHome configuration (like upk2esphome)
    python tuya_profile.py flash.bin --save-config original.json
                                                      ... and the original configuration in a file
    python tuya_profile.py flash.bin --schema         ... and the datapoints from the Tuya cloud when the dump
                                                      has none (the device was never paired)

`flash.bin` may also be just the Tuya storage (a 44 kB piece, e.g. 0x1F5000..0x200000 of a BK7238) and may be a
URL: the kickstart firmware of LibreTiny serves the flash at /hub/flash_read?offset=...&length=...
Say where the first byte of such a piece sat in the flash with --base 0x1F5000.

The same as the Action Smart-Home Custom Firmware reads and logs (components/tuya_profile):
the pins of user_param_key, product key and firmware version of the device
info, and the datapoint schema a device keeps once it was paired with the
Tuya cloud. Nothing secret is printed: not the device ID, the keys or the
WiFi credentials that sit in the same storage.

--schema asks the schema service of the LibreTiny project for the datapoints
of a device that was never paired, the way "Download schema" of upk2esphome
in ltchiptool does: by the schema ID when the dump names one, otherwise by the
product (product key, firmware key, factory pin, versions). No Tuya account is
needed. Only with --with-license the UUID and auth key of the device go along,
for products the service doesn't know by their keys alone: they are what the
device logs into the Tuya cloud with, so they are sent only when asked for and
never printed or saved.

A dump: `ltchiptool flash read` or `bk7231tools read_flash`, or the backup
the flasher website saves before it writes. Needs pycryptodome
(pip install pycryptodome).
"""

import argparse
import json
import re
import base64
import os
from pathlib import Path
import struct
import sys
import urllib.error
import urllib.request

try:
    from Crypto.Cipher import AES
except ImportError:
    AES = None  # only reading a flash dump needs it (tools/cloudcutter_profile.py imports this file without)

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

# The schema service of the LibreTiny project, with the public client of ltchiptool
# (ltctplugin/upk2esphome/work_schema.py). TUYA_SCHEMA_CLIENT="user:password" picks another client.
SCHEMA_SERVICE = "https://schema.upk.libretiny.eu"
SCHEMA_CLIENT = "upk-ltchiptool-v1:70b5d7b24cfbba7c0ca831d337c99b37"
SCHEMA_TIMEOUT_S = 60

# Schemas the service already answered, one file per schema ID (docs/products/schemas/<id>.json). Looked at first, so a
# product that was resolved once never needs the service again; the firmware has the same files built in
# (components/tuya_profile, schemas.py). No secrets in them: product and datapoints only.
SCHEMA_CACHE = Path(__file__).resolve().parents[2] / "docs" / "products" / "schemas"


def schema_cache_dir():
    """The cache folder; TUYA_SCHEMA_CACHE picks another one (the tests do)."""
    return Path(os.environ.get("TUYA_SCHEMA_CACHE") or SCHEMA_CACHE)

# The chip of a Tuya module, by the start of its name.
MODULE_CHIPS = [("CB", "bk7231n"), ("WB", "bk7231t"), ("T1", "bk7238"), ("WR", "rtl8710bn"), ("T34", "bk7231n")]


# --- the storage ---------------------------------------------------------------------

class Storage:
    """The key-value storage of the Tuya firmware (bk7231tools, analysis/kvstorage.py).

    A flash can hold more than one: a Tuya T1 (BK7238) has a protected block with the factory data
    (gw_bi, gw_wsm: the identity of the device) at 0x1E4000 and the storage with the configuration, the
    device info and the schema at 0x1F5000, both with the same key. A value is looked up in the storages
    from the last in the flash to the first: the main one, then the protected one."""

    def __init__(self, flash):
        self.flash = flash
        self.stores = []  # (address, cipher, {block id: address}) in the order of the flash
        master = AES.new(KEY_MASTER, AES.MODE_ECB)
        address = 0
        while address + BLOCK <= len(flash):
            head = master.decrypt(flash[address:address + 32])
            magic, checksum = struct.unpack("<II", head[:8])
            if magic == MAGIC_KEY and checksum == sum(head[8:24]):
                key = bytes((KEY_PART_1[i & 3] + KEY_PART_2[i] + head[8 + i]) % 256 for i in range(16))
                cipher = AES.new(key, AES.MODE_ECB)
                blocks = {}
                block_address = address + BLOCK
                while block_address + BLOCK <= len(flash):
                    block = self.block(block_address, cipher)
                    if block is None:
                        break
                    blocks.setdefault(struct.unpack("<H", block[8:10])[0], block_address)
                    block_address += BLOCK
                if blocks:
                    self.stores.append((address, cipher, blocks))
                    address = block_address
                    continue
            address += BLOCK
        # The main storage: the last one, what is shown as "the" Tuya storage.
        self.address = self.stores[-1][0] if self.stores else None
        self.addresses = [store[0] for store in self.stores]

    def block(self, address, cipher):
        block = cipher.decrypt(self.flash[address:address + BLOCK])
        magic, checksum = struct.unpack("<II", block[:8])
        if magic not in MAGIC_DATA or checksum != sum(block[8:]) & 0xFFFFFFFF:
            return None
        return block

    def value(self, name):
        """A value of the storage, None when it is missing."""
        for _, cipher, blocks in reversed(self.stores):
            found = self.value_in(cipher, blocks, name)
            if found is not None:
                return found
        return None

    def value_in(self, cipher, blocks, name):
        for block_address in blocks.values():
            block = self.block(block_address, cipher)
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
                    if part_block not in blocks:
                        return None
                    source = self.block(blocks[part_block], cipher)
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


def read_json(storage, name):
    """A JSON value of the storage, {} when it is missing or broken."""
    try:
        value = json.loads(storage.value(name) or "{}")
    except json.JSONDecodeError:
        return {}
    return value if isinstance(value, dict) else {}


def read_profile(flash):
    return profile_of(Storage(flash))


def profile_of(storage):
    if storage.address is None:
        return None
    upk = storage.value("user_param_key") or ""
    values = parse_tuya_json(upk)
    profile = {"address": storage.address, "addresses": storage.addresses, "user_param_key": upk, "values": values,
               "pins": pins_of(values)}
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
    profile["schema_source"] = "storage" if profile["datapoints"] else ""
    return profile


# --- the datapoints from the cloud ------------------------------------------------------------

def schema_request(storage, with_license=False):
    """What the schema service needs to know of the device. The license (UUID, auth key) only when asked for."""
    info, identity = read_json(storage, "gw_di"), read_json(storage, "gw_bi")
    product_key = info.get("pk") or None
    request = {
        "device": {
            "firmwareKey": info.get("firmk") or None,
            # A pk that starts with "key" is a firmware key in the wrong place (ltchiptool skips it as well).
            "productKey": product_key if product_key and not product_key.startswith("key") else None,
            "factoryPin": identity.get("fac_pin") or None,
            "softwareVer": info.get("swv") or None,
        },
        "software": {name: info.get(name) for name in ("bv", "pv", "cadv", "cdv")},
        "license": {},
    }
    if with_license:
        request["license"] = {"uuid": identity.get("uuid"), "authKey": identity.get("auth_key")}
    return request


def call_schema_service(url, body=None):
    """The JSON answer of the service and the HTTP status; None as answer on an error."""
    client = os.environ.get("TUYA_SCHEMA_CLIENT", SCHEMA_CLIENT)
    headers = {"Authorization": "Basic " + base64.b64encode(client.encode()).decode(),
               "User-Agent": "tuya_profile.py (ESPHome Action LSC Smart Connect Firmware)"}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers),
                                    timeout=SCHEMA_TIMEOUT_S) as response:
            return json.loads(response.read()), response.status
    except urllib.error.HTTPError as error:
        try:
            message = json.loads(error.read()).get("message", "")
        except (json.JSONDecodeError, AttributeError):
            message = ""
        return {"message": message}, error.code
    except (urllib.error.URLError, OSError, json.JSONDecodeError) as error:
        return {"message": str(error)}, 0


def schema_model(answer):
    """The model of the device in an answer of the service, with its category: the answer to a pull wraps it in
    modelResponse / detailsResponse, a stored schema may be the model itself. activeResponse (the activation with
    the IDs and keys of the device) is never looked at."""
    if not isinstance(answer, dict):
        return None, {}
    model = answer.get("modelResponse", {}).get("model") or answer.get("model") or answer
    if not isinstance(model, dict) or not isinstance(model.get("services"), list):
        return None, {}
    details = answer.get("detailsResponse", {})
    return model, {"category": details.get("category", ""), "category_name": details.get("category_name", ""),
                   "name": details.get("model", "")}


def model_datapoints(model):
    """The datapoints of a model (thing model of the Tuya cloud) in the form of the schema in the storage."""
    datapoints = []
    for service in model.get("services", []):
        for entry in service.get("properties", []):
            spec = dict(entry.get("typeSpec") or {})
            kind = spec.pop("type", "")
            datapoints.append({"id": entry.get("abilityId"), "mode": entry.get("accessMode", ""), "type": kind,
                               "property": spec, "code": entry.get("code", ""), "name": entry.get("name", "")})
    return sorted(datapoints, key=lambda dp: dp["id"] or 0)


def cached_schema(schema_id):
    """(datapoints, details) of a schema in the cache of this repository, None when it is not there."""
    path = schema_cache_dir() / f"{schema_id}.json"
    if not schema_id or not re.fullmatch(r"[A-Za-z0-9_]+", schema_id) or not path.is_file():
        return None
    try:
        entry = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    details = {key: entry.get(key, "") for key in ("category", "category_name", "name")}
    return entry.get("datapoints", []), {**details, "schema_id": entry.get("schema_id", schema_id)}


def save_schema(datapoints, details):
    """Puts an answer of the service into the cache, for the next device with the same schema."""
    schema_id = details.get("schema_id", "")
    if not datapoints or not re.fullmatch(r"[A-Za-z0-9_]+", schema_id):
        return
    try:
        schema_cache_dir().mkdir(parents=True, exist_ok=True)
        entry = {"schema_id": schema_id, **{key: details.get(key, "") for key in ("category", "category_name", "name")},
                 "datapoints": datapoints}
        (schema_cache_dir() / f"{schema_id}.json").write_text(json.dumps(entry, indent=1) + "\n", encoding="utf-8")
    except OSError:
        pass


def fetch_schema(storage, schema_id="", with_license=False, service=SCHEMA_SERVICE):
    """The datapoints of the device from the cache or the schema service: (datapoints, details, error text)."""
    found = cached_schema(schema_id)
    if found is not None:
        return found[0], found[1], ""
    return _fetch_schema_from_service(storage, schema_id, with_license, service)


def _fetch_schema_from_service(storage, schema_id, with_license, service):
    if schema_id:
        answer, status = call_schema_service(f"{service}/schemas/{schema_id}")
        model, details = schema_model(answer) if status == 200 else (None, {})
        if model is not None:
            return model_datapoints(model), {**details, "schema_id": model.get("modelId", schema_id)}, ""
    answer, status = call_schema_service(f"{service}/pullSchema", schema_request(storage, with_license))
    model, details = schema_model(answer) if status == 200 else (None, {})
    if model is None:
        reason = answer.get("message") if isinstance(answer, dict) else ""
        if not reason:
            reason = f"HTTP {status}" if status else "no answer"
        hint = "" if with_license else "; --with-license may help"
        return [], {}, f"no schema ({reason}){hint}"
    return model_datapoints(model), {**details, "schema_id": model.get("modelId", "")}, ""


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
        source = {"service": " from the schema service", "cache": " from the cache of this repository"}.get(
            profile.get("schema_source"), "")
        lines.append(f"Datapoints (schema {profile['schema_id']}{source}): {len(profile['datapoints'])}")
        if profile.get("category") or profile.get("product_name"):
            category = f"{profile.get('category_name') or '?'} ({profile.get('category') or '?'})"
            lines.append(f"  {profile.get('product_name') or 'Device'}, category {category}")
        for dp in profile["datapoints"]:
            prop, text = dp["property"], f"  DP {dp['id']:3}  {dp['type']:<6} {dp['mode']}"
            if dp.get("code"):
                text += f"  {dp['code']}"
            if dp["type"] == "value":
                text += f"  {prop.get('min')}..{prop.get('max')} step {prop.get('step')} scale {prop.get('scale')}"
                if prop.get("unit"):
                    text += f" {prop['unit']}"
            if dp["type"] == "string" and prop.get("maxlen"):
                text += f"  up to {prop['maxlen']} characters"
            if prop.get("range") or prop.get("label"):
                text += "  [" + ", ".join(map(str, prop.get("range") or prop.get("label"))) + "]"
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
        "  device: !include ../../lib/device.yaml",
        "",
        "substitutions:",
        f"  device_chip: {chip}",
        f"  device_type: {package.replace('../../lib/', '').removesuffix('.yaml')}",
        "",
        "  device_product_name: <name>",
        "  device_product_id: <article number>",
        "",
        *subs,
    ]) + "\n"


# --- the dump ---------------------------------------------------------------------------

def load_dump(source):
    """A file, or a URL such as http://<device>/hub/flash_read?offset=...&length=... of the kickstart firmware."""
    if re.match(r"https?://", source):
        with urllib.request.urlopen(source, timeout=120) as response:
            return response.read()
    with open(source, "rb") as handle:
        return handle.read()


# --- a plain ESPHome configuration (what upk2esphome of ltchiptool does) --------------------

# platform and board of ESPHome, by chip
ESPHOME_BOARDS = {
    "bk7231n": ("bk72xx", "generic-bk7231n-qfn32-tuya"),
    "bk7231t": ("bk72xx", "generic-bk7231t-qfn32-tuya"),
    "bk7238": ("bk72xx", "generic-bk7238-tuya"),
    "rtl8710bn": ("rtl87xx", "generic-rtl8710bn-2mb-788k"),
}
# UART1 of the Beken chips, where a Tuya MCU sits (TX, RX)
MCU_UART = {"bk72xx": ("P11", "P10")}
WHITE_ONLY = {"cwww": ("cold_white", "warm_white"), "monochromatic": ("output",)}


# The LED drivers on two wires, by the keys of their currents in user_param_key (upk2esphome, parts/bulb.py)
I2C_DRIVERS = {
    "SM2235": ("2235ccur", "2235wcur"),
    "SM2135EH": ("ehccur", "ehwcur", "wampere", "campere", "iicccur", "iicwcur"),
    "BP5758D": ("dccur", "dwcur", "drgbcur"),
    "BP1658CJ": ("cjccur", "cjwcur"),
}


def i2c_driver(values):
    return next((chip for chip, keys in I2C_DRIVERS.items() if any(key in values for key in keys)), None)


def chip_of(profile):
    module = profile["values"].get("module", "")
    return next((chip for prefix, chip in MODULE_CHIPS if module.upper().startswith(prefix)), "bk7231n")


def _pin(number, inverted=False, mode=None):
    if not inverted and mode is None:
        return [f"pin: P{number}"]
    lines = ["pin:", f"  number: P{number}"]
    if mode:
        lines.append(f"  mode: {mode}")
    if inverted:
        lines.append("  inverted: true")
    return lines


def _light(sections, kind, outs):
    names = {"rgbww": ("red", "green", "blue", "cold_white", "warm_white"), "cwww": ("cold_white", "warm_white"),
             "rgbw": ("red", "green", "blue", "white"), "rgb": ("red", "green", "blue"),
             "monochromatic": ("output",)}[kind]
    source = {"cold_white": "cold", "warm_white": "warm", "output": next(iter(outs))}
    lines = [f"platform: {kind}", "id: light_main", "name: Light"]
    if kind in ("rgbww", "cwww"):
        lines += ["cold_white_color_temperature: 6500 K", "warm_white_color_temperature: 2700 K"]
    if kind in ("rgbww", "rgbw"):
        lines.append("color_interlock: true")
    lines += [f"{n}: {outs[source.get(n, n)]}" for n in names]
    sections.setdefault("light", []).append(lines)


def _datapoint(sections, notes, dp):
    prop, number, writable = dp["property"], dp["id"], "w" in dp["mode"]
    kind, name = dp["type"], f"name: DP {number}"
    if kind == "bool":
        if writable:
            sections.setdefault("switch", []).append(["platform: tuya", name, f"switch_datapoint: {number}"])
        else:
            sections.setdefault("binary_sensor", []).append(["platform: tuya", name, f"sensor_datapoint: {number}"])
    elif kind == "value":
        if writable:
            sections.setdefault("number", []).append([
                "platform: tuya", name, f"number_datapoint: {number}", f"min_value: {prop.get('min', 0)}",
                f"max_value: {prop.get('max', 1000)}", f"step: {prop.get('step', 1)}"])
        else:
            sections.setdefault("sensor", []).append(["platform: tuya", name, f"sensor_datapoint: {number}"])
    elif kind == "enum" and writable and prop.get("range"):
        sections.setdefault("select", []).append([
            "platform: tuya", name, f"enum_datapoint: {number}", "options:",
            *[f"  {i}: {json.dumps(option)}" for i, option in enumerate(prop["range"])]])
    else:
        notes.append(f"# DP {number}: {kind} ({dp['mode']}) is not mapped"
                     + (f", range {prop['range']}" if prop.get("range") else "") + ".")


def esphome_config(profile, chip=None, name=None):
    """A first ESPHome configuration from the Tuya configuration: pins as outputs, lights, buttons, the
    datapoints of a Tuya MCU. Rudimentary on purpose: names, calibration and anything the Tuya configuration
    doesn't say are left for you."""
    chip = chip or chip_of(profile)
    platform, board = ESPHOME_BOARDS[chip]
    values = profile["values"]
    by_role = {}
    for pin in profile["pins"]:
        by_role.setdefault(pin["role"], []).append(pin)
    sections, notes = {}, []  # top-level key -> blocks (lists of lines, the first one after the "- ")

    def add(section, *lines):
        sections.setdefault(section, []).append(list(lines))

    strip = profile["leds"] and any(p["key"] == "mosi" for p in profile["pins"])

    for pin in by_role.get("relay", []):
        add("switch", "platform: gpio", f"id: relay_{pin['order'] or 1}", f"name: Relay {pin['order'] or 1}",
            *_pin(pin["pin"], pin["level"] == 0), "restore_mode: RESTORE_DEFAULT_OFF")
    for pin in by_role.get("led", []):
        add("switch", "platform: gpio", f"id: led_{pin['order'] or 1}", f"name: LED {pin['order'] or 1}",
            *_pin(pin["pin"], pin["level"] == 0))
    for pin in by_role.get("button", []):
        function = values.get(pin["key"][:-len("pin_pin")] + "sfunc") if pin["key"].endswith("pin_pin") else None
        label = pin["key"] + (f", function {function}" if function else "")
        # Buttons pull to ground unless the configuration says active high.
        add("binary_sensor", "platform: gpio", f"name: Button {pin['order'] or 1}  # {label}",
            *_pin(pin["pin"], pin["level"] != 1, "INPUT_PULLUP"))
    if by_role.get("status_led"):
        led = by_role["status_led"][0]
        sections["status_led"] = [_pin(led["pin"], led["level"] == 0)]
    if by_role.get("ir"):
        sections["remote_receiver"] = [["pin:", f"  number: P{by_role['ir'][0]['pin']}", "  mode: INPUT_PULLUP",
                                        "dump: all"]]
    for pin in by_role.get("mic", []):
        notes.append(f"# Microphone on P{pin['pin']} ({pin['key']}): analog, not configured.")

    if all(by_role.get(role) for role in ("cf", "cf1", "sel")):
        add("sensor", "platform: hlw8012", "model: BL0937",
            "sel_pin:", f"  number: P{by_role['sel'][0]['pin']}", "  inverted: true",
            "cf_pin:", f"  number: P{by_role['cf'][0]['pin']}", "  inverted: true",
            "cf1_pin:", f"  number: P{by_role['cf1'][0]['pin']}", "  inverted: true",
            "# Calibration of most LSC plugs, measure your own.",
            "current_resistor: 0.00107", "voltage_divider: 803.059", "update_interval: 2s",
            "current:", "  name: Current", "voltage:", "  name: Voltage", "power:", "  name: Power",
            "energy:", "  name: Energy")

    colours = {r for r in ("red", "green", "blue", "cold", "warm") if r in by_role}
    if "clock" in by_role and "data" in by_role:
        # An LED driver on two wires. The configuration does not name the chip, but the keys of its currents do
        # (as upk2esphome reads them): dccur, dwcur, drgbcur are the BP5758D's.
        driver = i2c_driver(values)
        if driver != "BP5758D":
            keys = ", ".join(I2C_DRIVERS.get(driver, ())) or "none of the known current keys"
            notes.append(f"# LED driver on two wires (P{by_role['clock'][0]['pin']} clock, P{by_role['data'][0]['pin']} data): "
                         + (f"the keys of the {driver} are in the configuration ({keys}), this tool writes no outputs for it."
                            if driver else "no current key names the chip (dccur/dwcur/drgbcur: BP5758D), add the outputs by hand."))
        else:
            sections["bp5758d"] = [[f"clock_pin: P{by_role['clock'][0]['pin']}", f"data_pin: P{by_role['data'][0]['pin']}"]]
            # The channels count from 0 in the Tuya configuration, from 1 (OUT1..OUT5) in ESPHome.
            outs, current = {}, {"cold": values.get("dccur"), "warm": values.get("dwcur")}
            for role, key in {"red": "iicr", "green": "iicg", "blue": "iicb", "cold": "iicc", "warm": "iicw"}.items():
                if values.get(key, "").isdigit():
                    outs[role] = f"output_{role}"
                    amps = current.get(role, values.get("drgbcur"))
                    add("output", "platform: bp5758d", f"id: output_{role}", f"channel: {int(values[key]) + 1}",
                        *([f"current: {amps}"] if amps and amps.isdigit() else []))
            if {"red", "green", "blue", "cold", "warm"} <= set(outs):
                _light(sections, "rgbww", outs)
            elif {"red", "green", "blue"} <= set(outs):
                _light(sections, "rgb", outs)
            elif {"cold", "warm"} <= set(outs):
                _light(sections, "cwww", outs)
            else:
                notes.append("# No usable iicr/iicg/iicb/iicc/iicw channels in the configuration: add the outputs by hand.")
    elif colours:
        outs = {}
        for role in ("red", "green", "blue", "cold", "warm"):
            if role in by_role:
                outs[role] = f"output_{role}"
                add("output", "platform: libretiny_pwm", f"id: output_{role}", f"pin: P{by_role[role][0]['pin']}")
        rgb = {"red", "green", "blue"} <= set(outs)
        whites = set(outs) & {"cold", "warm"}
        if rgb and len(whites) == 2:
            _light(sections, "rgbww", outs)
        elif rgb and len(whites) == 1:
            outs["white"] = outs.pop(whites.pop())
            _light(sections, "rgbw", outs)
        elif rgb:
            _light(sections, "rgb", outs)
        elif len(whites) == 2:
            _light(sections, "cwww", outs)
        elif len(outs) == 1:
            _light(sections, "monochromatic", outs)
    if strip:
        data = next(p for p in profile["pins"] if p["key"] == "mosi")
        light = ["platform: beken_spi_led_strip", f"pin: P{data['pin']}", "chipset: WS2812  # or SM16703",
                 f"num_leds: {profile['leds']}", "name: LED Strip", "rgb_order: GRB"]
        if platform != "bk72xx":
            notes.append("# Addressable LEDs: beken_spi_led_strip only exists on the Beken chips.")
        if data["pin"] != 16:
            notes.append(f"# The SPI driver only works on P16, the data line is on P{data['pin']}.")
        if by_role.get("power"):
            power = by_role["power"][0]
            add("power_supply", "id: led_supply", *_pin(power["pin"], power["level"] == 0))
            light.append("power_supply: led_supply")
        add("light", *light)

    if profile["mcu_baud"]:
        tx, rx = MCU_UART.get(platform, ("<tx pin>", "<rx pin>"))
        add("uart", "id: mcu_uart", f"tx_pin: {tx}", f"rx_pin: {rx}", f"baud_rate: {profile['mcu_baud']}")
        sections["tuya"] = [["uart_id: mcu_uart"]]
        if not profile["datapoints"]:
            notes.append("# A Tuya MCU does the work, but there is no datapoint schema (never paired with the cloud):"
                         " the datapoints it reports are in the log of the Action Smart-Home Custom Firmware / dump firmware.")
        for dp in profile["datapoints"]:
            _datapoint(sections, notes, dp)

    ident = profile["product_key"] or values.get("module", "") or "device"
    out = [
        "# From the Tuya configuration of the original firmware (tools/tuya_profile.py --esphome).",
        f"# Module {values.get('module', '?')}, product key {profile['product_key'] or '?'}. Rudimentary: check every pin.",
        *notes, "", "esphome:", f"  name: {name or 'upk2esphome-' + re.sub('[^a-z0-9]+', '-', ident.lower()).strip('-')}", "",
        f"{platform}:", f"  board: {board}",
    ]
    # Single blocks of these are a mapping, the others a list.
    single = ("bp5758d", "status_led", "remote_receiver", "tuya")
    for key, blocks in sections.items():
        out += ["", f"{key}:"]
        if key in single and len(blocks) == 1:
            out += ["  " + line for line in blocks[0]]
            continue
        for block in blocks:
            out.append("  - " + block[0])
            out += ["    " + line for line in block[1:]]
    return "\n".join(out).rstrip() + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("dump", help="flash dump of the device, or only its Tuya storage; a file or a URL")
    parser.add_argument("--base", default="0", help="flash address of the first byte of the dump, e.g. 0x1F5000 "
                                                      "for a dump of only the Tuya storage (default 0)")
    parser.add_argument("--device-file", action="store_true", help="also write a device file to start from")
    parser.add_argument("--esphome", action="store_true",
                        help="also write a plain ESPHome configuration, only the hardware (like upk2esphome)")
    parser.add_argument("--save-config", metavar="FILE", help="write the original configuration (pins, product, "
                                                              "datapoints; no secrets) to a JSON file")
    parser.add_argument("--schema", action="store_true",
                        help="fetch the datapoints from the schema service when the dump has none")
    parser.add_argument("--with-license", action="store_true",
                        help="with --schema: also send UUID and auth key of the device (never printed or saved)")
    parser.add_argument("--schema-service", default=SCHEMA_SERVICE, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if AES is None:
        sys.exit("needs pycryptodome: pip install pycryptodome")
    storage = Storage(load_dump(args.dump))
    profile = profile_of(storage)
    if profile is None:
        print("No Tuya storage in the flash (erased, or never written by the original firmware).")
        return 1
    profile["address"] += int(args.base, 0)
    if not profile["datapoints"] and not args.schema:
        found = cached_schema(profile["schema_id"])
        if found is not None:
            profile.update(datapoints=found[0], schema_source="cache", schema_id=found[1]["schema_id"],
                           category=found[1]["category"], category_name=found[1]["category_name"],
                           product_name=found[1]["name"])
    if args.schema and not profile["datapoints"]:
        datapoints, details, error = fetch_schema(storage, profile["schema_id"], args.with_license,
                                                  args.schema_service)
        if error:
            print(f"Schema service: {error}", file=sys.stderr)
        else:
            came_from_cache = cached_schema(details["schema_id"]) is not None
            if not came_from_cache:
                save_schema(datapoints, details)  # the next device with this schema needs no service
            profile.update(datapoints=datapoints, schema_source="cache" if came_from_cache else "service",
                           schema_id=details["schema_id"],
                           category=details["category"], category_name=details["category_name"],
                           product_name=details["name"])
    elif args.schema:
        print("Schema service: not asked, the dump has the schema", file=sys.stderr)
    if args.save_config:
        with open(args.save_config, "w", encoding="utf-8") as handle:
            json.dump(profile, handle, indent=2)
            handle.write("\n")
    print("\n".join(describe(profile)))
    if args.esphome:
        print("\n--- ESPHome " + "-" * 64)
        print(esphome_config(profile))
    if args.device_file:
        text = device_file(profile)
        print("\n--- device file " + "-" * 60)
        print(text if text else "Nothing in the pins this project has a device type for (Tuya MCU, built-in pins).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
