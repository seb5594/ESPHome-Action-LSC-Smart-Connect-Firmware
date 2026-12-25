#pragma once

// The SDK of the LN882H (hal_spi.h and the register headers under it) is C: its headers do not compile as C++. This
// file is all the C++ side sees of it, ln882h_spi_hal.c is the only place that includes the SDK.

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

// The clock of the APB bus the SPI is divided from, in Hz (0 if unknown).
uint32_t ln882h_spi_apb_clock(void);

// Puts SPI0 MOSI on the pin (P0..P12 or P19..P25) and starts SPI0 as master with 16 bit words, MSB first. The SPI clock
// is the APB clock divided by 2^shift, shift 1..8.
bool ln882h_spi_start(uint8_t pin, uint8_t shift);

// Writes one word as soon as the transmit register is free, false if it does not become free.
bool ln882h_spi_write_word(uint16_t word);

// Waits until the last word has left, false if it does not.
bool ln882h_spi_wait_idle(void);

#ifdef __cplusplus
}
#endif
