// Runs the decisions of components/device_detect (candidates.cpp) without
// hardware, for tests/test_device_detect.py.
//
//   ./match <candidates file> <step> [<step> ...]
//
// Candidates file: one device per line, build|kind|role:pin,pin;role:pin|datapoint,datapoint[|leds]
// Steps:
//   tuya:key=value,key=value      the Tuya configuration
//   mcu:yes:20,21,22 / mcu:no     a Tuya MCU answered with these datapoints, or not
//   kind:light|socket|siren|other button:7  ir:26  colour:6:red
//   safety                        prints the pins 0..31 that may be driven / pulled up
// Prints the remaining builds after each step, "certain" when a step was.
// With MATCH_TRACE set, every device a step rules out goes to stderr with its
// reason: "out <build>: <reason>".

#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <sstream>

#include "candidates.h"

using namespace esphome::device_detect;

static std::vector<std::string> split(const std::string &text, char separator) {
  std::vector<std::string> parts;
  std::string part;
  std::istringstream stream(text);
  while (std::getline(stream, part, separator))
    parts.push_back(part);
  if (!text.empty() && text.back() == separator)
    parts.emplace_back();
  return parts;
}

static const char *const ROLES[] = {"relay", "led",   "status_led", "button", "red",   "green", "blue",
                                    "cold",  "warm",  "white",      "sel",    "cf",    "cf1",   "ir",
                                    "mic",   "power", "clock",      "buzzer", "light", "data"};
static const char *const KINDS[] = {"light", "socket", "siren", "other"};
static const char *const COLOURS[] = {"red", "green", "blue", "cold_white", "warm_white", "white", "nothing"};

template <typename T, size_t N>
static T lookup(const char *const (&names)[N], const std::string &name) {
  for (size_t i = 0; i < N; i++)
    if (name == names[i])
      return static_cast<T>(i);
  std::fprintf(stderr, "unknown name %s\n", name.c_str());
  std::exit(2);
}

int main(int argc, char **argv) {
  Candidates candidates;
  if (std::getenv("MATCH_TRACE") != nullptr)
    candidates.set_trace([](const Candidate &dropped, const std::string &reason) {
      std::fprintf(stderr, "out %s: %s\n", dropped.build.c_str(), reason.c_str());
    });
  std::ifstream file(argv[1]);
  std::string line;
  while (std::getline(file, line)) {
    const auto fields = split(line, '|');
    Candidate candidate{fields[0], fields[0], lookup<Kind>(KINDS, fields[1]), {}, {}};
    for (const auto &group : split(fields[2], ';')) {
      if (group.empty())
        continue;
      const auto role_pins = split(group, ':');
      uint8_t order = 1;
      for (const auto &pin : split(role_pins[1], ','))
        candidate.pins.push_back(Pin{uint8_t(std::atoi(pin.c_str())), lookup<Role>(ROLES, role_pins[0]), order++});
    }
    for (const auto &datapoint : split(fields[3], ','))
      if (!datapoint.empty())
        candidate.datapoints.push_back(std::atoi(datapoint.c_str()));
    if (fields.size() > 4)
      candidate.led_count = std::atoi(fields[4].c_str());
    candidates.add(candidate);
  }

  for (int i = 2; i < argc; i++) {
    const std::string step = argv[i];
    const auto parts = split(step, ':');
    bool certain = false;
    if (parts[0] == "tuya") {
      std::map<std::string, std::string> config;
      for (const auto &pair : split(step.substr(5), ','))
        if (pair.find('=') != std::string::npos)
          config[pair.substr(0, pair.find('='))] = pair.substr(pair.find('=') + 1);
      certain = candidates.apply_tuya_config(esphome::tuya_profile::parse_user_param_key(config));
    } else if (parts[0] == "mcu") {
      std::vector<uint8_t> datapoints;
      if (parts.size() > 2)
        for (const auto &datapoint : split(parts[2], ','))
          datapoints.push_back(std::atoi(datapoint.c_str()));
      certain = candidates.apply_tuya_mcu(parts[1] == "yes", datapoints);
    } else if (parts[0] == "kind") {
      candidates.apply_kind(lookup<Kind>(KINDS, parts[1]));
    } else if (parts[0] == "button") {
      candidates.apply_button(std::atoi(parts[1].c_str()));
    } else if (parts[0] == "ir") {
      candidates.apply_ir(std::atoi(parts[1].c_str()));
    } else if (parts[0] == "colour") {
      candidates.apply_colour(std::atoi(parts[1].c_str()), lookup<Colour>(COLOURS, parts[2]));
    } else if (parts[0] == "safety") {
      std::printf("drive:");
      for (int pin = 0; pin < 32; pin++)
        if (candidates.may_drive(pin))
          std::printf(" %d", pin);
      std::printf("\npull_up:");
      for (int pin = 0; pin < 32; pin++)
        if (candidates.may_pull_up(pin))
          std::printf(" %d", pin);
      std::printf("\n");
      continue;
    }
    std::printf("%s%s:", step.c_str(), certain ? " certain" : "");
    for (const Candidate *candidate : candidates.alive())
      std::printf(" %s", candidate->build.c_str());
    std::printf("\n");
  }
  return 0;
}
