<!-- Written by tools/product_database.py from lib/custom_firmware/user_param_keys.yaml, do not edit by hand. -->

# Lexicon of the `user_param_key` keys

The hardware configuration the original Tuya firmware keeps in the flash. How sure each meaning is: **sure** (the data leaves no
doubt), **likely** (name and values fit), **unknown** (no meaning derivable). The table is
`Action LSC Smart Connect Firmware/lib/custom_firmware/user_param_keys.yaml`, the findings are in [device detection](device_detection.md).

## identity

| Key | Kind | Use | Sure | Meaning |
|---|---|---|---|---|
| `Jsonver` | text | ignore | likely | Version of the configuration format (1.0.0, 1.1.8, ...), written by the firmware (jsonver, jv are the same key in the spelling of other firmware lines) |
| `jsonver` | text | ignore | likely | See Jsonver |
| `jv` | text | ignore | likely | See Jsonver (switches, plugs) |
| `module` | text | identify | sure | Tuya module (CB2S, CB3S, WB3S, T1-U-HL, ...). Its prefix says the chip, see module_chips (Only the module, not the product: many products use the same module) |
| `crc` | number | ignore | likely | Checksum of the configuration, differs with every edit (Not suitable for detection, even two units of one product differ) |
| `category` | enum | identify | sure | Kind of light, in 260 of 260 profiles: 0501 = one colour (c), 0502 = cold + warm (cw), 0503 = RGB, 0504 = RGB + c, 0505 = RGB + c + w (1101, 1102 occur 3 times (strip with SPI driver, CW light): other class, not understood) |
| `wifi_cofig_ver` | text | ignore | unknown | Version of the WiFi part of the configuration (sic) |
| `prodagain` | flag | ignore | guess | The factory test runs again at the next start (production test flag) |
| `title20` | flag | ignore | guess | Flag of the Tuya light firmware (0 or 1), no visible effect known |

## network

| Key | Kind | Use | Sure | Meaning |
|---|---|---|---|---|
| `pairt` | number | ignore | likely | Duration of the pairing mode in seconds (15 ... 360) |
| `rstnum` | number | ignore | likely | Number of power cycles that put the light into pairing mode |
| `rstcnt` | number | ignore | likely | See rstnum (switches) |
| `reset_t` | number | ignore | likely | Seconds a button is held to reset, switches and plugs |
| `rsthold` | number | ignore | likely | See reset_t |
| `net_t` | number | ignore | unknown | Seconds, 180 or 300 |
| `net_type` | enum | ignore | unknown | Only ever 0 |
| `bleonoff` | flag | ignore | likely | Bluetooth on/off (BK7231N CB modules) |
| `beaconrc` | flag | ignore | guess | BLE beacon / remote control switch (0 or 1; SPI strips) |
| `control_priority` | enum | ignore | guess | Which control source wins when app, remote and key meet (1 on newer T1 lights) |
| `remote_switch` | flag | ignore | guess | A remote (RF/BLE) may switch the light (1) |
| `rstmode` | enum | ignore | guess | What the power cycles that reset the light do: 0 = off, 1, 2 = variants of the pairing |
| `wfct` | number | ignore | guess | Seconds the light flashes to say that it waits for pairing (3, 10) |
| `net_trig` | enum | ignore | guess | How the key starts pairing (0 ... 4; 2 on the power strip: a long press of the common button) |
| `wfcfg` | enum | ignore | likely | WiFi pairing method (spcl, spcl_auto, low_auto, prod, 1, 2); spcl_auto on every Action light of the dumps |
| `ble_pair_time` | number | ignore | guess | Seconds the Bluetooth pairing stays open (30; BK7238 plugs) |
| pattern `^(on_off_cnt|onoff_clear_t|onoff_n|onoff_rst_m|clean_t|rstcor|rstindic)$` | number | ignore | likely | Counting power cycles (on-off-on) to start pairing, and when the counter clears |

## light_tuning

| Key | Kind | Use | Sure | Meaning |
|---|---|---|---|---|
| `notdisturb` | flag | tuning | likely | 'Do not disturb': no light when the power returns |
| `pmemory` | flag | tuning | likely | Remember the state over a power loss |
| `onoffmode` | enum | tuning | likely | Fade or jump when switching on and off |
| `onofftime` | number | tuning | likely | Duration of that fade in ms |
| `aging` | flag | ignore | likely | Ageing test of the factory |
| `brifollow` | flag | tuning | guess | The brightness set in one mode (white / colour) is kept when the mode changes |
| `brightstep` | number | tuning | likely | Brightness step of a key press or remote key in % (10 or 20) |
| `colorpfun` | flag | tuning | guess | Power limit in colour mode, see colormaxp (0 or 1) |
| `colormaxp` | number | tuning | guess | Maximum power of the colour channels in % (100, 150) |
| `remdmode` | enum | tuning | guess | Dimming mode of the remote (0 ... 3) |
| `rgbt` | number | tuning | guess | Colour transition time (10 or 20) |
| `wt` | number | tuning | guess | White transition time (the white twin of rgbt: 10, 13, 15, 20) |
| `cagt` | number | tuning | guess | Colour/ambient gradient time of scenes (10, 14, 15, 20) |
| `slidemod` | enum | tuning | guess | Direction/mode of the colour running along a strip (0 ... 2) |
| pattern `^gm[kw][rgb]$` | number | tuning | likely | Gamma/correction per channel: gmkr, gmkg, gmkb for colour, gmwr, gmwg, gmwb for white (33 ... 100) |
| pattern `^(brightmin|brightmax|colormin|colormax)$` | number | tuning | likely | Lowest/highest brightness (white) or colour value in % |
| pattern `^(defbright|deftemp|defcolor|rstbr|rsttemp|rstcor)$` | number | tuning | likely | Value at power-on (def*) or after a reset by power cycles (rst*): brightness, colour temperature, colour (c, cw, r, g, b) |
| pattern `^(rgbt|wt|cagt|remdmode|prodagain|title20|crcmode)$` | number | tuning | unknown | Present in almost every light profile, no meaning derivable (title20 is 0 or 1, the others small numbers) |
| pattern `^(tempstep|brightstep|scenespct|irstep|brifollow|cjccur|cjwcur|ehccur|ehwcur|rgbto[cw][hs]|segdim|swgmod|wgmod|scgmod|slidemod|brightmem)$` | number | tuning | unknown | Steps/time/limit of the remote and the scenes, not derivable |
| pattern `^(sensimax|sensimin|micproc|adclimit)$` | number | tuning | likely | Thresholds of the microphone |
| pattern `^(ch[0-9]*_stat|nightled|nightbrig|nightcct|workbrig|workcct|leisbrig|leiscct)$` | number | tuning | likely | Start state of a channel (ch*_stat) or the night / work / leisure scene (brightness, colour temperature) |
| pattern `^(day|dusk|evenfall|evening|night)$` | number | tuning | likely | Light thresholds of a twilight sensor |

## light

| Key | Kind | Use | Sure | Meaning |
|---|---|---|---|---|
| `cmod` | enum | identify | sure | Colour mode of the light: c, cw, rgb, rgbc, rgbcw (old firmware: a number) (Same information as category, 285 of 285 profiles agree) |
| `dmod` | enum | identify | likely | Driver of the LEDs: 0 = PWM on pins (193 of 194), 2 ... 7 = a chip on two wires (iicscl, iicsda; 35 profiles with 6, 15 with 2, 11 with 3, 5 with 4, 6 with 5, 3 with 7) (Which chip a number stands for (SM2135, BP5758D, ...) is not in the data. The currents (dccur, dwcur, drgbcur) and the channel keys (iicr, iicg, iicb, iicc, iicw) help to tell them apart, see the Tuya driver table in tools/tuya_profile.py) |
| `pwmhz` | number | identify | sure | PWM frequency in Hz (1000 ... 18000) |
| `cwmaxp` | number | tuning | likely | Maximum power of cold/warm white in % |
| `ismusic` | flag | identify | likely | The light has a microphone / music mode |
| `LedNum` | number | identify | sure | Number of addressable LEDs |
| `lednum` | number | identify | sure | See LedNum |
| `colororder` | enum | identify | likely | Order of the colours in the LED's data (0 RGB, 1 GRB, 2 ...) |
| `tempmix` | list | tuning | unknown | Table for mixing colour temperature (T18 ... T100) |
| `totallen` | number | identify | guess | Length of the strip the scenes are laid out for: 500 on the cut-to-length strips, 18 on the Wall Washer (equals its LedNum) |
| `mixway` | enum | tuning | guess | Mix of colour and white when both are on (0 or 3) |
| `cwtype` | enum | identify | likely | White channels: 0 = cold and warm are two brightnesses, 1 = brightness + colour temperature |
| `rgbtoch` | number | tuning | guess | Hue of the RGB mix that stands for cold white (220) |
| `rgbtocs` | number | tuning | guess | Saturation for cold white (0) |
| `rgbtowh` | number | tuning | guess | Hue for warm white (35) |
| `rgbtows` | number | tuning | guess | Saturation for warm white (700, i.e. 70 % in tenths) |
| pattern `^(iicr|iicg|iicb|iicc|iicw)$` | number | identify | likely | Output of the driver chip that carries red, green, blue, cold, warm (0 ... 4) |
| pattern `^(dccur|dwcur|drgbcur|campere|wampere|iicccur|iicwcur|2235ccur|2235wcur)$` | number | identify | likely | Drive current of the driver chip for colour (c...) and white (w...) channels, a code of the chip, not mA |

## pins

| Key | Kind | Use | Sure | Meaning |
|---|---|---|---|---|
| `r_pin` | pin | pin | sure | PWM output, red |
| `g_pin` | pin | pin | sure | PWM output, green |
| `b_pin` | pin | pin | sure | PWM output, blue |
| `c_pin` | pin | pin | sure | PWM output, cold white (a light with one white channel: this one) |
| `w_pin` | pin | pin | sure | PWM output, warm white |
| `ele_pin` | pin | pin | sure | Energy meter, CF (BL0937) |
| `vi_pin` | pin | pin | sure | Energy meter, CF1 |
| `sel_pin_pin` | pin | pin | sure | Energy meter, SEL (switch between voltage and current) |
| `iicscl` | pin | pin | sure | Clock of the LED driver on two wires |
| `iicsda` | pin | pin | sure | Data of the LED driver on two wires |
| `mosi` | pin | pin | sure | Data line of the LED strip (SPI MOSI) |
| `ctrl_pin` | pin | pin | likely | Enable of the supply of the LEDs |
| `micpin` | pin | pin | sure | Microphone (ADC) |
| `ir` | pin | pin | likely | IR receiver (the same, older spelling) |
| `infre` | pin | identify | likely | IR emitter |
| `buzzer_io` | pin | pin | sure | Buzzer |
| `miso` | pin | identify | likely | See MISO |
| pattern `^(.+)_lv$` | level | pin | sure | Level at which the pin is active: 1 = high, 0 = low (the key of the pin with _lv instead of _pin) |
| pattern `^rl[0-9]+_pin$` | pin | pin | sure | Relay N |
| pattern `^(led|netled|net_led)[0-9]*_pin$` | pin | pin | sure | LED N (led*) or the WiFi LED (netled*, net_led_pin) |
| pattern `^bt[0-9]*_pin$` | pin | pin | sure | Button N |
| pattern `^(key_pin|total_bt_pin|reset_pin|k[0-9]+pin_pin)$` | pin | pin | sure | Button of a light (key_pin, k2pin_pin ...) or the common button of a multi-channel device (total_bt_pin) |
| pattern `^(wfst_pin|status_led_pin)$` | pin | pin | sure | WiFi status LED |
| pattern `^(MOSI|SCL|CS|MISO)$` | pin | identify | likely | The other pins of the SPI bus of a strip (unused by the project: the strip is driven over MOSI only) |
| pattern `^(irpin|infrr|ir_pin)$` | pin | pin | sure | IR receiver |
| pattern `^(rl_on[0-9]_(pin|lv)|rl_off[0-9]_(pin|lv))$` | pin | pin | likely | Latching relay: coil for on / for off |
| pattern `^(onoff[0-9]|basic_pin_pin|total_led_pin)$` | pin | identify | likely | Pin of a relay / LED of a multi-channel device in the newer spelling |
| pattern `_pin$` | pin | identify | likely | A pin of a part not named in this table (the name of the key says which) |

## energy

| Key | Kind | Use | Sure | Meaning |
|---|---|---|---|---|
| `resistor` | number | identify | likely | Shunt of the energy meter in milliohm (1 = 1 mOhm) (1 on the power strip 3211131; ltchiptool reads it as the shunt too. The calibration of this project for LSC plugs (current_resistor 0.00107) is for that shunt) |
| `over_cur` | number | tuning | likely | Overcurrent protection: switches off above this many milliampere, 0 = off (17000 on the 16 A power strip 3211131, 18000 on the plug 3202087.1) |
| `over_vol` | number | tuning | likely | Overvoltage protection: switches off above this many volts, 0 = off (0 on 3211131, 280 on the plug 3202087.1 (T1-2S-NL)) |
| `lose_vol` | number | tuning | likely | Undervoltage protection: switches off below this many volts, 0 = off (0 on 3211131, 170 on the plug 3202087.1 (T1-2S-NL)) |
| `vol_def` | number | tuning | guess | Voltage assumed before the first reading (or the nominal voltage), 0 = none (0 on 3211131) |
| `ele_fun_en` | flag | identify | likely | Energy metering on (1) or off (0): with 1 the device reports power, current, voltage (datapoints 17..20) (1 on 3211131, whose schema has 17 energy, 18 current, 19 power, 20 voltage) |
| `chip_type` | enum | identify | guess | Type of the energy meter chip; 0 with ele_pin / vi_pin / sel_pin_pin = BL0937 (HLW8012 family) (0 on 3211131, where ltchiptool names the chip BL0937 from its pins) |
| pattern `^(chip_type|vol_def|lose_vol|over_cur|over_vol|over_pow|min_power_report|ele_fun_en|resistor|ffc_select|campere)$` | number | identify | likely | Energy meter: chip variant, nominal and limit values (units not documented) |

## object

| Key | Kind | Use | Sure | Meaning |
|---|---|---|---|---|
| `sw` | object | identify | likely | The whole configuration as one nested JSON (newer firmware, switches and plugs): channels, buttons, relays, net LED |

## mcu

| Key | Kind | Use | Sure | Meaning |
|---|---|---|---|---|
| `baud` | number | identify | sure | Baud rate of the Tuya MCU (the project reads it, tuya_config.cpp) |
| pattern `^(series_tx|series_rx|ele_tx|ele_rx|wifi_bdrate|series_baud)$` | number | identify | likely | UART of a Tuya MCU or of an energy chip: pins and baud rate |

## buttons

| Key | Kind | Use | Sure | Meaning |
|---|---|---|---|---|
| `knum` | number | identify | likely | Number of keys on the device (1 ... 3) |
| `ktime` | number | tuning | guess | Time of a long press (3, 5, 10; in seconds as far as the values go) |
| `keyfunc` | enum | tuning | guess | What the keys do: 1 = the standard set (on/off, mode, brightness) |
| `sfunc` | enum | tuning | guess | Function of a short press of the key (1 ... 18, differs per product) |
| `lfunc` | enum | tuning | guess | Function of a long press of the key |
| pattern `^k[0-9]+dfunc$` | enum | tuning | likely | Function of a double press of key N (d = double, from the trio k2dfunc, k2lfunc, k2sfunc) |
| pattern `^k[0-9]+lfunc$` | enum | tuning | likely | Function of a long press of key N |
| pattern `^k[0-9]+sfunc$` | enum | tuning | likely | Function of a short press of key N |
| pattern `^k[0-9]+[ls]dir$` | enum | tuning | guess | Direction of the dimming on a long (l) or short (s) press of key N |

## channels

| Key | Kind | Use | Sure | Meaning |
|---|---|---|---|---|
| `bt_type` | enum | identify | guess | Kind of the button: 0 = momentary |
| `netled_reuse` | flag | identify | likely | The WiFi LED is also a socket LED (1) |
| `netn_led` | enum | tuning | likely | How the LED shows 'no network' (n = no): off, on or blinking (0 ... 2) |
| `nety_led` | enum | tuning | likely | How the LED shows 'network connected' (y = yes) |
| `total_stat` | enum | tuning | guess | What the common button does with the sockets (0 ... 2; 2 = toggle all) |
| pattern `^ch_(num|flag[0-9]+|dpid[0-9]+|cddpid[0-9]+|stat[0-9]*)$` | number | datapoint | likely | Channel layout of a switch or plug: number of channels, datapoint of the switch (ch_dpid), of its countdown (ch_cddpid) |
| pattern `^(rand_dpid|cyc_dpid|inch_dp|init_conf|led_dp|lock_dp|backlit_dp|remote_add_dp|remote_list_dp)$` | number | datapoint | likely | Datapoint number for random timer, cycle, inching, power-on state, LED, child lock, backlight, remote pairing |
| pattern `^(rl[0-9]*_type|rl_type|bt[0-9]*_type|bt_type|total_stat|netn_led|nety_led|netled_reuse|reuse_led_m|mxcl_led_m|onoff_type|onoff_rst_type)$` | enum | ignore | unknown | Behaviour of relay, button, LED (latching or not, LED reused as WiFi indicator, ...) |

## ir

| Key | Kind | Use | Sure | Meaning |
|---|---|---|---|---|
| pattern `^irk[0-9]+(fun|val)$` | number | tuning | likely | Key N of the IR remote: function and code (up to 44 keys) |
| pattern `^(irfunset|irfunSet|irkeytype|irkfun|irfunc|irnightt)$` | list | tuning | likely | Table of the IR remote: code -> function |
| pattern `^(customcode|bitseq|leaderr|starterr|0err|1err)$` | number | identify | likely | Protocol of the IR remote: address (customcode), bit order, tolerances for lead, start, 0 and 1 bits |
| pattern `^cdtime[0-9]$` | number | tuning | likely | Countdown N of the remote in minutes (60, 120, 180, 240) |

## sensors

| Key | Kind | Use | Sure | Meaning |
|---|---|---|---|---|
| pattern `^(pir|sense|alarm|dimm|daylight|detec|hold|resume|preheat|h_sense|m_sense|l_sense).*$` | number | identify | likely | Motion sensor light (PIR): pin, range, delay, daylight limit, dimming |
| pattern `^(tmp|hum|temp_unit|one_wire|sensor_type|s_type).*$` | number | identify | likely | Temperature / humidity sensor |
| pattern `^(samp_pin|samp_sw_pin|samp_type|min_V|max_V|adclimit)$` | number | identify | unknown | Sampling of a voltage on an ADC pin (battery or mains monitoring) |

## covers

| Key | Kind | Use | Sure | Meaning |
|---|---|---|---|---|
| pattern `^(travel|trav|dev_ctrl|percent_ctrl|reverse_ctrl|dely_t|dry_|en_dry|blindt|stop_bt).*$` | number | identify | likely | Curtain / blinds / drying rack |

## security

| Key | Kind | Use | Sure | Meaning |
|---|---|---|---|---|
| pattern `^(door|gate|tamper|bz_|buzz|beep|sound|alarm).*$` | number | identify | likely | Door sensor, alarm, buzzer |

## other

| Key | Kind | Use | Sure | Meaning |
|---|---|---|---|---|
| pattern `^(backlit_select|backlit_io_pin|backlit_dp|light_status_select|zero_select|dctrl_select|mutex|basic_st|keynumber|series_ctrl|remote_select|owm|netnc|netyc|led_netn|led_nety|cd_flag[0-9]+|cdsval|dimval|dimt|dimmod|trigdelay|trigmod|lockt|nxtalm_t|lfunc|periodtime|cgmode|cgdirection|mix4to5|cctseg|whiteseg|rf_.*|remote_io)$` | number | ignore | unknown | Several lines of hardware have it (backlight, zero-crossing, series control, RF remote ...), nothing derivable from the name |
| pattern `^(ir_func|standtime|rl_drvtime|rl_drive_mode|rl[0-9]_drvtime|light_mode)$` | number | ignore | unknown | Timing / mode of relay drive or IR function, no meaning derivable |

## Module prefix and chip

| Prefix | Chip | Sure | Note |
|---|---|---|---|
| WBR | rtl8720cf | sure |  |
| CB | bk7231n | likely | 1 of 51 CB2S profiles is a BK7231S |
| WB | bk7231t | likely | Usually BK7231T (the database lists them as bk7231s, the same chip), but 4 of 73 WB3S profiles ship a BK7231N: the module name alone does not decide, the chip that runs the firmware does. WBR2 and WBR3 are Realtek (RTL8720CF) |
| T1 | bk7238 | sure |  |
