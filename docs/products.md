<!-- Written by tools/product_database.py, do not edit by hand. -->

# Lexicon of Action smart home products

Every product of Action's smart home brands (LSC Smart Connect, Battletron, Eurodomest) that this project knows,
with what its Tuya storage says: product key, schema, firmware versions, pins, datapoints. Sources, best first:

1. **First-hand dump**: a backup of a device in our hands (confirmed)
2. **Cloudcutter database**: entries of the [Tuya Cloudcutter database](https://github.com/tuya-cloudcutter/tuya-cloudcutter.github.io) (probable)
3. **Project**: the device files of this firmware (`docs/devices.md` has the list with status and downloads)

The meaning of the configuration keys is in the [lexicon of the keys](user_param_keys.md). Nothing secret is part of the
database: no keys or IDs of the Tuya cloud, no WiFi network.

87 products: 55 lights, 13 sockets and power strips, 1 sirens, 3 heaters, 15 other.

| Article | Product | Kind | Chip | Product key | Sources |
|---|---|---|---|---|---|
| 2578539 | LSC Smart Connect RGBCT Bulb | light | BK7231T / BK7231N | `keytg5kq8gvkv9dh` | project, catalog, cloudcutter |
| 2578539.1 | LED Bulb A60 E27 RGB | light | BK7231N |  | catalog |
| 3000267 | LSC Smart Connect Tunable White GU10 345 lm | light | BK7231T | `keytg5kq8gvkv9dh` | project, cloudcutter |
| 3000272 | LSC Smart Connect LED Bulb White Ambiance | light | BK7231T | `keytg5kq8gvkv9dh` | project, cloudcutter |
| 3000273 | LSC Smart Connect Tunable White E27 1400 lm | light | ESP8266 | `keytg5kq8gvkv9dh` | project, catalog, cloudcutter |
| 3000342 | LSC Smart Connect LED Light Strip RGB + CCT | light | BK7231T | `keyhk5cysq93xene`<br>`keynremrcjf97twe` | project, cloudcutter |
| 3000842 | Ceiling Light White Ambiance 20 W | light | ESP8266 |  | catalog |
| 3001686 | LSC Smart Connect Warm White Smart Filament E27 806 lm | light | BK7231T | `keytg5kq8gvkv9dh` | project, cloudcutter |
| 3001700 | LSC Smart Connect Warm White Smart Filament E27 806 lm | light | BK7231T | `keyx7semxnwsecug` | project, cloudcutter |
| 3001702 | LSC Smart Connect Warm White Ambiance Smart Filament E14 470 lm | light | BK7231T | `keytg5kq8gvkv9dh` | project, cloudcutter |
| 3003366 | LSC Smart Connect Outdoor Flood Light | light | BK7231T | `key3pw4guvnat9ad` | project, cloudcutter |
| 3004154 | LSC Smart Connect Mood Light | light | BK7231N | `keynremrcjf97twe`<br>`keys8pj5xkq8cmrm` | project, cloudcutter |
| 3004919 | LSC Smart Connect GU10 RGBCT Bulb | light | BK7231T | `keytg5kq8gvkv9dh` | project, catalog, cloudcutter |
| 3005364 | LSC Smart Connect WiFi Smart Outdoor Garden Lamp | light | BK7231T | `keytg5kq8gvkv9dh` | project, cloudcutter |
| 3005447 | Outdoor Wall Light up / down | light | ESP8266 |  | catalog |
| 3005457 | LSC Smart Connect Smart Outdoor LED Light Strip | light | BK7231N | `keynremrcjf97twe` | project, cloudcutter |
| 3006767 | LSC Smart Connect Tunable White Downlight 360 lm | light | BK7231T | `keytg5kq8gvkv9dh` | project, cloudcutter |
| 3006824 | Christmas Lights multicolour | light | ESP8266 |  | catalog |
| 3007213 | Ceiling Light RGB + CCT (first version) | light | BK7231N | `key8u54q9dtru5jw` | catalog, cloudcutter |
| 3007213.2 | LSC Smart Connect Ceiling Light | light | BK7231N |  | project |
| 3008407 | LSC Smart Connect LED Light Strip | light | BK7231N | `keyj3w8cmutjmwk5` | project, catalog, cloudcutter |
| 3009188 | LSC Smart Connect Outdoor Spotlights | light | BK7231N | `key8u54q9dtru5jw` | project, cloudcutter |
| 3017060 | Eurodomest HDMI Sync Box | light | BK7231N + ESP32 | `aceyfgaokqwk4nzj` | project, dump |
| 3200074 | LSC Smart Connect LED Filament Bulb | light | BK7231T |  | project |
| 3200654.1 | LSC Smart Connect Neon LED Strip | light | LN882H |  | project, dump |
| 3200719 | LSC Smart Connect Outdoor Flood Light RGBW | light | BK7231N | `key9at4j5jt39aaf` | project, cloudcutter |
| 3202086 | LSC Smart Connect XXL LED Strip (10 m) | light | BK7231N | `keyj3w8cmutjmwk5` | project, dump, cloudcutter |
| 3202086.2 | LSC Smart Connect XXL LED Strip (10 m) | light | BK7231N | `keyj3w8cmutjmwk5` | project, dump |
| 3202086.3 | LSC Smart Connect XXL LED Strip (10 m) | light | BK7231N |  | project |
| 3202653.1 | LSC Battletron Mousepad XXL | light | BK7231N | `keyj3w8cmutjmwk5` | project, dump |
| 3202821 | Battletron RGB Gaming LED Strip | light | BK7231N |  | catalog |
| 3203632.1 | LSC Smart Connect LED Strip (5 m) | light | BK7231N |  | project |
| 3204432 | LSC Smart Connect Mood Light | light | BK7231N | `keydhn7587yertgt` | project, cloudcutter |
| 3206306 | LSC Smart Connect Ceiling Lamp 1500 lm | light | BK7231N |  | project, cloudcutter |
| 3206528 | LSC Battletron Desk LED Strip (3 m) | light | BK7231N | `keyj3w8cmutjmwk5` | project, dump |
| 3207958 | LSC Battletron Light Bar | light | BK7231N |  | project, dump |
| 3208075 | E27 LED Bulbs multicolour (3 pack) | light | unknown |  | catalog |
| 3208076.1 | GU10 LED Bulbs (3 pack) | light | BK7231N |  | catalog |
| 3216802 | LSC Smart Connect Panel Lights | light | BK7231N | `keyj3w8cmutjmwk5` | project, dump |
| 3218147 | LSC Smart Connect Frameless Ceiling Light | light | BK7231N | `keyxfw4hcv4xw99k` | project, dump, dump |
| 3218153 | LSC Smart Connect LED Strip (20 m) | light | BK7231N |  | project |
| 3218223 | LSC Battletron Monitor LED Strip (90 cm) | light | BK7231N |  | project, dump |
| 3218382 | E27 LED Bulb warm white | light | unknown |  | catalog |
| 3219270 | LSC Smart Connect LED Strip (20 m) | light | BK7231N |  | project |
| 3221699 | LSC Smart Connect Floor Lamp | light | BK7238 |  | project |
| 3224757 | LSC Smart Connect Ceiling Skyscape Light | light | BK7238 + Tuya MCU |  | project, dump |
| 3225182 | LSC Smart Connect Aurora Desk Lamp | light | BK7238 | `keyys93savt95hcu` | project, dump |
| 3225458 | LSC Smart Connect Decorative Table Lamp | light | BK7238 | `keytfesxxsqewnqy` | project, dump |
| 3225765 | Eurodomest HDMI Sync Box (2nd generation) | light | BK7238 | `qlacxsuaivz6ucvj` | project, dump |
| 3225769 | LSC Smart Connect Wall Washer Light | light | BK7238 | `keyruxdxgav5kujk` | project, dump |
| 3225770 | LSC Smart Connect Smart LED Strip Kit | light | BK7238 | `keyruxdxgav5kujk` | project, dump |
| 3225778 | RGBIC + CCTIC LED Strip 10 m (24 W) | light | LN882H |  | catalog |
| 970702 | LED Spot MR16 RGBW | light | ESP8266 |  | catalog |
| 970719.1 | LSC Smart Connect LED Bulb A60 RGB + CCT | light | BK7231T |  | project |
| 970720 | LED Bulb C45 E14 RGBW | light | ESP8266 |  | catalog |
| - | LSC Smart Connect PIR Sensor | socket | ESP8266 |  | project, catalog, catalog, catalog, catalog, catalog, catalog, catalog, catalog, catalog, catalog, catalog |
| 2578677 | LSC Smart Connect Smart Plug | socket | BK7231N |  | project |
| 2578685 | LSC Smart Connect Smart Plug | socket | BK7231T / BK7231N | `abftp7lrx6vekuab`<br>`keyjup78v54myhan` | project, cloudcutter |
| 3004197 | Outdoor Plug with two sockets | socket | ESP8266 |  | catalog |
| 3004200 | Outdoor Plug with two sockets (newer) | socket | unknown | `keya4gvchmtapm8n` | catalog, cloudcutter |
| 3202087 | LSC Smart Connect Smart Plug with Energy Monitor | socket | BK7231N | `keyjup78v54myhan`<br>`keym9qkuywghyrvs` | project, dump, dump, cloudcutter |
| 3202087.1 | LSC Smart Connect Smart Plug with Energy Monitor | socket | BK7238 |  | project |
| 3202087.2 | LSC Smart Connect Power Plug 20 A with Energy Monitor | socket | BK7238 |  | project |
| 3202088 | LSC Smart Connect Smart Plug with Energy Monitor | socket | BK7231T | `keym9qkuywghyrvs` | project, dump |
| 3202887 | LSC Smart Connect Power Strip 3680 W | socket | BK7231N |  | project |
| 3202888 | LSC Smart Connect Power Strip 3680 W | socket | BK7231N |  | project |
| 3211131 | LSC Smart Connect Power Strip (3 Sockets + 2 USB) | socket | BK7231N | `keyjup78v54myhan` | project, dump, dump |
| 970762 | LSC Smart Connect Power Plug 2.0 | socket | BK7231T |  | project |
| 970772 | LSC Smart Connect Siren | siren | RTL8710BN |  | project |
| 0742978017955 | LSC Smart Connect IR Panel Heater 500 W | heater | RTL8720CF + Tuya MCU |  | project |
| 3012731 | Convector Heater 2000 W (older one, 2 heat settings, frost protection) | heater | unknown |  | catalog |
| 3207853 | LSC Smart Connect Convector Heater 2000 W | heater | unknown (BK7238 assumed) |  | project |
| 3006033 | Dimmer Switch | other | BK7231T |  | catalog |
| 3011633 | Pet Feeder with camera (4 l, night vision, 2-way audio) | other | unknown (Tuya camera) |  | catalog |
| 3207304 | Wall Dimmer | other | ECR6600 |  | catalog |
| 3007257 | 3007257 970729 Extra Warm White Ambiance Smart Filament E27 350Lumen | ? |  | `keytg5kq8gvkv9dh` | cloudcutter |
| 3202087.1-2 | Smart Plug with Energy Monitor | ? |  | `keykmm3rjyqy5r8p` | dump |
| 8435606703567 | 8435606703567 WOOX Smart Bulb Full Colour and White E14 470Lumen | ? |  | `keytg5kq8gvkv9dh` | cloudcutter |
| ? | Unidentified RGBCW light on a two-wire LED driver | ? |  | `keytfesxxsqewnqy` | dump |
| ? | Power Strip (4 sockets) | ? |  | `keyjup78v54myhan` | dump |
| ? | Device without a configuration (product key keycs439tffj9cw5) | ? |  | `keycs439tffj9cw5` | dump |
| ? | Light with extra raw datapoints (schema e1mo65kg) | ? |  |  | dump |
| ? | Strip-family device (product key keyj3w8cmutjmwk5, firmware 1.1.2) | ? |  | `keyj3w8cmutjmwk5` | dump |
| ? | LED Strip (60 LEDs, RGB + cold/warm white PWM) | ? |  |  | dump |
| ? | Single-colour bulb (white, category 0501) | ? |  | `keytg5kq8gvkv9dh` | dump |
| ? | Device with an own product key (pk inlakmu7zngkf35i) | ? |  | `inlakmu7zngkf35i` | dump |
| ? | Smart Outdoor Wall Light | ? |  | `key8u54q9dtru5jw` | cloudcutter |

## Lights

### 2578539 - LSC Smart Connect RGBCT Bulb

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: WBLC5
- Chip: BK7231T / BK7231N
- Known since: -
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/2578539%20-%20RGBCT%20Bulb.yaml)

**Cloudcutter database** (probable), 2578539 970719 RGBCT Bulb 2.9.27

- Chip: BK7231T
- Module: WBLC5
- Product key: `keytg5kq8gvkv9dh`
- Schema: `0000047fqb`
- Original hotspot: SmartLife
- Original firmware: 2.9.27

| Pin | Role | Key | Active |
|---|---|---|---|
| P24 | CLOCK | `iicscl` |  |
| P26 | DATA | `iicsda` |  |

Configuration: `category` = 0505, `cmod` = rgbcw, `dmod` = 6, `module` = WBLC5, `Jsonver` = 1.1.9

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.9
brightmax: 100
brightmin: 10
cagt: 10
category: 0505
cmod: rgbcw
colormax: 100
colormaxp: 100
colormin: 10
colorpfun: 1
crc: 15
cwmaxp: 100
cwtype: 0
dccur: 26
defbright: 100
defcolor: c
deftemp: 15
dmod: 6
drgbcur: 14
dwcur: 26
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
iicb: 2
iicc: 4
iicg: 0
iicr: 1
iicscl: 24
iicsda: 26
iicw: 3
mixway: 0
module: WBLC5
notdisturb: 0
onoffmode: 0
pmemory: 1
prodagain: 0
remdmode: 0
rgbt: 10
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 15
title20: 1
wfcfg: spcl_auto
wfct: 3
wt: 10
```

</details>

<details><summary>Datapoints (13)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
29 string rw maxlen 255
30 raw rw
31 raw rw
32 raw rw
41 bool rw
```

</details>

**Cloudcutter database** (probable), 2578539 970719 RGBCT Bulb 2.9.6

- Chip: BK7231T
- Module: WBLC9
- Product key: `keytg5kq8gvkv9dh`
- Schema: `000002k2v8`
- Original hotspot: SmartLife
- Original firmware: 2.9.6

| Pin | Role | Key | Active |
|---|---|---|---|
| P7 | WARM | `w_pin` | high |
| P8 | RED | `r_pin` | high |
| P9 | GREEN | `g_pin` | high |
| P24 | BLUE | `b_pin` | high |
| P26 | COLD | `c_pin` | high |

Configuration: `category` = 0505, `cmod` = rgbcw, `dmod` = 0, `pwmhz` = 1000, `module` = WBLC9, `Jsonver` = 1.1.9

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.9
b_lv: 1
b_pin: 24
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 26
cagt: 20
category: 0505
cmod: rgbcw
colormax: 100
colormin: 10
crc: 93
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 100
dmod: 0
g_lv: 1
g_pin: 9
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
module: WBLC9
onoffmode: 1
pmemory: 1
prodagain: 0
pwmhz: 1000
r_lv: 1
r_pin: 8
remdmode: 0
rgbt: 20
rstbr: 100
rstcor: c
rstnum: 3
rsttemp: 100
title20: 0
w_lv: 1
w_pin: 7
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (13)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
29 string wr maxlen 255
30 raw rw
31 raw rw
32 raw rw
41 bool rw
```

</details>

**Cloudcutter database** (probable), 2578539 970724 White And Color Ambiance E27 806Lumen

- Chip: BK7231T
- Module: WBLC5
- Product key: `keytg5kq8gvkv9dh`
- Schema: `0000035mj7`
- Original hotspot: SmartLife
- Original firmware: 2.9.16

| Pin | Role | Key | Active |
|---|---|---|---|
| P24 | CLOCK | `iicscl` |  |
| P26 | DATA | `iicsda` |  |

Configuration: `category` = 0505, `cmod` = rgbcw, `dmod` = 6, `module` = WBLC5, `Jsonver` = 1.1.9

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.9
brightmax: 90
brightmin: 10
cagt: 20
category: 0505
cmod: rgbcw
colormax: 90
colormin: 10
colorpfun: 0
crc: 116
cwmaxp: 100
cwtype: 0
dccur: 29
defbright: 100
defcolor: c
deftemp: 8
dmod: 6
drgbcur: 14
dwcur: 29
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 35
gmwg: 35
gmwr: 50
iicb: 2
iicc: 4
iicg: 0
iicr: 1
iicscl: 24
iicsda: 26
iicw: 3
mixway: 0
module: WBLC5
notdisturb: 0
onoffmode: 0
pmemory: 1
prodagain: 0
remdmode: 0
rgbt: 10
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 8
title20: 1
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (13)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
29 string rw maxlen 255
30 raw rw
31 raw rw
32 raw rw
41 bool rw
```

</details>

### 2578539.1 - LED Bulb A60 E27 RGB

- Brand: LSC Smart Connect
- Status in this project: no device file
- Chip: BK7231N

### 3000267 - LSC Smart Connect Tunable White GU10 345 lm

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: WBLC5
- Chip: BK7231T
- Known since: -
- from the Cloudcutter database
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000267%20-%20Tunable%20White%20GU10%20345%20lm.yaml)

**Cloudcutter database** (probable), 3000267 970700 Tunable White GU10 345Lumen

- Chip: BK7231T
- Module: WBLC5
- Product key: `keytg5kq8gvkv9dh`
- Schema: `0000035ip6`
- Original hotspot: SmartLife
- Original firmware: 2.9.16

| Pin | Role | Key | Active |
|---|---|---|---|
| P24 | WARM | `w_pin` | high |
| P26 | COLD | `c_pin` | high |

Configuration: `category` = 0502, `cmod` = cw, `dmod` = 0, `pwmhz` = 1000, `module` = WBLC5, `Jsonver` = 1.1.8

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.8
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 26
cagt: 20
category: 0502
cmod: cw
colormax: 100
colormin: 10
crc: 54
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 8
dmod: 0
module: WBLC5
onoffmode: 0
pmemory: 1
prodagain: 0
pwmhz: 1000
remdmode: 0
rgbt: 0
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 8
title20: 1
w_lv: 1
w_pin: 24
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (11)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
30 raw rw
31 raw rw
32 raw rw
41 bool rw
```

</details>

### 3000272 - LSC Smart Connect LED Bulb White Ambiance

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: on PCB / WB2L
- Chip: BK7231T
- Known since: 2020-12
- Other numbers: 970715, 970716
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000272%20-%20LED%20Bulb%20White%20Ambiance.yaml)

**Cloudcutter database** (probable), 3000272 970715 E27 WCW Bulb

- Chip: BK7231T
- Module: WB2L
- Product key: `keytg5kq8gvkv9dh`
- Schema: `000002k0ib`
- Original hotspot: SmartLife
- Original firmware: 1.1.2

| Pin | Role | Key | Active |
|---|---|---|---|
| P7 | WARM | `w_pin` | high |
| P8 | COLD | `c_pin` | high |

Configuration: `category` = 0502, `cmod` = cw, `dmod` = 0, `pwmhz` = 600, `module` = WB2L, `Jsonver` = 1.1.6

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.6
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 8
cagt: 10
category: 0502
cmod: cw
colormax: 100
colormin: 10
crc: 8
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 0
dmod: 0
module: WB2L
onoffmode: 1
pmemory: 1
prodagain: 0
pwmhz: 600
remdmode: 0
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 0
title20: 0
w_lv: 1
w_pin: 7
wfcfg: spcl_auto
wfct: 3
wt: 10
```

</details>

<details><summary>Datapoints (13)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
29 string wr maxlen 255
30 raw rw
31 raw rw
32 raw rw
33 raw rw
41 bool rw
```

</details>

**Cloudcutter database** (probable), 3000272 970716 Tunable White E27 806Lumen

- Chip: BK7231T
- Module: WBLC5
- Product key: `keytg5kq8gvkv9dh`
- Schema: `0000035lrj`
- Original hotspot: SmartLife
- Original firmware: 2.9.16

| Pin | Role | Key | Active |
|---|---|---|---|
| P24 | COLD | `c_pin` | high |
| P26 | WARM | `w_pin` | high |

Configuration: `category` = 0502, `cmod` = cw, `dmod` = 0, `pwmhz` = 1000, `module` = WBLC5, `Jsonver` = 1.1.8

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.8
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 24
cagt: 20
category: 0502
cmod: cw
colormax: 100
colormin: 10
crc: 119
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 8
dmod: 0
module: WBLC5
notdisturb: 0
onoffmode: 0
pmemory: 1
prodagain: 0
pwmhz: 1000
remdmode: 0
rgbt: 0
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 8
title20: 1
w_lv: 1
w_pin: 26
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (11)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
30 raw rw
31 raw rw
32 raw rw
41 bool rw
```

</details>

### 3000273 - LSC Smart Connect Tunable White E27 1400 lm

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: WB2L
- Chip: ESP8266
- Known since: -
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000273%20-%20Tunable%20White%20E27%201400%20lm.yaml)

**Cloudcutter database** (probable), 3000273 970717 Tunable White E27 1400Lumen

- Chip: BK7231T
- Module: WB2L
- Product key: `keytg5kq8gvkv9dh`
- Schema: `0000031h6x`
- Original hotspot: SmartLife
- Original firmware: 2.9.15

| Pin | Role | Key | Active |
|---|---|---|---|
| P7 | WARM | `w_pin` | high |
| P8 | COLD | `c_pin` | high |

Configuration: `category` = 0502, `cmod` = cw, `dmod` = 0, `pwmhz` = 600, `module` = WB2L, `Jsonver` = 1.1.8

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.8
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 8
cagt: 10
category: 0502
cmod: cw
colormax: 100
colormin: 10
crc: 84
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 0
dmod: 0
module: WB2L
notdisturb: 0
onoffmode: 1
pmemory: 1
prodagain: 0
pwmhz: 600
remdmode: 0
rgbt: 0
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 0
title20: 0
w_lv: 1
w_pin: 7
wfcfg: spcl_auto
wfct: 3
wt: 10
```

</details>

<details><summary>Datapoints (13)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
30 raw rw
31 raw rw
32 raw rw
33 raw rw
34 bool rw
41 bool rw
```

</details>

### 3000342 - LSC Smart Connect LED Light Strip RGB + CCT

<img src="https://tuya-cloudcutter.github.io/images/lsc-3000342-led-strip-v2.0.0.jpg" height="120" align="right">

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: on PCB
- Chip: BK7231T
- Known since: ~2022
- Other numbers: 970752
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3000342%20-%20LED%20Light%20Strip%20RGB%20%2B%20CCT.yaml)

**Cloudcutter database** (probable), 3000342 LED Strip v1.0.1

- Chip: BK7231N
- Module: CB3S
- Product key: `keyhk5cysq93xene`
- Schema: `000003iahf`
- Original hotspot: SmartLife
- Original firmware: 1.0.1

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | WARM | `w_pin` | high |
| P7 | COLD | `c_pin` | high |
| P8 | RED | `r_pin` | high |
| P9 | IR | `ir` |  |
| P14 | BUTTON | `k3pin_pin` | low |
| P20 | BUTTON | `k2pin_pin` | low |
| P22 | BUTTON | `key_pin` | low |
| P24 | GREEN | `g_pin` | high |
| P26 | BLUE | `b_pin` | high |

Configuration: `category` = 0505, `cmod` = rgbcw, `dmod` = 0, `pwmhz` = 1000, `module` = CB3S, `Jsonver` = 1.0.0

<details><summary>All keys of the configuration</summary>

```
0err: 70
1err: 40
Jsonver: 1.0.0
aging: 0
b_lv: 1
b_pin: 26
bitseq: 0
brightmax: 100
brightmin: 10
brightstep: 10
c_lv: 1
c_pin: 7
category: 0505
cmod: rgbcw
colormax: 100
colormin: 10
crc: 70
customcode: 255
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 50
dmod: 0
g_lv: 1
g_pin: 24
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
ir: 9
irfunc: 1
irk10fun: 13
irk10val: 18
irk11fun: 14
irk11val: 22
irk12fun: 38
irk12val: 77
irk13fun: 15
irk13val: 64
irk14fun: 16
irk14val: 76
irk15fun: 17
irk15val: 4
irk16fun: 62
irk16val: 0
irk17fun: 18
irk17val: 10
irk18fun: 19
irk18val: 30
irk19fun: 20
irk19val: 14
irk1fun: 60
irk1val: 9
irk20fun: 63
irk20val: 26
irk21fun: 21
irk21val: 28
irk22fun: 22
irk22val: 20
irk23fun: 23
irk23val: 15
irk24fun: 79
irk24val: 12
irk25fun: 86
irk25val: 80
irk26fun: 87
irk26val: 81
irk27fun: 88
irk27val: 82
irk28fun: 89
irk28val: 83
irk29fun: 90
irk29val: 84
irk2fun: 61
irk2val: 29
irk30fun: 91
irk30val: 85
irk31fun: 92
irk31val: 86
irk32fun: 93
irk32val: 87
irk33fun: 94
irk33val: 88
irk34fun: 95
irk34val: 89
irk35fun: 96
irk35val: 90
irk36fun: 97
irk36val: 91
irk3fun: 51
irk3val: 31
irk4fun: 1
irk4val: 13
irk5fun: 8
irk5val: 25
irk6fun: 9
irk6val: 27
irk7fun: 10
irk7val: 17
irk8fun: 50
irk8val: 21
irk9fun: 12
irk9val: 23
irnightt: 30
irstep: 10
ismusic: 0
k1dfunc: 0
k2dfunc: 0
k2lfunc: 0
k2pin_lv: 0
k2pin_pin: 20
k2sdir: 0
k2sfunc: 2
k3dfunc: 0
k3lfunc: 0
k3pin_lv: 0
k3pin_pin: 14
k3sfunc: 1
key_lv: 0
key_pin: 22
keyfunc: 1
keynumber: 36
knum: 3
ktime: 5
leaderr: 15
module: CB3S
notdisturb: 0
onoffmode: 0
pmemory: 1
pwmhz: 1000
r_lv: 1
r_pin: 8
remdmode: 0
rstbr: 50
rstcor: c
rstmode: 2
rstnum: 3
rsttemp: 50
scenespct: 5
scgmod: 0
sfunc: 3
starterr: 70
title20: 0
w_lv: 1
w_pin: 6
wfcfg: spcl_auto
wfct: 3
```

</details>

<details><summary>Datapoints (11)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
28 string wr maxlen 255
33 raw rw
41 bool rw
```

</details>

**Cloudcutter database** (probable), 3000342 LED Strip v2.0.0

- Chip: BK7231N
- Module: CBU
- Product key: `keynremrcjf97twe`
- Schema: `0000047qe4`
- Original hotspot: SmartLife
- Original firmware: 2.0.0

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | RED | `r_pin` | high |
| P7 | GREEN | `g_pin` | high |
| P8 | BLUE | `b_pin` | high |
| P9 | WARM | `w_pin` | high |
| P17 | BUTTON | `k4pin_pin` | low |
| P20 | BUTTON | `key_pin` | low |
| P23 | MIC | `micpin` |  |
| P24 | COLD | `c_pin` | high |
| P26 | IR | `ir` |  |

Configuration: `category` = 0505, `cmod` = rgbcw, `dmod` = 0, `pwmhz` = 1000, `module` = CBU, `Jsonver` = 1.0.4

<details><summary>All keys of the configuration</summary>

```
0err: 70
1err: 40
Jsonver: 1.0.4
adclimit: 2100
aging: 1
b_lv: 1
b_pin: 8
bitseq: 0
brightmax: 95
brightmem: 0
brightmin: 10
c_lv: 1
c_pin: 24
cagt: 30
category: 0505
cmod: rgbcw
colormax: 82
colormin: 10
crc: 126
customcode: 239
cwmaxp: 100
cwtype: 0
defbright: 50
defcolor: r
dmod: 0
g_lv: 1
g_pin: 7
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
ir: 26
irfunSet: [[2, '1c'], [3, '1d'], [58, '1e'], [59, '1f'], [8, '00'], [9, '01'], [10, '02'], [81, '03'], [21, '04'], [22, '05'], [23, '06'], [80, '07'], [38, '08'], [40, '09'], [43, '0a'], [63, '0b'], [50, '0e'], [48, '0d'], [45, '0c'], [62, '0f'], [92, 10], [93, 11], [91, 12], [94, 13], [108, 14], [109, 15], [110, 16], [111, 17]]
irfunc: 1
irkeytype: 1
irstep: 10
ismusic: 1
k1dfunc: 0
k4dfunc: 0
k4ldir: 0
k4lfunc: 0
k4pin_lv: 0
k4pin_pin: 17
k4sdir: 0
k4sfunc: 0
key_lv: 0
key_pin: 20
keyfunc: 1
knum: 1
ktime: 3
leaderr: 15
micpin: 23
micproc: 400
module: CBU
notdisturb: 0
onoffmode: 0
pairt: 180
pmemory: 1
prodagain: 1
pwmhz: 1000
r_lv: 1
r_pin: 6
remdmode: 0
rgbt: 30
rstbr: 30
rstcor: r
rstmode: 2
rstnum: 3
scenespct: 5
sensimax: 400
sensimin: 250
sfunc: 3
starterr: 70
title20: 0
w_lv: 1
w_pin: 9
wfcfg: spcl_auto
wfct: 3
wt: 30
```

</details>

<details><summary>Datapoints (10)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
28 string wr maxlen 255
42 string rw maxlen 255
```

</details>

### 3000842 - Ceiling Light White Ambiance 20 W

- Brand: LSC Smart Connect
- Status in this project: no device file
- Chip: ESP8266

### 3001686 - LSC Smart Connect Warm White Smart Filament E27 806 lm

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: WBLC5
- Chip: BK7231T
- Known since: -
- from the Cloudcutter database
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3001686%20-%20Warm%20White%20Smart%20Filament%20E27%20806%20lm.yaml)

**Cloudcutter database** (probable), 3001686 970709 Warm White Smart Filament E27 806Lumen

- Chip: BK7231T
- Module: WBLC5
- Product key: `keytg5kq8gvkv9dh`
- Schema: `000002326o`
- Original hotspot: SmartLife
- Original firmware: 2.9.6

| Pin | Role | Key | Active |
|---|---|---|---|
| P24 | WARM | `w_pin` | high |
| P26 | COLD | `c_pin` | high |

Configuration: `category` = 0502, `cmod` = cw, `dmod` = 0, `pwmhz` = 3000, `module` = WBLC5, `Jsonver` = 1.1.8

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.8
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 26
cagt: 20
category: 0502
cmod: cw
colormax: 100
colormin: 10
crc: 1
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 100
dmod: 0
module: WBLC5
onoffmode: 1
pmemory: 1
prodagain: 1
pwmhz: 3000
remdmode: 0
rgbt: 0
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 100
title20: 1
w_lv: 1
w_pin: 24
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (12)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
29 string wr maxlen 255
30 raw rw
31 raw rw
32 raw rw
41 bool rw
```

</details>

### 3001700 - LSC Smart Connect Warm White Smart Filament E27 806 lm

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: WB3L
- Chip: BK7231T
- Known since: -
- from the Cloudcutter database
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3001700%20-%20Warm%20White%20Smart%20Filament%20E27%20806%20lm.yaml)

**Cloudcutter database** (probable), 3001700 970739 Warm White Smart Filament E27 806Lumen

- Chip: BK7231T
- Module: WB3L
- Product key: `keyx7semxnwsecug`
- Schema: `0000020c4s`
- Original hotspot: SmartLife
- Original firmware: 1.0.4

| Pin | Role | Key | Active |
|---|---|---|---|
| P24 | WARM | `w_pin` | high |
| P26 | COLD | `c_pin` | high |

Configuration: `category` = 0502, `cmod` = cw, `dmod` = 0, `pwmhz` = 3000, `module` = WB3L, `Jsonver` = 1.1.6

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.6
brightmax: 100
brightmin: 5
c_lv: 1
c_pin: 26
cagt: 20
category: 0502
cmod: cw
colormax: 100
colormin: 10
crc: 73
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 100
dmod: 0
module: WB3L
onoffmode: 1
pmemory: 1
prodagain: 1
pwmhz: 3000
remdmode: 0
rgbt: 0
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 100
title20: 1
w_lv: 1
w_pin: 24
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (12)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
29 string wr maxlen 255
30 raw rw
31 raw rw
32 raw rw
101 bool rw
```

</details>

### 3001702 - LSC Smart Connect Warm White Ambiance Smart Filament E14 470 lm

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: WBLC5
- Chip: BK7231T
- Known since: -
- from the Cloudcutter database
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3001702%20-%20Warm%20White%20Ambiance%20Smart%20Filament%20E14%20470%20lm.yaml)

**Cloudcutter database** (probable), 3001702 970727 Warm White Ambiance Smart Filament E14 470Lumen

- Chip: BK7231T
- Module: WBLC5
- Product key: `keytg5kq8gvkv9dh`
- Schema: `0000023vfq`
- Original hotspot: SmartLife
- Original firmware: 2.9.6

| Pin | Role | Key | Active |
|---|---|---|---|
| P24 | WARM | `w_pin` | high |
| P26 | COLD | `c_pin` | high |

Configuration: `category` = 0502, `cmod` = cw, `dmod` = 0, `pwmhz` = 3000, `module` = WBLC5, `Jsonver` = 1.1.8

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.8
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 26
cagt: 20
category: 0502
cmod: cw
colormax: 100
colormin: 10
crc: 1
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 100
dmod: 0
module: WBLC5
onoffmode: 1
pmemory: 1
prodagain: 1
pwmhz: 3000
remdmode: 0
rgbt: 0
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 100
title20: 1
w_lv: 1
w_pin: 24
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (12)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
29 string wr maxlen 255
30 raw rw
31 raw rw
32 raw rw
41 bool rw
```

</details>

### 3003366 - LSC Smart Connect Outdoor Flood Light

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: WB3S
- Chip: BK7231T
- Known since: 2022-01
- the light only; the motion sensor is not set up. From the Cloudcutter database
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3003366%20-%20Outdoor%20Flood%20Light.yaml)

**Cloudcutter database** (probable), 3003366 Oudoor Flood Light

- Chip: BK7231T
- Module: WB3S
- Product key: `key3pw4guvnat9ad`
- Schema: `000001ywi7`
- Original hotspot: SmartLife
- Original firmware: 1.0.8

| Pin | Role | Key | Active |
|---|---|---|---|
| P1 | IR | `ir_pin` | high |
| P8 | COLD | `c_pin` | high |
| P9 | WARM | `w_pin` | high |
| P14 | LED | `led_pin` | high |

Configuration: `category` = 0502, `cmod` = cw, `dmod` = 0, `pwmhz` = 1000, `module` = WB3S, `Jsonver` = 1.1.0

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.0
alarm_lv: 1
alarm_pin: 7
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 8
cagt: 20
category: 0502
cmod: cw
colormax: 100
colormin: 10
cwmaxp: 200
cwtype: 0
daylight_limit: 0
defbright: 100
defcolor: c
deftemp: 100
detec_range: 0
dimm_lv: 0
dimm_mode: 1
dimm_time: 5
dmod: 0
h_sense_lv: 2
hold_lv: 100
hold_mode: 1
hold_time: 5
ir_func: 1
ir_lv: 1
ir_pin: 1
l_sense_lv: 9
led_lv: 1
led_pin: 14
m_sense_lv: 5
module: WB3S
onoffmode: 0
pairt: 6
pir_lv: 1
pir_mode: 1
pir_pin: 6
pmemory: 1
preheat_time: 5
prodagain: 0
pwmhz: 1000
relay_lv: 1
relay_pin: 24
remdmode: 0
resume_time: 5
rstbr: 50
rstcor: c
rstmode: 0
rstnum: 3
rsttemp: 100
sense_lv: 1
sense_pin: 26
sense_pwmhz: 1000
title20: 0
w_lv: 1
w_pin: 9
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (14)</summary>

```
20 bool rw
21 enum rw [white, colour]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
28 string wr maxlen 255
51 enum rw [auto, manual]
52 enum ro [pir, none]
53 enum rw [2000lux, 300lux, 50lux, 10lux, 5lux, now]
54 enum rw [low, middle, high]
55 value rw 5..3600 step 1 scale 0
56 bool rw
57 value ro 0..480 step 1 scale 0
58 value rw 1..480 step 1 scale 0
59 value rw 0..1000 step 1 scale 0
```

</details>

### 3004154 - LSC Smart Connect Mood Light

<img src="https://tuya-cloudcutter.github.io/images/lsc-3004154-970743-led-mood-light-bk7231n-v2.0.0.jpg" height="120" align="right">

- Brand: LSC Smart Connect
- Status in this project: tested
- Module: CB3S
- Chip: BK7231N
- Known since: 2021-11
- Other numbers: 970743
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3004154%20-%20Mood%20Light.yaml)

**Cloudcutter database** (probable), 3004154 970742 LED Mood Light BK7231T v1.1.6

- Chip: BK7231T
- Module: WB3S
- Product key: `keys8pj5xkq8cmrm`
- Schema: `000002q5yr`
- Original hotspot: SmartLife
- Original firmware: 1.1.6

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | BUTTON | `k4pin_pin` | low |
| P6 | WARM | `w_pin` | high |
| P8 | COLD | `c_pin` | high |
| P9 | RED | `r_pin` | high |
| P14 | BUTTON | `key_pin` | low |
| P24 | GREEN | `g_pin` | high |
| P26 | BLUE | `b_pin` | high |

Configuration: `category` = 0505, `cmod` = rgbcw, `dmod` = 0, `pwmhz` = 20000, `module` = WB3S, `Jsonver` = 1.1.6

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.6
aging: 1
b_lv: 1
b_pin: 26
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 8
cagt: 10
category: 0505
cmod: rgbcw
colormax: 100
colormin: 10
crc: 85
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 0
dmod: 0
g_lv: 1
g_pin: 24
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
irfunc: 0
ismusic: 0
k1dfunc: 3
k4dfunc: 0
k4ldir: 0
k4lfunc: 0
k4pin_lv: 0
k4pin_pin: 6
k4sdir: 0
k4sfunc: 0
key_lv: 0
key_pin: 14
keyfunc: 1
knum: 1
ktime: 5
module: WB3S
notdisturb: 0
onoffmode: 0
pairt: 18
pmemory: 1
prodagain: 0
pwmhz: 20000
r_lv: 1
r_pin: 9
remdmode: 0
rgbt: 10
rstbr: 50
rstcor: c
rstmode: 2
rstnum: 3
rsttemp: 0
sfunc: 8
standtime: 500
title20: 0
w_lv: 1
w_pin: 6
wfcfg: spcl_auto
wfct: 3
wt: 10
```

</details>

<details><summary>Datapoints (13)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
28 string wr maxlen 255
29 string wr maxlen 255
31 raw rw
32 raw rw
33 raw rw
```

</details>

**Cloudcutter database** (probable), 3004154 970743 LED Mood Light BK7231N v1.1.5

- Chip: BK7231N
- Module: CB3S
- Product key: `keynremrcjf97twe`
- Schema: `0000038gpt`
- Original hotspot: SmartLife
- Original firmware: 1.1.5

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | WARM | `w_pin` | high |
| P7 | COLD | `c_pin` | high |
| P8 | RED | `r_pin` | high |
| P14 | BUTTON | `key_pin` | low |
| P24 | GREEN | `g_pin` | high |
| P26 | BLUE | `b_pin` | high |

Configuration: `category` = 0505, `cmod` = rgbcw, `dmod` = 0, `pwmhz` = 20000, `module` = CB3S, `Jsonver` = 1.0.0

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.0.0
aging: 0
b_lv: 1
b_pin: 26
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 7
category: 0505
cmod: rgbcw
colormax: 100
colormin: 10
crc: 76
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 0
dmod: 0
g_lv: 1
g_pin: 24
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
irfunc: 0
ismusic: 0
k1dfunc: 3
key_lv: 0
key_pin: 14
keyfunc: 1
knum: 1
ktime: 5
module: CB3S
notdisturb: 0
onoffmode: 0
pmemory: 1
pwmhz: 20000
r_lv: 1
r_pin: 8
remdmode: 0
rstbr: 50
rstcor: c
rstmode: 2
rstnum: 3
rsttemp: 0
sfunc: 8
title20: 0
w_lv: 1
w_pin: 6
wfcfg: spcl_auto
wfct: 3
```

</details>

<details><summary>Datapoints (10)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
28 string wr maxlen 255
33 raw rw
```

</details>

**Cloudcutter database** (probable), 3004154 970743 LED Mood Light BK7231N v2.0.0

- Chip: BK7231N
- Module: CB3S
- Product key: `keynremrcjf97twe`
- Schema: `0000038gpt`
- Original hotspot: SmartLife
- Original firmware: 2.0.0

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | WARM | `w_pin` | high |
| P7 | COLD | `c_pin` | high |
| P8 | RED | `r_pin` | high |
| P14 | BUTTON | `key_pin` | low |
| P24 | GREEN | `g_pin` | high |
| P26 | BLUE | `b_pin` | high |

Configuration: `category` = 0505, `cmod` = rgbcw, `dmod` = 0, `pwmhz` = 20000, `module` = CB3S, `Jsonver` = 1.0.0

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.0.0
aging: 1
b_lv: 1
b_pin: 26
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 7
cagt: 10
category: 0505
cmod: rgbcw
colormax: 100
colormin: 10
crc: 89
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 0
dmod: 0
g_lv: 1
g_pin: 24
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
irfunc: 0
ismusic: 0
k1dfunc: 3
key_lv: 0
key_pin: 14
keyfunc: 1
knum: 1
ktime: 5
module: CB3S
notdisturb: 0
onoffmode: 0
pmemory: 1
prodagain: 0
pwmhz: 20000
r_lv: 1
r_pin: 8
remdmode: 0
rgbt: 10
rstbr: 50
rstcor: c
rstmode: 2
rstnum: 3
rsttemp: 0
sfunc: 8
title20: 0
w_lv: 1
w_pin: 6
wfcfg: spcl_auto
wfct: 3
wt: 10
```

</details>

<details><summary>Datapoints (10)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
28 string wr maxlen 255
33 raw rw
```

</details>

### 3004919 - LSC Smart Connect GU10 RGBCT Bulb

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: WBLC9
- Chip: BK7231T
- Known since: -
- Other numbers: 970706
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3004919%20-%20GU10%20RGBCT%20Bulb.yaml)

**Cloudcutter database** (probable), 3004919 GU10 RGBCT Bulb v2.9.16

- Chip: BK7231T
- Module: WBLC5
- Product key: `keytg5kq8gvkv9dh`
- Schema: `0000035lrl`
- Original hotspot: SmartLife
- Original firmware: 2.9.16

| Pin | Role | Key | Active |
|---|---|---|---|
| P24 | DATA | `iicsda` |  |
| P26 | CLOCK | `iicscl` |  |

Configuration: `category` = 0505, `cmod` = rgbcw, `dmod` = 3, `module` = WBLC5, `Jsonver` = 1.1.9

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.9
brightmax: 89
brightmin: 10
cagt: 20
category: 0505
cmod: rgbcw
colormax: 100
colormaxp: 100
colormin: 10
colorpfun: 0
crc: 40
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 8
dmod: 3
ehccur: 4
ehwcur: 3
gmkb: 80
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
iicb: 2
iicc: 4
iicg: 0
iicr: 1
iicscl: 26
iicsda: 24
iicw: 3
module: WBLC5
onoffmode: 0
pmemory: 1
prodagain: 0
remdmode: 0
rgbt: 10
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 8
title20: 1
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (13)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
29 string rw maxlen 255
30 raw rw
31 raw rw
32 raw rw
41 bool rw
```

</details>

**Cloudcutter database** (probable), 3004919 GU10 RGBCT Bulb v2.9.29

- Chip: BK7231T
- Module: WBLC5
- Product key: `keytg5kq8gvkv9dh`
- Schema: `eiv7qg`
- Original hotspot: SmartLife
- Original firmware: 2.9.29

| Pin | Role | Key | Active |
|---|---|---|---|
| P24 | DATA | `iicsda` |  |
| P26 | CLOCK | `iicscl` |  |

Configuration: `category` = 0505, `cmod` = rgbcw, `dmod` = 7, `module` = WBLC5, `Jsonver` = 1.1.9

<details><summary>All keys of the configuration</summary>

```
2235ccur: 1
2235wcur: 2
Jsonver: 1.1.9
brightmax: 87
brightmin: 10
cagt: 10
category: 0505
cmod: rgbcw
colormax: 100
colormaxp: 100
colormin: 10
colorpfun: 1
crc: 109
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 15
dmod: 7
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
iicb: 2
iicc: 4
iicg: 1
iicr: 0
iicscl: 26
iicsda: 24
iicw: 3
mixway: 0
module: WBLC5
notdisturb: 0
onoffmode: 0
pmemory: 1
prodagain: 0
remdmode: 0
rgbt: 10
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 15
title20: 1
wfcfg: spcl_auto
wfct: 3
wt: 10
```

</details>

<details><summary>Datapoints (20)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
28 string wr maxlen 255
29 string rw maxlen 255
30 raw rw
31 raw rw
32 raw rw
33 raw rw
34 bool rw
35 raw rw
41 bool rw
82 raw rw
209 raw rw
210 raw rw
```

</details>

**Cloudcutter database** (probable), 3004919 GU10 RGBCT Bulb v2.9.6

- Chip: BK7231T
- Module: WBLC9
- Product key: `keytg5kq8gvkv9dh`
- Schema: `000002fj85`
- Original hotspot: SmartLife
- Original firmware: 2.9.6

| Pin | Role | Key | Active |
|---|---|---|---|
| P7 | WARM | `w_pin` | high |
| P8 | RED | `r_pin` | high |
| P9 | GREEN | `g_pin` | high |
| P24 | BLUE | `b_pin` | high |
| P26 | COLD | `c_pin` | high |

Configuration: `category` = 0505, `cmod` = rgbcw, `dmod` = 0, `pwmhz` = 1000, `module` = WBLC9, `Jsonver` = 1.1.9

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.9
b_lv: 1
b_pin: 24
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 26
cagt: 20
category: 0505
cmod: rgbcw
colormax: 100
colormin: 10
crc: 93
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 100
dmod: 0
g_lv: 1
g_pin: 9
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
module: WBLC9
onoffmode: 1
pmemory: 1
prodagain: 0
pwmhz: 1000
r_lv: 1
r_pin: 8
remdmode: 0
rgbt: 20
rstbr: 100
rstcor: c
rstnum: 3
rsttemp: 100
title20: 0
w_lv: 1
w_pin: 7
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (13)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
29 string wr maxlen 255
30 raw rw
31 raw rw
32 raw rw
41 bool rw
```

</details>

### 3005364 - LSC Smart Connect WiFi Smart Outdoor Garden Lamp

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: WB2S
- Chip: BK7231T
- Known since: -
- from the Cloudcutter database
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3005364%20-%20WiFi%20Smart%20Outdoor%20Garden%20Lamp.yaml)

**Cloudcutter database** (probable), 3005364 970796 WiFi Smart Outdoor Garden Lamp

- Chip: BK7231T
- Module: WB2S
- Product key: `keytg5kq8gvkv9dh`
- Schema: `000002kcu7`
- Original hotspot: SmartLife
- Original firmware: 2.9.6

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | GREEN | `g_pin` | high |
| P7 | RED | `r_pin` | high |
| P8 | BLUE | `b_pin` | high |
| P24 | COLD | `c_pin` | high |
| P26 | WARM | `w_pin` | high |

Configuration: `category` = 0505, `cmod` = rgbcw, `dmod` = 0, `pwmhz` = 1000, `module` = WB2S, `Jsonver` = 1.1.8

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.8
b_lv: 1
b_pin: 8
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 24
cagt: 20
category: 0505
cmod: rgbcw
colormax: 100
colormaxp: 100
colormin: 10
colorpfun: 0
crc: 38
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 100
dmod: 0
g_lv: 1
g_pin: 6
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
module: WB2S
onoffmode: 1
pmemory: 1
prodagain: 0
pwmhz: 1000
r_lv: 1
r_pin: 7
remdmode: 0
rgbt: 20
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 100
title20: 0
w_lv: 1
w_pin: 26
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (12)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
29 string wr maxlen 255
30 raw rw
31 raw rw
32 raw rw
```

</details>

### 3005447 - Outdoor Wall Light up / down

- Brand: LSC Smart Connect
- Status in this project: no device file
- Chip: ESP8266

### 3005457 - LSC Smart Connect Smart Outdoor LED Light Strip

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: CBU
- Chip: BK7231N
- Known since: -
- from the Cloudcutter database
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3005457%20-%20Smart%20Outdoor%20LED%20Light%20Strip.yaml)

**Cloudcutter database** (probable), 3005457 Smart Outdoor LED Light Strip

- Chip: BK7231N
- Module: CBU
- Product key: `keynremrcjf97twe`
- Schema: `000003umpz`
- Original hotspot: SmartLife
- Original firmware: 2.0.0

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | RED | `r_pin` | high |
| P7 | GREEN | `g_pin` | high |
| P8 | BLUE | `b_pin` | high |
| P9 | COLD | `c_pin` | high |
| P20 | IR | `ir` |  |

Configuration: `category` = 0504, `cmod` = rgbc, `dmod` = 0, `pwmhz` = 5000, `module` = CBU, `Jsonver` = 1.0.2

<details><summary>All keys of the configuration</summary>

```
0err: 70
1err: 40
Jsonver: 1.0.2
aging: 1
b_lv: 1
b_pin: 8
bitseq: 0
brightmax: 100
brightmem: 0
brightmin: 10
c_lv: 1
c_pin: 9
cagt: 30
category: 0504
cmod: rgbc
colormax: 100
colormin: 10
crc: 48
customcode: 239
cwtype: 0
defbright: 50
defcolor: r
deftemp: 100
dmod: 0
g_lv: 1
g_pin: 7
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
ir: 20
irfunSet: [[60, '00'], [61, '01'], [3, '02'], [2, '03'], [8, '04'], [9, '05'], [10, '06'], [124, '07'], [117, '08'], [13, '09'], [14, '0a'], [91, '0b'], [15, '0c'], [16, '0d'], [17, '0e'], [90, '0f'], [118, 10], [19, 11], [20, 12], [92, 13], [21, 14], [22, 15], [23, 16], [93, 17]]
irfunc: 1
irkeytype: 1
irstep: 5
ismusic: 0
keyfunc: 0
leaderr: 15
module: CBU
notdisturb: 0
onoffmode: 1
pairt: 180
pmemory: 1
prodagain: 1
pwmhz: 5000
r_lv: 1
r_pin: 6
remdmode: 0
rgbt: 30
rstbr: 30
rstcor: r
rstnum: 3
rsttemp: 100
scenespct: 10
starterr: 70
title20: 0
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (8)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
28 string wr maxlen 255
```

</details>

### 3006767 - LSC Smart Connect Tunable White Downlight 360 lm

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: WB2S
- Chip: BK7231T
- Known since: -
- from the Cloudcutter database
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3006767%20-%20Tunable%20White%20Downlight%20360%20lm.yaml)

**Cloudcutter database** (probable), 3006767 970820 Tunable White Downlight 360Lumen

- Chip: BK7231T
- Module: WB2S
- Product key: `keytg5kq8gvkv9dh`
- Schema: `0000030ou5`
- Original hotspot: SmartLife
- Original firmware: 2.9.16

| Pin | Role | Key | Active |
|---|---|---|---|
| P24 | WARM | `w_pin` | high |
| P26 | COLD | `c_pin` | high |

Configuration: `category` = 0502, `cmod` = cw, `dmod` = 0, `pwmhz` = 600, `module` = WB2S, `Jsonver` = 1.1.8

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.8
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 26
cagt: 10
category: 0502
cmod: cw
colormax: 100
colormin: 10
crc: 113
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 0
dmod: 0
module: WB2S
notdisturb: 0
onoffmode: 0
pmemory: 1
prodagain: 0
pwmhz: 600
remdmode: 0
rgbt: 0
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 0
title20: 1
w_lv: 1
w_pin: 24
wfcfg: spcl_auto
wfct: 3
wt: 10
```

</details>

<details><summary>Datapoints (12)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
30 raw rw
31 raw rw
32 raw rw
33 raw rw
41 bool rw
```

</details>

### 3006824 - Christmas Lights multicolour

- Brand: LSC Smart Connect
- Status in this project: no device file
- Chip: ESP8266

### 3007213 - Ceiling Light RGB + CCT (first version)

- Brand: LSC Smart Connect
- Status in this project: no device file
- Chip: BK7231N

**Cloudcutter database** (probable), 3007213 970787 Ceiling Light

- Chip: BK7231N
- Module: CBLC5
- Product key: `key8u54q9dtru5jw`
- Schema: `000003csse`
- Original hotspot: SmartLife
- Original firmware: 1.2.16

| Pin | Role | Key | Active |
|---|---|---|---|
| P24 | DATA | `iicsda` |  |
| P26 | CLOCK | `iicscl` |  |

Configuration: `category` = 0505, `cmod` = rgbcw, `dmod` = 2, `module` = CBLC5, `Jsonver` = 1.1.9

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.9
brightmax: 100
brightmin: 10
cagt: 10
campere: 25
category: 0505
cmod: rgbcw
colormax: 100
colormin: 10
colorpfun: 0
crc: 103
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 32
dmod: 2
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
iicb: 0
iicc: 4
iicg: 1
iicr: 2
iicscl: 26
iicsda: 24
iicw: 3
mixway: 0
module: CBLC5
notdisturb: 0
onoffmode: 0
pmemory: 1
prodagain: 0
remdmode: 0
rgbt: 10
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 32
title20: 0
wampere: 70
wfcfg: spcl_auto
wfct: 3
wt: 10
```

</details>

<details><summary>Datapoints (13)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
29 string wr maxlen 255
30 raw rw
31 raw rw
32 raw rw
41 bool rw
```

</details>

### 3007213.2 - LSC Smart Connect Ceiling Light

- Brand: LSC Smart Connect
- Status in this project: tested
- Module: CB2S
- Chip: BK7231N
- Known since: ~2024
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3007213.2%20-%20Ceiling%20Light.yaml)

### 3008407 - LSC Smart Connect LED Light Strip

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: CBU
- Chip: BK7231N
- Known since: -
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3008407%20-%20LED%20Light%20Strip.yaml)

**Cloudcutter database** (probable), 3008407 LED Light Strip v1.0.14

- Chip: BK7231N
- Module: CBU
- Product key: `keyj3w8cmutjmwk5`
- Schema: `000004b4sr`
- Original hotspot: SmartLife
- Original firmware: 1.0.14

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | POWER | `ctrl_pin` | high |
| P7 | BUTTON | `key_pin` | low |
| P9 | WARM | `w_pin` | high |
| P16 | DATA | `mosi` |  |
| P23 | MIC | `micpin` |  |
| P24 | COLD | `c_pin` | high |
| P26 | IR | `irpin` |  |

Configuration: `category` = 0505, `cmod` = rgbcw, `LedNum` = 20, `totallen` = 500, `colororder` = 1, `pwmhz` = 1000, `module` = CBU, `Jsonver` = 1.0.5

<details><summary>All keys of the configuration</summary>

```
0err: 70
1err: 40
CS: 15
Jsonver: 1.0.5
LedNum: 20
SCL: 14
adclimit: 2400
aging: 1
bitseq: 0
brifollow: 1
brightmax: 70
brightmin: 10
brightstep: 20
c_lv: 1
c_pin: 24
cagt: 20
category: 0505
cdtime1: 60
cdtime2: 120
cdtime3: 180
cmod: rgbcw
colormax: 54
colormaxp: 100
colormin: 10
colororder: 1
colorpfun: 1
crc: 32
ctrl_lv: 1
ctrl_pin: 6
customcode: 00ef
defbright: 50
defcolor: r
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
irfunc: 1
irfunset: [[14, '1c'], [15, '1d'], [3, '1e'], [2, '1f'], [19, '00'], [23, '01'], [27, '02'], [95, '03'], [20, '04'], [22, '05'], [26, '06'], [96, '07'], [21, '08'], [25, '09'], [29, '0a'], [97, '0b'], [36, '0c'], [41, '0d'], [46, '0e'], [10, '0f'], [12, 10], [85, 11], [13, 12], [11, 13], [89, 14], [90, 15], [91, 16], [92, 17]]
irpin: 26
ismusic: 1
k1dfunc: 0
key_lv: 0
key_pin: 7
keyfunc: 1
knum: 1
ktime: 5
leaderr: 15
micpin: 23
micproc: 800
miso: 17
module: CBU
mosi: 16
onoffmode: 0
pairt: 180
pmemory: 1
prodagain: 1
pwmhz: 1000
remdmode: 0
rgbt: 20
rstbr: 50
rstcor: r
rstmode: 2
rstnum: 3
sensimax: 300
sensimin: 100
sfunc: 1
slidemod: 0
starterr: 30
title20: 0
totallen: 500
w_lv: 1
w_pin: 9
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (13)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
46 value ro 1..10000 step 1 scale 0
47 value ro 1..1024 step 1 scale 0
51 raw rw
52 raw rw
53 value rw 1..1000 step 1 scale 0
61 raw rw
```

</details>

**Cloudcutter database** (probable), 3008407 LED Light Strip v1.0.15

- Chip: BK7231N
- Module: CBU
- Product key: `keyj3w8cmutjmwk5`
- Schema: `000003vubl`
- Original hotspot: SmartLife
- Original firmware: 1.0.15

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | POWER | `ctrl_pin` | high |
| P7 | BUTTON | `k3pin_pin` | low |
| P9 | COLD | `c_pin` | high |
| P16 | DATA | `mosi` |  |
| P20 | IR | `irpin` |  |
| P22 | BUTTON | `k2pin_pin` | low |
| P23 | MIC | `micpin` |  |
| P24 | BUTTON | `key_pin` | low |

Configuration: `category` = 0504, `cmod` = rgbc, `LedNum` = 20, `totallen` = 500, `colororder` = 0, `pwmhz` = 5000, `module` = CBU, `Jsonver` = 1.0.3

<details><summary>All keys of the configuration</summary>

```
0err: 70
1err: 40
CS: 15
Jsonver: 1.0.3
LedNum: 20
MISO: 17
SCL: 14
adclimit: 2400
aging: 1
bitseq: 0
brifollow: 1
brightmax: 50
brightmin: 10
brightstep: 20
c_lv: 1
c_pin: 9
cagt: 30
category: 0504
cdtime1: 60
cdtime2: 120
cdtime3: 180
cdtime4: 240
cmod: rgbc
colormax: 60
colormaxp: 100
colormin: 10
colororder: 0
colorpfun: 1
crc: 17
ctrl_lv: 1
ctrl_pin: 6
customcode: d5d5
defbright: 100
defcolor: c
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
irfunc: 1
irfunset: [[14, '01'], [15, 27], [3, 56], [2, 51], [19, '08'], [23, 18], [27, 60], [62, 45], [20, 31], [22, 34], [26, '03'], [21, 32], [25, 33], [29, 22], [30, 13], [86, 30], [12, 41], [13, 17], [74, 40], [75, 57], [77, '07'], [34, '04'], [69, 14], [65, 23], [73, 39], [92, 42], [91, 25], [90, 46], [89, 16], [95, 15], [96, 24], [97, 53], [98, '06']]
irpin: 20
ismusic: 1
k1dfunc: 0
k2dfunc: 0
k2lfunc: 0
k2pin_lv: 0
k2pin_pin: 22
k2sfunc: 4
k3dfunc: 0
k3lfunc: 0
k3pin_lv: 0
k3pin_pin: 7
k3sfunc: 6
key_lv: 0
key_pin: 24
keyfunc: 1
knum: 3
ktime: 5
leaderr: 15
micpin: 23
micproc: 800
miso: 17
module: CBU
mosi: 16
onoffmode: 0
pairt: 180
pmemory: 1
prodagain: 1
pwmhz: 5000
remdmode: 0
rgbt: 30
rgbtoch: 220
rgbtocs: 0
rgbtowh: 35
rgbtows: 700
rstbr: 30
rstcor: r
rstmode: 2
rstnum: 3
sensimax: 300
sensimin: 100
sfunc: 1
slidemod: 0
starterr: 20
title20: 0
totallen: 500
wfcfg: spcl_auto
wfct: 3
```

</details>

<details><summary>Datapoints (12)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
24 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
46 value ro 1..10000 step 1 scale 0
47 value ro 1..1024 step 1 scale 0
51 raw rw
52 raw rw
53 value rw 1..1000 step 1 scale 1
61 raw rw
```

</details>

**Cloudcutter database** (probable), 3008407 LED Light Strip v1.0.18

- Chip: BK7231N
- Module: CBU
- Product key: `keyj3w8cmutjmwk5`
- Schema: `000004b4sr`
- Original hotspot: SmartLife
- Original firmware: 1.0.18

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | POWER | `ctrl_pin` | high |
| P7 | BUTTON | `key_pin` | low |
| P9 | WARM | `w_pin` | high |
| P16 | DATA | `mosi` |  |
| P23 | MIC | `micpin` |  |
| P24 | COLD | `c_pin` | high |
| P26 | IR | `irpin` |  |

Configuration: `category` = 0505, `cmod` = rgbcw, `LedNum` = 20, `totallen` = 500, `colororder` = 1, `pwmhz` = 1000, `module` = CBU, `Jsonver` = 1.0.5

<details><summary>All keys of the configuration</summary>

```
0err: 70
1err: 40
CS: 15
Jsonver: 1.0.5
LedNum: 20
SCL: 14
adclimit: 2400
aging: 1
bitseq: 0
brifollow: 1
brightmax: 70
brightmin: 10
brightstep: 20
c_lv: 1
c_pin: 24
cagt: 20
category: 0505
cdtime1: 60
cdtime2: 120
cdtime3: 180
cmod: rgbcw
colormax: 54
colormaxp: 100
colormin: 10
colororder: 1
colorpfun: 1
crc: 32
ctrl_lv: 1
ctrl_pin: 6
customcode: 00ef
defbright: 50
defcolor: r
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
irfunc: 1
irfunset: [[14, '1c'], [15, '1d'], [3, '1e'], [2, '1f'], [19, '00'], [23, '01'], [27, '02'], [95, '03'], [20, '04'], [22, '05'], [26, '06'], [96, '07'], [21, '08'], [25, '09'], [29, '0a'], [97, '0b'], [36, '0c'], [41, '0d'], [46, '0e'], [10, '0f'], [12, 10], [85, 11], [13, 12], [11, 13], [89, 14], [90, 15], [91, 16], [92, 17]]
irpin: 26
ismusic: 1
k1dfunc: 0
key_lv: 0
key_pin: 7
keyfunc: 1
knum: 1
ktime: 5
leaderr: 15
micpin: 23
micproc: 800
miso: 17
module: CBU
mosi: 16
onoffmode: 0
pairt: 180
pmemory: 1
prodagain: 1
pwmhz: 1000
remdmode: 0
rgbt: 20
rstbr: 50
rstcor: r
rstmode: 2
rstnum: 3
sensimax: 300
sensimin: 100
sfunc: 1
slidemod: 0
starterr: 30
title20: 0
totallen: 500
w_lv: 1
w_pin: 9
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (13)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
46 value ro 1..10000 step 1 scale 0
47 value ro 1..1024 step 1 scale 0
51 raw rw
52 raw rw
53 value rw 1..1000 step 1 scale 0
61 raw rw
```

</details>

### 3009188 - LSC Smart Connect Outdoor Spotlights

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: CB2L
- Chip: BK7231N
- Known since: -
- from the Cloudcutter database
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3009188%20-%20Outdoor%20Spotlights.yaml)

**Cloudcutter database** (probable), 3009188 Outdoor Spotlights

- Chip: BK7231N
- Module: CB2L
- Product key: `key8u54q9dtru5jw`
- Schema: `000003gw0m`
- Original hotspot: SmartLife
- Original firmware: 1.2.16

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | BLUE | `b_pin` | high |
| P7 | COLD | `c_pin` | high |
| P24 | GREEN | `g_pin` | high |
| P26 | RED | `r_pin` | high |

Configuration: `category` = 0504, `cmod` = rgbc, `dmod` = 0, `pwmhz` = 1000, `module` = CB2L, `Jsonver` = 1.0.0

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.0.0
b_lv: 1
b_pin: 6
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 7
cagt: 20
category: 0504
cmod: rgbc
colormax: 100
colormin: 10
colorpfun: 0
crc: 42
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 100
dmod: 0
g_lv: 1
g_pin: 24
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
module: CB2L
notdisturb: 0
onoffmode: 0
pmemory: 1
prodagain: 0
pwmhz: 1000
r_lv: 1
r_pin: 26
remdmode: 0
rgbt: 10
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 100
title20: 1
wfcfg: spcl_auto
wfct: 3
wt: 0
```

</details>

<details><summary>Datapoints (12)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
30 raw rw
31 raw rw
32 raw rw
33 raw rw
34 bool rw
```

</details>

### 3017060 - Eurodomest HDMI Sync Box

- Brand: Eurodomest
- Status in this project: tested
- Module: CBU
- Chip: BK7231N + ESP32
- Known since: 2025
- LED strip around the TV that follows the HDMI picture, zones for lights next to the TV
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3017060%20-%20Eurodomest%20HDMI%20Sync%20Box.yaml)

**First-hand dump** (confirmed)

- Chip: bk7231n
- Product key: `aceyfgaokqwk4nzj`
- Factory product: `aceyfgaokqwk4nzj`
- Schema: `er8l48`
- Original hotspot: SmartLife
- Versions: firmware 1.0.7, base 40.00, protocol 2.2, lan 3.3, cad 1.0.3, cd 1.0.0
- WiFi of the original firmware: was set up

No `user_param_key` in this backup: the pins are built into the firmware of the device.

<details><summary>Datapoints (15)</summary>

```
20 bool rw
21 enum rw [colour, scene, music, app_music]
24 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
51 raw rw
52 raw rw
61 raw rw
101 bool rw
107 value rw 1..8 step 1 scale 0
108 value rw 9..16 step 1 scale 0
109 value rw 1..8 step 1 scale 0
110 value rw 9..16 step 1 scale 0
111 enum rw [Strong, Medium, Weak]
112 enum rw [Strong, Medium, Weak]
```

</details>

> {'No user_param_key': 'the pins are built into the firmware (the project has them from the teardown, see the device file).'}

> The key of the Tuya cloud and the WiFi of the backup are not kept here.

### 3200074 - LSC Smart Connect LED Filament Bulb

- Brand: LSC Smart Connect
- Status in this project: untested
- Chip: BK7231T
- Known since: 2023-04
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3200074%20-%20LED%20Filament%20Bulb.yaml)

### 3200654.1 - LSC Smart Connect Neon LED Strip

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: on PCB
- Chip: LN882H
- Known since: ~2024
- colour zones through the project's own LN882H SPI driver, white channel with a LibreTiny fork that adds PWM for the LN882H
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3200654.1%20-%20Neon%20LED%20Strip.yaml)

**First-hand dump** (confirmed)

- Chip: ln882h
- WiFi of the original firmware: never set up

No `user_param_key` in this backup: the pins are built into the firmware of the device.

> {'This backup holds nothing of use': 'no configuration, no device info, no schema. The LN882H stores the Tuya data differently from the Beken chips (see tuya_profile.md).'}

Other keys of the storage: `tuya_seed`, `gw_ai`, `gw_wsm`

### 3200719 - LSC Smart Connect Outdoor Flood Light RGBW

<img src="https://tuya-cloudcutter.github.io/images/lsc-3200719-outdoor-flood-light.jpg" height="120" align="right">

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: CB2L
- Chip: BK7231N
- Known since: ~2023
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3200719%20-%20Outdoor%20Flood%20Light%20RGBW.yaml)

**Cloudcutter database** (probable), 3200719 Outdoor Flood Light

- Chip: BK7231N
- Module: CB2L
- Product key: `key9at4j5jt39aaf`
- Schema: `000004x6de`
- Original hotspot: SmartLife
- Original firmware: 1.3.22

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | BLUE | `b_pin` | high |
| P7 | COLD | `c_pin` | high |
| P24 | GREEN | `g_pin` | high |
| P26 | RED | `r_pin` | high |

Configuration: `category` = 0504, `cmod` = rgbc, `dmod` = 0, `pwmhz` = 1000, `module` = CB2L, `Jsonver` = 1.0.0

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.0.0
b_lv: 1
b_pin: 6
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 7
cagt: 20
category: 0504
cmod: rgbc
colormax: 100
colormin: 10
colorpfun: 0
crc: 42
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 100
dmod: 0
g_lv: 1
g_pin: 24
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
module: CB2L
notdisturb: 0
onoffmode: 0
pmemory: 1
prodagain: 0
pwmhz: 1000
r_lv: 1
r_pin: 26
remdmode: 0
rgbt: 10
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 100
title20: 1
wfcfg: spcl_auto
wfct: 3
wt: 0
```

</details>

<details><summary>Datapoints (11)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
31 raw rw
32 raw rw
33 raw rw
34 bool rw
```

</details>

### 3202086 - LSC Smart Connect XXL LED Strip (10 m)

<img src="https://tuya-cloudcutter.github.io/images/lsc-3202086-xxl-led-strip-v1.0.18.jpg" height="120" align="right">

- Brand: LSC Smart Connect
- Status in this project: untested
- Chip: BK7231N
- Known since: 2024-08
- first version
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml)

**First-hand dump from the OpenBeken project** (confirmed)

- Chip: bk7231n
- Module: CBU
- Product key: `keyj3w8cmutjmwk5`
- Factory product: `loviwk7hxqixrpsz`
- Schema: `000004re20`
- Original hotspot: SmartLife
- Versions: firmware 1.0.18, base 40.00, protocol 2.2, lan 3.3, cad 1.0.3, cd 1.0.0
- WiFi of the original firmware: was set up

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | POWER | `ctrl_pin` | high |
| P7 | BUTTON | `key_pin` | low |
| P9 | COLD | `c_pin` | high |
| P16 | DATA | `mosi` |  |
| P23 | MIC | `micpin` |  |
| P24 | WARM | `w_pin` | high |
| P26 | IR | `irpin` |  |

Configuration: `category` = 0505, `cmod` = rgbcw, `LedNum` = 40, `totallen` = 1000, `colororder` = 1, `pwmhz` = 1000, `module` = CBU, `Jsonver` = 1.0.5

<details><summary>All keys of the configuration</summary>

```
0err: 85
1err: 70
CS: 15
Jsonver: 1.0.5
LedNum: 40
SCL: 14
adclimit: 2400
aging: 1
bitseq: 0
brifollow: 0
brightmax: 87
brightmin: 10
brightstep: 20
c_lv: 1
c_pin: 9
cagt: 20
category: 0505
cdtime1: 60
cdtime2: 120
cdtime3: 180
cmod: rgbcw
colormax: 100
colormaxp: 100
colormin: 10
colororder: 1
colorpfun: 1
crc: 96
ctrl_lv: 1
ctrl_pin: 6
customcode: 00ef
defbright: 100
defcolor: r
gmkb: 72
gmkg: 72
gmkr: 75
gmwb: 75
gmwg: 70
gmwr: 100
irfunc: 1
irpin: 26
ismusic: 1
k1dfunc: 0
key_lv: 0
key_pin: 7
keyfunc: 1
knum: 1
ktime: 5
leaderr: 55
micpin: 23
micproc: 800
miso: 17
module: CBU
mosi: 16
onoffmode: 0
pairt: 180
pmemory: 1
prodagain: 0
pwmhz: 1000
remdmode: 0
rgbt: 20
rstbr: 50
rstcor: r
rstmode: 2
rstnum: 3
sensimax: 300
sensimin: 80
sfunc: 1
slidemod: 0
starterr: 55
title20: 0
totallen: 1000
w_lv: 1
w_pin: 24
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (13)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
46 value ro 1..10000 step 1 scale 0
47 value ro 1..1024 step 1 scale 0
51 raw rw
52 raw rw
53 value rw 1..1000 step 1 scale 0
61 raw rw
```

</details>

> Identical, key for key, to the Cloudcutter entries of the XXL LED Strip 3202086 (v1.0.0 and v1.0.18), so the article is certain.

> The first generation: SPI data on P16 plus two PWM white channels (c_pin P9, w_pin P24), supply enable P6, key P7, IR P26, microphone P23. The datapoints 46 and 47 (read only) are shared with the Battletron Monitor LED Strip, probably the microphone.

**Cloudcutter database** (probable), 3202086 XXL LED Strip v1.0.0

- Chip: BK7231N
- Module: CBU
- Product key: `keyj3w8cmutjmwk5`
- Schema: `000004re20`
- Original hotspot: SmartLife
- Original firmware: 1.0.0

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | POWER | `ctrl_pin` | high |
| P7 | BUTTON | `key_pin` | low |
| P9 | COLD | `c_pin` | high |
| P16 | DATA | `mosi` |  |
| P23 | MIC | `micpin` |  |
| P24 | WARM | `w_pin` | high |
| P26 | IR | `irpin` |  |

Configuration: `category` = 0505, `cmod` = rgbcw, `LedNum` = 40, `totallen` = 1000, `colororder` = 1, `pwmhz` = 1000, `module` = CBU, `Jsonver` = 1.0.5

<details><summary>All keys of the configuration</summary>

```
0err: 85
1err: 70
CS: 15
Jsonver: 1.0.5
LedNum: 40
SCL: 14
adclimit: 2400
aging: 1
bitseq: 0
brifollow: 0
brightmax: 87
brightmin: 10
brightstep: 20
c_lv: 1
c_pin: 9
cagt: 20
category: 0505
cdtime1: 60
cdtime2: 120
cdtime3: 180
cmod: rgbcw
colormax: 100
colormaxp: 100
colormin: 10
colororder: 1
colorpfun: 1
crc: 96
ctrl_lv: 1
ctrl_pin: 6
customcode: 00ef
defbright: 100
defcolor: r
gmkb: 72
gmkg: 72
gmkr: 75
gmwb: 75
gmwg: 70
gmwr: 100
irfunc: 1
irfunset: [[14, '1c'], [15, '1d'], [3, '1e'], [2, '1f'], [19, '00'], [23, '01'], [27, '02'], [95, '03'], [20, '04'], [22, '05'], [26, '06'], [96, '07'], [21, '08'], [25, '09'], [29, '0a'], [97, '0b'], [36, '0c'], [41, '0d'], [46, '0e'], [10, '0f'], [12, 10], [85, 11], [13, 12], [11, 13], [89, 14], [90, 15], [91, 16], [92, 17]]
irpin: 26
ismusic: 1
k1dfunc: 0
key_lv: 0
key_pin: 7
keyfunc: 1
knum: 1
ktime: 5
leaderr: 55
micpin: 23
micproc: 800
miso: 17
module: CBU
mosi: 16
onoffmode: 0
pairt: 180
pmemory: 1
prodagain: 0
pwmhz: 1000
remdmode: 0
rgbt: 20
rstbr: 50
rstcor: r
rstmode: 2
rstnum: 3
sensimax: 300
sensimin: 80
sfunc: 1
slidemod: 0
starterr: 55
title20: 0
totallen: 1000
w_lv: 1
w_pin: 24
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (13)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
46 value ro 1..10000 step 1 scale 0
47 value ro 1..1024 step 1 scale 0
51 raw rw
52 raw rw
53 value rw 1..1000 step 1 scale 0
61 raw rw
```

</details>

**Cloudcutter database** (probable), 3202086 XXL LED Strip v1.0.18

- Chip: BK7231N
- Module: CBU
- Product key: `keyj3w8cmutjmwk5`
- Schema: `000004re20`
- Original hotspot: SmartLife
- Original firmware: 1.0.18

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | POWER | `ctrl_pin` | high |
| P7 | BUTTON | `key_pin` | low |
| P9 | COLD | `c_pin` | high |
| P16 | DATA | `mosi` |  |
| P23 | MIC | `micpin` |  |
| P24 | WARM | `w_pin` | high |
| P26 | IR | `irpin` |  |

Configuration: `category` = 0505, `cmod` = rgbcw, `LedNum` = 40, `totallen` = 1000, `colororder` = 1, `pwmhz` = 1000, `module` = CBU, `Jsonver` = 1.0.5

<details><summary>All keys of the configuration</summary>

```
0err: 85
1err: 70
CS: 15
Jsonver: 1.0.5
LedNum: 40
SCL: 14
adclimit: 2400
aging: 1
bitseq: 0
brifollow: 0
brightmax: 87
brightmin: 10
brightstep: 20
c_lv: 1
c_pin: 9
cagt: 20
category: 0505
cdtime1: 60
cdtime2: 120
cdtime3: 180
cmod: rgbcw
colormax: 100
colormaxp: 100
colormin: 10
colororder: 1
colorpfun: 1
crc: 96
ctrl_lv: 1
ctrl_pin: 6
customcode: 00ef
defbright: 100
defcolor: r
gmkb: 72
gmkg: 72
gmkr: 75
gmwb: 75
gmwg: 70
gmwr: 100
irfunc: 1
irfunset: [[14, '1c'], [15, '1d'], [3, '1e'], [2, '1f'], [19, '00'], [23, '01'], [27, '02'], [95, '03'], [20, '04'], [22, '05'], [26, '06'], [96, '07'], [21, '08'], [25, '09'], [29, '0a'], [97, '0b'], [36, '0c'], [41, '0d'], [46, '0e'], [10, '0f'], [12, 10], [85, 11], [13, 12], [11, 13], [89, 14], [90, 15], [91, 16], [92, 17]]
irpin: 26
ismusic: 1
k1dfunc: 0
key_lv: 0
key_pin: 7
keyfunc: 1
knum: 1
ktime: 5
leaderr: 55
micpin: 23
micproc: 800
miso: 17
module: CBU
mosi: 16
onoffmode: 0
pairt: 180
pmemory: 1
prodagain: 0
pwmhz: 1000
remdmode: 0
rgbt: 20
rstbr: 50
rstcor: r
rstmode: 2
rstnum: 3
sensimax: 300
sensimin: 80
sfunc: 1
slidemod: 0
starterr: 55
title20: 0
totallen: 1000
w_lv: 1
w_pin: 24
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (13)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
46 value ro 1..10000 step 1 scale 0
47 value ro 1..1024 step 1 scale 0
51 raw rw
52 raw rw
53 value rw 1..1000 step 1 scale 0
61 raw rw
```

</details>

### 3202086.2 - LSC Smart Connect XXL LED Strip (10 m)

<img src="https://tuya-cloudcutter.github.io/images/lsc-3202086-xxl-led-strip-v1.0.18.jpg" height="120" align="right">

- Brand: LSC Smart Connect
- Status in this project: tested
- Chip: BK7231N
- Known since: 2025-11
- second version
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086.2%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml)

**First-hand dump from the OpenBeken project** (confirmed)

- Chip: bk7231n
- Module: CBU
- Product key: `keyj3w8cmutjmwk5`
- Factory product: `hsltadjcxvc7l2jk`
- Original hotspot: SmartLife
- Versions: firmware 1.1.8, base 40.00, protocol 2.3, lan 3.5, cad 1.0.5, cd 1.0.0, sub-MCU type 9 version 1.1.8
- WiFi of the original firmware: never set up

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | COLD | `c_pin` | high |
| P16 | DATA | `mosi` |  |
| P20 | BUTTON | `key_pin` | low |
| P22 | POWER | `ctrl_pin` | high |
| P23 | MIC | `micpin` |  |
| P24 | WARM | `w_pin` | high |
| P26 | IR | `irpin` |  |

Configuration: `category` = 0505, `cmod` = rgbcw, `LedNum` = 40, `totallen` = 1000, `colororder` = 1, `pwmhz` = 1000, `module` = CBU, `Jsonver` = 1.0.5

<details><summary>All keys of the configuration</summary>

```
0err: 70
1err: 40
CS: 15
Jsonver: 1.0.5
LedNum: 40
SCL: 14
adclimit: 1250
aging: 0
bitseq: 0
brifollow: 1
brightmax: 100
brightmin: 10
brightstep: 20
c_lv: 1
c_pin: 6
category: 0505
cdtime1: 60
cdtime2: 120
cdtime3: 180
cmod: rgbcw
colormax: 100
colormaxp: 100
colormin: 10
colororder: 1
colorpfun: 1
crc: 70
ctrl_lv: 1
ctrl_pin: 22
customcode: 00ff
defbright: 100
defcolor: c
deftemp: 100
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
irfunc: 1
irpin: 26
ismusic: 1
k1dfunc: 0
key_lv: 0
key_pin: 20
keyfunc: 1
knum: 1
ktime: 5
leaderr: 15
micpin: 23
micproc: 300
miso: 17
module: CBU
mosi: 16
onoffmode: 1
pairt: 180
pmemory: 1
pwmhz: 1000
remdmode: 0
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 100
rstmode: 2
sensimax: 750
sensimin: 50
sfunc: 1
slidemod: 2
starterr: 20
title20: 0
totallen: 1000
w_lv: 1
w_pin: 24
wfcfg: spcl_auto
wfct: 3
```

</details>

> The second version of the XXL LED Strip (40 LEDs, order RBG, supply P22, key P20, IR P26, microphone P23, SPI data P16). The Tuya configuration says c_pin 6 and w_pin 24: cold white on P6, warm white on P24. The device file had them the other way round (from the devices.esphome.io page, never tested) and was corrected to this backup.

> Article .2 is a reading: the pins match no other version, and the firmware 1.1.8 is newer than the 1.0.18 of the first version.

### 3202086.3 - LSC Smart Connect XXL LED Strip (10 m)

- Brand: LSC Smart Connect
- Status in this project: tested
- Module: CBU
- Chip: BK7231N
- Known since: 2025-11
- third version, see docs/devices/3202086.3
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202086.3%20-%20XXL%20LED%20Strip%20%2810%20m%29.yaml)

### 3202653.1 - LSC Battletron Mousepad XXL

- Brand: Battletron
- Status in this project: tested
- Chip: BK7231N
- Known since: -
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3202653.1%20-%20Battletron%20Mousepad%20XXL.yaml)

**First-hand dump** (confirmed)

- Chip: bk7231n
- Module: CBU
- Product key: `keyj3w8cmutjmwk5`
- Factory product: `abzh7n2iezjxzied`
- Schema: `e1motd28`
- Original hotspot: SmartLife
- Versions: firmware 1.3.1, base 40.00, protocol 2.3, lan 3.5, cad 1.0.5, cd 1.0.0, sub-MCU type 9 version 1.3.1
- WiFi of the original firmware: never set up

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | BUTTON | `key_pin` | low |
| P16 | DATA | `mosi` |  |

Configuration: `category` = 0503, `cmod` = rgb, `LedNum` = 12, `totallen` = 500, `colororder` = 0, `module` = CBU, `Jsonver` = 1.1.4

<details><summary>All keys of the configuration</summary>

```
CS: 15
Jsonver: 1.1.4
LedNum: 12
SCL: 14
aging: 0
brifollow: 0
brightstep: 20
category: 0503
cmod: rgb
colormax: 100
colormin: 10
colororder: 0
colorpfun: 0
crc: 8
defbright: 100
defcolor: b
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
irfunc: 0
ismusic: 0
k1dfunc: 0
key_lv: 0
key_pin: 6
keyfunc: 1
knum: 1
ktime: 5
lfunc: 1
miso: 17
module: CBU
mosi: 16
onoffmode: 0
pairt: 180
pmemory: 1
remdmode: 0
rstbr: 50
rstcor: b
rstmode: 0
rstnum: 3
sfunc: 4
slidemod: 0
title20: 0
totallen: 500
wfcfg: spcl_auto
wfct: 3
```

</details>

> Shares its product key and firmware (1.3.1) with the Panel Lights; what tells them apart is the user_param_key (c_pin, irpin, LedNum) and the factory product.

> No schema stored (never paired with the cloud).

Other keys of the storage: `ble_beaconkey`, `mcast.meta.syn`, `kv.meta.report`

### 3202821 - Battletron RGB Gaming LED Strip

- Brand: Battletron
- Status in this project: no device file
- Chip: BK7231N

### 3203632.1 - LSC Smart Connect LED Strip (5 m)

- Brand: LSC Smart Connect
- Status in this project: untested
- Chip: BK7231N
- Known since: 2025-09
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3203632.1%20-%20LED%20Strip%20%285%20m%29.yaml)

### 3204432 - LSC Smart Connect Mood Light

<img src="https://tuya-cloudcutter.github.io/images/lsc-3204432-moodlight-rgbw-bulb.jpg" height="120" align="right">

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: on PCB
- Chip: BK7231N
- Known since: ~2024
- newer version of the mood light
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3204432%20-%20Mood%20Light.yaml)

**Cloudcutter database** (probable), 3204432 Moodlight RGBW Bulb

- Chip: BK7231N
- Module: CBU
- Product key: `keydhn7587yertgt`
- Schema: `eu4aww`
- Original hotspot: SmartLife
- Original firmware: 2.0.0

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | RED | `r_pin` | high |
| P7 | GREEN | `g_pin` | high |
| P8 | BUTTON | `k2pin_pin` | low |
| P9 | BUTTON | `k3pin_pin` | low |
| P14 | BUTTON | `key_pin` | low |
| P23 | MIC | `micpin` |  |
| P24 | BLUE | `b_pin` | high |
| P26 | COLD | `c_pin` | high |

Configuration: `category` = 0504, `cmod` = rgbc, `dmod` = 0, `pwmhz` = 1000, `module` = CBU, `Jsonver` = 0.0.1

<details><summary>All keys of the configuration</summary>

```
Jsonver: 0.0.1
adclimit: 1600
aging: 0
b_lv: 1
b_pin: 24
brightmax: 90
brightmin: 10
c_lv: 1
c_pin: 26
category: 0504
cmod: rgbc
colormax: 100
colormin: 10
crc: 5
cwtype: 0
defbright: 70
defcolor: c
deftemp: 100
dmod: 0
g_lv: 1
g_pin: 7
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 90
gmwg: 90
gmwr: 90
irfunc: 0
ismusic: 1
k1dfunc: 0
k2dfunc: 0
k2lfunc: 0
k2pin_lv: 0
k2pin_pin: 8
k2sfunc: 7
k3dfunc: 0
k3lfunc: 0
k3pin_lv: 0
k3pin_pin: 9
k3sfunc: 12
key_lv: 0
key_pin: 14
keyfunc: 1
knum: 3
ktime: 5
micpin: 23
module: CBU
notdisturb: 0
onoffmode: 0
pmemory: 1
pwmhz: 1000
r_lv: 1
r_pin: 6
remdmode: 0
rstbr: 30
rstcor: b
rstmode: 1
rsttemp: 100
sfunc: 3
swgmod: 0
tempstep: 25
title20: 0
wfcfg: spcl_auto
wfct: 3
wgmod: 0
```

</details>

<details><summary>Datapoints (14)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
28 string wr maxlen 255
30 raw rw
31 raw rw
32 raw rw
33 raw rw
42 string rw maxlen 255
55 raw rw
```

</details>

### 3206306 - LSC Smart Connect Ceiling Lamp 1500 lm

<img src="https://tuya-cloudcutter.github.io/images/lsc-3206306-ceiling-light-v1.0.6.jpg" height="120" align="right">

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: on PCB
- Chip: BK7231N
- Known since: 2024-12
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3206306%20-%20Ceiling%20Lamp%201500%20lm.yaml)

**Cloudcutter database** (probable), 3206306 Ceiling Light v1.0.6

- Chip: BK7231N
- Module: CBU
- Schema: `fi8p6k`
- Original hotspot: SmartLife
- Original firmware: 1.0.6

| Pin | Role | Key | Active |
|---|---|---|---|
| P16 | DATA | `mosi` |  |
| P24 | WARM | `w_pin` | high |
| P26 | COLD | `c_pin` | high |

Configuration: `category` = 0505, `cmod` = rgbcw, `LedNum` = 12, `colororder` = 0, `pwmhz` = 4000, `module` = CBU, `Jsonver` = 1.0.4

<details><summary>All keys of the configuration</summary>

```
CS: 15
Jsonver: 1.0.4
LedNum: 12
MISO: 17
MOSI: 16
SCL: 14
aging: 1
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 26
cagt: 10
category: 0505
cmod: rgbcw
colormax: 100
colormaxp: 100
colormin: 10
colororder: 0
colorpfun: 1
crc: 111
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 30
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
ismusic: 0
miso: 17
module: CBU
mosi: 16
notdisturb: 1
onoffmode: 0
pairt: 180
pmemory: 1
prodagain: 0
pwmhz: 4000
remdmode: 0
rgbt: 10
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 30
segdim: 0
slidemod: 2
title20: 1
w_lv: 1
w_pin: 24
wfcfg: spcl_auto
wfct: 3
wt: 10
```

</details>

<details><summary>Datapoints (17)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
28 string wr maxlen 255
34 bool rw
52 raw rw
54 bool rw
55 enum rw [white, colour, scene, music]
56 raw rw
57 raw rw
61 raw rw
63 bool rw
```

</details>

### 3206528 - LSC Battletron Desk LED Strip (3 m)

- Brand: Battletron
- Status in this project: tested
- Chip: BK7231N
- Known since: 2024-12
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3206528%20-%20Battletron%20Desk%20LED%20Strip%20%283%20m%29.yaml)

**First-hand dump** (confirmed)

- Chip: bk7231n
- Module: CBU
- Product key: `keyj3w8cmutjmwk5`
- Factory product: `jwiudkdzdd7agu2o`
- Schema: `e1kvh474`
- Versions: firmware 1.3.1, base 40.00, protocol 2.3, lan 3.5, cad 1.0.5, cd 1.0.0, sub-MCU type 9 version 1.3.1
- WiFi of the original firmware: never set up

| Pin | Role | Key | Active |
|---|---|---|---|
| P7 | POWER | `ctrl_pin` | high |
| P16 | DATA | `mosi` |  |
| P23 | MIC | `micpin` |  |
| P24 | BUTTON | `key_pin` | low |
| P26 | IR | `irpin` |  |

Configuration: `category` = 0503, `cmod` = rgb, `LedNum` = 36, `totallen` = 500, `colororder` = 0, `module` = CBU, `Jsonver` = 1.1.4

<details><summary>All keys of the configuration</summary>

```
0err: 70
1err: 40
adclimit: 1200
aging: 0
beaconrc: 1
bitseq: 0
brifollow: 1
brightstep: 20
category: 0503
cdtime1: 5
cmod: rgb
colormax: 100
colormaxp: 100
colormin: 10
colororder: 0
colorpfun: 1
crc: 106
CS: 15
ctrl_lv: 1
ctrl_pin: 7
customcode: 00ff
defbright: 100
defcolor: r
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
irfunc: 1
irfunset: [[2
irpin: 26
ismusic: 1
Jsonver: 1.1.4
k1dfunc: 0
key_lv: 0
key_pin: 24
keyfunc: 1
knum: 1
ktime: 3
leaderr: 15
LedNum: 36
micpin: 23
micproc: 300
miso: 17
module: CBU
mosi: 16
notdisturb: 0
onoffmode: 0
pairt: 180
pmemory: 1
remdmode: 0
rstbr: 50
rstcor: r
rstmode: 2
rstnum: 3
SCL: 14
sensimax: 1000
sensimin: 850
sfunc: 1
slidemod: 0
starterr: 20
title20: 0
totallen: 500
wfcfg: prod
```

</details>

<details><summary>Datapoints (11)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
24 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
34 bool rw
47 value ro 1..1024 step 1 scale 0
51 raw rw
52 raw rw
53 value rw 1..1000 step 1 scale 0
61 raw rw
```

</details>

> First-hand backup of the owner (the file was named after the Neon strip, the content is this strip). It matches the device file pin for pin - data P16 (mosi), LED supply P7 (ctrl_pin, active high), the one key P24 (key_pin, knum 1, active low), IR receiver P26, microphone P23 - and 36 LEDs (LedNum), colour order 0, RGB (category 0503, cmod rgb).

> The remote (irfunset, NEC address 00ff, customcode) - Tuya function number and NEC command, the common 21-key remote - 2:45 3:46 95:47 19:44 23:40 27:43 20:07 24:15 29:09 21:16 26:19 30:0d 6:0c 85:18 7:5e 94:08 5:1c 93:5a. What the function numbers do is not documented; the device file lists the codes.

> Microphone settings of the original firmware - sensimin 850, sensimax 1000, adclimit 1200, micproc 300.

> The schema adds 34 (bool), 47 (value 1..1024, read only, probably the number of LEDs) and 53 (value 1..1000) to the standard light datapoints; their meaning is a guess.

Other keys of the storage: `em_sys_env`, `mf_test_close`, `timer_arr`, `tls_ca_cnt`, `wf_start_md`

### 3207958 - LSC Battletron Light Bar

- Brand: Battletron
- Status in this project: tested
- Module: on PCB
- Chip: BK7231N
- Known since: ~2025
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3207958%20-%20Battletron%20Light%20Bar.yaml)

**First-hand dump** (confirmed)

- Chip: bk7231n
- Schema: `fqiu7g`
- WiFi of the original firmware: never set up

No `user_param_key` in this backup: the pins are built into the firmware of the device.

> This backup holds no device info and no configuration, only a schema name (fqiu7g, empty) - the device was never set up with the cloud. The pins are built into the firmware.

Other keys of the storage: `fqiu7g`, `em_sys_env`, `kv.meta.report`, `localkey.meta.syn`

### 3208075 - E27 LED Bulbs multicolour (3 pack)

- Brand: LSC Smart Connect
- Status in this project: no device file
- Chip: unknown

### 3208076.1 - GU10 LED Bulbs (3 pack)

- Brand: LSC Smart Connect
- Status in this project: no device file
- Chip: BK7231N

### 3216802 - LSC Smart Connect Panel Lights

- Brand: LSC Smart Connect
- Status in this project: tested
- Module: CBU
- Chip: BK7231N
- Known since: 2025-08
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3216802%20-%20Panel%20Lights.yaml)

**First-hand dump** (confirmed)

- Chip: bk7231n
- Module: CBU
- Product key: `keyj3w8cmutjmwk5`
- Factory product: `duxmr5beo0hrowle`
- Original hotspot: SmartLife
- Versions: firmware 1.3.1, base 40.00, protocol 2.3, lan 3.5, cad 1.0.5, cd 1.0.0, sub-MCU type 9 version 1.3.1
- WiFi of the original firmware: never set up

| Pin | Role | Key | Active |
|---|---|---|---|
| P16 | DATA | `mosi` |  |
| P24 | COLD | `c_pin` | high |
| P26 | IR | `irpin` |  |
| P28 | BUTTON | `key_pin` | low |

Configuration: `category` = 0504, `cmod` = rgbc, `LedNum` = 12, `totallen` = 500, `colororder` = 0, `pwmhz` = 1000, `module` = CBU, `Jsonver` = 1.0.6

<details><summary>All keys of the configuration</summary>

```
0err: 70
1err: 40
CS: 15
Jsonver: 1.0.6
LedNum: 12
SCL: 14
aging: 1
beaconrc: 1
bitseq: 0
brifollow: 1
brightmax: 100
brightmin: 10
brightstep: 10
c_lv: 1
c_pin: 24
cagt: 10
category: 0504
cdtime1: 1
cmod: rgbc
colormax: 100
colormaxp: 100
colormin: 10
colororder: 0
colorpfun: 1
crc: 98
customcode: 00ef
defbright: 100
defcolor: c
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
irfunc: 1
irfunset: [[1,17],[5,'00'],[95,'01'],[14,'02'],[15,'03'],[86,'07'],[85,'0b'],[12,'0f'],[13,13],[19,'04'],[23,'05'],[27,'06'],[62,12],[48,10],[52,11],[21,'08'],[25,'09'],[31,'0a'],[61,'0c'],[65,'0d'],[66,'0e']]
irpin: 26
ismusic: 0
k1dfunc: 3
key_lv: 0
key_pin: 28
keyfunc: 1
knum: 1
ktime: 5
leaderr: 15
miso: 17
module: CBU
mosi: 16
notdisturb: 0
onoffmode: 0
pairt: 60
pmemory: 1
prodagain: 0
pwmhz: 1000
remdmode: 0
rgbt: 10
rgbtoch: 220
rgbtocs: 0
rgbtowh: 35
rgbtows: 700
rstbr: 50
rstcor: c
rstmode: 1
sfunc: 5
slidemod: 0
starterr: 20
title20: 0
totallen: 500
wfcfg: spcl_auto
wfct: 3
```

</details>

> Matches the device file (button P28, IR P26, data P16, 12 LEDs, white channel P24).

> Product key and firmware as the Mousepad XXL, other configuration; the schema is not stored (the s_id is empty).

### 3218147 - LSC Smart Connect Frameless Ceiling Light

- Brand: LSC Smart Connect
- Status in this project: tested
- Module: CBU
- Chip: BK7231N
- Known since: ~2025
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218147%20-%20Frameless%20Ceiling%20Light.yaml)

**First-hand dump** (confirmed)

- Chip: bk7231n

No `user_param_key` in this backup: the pins are built into the firmware of the device.

<details><summary>Datapoints (14)</summary>

```
20 bool rw    # switch_led: on/off
21 enum rw [white, colour, scene, music]    # work_mode: operating mode
22 value rw 10..1000 step 1 scale 0    # bright_value: white brightness
23 value rw 0..1000 step 1 scale 0    # temp_value: colour temperature
24 string rw maxlen 255    # colour_data: colour (HSV string)
25 string rw maxlen 255    # scene_data: scene
26 value rw 0..86400 step 1 scale 0    # countdown: countdown in seconds
27 string wr maxlen 255    # music_data: music data
28 string wr maxlen 255    # control_data: real-time control
29 string wr maxlen 255    # debug_data: gamma debug
31 raw rw    # sleep_mode: fall-asleep programme
32 raw rw    # wakeup_mode: wake-up programme
33 raw rw    # power_memory: behaviour after a power loss
34 bool rw    # do_not_disturb: do-not-disturb mode
```

</details>

> Predecessor of the Ceiling Skyscape Light. The datapoints (id, type, mode, limits) are from a backup of the owner. The names are the Tuya standard codes for these ids (the schema does not store a name), so they are a mapping, not a read value.

> Same set as the Skyscape without 54 63 64 65 and with the standard light datapoints 22, 23, 25, 29, 31 to 33, because the Skyscape hands the whole job to a Tuya MCU.

**First-hand dump from the OpenBeken project** (confirmed)

- Chip: bk7231n
- Product key: `keyxfw4hcv4xw99k`
- Factory product: `meab2mizwcpzio9u`
- Schema: `e1msozj0`
- Original hotspot: SmartLife
- Versions: firmware 1.0.3, base 40.00, protocol 2.3, lan 3.5, cad 1.0.5, cd 1.0.0, sub-MCU type 9 version 1.0.3
- WiFi of the original firmware: never set up

No `user_param_key` in this backup: the pins are built into the firmware of the device.

<details><summary>Datapoints (14)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
28 string wr maxlen 255
29 string wr maxlen 255
31 raw rw
32 raw rw
33 raw rw
34 bool rw
```

</details>

> The article is an assumption: the datapoints (14, ids 20 to 29 and 31 to 34) are exactly those of the Frameless Ceiling Light backup, and no other product we know has this set. The backup holds no user_param_key, the pins are built into the firmware (the project has them from other sources, see the device file).

### 3218153 - LSC Smart Connect LED Strip (20 m)

- Brand: LSC Smart Connect
- Status in this project: untested
- Chip: BK7231N
- Known since: -
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218153%20-%20LED%20Strip%20%2820%20m%29.yaml)

### 3218223 - LSC Battletron Monitor LED Strip (90 cm)

- Brand: Battletron
- Status in this project: tested
- Module: CBU
- Chip: BK7231N
- Known since: -
- pins from the configuration of its original firmware
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3218223%20-%20Battletron%20Monitor%20LED%20Strip%20%2890%20cm%29.yaml)

**First-hand dump** (confirmed)

- Chip: bk7231n
- Schema: `e1mofpmk`
- WiFi of the original firmware: never set up

No `user_param_key` in this backup: the pins are built into the firmware of the device.

<details><summary>Datapoints (11)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
24 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
46 value ro 1..10000 step 1 scale 0
47 value ro 1..1024 step 1 scale 0
51 raw rw
52 raw rw
53 value rw 1..1000 step 1 scale 0
61 raw rw
```

</details>

> Datapoints 46 and 47 (read only, 1..10000 and 1..1024) are not in the other strips; they look like sensor values of the microphone (guess).

> No device info and no configuration in this backup, the pins are built into the firmware.

Other keys of the storage: `ble_beaconkey`, `mcast.meta.syn`

### 3218382 - E27 LED Bulb warm white

- Brand: LSC Smart Connect
- Status in this project: no device file
- Chip: unknown

### 3219270 - LSC Smart Connect LED Strip (20 m)

- Brand: LSC Smart Connect
- Status in this project: untested
- Chip: BK7231N
- Known since: -
- same strip as 3218153
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3219270%20-%20LED%20Strip%20%2820%20m%29.yaml)

### 3221699 - LSC Smart Connect Floor Lamp

- Brand: LSC Smart Connect
- Status in this project: untested
- Chip: BK7238
- Known since: -
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3221699%20-%20Floor%20Lamp.yaml)

### 3224757 - LSC Smart Connect Ceiling Skyscape Light

- Brand: LSC Smart Connect
- Status in this project: tested
- Chip: BK7238 + Tuya MCU
- Known since: 2026-05
- 8 scenes of the app + 5 guessed ones, scene explorer
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3224757%20-%20Ceiling%20Skyscape%20Light.yaml)

**First-hand dump** (confirmed)

- Chip: bk7238
- Factory product: `0wafbgj0knrntpim`
- Schema: `e1ne00ho`
- Original hotspot: SmartLife
- Tuya MCU at 9600 baud
- WiFi of the original firmware: never set up

No `user_param_key` in this backup: the pins are built into the firmware of the device.

<details><summary>Datapoints (12)</summary>

```
20 bool rw
21 enum rw [sky, music, white, colour, scene, diy]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
34 bool rw
54 bool rw
63 bool rw
64 raw rw
65 bool rw
```

</details>

> The device info (gw_di) is missing in this backup, so the product key is not known; the schema is found by its shape.

> A Tuya MCU does the work (baud_cfg 9600), the module has no pins of its own in the configuration.

### 3225182 - LSC Smart Connect Aurora Desk Lamp

- Brand: LSC Smart Connect
- Status in this project: untested
- Chip: BK7238
- Known since: -
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225182%20-%20Aurora%20Desk%20Lamp.yaml)

**First-hand dump** (confirmed)

- Chip: bk7238
- Product key: `keyys93savt95hcu`
- Factory product: `qjfe3uha8xfvn99b`
- Schema: `e1o3bj2o`
- Original hotspot: SmartLife
- Versions: firmware 0.0.38, base 40.00, protocol 2.3, lan 3.5, cad 1.0.5, cd 1.0.0, sub-MCU type 9 version 0.0.38
- WiFi of the original firmware: was set up

No `user_param_key` in this backup: the pins are built into the firmware of the device.

<details><summary>Datapoints (18)</summary>

```
20 bool rw switch_led
21 enum rw work_mode [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0 bright_value
23 value rw 0..1000 step 1 scale 0 temp_value
24 string rw maxlen 255 colour_data
26 value rw 0..86400 step 1 scale 0 countdown
27 string wr maxlen 255 music_data
28 string wr maxlen 255 control_data
101 bool rw up_light
102 bool rw mid_light
103 bool rw down_light
104 enum rw up_light_mode [1, 2, 3, 4, 5, 6, 7, 8]
105 raw rw local_music
106 enum rw mode_switch [colour, mode]
107 enum rw music_mode [1, 2, 3, 4, 5, 6]
108 value rw 1..100 step 1 scale 0 music_speed
109 value ro 0..1440 step 1 scale 0 countdown_time
110 value rw 10..1000 step 1 scale 0 up_bright
```

</details>

> Category dd (strip light) in the schema service, the standard datapoints 20..28 plus three lighting zones (101 up, 102 mid, 103 down) with their own modes and an upper brightness (110).

> The storage has no user_param_key and no schema (never paired), the pins are built into the original firmware. The schema comes from the schema service (docs/products/schemas/e1o3bj2o.json).

> No Tuya MCU does the work: the Dynamic firmware and a Tuya MCU light got no answer on P10/P11, the BK7238 drives the LEDs itself. Pins found with the pin test firmware (lib/dump/pin_test.yaml), each tried by hand: the projection on the ceiling red P7, green P26, blue P6, white P24 (RGBW, PWM); the centre of the head is addressable LEDs on P16 with the supply P22 (independent of the PWM channels); base light cold white P9, warm white P8; IR receiver P23. Keys: P20 (mode) and P28 (power) as ADC lines, at rest 1.56 V and 2.45 V, a press pulls them to 0 V (power takes P20 down too); as plain digital inputs they never changed. The original firmware's pins are built into it (no user_param_key).

Other keys of the storage: `ap_info_v2`, `em_sys_env`, `gw_ai`, `gw_bi`, `gw_di`, `gw_wsm`, `is_stride`, `kv.ccode.avtive`, `kv.ccode.mf`, `last_reset_info_new`, `rcs.active`, `timer_arr`, `tls_ca_cnt`, `wf_start_md`

### 3225458 - LSC Smart Connect Decorative Table Lamp

- Brand: LSC Smart Connect
- Status in this project: untested
- Chip: BK7238
- Known since: -
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225458%20-%20Table%20Lamp.yaml)

**First-hand dump** (confirmed)

- Chip: bk7238
- Module: T1-U-HL
- Product key: `keytfesxxsqewnqy`
- Versions: firmware 1.0.43
- WiFi of the original firmware: was set up

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | CLOCK | `iicscl` |  |
| P26 | DATA | `iicsda` |  |

Configuration: `cmod` = rgbcw, `dmod` = 6, `module` = T1-U-HL, `Jsonver` = 1.0.0

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.0.0
brightmin: 10
gmwb: 75
title20: 1
gmwg: 70
wfcfg: spcl_auto
colormin: 10
pmemory: 1
gmkb: 60
pairt: 18
cmod: rgbcw
mixway: 0
cwtype: 0
rstbr: 50
remote_switch: 1
control_priority: 1
colormax: 100
iicw: 3
notdisturb: 0
module: T1-U-HL
iicsda: 26
cwmaxp: 100
dmod: 6
iicc: 4
brightmax: 100
iicg: 1
wfct: 10
iicr: 2
defbright: 100
rstcor: r
rstnum: 3
deftemp: 100
bleonoff: 1
dccur: 14
iicb: 0
iicscl: 6
wt: 20
onofftime: 800
prodagain: 0
remdmode: 3
cagt: 20
drgbcur: 12
colorpfun: 0
gmwr: 1
```

</details>

> Confirms the device file: clock P6 and data P26 (iicscl, iicsda), dmod 6 (a driver on two wires), currents drgbcur 12 and dccur 14, cmod rgbcw. The channels iicr 2, iicg 1, iicb 0, iicc 4, iicw 3 count from 0.

> No datapoint schema stored in the backup. The first run of the Dynamic firmware 2.0.2 did not find it: the device was not in its list yet (the detection had no pin roles for the two-wire driver).

### 3225765 - Eurodomest HDMI Sync Box (2nd generation)

- Brand: Eurodomest
- Status in this project: untested
- Module: T1 (BK7238)
- Chip: BK7238
- Known since: ~2026
- second generation of the HDMI Sync Box: pins read from the code of its original firmware
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225765%20-%20Eurodomest%20HDMI%20Sync%20Box%20%282nd%20generation%29.yaml)

**First-hand dump** (confirmed)

- Chip: bk7238
- Product key: `qlacxsuaivz6ucvj`
- Schema: `e1mx5ljs`
- Versions: firmware 1.0.5, base 40.00, protocol 2.3, lan 3.5, cad 1.0.5, cd 1.0.0, sub-MCU type 9 version 1.0.5
- WiFi of the original firmware: never set up

No `user_param_key` in this backup: the pins are built into the firmware of the device.

<details><summary>Datapoints (16)</summary>

```
20 bool rw
21 enum rw [colour, scene, music, app_music]
24 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
51 raw rw
52 raw rw
61 raw rw
101 bool rw
107 value rw 1..8 step 1 scale 0
108 value rw 9..16 step 1 scale 0
109 value rw 1..8 step 1 scale 0
110 value rw 9..16 step 1 scale 0
111 enum rw [Strong, Medium, Weak]
112 enum rw [Strong, Medium, Weak]
120 bool rw trigger direct
```

</details>

> Second generation, Action 3225765, on the market since about 2026-05. Firmware 1.0.5, application "tuyaos_linklite_hdmi_mcast_02", built 2025-10-21 for the T1.

> Same datapoints as generation 1 plus 120 (bool, trigger direct, purpose unknown). Different product key and a BK7238 instead of the BK7231N.

> {'Pins from the code of a full flash dump (the app is not encrypted on this T1, only the CRC of every 32 bytes has to go)': 'LED data on UART2 (P0, driver uart_lumina as on generation 1), the pin that holds the data line low on P24 (the same code gives P8 on generation 1), SPI slave with DMA on P14..P17, button on P26 (user_button.c), microphone on ADC channel 3 (as generation 1), which is P20 on the BK7238. See the device file 3225765.'}

> The storage key mcast.meta.syn (also on the Wall Washer Light) and the name "mcast" of the application point to a multicast sync between box and wall washers in the original firmware.

Other keys of the storage: `rcs.active`, `kv.ccode.mf`, `kv.ccode.avtive`, `mcast.meta.syn`, `last_reset_info_new`

### 3225769 - LSC Smart Connect Wall Washer Light

- Brand: LSC Smart Connect
- Status in this project: tested
- Module: T1-U-HL
- Chip: BK7238
- Known since: ~2026
- zones of the HDMI Sync Box
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225769%20-%20Wall%20Washer%20Light.yaml)

**First-hand dump** (confirmed)

- Chip: bk7238
- Module: T1-U-HL
- Product key: `keyruxdxgav5kujk`
- Schema: `e1nnlrk4`
- Versions: firmware 1.0.28, base 40.00, protocol 2.3, lan 3.5, cad 1.0.5, cd 1.0.0, sub-MCU type 9 version 1.0.28
- WiFi of the original firmware: never set up

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | BUTTON | `key_pin` | low |
| P16 | DATA | `mosi` |  |

Configuration: `category` = 0503, `cmod` = rgb, `LedNum` = 18, `totallen` = 18, `colororder` = 0, `module` = T1-U-HL, `Jsonver` = 1.1.4

<details><summary>All keys of the configuration</summary>

```
CS: 15
Jsonver: 1.1.4
LedNum: 18
SCL: 14
aging: 1
beaconrc: 0
brifollow: 0
brightstep: 20
category: 0503
cmod: rgb
colormax: 100
colormin: 10
colororder: 0
colorpfun: 0
control_priority: 1
crc: 117
defbright: 100
defcolor: r
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
irfunc: 0
ismusic: 0
k1dfunc: 0
key_lv: 0
key_pin: 6
keyfunc: 1
knum: 1
ktime: 3
miso: 17
module: T1-U-HL
mosi: 16
notdisturb: 0
onoffmode: 0
pairt: 18
pmemory: 1
prodagain: 1
remdmode: 0
rgbt: 20
rstbr: 50
rstcor: r
rstmode: 2
rstnum: 3
sfunc: 1
slidemod: 0
title20: 0
totallen: 18
wfcfg: spcl_auto
wfct: 3
```

</details>

<details><summary>Datapoints (8)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
24 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
34 bool rw
51 raw rw
61 raw rw
```

</details>

> LedNum 18 / totallen 18 are Tuya's count of single LEDs; the teardown found 3 WS2811 as 3 addressable pixels (the device file uses 3), 18 = 3 pixels x 6 LEDs is a guess.

> Generic SPI strip firmware (category 0503, mosi 16), the same family as the Mousepad and the Panel Lights.

Other keys of the storage: `ap_info_v2`, `bt_encrpt_v2`, `kv.meta.report`, `rcs.active`

### 3225770 - LSC Smart Connect Smart LED Strip Kit

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: T1-U-HL
- Chip: BK7238
- Known since: ~2026
- short-lived: gone from the Action website after a very short time
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/3225770%20-%20Smart%20LED%20Strip%20Kit.yaml)

**First-hand dump** (confirmed)

- Chip: bk7238
- Module: T1-U-HL
- Product key: `keyruxdxgav5kujk`
- Factory product: `m7yp6tm7rfpq0av1`
- Schema: `e1noaxt4`
- Original hotspot: SmartLife
- Versions: firmware 1.0.28, base 40.00, protocol 2.3, lan 3.5, cad 1.0.5, cd 1.0.0, sub-MCU type 9 version 1.0.28
- WiFi of the original firmware: was set up

| Pin | Role | Key | Active |
|---|---|---|---|
| P9 | IR | `irpin` |  |
| P16 | DATA | `mosi` |  |
| P20 | MIC | `micpin` |  |
| P21 | BUTTON | `key_pin` | low |
| P22 | POWER | `ctrl_pin` | high |

Configuration: `category` = 0503, `cmod` = rgb, `LedNum` = 120, `totallen` = 500, `colororder` = 2, `module` = T1-U-HL, `Jsonver` = 1.1.4

<details><summary>All keys of the configuration</summary>

```
0err: 70
1err: 40
CS: 15
Jsonver: 1.1.4
LedNum: 120
SCL: 14
adclimit: 1000
aging: 0
beaconrc: 1
bitseq: 0
brifollow: 1
brightstep: 20
category: 0503
cdtime1: 5
cmod: rgb
colormax: 100
colormaxp: 85
colormin: 10
colororder: 2
colorpfun: 1
control_priority: 1
crc: 124
ctrl_lv: 1
ctrl_pin: 22
customcode: 00ff
defbright: 100
defcolor: r
gmkb: 60
gmkg: 60
gmkr: 100
gmwb: 75
gmwg: 70
gmwr: 100
irfunc: 1
irfunset: [[2,45],[3,46],[95,47],[19,44],[23,40],[27,43],[20,'07'],[24,15],[29,'09'],[21,16],[26,19],[30,'0d'],[6,'0c'],[7,18],[33,'5e'],[94,'08'],[93,'1c'],[85,'5a'],[16,42],[18,52],[17,'4a']]
irpin: 9
ismusic: 1
k1dfunc: 0
key_lv: 0
key_pin: 21
keyfunc: 1
knum: 1
ktime: 3
leaderr: 15
micpin: 20
micproc: 200
miso: 17
module: T1-U-HL
mosi: 16
notdisturb: 0
onoffmode: 1
pairt: 180
pmemory: 1
remdmode: 2
rgbtoch: 220
rgbtocs: 0
rstbr: 50
rstcor: r
rstmode: 2
rstnum: 3
sensimax: 300
sensimin: 270
sfunc: 1
slidemod: 0
starterr: 20
title20: 0
totallen: 500
wfcfg: spcl_auto
wfct: 3
```

</details>

> A short-lived product, gone from the Action website after a very short time and not documented anywhere else (owner's report). Action article 3225770 ("Smart LED-Streifen" on the Action website).

> {'Same product key and firmware (1.0.28) as the Wall Washer Light, other configuration': '120 LEDs on the SPI data line P16 (mosi), supply enable P22 (ctrl_pin, high), key P21, IR receiver P9, microphone on the ADC pin P20 (sensimin 270, sensimax 300), colour order 2. Everything a cut-to-length strip firmware needs is in it, so the generic strip package of the project fits.'}

> The schema (e1noaxt4) is stored but its datapoints were not part of the report.

> {'The storage key em_sys_env holds T1 here and bk7231n on the BK7231N devices': 'it names the chip family, a second way to read the chip.'}

Other keys of the storage: `rcs.active`, `em_sys_env`, `timer_arr`

### 3225778 - RGBIC + CCTIC LED Strip 10 m (24 W)

- Brand: LSC Smart Connect
- Status in this project: no device file
- Chip: LN882H

### 970702 - LED Spot MR16 RGBW

- Brand: LSC Smart Connect
- Status in this project: no device file
- Chip: ESP8266

### 970719.1 - LSC Smart Connect LED Bulb A60 RGB + CCT

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: WBLC9
- Chip: BK7231T
- Known since: ~2024
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/light/970719.1%20-%20LED%20Bulb%20A60%20RGB%20%2B%20CCT.yaml)

### 970720 - LED Bulb C45 E14 RGBW

- Brand: LSC Smart Connect
- Status in this project: no device file
- Chip: ESP8266


## Sockets and power strips

### - - LSC Smart Connect PIR Sensor

- Brand: LSC Smart Connect
- Status in this project: unfinished
- Chip: ESP8266
- Known since: -
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/incomplete/sensor/PIR%20Sensor.yaml)

### 2578677 - LSC Smart Connect Smart Plug

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: CB2S
- Chip: BK7231N
- Known since: 2021-10
- Other numbers: 970764
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/2578677%20-%20Smart%20Plug.yaml)

### 2578685 - LSC Smart Connect Smart Plug

<img src="https://tuya-cloudcutter.github.io/images/lsc-2578685-970766-smart-plug-cb2s-v1.1.8.jpg" height="120" align="right">

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: CB2S / WB2S
- Chip: BK7231T / BK7231N
- Known since: 2022-11
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/2578685%20-%20Smart%20Plug.yaml)

**Cloudcutter database** (probable), 2578685 970766 Smart Plug CB2S v1.1.7

- Chip: BK7231N
- Module: CB2S
- Product key: `abftp7lrx6vekuab`
- Schema: `000003a5wc`
- Original hotspot: SmartLife
- Original firmware: 1.1.7

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | RELAY | `rl1_pin` | high |
| P7 | BUTTON | `total_bt_pin` | low |
| P8 | LED | `led1_pin` | high |
| P26 | LED | `netled1_pin` | high |

Configuration: `module` = CB2S, `jv` = 1.0.1

<details><summary>All keys of the configuration</summary>

```
bt_type: 0
ch_cddpid1: 9
ch_dpid1: 1
ch_num: 1
crc: 91
ffc_select: 1
jv: 1.0.1
led1_lv: 1
led1_pin: 8
module: CB2S
net_trig: 2
netled1_lv: 1
netled1_pin: 26
netled_reuse: 0
netn_led: 0
nety_led: 1
reset_t: 3
rl1_lv: 1
rl1_pin: 6
total_bt_lv: 0
total_bt_pin: 7
total_stat: 2
```

</details>

<details><summary>Datapoints (3)</summary>

```
1 bool rw
9 value rw 0..86400 step 1 scale 0
38 enum rw [off, on, memory]
```

</details>

**Cloudcutter database** (probable), 2578685 970766 Smart Plug CB2S v1.1.8

- Chip: BK7231N
- Module: CB2S
- Product key: `keyjup78v54myhan`
- Schema: `000003a5wc`
- Original hotspot: SmartLife
- Original firmware: 1.1.8

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | RELAY | `rl1_pin` | high |
| P7 | BUTTON | `total_bt_pin` | low |
| P8 | LED | `led1_pin` | high |
| P26 | LED | `netled1_pin` | high |

Configuration: `module` = CB2S, `jv` = 1.0.1

<details><summary>All keys of the configuration</summary>

```
bt_type: 0
ch_cddpid1: 9
ch_dpid1: 1
ch_num: 1
crc: 91
ffc_select: 1
jv: 1.0.1
led1_lv: 1
led1_pin: 8
module: CB2S
net_trig: 2
netled1_lv: 1
netled1_pin: 26
netled_reuse: 0
netn_led: 0
nety_led: 1
reset_t: 3
rl1_lv: 1
rl1_pin: 6
total_bt_lv: 0
total_bt_pin: 7
total_stat: 2
```

</details>

<details><summary>Datapoints (3)</summary>

```
1 bool rw
9 value rw 0..86400 step 1 scale 0
38 enum rw [off, on, memory]
```

</details>

### 3004197 - Outdoor Plug with two sockets

- Brand: LSC Smart Connect
- Status in this project: no device file
- Chip: ESP8266

### 3004200 - Outdoor Plug with two sockets (newer)

- Brand: LSC Smart Connect
- Status in this project: no device file
- Chip: unknown

**Cloudcutter database** (probable), 3004200 WiFi Outdoor Dual Socket

- Chip: BK7231T
- Module: WB3S
- Product key: `keya4gvchmtapm8n`
- Schema: `000001zi1l`
- Original hotspot: SmartLife
- Original firmware: 1.0.7

| Pin | Role | Key | Active |
|---|---|---|---|
| P1 | LED | `netled_pin` | low |
| P7 | BUTTON | `total_bt_pin` | low |
| P8 | RELAY | `rl_off2_pin` | high |
| P9 | RELAY | `rl_on2_pin` | high |
| P14 | RELAY | `rl_on1_pin` | high |
| P26 | RELAY | `rl_off1_pin` | high |

Configuration: `module` = WB3S, `jv` = 1.0.4

<details><summary>All keys of the configuration</summary>

```
bt_type: 0
ch_cddpid1: 9
ch_cddpid2: 10
ch_dpid1: 1
ch_dpid2: 2
ch_flag1: 1
ch_flag2: 1
ch_num: 2
crc: 124
cyc_dpid: 42
inch_dp: 44
init_conf: 38
jv: 1.0.4
led_dp: 40
lock_dp: 41
module: WB3S
net_trig: 0
netled_lv: 0
netled_pin: 1
netn_led: 2
nety_led: 2
rand_dpid: 43
reset_t: 5
reuse_led_m: 1
rl_drvtime: 60
rl_off1_lv: 1
rl_off1_pin: 26
rl_off2_lv: 1
rl_off2_pin: 8
rl_on1_lv: 1
rl_on1_pin: 14
rl_on2_lv: 1
rl_on2_pin: 9
rl_type: 1
total_bt_lv: 0
total_bt_pin: 7
total_stat: 0
```

</details>

<details><summary>Datapoints (5)</summary>

```
1 bool rw
2 bool rw
9 value rw 0..86400 step 1 scale 0
10 value rw 0..86400 step 1 scale 0
38 enum rw [off, on, memory]
```

</details>

### 3202087 - LSC Smart Connect Smart Plug with Energy Monitor

<img src="https://tuya-cloudcutter.github.io/images/lsc-3202087-plug-with-energy-monitoring-v1.3.5.jpg" height="120" align="right">

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: CB2S
- Chip: BK7231N
- Known since: 2023-12
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml)

**First-hand dump from the OpenBeken project** (confirmed)

- Chip: bk7231n
- Module: CB2S
- Product key: `keyjup78v54myhan`
- Factory product: `jrsr2b2exkdoiq31`
- Original hotspot: SmartLife
- Versions: firmware 1.1.17, base 40.00, protocol 2.2, lan 3.4, cad 1.0.5, cd 1.0.0, sub-MCU type 9 version 1.1.17
- WiFi of the original firmware: never set up

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | LED | `led1_pin` | high |
| P7 | BUTTON | `bt1_pin` | low |
| P8 | RELAY | `rl1_pin` | high |
| P10 | LED | `netled1_pin` | high |
| P11 | SEL | `sel_pin_pin` | high |
| P24 | CF1 | `vi_pin` |  |
| P26 | CF | `ele_pin` |  |

Configuration: `module` = CB2S, `jv` = 1.0.4

<details><summary>All keys of the configuration</summary>

```
bt1_lv: 0
bt1_pin: 7
bt1_type: 0
ch1_stat: 0
ch_cddpid1: 9
ch_dpid1: 1
ch_num: 1
chip_type: 0
crc: 62
ele_fun_en: 1
ele_pin: 26
ffc_select: 1
jv: 1.0.4
led1_lv: 1
led1_pin: 6
lose_vol: 180
module: CB2S
net_trig: 2
netled1_lv: 1
netled1_pin: 10
netled_reuse: 1
over_cur: 17800
over_vol: 264
reset_t: 5
resistor: 1
rl1_lv: 1
rl1_pin: 8
rl1_type: 0
sel_pin_lv: 1
sel_pin_pin: 11
vi_pin: 24
vol_def: 0
```

</details>

> Matches the device file of 3202087 pin for pin (relay P8, LED P6, key P7, status LED P10, BL0937 SEL P11, CF P26, CF1 P24). The Cloudcutter entry of the v1.3.5 plug is a WB2S with the same pins (module and firmware differ), so a pin-for-pin match does not tell the module: the module name is the part that does.

**First-hand dump from the OpenBeken project** (confirmed)

- Chip: bk7231n
- Module: CB2S
- Product key: `keyjup78v54myhan`
- Factory product: `ewtmo9yydoyaam53`
- Schema: `fgn36o`
- Original hotspot: SmartLife
- Versions: firmware 1.1.17, base 40.00, protocol 2.2, lan 3.4, cad 1.0.5, cd 1.0.0, sub-MCU type 100 version 1.0.4
- WiFi of the original firmware: was set up

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | LED | `led1_pin` | high |
| P7 | BUTTON | `bt1_pin` | low |
| P8 | RELAY | `rl1_pin` | high |
| P10 | LED | `netled1_pin` | high |
| P11 | SEL | `sel_pin_pin` | high |
| P24 | CF1 | `vi_pin` |  |
| P26 | CF | `ele_pin` |  |

Configuration: `module` = CB2S, `jv` = 1.0.4

<details><summary>All keys of the configuration</summary>

```
bt1_lv: 0
bt1_pin: 7
bt1_type: 0
ch1_stat: 0
ch_cddpid1: 9
ch_dpid1: 1
ch_num: 1
chip_type: 0
crc: 98
ele_fun_en: 1
ele_pin: 26
ffc_select: 1
jv: 1.0.4
led1_lv: 1
led1_pin: 6
lose_vol: 180
module: CB2S
net_trig: 4
netled1_lv: 1
netled1_pin: 10
netled_reuse: 1
over_cur: 17800
over_vol: 264
reset_t: 5
resistor: 1
rl1_lv: 1
rl1_pin: 8
rl1_type: 0
sel_pin_lv: 1
sel_pin_pin: 11
vi_pin: 24
vol_def: 0
```

</details>

<details><summary>Datapoints (14)</summary>

```
1 bool rw    # switch_1: relay
9 value rw 0..86400 step 1 scale 0    # countdown_1
17 value ro 0..50000 step 100 scale 3    # add_ele: energy (kWh, scale 3)
18 value ro 0..30000 step 1 scale 0    # cur_current: current (mA)
19 value ro 0..80000 step 1 scale 1    # cur_power: power (W, scale 1)
20 value ro 0..5000 step 1 scale 1    # cur_voltage: voltage (V, scale 1)
21 value ro 0..5 step 1 scale 0    # test_bit
22 value ro 0..1000000 step 1 scale 0    # voltage_coe: calibration
23 value ro 0..1000000 step 1 scale 0    # electric_coe: calibration
24 value ro 0..1000000 step 1 scale 0    # power_coe: calibration
25 value ro 0..1000000 step 1 scale 0    # electricity_coe: calibration
26 bitmap ro maxlen 6    # fault
38 enum rw [off, on, memory]    # relay_status: power-on state
40 enum rw [relay, pos, none, on]    # light_mode: LED mode
```

</details>

> The same hardware as the other 3202087 backup (relay P8, LED P6, key P7, status LED P10, BL0937 SEL P11, CF P26, CF1 P24), another configuration revision: crc 98 instead of 62 and net_trig 4 instead of 2, firmware 1.1.17 with jv 1.0.4.

> The names of the datapoints are the Tuya standard codes of the plug category (the schema stores none), so they are a mapping, not a read value. The sub-MCU entry of type 100 has the version 1.0.4 = jv: it is the version of the configuration, not a chip (the 3-socket strip shows the same with 1.0.6).

**Cloudcutter database** (probable), 3202087 Plug with Energy Monitoring v1.3.5

- Chip: BK7231T
- Module: WB2S
- Product key: `keym9qkuywghyrvs`
- Schema: `ell13w`
- Original hotspot: SmartLife
- Original firmware: 1.3.5

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | RELAY | `rl1_pin` | high |
| P7 | BUTTON | `bt1_pin` | low |
| P8 | LED | `led1_pin` | high |
| P10 | LED | `netled1_pin` | high |
| P11 | SEL | `sel_pin_pin` | high |
| P24 | CF1 | `vi_pin` |  |
| P26 | CF | `ele_pin` |  |

Configuration: `module` = WB2S, `jv` = 1.2.0

<details><summary>All keys of the configuration</summary>

```
bt1_lv: 0
bt1_pin: 7
bt1_type: 0
ch1_stat: 0
ch_cddpid1: 9
ch_dpid1: 1
ch_num: 1
chip_type: 0
crc: 10
ele_pin: 26
ffc_select: 1
jv: 1.2.0
led1_lv: 1
led1_pin: 8
lose_vol: 180
module: WB2S
net_trig: 2
netled1_lv: 1
netled1_pin: 10
netled_reuse: 1
over_cur: 17800
over_vol: 264
reset_t: 5
resistor: 1
rl1_lv: 1
rl1_pin: 6
rl1_type: 0
sel_pin_lv: 1
sel_pin_pin: 11
vi_pin: 24
vol_def: 0
```

</details>

<details><summary>Datapoints (14)</summary>

```
1 bool rw
9 value rw 0..86400 step 1 scale 0
17 value ro 0..50000 step 100 scale 3
18 value ro 0..30000 step 1 scale 0
19 value ro 0..80000 step 1 scale 1
20 value ro 0..5000 step 1 scale 1
21 value ro 0..5 step 1 scale 0
22 value ro 0..100000000 step 1 scale 0
23 value ro 0..100000000 step 1 scale 0
24 value ro 0..1000000000 step 1 scale 0
25 value ro 0..1000000 step 1 scale 0
26 bitmap ro maxlen 6
38 enum rw [off, on, memory]
39 enum rw [relay, pos, none, on]
```

</details>

### 3202087.1 - LSC Smart Connect Smart Plug with Energy Monitor

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: T1-2S-NL
- Chip: BK7238
- Known since: 2025-12
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087.1%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml)

### 3202087.2 - LSC Smart Connect Power Plug 20 A with Energy Monitor

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: T1-2S-NL
- Chip: BK7238
- Known since: 2026-04
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202087.2%20-%20Power%20Plug%2020%20A%20with%20Energy%20Monitor.yaml)

### 3202088 - LSC Smart Connect Smart Plug with Energy Monitor

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: WB2S
- Chip: BK7231T
- Known since: ~2024
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202088%20-%20Smart%20Plug%20with%20Energy%20Monitor.yaml)

**First-hand dump from the OpenBeken project** (confirmed)

- Chip: bk7231t
- Module: WB2S
- Product key: `keym9qkuywghyrvs`
- Schema: `ell13w`
- Original hotspot: SmartLife
- Versions: firmware 1.3.5, base 40.00, protocol 2.2, lan 3.3, cad 1.0.2, cd 1.0.0
- WiFi of the original firmware: was set up

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | RELAY | `rl1_pin` | high |
| P7 | BUTTON | `bt1_pin` | low |
| P8 | LED | `led1_pin` | high |
| P10 | LED | `netled1_pin` | high |
| P11 | SEL | `sel_pin_pin` | high |
| P24 | CF1 | `vi_pin` |  |
| P26 | CF | `ele_pin` |  |

Configuration: `module` = WB2S, `jv` = 1.2.0

<details><summary>All keys of the configuration</summary>

```
bt1_lv: 0
bt1_pin: 7
bt1_type: 0
ch1_stat: 0
ch_cddpid1: 9
ch_dpid1: 1
ch_num: 1
chip_type: 0
crc: 10
ele_pin: 26
ffc_select: 1
jv: 1.2.0
led1_lv: 1
led1_pin: 8
lose_vol: 180
module: WB2S
net_trig: 2
netled1_lv: 1
netled1_pin: 10
netled_reuse: 1
over_cur: 17800
over_vol: 264
reset_t: 5
resistor: 1
rl1_lv: 1
rl1_pin: 6
rl1_type: 0
sel_pin_lv: 1
sel_pin_pin: 11
vi_pin: 24
vol_def: 0
```

</details>

<details><summary>Datapoints (14)</summary>

```
1 bool rw
9 value rw 0..86400 step 1 scale 0
17 value ro 0..50000 step 100 scale 3
18 value ro 0..30000 step 1 scale 0
19 value ro 0..80000 step 1 scale 1
20 value ro 0..5000 step 1 scale 1
21 value ro 0..5 step 1 scale 0
22 value ro 0..100000000 step 1 scale 0
23 value ro 0..100000000 step 1 scale 0
24 value ro 0..1000000000 step 1 scale 0
25 value ro 0..1000000 step 1 scale 0
26 bitmap ro maxlen 6
38 enum rw [off, on, memory]
39 enum rw [relay, pos, none, on]
```

</details>

> Identical, key for key, to the Cloudcutter entry 'lsc-3202087-plug-with-energy-monitoring-v1.3.5'. The pins (relay P6, LED P8, key P7, status LED P10, BL0937 SEL P11, CF P26, CF1 P24) are those of the device file 3202088 (BK7231T); the CB2S plugs with the relay on P8 are 3202087. So the article is 3202088 by the pins; the Cloudcutter file name says 3202087.

> A different product key and schema from the CB2S plugs (keyjup78v54myhan), and the LED mode is datapoint 39 here, 40 on the newer plugs.

### 3202887 - LSC Smart Connect Power Strip 3680 W

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: CB3S
- Chip: BK7231N
- Known since: 2024-12
- 3 sockets + USB, one relay each
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202887%20-%20Power%20Strip%203680%20W.yaml)

### 3202888 - LSC Smart Connect Power Strip 3680 W

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: CB3S
- Chip: BK7231N
- Known since: ~2024
- 3 sockets + USB, one relay each
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3202888%20-%20Power%20Strip%203680%20W.yaml)

### 3211131 - LSC Smart Connect Power Strip (3 Sockets + 2 USB)

- Brand: LSC Smart Connect
- Status in this project: tested
- Chip: BK7231N
- Known since: 2025-01
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/3211131%20-%20Power%20Strip%20%283%20Sockets%20%2B%202%20USB%29.yaml)

**First-hand dump** (confirmed)

- Chip: bk7231n
- Module: CBU
- Product key: `keyjup78v54myhan`
- Schema: `e1kirr2o`
- Versions: firmware 1.1.15, base 40.00, protocol 2.2, lan 3.4, cad 1.0.5, cd 1.0.0, sub-MCU type 100 version 1.0.6
- WiFi of the original firmware: was set up

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | RELAY | `rl2_pin` | high |
| P7 | RELAY | `rl1_pin` | high |
| P8 | LED | `led2_pin` | low |
| P9 | CF1 | `vi_pin` |  |
| P14 | CF | `ele_pin` |  |
| P15 | BUTTON | `total_bt_pin` | low |
| P16 | LED | `netled1_pin` | low |
| P17 | SEL | `sel_pin_pin` | high |
| P23 | LED | `led3_pin` | low |
| P24 | RELAY | `rl3_pin` | high |
| P26 | LED | `led1_pin` | low |

Configuration: `module` = CBU, `jv` = 1.0.6

<details><summary>All keys of the configuration</summary>

```
bt_type: 0
ch_cddpid1: 9
ch_cddpid2: 10
ch_cddpid3: 11
ch_dpid1: 1
ch_dpid2: 2
ch_dpid3: 3
ch_num: 3
chip_type: 0
crc: 74
ele_fun_en: 1
ele_pin: 14
jv: 1.0.6
led1_lv: 0
led1_pin: 26
led2_lv: 0
led2_pin: 8
led3_lv: 0
led3_pin: 23
lose_vol: 0
module: CBU
net_trig: 2
netled1_lv: 0
netled1_pin: 16
netled_reuse: 0
netn_led: 0
nety_led: 0
over_cur: 17000
over_vol: 0
reset_t: 3
resistor: 1
rl1_lv: 1
rl1_pin: 7
rl2_lv: 1
rl2_pin: 6
rl3_lv: 1
rl3_pin: 24
sel_pin_lv: 1
sel_pin_pin: 17
total_bt_lv: 0
total_bt_pin: 15
total_stat: 2
vi_pin: 9
vol_def: 0
```

</details>

<details><summary>Datapoints (22)</summary>

```
1 bool rw
2 bool rw
3 bool rw
9 value rw 0..86400 step 1 scale 0
10 value rw 0..86400 step 1 scale 0
11 value rw 0..86400 step 1 scale 0
17 value ro 0..50000 step 100 scale 3
18 value ro 0..30000 step 1 scale 0
19 value ro 0..80000 step 1 scale 1
20 value ro 0..5000 step 1 scale 1
21 value ro 0..5 step 1 scale 0
22 value ro 0..1000000 step 1 scale 0
23 value ro 0..1000000 step 1 scale 0
24 value ro 0..1000000 step 1 scale 0
25 value ro 0..1000000 step 1 scale 0
26 bitmap ro maxlen 6
38 enum rw [off, on, memory]
40 enum rw [relay, pos, none, on]
41 bool rw
42 string rw maxlen 255
43 string rw maxlen 255
44 string rw maxlen 255
```

</details>

> Matches the device file pin for pin (relays P7 P6 P24, LEDs P26 P8 P23, button P15, status LED P16, BL0937 CF P14, CF1 P9, SEL P17).

> DP 1 to 3 are the relays, 9 to 11 their countdowns (ch_dpid, ch_cddpid). 17 to 26 are the energy values of the Tuya plug category, as the plug backup (schema fgn36o) names them - 17 energy (kWh), 18 current (mA), 19 power (W, scale 1), 20 voltage (V, scale 1), 22 to 25 calibration, 26 fault - 38 power-on state, 40 LED mode, 41 to 44 are the strip's own (not in the plug).

> mcu type 100 version 1.0.6 equals the configuration version (jv 1.0.6) here, so this "MCU" is the configuration, not a chip (confirmed by a second backup, the plug with jv 1.0.4 and sub-MCU 1.0.4).

**First-hand dump from the OpenBeken project** (confirmed)

- Chip: bk7231n
- Module: CBU
- Product key: `keyjup78v54myhan`
- Factory product: `mjpq7ehn8nupe4vn`
- WiFi of the original firmware: never set up

Configuration: `module` = CBU, `jv` = 1.0.6

<details><summary>All keys of the configuration</summary>

```
crc: 74
jv: 1.0.6
module: CBU
ch_num: 3
```

</details>

> A second backup of the 3-socket strip (OpenBeken project): the same user_param_key, key for key, with the same factory product mjpq7ehn8nupe4vn as the first backup. It confirms that the configuration is the same across units (crc 74). Only the identifying keys are repeated here.

### 970762 - LSC Smart Connect Power Plug 2.0

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: WB2S
- Chip: BK7231T
- Known since: -
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/socket/970762%20-%20Power%20Plug%202.0.yaml)


## Sirens

### 970772 - LSC Smart Connect Siren

- Brand: LSC Smart Connect
- Status in this project: tested
- Chip: RTL8710BN
- Known since: -
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/siren/970772%20-%20Siren.yaml)


## Heaters

### 0742978017955 - LSC Smart Connect IR Panel Heater 500 W

- Brand: LSC Smart Connect
- Status in this project: untested
- Module: WBR3
- Chip: RTL8720CF + Tuya MCU
- Known since: 2021
- old model; Tuya WBR3 = Realtek RTL8720CF, datapoints from a Tasmota template; the UART pins of the MCU are not verified
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/heater/0742978017955%20-%20IR%20Panel%20Heater%20500%20W.yaml)

### 3012731 - Convector Heater 2000 W (older one, 2 heat settings, frost protection)

- Brand: LSC Smart Connect
- Status in this project: no device file
- Chip: unknown

### 3207853 - LSC Smart Connect Convector Heater 2000 W

<img src="https://asset.action.com/image/upload/t_digital_product_image/w_480/3207853_8712879170389-111_01_o68zqz.webp" height="120" align="right">

- Brand: LSC Smart Connect
- Status in this project: untested
- Chip: unknown (BK7238 assumed)
- Known since: 2026
- new convector heater; chip and datapoints unknown, the file is there to find them (debug log)
- [Device file](https://gitea.seb5594.xyz/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/src/branch/main/Action%20LSC%20Smart%20Connect%20Firmware/devices/heater/3207853%20-%20Convector%20Heater%202000%20W.yaml)


## Other

### 3006033 - Dimmer Switch

- Brand: LSC Smart Connect
- Status in this project: no device file
- Chip: BK7231T

### 3011633 - Pet Feeder with camera (4 l, night vision, 2-way audio)

- Brand: LSC Smart Connect
- Status in this project: no device file
- Chip: unknown (Tuya camera)

### 3207304 - Wall Dimmer

- Brand: LSC Smart Connect
- Status in this project: no device file
- Chip: ECR6600

### 3007257 - 3007257 970729 Extra Warm White Ambiance Smart Filament E27 350Lumen


**Cloudcutter database** (probable), 3007257 970729 Extra Warm White Ambiance Smart Filament E27 350Lumen

- Chip: BK7231T
- Module: WBLC5
- Product key: `keytg5kq8gvkv9dh`
- Schema: `0000031z9j`
- Original hotspot: SmartLife
- Original firmware: 2.9.15

| Pin | Role | Key | Active |
|---|---|---|---|
| P24 | COLD | `c_pin` | high |

Configuration: `category` = 0501, `cmod` = c, `dmod` = 0, `pwmhz` = 3000, `module` = WBLC5, `Jsonver` = 1.1.8

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.8
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 24
cagt: 40
category: 0501
cmod: c
colormax: 100
colormin: 10
crc: 61
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 100
dmod: 0
module: WBLC5
onoffmode: 1
pmemory: 1
prodagain: 1
pwmhz: 3000
remdmode: 0
rgbt: 0
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 100
title20: 1
wfcfg: spcl_auto
wfct: 3
wt: 0
```

</details>

<details><summary>Datapoints (11)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
30 raw rw
31 raw rw
32 raw rw
33 raw rw
41 bool rw
```

</details>

### 3202087.1-2 - Smart Plug with Energy Monitor

- Brand: LSC Smart Connect

**First-hand dump** (confirmed)

- Chip: bk7238
- Module: T1-2S-NL
- Product key: `keykmm3rjyqy5r8p`
- Schema: `e1n2e16w`
- Versions: firmware 1.0.2, base 40.00, protocol 2.3, lan 3.5, cad 1.0.5, cd 1.0.0, sub-MCU type 9 version 1.0.2
- WiFi of the original firmware: was set up

| Pin | Role | Key | Active |
|---|---|---|---|
| P1 | SEL | `sel_pin_pin` | high |
| P6 | CF | `ele_pin` |  |
| P8 | CF1 | `vi_pin` |  |
| P9 | LED | `led1_pin` | low |
| P11 | LED | `netled1_pin` | low |
| P24 | RELAY | `rl1_pin` | high |
| P26 | BUTTON | `bt1_pin` | low |

Configuration: `module` = T1-2S-NL, `jv` = 1.0.2

<details><summary>All keys of the configuration</summary>

```
ble_pair_time: 30
bt1_lv: 0
bt1_pin: 26
ch1_stat: 2
ch_cddpid1: 9
ch_dpid1: 1
ch_num: 1
chip_type: 0
crc: 73
ele_fun_en: 1
ele_pin: 6
ffc_select: 0
jv: 1.0.2
led1_lv: 0
led1_pin: 9
lose_vol: 170
module: T1-2S-NL
net_trig: 2
netled1_lv: 0
netled1_pin: 11
netled_reuse: 0
netn_led: 0
nety_led: 1
over_cur: 18000
over_vol: 280
reset_t: 3
resistor: 1
rl1_lv: 1
rl1_pin: 24
sel_pin_lv: 1
sel_pin_pin: 1
vi_pin: 8
vol_def: 0
```

</details>

<details><summary>Datapoints (19)</summary>

```
1 bool rw
9 value rw 0..86400 step 1 scale 0
17 value ro 0..50000 step 100 scale 3 trigger direct
18 value ro 0..30000 step 1 scale 0
19 value ro 0..80000 step 1 scale 1
20 value ro 0..5000 step 1 scale 1
21 value ro 0..5 step 1 scale 0
22 value ro 0..1000000 step 1 scale 0
23 value ro 0..1000000 step 1 scale 0
24 value ro 0..1000000 step 1 scale 0
25 value ro 0..1000000 step 1 scale 0
26 bitmap ro maxlen 6
38 enum rw [off, on, memory]
39 bool rw
40 enum rw [relay, pos, none, on]
41 bool rw
42 string rw maxlen 255
43 string rw maxlen 255
44 string rw maxlen 255
```

</details>

> First-hand backup of the owner (earlier the same configuration from the OpenBeken list), ltchiptool reads the same: relay P24, LED P9, key P26, status LED P11 (active low), BL0937 SEL P1, CF P6, CF1 P8, 1 mOhm shunt. That is variant 2 of the device file 3202087.1 and the board of 3202087.2, so variant 2 is the default now. The other one (3202087.1-1, from the OpenBeken list) has the status LED elsewhere and is not confirmed.

> Protection of the original firmware: off above 18 A (over_cur 18000), above 280 V (over_vol) and below 170 V (lose_vol), which shows the units of these keys.

> The schema: 17 energy (kWh, scale 3), 18 current (mA), 19 power (W, scale 1), 20 voltage (V, scale 1), 21 to 26 test, calibration and fault values, 38 power-on behaviour, 39 a switch of its own (on the CB2S strips 39 is missing and 40 is the LED mode), 40 LED mode, 41 child lock, 42 to 44 timers.

> New keys: ble_pair_time (30 s of BLE pairing), storage RLY_STAT (relay state), measure_rslt (HEX:01, probably the result of the energy calibration; guess), ap_info_v2 (the WiFi network, not kept here).

Other keys of the storage: `RLY_STAT`, `measure_rslt`, `ap_info_v2`, `bt_encrpt_v2`, `kv.meta.report`, `timer_arr`, `timer_full_key`, `rcs.active`, `kv.ccode.avtive`

### 8435606703567 - 8435606703567 WOOX Smart Bulb Full Colour and White E14 470Lumen


**Cloudcutter database** (probable), 8435606703567 WOOX Smart Bulb Full Colour and White E14 470Lumen

- Chip: BK7231T
- Module: WBLC5
- Product key: `keytg5kq8gvkv9dh`
- Schema: `000002mspn`
- Original hotspot: Woox
- Original firmware: 1.1.2

| Pin | Role | Key | Active |
|---|---|---|---|
| P24 | DATA | `iicsda` |  |
| P26 | CLOCK | `iicscl` |  |

Configuration: `category` = 0505, `cmod` = rgbcw, `dmod` = 5, `module` = WBLC5, `Jsonver` = 1.1.9

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.9
brightmax: 100
brightmin: 10
cagt: 10
category: 0505
cjccur: 2
cjwcur: 3
cmod: rgbcw
colormax: 100
colormaxp: 100
colormin: 10
colorpfun: 0
crc: 106
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 100
dmod: 5
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
iicb: 2
iicc: 4
iicg: 0
iicr: 1
iicscl: 26
iicsda: 24
iicw: 3
module: WBLC5
onoffmode: 0
pmemory: 1
prodagain: 0
remdmode: 0
rgbt: 10
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 100
title20: 0
wfcfg: spcl_auto
wfct: 3
wt: 10
```

</details>

<details><summary>Datapoints (13)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
28 string wr maxlen 255
29 string wr maxlen 255
30 raw rw
31 raw rw
32 raw rw
```

</details>

### unnumbered - Unidentified RGBCW light on a two-wire LED driver

- Brand: LSC Smart Connect (assumed)

**First-hand dump** (confirmed)

- Chip: bk7238
- Module: T1-U-HL
- Product key: `keytfesxxsqewnqy`
- Versions: firmware 1.0.43
- WiFi of the original firmware: was set up

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | CLOCK | `iicscl` |  |
| P26 | DATA | `iicsda` |  |

Configuration: `category` = 0505, `cmod` = rgbcw, `dmod` = 6, `module` = T1-U-HL, `Jsonver` = 1.0.0

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.0.0
brightmax: 100
brightmin: 10
bleonoff: 1
cagt: 20
category: 0505
cmod: rgbcw
colormax: 100
colormin: 10
colorpfun: 0
control_priority: 1
crc: 42
cwmaxp: 100
cwtype: 0
dccur: 14
defbright: 100
defcolor: c
deftemp: 100
dmod: 6
drgbcur: 12
dwcur: 14
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
iicb: 0
iicc: 4
iicg: 1
iicr: 2
iicscl: 6
iicsda: 26
iicw: 3
mixway: 0
module: T1-U-HL
notdisturb: 0
onoffmode: 0
onofftime: 800
pairt: 18
pmemory: 1
prodagain: 0
remdmode: 3
remote_switch: 1
rgbt: 10
rstbr: 50
rstcor: r
rstnum: 3
title20: 1
wfcfg: spcl_auto
wfct: 10
wt: 20
```

</details>

> Logged by the dump firmware (Tuya storage at 0x1F5000). Which product it is, is not known yet.

> {'dmod 6 with the clock on P6 and the data on P26': 'the "light on a two-wire driver" family; no driver in the project\'s light packages reads iicr..iicw yet.'}

### unnumbered - Power Strip (4 sockets)

- Brand: LSC Smart Connect (assumed)

**First-hand dump from the OpenBeken project** (confirmed)

- Chip: bk7231n
- Module: CB3S
- Product key: `keyjup78v54myhan`
- Factory product: `z7vfikqqhyl9qjsl`
- Original hotspot: SmartLife
- Versions: firmware 1.1.17, base 40.00, protocol 2.2, lan 3.4, cad 1.0.5, cd 1.0.0, sub-MCU type 9 version 1.1.17
- WiFi of the original firmware: never set up

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | RELAY | `rl2_pin` | high |
| P7 | RELAY | `rl3_pin` | high |
| P8 | RELAY | `rl4_pin` | high |
| P10 | BUTTON | `total_bt_pin` | low |
| P14 | RELAY | `rl1_pin` | high |
| P23 | LED | `netled1_pin` | low |

Configuration: `module` = CB3S, `jv` = 1.0.5

<details><summary>All keys of the configuration</summary>

```
bt_type: 0
ch_cddpid1: 9
ch_cddpid2: 10
ch_cddpid3: 11
ch_cddpid4: 12
ch_dpid1: 1
ch_dpid2: 2
ch_dpid3: 3
ch_dpid4: 4
ch_num: 4
crc: 28
ffc_select: 0
jv: 1.0.5
module: CB3S
net_trig: 4
netled1_lv: 0
netled1_pin: 23
netled_reuse: 1
reset_t: 5
rl1_lv: 1
rl1_pin: 14
rl2_lv: 1
rl2_pin: 6
rl3_lv: 1
rl3_pin: 7
rl4_lv: 1
rl4_pin: 8
total_bt_lv: 0
total_bt_pin: 10
total_stat: 2
```

</details>

> A strip with four sockets and no energy meter (no ele_pin, vi_pin, sel_pin_pin). The same product key as the Power Strip (3 Sockets + 2 USB, 3211131) and the same family of keys, so the product key names the firmware family of the strip, not the article.

> netled_reuse 1 and no led pins: the one LED on P23 serves as the WiFi LED and as the socket indicator (guess). total_bt P10 is the common button.

> Which Action article this is is not known.

### unnumbered - Device without a configuration (product key keycs439tffj9cw5)


**First-hand dump from the OpenBeken project** (confirmed)

- Product key: `keycs439tffj9cw5`
- Factory product: `yrg6a649fkozp1hw`
- Original hotspot: SmartLife
- Versions: firmware 1.0.4, base 40.00, protocol 2.3, lan 3.5, cad 1.0.5, cd 1.0.0, sub-MCU type 9 version 1.0.4
- WiFi of the original firmware: never set up

No `user_param_key` in this backup: the pins are built into the firmware of the device.

> No user_param_key and no schema: the pins are built into the firmware and the device was never paired. Protocol 2.3 / LAN 3.5 and CAD 1.0.5 are those of the newer lights (BK7231N CB modules from 2023 on, T1 modules). Which product it is is not known.

### unnumbered - Light with extra raw datapoints (schema e1mo65kg)


**First-hand dump from the OpenBeken project** (confirmed)

- Chip: bk7231n
- Schema: `e1mo65kg`
- WiFi of the original firmware: never set up

No `user_param_key` in this backup: the pins are built into the firmware of the device.

<details><summary>Datapoints (20)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
28 string wr maxlen 255
29 string rw maxlen 255
30 raw rw
31 raw rw
32 raw rw
33 raw rw
34 bool rw
35 raw rw
41 bool rw
82 raw rw
209 raw rw
210 raw rw
```

</details>

> A light with the standard datapoints 20 to 29 and 31 to 35 plus 41 (bool), 82, 209 and 210 (raw). Datapoint 30 and 35 (raw) are not in the Frameless Ceiling Light; 82, 209 and 210 are not in any other backup. No device info and no configuration in the backup, so the product is not known.

### unnumbered - Strip-family device (product key keyj3w8cmutjmwk5, firmware 1.1.2)


**First-hand dump from the OpenBeken project** (confirmed)

- Chip: bk7231n
- Product key: `keyj3w8cmutjmwk5`
- Versions: firmware 1.1.2, base 40.00, protocol 2.3, lan 3.5, cad 1.0.5, cd 1.0.0, sub-MCU type 9 version 1.1.2
- WiFi of the original firmware: never set up

No `user_param_key` in this backup: the pins are built into the firmware of the device.

> No configuration and no schema, only the device info. The product key is the one of the whole strip family (3008407, 3202086, 3202653.1, 3216802), the firmware 1.1.2 sits between 1.0.18 and 1.1.8. Which strip it is is not known.

### unnumbered - LED Strip (60 LEDs, RGB + cold/warm white PWM)

- Brand: LSC Smart Connect (assumed)

**First-hand dump from the OpenBeken project** (confirmed)

- Chip: bk7231n
- Module: CBU
- Schema: `e1mprz1s`
- WiFi of the original firmware: was set up

| Pin | Role | Key | Active |
|---|---|---|---|
| P7 | WARM | `w_pin` | high |
| P8 | COLD | `c_pin` | high |
| P9 | BUTTON | `key_pin` | low |
| P16 | DATA | `mosi` |  |
| P22 | POWER | `ctrl_pin` | high |
| P23 | MIC | `micpin` |  |
| P26 | IR | `irpin` |  |

Configuration: `category` = 0505, `cmod` = rgbcw, `LedNum` = 60, `totallen` = 2000, `colororder` = 2, `pwmhz` = 1000, `module` = CBU, `Jsonver` = 1.0.3

<details><summary>All keys of the configuration</summary>

```
0err: 70
1err: 40
CS: 15
Jsonver: 1.0.3
LedNum: 60
SCL: 14
adclimit: 2400
aging: 0
beaconrc: 0
bitseq: 0
brifollow: 0
brightmax: 50
brightmin: 10
brightstep: 20
c_lv: 1
c_pin: 8
category: 0505
cdtime1: 60
cdtime2: 120
cdtime3: 180
cmod: rgbcw
colormax: 50
colormaxp: 50
colormin: 10
colororder: 2
colorpfun: 1
crc: 93
ctrl_lv: 1
ctrl_pin: 22
customcode: 00ef
cwmaxp: 100
defbright: 100
defcolor: c
deftemp: 0
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
irfunc: 1
irpin: 26
ismusic: 1
k1dfunc: 3
key_lv: 0
key_pin: 9
keyfunc: 1
knum: 1
ktime: 3
leaderr: 15
micpin: 23
micproc: 800
miso: 17
module: CBU
mosi: 16
notdisturb: 0
onoffmode: 1
pairt: 606
pmemory: 1
pwmhz: 1000
remdmode: 0
rstbr: 50
rstcor: c
rstmode: 2
rstnum: 3
rsttemp: 0
sensimax: 300
sensimin: 100
sfunc: 5
slidemod: 2
starterr: 20
title20: 1
totallen: 2000
w_lv: 1
w_pin: 7
wfcfg: spcl_auto
wfct: 3
```

</details>

<details><summary>Datapoints (14)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
27 string wr maxlen 255
33 raw rw
46 value ro 1..10000 step 1 scale 0
47 value ro 1..1024 step 1 scale 0
52 raw rw
53 value rw 1..1000 step 1 scale 1
56 raw rw
61 raw rw
```

</details>

> 60 addressable LEDs (colororder 2) on P16 plus cold white on P8 and warm white on P7 (PWM), supply P22, key P9, IR P26, microphone P23, totallen 2000. No device info in the backup, so no product key; the pin set matches none of the project's strips. The datapoint 53 has scale 1, the Monitor Strip and the XXL Strip have it without.

> Colour order 2 has no confirmation yet (0 = RGB and 1 = RBG are); read as GRB.

### unnumbered - Single-colour bulb (white, category 0501)

- Brand: LSC Smart Connect (assumed)

**First-hand dump from the OpenBeken project** (confirmed)

- Chip: bk7231t
- Module: WBLC5
- Product key: `keytg5kq8gvkv9dh`
- Schema: `0000031z9j`
- Original hotspot: SmartLife
- Versions: firmware 2.9.15, base 40.00, protocol 2.2, lan 3.3, cad 1.0.2, cd 1.0.0
- WiFi of the original firmware: was set up

| Pin | Role | Key | Active |
|---|---|---|---|
| P24 | COLD | `c_pin` | high |

Configuration: `category` = 0501, `cmod` = c, `dmod` = 0, `pwmhz` = 3000, `module` = WBLC5, `Jsonver` = 1.1.8

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.1.8
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 24
cagt: 40
category: 0501
cmod: c
colormax: 100
colormin: 10
crc: 61
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 100
dmod: 0
module: WBLC5
onoffmode: 1
pmemory: 1
prodagain: 1
pwmhz: 3000
remdmode: 0
rgbt: 0
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 100
title20: 1
wfcfg: spcl_auto
wfct: 3
wt: 0
```

</details>

<details><summary>Datapoints (11)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
30 raw rw
31 raw rw
32 raw rw
33 raw rw
41 bool rw
```

</details>

> One white PWM channel on P24, 3000 Hz, active high; dmod 0. A bulb of the family of product key keytg5kq8gvkv9dh (all the white and colour bulbs); the datapoint set is the one of a white bulb, without the colour (24) and temperature (23) datapoints.

> Which Action article this is is not known. The module WBLC5 is the 'LC' (lamp) module of the WB family, a BK7231T.

### unnumbered - Device with an own product key (pk inlakmu7zngkf35i)


**First-hand dump from the OpenBeken project** (confirmed)

- Product key: `inlakmu7zngkf35i`
- Firmware key: `keyespmfhdd3nejx`
- Schema: `fau4i0`
- Versions: firmware 1.0.6, base 40.00, protocol 2.3, lan 3.5, cad 1.0.5, cd 1.0.0, sub-MCU type 9 version 1.0.6
- WiFi of the original firmware: never set up

No `user_param_key` in this backup: the pins are built into the firmware of the device.

> The first backup where the product key (pk) and the firmware key (firmk) differ: pk inlakmu7zngkf35i has no 'key' prefix, firmk keyespmfhdd3nejx has. The HDMI Sync Boxes show the same kind of pk without the prefix (aceyfgaokqwk4nzj, qlacxsuaivz6ucvj): a product registered on the maker's own Tuya account, built from a firmware template (firmk). So pk names the product, firmk the family it was built from (a reading).

> No user_param_key and no schema in the backup, the time zone setting is +00:00 (the others +01:00); chip and product are not known.

Other keys of the storage: `rcs.active`, `tuya_seed`, `wf_start_md`, `timer_arr`

### unnumbered - Smart Outdoor Wall Light


**Cloudcutter database** (probable), Smart Outdoor Wall Light

- Chip: BK7231N
- Module: CB2L
- Product key: `key8u54q9dtru5jw`
- Schema: `00000370vp`
- Original hotspot: SmartLife
- Original firmware: 1.2.16

| Pin | Role | Key | Active |
|---|---|---|---|
| P6 | BLUE | `b_pin` | high |
| P7 | WARM | `w_pin` | high |
| P8 | COLD | `c_pin` | high |
| P24 | GREEN | `g_pin` | high |
| P26 | RED | `r_pin` | high |

Configuration: `category` = 0505, `cmod` = rgbcw, `dmod` = 0, `pwmhz` = 1000, `module` = CB2L, `Jsonver` = 1.0.0

<details><summary>All keys of the configuration</summary>

```
Jsonver: 1.0.0
b_lv: 1
b_pin: 6
brightmax: 100
brightmin: 10
c_lv: 1
c_pin: 8
cagt: 20
category: 0505
cmod: rgbcw
colormax: 100
colormin: 10
colorpfun: 0
crc: 20
cwmaxp: 100
cwtype: 0
defbright: 100
defcolor: c
deftemp: 0
dmod: 0
g_lv: 1
g_pin: 24
gmkb: 60
gmkg: 60
gmkr: 80
gmwb: 75
gmwg: 70
gmwr: 100
mixway: 0
module: CB2L
notdisturb: 0
onoffmode: 0
pmemory: 1
prodagain: 0
pwmhz: 1000
r_lv: 1
r_pin: 26
remdmode: 0
rgbt: 10
rstbr: 50
rstcor: c
rstnum: 3
rsttemp: 0
title20: 1
w_lv: 1
w_pin: 7
wfcfg: spcl_auto
wfct: 3
wt: 20
```

</details>

<details><summary>Datapoints (9)</summary>

```
20 bool rw
21 enum rw [white, colour, scene, music]
22 value rw 10..1000 step 1 scale 0
23 value rw 0..1000 step 1 scale 0
24 string rw maxlen 255
25 string rw maxlen 255
26 value rw 0..86400 step 1 scale 0
28 string wr maxlen 255
41 bool rw
```

</details>
