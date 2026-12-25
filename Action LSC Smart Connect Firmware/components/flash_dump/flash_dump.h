#pragma once

#include "esphome/components/web_server_base/web_server_base.h"
#include "esphome/core/component.h"

namespace esphome::flash_dump {

// Serves the flash of the chip over the web server of the device:
//
//   /hub/flash_info                        size of the flash as text
//   /hub/flash_read?offset=0&length=4096   bytes of the flash (numbers decimal or 0x hex), the whole flash without
//                                          parameters
//
// The paths are those of the kickstart firmware of LibreTiny, tools/tuya_profile.py reads from them as it is.
// The flash holds secrets of the device (keys, the WiFi network of the original firmware), so the download is off
// until enable() is called and closes by itself after the timeout.
class FlashDump : public Component, public AsyncWebHandler {
 public:
  void set_web_server_base(web_server_base::WebServerBase *base) { this->base_ = base; }
  void set_open_time(uint32_t timeout_ms) { this->timeout_ms_ = timeout_ms; }

  void setup() override;
  void dump_config() override;
  float get_setup_priority() const override { return setup_priority::LATE; }

  void enable();
  void disable();
  bool enabled() const { return this->enabled_; }

  bool canHandle(AsyncWebServerRequest *request) const override;
  void handleRequest(AsyncWebServerRequest *request) override;

 protected:
  web_server_base::WebServerBase *base_{nullptr};
  uint32_t timeout_ms_{600000};
  bool enabled_{false};
};

}  // namespace esphome::flash_dump
