# tuya_profile

The device as its original Tuya firmware set it up, read from what that firmware left in the flash, and the
**universal firmware** built on it: a firmware that runs plugs, power strips and PWM lights with the pins of that
configuration, without a device file.

## What the Tuya firmware leaves behind

Tuya keeps an encrypted key-value storage in the flash (`tuya_storage.cpp`, the format of
[bk7231tools](https://github.com/tuya-cloudcutter/bk7231tools)). Flashing the app area over the air or with
ltchiptool leaves it in place. `tuya_config.cpp` takes these out of it:

| Value | What it holds | Always there? |
|---|---|---|
| `user_param_key` | The hardware setup: relays `rl1_pin`, LEDs `led1_pin`, buttons `bt1_pin`, status LED `netled1_pin`, light channels `r_pin` .. `w_pin`, energy meter `ele_pin` / `vi_pin` / `sel_pin_pin`, the levels (`rl1_lv`), the module, the baud rate of a Tuya MCU. On addressable strips: data line `mosi`, `LedNum`, LED supply `ctrl_pin`, keys `key_pin` / `k2pin_pin` / `k3pin_pin` with their function (`k3sfunc`), `micpin`, `irpin` | Written at the factory, on devices whose firmware reads its pins from it. Firmware with the pins built in (the HDMI Sync Box, the Skyscape light) has none. |
| `baud_cfg` | The baud rate of a Tuya MCU, on firmware with the pins built in | Tuya MCU devices |
| `gw_di` | Product key (`pk`), firmware version, the name of the schema. Its ID and keys are not read. | After the first start |
| the schema (`s_id`) | The datapoints: id, type (bool, value, enum, string, raw), read/write, range and steps, the names of an enum | Only after the device was paired with the Tuya cloud |
| `gw_wsm` | The WiFi network (SSID and password, base64 when `wfb64` is 1). Handed to ESPHome by the universal firmware, see below. | After the device was set up in the Tuya app |

The keys and IDs in the same storage are never read into memory beyond the moment of decryption, and none
of it is logged, the WiFi network neither: the log only says whether there is one. The one exception is the button
"Log WiFi Credentials" of the dump firmware (for tests): SSID and password go into the log in plain text, on that press only.

## In the log

`dump_config` shows everything at the start of the log, and the button "Log Tuya Configuration" again at any
time. With `debug: true` the serial console shows it as well. Example (a plug, paired once):

```
Tuya storage at 0x1EE000
Product key: keyabcdefgh1234
Original firmware: 1.1.8
user_param_key:
  {
    Jsonver:1.1.8,
    module:CB2S,
    rl1_pin:8,
    rl1_lv:1,
    led1_pin:6,
    bt1_pin:7,
    bt1_lv:0,
    ...
  }
  P8  relay 1, active high  (rl1_pin)
  P7  button 1, active low  (bt1_pin)
  ...
WiFi: the original firmware was set up for a network
Datapoints (schema sch123): 5
  DP  20  bool   rw
  DP  21  enum   rw  [white, colour, scene, music]
  DP  22  value  rw  10..1000 step 1 scale 0
Universal firmware: 1 relay, energy meter, 1 button
```

`tools/tuya_profile.py` reads the same from a flash dump on the computer and writes a device file to start from.
With `--schema` it gets the datapoints of a device that was never paired from the schema service of the LibreTiny
project (`schema.upk.libretiny.eu`, the service behind "Download schema" of upk2esphome in ltchiptool): by the
schema ID when the dump has one, otherwise by product key, firmware key, factory pin and versions. Code, type, range
and unit of every datapoint go into the output and into `--esphome`. `--with-license` also sends UUID and auth key,
the login of the device to the Tuya cloud, for products the service doesn't know by their keys; they are never
printed or saved, nor is the activation (device ID, local key) that comes back. The firmware on the device doesn't
ask the service: the datapoints of a Tuya MCU come from the MCU itself (components/device_detect).

## The universal firmware

`lib/universal/universal.yaml` builds every slot the configuration can fill, with a placeholder pin each: 4
relays with LED and button, a status LED, a BL0937 energy meter, a PWM light of each kind (RGBCW, RGBW, RGB,
cold + warm, white), on Beken chips an addressable LED strip (SPI driver, data on P16), and the supply of the
LEDs. This component starts before all of them (setup priority above everything it binds) and

- gives the slots the configuration names their real pins and levels (LibreTiny's pin objects take a new number
  until their component starts),
- switches the other slots off: no setup, no loop, internal (not in Home Assistant, not on the web page), their
  pins point to a number no chip has, which LibreTiny ignores,
- wires what Tuya's firmware did: LED *n* shows relay *n* (one LED for several relays shows "any on"), button
  *n* switches relay *n*, `key_pin` / `total_bt_pin` all relays, or the light; on strips the key with function
  4 (mode) steps through the effects,
- gives the strip its number of LEDs (`LedNum`, at most 165, the limit of the SPI driver) and buffers of that size
  (`strip_length.h`: ESPHome 2026.12 reserves them when the firmware is built, for one LED here), and the LED supply
  (`ctrl_pin`) to ESPHome's `power_supply`, on while a light is on,
- drives the status LED itself (ESPHome's own one sets its pin up before any component, too early).

The energy meter keeps the project's calibration and pin levels of LSC plugs. The light type follows the colour
channels: red + green + blue + cold + warm is RGBCW, with one white channel RGBW, and so on.

Not covered, noted in the log: a Tuya MCU (the module only talks to it), LED drivers on I2C (SM2135, BP5758D),
IR receivers, microphones and the music key, `cwtype 1` lights (brightness + colour temperature channels,
driven as cold + warm). For those the Action Smart-Home Custom Firmware recognises the device and installs the firmware made for it.

### WiFi

The universal firmware takes over the network the original firmware was set up for: before ESPHome's WiFi
starts, it stores it where ESPHome keeps the network of its captive portal. ESPHome connects to it right away,
and when that fails it opens its hotspot with the captive portal after the usual timeout, so the captive
portal stays the fallback. A network ESPHome has already (entered in the captive portal, or configured in the
YAML) always wins and is never replaced. The firmware the Action Smart-Home Custom Firmware installs later finds the network in the same
place and stays connected. Only in the universal firmware: in the detection branch the device asks as before.
`take_over_wifi: false` turns it off.

## Configuration

```yaml
tuya_profile:
  id: universal_profile
  universal: true                  # false: only read and log
  take_over_wifi: true             # the WiFi network of the original firmware
  summary: { name: Tuya Configuration }
  relays:
    - { switch: relay_1, pin: relay_1_pin }        # a gpio switch and the id of its pin
  leds:
    - { output: led_1, pin: led_1_pin }            # a gpio output
  buttons:
    - { binary_sensor: button_1, pin: button_1_pin }
  status_led_pin: { number: P26, allow_other_uses: true }
  power_supply_pin: led_power_pin                  # the pin of a power_supply the lights use
  energy:
    meter: energy_meter                            # an hlw8012 sensor
    cf_pin: energy_cf_pin
    cf1_pin: energy_cf1_pin
    sel_pin: energy_sel_pin
    sensors: [current, voltage, power, energy]
  lights:
    - type: rgbcw                                  # rgbcw, rgbw, rgb, cw, white
      light: light_rgbcw
      outputs:
        red: { output: rgbcw_red, pin: rgbcw_red_pin }
        ...
  addressable:
    light: light_strip                             # a beken_spi_led_strip light
    output: light_strip_output                     # its output_id
```

`lib/universal/universal.yaml` is the complete example.

## Testing

`tests/test_device_detect.py` builds `tuya_config.cpp` with g++ and runs it on flash images from
`tests/device_detect/tuya_flash.py`: storage at several addresses, schema, WiFi plain and base64, `baud_cfg`,
slot plans of plugs, power strips, every light type and addressable strips (the configuration of two
Battletron strips), and that none of the made-up secrets of the image ever shows. On the host platform the
component reads the flash image named by `TUYA_PROFILE_FLASH`.

## What `tools/tuya_profile.py` does, on the device

`tuya_export.cpp` writes what the tool writes: `device_file()` (a device file to start from), `esphome_config()` (a plain
ESPHome configuration of the hardware, like upk2esphome) and `config_json()` (the original configuration without
secrets). The dump firmware has the buttons "Log Device File", "Log ESPHome Configuration" and "Log Configuration JSON".
`tests/test_tuya_export.py` builds the C++ and compares its text with the tool's.

The schema service is not needed on the device: `docs/products/schemas/<schema id>.json` holds the schemas the service
answered once (the tool writes them there when it fetches one, and reads them first), `__init__.py` builds them into the
firmware (`register_schema`), and `read_tuya_config()` takes the datapoints from there when the flash has none (a device
that was never paired). A product nobody resolved yet still needs the tool once (`--schema`, or `--with-license`).
