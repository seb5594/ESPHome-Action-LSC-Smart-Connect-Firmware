# device_detect

The device detection of the starter firmware (`lib/starter/starter.yaml`): one firmware per chip that finds out
which device it runs on and installs the firmware of that device through `release_update`.

When the Tuya configuration names the pins, the device runs at once with the universal firmware
([tuya_profile](../tuya_profile/tuya_profile.md)): this component then asks nothing, touches no pin, and only
names the firmware made for the device when it recognises it. "Install Firmware" installs that one, the second
way. Everything below is for devices the universal firmware doesn't cover.

## What it looks at

From certain to likely, each step only when the steps before left more than one device:

| Step | How | Can it be certain? |
|---|---|---|
| Tuya configuration | The pins the original firmware left in the flash (`user_param_key`), read by tuya_profile. `candidates.cpp` compares them with the pins of every device, on strips also the number of LEDs (`LedNum`): strips of one family share their pins. A baud rate (`user_param_key` or `baud_cfg`) leaves only the Tuya MCU devices. | Yes, when exactly one firmware matches every relay, colour channel, energy meter and LED data pin, relays in the same order, and the LEDs where both know them |
| Tuya MCU | Heartbeat, product info, working mode, WiFi state and "all datapoints" on the UART of the MCU, at 9600 and 115200 baud (`tuya_mcu_probe.cpp`). Only asked, nothing set. The log shows the product info and every datapoint with type and value. | Yes, when the datapoints name exactly one device, with datapoints beyond the usual 20..26 of every Tuya light |
| Energy meter | Listening to the BL0937 pins: one phase per SEL pin, that pin high, then all low. On mains, CF1 pulses while its SEL is high. | No |
| Device type | "Light, plug or siren?" Lights and plugs share pins: what is an LED channel on one is a relay on the other, so the questions after this one need to know. | No |
| Button | "Press the button on the device": the pin that goes low. | No |
| IR remote | "Press a key on the remote": the pin that toggles. | No |
| Colour | One LED channel on: "what do you see?" | No |

Certain: the firmware is installed after `auto_install_delay` (the switch "Install Automatically" stops it).
Otherwise the most likely device is shown and selected, "Install Firmware" installs it, or the short list of what
is left; "Device" picks any device of the chip by hand.

## Safety

Nothing is switched on a guess. A pin is only driven (SEL during listening, an LED channel for the colour
question, the UART of a Tuya MCU) when none of the devices still possible has a relay, a buzzer, a power supply,
a button, a sensor or a data line on it. Pull-ups only go where no possible device switches power. The tests
check this for every pin of every chip (`tests/test_device_detect.py`).

## The devices

`lib/starter/candidates.yaml`, written by `scripts/devices.py docs` from the device files: build name, chip,
kind, pins by role, datapoints of a Tuya MCU. Only the devices of the chip set under `chip` are compiled in. A
new device file is part of the next starter without further work.

## Configuration

`lib/starter/detection.yaml` holds the full block with all texts from the translations. In short:

```yaml
device_detect:
  chip: bk7231n
  candidates: !include candidates.yaml
  update_id: firmware_update          # an `update: release_update` that installs the result
  tuya_profile_id: universal_profile  # reads the Tuya configuration, runs the universal firmware
  manifest: https://.../lsc-{build}-{language}.json
  language: de                        # of the firmware to install
  mcu_tx_pin: P11                     # optional: the UART of a Tuya MCU
  mcu_rx_pin: P10
  auto_install_delay: 30s
  messages: { reading: ..., certain: "This is {device}, installing in {seconds} s", ... }
  status: { name: Device Detection }
  device: { name: Device, no_device: "-" }
  kind: { name: Device Type, kinds: { none: "-", light: Light, socket: Plug, siren: Siren, other: Other } }
  answer: { name: What Do You See?, answers: { none: "-", red: Red, ..., nothing: Nothing } }
  install: { name: Install Firmware }
  skip: { name: Skip Question }
  restart: { name: Detect Again }
  auto_install: { name: Install Automatically }
```

## Testing on the host

On the host platform `hardware.cpp` simulates the chip from files (pin states, a pty for the MCU), see the comment
in `hardware.h`; tuya_profile reads the flash image. `tests/test_device_detect.py` runs the decisions and the storage reader without
ESPHome, built with g++.
