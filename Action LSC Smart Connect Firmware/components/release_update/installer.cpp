#include "installer.h"

#include <algorithm>
#include <cctype>
#include <vector>

namespace esphome::release_update {

// A UF2 block: 512 bytes, two magic numbers at the start, one at the end (little endian).
static const size_t IMAGE_UF2_BLOCK = 512;
static const uint32_t IMAGE_UF2_MAGIC_0 = 0x0A324655;
static const uint32_t IMAGE_UF2_MAGIC_1 = 0x9E5D5157;
static const uint32_t IMAGE_UF2_MAGIC_END = 0x0AB16F30;

static const size_t IMAGE_CHUNK = 1024;

static uint32_t read_u32(const uint8_t *data) {
  return data[0] | data[1] << 8 | data[2] << 16 | static_cast<uint32_t>(data[3]) << 24;
}

static bool looks_like_md5(const std::string &md5) {
  return md5.size() == 32 && std::all_of(md5.begin(), md5.end(), [](unsigned char c) { return std::isxdigit(c); });
}

static bool looks_like_uf2(const uint8_t *block) {
  return read_u32(block) == IMAGE_UF2_MAGIC_0 && read_u32(block + 4) == IMAGE_UF2_MAGIC_1 &&
         read_u32(block + IMAGE_UF2_BLOCK - 4) == IMAGE_UF2_MAGIC_END;
}

const char *install_error_text(InstallError error) {
  switch (error) {
    case InstallError::NONE:
      return "installed";
    case InstallError::NO_MD5:
      return "the manifest names no MD5 of the image";
    case InstallError::NO_DOWNLOAD:
      return "the download could not be opened";
    case InstallError::NO_SIZE:
      return "the server sent no size";
    case InstallError::TOO_SMALL:
      return "the file is too small to be a firmware";
    case InstallError::NOT_AN_IMAGE:
      return "the file is no UF2 image";
    case InstallError::BEGIN:
      return "the OTA area does not take the image";
    case InstallError::STALLED:
      return "the download stalled";
    case InstallError::ENDED_EARLY:
      return "the download ended early";
    case InstallError::WRITE:
      return "writing the image failed";
    case InstallError::CHECK:
      return "the image did not pass the check (MD5 or format)";
  }
  return "?";
}

bool install_error_is_transient(InstallError error) {
  return error == InstallError::NO_DOWNLOAD || error == InstallError::NO_SIZE || error == InstallError::STALLED ||
         error == InstallError::ENDED_EARLY;
}

// Reads until `buffer` holds `wanted` bytes or the download ends. The number read, -1 on a stall.
static int read_fully(Download &download, uint8_t *buffer, size_t wanted) {
  size_t have = 0;
  while (have < wanted) {
    const int got = download.read(buffer + have, wanted - have);
    if (got < 0)
      return -1;
    if (got == 0)
      break;
    have += got;
  }
  return static_cast<int>(have);
}

// One download, from opening it to the check of the whole image.
static InstallResult attempt(const OpenDownload &open, ImageSink &sink, const InstallOptions &options,
                             const InstallProgress &progress) {
  InstallResult result;
  auto download = open();
  if (download == nullptr) {
    result.error = InstallError::NO_DOWNLOAD;
    return result;
  }
  result.size = download->size();
  if (result.size == 0) {
    result.error = InstallError::NO_SIZE;
    return result;
  }
  if (result.size < options.min_size) {
    result.error = InstallError::TOO_SMALL;
    return result;
  }

  // The first block decides whether this is an image at all, before the OTA area is touched.
  std::vector<uint8_t> buffer(std::max(IMAGE_CHUNK, IMAGE_UF2_BLOCK));
  const size_t head_size = std::min(result.size, options.uf2 ? IMAGE_UF2_BLOCK : IMAGE_CHUNK);
  const int head = read_fully(*download, buffer.data(), head_size);
  if (head < 0) {
    result.error = InstallError::STALLED;
    return result;
  }
  if (static_cast<size_t>(head) < head_size) {
    result.error = InstallError::ENDED_EARLY;
    return result;
  }
  if (options.uf2 && !looks_like_uf2(buffer.data())) {
    result.error = InstallError::NOT_AN_IMAGE;
    return result;
  }

  result.backend_code = sink.begin(result.size);
  if (result.backend_code != 0) {
    result.error = InstallError::BEGIN;
    return result;
  }
  sink.set_md5(options.md5);

  // From here on every failure has to leave the OTA area as it was.
  auto fail = [&sink, &result](InstallError error, uint8_t code = 0) {
    sink.abort();
    result.error = error;
    if (code != 0)
      result.backend_code = code;
    return result;
  };

  size_t chunk = head;
  while (true) {
    const uint8_t code = sink.write(buffer.data(), chunk);
    if (code != 0)
      return fail(InstallError::WRITE, code);
    result.written += chunk;
    if (progress)
      progress(result.written, result.size);
    if (result.written >= result.size)
      break;
    const int got = download->read(buffer.data(), std::min(buffer.size(), result.size - result.written));
    if (got < 0)
      return fail(InstallError::STALLED);
    if (got == 0)
      return fail(InstallError::ENDED_EARLY);
    chunk = got;
  }

  const uint8_t code = sink.end();
  if (code != 0) {
    // end() failed: the backend dropped the image itself, abort() once more costs nothing and makes it sure.
    return fail(InstallError::CHECK, code);
  }
  return result;
}

InstallResult install_image(const OpenDownload &open, ImageSink &sink, const InstallOptions &options,
                            const InstallProgress &progress, const BeforeRetry &before_retry) {
  InstallResult result;
  if (!looks_like_md5(options.md5)) {
    result.error = InstallError::NO_MD5;
    return result;
  }
  const int attempts = std::max(1, options.attempts);
  for (int number = 1; number <= attempts; number++) {
    result = attempt(open, sink, options, progress);
    result.attempts = number;
    if (result.ok() || !install_error_is_transient(result.error) || number == attempts)
      return result;
    if (before_retry)
      before_retry(number + 1, result);
  }
  return result;
}

}  // namespace esphome::release_update
