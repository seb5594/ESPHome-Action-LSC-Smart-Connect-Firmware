"""Tests of the Action Smart-Home Custom Firmware: the device detection (components/device_detect)
and the Tuya configuration with the slot plan of the universal firmware
(components/tuya_profile).

The C++ code that decides runs without ESPHome: tests/device_detect/match.cpp,
probe.cpp and read_tuya_flash.cpp are built with g++ around it. The flash
images come from tests/device_detect/tuya_flash.py (needs pycryptodome).

    python -m unittest tests.test_device_detect
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
COMPONENTS = ROOT / "Action LSC Smart Connect Firmware" / "components"
COMPONENT = COMPONENTS / "device_detect"
PROFILE = COMPONENTS / "tuya_profile"
PROFILE_SOURCES = ["tuya_config.cpp", "json.cpp", "tuya_storage.cpp", "aes.cpp"]
CANDIDATES = ROOT / "Action LSC Smart Connect Firmware" / "lib" / "custom_firmware" / "candidates.yaml"
HERE = Path(__file__).resolve().parent / "device_detect"
STUBS = Path(__file__).resolve().parent / "stubs"
sys.path.insert(0, str(HERE))

# A device's own pins as Tuya would store them (OpenBeken's template importer).
TUYA_KEYS = {
    "relay": "rl{}_pin", "led": "led{}_pin", "status_led": "netled{}_pin", "button": "bt{}_pin",
    "red": "r_pin", "green": "g_pin", "blue": "b_pin", "cold": "c_pin", "warm": "w_pin", "white": "w_pin",
    "sel": "sel_pin_pin", "cf": "ele_pin", "cf1": "vi_pin", "ir": "infrr", "mic": "mic", "buzzer": "buzzer_io",
    "power": "ctrl_pin", "data": "mosi",
}
CORE_ROLES = {"relay", "red", "green", "blue", "cold", "warm", "white", "sel", "cf", "cf1", "buzzer", "data"}


def candidates_by_chip():
    chips = {}
    for entry in yaml.safe_load(CANDIDATES.read_text(encoding="utf-8")):
        chips.setdefault(entry["chip"], []).append(entry)
    return chips


def candidate_line(entry):
    pins = ";".join(f"{role}:{','.join(map(str, numbers))}" for role, numbers in entry.get("pins", {}).items())
    datapoints = ",".join(map(str, entry.get("tuya_mcu", [])))
    return f"{entry['build']}|{entry['kind']}|{pins}|{datapoints}|{entry.get('leds', 0)}"


def tuya_config(entry):
    config = {"Jsonver": "1.1.8", "module": "TEST"}
    for role, numbers in entry.get("pins", {}).items():
        if role in TUYA_KEYS:
            for order, number in enumerate(numbers, start=1):
                config[TUYA_KEYS[role].format(order)] = number
    if entry.get("leds"):
        config["LedNum"] = entry["leds"]
    return config


def tuya_can_describe(entry):
    """A pin per key: a lamp with two separate whites (Aurora) needs `w_pin` twice, no user_param_key says that."""
    keys = [TUYA_KEYS[role] for role in entry.get("pins", {}) if role in TUYA_KEYS]
    return bool(CORE_ROLES & set(entry.get("pins", {}))) and len(keys) == len(set(keys))


def same_hardware(a, b):
    return all(a.get(key) == b.get(key) for key in ("pins", "tuya_mcu", "leds"))


@unittest.skipUnless(shutil.which("g++"), "needs g++")
class DeviceDetectTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = Path(tempfile.mkdtemp(prefix="device-detect-"))

        # The components include each other as esphome/components/<name>/...
        (cls.build / "include" / "esphome").mkdir(parents=True)
        (cls.build / "include" / "esphome" / "components").symlink_to(COMPONENTS)
        (cls.build / "include" / "esphome" / "core").symlink_to(STUBS / "esphome" / "core")
        sources = {
            "match": [COMPONENT / "candidates.cpp", *(PROFILE / name for name in PROFILE_SOURCES)],
            "probe": [COMPONENT / "tuya_mcu_probe.cpp"],
            "read_tuya_flash": [PROFILE / name for name in PROFILE_SOURCES],
        }
        for name, files in sources.items():
            subprocess.run(
                ["g++", "-std=c++17", "-Wall", "-Werror", f"-I{cls.build / 'include'}", f"-I{COMPONENT}",
                 str(HERE / f"{name}.cpp"), *map(str, files), "-o", str(cls.build / name)],
                check=True,
            )
        cls.chips = candidates_by_chip()
        for chip, entries in cls.chips.items():
            (cls.build / f"{chip}.txt").write_text("\n".join(map(candidate_line, entries)) + "\n")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.build, ignore_errors=True)

    def match(self, chip, *steps):
        """The remaining builds after the last step, and whether it was certain."""
        out = subprocess.run([str(self.build / "match"), str(self.build / f"{chip}.txt"), *steps],
                             check=True, capture_output=True, text=True).stdout
        head, _, builds = out.strip().splitlines()[-1].rpartition(":")
        return builds.split(), head.endswith(" certain")

    # --- the Tuya configuration ------------------------------------------------

    def test_every_device_recognised_from_its_own_tuya_config(self):
        for chip, entries in self.chips.items():
            for entry in entries:
                if not tuya_can_describe(entry):
                    continue
                with self.subTest(build=entry["build"]):
                    config = ",".join(f"{key}={value}" for key, value in tuya_config(entry).items())
                    alive, certain = self.match(chip, "tuya:" + config)
                    twins = [other["build"] for other in entries if same_hardware(entry, other)]
                    self.assertTrue(certain, f"not certain, left: {alive}")
                    self.assertEqual(sorted(alive), sorted(twins))

    def test_relay_order_decides_between_the_power_strips(self):
        alive, certain = self.match("bk7231n", "tuya:rl1_pin=6,rl2_pin=7,rl3_pin=8,rl4_pin=14,bt1_pin=10,netled1_pin=23")
        self.assertEqual((alive, certain), (["3202888"], True))
        alive, certain = self.match("bk7231n", "tuya:rl1_pin=14,rl2_pin=6,rl3_pin=7,rl4_pin=8,bt1_pin=10,netled1_pin=23")
        self.assertEqual((alive, certain), (["3202887"], True))

    def test_unknown_device_matches_nothing(self):
        alive, certain = self.match("bk7231n", "tuya:rl1_pin=6,r_pin=7")
        self.assertEqual((alive, certain), ([], False))

    def test_config_without_pins_decides_nothing(self):
        alive, certain = self.match("bk7231n", "tuya:Jsonver=1.1.8,module=CB2S,crc=12")
        self.assertFalse(certain)
        self.assertEqual(len(alive), len(self.chips["bk7231n"]))

    def test_tuya_mcu_module_keeps_only_mcu_devices(self):
        alive, certain = self.match("bk7238", "tuya:Jsonver=1.0.0,baud=9600")
        self.assertEqual((sorted(alive), certain), (["3207853", "3224757"], False))

    # --- the Tuya MCU ------------------------------------------------------------

    def test_skyscape_certain_by_its_datapoints(self):
        self.assertEqual(self.match("bk7238", "mcu:yes:20,21,22,23,24,25,26,54,63,64"), (["3224757"], True))

    def test_standard_light_datapoints_are_not_enough(self):
        alive, certain = self.match("bk7238", "mcu:yes:20,21,22,23,24")
        self.assertEqual((alive, certain), ([], False))

    def test_silent_mcu_leaves_the_others(self):
        alive, _ = self.match("bk7238", "mcu:no")
        self.assertNotIn("3224757", alive)
        self.assertIn("3225769", alive)

    def probe(self, baud, fault="none"):
        """What the probe finds out about an MCU at this baud rate (0: there is none)."""
        out = subprocess.run([str(self.build / "probe"), str(baud), fault], check=True, capture_output=True,
                             text=True, timeout=20).stdout
        return dict(part.split("=", 1) for part in out.split())

    def test_an_mcu_is_found_at_both_baud_rates(self):
        for baud in (9600, 115200):
            with self.subTest(baud=baud):
                found = self.probe(baud)
                self.assertEqual((found["answered"], found["datapoints"]), ("1", "20,21"))
                self.assertEqual(found["product"], '{"p":"test","v":"1.0.0"}')

    def test_no_mcu_is_known_within_seconds(self):
        found = self.probe(0)
        self.assertEqual((found["answered"], found["datapoints"]), ("0", ""))
        self.assertLess(int(found["ms"]), 10000)

    def test_noise_that_looks_like_a_long_frame_hides_no_mcu(self):
        found = self.probe(9600, "noise")
        self.assertEqual((found["answered"], found["datapoints"]), ("1", "20,21"))

    def test_an_mcu_that_never_stops_reporting_ends_the_probe(self):
        found = self.probe(9600, "chatty")
        self.assertEqual((found["answered"], found["datapoints"]), ("1", "20,21"))
        self.assertLess(int(found["ms"]), 5000)

    # --- questions -----------------------------------------------------------------

    def test_kind_button_colour_narrow_the_mood_lights(self):
        alive, certain = self.match("bk7231n", "kind:light", "button:14", "colour:6:red")
        self.assertEqual((alive, certain), (["3204432"], False))
        alive, _ = self.match("bk7231n", "kind:light", "button:14", "colour:6:warm_white")
        self.assertEqual(alive, ["3004154"])
        alive, _ = self.match("bk7231n", "kind:light", "button:14", "colour:6:white")
        self.assertEqual(alive, ["3004154"])

    # --- why devices drop out (the debug log of the Action Smart-Home Custom Firmware) -------------------------

    def drops(self, chip, *steps):
        """Every device the steps rule out, with the reason the trace gives."""
        result = subprocess.run([str(self.build / "match"), str(self.build / f"{chip}.txt"), *steps],
                                check=True, capture_output=True, text=True,
                                env={**os.environ, "MATCH_TRACE": "1"})
        return dict(line[4:].split(": ", 1) for line in result.stderr.splitlines() if line.startswith("out "))

    def test_every_dropped_device_has_a_reason(self):
        steps = ("tuya:rl1_pin=6,rl2_pin=7,rl3_pin=8,rl4_pin=14,bt1_pin=10,netled1_pin=23",)
        for chip_steps in (("bk7231n", *steps), ("bk7231n", "kind:light", "button:14", "colour:6:red"),
                           ("bk7238", "mcu:yes:20,21,22,23,24,25,26,54,63,64")):
            with self.subTest(steps=chip_steps):
                chip = chip_steps[0]
                alive, _ = self.match(*chip_steps)
                drops = self.drops(*chip_steps)
                everyone = {entry["build"] for entry in self.chips[chip]}
                self.assertEqual(set(drops), everyone - set(alive))
                self.assertTrue(all(reason.strip() for reason in drops.values()))

    def test_reasons_name_what_contradicts(self):
        drops = self.drops("bk7231n", "kind:light", "button:14", "colour:6:red")
        self.assertIn("the answer was red", drops["3004154"])
        self.assertTrue(any("the answer was light" in reason for reason in drops.values()))
        drops = self.drops("bk7238", "mcu:no")
        self.assertIn("no Tuya MCU answered", drops["3224757"])

    # --- safety ----------------------------------------------------------------------

    def test_nothing_that_switches_power_may_be_driven_or_pulled_up(self):
        for chip, entries in self.chips.items():
            out = subprocess.run([str(self.build / "match"), str(self.build / f"{chip}.txt"), "safety"],
                                 check=True, capture_output=True, text=True).stdout
            drive = set(map(int, out.split("drive:")[1].split("\n")[0].split()))
            pull_up = set(map(int, out.split("pull_up:")[1].split()))
            dangerous = {pin for entry in entries for role, pins in entry.get("pins", {}).items()
                         if role in ("relay", "buzzer", "power", "data") for pin in pins}
            inputs = {pin for entry in entries for role, pins in entry.get("pins", {}).items()
                      if role in ("button", "cf", "cf1", "ir", "mic") for pin in pins}
            with self.subTest(chip=chip):
                self.assertFalse(drive & (dangerous | inputs), "driven")
                self.assertFalse(pull_up & dangerous, "pulled up")

    # --- the storage in the flash ---------------------------------------------------------

    PLUG = ("{Jsonver:1.1.8,module:CB2S,rl1_pin:8,rl1_lv:1,led1_pin:6,led1_lv:1,bt1_pin:7,bt1_lv:0,netled1_pin:10,"
            "netled1_lv:0,ele_pin:26,vi_pin:24,sel_pin_pin:11,sel_pin_lv:1,crc:74}")

    # The user_param_key of two Battletron strips, from flash dumps (shortened).
    STRIP = ("{Jsonver:1.1.4,cmod:rgb,module:CBU,category:0503,ctrl_pin:8,ctrl_lv:1,key_pin:20,key_lv:0,keyfunc:1,"
             "k2pin_pin:22,k2pin_lv:0,k2sfunc:6,k3pin_pin:28,k3pin_lv:0,k3sfunc:4,micpin:23,ismusic:1,mosi:16,"
             "miso:17,CS:15,SCL:14,colororder:2,LedNum:LEDS,crc:102}")
    LIGHT_BAR = STRIP.replace("LEDS", "33,irpin:26,irfunc:1")
    MONITOR_STRIP = STRIP.replace("LEDS", "88,irfunc:0")

    def read_flash(self, upk, address=0x1EE000, schema=False, slots=(), wifi="plain", baud_cfg=None, protected=None):
        """What the firmware logs and plans for a flash image with this user_param_key."""
        try:
            import tuya_flash
        except ImportError:
            self.skipTest("needs pycryptodome")
        image = self.build / "flash.bin"
        image.write_bytes(tuya_flash.flash_image(upk, address, schema, wifi, baud_cfg, protected))
        environment = dict(os.environ, TUYA_EXPECT_SSID=tuya_flash.WIFI_SSID,
                           TUYA_EXPECT_PASSWORD=tuya_flash.WIFI_PASSWORD)
        result = subprocess.run([str(self.build / "read_tuya_flash"), str(image), *map(str, slots)],
                                capture_output=True, text=True, env=environment)
        self.assertNotIn(tuya_flash.SECRET_MARKER, result.stdout, "a secret of the Tuya storage got out")
        return result.stdout

    def lines(self, out, prefix):
        return [line[len(prefix):] for line in out.splitlines() if line.startswith(prefix)]

    def test_reads_the_tuya_storage(self):
        for address in (0x1D5000, 0x1EE000, 0x1F5000):
            with self.subTest(address=hex(address)):
                out = self.read_flash(self.PLUG, address)
                log = self.lines(out, "log: ")
                self.assertEqual(log[0], f"Tuya storage at 0x{address:06X}")
                self.assertIn("Product key: keyabcdefgh1234", log)
                self.assertIn("Original firmware: 1.1.8", log)
                self.assertIn("  P8  relay 1, active high  (rl1_pin)", log)
                self.assertIn("  P7  button 1, active low  (bt1_pin)", log)
                values = dict(line.split("=", 1) for line in out.splitlines() if "=" in line and ": " not in line)
                self.assertEqual((values["rl1_pin"], values["module"]), ("8", "CB2S"))

    def test_a_protected_storage_before_the_main_one_does_not_hide_it(self):
        # A Tuya T1 (BK7238): the factory data in a storage of its own at 0x1E4000 (no configuration in it), the
        # storage with everything at 0x1F5000. The first one found must not be the only one read.
        out = self.read_flash(self.PLUG, 0x1F5000, schema=True, protected=0x1E4000)
        log = self.lines(out, "log: ")
        self.assertEqual(log[0], "Tuya storage at 0x1F5000")
        self.assertIn("Product key: keyabcdefgh1234", log)
        self.assertIn("  P8  relay 1, active high  (rl1_pin)", log)
        self.assertIn("Datapoints (schema sch123): 5", log)

    def test_empty_flash_has_no_storage(self):
        image = self.build / "empty.bin"
        image.write_bytes(b"\xff" * 0x200000)
        result = subprocess.run([str(self.build / "read_tuya_flash"), str(image)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("No Tuya storage in the flash", result.stdout)

    def test_schema_of_a_paired_device(self):
        log = self.lines(self.read_flash(self.PLUG, schema=True), "log: ")
        self.assertIn("Datapoints (schema sch123): 5", log)
        self.assertIn("  DP  20  bool   rw", log)
        self.assertIn("  DP  21  enum   rw  [white, colour, scene, music]", log)
        self.assertIn("  DP  22  value  rw  10..1000 step 1 scale 0", log)
        self.assertIn("  DP  24  string rw  up to 255 characters", log)
        self.assertIn("  DP  51  raw    rw", log)

    def test_unpaired_device_says_so(self):
        log = self.lines(self.read_flash(self.PLUG, wifi="none"), "log: ")
        self.assertIn("WiFi: the original firmware was never set up for a network", log)
        self.assertIn("No datapoint schema: the device was never paired with the Tuya cloud.", log)

    # --- the WiFi network ---------------------------------------------------------------

    def test_wifi_network_is_read_but_never_shown(self):
        for encoding in ("plain", "base64"):
            with self.subTest(encoding=encoding):
                out = self.read_flash(self.PLUG, wifi=encoding)
                self.assertIn("wifi: matches", out)
                self.assertIn("log: WiFi: the original firmware was set up for a network", out)

    def test_device_without_wifi_network(self):
        self.assertIn("wifi: none", self.read_flash(self.PLUG, wifi="none"))

    def test_tuya_mcu_baud_rate_of_firmware_with_built_in_pins(self):
        out = self.read_flash("", baud_cfg=9600, wifi="none")
        self.assertIn("log: A Tuya MCU does the work, at 9600 baud.", out)
        self.assertIn("active=0", out)

    def test_device_without_pins_in_its_configuration(self):
        out = self.read_flash("")
        self.assertIn("log: No user_param_key: the pins are built into the original firmware itself.", out)
        self.assertIn("active=0", out)
        self.assertEqual(self.lines(out, "slot: "), [])

    # --- the plan of the universal firmware ------------------------------------------------

    def test_plug_with_energy_meter(self):
        out = self.read_flash(self.PLUG)
        self.assertIn("plan: 1 relay, energy meter, 1 button | active=1 light=none", out)
        slots = self.lines(out, "slot: ")
        for expected in ["relay 1 -> P8 level 1", "led 1 -> P6 level 1", "button 1 -> P7 level 0 switch",
                         "status 1 -> P10 level 0", "energy 0 -> P26 level -1", "energy 0 -> P24 level -1",
                         "energy 0 -> P11 level 1"]:
            self.assertIn(expected, slots)

    def test_power_strip_keeps_the_relay_order(self):
        out = self.read_flash("{rl1_pin:14,rl2_pin:6,rl3_pin:7,rl4_pin:8,total_bt_pin:10,netled1_pin:23}")
        self.assertEqual(self.lines(out, "slot: ")[:5], ["relay 1 -> P14 level -1", "relay 2 -> P6 level -1",
                                                        "relay 3 -> P7 level -1", "relay 4 -> P8 level -1",
                                                        "button 0 -> P10 level -1 switch"])

    def test_more_relays_than_slots(self):
        out = self.read_flash("{rl1_pin:6,rl2_pin:7,rl3_pin:8}", slots=(2, 2, 2))
        self.assertIn("plan: 2 relays | active=1 light=none", out)
        self.assertIn("unsupported: P8  relay 3  (rl3_pin): no slot left", out)

    def test_light_types(self):
        cases = {
            "{r_pin:6,g_pin:7,b_pin:8,c_pin:24,w_pin:26}": ("RGBCW", {"red": 6, "green": 7, "blue": 8, "cold": 24, "warm": 26}),
            "{r_pin:6,g_pin:7,b_pin:8,w_pin:26}": ("RGBW", {"red": 6, "green": 7, "blue": 8, "white": 26}),
            "{r_pin:6,g_pin:7,b_pin:8}": ("RGB", {"red": 6, "green": 7, "blue": 8}),
            "{c_pin:24,w_pin:26}": ("CW", {"cold": 24, "warm": 26}),
            "{c_pin:24}": ("white", {"white": 24}),
        }
        for upk, (light, pins) in cases.items():
            with self.subTest(light=light):
                out = self.read_flash(upk)
                self.assertIn(f"active=1 light={light}", out)
                slots = dict(line.split(" -> P") for line in self.lines(out, "slot: light "))
                self.assertEqual({role: int(pin) for role, pin in slots.items()}, pins)

    def test_what_the_universal_firmware_leaves_alone(self):
        out = self.read_flash("{c_pin:24,w_pin:26,cwtype:1,infrr:16,iicscl:7,iicsda:8}")
        unsupported = self.lines(out, "unsupported: ")
        self.assertTrue(any(note.startswith("cwtype 1") for note in unsupported))
        self.assertIn("P16  ir  (infrr)", unsupported)
        self.assertIn("LED driver on I2C (SM2135, BP5758D, ...)", unsupported)

    def test_addressable_strip(self):
        out = self.read_flash(self.LIGHT_BAR)
        self.assertIn("plan: addressable light, 33 LEDs, 2 buttons | active=1 light=addressable leds=33", out)
        slots = self.lines(out, "slot: ")
        for expected in ["light data -> P16", "power 0 -> P8 level 1", "button 0 -> P20 level 0 switch",
                         "button 3 -> P28 level 0 next_effect"]:
            self.assertIn(expected, slots)
        unsupported = self.lines(out, "unsupported: ")
        self.assertIn("P22  button 2, active low  (k2pin_pin): function 6 of the original firmware", unsupported)
        self.assertIn("P23  mic  (micpin)", unsupported)
        self.assertIn("P26  ir  (irpin)", unsupported)

    def test_addressable_strip_without_a_driver(self):
        out = self.read_flash(self.MONITOR_STRIP, slots=(4, 4, 4, 0))
        self.assertIn("active=0", out)
        self.assertIn("unsupported: addressable LED strip: this chip has no driver for it here", out)

    def test_battletron_strips_told_apart_by_their_leds(self):
        try:
            import tuya_flash  # noqa: F401  only for the same skip as the flash tests
        except ImportError:
            self.skipTest("needs pycryptodome")
        for upk, build in ((self.LIGHT_BAR, "3207958"), (self.MONITOR_STRIP, "3218223")):
            with self.subTest(build=build):
                config = ",".join(item.replace(":", "=", 1) for item in upk.strip("{}").split(","))
                self.assertEqual(self.match("bk7231n", "tuya:" + config), ([build], True))

    def test_tuya_mcu_module_is_not_universal(self):
        out = self.read_flash("{Jsonver:1.0.0,baud:9600}")
        self.assertIn("active=0", out)
        self.assertIn("log: A Tuya MCU does the work, at 9600 baud.", out)


if __name__ == "__main__":
    unittest.main()
