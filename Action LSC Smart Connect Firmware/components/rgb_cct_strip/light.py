"""One light for an addressable RGB strip with cold and warm white LEDs.

Two kinds of strip:

  white ICs   "RGBIC + CCTIC" strips (e.g. the LSC Smart Connect XXL LED
              Strip, Action 3202086.3) chain two kinds of IC on one data
              line: every second IC drives RGB LEDs, the others a cold and a
              warm white LED on two of their three outputs. Driven as plain
              pixels, every second LED shows white.
  white PWM   the white LEDs hang on two PWM pins of their own, next to the
              data line of the RGB ICs (e.g. the first XXL LED Strips 3202086).

This platform sits on top of the addressable light of the chain (`strip`,
usually internal) and offers one light with a colour and a white mode. Its
pixels are the RGB ICs, so addressable effects, music and sync work as on any
strip; the white LEDs show the white tone.
"""

import esphome.codegen as cg
from esphome.components import light, output
import esphome.config_validation as cv
from esphome.const import (
    CONF_COLD_WHITE,
    CONF_COLD_WHITE_COLOR_TEMPERATURE,
    CONF_CONSTANT_BRIGHTNESS,
    CONF_OUTPUT_ID,
    CONF_WARM_WHITE,
    CONF_WARM_WHITE_COLOR_TEMPERATURE,
)

# The white LEDs may hang on two outputs (white PWM), its header is needed either way.
AUTO_LOAD = ["output"]

CONF_STRIP = "strip"
CONF_WHITE_ICS = "white_ics"
CONF_COLD_WHITE_CHANNEL = "cold_white_channel"
CONF_WARM_WHITE_CHANNEL = "warm_white_channel"

rgb_cct_strip_ns = cg.esphome_ns.namespace("rgb_cct_strip")
RgbCctStripLightOutput = rgb_cct_strip_ns.class_("RgbCctStripLightOutput", light.AddressableLight)

# The output of a white IC that a white LED hangs on, named after the colour
# ESPHome sends through it.
Channel = rgb_cct_strip_ns.enum("Channel", is_class=True)
CHANNELS = {"red": Channel.RED, "green": Channel.GREEN, "blue": Channel.BLUE}


def validate_whites(config):
    outputs = CONF_COLD_WHITE in config or CONF_WARM_WHITE in config
    if outputs and not (CONF_COLD_WHITE in config and CONF_WARM_WHITE in config):
        raise cv.Invalid("white on outputs needs both cold_white and warm_white")
    if outputs and CONF_WHITE_ICS in config:
        raise cv.Invalid("the white LEDs are either on white_ics or on outputs, not both")
    if not outputs and CONF_WHITE_ICS not in config:
        raise cv.Invalid("say where the white LEDs are: white_ics, or cold_white + warm_white outputs")
    if config[CONF_COLD_WHITE_CHANNEL] == config[CONF_WARM_WHITE_CHANNEL]:
        raise cv.Invalid("cold and warm white need channels of their own")
    return config


CONFIG_SCHEMA = cv.All(
    light.ADDRESSABLE_LIGHT_SCHEMA.extend(
        {
            cv.GenerateID(CONF_OUTPUT_ID): cv.declare_id(RgbCctStripLightOutput),
            cv.Required(CONF_STRIP): cv.use_id(light.AddressableLightState),

            # White ICs: which ones ("odd" = 1, 3, 5, ..., the RGB ICs come
            # first, "even" = 0, 2, 4, ...) and their channels.
            cv.Optional(CONF_WHITE_ICS): cv.one_of("odd", "even", lower=True),
            cv.Optional(CONF_COLD_WHITE_CHANNEL, default="red"): cv.enum(CHANNELS, lower=True),
            cv.Optional(CONF_WARM_WHITE_CHANNEL, default="green"): cv.enum(CHANNELS, lower=True),

            # Or white LEDs on outputs of their own.
            cv.Optional(CONF_COLD_WHITE): cv.use_id(output.FloatOutput),
            cv.Optional(CONF_WARM_WHITE): cv.use_id(output.FloatOutput),
            cv.Required(CONF_COLD_WHITE_COLOR_TEMPERATURE): cv.color_temperature,
            cv.Required(CONF_WARM_WHITE_COLOR_TEMPERATURE): cv.color_temperature,
            cv.Optional(CONF_CONSTANT_BRIGHTNESS, default=False): cv.boolean,
        }
    ),
    validate_whites,
)


async def to_code(config):
    # The strip first: its light is set up before this one and blanks the
    # whole chain once, this light paints it afterwards.
    strip = await cg.get_variable(config[CONF_STRIP])

    var = cg.new_Pvariable(config[CONF_OUTPUT_ID])
    await light.register_light(var, config)
    await cg.register_component(var, config)

    cg.add(var.set_strip(strip))
    if CONF_WHITE_ICS in config:
        cg.add(var.set_white_ics(config[CONF_WHITE_ICS] == "even"))
        cg.add(var.set_cold_white_channel(config[CONF_COLD_WHITE_CHANNEL]))
        cg.add(var.set_warm_white_channel(config[CONF_WARM_WHITE_CHANNEL]))
    else:
        cg.add(var.set_white_outputs(
            await cg.get_variable(config[CONF_COLD_WHITE]), await cg.get_variable(config[CONF_WARM_WHITE])
        ))
    cg.add(var.set_cold_white_temperature(config[CONF_COLD_WHITE_COLOR_TEMPERATURE]))
    cg.add(var.set_warm_white_temperature(config[CONF_WARM_WHITE_COLOR_TEMPERATURE]))
    cg.add(var.set_constant_brightness(config[CONF_CONSTANT_BRIGHTNESS]))
