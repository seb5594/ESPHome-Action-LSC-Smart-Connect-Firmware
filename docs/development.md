# How the project is built

## Layout

The repository is the documentation, the tests and the scripts around one folder that ESPHome needs: the firmware.
Paths on this page are inside that folder unless they start at the root of the repository.

```
Action LSC Smart Connect Firmware/   what goes into the ESPHome folder (install.sh, release archive)
├── device.yaml          the device finder: article number or name in, device file out (generated)
├── devices/             one file per article number, a folder per kind
├── lib/
│   ├── device.yaml      the one include of every device file: picks board and kind (device_chip, device_type)
│   ├── boards/          one file per chip, pulls in core/
│   ├── core/            every device: identity, network, web page, diagnostics, language
│   ├── features/        shared by several kinds: auto-off timer, power-on behaviour, Tuya MCU hub, release builds
│   ├── light/           lights (below)
│   ├── socket/          plugs and power strips
│   ├── siren/           sirens
│   ├── heater/          heaters with a Tuya MCU
│   ├── custom_firmware/ the Action Smart-Home Custom Firmware, its device list (candidates.yaml, generated)
│   ├── universal/       runs a device with the pins of its Tuya configuration, part of the custom firmware
│   ├── dump/            the dump firmware and the pin test
│   └── translations/    the texts, one file per language
├── components/          the project's own ESPHome components (below)
└── tools/               version counter, GPIO probe, tools for flash dumps and the product database
docs/                    documentation; catalog.yaml and products/ are data written by hand
examples/                device files to copy, a dashboard card
scripts/                 generator of the overviews, checks, publishing
tests/                   tests of scripts and components, the C++ parts run on the computer
install.sh               installer for the Terminal app of Home Assistant
```

<details>
  <summary>lib/light/ in detail</summary>

```
lib/light/
├── addressable/   led_strip.yaml, the type for addressable strips, and its drivers/
├── pwm/           rgb.yaml, rgbw.yaml, rgbww.yaml, cwww.yaml and their outputs/
├── bp5758d/       lights with a BP5758D LED driver
├── tuya_mcu/      lights run by a Tuya MCU: handshake, work modes, a file per datapoint, effects/
├── sync/          receiver.yaml, protocols/ (E1.31, WLED, HDMI Sync Box), show/ (strip or PWM outputs)
├── tv_backlight/  the picture of the HDMI Sync Box, the LED layout around a TV, the zones it sends
├── shared/        what every light type uses
├── effects/       app_scenes/ (the scenes of the LSC app), native/ (ESPHome's own), music, ambient
└── hardware/      optional parts: buttons, IR receiver, microphone, power supply
```

</details>

## Components

Each one has a page next to its code.

| Component | What it does |
|---|---|
| [rgb_cct_strip](../Action%20LSC%20Smart%20Connect%20Firmware/components/rgb_cct_strip/rgb_cct_strip.md) | One light for a strip with RGB and white LEDs |
| [uart_led_strip](../Action%20LSC%20Smart%20Connect%20Firmware/components/uart_led_strip/uart_led_strip.md) | LED strip on the TX pin of a Beken UART (HDMI Sync Box) |
| [ln882h_spi_led_strip](../Action%20LSC%20Smart%20Connect%20Firmware/components/ln882h_spi_led_strip/ln882h_spi_led_strip.md) | LED strip on the SPI of an LN882H |
| [hdmi_screen_receiver](../Action%20LSC%20Smart%20Connect%20Firmware/components/hdmi_screen_receiver/hdmi_screen_receiver.md) | The picture of the TV inside the HDMI Sync Box |
| `tv_zone_receiver` | The zones of an HDMI Sync Box, for lights next to the TV ([TV sync](tv_sync.md)) |
| [light_group](../Action%20LSC%20Smart%20Connect%20Firmware/components/light_group/light_group.md) | Several devices as one light |
| [localization](../Action%20LSC%20Smart%20Connect%20Firmware/components/localization/localization.md) | The entity names in the chosen language |
| [device_detect](../Action%20LSC%20Smart%20Connect%20Firmware/components/device_detect/device_detect.md) | Finds out which device the custom firmware runs on |
| [tuya_profile](../Action%20LSC%20Smart%20Connect%20Firmware/components/tuya_profile/tuya_profile.md) | Reads the Tuya configuration, the universal firmware |
| [release_update](../Action%20LSC%20Smart%20Connect%20Firmware/components/release_update/release_update.md) | Installs firmware from a release, on LibreTiny chips |
| `sub_device_relation` | Lets an ESPHome before 2026.11.0 read device files with sub-devices |
| [flash_dump](../Action%20LSC%20Smart%20Connect%20Firmware/components/flash_dump/flash_dump.md) | Serves the flash over the web page (dump firmware) |

## Conventions

- A file name does not repeat its folder (`pwm/settings.yaml`). Files that would share a prefix get a folder of their own
  (`effects/app_scenes/white.yaml`). Device files are named after the article number.
- Substitutions default to what most devices need, a device file only sets what is different.
- Every file that uses a substitution in an `!include` path also defines its default itself, because ESPHome resolves
  include paths before it has seen the substitutions of sibling packages.
- Optional parts are included when their pin (or datapoint) is set, otherwise `lib/features/none.yaml`, an empty file
  that only exists so the `!include` has something to point at.
- Things that repeat per socket, scene or target are templates included with `vars:`. Scripts that work on "all of
  something" start empty and every part adds its own step with `!extend`.
- YAML first. A lambda is for what YAML cannot say (pixel patterns, packet parsing, the effect memory), an own component
  for what no component of ESPHome does.
- Substitutions that a device may override are no YAML lists: ESPHome joins those across packages instead of replacing
  them (`device_led_color_correct: 100% 75% 75%` is split where it is used).
- A comment gets an empty line in front of it.

## Checks

Install ESPHome and the tools for the tests once, in a virtual environment. A C++ compiler (`g++`) has to be there too:

```bash
pip install esphome -r .github/dev/requirements-dev.txt
```

| Command | Checks |
|---|---|
| `python -m pytest` | scripts, device files, translations, and the C++ parts that run without hardware: detection, Tuya storage, OTA install, light groups, picture mapping |
| `python -m unittest tests.test_tuya_mcu_light` | part of the above, takes a minute: the light behind a Tuya MCU, built for the computer and connected to a simulated MCU ([more](tuya_mcu.md#trying-it-without-the-lamp)) |
| `python scripts/devices.py docs --check` | that the generated files match the device files |
| `python "Action LSC Smart Connect Firmware/tools/product_database.py" build --check` | the same for the product database |
| `python scripts/validate.py` | that ESPHome accepts every device, the custom firmware, the dump firmware and the pin test |
| `python scripts/validate.py 3207958` | the same for one device |
| `python scripts/build_firmware.py build "starter bk7238"` | that a firmware compiles; the files of a release go to `dist/` |

On GitHub [ci.yml](../.github/workflows/ci.yml) runs all of it on every push and once a week, with the newest ESPHome, with
the oldest one `min_version` promises and with a beta when there is one. When `components/` or `lib/` changed it also
compiles one device per kind (`COMPILE` in `scripts/validate.py`); weekly and by hand always. Its steps are shared with my
other projects, what is special about this one is in [firmware.json](../.github/firmware.json). Pull requests from forks get
the same checks from [validate.yml](../.github/workflows/validate.yml), and
[.gitea/workflows/validate.yml](../.gitea/workflows/validate.yml) does it on Gitea. Changes that only touch text start
nothing.

After a change of a device file or of `docs/catalog.yaml` run `python scripts/devices.py docs` and commit what it writes.

## Adding a language

Copy `lib/translations/en.yaml` to `lib/translations/<code>.yaml`, translate every `lang_key_*` text and set
`lang_key_language_name` to the name of the language in that language. Placeholders such as `{device}` stay as they are.
`python -m pytest tests/test_localization.py` finds what is missing. The language shows up in "Firmware Language" by itself,
and a firmware only carries the translations of the names it has.

## Version numbers

`firmware_version_base` in `lib/core/firmware.yaml` is the number all devices share. The full version is that plus the
`device_firmware_build` of the device (`2.0.0.3`). If you build firmware yourself and want every build to get its own
number, add `tools/auto_version_bump.yaml` to your device file: it counts `firmware_version_base` up after each successful
build ([example](../examples/example-build-with-version-bump.yaml)). The same by hand, before a release:

```bash
python "Action LSC Smart Connect Firmware/tools/bump_firmware_version.py" --part minor
```

## Releases

What the workflows build goes to two places. A new version of the custom firmware then doesn't rebuild every device, and a
device can be updated on its own.

| Where | Holds | Built by |
|---|---|---|
| Releases `v*` of this repository | Custom firmware and dump firmware for every chip, `Action-LSC-Smart-Connect-Firmware.zip` | `release.yml`, on a tag |
| Release `dump-firmware` of this repository | The newest dump firmware | `dump.yml`, when it changes |
| Release `manifests` of this repository | The newest manifest of every custom firmware build, read by its update check | `release.yml` |
| [Collection](https://gitea.seb5594.xyz/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection) | One release per device with its newest firmware, `manifest.json` with all devices | `devices.yml` |

**A version.** Push a tag `v*`, or start [release.yml](../.gitea/workflows/release.yml) by hand with a tag like `v2.0.1`.
`python scripts/devices.py matrix --starters` prints what it builds.

**A version on GitHub.** No tag needed: [ci.yml](../.github/workflows/ci.yml) publishes it as soon as `main` has a new
`firmware_version_base` and every check is through. The text comes from the section of the version in `CHANGELOG.md`, the
files from `scripts/build_firmware.py`. They are the same as on Gitea, except that this custom firmware looks for updates on
GitHub, and its manifests are part of the release.

**The devices.** [devices.yml](../.gitea/workflows/devices.yml) builds devices with `lib/features/prebuilt_firmware.yaml` and
publishes them with `scripts/publish_collection.py`. A device that is built replaces its files, the others stay, also when
one of the builds fails.

- **On a push:** the devices whose file is in the push. Don't push while a long run is going, Gitea may cancel its jobs.
- **By hand, "missing"** (the default): devices the Collection doesn't have yet, the first ten. Start it again for the next.
- **By hand, "all" or build names** (`3207958,2578685-wb2s`): builds those again, for example after a change in `lib/` or
  `components/`, which rebuilds no device by itself.

It needs the secret `COLLECTION_TOKEN`, an access token that may write to the Collection. Only firmware files and the
manifest go there.

<details>
  <summary>Names, manifest, build folder</summary>

**Names.** Custom firmware: `action-lsc-smart-custom-firmware-<chip>`. A device:
`<chip>-<build>-action-<product name>-esphome-firmware-<version>-by-seb5594`, in the release with the tag
`<build>-<product name>` (`product_slug` and `DEVICE_FILE` in `scripts/devices.py`).

**manifest.json.** One line per device:
`{"releases": ".../releases", "devices": {"<build>": {"name", "version", "chip", "tag", "file", "md5"}}}`. The file of a
device is `<releases>/download/<tag>/<file>`. The custom firmware reads it with `.../manifest.json#<build>`: the part after `#`
picks the device, and only that entry is kept while the rest streams through.

**Files.** `scripts/collect_firmware.py` turns a build folder into the files of a release
([which file is for what](flashing.md#which-file-is-for-what)) and writes the manifest. The image for `0x11000` is the
`.rbl` of LibreTiny; its `.crc` twin is encrypted and not for flashing. `scripts/publish_release.sh` attaches a folder to a
release of this repository.

**Downloads.** `stats.yml` counts them (`scripts/download_stats.py`) and keeps the numbers of files that were replaced.

**The runner.** The Gitea workflows run on an Alpine host without Docker. `.gitea/actions/setup` installs Python and the
tools with `apk` and keeps a virtual environment per set of packages. The ARM toolchain of PlatformIO is built for glibc,
Alpine has musl: `patch-toolchain.sh` stubs the few functions it lacks, `compile.sh` runs it when a build fails on the
toolchain.

</details>
