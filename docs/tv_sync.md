# Around the TV: HDMI Sync Box and wall washers

The Eurodomest HDMI Sync Box drives a strip on the back of the TV. Tell it where the strip sits: "TV Size"
(32" to 65") and "TV Mounting" (on a stand: left, top, right; on the wall: all the way round) fill in the
segments per side, "Show LED Layout" lights every side in its own colour for 30 seconds so you can compare
it with the TV. Numbers changed by hand switch the size to "Custom".
[examples/dashboards/tv_layout_card.yaml](../examples/dashboards/tv_layout_card.yaml) draws the layout on a
dashboard.

## Lights next to the TV

Lights next to the TV can join in, e.g. one LSC Smart Wall Washer Light on each side, or one below the TV:

1. In the device file of that light: `hdmi_sync_box: hdmi-sync-box` (the `device_hostname` of your box).
2. On that light in Home Assistant: "Position at the TV" (left, centre, right) and "Sync Protocol" =
   "HDMI Sync Box".
3. On the box: "Wall Washer Sync" on.

A light on the left shows the bottom, middle and top of the left side of the TV strip, one on the right the
right side, one in the centre the bottom centre, the whole picture and the top centre. A light without single
LEDs shows the middle zone. The colours travel with ESPHome's own packet transport over UDP broadcast, there
are no addresses to set up.

<details>
  <summary>The box itself</summary>

The WiFi module (CBU, BK7231N) drives the strip through a UART and a NOR gate: ESPHome's SPI driver can't reach
that pin, the project's own component [uart_led_strip](../Action%20LSC%20Smart%20Connect%20Firmware/components/uart_led_strip/uart_led_strip.md) does.
The ESP32 next to it handles the HDMI side; talking to it is not done yet, so the box shows effects, music and
the streams of the [Sync](../README.md#sync) protocols, not yet the picture of the TV.

`device_led_power_limit` keeps the strip below a share of its full power, the box gets warm otherwise.

</details>
