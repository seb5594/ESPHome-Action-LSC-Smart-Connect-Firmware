"""Tests of the light groups (components/light_group): which group a name means, and the packets between the
members. Built with g++ from group_protocol.cpp (tests/light_group/protocol.cpp).

    python -m unittest tests.test_light_group
"""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMPONENT = ROOT / "Action LSC Smart Connect Firmware" / "components" / "light_group"
HARNESS = Path(__file__).resolve().parent / "light_group" / "protocol.cpp"


class LightGroupTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if shutil.which("g++") is None:
            raise unittest.SkipTest("needs g++")
        cls.folder = Path(tempfile.mkdtemp())
        cls.binary = cls.folder / "protocol"
        subprocess.run(["g++", "-std=c++17", "-Wall", "-Werror", f"-I{COMPONENT}", str(HARNESS),
                        str(COMPONENT / "group_protocol.cpp"), "-o", str(cls.binary)], check=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.folder, ignore_errors=True)

    def run_lines(self, *lines):
        out = subprocess.run([str(self.binary)], input="\n".join(lines) + "\n", check=True, capture_output=True,
                             text=True).stdout
        return out.strip().splitlines()

    def name(self, text, typed_in=False):
        return self.run_lines(f"name {1 if typed_in else 0} {text}")[0]

    # --- which group a name means --------------------------------------------------------------------------

    def test_numbered_device_names_form_a_group(self):
        self.assertEqual(self.name("Livingroom Battletron Lightbar 1"),
                         "group=Livingroom Battletron Lightbar number=1 hosts=1")
        self.assertEqual(self.name("Livingroom Battletron Lightbar 2"),
                         "group=Livingroom Battletron Lightbar number=2 hosts=0")
        self.assertEqual(self.name("Kitchen Strip 12"), "group=Kitchen Strip number=12 hosts=0")

    def test_a_device_name_without_a_number_is_no_group(self):
        for name in ("Livingroom Battletron Lightbar", "Light Bar 0", "Light Bar 01", "Light Bar 100", "Lightbar2",
                     "Light Bar 4f12a9", "Light Bar 123456", "3", ""):
            with self.subTest(name=name):
                self.assertEqual(self.name(name), "group= number=0 hosts=0")

    def test_a_typed_in_name_is_a_group_with_or_without_a_number(self):
        self.assertEqual(self.name("Wohnzimmer", typed_in=True), "group=Wohnzimmer number=0 hosts=0")
        self.assertEqual(self.name("  Wohnzimmer Lichtleiste 1 ", typed_in=True),
                         "group=Wohnzimmer Lichtleiste number=1 hosts=1")
        self.assertEqual(self.name("   ", typed_in=True), "group= number=0 hosts=0")

    # --- which packets count ---------------------------------------------------------------------------------

    def packets(self, *packets):
        return self.run_lines(*(f"packet {sender} {sequence} {ms}" for sender, sequence, ms in packets))

    def test_a_second_copy_and_a_late_packet_are_dropped(self):
        self.assertEqual(self.packets((1, 7, 1000), (1, 7, 1150), (1, 9, 1200), (1, 8, 1210), (1, 10, 1300)),
                         ["new", "old", "new", "old", "new"])

    def test_senders_are_counted_on_their_own(self):
        self.assertEqual(self.packets((1, 500, 1000), (2, 3, 1001), (2, 3, 1002)), ["new", "new", "old"])

    def test_a_sender_that_restarted_is_heard_even_when_its_first_packet_got_lost(self):
        self.assertEqual(self.packets((1, 40000, 1000), (1, 2, 9000), (1, 3, 9100)), ["new", "new", "new"])

    def test_the_clock_may_run_over(self):
        self.assertEqual(self.packets((1, 5, 2**32 - 100), (1, 5, 50), (1, 6, 60)), ["new", "old", "new"])

    # --- the packets ---------------------------------------------------------------------------------------

    def test_a_command_arrives_as_it_was_sent(self):
        packet, = self.run_lines("state Living 1 0.5 1 1 0.25 0 0")
        decoded, = self.run_lines(f"decode {packet}")
        self.assertEqual(decoded, "state group=Living sender=11223344 seq=7 on=1 brightness=0.500 mode=1 "
                                  "rgb=1.000,0.250,0.000 mireds=0")
        packet, = self.run_lines("state Living 0 1 2 1 1 1 370")
        self.assertIn("on=0 brightness=1.000 mode=2 rgb=1.000,1.000,1.000 mireds=370",
                      self.run_lines(f"decode {packet}")[0])

    def test_a_hello_carries_name_and_number(self):
        packet, = self.run_lines("hello Living 2 Living Room Light Bar 2")
        self.assertEqual(self.run_lines(f"decode {packet}")[0],
                         "hello group=Living sender=55667788 seq=3 number=2 label=Living Room Light Bar 2")

    def test_broken_and_foreign_packets_are_dropped(self):
        packet, = self.run_lines("state Living 1 0.5 1 1 0.25 0 0")
        cut = [f"decode {packet[:end]}" for end in range(0, len(packet), 2)]
        self.assertEqual(set(self.run_lines(*cut)), {"invalid"})
        foreign = ["decode " + "58" + packet[2:],          # another magic number
                   "decode " + packet[:4] + "02" + packet[6:],  # a later version
                   "decode " + packet + "00",               # a byte too many
                   "decode " + packet[:24] + "00" + packet[26:]]  # no group
        self.assertEqual(self.run_lines(*foreign), ["invalid"] * len(foreign))

    def test_levels_are_kept_to_their_range(self):
        packet, = self.run_lines("state Living 1 7 1 -1 2 0.5 99999")
        decoded = self.run_lines(f"decode {packet}")[0]
        self.assertIn("brightness=1.000", decoded)
        self.assertIn("rgb=0.000,1.000,0.500", decoded)
        self.assertIn("mireds=65535", decoded)


if __name__ == "__main__":
    unittest.main()
