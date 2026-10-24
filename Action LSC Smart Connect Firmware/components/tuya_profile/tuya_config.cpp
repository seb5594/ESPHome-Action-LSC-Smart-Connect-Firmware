#include "tuya_config.h"

#include <algorithm>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <utility>

#include "json.h"
#include "tuya_storage.h"

namespace esphome::tuya_profile {

const char *role_name(Role role) {
  static const char *const NAMES[] = {"relay", "led",   "status_led", "button", "red",   "green", "blue",
                                      "cold",  "warm",  "white",      "sel",    "cf",    "cf1",   "ir",
                                      "mic",   "power", "clock",      "buzzer", "light", "data"};
  return NAMES[static_cast<uint8_t>(role)];
}

const char *light_type_name(LightType type) {
  static const char *const NAMES[] = {"none", "RGBCW", "RGBW", "RGB", "CW", "white", "addressable"};
  return NAMES[static_cast<uint8_t>(type)];
}

// --- the keys of user_param_key ------------------------------------------------
//
// As OpenBeken's template importer reads them (webapp/templateParser.js).

static bool role_of(const std::string &key, Role &role, uint8_t &order) {
  struct Named {
    const char *key;
    Role role;
  };
  static const Named NAMED[] = {
      {"r_pin", Role::RED},
      {"g_pin", Role::GREEN},
      {"b_pin", Role::BLUE},
      {"c_pin", Role::COLD},
      {"w_pin", Role::WARM},
      {"ele_pin", Role::CF},
      {"vi_pin", Role::CF1},
      {"sel_pin_pin", Role::SEL},
      {"infrr", Role::IR},
      {"mic", Role::MIC},
      {"buzzer_io", Role::BUZZER},
      {"key_pin", Role::BUTTON},
      {"total_bt_pin", Role::BUTTON},
      {"reset_pin", Role::BUTTON},
      {"wfst_pin", Role::STATUS_LED},
      {"netled_pin", Role::STATUS_LED},
      {"iicscl", Role::CLOCK},
      {"iicsda", Role::DATA},

      // The firmware of addressable strips (category 0503): LED supply, data
      // line of the SPI driver, microphone, IR receiver.
      {"ctrl_pin", Role::POWER},
      {"mosi", Role::DATA},
      {"micpin", Role::MIC},
      {"irpin", Role::IR},
  };
  for (const Named &named : NAMED) {
    if (key == named.key) {
      role = named.role;
      order = 0;
      return true;
    }
  }

  // k2pin_pin, k3pin_pin: the keys of LED strips beside key_pin.
  if (key.size() > 8 && key[0] == 'k' && key.compare(key.size() - 7, 7, "pin_pin") == 0) {
    const std::string digits = key.substr(1, key.size() - 8);
    if (digits.find_first_not_of("0123456789") == std::string::npos) {
      role = Role::BUTTON;
      order = std::atoi(digits.c_str());
      return true;
    }
  }

  // rl1_pin, led2_pin, netled1_pin, bt3_pin
  struct Numbered {
    const char *prefix;
    Role role;
  };
  static const Numbered NUMBERED[] = {
      {"rl", Role::RELAY}, {"led", Role::LED}, {"netled", Role::STATUS_LED}, {"bt", Role::BUTTON}};
  const size_t suffix = key.rfind("_pin");
  if (suffix == std::string::npos || suffix + 4 != key.size())
    return false;
  for (const Numbered &numbered : NUMBERED) {
    const std::string prefix = numbered.prefix;
    if (key.compare(0, prefix.size(), prefix) != 0)
      continue;
    const std::string digits = key.substr(prefix.size(), suffix - prefix.size());
    if (digits.empty() || digits.find_first_not_of("0123456789") != std::string::npos)
      continue;
    role = numbered.role;
    order = std::atoi(digits.c_str());
    return true;
  }
  return false;
}

// "rl1_pin" -> "rl1_lv", "sel_pin_pin" -> "sel_pin_lv"
static std::string level_key(const std::string &key) {
  const size_t suffix = key.rfind("_pin");
  return suffix == std::string::npos ? "" : key.substr(0, suffix) + "_lv";
}

static bool is_number(const std::string &text) {
  return !text.empty() && text.find_first_not_of("0123456789") == std::string::npos;
}

std::vector<TuyaPin> parse_pins(const std::map<std::string, std::string> &values) {
  std::vector<TuyaPin> pins;
  for (const auto &entry : values) {
    Role role;
    uint8_t order;
    if (!is_number(entry.second) || !role_of(entry.first, role, order))
      continue;
    int8_t level = -1;
    const auto found = values.find(level_key(entry.first));
    if (found != values.end() && is_number(found->second))
      level = found->second == "0" ? 0 : 1;
    pins.push_back(TuyaPin{static_cast<uint8_t>(std::atoi(entry.second.c_str())), role, order, level, entry.first});
  }
  return pins;
}

std::vector<TuyaDatapoint> parse_schema(const std::string &json) {
  std::vector<TuyaDatapoint> datapoints;
  JsonValue schema;
  if (!parse_json(json, schema) || schema.type != JsonValue::Type::ARRAY)
    return datapoints;
  for (const JsonValue &entry : schema.items) {
    if (entry.get("id") == nullptr)
      continue;
    TuyaDatapoint datapoint;
    datapoint.id = static_cast<uint8_t>(entry.value("id"));
    datapoint.mode = entry.text("mode");
    const JsonValue *property = entry.get("property");
    datapoint.type = property != nullptr ? property->text("type") : entry.text("type");
    if (property != nullptr) {
      datapoint.min = property->value("min");
      datapoint.max = property->value("max");
      datapoint.step = property->value("step");
      datapoint.scale = property->value("scale");
      datapoint.max_length = property->value("maxlen");
      const JsonValue *range = property->get("range");
      if (range != nullptr)
        for (const JsonValue &option : range->items)
          datapoint.range.push_back(option.string);
    }
    datapoints.push_back(datapoint);
  }
  std::sort(datapoints.begin(), datapoints.end(),
            [](const TuyaDatapoint &a, const TuyaDatapoint &b) { return a.id < b.id; });
  return datapoints;
}

// --- the WiFi network ----------------------------------------------------------------

void TuyaWifi::wipe() {
  std::fill(this->ssid.begin(), this->ssid.end(), '\0');
  std::fill(this->password.begin(), this->password.end(), '\0');
  this->ssid.clear();
  this->password.clear();
}

// Standard base64, false on anything else.
static bool decode_base64(const std::string &text, std::string &decoded) {
  static const std::string ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
  decoded.clear();
  uint32_t bits = 0;
  int count = 0;
  for (const char c : text) {
    if (c == '=')
      break;
    const size_t value = ALPHABET.find(c);
    if (value == std::string::npos)
      return false;
    bits = (bits << 6) | value;
    count += 6;
    if (count >= 8) {
      count -= 8;
      decoded.push_back(static_cast<char>((bits >> count) & 0xFF));
    }
  }
  return true;
}

// gw_wsm: {"ssid":"...","passwd":"...","wfb64":1,...}, base64 with wfb64 1.
static void read_wifi(const JsonValue &settings, TuyaWifi &wifi) {
  wifi.ssid = settings.text("ssid");
  wifi.password = settings.text("passwd");
  if (settings.value("wfb64") == 1) {
    std::string ssid, password;
    if (!decode_base64(wifi.ssid, ssid) || !decode_base64(wifi.password, password)) {
      wifi.wipe();
      return;
    }
    wifi.wipe();
    wifi.ssid = std::move(ssid);
    wifi.password = std::move(password);
  }
  if (!wifi.valid())
    wifi.wipe();
}

// --- the configuration --------------------------------------------------------------

static uint32_t to_number(const std::string &text) {
  return is_number(text) ? static_cast<uint32_t>(std::strtoul(text.c_str(), nullptr, 10)) : 0;
}

TuyaConfig parse_user_param_key(const std::map<std::string, std::string> &values) {
  TuyaConfig config;
  config.values = values;
  config.pins = parse_pins(values);
  const auto led_count = values.find("LedNum");
  if (led_count != values.end())
    config.led_count = static_cast<uint16_t>(std::min<uint32_t>(to_number(led_count->second), 0xFFFF));
  const auto baud = values.find("baud");
  if (baud != values.end())
    config.mcu_baud = to_number(baud->second);
  config.tuya_mcu = config.mcu_baud != 0 || baud != values.end();
  return config;
}

TuyaConfig read_tuya_config(const FlashReader &read, uint32_t flash_size, TuyaWifi *wifi) {
  TuyaConfig config;
  TuyaStorage storage;
  if (!storage.find(read, flash_size))
    return config;

  const std::string user_param_key = storage.read_value("user_param_key");
  config = parse_user_param_key(TuyaStorage::parse_tuya_json(user_param_key));
  config.found = true;
  config.address = storage.address();
  config.user_param_key = user_param_key;

  // Firmware with the pins built in keeps the baud rate of its Tuya MCU in
  // baud_cfg ({"baud":9600}).
  if (config.mcu_baud == 0) {
    JsonValue baud;
    if (parse_json(storage.read_value("baud_cfg"), baud))
      config.mcu_baud = static_cast<uint32_t>(baud.value("baud"));
    config.tuya_mcu = config.mcu_baud != 0;
  }

  // Read in one place with the secrets it holds, kept only when asked for.
  JsonValue settings;
  if (parse_json(storage.read_value("gw_wsm"), settings)) {
    TuyaWifi network;
    read_wifi(settings, network);
    config.has_wifi = network.valid();
    if (wifi != nullptr)
      *wifi = std::move(network);
    network.wipe();
  }

  // Only the product and version fields of the device info: the rest of it
  // (device ID, keys) stays where it is.
  JsonValue info;
  if (parse_json(storage.read_value("gw_di"), info)) {
    config.product_key = info.text("pk");
    config.firmware_version = info.text("swv");
    config.schema_id = info.text("s_id");
  }
  if (!config.schema_id.empty())
    config.datapoints = parse_schema(storage.read_value(config.schema_id));
  return config;
}

// --- for the log --------------------------------------------------------------------

static std::string format(const char *pattern, ...) __attribute__((format(printf, 1, 2)));
static std::string format(const char *pattern, ...) {
  char buffer[160];
  va_list args;
  va_start(args, pattern);
  vsnprintf(buffer, sizeof(buffer), pattern, args);
  va_end(args);
  return buffer;
}

static std::string describe_pin(const TuyaPin &pin) {
  std::string text = format("P%u  %s", pin.number, role_name(pin.role));
  if (pin.order > 0)
    text += format(" %u", pin.order);
  if (pin.level >= 0)
    text += pin.level == 1 ? ", active high" : ", active low";
  return text + "  (" + pin.key + ")";
}

static std::string describe_datapoint(const TuyaDatapoint &datapoint) {
  std::string text = format("DP %3u  %-6s %-2s", datapoint.id, datapoint.type.c_str(), datapoint.mode.c_str());
  if (datapoint.type == "value")
    text += format("  %d..%d step %d scale %d", static_cast<int>(datapoint.min), static_cast<int>(datapoint.max),
                   static_cast<int>(datapoint.step), static_cast<int>(datapoint.scale));
  if (datapoint.type == "string" && datapoint.max_length > 0)
    text += format("  up to %d characters", static_cast<int>(datapoint.max_length));
  if (!datapoint.range.empty()) {
    text += "  [";
    for (size_t i = 0; i < datapoint.range.size(); i++)
      text += (i ? ", " : "") + datapoint.range[i];
    text += "]";
  }
  return text;
}

std::vector<std::string> describe(const TuyaConfig &config) {
  std::vector<std::string> lines;
  if (!config.found) {
    lines.push_back("No Tuya storage in the flash (erased, or never written by the original firmware).");
    return lines;
  }
  lines.push_back(format("Tuya storage at 0x%06X", static_cast<unsigned>(config.address)));
  if (!config.product_key.empty())
    lines.push_back("Product key: " + config.product_key);
  if (!config.firmware_version.empty())
    lines.push_back("Original firmware: " + config.firmware_version);
  if (config.user_param_key.empty()) {
    lines.push_back("No user_param_key: the pins are built into the original firmware itself.");
  } else {
    lines.push_back("user_param_key: " + config.user_param_key);
    for (const TuyaPin &pin : config.pins)
      lines.push_back("  " + describe_pin(pin));
  }
  if (config.led_count > 0)
    lines.push_back(format("Addressable LEDs: %u (LedNum)", static_cast<unsigned>(config.led_count)));
  if (config.tuya_mcu)
    lines.push_back(format("A Tuya MCU does the work, at %u baud.", static_cast<unsigned>(config.mcu_baud)));
  lines.push_back(config.has_wifi ? "WiFi: the original firmware was set up for a network"
                                  : "WiFi: the original firmware was never set up for a network");
  if (config.datapoints.empty()) {
    lines.push_back(config.has_wifi ? "No datapoint schema stored."
                                    : "No datapoint schema: the device was never paired with the Tuya cloud.");
  } else {
    lines.push_back(format("Datapoints (schema %s): %u", config.schema_id.c_str(),
                           static_cast<unsigned>(config.datapoints.size())));
    for (const TuyaDatapoint &datapoint : config.datapoints)
      lines.push_back("  " + describe_datapoint(datapoint));
  }
  return lines;
}

// --- the universal firmware -------------------------------------------------------------

std::string SlotPlan::summary() const {
  std::vector<std::string> parts;
  if (!this->relays.empty())
    parts.push_back(this->relays.size() == 1 ? "1 relay"
                                             : format("%u relays", static_cast<unsigned>(this->relays.size())));
  if (this->light == LightType::ADDRESSABLE)
    parts.push_back(format("addressable light, %u LEDs", static_cast<unsigned>(this->led_count)));
  else if (this->light != LightType::NONE)
    parts.push_back(std::string("light ") + light_type_name(this->light));
  if (!this->energy.empty())
    parts.push_back("energy meter");
  if (!this->buttons.empty())
    parts.push_back(this->buttons.size() == 1 ? "1 button"
                                              : format("%u buttons", static_cast<unsigned>(this->buttons.size())));
  std::string text;
  for (const std::string &part : parts)
    text += (text.empty() ? "" : ", ") + part;
  return text.empty() ? "nothing to switch" : text;
}

static std::vector<TuyaPin> with_role(const TuyaConfig &config, Role role) {
  std::vector<TuyaPin> pins;
  for (const TuyaPin &pin : config.pins)
    if (pin.role == role)
      pins.push_back(pin);
  std::sort(pins.begin(), pins.end(), [](const TuyaPin &a, const TuyaPin &b) { return a.order < b.order; });
  return pins;
}

// The first `slots` entries, the rest goes to `unsupported`.
template <typename T, typename Describe>
static std::vector<T> take(std::vector<T> entries, size_t slots, std::vector<std::string> &unsupported,
                           Describe describe_entry) {
  for (size_t i = slots; i < entries.size(); i++)
    unsupported.push_back(describe_entry(entries[i]) + ": no slot left");
  if (entries.size() > slots)
    entries.resize(slots);
  return entries;
}

static std::vector<TuyaPin> take(std::vector<TuyaPin> pins, size_t slots, std::vector<std::string> &unsupported) {
  return take(std::move(pins), slots, unsupported, describe_pin);
}

// The buttons and what each does. The keys of LED strips say it themselves
// (k2sfunc for k2pin_pin): 1 switches, 4 steps through the modes. Other
// functions (6: music mode) have no counterpart here.
static std::vector<PlannedButton> plan_buttons(const TuyaConfig &config, std::vector<std::string> &unsupported) {
  std::vector<PlannedButton> buttons;
  for (const TuyaPin &pin : with_role(config, Role::BUTTON)) {
    const bool strip_key = pin.key[0] == 'k' && pin.key != "key_pin";
    if (!strip_key) {
      buttons.push_back({pin, ButtonAction::SWITCH});
      continue;
    }
    const auto function = config.values.find(pin.key.substr(0, pin.key.size() - 7) + "sfunc");
    const std::string code = function != config.values.end() ? function->second : "";
    if (code == "1") {
      TuyaPin all = pin;
      all.order = 0;
      buttons.push_back({all, ButtonAction::SWITCH});
    } else if (code == "4") {
      buttons.push_back({pin, ButtonAction::NEXT_EFFECT});
    } else {
      unsupported.push_back(describe_pin(pin) + ": function " + (code.empty() ? "?" : code) +
                            " of the original firmware");
    }
  }
  return buttons;
}

// A strip of addressable LEDs: its data line on the SPI driver.
static bool plan_addressable(const TuyaConfig &config, const Slots &slots, SlotPlan &plan) {
  const TuyaPin *data = nullptr;
  for (const TuyaPin &pin : config.pins)
    if (pin.key == "mosi")
      data = &pin;
  if (data == nullptr || config.led_count == 0)
    return false;
  if (!slots.addressable) {
    plan.unsupported.push_back("addressable LED strip: this chip has no driver for it here");
    return false;
  }
  if (data->number != 16) {
    plan.unsupported.push_back(describe_pin(*data) + ": addressable LEDs work on P16 only");
    return false;
  }
  plan.light = LightType::ADDRESSABLE;
  plan.light_pins.emplace(Role::DATA, *data);
  plan.led_count = std::min(config.led_count, MAX_LED_COUNT);
  if (config.led_count > MAX_LED_COUNT)
    plan.unsupported.push_back(format("LEDs beyond %u", static_cast<unsigned>(MAX_LED_COUNT)));
  return true;
}

// A light of PWM channels, by its colour channels.
static void plan_pwm_light(const TuyaConfig &config, SlotPlan &plan) {
  std::map<Role, TuyaPin> channels;
  for (Role role : {Role::RED, Role::GREEN, Role::BLUE, Role::COLD, Role::WARM}) {
    const auto pins = with_role(config, role);
    if (!pins.empty())
      channels.emplace(role, pins.front());
  }
  const bool rgb = channels.count(Role::RED) && channels.count(Role::GREEN) && channels.count(Role::BLUE);
  const bool cold = channels.count(Role::COLD), warm = channels.count(Role::WARM);
  if (rgb && cold && warm) {
    plan.light = LightType::RGBCW;
  } else if (rgb && (cold || warm)) {
    plan.light = LightType::RGBW;
  } else if (rgb) {
    plan.light = LightType::RGB;
  } else if (cold && warm) {
    plan.light = LightType::CW;
  } else if (cold || warm) {
    plan.light = LightType::WHITE;
  }

  // One white channel is "white", whichever Tuya called it.
  if ((plan.light == LightType::RGBW || plan.light == LightType::WHITE) && (cold != warm)) {
    TuyaPin white = channels.at(cold ? Role::COLD : Role::WARM);
    channels.erase(cold ? Role::COLD : Role::WARM);
    white.role = Role::WHITE;
    channels.emplace(Role::WHITE, white);
  }
  if (plan.light != LightType::NONE)
    plan.light_pins = channels;
  const auto cw_type = config.values.find("cwtype");
  if (plan.light == LightType::CW && cw_type != config.values.end() && cw_type->second == "1")
    plan.unsupported.push_back("cwtype 1 (brightness + colour temperature): driven as cold + warm, colours may be off");
}

SlotPlan plan_slots(const TuyaConfig &config, const Slots &slots) {
  SlotPlan plan;
  plan.relays = take(with_role(config, Role::RELAY), slots.relays, plan.unsupported);
  plan.leds = take(with_role(config, Role::LED), slots.leds, plan.unsupported);
  plan.buttons = take(plan_buttons(config, plan.unsupported), slots.buttons, plan.unsupported,
                      [](const PlannedButton &button) { return describe_pin(button.pin); });
  plan.status_leds = take(with_role(config, Role::STATUS_LED), 1, plan.unsupported);

  // The energy meter needs both pulse outputs, SEL is optional.
  const auto cf = with_role(config, Role::CF), cf1 = with_role(config, Role::CF1), sel = with_role(config, Role::SEL);
  if (!cf.empty() && !cf1.empty()) {
    plan.energy = {cf.front(), cf1.front()};
    if (!sel.empty())
      plan.energy.push_back(sel.front());
  }

  if (!plan_addressable(config, slots, plan))
    plan_pwm_light(config, plan);
  if (plan.light != LightType::NONE)
    plan.power = take(with_role(config, Role::POWER), 1, plan.unsupported);

  for (const TuyaPin &pin : config.pins) {
    if (pin.role == Role::IR || pin.role == Role::MIC || pin.role == Role::BUZZER)
      plan.unsupported.push_back(describe_pin(pin));
  }
  if (config.values.count("iicscl"))
    plan.unsupported.push_back("LED driver on I2C (SM2135, BP5758D, ...)");
  if (config.tuya_mcu)
    plan.unsupported.push_back("Tuya MCU");
  return plan;
}

}  // namespace esphome::tuya_profile
