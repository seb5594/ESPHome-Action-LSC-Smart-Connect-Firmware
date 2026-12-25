#include "group_protocol.h"

#include <algorithm>
#include <cctype>
#include <iterator>

namespace esphome::light_group {

// "LG", then the version: a packet of another protocol or a later version is left alone.
static const uint8_t MAGIC_0 = 'L';
static const uint8_t MAGIC_1 = 'G';
static const uint8_t VERSION = 1;

// Levels travel as 0..1000.
static const float LEVEL_SCALE = 1000.0f;

// A second copy or a late packet arrives within this time, a sender is not back from a restart that fast.
static const uint32_t REORDER_TIME_MS = 2000;

static std::string trimmed(const std::string &text) {
  const size_t start = text.find_first_not_of(' ');
  if (start == std::string::npos)
    return "";
  return text.substr(start, text.find_last_not_of(' ') - start + 1);
}

Membership membership_of(const std::string &name, bool whole_name_is_group) {
  Membership membership;
  const std::string text = trimmed(name);
  const size_t space = text.find_last_of(' ');
  if (space != std::string::npos && space > 0) {
    const std::string digits = text.substr(space + 1);
    const bool number = !digits.empty() && digits.size() <= 2 && digits[0] != '0' &&
                        std::all_of(digits.begin(), digits.end(), [](unsigned char c) { return std::isdigit(c); });
    if (number) {
      membership.group = trimmed(text.substr(0, space));
      membership.number = static_cast<uint8_t>(std::stoi(digits));
      return membership;
    }
  }
  if (whole_name_is_group)
    membership.group = text;
  return membership;
}

bool PacketFilter::accept(uint32_t sender, uint32_t sequence, uint32_t now_ms) {
  // Only what was heard a moment ago matters, the rest is forgotten.
  for (auto it = this->last_.begin(); it != this->last_.end();)
    it = now_ms - it->second.time_ms > REORDER_TIME_MS ? this->last_.erase(it) : std::next(it);

  const auto last = this->last_.find(sender);
  if (last != this->last_.end() && sequence <= last->second.sequence)
    return false;
  this->last_[sender] = {sequence, now_ms};
  return true;
}

// --- the packet ----------------------------------------------------------------------------------------------

static void put_u16(std::vector<uint8_t> &out, uint16_t value) {
  out.push_back(value & 0xFF);
  out.push_back(value >> 8);
}

static void put_u32(std::vector<uint8_t> &out, uint32_t value) {
  for (int i = 0; i < 4; i++)
    out.push_back((value >> (8 * i)) & 0xFF);
}

static void put_level(std::vector<uint8_t> &out, float level) {
  put_u16(out, static_cast<uint16_t>(std::max(0.0f, std::min(1.0f, level)) * LEVEL_SCALE + 0.5f));
}

static void put_text(std::vector<uint8_t> &out, const std::string &text) {
  const size_t length = std::min(text.size(), MAX_TEXT_LENGTH);
  out.push_back(static_cast<uint8_t>(length));
  out.insert(out.end(), text.begin(), text.begin() + length);
}

std::vector<uint8_t> encode(const Message &message) {
  std::vector<uint8_t> out = {MAGIC_0, MAGIC_1, VERSION, static_cast<uint8_t>(message.type)};
  put_u32(out, message.sender);
  put_u32(out, message.sequence);
  put_text(out, message.group);
  if (message.type == MessageType::STATE) {
    const LightCommand &command = message.command;
    out.push_back(command.on ? 1 : 0);
    put_level(out, command.brightness);
    out.push_back(static_cast<uint8_t>(command.mode));
    put_level(out, command.red);
    put_level(out, command.green);
    put_level(out, command.blue);
    put_u16(out, static_cast<uint16_t>(std::max(0.0f, std::min(65535.0f, command.mireds)) + 0.5f));
  } else {
    put_text(out, message.label);
    out.push_back(message.number);
  }
  return out;
}

// Reads from a packet, everything checked against its end.
class Reader {
 public:
  Reader(const uint8_t *data, size_t length) : data_(data), length_(length) {}

  bool ok() const { return this->ok_; }
  bool at_end() const { return this->position_ == this->length_; }

  uint8_t u8() {
    if (!this->need_(1))
      return 0;
    return this->data_[this->position_++];
  }
  uint16_t u16() {
    if (!this->need_(2))
      return 0;
    const uint16_t value = this->data_[this->position_] | this->data_[this->position_ + 1] << 8;
    this->position_ += 2;
    return value;
  }
  uint32_t u32() {
    if (!this->need_(4))
      return 0;
    uint32_t value = 0;
    for (int i = 0; i < 4; i++)
      value |= static_cast<uint32_t>(this->data_[this->position_ + i]) << (8 * i);
    this->position_ += 4;
    return value;
  }
  float level() { return std::min(1.0f, this->u16() / LEVEL_SCALE); }
  std::string text() {
    const uint8_t length = this->u8();
    if (length > MAX_TEXT_LENGTH || !this->need_(length))
      return "";
    std::string value(reinterpret_cast<const char *>(this->data_ + this->position_), length);
    this->position_ += length;
    return value;
  }

 protected:
  bool need_(size_t bytes) {
    this->ok_ = this->ok_ && this->position_ + bytes <= this->length_;
    return this->ok_;
  }

  const uint8_t *data_;
  size_t length_;
  size_t position_{0};
  bool ok_{true};
};

bool decode(const uint8_t *data, size_t length, Message &message) {
  Reader in(data, length);
  if (in.u8() != MAGIC_0 || in.u8() != MAGIC_1 || in.u8() != VERSION)
    return false;
  const uint8_t type = in.u8();
  if (type != static_cast<uint8_t>(MessageType::STATE) && type != static_cast<uint8_t>(MessageType::HELLO))
    return false;
  message = Message{};
  message.type = static_cast<MessageType>(type);
  message.sender = in.u32();
  message.sequence = in.u32();
  message.group = in.text();
  if (message.type == MessageType::STATE) {
    LightCommand &command = message.command;
    command.on = in.u8() != 0;
    command.brightness = in.level();
    const uint8_t mode = in.u8();
    command.mode = mode <= 2 ? static_cast<LightMode>(mode) : LightMode::BRIGHTNESS;
    command.red = in.level();
    command.green = in.level();
    command.blue = in.level();
    command.mireds = in.u16();
  } else {
    message.label = in.text();
    message.number = in.u8();
  }
  return in.ok() && in.at_end() && !message.group.empty();
}

}  // namespace esphome::light_group
