# Changelog

## Unreleased

### Project

- GitHub checks the project with the workflows my other projects use, and publishes a new version by itself. Every release
  there has the custom firmware and the dump firmware of every chip, the archive for the ESPHome folder and checksums.
- `python scripts/build_firmware.py` builds the files of a release on your own computer.

## 2.1.0 - 2027-01-01

**In short:** builds with every ESPHome from 2026.8 to 2026.12, light groups without YAML, 13 more languages, the
picture of the TV on the HDMI Sync Box, two new devices, and a firmware update that survives a bad connection.

### Before you update

- **The firmware of a device no longer looks for updates.** The entity "Firmware" and the button "Change Device" are only
  in the Action Smart-Home Custom Firmware. The check could hold the device for seconds when the server was not reachable, and a
  Tuya MCU does not forgive that (Ceiling Skyscape Light: "Initialization failed at init_state 0"). New versions go onto
  the device through its web page or from ESPHome.
- **The Dynamic firmware is called Action Smart-Home Custom Firmware now**, hostname `action-smart-home`, hotspot
  `action-smart-home-fallback`. Its files keep their names. The dump firmware is `tuya-dump-firmware-<chip>`, hostname
  `tuya-dump`.
- **The project lives on `gitea.seb5594.xyz`.** A device with an older Dynamic firmware still asks the old address and needs
  this version once by cable or upload.
- **Folders:** `lib/starter/` is `lib/custom_firmware/`, the dump firmware moved to `lib/dump/`. Only matters if you include
  files of `lib/` directly.

### Devices

- **New: Aurora Desk Lamp (3225182).** Projection, head and base are three lights with an auto-off timer each, plus a
  switch for all of them. The Aurora effect and the colour fades of the original are there, both keys work (a touch is
  noticed within a second, the key chip looks once per second). The IR receiver on P23 writes the codes of a remote into
  the log. No music mode, the lamp has no microphone we could find.
- **New: HDMI Sync Box, second generation (3225765).** Pins and drivers read from its original firmware. Not tried yet.
- **Neon LED Strip (3200654.1)** is a regular device: colour zones through an SPI driver of its own (`ln882h_spi_led_strip`), the
  white channel through a LibreTiny fork with PWM for the LN882H. Not tried yet.
- **Convector Heater 2000 W (3207853)** is a regular device. Not tried yet, chip and datapoints are assumed from the IR Panel
  Heater.
- **HDMI Sync Box (3017060): the picture of the TV on the strip**, with the settings of the Tuya app and the colours of the
  original. With "Wall Washer Sync" lights next to the TV show the part of the picture beside them. The picture is not
  tried on a real box yet.
- Battletron Desk LED Strip (3206528): pins and LEDs confirmed by its original configuration.
- Power Strip (3211131): the WiFi LED was inverted, and the strip switches off above 17 A like the original.
- Smart Plug (3202087.1): variant 2 is the default, current factor and the 18 A limit of the original. 3202087.2 has the
  same limit.

### New

- **Light groups without YAML.** The same name with a number in "Light Group" on several devices, and device 1 has a light
  for all of them ([light_group](Action%20LSC%20Smart%20Connect%20Firmware/components/light_group/light_group.md)).
- **13 more languages**, the ones of the countries Action sells in. A firmware only carries the texts it needs.
- **The dump firmware can hand out the flash** over its web page, after "Allow Flash Download" and for 10 minutes. It also
  writes a first device file or ESPHome configuration by itself, like `tools/tuya_profile.py`.
- **Datapoints for devices that were never paired:** `tools/tuya_profile.py --schema` asks the schema service of the LibreTiny
  project. Known schemas are part of the project and of the firmware.
- **Pin test** (`lib/dump/pin_test.yaml`) to find the pins of an unknown BK7238 device.
- Firmware updates are tried three times and only applied when size, format and MD5 are right. The running firmware stays
  until then.
- With `debug: true` the custom firmware and the update log every step, and why a device was ruled out.

### Fixed

- **ESPHome 2026.11 and 2026.12.** The Neon LED Strip and the Aurora Desk Lamp were refused by ESPHome, both HDMI Sync
  Boxes, the strips with a driver of this project and everything with translated names did not compile any more. All
  devices build with 2026.8.0 up to 2026.12.2, the Aurora with its sub-devices included.
- **Ceiling Skyscape Light: went dark again at the first switch-on** while Home Assistant showed "on" (build 11). What was
  found, all of it played through with a simulated MCU because nobody knows its firmware:
  - 0.6 s after every switch-on the brightness was sent once more, in colour mode as well. That datapoint is the
    brightness of the white LEDs, and those are off while a colour shows. Now the light itself is repeated, nothing else.
  - The colour scenes, and with them the rainbow a new light starts with, are sent in the work mode "Sky" again, as
    measured. The mode "Scene" was only read from the schema.
  - The power goes out first, everything else after it. A lamp that did not come on, or went off again within two
    seconds, is switched on once more, also after a restart of the MCU while a scene runs.
  - **The power key of the remote reaches Home Assistant.** Before, it still showed "on" for a lamp that was switched off on
    the remote, and the first press there did nothing. "Last state" after a power cut counts the remote now, too.
  - After a power cut the light gets its state within about 2 s, not after up to 8.
- **Light groups:** a lost packet left one lamp behind, and after a restart of device 1 the others could ignore it for a long
  time. Commands are sent twice now, and a restarted device is heard at once.
- **Firmware update:** the list of all devices is read as a stream and can grow as it likes, 32 kB were the limit before. Servers
  on another port than 443 get a correct request, and the watchdog no longer bites during a slow download.
- **Device detection:** noise on the line can't block the search for a Tuya MCU any more, nor can an MCU that repeats a reading
  every second.
- **Universal firmware:** LED strips work with ESPHome 2026.12, which fixes the number of LEDs at build time. Relays and buttons
  keep the order of their numbers with ten or more of them.
- Scene effects of strips no longer get jerky and freeze after running for days.
- The pin test firmware was refused by ESPHome (UART on a pin that has none).
- `tools/tuya_profile.py` and the dump firmware write selects and LED strips the way current ESPHome reads them.
- `install.sh` puts the new firmware next to the old one first and swaps then: a broken download or a full disk leaves the
  old one in place. It refuses device names ESPHome can't use.
- Publishing: a release keeps its files when there is nothing new to put in.
- `docs/catalog.yaml`: three names were cut off at a comma.

### Project

- **New documentation:** README in English and German, [Flashing](docs/flashing.md), and a
  [development guide](docs/development.md) with all components and checks. The long device lists are in
  [docs/devices.md](docs/devices.md).
- **`python scripts/validate.py`** checks every device, the custom firmware, the dump firmware and the pin test with the
  installed ESPHome. Both workflows use it, a new device file is picked up by itself.
- Device files are data: `device_chip`, `device_type`, pins. Everything else comes through `lib/device.yaml`, with the same result
  as before.
- An issue form for reports about devices.
- More tests for what runs without hardware: update, light groups, MCU answers, strip memory, publishing, the links
  between these pages.
- The Tuya storage is read about five times faster at the start.
- Siren sounds are made of two building blocks (`siren_beeps`, `siren_sweep`), same timing.
- [Roadmap](docs/roadmap.md): could one firmware per chip be every device? Measured: yes for 44 of 54.

## 2.0.3 - 2026-10-28

- **The public Collection gets an order: chip first, article number second, spoilers per device.** `scripts/collection_readme.py` writes README.md, README.de.md and one page per chip (`bk7231n/README.md`, ...) from `manifest.json`: the table starts with the article number and has Released and Sold until, every device is a spoiler with its files by format and the tool that fits. The files stay attachments of their releases, so every download is still counted (`download_stats.py`); `publish_collection.py` rewrites the pages after every publish. README of this repository: the article number is the first column, with Released and Sold until (catalog dates, otherwise estimates marked `~`, method in `scripts/devices.py`).
- **More first-hand backups (OpenBeken project) and the classes of the key sets.** Twelve further backups in `docs/products/dumps.yaml` (4-socket strip, plugs 3202087 in two configuration revisions and the BK7231T plug 3202088, a single-colour WBLC5 bulb, XXL LED Strip first and second version, a 60-LED strip, lights with the standard and extended datapoint sets, devices with factory data only); duplicates count as evidence. Findings in `docs/device_detection.md`: the product key is a firmware family, not an article; the sub-MCU of type 100 is the version of the configuration; `fac_pin` identifies a batch. `tools/user_param_keys.py classify` / `classes` give the device class of a key set (light with PWM / two-wire / SPI driver, switch with relay count and energy meter, sensor). Fix: the XXL LED Strip second version (3202086.2) has cold white on P6 and warm white on P24, as the Tuya configuration says (the file had them swapped).
- **Panel Lights corrected, Wall Washer and Smart LED Strip Kit from confirmed backups.** Panel Lights (3216802): the LEDs are plain RGB ICs, not RGBW (the four bytes per pixel shifted the colours along the chain); the cold white is a PWM channel of its own on P24, now a second light "White" (`lib/light/addressable/white_channel.yaml`). Wall Washer Light (3225769): now 18 LEDs as the backup says (`LedNum` 18), the Elektroda source is gone, seb5594 is the author. Smart LED Strip Kit (Action 3225770, "Smart LED-Streifen"): finished from the backup (120 LEDs, supply P22, key P21, IR P9, microphone P20, colour order read as GRB), EXPERIMENTAL, no longer incomplete. All three compile.
- **Database of the Action products and a richer reading of the Tuya storage.** `docs/products/dumps.yaml` holds the first-hand backups (confirmed: Skyscape, Frameless Ceiling Light, both HDMI Sync Boxes, Wall Washer, Light Bar, Mousepad XXL, Monitor Strip, Power Strip, Panel Lights, Neon Strip, the 4-strip Smart LED Strip Kit and one unidentified T1 light) without any secrets; `docs/products/cloudcutter.yaml` the Action entries of the Cloudcutter database (probable). `tools/product_database.py build` merges them with the device files into `docs/products.yaml` and the lexicon `docs/products.md`, and writes `docs/user_param_keys.md` from the key table. The key table has a new level `guess` (best reading, not checked) and covers every key of all dumps. The Tuya storage reader now also logs the Tuya base / protocol versions, sub-MCU versions, the chip family (`em_sys_env`), countries, the original hotspot, the pairing mode, the factory product (`fac_pin`, not the product key) and the names of all storage keys; a schema without device info is found by its shape. The Dynamic firmware opens its hotspot after 10 seconds without a connection (`starter_ap_timeout`). README: chronology of all devices by article number with release, end of sale and the time the product page was online (`tools/availability.py`); `docs/binaries_layout.md` proposes the layout of the public binaries.
- **Lookup table of the `user_param_key` keys for the device detection** (`lib/starter/user_param_keys.yaml`, `tools/user_param_keys.py`, `docs/device_detection.md`): 57 keys and 38 key families with meaning, kind, use in detection and how sure it is (sure / likely / unknown), checked against the 528 configurations of the Cloudcutter database (all 39 Action devices covered). Findings: `category` = `cmod`, `dmod` = LED driver, the module name does not decide the chip, identical hardware under several article numbers.
- **Dump firmware: button "Log WiFi Credentials" (for tests), formatted `user_param_key` in the log, no more text sensor.** The button puts SSID and password of the network the original firmware was set up for into the log in plain text, on that press only (do not share that log). The `user_param_key` is logged one entry per line, indented by nesting. The text sensor with the `user_param_key` is gone from the dump firmware (the log has all of it).
- **The IR Panel Heater runs on its original Realtek module.** The Tuya WBR3 is a Realtek RTL8720CF (AmebaZ2), not an ESP8266: the ESP8266 in the Tasmota template is the replacement module of that project. New board file `lib/boards/rtl8720cf.yaml` (LibreTiny board `wbr3`, Tuya flash layout); the heater file uses it and compiles. The UART pins of the MCU (PA14 / PA13) are not verified, the alternative PA11 / PA12 is in the file. Flashing a WBR3 over the serial port needs the strapping pad PA00 on the bottom of the module. RTL8720CF devices are not release builds yet.
- **LSC Smart Connect Convector Heater 2000 W (Action 3207853, new in 2026): a file to find its datapoints.** Chip and datapoints are unknown, the file (unfinished, `debug: true`) assumes the numbers of the IR Panel Heater, so the log of the MCU's datapoint list tells what the heater really has. The IR Panel Heater file now says plainly that its original module is not settled (blakadder: WBR3 which was swapped for an ESP8266; the Cloudcutter database: WBR3 is a Realtek RTL8720CF; nothing found for a Beken chip).
- **New device type: heaters with a Tuya MCU, and the first one: LSC Smart Connect IR Panel Heater 500 W (old model).** `lib/heater/tuya_mcu_heater.yaml` gives a climate entity (power, target and room temperature), the heating mode (day, eco, P1, P2, P3, Fr), eco switch, child lock, display dimming, the timer in steps of one hour and diagnostic sensors for the unclear datapoints. EXPERIMENTAL, not tested: the datapoints are from the Tasmota template of [blakadder](https://templates.blakadder.com/lsc_smart_connect_0742978017955.html), the types of some of them are not documented there and are handled as noted in the device file. The heater was sold with a Tuya WBR3 module that has to be replaced by an ESP8266 module first (as the template says), the file is for that module. The 2000 W convector heater (3012731) is in the list of devices without a file: no datapoint list exists that we could find. ESP8266 devices are not part of the release builds (the pipeline collects LibreTiny firmware).
- **13 more Action devices from the Tuya Cloudcutter database, all EXPERIMENTAL and not tested with this project:** 2578539 (BP5758D), 3000267, 3000273, 3001686, 3001700, 3001702, 3003366 (the light, not the motion sensor), 3004919 (version 2.9.6), 3005364, 3005457, 3006767, 3008407 and 3009188. Made with `tools/cloudcutter_profile.py` from the pins of the original firmware; the status is "not tested yet" (○) and the files say where the pins are from. Entries whose LED driver, relay type or category this project has no type for were left out on purpose. `tools/cloudcutter_profile.py` now groups the entries of one article: the same pins are one device, other pins are numbered .1, .2.
- **Skyscape: colour cycles (Soft, Colorful, Gorgeous, Rainbow Fade) and a "Restart Reason" sensor.** ESPHome steps through the colours slowly, without fades (every step is a serial command to the MCU); the colour-pick hook leaves them alone. The diagnosis sensor says why the device restarted, to find out what the Skyscape does after an effect.
- **Photos of the boxes in the device overview** (README, docs/devices.md, devices.json): `image` in docs/catalog.yaml names a photo of the Tuya Cloudcutter database, hotlinked, packaging only.
- **`tools/cloudcutter_profile.py`: a device file from an entry of the Tuya Cloudcutter database.** Takes the JSON of a device (or a firmware profile, or a bare configuration) and writes a device file in the style of this project: board from the firmware profile and module (when both agree), light type from the category (0501..0505) checked against `cmod` and the pins, pins of lights (PWM, addressable, BP5758D) and plugs (relays, LEDs, button, BL0937), the datapoint schema as a comment. Only what the data says without doubt is written; the rest is a note at the top of the file. Checked against the existing device files (Mood Light, LED Strip RGB + CCT, XXL LED Strip, Outdoor Flood Light: same pins) and `esphome config`. `tools/tuya_profile.py` no longer needs pycryptodome just to be imported.
- **A light next to the TV finds the HDMI Sync Box by itself.** The new component `tv_zone_receiver` reads the zones from the UDP packets and
  recognises a box by what it sends, not by its name. `hdmi_sync_box: AUTO` (the Wall Washer Light has it) needs no name; the sensor "HDMI Sync
  Box" shows the box followed, "HDMI Sync Box Name" picks one when there are several. `hdmi_sync_box: <name>` still works.
  Not tried with a real box yet.
- **Skyscape: the untested scenes (guessed values, Music, DIY) are only there with `device_tuya_scene_explorer: true`.** The effect list of a normal light holds the known scenes only. (The remembered effect index shifts once.)
- **Skyscape: no endless resync after an effect.** The resend after an effect could count as the end of another effect and start again every 250 ms (the work mode "White" in the log). The resync runs once, and notes no further end of an effect for 4 s.
- **The "Firmware" update entity is a diagnosis entity**, no longer filed under configuration (ESPHome's default for updates).
- **A device is chosen with one substitution.** `device_identifier` (an article number or a part of the name) in the substitutions of your
  file picks the device, the include needs no `vars` any more: `packages: lsc: !include Action LSC Smart Connect Firmware/device.yaml`.
  `device` and `vars: { device: ... }` work as before. New: `wifi_secrets: true` takes the network from the standard secrets `wifi_ssid`
  and `wifi_password` (`wifi_domain` optional, default `.local`), `lib/core/wifi_secrets.yaml`. It is a switch because ESPHome can not ask
  whether a secret exists, and the project builds without secrets.yaml (remote package, CI).
- **Skyscape effects: the four Skyscape scenes come first, right after "None"**, then Rainbow, Party and Colour Fade, the guessed
  scenes, Music, DIY. "Party 2" is gone, "Party 1" is "Party". (The light remembers its last effect by position: after the update the
  remembered effect may be another one once.)
- **Skyscape (Tuya MCU lights): a colour or white tone picked while an effect runs ends the effect and reaches the light.** ESPHome keeps
  an effect running when a colour is set, the project ends it. The reference for "picked" is the colour when the effect started (before: the
  state before, which a second publish of the same call could swallow). When an effect ends, "None" included, the work mode (colour or
  white) is sent whatever the select says, and after the settle time the light is sent again: the colour that was picked had gone out while
  the MCU was still in the mode of the effect, and the light does not send a value twice. `light_mode_apply` waits 2 s for the mode report
  instead of 10 s (each click restarted the wait).
- **Ceiling Skyscape Light: back on the `generic-bk7238` board.** A firmware built for `generic-bk7238-tuya` is not taken by the OTA update of a
  light that runs one built for `generic-bk7238`: the OTA area and the calibration are at other addresses in the two layouts, and the
  bootloader on the device looks at its own. The Skyscape got its bootloader with the first full UF2, so it has the SDK layout. The board of
  `lib/boards/bk7238.yaml` is the substitution `board_bk7238_board` now (default `generic-bk7238-tuya`), a device file sets the other one.
  Build 2.0.2.5.
- The dump firmware has a workflow of its own: `dump.yml` builds it for every chip whenever a file it is made of changes on main (and by hand)
  and puts it into the release `dump-firmware` ("Dump firmware (latest)"), which always holds the newest files.
- **Fixed: a second Tuya storage hid the first.** A Tuya T1 (BK7238) keeps a protected storage with the factory data (`gw_bi`, `gw_wsm`: the
  identity of the device) at 0x1E4000 and the one with `user_param_key`, `baud_cfg`, the device info and the schema at 0x1F5000, both with the same
  key. The reader (`components/tuya_profile`, `tools/tuya_profile.py`) stopped at the first storage it found, so on such a device it saw no
  configuration, no baud rate and no schema. It reads every storage now, the last one in the flash first. Seen in the dump of the
  Ceiling Skyscape Light; tests with such a flash image for both readers.
  **Mind:** LibreTiny keeps its own storage (KVS) at 0x1E4000 on the `generic-bk7238-tuya` layout, where this protected storage sits. A firmware
  that sets up its KVS there can overwrite the factory data. Read the whole flash out before the first firmware goes onto a device.
- **Ceiling Skyscape Light (3224757), rebuilt on its datapoint schema.** The schema of the original firmware (id `e1ne00ho`, read from the
  flash) says the work mode has six values: sky 0, music 1, white 2, colour 3, scene 4, diy 5. The light knew three and called 0 "scene".
  Now all six are known (a mode the light reports on its own, e.g. from the remote, is no longer an unknown value), the four Skyscape
  scenes are sent in "sky" and the colour scenes (rainbow, party, colour fade) in "scene" (before, all in mode 0), and a scene picked on
  the lamp is taken over in both. `device_tuya_colour_scene_mode` sends the colour scenes the old way if one does not play. New: the
  effects "Music" and "DIY" (they hand the lamp over to that mode, untested), switches for the unnamed datapoints 34 and 65 under
  Diagnostic (off by default), and a "Scene Test Mode" in the scene explorer to find out which mode takes which scene value. The
  scene effects take their mode as `scene_mode` (`effects/scene.yaml`). Nothing was removed.
- The dump firmware shows the configuration of the original firmware (`user_param_key`) in the text sensor "Tuya Configuration" on its web page, up to 250
  characters; "Log Tuya Configuration" has all of it, with the datapoints. `docs/roadmap.md` describes the stages towards the automatic device
  recognition: dump firmware first, then device files, recognition that only names the device, and installing by itself last.
- **Download statistics.** Gitea counts the downloads of every file of a release; `scripts/download_stats.py` adds them up across the
  releases of this repository and the Collection, sorted by dump firmware, Dynamic firmware and device firmware, and keeps the count of
  a file that is replaced (a file that is published again starts at 0) in the asset `retired-downloads.json` of the release
  `download-stats`. The workflow `stats.yml` (by hand, and every Monday) writes the report into the text of that release, so it is on the
  Releases page. These are downloads of a file, not people: devices that update themselves count too.
- **LN882H: colour zones of the Neon LED Strip.** The new component `ln882h_spi_led_strip` drives WS2812 / SM16703 strips on the SPI0 MOSI pin
  of the LN882H (one 16 bit SPI word per LED bit, written by the processor, up to 128 LEDs), the driver `ln882h_spi` for `led_strip.yaml`.
  The experiment for the Neon LED Strip builds for the LN882H; not tried on a device. `libretiny_pwm` does not link on the LN882H (no
  `analogWrite` in its core), so the white channel is still missing.
- `scripts/publish_release.sh` and `scripts/publish_collection.py` save the download count of a file before they delete it.
- **Every release carries the dump firmware** `lsc-smart-dump-firmware-<chip>` (release.yml builds it first, before the Dynamic
  firmware; `scripts/devices.py matrix --dumps`). The workflow `dump.yml` builds it alone, by hand. It is built for every chip family: BK7231N, BK7231T,
  BK7238, RTL8710BN and LN882H, for the general diagnosis of a device. It reads the Tuya storage in the format of the Beken
  chips; on the other families the log says that there is none.
- `test-device.yml` takes any file of the firmware folder, so also an experiment: `experiments/3200654.1 - Neon LED Strip
  (LN882H test).yaml` is the intended setup of the Neon LED Strip (SPI LED strip, PWM, remote) to see whether LibreTiny
  runs it on the LN882H by now. The device file itself stays the base firmware.

## 2.0.2 - 2026-10-28

### Safer on the Tuya T1 (BK7238)

- **The BK7238 devices use the `generic-bk7238-tuya` board.** The generic board has the SDK flash layout (OTA image at
  0x132000, RF calibration at 0x1E0000), a Tuya T1 keeps the OTA area at 0x12C000 and the calibration at 0x1E3000: OTA updates
  never applied, and the calibration was read from the wrong place.
- The Dynamic firmware of the BK7238 no longer installs a recognised device by itself on the first start ("Install
  Automatically" is off, "Install Firmware" installs after a click). Other chips keep the countdown.
- New: the dump firmware `lsc-smart-dump-firmware-bk7238` (workflow `dump.yml`, by hand), `test-device.yml` for a test build of one
  device file, `tools/tuya_profile.py --esphome / --save-config` (a plain ESPHome configuration and the original
  configuration from a dump, also of only the Tuya storage or a kickstart URL), the BP5758D light type, the Floor Lamp (3221699),
  Table Lamp (3225458) and LED Strip Kit (3225770) as unfinished devices.
- The manifests of the Dynamic firmware are also published under their old names (`lsc-smart-custom-firmware-<chip>.json`).


### Dynamic firmware, dump firmware, BK7238 board

- The starter firmware is called **Dynamic** now (hotspot `lsc-dynamic-xxxxxx-fallback`), its files `action-lsc-smart-custom-firmware-<chip>`
  (were `lsc-smart-custom-firmware-<chip>`).
  Devices that run an older starter still look for the old manifest name.
- New: `lsc-smart-dump-firmware-bk7238` (`lib/starter/dump.yaml`, workflow `dump.yml`, by hand), for the Tuya T1. It only logs
  the Tuya configuration (pins, datapoints) and has OTA and the web server: no device detection, no automatic
  installation, no pin touched, no WiFi taken over.
- BK7238 devices use the `generic-bk7238-tuya` board (Tuya flash layout: OTA area, RF calibration).

### One firmware for all languages, releases only build the starters

- The language is chosen on the device. The "Firmware Language" select stores it in the flash and the device
  restarts, then every entity is shown with its name in that language. The entity IDs are English and the
  same everywhere: the YAML is read with the English texts and the IDs and keys follow from them, the
  `localization` component (`components/localization`) only replaces the name an entity has while the device
  starts. Select options, effect names and the texts the logic compares against stay English. A device starts in
  English (`language: de` changes that), so Home Assistant makes English IDs when it adopts it.
  The translation files (`lib/translations/<code>.yaml`) are the source, a new language shows up in the select
  by itself. The status texts of the starter are translated the same way.
- Gone: the language from the time zone or locale of the build machine, `translation_language`, the
  `-en` / `-de` files of the release, the language switch that downloaded another firmware.
- A release builds only the Dynamic firmware (formerly the starter), one per chip, called `action-lsc-smart-custom-firmware-<chip>` (`.uf2`,
  `.0x011000.bin`, `.json`): four builds instead of the whole matrix of devices, variants and languages.
- The firmware of the devices (`lsc-<build>.uf2`) is built by the new workflow `devices.yml`: when a device
  file changes, or by hand for `all` or named builds. It lives in the release `devices` (pre-release, one file
  per device), the "Firmware" entity of a device follows it.
- Gitea Actions: `.gitea/workflows/` builds and publishes the releases on Gitea (`release.yml`, `devices.yml`)
  and runs the checks (`validate.yml`). The GitHub workflows follow the same layout.
- `scripts/devices.py matrix` takes `--starters`, `--devices all|missing|<names>`, `--changed <commit>`, `--existing`
  and `--limit`.

### Release files

- **One release per device, one manifest for all.** In the public [Collection](https://gitea.seb5594.xyz/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection) every device has its own release
  (tag `<article>-<product name>`, e.g. `3207958-lsc-battletron-light-bar`) with its latest firmware, and
  `manifest.json` lists them all. The devices read `manifest.json#<build>` (new in `release_update`: a source with
  `#<device>` picks a device out of a manifest of all of them); the starter installs the device it found the same
  way. The single `lsc-<build>.json` manifests and the releases `devices` and `manifests` of the Collection are gone.
- "Change Device" is switched off by default on the firmware of devices (the starter is not public).
- The publish job of `devices.yml` also runs when single devices failed or were cancelled.

- The files of a device are called `<chip>-<product number>-action-<product name>-esphome-firmware-<version>-by-seb5594`, e.g.
  `bk7231n-3207958-action-lsc-battletron-light-bar-esphome-firmware-2.0.1.2-by-seb5594.esphome-ota.uf2`. A new version of a
  device replaces the files of the older one in the release. The update manifest keeps one name per device
  (`lsc-<build>.json`), the devices look it up by that and it names the current file.

- The firmware of the devices is published in its own public repository,
  [Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection](https://gitea.seb5594.xyz/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection), with a README in English and German.
  The devices read their updates there; the source and the starter firmware stay in this repository. The workflow
  `devices.yml` needs the secret `COLLECTION_TOKEN` (write access to the Collection).

- The files of a release say what they are. Per chip and device: `.esphome-ota.uf2` (UART with ltchiptool, and
  updates over WiFi), on Beken chips `.app-partition-0x11000.bin` (written at flash address `0x11000`),
  `.openbeken-ota.rbl` (OpenBeken OTA) and `.tuya-cloudcutter-ota.ug.bin` (tuya-cloudcutter), on the RTL8710BN
  `.app-partition-0xb000.bin` (OTA 1 image). The README says which one to take and how to flash each.
- **Fixed:** the image that was published as `.0x011000.bin` was the `.crc` file, which LibreTiny calls "encrypted
  app image - not for flashing". The partition for flashing at `0x11000` is the `.rbl`.
- The update manifests (`.json`) are not in the releases any more but in the release `manifests`, which keeps the
  latest of each; the firmware reads them there and they name the file to download by its full URL.
- `devices.yml` builds "missing" by default: only the devices that have no firmware in the release `devices` yet,
  a few per run (`limit`, 10), so the base firmware of all devices comes up one run at a time; a changed device
  file is built on its own. The starter of a new version no longer rebuilds anything else.
- Lighter on the runner: `validate.yml` skips tags and text-only changes, a newer push replaces a running one, and
  it only compiles when `components/` or `lib/` changed.
- `scripts/collect_firmware.py` and `scripts/publish_release.sh` replace the copies of the same shell code in the
  workflows. The GitHub release workflow is gone for now (the project builds on Gitea).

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
