// A Beken chip in its UART bootloader, as far as site/assets/beken.js uses
// it: the boot ROM of the BK7231N / BK7238 ("full") or the Tuya bootloader of
// the BK7231T. Written from the protocol of bk7231tools, so the tests show
// that both sides speak the same packets, not that a real chip agrees.

import { crc32 } from "../../site/assets/beken.js";

export class SimulatedChip {
  constructor({ chip = "bk7231n", flashSize = 0x200000, bootVersion = "BK7231S_1.0.5", corruptWrites = 0 } = {}) {
    this.full = chip !== "bk7231t";
    this.chipId = { bk7231n: 0x7231c, bk7238: 0x7238, bk7231t: 0x7231a }[chip];
    this.flash = new Uint8Array(flashSize).fill(0xff);
    for (let i = 0; i < 0x11000; i++) this.flash[i] = (i * 7) & 0xff;
    this.bootVersion = bootVersion;
    this.statusRegister = this.full ? 0x1c : 0;
    this.locked = false;
    this.baudRate = 115200;
    this.input = [];
    this.output = [];
    this.rebooted = false;
    this.corruptWrites = corruptWrites;
    this.writes = [];
  }

  // --- the transport the flasher gets ------------------------------------------

  transport() {
    let hostRate = 115200;
    return {
      write: async (bytes) => {
        if (hostRate === this.baudRate) this.receive([...bytes]);
      },
      read: async (timeoutMs) => {
        if (this.output.length === 0) await new Promise((r) => setTimeout(r, Math.min(timeoutMs, 2)));
        if (this.output.length === 0 || hostRate !== this.baudRate) {
          if (hostRate !== this.baudRate) this.output = [];
          return null;
        }
        return Uint8Array.from(this.output.splice(0, this.output.length));
      },
      setBaudRate: async (rate) => {
        hostRate = rate;
      },
      setSignals: async () => {},
    };
  }

  // --- packets -------------------------------------------------------------------

  receive(bytes) {
    this.input.push(...bytes);
    for (;;) {
      const start = this.input.findIndex((b, i) => b === 0x01 && this.input[i + 1] === 0xe0 && this.input[i + 2] === 0xfc);
      if (start < 0 || this.input.length < start + 5) return;
      this.input.splice(0, start);
      let long, code, data;
      if (this.input[3] === 0xff) {
        if (this.input.length < 8) return;
        const size = this.input[5] | (this.input[6] << 8);
        if (this.input.length < 7 + size) return;
        long = true;
        code = this.input[7];
        data = this.input.slice(8, 7 + size);
        this.input.splice(0, 7 + size);
      } else {
        const size = this.input[3];
        if (this.input.length < 4 + size) return;
        long = false;
        code = this.input[4];
        data = this.input.slice(5, 4 + size);
        this.input.splice(0, 4 + size);
      }
      this.handle(long, code, data);
    }
  }

  answer(long, code, payload) {
    if (long) {
      const size = payload.length + 1;
      this.output.push(0x04, 0x0e, 0xff, 0x01, 0xe0, 0xfc, 0xf4, size & 0xff, size >> 8, code, ...payload);
    } else {
      this.output.push(0x04, 0x0e, payload.length + 4, 0x01, 0xe0, 0xfc, code, ...payload);
    }
  }

  // Addresses past the flash size wrap around, below 0x11000 the
  // bootloader protects itself.
  address(raw) {
    return { at: raw % this.flash.length, allowed: raw >= 0x11000 };
  }

  writable(raw) {
    const { allowed } = this.address(raw);
    return allowed && !this.locked && (this.statusRegister & 0x7c) === 0;
  }

  handle(long, code, data) {
    const u32 = (at) => (data[at] | (data[at + 1] << 8) | (data[at + 2] << 16) | (data[at + 3] << 24)) >>> 0;
    const le = (v) => [v & 0xff, (v >>> 8) & 0xff, (v >>> 16) & 0xff, (v >>> 24) & 0xff];
    if (!long) {
      switch (code) {
        case 0x00:
          this.locked = false;
          return this.answer(false, 0x01, [0x00]);
        case 0x03:
          if (!this.full) return;
          return this.answer(false, 0x03, [...data.slice(0, 4), ...le(u32(0) === 0x800000 ? this.chipId : 0)]);
        case 0x0e:
          this.rebooted = true;
          return;
        case 0x0f:
          this.baudRate = u32(0);
          return this.answer(false, 0x0f, data.slice(0, 5));
        case 0x10: {
          const start = u32(0) % this.flash.length;
          const end = (u32(4) % this.flash.length) + (this.full ? 1 : 0);
          if (!this.full) this.locked = true;
          return this.answer(false, 0x10, le((crc32(this.flash.subarray(start, end)) ^ 0xffffffff) >>> 0));
        }
        case 0x11:
          if (this.full) return;
          return this.answer(false, 0x11, [...new TextEncoder().encode(this.bootVersion)]);
      }
      return;
    }
    switch (code) {
      case 0x0e:
        return this.full && this.answer(true, 0x0e, [0, 0, 0xc8, 0x40, 0x15]);
      case 0x0c:
        return this.full && this.answer(true, 0x0c, [0, data[0], data[0] === 0x05 ? this.statusRegister & 0xff : this.statusRegister >> 8]);
      case 0x0d:
        if (!this.full) return;
        this.statusRegister = data.length === 3 ? data[1] | (data[2] << 8) : data[1];
        return this.answer(true, 0x0d, [0, ...data]);
      case 0x0f: {
        const raw = u32(1);
        if (this.writable(raw)) this.flash.fill(0xff, raw % this.flash.length, (raw % this.flash.length) + 0x1000);
        return this.answer(true, 0x0f, [0, ...data]);
      }
      case 0x07: {
        const raw = u32(0);
        const ok = this.writable(raw);
        if (ok) {
          const at = raw % this.flash.length;
          const sector = data.slice(4);
          if (this.corruptWrites > 0) {
            this.corruptWrites--;
            sector[100] ^= 0x01;
          }
          for (let i = 0; i < sector.length; i++) this.flash[at + i] &= sector[i];
          this.writes.push(at);
        }
        return this.answer(true, 0x07, [ok ? 0 : 1, ...data.slice(0, 4)]);
      }
      case 0x09: {
        const at = u32(0) % this.flash.length;
        return this.answer(true, 0x09, [0, ...data.slice(0, 4), ...this.flash.subarray(at, at + 0x1000)]);
      }
    }
  }
}
