#include "flash_dump.h"

#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>

#include "esphome/core/hal.h"
#include "esphome/core/log.h"

#ifdef USE_LIBRETINY
#include <Arduino.h>
#endif

namespace esphome::flash_dump {

static const char *const TAG = "flash_dump";

static const char *const PATH_READ = "/hub/flash_read";
static const char *const PATH_INFO = "/hub/flash_info";

#ifdef USE_LIBRETINY
static uint32_t flash_size() { return lt_flash_get_size(); }
static size_t flash_read(uint32_t address, uint8_t *data, size_t length) { return lt_flash_read(address, data, length); }
#else
static uint32_t flash_size() { return 0; }
static size_t flash_read(uint32_t, uint8_t *, size_t) { return 0; }
#endif

void FlashDump::setup() { this->base_->add_handler(this); }

void FlashDump::dump_config() {
  ESP_LOGCONFIG(TAG,
                "Flash download: %s%s\n"
                "  Flash: %u kB, open for %u s after it was switched on",
                PATH_READ, this->enabled_ ? " (open)" : "", unsigned(flash_size() / 1024),
                unsigned(this->timeout_ms_ / 1000));
}

void FlashDump::enable() {
  this->enabled_ = true;
  ESP_LOGW(TAG, "Flash download open for %u s: %s?offset=0&length=%u (it holds the keys of the device)",
           unsigned(this->timeout_ms_ / 1000), PATH_READ, unsigned(flash_size()));
  this->set_timeout("close", this->timeout_ms_, [this]() { this->disable(); });
}

void FlashDump::disable() {
  this->cancel_timeout("close");
  if (this->enabled_)
    ESP_LOGI(TAG, "Flash download closed");
  this->enabled_ = false;
}

bool FlashDump::canHandle(AsyncWebServerRequest *request) const {
  if (request->method() != HTTP_GET)
    return false;
  const auto &url = request->url();
  return url == PATH_READ || url == PATH_INFO;
}

// A number as written in the URL: decimal or 0x hex. False when there is none or it is not a number.
static bool parameter(AsyncWebServerRequest *request, const char *name, uint32_t &value) {
  const auto *found = request->getParam(name);
  if (found == nullptr)
    return false;
  char *end = nullptr;
  const unsigned long number = std::strtoul(found->value().c_str(), &end, 0);
  if (end == found->value().c_str() || *end != '\0')
    return false;
  value = number;
  return true;
}

void FlashDump::handleRequest(AsyncWebServerRequest *request) {
  if (!this->enabled_) {
    request->send(403, "text/plain", "Flash download is off: switch it on first (it holds the keys of the device).\n");
    return;
  }
  const uint32_t size = flash_size();
  if (request->url() == PATH_INFO) {
    char text[64];
    std::snprintf(text, sizeof(text), "size=%u\n", unsigned(size));
    request->send(200, "text/plain", text);
    return;
  }

  uint32_t offset = 0, length = size;
  const bool has_offset = parameter(request, "offset", offset);
  const bool has_length = parameter(request, "length", length);
  if (has_offset && !has_length)
    length = offset < size ? size - offset : 0;
  if (offset >= size || length == 0 || length > size - offset) {
    request->send(416, "text/plain", "Range outside the flash.\n");
    return;
  }

  ESP_LOGI(TAG, "Sending flash 0x%06X + 0x%X", unsigned(offset), unsigned(length));
  auto *response = request->beginResponse("application/octet-stream", length,
                                          [offset, length](uint8_t *buffer, size_t max_len, size_t index) -> size_t {
                                            if (index >= length)
                                              return 0;
                                            const size_t chunk = std::min<size_t>(max_len, length - index);
                                            return flash_read(offset + index, buffer, chunk) == chunk ? chunk : 0;
                                          });
  char name[48];
  std::snprintf(name, sizeof(name), "attachment; filename=\"flash_%06X_%X.bin\"", unsigned(offset), unsigned(length));
  response->addHeader("Content-Disposition", name);
  request->send(response);
}

}  // namespace esphome::flash_dump
