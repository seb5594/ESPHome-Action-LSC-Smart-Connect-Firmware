#pragma once

#include <map>
#include <string>
#include <vector>

#include "esphome/core/component.h"
#include "esphome/core/defines.h"
#include "esphome/core/gpio.h"

#ifdef USE_SWITCH
#include "esphome/components/switch/switch.h"
#endif
#ifdef USE_BINARY_SENSOR
#include "esphome/components/binary_sensor/binary_sensor.h"
#endif
#ifdef USE_OUTPUT
#include "esphome/components/output/binary_output.h"
#endif
#ifdef USE_LIGHT
#include "esphome/components/light/light_state.h"
#endif
#ifdef USE_TEXT_SENSOR
#include "esphome/components/text_sensor/text_sensor.h"
#endif

#include "tuya_config.h"

namespace esphome::tuya_profile {

// The device as the original Tuya firmware set it up: pins, product,
// datapoints, read from what that firmware left in the flash (tuya_config.h).
//
// With slots configured it is the universal firmware as well: the switches,
// LEDs, buttons, energy meter and lights of the YAML are built with
// placeholder pins, and before any of them starts, the slots the Tuya
// configuration names get their real pins. The rest is switched off (no
// setup, no loop, not shown, its pins point nowhere). It takes over the WiFi
// network of the original firmware too, unless ESPHome has one already.
class TuyaProfile : public Component {
 public:
  void setup() override;
  void loop() override;
  void dump_config() override;

  // Before every component it binds pins for.
  float get_setup_priority() const override { return setup_priority::BUS + 100.0f; }

  // --- configuration, from the code generation ------------------------------
  void set_universal(bool universal) { this->universal_ = universal; }
  void set_take_over_wifi(bool take_over) { this->take_over_wifi_ = take_over; }
#ifdef USE_SWITCH
  void add_relay(switch_::Switch *relay, Component *component, InternalGPIOPin *pin) {
    this->relays_.push_back({relay, component, pin});
  }
#endif
#ifdef USE_OUTPUT
  void add_led(output::BinaryOutput *led, Component *component, InternalGPIOPin *pin) {
    this->leds_.push_back({led, component, pin});
  }
#endif
#ifdef USE_BINARY_SENSOR
  void add_button(binary_sensor::BinarySensor *button, Component *component, InternalGPIOPin *pin) {
    this->buttons_.push_back({button, component, pin});
  }
#endif
  // Its own status LED, not ESPHome's: that one sets its pin up before any
  // component, so before this one knows which pin it is.
  void set_status_led_pin(InternalGPIOPin *pin) { this->status_led_pin_ = pin; }
  void set_energy_meter(Component *meter, InternalGPIOPin *cf, InternalGPIOPin *cf1, InternalGPIOPin *sel) {
    this->energy_ = {meter, cf, cf1, sel};
  }
  void add_energy_sensor(EntityBase *sensor) { this->energy_sensors_.push_back(sensor); }
#ifdef USE_LIGHT
  void add_light(LightType type, light::LightState *light) { this->lights_[type].light = light; }
  void add_light_output(LightType type, Role role, Component *output, InternalGPIOPin *pin) {
    this->lights_[type].outputs.push_back({role, output, pin});
  }

  // An addressable strip: its output takes the number of LEDs before it
  // starts. `set_count` gives it to the output, false when that failed.
  void set_addressable_light(light::LightState *light, Component *output, bool (*set_count)(uint16_t)) {
    this->lights_[LightType::ADDRESSABLE].light = light;
    this->lights_[LightType::ADDRESSABLE].outputs.push_back({Role::DATA, output, nullptr});
    this->set_led_count_ = set_count;
  }
#endif
  // The pin of the power_supply the lights request while they are on.
  void set_power_supply_pin(InternalGPIOPin *pin) { this->power_supply_pin_ = pin; }
#ifdef USE_TEXT_SENSOR
  void set_summary_sensor(text_sensor::TextSensor *sensor) { this->summary_sensor_ = sensor; }
#endif

  // --- what others ask ---------------------------------------------------------
  const TuyaConfig &config() const { return this->config_; }
  const SlotPlan &plan() const { return this->plan_; }

  // The universal firmware runs this device with the Tuya configuration.
  bool universal_active() const { return this->universal_active_; }

  // The whole configuration into the log, line by line.
  void log_config();

  // The WiFi network of the original firmware, SSID and password in plain text, into the log. For tests only.
  void log_wifi();

  // What tools/tuya_profile.py writes, into the log line by line: a device file to start from, a plain ESPHome
  // configuration of the hardware, the original configuration as JSON (tuya_export.h). No secrets in any of them.
  void log_device_file();
  void log_esphome_config();
  void log_config_json();

 protected:
  template <typename T>
  struct Slot {
    T *entity;
    Component *component;
    InternalGPIOPin *pin;
  };
  struct LightOutput {
    Role role;
    Component *component;
    InternalGPIOPin *pin;
  };
  struct LightSlot {
#ifdef USE_LIGHT
    light::LightState *light{nullptr};
#endif
    std::vector<LightOutput> outputs;
  };
  struct EnergySlot {
    Component *meter{nullptr};
    InternalGPIOPin *cf{nullptr};
    InternalGPIOPin *cf1{nullptr};
    InternalGPIOPin *sel{nullptr};
  };

  void read_config_();
  void bind_relays_and_leds_();
  void bind_buttons_();
  void bind_energy_();
  void bind_lights_();
  void bind_power_supply_();
  void hand_over_wifi_();
  void press_(uint8_t order);
  void next_effect_();
#ifdef USE_LIGHT
  // The light the plan runs, nullptr when there is none.
  light::LightState *active_light_() const;
#endif

  // Points a slot pin at the pin of the Tuya configuration, or nowhere.
  // `inverted`: 1 or 0, -1 keeps what the YAML says.
  static void bind_pin_(InternalGPIOPin *pin, const TuyaPin *tuya, int inverted);
  static void switch_off_(Component *component, EntityBase *entity);

  bool universal_{true};
  bool universal_active_{false};
  bool take_over_wifi_{false};
  TuyaConfig config_;
  SlotPlan plan_;

  // Only between reading the flash and handing it to ESPHome.
  TuyaWifi wifi_;

#ifdef USE_SWITCH
  std::vector<Slot<switch_::Switch>> relays_;
#endif
#ifdef USE_OUTPUT
  std::vector<Slot<output::BinaryOutput>> leds_;
#endif
#ifdef USE_BINARY_SENSOR
  std::vector<Slot<binary_sensor::BinarySensor>> buttons_;
#endif
  InternalGPIOPin *status_led_pin_{nullptr};
  bool status_led_bound_{false};
  bool status_led_on_{false};
  EnergySlot energy_;
  std::vector<EntityBase *> energy_sensors_;
  std::map<LightType, LightSlot> lights_;
  bool (*set_led_count_)(uint16_t){nullptr};
  InternalGPIOPin *power_supply_pin_{nullptr};
#ifdef USE_TEXT_SENSOR
  text_sensor::TextSensor *summary_sensor_{nullptr};
#endif
};

}  // namespace esphome::tuya_profile
