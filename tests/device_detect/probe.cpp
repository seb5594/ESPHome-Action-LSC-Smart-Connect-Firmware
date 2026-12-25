// Runs the Tuya MCU probe of components/device_detect (tuya_mcu_probe.cpp) against an MCU in memory, for
// tests/test_device_detect.py. The clock is simulated, one run takes no time.
//
//   probe <baud> <fault>
//
//   baud    the MCU answers at this speed, 0 = there is none
//   fault   none | noise (every baud rate starts with a frame header that announces 64 kB) |
//           chatty (one datapoint is reported again and again, once per second)
//
// Prints "answered=<0|1> product=<text> datapoints=<n,n,...> ms=<duration>".

#include <cstdio>
#include <cstdlib>
#include <deque>
#include <string>
#include <vector>

#include "esphome/core/hal.h"
#include "tuya_mcu_probe.h"

static uint32_t now_ms = 1;
uint32_t esphome::millis() { return now_ms; }

// --- the MCU ---------------------------------------------------------------------------------------------------

static uint32_t mcu_baud = 0;
static std::string fault;
static uint32_t port_baud = 0;
static std::deque<uint8_t> to_module;
static bool reporting = false;
static uint32_t next_report = 0;

static void answer(uint8_t command, const std::string &data) {
  std::string frame = {'\x55', '\xAA', '\x03', char(command), char(data.size() >> 8), char(data.size())};
  frame += data;
  uint8_t sum = 0;
  for (char byte : frame)
    sum += uint8_t(byte);
  frame += char(sum);
  to_module.insert(to_module.end(), frame.begin(), frame.end());
}

static void report(uint8_t datapoint) { answer(0x07, std::string{char(datapoint), '\x01', '\x00', '\x01', '\x01'}); }

static void mcu_receive(uint8_t command) {
  if (command == 0x00)
    answer(command, std::string{'\x01'});
  if (command == 0x01)
    answer(command, "{\"p\":\"test\",\"v\":\"1.0.0\"}");
  if (command == 0x02)
    answer(command, "");
  if (command == 0x08) {
    report(20);
    report(21);
    reporting = true;
    next_report = now_ms + 1000;
  }
}

namespace esphome::device_detect {

bool Hardware::serial_begin(uint32_t baud) {
  port_baud = baud;
  to_module.clear();
  if (fault == "noise")
    for (uint8_t byte : {0x55, 0xAA, 0x03, 0x07, 0xFF, 0xFF, 0x00})
      to_module.push_back(byte);
  return true;
}
void Hardware::serial_end() { port_baud = 0; }
void Hardware::serial_write(const uint8_t *data, size_t length) {
  if (length >= 7 && port_baud == mcu_baud)
    mcu_receive(data[3]);
}
int Hardware::serial_read() {
  if (to_module.empty())
    return -1;
  const uint8_t byte = to_module.front();
  to_module.pop_front();
  return byte;
}

}  // namespace esphome::device_detect

int main(int argc, char **argv) {
  mcu_baud = std::atoi(argv[1]);
  fault = argv[2];

  esphome::device_detect::Hardware hardware;
  esphome::device_detect::TuyaMcuProbe probe;
  probe.start(&hardware);
  while (probe.loop() && now_ms < 60000) {
    now_ms += 10;
    if (reporting && fault == "chatty" && now_ms >= next_report) {
      report(20);
      next_report = now_ms + 1000;
    }
  }
  std::string datapoints;
  for (uint8_t datapoint : probe.datapoints())
    datapoints += (datapoints.empty() ? "" : ",") + std::to_string(datapoint);
  std::printf("answered=%d product=%s datapoints=%s ms=%u\n", probe.answered(), probe.product().c_str(),
              datapoints.c_str(), unsigned(now_ms));
}
