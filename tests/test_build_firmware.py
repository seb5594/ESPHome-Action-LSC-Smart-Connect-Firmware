"""What the workflow on GitHub builds and how the files of a release are put together (scripts/build_firmware.py)."""

import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_firmware  # noqa: E402
import devices  # noqa: E402
import validate  # noqa: E402


class ListTest(unittest.TestCase):
    def test_every_build_is_there_once_and_can_be_built(self):
        names = [build["name"] for build in build_firmware.listing()]
        self.assertEqual(len(names), len(set(names)))
        self.assertLessEqual(set(names), set(validate.targets()))

    def test_a_release_holds_every_chip(self):
        names = {build["name"] for build in build_firmware.listing()}
        self.assertLessEqual({f"starter {chip}" for chip in devices.STARTER_CHIPS}, names)
        self.assertLessEqual({f"dump {board}" for board in devices.DUMP_BOARDS.values()}, names)


class SettingsTest(unittest.TestCase):
    def test_the_custom_firmware_looks_for_updates_on_github(self):
        target = "starter bk7231n"
        text = validate.build_file(target, build_firmware.release_settings(build_firmware.release_builds()[target]))
        self.assertIn("device_hostname: lsc-starter-bk7231n", text)
        self.assertIn(f"prebuilt_starter_manifests: {build_firmware.RELEASES}/latest/download", text)

    def test_the_dump_firmware_looks_nowhere(self):
        build = build_firmware.release_builds()["dump bk7231n"]
        self.assertEqual(build_firmware.release_settings(build), {"device_hostname": "lsc-dump-bk7231n"})


class FilesTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = Path(folder.name) / "dist"

    def test_the_manifest_points_to_the_file_of_this_version(self):
        built = self.out.parent / "build"
        built.mkdir()
        (built / "firmware.uf2").write_bytes(b"firmware")
        build_firmware.collect(build_firmware.release_builds()["starter bk7231n"], built, self.out)
        ota = json.loads((self.out / "action-lsc-smart-custom-firmware-bk7231n.json").read_text())["builds"][0]["ota"]
        self.assertTrue((self.out / ota["path"].rpartition("/")[2]).is_file())
        self.assertIn(f"/download/v{devices.firmware_version_base()}/", ota["path"])

    def test_the_archive_unpacks_into_the_esphome_folder(self):
        build_firmware.archive(self.out)
        with zipfile.ZipFile(self.out / build_firmware.ARCHIVE) as archive:
            names = set(archive.namelist())
        self.assertIn(f"{validate.FIRMWARE}/lib/device.yaml", names)
        self.assertIn("example-kitchen-plug-remote.yaml", names)
        self.assertFalse([name for name in names if "__pycache__" in name or name.startswith("examples/")])


if __name__ == "__main__":
    unittest.main()
