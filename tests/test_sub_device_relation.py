"""The word `relation` of sub-devices, with a stand-in for an ESPHome that knows it and one that doesn't."""

import copy
import importlib.util
import sys
import unittest
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
COMPONENT = ROOT / "Action LSC Smart Connect Firmware" / "components" / "sub_device_relation" / "__init__.py"

DEVICES = [{"id": "head", "name": "Head", "relation": "child"}, {"id": "base", "name": "Base"}]


def devices_after_loading(known_words, devices):
    """What ESPHome gets to check, when its sub-devices have the options `known_words`."""
    config = {"esphome": {"name": "lamp", **({} if devices is None else {"devices": copy.deepcopy(devices)})}}
    core = ModuleType("esphome.core")
    core.CORE = SimpleNamespace(raw_config=config)
    core.config = SimpleNamespace(DEVICE_SCHEMA=SimpleNamespace(schema=dict.fromkeys(known_words)))
    const = ModuleType("esphome.const")
    const.CONF_DEVICES, const.CONF_ESPHOME = "devices", "esphome"
    validation = ModuleType("esphome.config_validation")
    validation.Schema = lambda schema: schema
    esphome = ModuleType("esphome")
    esphome.config_validation = validation

    modules = {"esphome": esphome, "esphome.core": core, "esphome.const": const, "esphome.config_validation": validation}
    with mock.patch.dict(sys.modules, modules):
        spec = importlib.util.spec_from_file_location("sub_device_relation", COMPONENT)
        component = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(component)
        assert component.AUTO_LOAD() == []
    return config["esphome"].get("devices")


class SubDeviceRelationTest(unittest.TestCase):
    def test_an_older_esphome_never_sees_the_relation(self):
        self.assertEqual(devices_after_loading(["id", "name"], DEVICES),
                         [{"id": "head", "name": "Head"}, {"id": "base", "name": "Base"}])

    def test_a_single_device_needs_no_list(self):
        self.assertEqual(devices_after_loading(["id", "name"], DEVICES[0]), {"id": "head", "name": "Head"})

    def test_a_newer_esphome_gets_everything(self):
        self.assertEqual(devices_after_loading(["id", "name", "relation"], DEVICES), DEVICES)

    def test_without_sub_devices_there_is_nothing_to_do(self):
        self.assertIsNone(devices_after_loading(["id", "name"], None))


if __name__ == "__main__":
    unittest.main()
