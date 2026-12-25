# hdmi_screen_receiver

The picture of the TV inside an Eurodomest HDMI Sync Box. Its ESP32 looks at the HDMI signal and sends the WiFi
module (CBU, BK7231N) a picture of 16 x 16 colour cells over SPI; this component receives it on the CBU.
`lib/light/tv_backlight/screen_sync.yaml` puts it on the LED strip.

## The link

Found in the original firmware of the CBU (Tuya 1.0.7) and its boot log, the same as the ESP32 reports for
itself (`output_spi_freq = 1000000`):

| | |
|---|---|
| Pins | P14 clock, P15 chip select, P16 data from the ESP32 (MOSI), P17 unused (MISO, left as an input) |
| Mode | the CBU is the slave, SPI mode 2 (clock idles high, data on the first edge), 8 bits, MSB first, 1 MHz |
| Picture | one chip select = 768 bytes: 16 rows of 16 cells from the top left, red, green, blue each, no header |

The original firmware takes one row or column of the picture per side of the strip (rows 2 and 15, columns 2
and 15 of 16 by default, set in the Tuya app as zone start and end), spreads the segments of the side along it
and samples the cell under the middle of each segment. Every cell then goes through a tone curve, the same for
red, green and blue (function 0x5d3f4, defaults gamma 0.6 and scale 0.9 at 0x400a0c: darker mid tones, at most
90 %), and the sync level: three times as bright, capped at 100, 50 or 20 % ("strong", "medium", "weak").
Without the tone curve the dark noise of the VGA sampling, slightly blue, comes out as a clear blue.

`screen_mapper.h` does all of it without hardware: `ScreenMapper::strip()` gives the colours of the strip,
`ScreenMapper::zones()` nine zones for the lights next to the TV. The zones are regions of the picture between
the rows and columns of the layout (no black bars): a quarter on the left, a quarter on the right and the half
between them, each in thirds from the bottom up, the middle one of the centre the whole picture. Both keep
their buffers, nothing is allocated per picture.

## How it receives

LibreTiny builds the Beken SDK without its SPI slave driver, so the component sets the SPI block up itself: an
interrupt every 16 bytes in the FIFO, one at a FIFO overrun and one when the chip select goes up. The interrupt
reads the FIFO into one of two buffers, a complete picture of exactly 768 bytes swaps them, anything else is
counted and thrown away. `loop()` hands each picture to the callbacks. An interrupt that never stops is caught
(at most 2048 between two runs of the main loop) and switches the receiver off, so WiFi and OTA stay reachable.

Nothing runs while it is stopped; `screen_sync.yaml` starts it only while "HDMI Picture" is the source of the
light.

## Configuration

```yaml
hdmi_screen_receiver:
  id: hdmi_screen
  spi_mode: 2          # 0..3, the box uses 2
```

```cpp
id(hdmi_screen)->start();
id(hdmi_screen)->add_on_frame_callback([](const uint8_t *frame) { /* 768 bytes */ });
id(hdmi_screen)->status();   // "25 pictures/s", "no picture"
```

BK7231N only (the CBU of the box). On other platforms it builds and receives nothing.

## Testing

`tests/test_hdmi_screen.py` checks the sampling and the tone curve against the formulas of the original firmware,
the direction of every side for both strip starts, the wall mounting, the mirror, the zones and the sync levels.
