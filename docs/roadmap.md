# Roadmap

## Every Action device

The goal: every smart home device Action has sold under LSC Smart Connect, LSC Battletron and Eurodomest, with
at least what the original app can do, and more where ESPHome allows it. The README lists the known devices
without a device file, each one with its source; that list is the to-do list. Devices with a chip that ESPHome
can't run (ECR6600) or can't drive yet (the LED strips with LN882H) wait for ESPHome.

## A starter firmware per chip

Today a device needs its own firmware, built for its chip, its pins and its language. The plan is a small
**starter firmware per chip** that does the rest by itself:

```
flash once (the flashing tool knows the chip)     starter firmware for BK7231N / BK7231T / BK7238 / ...
        │
        ▼
starter: WiFi hotspot, web page, Home Assistant entities
        │  1. recognises the device, or offers the devices known for this chip
        │  2. you confirm article number and language
        ▼
downloads the firmware of that device from the GitHub release and installs itself over the air
        │
        ▼
device firmware: keeps a "Firmware" section (device, language, update) to switch later, again over the air
```

The end user only needs to know the article number; with a bit of luck not even that.

### Why one file for all chips doesn't work

The chips have different processors (the ESP8266 doesn't even share the instruction set of the others), their
boot ROMs only start images in their own format and their flash is laid out differently. A file that starts on all of them can't exist. It isn't needed either: every flashing tool
(ltchiptool, tuya-cloudcutter, the serial bootloaders) has to identify the chip before it writes a single byte,
so picking the right starter is the tool's job. One starter per chip covers every device here.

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
HTTPS (GitHub serves releases only that way, the chips manage TLS with mbedTLS) and hand it to LibreTiny's OTA
writer, the same one ESPHome's own OTA uses. Because the release firmware has no WiFi credentials compiled in,
ESPHome keeps the stored ones under a fixed key: starter and device firmware share them, the device stays in
the network the whole time.

### What it costs

- A starter of about 300 kB per chip, a component for HTTPS downloads on LibreTiny, a table that maps product
  keys and pins to article numbers (`docs/catalog.yaml` grows by those fields).
- Testing on real hardware per chip, above all the download and the switch of the running firmware: a broken
  download must leave the old firmware in place (LibreTiny's OTA writes into a second area and only switches
  after the check).
- Home Assistant still sees new entities after a change of device or language, that is how it tells them apart.

### Steps

1. HTTPS download + install component for LibreTiny: done, `components/release_update`, in the release firmware
   with the language switch. Tested end to end on the host, built for the chips; waits for its first run on
   real hardware.
2. Device firmware gets the "Firmware" section: update, change language, change device (back to the starter):
   done.
3. Starter firmware per chip with the device list from the device files: done, `lib/starter/starter.yaml`.
4. Recognition from the Tuya configuration and the MCU query, plus the questions: done,
   `components/device_detect`. Tested on the host (simulated flash, pins and MCU) and with every device's own
   pins; waits for its first run on real hardware.
5. Web flasher for the Beken chips: done, now
   [Action-LSC-Smart-Flasher-Website](https://github.com/seb5594/Action-LSC-Smart-Flasher-Website). Tested against a simulated bootloader;
   waits for its first run on a real chip. Next: Realtek (AmebaZ) in the browser.
6. Universal firmware: devices run with the pin setup of their original firmware, no device file, and join
   the WiFi network of the original firmware: done, `components/tuya_profile`, part of the starter. Next: the Tuya MCU devices the same way, their datapoints
   from the schema of a paired device (switches, numbers, selects with the names of the schema).
7. Product keys of the Tuya MCU devices in the catalog, so an MCU device is certain by its product key too.
