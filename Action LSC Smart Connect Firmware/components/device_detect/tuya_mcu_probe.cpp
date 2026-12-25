#include "tuya_mcu_probe.h"

#include <algorithm>
#include <cstdio>
#include <string>

#include "esphome/core/hal.h"
#include "esphome/core/log.h"

namespace esphome::device_detect {

static const char *const TAG = "device_detect";

static const uint32_t BAUD_RATES[] = {9600, 115200};

static const uint8_t COMMAND_HEARTBEAT = 0x00;
static const uint8_t COMMAND_PRODUCT = 0x01;
static const uint8_t COMMAND_WORKING_MODE = 0x02;
static const uint8_t COMMAND_WIFI_STATE = 0x03;
static const uint8_t COMMAND_DATAPOINT_REPORT = 0x07;
static const uint8_t COMMAND_DATAPOINT_QUERY = 0x08;

// "Connected to the router", so the MCU starts reporting.
static const uint8_t WIFI_CONNECTED = 0x04;

static const uint32_t RESEND_MS = 1000;
static const uint8_t HEARTBEAT_TRIES = 3;
static const uint32_t STEP_TIMEOUT_MS = 1500;

// The MCU reports all datapoints one after the other, this long after the
// last one the list is complete.
static const uint32_t REPORTS_QUIET_MS = 1500;

// No frame of an MCU carries more data than this: a longer one is noise that looks like the start of a frame.
static const size_t MAX_DATA_LENGTH = 1024;

// "DP 21 enum = 2", "DP 24 string = "00f003e803e8"", "DP 64 raw = 0011"
static std::string describe_datapoint(uint8_t id, uint8_t type, const uint8_t *value, size_t length) {
  static const char *const TYPES[] = {"raw", "bool", "value", "string", "enum", "bitmap"};
  char buffer[96];
  int used = snprintf(buffer, sizeof(buffer), "%3u %-6s = ", id, type < 6 ? TYPES[type] : "?");
  uint32_t number = 0;
  for (size_t i = 0; i < length && i < 4; i++)
    number = number << 8 | value[i];
  if (type == 1 || type == 2 || type == 4 || type == 5) {
    snprintf(buffer + used, sizeof(buffer) - used, "%d", type == 2 ? static_cast<int32_t>(number) : int(number));
  } else if (type == 3) {
    snprintf(buffer + used, sizeof(buffer) - used, "\"%.*s\"", int(std::min<size_t>(length, 48)), value);
  } else {
    for (size_t i = 0; i < length && i < 24 && used < int(sizeof(buffer)) - 3; i++)
      used += snprintf(buffer + used, sizeof(buffer) - used, "%02x", value[i]);
  }
  return buffer;
}

// "55 aa 00 00 00 00 ff": a frame for the log, cut after 48 bytes.
static std::string hex_frame(const uint8_t *data, size_t length) {
  static const size_t MAX_BYTES = 48;
  std::string text;
  char byte[4];
  for (size_t i = 0; i < length && i < MAX_BYTES; i++) {
    snprintf(byte, sizeof(byte), i == 0 ? "%02x" : " %02x", data[i]);
    text += byte;
  }
  if (length > MAX_BYTES)
    text += " ... (" + std::to_string(length) + " bytes)";
  return text;
}

static const char *step_name(int step) {
  static const char *const NAMES[] = {"heartbeat", "product", "working mode", "WiFi state", "datapoints", "done"};
  return step >= 0 && step < int(sizeof(NAMES) / sizeof(NAMES[0])) ? NAMES[step] : "?";
}

void TuyaMcuProbe::start(Hardware *hardware) {
  this->hardware_ = hardware;
  this->baud_index_ = 0;
  this->answered_ = false;
  this->product_.clear();
  this->datapoints_.clear();
  this->ask_at_(BAUD_RATES[0]);
}

void TuyaMcuProbe::ask_at_(uint32_t baud_rate) {
  this->buffer_.clear();
  this->hardware_->serial_begin(baud_rate);
  ESP_LOGI(TAG, "Asking for a Tuya MCU at %u baud", unsigned(baud_rate));
  this->next_(Step::HEARTBEAT);
}

bool TuyaMcuProbe::next_baud_rate_() {
  this->hardware_->serial_end();
  if (++this->baud_index_ >= sizeof(BAUD_RATES) / sizeof(BAUD_RATES[0]))
    return false;
  this->ask_at_(BAUD_RATES[this->baud_index_]);
  return true;
}

void TuyaMcuProbe::next_(Step step) {
  ESP_LOGD(TAG, "MCU probe: %s", step_name(static_cast<int>(step)));
  this->step_ = step;
  this->step_start_ = millis();
  this->tries_ = 0;
  this->last_send_ = 0;
}

void TuyaMcuProbe::send_(uint8_t command, const std::vector<uint8_t> &data) {
  std::vector<uint8_t> frame = {
      0x55, 0xAA, 0x00, command, static_cast<uint8_t>(data.size() >> 8), static_cast<uint8_t>(data.size())};
  frame.insert(frame.end(), data.begin(), data.end());
  uint8_t sum = 0;
  for (uint8_t byte : frame)
    sum += byte;
  frame.push_back(sum);
  ESP_LOGV(TAG, "MCU <- %s", hex_frame(frame.data(), frame.size()).c_str());
  this->hardware_->serial_write(frame.data(), frame.size());
  this->last_send_ = millis();
  this->tries_++;
}

bool TuyaMcuProbe::loop() {
  if (this->step_ == Step::DONE)
    return false;

  // Collect frames.
  for (int byte = this->hardware_->serial_read(); byte >= 0; byte = this->hardware_->serial_read()) {
    this->buffer_.push_back(byte);
    if ((this->buffer_.size() == 1 && this->buffer_[0] != 0x55) ||
        (this->buffer_.size() == 2 && this->buffer_[1] != 0xAA)) {
      ESP_LOGVV(TAG, "MCU noise byte %02x", byte);
      this->buffer_.clear();
    }
    if (this->buffer_.size() < 7)
      continue;
    const size_t length = this->buffer_[4] << 8 | this->buffer_[5];
    if (length > MAX_DATA_LENGTH) {
      ESP_LOGD(TAG, "MCU frame of %u bytes is none, dropped", unsigned(length));
      this->buffer_.clear();
    }
    if (this->buffer_.size() < 7 + length)
      continue;
    uint8_t sum = 0;
    for (size_t i = 0; i < 6 + length; i++)
      sum += this->buffer_[i];
    ESP_LOGV(TAG, "MCU -> %s", hex_frame(this->buffer_.data(), this->buffer_.size()).c_str());
    if (sum != this->buffer_[6 + length])
      ESP_LOGD(TAG, "MCU frame with a wrong checksum dropped (%02x, expected %02x)", this->buffer_[6 + length], sum);
    else
      this->handle_(this->buffer_[3],
                    std::vector<uint8_t>(this->buffer_.begin() + 6, this->buffer_.begin() + 6 + length));
    this->buffer_.clear();
  }

  const uint32_t now = millis();
  switch (this->step_) {
    case Step::HEARTBEAT:
      if (this->tries_ > 0 && now - this->last_send_ < RESEND_MS)
        break;
      if (this->tries_ < HEARTBEAT_TRIES) {
        this->send_(COMMAND_HEARTBEAT);
        break;
      }

      // No answer at this baud rate, try the next one.
      ESP_LOGD(TAG, "No heartbeat answer at %u baud after %u tries", unsigned(BAUD_RATES[this->baud_index_]),
               unsigned(HEARTBEAT_TRIES));
      if (this->next_baud_rate_())
        break;
      this->next_(Step::DONE);
      return false;
    case Step::PRODUCT:
      if (this->tries_ == 0)
        this->send_(COMMAND_PRODUCT);
      else if (now - this->step_start_ > STEP_TIMEOUT_MS) {
        ESP_LOGD(TAG, "No product answer within %u ms", unsigned(STEP_TIMEOUT_MS));
        this->next_(Step::WORKING_MODE);
      }
      break;
    case Step::WORKING_MODE:
      if (this->tries_ == 0)
        this->send_(COMMAND_WORKING_MODE);
      else if (now - this->step_start_ > STEP_TIMEOUT_MS) {
        ESP_LOGD(TAG, "No working mode answer within %u ms", unsigned(STEP_TIMEOUT_MS));
        this->next_(Step::WIFI_STATE);
      }
      break;
    case Step::WIFI_STATE:
      this->send_(COMMAND_WIFI_STATE, {WIFI_CONNECTED});
      this->next_(Step::DATAPOINTS);
      break;
    case Step::DATAPOINTS:
      if (this->tries_ == 0)
        this->send_(COMMAND_DATAPOINT_QUERY);
      else if (now - this->step_start_ > REPORTS_QUIET_MS) {
        ESP_LOGD(TAG, "MCU quiet for %u ms: %u datapoints reported", unsigned(REPORTS_QUIET_MS),
                 unsigned(this->datapoints_.size()));
        this->hardware_->serial_end();
        this->next_(Step::DONE);
        return false;
      }
      break;
    case Step::DONE:
      return false;
  }
  return true;
}

void TuyaMcuProbe::handle_(uint8_t command, const std::vector<uint8_t> &data) {
  if (command == COMMAND_HEARTBEAT && this->step_ == Step::HEARTBEAT) {
    ESP_LOGI(TAG, "A Tuya MCU answered at %u baud", BAUD_RATES[this->baud_index_]);
    this->answered_ = true;
    this->next_(Step::PRODUCT);
  } else if (command == COMMAND_PRODUCT && this->step_ == Step::PRODUCT) {
    this->product_.assign(data.begin(), data.end());
    ESP_LOGI(TAG, "MCU product: %s", this->product_.c_str());
    this->next_(Step::WORKING_MODE);
  } else if (command == COMMAND_WORKING_MODE && this->step_ == Step::WORKING_MODE) {
    ESP_LOGD(TAG, "MCU working mode: %s",
             data.empty() ? "the MCU handles WiFi status and reset"
                          : ("module pins " + hex_frame(data.data(), data.size())).c_str());
    this->next_(Step::WIFI_STATE);
  } else if (command == COMMAND_DATAPOINT_REPORT && this->step_ == Step::DATAPOINTS) {
    // One or more datapoints: id, type, length (2 bytes), value. Each new one
    // starts the quiet time again, known ones don't: some MCUs repeat a
    // reading every second for good. The log gets them all: without the cloud
    // schema this is what tells which datapoints the device has.
    for (size_t i = 0; i + 4 <= data.size();) {
      const uint8_t id = data[i];
      const size_t length = data[i + 2] << 8 | data[i + 3];
      if (i + 4 + length > data.size())
        break;
      if (std::find(this->datapoints_.begin(), this->datapoints_.end(), id) == this->datapoints_.end()) {
        this->datapoints_.push_back(id);
        this->step_start_ = millis();
        ESP_LOGI(TAG, "MCU datapoint %s", describe_datapoint(id, data[i + 1], &data[i + 4], length).c_str());
      }
      i += 4 + length;
    }
  } else {
    ESP_LOGV(TAG, "MCU command %02x ignored in step %s", command, step_name(static_cast<int>(this->step_)));
  }
}

}  // namespace esphome::device_detect
