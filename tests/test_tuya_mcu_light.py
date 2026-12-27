"""The light behind a Tuya MCU (lib/light/tuya_mcu): does the lamp show what Home Assistant shows?

Builds the Ceiling Skyscape Light for this computer, connects it to a simulated MCU (tuya_mcu/simulated_mcu.py) and
switches it over the API of ESPHome, like Home Assistant does. Needs ESPHome, a C++ compiler and Linux or macOS; without
them the test is skipped. Takes about a minute, all situations run side by side.

    python -m unittest tests.test_tuya_mcu_light
    SITUATION=remote python -m unittest tests.test_tuya_mcu_light      only those with this word in their name

A situation that fails prints everything that went over the serial line, with the time in seconds.
"""

import asyncio
import importlib.util
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIRMWARE = ROOT / "Action LSC Smart Connect Firmware"
SIMULATOR = Path(__file__).resolve().parent / "tuya_mcu"
DEVICE = "devices/light/3224757 - Ceiling Skyscape Light.yaml"

sys.path.insert(0, str(SIMULATOR))
from simulated_mcu import SKY, WHITE_LIGHT, SimulatedMcu  # noqa: E402

BUILD_FILE = f"""
packages:
  device: !include "{FIRMWARE}/{DEVICE}"
substitutions:
  device_hostname: simulated-light
  device_chip: ../../../tests/tuya_mcu/host
  firmware_folder: "{FIRMWARE}"
uart:
  - id: !extend mcu_uart
    tx_pin: !remove
    rx_pin: !remove
    port: /dev/ttyS0
"""

# The colour modes of the API.
WHITE_TONE, RGB = 11, 35

# How long the light may take. After a start it waits for the handshake with the MCU first.
HANDSHAKE = 5
SWITCHED = 3

# What Home Assistant sends, and what the lamp has to show then.
WHITE = (dict(state=True, color_mode=WHITE_TONE, color_temperature=250, brightness=0.8, effect="None"), "white 800")
COLOUR = (dict(state=True, color_mode=RGB, rgb=(1.0, 0.0, 0.2), brightness=0.8, effect="None"), "colour 015c03e80320")
SKY_SCENE = (dict(state=True, effect="Skyscape: Blue Sky with Clouds"), "scene 0003")
RAINBOW = (dict(state=True, effect="Rainbow"), "scene 0011")
COLOUR_CYCLE = (dict(state=True, effect="Colorful"), "colour ...")
OFF = (dict(state=False), "dark")
ON = dict(state=True)

LIGHTS = {"white": WHITE, "colour": COLOUR, "sky": SKY_SCENE, "rainbow": RAINBOW}
HABITS = ("no_habit", "ignores_off", "channels_off", "busy_after_mode", "busy_after_on", "channels_follow", "level_is_white",
          "colour_is_mode", "scene_dark", "forgets", "late_off", "reboots")


def free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


async def answers(port):
    """Waits until the module has started."""
    for _ in range(100):
        try:
            _, writer = await asyncio.open_connection("127.0.0.1", port)
            writer.close()
            return
        except ConnectionError:
            await asyncio.sleep(0.1)
    raise TimeoutError(f"nothing answers on port {port}")


class Room:
    """A lamp with its MCU and its module, and Home Assistant."""

    program = None

    def __init__(self, *habits):
        self.mcu = SimulatedMcu(habits)
        self.memory = tempfile.mkdtemp(prefix="simulated-light-")
        self.problems = []

    async def __aenter__(self):
        await self.start_module()
        await asyncio.sleep(HANDSHAKE)
        return self

    async def __aexit__(self, *_):
        await self.stop_module()
        self.mcu.close()
        shutil.rmtree(self.memory)

    async def start_module(self):
        from aioesphomeapi import APIClient, LightInfo

        port = free_port()
        self.module = subprocess.Popen(
            [str(self.program)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            env={**os.environ, "ESPHOME_PREFDIR": self.memory, "SIMULATED_MCU": self.mcu.port, "SIMULATED_API_PORT": str(port)})
        await answers(port)
        self.api = APIClient("127.0.0.1", port, "")
        await self.api.connect(login=True)
        entities, _ = await self.api.list_entities_services()
        self.light = next(entity for entity in entities if isinstance(entity, LightInfo) and entity.effects)
        self.api.subscribe_states(self._take_state)

    async def stop_module(self):
        await self.api.disconnect()
        self.module.terminate()
        self.module.wait()

    def _take_state(self, state):
        if state.key == self.light.key:
            self.home_assistant = state
            self.mcu.note(f"                Home Assistant shows {'on' if state.state else 'off'}, effect {state.effect or 'None'}")

    async def send(self, light, wait=SWITCHED):
        command = light if isinstance(light, dict) else light[0]
        self.mcu.note(f"*** Home Assistant sends {command}")
        self.api.light_command(key=self.light.key, **command)
        await asyncio.sleep(wait)

    def expect(self, light):
        """The lamp and Home Assistant both show it."""
        wanted = light if isinstance(light, str) else light[1]
        shown = self.mcu.shows
        right = shown.startswith(wanted[:-3]) if wanted.endswith("...") else shown == wanted
        if not right or self.home_assistant.state != (wanted != "dark"):
            problem = f"the lamp shows '{shown}' instead of '{wanted}', Home Assistant shows {'on' if self.home_assistant.state else 'off'}"
            self.problems.append(problem)
            self.mcu.note(f"!!! {problem}")


# --- situations -------------------------------------------------------------------------------------------------------

async def off_and_on_twice(light, habit):
    """The first switch-on is the interesting one, the second one often hides a problem."""
    async with Room(habit) as room:
        await room.send(light)
        room.expect(light)
        for first_time in (True, False):
            await room.send(OFF)
            room.expect(OFF)
            room.mcu.armed = first_time
            await room.send(ON, wait=6 if habit == "reboots" else SWITCHED)
            room.expect(light)
    return room


async def first_start_ever():
    async with Room() as room:
        room.expect(RAINBOW)
        await room.send(OFF)
        room.expect(OFF)
        await room.send(ON)
        room.expect(RAINBOW)
    return room


async def remote_off_then_on_in_home_assistant():
    async with Room() as room:
        await room.send(WHITE)
        room.mcu.press_power(False)
        await asyncio.sleep(2)
        room.expect(OFF)
        await room.send(ON)
        room.expect(WHITE)
    return room


async def remote_on():
    async with Room() as room:
        await room.send(COLOUR)
        await room.send(OFF)
        room.mcu.press_power(True)
        await asyncio.sleep(SWITCHED)
        room.expect(COLOUR)
    return room


async def remote_on_with_a_scene():
    async with Room() as room:
        await room.send(SKY_SCENE)
        await room.send(OFF)
        room.mcu.press_power(True)
        room.mcu.press_mode(SKY, 0x0005)
        await asyncio.sleep(SWITCHED)
        room.expect("scene 0005")
    return room


async def remote_pressed_quickly():
    async with Room() as room:
        await room.send(WHITE)
        for on in (False, True, False, True):
            room.mcu.press_power(on)
            await asyncio.sleep(0.35)
        await asyncio.sleep(SWITCHED)
        room.expect(WHITE)
    return room


async def remote_picks_a_scene():
    async with Room() as room:
        await room.send(WHITE)
        room.mcu.press_mode(SKY, 0x0004)
        await asyncio.sleep(SWITCHED)
        room.expect("scene 0004")
        await room.send(COLOUR)
        room.expect(COLOUR)
    return room


async def remote_ends_a_scene():
    async with Room() as room:
        await room.send(WHITE)
        await room.send(SKY_SCENE)
        room.mcu.press_mode(WHITE_LIGHT)
        await asyncio.sleep(SWITCHED)
        room.expect("white ...")
        if room.home_assistant.effect not in ("", "None"):
            room.problems.append(f"the effect is still {room.home_assistant.effect}")
    return room


async def switched_faster_than_the_mcu_answers():
    async with Room() as room:
        await room.send(COLOUR)
        for light in (OFF, ON, OFF, ON, OFF):
            await room.send(light, wait=0.12)
        await asyncio.sleep(SWITCHED)
        room.expect(OFF)
        for light in (ON, OFF, ON):
            await room.send(light, wait=0.12)
        await asyncio.sleep(SWITCHED)
        room.expect(COLOUR)
    return room


async def colour_right_after_a_scene(pause):
    async with Room() as room:
        await room.send(WHITE)
        await room.send(SKY_SCENE, wait=pause)
        await room.send(COLOUR)
        room.expect(COLOUR)
        await room.send(SKY_SCENE)
        room.expect(SKY_SCENE)
    return room


async def dimmed_then_colour_then_white():
    async with Room() as room:
        await room.send(WHITE)
        await room.send(dict(state=True, brightness=0.3))
        room.expect("white 300")
        await room.send(COLOUR)
        room.expect(COLOUR)
        await room.send(WHITE)
        room.expect(WHITE)
    return room


async def power_cut(light, before=None, mcu_comes_on=True, right_after=None):
    """`before` is sent ahead of the power cut, `right_after` as soon as the module is back."""
    async with Room() as room:
        await room.send(light)
        if before:
            await room.send(before)
        await room.stop_module()
        room.mcu.restart(power=mcu_comes_on)
        await room.start_module()
        if right_after:
            await room.send(right_after, wait=0)
        await asyncio.sleep(HANDSHAKE + 1)
        room.expect(right_after or before or light)
    return room


async def mcu_restarts(light):
    """The hub notices it with the next heartbeat, within 15 s."""
    async with Room() as room:
        await room.send(light)
        room.mcu.restart()
        await asyncio.sleep(18)
        room.expect(light)
    return room


SITUATIONS = {
    **{f"{name}_{habit}": partial(off_and_on_twice, light, habit) for name, light in LIGHTS.items() for habit in HABITS},
    **{f"mcu_restarts_{name}": partial(mcu_restarts, light) for name, light in {**LIGHTS, "colour_cycle": COLOUR_CYCLE}.items()},
    **{f"colour_{pause}_ms_after_a_scene": partial(colour_right_after_a_scene, pause / 1000) for pause in (50, 200, 450, 1000)},
    "first_start_ever": first_start_ever,
    "remote_off_then_on_in_home_assistant": remote_off_then_on_in_home_assistant,
    "remote_on": remote_on,
    "remote_on_with_a_scene": remote_on_with_a_scene,
    "remote_pressed_quickly": remote_pressed_quickly,
    "remote_picks_a_scene": remote_picks_a_scene,
    "remote_ends_a_scene": remote_ends_a_scene,
    "switched_faster_than_the_mcu_answers": switched_faster_than_the_mcu_answers,
    "dimmed_then_colour_then_white": dimmed_then_colour_then_white,
    "power_cut_colour": partial(power_cut, COLOUR),
    "power_cut_sky": partial(power_cut, SKY_SCENE),
    "power_cut_while_off": partial(power_cut, COLOUR, before=OFF),
    "power_cut_mcu_stays_off": partial(power_cut, COLOUR, mcu_comes_on=False),
    "power_cut_sky_mcu_stays_off": partial(power_cut, SKY_SCENE, mcu_comes_on=False),
    "power_cut_then_white_at_once": partial(power_cut, SKY_SCENE, right_after=WHITE),
}


async def play(situations):
    rooms = await asyncio.gather(*(situation() for situation in situations.values()))
    return dict(zip(situations, rooms))


class TuyaMcuLightTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if os.name != "posix" or any(importlib.util.find_spec(name) is None for name in ("esphome", "aioesphomeapi")):
            raise unittest.SkipTest("needs ESPHome on Linux or macOS")
        cls.folder = Path(tempfile.mkdtemp(prefix="simulated-light-build-"))
        cls.addClassCleanup(shutil.rmtree, cls.folder, ignore_errors=True)
        (cls.folder / "light.yaml").write_text(BUILD_FILE, encoding="utf-8")
        build = subprocess.run([sys.executable, "-m", "esphome", "compile", "light.yaml"], cwd=cls.folder, capture_output=True, text=True)
        if build.returncode != 0:
            raise RuntimeError(f"the light does not build for this computer:\n{(build.stdout + build.stderr)[-4000:]}")
        Room.program = next(cls.folder.glob(".esphome/build/*/.pioenvs/*/program"))

    def test_the_lamp_shows_what_home_assistant_shows(self):
        word = os.environ.get("SITUATION", "")
        for name, room in asyncio.run(play({name: run for name, run in SITUATIONS.items() if word in name})).items():
            with self.subTest(name):
                self.assertFalse(room.problems, "\n" + "\n".join(room.mcu.log))


if __name__ == "__main__":
    unittest.main()
