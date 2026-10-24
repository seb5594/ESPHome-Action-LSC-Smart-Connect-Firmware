#pragma once

#include <cstddef>
#include <cstdint>
#include <set>
#include <string>

namespace esphome::device_detect {

// The few things the detection does with the chip. On LibreTiny the real
// thing; on the host a simulation driven by files, for the tests:
//
//   DEVICE_DETECT_FLASH     flash image to read the Tuya storage from
//   DEVICE_DETECT_PINS      what the pins see, one line per pin, read again on
//                           every look:
//                             <pin> high | low | float
//                             <pin> pulse <Hz>        a pulse train
//                             <pin> cf1 <sel pin>     BL0937 CF1: pulses while
//                                                     the SEL pin is driven high
//   DEVICE_DETECT_OUTPUTS   every pin driven gets a line "<pin> <0|1>" here
//   DEVICE_DETECT_MCU_PORT  serial port (a pty) where a Tuya MCU answers
class Hardware {
 public:
  bool read_flash(uint32_t address, uint8_t *data, uint32_t length);
  uint32_t flash_size();

  // Input, pulled up or not; edges are counted from now on.
  void listen(uint8_t pin, bool pull_up);
  uint32_t edges(uint8_t pin);
  bool level(uint8_t pin);

  void drive(uint8_t pin, bool high);

  // Back to a plain input, nothing attached.
  void release(uint8_t pin);
  void release_all();

  // The UART a Tuya MCU would be on.
  bool serial_begin(uint32_t baud);
  void serial_end();
  void serial_write(const uint8_t *data, size_t length);
  int serial_read();

 protected:
  std::set<uint8_t> used_;
#ifdef USE_HOST
  std::string pin_line_(uint8_t pin);
  double pulse_rate_(uint8_t pin);
  void advance_pulses_();
  uint32_t pulses_since_[64]{};
  double pulses_[64]{};
  uint32_t edges_[64]{};
  bool last_level_[64]{};
  bool pulled_up_[64]{};
  int driven_[64]{};
  int serial_{-1};
#endif
};

}  // namespace esphome::device_detect
