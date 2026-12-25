"""The picture of an Eurodomest HDMI Sync Box, from its ESP32 over SPI.

See hdmi_screen_receiver.md in this folder and
../../lib/light/tv_backlight/screen_sync.yaml.
"""

import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.const import CONF_ID

CODEOWNERS = ["@seb5594"]

CONF_SPI_MODE = "spi_mode"

hdmi_screen_receiver_ns = cg.esphome_ns.namespace("hdmi_screen_receiver")
HdmiScreenReceiver = hdmi_screen_receiver_ns.class_("HdmiScreenReceiver", cg.Component)

CONFIG_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(HdmiScreenReceiver),

        # Clock polarity * 2 + phase. The original firmware of the box uses 2.
        cv.Optional(CONF_SPI_MODE, default=2): cv.int_range(0, 3),
    }
).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    cg.add(var.set_spi_mode(config[CONF_SPI_MODE]))
