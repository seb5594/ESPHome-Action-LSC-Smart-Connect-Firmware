# Where the public binaries live

The thoughts behind the layout of the Collection. Built from it: the pages per chip, sorted by article number
(`scripts/collection_readme.py`). Still open: the chip in the titles of the releases and the downloads per chip. The question: how are the firmware files in the public
Collection repository (`scripts/publish_collection.py`) arranged so that people find the right one, a flashing tool
can be pointed at the right segment, and every download is counted?

## The one hard rule: downloads are only counted on release files

Gitea counts a download for every file attached to a release (`download_count` in the API; `scripts/download_stats.py`
adds them up and keeps a ledger for files that were replaced). A file that only sits in the git tree (the "Code" tab,
`raw/`) is **not counted**. So:

- the binaries stay release files, never files of the repository,
- the repository tree holds only the index pages that lead to them,
- "a folder per format" cannot exist on the release side (the files of a release are flat); the format is part of the
  file name (`<file>.esphome-ota.uf2`, `.app-partition-0x11000.bin`, `.openbeken-ota.rbl`, `.tuya-cloudcutter-ota.ug.bin`,
  `.app-partition-0xb000.bin`, see `scripts/collect_firmware.py`) and a column of the index pages.

## The axes, and which one gets the tree

| Axis | As the tree? | Why |
|---|---|---|
| **Chip (MCU / board)** | **yes, first level** | Chip generations are an indirect timeline (BK7231T -> BK7231N -> BK7238, Realtek next to them). A flashing path is bound to the chip: it decides the files that fit (`.rbl` / `.ug.bin` only for Beken, `0xb000` only for AmebaZ) and which tool can reach the device at all (Cloudcutter profiles exist per chip family). An end user knows it from the module name on the board (CB = BK7231N, WB = BK7231T, T1 = BK7238, WBR = Realtek). |
| **Article number** | **yes, second level** | Action numbers its products as they come: ascending is chronological, and it is what is printed on the box. |
| Format (file type) | no, a column | Already in the file name; five formats per device would only multiply the folders. The index says which format goes with which tool. |
| Brand (LSC / Battletron / Eurodomest) | no, a filter | A column and the section heading in the lexicon; the tree would split a product line (the HDMI Sync Box exists as two generations on two chips). |
| Device class (ceiling lights, strips, ...) | no, a filter | Same: a column, and `docs/devices.md` already groups by it. |
| CPU architecture (AArch) | no | Every target is a small ARM or Xtensa-class microcontroller of the same four vendors: it tells the user nothing the chip does not tell better. |

## The layout

Releases (the files, counted): unchanged, **one release per device**, tag `<article>-<product name>` as now. The
custom firmware reads `manifest.json`, whose download URLs point at those tags, so the tags are not renamed. What
could change: the **title** of the release starts with the chip (`BK7231N - 3202087 - Power Plug with energy monitoring`), so
the Releases page is already readable by chip.

Repository tree (index only, generated, no binaries):

```
README.md                      the chooser: chip -> tool, links to the chip pages
manifest.json                  what the custom firmware reads
bk7231t/README.md              2019-2022: WB modules. Cloudcutter, UART
bk7231n/README.md              2022-: CB modules. Cloudcutter, UART
bk7238/README.md               2025-: T1 modules. UART, OTA from the dump firmware
rtl8710bn/README.md            Realtek: Cloudcutter, UART
rtl8720cf/README.md            Realtek WBR3: UART (strapping pad PA00), not a release build yet
ln882h/README.md               Lightning: UART
esp8266/README.md              the replacement modules of the old heaters
```

Each `<chip>/README.md` is a table sorted by article number, then a spoiler per device:

```markdown
| Article | Device | Released | Sold until | Files | Downloads |
|---|---|---|---|---|---|
| 3202087 | Plug with energy monitoring | 2022-11 | | 5 | 412 |

<details>
<summary>3202087 - Plug with energy monitoring</summary>

| Format | File | For | Tool |
|---|---|---|---|
| ESPHome update | `lsc-3202087.esphome-ota.uf2` | device that runs ESPHome (web page, update entity) | the device itself, ltchiptool (UART) |
| App partition | `lsc-3202087.app-partition-0x11000.bin` | dump of the flash, written at 0x11000 | bk7231tools, ltchiptool |
| OpenBeken OTA | `lsc-3202087.openbeken-ota.rbl` | device that runs OpenBeken | web page of OpenBeken |
| Cloudcutter OTA | `lsc-3202087.tuya-cloudcutter-ota.ug.bin` | device with the original Tuya firmware | tuya-cloudcutter |

</details>
```

(The same `<details><summary>` spoilers fold the flashing guides and the lists of older versions, so a chip page stays
one screen long.)

## Which tool for which chip (to validate before it is printed)

| Chip | Tuya-Convert | Tuya Cloudcutter | UART |
|---|---|---|---|
| BK7231T / BK7231N | no | profiles for most Action products exist | always possible |
| BK7238 | no | profiles are rare for 2025 devices | always possible |
| RTL8710BN, RTL8720CF | no | profiles exist | RTL8720CF: strapping pad PA00 (bottom of the WBR3) |
| LN882H | no | not known | always possible |

Tuya-Convert is for the old ESP8266 devices only. The table is our reading, the UnTuyaOS3 side in particular wants a check
against the device list of the tool.

## Counting the downloads

`scripts/download_stats.py` already adds up the files of both repositories, with the ledger of replaced files, sorted by
what a file is. To fit the layout it would additionally:

1. group the report by **chip** (from the release title / file name) and then by **format**, with a total per chip,
2. list the devices per chip by downloads, so the chip pages and the "Downloads" release agree,
3. write the numbers into the chip pages **only on the weekly run** (a static page cannot show live numbers; the Releases
   page of Gitea is the live view).

What stays true: these are downloads of a file, not people; a device that installs its firmware by itself counts too.

## Open questions

- A tag with a slash (`bk7231n/3202087`) would make the Releases page look like folders, but whether Gitea serves
  download URLs of such tags reliably is untested; the proposal avoids it.
