#include "hdmi_screen_receiver.h"

#include "esphome/core/hal.h"
#include "esphome/core/log.h"

#include <cinttypes>
#include <cstdio>

#ifdef USE_BK72XX
extern "C" {
#include "rtos_pub.h"
// rtos_pub.h has to come first.
#include "arm_arch.h"
#include "gpio_pub.h"
#include "icu_pub.h"
#include "intc_pub.h"

// In the SDK's intc.c, missing from intc_pub.h.
void intc_service_change_handler(UINT8 int_num, FUNCPTR isr);
}
#endif

namespace esphome::hdmi_screen_receiver {

static const char *const TAG = "hdmi_screen_receiver";

#ifdef USE_BK72XX

// The SPI block of the BK7231N (beken378/driver/spi/spi_bk7231n.h).
static const uint32_t SPI_CTRL = 0x00802700;
static const uint32_t SPI_CONFIG = SPI_CTRL + 0x04;
static const uint32_t SPI_STAT = SPI_CTRL + 0x08;
static const uint32_t SPI_DAT = SPI_CTRL + 0x0C;

// SPI_CTRL
static const uint32_t RXINT_MODE_16 = 1UL << 2;
static const uint32_t RXOVR_EN = 1UL << 5;
static const uint32_t RXINT_EN = 1UL << 7;
static const uint32_t CLOCK_DIVIDER = 0xFFUL << 8;
static const uint32_t CS_UP_INT_EN = 1UL << 16;
static const uint32_t CKPOL = 1UL << 20;
static const uint32_t CKPHA = 1UL << 21;
static const uint32_t SPIEN = 1UL << 23;

// SPI_CONFIG
static const uint32_t SPI_RX_EN = 1UL << 1;

// SPI_STAT
static const uint32_t RXFIFO_RD_READY = 1UL << 2;
static const uint32_t CS_UP = 1UL << 10;
static const uint32_t RXOVR = 1UL << 12;

// Bytes read per interrupt at most, and interrupts between two runs of the
// main loop at most: an input that never stops must not take the CPU from
// WiFi. At 1 MHz the ESP32 fills the FIFO 16 bytes at a time, about 130
// interrupts per picture.
static const uint8_t BYTES_PER_INTERRUPT = 64;
static const uint16_t INTERRUPTS_PER_LOOP = 2048;

static HdmiScreenReceiver *active_receiver = nullptr;  // NOLINT(cppcoreguidelines-avoid-non-const-global-variables)

static void spi_interrupt() {
  if (active_receiver != nullptr)
    active_receiver->handle_interrupt_();
  else
    REG_WRITE(SPI_STAT, REG_READ(SPI_STAT));
}

void HdmiScreenReceiver::configure_spi_(bool enable) {
  uint32_t param;
  REG_WRITE(SPI_CTRL, 0);
  REG_WRITE(SPI_CONFIG, 0);
  REG_WRITE(SPI_STAT, REG_READ(SPI_STAT));
  if (!enable) {
    param = IRQ_SPI_BIT;
    sddev_control(ICU_DEV_NAME, CMD_ICU_INT_DISABLE, &param);
    return;
  }

  param = PCLK_POSI_SPI;
  sddev_control(ICU_DEV_NAME, CMD_CONF_PCLK_26M, &param);
  param = PWD_SPI_CLK_BIT;
  sddev_control(ICU_DEV_NAME, CMD_CLK_PWR_UP, &param);

  // P14..P17 to the SPI block. P17 (MISO) goes back to a plain input: the
  // module never answers, the ESP32 gets nothing guessed on that line.
  param = GFUNC_MODE_SPI_DMA;
  sddev_control(GPIO_DEV_NAME, CMD_GPIO_ENABLE_SECOND, &param);
  param = GPIO_CFG_PARAM(17, GMODE_INPUT);
  sddev_control(GPIO_DEV_NAME, CMD_GPIO_CFG, &param);

  // Old bytes out of the FIFO, bounded in case the FIFO misbehaves.
  for (uint8_t i = 0; i < BYTES_PER_INTERRUPT && (REG_READ(SPI_STAT) & RXFIFO_RD_READY); i++)
    (void) REG_READ(SPI_DAT);
  REG_WRITE(SPI_STAT, REG_READ(SPI_STAT));

  // Register the handler, or replace one the SDK registered before (a
  // second registration with the same priority keeps the old one).
  intc_service_register(IRQ_SPI, PRI_IRQ_SPI, spi_interrupt);
  intc_service_change_handler(IRQ_SPI, spi_interrupt);
  param = IRQ_SPI_BIT;
  sddev_control(ICU_DEV_NAME, CMD_ICU_INT_ENABLE, &param);

  // Slave (no MSTEN), 8 bits, MSB first, hardware chip select (4 wires): an
  // interrupt per 16 received bytes, at a FIFO overrun and when the chip
  // select goes up at the end of a picture.
  uint32_t ctrl = SPIEN | CS_UP_INT_EN | CLOCK_DIVIDER | RXINT_EN | RXOVR_EN | RXINT_MODE_16;
  if (this->spi_mode_ & 2)
    ctrl |= CKPOL;
  if (this->spi_mode_ & 1)
    ctrl |= CKPHA;
  REG_WRITE(SPI_CONFIG, SPI_RX_EN);
  REG_WRITE(SPI_CTRL, ctrl);
}

void HdmiScreenReceiver::handle_interrupt_() {
  // CS_UP stays set until the FIFO is empty: cleared too early, the next
  // picture would run into this one.
  const uint32_t status = REG_READ(SPI_STAT);
  REG_WRITE(SPI_STAT, status & ~CS_UP);

  if (++this->interrupts_since_loop_ > INTERRUPTS_PER_LOOP) {
    REG_WRITE(SPI_CTRL, 0);
    REG_WRITE(SPI_STAT, REG_READ(SPI_STAT));
    this->runaway_ = true;
    return;
  }
  if (status & RXOVR)
    this->overrun_ = true;

  uint8_t *buffer = this->buffers_[this->writing_].data();
  uint16_t length = this->length_;
  for (uint8_t i = 0; i < BYTES_PER_INTERRUPT && (REG_READ(SPI_STAT) & RXFIFO_RD_READY); i++) {
    const uint8_t byte = static_cast<uint8_t>(REG_READ(SPI_DAT));
    if (length < FRAME_SIZE)
      buffer[length] = byte;
    if (length < UINT16_MAX)
      length++;
  }
  this->length_ = length;

  // More bytes than one interrupt reads: the FIFO level calls again.
  const uint32_t tail = REG_READ(SPI_STAT);
  if (tail & RXFIFO_RD_READY)
    return;
  if (!((status | tail) & CS_UP))
    return;

  REG_WRITE(SPI_STAT, CS_UP | RXOVR);
  if (length == FRAME_SIZE && !this->overrun_ && !(tail & RXOVR)) {
    this->frames_++;
    if (!this->frame_ready_) {
      this->ready_ = this->writing_;
      this->frame_ready_ = true;
      this->writing_ ^= 1;
    }
  } else if (length > 0) {
    this->rejected_++;
  }
  this->length_ = 0;
  this->overrun_ = false;
}

#else  // not a BK72xx: builds (host tests), receives nothing

void HdmiScreenReceiver::configure_spi_(bool enable) {}
void HdmiScreenReceiver::handle_interrupt_() {}

#endif

void HdmiScreenReceiver::setup() { this->disable_loop(); }

void HdmiScreenReceiver::start() {
  if (this->running_)
    return;
#ifdef USE_BK72XX
  if (active_receiver != nullptr && active_receiver != this) {
    ESP_LOGE(TAG, "Only one receiver per module");
    return;
  }
  active_receiver = this;
#endif
  this->length_ = 0;
  this->overrun_ = false;
  this->frame_ready_ = false;
  this->runaway_ = false;
  this->status_frames_ = this->frames_;
  this->status_time_ = millis();
  this->configure_spi_(true);
  this->running_ = true;
  this->enable_loop();
  ESP_LOGI(TAG, "Listening to the HDMI side, SPI mode %u", this->spi_mode_);
}

void HdmiScreenReceiver::stop() {
  if (!this->running_)
    return;
  this->configure_spi_(false);
  this->running_ = false;
  this->frame_ready_ = false;
  this->disable_loop();
  ESP_LOGI(TAG, "Stopped listening to the HDMI side");
}

void HdmiScreenReceiver::loop() {
  this->interrupts_since_loop_ = 0;
  if (this->runaway_) {
    this->stop();
    this->status_set_warning();
    ESP_LOGE(TAG, "Stopped: the SPI interrupt kept firing without end");
    return;
  }
  if (!this->frame_ready_)
    return;
  const uint8_t *frame = this->buffers_[this->ready_].data();
  for (auto &callback : this->on_frame_)
    callback(frame);
  this->frame_ready_ = false;
}

std::string HdmiScreenReceiver::status() {
  if (!this->running_)
    return "off";
  const uint32_t now = millis();
  const uint32_t elapsed = now - this->status_time_;
  const uint32_t frames = this->frames_ - this->status_frames_;
  this->status_time_ = now;
  this->status_frames_ = this->frames_;
  if (frames == 0 && this->rejected_ == 0)
    return "no picture";
  char text[40];
  if (frames == 0) {
    snprintf(text, sizeof(text), "no picture (%" PRIu32 " broken)", this->rejected_);
  } else {
    snprintf(text, sizeof(text), "%" PRIu32 " pictures/s", elapsed > 0 ? (frames * 1000 + elapsed / 2) / elapsed : frames);
  }
  return text;
}

void HdmiScreenReceiver::dump_config() {
  ESP_LOGCONFIG(TAG, "HDMI screen receiver:");
  ESP_LOGCONFIG(TAG, "  SPI slave on P14 (clock), P15 (chip select), P16 (data), mode %u", this->spi_mode_);
  ESP_LOGCONFIG(TAG, "  Picture: %u x %u cells, %u bytes", unsigned(GRID), unsigned(GRID), unsigned(FRAME_SIZE));
}

}  // namespace esphome::hdmi_screen_receiver
