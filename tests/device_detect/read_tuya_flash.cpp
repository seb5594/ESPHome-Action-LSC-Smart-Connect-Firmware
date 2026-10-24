// Reads the Tuya configuration out of a flash image with the code of
// components/tuya_profile and prints what the firmware would log, then the
// slot plan of the universal firmware and the parsed user_param_key.
//
//   g++ -std=c++17 -I<include dir> read_tuya_flash.cpp <tuya_profile>/*.cpp ...
//   ./a.out flash.bin [relay slots] [led slots] [button slots]

#include <cstdio>
#include <cstdlib>
#include <vector>

#include "esphome/components/tuya_profile/tuya_config.h"

using namespace esphome::tuya_profile;

int main(int argc, char **argv) {
  if (argc < 2) {
    std::fprintf(stderr, "usage: %s <flash image> [relay slots] [led slots] [button slots]\n", argv[0]);
    return 2;
  }
  FILE *file = std::fopen(argv[1], "rb");
  if (file == nullptr)
    return 2;
  std::vector<uint8_t> flash;
  int c;
  while ((c = std::fgetc(file)) != EOF)
    flash.push_back(c);
  std::fclose(file);

  auto read = [&](uint32_t address, uint8_t *data, uint32_t length) {
    if (address + length > flash.size())
      return false;
    std::copy(flash.begin() + address, flash.begin() + address + length, data);
    return true;
  };
  const TuyaConfig config = read_tuya_config(read, flash.size());
  for (const std::string &line : describe(config))
    std::printf("log: %s\n", line.c_str());

  const size_t relays = argc > 2 ? std::atoi(argv[2]) : 4, leds = argc > 3 ? std::atoi(argv[3]) : 4,
               buttons = argc > 4 ? std::atoi(argv[4]) : 4;
  const SlotPlan plan = plan_slots(config, relays, leds, buttons);
  std::printf("plan: %s | active=%d light=%s\n", plan.summary().c_str(), plan.active(), light_type_name(plan.light));
  auto slots = [](const char *name, const std::vector<TuyaPin> &pins) {
    for (const TuyaPin &pin : pins)
      std::printf("slot: %s %u -> P%u level %d\n", name, pin.order, pin.number, pin.level);
  };
  slots("relay", plan.relays);
  slots("led", plan.leds);
  slots("button", plan.buttons);
  slots("status", plan.status_leds);
  slots("energy", plan.energy);
  for (const auto &entry : plan.light_pins)
    std::printf("slot: light %s -> P%u\n", role_name(entry.first), entry.second.number);
  for (const std::string &note : plan.unsupported)
    std::printf("unsupported: %s\n", note.c_str());
  for (const auto &entry : config.values)
    std::printf("%s=%s\n", entry.first.c_str(), entry.second.c_str());
  return config.found ? 0 : 1;
}
