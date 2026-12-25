#pragma once

#include <string>

#include "tuya_config.h"

namespace esphome::tuya_profile {

// What tools/tuya_profile.py writes out of a Tuya configuration, as C++ so the device does it itself (no computer,
// no server). Same output as the tool, the tests compare them (tests/test_tuya_export.py).

// A device file for this project to start from, from the pins. Empty when the pins hold no device type this
// project has (a Tuya MCU, built-in pins).
std::string device_file(const TuyaConfig &config);

// A first ESPHome configuration: pins as outputs, lights, buttons, the datapoints of a Tuya MCU. Rudimentary on
// purpose: names, calibration and anything the Tuya configuration doesn't say are left for you.
std::string esphome_config(const TuyaConfig &config);

// The original configuration (product, pins, datapoints) as JSON, no secrets: the --save-config file of the tool.
std::string config_json(const TuyaConfig &config);

// The chip of the module (bk7231n, bk7231t, bk7238, rtl8710bn) by the start of its name in user_param_key.
std::string chip_of(const TuyaConfig &config);

}  // namespace esphome::tuya_profile
