"""Lets one YAML describe sub-devices for every ESPHome this project supports.

ESPHome 2026.11.0 asks for a `relation` in each entry of `esphome: devices:`, every release before refuses the word. The
device files are written the new way; on an older ESPHome this component takes the word out again before the
configuration is checked. Nothing of it ends up in the firmware.

It has nothing to do any more once `min_version` in lib/core/core.yaml reaches 2026.11.0: delete it together with
lib/features/sub_devices.yaml.
"""

import esphome.config_validation as cv
from esphome.const import CONF_DEVICES, CONF_ESPHOME
from esphome.core import CORE, config as core_config

CODEOWNERS = ["@seb5594"]

CONF_RELATION = "relation"

CONFIG_SCHEMA = cv.Schema({})


def esphome_knows_relations():
    return CONF_RELATION in core_config.DEVICE_SCHEMA.schema


def AUTO_LOAD():  # noqa: N802
    """No component to load. ESPHome asks this of every component before it checks the first one, `esphome:` included:
    the last moment the configuration can still be changed."""
    if not esphome_knows_relations():
        devices = CORE.raw_config[CONF_ESPHOME].get(CONF_DEVICES)
        for device in devices if isinstance(devices, list) else [devices]:
            if isinstance(device, dict):
                device.pop(CONF_RELATION, None)
    return []
