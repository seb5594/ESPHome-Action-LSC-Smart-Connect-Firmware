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

// A download as the input of ArduinoJson: parsed while it arrives, so a manifest of any size takes no more
// memory than this buffer and what the filter keeps of it.
class DownloadReader {
 public:
  explicit DownloadReader(Download &download) : download_(download) {}

  // The next byte, -1 at the end. The names are the ones ArduinoJson calls.
  int read() { return this->fill_() ? this->buffer_[this->position_++] : -1; }
  size_t readBytes(char *out, size_t length) {  // NOLINT(readability-identifier-naming)
    size_t copied = 0;
    while (copied < length && this->fill_())
      out[copied++] = static_cast<char>(this->buffer_[this->position_++]);
    return copied;
  }

  // Bytes received so far.
  size_t received() const { return this->received_; }

 protected:
  // False when nothing is left. The connection isn't asked again once it said so.
  bool fill_() {
    if (this->position_ < this->filled_)
      return true;
    if (this->ended_)
      return false;
    const int got = this->download_.read(this->buffer_, sizeof(this->buffer_));
    this->ended_ = got <= 0;
    this->position_ = 0;
    this->filled_ = this->ended_ ? 0 : got;
    this->received_ += this->filled_;
    return !this->ended_;
  }

  Download &download_;
  uint8_t buffer_[256];
  size_t position_{0};
  size_t filled_{0};
  size_t received_{0};
  bool ended_{false};
};

}  // namespace esphome::release_update
