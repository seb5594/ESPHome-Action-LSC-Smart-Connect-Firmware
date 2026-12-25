# rgb_cct_strip

One light for an addressable RGB strip that also has cold and warm white LEDs. It offers a colour mode and a
white mode with colour temperature, like a PWM RGBCCT bulb, while addressable effects, music and sync keep
working on the RGB pixels.

Two kinds of strip are covered:

| White LEDs | Strip | Example |
|---|---|---|
| on white ICs | "RGBIC + CCTIC": RGB ICs and white ICs take turns on one data line | XXL LED Strip 3202086.3 |
| on PWM pins | RGB ICs on the data line, the white LEDs on two pins of their own | XXL LED Strip 3202086 |

## Why it is needed

Driven as a plain `beken_spi_led_strip`, an RGBIC + CCTIC strip shows a pattern instead of a colour: every
second IC is a white IC, which turns whatever colour it gets into a mix of cold and warm white. Red on all
pixels lights the RGB ICs red and the white ICs in one white tone, blue lights them in another one.

## How it works

The platform sits on top of the addressable light of the whole chain (`strip`, usually internal) and only
hands every second IC to ESPHome as a pixel:

```
IC        0     1      2     3      4     5      ...
kind      RGB   white  RGB   white  RGB   white
pixel     0            1            2
```

- **Colour mode** and every effect paint the RGB ICs. The white LEDs are off.
- **White mode** keeps the RGB ICs dark and writes the white tone into all white ICs: the cold LED on one
  channel of the IC, the warm LED on another one. Brightness and gamma are already in these levels, so the
  white ICs skip the colour correction of the strip.
- Transitions fade the values of the light, not pixel by pixel, so a white fade never lights an RGB IC.
- With a `power_supply` on the strip, the white LEDs keep it on as well.

## Example

```yaml
external_components:
  - source:
      type: git
      url: https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware
      path: Action LSC Smart Connect Firmware/components
    components: [rgb_cct_strip]

light:
  # The whole chain. Only the light below drives it.
  - platform: beken_spi_led_strip
    id: led_strip_ics
    internal: true
    pin: P16
    chipset: SM16703
    num_leds: 56
    channel_colors: BRG
    restore_mode: ALWAYS_OFF
    default_transition_length: 0s

  - platform: rgb_cct_strip
    name: LED Strip
    strip: led_strip_ics
    white_ics: odd
    cold_white_channel: blue
    warm_white_channel: red
    cold_white_color_temperature: 6500 K
    warm_white_color_temperature: 2700 K
```

White LEDs on two PWM pins instead:

```yaml
output:
  - platform: libretiny_pwm
    id: output_cold_white
    pin: P9
  - platform: libretiny_pwm
    id: output_warm_white
    pin: P24

light:
  - platform: rgb_cct_strip
    name: LED Strip
    strip: led_strip_ics
    cold_white: output_cold_white
    warm_white: output_warm_white
    cold_white_color_temperature: 6500 K
    warm_white_color_temperature: 2700 K
```

- `strip`: the addressable light of the chain.
- `white_ics` (`odd` or `even`): which ICs are white ones. `odd` means 1, 3, 5, ..., the chain starts with an
  RGB IC.
- `cold_white_channel`, `warm_white_channel` (`red`, `green` or `blue`, default `red` / `green`): the channel
  of a white IC that carries the cold and the warm LED, named after the colour ESPHome sends through it with
  the `channel_colors` of the strip. Cold and warm swapped? Swap these two.
- `cold_white`, `warm_white`: the outputs of the white LEDs, instead of `white_ics`.
- `cold_white_color_temperature`, `warm_white_color_temperature`: the colour temperatures of the white LEDs.
- `constant_brightness` (default `false`): like ESPHome's cwww lights. Without it both LEDs run at full power
  in the middle of the range.
- All options of an addressable light (`effects`, `color_correct`, `power_supply`, ...).

## Finding the values of a strip

1. Set `white_ics` and the channels to a guess and flash.
2. Pick a colour. If the white LEDs light up instead of the coloured ones, the white ICs are the other ones:
   swap `odd` and `even`.
3. Pick white at the coldest tone. If the warm LEDs light up, swap the two channels. If nothing or the wrong
   pair lights up, try the third channel.
4. Wrong colours on the RGB ICs are a matter of `channel_colors` of the strip, as with any LED strip.
