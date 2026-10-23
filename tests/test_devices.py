"""Tests for scripts/devices.py. Run them with:

    python -m unittest discover -s tests
"""

import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR / "scripts"))

import devices  # noqa: E402


def find(article):
    return next(device for device in devices.read_devices() if device.article == article)


class ReadDevicesTest(unittest.TestCase):
    def test_every_device_file_is_read(self):
        files = sorted(devices.DEVICES_DIR.rglob("*.yaml"))
        self.assertEqual(len(devices.read_devices()), len(files))

    def test_every_device_has_a_kind_and_a_chip(self):
        for device in devices.read_devices():
            with self.subTest(device=device.relative_path):
                self.assertIn(device.kind, devices.KINDS)
                self.assertTrue(device.chip)

    def test_chip_of_every_variant(self):
        self.assertEqual(find("2578685").chip, "BK7231T / BK7231N")

    def test_tuya_mcu_shows_as_second_chip(self):
        self.assertEqual(find("3224757").chip, "BK7238 + Tuya MCU")

    def test_device_under_a_new_number_takes_over_the_old_file(self):
        strip = find("3219270")
        self.assertEqual(strip.substitutions["device_led_driver"], "rgb_cct")
        self.assertEqual(strip.light_type, "RGBIC + CCTIC")

    def test_release_month_in_the_article_number(self):
        panels = find("3216802")
        self.assertEqual(panels.released, "2025-08")
        self.assertEqual(panels.article, "3216802")

    def test_features_follow_the_pins(self):
        features = find("3202086.3").features
        for expected in ("RGBIC + CCTIC", "microphone", "IR", "button"):
            self.assertIn(expected, features)

    def test_optional_pin_counts_if_one_variant_has_it(self):
        self.assertIn("IR", find("3000342").features)

    def test_status(self):
        self.assertTrue(find("3207958").tested)
        self.assertFalse(find("3218153").tested)
        self.assertTrue(find("3200654.1").incomplete)


class CatalogTest(unittest.TestCase):
    def test_catalog_only_names_existing_devices(self):
        catalog, _ = devices.read_catalog()
        articles = {device.article for device in devices.read_devices()}
        self.assertEqual(set(catalog) - articles, set())

    def test_undocumented_devices_have_a_source(self):
        _, undocumented = devices.read_catalog()
        for entry in undocumented:
            with self.subTest(device=entry["name"]):
                self.assertTrue(entry.get("source", "").startswith("https://"))
                self.assertIn(entry.get("kind"), devices.KINDS)


class FinderTest(unittest.TestCase):
    """The device finder (device.yaml) and its list."""

    def setUp(self):
        import yaml
        text = devices.HELPER_FILE.read_text(encoding="utf-8")
        self.index = yaml.load(text, Loader=devices.TolerantLoader)["substitutions"]["device_index"]

    def test_every_entry_points_to_a_file(self):
        for entry in self.index:
            with self.subTest(article=entry["article"]):
                self.assertTrue((devices.FIRMWARE_DIR / entry["file"]).is_file())

    def test_article_numbers_are_unique(self):
        articles = [entry["article"] for entry in self.index]
        self.assertEqual(len(articles), len(set(articles)))

    def test_file_names_start_with_the_article_number(self):
        for entry in self.index:
            with self.subTest(article=entry["article"]):
                self.assertTrue(Path(entry["file"]).name.startswith(entry["article"] + " - "))

    def test_german_names_are_searchable(self):
        skyscape = next(entry for entry in self.index if entry["article"] == "3224757")
        self.assertIn("deckenleuchte skyscape", skyscape["search"])


class OutputTest(unittest.TestCase):
    def test_table_of_contents_skips_code_blocks(self):
        text = "## One\n```\n## Not a heading\n```\n### Two: sub\n"
        self.assertEqual(devices.table_of_contents(text), "- [One](#one)\n  - [Two: sub](#two-sub)")

    def test_release_builds_cover_every_variant_and_skip_unfinished_devices(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            devices.command_matrix()
        names = {build["name"] for build in json.loads(output.getvalue())}
        self.assertTrue({"2578685-bk7231t", "2578685-bk7231n", "2578685-wb2s", "3207958"} <= names)
        self.assertNotIn("3200654.1", names)


if __name__ == "__main__":
    unittest.main()
