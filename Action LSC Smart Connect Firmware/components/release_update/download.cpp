#include "download.h"

#include <algorithm>
#include <cctype>
#include <cstdlib>
#include <cstring>

#include "esphome/core/hal.h"
#include "esphome/core/log.h"

#ifdef USE_LIBRETINY
#include <WiFiClient.h>
#include <WiFiClientSecure.h>
#endif

#ifdef USE_HOST
#include <netdb.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <unistd.h>
#endif

namespace esphome::release_update {

static const char *const TAG = "release_update";

// A read waits this long for the next bytes before it gives up.
static const uint32_t READ_TIMEOUT_MS = 15000;
static const int MAX_REDIRECTS = 5;

// A URL for the log: without its query, which holds the signature of a
// redirect to a release file.
static std::string without_query(const std::string &url) {
  const size_t query = url.find('?');
  return query == std::string::npos ? url : url.substr(0, query) + "?...";
}

// HTTP/1.0 GET with redirects. The transport (a socket, a TLS client) is up
// to the platform below; the protocol is the same everywhere, so the host
// build tests the code that runs on the chips.
class HttpDownload : public Download {
 public:
  bool open(std::string url) {
    for (int redirect = 0; redirect <= MAX_REDIRECTS; redirect++) {
      std::string location;
      const int status = this->request_(url, location);
      if (status == 200)
        return true;
      this->disconnect();
      if (status < 300 || status >= 400 || location.empty()) {
        ESP_LOGW(TAG, "%s: HTTP %d", without_query(url).c_str(), status);
        return false;
      }
      if (location.rfind("http", 0) != 0)
        location = url.substr(0, url.find('/', url.find("//") + 2)) + location;
      ESP_LOGD(TAG, "HTTP %d, redirect %d to %s", status, redirect + 1, without_query(location).c_str());
      url = location;
    }
    ESP_LOGW(TAG, "Too many redirects");
    return false;
  }

  int read(uint8_t *buffer, size_t len) override {
    if (!this->pending_.empty()) {
      const size_t chunk = std::min(len, this->pending_.size());
      std::memcpy(buffer, this->pending_.data(), chunk);
      this->pending_.erase(0, chunk);
      return chunk;
    }
    return this->receive(buffer, len);
  }

 protected:
  // The transport: connect to host:port (with TLS or not), send everything,
  // receive what is there (waits up to READ_TIMEOUT_MS; 0 = closed,
  // -1 = error or timeout), close.
  virtual bool connect(const std::string &host, uint16_t port, bool tls) = 0;
  virtual bool send(const std::string &data) = 0;
  virtual int receive(uint8_t *buffer, size_t len) = 0;
  virtual void disconnect() = 0;

  // Sends the request and reads the header; the body bytes read with it
  // stay in pending_. Returns the HTTP status, 0 when there is none.
  int request_(const std::string &url, std::string &location) {
    const bool tls = url.rfind("https://", 0) == 0;
    if (!tls && url.rfind("http://", 0) != 0) {
      ESP_LOGW(TAG, "Not an http(s) URL: %s", url.c_str());
      return 0;
    }
    const size_t host_start = tls ? 8 : 7;
    const size_t path_start = url.find('/', host_start);
    std::string host = url.substr(host_start, path_start - host_start);
    const std::string path = path_start == std::string::npos ? "/" : url.substr(path_start);
    uint16_t port = tls ? 443 : 80;
    if (host.find(':') != std::string::npos) {
      port = std::atoi(host.c_str() + host.find(':') + 1);
      host = host.substr(0, host.find(':'));
    }

    ESP_LOGV(TAG, "GET %s from %s:%u%s", without_query(path).c_str(), host.c_str(), port, tls ? " (TLS)" : "");
    const uint32_t start = millis();
    if (!this->connect(host, port, tls)) {
      ESP_LOGW(TAG, "Can't connect to %s:%u", host.c_str(), port);
      return 0;
    }
    ESP_LOGD(TAG, "Connected to %s:%u in %u ms%s", host.c_str(), port, unsigned(millis() - start),
             tls ? " (TLS, certificate not checked)" : "");
    if (!this->send("GET " + path + " HTTP/1.0\r\nHost: " + host +
                    "\r\nUser-Agent: esphome-release-update\r\nConnection: close\r\n\r\n")) {
      ESP_LOGW(TAG, "Sending the request to %s failed", host.c_str());
      return 0;
    }

    std::string header;
    uint8_t chunk[256];
    while (header.find("\r\n\r\n") == std::string::npos) {
      const int got = this->receive(chunk, sizeof(chunk));
      if (got <= 0 || header.size() > 8192) {
        ESP_LOGW(TAG, "No HTTP header from %s: %s", host.c_str(),
                 got == 0  ? "connection closed"
                 : got < 0 ? "timeout or error"
                           : "too long");
        return 0;
      }
      header.append(reinterpret_cast<char *>(chunk), got);
    }
    const size_t body = header.find("\r\n\r\n") + 4;
    this->pending_ = header.substr(body);
    header.resize(body);

    std::string lower = header;
    std::transform(lower.begin(), lower.end(), lower.begin(), [](unsigned char c) { return std::tolower(c); });
    const size_t length = lower.find("\ncontent-length:");
    this->size_ = length == std::string::npos ? 0 : std::strtoul(header.c_str() + length + 16, nullptr, 10);
    const size_t moved = lower.find("\nlocation:");
    if (moved != std::string::npos) {
      const size_t start = header.find_first_not_of(' ', moved + 10);
      location = header.substr(start, header.find('\r', start) - start);
    }
    const size_t status = header.find(' ');
    const int code = status == std::string::npos ? 0 : std::atoi(header.c_str() + status + 1);
    ESP_LOGD(TAG, "%s answered %s after %u ms, %u bytes announced", host.c_str(),
             header.substr(0, header.find('\r')).c_str(), unsigned(millis() - start), unsigned(this->size_));
#if ESPHOME_LOG_LEVEL >= ESPHOME_LOG_LEVEL_VERY_VERBOSE
    for (size_t line = header.find('\n') + 1; line < body - 2; line = header.find('\n', line) + 1) {
      const std::string text = header.substr(line, header.find('\r', line) - line);
      ESP_LOGVV(TAG, "  %s",
                (text.rfind("Location:", 0) == 0 || text.rfind("location:", 0) == 0)
                    ? ("Location:" + without_query(text.substr(9))).c_str()
                    : text.c_str());
    }
#endif
    return code;
  }

  std::string pending_;
};

#ifdef USE_LIBRETINY

// WiFiClient, or WiFiClientSecure for https. The certificate is not checked:
// the chips carry no root certificates, and the image is checked against the
// MD5 of the manifest before it runs.
class LibreTinyDownload final : public HttpDownload {
 public:
  ~LibreTinyDownload() override { this->disconnect(); }

 protected:
  bool connect(const std::string &host, uint16_t port, bool tls) override {
    this->client_ = &this->plain_;
    if (tls) {
      this->secure_.setInsecure();
      this->client_ = &this->secure_;
    }
    const bool connected = this->client_->connect(host.c_str(), port) == 1;
    if (!connected && tls) {
      // The reason of a failed handshake (mbedTLS error text), the log would only say "can't connect" otherwise.
      char reason[100] = "";
      const int code = this->secure_.lastError(reason, sizeof(reason));
      ESP_LOGW(TAG, "TLS to %s failed: %s (%d)", host.c_str(), reason, code);
    }
    return connected;
  }

  bool send(const std::string &data) override {
    return this->client_->write(reinterpret_cast<const uint8_t *>(data.data()), data.size()) == data.size();
  }

  int receive(uint8_t *buffer, size_t len) override {
    const uint32_t start = millis();
    while (this->client_->available() <= 0) {
      if (!this->client_->connected())
        return 0;
      if (millis() - start > READ_TIMEOUT_MS)
        return -1;
      delay(1);
    }
    const int got = this->client_->read(buffer, std::min(len, (size_t) this->client_->available()));
    return got < 0 ? -1 : got;
  }

  void disconnect() override {
    if (this->client_ != nullptr)
      this->client_->stop();
    this->client_ = nullptr;
  }

  WiFiClient plain_;
  WiFiClientSecure secure_;
  WiFiClient *client_{nullptr};
};

std::unique_ptr<Download> open_download(const std::string &url) {
  auto download = std::make_unique<LibreTinyDownload>();
  if (!download->open(url))
    return nullptr;
  return download;
}

#endif  // USE_LIBRETINY

#ifdef USE_HOST

// A plain socket, for test builds on the host. No TLS.
class HostDownload final : public HttpDownload {
 public:
  ~HostDownload() override { this->disconnect(); }

 protected:
  bool connect(const std::string &host, uint16_t port, bool tls) override {
    if (tls) {
      ESP_LOGW(TAG, "The host build only speaks http://");
      return false;
    }
    addrinfo hints{}, *address = nullptr;
    hints.ai_socktype = SOCK_STREAM;
    if (getaddrinfo(host.c_str(), std::to_string(port).c_str(), &hints, &address) != 0)
      return false;
    this->socket_ = ::socket(address->ai_family, address->ai_socktype, address->ai_protocol);
    timeval timeout{READ_TIMEOUT_MS / 1000, 0};
    ::setsockopt(this->socket_, SOL_SOCKET, SO_RCVTIMEO, &timeout, sizeof(timeout));
    const bool connected = ::connect(this->socket_, address->ai_addr, address->ai_addrlen) == 0;
    freeaddrinfo(address);
    return connected;
  }

  bool send(const std::string &data) override {
    return ::send(this->socket_, data.data(), data.size(), 0) == (ssize_t) data.size();
  }

  int receive(uint8_t *buffer, size_t len) override {
    const ssize_t got = ::recv(this->socket_, buffer, len, 0);
    return got < 0 ? -1 : got;
  }

  void disconnect() override {
    if (this->socket_ >= 0)
      ::close(this->socket_);
    this->socket_ = -1;
  }

  int socket_{-1};
};

std::unique_ptr<Download> open_download(const std::string &url) {
  auto download = std::make_unique<HostDownload>();
  if (!download->open(url))
    return nullptr;
  return download;
}

#endif  // USE_HOST

std::string download_text(const std::string &url, size_t max_size) {
  auto download = open_download(url);
  if (download == nullptr)
    return "";
  std::string text;
  uint8_t buffer[256];
  while (text.size() < max_size) {
    const int got = download->read(buffer, sizeof(buffer));
    if (got < 0)
      return "";
    if (got == 0)
      break;
    text.append(reinterpret_cast<char *>(buffer), got);
    if (download->size() != 0 && text.size() >= download->size())
      break;
  }
  if (text.size() >= max_size)
    ESP_LOGW(TAG, "%s is larger than %u bytes, cut", without_query(url).c_str(), unsigned(max_size));
  return text;
}

}  // namespace esphome::release_update

#ifdef USE_BK72XX
#include <lwip/sockets.h>

// LibreTiny's TLS client puts its socket into non-blocking mode with this
// mbedTLS function, which the Beken SDK leaves out (the Realtek families bring
// their own). Weak, so a future SDK that has it wins.
extern "C" __attribute__((weak)) int mbedtls_net_set_nonblock(void *context) {
  const int socket = *static_cast<int *>(context);
  return lwip_fcntl(socket, F_SETFL, lwip_fcntl(socket, F_GETFL, 0) | O_NONBLOCK);
}
#endif
