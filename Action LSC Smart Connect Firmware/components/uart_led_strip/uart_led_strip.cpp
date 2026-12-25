#include "uart_led_strip.h"

#ifdef USE_BK72XX

#include "esphome/core/helpers.h"
#include "esphome/core/log.h"

#include <FreeRTOS.h>
#include <task.h>

namespace esphome::uart_led_strip {

static const char *const TAG = "uart_led_strip";

// One UART frame per LED bit: start bit, 6 data bits (LSB first), stop bit,
// 8 slots of 154 ns = 1.23 us. The inverter turns every low slot into a high
// one, so the start bit becomes the rising edge of the LED bit:
//
//   bit 1: 0x20 = 0b100000  start + 5 data bits low   -> 923 ns high, 308 ns low
//   bit 0: 0x3E = 0b111110  start + 1 data bit low    -> 308 ns high, 923 ns low
//
// The idle UART line is high, so the inverted data line rests low, which is
// what the strip expects between two frames. Same values as the original
// firmware of the HDMI Sync Box.
static const uint8_t LED_BIT_ONE = 0x20;
static const uint8_t LED_BIT_ZERO = 0x3E;
static const size_t UART_BYTES_PER_COLOR_BYTE = 8;

void UARTLEDStripLightOutput::setup() {
  // Keep the strip away from the line until the first frame is ready.
  if (this->inhibit_pin_ != nullptr) {
    this->inhibit_pin_->setup();
    this->set_inhibited_(true);
  }

  RAMAllocator<uint8_t> allocator;
  this->pixels_ = allocator.allocate(this->buffer_size_());
  this->effect_data_ = allocator.allocate(this->num_leds_);
  this->frame_ = allocator.allocate(this->buffer_size_() * UART_BYTES_PER_COLOR_BYTE);
  if (this->pixels_ == nullptr || this->effect_data_ == nullptr || this->frame_ == nullptr) {
    ESP_LOGE(TAG, "Not enough memory for %u LEDs", this->num_leds_);
    this->mark_failed();
    return;
  }
  memset(this->pixels_, 0, this->buffer_size_());
  memset(this->effect_data_, 0, this->num_leds_);

#if ESPHOME_VERSION_CODE >= VERSION_CODE(2026, 11, 0)
  this->pixel_accessor_ = {this->pixels_, this->effect_data_, this->channel_colors_, &this->correction_};
  this->accessor_ = &this->pixel_accessor_;
#endif
}

light::LightTraits UARTLEDStripLightOutput::get_traits() {
  auto traits = light::LightTraits();
  if (this->channel_colors_.has_white()) {
    traits.set_supported_color_modes({light::ColorMode::RGB_WHITE, light::ColorMode::WHITE});
  } else {
    traits.set_supported_color_modes({light::ColorMode::RGB});
  }
  return traits;
}

void UARTLEDStripLightOutput::write_state(light::LightState *state) {
  this->mark_shown_();

  bool dark = true;
  uint8_t *out = this->frame_;
  for (size_t i = 0; i < this->buffer_size_(); i++) {
    const uint8_t value = this->pixels_[i];
    dark &= value == 0;
    for (uint8_t mask = 0x80; mask != 0; mask >>= 1)
      *out++ = (value & mask) ? LED_BIT_ONE : LED_BIT_ZERO;
  }

  if (!dark)
    this->set_inhibited_(false);

  // The UART FIFO is short: a gap of more than ~50 us while it is refilled
  // latches the strip in the middle of the frame. No other task may take the
  // CPU until the last byte is in the FIFO, interrupts still run.
  vTaskSuspendAll();
  this->write_array(this->frame_, out - this->frame_);
  xTaskResumeAll();

  // A dark strip stays dark without data. Close the gate only after the last
  // bit has left the UART, or the end of the frame would be cut off.
  if (dark && this->inhibit_pin_ != nullptr) {
    this->flush();
    this->set_inhibited_(true);
  }
}

void UARTLEDStripLightOutput::set_inhibited_(bool inhibited) {
  if (this->inhibit_pin_ == nullptr || inhibited == this->inhibited_)
    return;
  this->inhibit_pin_->digital_write(inhibited);
  this->inhibited_ = inhibited;
}

#if ESPHOME_VERSION_CODE < VERSION_CODE(2026, 11, 0)
light::ESPColorView UARTLEDStripLightOutput::get_view_internal(int32_t index) const {
  const light::ChannelColors &colors = this->channel_colors_;
  uint8_t *led = this->pixels_ + (index * colors.bytes_per_led());
  return {led + colors.r,
          led + colors.g,
          led + colors.b,
          colors.has_white() ? led + colors.w : nullptr,
          &this->effect_data_[index],
          &this->correction_};
}
#endif

void UARTLEDStripLightOutput::dump_config() {
  char channel_colors[5];
  ESP_LOGCONFIG(TAG,
                "UART LED Strip:\n"
                "  Number of LEDs: %u\n"
                "  Channel colors: %s",
                this->num_leds_, this->channel_colors_.to_string(channel_colors));
  LOG_PIN("  Inhibit Pin: ", this->inhibit_pin_);
}

}  // namespace esphome::uart_led_strip

#endif  // USE_BK72XX
