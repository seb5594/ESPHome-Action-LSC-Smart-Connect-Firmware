"""The light of the group: no output of its own, what it is set to goes to every member."""

import esphome.codegen as cg
from esphome.components import light
import esphome.config_validation as cv
from esphome.const import CONF_ID, CONF_OUTPUT_ID

from . import LightGroup, light_group_ns

CONF_GROUP_ID = "group_id"

GroupLightOutput = light_group_ns.class_("GroupLightOutput", light.LightOutput)

CONFIG_SCHEMA = light.RGB_LIGHT_SCHEMA.extend(
    {
        cv.GenerateID(CONF_OUTPUT_ID): cv.declare_id(GroupLightOutput),
        cv.GenerateID(CONF_GROUP_ID): cv.use_id(LightGroup),
    }
)


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_OUTPUT_ID])
    group = await cg.get_variable(config[CONF_GROUP_ID])
    cg.add(var.set_group(group))
    await light.register_light(var, config)
    cg.add(group.set_group_light(await cg.get_variable(config[CONF_ID])))
