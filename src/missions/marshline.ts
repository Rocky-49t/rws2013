/** Two columns on one road: the people who walk north, and the tanks behind them. */
import { clamp, dist2, spline, wrap, yawOf } from '../core/math';
import type { Mission } from '../game/mission';
import type { Act, CrowdSpot, Mob, Thing } from '../game/scene';
import type { Vehicle } from '../sim/vehicle';
import { MS } from '../maps/marsh';

type P2 = [number, number]; type T3 = [number, number, number];
/** A line that knows how long it is. */
export class Way {
  p: P2[]; c: number[] = [0]; len: number;
  constructor(pts: P2[]) { this.p = spline(pts, 4); for (let i = 1; i < this.p.length; i++) this.c.push(this.c[i - 1] + dist2(this.p[i][0], this.p[i][1], this.p[i - 1][0], this.p[i - 1][1])); this.len = this.c[this.c.length - 1]; }
  /** Position and direction at a distance from the start; `o` metres to the right of it. */
  at(d: number, o = 0): T3 { const { p, c } = this; d = clamp(d, 0, this.len); let a = 0, b = c.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (c[m] <= d) a = m; else b = m; } const k = (d - c[a]) / Math.max(1e-6, c[b] - c[a]), dx = p[b][0] - p[a][0], dz = p[b][1] - p[a][1], L = Math.hypot(dx, dz) || 1; return [p[a][0] + dx * k - dz / L * o, p[a][1] + dz * k + dx / L * o, yawOf(dx, dz)]; }
  /** How far along the line a spot is. */
  near(x: number, z: number) { let b = 1e9, i = 0; this.p.forEach(([a, c], k) => { const d = dist2(a, c, x, z); if (d < b) { b = d; i = k; } }); return this.c[i]; }
}
/** The whole highway, from the gas station to the north. */
export const HWY = new Way(MS.road);
/** Where each bridge begins and ends on it. */
export const BR = MS.b.map(b => [HWY.near(b.x, b.z + MS.half), HWY.near(b.x, b.z - MS.half)] as [number, number]);
/** Height of the road, bridges included, whether they still stand or not. */
export const roadY = (m: Mission, x: number, z: number) => { for (const b of MS.b) if (Math.abs(x - b.x) < 6 && Math.abs(z - b.z) < MS.half + 3) return MS.deck; return m.sim.height(x, z); };

const CLOTH: T3[] = [[.52, .46, .40], [.36, .42, .52], [.60, .50, .36], [.42, .46, .38], [.48, .34, .32], [.70, .64, .54], [.34, .32, .34], [.56, .60, .58]];
interface Man extends CrowdSpot { d: number; o: number; v: number; e: number; p0: number; q: number }
interface Load { t: Thing; d: number; o: number; v: number; with: { a: Act; dx: number; dz: number; sit?: boolean }[] }
/** Everybody who is walking north. They keep to the right, and they make room for a tank. */
export class Trek {
  men: Man[] = []; mobs: Mob[] = []; loads: Load[] = []; /** Behind this point there is nobody left. */ tail = -1e9; /** Once it is known who is last. */ moving = false; speed = 1.25; stop = false; /** Something is standing on the road here, and nobody can get past it. */ hold: number | null = null;
  constructor(private m: Mission, public way: Way, public from: number, public to: number, o: { per?: number; loads?: [string, number][]; soldiers?: boolean } = {}) {
    const r = m.sim.rng, L = to - from, per = o.per ?? 5.2, n = Math.round(L / per), S = m.scene; const P = () => [{ anim: 'none' as const, speed: 1.2 }, { anim: 'none' as const, speed: 1.35 }, { anim: 'carry' as const, speed: 1.2 }, { anim: 'none' as const, speed: 0 }, { anim: 'talk' as const, speed: 0 }];
    for (const [model, k] of [['civ', .3], ['woman_w', .32], ['man_w', .24], ...(o.soldiers === false ? [] : [['rir', .14]])] as [string, number][]) {
      const l: Man[] = []; for (let i = 0; i < n * k; i++) { const kid = (model === 'man_w' || model === 'woman_w') && r.chance(.24); l.push({ x: 0, y: -60, z: 0, yaw: 0, pose: 0, p0: r.chance(.2) ? 2 : r.int(0, 1), q: r.next(), tint: model === 'rir' ? [.86, .82, .74] : r.pick(CLOTH), mask: model === 'rir' ? r.pick([1, 2, 8, 33]) : r.int(0, 1), s: kid ? r.range(.66, .8) : r.range(.95, 1.04), d: from + r.next() * L, o: r.range(.6, 4.1), v: r.range(.92, 1.08), e: 0 }); }
      const q = S.mob(model, '', P(), l); q.live = true; this.mobs.push(q); this.men.push(...l);
    }
    for (const [k, u] of o.loads ?? []) this.load(k, from + u * L); this.step(0); m.go(this.run());
  }
  /** A cart, a tractor, or somebody's buffalo. */
  load(k: string, d: number) {
    const S = this.m.scene, r = this.m.sim.rng, A = (mod: string, tint: T3, anim: Act['anim'] = 'none', s = 1) => { const a = S.act(mod, 0, -60, 0, { relax: 1, tint, anim, s }); a.floor = -60; return a; }; const q: Load = { t: S.thing(k === 'tractor' ? 'tractor' : k, 0, -60, 0), d, o: r.range(1.2, 2.6), v: 1, with: [] }; this.loads.push(q);
    if (k === 'handcart') { q.with.push({ a: A(r.pick(['man_w', 'civ', 'woman_w']), r.pick(CLOTH), 'carry'), dx: 0, dz: -2.0 }); if (r.chance(.5)) q.with.push({ a: A('woman_w', r.pick(CLOTH), 'none', .74), dx: .9, dz: 1.8 }); }
    else if (k === 'tractor') { q.with.push({ a: A('man_w', r.pick(CLOTH), 'drive'), dx: 0, dz: .72, sit: true }); const t: Load = { t: S.thing('trailer', 0, -60, 0), d: d - 4.6, o: q.o, v: 1, with: [{ a: A('woman_w', r.pick(CLOTH), 'sit'), dx: -.55, dz: -.9, sit: true }, { a: A('man_w', r.pick(CLOTH), 'sit', .74), dx: .45, dz: -1.35, sit: true }, { a: A('man_w', [.6, .56, .5], 'sit'), dx: .1, dz: 2.2, sit: true }] }; this.loads.push(t); }
    else if (k === 'buffalo') q.with.push({ a: A('man_w', r.pick(CLOTH)), dx: 1.0, dz: -.6 }); return q;
  }
  /** From now on nobody else is coming. The last ones are at this point. */
  close(d: number) { this.tail = d; this.moving = true; for (const q of this.men) if (q.d < d) q.off = true; for (const l of this.loads) if (l.d < d - 2) this.away(l); this.loads = this.loads.filter(l => !l.t.gone); }
  private away(l: Load) { l.t.gone = true; for (const w of l.with) w.a.gone = true; }
  gone() { for (const q of this.mobs) q.gone = true; for (const l of this.loads) this.away(l); this.dead = true; } private dead = false;
  private *run() { for (let t = this.m.time; !this.dead;) { yield 0; const dt = Math.min(.1, this.m.time - t); t = this.m.time; this.step(dt); } }
  private step(dt: number) {
    const m = this.m, T = m.p.v, go = this.stop ? 0 : this.speed * dt, c = T ? Math.cos(T.yaw) : 1, s = T ? Math.sin(T.yaw) : 0; if (this.moving) this.tail += go;
    /** How far somebody has to step aside for a tank. */
    const room = (x: number, z: number, yaw: number, o: number) => { if (!T) return 0; const X = x - T.x, Z = z - T.z; if (Math.abs(X) > 14 || Math.abs(Z) > 14) return 0; const u = X * c - Z * s, w = X * s + Z * c; if (Math.abs(w) > T.half[2] + 3 + T.speed * .6 || Math.abs(u) > 3.3) return 0; const same = Math.cos(yaw - T.yaw), k = u < 0 && o < .4 ? -1 : 1; return (k * 3.4 - u) * (Math.abs(same) > .3 ? Math.sign(same) : 1) * (k > 0 || same > 0 ? 1 : 1); };
    for (const q of this.men) { const w = this.hold !== null && q.d < this.hold && q.d > this.hold - 9 - q.q * 90; if (!w) q.d += go * q.v; q.pose = w || this.stop ? 3 + (q.q * 40 & 1) : q.p0; if (q.d > this.to) { if (this.moving) q.off = true; else q.d -= this.to - this.from; } if (q.off) continue; const a = this.way.at(q.d, q.o + q.e), e = room(a[0], a[1], a[2], q.o); q.e += clamp((e ? clamp(q.e + e, -8, 5.4) : 0) - q.e, -dt * 2.6, dt * 2.6); q.x = a[0]; q.z = a[1]; q.y = roadY(m, a[0], a[1]); q.yaw = a[2]; }
    for (const l of this.loads) {
      const halt = this.hold !== null && l.d < this.hold && l.d > this.hold - 30 - l.o * 20; if (!halt) l.d += go; if (l.d > this.to) { if (this.moving) { this.away(l); continue; } l.d -= this.to - this.from; } const [x, z, yaw] = this.way.at(l.d, l.o), t = l.t, y = roadY(m, x, z); t.x = x; t.z = z; t.yaw = yaw; t.y = y; const C = Math.cos(yaw), S = Math.sin(yaw);
      for (const w of l.with) { w.a.x = x + w.dx * C + w.dz * S; w.a.z = z - w.dx * S + w.dz * C; w.a.y = y + (w.sit ? t.model === 'tractor' ? .74 : 1.06 : 0); w.a.yaw = yaw; w.a.speed = w.sit || this.stop || halt ? 0 : this.speed; }
    } if (this.moving) this.loads = this.loads.filter(l => !l.t.gone);
    for (const q of this.mobs) q.poses.forEach((p, i) => { const v = i > 2 ? 0 : this.speed * (i === 1 ? 1.08 : .96); if (Math.abs((p.speed ?? 0) - v) > .01) q.pose(i, { speed: v }); });
  }
}

interface Unit { v: Vehicle; stuck: number; push: number; side: number; clear: boolean; wait: number }
/** Everything that comes up the road behind them. A road is as wide as a tank, so whoever is hit first is in everybody's way. */
export class Convoy {
  units: Unit[] = []; onBlock?: (u: Vehicle, how: 'burn' | 'track') => void; onPush?: (u: Vehicle) => void; onBridge?: (u: Vehicle) => void; over = false; private told = new Set<Vehicle>();
  constructor(private m: Mission, /** The point on the highway that they must not reach. */ public goal: number, private o: { speed: number; /** Halts on the way: point on the highway and seconds. */ halts: [number, number][]; push: number; fix: number; /** They never drive past this point of the highway. */ limit?: () => number }) { m.go(this.run()); }
  add(type: string, d: number, o: { skill?: number; tough?: number; name?: string } = {}) {
    const [x, z, yaw] = HWY.at(d), v = this.m.sim.vehicle(type, x, z, yaw, { team: 'us', skill: o.skill ?? 2, name: o.name, tag: 'red' + this.units.length }); v.tough = o.tough ?? 1; const a = Math.floor(d), pts: P2[] = []; for (let q = a; q < this.goal + 30; q += 12) { const w = HWY.at(q); pts.push([w[0], w[1]]); } v.ride(pts, 0); v.reach = 900; this.units.push({ v, stuck: 0, push: 0, side: this.units.length % 2 ? 1 : -1, clear: false, wait: 0 }); return v;
  }
  /** Where a vehicle is on the highway. */
  private pos(u: Unit) { return u.v.rail && u.v.alive ? this.goal + 24 - u.v.railLeft : HWY.near(u.v.x, u.v.z); }
  get alive() { return this.units.filter(u => u.v.alive && !u.v.removed); }
  /** Those that can still drive. */ get able() { return this.alive.filter(u => u.v.tracks > 0); }
  /** The one that is closest to the bridge. */ get first() { return this.alive.map(u => ({ u, d: this.pos(u) })).sort((a, b) => b.d - a.d)[0]; }
  private *run() {
    const m = this.m; for (let t = m.time; !this.over;) {
      yield .1; const dt = m.time - t; t = m.time; if (m.inCut) { for (const u of this.units) if (u.v.rail) u.v.rail.want = 0; continue; } const l = this.units.filter(u => !u.v.removed).map(u => ({ u, d: this.pos(u) })).sort((a, b) => b.d - a.d); let front = 1e9, block: Unit | null = null;
      for (const { u, d } of l) {
        const v = u.v; if (u.clear) continue; const dead = !v.alive, still = dead || v.tracks <= 0; if (still && !this.told.has(v) && d > this.goal - 900) { this.told.add(v); this.onBlock?.(v, dead ? 'burn' : 'track'); }
        if (!dead && v.tracks <= 0) { u.stuck += dt; if (u.stuck > this.o.fix) { v.tracks = 1; u.stuck = 0; this.told.delete(v); } }
        if (block && block.v !== v && !still && front - d < 19 && v.def.tracked) { /* the next one puts its nose against it and pushes */ if (!block.push) this.onPush?.(block.v); block.push += dt; if (block.push > this.o.push) this.shoved(block); }
        if (still) { front = Math.min(front, d); block = u; if (v.rail) v.rail.want = 0; continue; }
        let want = this.o.speed; const lim = Math.min(this.o.limit?.() ?? 1e9, front - (block && front - d < 40 ? 12.5 : 24)); if (d > lim - 2) want = 0; else if (lim - d < 14) want = Math.min(want, 2.5); for (const [h, s] of this.o.halts) if (Math.abs(d - h) < 5 && u.wait < s) { u.wait += dt; want = 0; } else if (d > h + 6 && d < h + 12) u.wait = 0;
        if (v.rail) v.rail.want = want; front = Math.min(front, d); block = null; if (d > this.goal - 3 && this.onBridge) { const f = this.onBridge; this.onBridge = undefined; f(v); }
      }
    }
  }
  /** Off the road and into the reeds with it. */
  private shoved(u: Unit) {
    u.clear = true; const m = this.m, v = u.v, a = HWY.at(HWY.near(v.x, v.z)), nx = Math.cos(a[2]) * u.side, nz = -Math.sin(a[2]) * u.side; m.ui.sound('crackup', v.x, v.y + 1, v.z, 1); m.ui.sound('metal', v.x, v.y + 1, v.z, .8); if (v.alive) { v.crewed = false; v.holdFire = true; v.alive = false; v.burnT = 0; } v.rail = null; let k = 0; const x0 = v.x, z0 = v.z, y0 = v.y, r0 = v.roll;
    m.go(function* () { for (let t = m.time; k < 1;) { yield 0; k = Math.min(1, k + (m.time - t) / 2.6); t = m.time; const e = k * k * (3 - 2 * k); v.x = x0 + nx * 11.5 * e; v.z = z0 + nz * 11.5 * e; v.y = y0 - 2.6 * e * e; v.roll = r0 - u.side * .5 * e; v.place(); } m.sim.emit({ t: 'splash', x: v.x, y: 0, z: v.z, k: 3 }); }());
  }
  stop() { this.over = true; for (const u of this.units) if (u.v.rail) u.v.rail.want = 0; }
  gone() { this.stop(); for (const u of this.units) u.v.removed = true; this.units = []; }
}
/** Points in a circle, for shells that are meant for somebody else's hole. */
export const round = (m: Mission, x: number, z: number, r: number): P2 => { const a = m.sim.rng.next() * 6.283, q = r * Math.sqrt(m.sim.rng.next()); return [x + Math.cos(a) * q, z + Math.sin(a) * q]; };
export const turnTo = (yaw: number, x: number, z: number, X: number, Z: number) => Math.abs(wrap(yawOf(X - x, Z - z) - yaw));
