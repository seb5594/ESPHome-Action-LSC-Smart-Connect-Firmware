# LSC Smart Connect / Battletron / Eurodomest: ready-made firmware

[Deutsch](README.de.md)

Ready-to-flash ESPHome firmware for the smart devices sold by Action (LSC Smart Connect, Battletron, Eurodomest)
with a Beken (BK7231N, BK7231T, BK7238) or Realtek (RTL8710BN) chip. One file per device, **all languages in the
same file**, no account and no cloud. Nothing personal is built in: you set up your WiFi on the device itself.

## Download

Every device has its own release (see the table at the end), named `<product number>-<product name>`. The product
number is on the box and on the label of the device, e.g. `3202087`. A release holds the files of the newest version
of that device only. The files are called

`<chip>-<product number>-action-<product name>-esphome-firmware-<version>-by-seb5594.<what it is>`

e.g. `bk7231n-3207958-action-lsc-battletron-light-bar-esphome-firmware-2.0.1.2-by-seb5594.esphome-ota.uf2`. An update of a device replaces the files of the older version.

## Which file is for what

| File ends in | What it is | Use it for |
|---|---|---|
| `.esphome-ota.uf2` | UF2 package, all chips | UART flashing with **ltchiptool**, or over WiFi on a device that already runs ESPHome (web page, "OTA Update") |
| `.app-partition-0x11000.bin` | Beken only: app partition for flash address `0x11000` | UART flashing with **bk7231tools** or ltchiptool |
| `.openbeken-ota.rbl` | Beken only: OTA package | OTA page of **OpenBeken** |
| `.tuya-cloudcutter-ota.ug.bin` | Beken only: OTA package in the Tuya format | **tuya-cloudcutter** on a device with the original Tuya firmware |
| `.app-partition-0xb000.bin` | RTL8710BN only: OTA 1 image for flash address `0xB000` | UART flashing with ltchiptool |

If you are not sure, take the `.esphome-ota.uf2`.

## Flashing

The examples use `bk7231n-3207958-action-lsc-battletron-light-bar-esphome-firmware-2.0.1.2-by-seb5594` (a BK7231N device) and a serial adapter on `COM3` (Linux: `/dev/ttyUSB0`).

**UART, the easy way** (all chips):

```bash
pip install ltchiptool
ltchiptool flash write -d COM3 bk7231n-3207958-action-lsc-battletron-light-bar-esphome-firmware-2.0.1.2-by-seb5594.esphome-ota.uf2
```

ltchiptool reads chip and addresses from the file and tells you when to restart the chip (power it off and on,
or pull CEN to GND for a moment).

**UART, the partition at 0x11000** (Beken):

```bash
pip install bk7231tools
bk7231tools write_flash -d COM3 -s 0x11000 bk7231n-3207958-action-lsc-battletron-light-bar-esphome-firmware-2.0.1.2-by-seb5594.app-partition-0x11000.bin
# or
ltchiptool flash write -d COM3 -f beken-7231n -s 0x11000 bk7231n-3207958-action-lsc-battletron-light-bar-esphome-firmware-2.0.1.2-by-seb5594.app-partition-0x11000.bin
```

The family is `beken-7231n`, `beken-7231t` or `beken-7238` (see the table below for your device). The bootloader is
not touched; do not use the `-B` option of bk7231tools.

**UART, RTL8710BN** (the siren):

```bash
ltchiptool flash write -d COM3 rtl8710bn-970772-action-lsc-smart-connect-siren-esphome-firmware-2.0.1.2-by-seb5594.esphome-ota.uf2
```

**Over WiFi, a device that already runs ESPHome:** open `http://<address of the device>/`, choose the
`.esphome-ota.uf2` under "OTA Update" and upload it.

**Over WiFi, original Tuya firmware:** copy the `.tuya-cloudcutter-ota.ug.bin` into the `custom-firmware` folder of
[tuya-cloudcutter](https://github.com/tuya-cloudcutter/tuya-cloudcutter), run `./run_cloudcutter.sh`, choose your
device and "Flash 3rd Party Firmware". Works with many devices, not all.

**Over WiFi, OpenBeken:** open the OTA update page of the OpenBeken web interface (the wording differs between
versions), choose the `.openbeken-ota.rbl` and start the update.

## After flashing

1. Join the WiFi hotspot `lsc-<name>-<mac>-fallback` (password `ESPHome1337`) and pick your network.
2. Home Assistant finds the device by itself.
3. Under **Firmware Language** you choose the language of the names. The entity IDs always stay English; the device
   restarts and shows the names in the chosen language.

## Updates

The devices never contact a server on their own, so there is no update check either. The newest build of a device is
always the one in its release: download the `.esphome-ota.uf2`, open the web page of the device and upload it under
"OTA Update". Your WiFi settings stay. The version a device runs is on its web page and in Home Assistant
(device page, "Firmware").

[`manifest.json`]({manifest_url}) lists version, file and MD5 of every device. The Action Smart-Home Custom Firmware
reads it to install the firmware of the device it recognised, there is nothing to flash in it.
