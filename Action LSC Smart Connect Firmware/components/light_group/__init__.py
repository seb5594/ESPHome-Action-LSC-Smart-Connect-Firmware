"""Lights of several devices as one group, named on the device or by the device name. See light_group.md."""

import esphome.codegen as cg
from esphome.components import light, text, text_sensor, udp
import esphome.config_validation as cv
from esphome.const import CONF_ID, CONF_LIGHT_ID

CODEOWNERS = ["@seb5594"]
DEPENDENCIES = ["udp", "light", "localization"]

CONF_UDP_ID = "udp_id"
CONF_GROUP_TEXT = "group_text"
CONF_MEMBERS_SENSOR = "members_sensor"

light_group_ns = cg.esphome_ns.namespace("light_group")
LightGroup = light_group_ns.class_("LightGroup", cg.Component)

CONFIG_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(LightGroup),
        # The light of this device, the one the group switches.
        cv.Required(CONF_LIGHT_ID): cv.use_id(light.LightState),
        cv.Required(CONF_UDP_ID): cv.use_id(udp.UDPComponent),
        # Group typed in on the device ("Living Room 1"); empty = by the device name.
        cv.Optional(CONF_GROUP_TEXT): cv.use_id(text.Text),
        # The members heard, shown by member 1.
        cv.Optional(CONF_MEMBERS_SENSOR): cv.use_id(text_sensor.TextSensor),
    }
).extend(cv.COMPONENT_SCHEMA)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    cg.add(var.set_light(await cg.get_variable(config[CONF_LIGHT_ID])))
    cg.add(var.set_udp(await cg.get_variable(config[CONF_UDP_ID])))
    if CONF_GROUP_TEXT in config:
        cg.add(var.set_group_text(await cg.get_variable(config[CONF_GROUP_TEXT])))
    if CONF_MEMBERS_SENSOR in config:
        cg.add(var.set_members_sensor(await cg.get_variable(config[CONF_MEMBERS_SENSOR])))
