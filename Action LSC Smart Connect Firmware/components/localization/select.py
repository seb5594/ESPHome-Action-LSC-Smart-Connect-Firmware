"""The select that switches the language of the firmware."""

import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.components import select
from esphome.const import ENTITY_CATEGORY_CONFIG
from esphome.core import CORE

from . import CONF_LOCALIZATION_ID, CONF_TRANSLATIONS_DIR, Localization, localization_ns
from .translations import language_names

DEPENDENCIES = ["localization"]

LanguageSelect = localization_ns.class_("LanguageSelect", select.Select, cg.Component)

CONFIG_SCHEMA = (
    select.select_schema(LanguageSelect, entity_category=ENTITY_CATEGORY_CONFIG, icon="mdi:translate")
    .extend({cv.GenerateID(CONF_LOCALIZATION_ID): cv.use_id(Localization)})
    .extend(cv.COMPONENT_SCHEMA)
)


async def to_code(config):
    parent = await cg.get_variable(config[CONF_LOCALIZATION_ID])
    var = await select.new_select(config, options=language_names((CORE.config.get("localization") or {}).get(CONF_TRANSLATIONS_DIR), CORE.config_dir))
    await cg.register_component(var, config)
    await cg.register_parented(var, parent)
