#pragma once

#include "esphome/core/component.h"

#include <array>
#include <cstdint>
#include <functional>
#include <string>
#include <vector>

#include "screen_mapper.h"

namespace esphome::hdmi_screen_receiver {

/// The picture of an Eurodomest HDMI Sync Box, as its ESP32 sends it to the
/// WiFi module (CBU, BK7231N): 16 x 16 colour cells, 768 bytes, over SPI on
/// P14 (clock), P15 (chip select), P16 (data from the ESP32). The module is
/// the SPI slave, one chip select is one picture. See hdmi_screen_receiver.md.
///
/// Receiving runs in the SPI interrupt, into one of two buffers; loop() hands
/// every complete picture to the callbacks. Nothing happens while stopped.
class HdmiScreenReceiver : public Component {
 public:
  void setup() override;
  void loop() override;
  void dump_config() override;
  void on_shutdown() override { this->stop(); }
  float get_setup_priority() const override { return setup_priority::DATA; }

  /// SPI mode 0..3 (clock polarity * 2 + phase). The original firmware: 2.
  void set_spi_mode(uint8_t mode) { this->spi_mode_ = mode; }

  void start();
  void stop();
  bool is_running() const { return this->running_; }

  /// Called with every complete picture (FRAME_SIZE bytes, valid during the call).
  void add_on_frame_callback(std::function<void(const uint8_t *)> &&callback) {
    this->on_frame_.push_back(std::move(callback));
  }

  /// Complete pictures and pictures thrown away (wrong length, FIFO overrun) so far.
  uint32_t frames() const { return this->frames_; }
  uint32_t rejected() const { return this->rejected_; }

  /// What the input does, e.g. "25 pictures/s" or "no picture", for the log and Home Assistant.
  std::string status();

  // From the SPI interrupt.
  void handle_interrupt_();

 protected:
  void configure_spi_(bool enable);

  uint8_t spi_mode_{2};
  bool running_{false};

  // The interrupt writes buffers_[writing_]. A complete picture becomes
  // `ready_` and the interrupt moves on to the other buffer, unless loop()
  // has not taken the last one yet: then the new picture is dropped.
  std::array<std::array<uint8_t, FRAME_SIZE>, 2> buffers_{};
  volatile uint8_t writing_{0};
  volatile uint8_t ready_{0};
  volatile bool frame_ready_{false};
  volatile uint16_t length_{0};
  volatile bool overrun_{false};
  volatile uint16_t interrupts_since_loop_{0};
  volatile bool runaway_{false};

  volatile uint32_t frames_{0};
  volatile uint32_t rejected_{0};
  uint32_t status_frames_{0};
  uint32_t status_time_{0};

  std::vector<std::function<void(const uint8_t *)>> on_frame_;
};

}  // namespace esphome::hdmi_screen_receiver
