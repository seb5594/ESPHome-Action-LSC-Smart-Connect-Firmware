#include "tuya_storage.h"

#include <algorithm>
#include <cstring>
#include <memory>
#include <set>

#include "aes.h"

namespace esphome::tuya_profile {

static const uint8_t KEY_MASTER[16] = {'q', 'w', 'e', 'r', 't', 'y', 'u', 'i', 'o', 'p', 'a', 's', 'd', 'f', 'g', 'h'};
static const char *const KEY_PART_1 = "8710_2M";
static const char *const KEY_PART_2 = "HHRRQbyemofrtytf";

static const uint32_t MAGIC_KEY = 0x13579753;
static const uint32_t MAGIC_DATA_1 = 0x98761234;
static const uint32_t MAGIC_DATA_2 = 0x135726AB;

static const uint32_t BLOCK_SIZE = 4096;
// Not PAGE_SIZE: musl defines that as a macro.
static const uint32_t STORAGE_PAGE_SIZE = 128;
static const uint32_t PAGES_PER_BLOCK = BLOCK_SIZE / STORAGE_PAGE_SIZE - 1;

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
  this->stores_.clear();
  this->address_ = 0;
  this->cached_store_ = nullptr;
  const Aes128Decrypt master(KEY_MASTER);

  // A key block starts a flash sector: magic, checksum of the key, key. Every one that has data blocks after it is
  // a storage; the search goes on behind its last block, there can be another one.
  auto block = std::make_unique<uint8_t[]>(BLOCK_SIZE);
  uint8_t head[32];
  uint32_t address = 0;
  while (address + BLOCK_SIZE <= flash_size) {
    if (!read(address, head, sizeof(head)))
      return !this->stores_.empty();
    master.decrypt(head, sizeof(head));
    if (read_u32(head) == MAGIC_KEY && read_u32(head + 4) == checksum(head + 8, 16)) {
      Store store;
      store.address = address;
      for (int i = 0; i < 16; i++)
        store.data_key[i] = KEY_PART_1[i & 3] + KEY_PART_2[i] + head[8 + i];

      // Data blocks follow for as long as they are valid.
      uint32_t block_address = address + BLOCK_SIZE;
      while (block_address + BLOCK_SIZE <= flash_size && this->read_block_(store, block_address, block.get())) {
        const uint16_t id = read_u16(block.get() + 8);
        if (store.blocks.count(id) == 0) {
          store.blocks[id] = block_address;
          this->index_block_(store, id, block.get());
        }
        block_address += BLOCK_SIZE;
      }
      if (!store.blocks.empty()) {
        this->address_ = address;  // the last one found is the main one
        this->stores_.push_back(std::move(store));
        address = block_address;
        continue;
      }
    }
    address += BLOCK_SIZE;
  }
  return !this->stores_.empty();
}

std::vector<std::pair<uint32_t, size_t>> TuyaStorage::areas() const {
  std::vector<std::pair<uint32_t, size_t>> areas;
  for (const Store &store : this->stores_)
    areas.emplace_back(store.address, store.blocks.size());
  return areas;
}

bool TuyaStorage::read_block_(const Store &store, uint32_t address, uint8_t *block) const {
  if (!this->read_(address, block, BLOCK_SIZE))
    return false;
  Aes128Decrypt(store.data_key).decrypt(block, BLOCK_SIZE);
  const uint32_t magic = read_u32(block);
  return (magic == MAGIC_DATA_1 || magic == MAGIC_DATA_2) && read_u32(block + 4) == checksum(block + 8, BLOCK_SIZE - 8);
}

std::string TuyaStorage::read_value(const std::string &name) const {
  // The main storage first, the protected one has the factory copies of a few values.
  for (auto store = this->stores_.rbegin(); store != this->stores_.rend(); ++store) {
    const std::string value = this->read_value_(*store, name);
    if (!value.empty())
      return value;
  }
  return "";
}

// The index pages of a block, after its header:
//   block header: magic(4) checksum(4) block id(2) unknown(4) map size(1) map
//   index page:   crc(4) length(4) block id(2) page id(1) parts(2) element(4)
//                 name length(1) name with its 0, then per part: block id(2) first(1) last(1)
// A name in two blocks counts in the one with the lower ID, as a lookup in block order would find it.
void TuyaStorage::index_block_(Store &store, uint16_t id, const uint8_t *block) const {
  const uint8_t map_size = block[14];
  for (uint32_t page = 1; page <= PAGES_PER_BLOCK; page++) {
    if (page / 8 >= map_size || !(block[15 + page / 8] & (1 << page % 8)))
      continue;
    const uint8_t *index = block + page * STORAGE_PAGE_SIZE;
    const uint8_t name_length = index[17];
    if (name_length < 2 || 18u + name_length > STORAGE_PAGE_SIZE || index[18 + name_length - 1] != '\0')
      continue;  // not an index page
    const std::string name(reinterpret_cast<const char *>(index + 18), name_length - 1);
    const auto known = store.values.find(name);
    if (known != store.values.end() && known->second.index_block <= id)
      continue;
    const uint16_t parts = read_u16(index + 11);
    store.values[name] = Value{id, read_u32(index + 4),
                               std::string(reinterpret_cast<const char *>(index + 18 + name_length),
                                           std::min<uint32_t>(parts * 4, STORAGE_PAGE_SIZE - 18 - name_length))};
  }
}

const uint8_t *TuyaStorage::cached_block_(const Store &store, uint16_t id) const {
  if (this->cached_store_ == &store && this->cached_id_ == id)
    return this->cache_.get();
  const auto found = store.blocks.find(id);
  if (found == store.blocks.end())
    return nullptr;
  if (!this->cache_)
    this->cache_ = std::make_unique<uint8_t[]>(BLOCK_SIZE);
  this->cached_store_ = nullptr;
  if (!this->read_block_(store, found->second, this->cache_.get()))
    return nullptr;
  this->cached_store_ = &store;
  this->cached_id_ = id;
  return this->cache_.get();
}

std::string TuyaStorage::read_value_(const Store &store, const std::string &name) const {
  const auto found = store.values.find(name);
  if (found == store.values.end())
    return "";
  const Value &entry = found->second;

  // Collect the data pages of every part.
  std::string value;
  for (size_t part = 0; part * 4 + 4 <= entry.parts.size(); part++) {
    const uint8_t *p = reinterpret_cast<const uint8_t *>(entry.parts.data()) + part * 4;
    const uint8_t *block = this->cached_block_(store, read_u16(p));
    if (block == nullptr)
      return "";
    for (uint32_t data_page = p[2]; data_page <= p[3] && data_page <= PAGES_PER_BLOCK; data_page++)
      value.append(reinterpret_cast<const char *>(block + data_page * STORAGE_PAGE_SIZE), STORAGE_PAGE_SIZE);
  }
  value.resize(std::min<size_t>(value.size(), entry.length));
  return value.substr(0, value.find('\0'));
}

std::vector<std::string> TuyaStorage::names() const {
  std::set<std::string> names;
  for (const Store &store : this->stores_)
    for (const auto &entry : store.values)
      if (entry.first.find_first_not_of("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.-") ==
          std::string::npos)
        names.insert(entry.first);
  return std::vector<std::string>(names.begin(), names.end());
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

}  // namespace esphome::tuya_profile
