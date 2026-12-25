"""Names of all entities in the language chosen on the device, from one firmware.

See localization.md in this folder.
"""

import esphome.codegen as cg
import esphome.config_validation as cv
from esphome.const import CONF_ID
from esphome.core import CORE

from .translations import c_string, config_texts, load_languages, translations_dir, used_entries

CODEOWNERS = ["@seb5594"]

localization_ns = cg.esphome_ns.namespace("localization")
Localization = localization_ns.class_("Localization", cg.Component)

CONF_DEFAULT_LANGUAGE = "default_language"
CONF_TRANSLATIONS_DIR = "translations_dir"
CONF_LOCALIZATION_ID = "localization_id"

CONFIG_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(Localization),
        # The language until one is chosen: its code (en, de, ...).
        cv.Optional(CONF_DEFAULT_LANGUAGE, default="en"): cv.string_strict,
        # Where the translation files are; by default lib/translations of this project.
        cv.Optional(CONF_TRANSLATIONS_DIR): cv.string_strict,
    }
).extend(cv.COMPONENT_SCHEMA)


def validate_final(config):
    directory = translations_dir(config.get(CONF_TRANSLATIONS_DIR), CORE.config_dir)
    if not (directory / "en.yaml").is_file():
        raise cv.Invalid(f"no en.yaml in {directory}, set {CONF_TRANSLATIONS_DIR}")
    codes = [code for code, _, _ in load_languages(directory)]
    if config[CONF_DEFAULT_LANGUAGE] not in codes:
        raise cv.Invalid(f"{CONF_DEFAULT_LANGUAGE}: {config[CONF_DEFAULT_LANGUAGE]} is not one of {', '.join(codes)}")


FINAL_VALIDATE_SCHEMA = validate_final


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)

    languages = load_languages(translations_dir(config.get(CONF_TRANSLATIONS_DIR), CORE.config_dir))

    # Each language costs only the texts this firmware has: a plug carries no effect names in thirteen languages.
    texts = config_texts(CORE.config)
    for index, (code, name, table) in enumerate(languages):
        if index == 0:
            continue
        table = used_entries(table, texts)
        symbol = f"LOCALIZATION_TABLE_{index}"
        rows = ", ".join(f"{{{c_string(en)}, {c_string(text)}}}" for en, text in table)
        cg.add_global(
            cg.RawStatement(f"static const esphome::localization::Entry {symbol}[] = {{{rows}}};")
        )
        cg.add(
            var.add_language(
                cg.RawExpression(c_string(code)), cg.RawExpression(c_string(name)),
                cg.RawExpression(symbol), len(table),
            )
        )
        if code == config[CONF_DEFAULT_LANGUAGE]:
            cg.add(var.set_default_language(index))
