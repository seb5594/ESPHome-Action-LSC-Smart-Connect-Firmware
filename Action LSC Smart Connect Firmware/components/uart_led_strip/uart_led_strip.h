#pragma once

#ifdef USE_BK72XX

#include "esphome/components/light/addressable_light.h"
#include "esphome/components/light/channel_colors.h"
#include "esphome/components/uart/uart.h"
#include "esphome/core/component.h"
#include "esphome/core/hal.h"
#include "esphome/core/version.h"

namespace esphome::uart_led_strip {

class UARTLEDStripLightOutput : public light::AddressableLight, public uart::UARTDevice {
 public:
  void setup() override;
  void write_state(light::LightState *state) override;
  void dump_config() override;
  float get_setup_priority() const override { return setup_priority::HARDWARE; }

  int32_t size() const override { return this->num_leds_; }
  light::LightTraits get_traits() override;

  void set_num_leds(uint16_t num_leds) { this->num_leds_ = num_leds; }
  void set_channel_colors(light::ChannelColors channel_colors) { this->channel_colors_ = channel_colors; }
  void set_inhibit_pin(GPIOPin *pin) { this->inhibit_pin_ = pin; }

  void clear_effect_data() override {
    for (int32_t i = 0; i < this->size(); i++)
      this->effect_data_[i] = 0;
  }

 protected:
  size_t buffer_size_() const { return this->num_leds_ * this->channel_colors_.bytes_per_led(); }
  void set_inhibited_(bool inhibited);

  uint16_t num_leds_{0};
  light::ChannelColors channel_colors_{0, 1, 2, light::ChannelColors::NO_WHITE};
  GPIOPin *inhibit_pin_{nullptr};
  bool inhibited_{false};

  // Colours as the effects and the light state set them, one byte per channel.
  uint8_t *pixels_{nullptr};
  uint8_t *effect_data_{nullptr};

#if ESPHOME_VERSION_CODE >= VERSION_CODE(2026, 11, 0)
  // How ESPHome gets at the pixels above. Older versions ask for a view of every pixel instead.
  light::CorrectedBufferColorAccessor pixel_accessor_{};
#else
  light::ESPColorView get_view_internal(int32_t index) const override;
#endif

  // What goes out of the UART: one byte per colour bit.
  uint8_t *frame_{nullptr};
};

}  // namespace esphome::uart_led_strip

#endif  // USE_BK72XX
