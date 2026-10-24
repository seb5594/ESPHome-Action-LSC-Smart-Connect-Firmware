"""Tests of tools/tuya_profile.py, the offline reader of the Tuya configuration.

    python -m unittest tests.test_tuya_profile_tool     (needs pycryptodome)
"""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "Action LSC Smart Connect Firmware" / "tools"))
sys.path.insert(0, str(ROOT / "tests" / "device_detect"))

try:
    import tuya_flash
    import tuya_profile
except (ImportError, SystemExit):
    tuya_profile = None

PLUG = ("{Jsonver:1.1.8,module:CB2S,rl1_pin:8,rl1_lv:1,led1_pin:6,bt1_pin:7,bt1_lv:0,netled1_pin:10,"
        "ele_pin:26,vi_pin:24,sel_pin_pin:11,crc:74}")

# The configuration of a Battletron Light Bar (shortened), from a flash dump.
LIGHT_BAR = ("{Jsonver:1.1.4,module:CBU,category:0503,ctrl_pin:8,ctrl_lv:1,key_pin:20,key_lv:0,k2pin_pin:22,"
             "k2sfunc:6,k3pin_pin:28,k3sfunc:4,micpin:23,irpin:26,mosi:16,LedNum:33,crc:102}")


@unittest.skipIf(tuya_profile is None, "needs pycryptodome")
class TuyaProfileToolTest(unittest.TestCase):
    def run_tool(self, upk, schema=False, device_file=True, wifi="plain", baud_cfg=None):
        with tempfile.NamedTemporaryFile(suffix=".bin") as dump:
            dump.write(tuya_flash.flash_image(upk, schema=schema, wifi=wifi, baud_cfg=baud_cfg))
            dump.flush()
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                tuya_profile.main([dump.name] + (["--device-file"] if device_file else []))
        self.assertNotIn(tuya_flash.SECRET_MARKER, out.getvalue())
        return out.getvalue()

    def test_plug(self):
        out = self.run_tool(PLUG, schema=True)
        self.assertIn("Product key: keyabcdefgh1234", out)
        self.assertIn("  P8  relay 1, active high  (rl1_pin)", out)
        self.assertIn("  DP  21  enum   rw  [white, colour, scene, music]", out)
        self.assertIn("  board: !include ../../lib/boards/bk7231n.yaml", out)
        self.assertIn("  device_pin_socket_relays: [P8]", out)
        self.assertIn("  device_pin_bl0937_cf1: P24", out)

    def test_lights(self):
        cases = {
            "{module:WB2L,r_pin:6,g_pin:7,b_pin:8,c_pin:24,w_pin:26}": ("bk7231t", "rgbww", "device_pin_warm_white: P26"),
            "{module:CBLC5,r_pin:6,g_pin:7,b_pin:8,w_pin:26}": ("bk7231n", "rgbw", "device_pin_white: P26"),
            "{module:T1-2S,c_pin:24,w_pin:26}": ("bk7238", "cwww", "device_pin_cold_white: P24"),
        }
        for upk, (chip, light, line) in cases.items():
            with self.subTest(light=light):
                out = self.run_tool(upk)
                self.assertIn(f"boards/{chip}.yaml", out)
                self.assertIn(f"lib/light/pwm/{light}.yaml", out)
                self.assertIn(line, out)

    def test_addressable_strip(self):
        out = self.run_tool(LIGHT_BAR, wifi="base64")
        self.assertIn("Addressable LEDs: 33 (LedNum)", out)
        self.assertIn("WiFi: the original firmware was set up for a network", out)
        self.assertIn("lib/light/addressable/led_strip.yaml", out)
        for line in ["device_led_count: 33", "device_pin_power_button: P20", "device_pin_music_button: P22",
                     "device_pin_mode_button: P28", "device_pin_power_supply: P8", "device_pin_microphone: P23",
                     "device_pin_ir_receiver: P26"]:
            self.assertIn("  " + line, out)

    def test_never_paired_mcu_light(self):
        out = self.run_tool("", wifi="none", baud_cfg=9600)
        self.assertIn("A Tuya MCU does the work, at 9600 baud.", out)
        self.assertIn("WiFi: the original firmware was never set up for a network", out)
        self.assertIn("No datapoint schema: the device was never paired with the Tuya cloud.", out)

    def test_tuya_mcu_has_no_device_file(self):
        out = self.run_tool("{Jsonver:1.0.0,baud:9600}")
        self.assertIn("A Tuya MCU does the work, at 9600 baud.", out)
        self.assertIn("Nothing in the pins this project has a device type for", out)

    def test_no_storage(self):
        with tempfile.NamedTemporaryFile(suffix=".bin") as dump:
            dump.write(b"\xff" * 0x200000)
            dump.flush()
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(tuya_profile.main([dump.name]), 1)
        self.assertIn("No Tuya storage", out.getvalue())


if __name__ == "__main__":
    unittest.main()
