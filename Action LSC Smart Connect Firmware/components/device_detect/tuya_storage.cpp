#include "tuya_storage.h"

#include <cstring>
#include <memory>

#include "aes.h"

namespace esphome::device_detect {

static const uint8_t KEY_MASTER[16] = {'q', 'w', 'e', 'r', 't', 'y', 'u', 'i', 'o', 'p', 'a', 's', 'd', 'f', 'g', 'h'};
static const char *const KEY_PART_1 = "8710_2M";
static const char *const KEY_PART_2 = "HHRRQbyemofrtytf";

static const uint32_t MAGIC_KEY = 0x13579753;
static const uint32_t MAGIC_DATA_1 = 0x98761234;
static const uint32_t MAGIC_DATA_2 = 0x135726AB;

static const uint32_t BLOCK_SIZE = 4096;
static const uint32_t PAGE_SIZE = 128;
static const uint32_t PAGES_PER_BLOCK = BLOCK_SIZE / PAGE_SIZE - 1;

// Little endian, like the chips that wrote it.
static uint32_t read_u32(const uint8_t *data) {
  return data[0] | data[1] << 8 | data[2] << 16 | (uint32_t) data[3] << 24;
}
static uint16_t read_u16(const uint8_t *data) { return data[0] | data[1] << 8; }

static uint32_t checksum(const uint8_t *data, uint32_t length) {
  uint32_t sum = 0;
  for (uint32_t i = 0; i < length; i++)
    sum += data[i];
  return sum;
}

bool TuyaStorage::find(const FlashReader &read, uint32_t flash_size) {
  this->read_ = read;
  this->blocks_.clear();
  const Aes128Decrypt master(KEY_MASTER);

  // The key block starts a flash sector: magic, checksum of the key, key.
  uint8_t head[32];
  for (uint32_t address = 0; address + BLOCK_SIZE <= flash_size; address += BLOCK_SIZE) {
    if (!read(address, head, sizeof(head)))
      return false;
    master.decrypt(head, sizeof(head));
    if (read_u32(head) != MAGIC_KEY || read_u32(head + 4) != checksum(head + 8, 16))
      continue;

    for (int i = 0; i < 16; i++)
      this->data_key_[i] = KEY_PART_1[i & 3] + KEY_PART_2[i] + head[8 + i];
    this->address_ = address;

    // Data blocks follow for as long as they are valid.
    auto block = std::make_unique<uint8_t[]>(BLOCK_SIZE);
    uint32_t block_address = address + BLOCK_SIZE;
    while (block_address + BLOCK_SIZE <= flash_size && this->read_block_(block_address, block.get())) {
      const uint16_t id = read_u16(block.get() + 8);
      if (this->blocks_.count(id) == 0)
        this->blocks_[id] = block_address;
      block_address += BLOCK_SIZE;
    }
    this->end_ = block_address;
    if (!this->blocks_.empty())
      return true;
  }
  return false;
}

bool TuyaStorage::read_block_(uint32_t address, uint8_t *block) const {
  if (!this->read_(address, block, BLOCK_SIZE))
    return false;
  Aes128Decrypt(this->data_key_).decrypt(block, BLOCK_SIZE);
  const uint32_t magic = read_u32(block);
  return (magic == MAGIC_DATA_1 || magic == MAGIC_DATA_2) && read_u32(block + 4) == checksum(block + 8, BLOCK_SIZE - 8);
}

std::string TuyaStorage::read_value(const std::string &name) const {
  auto block = std::make_unique<uint8_t[]>(BLOCK_SIZE);

  // Find the index page of the value.
  //   block header: magic(4) checksum(4) block id(2) unknown(4) map size(1) map
  //   index page:   crc(4) length(4) block id(2) page id(1) parts(2) element(4)
  //                 name length(1) name, then per part: block id(2) first(1) last(1)
  for (const auto &entry : this->blocks_) {
    if (!this->read_block_(entry.second, block.get()))
      continue;
    const uint8_t map_size = block[14];
    for (uint32_t page = 1; page <= PAGES_PER_BLOCK; page++) {
      if (page / 8 >= map_size || !(block[15 + page / 8] & (1 << page % 8)))
        continue;
      const uint8_t *index = block.get() + page * PAGE_SIZE;
      const uint8_t name_length = index[17];
      if (name_length == 0 || 18u + name_length > PAGE_SIZE || name_length != name.size() + 1 ||
          std::memcmp(index + 18, name.c_str(), name_length) != 0)
        continue;

      const uint32_t length = read_u32(index + 4);
      const uint16_t parts = read_u16(index + 11);
      std::string parts_data(reinterpret_cast<const char *>(index + 18 + name_length),
                             std::min<uint32_t>(parts * 4, PAGE_SIZE - 18 - name_length));

      // Collect the data pages of every part.
      std::string value;
      for (uint32_t part = 0; part * 4 + 4 <= parts_data.size(); part++) {
        const uint8_t *p = reinterpret_cast<const uint8_t *>(parts_data.data()) + part * 4;
        const auto found = this->blocks_.find(read_u16(p));
        if (found == this->blocks_.end() || !this->read_block_(found->second, block.get()))
          return "";
        for (uint32_t data_page = p[2]; data_page <= p[3] && data_page <= PAGES_PER_BLOCK; data_page++)
          value.append(reinterpret_cast<const char *>(block.get() + data_page * PAGE_SIZE), PAGE_SIZE);
      }
      value.resize(std::min<size_t>(value.size(), length));
      return value.substr(0, value.find('\0'));
    }
  }
  return "";
}

std::map<std::string, std::string> TuyaStorage::parse_tuya_json(const std::string &text) {
  std::map<std::string, std::string> values;
  std::string key, token;
  int depth = 0;
  bool in_key = true;
  auto store = [&]() {
    if (depth == 1 && !key.empty())
      values[key] = token;
    key.clear();
    token.clear();
    in_key = true;
  };
  for (const char c : text) {
    if (c == '{' || c == '[') {
      depth++;
    } else if (c == '}' || c == ']') {
      if (depth == 1)
        store();
      depth--;
    } else if (depth != 1 || c == '"') {
      continue;
    } else if (c == ',') {
      store();
    } else if (c == ':' && in_key) {
      key = token;
      token.clear();
      in_key = false;
    } else {
      token += c;
    }
  }
  return values;
}

}  // namespace esphome::device_detect
