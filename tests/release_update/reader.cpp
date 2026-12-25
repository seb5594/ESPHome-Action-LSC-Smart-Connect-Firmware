// Reads a file through the DownloadReader of components/release_update (download.h), for tests/test_release_update.py.
//
//   ./reader <file> <bytes per packet> <bytes read at once, 0: one by one> [bytes until the connection breaks]
//
// Writes what it read to stdout and "received=<bytes> reads_after_end=<n>" to stderr.

#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iterator>
#include <vector>

#include "download.h"

using esphome::release_update::Download;
using esphome::release_update::DownloadReader;

class FileDownload final : public Download {
 public:
  FileDownload(std::vector<char> data, size_t packet, size_t breaks_at)
      : data_(std::move(data)), packet_(packet), breaks_at_(breaks_at) {}

  int read(uint8_t *buffer, size_t len) override {
    if (this->ended_)
      this->reads_after_end++;
    if (this->position_ >= this->breaks_at_) {
      this->ended_ = true;
      return -1;
    }
    const size_t count = std::min({len, this->packet_, this->data_.size() - this->position_});
    std::copy_n(this->data_.begin() + this->position_, count, buffer);
    this->position_ += count;
    this->ended_ = count == 0;
    return static_cast<int>(count);
  }

  int reads_after_end{0};

 protected:
  std::vector<char> data_;
  size_t packet_;
  size_t breaks_at_;
  size_t position_{0};
  bool ended_{false};
};

int main(int argc, char **argv) {
  if (argc < 4)
    return 2;
  std::ifstream file(argv[1], std::ios::binary);
  std::vector<char> data((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
  FileDownload download(std::move(data), std::atoi(argv[2]), argc > 4 ? std::atoi(argv[4]) : SIZE_MAX);
  DownloadReader reader(download);

  const size_t block = std::atoi(argv[3]);
  if (block == 0) {
    for (int byte = reader.read(); byte >= 0; byte = reader.read())
      std::putchar(byte);
  } else {
    std::vector<char> buffer(block);
    for (size_t got = reader.readBytes(buffer.data(), block); got > 0; got = reader.readBytes(buffer.data(), block))
      std::fwrite(buffer.data(), 1, got, stdout);
  }
  reader.read();  // asked once more: the answer comes from the reader, not from the closed connection
  std::fprintf(stderr, "received=%zu reads_after_end=%d", reader.received(), download.reads_after_end);
  return 0;
}
