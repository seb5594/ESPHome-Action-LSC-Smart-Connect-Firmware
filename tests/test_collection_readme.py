import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import collection_readme  # noqa: E402

ENTRY = {"name": "Plug", "version": "2.0.3.1", "chip": "bk7231n", "tag": "3202087-plug",
         "file": "bk7231n-3202087-action-plug-esphome-firmware-2.0.3.1-by-seb5594.esphome-ota.uf2", "md5": "ab"}
MANIFEST = {"devices": {"3202087": ENTRY, "970772": {**ENTRY, "chip": "rtl8710bn", "tag": "970772-siren", "name": "Siren",
                                                         "file": "rtl8710bn-970772-action-siren-esphome-firmware-2.0.3.1-by-seb5594.esphome-ota.uf2"}}}
DEVICES = {"devices": [{"article": "3202087", "released": "2023-12", "sold_until": "on sale", "builds": [{"build": "3202087"}]}]}
HEADS = {"en": "# Head\n", "de": "# Kopf\n"}


class Pages(unittest.TestCase):
    def setUp(self):
        self.pages = collection_readme.build(MANIFEST, DEVICES, HEADS, "https://x/o/r")

    def test_overview_and_a_page_per_chip_in_both_languages(self):
        self.assertEqual(sorted(self.pages), ["README.de.md", "README.md", "bk7231n/README.de.md", "bk7231n/README.md",
                                              "rtl8710bn/README.de.md", "rtl8710bn/README.md"])

    def test_the_article_is_the_first_column_and_sorted(self):
        table = [line for line in self.pages["README.md"].splitlines() if line.startswith("| ")]
        self.assertTrue(table[0].startswith("| Article |"))
        self.assertTrue(table[1].startswith("| 970772 |"))
        self.assertTrue(table[2].startswith("| 3202087 |"))

    def test_files_are_release_downloads_so_they_are_counted(self):
        page = self.pages["bk7231n/README.md"]
        self.assertIn("https://x/o/r/releases/download/3202087-plug/", page)
        self.assertIn("app-partition-0x11000.bin", page)
        self.assertIn("<details>", page)
        self.assertNotIn("0xb000", self.pages["bk7231n/README.md"])
        self.assertIn("0xb000", self.pages["rtl8710bn/README.md"])

    def test_dates_come_from_the_devices_file(self):
        self.assertIn("| 2023-12 | on sale |", self.pages["README.md"])


if __name__ == "__main__":
    unittest.main()
