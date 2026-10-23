# LSC Smart Connect XXL LED Strip 10 m (Action 3202086.3)

Device file: [devices/light/3202086.3 - XXL LED Strip (10 m).yaml](../../../Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086.3%20-%20XXL%20LED%20Strip%20(10%20m).yaml)

Photos of the controller board, front and back: roely15mol in
[tuya-cloudcutter issue #856](https://github.com/tuya-cloudcutter/tuya-cloudcutter/issues/856).

## What is on the board

- Tuya CBU module (labelled BK7231N). Newer boards of this revision may carry a BK7238 (Tuya T1) under the same
  label, see the issue. Tuya firmware 1.0.0 (0.0.8), not open to tuya-cloudcutter: flash it over serial.
- Microphone (MK1), IR receiver, one button, barrel jack for the 24 V supply.
- Strip connector `+24V / D / GND`. The strip itself is "RGBIC + CCTIC": next to every IC sits either an RGB LED
  or a pair of white LEDs (marked W and C on the strip).

## Pins

| Pin | Use |
|---|---|
| P16 | data of the strip (SPI MOSI), SM16703 compatible ICs |
| P22 | relay of the 24 V supply of the strip |
| P23 | microphone (ADC) |
| P26 | IR receiver |
| P9 | button |

## The strip

RGB ICs at the even addresses (0, 2, 4, ...), white ICs at the odd ones, each white IC drives a cold and a warm
white LED. Driven as plain pixels every second LED is white, which is what the first versions of this project did.

Two sets of values are known:

| | measured by seb5594 (the default) | BasvanderHelm |
|---|---|---|
| ICs | 56 | 100 |
| colour order | BRG | GRB |
| cold white | red channel | red channel |
| warm white | blue channel | green channel |

If the colours or the white tones look wrong, switch to the other set in the device file.

## Credits

- BasvanderHelm: IC layout, white channels and power pin of his strip,
  [LSC-in-ESP-Home](https://github.com/BasvanderHelm/LSC-in-ESP-Home)
  ("LED Strips/LSC 3202086 - 10 Meter/LSC 3202086_3 - Advanced functions.yaml").
- roely15mol: photos and firmware versions, tuya-cloudcutter issue #856.
- seb5594: values of this strip, button and IR pins, the light with a colour and a white mode.
