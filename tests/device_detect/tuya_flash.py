#!/usr/bin/env python3
"""Writes a flash image with a Tuya key-value storage in it, for the tests of
components/device_detect.

    python tuya_flash.py out.bin '{Jsonver:1.1.8,module:CB2S,rl1_pin:8,...}' [--address 0x1EE000] [--schema]
                         [--wifi plain|base64|none] [--baud-cfg 9600]

The storage is built like the original firmware writes it, as bk7231tools
reads it (analysis/kvstorage.py): a key block encrypted with the master key,
data blocks encrypted with the key derived from it. Besides the device
configuration ("user_param_key") it holds device info and WiFi settings with
made-up secrets (SECRET_MARKER), which no output may ever show, and with
--schema the datapoint schema a paired device keeps. --wifi base64 stores the
network like newer firmware (wfb64), none like a device that never got one;
--baud-cfg the baud rate of a Tuya MCU like firmware with the pins built in.
Needs pycryptodome.
"""

import argparse
import base64
import struct

from Crypto.Cipher import AES

KEY_MASTER = b"qwertyuiopasdfgh"
KEY_PART_1 = b"8710_2M"
KEY_PART_2 = b"HHRRQbyemofrtytf"
MAGIC_KEY = 0x13579753
MAGIC_DATA_1 = 0x98761234
BLOCK, PAGE = 4096, 128
FLASH_SIZE = 0x200000

# A fixed key, the real ones are random per device.
INNER_KEY = bytes(range(0x40, 0x50))


def data_key(inner):
    return bytes((KEY_PART_1[i & 3] + KEY_PART_2[i] + inner[i]) % 256 for i in range(16))


def key_block():
    block = struct.pack("<II", MAGIC_KEY, sum(INNER_KEY)) + INNER_KEY
    block += b"\xff" * (BLOCK - len(block))
    return AES.new(KEY_MASTER, AES.MODE_ECB).encrypt(block)


def data_block(block_id, values):
    """One data block holding `values` (name -> bytes): an index page and data pages each."""
    pages = {}
    page = 1
    for name, value in values.items():
        index_page = page
        data_pages = max(1, -(-len(value) // PAGE))
        first, last = page + 1, page + data_pages
        if last > BLOCK // PAGE - 1:
            raise ValueError("values don't fit into one block")
        name_bytes = name.encode() + b"\0"
        index = struct.pack("<IIHBHIB", 0, len(value), block_id, index_page, 1, 0, len(name_bytes)) + name_bytes
        index += struct.pack("<HBB", block_id, first, last)
        pages[index_page] = ("index", index.ljust(PAGE, b"\0"))
        padded = value.ljust(data_pages * PAGE, b"\0")
        for i in range(data_pages):
            pages[first + i] = ("data", padded[i * PAGE:(i + 1) * PAGE])
        page = last + 1

    bitmap = bytearray(4)
    for number, (kind, _) in pages.items():
        if kind == "index":
            bitmap[number // 8] |= 1 << number % 8
    body = struct.pack("<HIB", block_id, 0, len(bitmap)) + bytes(bitmap)
    body = body.ljust(PAGE - 8, b"\0")
    for number in range(1, BLOCK // PAGE):
        body += pages.get(number, ("data", b"\0" * PAGE))[1]
    block = struct.pack("<II", MAGIC_DATA_1, sum(body) & 0xFFFFFFFF) + body
    return AES.new(data_key(INNER_KEY), AES.MODE_ECB).encrypt(block)


# Made-up secrets in the places the real ones sit. Readers must not show them.
SECRET_MARKER = "SECRET-DO-NOT-SHOW"

# The WiFi network of the image: what the universal firmware hands to ESPHome.
WIFI_SSID = SECRET_MARKER + "-ssid"
WIFI_PASSWORD = SECRET_MARKER + "-password"

# A light schema like the one of a paired device (ids, types, ranges).
SCHEMA = (
    '[{"mode":"rw","property":{"type":"bool"},"id":20,"type":"obj"},'
    '{"mode":"rw","property":{"range":["white","colour","scene","music"],"type":"enum"},"id":21,"type":"obj"},'
    '{"mode":"rw","property":{"min":10,"max":1000,"scale":0,"step":1,"type":"value"},"id":22,"type":"obj"},'
    '{"mode":"rw","property":{"type":"string","maxlen":255},"id":24,"type":"obj"},'
    '{"mode":"rw","id":51,"type":"raw"}]'
)


def wifi_settings(encoding):
    if encoding == "none":
        return '{"nc_tp":0,"ssid":null,"passwd":null,"md":0,"wfb64":0}'
    if encoding == "base64":
        ssid, password = (base64.b64encode(text.encode()).decode() for text in (WIFI_SSID, WIFI_PASSWORD))
        return f'{{"nc_tp":9,"ssid":"{ssid}","passwd":"{password}","md":3,"wfb64":1,"token":"{SECRET_MARKER}"}}'
    return f'{{"ssid":"{WIFI_SSID}","passwd":"{WIFI_PASSWORD}"}}'


def flash_image(user_param_key, address=0x1EE000, schema=False, wifi="plain", baud_cfg=None, protected_address=None):

    # pk and firmk are no secrets (the reader logs both) and, as on most devices, the same key.
    values = {
        "gw_bi": f'{{"uuid":"{SECRET_MARKER}","psk_key":"{SECRET_MARKER}","auth_key":"{SECRET_MARKER}"}}'.encode(),
        "gw_di": (
            f'{{"id":"{SECRET_MARKER}","swv":"1.1.8","bv":"40.00","pk":"keyabcdefgh1234","firmk":"keyabcdefgh1234"'
            + (',"s_id":"sch123"' if schema else "") + "}"
        ).encode(),
        "user_param_key": user_param_key.encode(),
        "gw_wsm": wifi_settings(wifi).encode(),
    }
    if not user_param_key:
        del values["user_param_key"]
    if baud_cfg:
        values["baud_cfg"] = f'{{"baud":{baud_cfg}}}'.encode()
    blocks = [data_block(1, values)]
    if schema:
        blocks.append(data_block(2, {"sch123": SCHEMA.encode()}))
    # 32 kB like the original: the key block, the values, empty data blocks.
    blocks += [data_block(block_id, {}) for block_id in range(len(blocks) + 1, 8)]
    storage = key_block() + b"".join(blocks)
    image = bytearray(b"\xff" * FLASH_SIZE)
    image[address:address + len(storage)] = storage
    if protected_address is not None:
        # A Tuya T1 (BK7238) keeps the factory data in a second storage of its own, with the same key: the identity
        # of the device (gw_bi) and no configuration. It sits before the main one (0x1E4000, the main one 0x1F5000).
        protected = key_block() + data_block(1, {"gw_bi": values["gw_bi"], "gw_wsm": wifi_settings("none").encode()})
        image[protected_address:protected_address + len(protected)] = protected
    return bytes(image)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output")
    parser.add_argument("user_param_key")
    parser.add_argument("--address", type=lambda text: int(text, 0), default=0x1EE000)
    parser.add_argument("--schema", action="store_true", help="add a datapoint schema, like a paired device")
    parser.add_argument("--wifi", choices=["plain", "base64", "none"], default="plain")
    parser.add_argument("--baud-cfg", type=int)
    parser.add_argument("--protected", type=lambda text: int(text, 0), help="address of a second, protected storage with the factory data only")
    args = parser.parse_args()
    with open(args.output, "wb") as handle:
        handle.write(flash_image(args.user_param_key, args.address, args.schema, args.wifi, args.baud_cfg, args.protected))


if __name__ == "__main__":
    main()
