// Runs the naming rule and the packet format of components/light_group (group_protocol.cpp) line by line, for
// tests/test_light_group.py. One command per line on stdin, one answer per line on stdout:
//
//   name <0|1> <name ...>          membership: "group=<group> number=<n> hosts=<0|1>"
//   state <group> <on> <brightness> <mode> <r> <g> <b> <mireds>    the packet in hex
//   hello <group> <number> <label ...>                             the packet in hex
//   decode <hex>                   "invalid", or the fields of the packet
//   packet <sender> <sequence> <ms>    "new" or "old": what the filter makes of a packet at this time

#include <cstdio>
#include <iostream>
#include <sstream>
#include <string>

#include "group_protocol.h"

using namespace esphome::light_group;

static std::string hex(const std::vector<uint8_t> &data) {
  std::string out;
  char byte[3];
  for (uint8_t value : data) {
    std::snprintf(byte, sizeof(byte), "%02x", value);
    out += byte;
  }
  return out;
}

static std::string rest(std::istringstream &in) {
  std::string text;
  std::getline(in >> std::ws, text);
  return text;
}

int main() {
  PacketFilter filter;
  std::string line;
  while (std::getline(std::cin, line)) {
    std::istringstream in(line);
    std::string command;
    in >> command;
    if (command == "name") {
      int whole;
      in >> whole;
      const Membership membership = membership_of(rest(in), whole != 0);
      std::printf("group=%s number=%u hosts=%d\n", membership.group.c_str(), membership.number, membership.hosts());
    } else if (command == "state") {
      Message message;
      int on, mode;
      in >> message.group >> on >> message.command.brightness >> mode >> message.command.red >> message.command.green >>
          message.command.blue >> message.command.mireds;
      message.command.on = on != 0;
      message.command.mode = static_cast<LightMode>(mode);
      message.sender = 0x11223344;
      message.sequence = 7;
      std::printf("%s\n", hex(encode(message)).c_str());
    } else if (command == "hello") {
      Message message;
      int number;
      message.type = MessageType::HELLO;
      in >> message.group >> number;
      message.number = static_cast<uint8_t>(number);
      message.label = rest(in);
      message.sender = 0x55667788;
      message.sequence = 3;
      std::printf("%s\n", hex(encode(message)).c_str());
    } else if (command == "packet") {
      uint32_t sender, sequence, now;
      in >> sender >> sequence >> now;
      std::printf("%s\n", filter.accept(sender, sequence, now) ? "new" : "old");
    } else if (command == "decode") {
      std::string text;
      in >> text;
      std::vector<uint8_t> data;
      for (size_t i = 0; i + 1 < text.size(); i += 2)
        data.push_back(static_cast<uint8_t>(std::stoi(text.substr(i, 2), nullptr, 16)));
      Message message;
      if (!decode(data.data(), data.size(), message)) {
        std::printf("invalid\n");
        continue;
      }
      if (message.type == MessageType::STATE) {
        const LightCommand &c = message.command;
        std::printf("state group=%s sender=%08x seq=%u on=%d brightness=%.3f mode=%d rgb=%.3f,%.3f,%.3f mireds=%.0f\n",
                    message.group.c_str(), message.sender, message.sequence, c.on, c.brightness,
                    static_cast<int>(c.mode), c.red, c.green, c.blue, c.mireds);
      } else {
        std::printf("hello group=%s sender=%08x seq=%u number=%u label=%s\n", message.group.c_str(), message.sender,
                    message.sequence, message.number, message.label.c_str());
      }
    }
    std::fflush(stdout);
  }
  return 0;
}
