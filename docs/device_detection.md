# Finding the device: what the user_param_key says

The Action Smart-Home Custom Firmware has to find out which device it runs on. The only thing every Tuya device carries is the
`user_param_key` of the original firmware (the dump firmware logs it, `components/tuya_profile` reads it). The table of
its keys is `lib/custom_firmware/user_param_keys.yaml`, the tool for it `tools/user_param_keys.py`:

    python tools/user_param_keys.py explain '{Jsonver:1.0.0,module:CB2S,...}'   every key, with its meaning
    python tools/user_param_keys.py coverage --db <cloudcutter>/devices        what the table does not know yet
    python tools/user_param_keys.py chips --db <cloudcutter>/devices           module name -> chip, against the database

57 keys and 38 families (`rl1_pin`, `rl2_pin`, ... `irk1fun` ... `irk44val`) are described, each with how sure that is
(`sure`, `likely`, `unknown`) and what detection does with it: `identify` (describes the hardware), `pin`, `tuning`
(brightness limits, fades), `datapoint`, `ignore` (checksum, versions, timings). All 39 Action devices of the Cloudcutter
database are covered; of the 528 devices with a configuration, 119 keys are still missing (rare ones, none of an Action device).

## What the data says

- **`category` and `cmod` are the same information**, in 260 of 260 profiles: 0501 one colour, 0502 cold + warm, 0503 RGB,
  0504 RGB + c, 0505 RGB + c + w. 1101 and 1102 occur three times, a class we do not understand.
- **`dmod` names the LED driver**: 0 is PWM on pins (193 of 194), 2 to 7 are a chip on two wires (`iicscl`, `iicsda`). Which
  number is which chip (SM2135, BP5758D, ...) is not in the data, the currents (`dccur`, `dwcur`, `drgbcur`) and the
  channel keys (`iicr`, `iicg`, ...) tell variants apart.
- **The module name does not decide the chip.** CB is BK7231N and WB is BK7231T in almost all profiles, but 4 of 73 WB3S
  profiles carry a BK7231N and one CB2S a BK7231S. The chip that runs the firmware decides, not the label.
- **No two Action articles are told apart by a single key.** Of the 39 Action profiles, 24 differ in (category, colour mode,
  pins, LED count); the rest are identical hardware under several article numbers (e.g. 3000267, 3001686, 3001700,
  3001702 and 3006767 are the same two-channel white bulb: `c_pin` and `w_pin` alone). Detection finds the *hardware
  variant*, which is what the firmware needs; the article number is not in the flash.
- **Checksum, version, WiFi and pairing keys differ between builds of the same hardware** (`crc`, `Jsonver`, `wfcfg`, `pairt`,
  `rstnum`): `use: ignore`, they must not go into a fingerprint.

## The procedure (`tools/device_match.py`, reference implementation)

    python tools/device_match.py --chip bk7231n --file upk.txt [--stub]

Deterministic: the same keys give the same answer. The rules, in this order:

1. **The chip comes first.** A device is only compared with the devices of the **same chip** (the chip that runs the
   firmware), never with all devices. Without a chip it names no device.
2. **Exact**: among those, one device matches when no pin it knows contradicts the configuration (relays in the same order,
   other roles as sets; a device that knows fewer pins of a role is fine, one that knows more is wrong; the LED count
   equal where both know it; at least two pins agree). One winner: the device is named, its firmware is the answer.
3. **Same hardware**: several winners with identical pins and LEDs are one hardware under several article numbers; any of
   them runs the device, the lowest article is proposed.
4. **Closest**: winners with different pins: the best is proposed, the others listed, nothing installs by itself.
5. **New**: nobody matches. The device is not named. What the keys say stays (class, driver), what they do not say is
   **estimated optimistically** and marked as a guess: a draft device file (`--stub`) with the pins by role, the colour order
   (0 = RGB and 1 = RBG confirmed, 2 and up read as the next permutations), cold white = `c_pin`, warm white = `w_pin`.

The identity of a known device is never a guess, the pins and the function of a new one are. Tests:
`tests/test_device_match.py` runs the procedure on the confirmed backups (Panel Lights and the XXL Strip second version: exact;
Wall Washer and Strip Kit on the BK7238: exact; the 60-LED strip: new, with a draft that `esphome config` accepts; the Wall Washer
on the wrong chip: not named). The C++ matching in `components/device_detect` is still the older pin comparison; the rules
above are the specification for porting it.

## Patterns from the backups (OpenBeken project and the author's own)

Further first-hand backups (`docs/products/dumps.yaml`, origin "OpenBeken") are treated as confirmed, duplicates included: a
second backup of the same product only counts up the evidence. What they add:

- **The product key is a firmware family, not an article.** One key covers a whole line of hardware that Tuya built
  from the same firmware template. In the 39 Action Cloudcutter entries and all backups:

  | Product key | Articles |
  |---|---|
  | `keytg5kq8gvkv9dh` | 2578539, 3000267, 3000272, 3000273, 3001686, 3001702, 3004919, 3005364, 3006767, 3007257, ... (all the white and colour bulbs) |
  | `keyj3w8cmutjmwk5` | 3008407, 3202086 (x3 versions), 3202653.1, 3216802 (all the SPI strips of the BK7231N) |
  | `keyjup78v54myhan` | 2578685, 3202087, 3211131 and a 4-socket strip (plugs and power strips) |
  | `keynremrcjf97twe` | 3000342, 3004154, 3005457 |
  | `keyruxdxgav5kujk` | 3225769, 3225770 (the T1 SPI strips) |

  So the key gives the *family* (and with it the set of keys that can appear), the configuration gives the *variant*.
- **The firmware version is a second axis inside a family**: the same strip family runs 1.0.18 (XXL strip, first version), 1.1.2,
  1.1.8 (XXL strip, second version), 1.3.1 (Mousepad, Panel Lights). It is no replacement for the pins, but it orders the variants in time.
- **The sub-MCU entry of type 100 is the version of the configuration** (`jv`): 1.0.6 on the 3-socket strip, 1.0.4 on the
  plug, equal to `jv` each time. Type 9 is the firmware itself (equal to `swv`). A listing that shows type 100 is a plug or a strip.
- **`em_sys_env` names the chip family in three spellings**: `bk7231n` (BK7231N), `T1` (BK7238) and `BK7231S_2M` (the S variant of the BK7231T with 2 MB flash, WB modules). It is the second way, next to the module name, to read the chip from the storage; the chip that runs the firmware still decides.
- **`pk` and `firmk` can differ.** Normally both are the same `key...` string. A product registered on the maker's own Tuya account has a `pk` without the prefix (the HDMI Sync Boxes, and one backup with `pk` `inlakmu7zngkf35i`) and, where the firmware knows it, a `firmk` with the template it was built from. Read: `pk` names the product, `firmk` the family. The storage reader logs both now.
- **The factory product (`fac_pin`) is per production run**, not per product: the two backups of the 3-socket strip share
  it, the strips of one key family do not. It identifies a batch, not the article.
- **The WiFi-less states.** `gw_wsm` with `ssid` null and `stat` 0 (never set up) comes with `gw_ai` all null and no schema;
  a device that was set up has the cloud addresses in `gw_ai` and a schema. The detection must not rely on the schema.
- **Conflicts with other sources are settled by the backup**: the XXL LED Strip, second version, has cold white on P6 and warm
  white on P24 in the Tuya configuration (`c_pin` 6, `w_pin` 24), the device file from devices.esphome.io had them swapped.

### Classes by the combination of keys (`tools/user_param_keys.py classify` and `classes`)

The class is a deterministic function of the key set (`classify()`), checked on all 528 configurations of the Cloudcutter database:

| Class | Rule | Count | Further variants of the same rule |
|---|---|---|---|
| light | `category` 05xx / `cmod`, no relay | 289 | driver by keys: `r_pin`... PWM pins (152), `iicscl` two wires (75), `mosi` SPI strip (16) |
| switch | at least one `rlN_pin` | 200 | 1 relay 121, 2 relays 39, 3 or more 40; energy meter when `ele_pin`, `vi_pin`, `sel_pin_pin` all exist |
| sensor | `pir*`, `door*`, `samp_pin`, `basic_pin_pin`, ... | 17 | battery devices have `samp_pin` |
| unknown | none of the above | 26 | remotes (`wfst_pin`), generic controllers without pins |

What the keys cannot tell: a plug from a single-channel switch (same keys), a power strip from a plug with several relays
(only the count), and the article within a hardware group.
