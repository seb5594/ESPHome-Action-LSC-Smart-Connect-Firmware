#include "localization.h"

#include "esphome/core/application.h"
#include "esphome/core/hal.h"
#include "esphome/core/helpers.h"
#include "esphome/core/log.h"

#include <algorithm>
#include <cstdlib>
#include <cstring>

namespace esphome::localization {

static const char *const TAG = "localization";

Localization *Localization::instance_ = nullptr;

// --- reading the protected name of an entity ---------------------------------------
//
// ESPHome fixes the name of an entity when it registers it and offers no way to
// change it. The key (a hash of the English name, computed at compile time and
// what Home Assistant keeps the entity by) stays the same, so only the name
// changes. The member pointer is taken through an explicit instantiation, which
// the language allows to name private members.

template<typename Tag, typename Tag::type Member> struct Access {
  friend typename Tag::type access(Tag) { return Member; }
};
struct EntityNameTag {
  using type = StringRef EntityBase::*;
  friend type access(EntityNameTag);
};
template struct Access<EntityNameTag, &EntityBase::name_>;

// --- component -----------------------------------------------------------------------

void Localization::add_language(const char *code, const char *name, const Entry *entries, size_t count) {
  this->languages_.push_back({code, name, entries, count});
}

const char *Localization::language_name(size_t index) const {
  if (index == 0)
    return "English";
  return index <= this->languages_.size() ? this->languages_[index - 1].name : "";
}

void Localization::setup() {
  instance_ = this;
  this->pref_ = global_preferences->make_preference<uint8_t>(fnv1_hash("lsc_firmware_language"));
  uint8_t stored = 0;
  if (this->pref_.load(&stored) && stored < this->language_count())
    this->active_ = stored;
  else
    this->active_ = this->default_ < this->language_count() ? this->default_ : 0;
  this->apply_();
}

void Localization::dump_config() {
  ESP_LOGCONFIG(TAG, "Localization:");
  ESP_LOGCONFIG(TAG, "  Language: %s (%u of %u)", this->language_name(this->active_), this->active_ + 1,
                (unsigned) this->language_count());
}

void Localization::set_language(uint8_t index) {
  if (index >= this->language_count() || index == this->active_)
    return;
  this->pref_.save(&index);
  global_preferences->sync();
  ESP_LOGI(TAG, "Language set to %s, restarting", this->language_name(index));
  // Let the new select state go out first.
  this->set_timeout(1000, []() { App.safe_reboot(); });
}

const char *Localization::translate(const char *text) const {
  if (this->active_ == 0 || text == nullptr)
    return text;
  const Language &language = this->languages_[this->active_ - 1];
  const Entry *begin = language.entries, *end = begin + language.count;
  const Entry *found = std::lower_bound(begin, end, text, [](const Entry &entry, const char *key) {
    return strcmp(entry.en, key) < 0;
  });
  return found != end && strcmp(found->en, text) == 0 ? found->text : text;
}

void Localization::rename_(EntityBase *entity) const {
  const StringRef &current = entity->get_name();
  if (current.empty() || !entity->has_own_name())
    return;
  const char *translated = this->translate(current.c_str());
  if (translated != current.c_str()) {
    entity->*access(EntityNameTag()) = StringRef(translated);
    return;
  }
  // "Socket 2": the name without the number is the text, the number is kept.
  // The new text is built once and lives as long as the device runs.
  const char *name = current.c_str();
  size_t length = current.size(), digits = 0;
  while (digits < length && name[length - 1 - digits] >= '0' && name[length - 1 - digits] <= '9')
    digits++;
  if (digits == 0 || digits == length || name[length - digits - 1] != ' ')
    return;
  std::string base(name, length - digits - 1);
  const char *base_translated = this->translate(base.c_str());
  if (strcmp(base_translated, base.c_str()) == 0)
    return;
  std::string *name_text = new std::string(base_translated);  // NOLINT: never freed on purpose
  name_text->append(name + length - digits - 1);
  entity->*access(EntityNameTag()) = StringRef(*name_text);
}

void Localization::apply_() {
  if (this->active_ == 0)
    return;
#define ENTITY_TYPE_(type, singular, plural, count, upper) \
  for (auto *entity : App.get_##plural()) \
    this->rename_(entity);
#define ENTITY_CONTROLLER_TYPE_(type, singular, plural, count, upper, callback) \
  ENTITY_TYPE_(type, singular, plural, count, upper)
#include "esphome/core/entity_types.h"
#undef ENTITY_TYPE_
#undef ENTITY_CONTROLLER_TYPE_
}

void Localization::set_entity_name(EntityBase *entity, const std::string &name) {
  std::string *text = new std::string(name);  // NOLINT: lives as long as the device runs, like every name
  entity->*access(EntityNameTag()) = StringRef(*text);
}

void LanguageSelect::control(size_t index) {
  this->publish_state(index);
  this->parent_->set_language(static_cast<uint8_t>(index));
}

const char *tr(const char *text) {
  const Localization *localization = Localization::instance();
  return localization == nullptr ? text : localization->translate(text);
}

}  // namespace esphome::localization
