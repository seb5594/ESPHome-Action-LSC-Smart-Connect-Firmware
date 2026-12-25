#include "ln882h_spi_led_strip.h"

#ifdef USE_LN882X

#include <cstring>

#include "esphome/core/helpers.h"
#include "esphome/core/log.h"

#include "ln882h_spi_hal.h"

namespace esphome::ln882h_spi_led_strip {

static const char *const TAG = "ln882h_spi_led_strip";

// One LED bit is one SPI word of this many bits.
static const uint32_t WORD_BITS = 16;

// The length of one LED bit the SPI clock is picked for. 1.25 us is what WS2812 and SM16703 are made for, the clock
// comes from the APB clock divided by a power of two, so it is the nearest one.
static const uint32_t TARGET_BIT_NS = 1250;

// Low words after the data, so the strip latches: about 200 x 1.6 us.
static const uint32_t RESET_WORDS = 200;

void LN882HSPILEDStripLightOutput::setup() {
  const size_t buffer_size = this->get_buffer_size_();

  RAMAllocator<uint8_t> allocator;
  this->buf_ = allocator.allocate(buffer_size);
  if (this->buf_ == nullptr) {
    ESP_LOGE(TAG, "Cannot allocate LED buffer!");
    this->mark_failed();
    return;
  }
  this->effect_data_ = allocator.allocate(this->num_leds_);
  if (this->effect_data_ == nullptr) {
    ESP_LOGE(TAG, "Cannot allocate effect data!");
    this->mark_failed();
    return;
  }
  memset(this->buf_, 0, buffer_size);
  memset(this->effect_data_, 0, this->num_leds_);

  // The SPI clock: the APB clock divided by 2, 4, ... 256 (spi_baud_rate_precaler_t counts 1..8). The one that makes
  // a 16 bit word closest to TARGET_BIT_NS.
  const uint32_t apb_clock = ln882h_spi_apb_clock();
  if (apb_clock == 0) {
    ESP_LOGE(TAG, "The APB clock is unknown");
    this->mark_failed();
    return;
  }
  uint32_t best_shift = 1;
  uint32_t best_error = UINT32_MAX;
  for (uint32_t shift = 1; shift <= 8; shift++) {
    const uint64_t frequency = apb_clock >> shift;
    if (frequency == 0)
      break;
    const uint64_t word_ns = (uint64_t) WORD_BITS * 1000000000ULL / frequency;
    const uint32_t error = word_ns > TARGET_BIT_NS ? word_ns - TARGET_BIT_NS : TARGET_BIT_NS - word_ns;
    if (error < best_error) {
      best_error = error;
      best_shift = shift;
    }
  }
  this->spi_frequency_ = apb_clock >> best_shift;

  // The words: n bits high, the rest low, the high bits come first (MSB first). n from the time the line is high.
  auto high_bits = [this](uint32_t high_ns) -> uint32_t {
    uint32_t bits = (uint64_t) high_ns * this->spi_frequency_ / 1000000000ULL;
    if (((uint64_t) high_ns * this->spi_frequency_ % 1000000000ULL) >= 500000000ULL)
      bits++;
    return bits < 1 ? 1 : (bits > WORD_BITS - 1 ? WORD_BITS - 1 : bits);
  };
  const uint32_t bits0 = high_bits(this->t0h_ns_);
  uint32_t bits1 = high_bits(this->t1h_ns_);
  if (bits1 <= bits0)
    bits1 = bits0 + 1 < WORD_BITS ? bits0 + 1 : WORD_BITS - 1;
  this->word0_ = (uint16_t) (((1u << bits0) - 1u) << (WORD_BITS - bits0));
  this->word1_ = (uint16_t) (((1u << bits1) - 1u) << (WORD_BITS - bits1));

  // SPI0 MOSI on the pin, SPI0 as master with 16 bit words (ln882h_spi_hal.c)
  if (!ln882h_spi_start(this->pin_, best_shift)) {
    ESP_LOGE(TAG, "SPI0 did not start");
    this->mark_failed();
    return;
  }

#if ESPHOME_VERSION_CODE >= VERSION_CODE(2026, 11, 0)
  this->pixel_accessor_ = {this->buf_, this->effect_data_, this->channel_colors_, &this->correction_};
  this->accessor_ = &this->pixel_accessor_;
#endif

  this->ready_ = true;
}

void LN882HSPILEDStripLightOutput::write_state(light::LightState *state) {
  // Protect from refreshing too often.
  const uint32_t now = micros();
  if (this->max_refresh_rate_.has_value() && *this->max_refresh_rate_ != 0 &&
      (now - this->last_refresh_) < *this->max_refresh_rate_) {
    // Try again in the next loop iteration, so that this change won't get lost.
    this->schedule_show();
    return;
  }
  this->last_refresh_ = now;
  this->mark_shown_();

  if (!this->ready_) {
    this->status_set_warning();
    return;
  }

  ESP_LOGVV(TAG, "Writing RGB values to bus");

  const size_t buffer_size = this->get_buffer_size_();
  bool written = true;
  for (size_t i = 0; i < buffer_size && written; i++) {
    const uint8_t value = this->buf_[i];
    for (int bit = 7; bit >= 0 && written; bit--)
      written = ln882h_spi_write_word((value & (1 << bit)) ? this->word1_ : this->word0_);
  }
  for (uint32_t i = 0; i < RESET_WORDS && written; i++)
    written = ln882h_spi_write_word(0);
  if (written)
    written = ln882h_spi_wait_idle();

  if (written) {
    this->status_clear_warning();
  } else {
    ESP_LOGW(TAG, "The SPI did not take the data");
    this->status_set_warning();
  }
}

#if ESPHOME_VERSION_CODE < VERSION_CODE(2026, 11, 0)
light::ESPColorView LN882HSPILEDStripLightOutput::get_view_internal(int32_t index) const {
  const light::ChannelColors &colors = this->channel_colors_;
  uint8_t *led = this->buf_ + (index * colors.bytes_per_led());
  return {led + colors.r,
          led + colors.g,
          led + colors.b,
          colors.has_white() ? led + colors.w : nullptr,
          &this->effect_data_[index],
          &this->correction_};
}
#endif

void LN882HSPILEDStripLightOutput::dump_config() {
  ESP_LOGCONFIG(TAG,
                "LN882H SPI LED Strip:\n"
                "  Pin: P%u (SPI0 MOSI)",
                this->pin_);
  char channel_colors[5];
  ESP_LOGCONFIG(TAG,
                "  Channel colors: %s\n"
                "  Number of LEDs: %u\n"
                "  SPI clock: %" PRIu32 " Hz, 16 bit words (a 0 is 0x%04X, a 1 is 0x%04X)\n"
                "  Max refresh rate: %" PRIu32,
                this->channel_colors_.to_string(channel_colors), this->num_leds_, this->spi_frequency_, this->word0_,
                this->word1_, this->max_refresh_rate_.value_or(0));
}

float LN882HSPILEDStripLightOutput::get_setup_priority() const { return setup_priority::HARDWARE; }

}  // namespace esphome::ln882h_spi_led_strip

#endif  // USE_LN882X
