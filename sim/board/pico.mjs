// Runs a compiled Pico program (.uf2) on a model of the RP2040 chip.
import { readFileSync } from "node:fs";
import { Simulator, USBCDC } from "rp2040js";
import { bootromB1 } from "./bootrom.mjs";
export function pico(uf2) {
  const sim = new Simulator(), mcu = sim.rp2040;
  mcu.loadBootrom(bootromB1);
  mcu.logger = { debug() {}, info() {}, warn() {}, error() {} };
  const file = readFileSync(uf2);
  for (let i = 0; i + 512 <= file.length; i += 512)
    mcu.flash.set(file.subarray(i + 32, i + 32 + file.readUInt32LE(i + 16)), file.readUInt32LE(i + 12) - 0x10000000);
  mcu.core.PC = 0x10000000;
  const cycle = 8; // ns at 125 MHz
  const step = () => {
    if (mcu.core.waiting) sim.clock.tick(Math.max(cycle, sim.clock.nanosToNextAlarm));
    else sim.clock.tick(mcu.core.executeInstruction() * cycle);
  };
  const now = () => sim.clock.nanos;
  const run = (ms, until = () => false) => {
    const end = now() + ms * 1e6;
    while (now() < end && !until()) for (let i = 0; i < 500; i++) step();
  };
  return { mcu, run, now, USBCDC };
}
