# How the project is built

## Layout

The repository holds the documentation around one folder that ESPHome needs: the firmware. Paths in the
documentation are inside that folder unless they start at the repository root.

```
Action LSC Smart Connect Firmware/   what goes into the ESPHome folder (install.sh, release archive)
├── device.yaml     the device finder: article number or name in, device file out (generated)
├── devices/        one file per article number ("3224757 - Ceiling Skyscape Light.yaml"), a folder per kind
├── lib/
│   ├── boards/     one file per chip, pulls in core/
│   ├── core/       shared by every device: firmware identity, network, diagnostics, language selection
│   ├── features/   used by several kinds of device: auto-off timer, power-on behaviour, Tuya MCU hub,
│   │               the release builds (prebuilt_firmware.yaml)
│   ├── light/      everything about lights (below)
│   ├── socket/     plugs and power strips
│   ├── starter/    the starter firmware per chip and its device list (candidates.yaml, generated)
│   ├── universal/  the universal firmware: slots the Tuya configuration fills (part of the starter)
│   ├── siren/      sirens
│   └── translations/  the texts, one file per language
├── components/     the project's own ESPHome components: rgb_cct_strip, uart_led_strip,
│                   release_update, device_detect, tuya_profile
└── tools/          the version counter, a GPIO probe for unknown boards, tuya_profile.py (the Tuya
                    configuration of a flash dump, a device file from it)
docs/               this documentation, catalog.yaml (device facts for the overview)
examples/           device files to copy, a dashboard card
scripts/            devices.py: device overview, list of release builds, device lists of the starter
                    and of the flasher website (docs/devices.json)
tests/              tests of the scripts and of the device detection (C++)
install.sh          installer for the Terminal app of Home Assistant
```

<details>
  <summary>lib/light/ in detail</summary>

```
lib/light/
├── addressable/   led_strip.yaml, the type for addressable strips, drivers/ (SPI, SPI with white LEDs, UART),
│                  power_limit.yaml
├── pwm/           rgb.yaml, rgbw.yaml, rgbww.yaml, cwww.yaml, their outputs/ and settings.yaml
├── tuya_mcu/      light.yaml, handshake.yaml, work modes, datapoints/ (one file per datapoint), effects/
├── sync/          receiver.yaml, protocols/ (E1.31, WLED, HDMI Sync Box), show/ (strip or PWM outputs)
├── tv_backlight/  LED layout around a TV and the colour zones the HDMI Sync Box sends
├── shared/        what every light type uses: base.yaml, body.yaml, optional_hardware.yaml
├── effects/       app_scenes/ (the scenes of the LSC app), native/ (ESPHome's own), music.yaml, ambient.yaml
└── hardware/      optional parts: buttons/, IR receiver, microphone, power supply
```

</details>

## Conventions

- A file name does not repeat its folder (`pwm/settings.yaml`), files that would share a prefix get a folder
  of their own (`effects/app_scenes/white.yaml`). Device files are named after the article number.
- Substitutions have the value most devices need as default, a device file only sets what is different.
- Every file that uses a substitution in an `!include` path also defines its default itself, because
  ESPHome resolves include paths before it has seen the substitutions of sibling packages.
- Optional parts are included when their pin (or datapoint) is set, otherwise `lib/features/none.yaml`, an
  empty file that only exists so the `!include` has something to point at.
- Things that repeat per socket, scene or target are templates included with `vars:`. Scripts that work on
  "all of something" start empty and every part adds its own step with `!extend`.
- YAML first: a lambda is the last resort, for what YAML cannot say (pixel patterns, packet parsing, the
  effect memory of the lights, ...). The two own components exist because no ESPHome driver does their job.
- Substitutions that a device may override are no YAML lists: ESPHome joins those across packages instead
  of replacing them (`device_led_color_correct: 100% 75% 75%` is split where it is used).
- A comment gets an empty line in front of it.

## Version numbers

`firmware_version_base` in `lib/core/firmware.yaml` is the number all devices share, the full version is that
plus the `device_firmware_build` of the device (`2.0.0.3`). If you build firmware yourself and want every
build to get its own number, add `tools/auto_version_bump.yaml` to your device file. After each successful
build it counts `firmware_version_base` up by one (`2.0.0` -> `2.0.1`), see the comments in that file.

The same script works on the command line, e.g. before a release:

```
python "Action LSC Smart Connect Firmware/tools/bump_firmware_version.py" --part minor
```

## Releases

A tag `v*` starts [.github/workflows/release.yml](../.github/workflows/release.yml) (or start it by hand under
Actions with a tag like `v2.0.1`: it creates the tag on that commit): it packs the firmware folder and the
examples into `Action-LSC-Smart-Connect-Firmware.zip` (the components switched to the local folder), builds every
finished device in every variant and language with `lib/features/prebuilt_firmware.yaml`, the starter of every
chip with `lib/starter/starter.yaml`, and attaches all of it to the release.
`python scripts/devices.py matrix --with-starters` prints the list it builds. The flasher website
([Action-LSC-Smart-Flasher-Website](https://github.com/seb5594/Action-LSC-Smart-Flasher-Website)) picks a new
release up by itself and carries its serial images.

## Checks

[.github/workflows/validate.yml](../.github/workflows/validate.yml) runs on every push:

- the tests of the scripts and of the device detection, that the generated files match the device files
  (`python scripts/devices.py docs --check`), shellcheck on install.sh,
- `esphome config` for the starter of every chip in both languages,
- `esphome config` for every device in English and German, with the newest ESPHome and with the oldest one
  that `min_version` promises,
- a full build of one device per kind.
