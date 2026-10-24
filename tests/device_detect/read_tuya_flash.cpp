// Reads the Tuya configuration out of a flash image with the code of
// components/device_detect, prints it as key=value lines.
//
//   g++ -std=c++17 -I<component> read_tuya_flash.cpp <component>/aes.cpp <component>/tuya_storage.cpp
//   ./a.out flash.bin

#include <cstdio>
#include <vector>

#include "tuya_storage.h"

using esphome::device_detect::TuyaStorage;

int main(int argc, char **argv) {
  if (argc != 2) {
    std::fprintf(stderr, "usage: %s <flash image>\n", argv[0]);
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

  TuyaStorage storage;
  auto read = [&](uint32_t address, uint8_t *data, uint32_t length) {
    if (address + length > flash.size())
      return false;
    std::copy(flash.begin() + address, flash.begin() + address + length, data);
    return true;
  };
  if (!storage.find(read, flash.size())) {
    std::printf("no storage\n");
    return 1;
  }
  std::printf("address=0x%X\n", storage.address());
  for (const auto &entry : TuyaStorage::parse_tuya_json(storage.read_value("user_param_key")))
    std::printf("%s=%s\n", entry.first.c_str(), entry.second.c_str());
  return 0;
}
