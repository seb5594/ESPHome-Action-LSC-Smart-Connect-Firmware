#pragma once

#include <string>

#include "esphome/components/update/update_entity.h"
#include "esphome/core/component.h"

namespace esphome::release_update {

// Checks a release manifest now and then and installs the firmware it names.
//
// The manifest is the one ESPHome's http_request update reads (or, with "#<device>" at the end of the source, the
// manifest of all devices, see release_update.md):
//
//   {"name": "...", "version": "2.0.1.3",
//    "builds": [{"chipFamily": "bk7231n", "ota": {"path": "lsc-3207958-de.uf2", "md5": "..."}}]}
//
// A newer version than the running one makes the update entity "available",
// installing downloads the image, checks its MD5 and restarts into it.
class ReleaseUpdate final : public update::UpdateEntity, public PollingComponent {
 public:
  void setup() override;
  void update() override;
  void perform(bool force) override;
  void check() override { this->update(); }
  void dump_config() override;
  float get_setup_priority() const override { return setup_priority::AFTER_WIFI; }

  void set_source(const std::string &source) { this->source_ = source; }
  void set_chip(const std::string &chip) { this->chip_ = chip; }
  const std::string &get_source() const { return this->source_; }

  // Installs the firmware of another manifest right away, whatever its
  // version: the same device in another language, for instance. The manifest
  // becomes the source of later checks until the next restart. False when the
  // manifest can't be read; the download itself runs afterwards, its outcome
  // shows in the state of the entity.
  bool install_from(const std::string &manifest_url);

  // -1, 0 or 1 like strcmp, number by number: "2.0.10" is newer than "2.0.9".
  static int compare_versions(const std::string &a, const std::string &b);

 protected:
  bool read_manifest_(const std::string &url, update::UpdateInfo &info);
  void install_(const update::UpdateInfo &info);
  void set_progress_(float progress);

  std::string source_;
  std::string chip_;
};

}  // namespace esphome::release_update
