# ln882h_spi_led_strip

Addressable LED strips (WS2812, SK6812, APA106, SM16703) on the SPI0 MOSI pin of an LN882H.

ESPHome's `spi_led_strip` needs its `spi` bus, which exists on ESP32, ESP8266 and RP2 only. `beken_spi_led_strip` is for
the Beken chips. This component is the same idea for the LN882H, on the SPI0 peripheral of its SDK (`hal_spi.h`).

```yaml
external_components:
  - source: ...
    components: [ln882h_spi_led_strip]

light:
  - platform: ln882h_spi_led_strip
    pin: P6                  # P0..P12 and P19..P25
    chipset: SM16703         # WS2812, SK6812, APA106, SM16703
    num_leds: 36             # at most 128
    channel_colors: GRB
```

## How it works

The SPI runs with 16 bit words, MSB first. One word is one LED bit: the first n bits high, the rest low. The SPI clock is
the APB clock divided by 2, 4, ... 256, whichever makes a word closest to 1.25 us (the SDK says which APB clock there is).
n follows from how long the chipset keeps the line high for a 0 (WS2812 400 ns) and for a 1 (800 ns), at that clock. After the
data come 200 low words (about 320 us), so the strip latches.

The processor writes the words one after the other (no DMA), about 1.6 us per LED bit: a strip of 36 zones with three
colours is 864 words, under 1.5 ms. That is why the number of LEDs is limited to 128.

## Not tried on a device yet

The code builds for the LN882H (the CI compiles `devices/light/3200654.1 - Neon LED Strip.yaml` with every new
ESPHome), nobody has put a strip on it. The SDK headers are C only, so the SDK calls are in `ln882h_spi_hal.c`, the
C++ part sees `ln882h_spi_hal.h`. What may need a closer look on the device: the SPI clock the log shows under "SPI
clock" (`dump_config`), the timing of the words on a scope or logic analyser, and whether the SDK or the WiFi uses the
same pin or peripheral.
