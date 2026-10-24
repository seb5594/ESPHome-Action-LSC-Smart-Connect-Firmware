// Tests of site/assets/beken.js against a simulated chip:  node --test tests/web_flasher/

import assert from "node:assert/strict";
import { test } from "node:test";

import { BekenFlasher, crc32 } from "../../site/assets/beken.js";
import { SimulatedChip } from "./simulated_chip.mjs";

function image(size, seed = 1) {
  const data = new Uint8Array(size);
  let x = seed;
  for (let i = 0; i < size; i++) {
    x = (x * 1103515245 + 12345) & 0x7fffffff;
    data[i] = x >> 16;
  }
  data.fill(0xff, 0x8000, 0xa000);
  return data;
}

for (const chip of ["bk7231n", "bk7238", "bk7231t"]) {
  test(`${chip}: detects the chip and writes the app image`, async () => {
    const simulated = new SimulatedChip({ chip });
    const flasher = new BekenFlasher(simulated.transport());
    assert.equal(await flasher.connect({ baudRate: 921600 }), chip);
    assert.equal(flasher.flashSize, 0x200000);
    assert.equal(simulated.baudRate, 921600);

    const app = image(150000);
    let progress = 0;
    await flasher.writeFlash(0x11000, app, (p) => (progress = p));
    assert.equal(progress, 1);
    assert.deepEqual(simulated.flash.subarray(0x11000, 0x11000 + app.length), app);
    assert.ok(!simulated.writes.includes(0x11000 + 0x8000), "empty sectors are only erased");
    assert.equal(crc32(simulated.flash.subarray(0, 0x100)), crc32(new SimulatedChip({ chip }).flash.subarray(0, 0x100)));

    await flasher.reboot();
    await new Promise((r) => setTimeout(r, 10));
    assert.ok(simulated.rebooted);
  });
}

test("a sector that comes back wrong is written again", async () => {
  const simulated = new SimulatedChip({ chip: "bk7231n", corruptWrites: 1 });
  const flasher = new BekenFlasher(simulated.transport());
  await flasher.connect({ baudRate: 115200 });
  const app = image(8192, 7);
  await flasher.writeFlash(0x11000, app);
  assert.deepEqual(simulated.flash.subarray(0x11000, 0x11000 + app.length), app);
});

test("reads a backup of the flash", async () => {
  const simulated = new SimulatedChip({ chip: "bk7231t" });
  simulated.flash.set(image(0x3000, 3), 0x1ee000);
  const flasher = new BekenFlasher(simulated.transport());
  await flasher.connect();
  const backup = await flasher.readFlash(0x1ee000, 0x3000);
  assert.deepEqual(backup, simulated.flash.subarray(0x1ee000, 0x1f1000));
});

test("never writes the bootloader", async () => {
  const simulated = new SimulatedChip({ chip: "bk7231n" });
  const flasher = new BekenFlasher(simulated.transport());
  await flasher.connect();
  await assert.rejects(flasher.writeFlash(0x0, image(4096)), /bootloader/);
});

test("crc32 matches the usual check value", () => {
  assert.equal(crc32(new TextEncoder().encode("123456789")), 0xcbf43926);
});
