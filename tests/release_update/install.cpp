// Runs the installer of components/release_update (installer.cpp) against a download and an OTA area that live
// in memory, with faults on demand, for tests/test_release_update.py.
//
//   ./install <image file> <md5> [fault ...]
//
// Faults (`times` = how many downloads have it, default 1, "all" for every one):
//   open_fail=times            the download does not open
//   no_size=times              the server sends no size
//   stall_at=bytes[:times]     the download stops sending after `bytes`
//   cut_at=bytes[:times]       the download ends after `bytes`
//   flip_at=bytes[:times]      one byte of the download arrives changed
//   write_fail_at=bytes        the flash refuses a write that reaches `bytes`
//   capacity=bytes             the size of the OTA area
//   attempts=n                 downloads in total
//
// Prints what happened and which firmware the chip starts next:
//   result=<text> attempts=<n> written=<bytes> begins=<n> aborts=<n> boot=old|new

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iterator>
#include <string>
#include <vector>

#include "installer.h"

using namespace esphome::release_update;

// --- MD5 (RFC 1321), only to check what the stand-in of the flash received ---------------------------------

static std::string md5_hex(const std::vector<uint8_t> &message) {
  static const uint32_t K[64] = {
      0xd76aa478, 0xe8c7b756, 0x242070db, 0xc1bdceee, 0xf57c0faf, 0x4787c62a, 0xa8304613, 0xfd469501,
      0x698098d8, 0x8b44f7af, 0xffff5bb1, 0x895cd7be, 0x6b901122, 0xfd987193, 0xa679438e, 0x49b40821,
      0xf61e2562, 0xc040b340, 0x265e5a51, 0xe9b6c7aa, 0xd62f105d, 0x02441453, 0xd8a1e681, 0xe7d3fbc8,
      0x21e1cde6, 0xc33707d6, 0xf4d50d87, 0x455a14ed, 0xa9e3e905, 0xfcefa3f8, 0x676f02d9, 0x8d2a4c8a,
      0xfffa3942, 0x8771f681, 0x6d9d6122, 0xfde5380c, 0xa4beea44, 0x4bdecfa9, 0xf6bb4b60, 0xbebfbc70,
      0x289b7ec6, 0xeaa127fa, 0xd4ef3085, 0x04881d05, 0xd9d4d039, 0xe6db99e5, 0x1fa27cf8, 0xc4ac5665,
      0xf4292244, 0x432aff97, 0xab9423a7, 0xfc93a039, 0x655b59c3, 0x8f0ccc92, 0xffeff47d, 0x85845dd1,
      0x6fa87e4f, 0xfe2ce6e0, 0xa3014314, 0x4e0811a1, 0xf7537e82, 0xbd3af235, 0x2ad7d2bb, 0xeb86d391};
  static const int R[64] = {7, 12, 17, 22, 7, 12, 17, 22, 7, 12, 17, 22, 7, 12, 17, 22, 5, 9,  14, 20, 5, 9,
                            14, 20, 5, 9, 14, 20, 5, 9, 14, 20, 4, 11, 16, 23, 4, 11, 16, 23, 4, 11, 16, 23,
                            4, 11, 16, 23, 6, 10, 15, 21, 6, 10, 15, 21, 6, 10, 15, 21, 6, 10, 15, 21};
  std::vector<uint8_t> data = message;
  const uint64_t bits = static_cast<uint64_t>(message.size()) * 8;
  data.push_back(0x80);
  while (data.size() % 64 != 56)
    data.push_back(0);
  for (int i = 0; i < 8; i++)
    data.push_back(static_cast<uint8_t>(bits >> (8 * i)));
  uint32_t h[4] = {0x67452301, 0xefcdab89, 0x98badcfe, 0x10325476};
  for (size_t chunk = 0; chunk < data.size(); chunk += 64) {
    uint32_t w[16];
    for (int i = 0; i < 16; i++)
      std::memcpy(&w[i], &data[chunk + 4 * i], 4);
    uint32_t a = h[0], b = h[1], c = h[2], d = h[3];
    for (int i = 0; i < 64; i++) {
      uint32_t f;
      int g;
      if (i < 16) {
        f = (b & c) | (~b & d);
        g = i;
      } else if (i < 32) {
        f = (d & b) | (~d & c);
        g = (5 * i + 1) % 16;
      } else if (i < 48) {
        f = b ^ c ^ d;
        g = (3 * i + 5) % 16;
      } else {
        f = c ^ (b | ~d);
        g = (7 * i) % 16;
      }
      const uint32_t rotated = a + f + K[i] + w[g];
      a = d;
      d = c;
      c = b;
      b = b + ((rotated << R[i]) | (rotated >> (32 - R[i])));
    }
    h[0] += a;
    h[1] += b;
    h[2] += c;
    h[3] += d;
  }
  char hex[33];
  for (int i = 0; i < 16; i++)
    std::snprintf(hex + 2 * i, 3, "%02x", static_cast<unsigned>(h[i / 4] >> (8 * (i % 4)) & 0xff));
  return hex;
}

// --- the faults ---------------------------------------------------------------------------------------------

struct Fault {
  long at{-1};
  int times{0};

  // Whether download number `attempt` (from 1) has it.
  bool hits(int attempt) const { return this->times < 0 || attempt <= this->times; }
};

static Fault parse_fault(const std::string &value, bool has_position) {
  Fault fault;
  std::string times = value;
  if (has_position) {
    const size_t colon = value.find(':');
    fault.at = std::atol(value.substr(0, colon).c_str());
    times = colon == std::string::npos ? "1" : value.substr(colon + 1);
  }
  fault.times = times == "all" ? -1 : std::atoi(times.c_str());
  return fault;
}

// --- the stand-ins ----------------------------------------------------------------------------------------

class MemoryDownload final : public Download {
 public:
  MemoryDownload(const std::vector<uint8_t> &image, bool announce_size, long stall_at, long cut_at, long flip_at)
      : image_(image), stall_at_(stall_at), cut_at_(cut_at), flip_at_(flip_at) {
    this->size_ = announce_size ? image.size() : 0;
  }

  int read(uint8_t *buffer, size_t len) override {
    size_t end = std::min(this->image_.size(), this->position_ + len);
    if (this->stall_at_ >= 0)
      end = std::min(end, static_cast<size_t>(this->stall_at_));
    if (this->cut_at_ >= 0)
      end = std::min(end, static_cast<size_t>(this->cut_at_));
    if (end <= this->position_)
      return this->stall_at_ >= 0 && this->position_ >= static_cast<size_t>(this->stall_at_) ? -1 : 0;
    const size_t got = end - this->position_;
    std::memcpy(buffer, this->image_.data() + this->position_, got);
    if (this->flip_at_ >= static_cast<long>(this->position_) && this->flip_at_ < static_cast<long>(end))
      buffer[this->flip_at_ - this->position_] ^= 0x01;
    this->position_ = end;
    return static_cast<int>(got);
  }

 protected:
  const std::vector<uint8_t> &image_;
  size_t position_{0};
  long stall_at_, cut_at_, flip_at_;
};

// The OTA area: what the chip starts next is "old" until end() accepted a complete image with the right MD5.
class MemoryFlash final : public ImageSink {
 public:
  explicit MemoryFlash(size_t capacity, long write_fail_at) : capacity_(capacity), write_fail_at_(write_fail_at) {}

  uint8_t begin(size_t size) override {
    this->begins++;
    if (this->open_ || size > this->capacity_)
      return 0x89;
    this->open_ = true;
    this->size_ = size;
    this->staged_.clear();
    this->md5_.clear();
    return 0;
  }
  void set_md5(const std::string &md5) override { this->md5_ = md5; }
  uint8_t write(const uint8_t *data, size_t length) override {
    if (!this->open_)
      return 0x83;
    if (this->write_fail_at_ >= 0 && this->staged_.size() + length > static_cast<size_t>(this->write_fail_at_))
      return 0x83;
    this->staged_.insert(this->staged_.end(), data, data + length);
    return 0;
  }
  uint8_t end() override {
    const bool complete = this->open_ && this->staged_.size() == this->size_;
    const bool matches = complete && !this->md5_.empty() && md5_hex(this->staged_) == this->md5_;
    this->open_ = false;
    if (!matches)
      return 0x84;
    this->boot = "new";
    return 0;
  }
  void abort() override {
    this->aborts++;
    this->open_ = false;
    this->staged_.clear();
  }

  std::string boot{"old"};
  int begins{0};
  int aborts{0};

 protected:
  size_t capacity_;
  long write_fail_at_;
  bool open_{false};
  size_t size_{0};
  std::string md5_;
  std::vector<uint8_t> staged_;
};

int main(int argc, char **argv) {
  if (argc < 3) {
    std::fprintf(stderr, "usage: %s <image> <md5> [fault ...]\n", argv[0]);
    return 2;
  }
  std::ifstream file(argv[1], std::ios::binary);
  const std::vector<uint8_t> image((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());

  Fault open_fail, no_size, stall, cut, flip;
  long write_fail_at = -1;
  size_t capacity = 2 * 1024 * 1024;
  InstallOptions options;
  options.md5 = argv[2];
  for (int i = 3; i < argc; i++) {
    const std::string arg = argv[i];
    const std::string name = arg.substr(0, arg.find('=')), value = arg.substr(arg.find('=') + 1);
    if (name == "open_fail")
      open_fail = parse_fault(value, false);
    else if (name == "no_size")
      no_size = parse_fault(value, false);
    else if (name == "stall_at")
      stall = parse_fault(value, true);
    else if (name == "cut_at")
      cut = parse_fault(value, true);
    else if (name == "flip_at")
      flip = parse_fault(value, true);
    else if (name == "write_fail_at")
      write_fail_at = std::atol(value.c_str());
    else if (name == "capacity")
      capacity = std::atol(value.c_str());
    else if (name == "attempts")
      options.attempts = std::atoi(value.c_str());
    else {
      std::fprintf(stderr, "unknown fault %s\n", arg.c_str());
      return 2;
    }
  }

  MemoryFlash flash(capacity, write_fail_at);
  int opened = 0;
  auto open = [&]() -> std::unique_ptr<Download> {
    const int attempt = ++opened;
    if (open_fail.hits(attempt))
      return nullptr;
    return std::make_unique<MemoryDownload>(image, !no_size.hits(attempt), stall.hits(attempt) ? stall.at : -1,
                                            cut.hits(attempt) ? cut.at : -1, flip.hits(attempt) ? flip.at : -1);
  };
  size_t last = 0;
  bool monotonic = true;
  auto progress = [&](size_t written, size_t size) {
    monotonic = monotonic && written <= size;
    last = written;
  };
  int retries = 0;
  const InstallResult result =
      install_image(open, flash, options, progress, [&](int, const InstallResult &) { retries++; });

  // The promise of the installer: the chip starts the new firmware exactly when the install says so.
  const bool consistent = result.ok() == (flash.boot == "new") && monotonic;
  std::printf("result=%s attempts=%d written=%zu begins=%d aborts=%d retries=%d boot=%s consistent=%s\n",
              install_error_text(result.error), result.attempts, result.written, flash.begins, flash.aborts, retries,
              flash.boot.c_str(), consistent ? "yes" : "no");
  return 0;
}
