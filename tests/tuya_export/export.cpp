// Reads the Tuya configuration out of a flash image with the code of components/tuya_profile and prints what the
// firmware writes out of it (tuya_export.h): the device file, the ESPHome configuration and the JSON, each after a
// line "=== <name> ===". tests/test_tuya_export.py compares them with tools/tuya_profile.py.
//
//   g++ -std=c++17 -I<include dir> export.cpp <tuya_profile>/*.cpp ...
//   ./a.out flash.bin

#include <algorithm>
#include <cstdio>
#include <string>
#include <vector>

#include "esphome/components/tuya_profile/tuya_config.h"
#include "esphome/components/tuya_profile/tuya_export.h"

using namespace esphome::tuya_profile;

int main(int argc, char **argv) {
  if (argc < 2)
    return 2;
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
  if (!config.found)
    return 1;
  std::printf("=== device file ===\n%s", device_file(config).c_str());
  std::printf("=== esphome ===\n%s", esphome_config(config).c_str());
  std::printf("=== json ===\n%s", config_json(config).c_str());
  return 0;
}
