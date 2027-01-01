"""A stand-in for the Tuya MCU of a ceiling light: speaks the serial protocol on a pseudo terminal and remembers what a
person in the room would see.

How the real MCU behaves in the corner cases is written down nowhere. So every habit it may have is a switch, and the
light has to come out right with each of them:

    ignores_off      drops everything but the power while the lamp is off
    channels_off     switches the lamp off when the colour and the white LEDs are both off for a moment
    busy_after_mode  misses what arrives within 200 ms after a new work mode
    busy_after_on    misses what arrives within 200 ms after the lamp came on
    channels_follow  the LED channels go off together with the power
    level_is_white   a new white brightness ends the colour mode, the LED channels stay as they are
    colour_is_mode   a new colour ends the white light or the scene
    scene_dark       shows nothing in the work mode "scene"
    forgets          comes on with its defaults, what it was told while it was off is lost

    late_off         goes off on its own, 150 ms after a switch-on
    reboots          restarts 100 ms after a switch-on

The last two happen once, at the first switch-on after `armed` was set.
"""

import os
import pty
import select
import struct
import threading
import time
import tty

POWER, MODE, BRIGHTNESS, WHITE_TONE, COLOUR = 20, 21, 22, 23, 24
COLOUR_LEDS, WHITE_LEDS, SCENE = 54, 63, 64
SKY, WHITE_LIGHT, COLOUR_LIGHT, SCENE_LIGHT = 0, 2, 3, 4

RAW, BOOL, VALUE, STRING, ENUM = range(5)
TYPES = {POWER: BOOL, MODE: ENUM, BRIGHTNESS: VALUE, WHITE_TONE: VALUE, COLOUR: STRING, 34: BOOL,
         COLOUR_LEDS: BOOL, WHITE_LEDS: BOOL, SCENE: RAW, 65: BOOL}

# What the lamp shows on its own after a power cut: a very dim white.
DEFAULTS = {MODE: WHITE_LIGHT, BRIGHTNESS: 10, WHITE_TONE: 0, COLOUR: "00000000000a", COLOUR_LEDS: False, WHITE_LEDS: True}

HEARTBEAT, PRODUCT, CONFIGURATION, WIFI_STATE, WRITE, REPORT, QUERY = 0x00, 0x01, 0x02, 0x03, 0x06, 0x07, 0x08
SECONDS_PER_BYTE = 10 / 9600


def encode(value, kind):
    if kind == VALUE:
        return struct.pack(">I", value)
    if kind == STRING:
        return value.encode()
    return value if kind == RAW else bytes([value])


def decode(data, kind):
    if kind == VALUE:
        return struct.unpack(">I", data)[0]
    if kind == STRING:
        return data.decode()
    if kind == RAW:
        return bytes(data)
    return bool(data[0]) if kind == BOOL else data[0]


class SimulatedMcu:
    def __init__(self, habits=()):
        self.habits = set(habits)
        self.armed = False
        self.state = {**DEFAULTS, POWER: False, 34: False, 65: False, SCENE: b"\x00\x01"}
        self.just_started = True  # the first heartbeat after a start is answered with 0
        self.mode_changed_at = self.switched_on_at = 0.0

        self.log = []
        self.started_at = time.monotonic()
        self.lock = threading.RLock()

        self.master, self.slave = pty.openpty()
        tty.setraw(self.master)
        tty.setraw(self.slave)
        self.port = os.ttyname(self.slave)
        self.running = True
        self.reader = threading.Thread(target=self._read, daemon=True)
        self.reader.start()

    def close(self):
        self.running = False
        self.reader.join()
        os.close(self.master)
        os.close(self.slave)

    def note(self, text):
        self.log.append(f"{time.monotonic() - self.started_at:7.2f}  {text}")

    @property
    def shows(self):
        """What a person in the room sees."""
        mode = self.state[MODE]
        if self.state[POWER]:
            if mode == WHITE_LIGHT and self.state[WHITE_LEDS]:
                return f"white {self.state[BRIGHTNESS]}"
            if mode == COLOUR_LIGHT and self.state[COLOUR_LEDS] and self.state[COLOUR][8:] != "0000":
                return f"colour {self.state[COLOUR]}"
            if mode == SKY or mode == SCENE_LIGHT and "scene_dark" not in self.habits:
                return f"scene {self.state[SCENE].hex()}"
        return "dark"

    # --- the remote and the wall switch -------------------------------------------------------------------------------

    def press_power(self, on, who="the remote"):
        with self.lock:
            self.note(f"        {who} switches the lamp {'on' if on else 'off'}")
            self.state[POWER] = on
            self._report(POWER)

    def press_mode(self, mode, scene=None):
        with self.lock:
            self.note(f"        the remote picks work mode {mode}, scene {scene}")
            self.state[MODE] = mode
            self._report(MODE)
            if scene is not None:
                self.state[SCENE] = struct.pack(">H", scene)
                self._report(SCENE)

    def restart(self, power=False):
        """Everything is back to the defaults. Only the answer to the next heartbeat tells."""
        with self.lock:
            self.note("        the MCU restarts")
            self.state.update({**DEFAULTS, POWER: power})
            self.just_started = True

    # --- the serial line ----------------------------------------------------------------------------------------------

    def _read(self):
        buffer = b""
        while self.running:
            if not select.select([self.master], [], [], 0.1)[0]:
                continue
            buffer += os.read(self.master, 512)
            while len(buffer) >= 7:
                if buffer[:2] != b"\x55\xaa":
                    buffer = buffer[1:]
                    continue
                end = 7 + struct.unpack(">H", buffer[4:6])[0]
                if len(buffer) < end:
                    break
                with self.lock:
                    self._answer(buffer[3], buffer[6:end - 1])
                buffer = buffer[end:]

    def _send(self, command, payload=b""):
        frame = bytes([0x55, 0xAA, 0x03, command]) + struct.pack(">H", len(payload)) + payload
        time.sleep((len(frame) + 1) * SECONDS_PER_BYTE)
        os.write(self.master, frame + bytes([sum(frame) & 0xFF]))

    def _report(self, *datapoints):
        for datapoint in datapoints:
            kind = TYPES[datapoint]
            data = encode(self.state[datapoint], kind)
            self._send(REPORT, bytes([datapoint, kind]) + struct.pack(">H", len(data)) + data)

    def _answer(self, command, payload):
        if command == HEARTBEAT:
            self._send(HEARTBEAT, b"\x00" if self.just_started else b"\x01")
            self.just_started = False
        elif command == PRODUCT:
            self._send(PRODUCT, b'{"p":"simulated","v":"1.0.0","m":0}')
        elif command in (CONFIGURATION, WIFI_STATE):
            self._send(command)
        elif command == QUERY:
            self._report(*sorted(TYPES))
        elif command == WRITE:
            self._write(payload[0], decode(payload[4:], TYPES[payload[0]]))

    def _misses(self, datapoint):
        now = time.monotonic()
        return ("ignores_off" in self.habits and not self.state[POWER] and datapoint != POWER
                or "busy_after_mode" in self.habits and now - self.mode_changed_at < 0.2
                or "busy_after_on" in self.habits and now - self.switched_on_at < 0.2)

    def _write(self, datapoint, value):
        missed = self._misses(datapoint)
        shown = value.hex() if isinstance(value, bytes) else value
        self.note(f"DP{datapoint} = {shown}{'  (missed)' if missed else ''}")
        if missed:
            self._report(datapoint)
            return

        is_new = value != self.state[datapoint]
        self.state[datapoint] = value
        self._report(datapoint)
        if is_new:
            self._react(datapoint)

    def _react(self, datapoint):
        """The habits: what else a new value changes."""
        if datapoint == MODE:
            self.mode_changed_at = time.monotonic()
        elif datapoint == BRIGHTNESS and "level_is_white" in self.habits and self.state[MODE] == COLOUR_LIGHT:
            self._change(MODE, WHITE_LIGHT)
        elif datapoint == COLOUR and "colour_is_mode" in self.habits and self.state[MODE] != COLOUR_LIGHT:
            self._change(MODE, COLOUR_LIGHT)
        elif datapoint in (COLOUR_LEDS, WHITE_LEDS):
            if "channels_off" in self.habits and not self.state[COLOUR_LEDS] and not self.state[WHITE_LEDS]:
                self._change(POWER, False)
        elif datapoint == POWER and not self.state[POWER]:
            if "channels_follow" in self.habits:
                self._change(COLOUR_LEDS, False)
                self._change(WHITE_LEDS, False)
        elif datapoint == POWER:
            self._came_on()

    def _came_on(self):
        self.switched_on_at = time.monotonic()
        if "forgets" in self.habits:
            for datapoint, value in DEFAULTS.items():
                self._change(datapoint, value)
        if self.armed and "late_off" in self.habits:
            self.armed = False
            threading.Timer(0.15, self.press_power, args=(False, "the MCU")).start()
        if self.armed and "reboots" in self.habits:
            self.armed = False
            threading.Timer(0.1, self.restart).start()

    def _change(self, datapoint, value):
        self.note(f"        the MCU sets DP{datapoint} = {value}")
        self.state[datapoint] = value
        self._report(datapoint)
