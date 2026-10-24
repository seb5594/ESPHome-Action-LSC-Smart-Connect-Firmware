#pragma once

#include <cstdint>

namespace esphome::device_detect {

// AES-128 decryption, one 16 byte block at a time (ECB), all the Tuya storage
// needs. Small and slow on purpose: it runs once, over a few kB.
class Aes128Decrypt {
 public:
  explicit Aes128Decrypt(const uint8_t key[16]);

  // `in` and `out` may be the same buffer.
  void decrypt_block(const uint8_t in[16], uint8_t out[16]) const;

  // Decrypts `length` bytes in place, a multiple of 16.
  void decrypt(uint8_t *data, uint32_t length) const;

 protected:
  uint8_t round_keys_[176];
};

}  // namespace esphome::device_detect
