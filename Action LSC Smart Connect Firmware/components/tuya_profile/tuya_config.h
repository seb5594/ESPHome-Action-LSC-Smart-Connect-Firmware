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

  // A Tuya MCU does the work (the module only talks to it over UART), at
  // this baud rate: from user_param_key, or baud_cfg on firmware without one.
  bool tuya_mcu{false};
  uint32_t mcu_baud{0};

  // LEDs of an addressable strip (LedNum), 0 on other devices.
  uint16_t led_count{0};

  // Whether the original firmware was set up for a WiFi network. Only
  // whether: the network itself is read by read_tuya_config() on request.
  bool has_wifi{false};

  // From the device info (gw_di): product key, firmware versions.
  std::string product_key;
  std::string firmware_version;
  std::string schema_id;

  // The datapoints, only there when the device was paired with the cloud.
  std::vector<TuyaDatapoint> datapoints;
};

// The WiFi network the original firmware was set up for (gw_wsm). Secret:
// read only when asked for, never logged, wiped once handed over.
struct TuyaWifi {
  std::string ssid;
  std::string password;

  // What ESPHome can store: up to 32 characters of SSID, 64 of password.
  bool valid() const { return !this->ssid.empty() && this->ssid.size() <= 32 && this->password.size() <= 64; }

  // Overwrites both before letting go of them.
  void wipe();
};

// Reads `length` bytes at `address` of the flash.
using FlashReader = std::function<bool(uint32_t address, uint8_t *data, uint32_t length)>;

// Finds the Tuya storage in the flash and reads what TuyaConfig keeps.
// `found` is false when there is none. With `wifi`, the WiFi network of the
// original firmware goes there as well (empty when it had none).
TuyaConfig read_tuya_config(const FlashReader &read, uint32_t flash_size, TuyaWifi *wifi = nullptr);

// The pins of a user_param_key (already split into key/value).
std::vector<TuyaPin> parse_pins(const std::map<std::string, std::string> &values);

// What a user_param_key (already split into key/value) says: values, pins,
// LEDs, the baud rate of a Tuya MCU. The rest of TuyaConfig stays empty.
TuyaConfig parse_user_param_key(const std::map<std::string, std::string> &values);

// The datapoints of a schema (a JSON array).
std::vector<TuyaDatapoint> parse_schema(const std::string &json);

// The configuration as lines of text, for the log.
std::vector<std::string> describe(const TuyaConfig &config);

// --- what the universal firmware makes of it ---------------------------------

enum class LightType : uint8_t { NONE, RGBCW, RGBW, RGB, CW, WHITE, ADDRESSABLE };

const char *light_type_name(LightType type);

// What a button does: switch (its relay, all relays or the light), or step
// through the effects of the light (the mode key of LED strips).
enum class ButtonAction : uint8_t { SWITCH, NEXT_EFFECT };

struct PlannedButton {
  // order 1.. switches relay `order`, 0 all relays or the light.
  TuyaPin pin;
  ButtonAction action;
};

// The slots a firmware has to fill.
struct Slots {
  size_t relays{0};
  size_t leds{0};
  size_t buttons{0};

  // An addressable LED strip on P16 (the SPI driver of the Beken chips).
  bool addressable{false};
};

// LEDs the universal firmware drives at most on one strip.
static const uint16_t MAX_LED_COUNT = 1000;

struct SlotPlan {
  std::vector<TuyaPin> relays;
  std::vector<TuyaPin> leds;
  std::vector<PlannedButton> buttons;
  std::vector<TuyaPin> status_leds;
  std::vector<TuyaPin> energy;

  LightType light{LightType::NONE};
  std::map<Role, TuyaPin> light_pins;

  // An addressable strip: its LEDs.
  uint16_t led_count{0};

  // The supply of the LEDs, on while the light is on (ctrl_pin).
  std::vector<TuyaPin> power;

  // Hardware the universal firmware has nothing for (yet): an LED driver on
  // I2C, an IR receiver, ...
  std::vector<std::string> unsupported;

  // Something to switch: the universal firmware can run this device.
  bool active() const { return !this->relays.empty() || this->light != LightType::NONE; }
  std::string summary() const;
};

// Which pins go where. Beyond the slots the firmware has, pins are left out
// (and noted under `unsupported`).
SlotPlan plan_slots(const TuyaConfig &config, const Slots &slots);

}  // namespace esphome::tuya_profile
