#pragma once

#include <map>
#include <string>
#include <vector>

#include "esphome/components/light/light_output.h"
#include "esphome/components/light/light_state.h"
#include "esphome/components/text/text.h"
#include "esphome/components/text_sensor/text_sensor.h"
#include "esphome/components/udp/udp_component.h"
#include "esphome/core/component.h"

#include "group_protocol.h"

namespace esphome::light_group {

// Lights of several devices as one, without Home Assistant and without YAML.
//
// A device belongs to a group by the text "Light Group" (typed in on the device) or, when that is empty, by its
// name: "Living Room Light Bar 1" and "Living Room Light Bar 2" are the members 1 and 2 of "Living Room Light Bar".
// Member 1 shows one more light, named after the group: switching it switches every member, by UDP broadcast in
// the local network. The lights of the members stay lights of their own.
class LightGroup final : public Component, public light::LightRemoteValuesListener {
 public:
  void setup() override;
  void dump_config() override;

  // After the template text restored its value, before the API hands out the names.
  float get_setup_priority() const override { return setup_priority::HARDWARE - 1.0f; }

  void set_light(light::LightState *light) { this->light_ = light; }
  void set_group_light(light::LightState *light) { this->group_light_ = light; }
  void set_udp(udp::UDPComponent *udp) { this->udp_ = udp; }
  void set_group_text(text::Text *text) { this->group_text_ = text; }
  void set_members_sensor(text_sensor::TextSensor *sensor) { this->members_sensor_ = sensor; }

  // A packet from the network (udp on_receive).
  void handle(const std::vector<uint8_t> &data);

  // The light of the group got new values: tell every member.
  void on_light_remote_values_update() override;

  // The traits of the light of the group: those of the light of this device.
  light::LightTraits light_traits() const;

 protected:
  struct Member {
    std::string label;
    uint8_t number;
    uint32_t last_seen;
  };

  Membership read_membership_() const;
  std::string label_() const;
  void membership_changed_();
  void apply_(light::LightState *light, const LightCommand &command);
  LightCommand command_of_(const light::LightColorValues &values) const;
  void send_(Message message);
  void say_hello_();
  void remember_(const Message &message);
  void publish_members_();

  light::LightState *light_{nullptr};
  light::LightState *group_light_{nullptr};
  udp::UDPComponent *udp_{nullptr};
  text::Text *group_text_{nullptr};
  text_sensor::TextSensor *members_sensor_{nullptr};

  Membership membership_;
  uint32_t id_{0};
  uint32_t sequence_{0};

  // The newest packet of every sender: a packet that arrives twice or late is dropped.
  std::map<uint32_t, uint32_t> last_sequence_;

  // The members heard, on the device with the light of the group.
  std::map<uint32_t, Member> members_;

  // The light of the group sends nothing while it restores its state at start-up or takes over a command of
  // another device: only what someone does with it goes out.
  bool armed_{false};
  bool applying_{false};
};

// The light of the group: no hardware of its own, its values go to the members.
class GroupLightOutput final : public light::LightOutput {
 public:
  void set_group(LightGroup *group) { this->group_ = group; }
  light::LightTraits get_traits() override { return this->group_->light_traits(); }
  void write_state(light::LightState *state) override {}

 protected:
  LightGroup *group_{nullptr};
};

}  // namespace esphome::light_group
