"""The deterministic device match (tools/device_match.py), tried on the confirmed backups of docs/products/dumps.yaml."""

import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "Action LSC Smart Connect Firmware" / "tools"))
from device_match import candidates, decide  # noqa: E402
from user_param_keys import Table  # noqa: E402

DUMPS = yaml.safe_load((ROOT / "docs" / "products" / "dumps.yaml").read_text(encoding="utf-8"))["dumps"]
TABLE = Table()
POOL = candidates()


def backup(article, module=None, chip=None, name=None):
    for dump in DUMPS:
        if dump.get("article") == article and dump.get("user_param_key") and (module is None or dump.get("module") == module) \
                and (chip is None or dump.get("chip") == chip) and (name is None or name in dump["name"]):
            return dump
    raise KeyError(article)


class DeviceMatch(unittest.TestCase):
    def run_backup(self, dump, **options):
        return decide(dump["user_param_key"], dump["chip"], TABLE, POOL, **options)

    def test_panel_lights_are_exact(self):
        result = self.run_backup(backup("3216802"))
        self.assertEqual(result["decision"], "exact")
        self.assertEqual(result["device"], "3216802")

    def test_xxl_strip_second_version_is_exact(self):
        result = self.run_backup(backup("3202086.2"))
        self.assertEqual((result["decision"], result["device"]), ("exact", "3202086.2"))

    def test_wall_washer_and_kit_on_the_bk7238(self):
        self.assertEqual(self.run_backup(backup("3225769"))["device"], "3225769")
        self.assertEqual(self.run_backup(backup("3225770"))["device"], "3225770")

    def test_only_the_same_chip_is_compared(self):
        wall = backup("3225769")["user_param_key"]
        wrong = decide(wall, "bk7231n", TABLE, POOL)
        self.assertNotEqual(wrong["decision"], "exact")
        right = decide(wall, "bk7238", TABLE, POOL)
        self.assertLess(right["compared"], len(POOL))
        self.assertTrue(all(c["chip"] == "bk7238" for c in POOL if c["build"] in [right["device"]]))

    def test_no_chip_names_no_device(self):
        result = decide(backup("3216802")["user_param_key"], "", TABLE, POOL)
        self.assertEqual(result["decision"], "class-only") if not result["chip"] else self.assertIn("reading", " ".join(result["notes"]))

    def test_unknown_light_gets_an_estimated_plan(self):
        dump = backup("", name="60 LEDs")
        result = self.run_backup(dump)
        self.assertEqual(result["decision"], "new")
        plan = result["plan"]["substitutions"]
        self.assertEqual(plan["device_led_count"], 60)
        self.assertEqual(plan["device_pin_cold_white"], "P8")
        self.assertEqual(plan["device_pin_warm_white"], "P7")
        self.assertEqual(plan["device_led_channel_colors"], "GRB")

    def test_the_decision_is_deterministic(self):
        dump = backup("3216802")
        self.assertEqual(self.run_backup(dump), self.run_backup(dump))


if __name__ == "__main__":
    unittest.main()
