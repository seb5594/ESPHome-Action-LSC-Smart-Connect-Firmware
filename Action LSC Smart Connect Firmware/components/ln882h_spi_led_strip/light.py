"""WS2812 / SM16703 LED strip on the SPI0 MOSI pin of an LN882H.

ESPHome has `spi_led_strip`, which needs its `spi` bus, and that bus does not
exist on LibreTiny. `beken_spi_led_strip` drives the SPI of the Beken chips.
This is the same idea for the LN882H, on the SPI0 peripheral of its SDK: one
16 bit SPI word is one LED bit, see ln882h_spi_led_strip.cpp.
"""

from dataclasses import dataclass

from esphome import pins
import esphome.codegen as cg
from esphome.components import libretiny, light
from esphome.components.const import CONF_CHANNEL_COLORS
import esphome.config_validation as cv
from esphome.const import (
    CONF_CHIPSET,
    CONF_MAX_REFRESH_RATE,
    CONF_NUM_LEDS,
    CONF_OUTPUT_ID,
    CONF_PIN,
)
from esphome.types import ConfigType

DEPENDENCIES = ["libretiny"]

ln882h_spi_led_strip_ns = cg.esphome_ns.namespace("ln882h_spi_led_strip")
LN882HSPILEDStripLightOutput = ln882h_spi_led_strip_ns.class_(
    "LN882HSPILEDStripLightOutput", light.AddressableLight
)


@dataclass
class LEDStripTimings:
    # How long the data line stays high for a 0 and for a 1, in nanoseconds
    t0h: int
    t1h: int


CHIPSETS = {
    "WS2812": LEDStripTimings(400, 800),
    "SK6812": LEDStripTimings(300, 600),
    "APA106": LEDStripTimings(350, 1360),
    "SM16703": LEDStripTimings(300, 900),
}

# The pins SPI0 MOSI can be put on: GPIOA0..GPIOA12 are P0..P12, GPIOB3..GPIOB9 are P19..P25
# (hal_gpio.h of the SDK: IS_GPIOA_AFIO, IS_GPIOB_AFIO).
SUPPORTED_PINS = list(range(0, 13)) + list(range(19, 26))

# The LEDs are written with the processor, no DMA: 16 bit words at about 10 MHz, 1.6 us per LED bit. More LEDs than
# this would block the main loop for too long.
MAX_LEDS = 128


def _validate_pin(value: int) -> int:
    family = libretiny.get_libretiny_family()
    if family != libretiny.const.FAMILY_LN882H:
        raise cv.Invalid(f"Chip family {family} is not supported, this is for the LN882H.")
    if value not in SUPPORTED_PINS:
        raise cv.Invalid(
            f"Pin {value} can not be SPI MOSI. Supported pins: P0..P12 and P19..P25"
        )
    return value


def _validate_num_leds(value: ConfigType) -> ConfigType:
    if value[CONF_NUM_LEDS] > MAX_LEDS:
        raise cv.Invalid(
            f"The maximum number of LEDs is {MAX_LEDS}.", path=CONF_NUM_LEDS
        )
    return value


CONFIG_SCHEMA = cv.All(
    light.ADDRESSABLE_LIGHT_SCHEMA.extend(
        {
            cv.GenerateID(CONF_OUTPUT_ID): cv.declare_id(LN882HSPILEDStripLightOutput),
            cv.Required(CONF_PIN): cv.All(
                pins.internal_gpio_output_pin_number, _validate_pin
            ),
            cv.Required(CONF_NUM_LEDS): cv.positive_not_null_int,
            cv.Required(CONF_CHANNEL_COLORS): light.validate_channel_colors,
            cv.Optional(CONF_MAX_REFRESH_RATE): cv.positive_time_period_microseconds,
            cv.Required(CONF_CHIPSET): cv.one_of(*CHIPSETS, upper=True),
        }
    ),
    _validate_num_leds,
)


async def to_code(config: ConfigType) -> None:
    var = cg.new_Pvariable(config[CONF_OUTPUT_ID])
    await light.register_light(var, config)
    await cg.register_component(var, config)

    cg.add(var.set_num_leds(config[CONF_NUM_LEDS]))
    cg.add(var.set_pin(config[CONF_PIN]))

    if CONF_MAX_REFRESH_RATE in config:
        cg.add(var.set_max_refresh_rate(config[CONF_MAX_REFRESH_RATE]))

    chipset = CHIPSETS[config[CONF_CHIPSET]]
    cg.add(var.set_timings(chipset.t0h, chipset.t1h))

    cg.add(
        var.set_channel_colors(light.channel_colors_struct(config[CONF_CHANNEL_COLORS]))
    )
