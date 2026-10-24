#include "tuya_profile.h"

#include "esphome/core/application.h"
#include "esphome/core/hal.h"
#include "esphome/core/log.h"

#ifdef USE_LIBRETINY
#include <Arduino.h>
#include "esphome/components/libretiny/gpio_arduino.h"
#endif
#ifdef USE_HOST
#include <cstdio>
#include <cstdlib>
#include "esphome/components/host/gpio.h"
#endif

namespace esphome::tuya_profile {

static const char *const TAG = "tuya_profile";

// A pin number no chip has: LibreTiny ignores every access to it.
static const uint8_t NO_PIN = 255;

// --- the flash ---------------------------------------------------------------------

#ifdef USE_LIBRETINY
static bool read_flash(uint32_t address, uint8_t *data, uint32_t length) {
  return lt_flash_read(address, data, length) == length;
}
static uint32_t flash_size() { return lt_flash_get_size(); }
#endif

// The host build reads a flash image instead, for the tests.
#ifdef USE_HOST
static bool read_flash(uint32_t address, uint8_t *data, uint32_t length) {
  const char *path = std::getenv("TUYA_PROFILE_FLASH");
  FILE *file = path == nullptr ? nullptr : std::fopen(path, "rb");
  if (file == nullptr)
    return false;
  const bool read = std::fseek(file, address, SEEK_SET) == 0 && std::fread(data, 1, length, file) == length;
  std::fclose(file);
  return read;
}
static uint32_t flash_size() {
  const char *path = std::getenv("TUYA_PROFILE_FLASH");
  FILE *file = path == nullptr ? nullptr : std::fopen(path, "rb");
  if (file == nullptr)
    return 0;
  std::fseek(file, 0, SEEK_END);
  const long size = std::ftell(file);
  std::fclose(file);
  return size;
}
#endif

// --- set up ----------------------------------------------------------------------------

void TuyaProfile::setup() {
  this->read_config_();
  this->universal_active_ = this->universal_ && this->plan_.active();
  if (this->universal_active_)
    ESP_LOGI(TAG, "Universal firmware: %s", this->plan_.summary().c_str());
  this->bind_relays_and_leds_();
  this->bind_buttons_();
  this->bind_energy_();
  this->bind_lights_();
  this->status_led_bound_ =
      this->status_led_pin_ != nullptr && this->universal_active_ && !this->plan_.status_leds.empty();
  if (this->status_led_bound_) {
    bind_pin_(this->status_led_pin_, &this->plan_.status_leds.front(), this->plan_.status_leds.front().level == 0);
    this->status_led_pin_->setup();
    this->status_led_pin_->digital_write(false);
  } else {
    bind_pin_(this->status_led_pin_, nullptr, -1);
  }

#ifdef USE_TEXT_SENSOR
  if (this->summary_sensor_ != nullptr)
    this->summary_sensor_->publish_state(!this->config_.found      ? "no Tuya configuration"
                                         : this->universal_active_ ? this->plan_.summary()
                                                                   : "Tuya configuration without pins");
#endif
}

void TuyaProfile::read_config_() {
  this->config_ = read_tuya_config(read_flash, flash_size());
  size_t relays = 0, leds = 0, buttons = 0;
#ifdef USE_SWITCH
  relays = this->relays_.size();
#endif
#ifdef USE_OUTPUT
  leds = this->leds_.size();
#endif
#ifdef USE_BINARY_SENSOR
  buttons = this->buttons_.size();
#endif
  this->plan_ = plan_slots(this->config_, relays, leds, buttons);
}

void TuyaProfile::bind_pin_(InternalGPIOPin *pin, const TuyaPin *tuya, int inverted) {
  if (pin == nullptr)
    return;
  const uint8_t number = tuya != nullptr ? tuya->number : NO_PIN;
#ifdef USE_LIBRETINY
  auto *arduino = static_cast<libretiny::ArduinoInternalGPIOPin *>(pin);
  arduino->set_pin(number);
  if (inverted >= 0)
    arduino->set_inverted(inverted);
#endif
#ifdef USE_HOST
  auto *host = static_cast<host::HostGPIOPin *>(pin);
  host->set_pin(number);
  if (inverted >= 0)
    host->set_inverted(inverted);
#endif
}

void TuyaProfile::switch_off_(Component *component, EntityBase *entity) {
  if (component != nullptr)
    component->disable_loop();
  if (entity != nullptr)
    entity->set_internal(true);
}

void TuyaProfile::bind_relays_and_leds_() {
#ifdef USE_SWITCH
  const auto &relays = this->plan_.relays;
  for (size_t i = 0; i < this->relays_.size(); i++) {
    auto &slot = this->relays_[i];
    if (this->universal_active_ && i < relays.size()) {
      bind_pin_(slot.pin, &relays[i], relays[i].level == 0);
    } else {
      bind_pin_(slot.pin, nullptr, -1);
      switch_off_(slot.component, slot.entity);
    }
  }
#endif
#ifdef USE_OUTPUT
  const auto &leds = this->plan_.leds;
  for (size_t i = 0; i < this->leds_.size(); i++) {
    auto &slot = this->leds_[i];
    if (this->universal_active_ && i < leds.size()) {
      bind_pin_(slot.pin, &leds[i], leds[i].level == 0);
    } else {
      bind_pin_(slot.pin, nullptr, -1);
      switch_off_(slot.component, nullptr);
    }
  }
#endif
#if defined(USE_SWITCH) && defined(USE_OUTPUT)
  if (!this->universal_active_)
    return;

  // The LEDs follow their relay: LED 1 relay 1, ... One LED for several
  // relays shows whether any is on.
  const size_t relay_count = std::min(this->relays_.size(), this->plan_.relays.size());
  const size_t led_count = std::min(this->leds_.size(), this->plan_.leds.size());
  for (size_t i = 0; i < relay_count; i++) {
    this->relays_[i].entity->add_on_state_callback([this, i, relay_count, led_count](bool state) {
      if (led_count == 1 && relay_count > 1) {
        bool any = false;
        for (size_t r = 0; r < relay_count; r++)
          any = any || this->relays_[r].entity->state;
        this->leds_[0].entity->set_state(any);
      } else if (i < led_count) {
        this->leds_[i].entity->set_state(state);
      }
    });
  }
#endif
}

void TuyaProfile::bind_buttons_() {
#ifdef USE_BINARY_SENSOR
  const auto &buttons = this->plan_.buttons;
  for (size_t i = 0; i < this->buttons_.size(); i++) {
    auto &slot = this->buttons_[i];
    if (!this->universal_active_ || i >= buttons.size()) {
      bind_pin_(slot.pin, nullptr, -1);
      switch_off_(slot.component, slot.entity);
      continue;
    }

    // Buttons pull to ground unless Tuya says they are active high.
    bind_pin_(slot.pin, &buttons[i], buttons[i].level != 1);
    const uint8_t order = buttons[i].order;
    slot.entity->add_on_state_callback([this, order](bool pressed) {
      if (pressed)
        this->press_(order);
    });
  }
#endif
}

// Button `order` switches relay `order`; 0 (and buttons without a relay of
// their own) all relays, or the light.
void TuyaProfile::press_(uint8_t order) {
#ifdef USE_SWITCH
  const size_t relays = std::min(this->relays_.size(), this->plan_.relays.size());
  if (order >= 1 && order <= relays) {
    this->relays_[order - 1].entity->toggle();
    return;
  }
  if (relays > 0) {
    bool any = false;
    for (size_t i = 0; i < relays; i++)
      any = any || this->relays_[i].entity->state;
    for (size_t i = 0; i < relays; i++)
      any ? this->relays_[i].entity->turn_off() : this->relays_[i].entity->turn_on();
    return;
  }
#endif
#ifdef USE_LIGHT
  const auto found = this->lights_.find(this->plan_.light);
  if (found != this->lights_.end() && found->second.light != nullptr)
    found->second.light->toggle().perform();
#endif
}

void TuyaProfile::bind_energy_() {
  const auto &energy = this->plan_.energy;
  const bool active = this->universal_active_ && !energy.empty() && this->energy_.meter != nullptr;

  // The levels of the BL0937 pins stay as the YAML has them: the project's
  // calibration of LSC plugs, more reliable than Tuya's sel_pin_lv.
  bind_pin_(this->energy_.cf, active ? &energy[0] : nullptr, -1);
  bind_pin_(this->energy_.cf1, active ? &energy[1] : nullptr, -1);
  bind_pin_(this->energy_.sel, active && energy.size() > 2 ? &energy[2] : nullptr, -1);
  if (!active) {
    switch_off_(this->energy_.meter, nullptr);
    for (EntityBase *sensor : this->energy_sensors_)
      switch_off_(nullptr, sensor);
  }
}

void TuyaProfile::bind_lights_() {
  for (auto &entry : this->lights_) {
    LightSlot &slot = entry.second;
    const bool active = this->universal_active_ && entry.first == this->plan_.light;
    for (LightOutput &output : slot.outputs) {
      const auto pin = this->plan_.light_pins.find(output.role);
      bind_pin_(output.pin, active && pin != this->plan_.light_pins.end() ? &pin->second : nullptr, -1);
      if (!active)
        switch_off_(output.component, nullptr);
    }
#ifdef USE_LIGHT
    if (!active && slot.light != nullptr)
      switch_off_(slot.light, slot.light);
#endif
  }
}

// The status LED like ESPHome's: fast blinking on an error, a short flash
// every 1.5 s on a warning (no WiFi, no Home Assistant yet), off otherwise.
void TuyaProfile::loop() {
  if (!this->status_led_bound_) {
    this->disable_loop();
    return;
  }
  const uint32_t state = App.get_app_state();
  const uint32_t now = millis();
  bool on = false;
  if (state & STATUS_LED_ERROR)
    on = now % 250u < 150u;
  else if (state & STATUS_LED_WARNING)
    on = now % 1500u < 250u;
  if (on != this->status_led_on_) {
    this->status_led_pin_->digital_write(on);
    this->status_led_on_ = on;
  }
}

// --- the log --------------------------------------------------------------------------

void TuyaProfile::log_config() {
  for (const std::string &line : describe(this->config_))
    ESP_LOGI(TAG, "%s", line.c_str());
  ESP_LOGI(TAG, "Universal firmware: %s",
           this->universal_active_ ? this->plan_.summary().c_str()
           : this->universal_      ? "not active, nothing to switch"
                                   : "off");
  for (const std::string &note : this->plan_.unsupported)
    ESP_LOGI(TAG, "  not handled: %s", note.c_str());
}

void TuyaProfile::dump_config() {
  ESP_LOGCONFIG(TAG, "Tuya profile:");
  for (const std::string &line : describe(this->config_))
    ESP_LOGCONFIG(TAG, "  %s", line.c_str());
  ESP_LOGCONFIG(TAG, "  Universal firmware: %s",
                this->universal_active_ ? this->plan_.summary().c_str() : "not active");
  for (const std::string &note : this->plan_.unsupported)
    ESP_LOGCONFIG(TAG, "    not handled: %s", note.c_str());
}

}  // namespace esphome::tuya_profile
