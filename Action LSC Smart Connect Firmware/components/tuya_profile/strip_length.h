#pragma once

#include <cstddef>
#include <cstdint>
#include <cstring>

#include "esphome/core/helpers.h"

namespace esphome::tuya_profile {

// Gives an addressable strip `leds` LEDs before it starts. `led_bytes` and `dma_bytes`: what its buffers take for them.
//
// Since 2026.12 ESPHome reserves the buffers of a strip when the firmware is built, for the `num_leds` of the YAML. The
// universal firmware learns the number of LEDs on the device, so it brings buffers of that size along: only setting the
// number would let the strip write past the reserved ones. Without memory for them the strip stays as the YAML has it.
template<typename Strip> bool set_strip_length(Strip *strip, uint16_t leds, size_t led_bytes, size_t dma_bytes) {
  RAMAllocator<uint8_t> allocator;
  uint8_t *led_data = allocator.allocate(led_bytes);
  uint8_t *dma_data = allocator.allocate(dma_bytes);
  if (led_data == nullptr || dma_data == nullptr) {
    if (led_data != nullptr)
      allocator.deallocate(led_data, led_bytes);
    if (dma_data != nullptr)
      allocator.deallocate(dma_data, dma_bytes);
    return false;
  }
  std::memset(led_data, 0, led_bytes);
  std::memset(dma_data, 0, dma_bytes);
  strip->set_num_leds(leds);  // first: the strip divides the buffer by it
  strip->set_buffers(led_data, dma_data);
  return true;
}

}  // namespace esphome::tuya_profile
