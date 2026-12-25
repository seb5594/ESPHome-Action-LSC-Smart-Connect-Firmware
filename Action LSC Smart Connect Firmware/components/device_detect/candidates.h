#pragma once

#include <cstdint>
#include <functional>
#include <map>
#include <string>
#include <vector>

#include "esphome/components/tuya_profile/tuya_config.h"

namespace esphome::device_detect {

// What a pin does on a device: the roles of tuya_profile, which reads them
// from the Tuya configuration. The names are the ones of
// lib/custom_firmware/candidates.yaml, written by scripts/devices.py.
using tuya_profile::Role;
using tuya_profile::role_name;

// What the device is, as its owner would say it.
enum class Kind : uint8_t { LIGHT, SOCKET, SIREN, OTHER };
const char *kind_name(Kind kind);

struct Pin {
  uint8_t number;
  Role role;

  // Position in its list: relay 1, 2, 3, ...
  uint8_t order;
};

// A device the Action Smart-Home Custom Firmware can install: one release build.
struct Candidate {
  std::string build;
  std::string name;
  Kind kind;
  std::vector<Pin> pins;

  // Datapoints of its Tuya MCU, empty when it has none.
  std::vector<uint8_t> datapoints;

  // LEDs of its addressable strip, 0 when it has none or nobody counted.
  uint16_t led_count{0};

  bool alive{true};

  // The pin with this number, nullptr when the device doesn't use it.
  const Pin *pin(uint8_t number) const;
  bool has_tuya_mcu() const { return !this->datapoints.empty(); }

  // Same pins, same roles, same datapoints, same LEDs: one firmware fits both.
  bool same_hardware(const Candidate &other) const;
};

// What the user sees when a pin of a light is switched on.
enum class Colour : uint8_t { RED, GREEN, BLUE, COLD_WHITE, WARM_WHITE, WHITE, NOTHING };
const char *colour_name(Colour colour);

// The candidates and what each finding leaves of them. All decisions are
// here, without hardware, so they can be tested on their own.
class Candidates {
 public:
  void add(Candidate candidate) { this->all_.push_back(std::move(candidate)); }
  void reset();

  std::vector<Candidate> &all() { return this->all_; }
  const std::vector<Candidate> &all() const { return this->all_; }
  std::vector<const Candidate *> alive() const;

  // How many different firmwares are still possible.
  size_t alive_groups() const;

  // Called for every device a finding rules out, with the reason. Unset (the
  // tests, a firmware without debug log) nothing is explained and nothing
  // costs time.
  using Trace = std::function<void(const Candidate &dropped, const std::string &reason)>;
  void set_trace(Trace trace) { this->trace_ = std::move(trace); }

  // --- safety: what the detection may do with a pin --------------------------

  // Drive the pin as an output: only when no possible device has something
  // there that must not be switched on a guess (a relay, a buzzer, a power
  // supply) or that drives the pin itself (a button, a sensor, a data line).
  bool may_drive(uint8_t pin) const;

  // Pull the pin up: harmless everywhere but on outputs that switch power.
  bool may_pull_up(uint8_t pin) const;

  // --- findings ----------------------------------------------------------------

  // The pins of the Tuya configuration (user_param_key), its LEDs and its
  // Tuya MCU. True when exactly one firmware matches them completely: the
  // device is certain.
  bool apply_tuya_config(const tuya_profile::TuyaConfig &config);

  // A Tuya MCU answered (or not), with the datapoints it reported. True when
  // the datapoints name exactly one device.
  bool apply_tuya_mcu(bool answered, const std::vector<uint8_t> &datapoints);

  // What listening to an energy meter (BL0937) found. Listening goes in
  // phases: in each one SEL pin is high, the others low, in the last one all
  // are low. A BL0937 on mains pulses on CF1 while its SEL is high (voltage).
  // Only `reliable` pins count, the ones that were pulled up: noise can't
  // make them toggle.
  struct PulseObservation {
    uint8_t pin;
    bool reliable;

    // Per phase: a steady pulse train or not.
    std::vector<bool> pulsing;
  };

  // `phase_sel`: the SEL pin high in each phase, -1 for none.
  void apply_pulses(const std::vector<int> &phase_sel, const std::vector<PulseObservation> &observations);

  // What the user says the device is.
  void apply_kind(Kind kind);

  // The button that was pressed, the IR receiver that saw the remote.
  void apply_button(uint8_t pin);
  void apply_ir(uint8_t pin);

  // What the light showed while `pin` was switched on.
  void apply_colour(uint8_t pin, Colour colour);

  // --- what to ask next ----------------------------------------------------------

  // Whether the remaining devices are of different kinds: lights and plugs
  // share pins, and what may be switched on one is a relay on the other.
  bool kinds_differ() const;

  // Pins worth watching for a button press / an IR remote: they tell the
  // remaining devices apart. Empty when that question wouldn't help.
  std::vector<uint8_t> button_pins() const;
  std::vector<uint8_t> ir_pins() const;

  // The pin to switch on for the colour question, -1 when none helps.
  int colour_test_pin() const;

  // Pins on which listening to pulses (BL0937) can tell devices apart, and
  // the SEL pins that may be driven meanwhile.
  std::vector<uint8_t> pulse_pins() const;
  std::vector<uint8_t> sel_pins() const;

  // Whether a Tuya MCU is possible, and whether its UART may be used.
  bool tuya_mcu_possible() const;
  bool only_tuya_mcu() const;

 protected:
  // Why device `index` doesn't fit: only asked for while tracing.
  using Reason = std::function<std::string(size_t index)>;

  void keep_(const std::vector<bool> &keep, const Reason &why);
  std::vector<uint8_t> pins_with_role_(Role role) const;

  std::vector<Candidate> all_;
  Trace trace_;
};

}  // namespace esphome::device_detect
