#include "hardware.h"

#include "esphome/core/hal.h"
#include "esphome/core/log.h"

#ifdef USE_LIBRETINY
#include <Arduino.h>
#endif

#ifdef USE_HOST
#include <fcntl.h>
#include <termios.h>
#include <unistd.h>

#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <sstream>
#endif

namespace esphome::device_detect {

static const char *const TAG = "device_detect";

#ifdef USE_LIBRETINY

// Interrupts count the edges, fast enough for the kHz of an energy meter.
static const uint8_t MAX_PINS = 64;
static volatile uint32_t edge_counters[MAX_PINS];

static void count_edge(void *counter) { (*static_cast<volatile uint32_t *>(counter))++; }

bool Hardware::read_flash(uint32_t address, uint8_t *data, uint32_t length) {
  return lt_flash_read(address, data, length) == length;
}

uint32_t Hardware::flash_size() { return lt_flash_get_size(); }

void Hardware::listen(uint8_t pin, bool pull_up) {
  if (pin >= MAX_PINS)
    return;
  pinMode(pin, pull_up ? INPUT_PULLUP : INPUT);
  edge_counters[pin] = 0;
  attachInterruptParam(pin, count_edge, CHANGE, (void *) &edge_counters[pin]);
  this->used_.insert(pin);
}

uint32_t Hardware::edges(uint8_t pin) { return pin < MAX_PINS ? edge_counters[pin] : 0; }

bool Hardware::level(uint8_t pin) { return digitalRead(pin) == HIGH; }

void Hardware::drive(uint8_t pin, bool high) {
  ESP_LOGD(TAG, "P%u -> %s", pin, high ? "high" : "low");
  pinMode(pin, OUTPUT);
  digitalWrite(pin, high ? HIGH : LOW);
  this->used_.insert(pin);
}

void Hardware::release(uint8_t pin) {
  detachInterrupt(pin);
  pinMode(pin, INPUT);
  this->used_.erase(pin);
}

void Hardware::release_all() {
  while (!this->used_.empty())
    this->release(*this->used_.begin());
}

#ifdef USE_DEVICE_DETECT_TUYA_MCU

// UART1 (P10/P11 on the Beken chips), where every Tuya MCU of this project
// sits. Only built for chips that have such a device.
bool Hardware::serial_begin(uint32_t baud) {
  Serial1.begin(baud);
  return true;
}

void Hardware::serial_end() { Serial1.end(); }

void Hardware::serial_write(const uint8_t *data, size_t length) { Serial1.write(data, length); }

int Hardware::serial_read() { return Serial1.available() > 0 ? Serial1.read() : -1; }

#else

bool Hardware::serial_begin(uint32_t baud) { return false; }
void Hardware::serial_end() {}
void Hardware::serial_write(const uint8_t *data, size_t length) {}
int Hardware::serial_read() { return -1; }

#endif  // USE_DEVICE_DETECT_TUYA_MCU

#endif  // USE_LIBRETINY

#ifdef USE_HOST

bool Hardware::read_flash(uint32_t address, uint8_t *data, uint32_t length) {
  const char *path = std::getenv("DEVICE_DETECT_FLASH");
  FILE *file = path == nullptr ? nullptr : std::fopen(path, "rb");
  if (file == nullptr)
    return false;
  const bool read = std::fseek(file, address, SEEK_SET) == 0 && std::fread(data, 1, length, file) == length;
  std::fclose(file);
  return read;
}

uint32_t Hardware::flash_size() {
  const char *path = std::getenv("DEVICE_DETECT_FLASH");
  FILE *file = path == nullptr ? nullptr : std::fopen(path, "rb");
  if (file == nullptr)
    return 0;
  std::fseek(file, 0, SEEK_END);
  const long size = std::ftell(file);
  std::fclose(file);
  return size;
}

std::string Hardware::pin_line_(uint8_t pin) {
  const char *path = std::getenv("DEVICE_DETECT_PINS");
  if (path == nullptr)
    return "";
  std::ifstream file(path);
  std::string line;
  while (std::getline(file, line)) {
    std::istringstream words(line);
    int number;
    std::string rest;
    if (words >> number && number == pin && std::getline(words >> std::ws, rest))
      return rest;
  }
  return "";
}

void Hardware::listen(uint8_t pin, bool pull_up) {
  if (pin >= 64)
    return;
  this->pulled_up_[pin] = pull_up;
  this->driven_[pin] = 0;
  this->pulses_since_[pin] = millis();
  this->pulses_[pin] = 0;
  this->edges_[pin] = 0;
  this->last_level_[pin] = this->level(pin);
  this->used_.insert(pin);
}

// Edges per second of a simulated pulse train right now, 0 for none.
double Hardware::pulse_rate_(uint8_t pin) {
  std::istringstream words(this->pin_line_(pin));
  std::string kind;
  words >> kind;
  double hz = 0;
  if (kind == "pulse") {
    words >> hz;
  } else if (kind == "cf1") {
    int sel;
    words >> sel;
    hz = sel >= 0 && sel < 64 && this->driven_[sel] == 2 ? 500 : 0;
  }
  return 2 * hz;
}

// Adds the edges of the pulse trains up to now, at their current rates:
// called before a pin changes, which may change a rate.
void Hardware::advance_pulses_() {
  const uint32_t now = millis();
  for (uint8_t pin : this->used_) {
    if (pin >= 64)
      continue;
    this->pulses_[pin] += this->pulse_rate_(pin) * (now - this->pulses_since_[pin]) / 1000.0;
    this->pulses_since_[pin] = now;
  }
}

// Pulse trains add their edges, a level the file switches counts once per
// change seen.
uint32_t Hardware::edges(uint8_t pin) {
  if (pin >= 64)
    return 0;
  this->advance_pulses_();
  const bool now = this->level(pin);
  if (now != this->last_level_[pin] && this->pulse_rate_(pin) == 0)
    this->edges_[pin]++;
  this->last_level_[pin] = now;
  return this->edges_[pin] + static_cast<uint32_t>(this->pulses_[pin]);
}

bool Hardware::level(uint8_t pin) {
  if (pin < 64 && this->driven_[pin] != 0)
    return this->driven_[pin] == 2;
  std::istringstream words(this->pin_line_(pin));
  std::string kind;
  words >> kind;
  if (kind == "high")
    return true;
  if (kind == "low")
    return false;

  // Floating, pulse trains and unknown pins: the pull-up decides, without it
  // noise does.
  return (pin < 64 && this->pulled_up_[pin]) || (std::rand() & 1);
}

void Hardware::drive(uint8_t pin, bool high) {
  ESP_LOGD(TAG, "P%u -> %s", pin, high ? "high" : "low");
  this->advance_pulses_();
  if (pin < 64)
    this->driven_[pin] = high ? 2 : 1;
  const char *path = std::getenv("DEVICE_DETECT_OUTPUTS");
  if (path != nullptr) {
    std::ofstream file(path, std::ios::app);
    file << int(pin) << " " << (high ? 1 : 0) << "\n";
  }
  this->used_.insert(pin);
}

void Hardware::release(uint8_t pin) {
  if (pin < 64) {
    this->driven_[pin] = 0;
    this->pulled_up_[pin] = false;
  }
  this->used_.erase(pin);
}

void Hardware::release_all() {
  while (!this->used_.empty())
    this->release(*this->used_.begin());
}

bool Hardware::serial_begin(uint32_t baud) {
  const char *path = std::getenv("DEVICE_DETECT_MCU_PORT");
  if (path == nullptr)
    return false;
  this->serial_ = ::open(path, O_RDWR | O_NOCTTY | O_NONBLOCK);
  if (this->serial_ < 0)
    return false;
  termios options{};
  tcgetattr(this->serial_, &options);
  cfmakeraw(&options);
  cfsetspeed(&options, baud == 115200 ? B115200 : B9600);
  tcsetattr(this->serial_, TCSANOW, &options);
  return true;
}

void Hardware::serial_end() {
  if (this->serial_ >= 0)
    ::close(this->serial_);
  this->serial_ = -1;
}

void Hardware::serial_write(const uint8_t *data, size_t length) {
  if (this->serial_ >= 0 && ::write(this->serial_, data, length) < 0)
    ESP_LOGW(TAG, "Writing to the MCU port failed");
}

int Hardware::serial_read() {
  uint8_t byte;
  return this->serial_ >= 0 && ::read(this->serial_, &byte, 1) == 1 ? byte : -1;
}

#endif  // USE_HOST

}  // namespace esphome::device_detect
