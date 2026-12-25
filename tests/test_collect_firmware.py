"""What collect_firmware.py makes of a build folder."""

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import collect_firmware  # noqa: E402


def build_folder(root, names):
    folder = Path(root) / "build" / ".pioenvs" / "lsc-test"
    folder.mkdir(parents=True)
    for name in names:
        (folder / name).write_bytes(name.encode())
    return folder.parent.parent


BEKEN = [
    "firmware.uf2", "firmware.bin", "raw_firmware.bin",
    "image_bk7238_app.0x011000.rbl", "image_bk7238_app.0x011000.crc", "image_bk7238_app.0x129F0A.rblh",
    "image_bk7238_app.ota.rbl", "image_bk7238_app.ota.ug.bin",
]
REALTEK = ["firmware.uf2", "image_ota1.0x00B000.bin", "image_ota2.0x0D0000.bin"]


class CollectTest(unittest.TestCase):
    def collect(self, names, file="lsc-test"):
        with tempfile.TemporaryDirectory() as root:
            return {name: path.name for name, path in collect_firmware.collect(build_folder(root, names), file).items()}

    def test_beken_files_have_meaningful_names(self):
        self.assertEqual(self.collect(BEKEN), {
            "lsc-test.esphome-ota.uf2": "firmware.uf2",
            "lsc-test.app-partition-0x11000.bin": "image_bk7238_app.0x011000.rbl",
            "lsc-test.openbeken-ota.rbl": "image_bk7238_app.ota.rbl",
            "lsc-test.tuya-cloudcutter-ota.ug.bin": "image_bk7238_app.ota.ug.bin",
        })

    def test_the_encrypted_crc_image_is_never_published(self):
        # LibreTiny: "Encrypted app image - not for flashing"
        self.assertFalse([name for name in self.collect(BEKEN) if name.endswith(".crc")])

    def test_realtek_has_the_ota_1_image_at_its_address(self):
        self.assertEqual(self.collect(REALTEK), {
            "lsc-test.esphome-ota.uf2": "firmware.uf2",
            "lsc-test.app-partition-0xb000.bin": "image_ota1.0x00B000.bin",
        })

    def test_a_build_without_uf2_is_an_error(self):
        with tempfile.TemporaryDirectory() as root, self.assertRaises(SystemExit):
            collect_firmware.collect(build_folder(root, ["image_bk7238_app.ota.rbl"]), "lsc-test")

    def test_manifest_points_to_the_file_with_its_checksum(self):
        with tempfile.TemporaryDirectory() as root:
            build = build_folder(root, BEKEN)
            out = Path(root) / "out"
            collect_firmware.main([
                "--build-dir", str(build), "--out", str(out), "--file", "lsc-test", "--chip", "bk7238",
                "--version", "2.0.0.1", "--title", "Test", "--download-url", "https://x/releases/download/devices",
                "--release-url", "https://x/releases/tag/devices",
            ])
            manifest = json.loads((out / "manifests" / "lsc-test.json").read_text(encoding="utf-8"))
            ota = manifest["builds"][0]["ota"]
            self.assertEqual(ota["path"], "https://x/releases/download/devices/lsc-test.esphome-ota.uf2")
            self.assertEqual(ota["md5"], hashlib.md5(b"firmware.uf2").hexdigest())
            self.assertEqual(manifest["builds"][0]["chipFamily"], "bk7238")
            # the manifest is not among the files of the release
            self.assertFalse(list((out / "files").glob("*.json")))


if __name__ == "__main__":
    unittest.main()
