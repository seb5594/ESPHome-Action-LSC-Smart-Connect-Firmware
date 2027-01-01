# Devices with a Tuya MCU

Some devices have a second chip, a Tuya MCU, that does the real work. The WiFi module only talks to it over a
serial line, and instead of pins you get *datapoints* (DPs): numbered values like "20 = on/off" or
"22 = brightness". The Skyscape ceiling light is built like that. (The HDMI Sync Box is not, even though it has
a second chip: its ESP32 talks SPI, and the WiFi module drives the LED strip itself.)

`lib/features/tuya_mcu/hub.yaml` sets up the connection and `lib/light/tuya_mcu/light.yaml` builds a light on
top of it. A device file lists the datapoints that differ from the Tuya standard (switch 20, brightness 22,
white tone 23, colour 24), `NONE` leaves one out. Besides the switch a light needs a brightness or a colour:

```yaml
packages:
  device: !include ../../lib/device.yaml

substitutions:
  device_chip: bk7238
  device_type: light/tuya_mcu/light
  device_tuya_dp_color: NONE         # white light only
  device_cold_white_temperature: 6500K
  device_warm_white_temperature: 3000K
```

## ESPHome stays in charge

The MCU's reports of brightness, white tone and colour are ignored, and every time the MCU shakes
hands (after a power cut, or a restart of its own) ESPHome sends it the whole light again. Without that, a
light could come back with whatever the MCU remembered.

On and off goes both ways. Switched on the remote, the light in Home Assistant follows. Switched in Home Assistant, the
power goes out first and is checked for two seconds: a lamp that did not take it, or went off again, is switched once
more (`lib/light/tuya_mcu/datapoints/switch.yaml`).

<details>
  <summary>Why, and a bug in ESPHome's Tuya component this works around</summary>

The MCU of the Skyscape light reports its own idea of the light after a power cut and every few minutes: a
dark white tone, which Home Assistant showed as pink. Taking these reports over made the light jump; ignoring
them and sending the light again on every handshake keeps ESPHome's state and the LEDs the same.

After a restart of the MCU alone, ESPHome's Tuya component stops at the WiFi step of the handshake: it only
sends the WiFi state when it changes, and it didn't. `hub.yaml` sends it again every 2 s while the handshake
waits there. It sends the first heartbeat as well, ESPHome alone takes up to 7.5 s for that.

</details>

## Work modes and scenes

With a work mode datapoint the MCU follows the light: pick a colour in Home Assistant and it switches to its
colour mode, pick a white tone and it switches to white. The MCU's own scenes become effects of the light, one
line per scene with the raw value the Tuya app sends:

```yaml
  scene_rainbow: !include
    file: ../../lib/light/tuya_mcu/effects/scene.yaml
    vars: { scene_name: "${lang_key_scene_rainbow}", scene_value: 0x0011 }
```

[devices/light/3224757 - Ceiling Skyscape Light.yaml](../Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3224757%20-%20Ceiling%20Skyscape%20Light.yaml) uses all of it and lists what each datapoint does.
Unknown scenes can be tried without new firmware: `lib/light/tuya_mcu/effects/scene_explorer.yaml` adds a number
for the raw value and an effect that sends it (on the Skyscape light with `device_tuya_scene_explorer: true`).

## Trying it without the lamp

`python -m unittest tests.test_tuya_mcu_light` builds the Skyscape light for your computer, connects it to a simulated
MCU and goes through more than 70 situations: switched in Home Assistant and on the remote, power cuts, restarts of the
MCU, and an MCU with one bad habit after the other. A situation that fails prints what went over the serial line.
Does your lamp do something the simulated one doesn't? Add the habit to `tests/tuya_mcu/simulated_mcu.py`.

## Finding the datapoints

Set `debug: true` and read the log: the whole serial traffic is shown, including every datapoint with its type
and value. Without `debug` none of that ends up in the log.

Other entities (switch, select, number, sensor, ...) are normal `platform: tuya` entities in the device file.
