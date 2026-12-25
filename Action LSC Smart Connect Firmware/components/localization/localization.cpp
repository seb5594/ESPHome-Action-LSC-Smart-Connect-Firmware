#include "localization.h"

#include "esphome/core/application.h"
#include "esphome/core/hal.h"
#include "esphome/core/helpers.h"
#include "esphome/core/log.h"
#include "esphome/core/macros.h"
#include "esphome/core/version.h"

#include <algorithm>
#include <cstring>
#include <type_traits>

namespace esphome::localization {

static const char *const TAG = "localization";

Localization *Localization::instance_ = nullptr;

// --- the protected name of an entity -------------------------------------------------
//
// ESPHome fixes the name of an entity when it registers it and offers no way to
// change it. The key (a hash of the English name, computed at compile time and
// what Home Assistant keeps the entity by) stays the same, so only the name
// changes. The member pointer is taken through an explicit instantiation, which
// the language allows to name private members. Its type is deduced: a StringRef
// up to ESPHome 2026.10, a ProgmemStringRef since.

auto &name_member(EntityBase &entity);
template<auto Member> struct NameAccess {
  friend auto &name_member(EntityBase &entity) { return entity.*Member; }
};
template struct NameAccess<&EntityBase::name_>;

// `text` has to live as long as the device runs, the entity only points to it.
static void set_name(EntityBase &entity, const char *text) {
  auto &name = name_member(entity);
  name = std::decay_t<decltype(name)>(text, strlen(text));
}

// A copy: on an ESP8266 the name itself can be in the flash, where only ESPHome's own accessors read it.
static std::string get_name(const EntityBase &entity) {
#if ESPHOME_VERSION_CODE >= VERSION_CODE(2026, 11, 0)
  char buffer[ENTITY_NAME_BUF_SIZE];
  return std::string(buffer, entity.write_name_to(buffer, sizeof(buffer)));
#else
  return entity.get_name().str();
#endif
}

// A name built while the device starts. Never freed on purpose, see set_name().
static const char *keep(const std::string &text) { return (new std::string(text))->c_str(); }  // NOLINT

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
  const std::string name = entity->has_own_name() ? get_name(*entity) : "";
  if (name.empty())
    return;
  const char *translated = this->translate(name.c_str());
  if (translated != name.c_str()) {
    set_name(*entity, translated);
    return;
  }
  // "Socket 2": the name without the number is the text, the number is kept.
  const size_t base_length = name.find_last_not_of("0123456789");
  if (base_length == std::string::npos || base_length + 1 == name.size() || name[base_length] != ' ')
    return;
  const std::string base = name.substr(0, base_length);
  translated = this->translate(base.c_str());
  if (translated != base.c_str())
    set_name(*entity, keep(translated + name.substr(base_length)));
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
  set_name(*entity, keep(name));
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
