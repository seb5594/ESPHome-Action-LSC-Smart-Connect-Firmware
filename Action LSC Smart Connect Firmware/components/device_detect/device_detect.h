#pragma once

#include <string>
#include <vector>

#include "esphome/components/button/button.h"
#include "esphome/components/release_update/release_update.h"
#include "esphome/components/select/select.h"
#include "esphome/components/switch/switch.h"
#include "esphome/components/text_sensor/text_sensor.h"
#include "esphome/core/component.h"

#include "esphome/components/tuya_profile/tuya_profile.h"

#include "candidates.h"
#include "hardware.h"
#include "tuya_mcu_probe.h"

namespace esphome::device_detect {

// The texts the detection shows, set from the translations. {device},
// {devices} and {seconds} are filled in.
enum class Message : uint8_t {
  READING,
  ASKING_MCU,
  LISTENING,
  WHICH_KIND,
  PRESS_BUTTON,
  PRESS_REMOTE,
  WHICH_COLOUR,
  CERTAIN,
  LIKELY,
  SEVERAL,
  NONE,
  SELECTED,
  INSTALLING,
  INSTALL_FAILED,
  UNIVERSAL,
  UNIVERSAL_MATCH,
  COUNT,
};

class DeviceDetect;

// The entities of the detection: they only hand over to it.
class DetectSelect : public select::Select, public Parented<DeviceDetect> {
 public:
  enum class Purpose : uint8_t { DEVICE, KIND, ANSWER };
  explicit DetectSelect(Purpose purpose) : purpose_(purpose) {}

 protected:
  void control(size_t index) override;
  Purpose purpose_;
};

class DetectButton : public button::Button, public Parented<DeviceDetect> {
 public:
  enum class Purpose : uint8_t { INSTALL, SKIP, RESTART };
  explicit DetectButton(Purpose purpose) : purpose_(purpose) {}

 protected:
  void press_action() override;
  Purpose purpose_;
};

class AutoInstallSwitch : public switch_::Switch, public Parented<DeviceDetect> {
 protected:
  void write_state(bool state) override;
};

// Finds out which device the Action Smart-Home Custom Firmware runs on and installs its
// firmware. When the Tuya configuration names the pins, the universal
// firmware (tuya_profile) runs the device right away and this only names the
// firmware made for it, as a second way. Otherwise, from certain to likely,
// the next step only when the last one left several devices:
//
//   1. the Tuya configuration in the flash (pins of the original firmware)
//   2. a Tuya MCU on the UART and the datapoints it reports
//   3. listening on the pins of an energy meter (BL0937)
//   4. asking: light, plug or siren? press the button, press a key on the
//      remote, which colour does the light show
//
// 1 and 2 can be certain: then the firmware is installed on its own after a
// short countdown. Everything else ends with a proposal or a short list, the
// user confirms with "Install". Nothing is ever switched that could be a
// relay, a buzzer or a power supply on one of the possible devices.
class DeviceDetect : public Component {
 public:
  void setup() override;
  void loop() override;
  void dump_config() override;
  float get_setup_priority() const override { return setup_priority::LATE; }

  // --- configuration, from the code generation -----------------------------
  void add_candidate(const std::string &build, const std::string &name, Kind kind, std::vector<Pin> pins,
                     std::vector<uint8_t> datapoints, uint16_t led_count);
  void set_update(release_update::ReleaseUpdate *update) { this->update_ = update; }
  void set_profile(tuya_profile::TuyaProfile *profile) { this->profile_ = profile; }
  void set_manifest(const std::string &manifest) { this->manifest_ = manifest; }
  /// Translates the texts of the status sensor while the device runs; without one they stay as configured.
  void set_translator(const char *(*translator)(const char *)) { this->translator_ = translator; }
  void set_message(Message message, const std::string &text) { this->messages_[static_cast<size_t>(message)] = text; }
  void set_mcu_pins(int tx, int rx) {
    this->mcu_tx_ = tx;
    this->mcu_rx_ = rx;
  }
  void set_auto_install_delay(uint32_t delay) { this->auto_install_delay_ = delay; }
  void set_status_sensor(text_sensor::TextSensor *sensor) { this->status_sensor_ = sensor; }
  void set_device_select(DetectSelect *select) { this->device_select_ = select; }
  void set_kind_select(DetectSelect *select) { this->kind_select_ = select; }
  void set_answer_select(DetectSelect *select) { this->answer_select_ = select; }
  void set_auto_install_switch(AutoInstallSwitch *auto_install) { this->auto_install_switch_ = auto_install; }

  // --- what the entities do -----------------------------------------------------
  void restart();
  void skip();
  void answer(Colour colour);
  void answer_kind(Kind kind);
  void choose_device(size_t index);
  void set_auto_install(bool on);
  void install();

  const Candidates &candidates() const { return this->candidates_; }

 protected:
  enum class Phase : uint8_t {
    IDLE,
    TUYA_CONFIG,
    TUYA_MCU,
    PULSES,
    KIND,
    BUTTON,
    IR,
    COLOUR,
    DONE,
    COUNTDOWN,
    INSTALLING,
  };

  void enter_(Phase phase);
  void read_tuya_config_();
  void finish_universal_();
  void start_tuya_mcu_();
  void start_pulses_();
  void loop_pulses_();
  void enter_pulse_phase_(size_t phase);
  void start_kind_();
  void start_button_();
  void loop_button_();
  void start_ir_();
  void loop_ir_();
  void start_colour_();
  void finish_();
  void loop_countdown_();
  void loop_installing_();

  void show_(Message message, const std::string &device = "", const std::string &devices = "", uint32_t seconds = 0,
             const std::string &summary = "");
  void show_device_(const Candidate *candidate);
  const Candidate *first_alive_() const;
  std::string alive_list_() const;

  // The debug log: what a step found and what is left, what every device
  // looks like to the detection, the name of a phase.
  void log_step_(const std::string &finding) const;
  void log_candidates_() const;
  void log_pins_(const char *what, const std::vector<uint8_t> &pins) const;
  static const char *phase_name_(Phase phase);

  // The detected device, with its twins: other numbers on the same hardware.
  std::string detected_names_() const;

  Candidates candidates_;
  Hardware hardware_;
  TuyaMcuProbe probe_;
  release_update::ReleaseUpdate *update_{nullptr};
  tuya_profile::TuyaProfile *profile_{nullptr};
  std::string manifest_;
  const char *(*translator_)(const char *){nullptr};
  std::string messages_[static_cast<size_t>(Message::COUNT)];
  int mcu_tx_{-1};
  int mcu_rx_{-1};
  uint32_t auto_install_delay_{30000};
  bool auto_install_{true};

  text_sensor::TextSensor *status_sensor_{nullptr};
  DetectSelect *device_select_{nullptr};
  DetectSelect *kind_select_{nullptr};
  DetectSelect *answer_select_{nullptr};
  AutoInstallSwitch *auto_install_switch_{nullptr};

  Phase phase_{Phase::IDLE};
  uint32_t phase_start_{0};
  bool certain_{false};
  const Candidate *detected_{nullptr};
  const Candidate *chosen_{nullptr};
  const Candidate *installing_{nullptr};

  // Listening and asking.
  std::vector<uint8_t> watched_;
  std::vector<uint32_t> low_since_;

  // Listening to an energy meter: the SEL pin high per phase (-1: none) and
  // the edges counted at the end of each phase.
  std::vector<int> phase_sel_;
  std::vector<std::vector<uint32_t>> phase_edges_;
  int colour_pin_{-1};
};

}  // namespace esphome::device_detect
