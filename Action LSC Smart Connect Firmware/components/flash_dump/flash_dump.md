# flash_dump

Serves the flash of the chip over the web server of the device, to analyse a Tuya storage nobody can read yet. Part
of the dump firmware (`lib/dump/dump.yaml`).

| Path | Answer |
|---|---|
| `/hub/flash_info` | `size=<bytes>` |
| `/hub/flash_read` | the whole flash |
| `/hub/flash_read?offset=0x1F0000&length=0x10000` | that piece (decimal or `0x` hex; `offset` alone reads to the end) |

The paths are those of the kickstart firmware of LibreTiny, so `tools/tuya_profile.py` and `ltchiptool` read from them
as they are:

```
python tools/tuya_profile.py http://<device>/hub/flash_read
curl -o flash.bin "http://<device>/hub/flash_read"
```

## Safety

The flash holds the secrets of the device: the keys it logs into the Tuya cloud with and the WiFi network of the
original firmware. So nothing is served until the switch **Allow Flash Download** is on, and it goes off by itself
after `timeout` (10 minutes). While it is open the log says so. Keep the file to yourself, never commit it. If the
device uses the `auth` of the web server, the download is behind it.

## What the flash does and does not hold

An ESPHome firmware on a device overwrote the application of the original Tuya firmware, only the storage next to
it (BK7238: at 0x1F5000, with the key block before it) and the calibration survive. For a lamp whose pins are built
into the original firmware (no `user_param_key`), the pins are in that application: read the flash over the serial
port **before** the first flash (`ltchiptool flash read` / `bk7231tools read_flash`), then nothing is lost.

## Configuration

```yaml
flash_dump:
  id: dump_flash
  timeout: 10min        # how long the download stays open

switch:
  - platform: template
    name: Allow Flash Download
    lambda: return id(dump_flash).enabled();
    turn_on_action:
      - lambda: id(dump_flash).enable();
    turn_off_action:
      - lambda: id(dump_flash).disable();
```

Needs `web_server` (`ota: web_server` alone is not enough, the server must run). Works on LibreTiny (`lt_flash_read`).
