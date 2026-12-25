"""Tests of the HDMI picture of the HDMI Sync Box: which cells of the 16 x 16
picture the strip shows, the zones for the lights next to the TV, the tone
curve and the sync level (components/hdmi_screen_receiver, screen_mapper.h),
built with g++ around tests/hdmi_screen/edges.cpp.

    python -m unittest tests.test_hdmi_screen
"""

import math
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPONENT = ROOT / "Action LSC Smart Connect Firmware" / "components" / "hdmi_screen_receiver"
HERE = Path(__file__).resolve().parent / "hdmi_screen"


def original_cell(index, count):
    """Function 0x598fc of the original firmware: the cell under the middle of the pixel."""
    return max(0, min(15, math.ceil((2 * index + 1) * 16 / (2 * count)) - 1))


def original_tone(value, gamma=0.6, scale=0.9):
    """Function 0x5d3f4 of the original firmware with its defaults (data at 0x400a0c)."""
    top = math.floor(scale * 256)
    out = max(0, min(255, int((((value * scale + 0.5) / top) ** (1 / gamma)) * top - 0.5)))
    return 1 if out == 0 and value >= 2 else out


@unittest.skipUnless(shutil.which("g++"), "needs g++")
class HdmiScreenTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = Path(tempfile.mkdtemp(prefix="hdmi-screen-"))
        cls.program = cls.build / "edges"
        subprocess.run(["g++", "-std=c++17", "-Wall", "-Werror", f"-I{COMPONENT}", str(HERE / "edges.cpp"),
                        "-o", str(cls.program)], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.build, ignore_errors=True)

    def run_edges(self, *args):
        return subprocess.run([str(self.program), *map(str, args)], check=True, capture_output=True,
                              text=True).stdout.split()

    def strip(self, left, top, right, bottom, from_right=False, mirror=False):
        cells = self.run_edges("strip", left, top, right, bottom, int(from_right), int(mirror))
        return [tuple(map(int, cell.split(","))) for cell in cells]

    def test_sampling_matches_the_original_firmware(self):
        for count in (1, 3, 7, 14, 16, 20, 28):
            with self.subTest(count=count):
                expected = [original_cell(i, count) for i in range(count)]
                self.assertEqual(list(map(int, self.run_edges("cells", count))), expected)

    def test_strip_from_the_left(self):
        pixels = self.strip(7, 14, 7, 0)
        self.assertEqual(len(pixels), 28)
        left, top, right = pixels[:7], pixels[7:21], pixels[21:]

        # Up the left side in column 1, along the top in row 1, down the right in column 14.
        self.assertEqual({column for column, _ in left}, {1})
        self.assertEqual([row for _, row in left], sorted((row for _, row in left), reverse=True))
        self.assertEqual({row for _, row in top}, {1})
        self.assertEqual([column for column, _ in top], sorted(column for column, _ in top))
        self.assertEqual({column for column, _ in right}, {14})
        self.assertEqual([row for _, row in right], sorted(row for _, row in right))

    def test_strip_from_the_right_is_the_original_direction(self):
        # The original firmware: right side bottom to top, top right to left, left side top to bottom.
        pixels = self.strip(7, 14, 7, 0, from_right=True)
        right, top, left = pixels[:7], pixels[7:21], pixels[21:]
        self.assertEqual(right[0], (14, original_cell(6, 7)))
        self.assertEqual(top[0], (original_cell(13, 14), 1))
        self.assertEqual(left[-1], (1, original_cell(6, 7)))

    def test_wall_mounting_goes_round(self):
        pixels = self.strip(5, 9, 5, 9)
        bottom = pixels[19:]
        self.assertEqual({row for _, row in bottom}, {14})
        self.assertEqual([column for column, _ in bottom], sorted((column for column, _ in bottom), reverse=True))

    def test_mirror_swaps_left_and_right(self):
        plain, mirrored = self.strip(7, 14, 7, 0), self.strip(7, 14, 7, 0, mirror=True)
        self.assertEqual([(15 - column, row) for column, row in plain], mirrored)

    def test_tone_curve_matches_the_original_firmware(self):
        curve = list(map(int, self.run_edges("tone")))
        expected = [original_tone(value) for value in range(256)]
        differing = [value for value in range(256) if abs(curve[value] - expected[value]) > 1]
        self.assertEqual(differing, [])
        self.assertEqual((curve[0], curve[255]), (0, 229))

    def test_dark_noise_stays_dark(self):
        # A dark, slightly blue cell (the noise floor of the VGA sampling) used to come out
        # three times as bright and clearly blue.
        pixel, zone = self.run_edges("map", "141928", 0)
        self.assertLess(max(int(pixel[i:i + 2], 16) for i in (0, 2, 4)), 0x28)
        self.assertEqual(pixel, zone)

    def test_grey_stays_neutral(self):
        pixel, _ = self.run_edges("map", "808080", 0)
        red, green, blue = (int(pixel[i:i + 2], 16) for i in (0, 2, 4))
        self.assertEqual(red, green)
        self.assertEqual(green, blue)
        self.assertGreater(red, 0xA0)

    def test_zones_are_regions_of_the_picture(self):
        zones = self.run_edges("zones", "ff0000", "0000ff", 0)
        left, centre, right = zones[0:3], zones[3:6], zones[6:9]

        # Left a quarter of the red half, right of the blue half; the top third reaches into the
        # white rows, the bottom and middle thirds don't.
        self.assertEqual(left[:2], ["ff0000", "ff0000"])
        self.assertEqual(right[:2], ["0000ff", "0000ff"])
        self.assertNotEqual(left[2], "ff0000")
        self.assertNotEqual(right[2], "0000ff")

        # The centre's middle zone is the whole picture, a mix of all three colours.
        self.assertNotIn(centre[1], ("ff0000", "0000ff", "ffffff"))

    def test_zones_follow_the_mirror(self):
        plain, mirrored = self.run_edges("zones", "ff0000", "0000ff", 0), self.run_edges("zones", "ff0000", "0000ff", 1)
        self.assertEqual(plain[0:3], mirrored[6:9])
        self.assertEqual(plain[6:9], mirrored[0:3])

    def test_sync_levels(self):
        cases = {
            ("100000", 0): "300000",  # three times as bright
            ("c86400", 0): "ff8000",  # capped, hue kept
            ("c86400", 1): "804000",  # medium: half
            ("c86400", 2): "331a00",  # weak: a fifth
            ("000000", 0): "000000",
        }
        for (colour, level), expected in cases.items():
            with self.subTest(colour=colour, level=level):
                self.assertEqual(self.run_edges("level", colour, level), [expected])


if __name__ == "__main__":
    unittest.main()
