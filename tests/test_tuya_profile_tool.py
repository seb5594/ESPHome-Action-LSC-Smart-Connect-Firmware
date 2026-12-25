"""Tests of tools/tuya_profile.py, the offline reader of the Tuya configuration.

    python -m unittest tests.test_tuya_profile_tool     (needs pycryptodome)
"""

import base64
import contextlib
import os
import http.server
import io
import json
import sys
import tempfile
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# The tool keeps the schemas it fetched in a cache folder; the tests use one of their own, not the one of the repository.
os.environ["TUYA_SCHEMA_CACHE"] = tempfile.mkdtemp(prefix="schema-cache-")
sys.path.insert(0, str(ROOT / "Action LSC Smart Connect Firmware" / "tools"))
sys.path.insert(0, str(ROOT / "tests" / "device_detect"))

try:
    import tuya_flash
    import tuya_profile
except (ImportError, SystemExit):
    tuya_profile = None

PLUG = ("{Jsonver:1.1.8,module:CB2S,rl1_pin:8,rl1_lv:1,led1_pin:6,bt1_pin:7,bt1_lv:0,netled1_pin:10,"
        "ele_pin:26,vi_pin:24,sel_pin_pin:11,crc:74}")

# The configuration of a Battletron Light Bar (shortened), from a flash dump.
LIGHT_BAR = ("{Jsonver:1.1.4,module:CBU,category:0503,ctrl_pin:8,ctrl_lv:1,key_pin:20,key_lv:0,k2pin_pin:22,"
             "k2sfunc:6,k3pin_pin:28,k3sfunc:4,micpin:23,irpin:26,mosi:16,LedNum:33,crc:102}")


@unittest.skipIf(tuya_profile is None, "needs pycryptodome")
class TuyaProfileToolTest(unittest.TestCase):
    def run_tool(self, upk, schema=False, device_file=True, wifi="plain", baud_cfg=None):
        with tempfile.NamedTemporaryFile(suffix=".bin") as dump:
            dump.write(tuya_flash.flash_image(upk, schema=schema, wifi=wifi, baud_cfg=baud_cfg))
            dump.flush()
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                tuya_profile.main([dump.name] + (["--device-file"] if device_file else []))
        self.assertNotIn(tuya_flash.SECRET_MARKER, out.getvalue())
        return out.getvalue()

    def test_plug(self):
        out = self.run_tool(PLUG, schema=True)
        self.assertIn("Product key: keyabcdefgh1234", out)
        self.assertIn("  P8  relay 1, active high  (rl1_pin)", out)
        self.assertIn("  DP  21  enum   rw  [white, colour, scene, music]", out)
        self.assertIn("  device_chip: bk7231n", out)
        self.assertIn("  device_type: socket/power_socket", out)
        self.assertIn("  device_pin_socket_relays: [P8]", out)
        self.assertIn("  device_pin_bl0937_cf1: P24", out)

    def test_lights(self):
        cases = {
            "{module:WB2L,r_pin:6,g_pin:7,b_pin:8,c_pin:24,w_pin:26}": ("bk7231t", "rgbww", "device_pin_warm_white: P26"),
            "{module:CBLC5,r_pin:6,g_pin:7,b_pin:8,w_pin:26}": ("bk7231n", "rgbw", "device_pin_white: P26"),
            "{module:T1-2S,c_pin:24,w_pin:26}": ("bk7238", "cwww", "device_pin_cold_white: P24"),
        }
        for upk, (chip, light, line) in cases.items():
            with self.subTest(light=light):
                out = self.run_tool(upk)
                self.assertIn(f"device_chip: {chip}", out)
                self.assertIn(f"device_type: light/pwm/{light}", out)
                self.assertIn(line, out)

    def test_addressable_strip(self):
        out = self.run_tool(LIGHT_BAR, wifi="base64")
        self.assertIn("Addressable LEDs: 33 (LedNum)", out)
        self.assertIn("WiFi: the original firmware was set up for a network", out)
        self.assertIn("device_type: light/addressable/led_strip", out)
        for line in ["device_led_count: 33", "device_pin_power_button: P20", "device_pin_music_button: P22",
                     "device_pin_mode_button: P28", "device_pin_power_supply: P8", "device_pin_microphone: P23",
                     "device_pin_ir_receiver: P26"]:
            self.assertIn("  " + line, out)

    def test_never_paired_mcu_light(self):
        out = self.run_tool("", wifi="none", baud_cfg=9600)
        self.assertIn("A Tuya MCU does the work, at 9600 baud.", out)
        self.assertIn("WiFi: the original firmware was never set up for a network", out)
        self.assertIn("No datapoint schema: the device was never paired with the Tuya cloud.", out)

    def test_tuya_mcu_has_no_device_file(self):
        out = self.run_tool("{Jsonver:1.0.0,baud:9600}")
        self.assertIn("A Tuya MCU does the work, at 9600 baud.", out)
        self.assertIn("Nothing in the pins this project has a device type for", out)

    def test_no_storage(self):
        with tempfile.NamedTemporaryFile(suffix=".bin") as dump:
            dump.write(b"\xff" * 0x200000)
            dump.flush()
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(tuya_profile.main([dump.name]), 1)
        self.assertIn("No Tuya storage", out.getvalue())


# The Tuya storage of a BK7238 alone, as the kickstart firmware serves it: 44 kB from 0x1F5000.
STORAGE_ADDRESS, STORAGE_SIZE = 0x1F5000, 0xB000

# Channels count from 0 in the Tuya configuration, the currents say the driver is a BP5758D (upk2esphome).
TABLE_LAMP = ("{Jsonver:1.1.8,module:T1-2S,iicscl:6,iicsda:26,iicr:2,iicg:1,iicb:0,iicc:4,iicw:3,"
              "drgbcur:12,dccur:14,dwcur:14,crc:1}")
FLOOR_LAMP = "{Jsonver:1.1.8,module:T1-U,r_pin:8,g_pin:24,b_pin:9,w_pin:5,infrr:23,mosi:16,LedNum:96,crc:1}"
BOILERPLATE = ["wifi:", "ota:", "api:", "mdns:", "captive_portal:", "web_server:", "logger:", "text_sensor:"]


@unittest.skipIf(tuya_profile is None, "needs pycryptodome")
class TuyaProfileEsphomeTest(unittest.TestCase):
    def run_tool(self, upk, *extra, piece=True, **image):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "dump.bin"
            data = tuya_flash.flash_image(upk, address=STORAGE_ADDRESS if piece else 0x1EE000, **image)
            path.write_bytes(data[STORAGE_ADDRESS:STORAGE_ADDRESS + STORAGE_SIZE] if piece else data)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = tuya_profile.main([str(path), *extra])
        self.assertEqual(code, 0)
        self.assertNotIn(tuya_flash.SECRET_MARKER, out.getvalue())
        return out.getvalue()

    def test_storage_piece_with_base(self):
        out = self.run_tool(TABLE_LAMP, "--base", "0x1F5000")
        self.assertIn("Tuya storage at 0x1F5000", out)

    def test_two_wire_driver_like_upk2esphome(self):
        out = self.run_tool(TABLE_LAMP, "--esphome")
        for line in ["bk72xx:", "  board: generic-bk7238-tuya", "bp5758d:", "  clock_pin: P6", "  data_pin: P26",
                     "    id: output_red", "    channel: 3", "    current: 12", "    id: output_blue", "    channel: 1",
                     "    id: output_cold", "    channel: 5", "    current: 14", "    id: output_warm", "    channel: 4",
                     "  - platform: rgbww", "    cold_white: output_cold"]:
            self.assertIn(line, out)

    def test_the_driver_is_named_by_the_current_keys(self):
        self.assertEqual(tuya_profile.i2c_driver({"dccur": "14"}), "BP5758D")
        self.assertEqual(tuya_profile.i2c_driver({"ehccur": "1"}), "SM2135EH")
        self.assertEqual(tuya_profile.i2c_driver({"2235wcur": "1"}), "SM2235")
        self.assertEqual(tuya_profile.i2c_driver({"cjccur": "1"}), "BP1658CJ")
        self.assertIsNone(tuya_profile.i2c_driver({"iicscl": "6"}))

    def test_no_outputs_for_a_driver_nobody_named(self):
        for upk, text in [("{module:T1-2S,iicscl:6,iicsda:26,iicr:2,crc:1}", "no current key names the chip"),
                          ("{module:T1-2S,iicscl:6,iicsda:26,iicr:2,ehccur:10,crc:1}", "SM2135EH")]:
            with self.subTest(upk=upk):
                out = self.run_tool(upk, "--esphome")
                self.assertIn(text, out)
                self.assertNotIn("platform: bp5758d", out)

    def test_only_the_technical_details(self):
        out = self.run_tool(FLOOR_LAMP, "--esphome")
        esphome = out[out.index("--- ESPHome"):]
        for section in BOILERPLATE:
            self.assertNotIn("\n" + section, esphome)

    def test_pwm_colours_next_to_an_addressable_strip(self):
        out = self.run_tool(FLOOR_LAMP, "--esphome")
        for line in ["    pin: P8", "    pin: P24", "    pin: P9", "    pin: P5", "  - platform: rgbw",
                     "    white: output_warm", "  - platform: beken_spi_led_strip", "    pin: P16", "    num_leds: 96",
                     "    number: P23"]:
            self.assertIn(line, out)

    def test_tuya_mcu_datapoints(self):
        out = self.run_tool("{Jsonver:1.1.8,module:T1-2S,baud:9600,crc:1}", "--esphome", schema=True)
        for line in ["    tx_pin: P11", "    rx_pin: P10", "    baud_rate: 9600", "tuya:", "  uart_id: mcu_uart",
                     "    switch_datapoint: 20", "    enum_datapoint: 21", "      2: \"scene\"", "    number_datapoint: 22",
                     "# DP 51: raw (rw) is not mapped."]:
            self.assertIn(line, out)

    def test_original_configuration_is_saved_without_secrets(self):
        with tempfile.TemporaryDirectory() as folder:
            saved = Path(folder) / "original.json"
            self.run_tool(FLOOR_LAMP, "--save-config", str(saved), "--base", "0x1F5000", schema=True)
            text = saved.read_text(encoding="utf-8")
        self.assertIn('"user_param_key": "' + FLOOR_LAMP + '"', text)
        self.assertIn('"id": 21', text)
        self.assertNotIn(tuya_flash.SECRET_MARKER, text)

    def test_a_protected_storage_before_the_main_one_does_not_hide_it(self):
        # A Tuya T1: factory data at 0x1E4000 (no configuration in it), the storage with everything at 0x1F5000.
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "flash.bin"
            path.write_bytes(tuya_flash.flash_image(TABLE_LAMP, address=0x1F5000, schema=True, baud_cfg=9600,
                                                    protected_address=0x1E4000))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(tuya_profile.main([str(path), "--esphome"]), 0)
        text = out.getvalue()
        self.assertIn("Tuya storage at 0x1F5000", text)
        self.assertIn("user_param_key: " + TABLE_LAMP, text)
        self.assertIn("Product key: keyabcdefgh1234", text)
        self.assertIn("Datapoints (schema sch123)", text)
        self.assertIn("A Tuya MCU does the work, at 9600 baud.", text)
        self.assertNotIn(tuya_flash.SECRET_MARKER, text)

    def test_full_flash_image_still_works(self):
        out = self.run_tool(PLUG, "--esphome", piece=False)
        self.assertIn("Tuya storage at 0x1EE000", out)
        self.assertIn("  board: generic-bk7231n-qfn32-tuya", out)
        self.assertIn("    id: relay_1", out)


# --- the datapoints from the schema service ------------------------------------------------------

# A thing model as the Tuya cloud describes a device: the answer of the service to a pull, with the activation of
# the device (its IDs and keys) next to it, which the tool must never show or save.
PULLED_MODEL = {
    "modelId": "mdl456",
    "services": [{"properties": [
        {"abilityId": 20, "code": "switch_led", "accessMode": "rw", "name": "Switch", "typeSpec": {"type": "bool"}},
        {"abilityId": 21, "code": "work_mode", "accessMode": "rw", "name": "Mode",
         "typeSpec": {"type": "enum", "range": ["white", "colour", "scene", "music"]}},
        {"abilityId": 22, "code": "bright_value", "accessMode": "rw", "name": "Brightness",
         "typeSpec": {"type": "value", "min": 10, "max": 1000, "step": 1, "scale": 0, "unit": ""}},
        {"abilityId": 101, "code": "fan_speed", "accessMode": "ro", "name": "Fan",
         "typeSpec": {"type": "value", "min": 1, "max": 6, "step": 1, "scale": 0, "unit": "level"}},
    ]}],
}


class SchemaService(http.server.BaseHTTPRequestHandler):
    """The schema service of the LibreTiny project, as far as the tool uses it. Remembers every request."""

    requests = []
    pull_status = 200

    def log_message(self, *args):
        pass

    def answer(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.requests.append(("GET", self.path, self.headers.get("Authorization"), None))
        if self.path == "/schemas/sch123":
            self.answer(200, {"modelResponse": {"model": dict(PULLED_MODEL, modelId="sch123")}})
        else:
            self.answer(404, {"message": "Schema not found"})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.requests.append(("POST", self.path, self.headers.get("Authorization"), body))
        if self.pull_status != 200:
            self.answer(self.pull_status, {"message": "Product not found"})
            return
        self.answer(200, {
            "activeResponse": {"devId": tuya_flash.SECRET_MARKER, "localKey": tuya_flash.SECRET_MARKER,
                               "secKey": tuya_flash.SECRET_MARKER, "schemaId": "mdl456"},
            "modelResponse": {"model": PULLED_MODEL},
            "detailsResponse": {"category": "dj", "category_name": "Light", "model": "Ceiling Light"},
        })


@unittest.skipIf(tuya_profile is None, "needs pycryptodome")
class TuyaProfileSchemaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), SchemaService)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.service = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def setUp(self):
        SchemaService.requests = []
        SchemaService.pull_status = 200

    def run_tool(self, *extra, upk="", **image):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "dump.bin"
            path.write_bytes(tuya_flash.flash_image(upk, **image))
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                self.assertEqual(tuya_profile.main([str(path), "--schema-service", self.service, *extra]), 0)
            saved = Path(folder) / "original.json"
            text = out.getvalue() + err.getvalue() + (saved.read_text(encoding="utf-8") if saved.exists() else "")
        self.assertNotIn(tuya_flash.SECRET_MARKER, text)
        return out.getvalue(), err.getvalue()

    def test_never_paired_device_gets_its_datapoints(self):
        out, _ = self.run_tool("--schema", "--esphome", wifi="none", baud_cfg=9600)
        self.assertIn("Datapoints (schema mdl456 from the schema service): 4", out)
        self.assertIn("  Ceiling Light, category Light (dj)", out)
        self.assertIn("  DP  21  enum   rw  work_mode  [white, colour, scene, music]", out)
        self.assertIn("  DP 101  value  ro  fan_speed  1..6 step 1 scale 0 level", out)
        self.assertIn("    switch_datapoint: 20", out)
        self.assertIn("    enum_datapoint: 21", out)

    def test_the_product_is_asked_without_the_license(self):
        self.run_tool("--schema", wifi="none", baud_cfg=9600)
        (method, path, auth, body), = SchemaService.requests
        self.assertEqual((method, path), ("POST", "/pullSchema"))
        self.assertEqual(base64.b64decode(auth.split()[1]).decode(), tuya_profile.SCHEMA_CLIENT)
        self.assertEqual(body["license"], {})

        # The firmware key of the test storage is in pk as well: not a product key (as ltchiptool sees it).
        self.assertEqual(body["device"], {"firmwareKey": "keyabcdefgh1234", "productKey": None, "factoryPin": None,
                                          "softwareVer": "1.1.8"})
        self.assertEqual(body["software"]["bv"], "40.00")

    def test_the_license_only_when_asked_for(self):
        with tempfile.TemporaryDirectory() as folder:
            saved = Path(folder) / "original.json"
            self.run_tool("--schema", "--with-license", "--save-config", str(saved), wifi="none")
            self.assertNotIn(tuya_flash.SECRET_MARKER, saved.read_text(encoding="utf-8"))
        body = SchemaService.requests[-1][3]
        self.assertEqual(body["license"], {"uuid": tuya_flash.SECRET_MARKER, "authKey": tuya_flash.SECRET_MARKER})

    def test_known_schema_id_is_fetched_without_device_data(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "dump.bin"
            path.write_bytes(tuya_flash.flash_image("", wifi="none"))
            storage = tuya_profile.Storage(path.read_bytes())
        datapoints, details, error = tuya_profile.fetch_schema(storage, "sch123", service=self.service)
        self.assertEqual((error, details["schema_id"], len(datapoints)), ("", "sch123", 4))
        self.assertEqual([request[:2] for request in SchemaService.requests], [("GET", "/schemas/sch123")])

    def test_unknown_schema_id_falls_back_to_the_product(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "dump.bin"
            path.write_bytes(tuya_flash.flash_image("", wifi="none"))
            storage = tuya_profile.Storage(path.read_bytes())
        datapoints, details, _ = tuya_profile.fetch_schema(storage, "gone", service=self.service)
        self.assertEqual(details["schema_id"], "mdl456")
        self.assertEqual([request[:2] for request in SchemaService.requests],
                         [("GET", "/schemas/gone"), ("POST", "/pullSchema")])

    def test_a_stored_schema_needs_no_service(self):
        out, err = self.run_tool("--schema", upk=PLUG, schema=True)
        self.assertEqual(SchemaService.requests, [])
        self.assertIn("Datapoints (schema sch123): ", out)
        self.assertIn("not asked, the dump has the schema", err)

    def test_an_unknown_product_says_why(self):
        SchemaService.pull_status = 400
        out, err = self.run_tool("--schema", wifi="none")
        self.assertIn("Schema service: no schema (Product not found); --with-license may help", err)
        self.assertIn("No datapoint schema: the device was never paired with the Tuya cloud.", out)


@unittest.skipIf(tuya_profile is None, "needs pycryptodome")
class SchemaCacheTest(unittest.TestCase):
    """The schemas the service answered are kept in files, the next device with the same schema needs no service."""

    def test_a_saved_schema_is_found_again(self):
        datapoints = [{"id": 20, "mode": "rw", "type": "bool", "property": {}, "code": "switch_led", "name": "Switch"}]
        details = {"schema_id": "cache123", "category": "dd", "category_name": "Strip Light", "name": "Lamp"}
        with tempfile.TemporaryDirectory() as folder:
            old = os.environ["TUYA_SCHEMA_CACHE"]
            os.environ["TUYA_SCHEMA_CACHE"] = folder
            try:
                self.assertIsNone(tuya_profile.cached_schema("cache123"))
                tuya_profile.save_schema(datapoints, details)
                found, found_details = tuya_profile.cached_schema("cache123")
            finally:
                os.environ["TUYA_SCHEMA_CACHE"] = old
        self.assertEqual(found, datapoints)
        self.assertEqual(found_details["category_name"], "Strip Light")

    def test_a_schema_id_is_no_path(self):
        self.assertIsNone(tuya_profile.cached_schema("../../etc/passwd"))
        self.assertIsNone(tuya_profile.cached_schema(""))


if __name__ == "__main__":
    unittest.main()
