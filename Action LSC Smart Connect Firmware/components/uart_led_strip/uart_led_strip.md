# uart_led_strip

WS2811 / WS2812 LED strip on the TX pin of a BK72xx hardware UART, for boards whose data line does not sit on
the SPI pin P16 that ESPHome's `beken_spi_led_strip` needs.

The board has to invert the line between the UART and the strip (an inverter, or a NOR gate as in the
Eurodomest HDMI Sync Box). The idle UART line is high, inverted it rests low, which is what the strip expects.

## How it works

The UART runs at 6.5 Mbaud with 6 data bits, the BK72xx divide their 26 MHz crystal by exactly 4 for that.
One UART frame is 8 slots of 154 ns and carries exactly one LED bit:

| LED bit | UART byte | on the strip |
|---|---|---|
| 1 | `0x20` | 923 ns high, 308 ns low |
| 0 | `0x3E` | 308 ns high, 923 ns low |

These are the values of the original Tuya firmware of the HDMI Sync Box. Bytes are fed into the UART FIFO
with the FreeRTOS scheduler paused, so no other task can stretch a gap long enough to latch the strip half way.

## Example

```yaml
external_components:
  - source:
      type: git
      url: https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware
      path: Action LSC Smart Connect Firmware/components
    components: [uart_led_strip]

uart:
  - id: led_uart
    tx_pin: P0
    baud_rate: 6500000
    data_bits: 6
    parity: NONE
    stop_bits: 1

light:
  - platform: uart_led_strip
    name: LED Strip
    uart_id: led_uart
    num_leds: 28
    channel_colors: BRG
    inhibit_pin: P8
```

- `num_leds`: number of addressable pixels (a WS2811 drives a segment of 3 LEDs as one pixel).
- `channel_colors`: order of the colours on the wire, like in `beken_spi_led_strip`.
- `inhibit_pin` (optional): high holds the data line low. It is high while the strip is dark and during boot,
  so nothing that ends up on the UART can reach the strip.

Move ESPHome's and LibreTiny's serial output off that UART, P0 is UART2 and the default log port of the BK7231N:

```yaml
logger:
  hardware_uart: UART1

bk72xx:
  framework:
    uart_port: 1
    sdk_silent: all
```
