#pragma once

#include <string>
#include <utility>
#include <vector>

namespace esphome::tuya_profile {

// A small JSON reader for what Tuya stores: the device info and the
// datapoint schema. Enough for that, no more (no \u escapes beyond ASCII).
struct JsonValue {
  enum class Type { NONE, BOOL, NUMBER, STRING, ARRAY, OBJECT };

  Type type{Type::NONE};
  bool boolean{false};
  double number{0};
  std::string string;
  std::vector<JsonValue> items;
  std::vector<std::pair<std::string, JsonValue>> members;

  // A member of an object, nullptr when it is missing.
  const JsonValue *get(const std::string &key) const;

  // The member as text or number, `fallback` when it is missing.
  std::string text(const std::string &key, const std::string &fallback = "") const;
  double value(const std::string &key, double fallback = 0) const;
};

// False when `text` is no valid JSON.
bool parse_json(const std::string &text, JsonValue &out);

}  // namespace esphome::tuya_profile
