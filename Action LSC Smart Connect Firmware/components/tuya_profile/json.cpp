#include "json.h"

#include <cctype>
#include <cstdio>
#include <cstdlib>

namespace esphome::tuya_profile {

const JsonValue *JsonValue::get(const std::string &key) const {
  for (const auto &member : this->members)
    if (member.first == key)
      return &member.second;
  return nullptr;
}

std::string JsonValue::text(const std::string &key, const std::string &fallback) const {
  const JsonValue *found = this->get(key);
  if (found == nullptr)
    return fallback;
  if (found->type == Type::STRING)
    return found->string;
  if (found->type == Type::NUMBER) {
    char buffer[24];
    snprintf(buffer, sizeof(buffer), "%g", found->number);
    return buffer;
  }
  return fallback;
}

double JsonValue::value(const std::string &key, double fallback) const {
  const JsonValue *found = this->get(key);
  if (found == nullptr)
    return fallback;
  if (found->type == Type::NUMBER)
    return found->number;
  if (found->type == Type::STRING)
    return std::atof(found->string.c_str());
  return fallback;
}

namespace {

class Parser {
 public:
  explicit Parser(const std::string &text) : text_(text) {}

  bool parse(JsonValue &out) {
    if (!this->value_(out, 0))
      return false;
    this->space_();
    return this->at_ == this->text_.size();
  }

 protected:
  // Deeper than any Tuya JSON gets; guards the stack against broken input.
  static const int MAX_DEPTH = 16;

  void space_() {
    while (this->at_ < this->text_.size() && std::isspace(static_cast<unsigned char>(this->text_[this->at_])))
      this->at_++;
  }

  bool take_(char c) {
    this->space_();
    if (this->at_ < this->text_.size() && this->text_[this->at_] == c) {
      this->at_++;
      return true;
    }
    return false;
  }

  bool word_(const char *word) {
    const std::string expected = word;
    if (this->text_.compare(this->at_, expected.size(), expected) != 0)
      return false;
    this->at_ += expected.size();
    return true;
  }

  bool string_(std::string &out) {
    if (!this->take_('"'))
      return false;
    while (this->at_ < this->text_.size()) {
      char c = this->text_[this->at_++];
      if (c == '"')
        return true;
      if (c == '\\' && this->at_ < this->text_.size()) {
        c = this->text_[this->at_++];
        switch (c) {
          case 'n':
            c = '\n';
            break;
          case 't':
            c = '\t';
            break;
          case 'r':
            c = '\r';
            break;
          case 'u': {
            const long code = std::strtol(this->text_.substr(this->at_, 4).c_str(), nullptr, 16);
            this->at_ += 4;
            c = code < 0x80 ? static_cast<char>(code) : '?';
            break;
          }
          default:
            break;
        }
      }
      out += c;
    }
    return false;
  }

  bool value_(JsonValue &out, int depth) {
    if (depth > MAX_DEPTH)
      return false;
    this->space_();
    if (this->at_ >= this->text_.size())
      return false;
    const char c = this->text_[this->at_];
    if (c == '"') {
      out.type = JsonValue::Type::STRING;
      return this->string_(out.string);
    }
    if (c == '{') {
      this->at_++;
      out.type = JsonValue::Type::OBJECT;
      if (this->take_('}'))
        return true;
      do {
        std::string key;
        JsonValue member;
        if (!this->string_(key) || !this->take_(':') || !this->value_(member, depth + 1))
          return false;
        out.members.emplace_back(std::move(key), std::move(member));
      } while (this->take_(','));
      return this->take_('}');
    }
    if (c == '[') {
      this->at_++;
      out.type = JsonValue::Type::ARRAY;
      if (this->take_(']'))
        return true;
      do {
        JsonValue item;
        if (!this->value_(item, depth + 1))
          return false;
        out.items.push_back(std::move(item));
      } while (this->take_(','));
      return this->take_(']');
    }
    if (this->word_("true") || this->word_("false")) {
      out.type = JsonValue::Type::BOOL;
      out.boolean = c == 't';
      return true;
    }
    if (this->word_("null")) {
      out.type = JsonValue::Type::NONE;
      return true;
    }
    char *end = nullptr;
    out.number = std::strtod(this->text_.c_str() + this->at_, &end);
    if (end == this->text_.c_str() + this->at_)
      return false;
    out.type = JsonValue::Type::NUMBER;
    this->at_ = end - this->text_.c_str();
    return true;
  }

  const std::string &text_;
  size_t at_{0};
};

}  // namespace

bool parse_json(const std::string &text, JsonValue &out) {
  out = JsonValue{};
  return Parser(text).parse(out);
}

}  // namespace esphome::tuya_profile
