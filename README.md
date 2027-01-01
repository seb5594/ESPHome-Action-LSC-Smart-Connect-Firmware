<!-- header:begin (generated from project metadata) -->
<h1 align="center">ESPHome Action LSC Smart Connect Firmware</h1>

<p align="center">
  <a href="https://esphome.io"><img src="https://img.shields.io/static/v1?label=ESPHome&amp;message=%E2%89%A5%202026.8.0&amp;color=1877A5&amp;logo=esphome&amp;logoColor=white&amp;style=for-the-badge" alt="ESPHome" height="28"></a><br>
  <a href="https://github.com/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/releases"><img src="https://img.shields.io/static/v1?label=version&amp;message=2.1.0&amp;color=1877A5&amp;style=for-the-badge" alt="version" height="28"></a>
  <a href="https://github.com/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/releases"><img src="https://img.shields.io/github/downloads/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/latest/total?label=downloads&amp;color=1877A5&amp;style=for-the-badge" alt="downloads" height="28"></a><br>
  <a href="https://github.com/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/stargazers"><img src="https://img.shields.io/github/stars/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware?label=stars&amp;style=flat" alt="stars" height="20"></a>
  <a href="https://github.com/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/forks"><img src="https://img.shields.io/github/forks/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware?label=forks&amp;style=flat" alt="forks" height="20"></a>
  <a href="https://github.com/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/ci.yml?branch=main&amp;label=checks&amp;style=flat" alt="checks" height="20"></a>
  <a href="https://github.com/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/issues"><img src="https://img.shields.io/github/issues/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware?label=issues&amp;style=flat" alt="issues" height="20"></a><br>
  <a href="https://paypal.me/seb5594"><img src="https://img.shields.io/static/v1?label=Support&amp;message=PayPal&amp;color=0070BA&amp;logo=paypal&amp;logoColor=white&amp;style=for-the-badge" alt="PayPal" height="24"></a>
  <a href="https://buymeacoffee.com/seb5594"><img src="https://raw.githubusercontent.com/seb5594/Home-Assistant-Apps/473dc258f963096745aac327df54950eb9b59066/.github/assets/support-beer.svg" alt="Buy me a beer" height="24"></a><br>
  <a href="https://github.com/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware#license"><img src="https://img.shields.io/github/license/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware?label=license&amp;style=flat" alt="license" height="20"></a>
</p>
<!-- header:end -->

**English** · [Deutsch](README.de.md)

[ESPHome](https://esphome.io) firmware for the smart home devices the discounter
[Action](https://www.action.com) sells as **LSC Smart Connect**, **LSC Battletron** and **Eurodomest**: basically
everything that pairs with the *LSC Smart Connect* app.

Flash a device once and it runs locally with Home Assistant. No cloud, no app, no account, and a few things the
original firmware can't do.

<!-- toc:begin -->
[What you get](#what-you-get) · [Supported devices](#supported-devices) · [Getting started](#getting-started) · [Settings](#settings) · [Language](#language) · [Light groups](#light-groups) · [Sync](#sync) · [Documentation](#documentation) · [Requirements](#requirements) · [Help wanted](#help-wanted) · [Credits](#credits) · [Say thanks ☕](#say-thanks-) · [License](#license)
<!-- toc:end -->

## What you get

**Lights**
- The scenes of the LSC app plus the effects of ESPHome. The last effect comes back when the light is switched on.
- "Music Mode" on strips with a microphone.
- Strips with extra white LEDs are one light with a colour and a white mode, like in the app.
- [Light groups](#light-groups) across several devices, without YAML and without Home Assistant.
- [Sync](#sync) with OpenRGB, Hyperion, LedFx, WLED and the HDMI Sync Box.
- Buttons and infrared remotes keep working.

**Plugs and power strips**
- One switch per socket, a master switch on strips, child lock and a status LED that does what you want.
- Energy monitoring with overload protection.

**Siren**
- Eight alarm sounds, volume, silent alarm, doorbell, arm and disarm chirps, and any RTTTL melody from Home Assistant.

**All of them**
- Power-on behaviour after a power cut (off, on, last state) and auto-off timers for lights and plugs.
- Entity names in 15 languages, picked on the device ([Language](#language)).
- Works without Home Assistant too: every device has a web page.

## Supported devices

The article number is on the box, on the receipt and in the address of the product page
(`action.com/.../p/3224757/...`). Action keeps the number for small changes of a product; files with `.1`, `.2` are later
versions with other hardware.

Pins, sources, board variants and photos: [docs/devices.md](docs/devices.md). It also lists the
[known devices nobody has written a file for yet](docs/devices.md#known-devices-without-a-device-file).

<!-- devices:begin -->
✓ runs on the author's devices · ○ written from the research of others, not tried with this project yet (tell us how it goes) · ◐ unfinished. Small numbers: other numbers on the box or the label.

**Lights**

| Article | Device | Chip | What it has |  |
|---|---|---|---|---|
| [3017060](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3017060%20-%20Eurodomest%20HDMI%20Sync%20Box.yaml) | Eurodomest HDMI Sync Box | BK7231N + ESP32 | addressable, microphone | ✓ |
| [3225765](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225765%20-%20Eurodomest%20HDMI%20Sync%20Box%20%282nd%20generation%29.yaml) | Eurodomest HDMI Sync Box (2nd generation) | BK7238 | addressable, microphone, button | ○ |
| [3206528](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3206528%20-%20Battletron%20Desk%20LED%20Strip%20%283%20m%29.yaml) | LSC Battletron Desk LED Strip (3 m) | BK7231N | addressable, microphone, IR, button | ✓ |
| [3207958](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3207958%20-%20Battletron%20Light%20Bar.yaml) | LSC Battletron Light Bar | BK7231N | addressable, microphone, IR, 3 buttons | ✓ |
| [3218223](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218223%20-%20Battletron%20Monitor%20LED%20Strip%20%2890%20cm%29.yaml) | LSC Battletron Monitor LED Strip (90 cm) | BK7231N | addressable, IR, 2 buttons | ✓ |
| [3202653.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202653.1%20-%20Battletron%20Mousepad%20XXL.yaml) | LSC Battletron Mousepad XXL | BK7231N | addressable, button | ✓ |
| [3225182](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225182%20-%20Aurora%20Desk%20Lamp.yaml) | LSC Smart Connect Aurora Desk Lamp | BK7238 | RGBW, IR | ○ |
| [3206306](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3206306%20-%20Ceiling%20Lamp%201500%20lm.yaml) | LSC Smart Connect Ceiling Lamp 1500 lm | BK7231N | addressable RGB + white LEDs | ○ |
| [3007213.2](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3007213.2%20-%20Ceiling%20Light.yaml) | LSC Smart Connect Ceiling Light | BK7231N | RGB + CCT | ✓ |
| [3224757](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3224757%20-%20Ceiling%20Skyscape%20Light.yaml) | LSC Smart Connect Ceiling Skyscape Light | BK7238 + Tuya MCU | RGB + CCT (Tuya MCU) | ✓ |
| [3225458](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225458%20-%20Table%20Lamp.yaml) | LSC Smart Connect Decorative Table Lamp | BK7238 | RGB + CCT (BP5758D) | ○ |
| [3221699](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3221699%20-%20Floor%20Lamp.yaml) | LSC Smart Connect Floor Lamp | BK7238 | addressable, IR | ○ |
| [3218147](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218147%20-%20Frameless%20Ceiling%20Light.yaml) | LSC Smart Connect Frameless Ceiling Light | BK7231N | RGB + CCT, IR | ✓ |
| [3004919](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3004919%20-%20GU10%20RGBCT%20Bulb.yaml)<br><sub>970706</sub> | LSC Smart Connect GU10 RGBCT Bulb | BK7231T | RGB + CCT | ○ |
| [970719.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/970719.1%20-%20LED%20Bulb%20A60%20RGB%20%2B%20CCT.yaml) | LSC Smart Connect LED Bulb A60 RGB + CCT | BK7231T | RGB + CCT | ○ |
| [3000272](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000272%20-%20LED%20Bulb%20White%20Ambiance.yaml)<br><sub>970715, 970716</sub> | LSC Smart Connect LED Bulb White Ambiance | BK7231T | CCT | ○ |
| [3200074](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3200074%20-%20LED%20Filament%20Bulb.yaml) | LSC Smart Connect LED Filament Bulb | BK7231T | CCT | ○ |
| [3008407](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3008407%20-%20LED%20Light%20Strip.yaml) | LSC Smart Connect LED Light Strip | BK7231N | addressable RGB + white LEDs, microphone, IR, button | ○ |
| [3000342](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000342%20-%20LED%20Light%20Strip%20RGB%20%2B%20CCT.yaml)<br><sub>970752</sub> | LSC Smart Connect LED Light Strip RGB + CCT | BK7231T | RGB + CCT, IR, button, 2 variants | ○ |
| [3218153](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218153%20-%20LED%20Strip%20%2820%20m%29.yaml) | LSC Smart Connect LED Strip (20 m) | BK7231N | RGBIC + CCTIC | ○ |
| [3219270](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3219270%20-%20LED%20Strip%20%2820%20m%29.yaml) | LSC Smart Connect LED Strip (20 m) | BK7231N | RGBIC + CCTIC | ○ |
| [3203632.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3203632.1%20-%20LED%20Strip%20%285%20m%29.yaml) | LSC Smart Connect LED Strip (5 m) | BK7231N | RGBIC + CCTIC, microphone, IR, button | ○ |
| [3004154](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3004154%20-%20Mood%20Light.yaml)<br><sub>970743</sub> | LSC Smart Connect Mood Light | BK7231N | RGB + CCT, button | ✓ |
| [3204432](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3204432%20-%20Mood%20Light.yaml) | LSC Smart Connect Mood Light | BK7231N | RGBW, button | ○ |
| [3200654.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3200654.1%20-%20Neon%20LED%20Strip.yaml) | LSC Smart Connect Neon LED Strip | LN882H | addressable RGB + white LEDs, IR | ○ |
| [3003366](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3003366%20-%20Outdoor%20Flood%20Light.yaml) | LSC Smart Connect Outdoor Flood Light | BK7231T | CCT | ○ |
| [3200719](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3200719%20-%20Outdoor%20Flood%20Light%20RGBW.yaml) | LSC Smart Connect Outdoor Flood Light RGBW | BK7231N | RGBW | ○ |
| [3009188](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3009188%20-%20Outdoor%20Spotlights.yaml) | LSC Smart Connect Outdoor Spotlights | BK7231N | RGBW | ○ |
| [3216802](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3216802%20-%20Panel%20Lights.yaml) | LSC Smart Connect Panel Lights | BK7231N | addressable, IR, button | ✓ |
| [2578539](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/2578539%20-%20RGBCT%20Bulb.yaml) | LSC Smart Connect RGBCT Bulb | BK7231T | RGB + CCT (BP5758D) | ○ |
| [3225770](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225770%20-%20Smart%20LED%20Strip%20Kit.yaml) | LSC Smart Connect Smart LED Strip Kit | BK7238 | addressable, microphone, IR, button | ○ |
| [3005457](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3005457%20-%20Smart%20Outdoor%20LED%20Light%20Strip.yaml) | LSC Smart Connect Smart Outdoor LED Light Strip | BK7231N | RGBW, IR | ○ |
| [3006767](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3006767%20-%20Tunable%20White%20Downlight%20360%20lm.yaml) | LSC Smart Connect Tunable White Downlight 360 lm | BK7231T | CCT | ○ |
| [3000273](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000273%20-%20Tunable%20White%20E27%201400%20lm.yaml) | LSC Smart Connect Tunable White E27 1400 lm | BK7231T | CCT | ○ |
| [3000267](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000267%20-%20Tunable%20White%20GU10%20345%20lm.yaml) | LSC Smart Connect Tunable White GU10 345 lm | BK7231T | CCT | ○ |
| [3225769](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225769%20-%20Wall%20Washer%20Light.yaml) | LSC Smart Connect Wall Washer Light | BK7238 | addressable, button | ✓ |
| [3001702](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3001702%20-%20Warm%20White%20Ambiance%20Smart%20Filament%20E14%20470%20lm.yaml) | LSC Smart Connect Warm White Ambiance Smart Filament E14 470 lm | BK7231T | CCT | ○ |
| [3001686](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3001686%20-%20Warm%20White%20Smart%20Filament%20E27%20806%20lm.yaml) | LSC Smart Connect Warm White Smart Filament E27 806 lm | BK7231T | CCT | ○ |
| [3001700](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3001700%20-%20Warm%20White%20Smart%20Filament%20E27%20806%20lm.yaml) | LSC Smart Connect Warm White Smart Filament E27 806 lm | BK7231T | CCT | ○ |
| [3005364](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3005364%20-%20WiFi%20Smart%20Outdoor%20Garden%20Lamp.yaml) | LSC Smart Connect WiFi Smart Outdoor Garden Lamp | BK7231T | RGB + CCT | ○ |
| [3202086](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml) | LSC Smart Connect XXL LED Strip (10 m) | BK7231N | addressable RGB + white LEDs, IR, button | ○ |
| [3202086.2](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086.2%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml) | LSC Smart Connect XXL LED Strip (10 m) | BK7231N | addressable RGB + white LEDs, microphone, IR, button | ✓ |
| [3202086.3](Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086.3%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml) | LSC Smart Connect XXL LED Strip (10 m) | BK7231N | RGBIC + CCTIC, microphone, IR, button | ✓ |

**Plugs and power strips**

| Article | Device | Chip | What it has |  |
|---|---|---|---|---|
| [970762](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/970762%20-%20Power%20Plug%202.0.yaml) | LSC Smart Connect Power Plug 2.0 | BK7231T | 1 socket, button | ○ |
| [3202087.2](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087.2%20-%20Power%20Plug%2020%20A%20with%20Energy%20Monitor.yaml) | LSC Smart Connect Power Plug 20 A with Energy Monitor | BK7238 | 1 socket, energy monitoring, button | ○ |
| [3211131](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3211131%20-%20Power%20Strip%20%283%20Sockets%20%2B%202%20USB%29.yaml) | LSC Smart Connect Power Strip (3 Sockets + 2 USB) | BK7231N | 3 sockets, energy monitoring, button | ✓ |
| [3202887](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202887%20-%20Power%20Strip%203680%20W.yaml) | LSC Smart Connect Power Strip 3680 W | BK7231N | 4 sockets, button | ○ |
| [3202888](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202888%20-%20Power%20Strip%203680%20W.yaml) | LSC Smart Connect Power Strip 3680 W | BK7231N | 4 sockets, button | ○ |
| [2578677](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/2578677%20-%20Smart%20Plug.yaml)<br><sub>970764</sub> | LSC Smart Connect Smart Plug | BK7231N | 1 socket, button | ○ |
| [2578685](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/2578685%20-%20Smart%20Plug.yaml) | LSC Smart Connect Smart Plug | BK7231T / BK7231N | 1 socket, button, 3 variants | ○ |
| [3202087](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml) | LSC Smart Connect Smart Plug with Energy Monitor | BK7231N | 1 socket, energy monitoring, button | ○ |
| [3202087.1](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087.1%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml) | LSC Smart Connect Smart Plug with Energy Monitor | BK7238 | 1 socket, energy monitoring, button, 2 variants | ○ |
| [3202088](Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202088%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml) | LSC Smart Connect Smart Plug with Energy Monitor | BK7231T | 1 socket, energy monitoring, button | ○ |

**Heaters**

| Article | Device | Chip | What it has |  |
|---|---|---|---|---|
| [3207853](Action%20LSC%20Smart%20Connect%20Firmware/devices/heater/3207853%20-%20Convector%20Heater%202000%20W.yaml) | LSC Smart Connect Convector Heater 2000 W | unknown (BK7238 assumed) | thermostat, heating modes, timer | ○ |
| [0742978017955](Action%20LSC%20Smart%20Connect%20Firmware/devices/heater/0742978017955%20-%20IR%20Panel%20Heater%20500%20W.yaml) | LSC Smart Connect IR Panel Heater 500 W | RTL8720CF + Tuya MCU | thermostat, heating modes, timer | ○ |

**Sirens**

| Article | Device | Chip | What it has |  |
|---|---|---|---|---|
| [970772](Action%20LSC%20Smart%20Connect%20Firmware/devices/siren/970772%20-%20Siren.yaml) | LSC Smart Connect Siren | RTL8710BN | alarm sounds, light, melodies, button | ✓ |

**Other**

| Article | Device | Chip | What it has |  |
|---|---|---|---|---|
| [-](Action%20LSC%20Smart%20Connect%20Firmware/devices/incomplete/sensor/PIR%20Sensor.yaml) | LSC Smart Connect PIR Sensor | ESP8266 + Tuya MCU |  | ◐ |
<!-- devices:end -->

Some article numbers stand for more than one board. Their files list the boards at the top; pick yours with
`device_variant` ([Settings](#settings)). If you open a device before flashing it, compare module and pins with the file.

## Getting started

> [!WARNING]
> Many of these devices carry mains voltage on the whole board, also on the pads for the serial adapter. Unplug a device
> before you open it, and never connect it to a computer while it is plugged in. You flash at your own risk, and the
> warranty is gone. Save the original firmware first: the backup is your way back.

There are two steps: get ESPHome onto the device once (by cable or, with luck, over the air), then use the
firmware made for it. Whatever runs ESPHome already is updated over WiFi from then on.

| | For whom |
|---|---|
| [A. Ready-made firmware](#a-ready-made-firmware) | You don't want to build anything. Flash one file, the device finds out what it is. |
| [B. ESPHome in Home Assistant](#b-esphome-in-home-assistant) | You want to change things, or build your own. |
| [C. Remote package](#c-remote-package) | Like B, but without copying files. |

### A. Ready-made firmware

1. Look up the chip of your device in the [list](#supported-devices).
2. Flash the **Action Smart-Home Custom Firmware** for that chip, `action-lsc-smart-custom-firmware-<chip>` from the
   [latest release](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/releases).
   [docs/flashing.md](docs/flashing.md) explains the files and every way to flash them.
3. Join its hotspot `action-smart-home-fallback` (password `ESPHome1337`) and pick your WiFi. A device that was set up in
   the LSC app before joins that network by itself.
4. Home Assistant finds it. If the pins of the original firmware are still in the flash, lamp or plug work right away.
   Otherwise the device asks a question or two ("press the button", "which colour does the light show?").
5. Press **Install Firmware** to get the firmware made for the device, with all its effects and settings.

The finished firmware of every device is also in the public
[Collection](https://gitea.seb5594.xyz/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection), ready to flash
directly.

### B. ESPHome in Home Assistant

Open the **Terminal** app of Home Assistant (Settings → Apps) and paste these lines one after the other:

```sh
# 1. Put the firmware into your ESPHome folder (run it again to update)
curl -fsSL https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/raw/branch/main/install.sh | sh

# 2. Find your device: article number, chip, name
curl -fsSL https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/raw/branch/main/install.sh | sh -s -- list

# 3. Create the device file, here for the plug 3202087.2, named kitchen-plug
curl -fsSL https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/raw/branch/main/install.sh | sh -s -- new 3202087.2 kitchen-plug
```

`kitchen-plug` now shows up in the ESPHome dashboard. Click **Install**; if it asks for `wifi_ssid` and `wifi_password`, add
them under **Secrets**. The first installation on a device that does not run ESPHome yet needs a flashing tool:
choose *Manual download* and continue with [docs/flashing.md](docs/flashing.md).

<details>
  <summary>By hand, without the script</summary>

[install.sh](install.sh) unpacks `Action-LSC-Smart-Connect-Firmware.zip` of the latest
[release](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/releases) into `/config/esphome`. You can do the
same with the File editor, Samba or Studio Code Server app:

```
esphome/
├── secrets.yaml
├── kitchen-plug.yaml
└── Action LSC Smart Connect Firmware/
```

The device file points into that folder and names the device, by article number or by a part of its name in
English or German (`Ceiling Skyscape`, `Deckenleuchte Skyscape`). If nothing or more than one device matches, the build
stops and tells you:

```yaml
packages:
  lsc: !include Action LSC Smart Connect Firmware/device.yaml

substitutions:
  device_identifier: 3202087.2
  device_hostname: kitchen-plug
  device_friendly_name: Kitchen Plug

  # Takes wifi_ssid and wifi_password from your secrets.yaml. Leave it out if you have a wifi: block of your own
  wifi_secrets: true
```

The folder is replaced on every update, so don't change files in it: everything can be overridden in your own file.
`install.sh --ref main` takes the newest state instead of the release, `--dir <folder>` another ESPHome folder.

</details>

### C. Remote package

ESPHome can fetch the files itself. Create a device in the ESPHome dashboard and replace its YAML with:

```yaml
packages:
  device:
    url: https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware
    ref: main
    files:
      - path: Action LSC Smart Connect Firmware/device.yaml
        vars: { device: 3202087.2, firmware_from: main }

substitutions:
  device_hostname: kitchen-plug
  device_friendly_name: Kitchen Plug

wifi:
  ssid: !secret wifi_ssid
  password: !secret wifi_password
```

`main` follows every change. To stay on a version, put the tag of a release into both `ref` and `firmware_from`.
More to copy: [examples/](examples).

## Settings

Set these under `substitutions:` in your device file.

| Substitution | Default | |
|---|---|---|
| `device_hostname` | - | **Required.** Network name of the device |
| `device_friendly_name` | from the hostname | Name in Home Assistant |
| `device_variant` | first variant | The board, for article numbers with more than one |
| `language` | `en` | Language of the names until one is picked on the device |
| `wifi_secrets` | `false` | `true` takes the network from `wifi_ssid` and `wifi_password` in secrets.yaml |
| `wifi_fallback_ap_password` | `ESPHome1337` | Password of the fallback hotspot. Change it |
| `wifi_power_save_mode` | `NONE` | `LIGHT`: less heat, slower reactions |
| `hdmi_sync_box` | `NONE` | Lights: `AUTO` follows an [HDMI Sync Box](docs/tv_sync.md) in the network |
| `preferences_save_delay` | `2s` | How long after a change the state is written to the flash |
| `debug` | `false` | Verbose log and all diagnostic entities |

Every other substitution of the device file and of `lib/` can be overridden the same way, for example
`light_transition_length`. Encrypt the connection to Home Assistant with

```yaml
api:
  encryption:
    key: !secret kitchen_plug_api_key
```

## Language

One firmware holds all languages: English, Dutch, French, German, Italian, Spanish, Portuguese, Polish, Czech, Slovak,
Romanian, Croatian, Slovenian, Bulgarian and Hungarian. Pick yours in "Firmware Language" on the device page (Configuration). The
device restarts once and Home Assistant shows the new names; entity IDs stay English and the history is kept.

Options and effect names stay English because automations compare against them. A new language is one file,
[here is how](docs/development.md#adding-a-language).

## Light groups

Type the same name with a number into "Light Group" on several lights, `Living Room 1` and `Living Room 2`. Device 1
then has a second light, "Living Room", that switches all of them over the local network: on, off, brightness, colour and
white tone. Every device keeps its own light.
[How it works](Action%20LSC%20Smart%20Connect%20Firmware/components/light_group/light_group.md).

## Sync

Lights can show colours that another program streams to them. Pick the source in "Sync Protocol" and send to the IP
address of the light:

| Source | Port | Sent by |
|---|---|---|
| E1.31 / sACN | UDP 5568 | OpenRGB, xLights, Jinx! (universe 1, red, green, blue per LED) |
| WLED realtime | UDP 21324 | Hyperion, LedFx, Prismatik, WLED (DRGB, DRGBW, DNRGB, WARLS) |
| HDMI Sync Box | UDP 18511 | The Eurodomest box, for lights next to the TV: [docs/tv_sync.md](docs/tv_sync.md) |

On a strip every LED gets its own colour, any other light shows the first one. "None" ends the stream.

## Documentation

| | |
|---|---|
| [docs/flashing.md](docs/flashing.md) | Which file is for what, and how to flash it |
| [docs/devices.md](docs/devices.md) | Every device with pins, sources and variants, and the ones still missing |
| [docs/adding_a_device.md](docs/adding_a_device.md) | A new device in one file |
| [docs/tuya_mcu.md](docs/tuya_mcu.md) | Devices with a second chip (Skyscape, heaters) |
| [docs/tv_sync.md](docs/tv_sync.md) | HDMI Sync Box, LED layout and lights around the TV |
| [docs/device_detection.md](docs/device_detection.md) | How a device finds out what it is |
| [docs/products.md](docs/products.md), [docs/user_param_keys.md](docs/user_param_keys.md) | What is known about the products and the Tuya configuration |
| [docs/development.md](docs/development.md) | Layout, conventions, components, tests and releases |
| [docs/roadmap.md](docs/roadmap.md) | What is planned |
| [CHANGELOG.md](CHANGELOG.md) | What changed, and how to move from 1.x |

## Requirements

- ESPHome **2026.8.0** or newer. Every change is checked against that version and the newest one.
- Home Assistant is optional.

## Help wanted

Most files marked ○ have never met their device. If you own one: flash it, open an issue about what works, and it gets its ✓.
Device not in the list? The dump firmware ([docs/flashing.md](docs/flashing.md#what-to-flash)) reads the pins out of the
original firmware, and [docs/adding_a_device.md](docs/adding_a_device.md) turns them into a device file.

**Never post a flash dump in public.** It holds your WiFi password and the keys of the device.

## Credits

Most devices are here because someone opened one up and wrote down what they found. Thanks to
BasvanderHelm ([LSC-in-ESP-Home](https://github.com/BasvanderHelm/LSC-in-ESP-Home)), twoenter, etzisim, michauMiau, Anbraten,
marcelolcosta, Virusmater, Dimitry and Olliver Schinagl ([devices.esphome.io](https://devices.esphome.io)), roely15mol,
samurai1201, snakesrules94, the authors of the [elektroda.com](https://www.elektroda.com) teardowns behind the
[OpenBeken device list](https://openbekeniot.github.io/webapp/devicesList.html), of the
[Tasmota templates](https://templates.blakadder.com) and of
[tuya-cloudcutter](https://github.com/tuya-cloudcutter/tuya-cloudcutter). Every device file names its sources.

This is nothing without [ESPHome](https://esphome.io) and [LibreTiny](https://docs.libretiny.eu).

Not affiliated with Action, LSC, Eurodomest or Tuya. Use the firmware, change it, sell devices with it; just keep the
copyright notice.

<!-- support:begin (generated, shared text) -->
## Say thanks ☕

I spend a lot of my free time building these projects because I genuinely enjoy turning new Home Assistant ideas into something useful and sharing them with the community. Many of the smart home gadgets I buy end up here sooner or later – preferably local and cloud-free! As much as I enjoy it, there is still a lot of time and work behind each project.

If you like one of my projects or it makes your everyday life a little easier, a GitHub star ⭐, feedback or a hot drink for my next sleepless night would mean a lot to me. Every bit of support keeps me motivated to bring more ideas to life!

[![PayPal](https://img.shields.io/static/v1?label=Support&message=PayPal&color=0070BA&logo=paypal&logoColor=white&style=for-the-badge)](https://paypal.me/seb5594) [![Buy me a beer](https://raw.githubusercontent.com/seb5594/Home-Assistant-Apps/473dc258f963096745aac327df54950eb9b59066/.github/assets/support-beer.svg)](https://buymeacoffee.com/seb5594)
<!-- support:end -->

<!-- license:begin (generated from the license file) -->
## License

[![license](https://img.shields.io/static/v1?label=license&message=MIT&color=5B6770&style=flat)](LICENSE)

Published under the [MIT License](LICENSE).
<!-- license:end -->
