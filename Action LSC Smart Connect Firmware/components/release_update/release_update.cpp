#include "release_update.h"

#include <algorithm>
#include <cstdlib>

#include "download.h"
#include "esphome/components/json/json_util.h"
#include "esphome/components/network/util.h"
#include "esphome/components/ota/ota_backend_factory.h"
#include "esphome/core/application.h"
#include "esphome/core/log.h"
#include "esphome/core/version.h"

namespace esphome::release_update {

static const char *const TAG = "release_update";

// A manifest is a few hundred bytes, anything bigger is not one.
static const size_t MAX_MANIFEST_SIZE = 4096;

// First check a while after the start, once WiFi has settled.
static const uint32_t FIRST_CHECK_DELAY_MS = 30000;

void ReleaseUpdate::setup() {
  this->set_timeout(FIRST_CHECK_DELAY_MS, [this]() { this->update(); });
}

void ReleaseUpdate::dump_config() {
  ESP_LOGCONFIG(TAG,
                "Release update '%s':\n"
                "  Source: %s\n"
                "  Chip: %s",
                this->get_name().c_str(), this->source_.c_str(), this->chip_.empty() ? "any" : this->chip_.c_str());
}

int ReleaseUpdate::compare_versions(const std::string &a, const std::string &b) {
  const char *left = a.c_str();
  const char *right = b.c_str();
  while (*left != '\0' || *right != '\0') {
    char *left_end, *right_end;
    const long left_number = std::strtol(left, &left_end, 10);
    const long right_number = std::strtol(right, &right_end, 10);
    if (left_number != right_number)
      return left_number < right_number ? -1 : 1;

    // On to the next number, past one separator.
    left = *left_end != '\0' ? left_end + 1 : left_end;
    right = *right_end != '\0' ? right_end + 1 : right_end;
  }
  return 0;
}

bool ReleaseUpdate::read_manifest_(const std::string &url, update::UpdateInfo &info) {
  const std::string text = download_text(url, MAX_MANIFEST_SIZE);
  if (text.empty()) {
    ESP_LOGW(TAG, "No manifest at %s", url.c_str());
    return false;
  }

  const std::string &chip = this->chip_;
  const bool valid = json::parse_json(text, [&info, &chip](JsonObject root) -> bool {
    if (!root["version"].is<const char *>() || !root["builds"].is<JsonArray>())
      return false;
    info.title = root["name"] | "";
    info.latest_version = root["version"].as<std::string>();
    for (JsonObject build : root["builds"].as<JsonArray>()) {
      const std::string family = build["chipFamily"] | "";
      if (!chip.empty() && !str_equals_case_insensitive(family, chip))
        continue;
      JsonObject ota = build["ota"];
      if (!ota["path"].is<const char *>())
        return false;
      info.firmware_url = ota["path"].as<std::string>();
      info.md5 = ota["md5"] | "";
      info.summary = ota["summary"] | "";
      info.release_url = ota["release_url"] | "";
      return true;
    }
    ESP_LOGW(TAG, "The manifest has no build for %s", chip.c_str());
    return false;
  });
  if (!valid) {
    ESP_LOGW(TAG, "Unusable manifest at %s", url.c_str());
    return false;
  }

  // The firmware path is relative to the manifest unless it is a URL.
  if (info.firmware_url.rfind("http", 0) != 0)
    info.firmware_url = url.substr(0, url.rfind('/') + 1) + info.firmware_url;

#ifdef ESPHOME_PROJECT_VERSION
  info.current_version = ESPHOME_PROJECT_VERSION;
#else
  info.current_version = ESPHOME_VERSION;
#endif
  return true;
}

void ReleaseUpdate::update() {
  if (this->state_ == update::UPDATE_STATE_INSTALLING)
    return;
  if (!network::is_connected()) {
    ESP_LOGD(TAG, "No network, no check");
    return;
  }
  update::UpdateInfo info;
  if (!this->read_manifest_(this->source_, info)) {
    this->status_set_warning();
    return;
  }
  this->status_clear_warning();

  this->update_info_ = info;
  this->state_ = compare_versions(info.latest_version, info.current_version) > 0 ? update::UPDATE_STATE_AVAILABLE
                                                                                 : update::UPDATE_STATE_NO_UPDATE;
  ESP_LOGD(TAG, "Running %s, released %s", info.current_version.c_str(), info.latest_version.c_str());
  this->publish_state();
}

void ReleaseUpdate::perform(bool force) {
  if (this->state_ != update::UPDATE_STATE_AVAILABLE && !force)
    return;
  if (this->update_info_.firmware_url.empty()) {
    ESP_LOGW(TAG, "Nothing to install, check for an update first");
    return;
  }
  // Out of the API call that asked for it: the download blocks for a while.
  const update::UpdateInfo info = this->update_info_;
  this->defer([this, info]() { this->install_(info); });
}

bool ReleaseUpdate::install_from(const std::string &manifest_url) {
  update::UpdateInfo info;
  if (!this->read_manifest_(manifest_url, info))
    return false;
  this->source_ = manifest_url;
  this->update_info_ = info;
  this->state_ = update::UPDATE_STATE_INSTALLING;
  this->defer([this, info]() { this->install_(info); });
  return true;
}

void ReleaseUpdate::set_progress_(float progress) {
  this->update_info_.has_progress = true;
  this->update_info_.progress = progress;
  this->publish_state();
}

void ReleaseUpdate::install_(const update::UpdateInfo &info) {
  ESP_LOGI(TAG, "Installing %s from %s", info.latest_version.c_str(), info.firmware_url.c_str());
  this->state_ = update::UPDATE_STATE_INSTALLING;
  this->set_progress_(0.0f);

  auto fail = [this](const char *why) {
    ESP_LOGE(TAG, "Update failed: %s", why);
    this->status_set_error(LOG_STR("Update failed"));
    this->state_ = update::UPDATE_STATE_AVAILABLE;
    this->update_info_.has_progress = false;
    this->publish_state();
  };

  auto download = open_download(info.firmware_url);
  if (download == nullptr)
    return fail("download");
  const size_t size = download->size();
  if (size == 0)
    return fail("the server sent no size");

  auto backend = ota::make_ota_backend();
  if (backend->begin(size) != ota::OTA_RESPONSE_OK)
    return fail("the OTA area does not take the image");
  if (!info.md5.empty())
    backend->set_update_md5(info.md5.c_str());

  uint8_t buffer[1024];
  size_t written = 0;
  uint32_t last_report = millis();
  while (written < size) {
    const int got = download->read(buffer, std::min(sizeof(buffer), size - written));
    if (got <= 0) {
      backend->abort();
      return fail(got == 0 ? "the download ended early" : "the download stalled");
    }
    if (backend->write(buffer, got) != ota::OTA_RESPONSE_OK) {
      backend->abort();
      return fail("writing the image");
    }
    written += got;
    App.feed_wdt();
    if (millis() - last_report > 1000) {
      last_report = millis();
      this->set_progress_(100.0f * written / size);
    }
  }
  if (backend->end() != ota::OTA_RESPONSE_OK)
    return fail("the image did not pass the check (MD5 or format)");

  this->status_clear_error();
  this->set_progress_(100.0f);
  ESP_LOGI(TAG, "Installed %s, restarting", info.latest_version.c_str());
  this->set_timeout(500, []() { App.safe_reboot(); });
}

}  // namespace esphome::release_update
