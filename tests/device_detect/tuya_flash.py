#!/usr/bin/env python3
"""Writes a flash image with a Tuya key-value storage in it, for the tests of
components/device_detect.

    python tuya_flash.py out.bin '{Jsonver:1.1.8,module:CB2S,rl1_pin:8,...}' [--address 0x1EE000]

The storage is built like the original firmware writes it, as bk7231tools
reads it (analysis/kvstorage.py): a key block encrypted with the master key,
data blocks encrypted with the key derived from it. Besides the device
configuration ("user_param_key") it holds a few made-up values, so the
reader has to look for the right one. Needs pycryptodome.
"""

import argparse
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


def flash_image(user_param_key, address=0x1EE000):
    values = {
        "gw_bi": b'{"example":"made up for the test"}',
        "user_param_key": user_param_key.encode(),
        "gw_wsm": b'{"nc_tp":0}',
    }
    # 32 kB like the original: the key block, the values, empty data blocks.
    storage = key_block() + data_block(1, values) + b"".join(data_block(block_id, {}) for block_id in range(2, 8))
    image = bytearray(b"\xff" * FLASH_SIZE)
    image[address:address + len(storage)] = storage
    return bytes(image)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("output")
    parser.add_argument("user_param_key")
    parser.add_argument("--address", type=lambda text: int(text, 0), default=0x1EE000)
    args = parser.parse_args()
    with open(args.output, "wb") as handle:
        handle.write(flash_image(args.user_param_key, args.address))


if __name__ == "__main__":
    main()
