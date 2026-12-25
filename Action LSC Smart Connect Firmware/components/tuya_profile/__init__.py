"""The device as the original Tuya firmware set it up, and the universal firmware built on it.

See tuya_profile.md in this folder.
"""

import json
from pathlib import Path

from esphome import pins
import esphome.codegen as cg
from esphome.components import binary_sensor, light, output, sensor, switch, text_sensor
from esphome.components.const import CONF_CHANNEL_COLORS
import esphome.config_validation as cv
from esphome.const import CONF_ID, CONF_LIGHT, CONF_OUTPUT_ID, CONF_PIN
from esphome.core import CORE
from esphome.helpers import cpp_string_escape

CODEOWNERS = ["@seb5594"]

tuya_profile_ns = cg.esphome_ns.namespace("tuya_profile")
TuyaProfile = tuya_profile_ns.class_("TuyaProfile", cg.Component)
LightType = tuya_profile_ns.enum("LightType", is_class=True)
Role = tuya_profile_ns.enum("Role", is_class=True)
InternalGPIOPin = cg.esphome_ns.class_("InternalGPIOPin")

CONF_UNIVERSAL = "universal"
CONF_RELAYS = "relays"
CONF_LEDS = "leds"
CONF_BUTTONS = "buttons"
CONF_STATUS_LED_PIN = "status_led_pin"
CONF_ENERGY = "energy"
CONF_METER = "meter"
CONF_CF_PIN = "cf_pin"
CONF_CF1_PIN = "cf1_pin"
CONF_SEL_PIN = "sel_pin"
CONF_SENSORS = "sensors"
CONF_LIGHTS = "lights"
CONF_TYPE = "type"
CONF_OUTPUTS = "outputs"
CONF_SUMMARY = "summary"
CONF_ADDRESSABLE = "addressable"
CONF_POWER_SUPPLY_PIN = "power_supply_pin"
CONF_TAKE_OVER_WIFI = "take_over_wifi"

# The light types of `enum class LightType` and the channels each one has.
LIGHT_TYPES = {
    "rgbcw": ["red", "green", "blue", "cold", "warm"],
    "rgbw": ["red", "green", "blue", "white"],
    "rgb": ["red", "green", "blue"],
    "cw": ["cold", "warm"],
    "white": ["white"],
}

pin_id = cv.use_id(InternalGPIOPin)


def led_count_setter(strip, output_id):
    """A lambda that gives a beken_spi_led_strip its number of LEDs on the device, see strip_length.h."""
    # Until 2026.11 the strip makes its buffers itself, when it starts.
    if not hasattr(light, "static_led_buffer"):
        return cg.RawExpression(f"[](uint16_t count) {{ {strip}->set_num_leds(count); return true; }}")

    config = next(entry for entry in CORE.config[CONF_LIGHT] if entry.get(CONF_OUTPUT_ID) == output_id)
    bytes_per_led = len(config[CONF_CHANNEL_COLORS])
    return cg.RawExpression(
        f"[](uint16_t count) {{ return tuya_profile::set_strip_length({strip}, count, "
        f"light::BufferColorAccessor::buffer_bytes(count, {bytes_per_led}), "
        f"beken_spi_led_strip::dma_buffer_bytes(count * {bytes_per_led})); }}"
    )


def slot(key, entity_class):
    return cv.Schema({cv.Required(key): cv.use_id(entity_class), cv.Required(CONF_PIN): pin_id})


def light_slot(config):
    channels = LIGHT_TYPES[config[CONF_TYPE]]
    if sorted(config[CONF_OUTPUTS]) != sorted(channels):
        raise cv.Invalid(f"a {config[CONF_TYPE]} light needs the outputs {', '.join(channels)}")
    return config


CONFIG_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(TuyaProfile),

        # false: only read and log the Tuya configuration, bind nothing.
        cv.Optional(CONF_UNIVERSAL, default=True): cv.boolean,

        # The universal firmware takes over the WiFi network of the original
        # firmware while ESPHome has none (captive portal, firmware without
        # networks of its own).
        cv.Optional(CONF_TAKE_OVER_WIFI, default=True): cv.boolean,

        # Slots of the universal firmware, each with its placeholder pin. In
        # the order of the Tuya configuration: relay 1, relay 2, ...
        cv.Optional(CONF_RELAYS, default=[]): cv.ensure_list(slot("switch", switch.Switch)),
        cv.Optional(CONF_LEDS, default=[]): cv.ensure_list(slot("output", output.BinaryOutput)),
        cv.Optional(CONF_BUTTONS, default=[]): cv.ensure_list(slot("binary_sensor", binary_sensor.BinarySensor)),
        cv.Optional(CONF_STATUS_LED_PIN): pins.internal_gpio_output_pin_schema,
        cv.Optional(CONF_ENERGY): cv.Schema(
            {
                cv.Required(CONF_METER): cv.use_id(cg.Component),
                cv.Required(CONF_CF_PIN): pin_id,
                cv.Required(CONF_CF1_PIN): pin_id,
                cv.Required(CONF_SEL_PIN): pin_id,
                cv.Optional(CONF_SENSORS, default=[]): cv.ensure_list(cv.use_id(sensor.Sensor)),
            }
        ),
        cv.Optional(CONF_LIGHTS, default=[]): cv.ensure_list(
            cv.All(
                cv.Schema(
                    {
                        cv.Required(CONF_TYPE): cv.one_of(*LIGHT_TYPES),
                        cv.Required("light"): cv.use_id(light.LightState),
                        cv.Required(CONF_OUTPUTS): cv.Schema(
                            {
                                cv.Optional(channel): cv.Schema(
                                    {cv.Required("output"): cv.use_id(cg.Component), cv.Required(CONF_PIN): pin_id}
                                )
                                for channel in ["red", "green", "blue", "cold", "warm", "white"]
                            }
                        ),
                    }
                ),
                light_slot,
            )
        ),

        # An addressable LED strip: the light and its output (`output_id` of
        # the light), which gets the number of LEDs of the Tuya configuration.
        cv.Optional(CONF_ADDRESSABLE): cv.Schema(
            {cv.Required("light"): cv.use_id(light.LightState), cv.Required("output"): cv.use_id(cg.Component)}
        ),

        # The pin of a power_supply the lights use: the LED supply (ctrl_pin).
        cv.Optional(CONF_POWER_SUPPLY_PIN): pin_id,

        # A short line in Home Assistant: what the universal firmware found.
        cv.Optional(CONF_SUMMARY): text_sensor.text_sensor_schema(
            icon="mdi:chip", entity_category="diagnostic"
        ),
    }
).extend(cv.COMPONENT_SCHEMA)


# The schemas of the products the schema service answered (docs/products/schemas/<schema id>.json, written by
# tools/tuya_profile.py), built into the firmware: a device that was never paired with the Tuya cloud has no schema in
# its flash, the firmware finds it by the schema ID instead of asking a server.
SCHEMAS = Path(__file__).resolve().parents[3] / "docs" / "products" / "schemas"


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    if SCHEMAS.is_dir():
        for path in sorted(SCHEMAS.glob("*.json")):
            entry = json.loads(path.read_text(encoding="utf-8"))
            text = json.dumps(entry, separators=(",", ":"), ensure_ascii=True)
            cg.add(
                cg.RawExpression(
                    f"esphome::tuya_profile::register_schema({cpp_string_escape(path.stem)}, {cpp_string_escape(text)})"
                )
            )
    cg.add(var.set_universal(config[CONF_UNIVERSAL]))
    cg.add(var.set_take_over_wifi(config[CONF_TAKE_OVER_WIFI]))

    for relay in config[CONF_RELAYS]:
        entity = await cg.get_variable(relay["switch"])
        cg.add(var.add_relay(entity, entity, await cg.get_variable(relay[CONF_PIN])))
    for led in config[CONF_LEDS]:
        entity = await cg.get_variable(led["output"])
        cg.add(var.add_led(entity, entity, await cg.get_variable(led[CONF_PIN])))
    for button in config[CONF_BUTTONS]:
        entity = await cg.get_variable(button["binary_sensor"])
        cg.add(var.add_button(entity, entity, await cg.get_variable(button[CONF_PIN])))
    if CONF_STATUS_LED_PIN in config:
        cg.add(var.set_status_led_pin(await cg.gpio_pin_expression(config[CONF_STATUS_LED_PIN])))

    if CONF_ENERGY in config:
        energy = config[CONF_ENERGY]
        cg.add(
            var.set_energy_meter(
                await cg.get_variable(energy[CONF_METER]),
                await cg.get_variable(energy[CONF_CF_PIN]),
                await cg.get_variable(energy[CONF_CF1_PIN]),
                await cg.get_variable(energy[CONF_SEL_PIN]),
            )
        )
        for sensor_id in energy[CONF_SENSORS]:
            cg.add(var.add_energy_sensor(await cg.get_variable(sensor_id)))

    for slot_config in config[CONF_LIGHTS]:
        light_type = getattr(LightType, slot_config[CONF_TYPE].upper())
        cg.add(var.add_light(light_type, await cg.get_variable(slot_config["light"])))
        for channel, output_config in slot_config[CONF_OUTPUTS].items():
            cg.add(
                var.add_light_output(
                    light_type,
                    getattr(Role, channel.upper()),
                    await cg.get_variable(output_config["output"]),
                    await cg.get_variable(output_config[CONF_PIN]),
                )
            )

    if CONF_ADDRESSABLE in config:
        output_id = config[CONF_ADDRESSABLE]["output"]
        strip = await cg.get_variable(output_id)
        set_count = led_count_setter(strip, output_id)
        cg.add(var.set_addressable_light(await cg.get_variable(config[CONF_ADDRESSABLE]["light"]), strip, set_count))
    if CONF_POWER_SUPPLY_PIN in config:
        cg.add(var.set_power_supply_pin(await cg.get_variable(config[CONF_POWER_SUPPLY_PIN])))

    if CONF_SUMMARY in config:
        cg.add(var.set_summary_sensor(await text_sensor.new_text_sensor(config[CONF_SUMMARY])))
