#include "release_update.h"

#include <algorithm>
#include <cstdlib>

#include "download.h"
#include "installer.h"
#include "esphome/components/json/json_util.h"
#include "esphome/components/network/util.h"
#include "esphome/components/ota/ota_backend_factory.h"
#include "esphome/core/application.h"
#include "esphome/core/log.h"
#include "esphome/core/version.h"

#ifdef USE_LIBRETINY
#include <Arduino.h>
#endif

namespace esphome::release_update {

static const char *const TAG = "release_update";

// A manifest of one firmware is a few hundred bytes, anything bigger is not one. The manifest that holds all
// devices (a few hundred bytes per device) is read whole, only the entry of the device is kept in memory.
static const size_t MAX_MANIFEST_SIZE = 4096;
static const size_t MAX_BUNDLE_SIZE = 32768;

// First check a while after the start, once WiFi has settled.
static const uint32_t FIRST_CHECK_DELAY_MS = 30000;

// How often the install reports its progress.
static const uint32_t PROGRESS_INTERVAL_MS = 1000;

// A download that fails on the way is tried this often in total, waiting 5 s, then 10 s between the tries.
static const int DOWNLOAD_ATTEMPTS = 3;
static const uint32_t RETRY_DELAY_MS = 5000;

// Below this the TLS handshake and the buffers of the download don't fit: the install doesn't start.
static const uint32_t MIN_FREE_HEAP = 30000;

// Free heap for the log, 0 where the platform doesn't tell.
static uint32_t free_heap() {
#ifdef USE_LIBRETINY
  return lt_heap_get_free();
#else
  return 0;
#endif
}

// Bytes per second over `elapsed` milliseconds.
static uint32_t rate(size_t bytes, uint32_t elapsed) {
  return elapsed == 0 ? 0 : uint32_t(uint64_t(bytes) * 1000 / elapsed);
}

void ReleaseUpdate::setup() {
  ESP_LOGD(TAG, "First check in %u s", unsigned(FIRST_CHECK_DELAY_MS / 1000));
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

// The manifest that holds all devices:
//
//   {"releases": "https://host/owner/repo/releases",
//    "devices": {"3207958": {"name": "...", "version": "2.0.1.2", "chip": "bk7231n",
//                            "tag": "3207958-lsc-battletron-light-bar", "file": "....esphome-ota.uf2", "md5": "..."}}}
//
// The firmware is <releases>/download/<tag>/<file>.
static bool read_bundle(const std::string &text, const std::string &device, const std::string &chip,
                        update::UpdateInfo &info) {
  JsonDocument filter;
  filter["releases"] = true;
  filter["devices"][device] = true;
  JsonDocument doc;
  if (deserializeJson(doc, text, DeserializationOption::Filter(filter)))
    return false;

  const std::string releases = doc["releases"] | "";
  JsonObject entry = doc["devices"][device];
  if (releases.empty() || entry.isNull() || !entry["version"].is<const char *>() ||
      !entry["tag"].is<const char *>() || !entry["file"].is<const char *>()) {
    ESP_LOGW(TAG, "The manifest has no device %s", device.c_str());
    return false;
  }
  const std::string family = entry["chip"] | "";
  if (!chip.empty() && !str_equals_case_insensitive(family, chip)) {
    ESP_LOGW(TAG, "%s is a build for %s, not for %s", device.c_str(), family.c_str(), chip.c_str());
    return false;
  }
  ESP_LOGD(TAG, "Bundle entry %s: %s %s for %s", device.c_str(), (entry["name"] | ""),
           entry["version"].as<const char *>(), family.empty() ? "any chip" : family.c_str());
  const std::string tag = entry["tag"].as<std::string>();
  info.title = entry["name"] | "";
  info.latest_version = entry["version"].as<std::string>();
  info.firmware_url = releases + "/download/" + tag + "/" + entry["file"].as<std::string>();
  info.md5 = entry["md5"] | "";
  info.release_url = releases + "/tag/" + tag;
  return true;
}

bool ReleaseUpdate::read_manifest_(const std::string &source, update::UpdateInfo &info) {
  // "https://.../manifest.json#3207958": what follows the # picks the device in a manifest that holds all of
  // them (the server never sees it). Without it the manifest is the one of a single firmware.
  const size_t hash = source.find('#');
  const std::string url = source.substr(0, hash);
  const std::string device = hash == std::string::npos ? "" : source.substr(hash + 1);

  ESP_LOGD(TAG, "Manifest %s%s%s, chip %s", url.c_str(), device.empty() ? "" : ", device ", device.c_str(),
           this->chip_.empty() ? "any" : this->chip_.c_str());
  const uint32_t start = millis();
  const std::string text = download_text(url, device.empty() ? MAX_MANIFEST_SIZE : MAX_BUNDLE_SIZE);
  if (text.empty()) {
    ESP_LOGW(TAG, "No manifest at %s", url.c_str());
    return false;
  }
  ESP_LOGD(TAG, "Manifest read: %u bytes in %u ms, heap %u", unsigned(text.size()), unsigned(millis() - start),
           unsigned(free_heap()));
  ESP_LOGVV(TAG, "Manifest: %.400s", text.c_str());

  const std::string &chip = this->chip_;
  const bool valid = !device.empty() ? read_bundle(text, device, chip, info) : json::parse_json(text, [&info, &chip](JsonObject root) -> bool {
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
  ESP_LOGD(TAG, "Release %s '%s': %s", info.latest_version.c_str(), info.title.c_str(), info.firmware_url.c_str());
  ESP_LOGD(TAG, "  MD5 %s", info.md5.c_str());

  // Without an MD5 nothing tells a broken or wrong image from the right one: such a release is never installed.
  if (info.md5.size() != 32) {
    ESP_LOGW(TAG, "The manifest names no MD5 for %s, it is not installed", info.firmware_url.c_str());
    return false;
  }

#ifdef ESPHOME_PROJECT_VERSION
  info.current_version = ESPHOME_PROJECT_VERSION;
#else
  info.current_version = ESPHOME_VERSION;
#endif
  return true;
}

void ReleaseUpdate::update() {
  if (this->state_ == update::UPDATE_STATE_INSTALLING) {
    ESP_LOGD(TAG, "Install running, no check");
    return;
  }
  if (!network::is_connected()) {
    ESP_LOGD(TAG, "No network, no check");
    return;
  }
  ESP_LOGD(TAG, "Checking for an update");
  update::UpdateInfo info;
  if (!this->read_manifest_(this->source_, info)) {
    this->status_set_warning();
    return;
  }
  this->status_clear_warning();

  this->update_info_ = info;
  this->state_ = compare_versions(info.latest_version, info.current_version) > 0 ? update::UPDATE_STATE_AVAILABLE
                                                                                 : update::UPDATE_STATE_NO_UPDATE;
  const int newer = compare_versions(info.latest_version, info.current_version);
  ESP_LOGD(TAG, "Running %s, released %s: %s", info.current_version.c_str(), info.latest_version.c_str(),
           newer > 0    ? "update available"
           : newer == 0 ? "up to date"
                        : "running a newer one than released");
  this->publish_state();
}

void ReleaseUpdate::perform(bool force) {
  if (this->state_ != update::UPDATE_STATE_AVAILABLE && !force) {
    ESP_LOGD(TAG, "Install asked for, but no update is available (force it to install anyway)");
    return;
  }
  if (this->update_info_.firmware_url.empty()) {
    ESP_LOGW(TAG, "Nothing to install, check for an update first");
    return;
  }
  // Out of the API call that asked for it: the download blocks for a while.
  const update::UpdateInfo info = this->update_info_;
  this->defer([this, info]() { this->install_(info); });
}

bool ReleaseUpdate::install_from(const std::string &manifest_url) {
  ESP_LOGI(TAG, "Install asked for from %s", manifest_url.c_str());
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

// The OTA backend of ESPHome as the installer's sink.
class OtaBackendSink final : public ImageSink {
 public:
  uint8_t begin(size_t size) override { return this->backend_->begin(size); }
  void set_md5(const std::string &md5) override { this->backend_->set_update_md5(md5.c_str()); }
  uint8_t write(const uint8_t *data, size_t length) override {
    return this->backend_->write(const_cast<uint8_t *>(data), length);
  }
  uint8_t end() override { return this->backend_->end(); }
  void abort() override { this->backend_->abort(); }

 protected:
  decltype(ota::make_ota_backend()) backend_{ota::make_ota_backend()};
};

// Waits before the next try, keeping the watchdog and the network going.
static void wait_before_retry(uint32_t ms) {
  for (const uint32_t start = millis(); millis() - start < ms;) {
    App.feed_wdt();
    delay(100);
  }
}

void ReleaseUpdate::install_(const update::UpdateInfo &info) {
  ESP_LOGI(TAG, "Installing %s from %s", info.latest_version.c_str(), info.firmware_url.c_str());
  this->state_ = update::UPDATE_STATE_INSTALLING;
  this->set_progress_(0.0f);
  const uint32_t start = millis();

  auto finish_failed = [this](const char *why) {
    ESP_LOGE(TAG, "Update failed: %s. The running firmware stays.", why);
    this->status_set_error(LOG_STR("Update failed"));
    this->state_ = update::UPDATE_STATE_AVAILABLE;
    this->update_info_.has_progress = false;
    this->publish_state();
  };

  // TLS and the download need memory: without it they fail halfway, better not to start.
  const uint32_t heap = free_heap();
  ESP_LOGD(TAG, "Heap before the download: %u", unsigned(heap));
#ifdef USE_LIBRETINY
  if (heap < MIN_FREE_HEAP) {
    ESP_LOGW(TAG, "Only %u bytes of heap free, %u needed", unsigned(heap), unsigned(MIN_FREE_HEAP));
    return finish_failed("not enough memory for the download");
  }
#endif

  InstallOptions options;
  options.md5 = info.md5;
  options.uf2 = info.firmware_url.size() > 4 && info.firmware_url.compare(info.firmware_url.size() - 4, 4, ".uf2") == 0;
  options.attempts = DOWNLOAD_ATTEMPTS;

  uint32_t last_report = millis();
  size_t last_written = 0;
  auto progress = [this, &last_report, &last_written](size_t written, size_t size) {
    App.feed_wdt();
    const uint32_t now = millis();
    if (now - last_report <= PROGRESS_INTERVAL_MS && written < size)
      return;
    ESP_LOGD(TAG, "%u of %u bytes (%u%%), %u B/s, heap %u", unsigned(written), unsigned(size),
             unsigned(uint64_t(written) * 100 / size), unsigned(rate(written - last_written, now - last_report)),
             unsigned(free_heap()));
    last_report = now;
    last_written = written;
    this->set_progress_(100.0f * written / size);
  };
  auto before_retry = [&last_written](int attempt, const InstallResult &failed) {
    const uint32_t wait = RETRY_DELAY_MS * (attempt - 1);
    ESP_LOGW(TAG, "Download %d failed (%s after %u bytes), the OTA area is untouched; next try in %u s", attempt - 1,
             install_error_text(failed.error), unsigned(failed.written), unsigned(wait / 1000));
    last_written = 0;
    wait_before_retry(wait);
  };

  OtaBackendSink sink;
  const std::string url = info.firmware_url;
  const InstallResult result = install_image([&url]() { return open_download(url); }, sink, options, progress,
                                             before_retry);
  const uint32_t elapsed = millis() - start;
  if (!result.ok()) {
    ESP_LOGD(TAG, "  %d downloads, %u of %u bytes, %u ms, backend code 0x%02X, heap %u", result.attempts,
             unsigned(result.written), unsigned(result.size), unsigned(elapsed), result.backend_code,
             unsigned(free_heap()));
    return finish_failed(install_error_text(result.error));
  }
  ESP_LOGD(TAG, "Image of %u bytes accepted, MD5 matches, %u ms (%u B/s on average, %d downloads)",
           unsigned(result.written), unsigned(elapsed), unsigned(rate(result.written, elapsed)), result.attempts);

  this->status_clear_error();
  this->set_progress_(100.0f);
  ESP_LOGI(TAG, "Installed %s, restarting in 500 ms", info.latest_version.c_str());
  this->set_timeout(500, []() { App.safe_reboot(); });
}

}  // namespace esphome::release_update
