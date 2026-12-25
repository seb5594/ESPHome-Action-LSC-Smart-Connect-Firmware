#ifdef USE_LN882X

#include "ln882h_spi_hal.h"

#include <string.h>

#include "hal/hal_clock.h"
#include "hal/hal_common.h"
#include "hal/hal_gpio.h"
#include "hal/hal_spi.h"

// Waiting for a word to leave the transmit register, in loop rounds: far more than a word takes.
#define TXE_TIMEOUT 20000

uint32_t ln882h_spi_apb_clock(void) { return hal_clock_get_apb0_clk(); }

bool ln882h_spi_start(uint8_t pin, uint8_t shift) {
  if (shift < 1 || shift > 8)
    return false;

  // P0..P15 are GPIOA0..15, P16.. are GPIOB0..
  const uint32_t gpio_base = pin < 16 ? GPIOA_BASE : GPIOB_BASE;
  const gpio_pin_t gpio_pin = (gpio_pin_t) (1u << (pin < 16 ? pin : pin - 16));
  hal_gpio_pin_afio_select(gpio_base, gpio_pin, SPI0_MOSI);
  hal_gpio_pin_afio_en(gpio_base, gpio_pin, HAL_ENABLE);

  spi_init_type_def spi_init;
  memset(&spi_init, 0, sizeof(spi_init));
  spi_init.spi_direction = SPI_DIRECTION_2LINES_FULLDUPLEX;
  spi_init.spi_mode = SPI_MODE_MASTER;
  spi_init.spi_data_size = SPI_DATASIZE_16B;
  spi_init.spi_cpol = SPI_CPOL_LOW;
  spi_init.spi_cpha = SPI_CPHA_1EDGE;
  spi_init.spi_first_bit = SPI_FIRST_BIT_MSB;
  // spi_baud_rate_precaler_t counts 1..8 for the divider 2, 4, ... 256
  spi_init.spi_baud_rate_prescaler = (spi_baud_rate_precaler_t) shift;
  hal_spi_init(SPI0_BASE, &spi_init);
  hal_spi_en(SPI0_BASE, HAL_ENABLE);
  hal_spi_ssoe_en(SPI0_BASE, HAL_DISABLE);
  return true;
}

bool ln882h_spi_write_word(uint16_t word) {
  if (hal_spi_wait_txe(SPI0_BASE, TXE_TIMEOUT) != HAL_SET)
    return false;
  hal_spi_send_data(SPI0_BASE, word);

  // Full duplex: take what came back off the bus, so nothing piles up.
  if (hal_spi_get_status_flag(SPI0_BASE, SPI_STATUS_FLAG_RXNE))
    (void) hal_spi_recv_data(SPI0_BASE);
  return true;
}

bool ln882h_spi_wait_idle(void) { return hal_spi_wait_bus_idle(SPI0_BASE, TXE_TIMEOUT) == HAL_SET; }

#endif  // USE_LN882X
