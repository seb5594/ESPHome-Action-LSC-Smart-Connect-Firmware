"""Tests of the device detection of the starter firmware (components/device_detect).

The C++ code that decides runs without ESPHome: tests/device_detect/match.cpp
and read_tuya_flash.cpp are built with g++ around it. The flash images come
from tests/device_detect/tuya_flash.py (needs pycryptodome).

    python -m unittest tests.test_device_detect
"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
COMPONENT = ROOT / "Action LSC Smart Connect Firmware" / "components" / "device_detect"
CANDIDATES = ROOT / "Action LSC Smart Connect Firmware" / "lib" / "starter" / "candidates.yaml"
HERE = Path(__file__).resolve().parent / "device_detect"
sys.path.insert(0, str(HERE))

# A device's own pins as Tuya would store them (OpenBeken's template importer).
TUYA_KEYS = {
    "relay": "rl{}_pin", "led": "led{}_pin", "status_led": "netled{}_pin", "button": "bt{}_pin",
    "red": "r_pin", "green": "g_pin", "blue": "b_pin", "cold": "c_pin", "warm": "w_pin", "white": "w_pin",
    "sel": "sel_pin_pin", "cf": "ele_pin", "cf1": "vi_pin", "ir": "infrr", "mic": "mic", "buzzer": "buzzer_io",
}
CORE_ROLES = {"relay", "red", "green", "blue", "cold", "warm", "white", "sel", "cf", "cf1", "buzzer"}


def candidates_by_chip():
    chips = {}
    for entry in yaml.safe_load(CANDIDATES.read_text(encoding="utf-8")):
        chips.setdefault(entry["chip"], []).append(entry)
    return chips


def candidate_line(entry):
    pins = ";".join(f"{role}:{','.join(map(str, numbers))}" for role, numbers in entry.get("pins", {}).items())
    return f"{entry['build']}|{entry['kind']}|{pins}|{','.join(map(str, entry.get('tuya_mcu', [])))}"


def tuya_config(entry):
    config = {"Jsonver": "1.1.8", "module": "TEST"}
    for role, numbers in entry.get("pins", {}).items():
        if role in TUYA_KEYS:
            for order, number in enumerate(numbers, start=1):
                config[TUYA_KEYS[role].format(order)] = number
    return config


def same_hardware(a, b):
    return a.get("pins", {}) == b.get("pins", {}) and a.get("tuya_mcu", []) == b.get("tuya_mcu", [])


@unittest.skipUnless(shutil.which("g++"), "needs g++")
class DeviceDetectTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = Path(tempfile.mkdtemp(prefix="device-detect-"))
        for name, sources in {"match": ["candidates.cpp"], "read_tuya_flash": ["aes.cpp", "tuya_storage.cpp"]}.items():
            subprocess.run(
                ["g++", "-std=c++17", "-Wall", "-Werror", f"-I{COMPONENT}", str(HERE / f"{name}.cpp"),
                 *(str(COMPONENT / source) for source in sources), "-o", str(cls.build / name)],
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
                if not CORE_ROLES & set(entry.get("pins", {})):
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
        self.assertEqual((alive, certain), (["3224757"], False))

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

    # --- questions -----------------------------------------------------------------

    def test_kind_button_colour_narrow_the_mood_lights(self):
        alive, certain = self.match("bk7231n", "kind:light", "button:14", "colour:6:red")
        self.assertEqual((alive, certain), (["3204432"], False))
        alive, _ = self.match("bk7231n", "kind:light", "button:14", "colour:6:warm_white")
        self.assertEqual(alive, ["3004154"])
        alive, _ = self.match("bk7231n", "kind:light", "button:14", "colour:6:white")
        self.assertEqual(alive, ["3004154"])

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

    def test_reads_the_tuya_storage(self):
        try:
            import tuya_flash
        except ImportError:
            self.skipTest("needs pycryptodome")
        upk = "{Jsonver:1.1.8,module:CB2S,rl1_pin:8,led1_pin:6,bt1_pin:7,netled1_pin:10,ele_pin:26,vi_pin:24,sel_pin_pin:11,crc:74}"
        for address in (0x1D5000, 0x1EE000, 0x1F5000):
            with self.subTest(address=hex(address)):
                image = self.build / "flash.bin"
                image.write_bytes(tuya_flash.flash_image(upk, address))
                out = subprocess.run([str(self.build / "read_tuya_flash"), str(image)],
                                     check=True, capture_output=True, text=True).stdout.splitlines()
                self.assertEqual(out[0], f"address=0x{address:X}")
                values = dict(line.split("=", 1) for line in out[1:])
                self.assertEqual(values["rl1_pin"], "8")
                self.assertEqual(values["module"], "CB2S")
                self.assertEqual(len(values), 10)

    def test_empty_flash_has_no_storage(self):
        image = self.build / "empty.bin"
        image.write_bytes(b"\xff" * 0x200000)
        result = subprocess.run([str(self.build / "read_tuya_flash"), str(image)], capture_output=True, text=True)
        self.assertEqual((result.returncode, result.stdout.strip()), (1, "no storage"))


if __name__ == "__main__":
    unittest.main()
