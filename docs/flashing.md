# Flashing

How to get a ready-made firmware onto a device. If you build your own in ESPHome, the files of *Manual download* are
flashed the same way.

> [!WARNING]
> Many of these devices carry mains voltage on the whole board, also on the pads for the serial adapter. Unplug a device
> before you open it, and never connect it to a computer while it is plugged in. The chips work with 3.3 V: a serial
> adapter set to 5 V destroys them.

**Save the original firmware first.** Over UART, `ltchiptool flash read beken-7231n backup.bin` (the families are
[below](#over-uart)) or the [flasher website](https://github.com/seb5594/Action-LSC-Smart-Flasher-Website) read the whole
flash. That file is the only way
back, and it holds the pins of the device. It also holds your WiFi password and the keys of the device: keep it, don't
share it.

## What to flash

| Firmware | File name starts with | Where |
|---|---|---|
| **Action Smart-Home Custom Firmware.** Finds out which device it runs on and installs the firmware for it. The one to start with | `action-lsc-smart-custom-firmware-<chip>` | every [release](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/releases) |
| **Firmware of one device**, if you know which one you have | `<chip>-<article>-action-...` | the public [Collection](https://gitea.seb5594.xyz/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection), one release per device |
| **Dump firmware**, for a device nobody knows yet | `tuya-dump-firmware-<chip>` | the release [Dump firmware (latest)](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/releases/tag/dump-firmware) |

`<chip>` has to be the chip of your device: `bk7231n`, `bk7231t`, `bk7238`, `rtl8710bn` or (dump firmware only) `ln882h`.
The [device list](../README.md#supported-devices) names it. A file for another chip does not start.

<details>
  <summary>What the dump firmware does</summary>

It reads the configuration the original Tuya firmware left in the flash (pins, product key, firmware version, datapoints)
and shows it in the log of its web page: press "Log Tuya Configuration". It drives no pin, installs nothing and
leaves the WiFi of the original firmware alone. Any other firmware can follow over the same web page.

On the computer, `python tools/tuya_profile.py --esphome <dump>` turns a flash dump into a first ESPHome configuration.
A device that was never paired has no datapoints in its flash. `--schema` asks the schema service of the LibreTiny
project for them: no Tuya account and no pairing needed, only the product data leaves your computer (with
`--with-license` also the UUID and the auth key of the device, only needed when the product alone is not enough).

</details>

## Which file is for what

| File ends in | For | Flash it with |
|---|---|---|
| `.esphome-ota.uf2` | All chips. **If you are not sure, take this one** | ltchiptool over UART, or the web page of a device that runs ESPHome already |
| `.app-partition-0x11000.bin` | Beken: the app partition, written at address `0x11000` | bk7231tools or ltchiptool over UART |
| `.tuya-cloudcutter-ota.ug.bin` | Beken: a device with the original Tuya firmware | tuya-cloudcutter, over WiFi |
| `.openbeken-ota.rbl` | Beken: a device that runs OpenBeken | the OTA page of OpenBeken |
| `.app-partition-0xb000.bin` | RTL8710BN: the OTA 1 image, written at address `0xB000` | ltchiptool over UART |

The `app-partition` files are one partition, not a whole flash: the bootloader stays as it is. Don't write them to
address 0.

## Over WiFi

**A device that runs ESPHome or this firmware.** Open its web page (`http://<its address>/`), pick the
`.esphome-ota.uf2` file under "OTA Update" and upload it. The same works from ESPHome Kickstart, the firmware
tuya-cloudcutter installs.

**The original Tuya firmware, with [tuya-cloudcutter](https://github.com/tuya-cloudcutter/tuya-cloudcutter).** Works for many
devices with older firmware, without opening them. Copy the `.tuya-cloudcutter-ota.ug.bin` file into its folder
`custom-firmware`, start `./run_cloudcutter.sh`, choose your device, then "Flash 3rd Party Firmware" and the file.

**OpenBeken.** Open the web page of the device, go to its OTA page and upload the `.openbeken-ota.rbl` file.

## Over UART

You need a USB serial adapter with 3.3 V and the pads RX, TX, GND, 3.3 V (and CEN) of the WiFi module. The
[LibreTiny documentation](https://docs.libretiny.eu/) has the wiring and the download mode of every chip.

**In the browser:** the [flasher website](https://github.com/seb5594/Action-LSC-Smart-Flasher-Website), a Docker image to
host yourself, flashes the Beken chips from Chrome or Edge, recognises the chip and saves the original firmware first.

**ltchiptool, all chips.** Replace `COM3` with your port (Linux: `/dev/ttyUSB0`) and use your file name:

```bash
pip install ltchiptool
ltchiptool flash write -d COM3 action-lsc-smart-custom-firmware-bk7238.esphome-ota.uf2
```

It reads the chip and the addresses from the file and tells you when to restart the chip: power it off and on, or pull CEN
to GND for a moment. `ltchiptool gui` is the version with windows.

Where a command needs the family of the chip: `beken-7231n`, `beken-7231t`, `beken-7238`, `realtek-ambz` (RTL8710BN) or
`lightning-ln882h`.

<details>
  <summary>Writing a single partition</summary>

Beken, with bk7231tools (don't use its option `-B`, it allows overwriting the bootloader):

```bash
pip install bk7231tools
bk7231tools write_flash -d COM3 -s 0x11000 action-lsc-smart-custom-firmware-bk7238.app-partition-0x11000.bin
```

Beken, with ltchiptool:

```bash
ltchiptool flash write -d COM3 -f beken-7238 -s 0x11000 action-lsc-smart-custom-firmware-bk7238.app-partition-0x11000.bin
```

RTL8710BN:

```bash
ltchiptool flash write -d COM3 -f realtek-ambz -s 0xB000 action-lsc-smart-custom-firmware-rtl8710bn.app-partition-0xb000.bin
```

</details>

## After flashing

1. Join the hotspot of the device and pick your WiFi. It is called `action-smart-home-fallback` or
   `<device name>-fallback`, the password is `ESPHome1337`. A device that was set up in the LSC app before joins its network
   by itself when it runs the Action Smart-Home Custom Firmware.
2. Home Assistant finds the device. The web page of the device works without it.
3. Pick your language in "Firmware Language".

**Updates.** The firmware of a device never contacts a server by itself. For a new version, upload its
`.esphome-ota.uf2` on the web page of the device, or install it from the ESPHome dashboard if you build it yourself. Your
WiFi and settings stay.

**If a device doesn't come up:** take it off the power for ten seconds and look for its hotspot. If there is none, check
that the file was built for the chip, then write it once more over UART. With the backup of the original firmware you get
back to where you started.
