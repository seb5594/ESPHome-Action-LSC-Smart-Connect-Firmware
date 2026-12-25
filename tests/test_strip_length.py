"""The LED buffers of the universal firmware (components/tuya_profile/strip_length.h): long enough for the strip the
device turns out to have, and left alone when the memory is short. Built with g++ and the address sanitizer.

    python -m unittest tests.test_strip_length
"""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPONENT = ROOT / "Action LSC Smart Connect Firmware" / "components" / "tuya_profile"
HARNESS = Path(__file__).resolve().parent / "strip_length" / "strip_length.cpp"
STUBS = Path(__file__).resolve().parent / "stubs"


class StripLengthTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if shutil.which("g++") is None:
            raise unittest.SkipTest("needs g++")
        cls.folder = Path(tempfile.mkdtemp())
        cls.binary = cls.folder / "strip_length"
        command = ["g++", "-std=c++17", "-Wall", "-Werror", f"-I{COMPONENT}", f"-I{STUBS}", str(HARNESS), "-o", str(cls.binary)]
        if subprocess.run([*command, "-fsanitize=address"], capture_output=True).returncode != 0:
            subprocess.run(command, check=True)  # musl has no address sanitizer

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.folder, ignore_errors=True)

    def set_length(self, leds, allocations):
        # The buffers stay for as long as the device runs, that is no leak.
        out = subprocess.run([str(self.binary), str(leds), str(allocations)], check=True, capture_output=True, text=True,
                             env={**os.environ, "ASAN_OPTIONS": "detect_leaks=0"}).stdout
        return out.strip()

    def test_the_buffers_hold_the_whole_strip(self):
        for leds in (1, 30, 165):
            with self.subTest(leds=leds):
                self.assertEqual(self.set_length(leds, allocations=2), f"set=1 leds={leds} in_use=2")

    def test_without_memory_the_strip_stays_as_it_was_built(self):
        for allocations in (0, 1):
            with self.subTest(allocations=allocations):
                self.assertEqual(self.set_length(165, allocations), "set=0 leds=1 in_use=0")


if __name__ == "__main__":
    unittest.main()
