# How the project is built

## Layout

The repository holds the documentation around one folder that ESPHome needs: the firmware. Paths in the
documentation are inside that folder unless they start at the repository root.

```
Action LSC Smart Connect Firmware/   what goes into the ESPHome folder (install.sh, release archive)
├── device.yaml     the device finder: article number or name in, device file out (generated)
├── devices/        one file per article number ("3224757 - Ceiling Skyscape Light.yaml"), a folder per kind
├── lib/
│   ├── device.yaml the one include of every device file: board and kind, picked by device_chip / device_type
│   ├── boards/     one file per chip, pulls in core/
│   ├── core/       shared by every device: firmware identity, network, diagnostics, language selection
│   ├── features/   used by several kinds of device: auto-off timer, power-on behaviour, Tuya MCU hub,
│   │               the release builds (prebuilt_firmware.yaml)
│   ├── light/      everything about lights (below)
│   ├── socket/     plugs and power strips
│   ├── siren/      sirens
│   ├── heater/     heaters with a Tuya MCU
│   ├── custom_firmware/  the Action Smart-Home Custom Firmware per chip, its device detection and device list
│   │               (candidates.yaml, generated)
│   ├── universal/  the universal firmware: slots the Tuya configuration fills (part of the custom firmware)
│   ├── dump/       the dump firmware: reads the Tuya configuration of any Tuya device, nothing else
│   └── translations/  the texts, one file per language
├── components/     the project's own ESPHome components: rgb_cct_strip, uart_led_strip,
│                   release_update, device_detect, tuya_profile, light_group
└── tools/          the version counter, a GPIO probe for unknown boards, tuya_profile.py (the Tuya
                    configuration of a flash dump, a device file from it)
docs/               this documentation, catalog.yaml (device facts for the overview)
examples/           device files to copy, a dashboard card
scripts/            devices.py: device overview, list of release builds, device lists of the Action Smart-Home Custom Firmware
                    and of the flasher website (docs/devices.json)
tests/              tests of the scripts, the device detection, the Tuya storage and the OTA install (C++ on the host)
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

Two places hold what the workflows build, so that a new version of the Action Smart-Home Custom Firmware does not rebuild the devices and
the public part stays free of the source:

| Where | Holds | Built by |
|---|---|---|
| release `v*` (a version) of this repository | the Action Smart-Home Custom Firmware of every chip, `Action-LSC-Smart-Connect-Firmware.zip`, nothing else (the manifests of the builds of the custom firmware are in the release `manifests`) | `release.yml`, on a tag |
| the public repository [Collection](https://gitea.seb5594.xyz/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection) | one release (tag `<article>-<product name>`) per device with its latest firmware, and `manifest.json` with all devices | `devices.yml` |

**A version.** A tag `v*` starts [.gitea/workflows/release.yml](../.gitea/workflows/release.yml) (or start it by hand
under Actions with a tag like `v2.0.1`: it creates the tag on that commit). It packs the firmware folder and the
examples into `Action-LSC-Smart-Connect-Firmware.zip` (the components switched to the local folder), builds the
the Action Smart-Home Custom Firmware of every chip with `lib/custom_firmware/custom_firmware.yaml` and attaches it to the release. That is four builds, not
hundreds. `python scripts/devices.py matrix --starters` prints the list.

**The devices.** [.gitea/workflows/devices.yml](../.gitea/workflows/devices.yml) builds the firmware of devices
with `lib/features/prebuilt_firmware.yaml` and publishes it in the Collection with `scripts/publish_collection.py`:
a release per device (created when missing, its older files removed) and the entry of the device in `manifest.json`
(one commit per run). Only the firmware files and that manifest go there, never the source; the workflow needs the
secret `COLLECTION_TOKEN`, an access token with write access to that repository. A device that is built replaces its
files, the others stay. The publish job also runs when single devices failed, so the others are not lost.

- by hand, **missing** (the default): every device that `manifest.json` does not hold yet. A new device file is
  found this way, and the base firmware of all devices comes up bit by bit: the run takes the first *limit*
  devices (10 by default, 0 for all of them), start it again for the next ones;
- by hand, **all**, or **build names** (`3207958,2578685-wb2s`): builds those again, e.g. after a change in
  `lib/` or `components/`, which rebuilds no device by itself;
- on a push: only the devices whose file is in the push. (Don't push while a long run is going: Gitea may
  cancel jobs of it.)

`python scripts/devices.py matrix --devices missing --existing names.txt --limit 10`, `--devices all`,
`--devices 3207958` and `--changed <commit>` print those lists (`names.txt`: the keys of `devices` in `manifest.json`).

**manifest.json.** `{"releases": ".../releases", "devices": {"<build>": {"name", "version", "chip", "tag", "file",
"md5"}}}`, one line per device. The firmware of a device is `<releases>/download/<tag>/<file>`. The update entity
and the Action Smart-Home Custom Firmware read it with `…/manifest.json#<build>` (`components/release_update`), the part after `#` picks the
device; the file is read whole (up to 32 KiB, about 40 devices take 9 KiB) and only that entry is kept.

**The names.** Action Smart-Home Custom Firmware: `action-lsc-smart-custom-firmware-<chip>`. A device: `<chip>-<build>-action-<product
name>-esphome-firmware-<version>-by-seb5594` (`product_slug` and `DEVICE_FILE` in `scripts/devices.py`); a
release holds the files of the latest version of its device only. The tag is `<build>-<product name>`.

**The files.** `scripts/collect_firmware.py` turns the build folder into the files of a release (names and
formats are in the README, "Which file is for what") and writes the manifest. `scripts/publish_release.sh` attaches
a folder to a release of this repository (the builds of the custom firmware), `scripts/publish_collection.py` publishes devices in the
Collection. They have tests (`tests/test_collect_firmware.py`, `tests/test_publish_collection.py`). The image for flashing at `0x11000` is the `.rbl` of LibreTiny; its `.crc`
twin is encrypted and not for flashing (LibreTiny, "Firmware output files").

**The Gitea runner.** The workflows expect a runner like the one of the Home Assistant add-on: Alpine Linux, the
host as the executor, no Docker. `.gitea/actions/setup` installs Python and the tools with `apk` and keeps one
virtual environment per set of packages on the runner. The ARM toolchain of PlatformIO is built for glibc, the
runner has musl: `.gitea/actions/setup/patch-toolchain.sh` stubs the few glibc functions it lacks, and
`compile.sh` runs it when a build fails on the toolchain. Builds run one after the other (`max-parallel: 1`),
and `validate.yml` only compiles when `components/` or `lib/` changed.

All languages are in each binary, see `components/localization`. The flasher website
([Action-LSC-Smart-Flasher-Website](https://github.com/seb5594/Action-LSC-Smart-Flasher-Website)) picks a new
release up by itself and carries its serial images.

## Checks

[.gitea/workflows/validate.yml](../.gitea/workflows/validate.yml) (and the same for GitHub in
[.github/workflows/validate.yml](../.github/workflows/validate.yml)) runs on every push (not for tags and not for
changes that only touch text; a newer push replaces a run that is still going):

- the tests of the scripts and of the device detection, that the generated files match the device files
  (`python scripts/devices.py docs --check`), shellcheck on install.sh,
- `esphome config` for the Action Smart-Home Custom Firmware of every chip,
- `esphome config` for every device, with the newest ESPHome and with the oldest one that `min_version`
  promises,
- a full build of one device per kind, only when `components/` or `lib/` changed (by hand, weekly and for pull
  requests always).
