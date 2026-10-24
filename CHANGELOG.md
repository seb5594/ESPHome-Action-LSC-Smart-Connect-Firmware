# Changelog

## Unreleased

### Universal firmware

- The starter firmware runs plugs, power strips and PWM lights right away, with the pin setup their original
  Tuya firmware left in the flash (`user_param_key`): relays with their LEDs and buttons (up to 4), status LED,
  BL0937 energy meter, a light of the kind its colour channels make (RGBCW, RGBW, RGB, cold + warm, white), an
  addressable LED strip with its number of LEDs, LED supply and mode key (Beken chips). No device file, no
  second installation. The firmware made for the device stays one click away ("Install
  Firmware"), the detection names it when it recognises the device. (`components/tuya_profile`,
  `lib/universal/universal.yaml`)
- The configuration of the original firmware in the log, at the start and with "Log Tuya Configuration": pins
  with levels, product key, firmware version and, on devices that were paired with the Tuya cloud once, the
  datapoint schema (id, type, range, enum names). Keys, IDs and WiFi credentials of the same storage are never
  read or shown.
- WiFi: a device that was set up in the Tuya app joins that network by itself; ESPHome's hotspot with the
  captive portal stays the fallback. A network ESPHome has already always wins, the firmware installed later
  keeps the connection. Never logged.
- The Tuya MCU query logs the product info and every datapoint the MCU reports, with type and value.
- The detection tells strips of one family apart by their number of LEDs (`LedNum`), and knows a Tuya MCU
  from `baud_cfg` on firmware with the pins built in.
- `tools/tuya_profile.py`: the same from a flash dump on the computer, and a device file to start from.

### Devices

- Battletron Monitor LED Strip (3218223): 88 LEDs, LED supply on P8 and power button on P20, as the
  configuration of its original firmware says.

### Project

- The flasher website moved into its own repository,
  [Action-LSC-Smart-Flasher-Website](https://github.com/seb5594/Action-LSC-Smart-Flasher-Website), as a Docker
  image to host yourself. Its device list is `docs/devices.json` here.

## 2.0.0 - 2026-10

The first release of ESPHome Action LSC Smart Connect Firmware, rebuilt from the old `tuya-custom-firmware`
folder. Requires ESPHome 2026.8.0. MIT licensed.

### Upgrading

**Device files moved.** Everything ESPHome needs lives in the folder `Action LSC Smart Connect Firmware/`, the
repository around it holds documentation and examples. A device file is named after its Action article number
and its product name, in a folder for its kind of device: `devices/light/3224757 - Ceiling Skyscape Light.yaml`.
Your own files include it through the device finder with the article number (or a part of the name):

```yaml
packages:
  device: !include
    file: Action LSC Smart Connect Firmware/device.yaml
    vars: { device: 3224757 }
```

`install.sh new <article number> <device name>` writes such a file (see the README). The article numbers of the
old files:

| before | `device:` |
|---|---|
| `devices/lsc_smart_ceiling_light.yaml` | `3007213.2` |
| `devices/lsc_smart_frameless_ceiling_light.yaml` | `3218147` |
| `devices/lsc_smart_mood_light.yaml` | `3004154` |
| `devices/lsc_smart_panel_lights.yaml` | `3216802` |
| `devices/lsc_smart_xxl_led_strip.yaml` | `3202086.3` (see the XXL LED Strips below) |
| `devices/lsc_smart_ceiling_skyscape_light.yaml` | `3224757` |
| `devices/lsc_smart_wall_washer_light.yaml` | `3225769` |
| `devices/lsc_battletron_desk_led_strip.yaml` | `3206528` |
| `devices/lsc_battletron_lightbar.yaml` | `3207958` |
| `devices/lsc_battletron_monitor_strip.yaml` | `3218223` |
| `devices/lsc_battletron_mousepad_xxl.yaml` | `3202653.1` |
| `devices/lsc_eurodomest_hdmi_sync_box.yaml` | `3017060` |
| `devices/lsc_smart_power_plug.yaml` | `3202087.2` (other pins, see below) |
| `devices/lsc_smart_power_strip_usb.yaml` | `3211131` |
| `devices/lsc_smart_siren.yaml` | `970772` |
| `devices/incomplete/lsc_smart_neon_led_strip.yaml` | `3200654.1` |
| `devices/incomplete/lsc_smart_pir_sensor.yaml` | `PIR Sensor (no article number, include its file)` |

**Own device definitions** that include building blocks directly: `boards/`, `core/`, `features/`,
`translations/` and `types/` moved into `lib/`, `types/<kind>/` is `lib/<kind>/` (e.g.
`types/light/pwm/rgbww.yaml` is `lib/light/pwm/rgbww.yaml`). File names no longer repeat their folder, see
Structure.

**From tuya-custom-firmware:**
- WiFi credentials are not part of the project any more. Add a `wifi:` block with `ssid` and `password` to your
  device files, or include a shared file of your own.
- `LANG: de` is `language: de` and usually not needed at all, `DEBUG: true` is `debug: true`.
- Pin substitutions are named `device_pin_*` throughout, power strips list theirs as `device_pin_socket_relays` /
  `device_pin_socket_leds`, the `pkg_*` switches are gone.
- Several entities got new names, Home Assistant creates new entities for them (auto-off timers, socket
  settings, siren, effect names). The old ones can be deleted afterwards.

**Behaviour that changed:**
- Lights have the power-on behaviour select that sockets have, default "last state". On the very first start a
  light comes on. Pick "On" if the light is mostly switched at the wall.
- Sockets remember their last state per socket. Right after the update they do not know it yet: if the power
  fails before a socket was switched once, that socket stays off.
- "Music Mode" is a switch instead of a second light, the music effects are in the effect list of the light.
- The siren volume "High" was silent before. Check the volume after the update.
- The Skyscape light lost its "Countdown" (the auto-off timer does the same) and its four sky scenes have new
  names (see Tuya MCU). The light may come back with another effect once after the update.
- `device_contributor` is `device_researched_by`, and `device_reference` links where that research is
  written down. Both show up in the comment of the device.
- The language follows the time zone of the ESPHome server first, the locale only after that (see Language).

### Structure

```
Action LSC Smart Connect Firmware/
├── device.yaml                            the device finder: article number or name in, device file out
├── devices/<kind>/<article> - <name>.yaml what you include: product data and pins, nothing else
├── lib/                                   everything else: boards, core, features, light, socket, siren, translations
├── components/                            the project's own ESPHome components
└── tools/                                 version counter, GPIO probe
docs/, examples/, scripts/, tests/         around it: documentation, example device files, tooling
```

- A device file holds the product data, the board and the type it uses, and its pins. Everything else comes
  from `lib/`. Boards that differ under one article number are variants of one file: `device_variant` in your
  own file picks yours (e.g. the three boards of the plug 2578685).
- File names do not repeat their folder (`pwm/settings.yaml`, not `pwm/pwm_settings.yaml`), and files that
  share a prefix get a folder of their own (`effects/app_scenes/white.yaml`, `hardware/buttons/power.yaml`,
  `tuya_mcu/datapoints/brightness.yaml`).
- Substitutions that most devices would set to the same value have that value as default: the brand
  "LSC Smart Connect", build 1, colour order GRB, the calibration of the newer LSC plugs, the Tuya datapoints.
- Every light type defines its light itself and merges `lib/light/shared/body.yaml` into it. Things that repeat
  are templates with `vars:` (per socket, per power-on target, per scene), scripts that act on "all of
  something" start empty and every part adds its step with `!extend`.
- Optional parts are included when their pin or datapoint is set, otherwise the empty `lib/features/none.yaml`.
- Texts are `lang_key_*` substitutions in `lib/translations/`, English is always loaded underneath.
- The firmware identity (`lib/core/firmware.yaml`) is a file of its own. Who made the firmware is no
  substitution any more: Home Assistant shows it as the project of the device and the log names it at every
  start.
- YAML first: a lambda only where YAML has no way (pixel patterns, packet parsing, effect memory, ...), and two
  own components where no ESPHome driver exists.
- A comment has an empty line in front of it.

### Devices

The README lists every device with chip, module, since when it is known and what it has, plus 31 known devices
without a device file yet. `scripts/devices.py` writes that overview and [docs/devices.md](docs/devices.md)
(pins, sources and variants per device) from the device files and `docs/catalog.yaml`; the CI checks that both
are up to date.

New, implemented from public research and not tested with this project yet (credits in each file):

| Article | Device | Research |
|---|---|---|
| 3202086 | LSC Smart Connect XXL LED Strip 10 m, first version | etzisim |
| 3202086.2 | LSC Smart Connect XXL LED Strip 10 m, second version | michauMiau |
| 3203632.1 | LSC Smart Connect LED Strip 5 m, RGBIC + CCTIC | twoenter, BasvanderHelm |
| 3218153, 3219270 | LSC Smart Connect LED Strip 20 m, RGBIC + CCTIC | BasvanderHelm |
| 3206306 | LSC Smart Connect Ceiling Lamp 1500 lm | Anbraten |
| 3000272 | LSC Smart Connect LED Bulb White Ambiance | marcelolcosta |
| 3200074 | LSC Smart Connect LED Filament Bulb | marcelolcosta |
| 970719.1 | LSC Smart Connect LED Bulb A60 RGB + CCT | elektroda.com |
| 3200719 | LSC Smart Connect Outdoor Flood Light RGBW | elektroda.com |
| 3204432 | LSC Smart Connect Mood Light, newer version | snakesrules94 |
| 3000342 | LSC Smart Connect LED Light Strip RGB + CCT (2 variants) | elektroda.com |
| 3202087 | LSC Smart Connect Smart Plug with energy monitoring | Virusmater |
| 3202087.1 | LSC Smart Connect Smart Plug with energy monitoring (2 variants) | elektroda.com |
| 3202088 | LSC Smart Connect Smart Plug with energy monitoring | elektroda.com |
| 2578685 | LSC Smart Connect Smart Plug (3 variants) | marcelolcosta, elektroda.com |
| 2578677 | LSC Smart Connect Smart Plug | elektroda.com |
| 970762 | LSC Smart Connect Power Plug 2.0 | elektroda.com |
| 3202888, 3202887 | LSC Smart Connect Power Strip 3680 W | elektroda.com |

Changed:
- XXL LED Strip 3202086.3: cold and warm white were the wrong way round (cold on red, warm on blue now).
- XXL LED Strip 3202086.3: was driven as plain pixels, so every second LED showed white. It is an "RGBIC + CCTIC"
  strip, RGB and white ICs take turns, and is one light with a colour and a white mode now (see Lights).
  Photos of the board in `docs/devices/3202086.3/`.
- Power Plug 3202087.2: pins and calibration of a tested configuration (Dimitry, devices.esphome.io) and the
  BK7238 board. The old file had untested pins on the BK7231N board, while its module (T1-2S-NL) is a BK7238.
- Ceiling Skyscape Light (3224757) and Wall Washer Light (3225769) are new since tuya-custom-firmware, the HDMI
  Sync Box (3017060) moved out of `incomplete/`.

### Lights

- One light for strips with cold and warm white LEDs: `components/rgb_cct_strip` puts a colour and a white mode
  on top of the strip. Its pixels are the RGB ICs, so effects, music and sync work as on any strip; the white
  LEDs sit on white ICs between the RGB ICs ("RGBIC + CCTIC") or on two PWM pins. Driver `rgb_cct` of the
  addressable light type. Tested on an ESPHome host build.
- Sync, rebuilt: `lib/light/sync/receiver.yaml` with one file per protocol in `protocols/` (E1.31, WLED,
  HDMI Sync Box zones), on ESPHome's `udp` component instead of an Arduino socket, so it runs on every chip.
  WLED takes DRGB, DRGBW, DNRGB and WARLS. A protocol only listens while it is picked. A light type only says
  which outputs a stream drives (`light_sync_outputs: red green blue cold_white warm_white`), addressable
  strips need nothing. The brightness of the light dims a stream on a strip without painting over it. PWM
  lights can show the HDMI Sync Box zones too. All of it tested on host builds with real UDP packets.
- Light type `pwm/rgbw.yaml` for RGB + one white.
- Music mode rebuilt: the sound reactive effects are effects of the light ("Music: VU Meter", ...) and "Music
  Mode" is a switch. On starts the music effect used last, off brings back what the light showed before. It used
  to be a second light on the same LEDs, which left the strip dark when it ended and ignored the power limit.
- "LED Power Limit" (100 / 75 / 50 / 25 %) for strips that get warm, switched on by `device_led_power_limit`.
- A colour or white tone picked while an effect runs ends the effect, also when only the colour mode changes
  (the coldest white is ESPHome's default white tone, picking it changed nothing else).
- The last effect comes back when the light is turned on, stored by index, so it survives a language change.
- The scenes of the LSC app as effects, plus ESPHome's own. Their sequences wait after their step instead of
  being restarted by ESPHome every few hundred milliseconds.
- Optional hardware (power supply, buttons, IR, microphone) is enabled by setting its pin, the microphone is
  only sampled while a music effect runs.
- Music reacts to quiet sound: the microphone level is the swing of several samples around the bias, scaled
  between the noise of the room and the loudest sound of the last seconds. Quiet music and speech move the
  effects, silence stays dark. "Music Sensitivity" (1..10) sets how small a sound may be; "Microphone Level"
  (diagnostic) shows what the effects get. All music effects use one scale now (0 = silence).
- Every effect name is translated, the app scenes ("Islandblau"), ESPHome's effects ("Regenbogen") and the music
  effects ("Musik: Pegelanzeige") included.
- Five effects that never repeat themselves (`effects/living.yaml`): Aurora, Lava Lamp, Meteor Shower, Plasma,
  Campfire. Speeds, colours and shapes drift by chance. They come before the music effects, so a remembered
  music effect may come back as another one once after the update.
- The state reaches the flash 2 s after the last change (`lib/core/preferences.yaml`) instead of within a
  minute. A light dimmed shortly before a power cut came back at its old brightness.

### Tuya MCU

- `lib/features/tuya_mcu/hub.yaml` and the light type `lib/light/tuya_mcu/light.yaml`: a light made of
  datapoints that a device file switches on one by one. `debug: true` shows the whole serial traffic.
- ESPHome owns the light: what the MCU reports for on/off, brightness, white tone and colour is dropped, and
  ESPHome sends the whole light every time the MCU shakes hands. This fixes the Skyscape light coming back as a
  dim white after a power cut while Home Assistant showed pink: the MCU lights up with what it remembers and
  reported an old colour, which replaced the state ESPHome had restored. The same happened every time the MCU
  restarted on its own.
- After the MCU restarted on its own, ESPHome's handshake waited forever for a WiFi state it only sends when
  it changes. `hub.yaml` sends it, the handshake finishes.
- Work modes follow the light: a colour switches the MCU to colour mode, a white tone to white mode. The mode and
  the LED channels go out before the colour, the Skyscape MCU ignores a colour in white mode.
- Scenes as effects (`effects/scene.yaml`) go through the hub, and `effects/scene_explorer.yaml` tries any
  raw value. Effects send their scene again after a handshake.
- Skyscape: the four sky scenes are named after the pictures on the box ("Skyscape: Blue Sky with Clouds",
  "Golden Sun over the Sea", "Orange Sunset", "Pink & Purple Dusk"), five guessed scenes are offered as
  "Scene 0x.. (untested)".
- A scene picked on the lamp itself ("Mode" on the remote) becomes the effect of the light, also when it was
  picked right after power-on, before ESPHome was ready: the handshake takes the scene over instead of sending
  the light back to white a few seconds later. Echoes of ESPHome's own commands and the MCU's periodic reports
  don't count as a change.
- Nothing goes to the MCU before the handshake decided what it gets.
- All of it checked against a simulated MCU on ESPHome host builds: power cuts (also 3 s after dimming),
  restarts of the MCU and of ESPHome, the "Mode" key of the remote before and after the handshake, MCUs that
  report everything back, periodic reports.

### HDMI Sync Box and the TV

- Rebuilt from a dump of its original firmware: no Tuya MCU in this box, the WiFi module drives the strip
  through a UART and a NOR gate. `components/uart_led_strip` sends the LED data the same way.
- "TV Size" and "TV Mounting" fill in the LED layout around the TV, "Show LED Layout" lights every side in its
  own colour, `examples/dashboards/tv_layout_card.yaml` draws it.
- "Wall Washer Sync" shares the colours as zones with lights next to the TV (`hdmi_sync_box: <name of the
  box>` in the device file of that light).
- Against the heat: "LED Power Limit" (default 50 %), WiFi power save between beacons, nothing on the data line
  while the strip is dark.
- Still missing: the HDMI screen sync itself, the ESP32 sends the screen colours over SPI and ESPHome cannot be
  an SPI slave.

### Plugs and power strips

- One socket type for plugs and strips (1 to 12 sockets), the LED per socket is optional now (power strips
  without one).
- Power-on behaviour (off / on / last state), status LED mode, child lock, auto-off timers, energy monitoring
  with overload protection.
- `device_energy_current_multiplier` corrects the current alone.

### Siren

- Sounds: steady, pulse, two-tone, wail, yelp, fire alarm (ISO 8201 temporal-three), CO alarm
  (temporal-four), SOS. Volume low / medium / high / off ("High" used to be silent), light mode flash / steady /
  off, alarm duration.
- Doorbell, test chime, arm / disarm chirps and the Home Assistant action `play_melody` for RTTTL melodies.

### Language

- Detected from the build environment: the time zone of the ESPHome server (Home Assistant passes its own),
  then the locale. English is the fallback for the whole firmware and for single missing texts. All entity
  names are translated.

### Starter firmware and project page

- **Starter firmware** per chip (BK7231N, BK7231T, BK7238, RTL8710BN), in every release as
  `lsc-starter-<chip>-<language>`: flash it once, it recognises the device and installs its firmware from the
  latest release (`lib/starter/starter.yaml`, `components/device_detect`). It reads the pin configuration the
  original Tuya firmware left in the flash (its encrypted key-value storage), asks a Tuya MCU for its
  datapoints, listens to energy meters, and asks the user where that is not enough: kind of device, the
  button, the IR remote, the colour a light shows. A certain match installs on its own after 30 s, anything
  else waits for "Install Firmware". Nothing that could be a relay, buzzer or power supply on one of the
  possible devices is ever switched.
- The device list of the starter (`lib/starter/candidates.yaml`) is written from the device files by
  `scripts/devices.py docs`: a new device file is part of the next starter without further work.
- Release firmware: "Change Device" goes back to the starter.
- **Project page** (`site/`, GitHub Pages): Material 3, English and German, every device with its facts, and a
  **web flasher** for Beken chips over Web Serial (the bootloader protocol of bk7231tools): finds the chip,
  saves the original firmware, writes the starter or the firmware of a chosen device, checks every sector.
- Release: the Beken firmware also comes as `.0x011000.bin`, the app image serial flashers write.
- Tests: the detection decisions and the storage reader (C++, built with g++ in CI), the web flasher against a
  simulated chip (Node).

### Build

- `lib/core/firmware.yaml`: `firmware_version_base` 2.0.0, a firmware is `2.0.0.<build of the device>`.
  `tools/bump_firmware_version.py` counts it up, by hand or after every build with
  `tools/auto_version_bump.yaml`.
- New board: BK7231T.
- CI: every file in `devices/` is checked in both languages and against the oldest supported ESPHome, one
  build per kind of device.
- `components/release_update`: the release firmware updates itself from the GitHub releases (an update entity
  in Home Assistant) and switches its language the same way, on Beken, Realtek and LN882H chips. Downloads over
  HTTPS, checks the MD5 of the manifest, installs through ESPHome's OTA backend. Tested end to end on the host.
- Ready-made firmware: a version tag builds every finished device in every variant and language
  (`lib/features/prebuilt_firmware.yaml`: no WiFi credentials inside, setup through the hotspot, updates and
  a change of language by uploading another file) and attaches it to the GitHub release.
- Documentation split up: the README keeps the overview, `docs/` has the details (adding a device, Tuya MCU,
  TV, development).
- The project's own components come from the installed folder by default (`firmware_from: local`), so a local
  copy builds with GitHub out of reach or the repository private. Remote packages set `firmware_from` to their
  `ref`.
- Each release also carries `Action-LSC-Smart-Connect-Firmware.zip`: the firmware folder (using its own
  components, no GitHub needed to build) and the example device files, to unpack into the ESPHome folder.
- `install.sh` for the Terminal app of Home Assistant: installs and updates the firmware folder, lists the
  devices and writes a device file from an article number.
- 970743 and 970752 are LSC model numbers from the label, the files are named after the article numbers
  3004154 (Mood Light) and 3000342 (LED Light Strip) now.
