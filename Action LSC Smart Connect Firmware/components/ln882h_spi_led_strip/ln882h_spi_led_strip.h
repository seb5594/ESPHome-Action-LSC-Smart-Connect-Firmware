#pragma once

#ifdef USE_LN882X

#include "esphome/components/light/addressable_light.h"
#include "esphome/components/light/channel_colors.h"
#include "esphome/components/light/light_output.h"
#include "esphome/core/color.h"
#include "esphome/core/component.h"
#include "esphome/core/helpers.h"
#include "esphome/core/version.h"

namespace esphome::ln882h_spi_led_strip {

// An addressable LED strip on the SPI0 MOSI pin of the LN882H. The SPI runs with 16 bit words, every word is one LED
// bit: the first n bits high (n depends on a 0 or a 1), the rest low. The processor writes the words, no DMA.
class LN882HSPILEDStripLightOutput final : public light::AddressableLight {
 public:
  void setup() override;
  void write_state(light::LightState *state) override;
  float get_setup_priority() const override;

  int32_t size() const override { return this->num_leds_; }
  light::LightTraits get_traits() override {
    auto traits = light::LightTraits();
    if (this->channel_colors_.has_white()) {
      traits.set_supported_color_modes({light::ColorMode::RGB_WHITE, light::ColorMode::WHITE});
    } else {
      traits.set_supported_color_modes({light::ColorMode::RGB});
    }
    return traits;
  }

  void set_pin(uint8_t pin) { this->pin_ = pin; }
  void set_num_leds(uint16_t num_leds) { this->num_leds_ = num_leds; }
  void set_channel_colors(light::ChannelColors channel_colors) { this->channel_colors_ = channel_colors; }

  /// A maximum refresh rate in µs, as some lights do not like being updated too often.
  void set_max_refresh_rate(uint32_t interval_us) { this->max_refresh_rate_ = interval_us; }

  /// How long the data line is high for a 0 and for a 1, in nanoseconds.
  void set_timings(uint16_t t0h_ns, uint16_t t1h_ns) {
    this->t0h_ns_ = t0h_ns;
    this->t1h_ns_ = t1h_ns;
  }

  void clear_effect_data() override {
    for (int i = 0; i < this->size(); i++)
      this->effect_data_[i] = 0;
  }

  void dump_config() override;

 protected:
  size_t get_buffer_size_() const { return this->num_leds_ * this->channel_colors_.bytes_per_led(); }

  uint8_t *buf_{nullptr};
  uint8_t *effect_data_{nullptr};

#if ESPHOME_VERSION_CODE >= VERSION_CODE(2026, 11, 0)
  // How ESPHome gets at the pixels above. Older versions ask for a view of every pixel instead.
  light::CorrectedBufferColorAccessor pixel_accessor_{};
#else
  light::ESPColorView get_view_internal(int32_t index) const override;
#endif

  uint8_t pin_{0};
  uint16_t num_leds_{0};
  uint16_t t0h_ns_{400};
  uint16_t t1h_ns_{800};
  light::ChannelColors channel_colors_{0, 1, 2, light::ChannelColors::NO_WHITE};

  // The words for a 0 and a 1, and the clock the SPI runs at, worked out in setup()
  uint16_t word0_{0};
  uint16_t word1_{0};
  uint32_t spi_frequency_{0};
  bool ready_{false};

  uint32_t last_refresh_{0};
  optional<uint32_t> max_refresh_rate_{};
};

}  // namespace esphome::ln882h_spi_led_strip

#endif  // USE_LN882X
