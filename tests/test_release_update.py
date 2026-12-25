"""Tests of components/release_update, built with g++:

- the installer: what happens to the firmware the chip starts next when the download or the image goes wrong,
  against a download and an OTA area in memory (tests/release_update/install.cpp),
- the reader that hands a manifest to the JSON parser while it arrives (tests/release_update/reader.cpp).

    python -m unittest tests.test_release_update
"""

import hashlib
import shutil
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPONENT = ROOT / "Action LSC Smart Connect Firmware" / "components" / "release_update"
HARNESS = Path(__file__).resolve().parent / "release_update" / "install.cpp"
READER = HARNESS.with_name("reader.cpp")

UF2_BLOCK = 512
UF2_MAGIC = (0x0A324655, 0x9E5D5157, 0x0AB16F30)


def uf2_image(blocks=400):
    """A UF2 file of `blocks` blocks (200 kB): magic numbers where the installer looks, something in between."""
    image = bytearray()
    for number in range(blocks):
        block = bytearray((number * 7 + i) % 251 for i in range(UF2_BLOCK))
        block[0:8] = struct.pack("<II", UF2_MAGIC[0], UF2_MAGIC[1])
        block[-4:] = struct.pack("<I", UF2_MAGIC[2])
        image += block
    return bytes(image)


class InstallerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if shutil.which("g++") is None:
            raise unittest.SkipTest("needs g++")
        cls.folder = Path(tempfile.mkdtemp())
        cls.binary = cls.folder / "install"
        subprocess.run(["g++", "-std=c++17", "-Wall", "-Werror", f"-I{COMPONENT}", str(HARNESS),
                        str(COMPONENT / "installer.cpp"), "-o", str(cls.binary)], check=True)
        cls.image_path = cls.folder / "image.uf2"
        cls.image = uf2_image()
        cls.image_path.write_bytes(cls.image)
        cls.md5 = hashlib.md5(cls.image).hexdigest()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.folder, ignore_errors=True)

    def install(self, *faults, image=None, md5=None):
        path = self.image_path
        if image is not None:
            path = self.folder / "other.bin"
            path.write_bytes(image)
        out = subprocess.run([str(self.binary), str(path), self.md5 if md5 is None else md5, *faults],
                             check=True, capture_output=True, text=True).stdout.strip()
        result = dict(part.split("=", 1) for part in out.replace("result=", "result=", 1).split(" ")
                      if "=" in part and not part.startswith("result="))
        result["result"] = out.split(" attempts=")[0][len("result="):]
        self.assertEqual(result["consistent"], "yes", out)
        return result

    # --- the way it should go -------------------------------------------------------------------------------

    def test_a_good_image_becomes_the_next_firmware(self):
        result = self.install()
        self.assertEqual((result["result"], result["boot"], result["aborts"]), ("installed", "new", "0"))
        self.assertEqual(int(result["written"]), len(self.image))

    # --- nothing touches the OTA area -------------------------------------------------------------------------

    def test_no_md5_no_install(self):
        for md5 in ("", "abc", "z" * 32):
            with self.subTest(md5=md5):
                result = self.install(md5=md5)
                self.assertEqual((result["result"], result["boot"], result["begins"]),
                                 ("the manifest names no MD5 of the image", "old", "0"))

    def test_an_error_page_is_no_image(self):
        page = b"<html><body>404 Not Found</body></html>" * 3000
        result = self.install(image=page, md5=hashlib.md5(page).hexdigest())
        self.assertEqual((result["result"], result["boot"], result["begins"]), ("the file is no UF2 image", "old", "0"))

    def test_a_tiny_file_is_no_firmware(self):
        tiny = uf2_image(blocks=8)
        result = self.install(image=tiny, md5=hashlib.md5(tiny).hexdigest())
        self.assertEqual((result["result"], result["begins"]), ("the file is too small to be a firmware", "0"))

    def test_an_image_too_big_for_the_ota_area(self):
        result = self.install(f"capacity={len(self.image) - 1}")
        self.assertEqual((result["result"], result["boot"], result["attempts"]),
                         ("the OTA area does not take the image", "old", "1"))

    # --- the network fails: the OTA area is dropped, the download tried again ---------------------------------

    def test_a_stalled_download_is_tried_again(self):
        result = self.install("stall_at=100000")
        self.assertEqual((result["result"], result["boot"], result["attempts"], result["aborts"]),
                         ("installed", "new", "2", "1"))

    def test_a_cut_download_is_tried_again(self):
        result = self.install("cut_at=150000:2")
        self.assertEqual((result["result"], result["boot"], result["attempts"], result["aborts"]),
                         ("installed", "new", "3", "2"))

    def test_no_connection_then_a_good_one(self):
        result = self.install("open_fail=2")
        self.assertEqual((result["result"], result["attempts"], result["begins"]), ("installed", "3", "1"))

    def test_the_network_never_comes_back(self):
        for fault in ("open_fail=all", "stall_at=1000:all", "cut_at=150000:all", "no_size=all"):
            with self.subTest(fault=fault):
                result = self.install(fault)
                self.assertEqual((result["boot"], result["attempts"], result["retries"]), ("old", "3", "2"))

    def test_a_cut_in_the_first_block(self):
        result = self.install("cut_at=100:all")
        self.assertEqual((result["result"], result["begins"]), ("the download ended early", "0"))

    # --- the image or the flash fails: no second try, the old firmware stays ----------------------------------

    def test_a_changed_byte_fails_the_md5_check(self):
        result = self.install("flip_at=123456:all")
        self.assertEqual((result["result"], result["boot"], result["attempts"]),
                         ("the image did not pass the check (MD5 or format)", "old", "1"))

    def test_the_wrong_md5(self):
        result = self.install(md5="0" * 32)
        self.assertEqual((result["result"], result["boot"]), ("the image did not pass the check (MD5 or format)", "old"))

    def test_the_flash_refuses_a_write(self):
        result = self.install("write_fail_at=50000")
        self.assertEqual((result["result"], result["boot"], result["attempts"], result["aborts"]),
                         ("writing the image failed", "old", "1", "1"))

    def test_every_fault_leaves_the_old_firmware_or_installs_the_whole_image(self):
        # A sweep over where the download breaks: either the full image is in, or the old firmware starts.
        for position in range(0, len(self.image) + 1, 25 * UF2_BLOCK + 17):
            for fault in (f"stall_at={position}:all", f"cut_at={position}:all", f"flip_at={position}:all"):
                with self.subTest(fault=fault):
                    result = self.install(fault)
                    if result["boot"] == "new":
                        self.assertEqual(int(result["written"]), len(self.image))


class ReaderTest(unittest.TestCase):
    """A manifest may have any size and arrives in packets of any size."""

    @classmethod
    def setUpClass(cls):
        if shutil.which("g++") is None:
            raise unittest.SkipTest("needs g++")
        cls.folder = Path(tempfile.mkdtemp())
        cls.binary = cls.folder / "reader"
        subprocess.run(["g++", "-std=c++17", "-Wall", "-Werror", f"-I{COMPONENT}", str(READER), "-o", str(cls.binary)], check=True)
        cls.content = bytes(i * 31 % 256 for i in range(100_000))
        cls.path = cls.folder / "manifest.json"
        cls.path.write_bytes(cls.content)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.folder, ignore_errors=True)

    def read(self, *arguments):
        run = subprocess.run([str(self.binary), str(self.path), *map(str, arguments)], check=True, capture_output=True)
        return run.stdout, run.stderr.decode()

    def test_every_byte_arrives_once_and_in_order(self):
        for packet in (1, 100, 256, 1460):
            for block in (0, 1, 7, 256, 5000):
                with self.subTest(packet=packet, block=block):
                    content, report = self.read(packet, block)
                    self.assertEqual(content, self.content)
                    self.assertEqual(report, f"received={len(self.content)} reads_after_end=0")

    def test_a_connection_that_breaks_ends_the_input(self):
        content, report = self.read(100, 0, 1000)
        self.assertEqual(content, self.content[:1000])
        self.assertEqual(report, "received=1000 reads_after_end=0")


if __name__ == "__main__":
    unittest.main()
