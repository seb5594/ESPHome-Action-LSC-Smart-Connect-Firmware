// Stand-in for ESPHome's hal.h in tests built with plain g++: the test brings the clock.
#pragma once

#include <cstdint>

namespace esphome {
uint32_t millis();
}  // namespace esphome
