"""WS2811 / WS2812 LED strip on the TX pin of a BK72xx hardware UART.

For boards that wired the data line of the strip to a UART instead of the SPI
MOSI pin (P16) that `beken_spi_led_strip` needs, and that put an inverter or a
NOR gate between the two. The Eurodomest HDMI Sync Box is built that way.

The UART runs at 6.5 Mbaud with 6 data bits. One UART frame (start bit, six
data bits, stop bit) is exactly one LED bit, see uart_led_strip.cpp.
"""

from esphome import pins
import esphome.codegen as cg
from esphome.components import light, uart
from esphome.components.const import CONF_CHANNEL_COLORS
import esphome.config_validation as cv
from esphome.const import CONF_NUM_LEDS, CONF_OUTPUT_ID, PLATFORM_BK72XX

DEPENDENCIES = ["uart"]

CONF_INHIBIT_PIN = "inhibit_pin"

# The BK72xx UARTs run from the 26 MHz crystal: 26 MHz / 4 = 6.5 Mbaud, an
# exact divider. The original firmware of the HDMI Sync Box uses the same.
BAUD_RATE = 6_500_000
DATA_BITS = 6

uart_led_strip_ns = cg.esphome_ns.namespace("uart_led_strip")
UARTLEDStripLightOutput = uart_led_strip_ns.class_(
    "UARTLEDStripLightOutput", light.AddressableLight, uart.UARTDevice
)

CONFIG_SCHEMA = cv.All(
    light.ADDRESSABLE_LIGHT_SCHEMA.extend(
        {
            cv.GenerateID(CONF_OUTPUT_ID): cv.declare_id(UARTLEDStripLightOutput),
            cv.Required(CONF_NUM_LEDS): cv.positive_not_null_int,
            cv.Required(CONF_CHANNEL_COLORS): light.validate_channel_colors,

            # High holds the data line low (the second input of the NOR gate),
            # so nothing reaches the strip, not even serial output of the SDK.
            cv.Optional(CONF_INHIBIT_PIN): pins.gpio_output_pin_schema,
        }
    ).extend(uart.UART_DEVICE_SCHEMA),
    cv.only_on(PLATFORM_BK72XX),
)

FINAL_VALIDATE_SCHEMA = uart.final_validate_device_schema(
    "uart_led_strip",
    baud_rate=BAUD_RATE,
    data_bits=DATA_BITS,
    parity="NONE",
    stop_bits=1,
    require_tx=True,
)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_OUTPUT_ID])
    await light.register_light(var, config)
    await cg.register_component(var, config)
    await uart.register_uart_device(var, config)

    cg.add(var.set_num_leds(config[CONF_NUM_LEDS]))
    cg.add(
        var.set_channel_colors(light.channel_colors_struct(config[CONF_CHANNEL_COLORS]))
    )
    if CONF_INHIBIT_PIN in config:
        inhibit_pin = await cg.gpio_pin_expression(config[CONF_INHIBIT_PIN])
        cg.add(var.set_inhibit_pin(inhibit_pin))
