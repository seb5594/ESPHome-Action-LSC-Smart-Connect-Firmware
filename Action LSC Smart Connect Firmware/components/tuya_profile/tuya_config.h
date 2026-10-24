#pragma once

#include <cstdint>
#include <functional>
#include <map>
#include <string>
#include <vector>

namespace esphome::tuya_profile {

// What a pin does. Names as in lib/starter/candidates.yaml.
enum class Role : uint8_t {
  RELAY,
  LED,
  STATUS_LED,
  BUTTON,
  RED,
  GREEN,
  BLUE,
  COLD,
  WARM,
  WHITE,
  SEL,
  CF,
  CF1,
  IR,
  MIC,
  POWER,
  CLOCK,
  BUZZER,
  LIGHT,
  DATA,
};

const char *role_name(Role role);

// A pin of the Tuya configuration: "rl2_pin":8 with "rl2_lv":1 is relay 2 on
// P8, high when on.
struct TuyaPin {
  uint8_t number;
  Role role;

  // rl1 -> 1; 0 for pins without a number (r_pin, ele_pin, key_pin, ...).
  uint8_t order;

  // The level that means "on" / "pressed": 1 high, 0 low, -1 not given.
  int8_t level;

  // Where it came from, e.g. "rl2_pin".
  std::string key;
};

// A datapoint of the schema Tuya keeps after the device met the cloud, e.g.
// {"id":21,"type":"obj","mode":"rw","property":{"type":"enum","range":[...]}}.
struct TuyaDatapoint {
  uint8_t id;

  // bool, value, enum, string, bitmap, raw
  std::string type;

  // rw, ro (report only), wr (send only)
  std::string mode;
  int32_t min{0};
  int32_t max{0};
  int32_t step{0};
  int32_t scale{0};
  int32_t max_length{0};
  std::vector<std::string> range;
};

// Everything the original firmware left that tells what the device is.
// Nothing secret is kept here: not the keys, IDs or WiFi credentials of the
// Tuya storage, only hardware, product and datapoints.
struct TuyaConfig {
  bool found{false};
  uint32_t address{0};

  // user_param_key: the hardware setup (pins, light type, ...), as stored
  // and parsed.
  std::string user_param_key;
  std::map<std::string, std::string> values;
  std::vector<TuyaPin> pins;

  // A Tuya MCU does the work (the module only talks to it over UART).
  bool tuya_mcu{false};

  // From the device info (gw_di): product key, firmware versions.
  std::string product_key;
  std::string firmware_version;
  std::string schema_id;

  // The datapoints, only there when the device was paired with the cloud.
  std::vector<TuyaDatapoint> datapoints;
};

// Reads `length` bytes at `address` of the flash.
using FlashReader = std::function<bool(uint32_t address, uint8_t *data, uint32_t length)>;

// Finds the Tuya storage in the flash and reads what TuyaConfig keeps.
// `found` is false when there is none.
TuyaConfig read_tuya_config(const FlashReader &read, uint32_t flash_size);

// The pins of a user_param_key (already split into key/value).
std::vector<TuyaPin> parse_pins(const std::map<std::string, std::string> &values);

// The datapoints of a schema (a JSON array).
std::vector<TuyaDatapoint> parse_schema(const std::string &json);

// The configuration as lines of text, for the log.
std::vector<std::string> describe(const TuyaConfig &config);

// --- what the universal firmware makes of it ---------------------------------

enum class LightType : uint8_t { NONE, RGBCW, RGBW, RGB, CW, WHITE };

const char *light_type_name(LightType type);

struct SlotPlan {
  std::vector<TuyaPin> relays;
  std::vector<TuyaPin> leds;

  // Buttons: order 1.. switches relay `order`, 0 switches all of them.
  std::vector<TuyaPin> buttons;
  std::vector<TuyaPin> status_leds;
  std::vector<TuyaPin> energy;

  LightType light{LightType::NONE};
  std::map<Role, TuyaPin> light_pins;

  // Hardware the universal firmware has nothing for (yet): an LED driver on
  // I2C, an IR receiver, ...
  std::vector<std::string> unsupported;

  // Something to switch: the universal firmware can run this device.
  bool active() const { return !this->relays.empty() || this->light != LightType::NONE; }
  std::string summary() const;
};

// Which pins go where. Beyond the slots the firmware has, pins are left out
// (and noted under `unsupported`).
SlotPlan plan_slots(const TuyaConfig &config, size_t relay_slots, size_t led_slots, size_t button_slots);

}  // namespace esphome::tuya_profile
