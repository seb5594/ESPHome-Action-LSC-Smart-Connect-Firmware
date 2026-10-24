# ESPHome Action LSC Smart Connect Firmware

ESPHome firmware for the cheap Tuya based smart home gear that [Action](https://www.action.com) sells under its
own brands: **LSC Smart Connect**, **LSC Battletron** and **Eurodomest**. Everything that pairs with the
*LSC Smart Connect* app, basically.

Flash it once, and the device runs fully local with Home Assistant. No cloud, no app, and a few things the
original firmware can't do (see [What you get](#what-you-get)).

## Contents

<!-- toc:begin -->
- [Find your device](#find-your-device)
- [What you get](#what-you-get)
- [Getting started](#getting-started)
  - [Quick start with Home Assistant](#quick-start-with-home-assistant)
  - [Without a download: remote package](#without-a-download-remote-package)
  - [Ready-made firmware](#ready-made-firmware)
  - [Settings for your device file](#settings-for-your-device-file)
- [Language](#language)
- [Sync](#sync)
- [More](#more)
- [Requirements](#requirements)
- [Credits](#credits)
- [License](#license)
- [Links](#links)
<!-- toc:end -->

## Find your device

Every device is one file, named after its Action article number and its name:
`Action LSC Smart Connect Firmware/devices/light/3224757 - Ceiling Skyscape Light.yaml`. You don't have to type
that path: the device finder takes the article number or a part of the name, in English or German (see
[Getting started](#getting-started)). The number is on the box, the receipt and the product page (`action.com/.../p/3224757/...`). Action keeps the
number when it changes a product a little, and adds `.1`, `.2`, ... when it changes it more. "Since" is the
first time a device shows up in public research, close to its release at Action (`~` = estimated).

Every device with its pins, sources and variants: [docs/devices.md](docs/devices.md).

<!-- devices:begin -->
✓ runs on the author's devices · ○ written from the research of others, not tested with this project yet: tell us how it goes · ◐ unfinished. Small numbers under the article: other numbers on the box or label.

**Lights**

| Article | Device | Chip | Module | Since | What it has | |
|---|---|---|---|---|---|---|
| [3017060](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3017060%20-%20Eurodomest%20HDMI%20Sync%20Box.yaml) | Eurodomest HDMI Sync Box | BK7231N + ESP32 | CBU | 2025 | addressable, microphone - LED strip around the TV, wall washer zones, no HDMI sync yet | ✓ |
| [3206528](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3206528%20-%20Battletron%20Desk%20LED%20Strip%20%283%20m%29.yaml) | LSC Battletron Desk LED Strip (3 m) | BK7231N | - | 2024-12 | addressable, microphone, IR, button | ✓ |
| [3207958](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3207958%20-%20Battletron%20Light%20Bar.yaml) | LSC Battletron Light Bar | BK7231N | on PCB | ~2025 | addressable, microphone, IR, 3 buttons | ✓ |
| [3218223](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218223%20-%20Battletron%20Monitor%20LED%20Strip%20%2890%20cm%29.yaml) | LSC Battletron Monitor LED Strip (90 cm) | BK7231N | CBU | - | addressable, IR, 2 buttons - pins from the configuration of its original firmware | ✓ |
| [3202653.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202653.1%20-%20Battletron%20Mousepad%20XXL.yaml) | LSC Battletron Mousepad XXL | BK7231N | - | - | addressable, button | ✓ |
| [3206306](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3206306%20-%20Ceiling%20Lamp%201500%20lm.yaml) | LSC Smart Connect Ceiling Lamp 1500 lm | BK7231N | on PCB | 2024-12 | addressable RGB + white LEDs | ○ |
| [3007213.2](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3007213.2%20-%20Ceiling%20Light.yaml) | LSC Smart Connect Ceiling Light | BK7231N | CB2S | ~2024 | RGB + CCT | ✓ |
| [3224757](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3224757%20-%20Ceiling%20Skyscape%20Light.yaml) | LSC Smart Connect Ceiling Skyscape Light | BK7238 + Tuya MCU | - | 2026-05 | RGB + CCT (Tuya MCU) - 8 scenes of the app + 5 guessed ones, scene explorer | ✓ |
| [3218147](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218147%20-%20Frameless%20Ceiling%20Light.yaml) | LSC Smart Connect Frameless Ceiling Light | BK7231N | CBU | ~2025 | RGB + CCT, IR | ✓ |
| [970719.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/970719.1%20-%20LED%20Bulb%20A60%20RGB%20%2B%20CCT.yaml) | LSC Smart Connect LED Bulb A60 RGB + CCT | BK7231T | WBLC9 | ~2024 | RGB + CCT | ○ |
| [3000272](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000272%20-%20LED%20Bulb%20White%20Ambiance.yaml)<br><sub>970715, 970716</sub> | LSC Smart Connect LED Bulb White Ambiance | BK7231T | on PCB / WB2L | 2020-12 | CCT | ○ |
| [3200074](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3200074%20-%20LED%20Filament%20Bulb.yaml) | LSC Smart Connect LED Filament Bulb | BK7231T | - | 2023-04 | CCT | ○ |
| [3000342](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000342%20-%20LED%20Light%20Strip%20RGB%20%2B%20CCT.yaml)<br><sub>970752</sub> | LSC Smart Connect LED Light Strip RGB + CCT | BK7231T | on PCB | ~2022 | RGB + CCT, IR, button, 2 variants | ○ |
| [3218153](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218153%20-%20LED%20Strip%20%2820%20m%29.yaml) | LSC Smart Connect LED Strip (20 m) | BK7231N | - | - | RGBIC + CCTIC | ○ |
| [3219270](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3219270%20-%20LED%20Strip%20%2820%20m%29.yaml) | LSC Smart Connect LED Strip (20 m) | BK7231N | - | - | RGBIC + CCTIC - same strip as 3218153 | ○ |
| [3203632.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3203632.1%20-%20LED%20Strip%20%285%20m%29.yaml) | LSC Smart Connect LED Strip (5 m) | BK7231N | - | 2025-09 | RGBIC + CCTIC, microphone, IR, button | ○ |
| [3004154](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3004154%20-%20Mood%20Light.yaml)<br><sub>970743</sub> | LSC Smart Connect Mood Light | BK7231N | CB3S | 2021-11 | RGB + CCT, button | ✓ |
| [3204432](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3204432%20-%20Mood%20Light.yaml) | LSC Smart Connect Mood Light | BK7231N | on PCB | ~2024 | RGBW, button - newer version of the mood light | ○ |
| [3200719](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3200719%20-%20Outdoor%20Flood%20Light%20RGBW.yaml) | LSC Smart Connect Outdoor Flood Light RGBW | BK7231N | CB2L | ~2023 | RGBW | ○ |
| [3216802](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3216802%20-%20Panel%20Lights.yaml) | LSC Smart Connect Panel Lights | BK7231N | CBU | 2025-08 | addressable, IR, button | ✓ |
| [3225769](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225769%20-%20Wall%20Washer%20Light.yaml) | LSC Smart Connect Wall Washer Light | BK7238 | T1-U-HL | ~2026 | addressable, button - zones of the HDMI Sync Box | ✓ |
| [3202086](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml) | LSC Smart Connect XXL LED Strip (10 m) | BK7231N | - | 2024-08 | addressable RGB + white LEDs, IR, button - first version | ○ |
| [3202086.2](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086.2%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml) | LSC Smart Connect XXL LED Strip (10 m) | BK7231N | - | 2025-11 | addressable RGB + white LEDs, microphone, IR, button - second version | ○ |
| [3202086.3](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086.3%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml) | LSC Smart Connect XXL LED Strip (10 m) | BK7231N | CBU | 2025-11 | RGBIC + CCTIC, microphone, IR, button - third version, see [docs/devices/3202086.3](docs/devices/3202086.3/README.md) | ✓ |
| [3200654.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/incomplete/light/3200654.1%20-%20Neon%20LED%20Strip.yaml) | LSC Smart Connect Neon LED Strip | LN882H | on PCB | ~2024 | LED driver missing, IR - unfinished: ESPHome has no LED driver for the LN882H yet | ◐ |

**Plugs and power strips**

| Article | Device | Chip | Module | Since | What it has | |
|---|---|---|---|---|---|---|
| [970762](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/970762%20-%20Power%20Plug%202.0.yaml) | LSC Smart Connect Power Plug 2.0 | BK7231T | WB2S | - | 1 socket, button | ○ |
| [3202087.2](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087.2%20-%20Power%20Plug%2020%20A%20with%20Energy%20Monitor.yaml) | LSC Smart Connect Power Plug 20 A with Energy Monitor | BK7238 | T1-2S-NL | 2026-06 | 1 socket, energy monitoring, button | ○ |
| [3211131](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3211131%20-%20Power%20Strip%20%283%20Sockets%20%2B%202%20USB%29.yaml) | LSC Smart Connect Power Strip (3 Sockets + 2 USB) | BK7231N | - | 2025-01 | 3 sockets, energy monitoring, button | ✓ |
| [3202887](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202887%20-%20Power%20Strip%203680%20W.yaml) | LSC Smart Connect Power Strip 3680 W | BK7231N | CB3S | 2024-12 | 4 sockets, button - 3 sockets + USB, one relay each | ○ |
| [3202888](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202888%20-%20Power%20Strip%203680%20W.yaml) | LSC Smart Connect Power Strip 3680 W | BK7231N | CB3S | ~2024 | 4 sockets, button - 3 sockets + USB, one relay each | ○ |
| [2578677](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/2578677%20-%20Smart%20Plug.yaml)<br><sub>970764</sub> | LSC Smart Connect Smart Plug | BK7231N | CB2S | 2021-10 | 1 socket, button | ○ |
| [2578685](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/2578685%20-%20Smart%20Plug.yaml) | LSC Smart Connect Smart Plug | BK7231T / BK7231N | CB2S / WB2S | 2022-11 | 1 socket, button, 3 variants | ○ |
| [3202087](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml) | LSC Smart Connect Smart Plug with Energy Monitor | BK7231N | CB2S | 2023-12 | 1 socket, energy monitoring, button | ○ |
| [3202087.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087.1%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml) | LSC Smart Connect Smart Plug with Energy Monitor | BK7238 | T1-2S-NL | 2025-12 | 1 socket, energy monitoring, button, 2 variants | ○ |
| [3202088](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202088%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml) | LSC Smart Connect Smart Plug with Energy Monitor | BK7231T | WB2S | ~2024 | 1 socket, energy monitoring, button | ○ |

**Sirens**

| Article | Device | Chip | Module | Since | What it has | |
|---|---|---|---|---|---|---|
| [970772](Action%20LSC%20Smart%20Connect%20Firmware/devices/siren/970772%20-%20Siren.yaml) | LSC Smart Connect Siren | RTL8710BN | - | - | alarm sounds, light, melodies, button | ✓ |

**Other**

| Article | Device | Chip | Module | Since | What it has | |
|---|---|---|---|---|---|---|
| [-](Action%20LSC%20Smart%20Connect%20Firmware/devices/incomplete/sensor/PIR%20Sensor.yaml) | LSC Smart Connect PIR Sensor | ESP8266 + Tuya MCU | - | - |  | ◐ |

<details>
  <summary><b>Known devices without a device file (31)</b></summary>

Found in teardowns, Tasmota templates and device pages, not written for this project yet. A source with
pins is half the work, see [Adding a device](docs/adding_a_device.md).

| Article | Device | Chip | Module | Since | Source |
|---|---|---|---|---|---|
| - | Ceiling Lamp RGB + CCT | BK7231T | WBLC5 | ~2023 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3976436.html) |
| 3007213 | Ceiling Light RGB + CCT (first version) | BK7231N | CB2S | 2022 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3909154.html) |
| 3000842<br><sub>970789</sub> | Ceiling Light White Ambiance 20 W | ESP8266 | - | 2020-07 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_ceiling_light.html) |
| - | Christmas Lights 200 LEDs multicolour | BK7231N | on PCB | ~2022 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3933313.html) |
| 3006824 | Christmas Lights multicolour | ESP8266 | TYWE2S | 2021-12 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_3006824.html) |
| 3008407 | Digital LED Strip RGB + CCT 2x 5 m | BK7231N | on PCB | ~2024 | [elektroda.com](https://www.elektroda.com/rtvforum/topic4090568.html) |
| 3218382 | E27 LED Bulb warm white | unknown | - | - | [action.com](https://www.action.com/de-de/p/3218382/lsc-smart-connect-led-leuchtmittel/) |
| 3208075 | E27 LED Bulbs multicolour (3 pack) | unknown | - | - | [action.com](https://www.action.com/de-de/p/3208075/lsc-smart-connect-smarte-led-leuchtmittel/) |
| - | Filament Bulbs A60 | ESP8266 | - | 2019-09 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_filament-ST64.html) |
| - | Filament LED Bulb extra warm white 350 lm | BK7231T | WBLC5 | ~2022 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3941004.html) |
| 3208076.1 | GU10 LED Bulbs (3 pack) | BK7231N | CBLC5 | ~2025 | [elektroda.com](https://www.elektroda.com/rtvforum/topic4163315.html) |
| 3004919<br><sub>970706</sub> | GU10 LED Spot RGB | BK7231T | - | - | [elektroda.com](https://www.elektroda.com/rtvforum/viewtopic.php?p=20372474#20372474) |
| - | GU10 LED Spot RGB + CCT | BK7231T | on PCB | ~2022 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3937272.html) |
| 3000273 | LED Bulb A55 CCT 1400 lm | ESP8266 | - | 2020-10 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_3000273.html) |
| 2578539.1 | LED Bulb A60 E27 RGB | BK7231N | CBLC5 | ~2025 | [elektroda.com](https://www.elektroda.com/rtvforum/topic4166280.html) |
| 970720 | LED Bulb C45 E14 RGBW | ESP8266 | - | 2019-12 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_C45.html) |
| 2578539 | LED Bulb E27 RGB + CCT 806 lm | BK7231T / BK7231N | WB3L / CB2L / on PCB | 2022-02 | [devices.esphome.io](https://devices.esphome.io/devices/LSC-Light-White-and-Color-Ambiance-2578539/) |
| - | LED Bulb E27 RGB + CCT 806 lm | BK7231T | on PCB | ~2022 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3926917.html) |
| 3003366 | LED Flood Light with motion sensor | BK7231T | WB3S | 2022-01 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_3003366.html) |
| 970702 | LED Spot MR16 RGBW | ESP8266 | - | 2019-10 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_MR16.html) |
| - | LED Strip RGBW (first generation) | ESP8266 | - | 2019-09 | [devices.esphome.io](https://devices.esphome.io/devices/LSC-RGBW-LED-Strip/) |
| - | Outdoor Spotlight | BK7231T | WB2S | ~2022 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3940938.html) |
| - | Outdoor Spotlights (3 pack) | BK7231N | CB2L | ~2022 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3941003.html) |
| 3005447 | Outdoor Wall Light up / down | ESP8266 | - | 2022-08 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_3005447.html) |
| 3225778 | RGBIC + CCTIC LED Strip 10 m (24 W) | LN882H | on PCB | ~2026 | [elektroda.com](https://www.elektroda.com/rtvforum/topic4185089.html) |
| 3004197 | Outdoor Plug with two sockets | ESP8266 | TYWE2S | 2022-08 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_3004197.html) |
| 3004200 | Outdoor Plug with two sockets (newer) | unknown | - | 2023-04 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_3004200.html) |
| - | Smart Plug (first generation) | ESP8266 | - | 2021-07 | [devices.esphome.io](https://devices.esphome.io/devices/LSC-Smart-Connect-Switch/) |
| 3006033<br><sub>970806</sub> | Dimmer Switch | BK7231T | WB3S | ~2022 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3926915.html) |
| 0742978017955 | Infrared Panel Heater 500 W - EAN, Tuya MCU inside | RTL8720CF | WBR3 | 2023-11 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_0742978017955.html) |
| 3207304 | Wall Dimmer - chip not supported by ESPHome | ECR6600 | AXY2S | ~2024 | [elektroda.com](https://www.elektroda.com/rtvforum/topic4097544.html) |

</details>
<!-- devices:end -->

**Variants.** Some article numbers stand for more than one board. Those files list the boards at the top, set
yours in your own file, e.g. `device_variant: wb2s`. If a device behaves differently than described, open it and
compare the module and the pins with the file before flashing.

## What you get

**Lights**
- The scenes of the LSC app (Night, Read, Working, ..., Iceland blue, Glacier express, ...) plus ESPHome's
  own effects. The last effect comes back when the light is turned on again.
- Strips with white LEDs (XXL LED Strips, RGBIC + CCTIC strips, the 1500 lm ceiling lamp) are one light with a
  colour and a white mode, like in the app, and keep all effects of a strip.
- Sound reactive "Music Mode" on strips with a microphone: the music effects are effects of the light, the
  switch brings back what the light showed before.
- [Sync](#sync) with E1.31 / sACN, WLED realtime and the colour zones of the HDMI Sync Box.
- Power-on behaviour after a power cut: off, on or last state (the default).

<details>
  <summary>More for lights</summary>

- Auto-off timer, physical buttons, IR receiver logging for the original remote.
- An optional "LED Power Limit" for strips in boxes that get warm (the HDMI Sync Box).
- Lights run by a Tuya MCU: brightness, white tone, colour, the MCU's own scenes as effects. ESPHome stays in
  charge of the light, also after a power cut, see [Devices with a Tuya MCU](docs/tuya_mcu.md).
- Lights next to the TV show the zones of the HDMI Sync Box, see [Around the TV](docs/tv_sync.md).

</details>

**Plugs and power strips**
- One switch per socket plus a master switch on strips.
- Power-on behaviour after a power cut: off, on or last state.
- Status LED mode (follow relay, inverted, off), child lock, auto-off timers.
- Energy monitoring with overload protection.

**Siren**
- Steady, pulse, two-tone, wail, yelp, fire alarm (ISO 8201 temporal-three), CO alarm (temporal-four), SOS.
- Volume, light mode (off + flash = silent alarm), stops by itself after the alarm duration.
- Doorbell, test chime, arm / disarm chirps, and a Home Assistant action that plays any RTTTL melody.

**Everything**
- Entity names in English or German, picked automatically (see [Language](#language)).
- Diagnostic entities that stay out of the way (disabled by default, or hidden unless `debug: true`).

## Getting started

You need a device that already runs ESPHome (or another LibreTiny firmware), or you flash it first:

- **In the browser:** the [flasher website](https://github.com/seb5594/Action-LSC-Smart-Flasher-Website), a Docker
  image to host yourself, flashes Beken chips (BK7231N, BK7231T, BK7238) over a USB serial adapter, recognises the chip by itself and
  saves the original firmware first. Chrome or Edge on a computer.
- **The starter firmware** (`lsc-starter-<chip>-<language>` in every release) is the easy way in: flash it once
  and join its hotspot.
  - When the original firmware left its pin setup in the flash, the starter **runs the device right away** as the
    universal firmware: relays with their LEDs and buttons, energy meter, PWM light, addressable LED strip, all
    from that setup, no device file needed
    ([tuya_profile](Action%20LSC%20Smart%20Connect%20Firmware/components/tuya_profile/tuya_profile.md)). A
    device that was set up in the Tuya app joins that WiFi network by itself, the hotspot stays the fallback.
    The firmware made for the device (names, effects, more settings) is one click away.
  - Otherwise it finds out which device it is, from a Tuya MCU or with a question or two ("press the button",
    "which colour does the light show"), and installs its firmware, by itself when it is certain
    ([device_detect](Action%20LSC%20Smart%20Connect%20Firmware/components/device_detect/device_detect.md)).
  - "Log Tuya Configuration" writes the whole configuration of the original firmware into the log: pins,
    product key and, on devices that were paired with the Tuya cloud once, every datapoint with type and range.
    `tools/tuya_profile.py` reads the same from a flash dump and writes a device file to start from.
- [ltchiptool](https://github.com/libretiny-eu/ltchiptool) over UART handles every chip here (the RTL8710BN of
  the siren too), [tuya-cloudcutter](https://github.com/tuya-cloudcutter/tuya-cloudcutter) works over the air
  for many devices with older Tuya firmware.

### Quick start with Home Assistant

Open the **Terminal** app of Home Assistant (Settings → Apps, "Terminal & SSH") and paste these lines one
after the other:

```sh
# 1. Put the firmware into your ESPHome folder (run it again to update)
curl -fsSL https://raw.githubusercontent.com/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/main/install.sh | sh

# 2. Find your device: article number, chip, name
curl -fsSL https://raw.githubusercontent.com/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/main/install.sh | sh -s -- list

# 3. Create the device file, here for the plug 3202087.2, named kitchen-plug
curl -fsSL https://raw.githubusercontent.com/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/main/install.sh | sh -s -- new 3202087.2 kitchen-plug
```

Then open the ESPHome dashboard: `kitchen-plug` is there, click **Install**. If the dashboard asks for
`wifi_ssid` and `wifi_password`, add them under **Secrets**.

<details>
  <summary>What the script does, and doing it by hand</summary>

[install.sh](install.sh) downloads `Action-LSC-Smart-Connect-Firmware.zip` of the latest
[release](https://github.com/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/releases) and puts the folder
`Action LSC Smart Connect Firmware` into `/config/esphome`. Your own files stay as they are, the folder is
replaced on every update, so don't change files in it: override values in your device file instead.

By hand: unpack the archive into `/config/esphome` (File editor, Samba or Studio Code Server app). It also
holds the example device files, `example-*.yaml`:

```
esphome/
├── secrets.yaml
├── kitchen-plug.yaml
├── example-living-room-mood-light.yaml
└── Action LSC Smart Connect Firmware/
```

A device file then points into the folder. The device finder (`device.yaml`) picks the device by its article
number, or by a part of its name in English or German (`Ceiling Skyscape`, `Deckenleuchte Skyscape`). If a name
fits several devices, or none, the build stops and says so:

```yaml
packages:
  device: !include
    file: Action LSC Smart Connect Firmware/device.yaml
    vars: { device: 3202087.2 }

substitutions:
  device_hostname: kitchen-plug

wifi:
  ssid: !secret wifi_ssid
  password: !secret wifi_password
```

`--ref main` installs the newest state of the repository instead of the release, `--dir <folder>` another
ESPHome folder.

</details>

### Without a download: remote package

ESPHome can fetch the files from GitHub itself. Create a new device in the ESPHome dashboard and replace its
YAML with:

```yaml
packages:
  device:
    url: https://github.com/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware
    ref: v2.0.0
    files:
      - path: Action LSC Smart Connect Firmware/device.yaml
        vars: { device: 3202087.2, firmware_from: v2.0.0 }

substitutions:
  device_hostname: kitchen-plug
  device_friendly_name: Kitchen Plug

wifi:
  ssid: !secret wifi_ssid
  password: !secret wifi_password
```

`ref: v2.0.0` keeps the device on this release, `ref: main` follows every change. `firmware_from` tells the
firmware to fetch its own components from GitHub as well, use the same value as `ref`. [examples/](examples) has
this one, a local one and one for building firmware with the
[version counter](docs/development.md#version-numbers).

### Ready-made firmware

Every [release](https://github.com/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/releases) carries a finished
firmware per device, variant and language, e.g. `lsc-3202087.2-de.uf2`. Nothing to build, good for trying a
device or for sharing with someone who doesn't run ESPHome:

1. Flash the file with [ltchiptool](https://github.com/libretiny-eu/ltchiptool), or upload it on the web page
   of a device that runs ESPHome already (e.g. ESPHome Kickstart from tuya-cloudcutter).
2. Join the WiFi hotspot `lsc-<article>-<mac>-fallback` (password `ESPHome1337`) and pick your network.
3. Home Assistant finds the device by itself.

Updates come like for any ESPHome device: the "Firmware" entity checks the latest release, Home Assistant offers
the new version, one click installs it. "Firmware Language" switches the device to the other language the same
way, over WiFi, "Change Device" goes back to the starter firmware to pick another device. The WiFi settings stay. After a change of language Home Assistant sees the entities under their
new names as new ones, remove the old ones there.

<details>
  <summary>Why there is no single firmware for all devices (yet)</summary>

The devices use six different chips (BK7231N, BK7231T, BK7238, RTL8710BN, LN882H, ESP8266), and a firmware only
runs on the chip it was built for. Within one chip, ESPHome builds every pin, light type and entity into the
firmware. Switching the language at runtime fails for a similar reason: Home Assistant tells entities apart by
their names, so new names are new entities either way. Hence one small file per device and language.

What comes close: one **starter firmware per chip** that finds out which device it runs on and installs the
right firmware over WiFi (see Getting started), and the release firmware installs updates and the other
language the same way
([release_update](Action%20LSC%20Smart%20Connect%20Firmware/components/release_update/release_update.md)).
"Change Device" on a release firmware goes back to the starter.

</details>

### Settings for your device file

| Substitution | Default | |
|---|---|---|
| `device_hostname` | - | **required**, network name of the device |
| `device_friendly_name` | from the hostname | name in Home Assistant |
| `device_variant` | first variant | the board, for article numbers with more than one (see the device file) |
| `language` | auto | `en` or `de`, see [Language](#language) |
| `debug` | `false` | verbose logging, all diagnostic entities and, on Tuya MCU devices, the whole serial traffic |
| `wifi_fallback_ap_password` | `ESPHome1337` | password of the fallback hotspot, change it |
| `wifi_power_save_mode` | `NONE` | `LIGHT` lets the radio sleep between beacons: less heat, slower reactions |
| `hdmi_sync_box` | `NONE` | lights only: the `device_hostname` of an HDMI Sync Box whose zones the light can show |
| `firmware_from` | `local` | where the project's own components come from: the installed folder, or a GitHub branch / tag (`v2.0.0`) for remote packages |
| `preferences_save_delay` | `2s` | how long after a change the state is written to the flash, so it survives a power cut |

Anything from the device file and the `lib/` files can be overridden the same way, e.g.
`light_transition_length` or `device_pwm_max_power`. For an encrypted API connection (recommended) add

```yaml
api:
  encryption:
    key: !secret kitchen_plug_api_key
```

## Language

Entity names are compiled into the firmware, so the language has to be known while ESPHome reads the YAML:

1. `language: de` in your device file (or `esphome -s language de run ...`)
2. the time zone of the ESPHome server (`TZ`), e.g. `Europe/Berlin`: the ESPHome app in Home Assistant always
   gets the time zone of your Home Assistant, so the language follows it
3. the locale of the build machine (`LC_ALL`, `LC_MESSAGES`, `LANG`), e.g. `de_DE.UTF-8`
4. English

<details>
  <summary>Fallback, and adding a language</summary>

English is always loaded underneath, so anything that isn't translated yet shows up in English instead of
breaking the build. The language code ends up in the device comment in the ESPHome dashboard, and the
serial log at boot also says why it was picked.

**Adding a language:** copy `lib/translations/en.yaml` to `lib/translations/<code>.yaml` and translate it
(leaving out keys is fine, every text is a `lang_key_*` substitution), then add the code to
`translation_languages` and its time zones to `translation_timezones` in `lib/core/translations.yaml`.

</details>

## Sync

Lights can show colours that something else streams to them. Pick the source in Home Assistant, "Sync
Protocol":

| Source | Port | Sent by |
|---|---|---|
| E1.31 / sACN | UDP 5568 | OpenRGB, xLights, Jinx!, Razer Chroma through a bridge: universe 1, red, green, blue per LED |
| WLED realtime | UDP 21324 | Hyperion, LedFx, Prismatik, WLED ("Send realtime"): DRGB, DRGBW, DNRGB and WARLS |
| HDMI Sync Box | UDP 18511 | the box, see [Around the TV](docs/tv_sync.md) |

While a source is picked the light is on and shows the stream, its brightness still dims it. "None" ends it and
switches the light off. Only the picked protocol listens. On a strip every LED gets its own colour, a PWM light
shows the first one. Send the stream to the IP of the light, a packet carries up to 127 LEDs.

## More

| | |
|---|---|
| [docs/devices.md](docs/devices.md) | every device with pins, sources and variants |
| [docs/adding_a_device.md](docs/adding_a_device.md) | a new device in one file: types, boards, variants, where to find pins |
| [docs/tuya_mcu.md](docs/tuya_mcu.md) | devices with a Tuya MCU: datapoints, scenes, the handshake |
| [docs/tv_sync.md](docs/tv_sync.md) | HDMI Sync Box, LED layout, wall washers next to the TV |
| [docs/development.md](docs/development.md) | layout, conventions, version numbers, releases, checks |
| [components/rgb_cct_strip](Action%20LSC%20Smart%20Connect%20Firmware/components/rgb_cct_strip/rgb_cct_strip.md) | the light for strips with white LEDs |
| [components/uart_led_strip](Action%20LSC%20Smart%20Connect%20Firmware/components/uart_led_strip/uart_led_strip.md) | LED strips behind a UART (HDMI Sync Box) |
| [components/release_update](Action%20LSC%20Smart%20Connect%20Firmware/components/release_update/release_update.md) | firmware updates from the releases, on Beken, Realtek and LN882H chips |
| [components/device_detect](Action%20LSC%20Smart%20Connect%20Firmware/components/device_detect/device_detect.md) | the device detection of the starter firmware |
| [components/tuya_profile](Action%20LSC%20Smart%20Connect%20Firmware/components/tuya_profile/tuya_profile.md) | the Tuya configuration of the original firmware, the universal firmware |
| [docs/devices.json](docs/devices.json) | the device list for the [flasher website](https://github.com/seb5594/Action-LSC-Smart-Flasher-Website) (generated) |
| [docs/roadmap.md](docs/roadmap.md) | what is planned: every Action device, a starter firmware per chip |
| [CHANGELOG.md](CHANGELOG.md) | what changed, and how to move from 1.x |

## Requirements

ESPHome 2026.8.0 or newer. That is the oldest release that reads every device here: 2026.8.0 brought
`channel_colors` for the LED strips, 2026.6.0 the BK7238 and 2026.4.0 substitutions in `!include` paths. The
CI checks all devices against exactly this release as well as against the newest one.

## Credits

Most devices here exist because someone opened one up and wrote down what they found. Thanks to
BasvanderHelm ([LSC-in-ESP-Home](https://github.com/BasvanderHelm/LSC-in-ESP-Home)), twoenter, etzisim,
michauMiau, Anbraten, marcelolcosta, Virusmater, Dimitry and Olliver Schinagl
([devices.esphome.io](https://devices.esphome.io)), roely15mol, samurai1201, snakesrules94 and the authors of
the [elektroda.com](https://www.elektroda.com) teardowns behind the [OpenBeken device
list](https://openbekeniot.github.io/webapp/devicesList.html) and of the [Tasmota
templates](https://templates.blakadder.com). Each device file names its sources.

## License

[MIT](LICENSE). Use it, change it, sell devices with it; keep the copyright notice.

## Links

- [Home Assistant Community: LSC HDMI Sync Box](https://community.home-assistant.io/t/local-tuya-lsc-hdmi-syncbox-from-action/929813)
- [tuya-cloudcutter issue #856: XXL LED Strip 3202086.3](https://github.com/tuya-cloudcutter/tuya-cloudcutter/issues/856)
