#include "tv_zone_receiver.h"

#include "esphome/core/log.h"

#include <algorithm>
#include <cmath>
#include <cstring>

namespace esphome::tv_zone_receiver {

static const char *const TAG = "tv_zone_receiver";

// The layout of a packet of ESPHome's packet transport (packet_transport.cpp), little-endian:
//   magic 0x4553 (2), name length (1), name, padding to 4 bytes, then entries:
//   DATA_KEY (1), SENSOR_KEY (2): float (4), name length (1), name, BINARY_SENSOR_KEY (3): value (1),
//   name length (1), name, PING_KEY (4): code (4), ROLLING_CODE_KEY (5): code (8).
static constexpr uint8_t MAGIC_0 = 0x53, MAGIC_1 = 0x45;
static constexpr uint8_t DATA_KEY = 1, SENSOR_KEY = 2, BINARY_SENSOR_KEY = 3, PING_KEY = 4, ROLLING_CODE_KEY = 5;

static const char *const ZONE_IDS[TvZoneReceiver::POSITIONS * TvZoneReceiver::PARTS] = {
    "tv_zone_left_bottom",   "tv_zone_left_middle",   "tv_zone_left_top",
    "tv_zone_centre_bottom", "tv_zone_centre_middle", "tv_zone_centre_top",
    "tv_zone_right_bottom",  "tv_zone_right_middle",  "tv_zone_right_top"};

void TvZoneReceiver::dump_config() {
  ESP_LOGCONFIG(TAG, "TV zone receiver:");
  ESP_LOGCONFIG(TAG, "  Box: %s", this->choice_.empty() ? "the first one heard" : this->choice_.c_str());
}

const std::string &TvZoneReceiver::active_() const {
  static const std::string none;
  if (!this->choice_.empty()) {
    const bool heard = std::find(this->boxes_.begin(), this->boxes_.end(), this->choice_) != this->boxes_.end();
    return heard ? this->choice_ : none;
  }
  return this->first_;
}

void TvZoneReceiver::set_choice(const std::string &name) {
  if (name == this->choice_)
    return;
  this->choice_ = name;
  for (auto &callback : this->on_boxes_)
    callback();
  for (auto &callback : this->on_zones_)
    callback();
}

void TvZoneReceiver::reset() {
  this->first_.clear();
  this->boxes_.clear();
  this->zones_.fill(0);
  for (auto &callback : this->on_boxes_)
    callback();
  for (auto &callback : this->on_zones_)
    callback();
}

std::string TvZoneReceiver::summary() const {
  const std::string &active = this->active_();
  if (active.empty())
    return "";
  if (this->boxes_.size() < 2)
    return active;
  std::string text = active + " (";
  for (size_t i = 0; i < this->boxes_.size(); i++) {
    if (i > 0)
      text += ", ";
    text += this->boxes_[i];
  }
  return text + ")";
}

void TvZoneReceiver::handle(const std::vector<uint8_t> &data) {
  const size_t size = data.size();
  if (size < 4 || data[0] != MAGIC_0 || data[1] != MAGIC_1)
    return;
  const size_t name_length = data[2];
  if (3 + name_length > size)
    return;
  const std::string name(reinterpret_cast<const char *>(&data[3]), name_length);

  std::array<int64_t, POSITIONS * PARTS> values;
  values.fill(-1);
  bool is_box = false;
  size_t position = (3 + name_length + 3) & ~static_cast<size_t>(3);
  while (position < size) {
    const uint8_t key = data[position++];
    if (key == 0 || key == DATA_KEY) {
      continue;
    } else if (key == SENSOR_KEY) {
      if (position + 5 > size)
        break;
      uint32_t bits = data[position] | (data[position + 1] << 8) | (data[position + 2] << 16) |
                      (static_cast<uint32_t>(data[position + 3]) << 24);
      position += 4;
      const size_t length = data[position++];
      if (position + length > size)
        break;
      for (size_t i = 0; i < values.size(); i++) {
        if (strlen(ZONE_IDS[i]) == length && memcmp(ZONE_IDS[i], &data[position], length) == 0) {
          float colour;
          memcpy(&colour, &bits, sizeof colour);
          values[i] = std::isnan(colour) || colour < 0 ? 0 : static_cast<uint32_t>(colour) & 0xFFFFFF;
          is_box = true;
        }
      }
      position += length;
    } else if (key == BINARY_SENSOR_KEY) {
      if (position + 2 > size)
        break;
      position += 1;
      const size_t length = data[position++];
      position += length;
    } else if (key == PING_KEY) {
      position += 4;
    } else if (key == ROLLING_CODE_KEY) {
      position += 8;
    } else {
      break;  // encrypted, or not a packet of ours
    }
  }
  if (!is_box)
    return;

  if (std::find(this->boxes_.begin(), this->boxes_.end(), name) == this->boxes_.end()) {
    if (this->boxes_.size() >= MAX_BOXES)
      return;
    this->boxes_.push_back(name);
    if (this->first_.empty())
      this->first_ = name;
    ESP_LOGI(TAG, "HDMI Sync Box found: %s", name.c_str());
    for (auto &callback : this->on_boxes_)
      callback();
  }
  if (name != this->active_())
    return;

  bool changed = false;
  for (size_t i = 0; i < values.size(); i++) {
    if (values[i] >= 0 && this->zones_[i] != static_cast<uint32_t>(values[i])) {
      this->zones_[i] = static_cast<uint32_t>(values[i]);
      changed = true;
    }
  }
  if (changed)
    for (auto &callback : this->on_zones_)
      callback();
}

}  // namespace esphome::tv_zone_receiver
