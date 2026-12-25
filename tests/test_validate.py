import sys
import unittest
from pathlib import Path
from unittest import mock

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import validate  # noqa: E402
from devices import TolerantLoader  # noqa: E402


class TargetsTest(unittest.TestCase):
    def test_every_device_file_is_a_target(self):
        devices = [target for target in validate.targets() if target.endswith(".yaml")]
        self.assertEqual(len(devices), len(list(validate.DEVICES_DIR.rglob("*.yaml"))))

    def test_what_is_compiled_exists(self):
        self.assertEqual(sorted(set(validate.COMPILE) - set(validate.targets())), [])

    def test_build_files_are_valid_yaml_and_include_a_file_that_exists(self):
        for target in validate.targets():
            with self.subTest(target):
                document = yaml.load(validate.build_file(target), Loader=TolerantLoader)
                included = document["packages"]["firmware"]["!include"]
                self.assertTrue((ROOT / included).is_file(), included)
                self.assertTrue((ROOT / document["substitutions"]["firmware_components_source"]).is_dir())


class MinVersionTest(unittest.TestCase):
    def test_versions_compare_by_number(self):
        self.assertGreater(validate.version_tuple("2026.11.0"), validate.version_tuple("2026.8.0"))

    def test_a_device_that_needs_a_newer_esphome_is_skipped(self):
        with mock.patch.object(validate, "own_min_version", return_value="2026.11.0"):
            self.assertEqual(validate.check("light/any.yaml", "2026.8.0"), ("skipped", "needs ESPHome 2026.11.0"))

    def test_most_devices_take_the_version_of_the_project(self):
        self.assertIsNone(validate.own_min_version("light/3207958 - Battletron Light Bar.yaml"))


if __name__ == "__main__":
    unittest.main()
