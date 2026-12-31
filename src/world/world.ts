/** The playable world without any graphics: ground, solid objects, navigation, cover and destruction. */
import { Rng } from '../core/math';
import { fetchBin, gunzip, loadPack, model } from '../engine/models';
import { HeightMap } from './height';
import type { MapDef, Placed, Sign, Zone } from './maptypes';
import { addSolids, expand } from './mapbuild';
import { LAMPS, LampMap, type Lamp } from './lamps';
import { propOf, type PropDef } from './props';
import { NRM, rayMesh, warmMeshes } from './mesh';
import { Mt, quatToMat, Solids } from './solids';

export interface Obj { id: number; p: Placed; def: PropDef; hp: number; solids: number[]; alive: boolean; burnt: boolean; /** Turned into a ruin or rubble. Still an object, but no longer the thing it was. */ fell: boolean; burnT: number; /** Centre and size, for explosions. */ cx: number; cy: number; cz: number; r: number }
export type WorldEvent = { t: 'break'; o: Obj; was: string; power: number } | { t: 'boom'; o: Obj; power: number } | { t: 'show'; o: Obj; /** What was written on it goes, too. */ signs?: boolean };
export interface MapData { size: number; n: number; m: number; lo: number; hi: number; covers: number; lens: number[]; zones: Zone[] }

export class World {
  solids = new Solids(); objs: Obj[] = []; signs: Sign[] = []; covers = new Float32Array(0); navs: Uint8Array[] = []; zones: Zone[] = []; hm!: HeightMap; events: WorldEvent[] = []; rng = new Rng(5);
  private booms: { t: number; o: Obj }[] = []; private grid = new Map<number, Obj[]>();
  private constructor(public def: MapDef) { this.solids.fine = (id, ox, oy, oz, dx, dy, dz, max) => this.shape(id, ox, oy, oz, dx, dy, dz, max); }
  /** Ray against the model of an object rather than the boxes around it. */
  /** Set while a shell or rocket is flying: those burst on the outline of anything they can destroy, and only bullets slip through its gaps. */ blunt = false;
  private shape(id: number, ox: number, oy: number, oz: number, dx: number, dy: number, dz: number, max: number): number | null {
    const o = this.objs[id]; if (!o || o.def.solid || this.blunt && o.def.hp < 1e6 && o.solids.length < 4) return null; const p = o.p, R = quatToMat(p.q, ROT), k = 1 / p.s, X = (ox - p.x) * k, Y = (oy - p.y) * k, Z = (oz - p.z) * k; const t = rayMesh(p.m, R[0] * X + R[1] * Y + R[2] * Z, R[3] * X + R[4] * Y + R[5] * Z, R[6] * X + R[7] * Y + R[8] * Z, R[0] * dx + R[1] * dy + R[2] * dz, R[3] * dx + R[4] * dy + R[5] * dz, R[6] * dx + R[7] * dy + R[8] * dz, max * k, o.def.mat === Mt.fabric); if (t < 0) return -1;
    const [a, b, c] = NRM; NRM[0] = R[0] * a + R[3] * b + R[6] * c; NRM[1] = R[1] * a + R[4] * b + R[7] * c; NRM[2] = R[2] * a + R[5] * b + R[8] * c; return t * p.s;
  }
  static async load(def: MapDef): Promise<World> {
    const w = new World(def); const [buf] = await Promise.all([fetchBin(`maps/${def.base ?? def.id}.map`).then(gunzip), ...def.packs.map(loadPack)]); const dv = new DataView(buf), hl = dv.getUint32(0, true), h: MapData = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hl)));
    let o = 4 + hl; const part = h.lens.map(l => { const p = new Uint8Array(buf, o, l); o += l; return p; }); const n = h.n, N = n * n, d = part[0], hgt = new Float32Array(N), R = (h.hi - h.lo) / 65535;
    for (let j = 0; j < n; j++) for (let i = 0, p = 0, pd = 0; i < n; i++) { const k = j * n + i, zz = d[k] << 8 | d[N + k], dd = (zz >> 1) ^ (zz & 1 ? 65535 : 0); pd = (pd + dd) & 65535; p = (p + pd) & 65535; hgt[k] = h.lo + p * R; }
    const M = h.m * h.m, sp = new Uint8Array(M * 4); for (let c = 0; c < 4; c++) for (let i = 0; i < M; i++) sp[i * 4 + c] = part[1][c * M + i]; w.hm = new HeightMap(h.size, n, h.m, hgt, part[2].slice(), sp); w.covers = new Float32Array(part[3].slice().buffer); w.navs = part.slice(4).map(p => p.slice()); w.zones = h.zones; w.solids.ground = w.hm;
    const pl = expand(def, w.hm); w.signs = pl.signs; for (const p of pl.items) w.add(p); warmMeshes(new Set(w.objs.filter(o => o.solids.length && !o.def.solid).map(o => o.p.m))); if (def.night) w.lamps = w.wire(def.night, pl.lights); return w;
  }
  /** Street light, on night maps only. */ lamps: LampMap | null = null;
  private wire(N: NonNullable<MapDef['night']>, extra: Lamp[]) {
    const l: Lamp[] = extra.map(q => ({ ...q })), R = N.size / 2; for (const o of this.objs) { const d = LAMPS[o.p.m]; if (!d || o.p.tag === 'dark') continue; const a = quatToMat(o.p.q), s = o.p.s, [x, y, z] = d.p; const X = o.p.x + (a[0] * x + a[3] * y + a[6] * z) * s, Z = o.p.z + (a[2] * x + a[5] * y + a[8] * z) * s; if (Math.abs(X - N.x) > R || Math.abs(Z - N.z) > R) continue; l.push({ x: X, y: o.p.y + (a[1] * x + a[4] * y + a[7] * z) * s, z: Z, c: d.c, r: d.r, own: o.id }); }
    return new LampMap(l, N.x, N.z, N.size, this.solids, this.def.water ? (x, z) => { const h = this.hm.height(x, z), s = this.def.water!.y; return h > s ? h : Math.max(s - .6, this.solids.floor(x, z, s + 2.2, 2.4)); } : N.floor !== undefined ? (x, z) => Math.max(this.hm.height(x, z), this.solids.floor(x, z, N.floor! + .3, 1.8)) : (x, z) => this.hm.height(x, z));
  }
  /** Bridges: ground for vehicles that the height map knows nothing about. */ decks: { x: number; z: number; c: number; s: number; w: number; l: number; y: number; /** Rise per metre along its length. */ k: number; o: Obj }[] = [];
  /** Height of whatever a vehicle at height `y` would stand on. */
  ground(x: number, z: number, y = 1e9) { let g = this.hm.height(x, z); for (const d of this.decks) { const X = x - d.x, Z = z - d.z, u = X * d.c - Z * d.s, v = X * d.s + Z * d.c; if (Math.abs(u) < d.w && Math.abs(v) < d.l && d.o.alive && !d.o.fell) { const h = d.y + d.k * v; if (y > h - 2.4 && h > g) g = h; } } return g; }
  deckAt(x: number, z: number, pad = 0) { return this.decks.find(d => { const X = x - d.x, Z = z - d.z; return Math.abs(X * d.c - Z * d.s) < d.w + pad && Math.abs(X * d.s + Z * d.c) < d.l + pad && d.o.alive && !d.o.fell; }); }
  /** How many windows are still lit, 1 is all of them. */ power = 1; /** Places where the lights are on anyway, or off: x, z, radius and how many of the windows. Up to four. */ lit: { x: number; z: number; r: number; k: number }[] = [];
  /** Cuts the power around a point. */
  blackout(x: number, z: number, r: number) { for (const l of this.lamps?.lamps ?? []) if (Math.hypot(l.x - x, l.z - z) < r) this.lamps!.off(l); }
  add(p: Placed): Obj { const o: Obj = { id: this.objs.length, p, def: propOf(p.m), hp: 0, solids: [], alive: true, burnt: false, fell: false, burnT: 0, cx: 0, cy: 0, cz: 0, r: 1 }; o.hp = p.hp ?? o.def.hp; this.objs.push(o); this.place(o); const k = this.key(o.cx, o.cz); (this.grid.get(k) ?? this.grid.set(k, []).get(k)!).push(o); if (o.def.deck) { const a = 2 * Math.atan2(p.q[1], p.q[3]) + (o.def.deck[3] ?? 0) * Math.PI / 180; const c = Math.cos(a), s = Math.sin(a), f = o.def.deck[5] ?? 0; this.decks.push({ x: p.x + f * s, z: p.z + f * c, c, s, w: o.def.deck[0], l: o.def.deck[1], y: p.y + (o.def.deck[2] ?? 0), k: o.def.deck[4] ?? 0, o }); } return o; }
  private key(x: number, z: number) { return (Math.floor(x / 32) + 512) * 1024 + Math.floor(z / 32) + 512; }
  private place(o: Obj) { const p = o.p, m = model(p.m), a = quatToMat(p.q), x = (m.min[0] + m.max[0]) / 2 * p.s, y = (m.min[1] + m.max[1]) / 2 * p.s, z = (m.min[2] + m.max[2]) / 2 * p.s; o.cx = p.x + a[0] * x + a[3] * y + a[6] * z; o.cy = p.y + a[1] * x + a[4] * y + a[7] * z; o.cz = p.z + a[2] * x + a[5] * y + a[8] * z; o.r = m.radius * p.s; o.solids = addSolids(this.solids, p, o.id); }
  near(x: number, z: number, r: number, f: (o: Obj) => void) { const R = r + 26; for (let a = Math.floor((x - R) / 32); a <= Math.floor((x + R) / 32); a++) for (let b = Math.floor((z - R) / 32); b <= Math.floor((z + R) / 32); b++) { const l = this.grid.get((a + 512) * 1024 + b + 512); if (l) for (const o of l) if (o.alive && Math.hypot(o.cx - x, o.cz - z) < r + o.r) f(o); } }
  /** Objects with this tag that nobody has destroyed yet. */
  standing(tag: string) { return this.objs.filter(o => o.p.tag === tag && o.alive && !o.burnt && !o.fell); }
  tagged(tag: string) { return this.objs.filter(o => o.p.tag === tag); }
  /** Applies damage and swaps in the ruin when an object gives way. */
  hurt(o: Obj, dmg: number, soft = false) { if (!o.alive || o.burnt || (soft && !o.def.soft)) return; o.hp -= dmg; if (o.hp <= 0) this.break(o, dmg); }
  break(o: Obj, power = 100) {
    if (!o.alive || o.burnt) return; if (this.lamps) for (const l of this.lamps.lamps) if (l.own === o.id) this.lamps.off(l); const was = o.p.m, d = o.def; if (d.boom) this.booms.push({ t: d.fire && !d.soft ? .05 : .02 + this.rng.next() * .25, o });
    if (d.into === 'burnt') { o.burnt = true; o.burnT = 1; } else { for (const i of o.solids) this.solids.drop(i); o.solids = []; if (d.into && this.has(d.into)) { o.p = { ...o.p, m: d.into }; if (/^rubble/.test(d.into)) { o.p.y = Math.min(o.p.y, this.hm.height(o.cx, o.cz)); o.p.x = o.cx; o.p.z = o.cz; o.p.s = Math.max(.5, Math.min(2.4, o.r / model(d.into).radius)); } const cx = o.cx, cz = o.cz; o.fell = true; o.def = propOf(d.into); o.hp = o.def.hp; this.place(o); o.cx = cx; o.cz = cz; } else o.alive = false; }
    this.events.push({ t: 'break', o, was, power });
  }
  private has(m: string) { try { model(m); return true; } catch { return false; } }
  /** Takes something out of the world without a sound, or puts it (back) in: bays of a bridge, sand in a breach. */
  hide(o: Obj) { if (!o.alive) return; for (const i of o.solids) this.solids.drop(i); o.solids = []; o.alive = false; this.events.push({ t: 'show', o }); }
  /** Turns something into something else without a sound, and takes away what was written on it: a lid into the hole that it covered. */
  swap(o: Obj, m: string) { if (!o.alive) return; for (const i of o.solids) this.solids.drop(i); o.solids = []; o.p = { ...o.p, m }; o.fell = true; o.def = propOf(m); o.hp = o.def.hp; this.place(o); this.events.push({ t: 'show', o, signs: true }); }
  raise(o: Obj) { if (o.alive) return; o.alive = true; o.fell = o.burnt = false; o.def = propOf(o.p.m); o.hp = o.p.hp ?? o.def.hp; this.place(o); this.events.push({ t: 'show', o }); }
  /** Damages everything around an explosion. `r` is where damage reaches zero. */
  blast(x: number, y: number, z: number, r: number, dmg: number) { const l: Obj[] = []; this.near(x, z, r, o => { if (isFinite(o.def.hp)) l.push(o); }); for (const o of l) { let d = 1e9; for (const i of o.solids) d = Math.min(d, this.boxDist(i, x, y, z)); if (!o.solids.length) d = Math.max(0, Math.hypot(o.cx - x, o.cy - y, o.cz - z) - o.r * .6); if (d < r) this.hurt(o, dmg * (1 - d / r) ** 1.3); } }
  boxDist(i: number, x: number, y: number, z: number) { const s = this.solids, c = i * 3, a = s.a, j = i * 9, X = x - s.c[c], Y = y - s.c[c + 1], Z = z - s.c[c + 2]; let d = 0; for (let k = 0; k < 3; k++) { const e = Math.max(0, Math.abs(X * a[j + k * 3] + Y * a[j + k * 3 + 1] + Z * a[j + k * 3 + 2]) - s.h[c + k]); d += e * e; } return Math.sqrt(d); }
  step(dt: number) { for (let i = this.booms.length - 1; i >= 0; i--) { const b = this.booms[i]; b.t -= dt; if (b.t <= 0) { this.booms.splice(i, 1); this.events.push({ t: 'boom', o: b.o, power: b.o.burnt ? propOf(b.o.p.m).boom! : b.o.def.boom ?? 6 }); } } }
}
const ROT = new Float32Array(9);
