# Adding a device

A device file holds what is special about the product: its name and number, the board, the type, the pins.
Everything else comes from `lib/`. Put it into `devices/<light|socket|siren>/<article number> - <name>.yaml` of
the firmware folder (`Action LSC Smart Connect Firmware/`), e.g. `devices/light/1234567 - Some Lamp.yaml`:

```yaml
# LSC Smart Connect Some Lamp (Action 1234567)
# RGB and tunable white on five PWM pins, BK7231N.
#
# Research: your-name, https://www.elektroda.com/rtvforum/topic0000000.html

packages:
  device: !include ../../lib/device.yaml

substitutions:
  device_chip: bk7231n             # a file in lib/boards
  device_type: light/pwm/rgbww     # a file in lib, without .yaml

  device_product_name: Some Lamp
  device_product_names: { de: Irgendeine Lampe }
  device_product_id: 1234567
  device_researched_by: your-name
  device_reference: https://www.elektroda.com/rtvforum/topic0000000.html

  device_pin_red: P06
  device_pin_green: P07
  device_pin_blue: P08
  device_pin_cold_white: P24
  device_pin_warm_white: P26

  # Optional hardware turns itself on when its pin is set.
  device_pin_power_button: P14
```

- `device_researched_by` names whoever found out how the device works. Took the pins from someone else? Name
  them, not yourself.
- `device_reference` links the place where that research is written down: the forum thread, issue or device
  page with the pinout.

Both end up in the comment of the device in the ESPHome dashboard, together with the product name in the
language of the firmware (`device_product_names`, English is `device_product_name`).

Then add what the file can't know (WiFi module, since when the device is around, other numbers on the label)
to [catalog.yaml](catalog.yaml) and update the overview and the device finder:

```
python scripts/devices.py docs
```

## Types

| File | For |
|---|---|
| `lib/light/addressable/led_strip.yaml` | addressable strips (WS2811, WS2812, SM16703, SK6812), on P16 or behind a UART, with white LEDs (`device_led_driver: rgb_cct`) |
| `lib/light/pwm/rgbww.yaml` | RGB + cold/warm white on 5 PWM channels |
| `lib/light/pwm/rgbw.yaml` | RGB + one white on 4 PWM channels |
| `lib/light/pwm/rgb.yaml` | RGB on 3 PWM channels |
| `lib/light/pwm/cwww.yaml` | tunable white on 2 PWM channels |
| `lib/light/bp5758d/rgbww.yaml` | RGB + cold/warm white on a BP5758D LED driver (two wires: `device_pin_clock`, `device_pin_data`, a channel and a current per colour) |
| `lib/light/tuya_mcu/light.yaml` | lights run by a Tuya MCU, no PWM pins (see [Devices with a Tuya MCU](tuya_mcu.md)) |
| `lib/socket/power_socket.yaml` | plugs and power strips with 1 to 12 sockets |
| `lib/siren/pwm_buzzer.yaml` | piezo sirens |

Boards: `lib/boards/` (BK7231N, BK7231T, BK7238, RTL8710BN, LN882H, ESP8266). The comments at the top of each
file list what can be set.

## Variants

Some article numbers stand for more than one board. Such a file lists the pins per board in
`device_variants` and picks one with `device_variant`, see
[devices/socket/2578685 - Smart Plug.yaml](../Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/2578685%20-%20Smart%20Plug.yaml):

```yaml
  device_variant: bk7231t
  device_variants:
    bk7231t: { chip: bk7231t, relay: P8, relay_led: P6, button: P7, network_led: P26 }
    bk7231n: { chip: bk7231n, relay: P6, relay_led: P8, button: P7, network_led: P26 }

  device_pin_socket_relays: ["${ device_variants[device_variant].relay }"]
```

## Where to find pins

Pins of Tuya devices can often be found in the
[OpenBeken device list](https://openbekeniot.github.io/webapp/devicesList.html), on
[devices.esphome.io](https://devices.esphome.io), in a teardown on [elektroda.com](https://www.elektroda.com)
or in the [Tasmota templates](https://templates.blakadder.com). The list of
[known devices without a device file](../README.md#find-your-device) links what is known so far.

For buttons on unknown boards, [tools/gpio_probe_bk7231n.yaml](../Action%20LSC%20Smart%20Connect%20Firmware/tools/gpio_probe_bk7231n.yaml) helps.

Pull requests with new devices are very welcome.
