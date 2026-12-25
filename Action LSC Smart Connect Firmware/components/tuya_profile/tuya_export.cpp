#include "tuya_export.h"

#include <algorithm>
#include <cctype>
#include <cstdio>
#include <set>
#include <utility>
#include <vector>

namespace esphome::tuya_profile {

// --- helpers -----------------------------------------------------------------------------

using Lines = std::vector<std::string>;

static std::string number_text(long value) { return std::to_string(value); }

static std::string pin_name(const TuyaPin &pin) { return "P" + number_text(pin.number); }

// The pins of one role, in the order of the configuration.
static std::vector<const TuyaPin *> pins_of(const TuyaConfig &config, Role role) {
  std::vector<const TuyaPin *> found;
  for (const TuyaPin &pin : config.pins)
    if (pin.role == role)
      found.push_back(&pin);
  return found;
}

static bool has(const TuyaConfig &config, Role role) {
  for (const TuyaPin &pin : config.pins)
    if (pin.role == role)
      return true;
  return false;
}

static const TuyaPin *first(const TuyaConfig &config, Role role) {
  for (const TuyaPin &pin : config.pins)
    if (pin.role == role)
      return &pin;
  return nullptr;
}

static const TuyaPin *pin_by_key(const TuyaConfig &config, const std::string &key) {
  for (const TuyaPin &pin : config.pins)
    if (pin.key == key)
      return &pin;
  return nullptr;
}

static std::string value_of(const TuyaConfig &config, const std::string &key) {
  auto found = config.values.find(key);
  return found == config.values.end() ? "" : found->second;
}

static bool is_digits(const std::string &text) {
  return !text.empty() && std::all_of(text.begin(), text.end(), [](unsigned char c) { return std::isdigit(c); });
}

static bool ends_with(const std::string &text, const std::string &end) {
  return text.size() >= end.size() && text.compare(text.size() - end.size(), end.size(), end) == 0;
}

static std::string upper(std::string text) {
  for (char &c : text)
    c = static_cast<char>(std::toupper(static_cast<unsigned char>(c)));
  return text;
}

static std::string join(const Lines &lines, const std::string &separator) {
  std::string text;
  for (size_t i = 0; i < lines.size(); i++)
    text += (i ? separator : "") + lines[i];
  return text;
}

// A string as JSON writes it.
static std::string json_text(const std::string &text) {
  std::string out = "\"";
  for (unsigned char c : text) {
    if (c == '"' || c == '\\') {
      out += '\\';
      out += static_cast<char>(c);
    } else if (c == '\n') {
      out += "\\n";
    } else if (c < 0x20) {
      char buffer[8];
      std::snprintf(buffer, sizeof(buffer), "\\u%04x", c);
      out += buffer;
    } else {
      out += static_cast<char>(c);
    }
  }
  return out + "\"";
}

std::string chip_of(const TuyaConfig &config) {
  static const std::pair<const char *, const char *> MODULE_CHIPS[] = {
      {"CB", "bk7231n"}, {"WB", "bk7231t"}, {"T1", "bk7238"}, {"WR", "rtl8710bn"}, {"T34", "bk7231n"}};
  const std::string module = upper(value_of(config, "module"));
  for (const auto &entry : MODULE_CHIPS)
    if (module.rfind(entry.first, 0) == 0)
      return entry.second;
  return "bk7231n";
}

// --- the device file ---------------------------------------------------------------------

std::string device_file(const TuyaConfig &config) {
  const std::string module = value_of(config, "module");
  const std::string chip = chip_of(config);
  const auto names = [&](Role role) {
    Lines list;
    for (const TuyaPin *pin : pins_of(config, role))
      list.push_back(pin_name(*pin));
    return list;
  };
  const auto name = [&](Role role) { return pin_name(*first(config, role)); };

  std::string package;
  Lines subs;
  const bool mosi = pin_by_key(config, "mosi") != nullptr;
  if (has(config, Role::RELAY)) {
    package = "socket/power_socket";
    subs.push_back("  device_pin_socket_relays: [" + join(names(Role::RELAY), ", ") + "]");
    if (has(config, Role::LED))
      subs.push_back("  device_pin_socket_leds: [" + join(names(Role::LED), ", ") + "]");
    static const std::pair<Role, const char *> KEYS[] = {{Role::BUTTON, "device_pin_button"},
                                                         {Role::STATUS_LED, "device_pin_status_led"},
                                                         {Role::SEL, "device_pin_bl0937_sel"},
                                                         {Role::CF, "device_pin_bl0937_cf"},
                                                         {Role::CF1, "device_pin_bl0937_cf1"}};
    for (const auto &entry : KEYS)
      if (has(config, entry.first))
        subs.push_back(std::string("  ") + entry.second + ": " + name(entry.first));
  } else if (config.led_count > 0 && mosi) {
    package = "light/addressable/led_strip";
    subs.push_back("  device_led_count: " + number_text(config.led_count));
    std::vector<std::pair<std::string, std::string>> buttons;
    for (const TuyaPin *pin : pins_of(config, Role::BUTTON))
      buttons.emplace_back(pin->key, pin_name(*pin));
    for (const auto &button : buttons)
      if (button.first == "key_pin")
        subs.push_back("  device_pin_power_button: " + button.second);
    for (const auto &button : buttons) {
      if (button.first == "key_pin" || !ends_with(button.first, "pin_pin"))
        continue;
      const std::string function = value_of(config, button.first.substr(0, button.first.size() - 7) + "sfunc");
      if (function == "4")
        subs.push_back("  device_pin_mode_button: " + button.second);
      else if (function == "6")
        subs.push_back("  device_pin_music_button: " + button.second);
    }
    static const std::pair<Role, const char *> KEYS[] = {{Role::POWER, "device_pin_power_supply"},
                                                         {Role::MIC, "device_pin_microphone"},
                                                         {Role::IR, "device_pin_ir_receiver"}};
    for (const auto &entry : KEYS)
      if (has(config, entry.first))
        subs.push_back(std::string("  ") + entry.second + ": " + name(entry.first));
  } else {
    std::set<Role> colours;
    for (Role role : {Role::RED, Role::GREEN, Role::BLUE, Role::COLD, Role::WARM})
      if (has(config, role))
        colours.insert(role);
    const bool rgb = colours.count(Role::RED) && colours.count(Role::GREEN) && colours.count(Role::BLUE);
    const bool both = colours.count(Role::COLD) && colours.count(Role::WARM);
    const bool one = colours.count(Role::COLD) || colours.count(Role::WARM);
    std::string light;
    if (rgb)
      light = both ? "rgbww" : one ? "rgbw" : "rgb";
    else if (!colours.empty())
      light = "cwww";
    else
      return "";
    package = "light/pwm/" + light;
    const bool white = light == "rgbw";
    for (Role role : {Role::RED, Role::GREEN, Role::BLUE, Role::COLD, Role::WARM}) {
      if (!colours.count(role))
        continue;
      std::string key;
      switch (role) {
        case Role::RED:
          key = "device_pin_red";
          break;
        case Role::GREEN:
          key = "device_pin_green";
          break;
        case Role::BLUE:
          key = "device_pin_blue";
          break;
        case Role::COLD:
          key = white ? "device_pin_white" : "device_pin_cold_white";
          break;
        default:
          key = white ? "device_pin_white" : "device_pin_warm_white";
          break;
      }
      subs.push_back("  " + key + ": " + name(role));
    }
    if (has(config, Role::BUTTON))
      subs.push_back("  device_pin_power_button: " + name(Role::BUTTON));
    if (has(config, Role::IR))
      subs.push_back("  device_pin_ir_receiver: " + name(Role::IR));
  }

  Lines out = {"# <brand and name> (Action <article number>)",
               "# " + (module.empty() ? std::string("unknown") : module) +
                   " module, from the Tuya configuration of the original firmware" +
                   (config.product_key.empty() ? "" : ", product key " + config.product_key) + ".",
               "",
               "packages:",
               "  device: !include ../../lib/device.yaml",
               "",
               "substitutions:",
               "  device_chip: " + chip,
               "  device_type: " + package,
               "",
               "  device_product_name: <name>",
               "  device_product_id: <article number>",
               ""};
  out.insert(out.end(), subs.begin(), subs.end());
  return join(out, "\n") + "\n";
}

// --- the ESPHome configuration -------------------------------------------------------------

namespace {

// The top-level keys in the order they were first used, each with its blocks (the first line of a block comes
// after the "- ").
struct Sections {
  std::vector<std::pair<std::string, std::vector<Lines>>> items;

  std::vector<Lines> &of(const std::string &key) {
    for (auto &item : this->items)
      if (item.first == key)
        return item.second;
    this->items.emplace_back(key, std::vector<Lines>{});
    return this->items.back().second;
  }
  void add(const std::string &key, Lines lines) { this->of(key).push_back(std::move(lines)); }
};

Lines pin_lines(int number, bool inverted, const std::string &mode = "") {
  if (!inverted && mode.empty())
    return {"pin: P" + number_text(number)};
  Lines lines = {"pin:", "  number: P" + number_text(number)};
  if (!mode.empty())
    lines.push_back("  mode: " + mode);
  if (inverted)
    lines.push_back("  inverted: true");
  return lines;
}

void append(Lines &to, const Lines &from) { to.insert(to.end(), from.begin(), from.end()); }

void add_light(Sections &sections, const std::string &kind, const std::map<std::string, std::string> &outs) {
  Lines names;
  if (kind == "rgbww")
    names = {"red", "green", "blue", "cold_white", "warm_white"};
  else if (kind == "cwww")
    names = {"cold_white", "warm_white"};
  else if (kind == "rgbw")
    names = {"red", "green", "blue", "white"};
  else if (kind == "rgb")
    names = {"red", "green", "blue"};
  else
    names = {"output"};
  Lines lines = {"platform: " + kind, "id: light_main", "name: Light"};
  if (kind == "rgbww" || kind == "cwww") {
    lines.push_back("cold_white_color_temperature: 6500 K");
    lines.push_back("warm_white_color_temperature: 2700 K");
  }
  if (kind == "rgbww" || kind == "rgbw")
    lines.push_back("color_interlock: true");
  for (const std::string &name : names) {
    std::string source = name;
    if (name == "cold_white")
      source = "cold";
    else if (name == "warm_white")
      source = "warm";
    else if (name == "output")
      source = outs.begin()->first;
    lines.push_back(name + ": " + outs.at(source));
  }
  sections.add("light", lines);
}

void add_datapoint(Sections &sections, Lines &notes, const TuyaDatapoint &dp) {
  const bool writable = dp.mode.find('w') != std::string::npos;
  const std::string number = number_text(dp.id);
  const std::string name = "name: DP " + number;
  if (dp.type == "bool") {
    if (writable)
      sections.add("switch", {"platform: tuya", name, "switch_datapoint: " + number});
    else
      sections.add("binary_sensor", {"platform: tuya", name, "sensor_datapoint: " + number});
  } else if (dp.type == "value") {
    if (writable) {
      sections.add("number", {"platform: tuya", name, "number_datapoint: " + number,
                              "min_value: " + number_text(dp.min), "max_value: " + number_text(dp.max ? dp.max : 1000),
                              "step: " + number_text(dp.step ? dp.step : 1)});
    } else {
      sections.add("sensor", {"platform: tuya", name, "sensor_datapoint: " + number});
    }
  } else if (dp.type == "enum" && writable && !dp.range.empty()) {
    Lines lines = {"platform: tuya", name, "enum_datapoint: " + number, "options:"};
    for (size_t i = 0; i < dp.range.size(); i++)
      lines.push_back("  " + number_text(i) + ": " + json_text(dp.range[i]));
    sections.add("select", lines);
  } else {
    std::string note = "# DP " + number + ": " + dp.type + " (" + dp.mode + ") is not mapped";
    if (!dp.range.empty()) {
      note += ", range [";
      for (size_t i = 0; i < dp.range.size(); i++)
        note += (i ? ", " : "") + ("'" + dp.range[i] + "'");
      note += "]";
    }
    notes.push_back(note + ".");
  }
}

// The LED drivers on two wires, by the keys of their currents (upk2esphome, parts/bulb.py).
const char *i2c_driver(const TuyaConfig &config, Lines &keys) {
  struct Driver {
    const char *name;
    Lines keys;
  };
  static const Driver DRIVERS[] = {{"SM2235", {"2235ccur", "2235wcur"}},
                                   {"SM2135EH", {"ehccur", "ehwcur", "wampere", "campere", "iicccur", "iicwcur"}},
                                   {"BP5758D", {"dccur", "dwcur", "drgbcur"}},
                                   {"BP1658CJ", {"cjccur", "cjwcur"}}};
  for (const Driver &driver : DRIVERS)
    for (const std::string &key : driver.keys)
      if (config.values.count(key)) {
        keys = driver.keys;
        return driver.name;
      }
  return nullptr;
}

}  // namespace

std::string esphome_config(const TuyaConfig &config) {
  const std::string chip = chip_of(config);
  const bool beken = chip != "rtl8710bn";
  const std::string platform = beken ? "bk72xx" : "rtl87xx";
  const std::string board = chip == "bk7231n"   ? "generic-bk7231n-qfn32-tuya"
                            : chip == "bk7231t" ? "generic-bk7231t-qfn32-tuya"
                            : chip == "bk7238"  ? "generic-bk7238-tuya"
                                                : "generic-rtl8710bn-2mb-788k";
  Sections sections;
  Lines notes;
  const auto level_low = [](const TuyaPin &pin) { return pin.level == 0; };
  const bool strip = config.led_count > 0 && pin_by_key(config, "mosi") != nullptr;

  for (const TuyaPin *pin : pins_of(config, Role::RELAY)) {
    const std::string order = number_text(pin->order ? pin->order : 1);
    Lines lines = {"platform: gpio", "id: relay_" + order, "name: Relay " + order};
    append(lines, pin_lines(pin->number, level_low(*pin)));
    lines.push_back("restore_mode: RESTORE_DEFAULT_OFF");
    sections.add("switch", lines);
  }
  for (const TuyaPin *pin : pins_of(config, Role::LED)) {
    const std::string order = number_text(pin->order ? pin->order : 1);
    Lines lines = {"platform: gpio", "id: led_" + order, "name: LED " + order};
    append(lines, pin_lines(pin->number, level_low(*pin)));
    sections.add("switch", lines);
  }
  for (const TuyaPin *pin : pins_of(config, Role::BUTTON)) {
    std::string function;
    if (ends_with(pin->key, "pin_pin"))
      function = value_of(config, pin->key.substr(0, pin->key.size() - 7) + "sfunc");
    const std::string label = pin->key + (function.empty() ? "" : ", function " + function);
    Lines lines = {"platform: gpio", "name: Button " + number_text(pin->order ? pin->order : 1) + "  # " + label};
    // Buttons pull to ground unless the configuration says active high.
    append(lines, pin_lines(pin->number, pin->level != 1, "INPUT_PULLUP"));
    sections.add("binary_sensor", lines);
  }
  if (const TuyaPin *led = first(config, Role::STATUS_LED))
    sections.add("status_led", pin_lines(led->number, level_low(*led)));
  if (const TuyaPin *ir = first(config, Role::IR))
    sections.add("remote_receiver", {"pin:", "  number: P" + number_text(ir->number), "  mode: INPUT_PULLUP", "dump: all"});
  for (const TuyaPin *pin : pins_of(config, Role::MIC))
    notes.push_back("# Microphone on P" + number_text(pin->number) + " (" + pin->key + "): analog, not configured.");

  if (has(config, Role::CF) && has(config, Role::CF1) && has(config, Role::SEL)) {
    sections.add("sensor",
                 {"platform: hlw8012", "model: BL0937", "sel_pin:", "  number: P" + number_text(first(config, Role::SEL)->number),
                  "  inverted: true", "cf_pin:", "  number: P" + number_text(first(config, Role::CF)->number),
                  "  inverted: true", "cf1_pin:", "  number: P" + number_text(first(config, Role::CF1)->number),
                  "  inverted: true", "# Calibration of most LSC plugs, measure your own.", "current_resistor: 0.00107",
                  "voltage_divider: 803.059", "update_interval: 2s", "current:", "  name: Current", "voltage:",
                  "  name: Voltage", "power:", "  name: Power", "energy:", "  name: Energy"});
  }

  std::set<Role> colours;
  for (Role role : {Role::RED, Role::GREEN, Role::BLUE, Role::COLD, Role::WARM})
    if (has(config, role))
      colours.insert(role);

  if (has(config, Role::CLOCK) && has(config, Role::DATA)) {
    // An LED driver on two wires. The configuration does not name the chip, but the keys of its currents do.
    Lines driver_keys;
    const char *driver = i2c_driver(config, driver_keys);
    const std::string clock = number_text(first(config, Role::CLOCK)->number);
    const std::string data = number_text(first(config, Role::DATA)->number);
    if (driver == nullptr || std::string(driver) != "BP5758D") {
      std::string note = "# LED driver on two wires (P" + clock + " clock, P" + data + " data): ";
      if (driver != nullptr)
        note += std::string("the keys of the ") + driver + " are in the configuration (" + join(driver_keys, ", ") +
                "), this tool writes no outputs for it.";
      else
        note += "no current key names the chip (dccur/dwcur/drgbcur: BP5758D), add the outputs by hand.";
      notes.push_back(note);
    } else {
      sections.add("bp5758d", {"clock_pin: P" + clock, "data_pin: P" + data});
      // The channels count from 0 in the Tuya configuration, from 1 (OUT1..OUT5) in ESPHome.
      std::map<std::string, std::string> outs;
      const std::pair<const char *, const char *> CHANNELS[] = {
          {"red", "iicr"}, {"green", "iicg"}, {"blue", "iicb"}, {"cold", "iicc"}, {"warm", "iicw"}};
      for (const auto &channel : CHANNELS) {
        const std::string value = value_of(config, channel.second);
        if (!is_digits(value))
          continue;
        const std::string role = channel.first;
        outs[role] = "output_" + role;
        std::string amps = role == "cold" ? value_of(config, "dccur")
                           : role == "warm" ? value_of(config, "dwcur")
                                            : value_of(config, "drgbcur");
        Lines lines = {"platform: bp5758d", "id: output_" + role, "channel: " + number_text(std::stol(value) + 1)};
        if (is_digits(amps))
          lines.push_back("current: " + amps);
        sections.add("output", lines);
      }
      const bool rgb = outs.count("red") && outs.count("green") && outs.count("blue");
      const bool whites = outs.count("cold") && outs.count("warm");
      if (rgb && whites)
        add_light(sections, "rgbww", outs);
      else if (rgb)
        add_light(sections, "rgb", outs);
      else if (whites)
        add_light(sections, "cwww", outs);
      else
        notes.push_back("# No usable iicr/iicg/iicb/iicc/iicw channels in the configuration: add the outputs by hand.");
    }
  } else if (!colours.empty()) {
    std::map<std::string, std::string> outs;
    for (Role role : {Role::RED, Role::GREEN, Role::BLUE, Role::COLD, Role::WARM}) {
      if (!colours.count(role))
        continue;
      const std::string name = role_name(role);
      outs[name] = "output_" + name;
      sections.add("output", {"platform: libretiny_pwm", "id: output_" + name, "pin: P" + number_text(first(config, role)->number)});
    }
    const bool rgb = outs.count("red") && outs.count("green") && outs.count("blue");
    const int whites = int(outs.count("cold")) + int(outs.count("warm"));
    if (rgb && whites == 2) {
      add_light(sections, "rgbww", outs);
    } else if (rgb && whites == 1) {
      const std::string which = outs.count("cold") ? "cold" : "warm";
      outs["white"] = outs[which];
      outs.erase(which);
      add_light(sections, "rgbw", outs);
    } else if (rgb) {
      add_light(sections, "rgb", outs);
    } else if (whites == 2) {
      add_light(sections, "cwww", outs);
    } else if (outs.size() == 1) {
      add_light(sections, "monochromatic", outs);
    }
  }
  if (strip) {
    const TuyaPin *data = pin_by_key(config, "mosi");
    Lines light = {"platform: beken_spi_led_strip", "pin: P" + number_text(data->number), "chipset: WS2812  # or SM16703",
                   "num_leds: " + number_text(config.led_count), "name: LED Strip", "channel_colors: GRB"};
    if (platform != "bk72xx")
      notes.push_back("# Addressable LEDs: beken_spi_led_strip only exists on the Beken chips.");
    if (data->number != 16)
      notes.push_back("# The SPI driver only works on P16, the data line is on P" + number_text(data->number) + ".");
    if (const TuyaPin *power = first(config, Role::POWER)) {
      Lines supply = {"id: led_supply"};
      append(supply, pin_lines(power->number, level_low(*power)));
      sections.add("power_supply", supply);
      light.push_back("power_supply: led_supply");
    }
    sections.add("light", light);
  }

  if (config.mcu_baud > 0) {
    const std::string tx = platform == "bk72xx" ? "P11" : "<tx pin>";
    const std::string rx = platform == "bk72xx" ? "P10" : "<rx pin>";
    sections.add("uart", {"id: mcu_uart", "tx_pin: " + tx, "rx_pin: " + rx, "baud_rate: " + number_text(config.mcu_baud)});
    sections.add("tuya", {"uart_id: mcu_uart"});
    if (config.datapoints.empty())
      notes.push_back(
          "# A Tuya MCU does the work, but there is no datapoint schema (never paired with the cloud): the datapoints it "
          "reports are in the log of the Action Smart-Home Custom Firmware / dump firmware.");
    for (const TuyaDatapoint &dp : config.datapoints)
      add_datapoint(sections, notes, dp);
  }

  const std::string module = value_of(config, "module");
  std::string ident = !config.product_key.empty() ? config.product_key : !module.empty() ? module : "device";
  std::string slug;
  for (char c : ident) {
    const char lower = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
    const bool keep = std::isalnum(static_cast<unsigned char>(lower)) != 0;
    if (keep)
      slug += lower;
    else if (!slug.empty() && slug.back() != '-')
      slug += '-';
  }
  while (!slug.empty() && slug.back() == '-')
    slug.pop_back();

  Lines out = {"# From the Tuya configuration of the original firmware (tools/tuya_profile.py --esphome).",
               "# Module " + (module.empty() ? std::string("?") : module) + ", product key " +
                   (config.product_key.empty() ? std::string("?") : config.product_key) +
                   ". Rudimentary: check every pin."};
  append(out, notes);
  append(out, {"", "esphome:", "  name: upk2esphome-" + slug, "", platform + ":", "  board: " + board});
  static const std::set<std::string> SINGLE = {"bp5758d", "status_led", "remote_receiver", "tuya"};
  for (const auto &section : sections.items) {
    out.push_back("");
    out.push_back(section.first + ":");
    if (SINGLE.count(section.first) && section.second.size() == 1) {
      for (const std::string &line : section.second.front())
        out.push_back("  " + line);
      continue;
    }
    for (const Lines &block : section.second) {
      out.push_back("  - " + block.front());
      for (size_t i = 1; i < block.size(); i++)
        out.push_back("    " + block[i]);
    }
  }
  std::string text = join(out, "\n");
  while (!text.empty() && (text.back() == '\n' || text.back() == ' '))
    text.pop_back();
  return text + "\n";
}

// --- the configuration as JSON -------------------------------------------------------------

std::string config_json(const TuyaConfig &config) {
  std::string out = "{\n";
  const auto field = [&](const std::string &key, const std::string &value, bool last = false) {
    out += "  " + json_text(key) + ": " + value + (last ? "\n" : ",\n");
  };
  field("address", number_text(config.address));
  field("user_param_key", json_text(config.user_param_key));
  field("product_key", json_text(config.product_key));
  field("firmware", json_text(config.firmware_version));
  field("schema_id", json_text(config.schema_id));
  field("schema_source", json_text(config.schema_source));
  field("category", json_text(config.category));
  field("category_name", json_text(config.category_name));
  field("product_name", json_text(config.product_name));
  field("leds", number_text(config.led_count));
  field("mcu_baud", config.mcu_baud ? number_text(config.mcu_baud) : "null");
  field("has_wifi", config.has_wifi ? "true" : "false");
  out += "  \"pins\": [";
  for (size_t i = 0; i < config.pins.size(); i++) {
    const TuyaPin &pin = config.pins[i];
    out += std::string(i ? ", " : "") + "{\"pin\": " + number_text(pin.number) + ", \"role\": " + json_text(role_name(pin.role)) +
           ", \"order\": " + number_text(pin.order) + ", \"level\": " + (pin.level < 0 ? "null" : number_text(pin.level)) +
           ", \"key\": " + json_text(pin.key) + "}";
  }
  out += "],\n  \"datapoints\": [";
  for (size_t i = 0; i < config.datapoints.size(); i++) {
    const TuyaDatapoint &dp = config.datapoints[i];
    out += std::string(i ? ", " : "") + "{\"id\": " + number_text(dp.id) + ", \"mode\": " + json_text(dp.mode) +
           ", \"type\": " + json_text(dp.type) + ", \"code\": " + json_text(dp.code) + "}";
  }
  out += "]\n}\n";
  return out;
}

}  // namespace esphome::tuya_profile
