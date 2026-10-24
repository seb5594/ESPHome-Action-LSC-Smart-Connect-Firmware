// Serial flashing of Beken chips (BK7231N, BK7231T, BK7238) through their
// UART bootloader, ported from bk7231tools (MIT, github.com/tuya-cloudcutter/
// bk7231tools, serial/). No DOM in here: the page hands over a transport,
// the tests a simulated chip.
//
// Transport: { write(Uint8Array), read(timeoutMs) -> Uint8Array | null,
//              setBaudRate(rate), setSignals({ dataTerminalReady, requestToSend }) }

const CMND_PREAMBLE = [0x01, 0xe0, 0xfc];
const CMND_LONG = [0xff, 0xf4];
const RESP_PREAMBLE = [0x04, 0x0e];
const RESP_DATA = [0x01, 0xe0, 0xfc];
const RESP_LONG = [0xf4];

// Commands: code, long (with a 2 byte length) or short.
const LINK_CHECK = { code: 0x00, long: false };
const READ_REG = { code: 0x03, long: false };
const REBOOT = { code: 0x0e, long: false };
const SET_BAUD_RATE = { code: 0x0f, long: false };
const CHECK_CRC = { code: 0x10, long: false };
const BOOT_VERSION = { code: 0x11, long: false };
const FLASH_WRITE_4K = { code: 0x07, long: true };
const FLASH_READ_4K = { code: 0x09, long: true };
const FLASH_READ_SR = { code: 0x0c, long: true };
const FLASH_WRITE_SR = { code: 0x0d, long: true };
const FLASH_GET_MID = { code: 0x0e, long: true };
const FLASH_ERASE = { code: 0x0f, long: true };

const ERASE_4K = 0x20;
const SECTOR = 0x1000;

// SCTRL_CHIP_ID of the boot ROM.
export const CHIP_IDS = { 0x7231c: "bk7231n", 0x7231a: "bk7231t", 0x7238: "bk7238", 0x7231: "bk7231q", 0x7252: "bk7252" };

// CRC-32 of the first 256 bytes of known bootloaders (bk7231tools,
// serial/base/enums.py): chip, whether it is the full boot ROM protocol,
// flash size when the bootloader can't tell.
export const BOOTLOADERS = {
  0xe14191ba: { chip: "bk7231n", full: true },
  0x9b49bf9c: { chip: "bk7231n", full: true },
  0xf42f8c32: { chip: "bk7238", full: true },
  0x6beb0924: { chip: "bk7238", full: true },
  0xc1eca871: { chip: "bk7231t", full: false, flashSize: 0x200000 },
  0x4b31e44d: { chip: "bk7231t", full: false, flashSize: 0x200000 },
  0xba54c1b8: { chip: "bk7231t", full: false, flashSize: 0x200000 },
  0xe5cbc953: { chip: "bk7231t", full: false, flashSize: 0x200000 },
  0x2739019f: { chip: "bk7231u", full: false, flashSize: 0x200000 },
  0xf0231ef6: { chip: "bk7231q", full: false },
  0xff5a3eac: { chip: "bk7231q", full: false },
  0x39f9b50c: { chip: "bk7252", full: false },
  0xe3a27c26: { chip: "bk7252", full: false },
};

// Size of the status register per flash ID (bk7231tools, cmd_hl_flash.py).
const FLASH_SR_SIZE = {
  "0b4014": 2, "0b4015": 2, "0b4016": 2, "0b4017": 2, "0b6017": 2, "0e4016": 2, "1c3113": 1, "1c4116": 1,
  "1c7015": 1, "1c7016": 1, "204016": 2, "514013": 1, "514014": 1, "5e4014": 1, "854215": 1, "852015": 2,
  "856013": 2, "856014": 2, "856016": 2, "856017": 2, "c22314": 2, "c22315": 2, "c84013": 1, "c84014": 2,
  "c84015": 2, "c84016": 1, "c86515": 2, "c86516": 2, "c86517": 2, "cd6014": 2, "e04013": 1, "e04014": 1,
  "eb6015": 2, "ef4016": 2, "ef4018": 2,
};

const CRC_TABLE = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table[n] = c >>> 0;
  }
  return table;
})();

export function crc32(data, crc = 0) {
  crc = ~crc >>> 0;
  for (const byte of data) crc = CRC_TABLE[(crc ^ byte) & 0xff] ^ (crc >>> 8);
  return ~crc >>> 0;
}

const u32 = (value) => [value & 0xff, (value >>> 8) & 0xff, (value >>> 16) & 0xff, (value >>> 24) & 0xff];
const readU32 = (data, at) => (data[at] | (data[at + 1] << 8) | (data[at + 2] << 16) | (data[at + 3] << 24)) >>> 0;
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

export class BekenFlasher {
  constructor(transport, log = () => {}) {
    this.transport = transport;
    this.log = log;
    this.buffer = [];
    this.chip = null;
    this.full = false;
    this.flashSize = 0;
    this.flashId = null;
  }

  // --- bytes in and out ----------------------------------------------------

  async write(bytes) {
    await this.transport.write(Uint8Array.from(bytes));
  }

  async fill(timeoutMs) {
    const data = await this.transport.read(timeoutMs);
    if (!data || data.length === 0) return false;
    this.buffer.push(...data);
    return true;
  }

  // Reads until `pattern` arrived, everything before it is dropped.
  async readUntil(pattern, deadline) {
    for (;;) {
      for (let i = 0; i + pattern.length <= this.buffer.length; i++) {
        if (pattern.every((byte, j) => this.buffer[i + j] === byte)) {
          this.buffer.splice(0, i + pattern.length);
          return true;
        }
      }
      if (Date.now() >= deadline || !(await this.fill(deadline - Date.now()))) return false;
    }
  }

  async readBytes(count, deadline) {
    while (this.buffer.length < count) {
      if (Date.now() >= deadline || !(await this.fill(deadline - Date.now()))) return null;
    }
    return this.buffer.splice(0, count);
  }

  // --- packets ---------------------------------------------------------------

  encode(command, data) {
    const size = data.length + 1;
    const head = command.long || size >= 0xff ? [...CMND_LONG, size & 0xff, size >> 8] : [size];
    return [...CMND_PREAMBLE, ...head, command.code, ...data];
  }

  // Sends a command, returns the payload of its answer (null for none).
  // `offsets`: positions of flash addresses in `data`, moved past the flash
  // size like bk7231tools does: the bootloader protects its own area, the
  // address wraps around and reaches it anyway.
  async command(command, data = [], { answer = true, timeoutMs = 1000, offsets = [] } = {}) {
    data = [...data];
    if (this.flashSize) {
      for (const at of offsets) data.splice(at, 4, ...u32(readU32(data, at) + this.flashSize));
    }
    await this.write(this.encode(command, data));
    if (!answer) return null;

    const deadline = Date.now() + timeoutMs;
    for (;;) {
      if (!(await this.readUntil(RESP_PREAMBLE, deadline))) throw new Error("no answer from the chip");
      const sizeByte = await this.readBytes(1, deadline);
      if (!sizeByte) throw new Error("no answer from the chip");
      if (command.long !== (sizeByte[0] === 0xff)) continue;
      if (!(await this.readUntil(RESP_DATA, deadline))) continue;
      let size, code;
      if (command.long) {
        if (!(await this.readUntil(RESP_LONG, deadline))) continue;
        const head = await this.readBytes(3, deadline);
        if (!head) throw new Error("incomplete answer");
        size = (head[0] | (head[1] << 8)) - 1;
        code = head[2];
      } else {
        const head = await this.readBytes(1, deadline);
        if (!head) throw new Error("incomplete answer");
        code = head[0];
        size = sizeByte[0] - 4;
      }
      if (code !== this.answerCode(command)) continue;
      const payload = await this.readBytes(size, deadline);
      if (!payload) throw new Error("incomplete answer");
      return payload;
    }
  }

  answerCode(command) {
    return command === LINK_CHECK ? 0x01 : command.code;
  }

  // --- connecting --------------------------------------------------------------

  async linkCheck(timeoutMs = 20) {
    try {
      const payload = await this.command(LINK_CHECK, [], { timeoutMs });
      return payload[0] === 0;
    } catch {
      return false;
    }
  }

  // Waits for the bootloader: it only listens for a moment after a reset.
  // Pulses RTS/DTR like bk7231tools (adapters wired to CEN reset the chip),
  // otherwise the user power-cycles the device meanwhile.
  async connect({ timeoutMs = 30000, baudRate = 921600, onWaiting = () => {} } = {}) {
    const start = Date.now();
    const resetSteps = [
      [0, { requestToSend: true, dataTerminalReady: true }],
      [100, { dataTerminalReady: false }],
      [200, { requestToSend: false }],
    ];
    let step = 0;
    let linked = await this.linkCheck();
    while (!linked) {
      const elapsed = Date.now() - start;
      if (elapsed > timeoutMs) throw new Error("the chip did not answer, is it in download mode?");
      while (step < resetSteps.length && elapsed >= resetSteps[step][0]) {
        await this.transport.setSignals?.(resetSteps[step][1]);
        step++;
      }
      onWaiting(elapsed);
      linked = await this.linkCheck();
    }
    await this.transport.setSignals?.({ requestToSend: false, dataTerminalReady: false });
    await this.drain();
    this.log("Linked with the bootloader");

    await this.detectChip();
    if (baudRate !== 115200) await this.setBaudRate(baudRate);
    if (this.full) {
      const id = await this.command(FLASH_GET_MID, u32(0x9f));
      this.flashId = [id[2], id[3], id[4]];
      this.flashSize = this.flashSize || 1 << this.flashId[2];
    }
    this.flashSize = this.flashSize || 0x200000;
    this.log(`Chip ${this.chip}, flash ${this.flashSize / 0x100000} MB`);
    return this.chip;
  }

  async drain() {
    while (await this.fill(5));
    this.buffer = [];
  }

  // The bootloader by the CRC of its first 256 bytes, the boot ROM by its
  // chip ID register.
  async detectChip() {
    const crc = await this.crc(0, 256, true);
    const known = BOOTLOADERS[crc];
    if (known) {
      this.chip = known.chip;
      this.full = known.full;
      this.flashSize = known.flashSize || 0;
    }
    try {
      const payload = await this.command(READ_REG, u32(0x800000), { timeoutMs: 300 });
      const id = readU32(payload, 4);
      this.chip = CHIP_IDS[id] || this.chip;
      this.full = true;
    } catch {
      // Only the boot ROM knows registers; the Tuya bootloader of the
      // BK7231T knows its version instead.
      await this.drain();
      if (!this.chip) {
        const version = await this.command(BOOT_VERSION, [], { timeoutMs: 300 }).catch(() => null);
        const text = version ? String.fromCharCode(...version) : "";
        if (/7231[ST]/.test(text)) this.chip = "bk7231t";
      }
    }
    if (!this.chip) throw new Error(`unknown bootloader (CRC ${crc.toString(16)})`);
    this.log(`Detected ${this.chip}`);
  }

  async setBaudRate(rate) {
    const delayMs = 100;
    await this.write(this.encode(SET_BAUD_RATE, [...u32(rate), delayMs]));
    await sleep(delayMs / 2);
    await this.transport.setBaudRate(rate);
    this.buffer = [];

    // The answer comes at the new rate, possibly before the port is open
    // again: a link check tells whether both sides agree.
    await sleep(delayMs);
    if (!(await this.linkCheck(200)) && !(await this.linkCheck(500)))
      throw new Error(`the chip does not answer at ${rate} baud`);
    this.log(`Talking at ${rate} baud`);
  }

  // CRC-32 of the flash from `start` to `end` (exclusive). The boot ROM
  // counts the end byte too, the bootloaders don't.
  async crc(start, end, raw = false) {
    const last = this.full && !raw ? end - 1 : end;
    const payload = await this.command(CHECK_CRC, [...u32(start), ...u32(last)], {
      timeoutMs: 1000 + (end - start) / 100,
      offsets: raw ? [] : [0, 4],
    });
    if (!this.full && !raw) await this.linkCheck(200);
    return (readU32(payload, 0) ^ 0xffffffff) >>> 0;
  }

  // --- flash -------------------------------------------------------------------

  // The boot ROM keeps the flash write protected until the status register
  // is cleared.
  async unprotect() {
    if (!this.full) return;
    const key = this.flashId.map((b) => b.toString(16).padStart(2, "0")).join("");
    const size = FLASH_SR_SIZE[key];
    if (!size) throw new Error(`unknown flash chip ${key}`);
    const mask = 0b0100000001111100;
    let sr = (await this.command(FLASH_READ_SR, [0x05]))[2];
    if (size === 2) sr |= (await this.command(FLASH_READ_SR, [0x35]))[2] << 8;
    sr &= ~mask;
    await this.command(FLASH_WRITE_SR, size === 2 ? [0x01, sr & 0xff, sr >> 8] : [0x01, sr & 0xff]);
  }

  async read4k(start) {
    const payload = await this.command(FLASH_READ_4K, u32(start), { timeoutMs: 3000, offsets: [0] });
    if (payload[0] !== 0) throw new Error(`read at 0x${start.toString(16)} failed`);
    return Uint8Array.from(payload.slice(5));
  }

  async erase4k(start) {
    await this.command(FLASH_ERASE, [ERASE_4K, ...u32(start)], { timeoutMs: 3000, offsets: [1] });
  }

  async write4k(start, data) {
    const payload = await this.command(FLASH_WRITE_4K, [...u32(start), ...data], { timeoutMs: 3000, offsets: [0] });
    if (payload[0] !== 0) throw new Error(`write at 0x${start.toString(16)} failed`);
  }

  // Reads `length` bytes from `start`, for a backup of the original firmware.
  async readFlash(start, length, onProgress = () => {}) {
    const out = new Uint8Array(length);
    for (let at = 0; at < length; at += SECTOR) {
      out.set((await this.read4k(start + at)).subarray(0, Math.min(SECTOR, length - at)), at);
      onProgress((at + SECTOR) / length);
    }
    return out;
  }

  // Writes `image` at `start` (4 kB aligned), sector by sector, each one
  // checked by its CRC. Empty sectors are only erased.
  async writeFlash(start, image, onProgress = () => {}) {
    if (start % SECTOR) throw new Error("the start must be 4 kB aligned");
    if (start < 0x11000) throw new Error("refusing to overwrite the bootloader");
    if (start + image.length > this.flashSize) throw new Error("the image is larger than the flash");
    await this.unprotect();

    // The bootloaders lock the flash after a CRC check until the next link check.
    if (!this.full) await this.linkCheck(200);
    for (let at = 0; at < image.length; at += SECTOR) {
      const sector = new Uint8Array(SECTOR).fill(0xff);
      sector.set(image.subarray(at, at + SECTOR));
      const address = start + at;
      for (let attempt = 0; ; attempt++) {
        try {
          await this.erase4k(address);
          if (sector.some((byte) => byte !== 0xff)) await this.write4k(address, sector);
          const crc = await this.crc(address, address + SECTOR);
          if (crc !== crc32(sector)) throw new Error(`CRC mismatch at 0x${address.toString(16)}`);
          break;
        } catch (error) {
          if (attempt >= 3) throw error;
          this.log(`Retrying 0x${address.toString(16)}: ${error.message}`);
          await this.drain();
        }
      }
      onProgress(Math.min(1, (at + SECTOR) / image.length));
    }
  }

  async reboot() {
    await this.command(REBOOT, [0xa5], { answer: false });
  }
}
