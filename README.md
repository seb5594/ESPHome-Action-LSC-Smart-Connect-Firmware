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
- [Light groups](#light-groups)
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
✓ runs on the author's devices · ○ written from the research of others, not tested with this project yet: tell us how it goes · ◐ unfinished. Small numbers under the article: other numbers on the box or label. Photos of the boxes: [Tuya Cloudcutter database](https://tuya-cloudcutter.github.io/). **Released** and **Sold until**: dates from the catalog, otherwise estimates marked `~` (how: the comment above `estimate_dates` in scripts/devices.py).

**Lights**

| Article | | Device | Chip | Module | Released | Sold until | What it has | |
|---|---|---|---|---|---|---|---|---|
| [3017060](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3017060%20-%20Eurodomest%20HDMI%20Sync%20Box.yaml) |  | Eurodomest HDMI Sync Box | BK7231N + ESP32 | CBU | 2025 | on sale | addressable, microphone - LED strip around the TV, wall washer zones, no HDMI sync yet | ✓ |
| [3225765](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225765%20-%20Eurodomest%20HDMI%20Sync%20Box%20%282nd%20generation%29.yaml) |  | Eurodomest HDMI Sync Box (2nd generation) | BK7238 | T1 (BK7238) | ~2026 | on sale | addressable, microphone, button - second generation of the HDMI Sync Box: pins read from the code of its original firmware | ○ |
| [3206528](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3206528%20-%20Battletron%20Desk%20LED%20Strip%20%283%20m%29.yaml) |  | LSC Battletron Desk LED Strip (3 m) | BK7231N | - | 2024-12 | on sale | addressable, microphone, IR, button | ✓ |
| [3207958](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3207958%20-%20Battletron%20Light%20Bar.yaml) |  | LSC Battletron Light Bar | BK7231N | on PCB | ~2025 | on sale | addressable, microphone, IR, 3 buttons | ✓ |
| [3218223](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218223%20-%20Battletron%20Monitor%20LED%20Strip%20%2890%20cm%29.yaml) |  | LSC Battletron Monitor LED Strip (90 cm) | BK7231N | CBU | ~2025 | on sale | addressable, IR, 2 buttons - pins from the configuration of its original firmware | ✓ |
| [3202653.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202653.1%20-%20Battletron%20Mousepad%20XXL.yaml) |  | LSC Battletron Mousepad XXL | BK7231N | - | ~2024 | on sale | addressable, button | ✓ |
| [3225182](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225182%20-%20Aurora%20Desk%20Lamp.yaml) |  | LSC Smart Connect Aurora Desk Lamp | BK7238 | - | ~2026 | on sale | RGBW | ✓ |
| [3206306](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3206306%20-%20Ceiling%20Lamp%201500%20lm.yaml) | <img src="https://tuya-cloudcutter.github.io/images/lsc-3206306-ceiling-light-v1.0.6.jpg" alt="LSC Smart Connect Ceiling Lamp 1500 lm" width="72"> | LSC Smart Connect Ceiling Lamp 1500 lm | BK7231N | on PCB | 2024-12 | on sale | addressable RGB + white LEDs | ○ |
| [3007213.2](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3007213.2%20-%20Ceiling%20Light.yaml) |  | LSC Smart Connect Ceiling Light | BK7231N | CB2S | ~2024 | on sale | RGB + CCT | ✓ |
| [3224757](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3224757%20-%20Ceiling%20Skyscape%20Light.yaml) |  | LSC Smart Connect Ceiling Skyscape Light | BK7238 + Tuya MCU | - | 2026-05 | on sale | RGB + CCT (Tuya MCU) - 8 scenes of the app + 5 guessed ones, scene explorer | ✓ |
| [3225458](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225458%20-%20Table%20Lamp.yaml) |  | LSC Smart Connect Decorative Table Lamp | BK7238 | - | ~2026 | on sale | RGB + CCT (BP5758D) | ○ |
| [3221699](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3221699%20-%20Floor%20Lamp.yaml) |  | LSC Smart Connect Floor Lamp | BK7238 | - | ~2025 | on sale | addressable, IR | ○ |
| [3218147](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218147%20-%20Frameless%20Ceiling%20Light.yaml) |  | LSC Smart Connect Frameless Ceiling Light | BK7231N | CBU | ~2025 | on sale | RGB + CCT, IR | ✓ |
| [3004919](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3004919%20-%20GU10%20RGBCT%20Bulb.yaml)<br><sub>970706</sub> |  | LSC Smart Connect GU10 RGBCT Bulb | BK7231T | WBLC9 | ~2022 | ~2025 | RGB + CCT - version 2.9.6, from the Cloudcutter database; the newer versions have another LED driver | ○ |
| [970719.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/970719.1%20-%20LED%20Bulb%20A60%20RGB%20%2B%20CCT.yaml) |  | LSC Smart Connect LED Bulb A60 RGB + CCT | BK7231T | WBLC9 | ~2024 | on sale | RGB + CCT | ○ |
| [3000272](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000272%20-%20LED%20Bulb%20White%20Ambiance.yaml)<br><sub>970715, 970716</sub> |  | LSC Smart Connect LED Bulb White Ambiance | BK7231T | on PCB / WB2L | 2020-12 | ~2023 | CCT | ○ |
| [3200074](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3200074%20-%20LED%20Filament%20Bulb.yaml) |  | LSC Smart Connect LED Filament Bulb | BK7231T | - | 2023-04 | ~2026 | CCT | ○ |
| [3008407](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3008407%20-%20LED%20Light%20Strip.yaml) |  | LSC Smart Connect LED Light Strip | BK7231N | CBU | ~2022 | ~2025 | addressable RGB + white LEDs, microphone, IR, button - from the Cloudcutter database | ○ |
| [3000342](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000342%20-%20LED%20Light%20Strip%20RGB%20%2B%20CCT.yaml)<br><sub>970752</sub> | <img src="https://tuya-cloudcutter.github.io/images/lsc-3000342-led-strip-v2.0.0.jpg" alt="LSC Smart Connect LED Light Strip RGB + CCT" width="72"> | LSC Smart Connect LED Light Strip RGB + CCT | BK7231T | on PCB | ~2022 | ~2025 | RGB + CCT, IR, button, 2 variants | ○ |
| [3218153](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218153%20-%20LED%20Strip%20%2820%20m%29.yaml) |  | LSC Smart Connect LED Strip (20 m) | BK7231N | - | ~2025 | on sale | RGBIC + CCTIC | ○ |
| [3219270](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3219270%20-%20LED%20Strip%20%2820%20m%29.yaml) |  | LSC Smart Connect LED Strip (20 m) | BK7231N | - | ~2025 | on sale | RGBIC + CCTIC - same strip as 3218153 | ○ |
| [3203632.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3203632.1%20-%20LED%20Strip%20%285%20m%29.yaml) |  | LSC Smart Connect LED Strip (5 m) | BK7231N | - | 2025-09 | on sale | RGBIC + CCTIC, microphone, IR, button | ○ |
| [3004154](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3004154%20-%20Mood%20Light.yaml)<br><sub>970743</sub> | <img src="https://tuya-cloudcutter.github.io/images/lsc-3004154-970743-led-mood-light-bk7231n-v2.0.0.jpg" alt="LSC Smart Connect Mood Light" width="72"> | LSC Smart Connect Mood Light | BK7231N | CB3S | 2021-11 | ~2024 | RGB + CCT, button | ✓ |
| [3204432](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3204432%20-%20Mood%20Light.yaml) | <img src="https://tuya-cloudcutter.github.io/images/lsc-3204432-moodlight-rgbw-bulb.jpg" alt="LSC Smart Connect Mood Light" width="72"> | LSC Smart Connect Mood Light | BK7231N | on PCB | ~2024 | on sale | RGBW, button - newer version of the mood light | ○ |
| [3200654.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3200654.1%20-%20Neon%20LED%20Strip.yaml) |  | LSC Smart Connect Neon LED Strip | LN882H | on PCB | ~2024 | on sale | addressable RGB + white LEDs, IR - colour zones through the project's own LN882H SPI driver, white channel with a LibreTiny fork that adds PWM for the LN882H | ○ |
| [3003366](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3003366%20-%20Outdoor%20Flood%20Light.yaml) |  | LSC Smart Connect Outdoor Flood Light | BK7231T | WB3S | 2022-01 | ~2025 | CCT - the light only; the motion sensor is not set up. From the Cloudcutter database | ○ |
| [3200719](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3200719%20-%20Outdoor%20Flood%20Light%20RGBW.yaml) | <img src="https://tuya-cloudcutter.github.io/images/lsc-3200719-outdoor-flood-light.jpg" alt="LSC Smart Connect Outdoor Flood Light RGBW" width="72"> | LSC Smart Connect Outdoor Flood Light RGBW | BK7231N | CB2L | ~2023 | ~2026 | RGBW | ○ |
| [3009188](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3009188%20-%20Outdoor%20Spotlights.yaml) |  | LSC Smart Connect Outdoor Spotlights | BK7231N | CB2L | ~2022 | ~2025 | RGBW - from the Cloudcutter database | ○ |
| [3216802](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3216802%20-%20Panel%20Lights.yaml) |  | LSC Smart Connect Panel Lights | BK7231N | CBU | 2025-08 | on sale | addressable, IR, button | ✓ |
| [2578539](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/2578539%20-%20RGBCT%20Bulb.yaml) |  | LSC Smart Connect RGBCT Bulb | BK7231T | WBLC5 | ~2022 | ~2025 | RGB + CCT (BP5758D) - BP5758D LED driver, from the Cloudcutter database | ○ |
| [3225770](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225770%20-%20Smart%20LED%20Strip%20Kit.yaml) |  | LSC Smart Connect Smart LED Strip Kit | BK7238 | T1-U-HL | ~2026 | ~2026 | addressable, microphone, IR, button - short-lived: gone from the Action website after a very short time | ○ |
| [3005457](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3005457%20-%20Smart%20Outdoor%20LED%20Light%20Strip.yaml) |  | LSC Smart Connect Smart Outdoor LED Light Strip | BK7231N | CBU | ~2022 | ~2025 | RGBW, IR - from the Cloudcutter database | ○ |
| [3006767](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3006767%20-%20Tunable%20White%20Downlight%20360%20lm.yaml) |  | LSC Smart Connect Tunable White Downlight 360 lm | BK7231T | WB2S | ~2022 | ~2025 | CCT - from the Cloudcutter database | ○ |
| [3000273](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000273%20-%20Tunable%20White%20E27%201400%20lm.yaml) |  | LSC Smart Connect Tunable White E27 1400 lm | BK7231T | WB2L | ~2021 | ~2024 | CCT - newer version (BK7231T), from the Cloudcutter database; the first one has an ESP8266 | ○ |
| [3000267](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000267%20-%20Tunable%20White%20GU10%20345%20lm.yaml) |  | LSC Smart Connect Tunable White GU10 345 lm | BK7231T | WBLC5 | ~2021 | ~2024 | CCT - from the Cloudcutter database | ○ |
| [3225769](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225769%20-%20Wall%20Washer%20Light.yaml) |  | LSC Smart Connect Wall Washer Light | BK7238 | T1-U-HL | ~2026 | on sale | addressable, button - zones of the HDMI Sync Box | ✓ |
| [3001702](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3001702%20-%20Warm%20White%20Ambiance%20Smart%20Filament%20E14%20470%20lm.yaml) |  | LSC Smart Connect Warm White Ambiance Smart Filament E14 470 lm | BK7231T | WBLC5 | ~2021 | ~2024 | CCT - from the Cloudcutter database | ○ |
| [3001686](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3001686%20-%20Warm%20White%20Smart%20Filament%20E27%20806%20lm.yaml) |  | LSC Smart Connect Warm White Smart Filament E27 806 lm | BK7231T | WBLC5 | ~2021 | ~2024 | CCT - from the Cloudcutter database | ○ |
| [3001700](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3001700%20-%20Warm%20White%20Smart%20Filament%20E27%20806%20lm.yaml) |  | LSC Smart Connect Warm White Smart Filament E27 806 lm | BK7231T | WB3L | ~2021 | ~2024 | CCT - from the Cloudcutter database | ○ |
| [3005364](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3005364%20-%20WiFi%20Smart%20Outdoor%20Garden%20Lamp.yaml) |  | LSC Smart Connect WiFi Smart Outdoor Garden Lamp | BK7231T | WB2S | ~2022 | ~2025 | RGB + CCT - from the Cloudcutter database | ○ |
| [3202086](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml) | <img src="https://tuya-cloudcutter.github.io/images/lsc-3202086-xxl-led-strip-v1.0.18.jpg" alt="LSC Smart Connect XXL LED Strip (10 m)" width="72"> | LSC Smart Connect XXL LED Strip (10 m) | BK7231N | - | 2024-08 | on sale | addressable RGB + white LEDs, IR, button - first version | ○ |
| [3202086.2](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086.2%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml) | <img src="https://tuya-cloudcutter.github.io/images/lsc-3202086-xxl-led-strip-v1.0.18.jpg" alt="LSC Smart Connect XXL LED Strip (10 m)" width="72"> | LSC Smart Connect XXL LED Strip (10 m) | BK7231N | - | 2025-11 | on sale | addressable RGB + white LEDs, microphone, IR, button - second version | ✓ |
| [3202086.3](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086.3%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml) |  | LSC Smart Connect XXL LED Strip (10 m) | BK7231N | CBU | 2025-11 | on sale | RGBIC + CCTIC, microphone, IR, button - third version, see [docs/devices/3202086.3](docs/devices/3202086.3/README.md) | ✓ |

**Plugs and power strips**

| Article | | Device | Chip | Module | Released | Sold until | What it has | |
|---|---|---|---|---|---|---|---|---|
| [970762](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/970762%20-%20Power%20Plug%202.0.yaml) |  | LSC Smart Connect Power Plug 2.0 | BK7231T | WB2S | ~2019 | ~2023 | 1 socket, button | ○ |
| [3202087.2](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087.2%20-%20Power%20Plug%2020%20A%20with%20Energy%20Monitor.yaml) |  | LSC Smart Connect Power Plug 20 A with Energy Monitor | BK7238 | T1-2S-NL | 2026-04 | on sale | 1 socket, energy monitoring, button | ○ |
| [3211131](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3211131%20-%20Power%20Strip%20%283%20Sockets%20%2B%202%20USB%29.yaml) |  | LSC Smart Connect Power Strip (3 Sockets + 2 USB) | BK7231N | - | 2025-01 | on sale | 3 sockets, energy monitoring, button | ✓ |
| [3202887](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202887%20-%20Power%20Strip%203680%20W.yaml) |  | LSC Smart Connect Power Strip 3680 W | BK7231N | CB3S | 2024-12 | on sale | 4 sockets, button - 3 sockets + USB, one relay each | ○ |
| [3202888](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202888%20-%20Power%20Strip%203680%20W.yaml) |  | LSC Smart Connect Power Strip 3680 W | BK7231N | CB3S | ~2024 | on sale | 4 sockets, button - 3 sockets + USB, one relay each | ○ |
| [2578677](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/2578677%20-%20Smart%20Plug.yaml)<br><sub>970764</sub> |  | LSC Smart Connect Smart Plug | BK7231N | CB2S | 2021-10 | ~2025 | 1 socket, button | ○ |
| [2578685](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/2578685%20-%20Smart%20Plug.yaml) | <img src="https://tuya-cloudcutter.github.io/images/lsc-2578685-970766-smart-plug-cb2s-v1.1.8.jpg" alt="LSC Smart Connect Smart Plug" width="72"> | LSC Smart Connect Smart Plug | BK7231T / BK7231N | CB2S / WB2S | 2022-11 | ~2026 | 1 socket, button, 3 variants | ○ |
| [3202087](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml) | <img src="https://tuya-cloudcutter.github.io/images/lsc-3202087-plug-with-energy-monitoring-v1.3.5.jpg" alt="LSC Smart Connect Smart Plug with Energy Monitor" width="72"> | LSC Smart Connect Smart Plug with Energy Monitor | BK7231N | CB2S | 2023-12 | on sale | 1 socket, energy monitoring, button | ○ |
| [3202087.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087.1%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml) |  | LSC Smart Connect Smart Plug with Energy Monitor | BK7238 | T1-2S-NL | 2025-12 | on sale | 1 socket, energy monitoring, button, 2 variants | ○ |
| [3202088](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202088%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml) |  | LSC Smart Connect Smart Plug with Energy Monitor | BK7231T | WB2S | ~2024 | on sale | 1 socket, energy monitoring, button | ○ |

**Heaters**

| Article | | Device | Chip | Module | Released | Sold until | What it has | |
|---|---|---|---|---|---|---|---|---|
| [3207853](Action%20LSC%20Smart%20Connect%20Firmware/devices/heater/3207853%20-%20Convector%20Heater%202000%20W.yaml) | <img src="https://asset.action.com/image/upload/t_digital_product_image/w_480/3207853_8712879170389-111_01_o68zqz.webp" alt="LSC Smart Connect Convector Heater 2000 W" width="72"> | LSC Smart Connect Convector Heater 2000 W | unknown (BK7238 assumed) | - | 2026 | on sale | thermostat, heating modes, timer - new convector heater; chip and datapoints unknown, the file is there to find them (debug log) | ○ |
| [0742978017955](Action%20LSC%20Smart%20Connect%20Firmware/devices/heater/0742978017955%20-%20IR%20Panel%20Heater%20500%20W.yaml) |  | LSC Smart Connect IR Panel Heater 500 W | RTL8720CF + Tuya MCU | WBR3 | 2021 | ~2024 | thermostat, heating modes, timer - old model; Tuya WBR3 = Realtek RTL8720CF, datapoints from a Tasmota template; the UART pins of the MCU are not verified | ○ |

**Sirens**

| Article | | Device | Chip | Module | Released | Sold until | What it has | |
|---|---|---|---|---|---|---|---|---|
| [970772](Action%20LSC%20Smart%20Connect%20Firmware/devices/siren/970772%20-%20Siren.yaml) |  | LSC Smart Connect Siren | RTL8710BN | - | ~2019 | ~2022 | alarm sounds, light, melodies, button | ✓ |

**Other**

| Article | | Device | Chip | Module | Released | Sold until | What it has | |
|---|---|---|---|---|---|---|---|---|
| [-](Action%20LSC%20Smart%20Connect%20Firmware/devices/incomplete/sensor/PIR%20Sensor.yaml) |  | LSC Smart Connect PIR Sensor | ESP8266 + Tuya MCU | - | - |  |  | ◐ |

<details>
  <summary><b>Known devices without a device file (34)</b></summary>

Found in teardowns, Tasmota templates and device pages, not written for this project yet. A source with
pins is half the work, see [Adding a device](docs/adding_a_device.md).

| Article | Device | Chip | Module | Since | Source |
|---|---|---|---|---|---|
| 3202821 | Battletron RGB Gaming LED Strip | BK7231N | - | - | [elektroda.pl](https://www.elektroda.pl/news/news4019772.html) |
| - | Ceiling Lamp (latest version) | unknown | - | - | [elektroda.com](https://www.elektroda.com/rtvforum/topic4162084.html) |
| - | Ceiling Lamp RGB + CCT | BK7231T | WBLC5 | ~2023 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3976436.html) |
| 3007213 | Ceiling Light RGB + CCT (first version) | BK7231N | CB2S | 2022 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3909154.html) |
| 3000842<br><sub>970789</sub> | Ceiling Light White Ambiance 20 W | ESP8266 | - | 2020-07 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_ceiling_light.html) |
| - | Christmas Lights 200 LEDs multicolour | BK7231N | on PCB | ~2022 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3933313.html) |
| 3006824 | Christmas Lights multicolour | ESP8266 | TYWE2S | 2021-12 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_3006824.html) |
| 3008407 | Digital LED Strip RGB + CCT 2x 5 m (other version) | BK7231N | on PCB | ~2024 | [elektroda.com](https://www.elektroda.com/rtvforum/topic4090568.html) |
| 3218382 | E27 LED Bulb warm white | unknown | - | - | [action.com](https://www.action.com/de-de/p/3218382/lsc-smart-connect-led-leuchtmittel/) |
| 3208075 | E27 LED Bulbs multicolour (3 pack) | unknown | - | - | [action.com](https://www.action.com/de-de/p/3208075/lsc-smart-connect-smarte-led-leuchtmittel/) |
| - | Filament Bulbs A60 | ESP8266 | - | 2019-09 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_filament-ST64.html) |
| - | Filament LED Bulb extra warm white 350 lm | BK7231T | WBLC5 | ~2022 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3941004.html) |
| 3208076.1 | GU10 LED Bulbs (3 pack) | BK7231N | CBLC5 | ~2025 | [elektroda.com](https://www.elektroda.com/rtvforum/topic4163315.html) |
| 3004919<br><sub>970706</sub> | GU10 LED Spot RGB (other versions) | BK7231T | - | - | [elektroda.com](https://www.elektroda.com/rtvforum/viewtopic.php?p=20372474#20372474) |
| - | GU10 LED Spot RGB + CCT | BK7231T | on PCB | ~2022 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3937272.html) |
| 3000273 | LED Bulb A55 CCT 1400 lm (first version) | ESP8266 | - | 2020-10 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_3000273.html) |
| 2578539.1 | LED Bulb A60 E27 RGB | BK7231N | CBLC5 | ~2025 | [elektroda.com](https://www.elektroda.com/rtvforum/topic4166280.html) |
| 970720 | LED Bulb C45 E14 RGBW | ESP8266 | - | 2019-12 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_C45.html) |
| 2578539 | LED Bulb E27 RGB + CCT 806 lm | BK7231T / BK7231N | WB3L / CB2L / on PCB | 2022-02 | [devices.esphome.io](https://devices.esphome.io/devices/LSC-Light-White-and-Color-Ambiance-2578539/) |
| - | LED Bulb E27 RGB + CCT 806 lm | BK7231T | on PCB | ~2022 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3926917.html) |
| 970702 | LED Spot MR16 RGBW | ESP8266 | - | 2019-10 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_MR16.html) |
| - | LED Strip RGBW (first generation) | ESP8266 | - | 2019-09 | [devices.esphome.io](https://devices.esphome.io/devices/LSC-RGBW-LED-Strip/) |
| - | Outdoor Spotlight | BK7231T | WB2S | ~2022 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3940938.html) |
| - | Outdoor Spotlights (3 pack) | BK7231N | CB2L | ~2022 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3941003.html) |
| 3005447 | Outdoor Wall Light up / down | ESP8266 | - | 2022-08 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_3005447.html) |
| 3225778 | RGBIC + CCTIC LED Strip 10 m (24 W) | LN882H | on PCB | ~2026 | [elektroda.com](https://www.elektroda.com/rtvforum/topic4185089.html) |
| 3004197 | Outdoor Plug with two sockets | ESP8266 | TYWE2S | 2022-08 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_3004197.html) |
| 3004200 | Outdoor Plug with two sockets (newer) | unknown | - | 2023-04 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_3004200.html) |
| - | Smart Plug (first generation) | ESP8266 | - | 2021-07 | [devices.esphome.io](https://devices.esphome.io/devices/LSC-Smart-Connect-Switch/) |
| 3012731 | Convector Heater 2000 W (older one - no datapoint list found anywhere; the IR Panel Heater has one | unknown | - | - | [shop.action.com](https://shop.action.com/en-nl/p/8712879155997/lsc-smart-connect-convector-heater) |
| 3006033<br><sub>970806</sub> | Dimmer Switch | BK7231T | WB3S | ~2022 | [elektroda.com](https://www.elektroda.com/rtvforum/topic3926915.html) |
| 0742978017955 | Infrared Panel Heater 500 W - EAN, Tuya MCU inside | RTL8720CF | WBR3 | 2023-11 | [templates.blakadder.com](https://templates.blakadder.com/lsc_smart_connect_0742978017955.html) |
| 3011633 | Pet Feeder with camera (4 l - a Tuya camera device (category sp): not an ESPHome target as far as known; datapoints in the tuya-local issue | unknown (Tuya camera) | - | - | [github.com](https://github.com/make-all/tuya-local/issues/2743) |
| 3207304 | Wall Dimmer - chip not supported by ESPHome | ECR6600 | AXY2S | ~2024 | [elektroda.com](https://www.elektroda.com/rtvforum/topic4097544.html) |

</details>

<details>
  <summary><b>Chronology: all 79 numbered devices by article number</b></summary>

Action numbers its products as they come, so the article number is the order of release (the articles of one
product line have close numbers). **Released**: first public trace (teardown, template, device page; `~` = estimate).
**Sold until**: the end of the sale, empty while the product is still on sale or the end is not known.
**Product page online** (Internet Archive): first and last capture of the page on action.com, a late bound for the
launch and an early bound for the end of the sale; `-` = never captured. Evidence, not a date.

| Article | Device | Kind | Chip | Released | Sold until | Product page online | Status |
|---|---|---|---|---|---|---|---|
| 970702 | LED Spot MR16 RGBW | light | ESP8266 | 2019-10 | ~2022 | - | no file |
| [970719.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/970719.1%20-%20LED%20Bulb%20A60%20RGB%20%2B%20CCT.yaml) | LSC Smart Connect LED Bulb A60 RGB + CCT | light | BK7231T | ~2024 | on sale | - | ○ |
| 970720 | LED Bulb C45 E14 RGBW | light | ESP8266 | 2019-12 | ~2022 | - | no file |
| [970762](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/970762%20-%20Power%20Plug%202.0.yaml) | LSC Smart Connect Power Plug 2.0 | socket | BK7231T | ~2019 | ~2023 | - | ○ |
| [970772](Action%20LSC%20Smart%20Connect%20Firmware/devices/siren/970772%20-%20Siren.yaml) | LSC Smart Connect Siren | siren | RTL8710BN | ~2019 | ~2022 | - | ✓ |
| [2578539](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/2578539%20-%20RGBCT%20Bulb.yaml) | LSC Smart Connect RGBCT Bulb | light | BK7231T | ~2022 | ~2025 | - | ○ |
| 2578539 | LED Bulb E27 RGB + CCT 806 lm | light | BK7231T / BK7231N | ~2022 | ~2025 | - | no file |
| 2578539.1 | LED Bulb A60 E27 RGB | light | BK7231N | ~2025 | on sale | - | no file |
| [2578677](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/2578677%20-%20Smart%20Plug.yaml) | LSC Smart Connect Smart Plug | socket | BK7231N | 2021-10 | ~2025 | - | ○ |
| [2578685](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/2578685%20-%20Smart%20Plug.yaml) | LSC Smart Connect Smart Plug | socket | BK7231T / BK7231N | 2022-11 | ~2026 | - | ○ |
| [3000267](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000267%20-%20Tunable%20White%20GU10%20345%20lm.yaml) | LSC Smart Connect Tunable White GU10 345 lm | light | BK7231T | ~2021 | ~2024 | - | ○ |
| [3000272](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000272%20-%20LED%20Bulb%20White%20Ambiance.yaml) | LSC Smart Connect LED Bulb White Ambiance | light | BK7231T | 2020-12 | ~2023 | - | ○ |
| [3000273](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000273%20-%20Tunable%20White%20E27%201400%20lm.yaml) | LSC Smart Connect Tunable White E27 1400 lm | light | BK7231T | ~2021 | ~2024 | - | ○ |
| 3000273 | LED Bulb A55 CCT 1400 lm (first version) | light | ESP8266 | ~2021 | ~2024 | - | no file |
| [3000342](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000342%20-%20LED%20Light%20Strip%20RGB%20%2B%20CCT.yaml) | LSC Smart Connect LED Light Strip RGB + CCT | light | BK7231T | ~2022 | ~2025 | - | ○ |
| 3000842 | Ceiling Light White Ambiance 20 W | light | ESP8266 | 2020-07 | ~2023 | - | no file |
| [3001686](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3001686%20-%20Warm%20White%20Smart%20Filament%20E27%20806%20lm.yaml) | LSC Smart Connect Warm White Smart Filament E27 806 lm | light | BK7231T | ~2021 | ~2024 | - | ○ |
| [3001700](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3001700%20-%20Warm%20White%20Smart%20Filament%20E27%20806%20lm.yaml) | LSC Smart Connect Warm White Smart Filament E27 806 lm | light | BK7231T | ~2021 | ~2024 | - | ○ |
| [3001702](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3001702%20-%20Warm%20White%20Ambiance%20Smart%20Filament%20E14%20470%20lm.yaml) | LSC Smart Connect Warm White Ambiance Smart Filament E14 470 lm | light | BK7231T | ~2021 | ~2024 | - | ○ |
| [3003366](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3003366%20-%20Outdoor%20Flood%20Light.yaml) | LSC Smart Connect Outdoor Flood Light | light | BK7231T | 2022-01 | ~2025 | - | ○ |
| [3004154](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3004154%20-%20Mood%20Light.yaml) | LSC Smart Connect Mood Light | light | BK7231N | 2021-11 | ~2024 | - | ✓ |
| 3004197 | Outdoor Plug with two sockets | socket | ESP8266 | 2022-08 | ~2026 | - | no file |
| 3004200 | Outdoor Plug with two sockets (newer) | socket | unknown | 2023-04 | ~2026 | - | no file |
| [3004919](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3004919%20-%20GU10%20RGBCT%20Bulb.yaml) | LSC Smart Connect GU10 RGBCT Bulb | light | BK7231T | ~2022 | ~2025 | - | ○ |
| 3004919 | GU10 LED Spot RGB (other versions) | light | BK7231T | ~2022 | ~2025 | - | no file |
| [3005364](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3005364%20-%20WiFi%20Smart%20Outdoor%20Garden%20Lamp.yaml) | LSC Smart Connect WiFi Smart Outdoor Garden Lamp | light | BK7231T | ~2022 | ~2025 | - | ○ |
| 3005447 | Outdoor Wall Light up / down | light | ESP8266 | 2022-08 | ~2025 | - | no file |
| [3005457](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3005457%20-%20Smart%20Outdoor%20LED%20Light%20Strip.yaml) | LSC Smart Connect Smart Outdoor LED Light Strip | light | BK7231N | ~2022 | ~2025 | - | ○ |
| 3006033 | Dimmer Switch | other | BK7231T | ~2022 | ~2025 | - | no file |
| [3006767](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3006767%20-%20Tunable%20White%20Downlight%20360%20lm.yaml) | LSC Smart Connect Tunable White Downlight 360 lm | light | BK7231T | ~2022 | ~2025 | - | ○ |
| 3006824 | Christmas Lights multicolour | light | ESP8266 | 2021-12 | ~2024 | - | no file |
| 3007213 | Ceiling Light RGB + CCT (first version) | light | BK7231N | 2022 | ~2025 | - | no file |
| [3007213.2](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3007213.2%20-%20Ceiling%20Light.yaml) | LSC Smart Connect Ceiling Light | light | BK7231N | ~2024 | on sale | - | ✓ |
| [3008407](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3008407%20-%20LED%20Light%20Strip.yaml) | LSC Smart Connect LED Light Strip | light | BK7231N | ~2022 | ~2025 | - | ○ |
| 3008407 | Digital LED Strip RGB + CCT 2x 5 m (other version) | light | BK7231N | ~2022 | ~2025 | - | no file |
| [3009188](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3009188%20-%20Outdoor%20Spotlights.yaml) | LSC Smart Connect Outdoor Spotlights | light | BK7231N | ~2022 | ~2025 | - | ○ |
| 3011633 | Pet Feeder with camera (4 l | other | unknown (Tuya camera) | ~2022 | ~2025 | - | no file |
| 3012731 | Convector Heater 2000 W (older one | heater | unknown | ~2024 | on sale | - | no file |
| [3017060](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3017060%20-%20Eurodomest%20HDMI%20Sync%20Box.yaml) | Eurodomest HDMI Sync Box | light | BK7231N + ESP32 | 2025 | on sale | - | ✓ |
| [3200074](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3200074%20-%20LED%20Filament%20Bulb.yaml) | LSC Smart Connect LED Filament Bulb | light | BK7231T | 2023-04 | ~2026 | - | ○ |
| [3200654.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3200654.1%20-%20Neon%20LED%20Strip.yaml) | LSC Smart Connect Neon LED Strip | light | LN882H | ~2024 | on sale | - | ○ |
| [3200719](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3200719%20-%20Outdoor%20Flood%20Light%20RGBW.yaml) | LSC Smart Connect Outdoor Flood Light RGBW | light | BK7231N | ~2023 | ~2026 | - | ○ |
| [3202086](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml) | LSC Smart Connect XXL LED Strip (10 m) | light | BK7231N | 2024-08 | on sale | - | ○ |
| [3202086.2](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086.2%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml) | LSC Smart Connect XXL LED Strip (10 m) | light | BK7231N | 2025-11 | on sale | - | ✓ |
| [3202086.3](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086.3%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml) | LSC Smart Connect XXL LED Strip (10 m) | light | BK7231N | 2025-11 | on sale | - | ✓ |
| [3202087](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml) | LSC Smart Connect Smart Plug with Energy Monitor | socket | BK7231N | 2023-12 | on sale | - | ○ |
| [3202087.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087.1%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml) | LSC Smart Connect Smart Plug with Energy Monitor | socket | BK7238 | 2025-12 | on sale | - | ○ |
| [3202087.2](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087.2%20-%20Power%20Plug%2020%20A%20with%20Energy%20Monitor.yaml) | LSC Smart Connect Power Plug 20 A with Energy Monitor | socket | BK7238 | 2026-04 | on sale | - | ○ |
| [3202088](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202088%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml) | LSC Smart Connect Smart Plug with Energy Monitor | socket | BK7231T | ~2024 | on sale | - | ○ |
| [3202653.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202653.1%20-%20Battletron%20Mousepad%20XXL.yaml) | LSC Battletron Mousepad XXL | light | BK7231N | ~2024 | on sale | - | ✓ |
| 3202821 | Battletron RGB Gaming LED Strip | light | BK7231N | ~2024 | on sale | - | no file |
| [3202887](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202887%20-%20Power%20Strip%203680%20W.yaml) | LSC Smart Connect Power Strip 3680 W | socket | BK7231N | 2024-12 | on sale | - | ○ |
| [3202888](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202888%20-%20Power%20Strip%203680%20W.yaml) | LSC Smart Connect Power Strip 3680 W | socket | BK7231N | ~2024 | on sale | - | ○ |
| [3203632.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3203632.1%20-%20LED%20Strip%20%285%20m%29.yaml) | LSC Smart Connect LED Strip (5 m) | light | BK7231N | 2025-09 | on sale | - | ○ |
| [3204432](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3204432%20-%20Mood%20Light.yaml) | LSC Smart Connect Mood Light | light | BK7231N | ~2024 | on sale | - | ○ |
| [3206306](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3206306%20-%20Ceiling%20Lamp%201500%20lm.yaml) | LSC Smart Connect Ceiling Lamp 1500 lm | light | BK7231N | 2024-12 | on sale | - | ○ |
| [3206528](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3206528%20-%20Battletron%20Desk%20LED%20Strip%20%283%20m%29.yaml) | LSC Battletron Desk LED Strip (3 m) | light | BK7231N | 2024-12 | on sale | - | ✓ |
| 3207304 | Wall Dimmer | other | ECR6600 | ~2024 | on sale | - | no file |
| [3207853](Action%20LSC%20Smart%20Connect%20Firmware/devices/heater/3207853%20-%20Convector%20Heater%202000%20W.yaml) | LSC Smart Connect Convector Heater 2000 W | heater | unknown (BK7238 assumed) | 2026 | on sale | - | ○ |
| [3207958](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3207958%20-%20Battletron%20Light%20Bar.yaml) | LSC Battletron Light Bar | light | BK7231N | ~2025 | on sale | - | ✓ |
| 3208075 | E27 LED Bulbs multicolour (3 pack) | light | unknown | ~2026 | on sale | - | no file |
| 3208076.1 | GU10 LED Bulbs (3 pack) | light | BK7231N | ~2025 | on sale | - | no file |
| [3211131](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3211131%20-%20Power%20Strip%20%283%20Sockets%20%2B%202%20USB%29.yaml) | LSC Smart Connect Power Strip (3 Sockets + 2 USB) | socket | BK7231N | 2025-01 | on sale | - | ✓ |
| [3216802](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3216802%20-%20Panel%20Lights.yaml) | LSC Smart Connect Panel Lights | light | BK7231N | 2025-08 | on sale | - | ✓ |
| [3218147](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218147%20-%20Frameless%20Ceiling%20Light.yaml) | LSC Smart Connect Frameless Ceiling Light | light | BK7231N | ~2025 | on sale | - | ✓ |
| [3218153](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218153%20-%20LED%20Strip%20%2820%20m%29.yaml) | LSC Smart Connect LED Strip (20 m) | light | BK7231N | ~2025 | on sale | - | ○ |
| [3218223](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218223%20-%20Battletron%20Monitor%20LED%20Strip%20%2890%20cm%29.yaml) | LSC Battletron Monitor LED Strip (90 cm) | light | BK7231N | ~2025 | on sale | - | ✓ |
| 3218382 | E27 LED Bulb warm white | light | unknown | ~2025 | on sale | - | no file |
| [3219270](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3219270%20-%20LED%20Strip%20%2820%20m%29.yaml) | LSC Smart Connect LED Strip (20 m) | light | BK7231N | ~2025 | on sale | - | ○ |
| [3221699](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3221699%20-%20Floor%20Lamp.yaml) | LSC Smart Connect Floor Lamp | light | BK7238 | ~2025 | on sale | - | ○ |
| [3224757](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3224757%20-%20Ceiling%20Skyscape%20Light.yaml) | LSC Smart Connect Ceiling Skyscape Light | light | BK7238 + Tuya MCU | 2026-05 | on sale | - | ✓ |
| [3225182](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225182%20-%20Aurora%20Desk%20Lamp.yaml) | LSC Smart Connect Aurora Desk Lamp | light | BK7238 | ~2026 | on sale | - | ✓ |
| [3225458](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225458%20-%20Table%20Lamp.yaml) | LSC Smart Connect Decorative Table Lamp | light | BK7238 | ~2026 | on sale | - | ○ |
| [3225765](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225765%20-%20Eurodomest%20HDMI%20Sync%20Box%20%282nd%20generation%29.yaml) | Eurodomest HDMI Sync Box (2nd generation) | light | BK7238 | ~2026 | on sale | - | ○ |
| [3225769](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225769%20-%20Wall%20Washer%20Light.yaml) | LSC Smart Connect Wall Washer Light | light | BK7238 | ~2026 | on sale | - | ✓ |
| [3225770](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225770%20-%20Smart%20LED%20Strip%20Kit.yaml) | LSC Smart Connect Smart LED Strip Kit | light | BK7238 | ~2026 | ~2026 | - | ○ |
| 3225778 | RGBIC + CCTIC LED Strip 10 m (24 W) | light | LN882H | ~2026 | on sale | - | no file |
| [0742978017955](Action%20LSC%20Smart%20Connect%20Firmware/devices/heater/0742978017955%20-%20IR%20Panel%20Heater%20500%20W.yaml) | LSC Smart Connect IR Panel Heater 500 W | heater | RTL8720CF + Tuya MCU | 2021 | ~2024 | - | ○ |
| 0742978017955 | Infrared Panel Heater 500 W | other | RTL8720CF | 2021 | ~2024 | - | no file |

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
- One firmware for all languages: the names of the entities follow the language chosen on the device, in 15 languages of the countries Action sells in (see [Language](#language)).
- Diagnostic entities that stay out of the way (disabled by default, or hidden unless `debug: true`).

## Getting started

You need a device that already runs ESPHome (or another LibreTiny firmware), or you flash it first:

- **In the browser:** the [flasher website](https://github.com/seb5594/Action-LSC-Smart-Flasher-Website), a Docker
  image to host yourself, flashes Beken chips (BK7231N, BK7231T, BK7238) over a USB serial adapter, recognises the chip by itself and
  saves the original firmware first. Chrome or Edge on a computer.
- **The Action Smart-Home Custom Firmware** (`action-lsc-smart-custom-firmware-<chip>` in every release) is the easy way in: flash it once
  and join its hotspot.
  - When the original firmware left its pin setup in the flash, the Action Smart-Home Custom Firmware **runs the device right away** as the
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
curl -fsSL https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/raw/branch/main/install.sh | sh

# 2. Find your device: article number, chip, name
curl -fsSL https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/raw/branch/main/install.sh | sh -s -- list

# 3. Create the device file, here for the plug 3202087.2, named kitchen-plug
curl -fsSL https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/raw/branch/main/install.sh | sh -s -- new 3202087.2 kitchen-plug
```

Then open the ESPHome dashboard: `kitchen-plug` is there, click **Install**. If the dashboard asks for
`wifi_ssid` and `wifi_password`, add them under **Secrets**.

<details>
  <summary>What the script does, and doing it by hand</summary>

[install.sh](install.sh) downloads `Action-LSC-Smart-Connect-Firmware.zip` of the latest
[release](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/releases) and puts the folder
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
  lsc: !include Action LSC Smart Connect Firmware/device.yaml

substitutions:
  device_identifier: 3202087.2
  device_hostname: kitchen-plug

  # The WiFi network of the standard secrets wifi_ssid and wifi_password of your secrets.yaml. Optional
  # wifi_domain: !secret wifi_domain
  wifi_secrets: true
```

`wifi_secrets` is a switch because ESPHome can not ask whether a secret exists: a missing one stops the build, and the
project has to build without a `secrets.yaml` too (as a remote package). Without the switch, put a `wifi:` block with
`ssid` and `password` into your file as before. `vars: { device: ... }` on the include still works.

`--ref main` installs the newest state of the repository instead of the release, `--dir <folder>` another
ESPHome folder.

</details>

### Without a download: remote package

ESPHome can fetch the files from GitHub itself. Create a new device in the ESPHome dashboard and replace its
YAML with:

```yaml
packages:
  device:
    url: https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware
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

Three kinds of ready-made firmware, all with all languages in one file (how often they were downloaded: the release
[Downloads](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/releases/tag/download-stats), written by the workflow
`stats.yml`):

- **The dump firmware**, `tuya-dump-firmware-<chip>` (BK7231N, BK7231T, BK7238, RTL8710BN, LN882H), in every release and, always the
  newest, in the release [Dump firmware (latest)](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/releases/tag/dump-firmware)
  (the workflow `dump.yml` builds it whenever it changes). For the
  diagnosis of a device nobody knows yet: it reads the configuration of the original Tuya firmware out of the flash (pins,
  product key, firmware version, datapoints) and shows it in the log of its web page (press "Log Tuya Configuration"), and
  does nothing else: it detects nothing, installs nothing, drives no pin and keeps the WiFi of the original firmware to itself.
  OTA over the web page works, so any other firmware can follow. Flash it like the Action Smart-Home Custom Firmware (the same file types).
  `python tools/tuya_profile.py --esphome` turns what it finds into a first ESPHome configuration. A device that was
  never paired keeps no datapoints: `--schema` asks the schema service of the LibreTiny project for them, like
  "Download schema" of upk2esphome in ltchiptool (no Tuya account, no pairing; `--with-license` only when the product
  alone is not enough, it sends the UUID and auth key of the device along).
- **The Action Smart-Home Custom Firmware**, `action-lsc-smart-custom-firmware-<chip>`, in every
  [release](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/releases) (see Getting started). It finds out
  which device it runs on and installs the firmware for it. This is the one to flash on a device that runs
  nothing of this project yet.
- **The firmware of a device**, in the public repository
  [Collection](https://gitea.seb5594.xyz/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection), with one release (tag) per device, `<article>-<product name>`, e.g.
  `3207958-lsc-battletron-light-bar`. The files in it are called
  `<chip>-<product number>-action-<product name>-esphome-firmware-<version>-by-seb5594.<ending>`. A release holds
  the latest version of its device only. Only a device whose file changed is built again, a new version of the
  the Action Smart-Home Custom Firmware does not touch them. `manifest.json` at the top of that repository lists every device with its version, file
  and MD5: the devices read it for their updates, the Action Smart-Home Custom Firmware for the device it installs.

`<chip>` is the chip of your device: `bk7231n`, `bk7231t`, `bk7238` or `rtl8710bn` (the [device list](#find-your-device)
says which one yours has).

#### Which file is for what

| File ends in | What it is | Flash it with |
|---|---|---|
| `.esphome-ota.uf2` | The UF2 package. All chips. | UART with **ltchiptool**, or **over WiFi** on a device that already runs ESPHome or this firmware |
| `.app-partition-0x11000.bin` | Beken only: the app partition, to be written at flash address `0x11000` | UART with **bk7231tools** or ltchiptool |
| `.openbeken-ota.rbl` | Beken only: OTA package | The OTA page of **OpenBeken**, on a device that runs it |
| `.tuya-cloudcutter-ota.ug.bin` | Beken only: OTA package in the format of the Tuya firmware | **tuya-cloudcutter**, on a device with the original Tuya firmware |
| `.app-partition-0xb000.bin` | RTL8710BN only: the OTA 1 image, to be written at flash address `0xB000` | UART with ltchiptool |

`.app-partition-0x11000.bin` is the partition as it lies in the flash, from offset `0x11000` on. It is not a whole
flash dump (the bootloader stays as it is), and it is no use for anything that expects a plain binary at offset 0.
If you are not sure, take the `.esphome-ota.uf2`: ltchiptool knows from the file where everything goes.

There are no `.json` files among the files to flash. The "Firmware" entity of a device reads `manifest.json` of the
[Collection](https://gitea.seb5594.xyz/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection/src/branch/main/manifest.json) to find its update. "Change Device" (back to the Action Smart-Home Custom Firmware) is
switched off by default on these devices.

#### Flashing, with examples

The examples use the Action Smart-Home Custom Firmware of a BK7238 and a serial adapter on `COM3` (Linux: `/dev/ttyUSB0`). Replace the
file name with yours.

**1. UART, the easy way: the UF2 file with ltchiptool** (all chips)

```bash
pip install ltchiptool
ltchiptool flash write -d COM3 action-lsc-smart-custom-firmware-bk7238.esphome-ota.uf2
```

ltchiptool reads the chip and the addresses from the file and tells you when to restart the chip (power it off
and on, or pull CEN to GND for a moment). `-d` can be left out when there is only one adapter. The graphical
version: `ltchiptool gui`. Wiring and download mode: the [LibreTiny documentation](https://docs.libretiny.eu/).

**2. UART, the partition at 0x11000** (Beken)

```bash
pip install bk7231tools
bk7231tools write_flash -d COM3 -s 0x11000 action-lsc-smart-custom-firmware-bk7238.app-partition-0x11000.bin
```

or with ltchiptool, which then needs to be told what the file is:

```bash
ltchiptool flash write -d COM3 -f beken-7238 -s 0x11000 action-lsc-smart-custom-firmware-bk7238.app-partition-0x11000.bin
```

The family is `beken-7231n`, `beken-7231t` or `beken-7238`. The bootloader is not touched. Don't use
`bk7231tools`' `-B` option, it allows overwriting the bootloader.

**3. UART, RTL8710BN** (the siren)

```bash
ltchiptool flash write -d COM3 action-lsc-smart-custom-firmware-rtl8710bn.esphome-ota.uf2
# only if you want the partition itself:
ltchiptool flash write -d COM3 -f realtek-ambz -s 0xB000 action-lsc-smart-custom-firmware-rtl8710bn.app-partition-0xb000.bin
```

**4. Over WiFi, on a device that already runs ESPHome or this firmware**

Open the web page of the device (`http://<its address>/`), pick the `.esphome-ota.uf2` file under
"Firmware Update" and upload it. The device restarts with the new firmware. The same works with
ESPHome Kickstart of tuya-cloudcutter on a device that was freed with
tuya-cloudcutter. A device that runs this firmware also offers the update itself in Home Assistant ("Firmware").

**5. Over WiFi, a device with the original Tuya firmware (tuya-cloudcutter)**

Copy `action-lsc-smart-custom-firmware-bk7238.tuya-cloudcutter-ota.ug.bin` into the folder `custom-firmware` of
[tuya-cloudcutter](https://github.com/tuya-cloudcutter/tuya-cloudcutter), start `./run_cloudcutter.sh`, choose your
device, then "Flash 3rd Party Firmware" and the file. The tool makes the device join its own access point and
installs the firmware, no soldering. Works for many devices with older Tuya firmware, not all.

**6. Over WiFi, a device that runs OpenBeken**

Open the web interface of the device, go to the OTA update page of OpenBeken (menu "Flash", the wording differs
a little between versions), choose `action-lsc-smart-custom-firmware-bk7238.openbeken-ota.rbl` and start the update.
The device restarts with this firmware.

#### After flashing

1. Join the WiFi hotspot `lsc-<name>-<mac>-fallback` (password `ESPHome1337`) and pick your network. (A device
   that was set up in the Tuya app before joins its network by itself.)
2. Home Assistant finds the device by itself.
3. The Action Smart-Home Custom Firmware works out what device it is. Under "Firmware Language" you pick the language of the names.

The final firmware of a device has no update check (it never talks to a server by itself): install a new version by
uploading the file on the web page of the device (Firmware Update) or from the ESPHome dashboard. Only the Action Smart-Home Custom Firmware has the
"Firmware" entity that installs the firmware of a device. The WiFi settings stay.

#### Building the firmware of the devices

The Collection is filled by the workflow `devices.yml` of the Gitea Actions
([how it works](docs/development.md#releases)): by hand with "missing" (only the devices `manifest.json` does not hold
yet, a few per run), "all" or a list of build names, and automatically for the devices whose file you change. A
new version of builds of the custom firmware only the builds of the custom firmware.

<details>
  <summary>Why there is no single firmware for all devices (yet)</summary>

The devices use six different chips (BK7231N, BK7231T, BK7238, RTL8710BN, LN882H, ESP8266), and a firmware only
runs on the chip it was built for. Within one chip, ESPHome builds every pin, light type and entity into the
firmware. Hence one small file per device, and one build of the custom firmware per chip.

What comes close: one **Action Smart-Home Custom Firmware per chip** that finds out which device it runs on and installs the
right firmware over WiFi (see Getting started), and the release firmware installs updates the same way
([release_update](Action%20LSC%20Smart%20Connect%20Firmware/components/release_update/release_update.md)).
"Change Device" on a release firmware goes back to the Action Smart-Home Custom Firmware.

</details>

### Settings for your device file

| Substitution | Default | |
|---|---|---|
| `device_hostname` | - | **required**, network name of the device |
| `device_friendly_name` | from the hostname | name in Home Assistant |
| `device_variant` | first variant | the board, for article numbers with more than one (see the device file) |
| `language` | `en` | the language until one is chosen on the device, `en` or `de`, see [Language](#language) |
| `debug` | `false` | verbose logging, all diagnostic entities and, on Tuya MCU devices, the whole serial traffic |
| `wifi_fallback_ap_password` | `ESPHome1337` | password of the fallback hotspot, change it |
| `wifi_power_save_mode` | `NONE` | `LIGHT` lets the radio sleep between beacons: less heat, slower reactions |
| `hdmi_sync_box` | `NONE` | lights only: `AUTO` finds an HDMI Sync Box by itself (the Wall Washer Light does), or the `device_hostname` of the box whose zones the light shows |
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

One firmware holds every language. The entity IDs are English and the same on every device
(`switch.kitchen_plug_auto_off_timer`), what changes is the name an entity is shown with. Pick the language in the
"Firmware Language" select of the device (Configuration section): the choice is kept in the flash and the device
restarts once, then Home Assistant shows the names in that language. IDs and history stay.

- A device starts in English, so Home Assistant makes English entity IDs when it adopts it. If you want another
  default (a device file of your own), set `language: de` (or another code below).
- The languages are those of the countries Action has stores in, plus Hungarian: English (`en`), Dutch (`nl`,
  Netherlands, Belgium), French (`fr`, France, Belgium, Luxembourg, Switzerland), German (`de`, Germany, Austria,
  Switzerland, Luxembourg), Italian (`it`, Italy, Switzerland), Spanish (`es`), Portuguese (`pt`), Polish (`pl`),
  Czech (`cs`), Slovak (`sk`), Romanian (`ro`), Croatian (`hr`), Slovenian (`sl`), Bulgarian (`bg`, the next country
  Action opens in) and Hungarian (`hu`: no store yet, but surrounded by Action countries, and LSC devices come in
  from Austria, Slovakia, Romania and Croatia).
- A firmware only carries the translations of the names it has: a plug doesn't take the effect names of a light
  bar along in fourteen languages.
- Select options and the names of light effects stay English: they are what the automations and the firmware
  compare against.
- Texts without a translation show up in English instead of breaking anything.

<details>
  <summary>How it works, and adding a language</summary>

ESPHome fixes the name of an entity when it builds the firmware and the entity ID follows from it. The
`localization` component ([localization.md](Action%20LSC%20Smart%20Connect%20Firmware/components/localization/localization.md))
keeps the translations of all languages in the firmware and replaces the name of each entity with the
translated one while the device starts. The key Home Assistant tells entities apart by is not touched.

**Adding a language:** copy `lib/translations/en.yaml` to `lib/translations/<code>.yaml` and translate every
`lang_key_*` text (`tests/test_localization.py` checks that none is missing and that the placeholders such as
`{device}` survive), set `lang_key_language_name` to the name of the language. It appears in the select by itself.

</details>

## Light groups

Several lights as one, without YAML and without Home Assistant: type the same name with a number into
"Light Group" (Configuration section) of each device, e.g. `Living Room Light Bar 1` and `Living Room Light Bar 2`.
Device 1 then shows one more light, "Living Room Light Bar", that switches all of them (on, brightness, colour,
white tone) over the local network; each device keeps its own light as well. With "Light Group" empty the device
name does the same: devices named "Living Room Light Bar 1" and "... 2" in their YAML group by themselves.
"Light Group Members" on device 1 shows who is there. Details:
[light_group.md](Action%20LSC%20Smart%20Connect%20Firmware/components/light_group/light_group.md).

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
| [docs/products.md](docs/products.md) | lexicon of the Action products: product keys, schemas, firmware versions, pins and datapoints from backups and the Cloudcutter database |
| [docs/user_param_keys.md](docs/user_param_keys.md) | lexicon of the keys of the Tuya hardware configuration, how sure each meaning is |
| [docs/device_detection.md](docs/device_detection.md) | what the device detection of the Action Smart-Home Custom Firmware can read from the configuration |
| [docs/binaries_layout.md](docs/binaries_layout.md) | proposal: where the public binaries live, sorted by chip and article, with download counts |
| [docs/adding_a_device.md](docs/adding_a_device.md) | a new device in one file: types, boards, variants, where to find pins |
| [docs/tuya_mcu.md](docs/tuya_mcu.md) | devices with a Tuya MCU: datapoints, scenes, the handshake |
| [docs/tv_sync.md](docs/tv_sync.md) | HDMI Sync Box, LED layout, wall washers next to the TV |
| [docs/development.md](docs/development.md) | layout, conventions, version numbers, releases, checks |
| [components/rgb_cct_strip](Action%20LSC%20Smart%20Connect%20Firmware/components/rgb_cct_strip/rgb_cct_strip.md) | the light for strips with white LEDs |
| [components/uart_led_strip](Action%20LSC%20Smart%20Connect%20Firmware/components/uart_led_strip/uart_led_strip.md) | LED strips behind a UART (HDMI Sync Box) |
| [components/release_update](Action%20LSC%20Smart%20Connect%20Firmware/components/release_update/release_update.md) | firmware updates from the releases, on Beken, Realtek and LN882H chips |
| [components/device_detect](Action%20LSC%20Smart%20Connect%20Firmware/components/device_detect/device_detect.md) | the device detection of the Action Smart-Home Custom Firmware |
| [components/tuya_profile](Action%20LSC%20Smart%20Connect%20Firmware/components/tuya_profile/tuya_profile.md) | the Tuya configuration of the original firmware, the universal firmware |
| [docs/devices.json](docs/devices.json) | the device list for the [flasher website](https://github.com/seb5594/Action-LSC-Smart-Flasher-Website) (generated) |
| [docs/roadmap.md](docs/roadmap.md) | what is planned: every Action device, an Action Smart-Home Custom Firmware per chip |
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
