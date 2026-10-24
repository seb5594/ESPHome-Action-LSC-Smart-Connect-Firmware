#pragma once

#include <cstdint>
#include <functional>
#include <map>
#include <string>

namespace esphome::device_detect {

// Reads what the original Tuya firmware left in the flash: its encrypted
// key-value storage, and in it the device configuration "user_param_key",
// e.g. {Jsonver:1.1.8,module:CB2S,rl1_pin:8,led1_pin:6,bt1_pin:7,...}.
//
// The storage format is the one bk7231tools and OpenBeken read
// (github.com/tuya-cloudcutter/bk7231tools, analysis/kvstorage.py):
//   - a key block: magic, checksum and a 16 byte key, AES encrypted with a
//     fixed master key,
//   - 4 kB data blocks, AES encrypted with a key made of that key and two
//     fixed parts, each with a map of index pages (name, length, where the
//     value is) and data pages of 128 bytes.
//
// Only the configuration is read, never the keys or IDs of the Tuya cloud.
class TuyaStorage {
 public:
  // Reads `length` bytes at `address` of the flash.
  using FlashReader = std::function<bool(uint32_t address, uint8_t *data, uint32_t length)>;

  // Looks for the storage in the whole flash. False when there is none.
  bool find(const FlashReader &read, uint32_t flash_size);

  // A value of the storage, empty when it is missing.
  std::string read_value(const std::string &name) const;

  uint32_t address() const { return this->address_; }

  // The Tuya flavour of JSON: no quotes, flat. {a:1,b:CB2S} -> a=1, b=CB2S
  static std::map<std::string, std::string> parse_tuya_json(const std::string &text);

 protected:
  bool read_block_(uint32_t address, uint8_t *block) const;

  FlashReader read_;
  uint32_t address_{0};
  uint32_t end_{0};
  uint8_t data_key_[16]{};

  // Block ID -> flash address. The first block with an ID wins, later ones
  // are swap copies.
  std::map<uint16_t, uint32_t> blocks_;
};

}  // namespace esphome::device_detect
