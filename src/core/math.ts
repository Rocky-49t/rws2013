export const clamp = (x: number, a: number, b: number) => x < a ? a : x > b ? b : x;
export const sat = (x: number) => x < 0 ? 0 : x > 1 ? 1 : x;
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const smooth = (a: number, b: number, x: number) => { const t = sat((x - a) / (b - a)); return t * t * (3 - 2 * t); };
/** Frame-rate independent approach: closes the gap at `k` per second. */
export const damp = (a: number, b: number, k: number, dt: number) => b + (a - b) * Math.exp(-k * dt);
export const wrap = (a: number) => { a = (a + Math.PI) % (Math.PI * 2); return a < 0 ? a + Math.PI : a - Math.PI; };
export const turn = (a: number, b: number, step: number) => { const d = wrap(b - a); return Math.abs(d) <= step ? b : a + Math.sign(d) * step; };
export const dampAngle = (a: number, b: number, k: number, dt: number) => a + wrap(b - a) * (1 - Math.exp(-k * dt));
export const RAD = Math.PI / 180;
export const dist2 = (ax: number, az: number, bx: number, bz: number) => Math.hypot(ax - bx, az - bz);
/** Heading of a direction: 0 looks along -Z, positive turns left, matching three.js rotation.y. */
export const yawOf = (dx: number, dz: number) => Math.atan2(-dx, -dz);

export class Rng {
  constructor(private s = 1) { this.s = s >>> 0 || 1; }
  next() { let t = (this.s += 0x6d2b79f5); t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
  range(a: number, b: number) { return a + (b - a) * this.next(); }
  int(a: number, b: number) { return Math.floor(this.range(a, b + 1)); }
  pick<T>(a: readonly T[]): T { return a[Math.floor(this.next() * a.length)]; }
  chance(p: number) { return this.next() < p; }
  gauss() { return (this.next() + this.next() + this.next() + this.next() - 2) * 1.0; }
}
/** For effects and other things that need not be repeatable. */
export const rnd = (a = 1, b?: number) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
export const pick = <T>(a: readonly T[]): T => a[Math.floor(Math.random() * a.length)];

const h2 = (x: number, y: number) => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967295 * 2 - 1; };
export function noise2(x: number, y: number) { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10); return lerp(lerp(h2(i, j), h2(i + 1, j), u), lerp(h2(i, j + 1), h2(i + 1, j + 1), u), v); }
export function fbm(x: number, y: number, oct = 4, gain = .5, lac = 2.03) { let a = 1, s = 0, n = 0; for (let i = 0; i < oct; i++) { s += a * noise2(x, y); n += a; a *= gain; x = x * lac + 17.3; y = y * lac - 9.1; } return s / n; }
export const hexRgb = (h: string): [number, number, number] => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255) as [number, number, number];
