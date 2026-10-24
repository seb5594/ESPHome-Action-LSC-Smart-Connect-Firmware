#include "device_detect.h"

#include "esphome/core/hal.h"
#include "esphome/core/log.h"

namespace esphome::device_detect {

static const char *const TAG = "device_detect";

// Time for WiFi and the web page before the first look at the pins.
static const uint32_t START_DELAY_MS = 3000;

// Listening to an energy meter: one phase per SEL pin, this long each. A pin
// "pulses" with at least this many edges in a phase.
static const uint32_t PULSE_PHASE_MS = 1000;
static const uint32_t PULSE_MIN_EDGES = 30;

// A button counts as pressed after this long low; an IR receiver as hit
// after this many edges. Questions end unanswered after their timeout.
static const uint32_t BUTTON_LOW_MS = 50;
static const uint32_t IR_MIN_EDGES = 6;
static const uint32_t SETTLE_MS = 100;
static const uint32_t QUESTION_TIMEOUT_MS = 180000;

// --- entities -------------------------------------------------------------------

void DetectSelect::control(size_t index) {
  switch (this->purpose_) {
    case Purpose::DEVICE:
      this->parent_->choose_device(index);
      break;
    case Purpose::KIND:
      if (index > 0)
        this->parent_->answer_kind(static_cast<Kind>(index - 1));
      break;
    case Purpose::ANSWER:
      if (index > 0)
        this->parent_->answer(static_cast<Colour>(index - 1));
      break;
  }
}

void DetectButton::press_action() {
  switch (this->purpose_) {
    case Purpose::INSTALL:
      this->parent_->install();
      break;
    case Purpose::SKIP:
      this->parent_->skip();
      break;
    case Purpose::RESTART:
      this->parent_->restart();
      break;
  }
}

void AutoInstallSwitch::write_state(bool state) {
  this->parent_->set_auto_install(state);
  this->publish_state(state);
}

// --- set up ---------------------------------------------------------------------

void DeviceDetect::add_candidate(const std::string &build, const std::string &name, Kind kind, std::vector<Pin> pins,
                                 std::vector<uint8_t> datapoints, uint16_t led_count) {
  this->candidates_.add(Candidate{build, name, kind, std::move(pins), std::move(datapoints), led_count});
}

void DeviceDetect::setup() {
  if (this->answer_select_ != nullptr)
    this->answer_select_->publish_state(size_t(0));
  if (this->kind_select_ != nullptr)
    this->kind_select_->publish_state(size_t(0));
  if (this->device_select_ != nullptr)
    this->device_select_->publish_state(size_t(0));
  if (this->auto_install_switch_ != nullptr) {
    this->auto_install_ = this->auto_install_switch_->get_initial_state_with_restore_mode().value_or(true);
    this->auto_install_switch_->publish_state(this->auto_install_);
  }
  this->set_timeout(START_DELAY_MS, [this]() { this->restart(); });
}

void DeviceDetect::dump_config() {
  ESP_LOGCONFIG(TAG, "Device detection:\n  Devices for this chip: %u\n  Manifest: %s",
                unsigned(this->candidates_.all().size()), this->manifest_.c_str());
  for (const Candidate &candidate : this->candidates_.all())
    ESP_LOGCONFIG(TAG, "    %s (%u pins%s)", candidate.name.c_str(), unsigned(candidate.pins.size()),
                  candidate.has_tuya_mcu() ? ", Tuya MCU" : "");
}

// --- the steps ------------------------------------------------------------------

void DeviceDetect::enter_(Phase phase) {
  this->phase_ = phase;
  this->phase_start_ = millis();
}

void DeviceDetect::restart() {
  if (this->phase_ == Phase::INSTALLING)
    return;
  this->hardware_.release_all();
  this->candidates_.reset();
  this->certain_ = false;
  this->detected_ = nullptr;
  this->chosen_ = nullptr;
  if (this->device_select_ != nullptr)
    this->device_select_->publish_state(size_t(0));
  this->show_(Message::READING);
  this->enter_(Phase::TUYA_CONFIG);
}

void DeviceDetect::loop() {
  switch (this->phase_) {
    case Phase::TUYA_CONFIG:
      this->read_tuya_config_();
      break;
    case Phase::TUYA_MCU:
      if (!this->probe_.loop()) {
        this->hardware_.release_all();
        this->certain_ = this->candidates_.apply_tuya_mcu(this->probe_.answered(), this->probe_.datapoints());
        ESP_LOGI(TAG, "Tuya MCU: %s, %u datapoints, %u devices left%s", this->probe_.answered() ? "yes" : "no",
                 unsigned(this->probe_.datapoints().size()), unsigned(this->candidates_.alive().size()),
                 this->certain_ ? ", certain" : "");
        this->start_pulses_();
      }
      break;
    case Phase::PULSES:
      this->loop_pulses_();
      break;
    case Phase::BUTTON:
      this->loop_button_();
      break;
    case Phase::IR:
      this->loop_ir_();
      break;
    case Phase::KIND:
    case Phase::COLOUR:
      if (millis() - this->phase_start_ > QUESTION_TIMEOUT_MS)
        this->skip();
      break;
    case Phase::COUNTDOWN:
      this->loop_countdown_();
      break;
    case Phase::INSTALLING:
      this->loop_installing_();
      break;
    case Phase::IDLE:
    case Phase::DONE:
      break;
  }
}

void DeviceDetect::read_tuya_config_() {
  if (this->profile_ == nullptr || !this->profile_->config().found) {
    ESP_LOGI(TAG, "No Tuya configuration in the flash");
    this->start_tuya_mcu_();
    return;
  }
  this->certain_ = this->candidates_.apply_tuya_config(this->profile_->config());
  ESP_LOGI(TAG, "Tuya configuration: %u devices left%s", unsigned(this->candidates_.alive().size()),
           this->certain_ ? ", certain" : "");

  // The universal firmware runs the device already: nothing to ask, no pin
  // to touch. The firmware made for the device stays one click away.
  if (this->profile_->universal_active()) {
    this->finish_universal_();
    return;
  }
  this->start_tuya_mcu_();
}

void DeviceDetect::finish_universal_() {
  this->enter_(Phase::DONE);
  const size_t groups = this->candidates_.alive_groups();
  this->detected_ = this->certain_ && groups == 1 ? this->first_alive_() : nullptr;
  this->show_device_(this->detected_);
  const std::string summary = this->profile_->plan().summary();
  if (this->detected_ != nullptr)
    this->show_(Message::UNIVERSAL_MATCH, this->detected_names_(), "", 0, summary);
  else
    this->show_(Message::UNIVERSAL, "", "", 0, summary);
}

void DeviceDetect::start_tuya_mcu_() {
  const bool may_send = this->mcu_tx_ < 0 || this->candidates_.may_drive(this->mcu_tx_);
  if (this->certain_ || !this->candidates_.tuya_mcu_possible() || !may_send) {
    this->start_pulses_();
    return;
  }
  this->show_(Message::ASKING_MCU);
  this->probe_.start(&this->hardware_);
  this->enter_(Phase::TUYA_MCU);
}

void DeviceDetect::start_pulses_() {
  this->watched_ = this->certain_ ? std::vector<uint8_t>{} : this->candidates_.pulse_pins();
  if (this->watched_.empty()) {
    this->start_kind_();
    return;
  }
  this->show_(Message::LISTENING);
  for (uint8_t pin : this->watched_)
    this->hardware_.listen(pin, this->candidates_.may_pull_up(pin));
  this->phase_sel_.clear();
  for (uint8_t pin : this->candidates_.sel_pins())
    this->phase_sel_.push_back(pin);
  this->phase_sel_.push_back(-1);
  this->phase_edges_.clear();
  this->enter_(Phase::PULSES);
  this->enter_pulse_phase_(0);
}

void DeviceDetect::enter_pulse_phase_(size_t phase) {
  for (int pin : this->phase_sel_)
    if (pin >= 0)
      this->hardware_.drive(pin, pin == this->phase_sel_[phase]);
}

void DeviceDetect::loop_pulses_() {
  const size_t phase = this->phase_edges_.size();
  if (millis() - this->phase_start_ < (phase + 1) * PULSE_PHASE_MS)
    return;

  // A phase is over: note the edges, go on with the next SEL pin.
  std::vector<uint32_t> edges;
  for (uint8_t pin : this->watched_)
    edges.push_back(this->hardware_.edges(pin));
  this->phase_edges_.push_back(edges);
  if (this->phase_edges_.size() < this->phase_sel_.size()) {
    this->enter_pulse_phase_(this->phase_edges_.size());
    return;
  }

  std::vector<Candidates::PulseObservation> observations;
  for (size_t i = 0; i < this->watched_.size(); i++) {
    Candidates::PulseObservation observation{this->watched_[i], this->candidates_.may_pull_up(this->watched_[i]), {}};
    uint32_t before = 0;
    for (size_t p = 0; p < this->phase_edges_.size(); p++) {
      const uint32_t edges_in_phase = this->phase_edges_[p][i] - before;
      before = this->phase_edges_[p][i];
      observation.pulsing.push_back(edges_in_phase >= PULSE_MIN_EDGES);
      ESP_LOGI(TAG, "P%u: %u edges while %s", this->watched_[i], unsigned(edges_in_phase),
               this->phase_sel_[p] < 0 ? "every SEL pin is low"
                                       : ("P" + std::to_string(this->phase_sel_[p]) + " is high").c_str());
    }
    observations.push_back(observation);
  }
  this->hardware_.release_all();
  this->candidates_.apply_pulses(this->phase_sel_, observations);
  ESP_LOGI(TAG, "%u devices left", unsigned(this->candidates_.alive().size()));
  this->start_kind_();
}

void DeviceDetect::start_kind_() {
  if (this->certain_ || !this->candidates_.kinds_differ()) {
    this->start_button_();
    return;
  }
  if (this->kind_select_ != nullptr)
    this->kind_select_->publish_state(size_t(0));
  this->show_(Message::WHICH_KIND);
  this->enter_(Phase::KIND);
}

void DeviceDetect::answer_kind(Kind kind) {
  if (this->phase_ != Phase::KIND)
    return;
  this->candidates_.apply_kind(kind);
  ESP_LOGI(TAG, "Kind %u, %u devices left", static_cast<unsigned>(kind), unsigned(this->candidates_.alive().size()));
  this->start_button_();
}

void DeviceDetect::start_button_() {
  this->watched_ = this->certain_ ? std::vector<uint8_t>{} : this->candidates_.button_pins();
  if (this->watched_.empty()) {
    this->start_ir_();
    return;
  }
  for (uint8_t pin : this->watched_)
    this->hardware_.listen(pin, true);
  this->low_since_.assign(this->watched_.size(), 0);
  this->show_(Message::PRESS_BUTTON);
  this->enter_(Phase::BUTTON);
}

void DeviceDetect::loop_button_() {
  const uint32_t now = millis();
  if (now - this->phase_start_ < SETTLE_MS)
    return;
  if (now - this->phase_start_ > QUESTION_TIMEOUT_MS) {
    this->skip();
    return;
  }
  for (size_t i = 0; i < this->watched_.size(); i++) {
    if (this->hardware_.level(this->watched_[i])) {
      this->low_since_[i] = 0;
      continue;
    }
    if (this->low_since_[i] == 0)
      this->low_since_[i] = now;
    if (now - this->low_since_[i] < BUTTON_LOW_MS)
      continue;
    const uint8_t pin = this->watched_[i];
    ESP_LOGI(TAG, "Button on P%u", pin);
    this->hardware_.release_all();
    this->candidates_.apply_button(pin);
    this->start_ir_();
    return;
  }
}

void DeviceDetect::start_ir_() {
  this->watched_ = this->certain_ ? std::vector<uint8_t>{} : this->candidates_.ir_pins();
  if (this->watched_.empty()) {
    this->start_colour_();
    return;
  }
  for (uint8_t pin : this->watched_)
    this->hardware_.listen(pin, true);
  this->show_(Message::PRESS_REMOTE);
  this->enter_(Phase::IR);
}

void DeviceDetect::loop_ir_() {
  if (millis() - this->phase_start_ > QUESTION_TIMEOUT_MS) {
    this->skip();
    return;
  }
  for (uint8_t pin : this->watched_) {
    if (this->hardware_.edges(pin) < IR_MIN_EDGES)
      continue;
    ESP_LOGI(TAG, "IR receiver on P%u", pin);
    this->hardware_.release_all();
    this->candidates_.apply_ir(pin);
    this->start_colour_();
    return;
  }
}

void DeviceDetect::start_colour_() {
  this->colour_pin_ = this->certain_ ? -1 : this->candidates_.colour_test_pin();
  if (this->colour_pin_ < 0) {
    this->finish_();
    return;
  }
  ESP_LOGI(TAG, "Colour question: P%d on", this->colour_pin_);
  this->hardware_.drive(this->colour_pin_, true);
  if (this->answer_select_ != nullptr)
    this->answer_select_->publish_state(size_t(0));
  this->show_(Message::WHICH_COLOUR);
  this->enter_(Phase::COLOUR);
}

void DeviceDetect::answer(Colour colour) {
  if (this->phase_ != Phase::COLOUR)
    return;
  this->hardware_.drive(this->colour_pin_, false);
  this->candidates_.apply_colour(this->colour_pin_, colour);
  ESP_LOGI(TAG, "P%d showed colour %u, %u devices left", this->colour_pin_, static_cast<unsigned>(colour),
           unsigned(this->candidates_.alive().size()));
  if (this->answer_select_ != nullptr)
    this->answer_select_->publish_state(size_t(0));
  this->start_colour_();
}

void DeviceDetect::skip() {
  switch (this->phase_) {
    case Phase::KIND:
      this->start_button_();
      break;
    case Phase::BUTTON:
      this->hardware_.release_all();
      this->start_ir_();
      break;
    case Phase::IR:
      this->hardware_.release_all();
      this->start_colour_();
      break;
    case Phase::COLOUR:
      this->finish_();
      break;
    default:
      break;
  }
}

void DeviceDetect::finish_() {
  this->hardware_.release_all();
  this->enter_(Phase::DONE);
  const size_t groups = this->candidates_.alive_groups();
  this->detected_ = groups == 1 ? this->first_alive_() : nullptr;
  ESP_LOGI(TAG, "Detection done: %s%s",
           this->detected_ != nullptr ? this->detected_->name.c_str() : this->alive_list_().c_str(),
           this->certain_ ? " (certain)" : "");

  if (this->detected_ == nullptr) {
    this->show_(groups == 0 ? Message::NONE : Message::SEVERAL, "", this->alive_list_());
    return;
  }
  this->show_device_(this->detected_);
  if (this->certain_ && this->auto_install_) {
    this->enter_(Phase::COUNTDOWN);
    this->loop_countdown_();
  } else {
    this->show_(Message::LIKELY, this->detected_names_());
  }
}

// --- choosing and installing --------------------------------------------------------

void DeviceDetect::loop_countdown_() {
  const uint32_t elapsed = millis() - this->phase_start_;
  if (elapsed >= this->auto_install_delay_) {
    this->install();
    return;
  }
  this->show_(Message::CERTAIN, this->detected_names_(), "", (this->auto_install_delay_ - elapsed + 999) / 1000);
}

void DeviceDetect::set_auto_install(bool on) {
  this->auto_install_ = on;
  if (!on && this->phase_ == Phase::COUNTDOWN) {
    this->enter_(Phase::DONE);
    this->show_(Message::LIKELY, this->detected_names_());
  }
}

void DeviceDetect::choose_device(size_t index) {
  if (this->phase_ == Phase::INSTALLING)
    return;
  const auto &all = this->candidates_.all();
  this->chosen_ = index > 0 && index <= all.size() ? &all[index - 1] : nullptr;
  this->show_device_(this->chosen_);
  if (this->chosen_ == nullptr)
    return;

  // A choice ends the questions and the countdown.
  this->hardware_.release_all();
  this->enter_(Phase::DONE);
  this->show_(Message::SELECTED, this->chosen_->name);
}

void DeviceDetect::install() {
  const Candidate *target = this->chosen_ != nullptr ? this->chosen_ : this->detected_;
  if (target == nullptr || this->update_ == nullptr || this->phase_ == Phase::INSTALLING)
    return;
  std::string url = this->manifest_;
  url.replace(url.find("{build}"), 7, target->build);
  url.replace(url.find("{language}"), 10, this->language_);
  ESP_LOGI(TAG, "Installing %s from %s", target->name.c_str(), url.c_str());
  this->hardware_.release_all();
  this->installing_ = target;
  this->show_(Message::INSTALLING, target->name);
  if (!this->update_->install_from(url)) {
    this->show_(Message::INSTALL_FAILED, target->name);
    this->enter_(Phase::DONE);
    return;
  }
  this->enter_(Phase::INSTALLING);
}

void DeviceDetect::loop_installing_() {
  // Success restarts the chip, so the update entity going back to anything
  // but "installing" means the download or the check failed.
  if (this->update_->state != update::UPDATE_STATE_INSTALLING) {
    this->show_(Message::INSTALL_FAILED, this->installing_->name);
    this->enter_(Phase::DONE);
  }
}

// --- texts ------------------------------------------------------------------------

void DeviceDetect::show_(Message message, const std::string &device, const std::string &devices, uint32_t seconds,
                         const std::string &summary) {
  std::string text = this->messages_[static_cast<size_t>(message)];
  auto fill = [&text](const std::string &key, const std::string &value) {
    for (size_t at = text.find(key); at != std::string::npos; at = text.find(key, at + value.size()))
      text.replace(at, key.size(), value);
  };
  fill("{device}", device);
  fill("{devices}", devices);
  fill("{seconds}", std::to_string(seconds));
  fill("{summary}", summary);
  if (this->status_sensor_ != nullptr && this->status_sensor_->get_state() != text)
    this->status_sensor_->publish_state(text);
}

void DeviceDetect::show_device_(const Candidate *candidate) {
  if (this->device_select_ == nullptr)
    return;
  const auto &all = this->candidates_.all();
  this->device_select_->publish_state(candidate == nullptr ? size_t(0) : size_t(candidate - all.data()) + 1);
}

const Candidate *DeviceDetect::first_alive_() const {
  const auto alive = this->candidates_.alive();
  return alive.empty() ? nullptr : alive.front();
}

std::string DeviceDetect::detected_names_() const {
  std::string names;
  for (const Candidate *candidate : this->candidates_.alive())
    names += (names.empty() ? "" : " / ") + candidate->name;
  return names;
}

std::string DeviceDetect::alive_list_() const {
  std::string list;
  for (const Candidate *candidate : this->candidates_.alive())
    list += (list.empty() ? "" : ", ") + candidate->build;
  return list;
}

}  // namespace esphome::device_detect
