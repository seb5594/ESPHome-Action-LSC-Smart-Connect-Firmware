"""Tests of components/tuya_profile/tuya_export.cpp: what the firmware writes out of a Tuya configuration (device file,
ESPHome configuration) is the same text tools/tuya_profile.py writes. The C++ is built with g++ around
tests/tuya_export/export.cpp, the flash images come from tests/device_detect/tuya_flash.py.

    python -m unittest tests.test_tuya_export     (needs g++ and pycryptodome)
"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPONENTS = ROOT / "Action LSC Smart Connect Firmware" / "components"
PROFILE = COMPONENTS / "tuya_profile"
PROFILE_SOURCES = ["tuya_config.cpp", "json.cpp", "tuya_storage.cpp", "aes.cpp", "tuya_export.cpp"]
HERE = Path(__file__).resolve().parent / "tuya_export"
sys.path.insert(0, str(ROOT / "Action LSC Smart Connect Firmware" / "tools"))
sys.path.insert(0, str(ROOT / "tests" / "device_detect"))

try:
    import tuya_flash
    import tuya_profile
except (ImportError, SystemExit):
    tuya_profile = None

CONFIGURATIONS = {
    "plug": ("{Jsonver:1.1.8,module:CB2S,rl1_pin:8,rl1_lv:1,led1_pin:6,bt1_pin:7,bt1_lv:0,netled1_pin:10,"
             "ele_pin:26,vi_pin:24,sel_pin_pin:11,crc:74}", {"schema": True}),
    "strip": ("{Jsonver:1.1.4,module:CBU,category:0503,ctrl_pin:8,ctrl_lv:1,key_pin:20,key_lv:0,k2pin_pin:22,"
              "k2sfunc:6,k3pin_pin:28,k3sfunc:4,micpin:23,irpin:26,mosi:16,LedNum:33,crc:102}", {}),
    "rgbww": ("{module:WB2L,r_pin:6,g_pin:7,b_pin:8,c_pin:24,w_pin:26}", {}),
    "rgbw": ("{module:CBLC5,r_pin:6,g_pin:7,b_pin:8,w_pin:26,key_pin:14,key_lv:0}", {}),
    "cwww": ("{module:T1-2S,c_pin:24,w_pin:26,infrr:23}", {}),
    "bp5758d": ("{Jsonver:1.1.8,module:T1-2S,iicscl:6,iicsda:26,iicr:2,iicg:1,iicb:0,iicc:4,iicw:3,"
                "drgbcur:12,dccur:14,dwcur:14,crc:1}", {}),
    "mcu": ("{Jsonver:1.0.0,baud:9600}", {"schema": True}),
}


@unittest.skipUnless(shutil.which("g++"), "needs g++")
@unittest.skipIf(tuya_profile is None, "needs pycryptodome")
class TuyaExportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = Path(tempfile.mkdtemp(prefix="tuya-export-"))
        (cls.build / "include" / "esphome").mkdir(parents=True)
        (cls.build / "include" / "esphome" / "components").symlink_to(COMPONENTS)
        subprocess.run(
            ["g++", "-std=c++17", "-Wall", "-Werror", f"-I{cls.build / 'include'}", str(HERE / "export.cpp"),
             *(str(PROFILE / name) for name in PROFILE_SOURCES), "-o", str(cls.build / "export")],
            check=True,
        )

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.build, ignore_errors=True)

    def both(self, upk, **options):
        """(C++ output by part, the tool's device file and ESPHome configuration)."""
        image = self.build / "flash.bin"
        image.write_bytes(tuya_flash.flash_image(upk, **options))
        out = subprocess.run([str(self.build / "export"), str(image)], check=True, capture_output=True, text=True).stdout
        parts, name = {}, None
        for line in out.splitlines(keepends=True):
            if line.startswith("=== ") and line.endswith(" ===\n"):
                name = line[4:-5]
                parts[name] = ""
            else:
                parts[name] += line
        profile = tuya_profile.profile_of(tuya_profile.Storage(image.read_bytes()))
        return parts, (tuya_profile.device_file(profile) or ""), tuya_profile.esphome_config(profile)

    def test_same_text_as_the_tool(self):
        for name, (upk, options) in CONFIGURATIONS.items():
            with self.subTest(configuration=name):
                parts, device_file, esphome = self.both(upk, **options)
                self.assertEqual(parts["device file"], device_file)
                self.assertEqual(parts["esphome"], esphome)

    def test_no_secrets(self):
        parts, _, _ = self.both(CONFIGURATIONS["plug"][0], schema=True)
        for text in parts.values():
            self.assertNotIn(tuya_flash.SECRET_MARKER, text)

    def test_json_names_the_product(self):
        parts, _, _ = self.both(CONFIGURATIONS["rgbww"][0])
        self.assertIn('"product_key": "keyabcdefgh1234"', parts["json"])
        self.assertIn('"role": "red"', parts["json"])


if __name__ == "__main__":
    unittest.main()
