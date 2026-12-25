#include "light_group.h"

#include <algorithm>

#include "esphome/components/localization/localization.h"
#include "esphome/core/application.h"
#include "esphome/core/hal.h"
#include "esphome/core/helpers.h"
#include "esphome/core/log.h"

namespace esphome::light_group {

static const char *const TAG = "light_group";

// Every member says who it is this often; the device with the light of the group forgets a member it has not
// heard for three times as long.
static const uint32_t HELLO_INTERVAL_MS = 60000;
static const uint32_t MEMBER_TIMEOUT_MS = 3 * HELLO_INTERVAL_MS;

// The light of the group only sends after this time: until then it is restoring its state.
static const uint32_t ARM_DELAY_MS = 5000;

// A command is sent once more after this time.
static const uint32_t REPEAT_DELAY_MS = 150;

// --- set up ------------------------------------------------------------------------------------------------

void LightGroup::setup() {
  char mac[MAC_ADDRESS_BUFFER_SIZE];
  get_mac_address_into_buffer(mac);
  this->id_ = fnv1_hash(mac);
  this->membership_ = this->read_membership_();
  const bool hosts = this->membership_.hosts();

  // Only member 1 shows the light of the group and the list of members; it carries the name of the group.
  if (this->group_light_ != nullptr) {
    if (hosts) {
      localization::Localization::set_entity_name(this->group_light_, this->membership_.group);
      this->group_light_->add_remote_values_listener(this);
    } else {
      this->group_light_->set_internal(true);
    }
  }
  if (this->members_sensor_ != nullptr && !hosts)
    this->members_sensor_->set_internal(true);

  if (this->group_text_ != nullptr)
    this->group_text_->add_on_state_callback([this](const std::string &) { this->membership_changed_(); });
  this->set_timeout(ARM_DELAY_MS, [this]() { this->armed_ = true; });
  this->set_interval(HELLO_INTERVAL_MS, [this]() { this->say_hello_(); });
  this->set_timeout(ARM_DELAY_MS, [this]() { this->say_hello_(); });
  if (hosts)
    this->publish_members_();
}

void LightGroup::dump_config() {
  ESP_LOGCONFIG(TAG, "Light group:\n  Group: %s\n  Member: %u%s",
                this->membership_.empty() ? "none" : this->membership_.group.c_str(), this->membership_.number,
                this->membership_.hosts() ? " (shows the light of the group)" : "");
}

// The text typed in on the device first, the name of the device otherwise.
Membership LightGroup::read_membership_() const {
  if (this->group_text_ != nullptr && !this->group_text_->state.empty())
    return membership_of(this->group_text_->state, true);
  return membership_of(App.get_friendly_name(), false);
}

std::string LightGroup::label_() const {
  if (this->group_text_ != nullptr && !this->group_text_->state.empty())
    return this->group_text_->state;
  return App.get_friendly_name();
}

// A new group name takes effect at once. Whether this device shows the light of the group is fixed while it
// starts (Home Assistant reads the entities then), so a change of that restarts it.
void LightGroup::membership_changed_() {
  const Membership membership = this->read_membership_();
  const bool restart = membership.hosts() != this->membership_.hosts() ||
                       (membership.hosts() && membership.group != this->membership_.group);
  ESP_LOGI(TAG, "Group: %s, member %u%s", membership.empty() ? "none" : membership.group.c_str(), membership.number,
           restart ? ", restarting to show the light of the group as it is now" : "");
  this->membership_ = membership;
  this->members_.clear();
  if (restart) {
    this->set_timeout(1000, []() { App.safe_reboot(); });
    return;
  }
  this->say_hello_();
}

// --- the light of the group --------------------------------------------------------------------------------

light::LightTraits LightGroup::light_traits() const {
  return this->light_ != nullptr ? this->light_->get_traits() : light::LightTraits();
}

LightCommand LightGroup::command_of_(const light::LightColorValues &values) const {
  LightCommand command;
  command.on = values.is_on();
  command.brightness = values.get_brightness();
  const light::ColorMode mode = values.get_color_mode();
  const bool white = mode == light::ColorMode::COLOR_TEMPERATURE || mode == light::ColorMode::COLD_WARM_WHITE ||
                     mode == light::ColorMode::WHITE;
  if (white) {
    command.mode = LightMode::WHITE;
    command.mireds = values.get_color_temperature();
  } else if (values.get_color_mode() & light::ColorCapability::RGB) {
    command.mode = LightMode::COLOUR;
    command.red = values.get_red();
    command.green = values.get_green();
    command.blue = values.get_blue();
  }
  return command;
}

void LightGroup::on_light_remote_values_update() {
  if (!this->armed_ || this->applying_ || this->membership_.empty())
    return;
  const LightCommand command = this->command_of_(this->group_light_->remote_values);
  ESP_LOGD(TAG, "Group light: %s, sending to %s", command.on ? "on" : "off", this->membership_.group.c_str());
  Message message;
  message.type = MessageType::STATE;
  message.command = command;
  this->send_(message);
  this->apply_(this->light_, command);
}

// A member shows what the group asks for as far as its light can: a light without colours takes the
// brightness, one without a white tone keeps its own.
void LightGroup::apply_(light::LightState *light, const LightCommand &command) {
  if (light == nullptr)
    return;
  auto call = light->make_call();
  call.set_state(command.on);
  if (command.on) {
    const light::LightTraits traits = light->get_traits();
    call.set_brightness(command.brightness);
    call.set_effect(static_cast<uint32_t>(0));
    if (command.mode == LightMode::COLOUR && traits.supports_color_capability(light::ColorCapability::RGB)) {
      call.set_rgb(command.red, command.green, command.blue);
    } else if (command.mode == LightMode::WHITE &&
               traits.supports_color_capability(light::ColorCapability::COLOR_TEMPERATURE)) {
      call.set_color_temperature(
          std::max(traits.get_min_mireds(), std::min(traits.get_max_mireds(), command.mireds)));
    } else if (command.mode == LightMode::WHITE && traits.supports_color_mode(light::ColorMode::WHITE)) {
      call.set_color_mode(light::ColorMode::WHITE);
    }
  }
  call.perform();
}

// --- the network ----------------------------------------------------------------------------------------------

void LightGroup::send_(Message message) {
  if (this->udp_ == nullptr || this->membership_.empty())
    return;
  message.sender = this->id_;
  message.sequence = ++this->sequence_;
  message.group = this->membership_.group;
  const std::vector<uint8_t> packet = encode(message);
  this->udp_->send_packet(packet);

  // Nobody confirms a broadcast. A command goes out twice, a member that got the first one drops the second;
  // a newer command takes the place of a repetition that is still waiting.
  if (message.type == MessageType::STATE)
    this->set_timeout("repeat", REPEAT_DELAY_MS, [this, packet]() { this->udp_->send_packet(packet); });
}

void LightGroup::say_hello_() {
  if (this->membership_.empty())
    return;
  Message message;
  message.type = MessageType::HELLO;
  message.label = this->label_();
  message.number = this->membership_.number;
  this->send_(message);
  if (this->membership_.hosts()) {
    message.sender = this->id_;
    this->remember_(message);
  }
}

void LightGroup::handle(const std::vector<uint8_t> &data) {
  Message message;
  if (!decode(data.data(), data.size(), message) || message.sender == this->id_ || this->membership_.empty() ||
      message.group != this->membership_.group || !this->filter_.accept(message.sender, message.sequence, millis()))
    return;

  if (message.type == MessageType::HELLO) {
    if (this->membership_.hosts())
      this->remember_(message);
    return;
  }
  ESP_LOGD(TAG, "%s: %s, said by %08X", message.group.c_str(), message.command.on ? "on" : "off",
           unsigned(message.sender));
  this->apply_(this->light_, message.command);

  // Another device shows the light of the group too (two members 1): it follows without sending again.
  if (this->membership_.hosts() && this->group_light_ != nullptr) {
    this->applying_ = true;
    this->apply_(this->group_light_, message.command);
    this->applying_ = false;
  }
}

// --- who is there ---------------------------------------------------------------------------------------------

void LightGroup::remember_(const Message &message) {
  this->members_[message.sender] = Member{message.label, message.number, millis()};
  this->publish_members_();
}

void LightGroup::publish_members_() {
  if (this->members_sensor_ == nullptr || !this->membership_.hosts())
    return;
  const uint32_t now = millis();
  std::vector<const Member *> present;
  for (auto it = this->members_.begin(); it != this->members_.end();) {
    if (now - it->second.last_seen > MEMBER_TIMEOUT_MS) {
      it = this->members_.erase(it);
      continue;
    }
    present.push_back(&it->second);
    ++it;
  }
  std::sort(present.begin(), present.end(), [](const Member *a, const Member *b) {
    return a->number != b->number ? a->number < b->number : a->label < b->label;
  });
  std::string text = std::to_string(present.size());
  for (size_t i = 0; i < present.size(); i++)
    text += (i == 0 ? ": " : ", ") + present[i]->label;
  if (text.size() > 250)
    text = text.substr(0, 247) + "...";
  if (this->members_sensor_->get_state() != text)
    this->members_sensor_->publish_state(text);
}

}  // namespace esphome::light_group
