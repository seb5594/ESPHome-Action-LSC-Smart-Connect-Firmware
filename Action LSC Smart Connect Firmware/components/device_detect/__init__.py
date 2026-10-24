"""Device detection of the starter firmware: which device is this, which firmware does it need.

See device_detect.md in this folder.
"""

import re

import esphome.codegen as cg
from esphome.components import button, select, switch, text_sensor
import esphome.config_validation as cv
from esphome.const import CONF_ID

CODEOWNERS = ["@seb5594"]
DEPENDENCIES = ["update", "tuya_profile"]
AUTO_LOAD = ["button", "select", "switch", "text_sensor"]

device_detect_ns = cg.esphome_ns.namespace("device_detect")
DeviceDetect = device_detect_ns.class_("DeviceDetect", cg.Component)
DetectSelect = device_detect_ns.class_("DetectSelect", select.Select)
DetectButton = device_detect_ns.class_("DetectButton", button.Button)
AutoInstallSwitch = device_detect_ns.class_("AutoInstallSwitch", switch.Switch)
SELECT_PURPOSE = "esphome::device_detect::DetectSelect::Purpose"
BUTTON_PURPOSE = "esphome::device_detect::DetectButton::Purpose"
tuya_profile_ns = cg.esphome_ns.namespace("tuya_profile")
TuyaProfile = tuya_profile_ns.class_("TuyaProfile", cg.Component)
release_update_ns = cg.esphome_ns.namespace("release_update")
ReleaseUpdate = release_update_ns.class_("ReleaseUpdate")

CONF_CHIP = "chip"
CONF_CANDIDATES = "candidates"
CONF_BUILD = "build"
CONF_PINS = "pins"
CONF_TUYA_MCU = "tuya_mcu"
CONF_LEDS = "leds"
CONF_UPDATE_ID = "update_id"
CONF_TUYA_PROFILE_ID = "tuya_profile_id"
CONF_MANIFEST = "manifest"
CONF_LANGUAGE = "language"
CONF_MESSAGES = "messages"
CONF_MCU_TX_PIN = "mcu_tx_pin"
CONF_MCU_RX_PIN = "mcu_rx_pin"
CONF_AUTO_INSTALL_DELAY = "auto_install_delay"
CONF_STATUS = "status"
CONF_DEVICE = "device"
CONF_KIND = "kind"
CONF_KINDS = "kinds"
CONF_ANSWER = "answer"
CONF_ANSWERS = "answers"
CONF_NO_DEVICE = "no_device"
CONF_INSTALL = "install"
CONF_SKIP = "skip"
CONF_RESTART = "restart"
CONF_AUTO_INSTALL = "auto_install"

# The roles of lib/starter/candidates.yaml, in the order of `enum class Role`.
ROLES = [
    "relay", "led", "status_led", "button", "red", "green", "blue", "cold", "warm", "white",
    "sel", "cf", "cf1", "ir", "mic", "power", "clock", "buzzer", "light", "data",
]

# The texts of `enum class Message`, in its order.
MESSAGES = [
    "reading", "asking_mcu", "listening", "which_kind", "press_button", "press_remote", "which_colour", "certain",
    "likely", "several", "none", "selected", "installing", "install_failed", "universal", "universal_match",
]

# The kinds of devices, in the order of `enum class Kind`.
KINDS = ["light", "socket", "siren", "other"]

# The answers of the colour question, in the order of `enum class Colour`.
COLOURS = ["red", "green", "blue", "cold_white", "warm_white", "white", "nothing"]


def pin_number(value):
    """P8, P08, PA05, GPIO4 or 8 -> 8, 5, 4."""
    match = re.fullmatch(r"(?:P|PA|GPIO)?0*(\d+)", str(value).strip())
    if not match:
        raise cv.Invalid(f"not a pin: {value}")
    return int(match.group(1))


def manifest_template(value):
    value = cv.string_strict(value)
    for key in ("{build}", "{language}"):
        if key not in value:
            raise cv.Invalid(f"the manifest URL needs {key}")
    return value


CANDIDATE_SCHEMA = cv.Schema(
    {
        cv.Required(CONF_BUILD): cv.string_strict,
        cv.Required(CONF_CHIP): cv.string_strict,
        cv.Required(CONF_KIND): cv.one_of(*KINDS),
        cv.Required("name"): cv.string_strict,
        cv.Optional(CONF_PINS, default={}): cv.Schema({cv.one_of(*ROLES): cv.ensure_list(pin_number)}),
        cv.Optional(CONF_TUYA_MCU, default=[]): cv.ensure_list(cv.int_range(0, 255)),
        cv.Optional(CONF_LEDS, default=0): cv.int_range(0, 65535),
    }
)

CONFIG_SCHEMA = cv.Schema(
    {
        cv.GenerateID(): cv.declare_id(DeviceDetect),

        # Only the candidates of this chip are compiled in.
        cv.Required(CONF_CHIP): cv.string_strict,
        cv.Required(CONF_CANDIDATES): cv.ensure_list(CANDIDATE_SCHEMA),
        cv.Required(CONF_UPDATE_ID): cv.use_id(ReleaseUpdate),

        # Reads the Tuya configuration and runs the universal firmware.
        cv.Required(CONF_TUYA_PROFILE_ID): cv.use_id(TuyaProfile),

        # URL of a release manifest, {build} and {language} are filled in.
        cv.Required(CONF_MANIFEST): manifest_template,

        # Language of the firmware to install.
        cv.Required(CONF_LANGUAGE): cv.string_strict,
        cv.Required(CONF_MESSAGES): cv.Schema({cv.Required(key): cv.string for key in MESSAGES}),

        # The UART of a Tuya MCU: asked only when nothing else is on these pins.
        cv.Optional(CONF_MCU_TX_PIN): pin_number,
        cv.Optional(CONF_MCU_RX_PIN): pin_number,
        cv.Optional(CONF_AUTO_INSTALL_DELAY, default="30s"): cv.positive_time_period_milliseconds,

        cv.Required(CONF_STATUS): text_sensor.text_sensor_schema(icon="mdi:magnify-scan"),
        cv.Required(CONF_DEVICE): select.select_schema(DetectSelect, icon="mdi:devices").extend(
            {cv.Required(CONF_NO_DEVICE): cv.string_strict}
        ),
        cv.Required(CONF_KIND): select.select_schema(DetectSelect, icon="mdi:shape").extend(
            {cv.Required(CONF_KINDS): cv.Schema({cv.Required(key): cv.string_strict for key in ["none", *KINDS]})}
        ),
        cv.Required(CONF_ANSWER): select.select_schema(DetectSelect, icon="mdi:palette").extend(
            {cv.Required(CONF_ANSWERS): cv.Schema({cv.Required(key): cv.string_strict for key in ["none", *COLOURS]})}
        ),
        cv.Required(CONF_INSTALL): button.button_schema(DetectButton, icon="mdi:download"),
        cv.Required(CONF_SKIP): button.button_schema(DetectButton, icon="mdi:skip-next"),
        cv.Required(CONF_RESTART): button.button_schema(DetectButton, icon="mdi:restart"),
        cv.Required(CONF_AUTO_INSTALL): switch.switch_schema(
            AutoInstallSwitch, icon="mdi:auto-mode", default_restore_mode="RESTORE_DEFAULT_ON"
        ),
    }
).extend(cv.COMPONENT_SCHEMA)


def pins_expression(pins):
    """{relay: [8, 6]} -> std::vector<Pin>{{8, Role::RELAY, 1}, {6, Role::RELAY, 2}}"""
    entries = []
    for role, numbers in pins.items():
        for order, number in enumerate(numbers, start=1):
            entries.append(f"{{{number}, esphome::device_detect::Role::{role.upper()}, {order}}}")
    return cg.RawExpression("std::vector<esphome::device_detect::Pin>{" + ", ".join(entries) + "}")


async def new_detect_entity(config, factory, purpose, parent, **kwargs):
    entity = await factory(config, cg.RawExpression(purpose), **kwargs)
    await cg.register_parented(entity, parent)
    return entity


async def to_code(config):
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)

    candidates = [c for c in config[CONF_CANDIDATES] if c[CONF_CHIP] == config[CONF_CHIP]]
    for candidate in candidates:
        datapoints = cg.RawExpression("std::vector<uint8_t>{" + ", ".join(map(str, candidate[CONF_TUYA_MCU])) + "}")
        kind = cg.RawExpression(f"esphome::device_detect::Kind::{candidate[CONF_KIND].upper()}")
        pins = pins_expression(candidate[CONF_PINS])
        cg.add(
            var.add_candidate(candidate[CONF_BUILD], candidate["name"], kind, pins, datapoints, candidate[CONF_LEDS])
        )
    if any(candidate[CONF_TUYA_MCU] for candidate in candidates):
        cg.add_define("USE_DEVICE_DETECT_TUYA_MCU")

    cg.add(var.set_update(await cg.get_variable(config[CONF_UPDATE_ID])))
    cg.add(var.set_profile(await cg.get_variable(config[CONF_TUYA_PROFILE_ID])))
    cg.add(var.set_manifest(config[CONF_MANIFEST]))
    cg.add(var.set_language(config[CONF_LANGUAGE]))
    for index, key in enumerate(MESSAGES):
        message = cg.RawExpression(f"static_cast<esphome::device_detect::Message>({index})")
        cg.add(var.set_message(message, config[CONF_MESSAGES][key]))
    cg.add(var.set_mcu_pins(config.get(CONF_MCU_TX_PIN, -1), config.get(CONF_MCU_RX_PIN, -1)))
    cg.add(var.set_auto_install_delay(config[CONF_AUTO_INSTALL_DELAY]))

    status = await text_sensor.new_text_sensor(config[CONF_STATUS])
    cg.add(var.set_status_sensor(status))

    device_options = [config[CONF_DEVICE][CONF_NO_DEVICE]] + [candidate["name"] for candidate in candidates]
    device = await new_detect_entity(
        config[CONF_DEVICE], select.new_select, f"{SELECT_PURPOSE}::DEVICE", var, options=device_options
    )
    cg.add(var.set_device_select(device))

    kinds = config[CONF_KIND][CONF_KINDS]
    kind_select = await new_detect_entity(
        config[CONF_KIND], select.new_select, f"{SELECT_PURPOSE}::KIND", var,
        options=[kinds[key] for key in ["none", *KINDS]],
    )
    cg.add(var.set_kind_select(kind_select))

    answers = config[CONF_ANSWER][CONF_ANSWERS]
    answer = await new_detect_entity(
        config[CONF_ANSWER], select.new_select, f"{SELECT_PURPOSE}::ANSWER", var,
        options=[answers[key] for key in ["none", *COLOURS]],
    )
    cg.add(var.set_answer_select(answer))

    for key, purpose in [(CONF_INSTALL, "INSTALL"), (CONF_SKIP, "SKIP"), (CONF_RESTART, "RESTART")]:
        await new_detect_entity(config[key], button.new_button, f"{BUTTON_PURPOSE}::{purpose}", var)

    auto_install = await switch.new_switch(config[CONF_AUTO_INSTALL])
    await cg.register_parented(auto_install, var)
    cg.add(var.set_auto_install_switch(auto_install))
