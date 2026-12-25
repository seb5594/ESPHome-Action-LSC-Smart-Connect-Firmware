"""An update entity that installs firmware from a release manifest.

ESPHome's own `update: platform: http_request` does the same on ESP chips, it
needs the `http_request` component, which does not run on the Beken, Realtek
and LN882H chips (LibreTiny). This one brings its own download: a small HTTP
client over WiFiClient / WiFiClientSecure on LibreTiny, over a plain socket on
the host platform for tests.
The image goes through ESPHome's OTA backend, like an upload from the
dashboard: it lands in the second app area, is checked (MD5 from the
manifest, image format) and only then becomes the running firmware.
"""

import esphome.codegen as cg
from esphome.components import update
import esphome.config_validation as cv
from esphome.const import CONF_SOURCE
from esphome.core import CORE

DEPENDENCIES = ["network", "ota"]
AUTO_LOAD = ["json"]

CONF_CHIP = "chip"

release_update_ns = cg.esphome_ns.namespace("release_update")
ReleaseUpdate = release_update_ns.class_("ReleaseUpdate", update.UpdateEntity, cg.PollingComponent)


def only_supported_platforms(config):
    if not (CORE.is_libretiny or CORE.is_host):
        raise cv.Invalid("release_update runs on LibreTiny chips and on the host, ESP chips use http_request")
    return config


CONFIG_SCHEMA = cv.All(
    update.update_schema(ReleaseUpdate)
    .extend(
        {
            # URL of the manifest, the firmware path in it is relative to it. With #<device> at the end:
            # the manifest of all devices, this device in it.
            cv.Required(CONF_SOURCE): cv.url,

            # Only builds for this chip family are taken, e.g. "bk7231n".
            cv.Optional(CONF_CHIP, default=""): cv.string_strict,
        }
    )
    .extend(cv.polling_component_schema("6h")),
    only_supported_platforms,
)


async def to_code(config):
    var = await update.new_update(config)
    await cg.register_component(var, config)
    cg.add(var.set_source(config[CONF_SOURCE]))
    cg.add(var.set_chip(config[CONF_CHIP]))
