# Roadmap

## Every Action device

The goal: every smart home device Action has sold under LSC Smart Connect, LSC Battletron and Eurodomest, with
at least what the original app can do, and more where ESPHome allows it. [devices.md](devices.md#known-devices-without-a-device-file)
lists the known devices without a device file, each one with its source; that list is the to-do list. Devices with a chip that ESPHome
can't run (ECR6600) or can't drive yet wait for ESPHome.

## The way there: step by step, no bricks

The automatic device recognition is built up in stages, and a stage only follows when the one before it has
been tried on real devices. A device that is lost on the way costs more than a feature that comes later.

1. **Dump firmware** (`tuya-dump-firmware-<chip>`, in every release). Flashed onto a device, it reads what the
   original Tuya firmware left in the flash (pins, product key, datapoints) and shows it on its web page and in the log.
   It reads only: no pin is driven, nothing is installed, the WiFi of the original firmware is left alone, and the
   Tuya storage is never written. This is how the configuration of a new device is collected.
2. **A device file from that configuration.** `tools/tuya_profile.py --esphome` turns a dump into a first configuration; a
   device that has a file is part of the list the recognition knows.
3. **Recognition that only names the device.** The Action Smart-Home Custom Firmware compares the configuration with the known devices and
   says which one it is. It does not install by itself (the BK7238 already starts with "Install Automatically" off) and
   drives no pin on a guess.
4. **Running the device with the pins of the configuration** (the universal firmware), only for the kinds of device that
   are checked on hardware.
5. **Installing the recognised firmware by itself,** last, when the stages before have shown that the recognition is right.

Things every stage keeps to: the whole flash of a device is read out before the first firmware goes on (on a Tuya T1 the protected
factory storage at 0x1E4000 lies where LibreTiny keeps its own storage), the board of a chip has the flash layout of the Tuya firmware (OTA area and calibration where the
original firmware keeps them, `generic-bk7238-tuya` for the BK7238), nothing writes into the Tuya storage, and a
firmware is first tried on a device whose configuration has been saved.

## An Action Smart-Home Custom Firmware per chip

Every device needs its own firmware, built for its chip and its pins. The plan is a small
**Action Smart-Home Custom Firmware per chip** that does the rest by itself:

```
flash once (the flashing tool knows the chip)     Action Smart-Home Custom Firmware for BK7231N / BK7231T / BK7238 / ...
        │
        ▼
starter: WiFi hotspot, web page, Home Assistant entities
        │  1. recognises the device, or offers the devices known for this chip
        │  2. you confirm article number and language
        ▼
downloads the firmware of that device from the Collection and installs it over the air
        │
        ▼
device firmware: everything the device can do, new versions over its web page or from ESPHome
```

The end user only needs to know the article number; with a bit of luck not even that.

### Why one file for all chips doesn't work

The chips have different processors (the ESP8266 doesn't even share the instruction set of the others), their
boot ROMs only start images in their own format and their flash is laid out differently. A file that starts on all of them can't exist. It isn't needed either: every flashing tool
(ltchiptool, tuya-cloudcutter, the serial bootloaders) has to identify the chip before it writes a single byte,
so picking the right build of the custom firmware is the tool's job. One build of the custom firmware per chip covers every device here.

### Recognising the device

In this order, from certain to likely, without ever switching an output on a guess (a relay or a heating
element on the wrong pin is not a test):

1. **The Tuya configuration left in the flash.** Tuya firmware keeps the device configuration in its own
   storage area, which usually survives when only the app area is flashed (over the air, or a partial serial
   flash): the pins
   (`led_pin`, `relay1_pin`, ...) and the product key. OpenBeken reads exactly this when it imports a Tuya
   backup. The product key names the product, the pins confirm it.
2. **Asking a Tuya MCU.** On devices with a second chip the module only talks to it over serial. A heartbeat
   and the "product info" query are harmless, and the answer carries the product key of the device.
3. **Listening on pins.** Inputs only: the pulses of an energy meter (BL0937), the idle level of an IR
   receiver, a pressed button. That narrows the candidates down, it doesn't decide alone.
4. **Asking you.** A list of the devices known for this chip, sorted by what 1 to 3 found, with a picture
   from the device page.

### Installing over the air

ESPHome can download and install firmware by itself on ESP32 and ESP8266, not on the Beken and Realtek chips
(no `http_request` there). The missing piece is a component of this project: download the release file over
HTTPS (the chips manage TLS with mbedTLS) and hand it to LibreTiny's OTA writer, the same one ESPHome's own OTA uses. Because the release firmware has no WiFi credentials compiled in,
ESPHome keeps the stored ones under a fixed key: The Action Smart-Home Custom Firmware and the device firmware share them, the device stays in
the network the whole time.

### What it costs

- A build of the custom firmware of about 300 kB per chip, a component for HTTPS downloads on LibreTiny, a table that maps product
  keys and pins to article numbers (`docs/catalog.yaml` grows by those fields).
- Testing on real hardware per chip, above all the download and the switch of the running firmware: a broken
  download must leave the old firmware in place (LibreTiny's OTA writes into a second area and only switches
  after the check).
- Home Assistant still sees new entities after a change of device or language, that is how it tells them apart.

### Steps

1. HTTPS download + install component for LibreTiny: done, `components/release_update`, part of the custom firmware.
   Tested end to end on the host, built for the chips. An image is checked by size, format and MD5; a signed manifest would
   also tell who made it, that is still open.
2. Language on the device: done, one firmware for all languages. The device firmware had an update check and a way back to the
   custom firmware for a while. Both are gone again: the check held the device for seconds, which a Tuya MCU does not
   forgive.
3. Action Smart-Home Custom Firmware per chip with the device list from the device files: done, `lib/custom_firmware/custom_firmware.yaml`.
4. Recognition from the Tuya configuration and the MCU query, plus the questions: done,
   `components/device_detect`. Tested on the host (simulated flash, pins and MCU) and with every device's own
   pins; waits for its first run on real hardware.
5. Web flasher for the Beken chips: done, now
   [Action-LSC-Smart-Flasher-Website](https://github.com/seb5594/Action-LSC-Smart-Flasher-Website). Tested against a simulated bootloader;
   waits for its first run on a real chip. Next: Realtek (AmebaZ) in the browser.
6. Universal firmware: devices run with the pin setup of their original firmware, no device file, and join
   the WiFi network of the original firmware: done, `components/tuya_profile`, part of the Action Smart-Home Custom Firmware. Next: the Tuya MCU devices the same way, their datapoints
   from the schema of a paired device (switches, numbers, selects with the names of the schema).
7. Product keys of the Tuya MCU devices in the catalog, so an MCU device is certain by its product key too.

## Every device of a chip in one firmware?

The question: instead of one firmware per device (55 builds), one firmware per chip that *is* every device of
that chip, the device picked at runtime. Measured on the builds of this project (flash of the OTA area: 1,083,136
bytes on BK7231N / BK7231T / BK7238, 806,912 on RTL8710BN):

| Firmware | Flash |
| --- | --- |
| a plug, a PWM light | about 500–700 kB |
| Wall Washer (addressable strip with effects, music, zones, BK7238) | 769 kB |
| Convector heater (Tuya MCU, BK7238) | 733 kB |
| Action Smart-Home Custom Firmware (universal slots, device detection, OTA, 15 languages, debug log) | 872 kB |

**What already works that way.** The universal firmware inside the Action Smart-Home Custom Firmware is one
firmware for many devices: relays, LEDs, buttons, BL0937, every PWM light and an addressable strip exist as
slots, their pins are bound while the device starts (`components/tuya_profile`), the slots a device doesn't have
are switched off and hidden. Today the pins come from the Tuya configuration in the flash.

**What one firmware per chip would need.**

- The pins of a device that has no Tuya configuration (pins built into the original firmware): the device list of
  the custom firmware (`lib/custom_firmware/candidates.yaml`) has them already. Binding a chosen or detected
  device from that list the way the Tuya configuration is bound would let the custom firmware *be* the device,
  without a second install. That covers the plugs, power strips, PWM lights and simple addressable strips: 44 of
  the 54 finished devices (24 of 26 on BK7231N, all 16 on BK7231T, 4 of 8 on BK7238).
- Size: those 44 need the code of the custom firmware plus the effects of the addressable strips. Estimated
  900–950 kB on the Beken chips without debug log: it fits, but with little room.
- The rest stays a firmware of its own, by design: the HDMI Sync Box (SPI receiver, picture sync, zones, layout),
  the Tuya MCU devices with their datapoints and scenes (Skyscape, heaters), the BP5758D lights (a driver on two
  wires), the lights with a PWM channel next to the strip (Panel Lights, Floor Lamp), the siren (RTL8710BN) and the
  Neon strip (LN882H). Together they would push a firmware past the OTA area, and a device can't use them anyway.

**The limits that stay.** ESPHome fixes the entities at build time: a firmware for all devices carries the
entities of all of them and hides the unused ones (as the universal firmware does); their memory is used either
way. Effects, scenes and names that belong to one product (the Skyscape's scenes, the app scenes of a strip) only
make sense when the firmware knows the product, so they come from the device list, not from the pins.

**Verdict.** Yes for the common devices, as an extension of what exists: the custom firmware binds a device of its
list like a Tuya configuration and stays the firmware of the device ("profile mode"); the special devices keep
their own builds. That would cut the release builds from about 55 to 4 + 10 and the time from flashing to a
working device to one restart. Not done yet: it needs the profile binding in `tuya_profile`, the addressable
effects in the universal firmware and a measurement of the size per chip.
