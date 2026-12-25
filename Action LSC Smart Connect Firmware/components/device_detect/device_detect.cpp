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

// Device lists in the log, split into lines of about this length.
static const size_t LOG_LINE_LENGTH = 160;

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
#if ESPHOME_LOG_LEVEL >= ESPHOME_LOG_LEVEL_DEBUG
  // Only a firmware with debug log explains every device a finding rules
  // out: the reasons cost time and memory the others don't need to spend.
  this->candidates_.set_trace([](const Candidate &dropped, const std::string &reason) {
    ESP_LOGD(TAG, "  out: %s (%s): %s", dropped.build.c_str(), dropped.name.c_str(), reason.c_str());
  });
#endif
  ESP_LOGD(TAG, "Detection starts in %u ms, %u devices for this chip, automatic install %s", unsigned(START_DELAY_MS),
           unsigned(this->candidates_.all().size()), ONOFF(this->auto_install_));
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
  const uint32_t now = millis();
  ESP_LOGD(TAG, "Phase %s -> %s after %u ms", phase_name_(this->phase_), phase_name_(phase),
           unsigned(now - this->phase_start_));
  this->phase_ = phase;
  this->phase_start_ = now;
}

void DeviceDetect::restart() {
  if (this->phase_ == Phase::INSTALLING) {
    ESP_LOGD(TAG, "Restart ignored: an install is running");
    return;
  }
  ESP_LOGI(TAG, "Detection starts with %u devices", unsigned(this->candidates_.all().size()));
  this->hardware_.release_all();
  this->candidates_.reset();
  this->log_candidates_();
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
        this->log_step_(this->probe_.answered()
                            ? "Tuya MCU, " + std::to_string(this->probe_.datapoints().size()) + " datapoints"
                            : std::string("No Tuya MCU"));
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
  const tuya_profile::TuyaConfig &config = this->profile_->config();
  ESP_LOGD(TAG, "Tuya configuration: %u pins, %s, %u LEDs", unsigned(config.pins.size()),
           config.tuya_mcu ? "Tuya MCU" : "no Tuya MCU", unsigned(config.led_count));
  this->certain_ = this->candidates_.apply_tuya_config(config);
  this->log_step_("Tuya configuration");

  // The universal firmware runs the device already: nothing to ask, no pin
  // to touch. The firmware made for the device stays one click away.
  if (this->profile_->universal_active()) {
    ESP_LOGD(TAG, "The universal firmware runs the device, no pin is touched");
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
    ESP_LOGD(TAG, "No Tuya MCU probe: %s",
             this->certain_                           ? "the device is certain"
             : !this->candidates_.tuya_mcu_possible() ? "no device left has one"
                                                      : "a device has something else on its TX pin");
    this->start_pulses_();
    return;
  }
  ESP_LOGD(TAG, "Tuya MCU probe on TX P%d / RX P%d", this->mcu_tx_, this->mcu_rx_);
  this->show_(Message::ASKING_MCU);
  this->probe_.start(&this->hardware_);
  this->enter_(Phase::TUYA_MCU);
}

void DeviceDetect::start_pulses_() {
  this->watched_ = this->certain_ ? std::vector<uint8_t>{} : this->candidates_.pulse_pins();
  if (this->watched_.empty()) {
    ESP_LOGD(TAG, "No energy meter to listen to: %s",
             this->certain_ ? "the device is certain" : "no pin tells the devices left apart");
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
  this->log_pins_("Listening for meter pulses on", this->watched_);
  ESP_LOGD(TAG, "  %u phases of %u ms, a pin pulses with %u edges or more", unsigned(this->phase_sel_.size()),
           unsigned(PULSE_PHASE_MS), unsigned(PULSE_MIN_EDGES));
  this->phase_edges_.clear();
  this->enter_(Phase::PULSES);
  this->enter_pulse_phase_(0);
}

void DeviceDetect::enter_pulse_phase_(size_t phase) {
  ESP_LOGD(TAG, "Pulse phase %u of %u: %s", unsigned(phase + 1), unsigned(this->phase_sel_.size()),
           this->phase_sel_[phase] < 0 ? "every SEL pin low"
                                       : ("SEL P" + std::to_string(this->phase_sel_[phase]) + " high").c_str());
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
      ESP_LOGI(TAG, "P%u: %u edges while %s%s%s", this->watched_[i], unsigned(edges_in_phase),
               this->phase_sel_[p] < 0 ? "every SEL pin is low"
                                       : ("P" + std::to_string(this->phase_sel_[p]) + " is high").c_str(),
               observation.pulsing.back() ? ", pulsing" : "", observation.reliable ? "" : " (floating, not counted)");
    }
    observations.push_back(observation);
  }
  this->hardware_.release_all();
  this->candidates_.apply_pulses(this->phase_sel_, observations);
  this->log_step_("Energy meter pulses");
  this->start_kind_();
}

void DeviceDetect::start_kind_() {
  if (this->certain_ || !this->candidates_.kinds_differ()) {
    ESP_LOGD(TAG, "No kind question: %s",
             this->certain_ ? "the device is certain" : "the devices left are all of one kind");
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
  this->log_step_(std::string("Kind ") + kind_name(kind));
  this->start_button_();
}

void DeviceDetect::start_button_() {
  this->watched_ = this->certain_ ? std::vector<uint8_t>{} : this->candidates_.button_pins();
  if (this->watched_.empty()) {
    ESP_LOGD(TAG, "No button question: %s",
             this->certain_ ? "the device is certain" : "no button pin tells the devices left apart");
    this->start_ir_();
    return;
  }
  this->log_pins_("Waiting for a button on", this->watched_);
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
    if (this->low_since_[i] == 0) {
      ESP_LOGV(TAG, "P%u went low", this->watched_[i]);
      this->low_since_[i] = now;
    }
    if (now - this->low_since_[i] < BUTTON_LOW_MS)
      continue;
    const uint8_t pin = this->watched_[i];
    this->hardware_.release_all();
    this->candidates_.apply_button(pin);
    this->log_step_("Button on P" + std::to_string(pin));
    this->start_ir_();
    return;
  }
}

void DeviceDetect::start_ir_() {
  this->watched_ = this->certain_ ? std::vector<uint8_t>{} : this->candidates_.ir_pins();
  if (this->watched_.empty()) {
    ESP_LOGD(TAG, "No remote question: %s",
             this->certain_ ? "the device is certain" : "no IR pin tells the devices left apart");
    this->start_colour_();
    return;
  }
  this->log_pins_("Waiting for the IR remote on", this->watched_);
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
    ESP_LOGD(TAG, "P%u: %u edges", pin, unsigned(this->hardware_.edges(pin)));
    this->hardware_.release_all();
    this->candidates_.apply_ir(pin);
    this->log_step_("IR receiver on P" + std::to_string(pin));
    this->start_colour_();
    return;
  }
}

void DeviceDetect::start_colour_() {
  this->colour_pin_ = this->certain_ ? -1 : this->candidates_.colour_test_pin();
  if (this->colour_pin_ < 0) {
    ESP_LOGD(TAG, "No colour question: %s",
             this->certain_ ? "the device is certain" : "no pin that may be switched on tells the devices left apart");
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
  this->log_step_("P" + std::to_string(this->colour_pin_) + " showed " + colour_name(colour));
  if (this->answer_select_ != nullptr)
    this->answer_select_->publish_state(size_t(0));
  this->start_colour_();
}

void DeviceDetect::skip() {
  ESP_LOGD(TAG, "%s skipped after %u ms", phase_name_(this->phase_), unsigned(millis() - this->phase_start_));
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
  ESP_LOGD(TAG, "%u devices left, %u firmwares, automatic install %s", unsigned(this->candidates_.alive().size()),
           unsigned(groups), ONOFF(this->auto_install_));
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
  ESP_LOGD(TAG, "Automatic install %s", ONOFF(on));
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
  ESP_LOGI(TAG, "Chosen by hand: %s (%s)", this->chosen_->name.c_str(), this->chosen_->build.c_str());

  // A choice ends the questions and the countdown.
  this->hardware_.release_all();
  this->enter_(Phase::DONE);
  this->show_(Message::SELECTED, this->chosen_->name);
}

void DeviceDetect::install() {
  const Candidate *target = this->chosen_ != nullptr ? this->chosen_ : this->detected_;
  if (target == nullptr || this->update_ == nullptr || this->phase_ == Phase::INSTALLING) {
    ESP_LOGD(TAG, "Nothing to install: %s",
             target == nullptr          ? "no device detected or chosen"
             : this->update_ == nullptr ? "no update component"
                                        : "an install is running");
    return;
  }
  std::string url = this->manifest_;
  url.replace(url.find("{build}"), 7, target->build);
  ESP_LOGI(TAG, "Installing %s from %s", target->name.c_str(), url.c_str());
  this->hardware_.release_all();
  this->installing_ = target;
  this->show_(Message::INSTALLING, target->name);
  if (!this->update_->install_from(url)) {
    ESP_LOGW(TAG, "Install of %s failed: no usable manifest", target->build.c_str());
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
    ESP_LOGW(TAG, "Install of %s failed after %u ms, see release_update", this->installing_->build.c_str(),
             unsigned(millis() - this->phase_start_));
    this->show_(Message::INSTALL_FAILED, this->installing_->name);
    this->enter_(Phase::DONE);
  }
}

// --- texts ------------------------------------------------------------------------

void DeviceDetect::show_(Message message, const std::string &device, const std::string &devices, uint32_t seconds,
                         const std::string &summary) {
  const std::string &original = this->messages_[static_cast<size_t>(message)];
  std::string text = this->translator_ != nullptr ? this->translator_(original.c_str()) : original;
  auto fill = [&text](const std::string &key, const std::string &value) {
    for (size_t at = text.find(key); at != std::string::npos; at = text.find(key, at + value.size()))
      text.replace(at, key.size(), value);
  };
  fill("{device}", device);
  fill("{devices}", devices);
  fill("{seconds}", std::to_string(seconds));
  fill("{summary}", summary);
  if (this->status_sensor_ != nullptr && this->status_sensor_->get_state() != text) {
    ESP_LOGD(TAG, "Status: %s", text.c_str());
    this->status_sensor_->publish_state(text);
  }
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

// --- the debug log ----------------------------------------------------------------

const char *DeviceDetect::phase_name_(Phase phase) {
  static const char *const NAMES[] = {"idle",          "Tuya configuration", "Tuya MCU",        "pulses",
                                      "kind question", "button question",    "remote question", "colour question",
                                      "done",          "countdown",          "installing"};
  const size_t index = static_cast<size_t>(phase);
  return index < sizeof(NAMES) / sizeof(NAMES[0]) ? NAMES[index] : "?";
}

void DeviceDetect::log_step_(const std::string &finding) const {
  ESP_LOGI(TAG, "%s: %u devices left, %u firmwares%s", finding.c_str(), unsigned(this->candidates_.alive().size()),
           unsigned(this->candidates_.alive_groups()), this->certain_ ? ", certain" : "");
#if ESPHOME_LOG_LEVEL >= ESPHOME_LOG_LEVEL_VERBOSE
  std::string line;
  for (const Candidate *candidate : this->candidates_.alive()) {
    line += (line.empty() ? "" : ", ") + candidate->build;
    if (line.size() >= LOG_LINE_LENGTH) {
      ESP_LOGV(TAG, "  left: %s", line.c_str());
      line.clear();
    }
  }
  if (!line.empty())
    ESP_LOGV(TAG, "  left: %s", line.c_str());
#endif
}

// Every device as the detection sees it, once per start: what a finding is
// compared against.
void DeviceDetect::log_candidates_() const {
#if ESPHOME_LOG_LEVEL >= ESPHOME_LOG_LEVEL_VERY_VERBOSE
  for (const Candidate &candidate : this->candidates_.all()) {
    std::string pins;
    for (const Pin &pin : candidate.pins)
      pins += " P" + std::to_string(pin.number) + "=" + role_name(pin.role) +
              (pin.order > 1 ? std::to_string(pin.order) : "");
    std::string datapoints;
    for (uint8_t datapoint : candidate.datapoints)
      datapoints += (datapoints.empty() ? " DPs " : ",") + std::to_string(datapoint);
    ESP_LOGVV(TAG, "  %s %s:%s%s%s", kind_name(candidate.kind), candidate.build.c_str(), pins.c_str(),
              datapoints.c_str(),
              candidate.led_count > 0 ? (" LEDs " + std::to_string(candidate.led_count)).c_str() : "");
  }
#endif
}

void DeviceDetect::log_pins_(const char *what, const std::vector<uint8_t> &pins) const {
#if ESPHOME_LOG_LEVEL >= ESPHOME_LOG_LEVEL_DEBUG
  std::string list;
  for (uint8_t pin : pins)
    list += " P" + std::to_string(pin) + (this->candidates_.may_pull_up(pin) ? "" : " (no pull-up)");
  ESP_LOGD(TAG, "%s%s", what, list.c_str());
#endif
}

}  // namespace esphome::device_detect
