#pragma once

#include "esphome/core/component.h"
#include "esphome/core/entity_base.h"
#include "esphome/core/preferences.h"
#include "esphome/components/select/select.h"

#include <string>
#include <vector>

namespace esphome::localization {

/// One text: the English original (also what the entity is called in the YAML)
/// and its translation.
struct Entry {
  const char *en;
  const char *text;
};

/// Shows the names of all entities in the language chosen on the device.
///
/// Entity IDs, keys and the texts the logic compares against stay English, they
/// are fixed at compile time. Only the name an entity has when Home Assistant,
/// the web page or MQTT read it is replaced, once, while the device starts.
class Localization : public Component {
 public:
  void setup() override;
  void dump_config() override;
  float get_setup_priority() const override { return setup_priority::HARDWARE; }

  /// Language 0 is English and has no table.
  void add_language(const char *code, const char *name, const Entry *entries, size_t count);
  void set_default_language(uint8_t index) { this->default_ = index; }

  size_t language_count() const { return this->languages_.size() + 1; }
  uint8_t language() const { return this->active_; }
  const char *language_name(size_t index) const;

  /// Stores the language and restarts, the names are read again at start-up.
  void set_language(uint8_t index);

  /// The translation of an English text in the active language, the text itself
  /// when there is none.
  const char *translate(const char *text) const;

  static Localization *instance() { return instance_; }

  /// Shows `entity` under `name` from now on; its key, and so its entity ID, stays. For names that are only known
  /// while the device starts, such as the light of a group named on the device. Call it once per entity.
  static void set_entity_name(EntityBase *entity, const std::string &name);

 protected:
  struct Language {
    const char *code;
    const char *name;
    const Entry *entries;
    size_t count;
  };

  void apply_();
  void rename_(EntityBase *entity) const;

  std::vector<Language> languages_;
  ESPPreferenceObject pref_;
  uint8_t default_{0};
  uint8_t active_{0};

  static Localization *instance_;
};

class LanguageSelect : public select::Select, public Component, public Parented<Localization> {
 public:
  void setup() override { this->publish_state(static_cast<size_t>(this->parent_->language())); }

 protected:
  void control(size_t index) override;
};

/// Translation of an English text for lambdas: `tr("days")`.
const char *tr(const char *text);

}  // namespace esphome::localization
