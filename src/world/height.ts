/** Terrain heights and ground types. Shared by the game, the map baker and the tests. */
import { clamp, sat } from '../core/math';
import { Mt, type Ground } from './solids';

export class HeightMap implements Ground {
  h: Float32Array; road: Uint8Array; splat: Uint8Array; readonly cell: number;
  /** `n` samples per side over `size` metres, centred on the origin. The splat map has `m` texels per side. */
  constructor(public size: number, public n: number, public m: number, h?: Float32Array, road?: Uint8Array, splat?: Uint8Array) { this.h = h ?? new Float32Array(n * n); this.road = road ?? new Uint8Array(n * n); this.splat = splat ?? new Uint8Array(m * m * 4); this.cell = size / (n - 1); }
  private bil(a: ArrayLike<number>, x: number, z: number) { const n = this.n, u = clamp((x / this.size + .5) * (n - 1), 0, n - 1.001), v = clamp((z / this.size + .5) * (n - 1), 0, n - 1.001), i = u | 0, j = v | 0, f = u - i, g = v - j, k = j * n + i; return (a[k] * (1 - f) + a[k + 1] * f) * (1 - g) + (a[k + n] * (1 - f) + a[k + n + 1] * f) * g; }
  height(x: number, z: number) { return this.bil(this.h, x, z); }
  onRoad(x: number, z: number) { return this.bil(this.road, x, z) > 128; }
  slope(x: number, z: number) { const e = this.cell; return Math.hypot(this.height(x + e, z) - this.height(x - e, z), this.height(x, z + e) - this.height(x, z - e)) / (2 * e); }
  /** Surface normal. */
  normal(x: number, z: number, e = this.cell): [number, number, number] { const a = this.height(x - e, z) - this.height(x + e, z), b = this.height(x, z - e) - this.height(x, z + e), l = Math.hypot(a, 2 * e, b); return [a / l, 2 * e / l, b / l]; }
  mat(x: number, z: number): Mt { if (this.onRoad(x, z)) return Mt.concrete; const m = this.m, i = clamp(((x / this.size + .5) * m) | 0, 0, m - 1), j = clamp(((z / this.size + .5) * m) | 0, 0, m - 1), k = (j * m + i) * 4, s = this.splat; if (s[k + 1] > 120) return Mt.rock; if (s[k + 2] > 120 || s[k] > 140) return Mt.dirt; return Mt.sand; }
  /** Baked light: packed normal, sun visibility and hollow shading, one RGBA texel per height sample. */
  shade(sun: ArrayLike<number>): Uint8Array {
    const n = this.n, h = this.h, c = this.cell, o = new Uint8Array(n * n * 4), hl = Math.hypot(sun[0], sun[2]), tan = sun[1] / Math.max(hl, 1e-4); const vis = new Float32Array(n * n);
    const sx = sun[0] / (hl || 1), sz = sun[2] / (hl || 1), xm = Math.abs(sx) >= Math.abs(sz), a = xm ? sx : sz, b = xm ? sz : sx, dir = a > 0 ? 1 : -1, sl = b / Math.abs(a || 1), drop = tan * c * Math.hypot(1, sl); let prev = new Float32Array(n).fill(-1e9), cur = new Float32Array(n);
    for (let k = 0; k < n; k++) { const p = dir > 0 ? n - 1 - k : k; for (let q = 0; q < n; q++) { const u = q + sl, i = Math.floor(u), f = u - i; const s = i < 0 || i >= n - 1 ? -1e9 : prev[i] * (1 - f) + prev[i + 1] * f; const id = xm ? q * n + p : p * n + q; const sh = s - drop; vis[id] = sat(1 - (sh - h[id]) / 1.4); cur[q] = Math.max(sh, h[id]); } const t = prev; prev = cur; cur = t; }
    const blur = (step: number) => { const w = Math.ceil(n / step) + 1, g = new Float32Array(w * w); for (let j = 0; j < w; j++) for (let i = 0; i < w; i++) { let s = 0, e = 0; for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) { const X = clamp(i * step + x * (step >> 1), 0, n - 1), Y = clamp(j * step + y * (step >> 1), 0, n - 1); s += h[Y * n + X]; e++; } g[j * w + i] = s / e; } return (i: number, j: number) => { const u = i / step, v = j / step, x = u | 0, y = v | 0, f = u - x, q = v - y, k = y * w + x; return (g[k] * (1 - f) + g[k + 1] * f) * (1 - q) + (g[k + w] * (1 - f) + g[k + w + 1] * f) * q; }; };
    const A = blur(6), B = blur(28), ra = 6 * c, rb = 28 * c;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const k = j * n + i, l = h[i ? k - 1 : k], r = h[i < n - 1 ? k + 1 : k], u = h[j ? k - n : k], d = h[j < n - 1 ? k + n : k]; let nx = l - r, nz = u - d; const ny = 2 * c, L = Math.hypot(nx, ny, nz); nx /= L; nz /= L; o[k * 4] = (nx * .5 + .5) * 255; o[k * 4 + 1] = (nz * .5 + .5) * 255; o[k * 4 + 2] = vis[k] * 255; o[k * 4 + 3] = clamp(1 + Math.min(0, (h[k] - A(i, j)) / ra * 2.2) + Math.min(0, (h[k] - B(i, j)) / rb * 1.4), .35, 1) * 255; }
    return o;
  }
}
