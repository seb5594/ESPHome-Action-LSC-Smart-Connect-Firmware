"""Serves the flash of the chip over the web server of the device, for the analysis of the Tuya storage.

See flash_dump.md in this folder.
"""

import esphome.codegen as cg
from esphome.components import web_server_base
import esphome.config_validation as cv
from esphome.const import CONF_ID, CONF_TIMEOUT

CODEOWNERS = ["@seb5594"]
DEPENDENCIES = ["network", "web_server_base"]
AUTO_LOAD = ["web_server_base"]

flash_dump_ns = cg.esphome_ns.namespace("flash_dump")
FlashDump = flash_dump_ns.class_("FlashDump", cg.Component)

CONFIG_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(FlashDump),
        cv.GenerateID(web_server_base.CONF_WEB_SERVER_BASE_ID): cv.use_id(web_server_base.WebServerBase),
        # How long the download stays open after it was switched on.
        cv.Optional(CONF_TIMEOUT, default="10min"): cv.positive_time_period_milliseconds,
    }
).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    base = await cg.get_variable(config[web_server_base.CONF_WEB_SERVER_BASE_ID])
    cg.add(var.set_web_server_base(base))
    cg.add(var.set_open_time(config[CONF_TIMEOUT]))
