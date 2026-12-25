#pragma once

#include <cstddef>
#include <cstdint>
#include <functional>
#include <memory>
#include <string>

#include "download.h"

namespace esphome::release_update {

// Where an image goes: the OTA area of the chip. The same steps as ESPHome's OTA backend, so the installer runs
// against a stand-in on the host (tests/release_update) and against the backend on the chip alike.
class ImageSink {
 public:
  virtual ~ImageSink() = default;

  // 0 when fine, otherwise the error code of the backend (ota::OTAResponseTypes).
  virtual uint8_t begin(size_t size) = 0;
  virtual void set_md5(const std::string &md5) = 0;
  virtual uint8_t write(const uint8_t *data, size_t length) = 0;

  // Checks the whole image (MD5, format) and makes it the one the chip starts next. Until this returns 0 the
  // running firmware stays the one that starts.
  virtual uint8_t end() = 0;

  // Drops what was written: the OTA area is as before.
  virtual void abort() = 0;
};

enum class InstallError : uint8_t {
  NONE,
  NO_MD5,        // the manifest names no MD5: nothing proves the image is the one meant
  NO_DOWNLOAD,   // no connection, or the server said no
  NO_SIZE,       // the server did not say how big the image is
  TOO_SMALL,     // smaller than any firmware: an error page, not an image
  NOT_AN_IMAGE,  // does not start like a UF2 image
  BEGIN,         // the OTA area does not take an image of this size
  STALLED,       // the download stopped sending
  ENDED_EARLY,   // the download ended before the announced size
  WRITE,         // writing to the OTA area failed
  CHECK,         // the whole image did not pass the check (MD5, format)
};

const char *install_error_text(InstallError error);

// Failures of the network are worth another try, failures of the image or the flash are not: they would only
// fail the same way again.
bool install_error_is_transient(InstallError error);

struct InstallOptions {
  // Of the whole image, 32 hex digits. Required: without it nothing tells a broken image from a good one.
  std::string md5;

  // The images of this project are UF2 (LibreTiny): the first block must look like one before anything is written.
  bool uf2{true};

  // Smaller than this is no firmware of this project.
  size_t min_size{64 * 1024};

  // Downloads in total, the first one included.
  int attempts{3};
};

struct InstallResult {
  InstallError error{InstallError::NONE};
  uint8_t backend_code{0};
  size_t size{0};
  size_t written{0};
  int attempts{0};

  bool ok() const { return this->error == InstallError::NONE; }
};

using OpenDownload = std::function<std::unique_ptr<Download>()>;
using InstallProgress = std::function<void(size_t written, size_t size)>;
using BeforeRetry = std::function<void(int next_attempt, const InstallResult &failed)>;

// Downloads the image and writes it to the OTA area, in this order:
//
//   1. the MD5 is there and looks like one, else nothing starts
//   2. the download opens and announces a size of at least `min_size`
//   3. the first UF2 block has arrived and carries the UF2 magic numbers
//   4. only now the OTA area is opened (begin) and written, block by block
//   5. end() checks the whole image against the MD5
//
// The chip keeps starting the running firmware until step 5 succeeds: every failure before that aborts the OTA
// area. A failure of the network is tried again (`attempts`), from the start, a failure of the image is not.
InstallResult install_image(const OpenDownload &open, ImageSink &sink, const InstallOptions &options,
                            const InstallProgress &progress = nullptr, const BeforeRetry &before_retry = nullptr);

}  // namespace esphome::release_update
