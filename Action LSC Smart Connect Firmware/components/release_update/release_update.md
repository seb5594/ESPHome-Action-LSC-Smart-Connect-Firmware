# release_update

An update entity that installs firmware straight from a release, on the device itself: Home Assistant shows
"Update available", one click downloads the image, checks it and restarts into it. Like ESPHome's
`update: platform: http_request`, but for the chips that component does not run on: Beken (BK72xx), Realtek
(RTL87xx) and LN882H, all through LibreTiny. The host platform works too, for tests.

## How it works

1. 30 s after the start and then every `update_interval` (6 hours by default) it reads a manifest, the same format ESPHome's `http_request` update
   reads:

   ```json
   {"name": "LSC Smart Connect Smart Plug", "version": "2.0.1.1",
    "builds": [{"chipFamily": "bk7231n", "ota": {"path": "lsc-3202087-de.uf2", "md5": "…"}}]}
   ```

2. A `version` newer than the running one (`esphome: project: version:`, compared number by number) makes the
   entity "available". Only the build with the right `chipFamily` counts.
3. Installing downloads the image over HTTPS, redirects included (GitHub serves release files from another host),
   and hands it to ESPHome's OTA backend, the same path an upload from the dashboard takes: it goes into the
   second app area, is checked against the MD5 of the manifest and the image format, and only then becomes the
   firmware that boots. A broken download leaves the running firmware alone.

**One manifest for all devices.** A `source` that ends in `#<device>` picks one device out of a manifest that holds
all of them (what the `Collection` repository publishes as `manifest.json`; the part after the `#` never goes to
the server):

```json
{"releases": "https://gitea.seb5594.xyz/seb5594/…/releases",
 "devices": {"3207958": {"name": "LSC Battletron Light Bar", "version": "2.0.1.2", "chip": "bk7231n",
                         "tag": "3207958-lsc-battletron-light-bar", "file": "….esphome-ota.uf2", "md5": "…"}}}
```

The firmware is `<releases>/download/<tag>/<file>`, one release (tag) per device. The manifest is parsed while it
arrives and only the entry of the device is kept, so it may grow to any size. `chip` is checked against the `chip` option, so a device
never takes the image of another chip.

**What protects the image.** The MD5 of the manifest catches a broken or a wrong file. It does not prove where the
file comes from: the chips carry no root certificates, so the TLS certificate of the server is not checked, and
whoever can redirect the traffic of your network can answer with a manifest and an image of their own. Install
updates in a network you trust, or upload the file yourself on the web page of the device.

## Fail-safe install

A device must never end up without a firmware that starts. The install (`installer.cpp`, the same code on the
chip and in the tests) keeps to one rule: the OTA area is opened only for an image that has proven what it can
prove before, and the chip keeps starting the running firmware until the whole image has passed the MD5 check.

| Step | Checked before anything is written | On failure |
| --- | --- | --- |
| manifest | it names an MD5 of 32 hex digits (a release without one is never offered) | nothing happens |
| memory | at least 30 kB of free heap for TLS and the buffers | nothing happens |
| download | it opens and announces a size of at least 64 kB | tried again, 3 downloads in all |
| first block | the first 512 bytes carry the UF2 magic numbers (no error page, no HTML) | nothing is written |
| OTA area | it takes an image of this size (`begin`) | nothing is written |
| every block | written as it arrives, the download may stall (15 s) or end early | the OTA area is dropped, tried again |
| whole image | `end()` compares the MD5 of all bytes with the manifest | the OTA area is dropped, the old firmware stays |

Only then the device restarts, into the new firmware. A failure of the network (no connection, stall, cut off)
is tried again from the start after 5 s and 10 s, the OTA area dropped in between. A failure of the image or the
flash is not: it would fail the same way again.

What is left after the restart: a new firmware that crashes while starting. ESPHome's safe mode
(`lib/core/core.yaml`) catches that: after 5 starts in a row that end within a minute, the device starts only WiFi
and OTA, so another firmware can be installed over the network. What no firmware can catch: the power going off
in the few seconds the bootloader of a Beken chip copies the new image into place after the restart.

The tests (`tests/test_release_update.py`, the installer against a download and a flash in memory) go through every
failure above and sweep the point where a download breaks over the whole image: in every case the chip either
starts the old firmware or the complete new one, never a part.

## The debug log

With `debug: true` the whole way of an update is in the log: the manifest URL, device and chip, how long the
manifest took and how big it was (the manifest itself at VERY_VERBOSE), the entry picked, the image URL and MD5,
the version comparison (`Running 2.0.3, released 2.0.4: update available`). On the HTTP side every connection with
its time (TLS or not), the status line, the announced size, each redirect (the query of a signed URL is left out)
and at VERY_VERBOSE every header. The install reports bytes, percent, bytes per second and free heap every second,
the error code of the OTA backend when it refuses (begin, write at which byte, end / MD5 mismatch), the total time
and the average speed, then the restart.

## Example

```yaml
external_components:
  - source: Action LSC Smart Connect Firmware/components
    components: [release_update]

update:
  - platform: release_update
    id: firmware_update
    name: Firmware
    source: https://gitea.seb5594.xyz/seb5594/Action_Battleton_Eurodomest_LSC-Smart-Custom-Firmware-Collection/raw/branch/main/manifest.json#3202087
    chip: bk7231n
```

- `source`: URL of the manifest, with `#<device>` for a manifest of all devices. A relative `path` in a manifest of
  one firmware is taken relative to this URL.
- `chip` (optional): the `chipFamily` to take from the manifest, any build when left out.
- `update_interval` (default `6h`): how often to check.

`id(firmware_update).install_from("<manifest URL>")` installs the build of another manifest right away, whatever
its version: the Action Smart-Home Custom Firmware uses it to install the firmware of the device it found (`…/manifest.json#<build>`).

Only the Action Smart-Home Custom Firmware carries it (`lib/features/prebuilt_update.yaml`), to install the firmware of
the device it found. That firmware has no update check any more: a check opens a TLS connection and holds the main
loop for seconds, which a Tuya MCU does not forgive. Its updates come over the web page of the device or from the
ESPHome dashboard.
