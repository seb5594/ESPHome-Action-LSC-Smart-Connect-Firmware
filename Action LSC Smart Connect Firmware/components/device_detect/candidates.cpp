#include "candidates.h"

#include <algorithm>
#include <cstdlib>
#include <set>

namespace esphome::device_detect {

const char *role_name(Role role) {
  static const char *const NAMES[] = {"relay", "led",   "status_led", "button", "red",   "green", "blue",
                                      "cold",  "warm",  "white",      "sel",    "cf",    "cf1",   "ir",
                                      "mic",   "power", "clock",      "buzzer", "light", "data"};
  return NAMES[static_cast<uint8_t>(role)];
}

const Pin *Candidate::pin(uint8_t number) const {
  for (const Pin &pin : this->pins)
    if (pin.number == number)
      return &pin;
  return nullptr;
}

bool Candidate::same_hardware(const Candidate &other) const {
  if (this->pins.size() != other.pins.size() || this->datapoints != other.datapoints)
    return false;
  for (const Pin &pin : this->pins) {
    const Pin *twin = other.pin(pin.number);
    if (twin == nullptr || twin->role != pin.role || twin->order != pin.order)
      return false;
  }
  return true;
}

// --- roles --------------------------------------------------------------------

static bool is_colour(Role role) {
  return role == Role::RED || role == Role::GREEN || role == Role::BLUE || role == Role::COLD || role == Role::WARM ||
         role == Role::WHITE;
}

static bool is_indicator(Role role) { return role == Role::LED || role == Role::STATUS_LED; }

// Roles that make a device what it is. They have to be in the Tuya
// configuration for a certain match; buttons, LEDs and sensors often aren't.
static bool is_core(Role role) {
  return role == Role::RELAY || is_colour(role) || role == Role::SEL || role == Role::CF || role == Role::CF1 ||
         role == Role::BUZZER;
}

// The Tuya configuration and the device file name a pin alike. One white
// channel is cold or warm in Tuya's words, both LEDs are "some LED".
static bool compatible(Role tuya, Role ours) {
  if (tuya == ours)
    return true;
  if (ours == Role::WHITE)
    return tuya == Role::COLD || tuya == Role::WARM;
  return is_indicator(tuya) && is_indicator(ours);
}

static Colour colour_of(const Candidate &candidate, uint8_t pin) {
  const Pin *found = candidate.pin(pin);
  if (found == nullptr)
    return Colour::NOTHING;
  switch (found->role) {
    case Role::RED:
      return Colour::RED;
    case Role::GREEN:
      return Colour::GREEN;
    case Role::BLUE:
      return Colour::BLUE;
    case Role::COLD:
      return Colour::COLD_WHITE;
    case Role::WARM:
      return Colour::WARM_WHITE;
    case Role::WHITE:
      return Colour::WHITE;
    default:
      return Colour::NOTHING;
  }
}

// Can the user's answer be what this pin shows? Cold and warm white both
// count as "white", for those who can't tell them apart.
static bool colour_fits(Colour shown, Colour answer) {
  if (shown == answer)
    return true;
  if (answer == Colour::WHITE)
    return shown == Colour::COLD_WHITE || shown == Colour::WARM_WHITE;
  return shown == Colour::WHITE && (answer == Colour::COLD_WHITE || answer == Colour::WARM_WHITE);
}

// The keys of user_param_key, as OpenBeken's template importer reads them.
static bool tuya_role(const std::string &key, Role &role, uint8_t &order) {
  struct Numbered {
    const char *prefix;
    Role role;
  };
  static const Numbered NUMBERED[] = {
      {"rl", Role::RELAY}, {"led", Role::LED}, {"netled", Role::STATUS_LED}, {"bt", Role::BUTTON}};
  struct Named {
    const char *key;
    Role role;
  };
  static const Named NAMED[] = {
      {"r_pin", Role::RED},
      {"g_pin", Role::GREEN},
      {"b_pin", Role::BLUE},
      {"c_pin", Role::COLD},
      {"w_pin", Role::WARM},
      {"ele_pin", Role::CF},
      {"vi_pin", Role::CF1},
      {"sel_pin_pin", Role::SEL},
      {"infrr", Role::IR},
      {"mic", Role::MIC},
      {"buzzer_io", Role::BUZZER},
      {"key_pin", Role::BUTTON},
      {"total_bt_pin", Role::BUTTON},
      {"reset_pin", Role::BUTTON},
      {"wfst_pin", Role::STATUS_LED},
      {"netled_pin", Role::STATUS_LED},
      {"iicscl", Role::CLOCK},
      {"iicsda", Role::DATA},
  };
  for (const Named &named : NAMED) {
    if (key == named.key) {
      role = named.role;
      order = 0;
      return true;
    }
  }

  // rl1_pin, led2_pin, netled1_pin, bt3_pin
  const size_t suffix = key.rfind("_pin");
  if (suffix == std::string::npos || suffix + 4 != key.size())
    return false;
  for (const Numbered &numbered : NUMBERED) {
    const std::string prefix = numbered.prefix;
    if (key.compare(0, prefix.size(), prefix) != 0)
      continue;
    const std::string digits = key.substr(prefix.size(), suffix - prefix.size());
    if (digits.empty() || digits.find_first_not_of("0123456789") != std::string::npos)
      continue;
    role = numbered.role;
    order = std::atoi(digits.c_str());
    return true;
  }
  return false;
}

// --- the candidates -----------------------------------------------------------------

void Candidates::reset() {
  for (Candidate &candidate : this->all_)
    candidate.alive = true;
}

std::vector<const Candidate *> Candidates::alive() const {
  std::vector<const Candidate *> alive;
  for (const Candidate &candidate : this->all_)
    if (candidate.alive)
      alive.push_back(&candidate);
  return alive;
}

size_t Candidates::alive_groups() const {
  std::vector<const Candidate *> groups;
  for (const Candidate *candidate : this->alive()) {
    bool known = false;
    for (const Candidate *group : groups)
      known = known || group->same_hardware(*candidate);
    if (!known)
      groups.push_back(candidate);
  }
  return groups.size();
}

void Candidates::keep_(const std::vector<bool> &keep) {
  for (size_t i = 0; i < this->all_.size(); i++)
    this->all_[i].alive = this->all_[i].alive && keep[i];
}

bool Candidates::may_drive(uint8_t pin) const {
  for (const Candidate *candidate : this->alive()) {
    const Pin *found = candidate->pin(pin);
    if (found == nullptr)
      continue;
    if (!is_colour(found->role) && !is_indicator(found->role) && found->role != Role::SEL && found->role != Role::LIGHT)
      return false;
  }
  return true;
}

bool Candidates::may_pull_up(uint8_t pin) const {
  for (const Candidate *candidate : this->alive()) {
    const Pin *found = candidate->pin(pin);
    if (found != nullptr && (found->role == Role::RELAY || found->role == Role::BUZZER || found->role == Role::POWER ||
                             found->role == Role::DATA || found->role == Role::CLOCK))
      return false;
  }
  return true;
}

// --- findings ----------------------------------------------------------------------

bool Candidates::apply_tuya_config(const std::map<std::string, std::string> &config) {
  std::vector<Pin> tuya;
  for (const auto &entry : config) {
    Role role;
    uint8_t order;
    const std::string &value = entry.second;
    if (value.empty() || value.find_first_not_of("0123456789") != std::string::npos ||
        !tuya_role(entry.first, role, order))
      continue;
    tuya.push_back(Pin{static_cast<uint8_t>(std::atoi(value.c_str())), role, order});
  }

  // A module that talks to a Tuya MCU has a baud rate and hardly any pins.
  const bool tuya_mcu = config.count("baud") != 0;
  std::vector<bool> keep(this->all_.size(), true);
  if (tuya.empty()) {
    if (tuya_mcu) {
      for (size_t i = 0; i < this->all_.size(); i++)
        keep[i] = this->all_[i].has_tuya_mcu();
      this->keep_(keep);
    }
    return false;
  }

  // Per device: does any pin contradict, does it match completely, how many
  // roles are the very same (not just compatible)?
  std::vector<bool> complete(this->all_.size(), false);
  std::vector<int> same(this->all_.size(), 0);
  for (size_t i = 0; i < this->all_.size(); i++) {
    const Candidate &candidate = this->all_[i];
    if (!candidate.alive || candidate.has_tuya_mcu() != tuya_mcu) {
      keep[i] = false;
      continue;
    }
    // A core pin of Tuya the device doesn't have contradicts as much as a
    // pin with another role: the device has no such hardware.
    bool conflict = false, missing = false;
    int core_matches = 0;
    for (const Pin &pin : tuya) {
      const Pin *ours = candidate.pin(pin.number);
      if (ours == nullptr) {
        conflict = conflict || is_core(pin.role);
      } else if (!compatible(pin.role, ours->role)) {
        conflict = true;
      } else {
        same[i] += pin.role == ours->role;
        core_matches += is_core(ours->role);
      }
    }
    for (const Pin &ours : candidate.pins) {
      bool listed = false;
      for (const Pin &pin : tuya)
        listed = listed || pin.number == ours.number;
      missing = missing || (is_core(ours.role) && !listed);
    }

    // Relays in the same order: socket 1 of Tuya is socket 1 here.
    std::vector<std::pair<uint8_t, uint8_t>> tuya_relays, our_relays;
    for (const Pin &pin : tuya)
      if (pin.role == Role::RELAY)
        tuya_relays.emplace_back(pin.order, pin.number);
    for (const Pin &pin : candidate.pins)
      if (pin.role == Role::RELAY)
        our_relays.emplace_back(pin.order, pin.number);
    std::sort(tuya_relays.begin(), tuya_relays.end());
    std::sort(our_relays.begin(), our_relays.end());
    bool same_order = tuya_relays.size() == our_relays.size();
    for (size_t r = 0; same_order && r < tuya_relays.size(); r++)
      same_order = tuya_relays[r].second == our_relays[r].second;

    keep[i] = !conflict;
    complete[i] = !conflict && !missing && same_order && core_matches > 0;
  }
  this->keep_(keep);

  // Certain: the complete matches share one firmware, or one of them names
  // more roles exactly than all others.
  int best = -1;
  for (size_t i = 0; i < this->all_.size(); i++)
    if (complete[i])
      best = std::max(best, same[i]);
  if (best < 0)
    return false;
  const Candidate *winner = nullptr;
  bool unique = true;
  for (size_t i = 0; i < this->all_.size(); i++) {
    if (!complete[i] || same[i] != best)
      continue;
    if (winner != nullptr && !winner->same_hardware(this->all_[i]))
      unique = false;
    if (winner == nullptr)
      winner = &this->all_[i];
  }
  if (!unique)
    return false;
  for (size_t i = 0; i < this->all_.size(); i++)
    keep[i] = winner->same_hardware(this->all_[i]);
  this->keep_(keep);
  return true;
}

bool Candidates::apply_tuya_mcu(bool answered, const std::vector<uint8_t> &datapoints) {
  std::vector<bool> keep(this->all_.size());
  const std::set<uint8_t> reported(datapoints.begin(), datapoints.end());
  for (size_t i = 0; i < this->all_.size(); i++) {
    const Candidate &candidate = this->all_[i];
    keep[i] = candidate.has_tuya_mcu() == answered;
    if (keep[i] && answered && !reported.empty())
      for (uint8_t datapoint : candidate.datapoints)
        keep[i] = keep[i] && reported.count(datapoint) != 0;
  }
  this->keep_(keep);
  if (!answered || reported.empty() || this->alive_groups() != 1)
    return false;

  // Certain only with datapoints beyond the usual ones of every Tuya light
  // (20..26): those are what tells this light from any other.
  for (uint8_t datapoint : this->alive().front()->datapoints)
    if (datapoint < 20 || datapoint > 26)
      return true;
  return false;
}

void Candidates::apply_pulses(const std::vector<int> &phase_sel, const std::vector<PulseObservation> &observations) {
  auto has_meter_at = [](const Candidate &candidate, uint8_t pin) {
    const Pin *found = candidate.pin(pin);
    return found != nullptr && (found->role == Role::CF || found->role == Role::CF1);
  };

  std::vector<bool> keep(this->all_.size(), true);
  for (const PulseObservation &observation : observations) {
    if (!observation.reliable)
      continue;
    const bool pulsing =
        std::find(observation.pulsing.begin(), observation.pulsing.end(), true) != observation.pulsing.end();
    bool meter_expected = false;
    for (const Candidate *candidate : this->alive())
      meter_expected = meter_expected || has_meter_at(*candidate, observation.pin);

    for (size_t i = 0; i < this->all_.size(); i++) {
      const Candidate &candidate = this->all_[i];
      const Pin *pin = candidate.pin(observation.pin);

      // Something drives this pin: it is none of our outputs and no button,
      // and where some device has its meter, a device without one is wrong.
      if (pulsing && pin != nullptr && !has_meter_at(candidate, observation.pin) && pin->role != Role::IR &&
          pin->role != Role::MIC)
        keep[i] = false;
      if (pulsing && meter_expected && !has_meter_at(candidate, observation.pin))
        keep[i] = false;

      // CF1 pulses while its SEL is high. Its SEL had a phase, CF1 stayed
      // quiet in it: not this device.
      if (pin == nullptr || pin->role != Role::CF1)
        continue;
      for (const Pin &sel : candidate.pins) {
        const auto phase = std::find(phase_sel.begin(), phase_sel.end(), int(sel.number));
        if (sel.role == Role::SEL && phase != phase_sel.end() && !observation.pulsing[phase - phase_sel.begin()])
          keep[i] = false;
      }
    }
  }
  this->keep_(keep);
}

void Candidates::apply_kind(Kind kind) {
  std::vector<bool> keep(this->all_.size());
  for (size_t i = 0; i < this->all_.size(); i++)
    keep[i] = this->all_[i].kind == kind;
  this->keep_(keep);
}

void Candidates::apply_button(uint8_t pin) {
  std::vector<bool> keep(this->all_.size());
  for (size_t i = 0; i < this->all_.size(); i++) {
    const Pin *found = this->all_[i].pin(pin);
    keep[i] = found != nullptr && found->role == Role::BUTTON;
  }
  this->keep_(keep);
}

void Candidates::apply_ir(uint8_t pin) {
  std::vector<bool> keep(this->all_.size());
  for (size_t i = 0; i < this->all_.size(); i++) {
    const Pin *found = this->all_[i].pin(pin);
    keep[i] = found != nullptr && found->role == Role::IR;
  }
  this->keep_(keep);
}

void Candidates::apply_colour(uint8_t pin, Colour colour) {
  std::vector<bool> keep(this->all_.size());
  for (size_t i = 0; i < this->all_.size(); i++)
    keep[i] = colour_fits(colour_of(this->all_[i], pin), colour);
  this->keep_(keep);
}

// --- what to ask next ------------------------------------------------------------------

bool Candidates::kinds_differ() const {
  const auto alive = this->alive();
  for (const Candidate *candidate : alive)
    if (candidate->kind != alive.front()->kind)
      return true;
  return false;
}

std::vector<uint8_t> Candidates::pins_with_role_(Role role) const {
  std::set<uint8_t> pins;
  for (const Candidate *candidate : this->alive())
    for (const Pin &pin : candidate->pins)
      if (pin.role == role)
        pins.insert(pin.number);
  return {pins.begin(), pins.end()};
}

// Pins of `role` that some remaining devices have and others don't, and
// that may be pulled up: a press or a remote then tells them apart.
static std::vector<uint8_t> telling_pins(const Candidates &candidates, const std::vector<uint8_t> &pins, Role role) {
  const auto alive = candidates.alive();
  bool tells = false;
  std::vector<uint8_t> usable;
  for (uint8_t pin : pins) {
    if (!candidates.may_pull_up(pin))
      continue;
    usable.push_back(pin);
    size_t with = 0;
    for (const Candidate *candidate : alive) {
      const Pin *found = candidate->pin(pin);
      with += found != nullptr && found->role == role;
    }
    tells = tells || (with > 0 && with < alive.size());
  }
  if (!tells || candidates.alive_groups() < 2)
    return {};
  return usable;
}

std::vector<uint8_t> Candidates::button_pins() const {
  return telling_pins(*this, this->pins_with_role_(Role::BUTTON), Role::BUTTON);
}

std::vector<uint8_t> Candidates::ir_pins() const {
  return telling_pins(*this, this->pins_with_role_(Role::IR), Role::IR);
}

int Candidates::colour_test_pin() const {
  if (this->alive_groups() < 2)
    return -1;
  std::set<uint8_t> pins;
  for (const Candidate *candidate : this->alive())
    for (const Pin &pin : candidate->pins)
      if (is_colour(pin.role))
        pins.insert(pin.number);

  // The pin whose answers split the devices into the most groups, the one
  // with the smallest largest group of those.
  int best_pin = -1;
  size_t best_answers = 1, best_largest = 0;
  for (uint8_t pin : pins) {
    if (!this->may_drive(pin))
      continue;
    std::map<Colour, size_t> answers;
    for (const Candidate *candidate : this->alive())
      answers[colour_of(*candidate, pin)]++;
    size_t largest = 0;
    for (const auto &answer : answers)
      largest = std::max(largest, answer.second);
    if (answers.size() > best_answers || (answers.size() == best_answers && best_pin >= 0 && largest < best_largest)) {
      best_pin = pin;
      best_answers = answers.size();
      best_largest = largest;
    }
  }
  return best_pin;
}

std::vector<uint8_t> Candidates::pulse_pins() const {
  if (this->alive_groups() < 2)
    return {};
  std::set<uint8_t> pins;
  for (Role role : {Role::CF, Role::CF1})
    for (uint8_t pin : this->pins_with_role_(role))
      if (this->may_pull_up(pin))
        pins.insert(pin);
  return {pins.begin(), pins.end()};
}

std::vector<uint8_t> Candidates::sel_pins() const {
  std::vector<uint8_t> pins;
  for (uint8_t pin : this->pins_with_role_(Role::SEL))
    if (this->may_drive(pin))
      pins.push_back(pin);
  return pins;
}

bool Candidates::tuya_mcu_possible() const {
  for (const Candidate *candidate : this->alive())
    if (candidate->has_tuya_mcu())
      return true;
  return false;
}

bool Candidates::only_tuya_mcu() const {
  for (const Candidate *candidate : this->alive())
    if (!candidate->has_tuya_mcu())
      return false;
  return !this->alive().empty();
}

}  // namespace esphome::device_detect
