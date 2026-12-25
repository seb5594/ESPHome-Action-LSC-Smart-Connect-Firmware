#pragma once

#include <cstdint>
#include <functional>
#include <map>
#include <memory>
#include <string>
#include <vector>

namespace esphome::tuya_profile {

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
// A flash can hold more than one such storage. A Tuya T1 (BK7238) has a
// protected one with the factory data only (gw_bi, gw_wsm: the identity of the
// device) at 0x1E4000, and the one with the configuration, the device info and
// the schema at 0x1F5000, both with the same key. A value is looked up in the
// storages from the last in the flash to the first, the main one before the
// protected one.
//
// Only the configuration is read, never the keys or IDs of the Tuya cloud.
class TuyaStorage {
 public:
  // Reads `length` bytes at `address` of the flash.
  using FlashReader = std::function<bool(uint32_t address, uint8_t *data, uint32_t length)>;

  // Looks for the storages in the whole flash. False when there is none.
  bool find(const FlashReader &read, uint32_t flash_size);

  // A value of the storages, empty when it is missing.
  std::string read_value(const std::string &name) const;

  // The names of all values (keys of the storage, never their contents), sorted.
  std::vector<std::string> names() const;

  // Where the main storage (the last one in the flash) starts.
  uint32_t address() const { return this->address_; }

  // Every storage found: where it starts and how many data blocks it has.
  std::vector<std::pair<uint32_t, size_t>> areas() const;

  // The Tuya flavour of JSON: no quotes, flat. {a:1,b:CB2S} -> a=1, b=CB2S
  static std::map<std::string, std::string> parse_tuya_json(const std::string &text);

 protected:
  // Where a value is, from its index page: its length and its parts, 4 bytes
  // each (block ID, first page, last page).
  struct Value {
    uint16_t index_block;
    uint32_t length;
    std::string parts;
  };

  struct Store {
    uint32_t address{0};
    uint8_t data_key[16]{};

    // Block ID -> flash address. The first block with an ID wins, later ones
    // are swap copies.
    std::map<uint16_t, uint32_t> blocks;

    // Every value of the storage by name. Built while the blocks are checked,
    // so each block is decrypted once for all lookups, not once per lookup.
    std::map<std::string, Value> values;
  };

  bool read_block_(const Store &store, uint32_t address, uint8_t *block) const;
  void index_block_(Store &store, uint16_t id, const uint8_t *block) const;
  const uint8_t *cached_block_(const Store &store, uint16_t id) const;
  std::string read_value_(const Store &store, const std::string &name) const;

  FlashReader read_;
  uint32_t address_{0};
  std::vector<Store> stores_;

  // The last data block read: the values of a device mostly share one.
  mutable const Store *cached_store_{nullptr};
  mutable uint16_t cached_id_{0};
  mutable std::unique_ptr<uint8_t[]> cache_;
};

}  // namespace esphome::tuya_profile
