#pragma once

#include <cstddef>
#include <cstdint>
#include <memory>
#include <string>

namespace esphome::release_update {

// A file read from a URL, front to back. Follows redirects (GitHub sends
// release files from another host) and knows the size up front, the OTA
// backend needs it before the first byte.
class Download {
 public:
  virtual ~Download() = default;

  // Size of the file in bytes, 0 when the server did not say.
  size_t size() const { return this->size_; }

  // Up to `len` bytes, 0 at the end, -1 on an error or a timeout.
  virtual int read(uint8_t *buffer, size_t len) = 0;

 protected:
  size_t size_{0};
};

// Starts a download, nullptr when the URL can't be fetched (logged).
std::unique_ptr<Download> open_download(const std::string &url);

// The whole file as text, for the manifest. Empty on an error.
std::string download_text(const std::string &url, size_t max_size);

}  // namespace esphome::release_update
