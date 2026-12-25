// Runs components/tuya_profile/strip_length.h against a strip that writes its whole length, for
// tests/test_strip_length.py (built with the address sanitizer: a buffer that is too small aborts the program).
//
//   ./strip_length <leds> <allocations that succeed>
//
// Prints: set=<0|1> leds=<n> in_use=<blocks still allocated>

#include <cstdio>
#include <cstdlib>

#include "strip_length.h"

namespace esphome {
int allocations_left = 0;
int allocations_in_use = 0;
}  // namespace esphome

static constexpr size_t LED_BYTES = 3;
static constexpr size_t DMA_BYTES_PER_LED = 12;

// Reserved for one LED when the firmware is built, like the strip of the universal firmware.
static uint8_t reserved_leds[LED_BYTES];
static uint8_t reserved_dma[DMA_BYTES_PER_LED];

struct Strip {
  uint16_t leds{1};
  uint8_t *led_data{reserved_leds};
  uint8_t *dma_data{reserved_dma};

  void set_num_leds(uint16_t value) { this->leds = value; }
  void set_buffers(uint8_t *led, uint8_t *dma) {
    this->led_data = led;
    this->dma_data = dma;
  }
  void write_all() {
    for (size_t i = 0; i < this->leds * LED_BYTES; i++)
      this->led_data[i] = 0xFF;
    for (size_t i = 0; i < this->leds * DMA_BYTES_PER_LED; i++)
      this->dma_data[i] = 0xFF;
  }
};

int main(int argc, char **argv) {
  if (argc != 3)
    return 2;
  const auto leds = static_cast<uint16_t>(std::atoi(argv[1]));
  esphome::allocations_left = std::atoi(argv[2]);

  static Strip strip;
  const bool set = esphome::tuya_profile::set_strip_length(&strip, leds, leds * LED_BYTES, leds * DMA_BYTES_PER_LED);
  if (set && (strip.led_data[leds * LED_BYTES - 1] != 0 || strip.dma_data[leds * DMA_BYTES_PER_LED - 1] != 0))
    return 3;  // the LEDs would light up at random
  strip.write_all();
  std::printf("set=%d leds=%u in_use=%d\n", set, strip.leds, esphome::allocations_in_use);
  return 0;
}
