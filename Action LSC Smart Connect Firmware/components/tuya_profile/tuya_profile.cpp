#include "tuya_profile.h"

#include "tuya_export.h"

#include <cstring>

#include "esphome/core/application.h"
#include "esphome/core/hal.h"
#include "esphome/core/log.h"
#include "esphome/core/preferences.h"

#ifdef USE_LIBRETINY
#include <Arduino.h>
#include "esphome/components/libretiny/gpio_arduino.h"
#endif
#ifdef USE_HOST
#include <cstdio>
#include <cstdlib>
#include "esphome/components/host/gpio.h"
#endif
#ifdef USE_WIFI
#include "esphome/components/wifi/wifi_component.h"
#endif

namespace esphome::tuya_profile {

static const char *const TAG = "tuya_profile";

// A pin number no chip has: LibreTiny ignores every access to it.
static const uint8_t NO_PIN = 255;

// Where ESPHome keeps the network entered in its captive portal, on a
// firmware without networks of its own (WiFiComponent::start()). The
// firmware the Action Smart-Home Custom Firmware installs reads it from there as well.
static const uint32_t SAVED_WIFI_HASH = 88491487UL;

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
  this->bind_power_supply_();
  this->hand_over_wifi_();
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
  if (this->summary_sensor_ != nullptr) {
    std::string summary;
    if (!this->config_.found) {
      summary = "no Tuya configuration";
    } else if (this->universal_active_) {
      summary = this->plan_.summary();
    } else if (!this->universal_) {
      // The dump firmware: the configuration itself, as the original firmware stored it (a text sensor holds 255
      // characters; "Log Tuya Configuration" has all of it, with the datapoints).
      summary = this->config_.user_param_key.empty()
                    ? "Tuya storage found, no user_param_key: the pins are built into the original firmware"
                    : this->config_.user_param_key.substr(0, 250);
    } else {
      summary = "Tuya configuration without pins";
    }
    this->summary_sensor_->publish_state(summary);
  }
#endif
}

void TuyaProfile::read_config_() {
  const bool wifi = this->universal_ && this->take_over_wifi_;
  const uint32_t size = flash_size();
  const uint32_t start = millis();
  this->config_ = read_tuya_config(read_flash, size, wifi ? &this->wifi_ : nullptr);
  ESP_LOGD(TAG, "Tuya storage scan of %u kB flash: %u ms, %s", unsigned(size / 1024), unsigned(millis() - start),
           this->config_.found ? "found" : "nothing found");
  for (const auto &area : this->config_.storage_areas)
    ESP_LOGD(TAG, "  storage at 0x%06X, %u data blocks%s", unsigned(area.first), unsigned(area.second),
             area.first == this->config_.address ? " (main)" : "");
  if (this->config_.found)
    ESP_LOGD(TAG, "  %u keys, user_param_key %u characters, %u pins, %u datapoints, WiFi %s",
             unsigned(this->config_.storage_names.size()), unsigned(this->config_.user_param_key.size()),
             unsigned(this->config_.pins.size()), unsigned(this->config_.datapoints.size()),
             this->config_.has_wifi ? "set up" : "never set up");
  Slots slots;
#ifdef USE_SWITCH
  slots.relays = this->relays_.size();
#endif
#ifdef USE_OUTPUT
  slots.leds = this->leds_.size();
#endif
#ifdef USE_BINARY_SENSOR
  slots.buttons = this->buttons_.size();
#endif
  slots.addressable = this->lights_.count(LightType::ADDRESSABLE) != 0;
  this->plan_ = plan_slots(this->config_, slots);
  ESP_LOGD(TAG, "Slots of this firmware: %u relays, %u LEDs, %u buttons, %s addressable strip; plan: %s",
           unsigned(slots.relays), unsigned(slots.leds), unsigned(slots.buttons), slots.addressable ? "an" : "no",
           this->plan_.active() ? this->plan_.summary().c_str() : "nothing to switch");
  for (const std::string &note : this->plan_.unsupported)
    ESP_LOGD(TAG, "  not handled: %s", note.c_str());
}

void TuyaProfile::bind_pin_(InternalGPIOPin *pin, const TuyaPin *tuya, int inverted) {
  if (pin == nullptr)
    return;
  const uint8_t number = tuya != nullptr ? tuya->number : NO_PIN;
  if (tuya != nullptr)
    ESP_LOGD(TAG, "P%u bound: %s %u (%s)%s", number, role_name(tuya->role), tuya->order, tuya->key.c_str(),
             inverted > 0 ? ", inverted" : "");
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
    const PlannedButton &button = buttons[i];
    bind_pin_(slot.pin, &button.pin, button.pin.level != 1);
    const uint8_t order = button.pin.order;
    const ButtonAction action = button.action;
    slot.entity->add_on_state_callback([this, order, action](bool pressed) {
      if (!pressed)
        return;
      if (action == ButtonAction::NEXT_EFFECT)
        this->next_effect_();
      else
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
  light::LightState *light = this->active_light_();
  if (light != nullptr)
    light->toggle().perform();
#endif
}

// The mode key of LED strips: the next effect, after the last one none.
void TuyaProfile::next_effect_() {
#ifdef USE_LIGHT
  light::LightState *light = this->active_light_();
  if (light == nullptr || light->get_effect_count() == 0)
    return;
  const uint32_t next = (light->get_current_effect_index() + 1) % (light->get_effect_count() + 1);
  light->turn_on().set_effect(next).perform();
#endif
}

#ifdef USE_LIGHT
light::LightState *TuyaProfile::active_light_() const {
  const auto found = this->lights_.find(this->plan_.light);
  return found != this->lights_.end() ? found->second.light : nullptr;
}
#endif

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

    if (active && entry.first == LightType::ADDRESSABLE && this->set_led_count_ != nullptr &&
        !this->set_led_count_(this->plan_.led_count))
      ESP_LOGE(TAG, "Not enough memory for %u LEDs", this->plan_.led_count);
#ifdef USE_LIGHT
    if (!active && slot.light != nullptr)
      switch_off_(slot.light, slot.light);
#endif
  }
}

// The supply of the LEDs (ctrl_pin): ESPHome's power_supply switches it on
// while a light is on, at the level Tuya names.
void TuyaProfile::bind_power_supply_() {
  const bool active = this->universal_active_ && !this->plan_.power.empty();
  const TuyaPin *power = active ? &this->plan_.power.front() : nullptr;
  bind_pin_(this->power_supply_pin_, power, power != nullptr ? power->level == 0 : -1);
}

// The WiFi network of the original firmware becomes ESPHome's, as if it had
// been entered in the captive portal: ESPHome connects to it, and the hotspot
// with the captive portal comes up when that fails. Only in the universal
// firmware and only while ESPHome has no network yet: one entered by hand
// stays. Neither SSID nor password reach the log.
void TuyaProfile::hand_over_wifi_() {
#ifdef USE_WIFI
  auto *wifi = wifi::global_wifi_component;
  if (!this->universal_active_ || !this->wifi_.valid() || wifi == nullptr || wifi->has_sta())
    ESP_LOGD(TAG, "WiFi of the original firmware not taken over: %s",
             !this->universal_active_ ? "the universal firmware is not active"
             : !this->take_over_wifi_ ? "switched off"
             : !this->wifi_.valid()   ? "none found"
             : wifi == nullptr        ? "no WiFi component"
                                      : "this firmware has its own network");
  if (this->universal_active_ && this->wifi_.valid() && wifi != nullptr && !wifi->has_sta()) {
    auto preference = global_preferences->make_preference<wifi::SavedWifiSettings>(SAVED_WIFI_HASH, true);
    wifi::SavedWifiSettings saved{};
    if (preference.load(&saved)) {
      ESP_LOGI(TAG, "WiFi: ESPHome has a network already, the one of the original firmware stays unused");
    } else {
      std::strncpy(saved.ssid, this->wifi_.ssid.c_str(), sizeof(saved.ssid) - 1);
      std::strncpy(saved.password, this->wifi_.password.c_str(), sizeof(saved.password) - 1);
      preference.save(&saved);
      global_preferences->sync();
      ESP_LOGI(TAG, "WiFi: the network of the original firmware taken over, the hotspot stays the fallback");
    }
    std::memset(&saved, 0, sizeof(saved));
  }
#endif
  this->wifi_.wipe();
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

static void log_text(const char *title, const std::string &text) {
  ESP_LOGI(TAG, "--- %s ---", title);
  size_t start = 0;
  while (start < text.size()) {
    size_t end = text.find('\n', start);
    if (end == std::string::npos)
      end = text.size();
    ESP_LOGI(TAG, "%s", text.substr(start, end - start).c_str());
    start = end + 1;
  }
}

void TuyaProfile::log_device_file() {
  const std::string text = device_file(this->config_);
  log_text("device file", text.empty() ? "Nothing in the pins this project has a device type for (Tuya MCU, built-in pins)." : text);
}

void TuyaProfile::log_esphome_config() { log_text("ESPHome", esphome_config(this->config_)); }

void TuyaProfile::log_config_json() { log_text("original configuration (JSON, no secrets)", config_json(this->config_)); }

// For tests only (the button of the dump firmware): reads the network of the original firmware from the flash
// again and puts SSID and password into the log. Nothing is kept, the copy is wiped right after.
void TuyaProfile::log_wifi() {
  ESP_LOGI(TAG, "WiFi credentials: reading the Tuya storage of the original firmware ...");
  TuyaWifi wifi;
  const TuyaConfig config = read_tuya_config(read_flash, flash_size(), &wifi);
  if (!config.found)
    ESP_LOGI(TAG, "WiFi: no Tuya storage in the flash");
  if (!wifi.valid()) {
    ESP_LOGI(TAG, "WiFi: no network of the original firmware found (never set up, or not in the Tuya storage)");
  } else {
    ESP_LOGW(TAG, "WiFi of the original firmware, SECRET, for tests only:");
    ESP_LOGW(TAG, "  SSID:     %s", wifi.ssid.c_str());
    ESP_LOGW(TAG, "  Password: %s", wifi.password.c_str());
  }
  wifi.wipe();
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
