import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import publish_collection  # noqa: E402

ENTRY = {"name": "Light Bar", "version": "2.0.1.2", "chip": "bk7231n", "tag": "3207958-light-bar",
         "file": "bk7231n-3207958-action-light-bar-esphome-firmware-2.0.1.2-by-seb5594.esphome-ota.uf2", "md5": "ab"}


class ManifestTest(unittest.TestCase):
    def test_one_line_per_device_and_valid_json(self):
        text = publish_collection.merge("", "https://x/o/r/releases", {"b": ENTRY, "a": ENTRY})
        document = json.loads(text)
        self.assertEqual(document["releases"], "https://x/o/r/releases")
        self.assertEqual(list(document["devices"]), ["a", "b"])
        self.assertEqual(len(text.strip().splitlines()), 5)

    def test_a_new_entry_replaces_the_old_and_keeps_the_others(self):
        first = publish_collection.merge("", "https://x/o/r/releases", {"a": ENTRY, "b": ENTRY})
        newer = {**ENTRY, "version": "2.0.2.1"}
        second = publish_collection.merge(first, "https://x/o/r/releases", {"a": newer})
        devices = json.loads(second)["devices"]
        self.assertEqual(devices["a"]["version"], "2.0.2.1")
        self.assertEqual(devices["b"]["version"], "2.0.1.2")

    def test_nothing_changes_when_nothing_is_new(self):
        first = publish_collection.merge("", "https://x/o/r/releases", {"a": ENTRY})
        self.assertEqual(publish_collection.merge(first, "https://x/o/r/releases", {"a": ENTRY}), first)

    def test_the_manifest_of_all_devices_stays_small_enough_for_the_chips(self):
        entries = {str(3000000 + number): ENTRY for number in range(60)}
        self.assertLess(len(publish_collection.merge("", "https://x/o/r/releases", entries)), 32768)


if __name__ == "__main__":
    unittest.main()
