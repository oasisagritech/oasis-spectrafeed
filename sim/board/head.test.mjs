import test from "node:test"; import assert from "node:assert/strict"; import { fileURLToPath } from "node:url"; import { pico } from "./pico.mjs";
const UF2 = process.env.PROGRAM || fileURLToPath(new URL("./build/head.ino.uf2", import.meta.url));
// The AS7265x at its register level: three light sensors, their lamps, and a tile or hay in front.
function head(present) {
const p = pico(UF2), { mcu } = p, bus = mcu.i2c[0];
const dev = [0, 1, 2].map(() => new Uint8Array(256)); let sel = 0, ptr = 0, first = true, mode = 0, va = null, rx = null, readyAt = Infinity, gain = [1, 3.7, 16, 64], uvOn = 0, log = [];
let amb = 4, refl = 0.9;
const WHITE = { T: 9, U: 7, V: 4, W: 2, K: 1, L: 0.6 }, IR = { T: 0.1, U: 0.3, V: 3, W: 14, K: 10, L: 4 }, POS = { T: [0, 0x0c], U: [0, 0x0e], V: [0, 0x10], W: [0, 0x12], K: [1, 0x10], L: [1, 0x12] };
const lit = (d) => (dev[d][7] >> 3) & 1;
function convert() { const g = gain[(dev[0][4] >> 4) & 3], n = dev[0][5] + 1; log.push({ g, n, white: lit(0), ir: lit(1), uv: lit(2) });
  for (const [c, [d, r]] of Object.entries(POS)) { const v = Math.min(65535, Math.round(g * n * (amb + refl * (lit(0) * WHITE[c] + lit(1) * IR[c])))); dev[d][r] = v >> 8; dev[d][r + 1] = v & 255; } }
function vread(a) { if (a === 0x4f) return 0x30 | sel; if (a === 4) return (dev[0][4] & ~2) | (p.now() >= readyAt ? 2 : 0); return dev[sel][a]; }
function vwrite(a, v) { if (a === 0x4f) sel = v & 3; else if (a === 4 || a === 5) { dev[0][a] = v; if (a === 4 && ((v >> 2) & 3) === 3) { convert(); readyAt = p.now() + 2 * 2.8e6 * (dev[0][5] + 1); } } else dev[sel][a] = v; }
bus.onStart = () => { first = true; bus.completeStart(); }; bus.onStop = () => bus.completeStop();
bus.onConnect = (a) => bus.completeConnect(present && a === 0x49);
bus.onWriteByte = (b) => { if (first) { ptr = b; first = false; } else if (ptr === 1) { if (va !== null) { vwrite(va, b); va = null; } else if (b & 128) va = b & 127; else rx = vread(b); } bus.completeWrite(true); };
bus.onReadByte = () => { if (ptr === 0) bus.completeRead(rx === null ? 0 : 1); else { const v = rx ?? 0; rx = null; bus.completeRead(v); } };
// The Pico looks for a sensor by driving the two bus pins itself, so answer that too.
const sda = mcu.gpio[4], scl = mcu.gpio[5]; sda.setInputValue(true); scl.setInputValue(true);
const down = (g) => g.functionSelect === 5 && g.outputEnable && !g.outputValue; let D = true, C = true, nbit = -1, shift = 0;
const watch = () => { const d = !down(sda), c = !down(scl); if (c && C && D && !d) { nbit = 0; shift = 0; } if (c && C && !D && d) nbit = -1;
  if (c && !C && nbit >= 0) { if (nbit < 8) shift = (shift << 1) | d; nbit++; } if (!c && C && nbit === 8 && present && shift >> 1 === 0x49) sda.setInputValue(false); if (!c && C && nbit === 9) { sda.setInputValue(true); nbit = -1; } D = d; C = c; };
sda.addListener(watch); scl.addListener(watch);
let text = ""; const cdc = new p.USBCDC(mcu.usbCtrl); cdc.onSerialData = (b) => (text += Buffer.from(b).toString());
p.run(3000, () => cdc.initialized); p.run(1500, () => text.includes("unavailable"));
const ask = (c, r = 0.9) => { refl = r; text = ""; log = []; cdc.sendSerialByte(c.charCodeAt(0)); p.run(c === "x" ? 500 : 3000, () => text.includes("\n")); return text.trim(); };
return { ask, first: text, seen: () => log, lamps: () => [lit(0), lit(1), lit(2)], want: (c) => Object.keys(POS).map((k) => Math.round(800 * (amb + refl * (c === "d" ? 0 : WHITE[k] + IR[k])))) };
}
test("dark, tile and hay scans match the light on the sensor", () => {
  const h = head(true);
  for (const [c, r] of [["d", 0.9], ["w", 0.9], ["s", 0.45]]) {
    const [name, ...counts] = h.ask(c, r).split(","); assert.equal(name, c);
    counts.forEach((v, i) => assert.ok(Math.abs(v - h.want(c)[i]) <= 1, `${c} channel ${i}: ${v}`));
    const on = c === "d" ? 0 : 1; assert.deepEqual(h.seen(), [{ g: 16, n: 50, white: on, ir: on, uv: 0 }]); assert.deepEqual(h.lamps(), [0, 0, 0]);
  }
  assert.equal(h.ask("x"), "");
});
test("a missing sensor is reported", () => assert.ok(head(false).first.startsWith("Sensor unavailable")));
