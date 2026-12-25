#pragma once

#include <cstddef>
#include <cstdint>
#include <map>
#include <string>
#include <vector>

namespace esphome::light_group {

// Which group a device belongs to, read from a name: "Living Room Light Bar 2" is member 2 of the group
// "Living Room Light Bar". A number is 1 to 99 without a leading zero, after a space: the six characters a
// device name gets from its MAC address ("Light Bar 4f12a9", "... 123456") never count as one.
struct Membership {
  std::string group;
  uint8_t number{0};

  bool empty() const { return this->group.empty(); }

  // The member that shows the light of the whole group.
  bool hosts() const { return !this->group.empty() && this->number == 1; }
};

// `name` without a number is a group of its own name when `whole_name_is_group` (a name typed in as the group),
// none otherwise (the name of a device, which is no group by itself).
Membership membership_of(const std::string &name, bool whole_name_is_group);

// What the light of the group asks every member to show. Levels are 0..1, the white tone in mireds.
enum class LightMode : uint8_t { BRIGHTNESS = 0, COLOUR = 1, WHITE = 2 };

struct LightCommand {
  bool on{false};
  float brightness{1.0f};
  LightMode mode{LightMode::BRIGHTNESS};
  float red{1.0f};
  float green{1.0f};
  float blue{1.0f};
  float mireds{0.0f};
};

enum class MessageType : uint8_t { STATE = 1, HELLO = 2 };

// One UDP packet between the members. A STATE carries a command, a HELLO the name and number of a member,
// so the device with the light of the group can list who is there.
struct Message {
  MessageType type{MessageType::STATE};
  uint32_t sender{0};
  uint32_t sequence{0};
  std::string group;
  LightCommand command;
  std::string label;
  uint8_t number{0};
};

// Which packets are news. A packet can arrive twice or after a newer one, always within moments. A sender that
// restarted counts from 1 again, but starting takes longer than that: whatever it says then is new.
class PacketFilter {
 public:
  // True the first time the packet `sequence` of `sender` arrives and nothing newer came right before it.
  bool accept(uint32_t sender, uint32_t sequence, uint32_t now_ms);

 protected:
  struct Last {
    uint32_t sequence;
    uint32_t time_ms;
  };
  std::map<uint32_t, Last> last_;
};

// The longest group name and label that go into a packet; longer ones are cut.
static const size_t MAX_TEXT_LENGTH = 64;

std::vector<uint8_t> encode(const Message &message);

// False for anything that is not a complete packet of this protocol.
bool decode(const uint8_t *data, size_t length, Message &message);

}  // namespace esphome::light_group
