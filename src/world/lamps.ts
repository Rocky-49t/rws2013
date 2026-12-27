/**
 * Street light for night maps. Every lamp is baked into one picture of the ground when a map loads, with real shadows
 * from the buildings, so a hundred lamps cost the graphics chip no more than one. The same numbers tell the enemy how well lit somebody is.
 */
import { clamp } from '../core/math';
import { F, newHit, type Solids } from './solids';
export interface Lamp { x: number; y: number; z: number; /** Colour and strength. */ c: [number, number, number]; r: number; /** The object it hangs on, which takes the light along when it breaks. */ own?: number; on?: boolean }
export class LampMap {
  readonly n: number; readonly x0: number; readonly z0: number; readonly cell: number; /** Light at one metre above the ground, with that height in the fourth place. Then where it comes from: the mean of all directions, weighted by strength and NOT made one long again, so that two lamps on opposite sides blend without a seam; the mean distance is fourth. */ col: Float32Array; dir: Float32Array; dirty = true; private cover: { k: Uint32Array; v: Float32Array }[] = [];
  constructor(public lamps: Lamp[], x: number, z: number, public size: number, solids: Solids, height: (x: number, z: number) => number, n = 768) {
    this.n = n; this.cell = size / n; this.x0 = x - size / 2; this.z0 = z - size / 2; this.col = new Float32Array(n * n * 4); this.dir = new Float32Array(n * n * 4); const h = newHit(), fine = solids.fine; solids.fine = null; const C = this.cell; const by = new Float32Array(n * n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) this.col[(j * n + i) * 4 + 3] = height(this.x0 + (i + .5) * C, this.z0 + (j + .5) * C) + 1;
    for (const l of lamps) {
      l.on = true; const ks: number[] = [], vs: number[] = []; const i0 = Math.max(0, Math.floor((l.x - l.r - this.x0) / C)), i1 = Math.min(n - 1, Math.ceil((l.x + l.r - this.x0) / C)), j0 = Math.max(0, Math.floor((l.z - l.r - this.z0) / C)), j1 = Math.min(n - 1, Math.ceil((l.z + l.r - this.z0) / C));
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
        const X = this.x0 + (i + .5) * C, Z = this.z0 + (j + .5) * C, dx = l.x - X, dz = l.z - Z, d2 = dx * dx + dz * dz; if (d2 > l.r * l.r) continue; const Y = height(X, Z) + 1, dy = l.y - Y, D2 = d2 + dy * dy, D = Math.sqrt(D2) || 1; if (D > .9 && solids.ray(X, Y, Z, dx / D, dy / D, dz / D, D - .5, F.sight, h, null, false)) continue;
        const w = clamp(1 - (d2 / (l.r * l.r)) ** 2, 0, 1), a = w * w / (D2 + 1), k = j * n + i; ks.push(k); vs.push(a); const s = a * (l.c[0] + l.c[1] + l.c[2]); for (let c = 0; c < 3; c++) this.col[k * 4 + c] += l.c[c] * a; by[k] += s; this.dir[k * 4] += s * dx / D; this.dir[k * 4 + 1] += s * dy / D; this.dir[k * 4 + 2] += s * dz / D; this.dir[k * 4 + 3] += s * D;
      } this.cover.push({ k: Uint32Array.from(ks), v: Float32Array.from(vs) });
    }
    for (let k = 0; k < n * n; k++) if (by[k]) for (let c = 0; c < 4; c++) this.dir[k * 4 + c] /= by[k];
    // Texels in shadow borrow the direction of their neighbours, so that walls beside them are not lit from nowhere.
    for (let it = 0; it < 2; it++) for (let j = 1; j < n - 1; j++) for (let i = 1; i < n - 1; i++) { const k = j * n + i; if (by[k]) continue; for (const q of [k - 1, k + 1, k - n, k + n]) if (by[q]) { for (let c = 0; c < 4; c++) this.dir[k * 4 + c] = this.dir[q * 4 + c]; by[k] = 1e-6; break; } }
    solids.fine = fine;
  }
  /** Switches a lamp off for good, or a whole street with it. */
  off(l: Lamp) { if (!l.on) return; l.on = false; const c = this.cover[this.lamps.indexOf(l)]; for (let i = 0; i < c.k.length; i++) for (let q = 0; q < 3; q++) this.col[c.k[i] * 4 + q] = Math.max(0, this.col[c.k[i] * 4 + q] - l.c[q] * c.v[i]); this.dirty = true; }
  /** How brightly lit a place is: 0 in the dark, about 1 under a lamp. */
  at(x: number, z: number) { const i = Math.floor((x - this.x0) / this.cell), j = Math.floor((z - this.z0) / this.cell); if (i < 0 || j < 0 || i >= this.n || j >= this.n) return 0; const k = (j * this.n + i) * 4; return clamp((this.col[k] + this.col[k + 1] + this.col[k + 2]) * .9, 0, 1.4); }
}
/** Models that shine at night: where the bulb is, its colour, and how far it reaches. */
export const LAMPS: Record<string, { p: [number, number, number]; c: [number, number, number]; r: number }> = {
  lamp: { p: [0, 7.6, -1.4], c: [30, 18.5, 8.2], r: 22 }, floodlight: { p: [0, 11.4, -.8], c: [96, 92, 80], r: 38 }, fancylamp: { p: [0, 5.4, 0], c: [20, 14, 7.4], r: 17 }, gasstation: { p: [0, 4.9, -5], c: [44, 50, 46], r: 21 }, ceil: { p: [0, -.25, 0], c: [7.5, 5.6, 3.6], r: 9 }, lantern: { p: [0, .3, 0], c: [4.4, 2.5, .9], r: 7.5 }, neon: { p: [0, 0, -.5], c: [2, 8.4, 4.6], r: 10 }, kiosk: { p: [0, 1.8, -1.6], c: [9, 7, 4], r: 9 }, chandelier: { p: [0, -.5, 0], c: [36, 25, 13], r: 17 }, bulb: { p: [0, -.1, -.3], c: [6.4, 5.2, 3.5], r: 8.5 }, bulbr: { p: [0, -.1, -.3], c: [4.4, .5, .3], r: 7 }, studiolamp: { p: [0, 2.2, -.5], c: [16, 13.4, 9.4], r: 11 }, qmachine: { p: [0, 1.9, -.4], c: [7.5, 5.2, 2.4], r: 9 },
  glim: { p: [.45, .2, 0], c: [.9, 1.4, 2.5], r: 7 }, tube22: { p: [0, -.25, 0], c: [6.4, 7.0, 7.2], r: 9 }, desklamp: { p: [0, .24, 0], c: [4.6, 3.1, 1.4], r: 5.5 },
  busstop: { p: [0, 2.2, 0], c: [10, 12, 12], r: 9 },
};
