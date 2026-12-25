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


class FakeApi:
    """Records the calls to a forge that holds one release with one old file."""

    def __init__(self):
        self.calls = []

    def call(self, method, path, *_, **__):
        self.calls.append((method, path))
        return {"id": 7, "assets": [{"id": 1, "name": "old.uf2"}]} if path.startswith("/releases/tags/") else []

    def json(self, method, path, document, **_):
        self.calls.append((method, path))
        return {"id": 7}


class ReleaseTest(unittest.TestCase):
    def test_a_build_without_files_leaves_the_release_alone(self):
        api = FakeApi()
        self.assertEqual(publish_collection.publish_release(api, "3207958", ENTRY, [Path("something-else.uf2")]), 0)
        self.assertEqual(api.calls, [])


if __name__ == "__main__":
    unittest.main()
