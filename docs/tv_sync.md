# Around the TV: HDMI Sync Box and wall washers

The Eurodomest HDMI Sync Box drives a strip on the back of the TV. Tell it where the strip sits: "TV Size"
(32" to 65") and "TV Mounting" (on a stand: left, top, right; on the wall: all the way round) fill in the
segments per side, "Show LED Layout" lights every side in its own colour for 30 seconds so you can compare
it with the TV. Numbers changed by hand switch the size to "Custom".
[examples/dashboards/tv_layout_card.yaml](../examples/dashboards/tv_layout_card.yaml) draws the layout on a
dashboard.

## The picture of the TV

"Sync Protocol" = "HDMI Picture" (the default on the first start) puts the picture of the TV on the strip, like
the original firmware. The settings are the ones of the Tuya app:

| Setting | |
|---|---|
| Picture Row Top / Bottom | the rows of the 16 x 16 picture the top and bottom of the strip show (default 2 and 15) |
| Picture Column Left / Right | the columns the sides show (default 2 and 15). 1 and 16 are the very edge, where black bars sit |
| Picture Sync Level | strong, medium, weak: every cell three times as bright, at most 100, 50 or 20 % |
| Mirror Picture | swaps left and right, if the sides show the wrong half of the screen |
| HDMI Input | diagnostic: pictures per second, or "no picture" |

Check the layout first ("Show LED Layout"), then the picture: a red screen on the left half should light the
left side. If it lights the right one, switch on "Mirror Picture". Without a picture for 2 seconds the strip
goes dark.

## Lights next to the TV

Lights next to the TV can join in, e.g. one LSC Smart Wall Washer Light on each side, or one below the TV:

1. On that light in Home Assistant: "Position at the TV" (left, centre, right) and "Sync Protocol" =
   "HDMI Sync Box". The LSC Smart Wall Washer Light finds the box by itself: the sensor "HDMI Sync Box" shows
   its name, whatever you called it. (Another light type: `hdmi_sync_box: AUTO` in its device file.)
2. On the box: "Wall Washer Sync" on.

The box is recognised by what it sends (the colour zones), not by its name, so a published binary needs no
setup. The first box heard is followed. With several boxes in the network the sensor lists them all, type the
name of the one you want into "HDMI Sync Box Name" (empty = the first one). `hdmi_sync_box: <name>` in the
device file sets that name from the start. The light listens only while "HDMI Sync Box" is the sync protocol,
so the box shows up once that is picked.

While the box shows the HDMI picture, the zones are regions of the picture itself: a light on the left shows
the left quarter of the picture in thirds from the bottom up (bottom, middle, top), one on the right the right
quarter, one in the centre the bottom of the middle half, the whole picture and its top. Black bars stay out
(the rows and columns of "Picture Row" and "Picture Column"), the colours get the same tone curve and sync level
as the strip. With effects, music or a WLED / E1.31 stream the zones come from the strip instead: the bottom,
middle and top of its left and right side. A light with single LEDs spreads the three zones over them in
order (the Wall Washer Light: 18 LEDs, six per zone; "Flip Zones" turns them round), a light without single
LEDs shows the middle zone. The colours travel with ESPHome's own packet transport over UDP broadcast, there
are no addresses to set up.

<details>
  <summary>The box itself</summary>

The WiFi module (CBU, BK7231N) drives the strip through a UART and a NOR gate: ESPHome's SPI driver can't reach
that pin, the project's own component [uart_led_strip](../Action%20LSC%20Smart%20Connect%20Firmware/components/uart_led_strip/uart_led_strip.md) does.
The ESP32 next to it handles the HDMI side and sends the CBU a picture of 16 x 16 colour cells over SPI,
[hdmi_screen_receiver](../Action%20LSC%20Smart%20Connect%20Firmware/components/hdmi_screen_receiver/hdmi_screen_receiver.md)
receives it.

`device_led_power_limit` keeps the strip below a share of its full power, the box gets warm otherwise.

</details>
