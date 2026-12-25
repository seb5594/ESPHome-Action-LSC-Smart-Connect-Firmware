#pragma once

#include <cstdint>
#include <string>
#include <vector>

#include "hardware.h"

namespace esphome::device_detect {

// Asks whether a Tuya MCU sits on the UART, with the start-up talk of every
// Tuya module (see esphome/components/tuya/tuya.cpp):
//
//   heartbeat -> product info -> working mode -> WiFi state -> all datapoints
//
// first at 9600 baud, then at 115200. Frames: 55 AA <version> <command>
// <length, 2 bytes> <data> <sum of all bytes>. Nothing is ever set, only asked.
class TuyaMcuProbe {
 public:
  void start(Hardware *hardware);

  // Call often; false once finished.
  bool loop();

  bool answered() const { return this->answered_; }
  const std::string &product() const { return this->product_; }
  const std::vector<uint8_t> &datapoints() const { return this->datapoints_; }

 protected:
  enum class Step : uint8_t { HEARTBEAT, PRODUCT, WORKING_MODE, WIFI_STATE, DATAPOINTS, DONE };

  void send_(uint8_t command, const std::vector<uint8_t> &data = {});
  void next_(Step step);
  void handle_(uint8_t command, const std::vector<uint8_t> &data);
  void ask_at_(uint32_t baud_rate);
  bool next_baud_rate_();

  Hardware *hardware_{nullptr};
  Step step_{Step::DONE};
  size_t baud_index_{0};
  uint32_t step_start_{0};
  uint32_t last_send_{0};
  uint8_t tries_{0};
  std::vector<uint8_t> buffer_;

  bool answered_{false};
  std::string product_;
  std::vector<uint8_t> datapoints_;
};

}  // namespace esphome::device_detect
