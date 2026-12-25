#pragma once

#include "esphome/core/component.h"

#include <array>
#include <cstdint>
#include <functional>
#include <string>
#include <vector>

namespace esphome::tv_zone_receiver {

/// The nine colour zones of an HDMI Sync Box (lib/light/tv_backlight/zone_sender.yaml), read from
/// the UDP packets of ESPHome's packet transport, and the box that sends them.
///
/// A box is recognised by what it sends: a packet with sensors called tv_zone_left_bottom ... It
/// needs no name entered. Without a choice the first box heard is followed, with a choice (the
/// device name of a box) only that one. The packets are not encrypted (the sender sets no key).
class TvZoneReceiver : public Component {
 public:
  static constexpr size_t POSITIONS = 3;  // left, centre, right
  static constexpr size_t PARTS = 3;      // bottom, middle, top
  static constexpr size_t MAX_BOXES = 8;

  void dump_config() override;

  /// A packet of the UDP component.
  void handle(const std::vector<uint8_t> &data);

  /// The device name of the box to follow, empty = the first one heard.
  void set_choice(const std::string &name);

  /// Forget the boxes heard so far (the listener starts again).
  void reset();

  /// The box that is followed, empty while none was heard.
  const std::string &active() const { return this->active_(); }

  /// "name" or "name (a, b)" with all boxes found for display, empty while none was heard.
  std::string summary() const;

  /// Colour 0xRRGGBB of a zone, position 0 left, 1 centre, 2 right, part 0 bottom, 1 middle, 2 top.
  uint32_t zone(size_t position, size_t part) const { return this->zones_[position * PARTS + part]; }

  void add_on_zones(std::function<void()> &&callback) { this->on_zones_.push_back(std::move(callback)); }
  void add_on_boxes(std::function<void()> &&callback) { this->on_boxes_.push_back(std::move(callback)); }

 protected:
  const std::string &active_() const;

  std::string choice_;
  std::string first_;
  std::vector<std::string> boxes_;
  std::array<uint32_t, POSITIONS * PARTS> zones_{};
  std::vector<std::function<void()>> on_zones_;
  std::vector<std::function<void()>> on_boxes_;
};

}  // namespace esphome::tv_zone_receiver
