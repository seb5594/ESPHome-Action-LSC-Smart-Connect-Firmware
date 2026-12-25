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

    def test_device_files_name_chip_and_type_only_through_lib_device(self):
        # The device file names no file of lib/ but lib/device.yaml: board and kind come from device_chip and
        # device_type, so the library can move without touching the devices.
        for device in devices.read_devices():
            lines = [line for line in device.path.read_text(encoding="utf-8").splitlines()
                     if not line.lstrip().startswith("#")]
            if not any("lib/device.yaml" in line for line in lines):
                continue
            with self.subTest(device=device.relative_path):
                self.assertFalse([line for line in lines if "lib/boards/" in line])
                chip, kind = device.substitutions["device_chip"], device.substitutions["device_type"]
                if "${" not in str(chip):
                    self.assertTrue((devices.FIRMWARE_DIR / "lib" / "boards" / f"{chip}.yaml").is_file(), chip)
                self.assertTrue((devices.FIRMWARE_DIR / "lib" / f"{kind}.yaml").is_file(), kind)

    def test_pins_are_written_one_way(self):
        # P8, not P08: one spelling, so a pin can be searched for and compared as text.
        for device in devices.read_devices():
            with self.subTest(device=device.relative_path):
                self.assertNotRegex(device.path.read_text(encoding="utf-8"), r"\bP0[0-9]\b")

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
        self.assertFalse(find("3207853").incomplete)
        self.assertFalse(find("3207853").tested)
        self.assertTrue(any(device.incomplete for device in devices.read_devices()))


class CatalogTest(unittest.TestCase):
    def test_catalog_only_names_existing_devices(self):
        catalog, _ = devices.read_catalog()
        articles = {device.article for device in devices.read_devices()}
        self.assertEqual(set(catalog) - articles, set())

    def test_catalog_only_has_known_fields(self):
        """A name with an unquoted comma falls apart into fields nobody reads."""
        known = {"id", "kind", "name", "chip", "module", "since", "until", "aliases", "note", "image", "source"}
        catalog, undocumented = devices.read_catalog()
        for entry in [*catalog.values(), *undocumented]:
            with self.subTest(entry):
                self.assertLessEqual(set(entry), known)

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
        text = "## One\n```\n## Not a heading\n```\n### Sub\n## Two: more\n"
        self.assertEqual(devices.table_of_contents(text), "[One](#one) · [Two: more](#two-more)")

    def test_overview_uses_the_names_of_the_language(self):
        catalog, _ = devices.read_catalog()
        skyscape = [device for device in devices.read_devices() if device.article == "3224757"]
        self.assertIn("LSC Smart Connect Ceiling Skyscape Light", devices.overview(skyscape, catalog, "en"))
        self.assertIn("Deckenleuchte Skyscape", devices.overview(skyscape, catalog, "de"))

    def test_details_hold_the_devices_without_a_file_and_the_chronology(self):
        text = devices.details(devices.read_devices(), *devices.read_catalog())
        for title in ("Known devices without a device file", "Chronology"):
            self.assertRegex(text, rf"(?m)^## {title}")

    def matrix(self, **arguments):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            devices.command_matrix(**arguments)
        return json.loads(output.getvalue())

    def test_device_builds_cover_every_variant_and_skip_unfinished_devices(self):
        names = {build["name"] for build in self.matrix(devices="all")}
        self.assertTrue({"2578685-bk7231t", "2578685-bk7231n", "2578685-wb2s", "3207958"} <= names)
        unfinished = {device.article for device in devices.read_devices() if device.incomplete}
        self.assertFalse(names & unfinished)
        self.assertTrue({"3225458", "3221699"} <= names)

    def test_a_release_builds_only_the_starters(self):
        builds = self.matrix(starters=True)
        self.assertEqual(
            sorted(build["file"] for build in builds),
            ["action-lsc-smart-custom-firmware-" + chip for chip in sorted(devices.STARTER_CHIPS)],
        )
        self.assertTrue(all(build["starter"] for build in builds))

    def test_a_release_builds_the_dump_firmware_first(self):
        builds = self.matrix(starters=True, dumps=True)
        self.assertEqual(
            [build["file"] for build in builds[:5]],
            ["tuya-dump-firmware-" + chip for chip in devices.DUMP_BOARDS],
        )
        self.assertEqual({build["dump"] for build in builds[:5]}, set(devices.DUMP_BOARDS.values()))
        self.assertTrue(all(not build["starter"] for build in builds[:5]))
        self.assertTrue(all(build["starter"] and not build["dump"] for build in builds[5:]))
        self.assertEqual(len(builds), len(devices.DUMP_BOARDS) + len(devices.STARTER_CHIPS))

    def test_nothing_is_built_unless_asked_for(self):
        self.assertEqual(self.matrix(), [])

    def test_devices_by_name_or_article(self):
        self.assertEqual({build["name"] for build in self.matrix(devices="3207958")}, {"3207958"})
        by_article = {build["name"] for build in self.matrix(devices="2578685")}
        self.assertTrue({"2578685-bk7231t", "2578685-wb2s"} <= by_article)

    def test_limit_spreads_a_long_list_over_runs(self):
        self.assertEqual(len(self.matrix(devices="all", limit=3)), 3)

    def test_missing_needs_the_list_of_published_files(self):
        with self.assertRaises(SystemExit):
            self.matrix(devices="missing")

    def test_files_of_the_devices_name_chip_build_product_and_version(self):
        for build in self.matrix(devices="all"):
            self.assertRegex(build["file"], r"^[a-z0-9]+-[^ ]+-action-[a-z0-9-]+-esphome-firmware-[0-9.]+-by-seb5594$")
            self.assertTrue(build["file"].startswith(f"{build['chip']}-{build['name']}-action-"))
            self.assertTrue(build["file"].endswith("-esphome-firmware-" + build["version"] + "-by-seb5594"))
            self.assertEqual(build["manifest"], build["name"])
            self.assertTrue(build["tag"].startswith(build["name"] + "-"))

    def test_product_slug(self):
        self.assertEqual(devices.product_slug("LSC Smart Connect Power Strip (3 Sockets + 2 USB)"),
                         "lsc-smart-connect-power-strip-3-sockets-2-usb")

    def test_missing_leaves_out_the_devices_manifest_json_holds(self):
        import tempfile
        everything = self.matrix(devices="all")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "existing.txt"
            path.write_text(everything[0]["name"] + chr(10), encoding="utf-8")
            names = [b["name"] for b in self.matrix(devices="missing", existing=str(path))]
        self.assertNotIn(everything[0]["name"], names)
        self.assertEqual(len(names), len(everything) - 1)

    def test_every_device_has_its_own_tag(self):
        tags = [build["tag"] for build in self.matrix(devices="all")]
        self.assertEqual(len(tags), len(set(tags)))


if __name__ == "__main__":
    unittest.main()
