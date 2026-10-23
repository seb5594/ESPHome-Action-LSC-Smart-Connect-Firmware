# release_update

An update entity that installs firmware straight from a release, on the device itself: Home Assistant shows
"Update available", one click downloads the image, checks it and restarts into it. Like ESPHome's
`update: platform: http_request`, but for the chips that component does not run on: Beken (BK72xx), Realtek
(RTL87xx) and LN882H, all through LibreTiny. The host platform works too, for tests.

## How it works

1. Every 6 hours (and 30 s after the start) it reads a manifest, the same format ESPHome's `http_request` update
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

The TLS certificate is not checked, the chips carry no root certificates. The MD5 in the manifest, fetched
before, is what protects the image.

## Example

```yaml
external_components:
  - source: Action LSC Smart Connect Firmware/components
    components: [release_update]

update:
  - platform: release_update
    id: firmware_update
    name: Firmware
    source: https://github.com/seb5594/ESPHome-Action-LSC-Smart-Connect-Firmware/releases/latest/download/lsc-3202087-de.json
    chip: bk7231n
```

- `source`: URL of the manifest. A relative `path` in it is taken relative to this URL.
- `chip` (optional): the `chipFamily` to take from the manifest, any build when left out.
- `update_interval` (default `6h`): how often to check.

`id(firmware_update).install_from("<manifest URL>")` installs the build of another manifest right away, whatever
its version: the release firmware of this project uses it to switch the language.

The release firmware (`lib/features/prebuilt_firmware.yaml`) carries it, firmware you build yourself doesn't
need it: the ESPHome dashboard installs that.
