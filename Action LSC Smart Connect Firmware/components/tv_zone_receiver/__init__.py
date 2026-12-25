"""Receives the colour zones of an HDMI Sync Box and finds the box by itself.

See ../../lib/light/sync/protocols/hdmi_sync_box.yaml.
"""

import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.const import CONF_ID

CODEOWNERS = ["@seb5594"]

tv_zone_receiver_ns = cg.esphome_ns.namespace("tv_zone_receiver")
TvZoneReceiver = tv_zone_receiver_ns.class_("TvZoneReceiver", cg.Component)

CONFIG_SCHEMA = cv.Schema({cv.GenerateID(): cv.declare_id(TvZoneReceiver)}).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
