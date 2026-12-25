#!/usr/bin/env python3
"""Turns an entry of the Tuya Cloudcutter database into a device file of this project.

    python cloudcutter_profile.py lsc-3204432-moodlight-rgbw-bulb.json
    python cloudcutter_profile.py lsc-*.json -o ../devices/incomplete/          one file per entry, in a folder
    python cloudcutter_profile.py entry.json -o "../devices/light/3204432 - Mood Light.yaml"

The entries are the files of https://github.com/tuya-cloudcutter/tuya-cloudcutter.github.io (folder devices/):
name, manufacturer, the firmware profiles, the datapoint schema and `device_configuration`, the pins and
settings of the original Tuya firmware (the same as user_param_key, see tuya_profile.py). A firmware profile
(folder profiles/) is accepted too, it only tells the chip. So is a bare device configuration.

Only what the data says without a doubt is written, everything else is a comment for you to decide:

  light type   the category of the configuration (0501 C, 0502 CW, 0503 RGB, 0504 RGBC, 0505 RGBCW) has to
               agree with its `cmod` and with the pins that exist. If not, no light type is chosen.
  pins         red, green, blue, cold, warm (r_pin, g_pin, b_pin, c_pin, w_pin), the white of an RGB + C light
               is c_pin; relays, status LED, button and the BL0937 pins of plugs; the buttons, the IR receiver
               (ir, irpin), the microphone and the LED supply (ctrl_pin) of lights. Numbered like the chip:
               P<n> for the Beken chips. Other chips are not translated.
  chip         from the firmware profile and the module name (CB = BK7231N, WB = BK7231T), when both agree.
  not written  datapoints of a Tuya MCU (no standard in the schema, only the numbers), the colour order and
               chipset of addressable LEDs, the calibration of a BL0937, LED driver chips other than the
               BP5758D, relays that are switched by two pins.

The pins and levels are from the original firmware: nothing here is tested with this project, it is a start.
Check the comments of the file before it goes into devices/. Needs nothing but Python 3.
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tuya_profile import i2c_driver, pins_of  # noqa: E402  (the same pin keys as the flash reader)

# The comment of the firmware (device info) holds this URL and is limited to 255 bytes: the site, not the file.
DATABASE = "https://tuya-cloudcutter.github.io/"

# category of the configuration -> (cmod, light package, pins that have to exist). 0501 (one white) has no
# package in this project.
CATEGORIES = {
    "0501": ("c", None, ("cold",)),
    "0502": ("cw", "pwm/cwww", ("cold", "warm")),
    "0503": ("rgb", "pwm/rgb", ("red", "green", "blue")),
    "0504": ("rgbc", "pwm/rgbw", ("red", "green", "blue", "cold")),
    "0505": ("rgbcw", "pwm/rgbww", ("red", "green", "blue", "cold", "warm")),
}
CMODS = {cmod: category for category, (cmod, _, _) in CATEGORIES.items()}

# The roles pins_of() does not know. The key `ir` is the IR receiver of the light configurations.
EXTRA_ROLES = {"ir": "ir"}

# The function of the extra buttons of a light (kNpin_sfunc), see tuya_profile.device_file.
BUTTON_FUNCTIONS = {"4": "device_pin_mode_button", "6": "device_pin_music_button"}

BEKEN = ("bk7231n", "bk7231t", "bk7238")
SLUG_CHIPS = re.compile(r"(?:^|-)(bk7231[nst]|bk7238|rtlbn|rtl8720cf)(?:-|$)")


# --- reading the entry ----------------------------------------------------------------------

def load(path):
    """-> (name of the file, entry); the entry is the device, a firmware profile or a bare configuration."""
    with open(path, encoding="utf-8") as handle:
        entry = json.load(handle)
    if not isinstance(entry, dict):
        raise ValueError("not a Cloudcutter entry: the top level is not an object")
    if "device_configuration" not in entry and ("firmware" in entry or "schemas" in entry):
        return Path(path).name, entry
    if "device_configuration" not in entry and any(key.endswith("_pin") or key in ("module", "cmod") for key in entry):
        return Path(path).name, {"device_configuration": entry}
    return Path(path).name, entry


def chip_of(entry, configuration):
    """-> (chip, note): the chip when profile and module agree, else None and why."""
    module = str(configuration.get("module", "")).upper()
    seen = set()
    for slug in entry.get("profiles", []):
        found = SLUG_CHIPS.search(slug)
        if found:
            seen.add(found.group(1))
    firmware = entry.get("firmware", {})
    if firmware.get("chip"):
        seen.add(firmware["chip"].lower())

    def by_module():
        if module.startswith("T1"):
            return "bk7238"
        if module.startswith("CB"):
            return "bk7231n"
        if module.startswith("WB") and not module.startswith("WBR"):
            return "bk7231t"  # the WBR modules are Realtek
        return None

    if not seen:
        chip = by_module()
        return chip, None if chip else f"the module {module or 'is not named'}: the chip is not known"
    if len(seen) > 1 and seen != {"bk7231s", "bk7231t"}:
        return None, f"the firmware profiles name different chips ({', '.join(sorted(seen))})"
    name = sorted(seen)[0]
    chip = {"bk7231n": "bk7231n", "bk7231s": "bk7231t", "bk7231t": "bk7231t", "bk7238": "bk7238",
            "rtlbn": "rtl8710bn"}.get(name)
    if chip is None:
        return None, f"{name} has no board file in this project"
    expected = by_module()
    if module and expected and expected != chip:
        return None, f"the profile says {name}, the module {module} says {expected}"
    return chip, None


def firmware_of(entry):
    """The versions of the firmware profiles: ['oem-bk7231n-light-ty-1.2.16-sdk-2.3.1-40.00', ...]."""
    found = list(entry.get("profiles", []))
    firmware = entry.get("firmware")
    if firmware:
        found.append(f"{firmware.get('name', '?')} {firmware.get('version', '?')} (SDK {firmware.get('sdk', '?')},"
                     f" {firmware.get('chip', '?')})")
    return found


# --- the configuration -> a device ------------------------------------------------------------

class Device:
    """What was found out: the package, the substitutions, and the things to look at."""

    def __init__(self):
        self.packages = []       # (key, path or None, comment)
        self.subs = []           # (key, value, comment) or ("#", text)
        self.notes = []          # warnings, written at the top of the file
        self.unused = []         # pins of the configuration that nothing here uses
        self.kind = None
        self.description = ""

    def sub(self, key, value, comment=""):
        self.subs.append((key, value, comment))

    def blank(self):
        self.subs.append(("", "", ""))

    def comment(self, text):
        self.subs.append(("#", text, ""))


def analyse(entry, article=None):
    configuration = entry.get("device_configuration") or {}
    values = {key: str(value) for key, value in configuration.items()}
    device = Device()
    chip, chip_note = chip_of(entry, configuration)
    device.chip, device.chip_note = chip, chip_note
    if chip_note:
        device.notes.append(f"Board not chosen: {chip_note}.")
    beken = chip in BEKEN

    pins = pins_of(values)
    for key, role in EXTRA_ROLES.items():
        if values.get(key, "").isdigit():
            pins.append({"key": key, "pin": int(values[key]), "role": role, "order": 0,
                         "level": None if values.get(key + "_lv") is None else int(values[key + "_lv"] != "0")})
    by_role = {}
    for pin in pins:
        by_role.setdefault(pin["role"], []).append(pin)
    named = {pin["key"] for pin in pins}

    def name(pin):
        if beken:
            return f"P{pin['pin']}"
        return f"<pin {pin['pin']}>"

    used = set()

    def use(pin, key="", comment=""):
        """Marks a pin as used; with a key it is also written as a substitution."""
        used.add(pin["key"])
        if key:
            device.sub(key, name(pin), comment)

    if configuration and not beken and chip:
        device.notes.append("The pin numbers of the Tuya configuration are not translated for this chip: "
                            "they are written as <pin n>.")

    # Which kind of device? The relays decide a plug, the category and pins decide a light.
    colours = {role for role in ("red", "green", "blue", "cold", "warm") if role in by_role}
    latching = any(re.fullmatch(r"rl_(on|off)\d*_pin|relay_pin", key) for key in values)
    category, cmod = values.get("category", ""), values.get("cmod", "")

    if latching and not colours:
        device.notes.append("The relay is switched by a pin for on and one for off, or is called relay_pin: "
                            "that is not a relay of this project, no device type chosen.")
    elif by_role.get("relay") and not colours:
        socket(device, by_role, name, use, values, configuration)
    elif colours or category in CATEGORIES or cmod in CMODS:
        light(device, by_role, name, use, values, configuration, category, cmod, colours, chip)
    else:
        device.notes.append("No pins for a relay or a light in the configuration: either a Tuya MCU does the work "
                            "(the pins are then not in the database), or the pins are built into the original "
                            "firmware. No device type chosen.")

    device.unused = [pin for pin in pins if pin["key"] not in used]
    # Pins the roles above do not know (relay_pin, alarm_pin, ...), listed so nothing is lost.
    known = {pin["key"] for pin in pins}
    for key, value in values.items():
        if value.isdigit() and key not in known and (key.endswith("_pin") or key in ("mosi", "ir", "irpin")):
            device.unused.append({"key": key, "pin": int(value), "role": "?", "order": 0, "level": None})
    return device


def socket(device, by_role, name, use, values, configuration):
    relays = sorted(by_role["relay"], key=lambda pin: pin["order"])
    if len(relays) > 12:
        device.notes.append("More than 12 relays: no device type chosen.")
        return
    device.kind = "socket"
    device.description = f"{len(relays)} relay{'s' if len(relays) > 1 else ''}"
    device.packages.append(("socket", "socket/power_socket.yaml", ""))
    device.sub("device_pin_socket_relays", "[" + ", ".join(name(pin) for pin in relays) + "]")
    for pin in relays:
        use(pin)
    if any(pin["level"] == 0 for pin in relays):
        device.notes.append("A relay is switched with a low level (rl*_lv is 0): this project switches them high. "
                            "Check the relay before you power it.")

    leds = sorted(by_role.get("led", []), key=lambda pin: pin["order"])
    if leds and len(leds) == len(relays):
        device.sub("device_pin_socket_leds", "[" + ", ".join(name(pin) for pin in leds) + "]", "one LED per socket")
        for pin in leds:
            use(pin)
        levels = {pin["level"] for pin in leds}
        if levels == {0}:
            device.sub("device_socket_leds_inverted", "true", "the LEDs light up when the pin is pulled low")
        elif levels == {1}:
            device.sub("device_socket_leds_inverted", "false", "the LEDs light up when the pin is high")
        else:
            device.notes.append("The level of the socket LEDs (led*_lv) is not in the configuration: "
                                "device_socket_leds_inverted left at its default.")
    elif leds:
        device.notes.append(f"{len(leds)} LED pins for {len(relays)} relays: the LEDs are not set up "
                            "(this project wants one LED per socket).")

    button = first_of(by_role, "button")
    if button:
        use(button, "device_pin_button")
        if button["level"] == 1:
            device.notes.append("The button is active high in the original (a *_lv of 1): this project reads it "
                                "as pulled to ground.")
    status = first_of(by_role, "status_led")
    if status:
        use(status, "device_pin_status_led")
        if status["level"] is not None:
            device.sub("device_status_led_inverted", "true" if status["level"] == 0 else "false")

    energy = [first_of(by_role, role) for role in ("sel", "cf", "cf1")]
    if all(energy):
        for pin, key in zip(energy, ("device_pin_bl0937_sel", "device_pin_bl0937_cf", "device_pin_bl0937_cf1")):
            use(pin, key)
        device.comment("Energy monitoring: the calibration is not in the database, measure it with a load of "
                       "known power (device_energy_current_resistor, device_energy_voltage_divider).")
    elif any(energy):
        device.notes.append("Only part of the BL0937 pins (ele, vi, sel) are in the configuration: "
                            "no energy monitoring set up.")


def light(device, by_role, name, use, values, configuration, category, cmod, colours, chip):
    device.kind = "light"
    # The category and cmod have to agree with each other, and with the pins.
    if category and cmod and CATEGORIES.get(category, (None,))[0] != cmod:
        device.notes.append(f"Category {category} and cmod {cmod} of the configuration disagree: "
                            "no light type chosen.")
        return
    cmod = cmod or CATEGORIES.get(category, (None,))[0] or ""
    if category and category not in CATEGORIES:
        device.notes.append(f"Category {category} is not one of the light categories (0501..0505): "
                            "no light type chosen.")
        return

    addressable = values.get("mosi", "").isdigit() and values.get("LedNum", "").isdigit()
    if addressable:
        return addressable_strip(device, by_role, name, use, values, cmod, chip)

    if values.get("iicscl", "").isdigit() and values.get("iicsda", "").isdigit():
        return led_driver(device, by_role, name, use, values, cmod)

    if cmod not in CMODS:
        device.notes.append("No cmod / category in the configuration: no light type chosen.")
        return
    _, package, needed = CATEGORIES[CMODS[cmod]]
    if package is None:
        device.notes.append("One white LED only (category 0501): this project has no light type for it.")
        return
    missing = [role for role in needed if role not in by_role]
    extra = colours - set(needed)
    if missing or extra:
        device.notes.append(f"The pins do not fit {cmod} (missing: {', '.join(missing) or 'none'}, too many: "
                            f"{', '.join(sorted(extra)) or 'none'}): no light type chosen.")
        return
    device.description = {"cwww": "tunable white on two PWM pins", "rgb": "RGB on three PWM pins",
                           "rgbw": "RGB and one white on four PWM pins",
                           "rgbww": "RGB and tunable white on five PWM pins"}[package.split("/")[1]]
    device.packages.append(("light", "light/" + package + ".yaml", ""))
    rgbw = package.endswith("rgbw")
    keys = {"red": "device_pin_red", "green": "device_pin_green", "blue": "device_pin_blue",
            "cold": "device_pin_white" if rgbw else "device_pin_cold_white", "warm": "device_pin_warm_white"}
    inverted = []
    for role in needed:
        pin = first_of(by_role, role)
        use(pin, keys[role], "the white LED" if rgbw and role == "cold" else "")
        if pin["level"] == 0:
            inverted.append(pin["key"])
    if inverted:
        device.notes.append(f"{', '.join(inverted)} switch with a low level in the original: the PWM outputs of "
                            "this project can not be inverted.")
    if values.get("pwmhz", "").isdigit() and values["pwmhz"] != "1000":
        device.comment(f"The original firmware dims at {values['pwmhz']} Hz (pwmhz), this project at 1000 Hz by "
                       f"default. Raise it with device_pwm_frequency: {values['pwmhz']}Hz if the light flickers.")
    optional_hardware(device, by_role, use, values, microphone=False)


def first_of(by_role, role):
    """The first pin of a role, None when there is none."""
    found = by_role.get(role, [])
    return found[0] if found else None


def optional_hardware(device, by_role, use, values, microphone):
    """Buttons, IR receiver, LED supply and microphone of a light."""
    buttons = by_role.get("button", [])
    main = next((pin for pin in buttons if pin["key"] == "key_pin"), None)
    if main is None and len(buttons) == 1:
        main = buttons[0]
    if main:
        use(main, "device_pin_power_button")
        if main["level"] == 1:
            device.notes.append("The button is active high in the original: this project reads it as pulled to "
                                "ground.")
    for pin in buttons:
        match = re.fullmatch(r"k(\d+)pin_pin", pin["key"])
        function = values.get(f"k{match.group(1)}pin_sfunc") if match else None
        if function in BUTTON_FUNCTIONS:
            use(pin, BUTTON_FUNCTIONS[function], f"function {function} in the original")
    if by_role.get("ir"):
        use(by_role["ir"][0], "device_pin_ir_receiver")
    if by_role.get("power"):
        use(by_role["power"][0], "device_pin_power_supply", "switches the supply of the LEDs")
        if by_role["power"][0]["level"] == 0:
            device.notes.append("The LED supply is switched with a low level (ctrl_lv is 0): check "
                                "lib/light/hardware/power_supply.yaml.")
    if by_role.get("mic") and microphone:
        use(by_role["mic"][0], "device_pin_microphone")


def addressable_strip(device, by_role, name, use, values, cmod, chip):
    count = int(values["LedNum"])
    data = int(values["mosi"])
    device.packages.append(("light", "light/addressable/led_strip.yaml", ""))
    device.sub("device_led_count", str(count), "LedNum of the original, count the LEDs of your strip")
    white = by_role.get("cold") and by_role.get("warm")
    if white and cmod == "rgbcw":
        device.description = "addressable RGB LEDs and cold and warm white LEDs on PWM pins"
        device.sub("device_led_driver", "rgb_cct", "one light with a colour mode and a white mode")
        use(first_of(by_role, "cold"), "device_pin_cold_white")
        use(first_of(by_role, "warm"), "device_pin_warm_white")
    elif not colours_of(by_role) and cmod in ("rgb", "rgbcw", "rgbc", ""):
        device.description = "addressable RGB LEDs"
        if cmod in ("rgbcw", "rgbc"):
            device.notes.append(f"The category says {cmod}, the pins only an addressable strip: "
                                "check for white LEDs.")
    else:
        device.notes.append("Addressable LEDs together with PWM pins that do not fit the rgb_cct driver: "
                            "no light type chosen.")
        device.packages.pop()
        device.subs.pop()
        return
    if chip in BEKEN and data == 16:
        for pin in by_role.get("data", []):
            use(pin)
    if chip in BEKEN and data != 16:
        device.notes.append(f"The SPI driver of the Beken chips only works on P16, the data line is on P{data} "
                            "(mosi).")
    device.comment("Not in the database: chipset (device_led_chipset, WS2812 by default) and the order of the "
                   "colours (device_led_channel_colors, GRB by default).")
    optional_hardware(device, by_role, use, values, microphone=True)


def colours_of(by_role):
    return {role for role in ("red", "green", "blue") if role in by_role}


def led_driver(device, by_role, name, use, values, cmod):
    driver = i2c_driver(values)
    if driver != "BP5758D" or cmod != "rgbcw":
        device.notes.append(f"An LED driver on two wires (iicscl, iicsda): "
                            + (f"the keys of the {driver} are in the configuration, this project has no light "
                               "type for it" if driver else "no key of a current names the chip")
                            + ". No light type chosen.")
        return
    channels = {role: values.get(key) for role, key in
                {"red": "iicr", "green": "iicg", "blue": "iicb", "cold": "iicc", "warm": "iicw"}.items()}
    if not all(value and value.isdigit() for value in channels.values()):
        device.notes.append("The channels of the BP5758D (iicr, iicg, iicb, iicc, iicw) are not all in the "
                            "configuration: no light type chosen.")
        return
    device.description = "RGB and tunable white on a BP5758D LED driver"
    device.packages.append(("light", "light/bp5758d/rgbww.yaml", ""))
    device.sub("device_pin_clock", f"P{values['iicscl']}", "iicscl")
    device.sub("device_pin_data", f"P{values['iicsda']}", "iicsda")
    keys = {"red": "iicr", "green": "iicg", "blue": "iicb", "cold": "iicc", "warm": "iicw"}
    names = {"red": "red", "green": "green", "blue": "blue", "cold": "cold_white", "warm": "warm_white"}
    for role, value in channels.items():
        device.sub(f"device_bp5758d_channel_{names[role]}", f'"{int(value) + 1}"',
                   f"{keys[role]} {value}, the configuration counts from 0")
    currents = {key: values[key] for key in ("drgbcur", "dccur", "dwcur") if key in values}
    if currents:
        device.comment("Currents of the original firmware: " + ", ".join(f"{k} {v}" for k, v in currents.items())
                       + ". Not taken over: raise device_bp5758d_current_color / _white with the LEDs in sight.")
    for pin in by_role.get("clock", []) + by_role.get("data", []):
        use(pin)
    optional_hardware(device, by_role, use, values, microphone=False)


# --- writing the file -------------------------------------------------------------------------

def article_of(filename, entry):
    for text in (filename, entry.get("name", "")):
        found = re.search(r"(?:^|[^0-9])(\d{6,7})(?:[^0-9]|$)", text)
        if found:
            return found.group(1)
    return None


def title_of(entry, article):
    """'3202087 970766 Smart Plug CB2S v1.1.7' -> 'Smart Plug'. A start, check it."""
    text = entry.get("name", "")
    text = re.sub(r"\b\d{5,}\b", " ", text)
    text = re.sub(r"\bv?\d+(\.\d+){1,}\b", " ", text, flags=re.I)
    text = re.sub(r"\b(CB|WB|T1)[0-9A-Z]{1,4}\b", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    # Typos of the database, and the lumen written together with the number.
    text = text.replace("Oudoor", "Outdoor")
    text = re.sub(r"(\d+)\s*Lumen", lambda found: found.group(1) + " lm", text, flags=re.I)
    return text or "<name>"


def schema_lines(entry):
    lines = []
    for schema_id, schema in (entry.get("schemas") or {}).items():
        lines += [f"The datapoint schema of the original firmware (schema id {schema_id}):", ""]
        for dp in sorted(schema, key=lambda item: item.get("id", 0)):
            prop = dp.get("property", {})
            kind = prop.get("type", dp.get("type", "?"))
            text = f"  {dp.get('id'):>3}  {kind:<7} {dp.get('mode', ''):<3}"
            if kind == "value":
                text += f" {prop.get('min')}..{prop.get('max')} step {prop.get('step')} scale {prop.get('scale')}"
            elif kind == "string":
                text += f" max {prop.get('maxlen')}"
            elif kind == "enum" and prop.get("range"):
                text += " " + ", ".join(f"{i} {option}" for i, option in enumerate(prop["range"]))
            elif kind == "bitmap":
                text += f" {prop.get('label', '')}"
            lines.append(text.rstrip())
        lines.append("")
    return lines[:-1] if lines else lines


def render(members, device, article, suffix=""):
    """The device file. `members` are the (file name, entry) pairs of the database that have these pins."""
    filename, entry = members[0]
    configuration = entry.get("device_configuration") or {}
    module = str(configuration.get("module", "")).upper()
    manufacturer = entry.get("manufacturer", "")
    brand = "LSC Smart Connect" if manufacturer.upper() == "LSC" else manufacturer or "<brand>"
    title = title_of(entry, article)
    key = entry.get("key", "")
    product_key = key[3:] if re.fullmatch(r"key[a-z0-9]{16}", key) else ""

    out = [f"# {brand} {title} (Action {article or '<article number>'})"]
    detail = device.description or "device type not chosen, see the notes below"
    chip = (device.chip or "").upper()
    out.append(f"# {detail}" + (f", {module} module" if module else "") + (f" ({chip})" if chip else "") + ".")
    names = ", ".join(name for name, _ in members)
    out += ["#", "# EXPERIMENTAL, not tested with this project yet: made by tools/cloudcutter_profile.py from the pins of",
            "# the original firmware in the Tuya Cloudcutter database (" + names + "),",
            "# nobody has run this firmware on the device. Check every pin before it goes anywhere near a device.",
            "# Research: the tuya-cloudcutter project and the people who add devices to its database, https://tuya-cloudcutter.github.io/",
            "#"]
    if device.notes:
        out += ["# To look at:"] + [f"#   - {note}" for note in device.notes] + ["#"]
    facts = []
    if product_key:
        facts.append(f'"pk": "{product_key}"   product key')
    for slug in dict.fromkeys(slug for _, member in members for slug in firmware_of(member)):
        facts.append(f"firmware profile: {slug}")
    for key_name in ("category", "cmod", "module", "pwmhz", "LedNum"):
        if key_name in configuration:
            facts.append(f"{key_name}: {configuration[key_name]}")
    if facts:
        out += ["# Database entry"] + [f"#   {fact}" for fact in facts] + ["#"]
    schema = schema_lines(entry)
    for _, member in members[1:]:
        extra = schema_lines(member)
        if extra and extra != schema and extra[0] not in schema:
            schema += [""] + extra
    if schema:
        out += ["# " + schema[0]] + [("# " + line).rstrip() for line in schema[1:]] + ["#"]
    if device.unused:
        out += ["# Pins of the configuration that this file does not use:"]
        for pin in device.unused:
            level = "" if pin["level"] is None else (", active high" if pin["level"] else ", active low")
            out.append(f"#   P{pin['pin']:<3} {pin['key']}{level}")
        out.append("#")
    out.pop()  # the last "#" line
    out.append("")

    # The first package is the kind of device (device_type), further ones come on top.
    out.append("packages:")
    out.append("  device: !include ../../lib/device.yaml")
    for package_key, path, comment in device.packages[1:]:
        out.append(f"  {package_key}: !include ../../lib/{path}" + (f"  # {comment}" if comment else ""))
    out += ["", "substitutions:"]
    out.append(f"  device_chip: {device.chip}" if device.chip else "  # device_chip: <chip>       (a file in lib/boards)")
    if device.packages:
        _, path, comment = device.packages[0]
        out.append(f"  device_type: {path.removesuffix('.yaml')}" + (f"  # {comment}" if comment else ""))
    else:
        out.append("  # device_type: light/<type>  (or socket/power_socket)")
    out += ["", f"  device_product_name: {title}",
            f"  # device_product_names: {{ de: <name in German> }}",
            f"  device_product_id: {(article or '<article number>') + suffix}",
            "  device_researched_by: Tuya Cloudcutter",
            f"  device_reference:     {DATABASE}", ""]
    for key_name, value, comment in device.subs:
        if key_name == "":
            out.append("")
        elif key_name == "#":
            out += ["  # " + part for part in wrap(value)]
        else:
            out.append(f"  {key_name}: {value}" + (f"  # {comment}" if comment else ""))
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + "\n"


def wrap(text, width=100):
    words, lines, line = text.split(), [], ""
    for word in words:
        if line and len(line) + len(word) + 1 > width:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return lines + [line] if line else lines


def file_name(entry, device, article):
    clean = re.sub(r'[<>:"/\\|?*]', "", title_of(entry, article))
    return f"{article or 'device'} - {clean}.yaml"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("entries", nargs="+", metavar="entry.json", help="entries of the Cloudcutter database")
    parser.add_argument("-o", "--output", metavar="PATH",
                        help="a file (one device) or a folder (named '<article> - <name>.yaml'); default: print")
    parser.add_argument("--article", help="the Action article number, when the file name does not say it")
    parser.add_argument("--only-typed", action="store_true",
                        help="skip the entries for which no device type could be chosen")
    parser.add_argument("--force", action="store_true", help="overwrite existing files")
    args = parser.parse_args(argv)

    # Entries of one article that give the same pins are one device (firmware versions of the same hardware);
    # different pins are different hardware: 3202086.1, 3202086.2, ...
    groups = {}  # (article, what was found) -> [(file name, entry)]
    devices = {}
    status = 0
    for path in args.entries:
        try:
            filename, entry = load(path)
        except (OSError, ValueError) as error:  # json.JSONDecodeError is a ValueError
            print(f"{path}: {error}", file=sys.stderr)
            status = 1
            continue
        article = args.article or article_of(filename, entry)
        device = analyse(entry, article)
        if args.only_typed and not device.packages:
            print(f"{filename}: skipped, {device.notes[0] if device.notes else 'no device type chosen'}", file=sys.stderr)
            continue
        key = (article, device.chip, tuple(device.packages), tuple((k, v) for k, v, _ in device.subs if k != "#"), tuple(device.notes))
        groups.setdefault(key, []).append((filename, entry))
        devices[key] = device
    per_article = {}
    for key in groups:
        per_article.setdefault(key[0], []).append(key)

    target = Path(args.output) if args.output else None
    folder = target is not None and (target.is_dir() or len(groups) > 1 or str(args.output).endswith(("/", "\\")))
    if target is not None and len(groups) > 1 and target.suffix == ".yaml":
        parser.error("several devices need a folder for -o")
    for article, keys in per_article.items():
        for number, key in enumerate(keys, 1):
            members, device = groups[key], devices[key]
            suffix = f".{number}" if len(keys) > 1 else ""
            text = render(members, device, article, suffix)
            if target is None:
                print(f"--- {', '.join(name for name, _ in members)} " + "-" * 20 if len(groups) > 1 else "", end="")
                print() if len(groups) > 1 else None
                print(text)
                continue
            destination = target / file_name(members[0][1], device, (article or "") + suffix) if folder else target
            if destination.exists() and not args.force:
                print(f"{destination} exists (--force overwrites it)", file=sys.stderr)
                status = 1
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(text, encoding="utf-8", newline="\n")
            print(f"{', '.join(name for name, _ in members)} -> {destination}"
                  + ("" if device.packages else "   (no device type chosen)"))
    return status


if __name__ == "__main__":
    sys.exit(main())
