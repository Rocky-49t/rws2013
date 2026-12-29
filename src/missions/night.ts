/** The night of the lanterns: tanks with lamps that see warmth, an engine that has to be switched off in time, and balloons with a stove inside. */
import { clamp, dist2, wrap, yawOf } from '../core/math';
import type { Mission, P3, Script } from '../game/mission';
import type { Beam, Glow, Thing } from '../game/scene';
import type { Vehicle } from '../sim/vehicle';
import { F, newHit } from '../world/solids';
import { whoosh } from './kit';

/** Something that is warmer than the desert. */
export interface Hot { v: Vehicle; heat: () => number; decoy?: Stove }
interface Stove { v: Vehicle; q: Thing; g: Glow; t: number; s: number; life: number }
/** What a cold tank looks like to them: anything below this is a rock. */
export const COLD = .3;
const RH = newHit(), O = [0, 0, 0];
/** The night a mission is in, for whoever plays it without a screen. */
export const NIGHTS = new WeakMap<Mission, Night>();

/** A Coalition tank with a lamp on its roof. It sees warmth, it takes its time, and from the front nothing goes through it. */
export class Lantern {
  readonly b: Beam; a: number; st: 'sweep' | 'look' = 'sweep'; /** 0 to 1: how sure they are. */ sus = 0; hot: Hot | null = null; /** The script points the lamp itself. */ over: [number, number] | null = null; /** Switched off for good. */ dark = false; shots = 0;
  private ph: number; private t = 0; private cd = 0; private lx = 0; private lz = 0; private skip = 0; private skipV: Vehicle | null = null; private hum = false; private path: [number, number][] | null; private d = 0; /** Which way it was parked. */ private hull: number;
  constructor(readonly n: Night, readonly v: Vehicle, public yaw: number, readonly o: { w?: number; sp?: number; path?: [number, number][]; ph?: number; pace?: number } = {}) {
    this.hull = v.yaw; this.a = yaw; this.ph = o.ph ?? 0; this.path = o.path ?? null; this.b = n.m.scene.beam(v.x, v.y + 3, v.z, v.x, v.y, v.z, 8); this.b.k = .8; v.holdFire = true; v.mode = 'hold'; v.faceY = v.yaw; if (this.path) v.follow(this.path, o.pace ?? .2, true); this.aim(yaw, null, 1);
  }
  get on() { return this.v.alive && !this.dark; }
  private eye() { const v = this.v; O[0] = v.x - Math.sin(this.a) * .7; O[1] = v.y + 3.05; O[2] = v.z - Math.cos(this.a) * .7; }
  /** Can the lamp reach it, and is it within `w` radians of where the lamp points? */
  sees(h: { v: Vehicle }, w: number): boolean { const v = this.v, d = dist2(v.x, v.z, h.v.x, h.v.z); if (d > this.n.reach || Math.abs(wrap(yawOf(h.v.x - v.x, h.v.z - v.z) - this.a)) > w + Math.min(.5, h.v.half[2] * .7 / d)) return false; this.eye(); return this.n.m.sim.world.solids.clear(O[0], O[1], O[2], h.v.x, h.v.y + 1.9, h.v.z, F.sight, v, h.v.half[2] + 1.2) || this.n.m.sim.world.solids.clear(O[0], O[1], O[2], h.v.x, h.v.y + 1.1, h.v.z, F.sight, v, h.v.half[2] + 1.2); }
  /** Points the lamp, and the gun under it. */
  private aim(yaw: number, at: P3 | null, dt: number) {
    const v = this.v, b = this.b, R = this.n.reach, w = this.n.m.sim.world; this.eye(); const fx = -Math.sin(yaw), fz = -Math.cos(yaw), D = at ? Math.max(6, dist2(O[0], O[2], at[0], at[2])) : R * .8, gy = at ? at[1] : this.n.m.sim.height(O[0] + fx * D, O[2] + fz * D) + .4, dy = clamp((gy - O[1]) / D, -.5, .5), l = Math.hypot(1, dy); let L = D * 1.12; if (w.solids.ray(O[0], O[1], O[2], fx / l, dy / l, fz / l, L, F.sight, RH, v)) L = Math.max(4, RH.t);
    this.d += (L - this.d) * (L < this.d ? 1 : Math.min(1, dt * 5)); L = Math.max(4, this.d); b.x = O[0]; b.y = O[1]; b.z = O[2]; b.tx = O[0] + fx / l * L; b.ty = O[1] + dy / l * L; b.tz = O[2] + fz / l * L; b.r = Math.max(2.5, L * .075); v.seen = 0; v.wantY = yaw; v.wantP = clamp(dy, -.12, .2);
  }
  /** Somebody made a noise or a flash over there. */
  notice(h: Hot, sure = .4) { if (!this.on || this.over || this.st === 'look' && this.hot?.v === h.v) return; if (dist2(this.v.x, this.v.z, h.v.x, h.v.z) > this.n.reach * 1.25) return; this.st = 'look'; this.hot = h; this.t = 0; this.lx = h.v.x; this.lz = h.v.z; this.sus = Math.max(this.sus, sure); }
  step(dt: number, live: boolean) {
    const n = this.n, v = this.v, b = this.b, m = n.m; b.on = this.on || b.k > .02; if (!this.on) { b.k = Math.max(0, b.k - dt * 1.6); if (b.k <= 0) b.on = false; return; } this.cd -= dt; this.skip -= dt;
    // from the side or from behind, and close, it is only a tank
    { let ok = false; for (const h of n.ours()) { const d = dist2(h.x, h.z, v.x, v.z); if (d < 95 && Math.abs(wrap(yawOf(h.x - v.x, h.z - v.z) - v.yaw)) > 1.15) ok = true; } v.tough = ok ? .5 : 3.2; }
    if (this.over) { const [x, z] = this.over, y = yawOf(x - v.x, z - v.z), e = wrap(y - this.a); this.a = wrap(this.a + clamp(e, -.95 * dt, .95 * dt)); this.aim(this.a, Math.abs(e) < .2 ? [x, m.sim.height(x, z) + 1.4, z] : null, dt); b.k += (1.15 - b.k) * Math.min(1, dt * 3); return; }
    const T = m.by([6.6, 5.2, 3.9, 2.9]), hots = live ? n.hots() : [];
    if (this.st === 'sweep') {
      if (this.path && v.mode === 'hold') { v.mode = 'route'; } this.ph += dt * (this.o.sp ?? .27); const base = this.path ? v.yaw : this.yaw, e = wrap(base + Math.sin(this.ph) * (this.o.w ?? 1.05) - this.a); this.a = wrap(this.a + clamp(e, -.5 * dt, .5 * dt)); this.aim(this.a, null, dt); b.k += (.8 - b.k) * Math.min(1, dt * 2); this.sus = Math.max(0, this.sus - dt * .12);
      let best: Hot | null = null, bs = 1e9; for (const h of hots) { if (h.heat() < COLD || h.v === this.skipV && this.skip > 0 || !this.sees(h, .075)) continue; const s = dist2(h.v.x, h.v.z, v.x, v.z) * (h.decoy ? .4 : 1); if (s < bs) { bs = s; best = h; } } if (best) { this.st = 'look'; this.hot = best; this.t = 0; if (n.mine(best.v)) n.on.found?.(this); }
    } else {
      const h = this.hot!, warm = live && h.v.alive && h.heat() > COLD - .04 && this.sees(h, .6); if (this.path) v.mode = 'hold'; if (this.sus > .3 && this.t < .5) v.faceY = yawOf(this.lx - v.x, this.lz - v.z); if (warm) { this.lx = h.v.x; this.lz = h.v.z; this.t = 0; } else this.t += dt;
      /* a stove is warmer than any tank */ if (!h.decoy) { const d = hots.find(q => q.decoy && this.sees(q, .55)); if (d && this.sus < .85) { this.hot = d; this.sus *= .5; } }
      const y = yawOf(this.lx - v.x, this.lz - v.z), e = wrap(y - this.a), r = 1.05 * dt; this.a = wrap(this.a + clamp(e, -r, r)); const on = Math.abs(e) < .09; this.aim(this.a, Math.abs(e) < .25 ? [this.lx, m.sim.height(this.lx, this.lz) + 1.5, this.lz] : null, dt); b.k += (1.35 - b.k) * Math.min(1, dt * 3);
      if (warm && on) { this.sus = Math.min(1, this.sus + dt / T * clamp((h.heat() - .15) / .55, .3, 1)); if (this.sus >= 1 && this.cd <= 0) this.fire(h); } else if (!warm) this.sus = Math.max(0, this.sus - dt * .4);
      if (this.t > (h.v.alive ? 3 : 4.4)) { this.st = 'sweep'; if (!this.path) v.faceY = this.hull; this.skip = 1.5; this.skipV = h.v; this.hot = null; if (n.mine(h.v)) n.on.lost?.(this); /* go on from where the lamp is */ const base = this.path ? v.yaw : this.yaw, k = clamp(wrap(this.a - base) / (this.o.w ?? 1.05), -1, 1); this.ph = Math.asin(k); if (m.sim.rng.next() < .5) this.ph = Math.PI - this.ph; }
    }
  }
  private fire(h: Hot) {
    const n = this.n, m = n.m, s = m.sim, mine = n.mine(h.v) && !h.decoy, er = mine ? m.by([15, 11, 7, 3]) / (1 + (this.shots++ + n.shot) * m.by([.5, .8, 1.2, 2])) : 1, a = s.rng.next() * 6.28; if (mine) n.shot++; this.cd = m.by([11, 9, 7, 5.5]); this.sus = .3; const lead = .25, x = h.v.x + h.v.vx * lead + Math.sin(a) * er, z = h.v.z + h.v.vz * lead + Math.cos(a) * er; const dc = h.decoy; this.v.strike(x, s.height(x, z) + (er > 4 ? .2 : 1.5), z, () => { if (dc && dc.v.alive) n.pop(dc); }); n.on.fire?.(this, h);
  }
}

/** Keeps the player's engine, every lamp, and everything that is warm. */
export class Night {
  heat = .5; /** The engine is off. */ off = false; lamps: Lantern[] = []; stoves: Stove[] = []; /** How many are left in the box. */ left = 0; /** Nothing is looked for yet. */ live = true; /** Other things that are warm: somebody hiding behind a wall. */ extra: Hot[] = []; reach = 330; shot = 0; popped = 0; killed = 0; /** Somebody's lamp is on the player right now. */ lit = false; /** The driver only listens once the rule is known. */ rule = true; /** Says which of the others copies the player. */ gauge = true;
  on: { found?: (l: Lantern) => void; lost?: (l: Lantern) => void; fire?: (l: Lantern, h: Hot) => void; kill?: (n: number) => void; pop?: (n: number) => void; out?: (n: number) => void; stop?: () => void } = {};
  private still = 0; private crank = 0; private cool = 0; private litT = 0; private no = 13; private me: Hot | null = null; private last = 0;
  constructor(readonly m: Mission) {
    NIGHTS.set(m, this); const off = m.sim.on(e => { if (e.t === 'shot' && e.v && (e.v as Vehicle).player && (e as { k?: number }).k! > 3) { this.heat = 1; for (const l of this.lamps) if (l.on && this.me) l.notice(this.me, .3); } if (e.t === 'vdie') { const l = this.lamps.find(q => q.v === e.v); if (l) { this.killed++; this.on.kill?.(this.killed); } } if (e.t === 'vhit') { const l = this.lamps.find(q => q.v === e.v), by = (e as { by?: unknown }).by as Vehicle | null; if (l && by && (by as Vehicle).isV) { const h = this.hots(true).find(q => q.v === by); if (h) l.notice(h, .6); } } }); void off; this.last = m.time; m.go(this.run());
  }
  lamp(x: number, z: number, yaw: number, o: ConstructorParameters<typeof Lantern>[3] & { hull?: number; hp?: number } = {}) { const v = this.m.sim.vehicle('m1a2', x, z, o.hull ?? yaw, { team: 'us', name: 'Lantern', tag: 'lamp', hp: o.hp ?? this.m.by([520, 620, 720, 860]) }); v.holdFire = true; const l = new Lantern(this, v, yaw, o); this.lamps.push(l); return l; }
  /** Everybody the player brought along. They do what the player does. */
  ours(): Vehicle[] { const l = this.m.sim.wing.filter(v => v.alive), T = this.m.p.v; if (T?.alive) l.push(T); return l; }
  mine(v: Vehicle) { return v.player || this.m.sim.wing.includes(v); }
  hots(all = false): Hot[] { const l: Hot[] = [], T = this.m.p.v; if (T?.alive) { if (this.me?.v !== T) this.me = { v: T, heat: () => this.heat }; l.push(this.me!); } for (const w of this.m.sim.wing) if (w.alive) l.push({ v: w, heat: () => this.heat * .92 }); for (const o of this.stoves) if (o.s > .7) l.push({ v: o.v, heat: () => o.t < o.life ? 1 : 0, decoy: o }); for (const h of this.extra) if (h.v.alive) l.push(h); return all ? l : l.filter(h => h.heat() > .2); }
  /** Should somebody careful stand still now? */
  duck(): boolean { const T = this.m.p.v; if (!T) return false; for (const l of this.lamps) { if (!l.on) continue; if (l.st === 'look' && l.hot && this.mine(l.hot.v)) return true; const d = dist2(l.v.x, l.v.z, T.x, T.z), e = Math.abs(wrap(yawOf(T.x - l.v.x, T.z - l.v.z) - l.a)); if (this.heat > .2 && d < this.reach && e < .30 + 6 / d && l.sees({ v: T }, .6)) return true; } return false; }
  private *run(): Script { for (; ;) { yield .03; const m = this.m, dt = Math.min(.1, m.time - this.last); this.last = m.time; if (dt <= 0) continue; this.engine(dt); for (const l of this.lamps) l.step(dt, this.live && !m.inCut && m.state === 'run'); this.warm(dt); this.show(dt); } }
  /** Letting go of the controls stops the tank, and then the engine. Touching them starts it again. */
  private engine(dt: number) {
    const m = this.m, p = m.p, T = p.v; if (!T || m.inCut || !this.rule) { if (T && m.inCut) T.cold = this.off; this.copy(); return; } const want = Math.abs(p.ctl.mz) + Math.abs(p.ctl.mx) > .1 && p.repair <= 0;
    if (this.off) { p.canMove = false; T.cold = true; if (want && !this.crank) { this.crank = .001; m.ui.sound('starter', T.x, T.y + 1, T.z, .8); } if (this.crank) { this.crank += dt; if (this.crank > .72) { this.crank = 0; this.off = false; T.cold = false; this.still = 0; p.canMove = true; } } }
    else { T.cold = false; if (want) { this.still = 0; p.canMove = true; } else { this.still += dt; if (this.still > .12) p.canMove = false; if (this.still > .4 && T.speed < .9) { this.off = true; T.cold = true; m.ui.sound('stall', T.x, T.y + 1, T.z, .8); this.on.stop?.(); } } }
    this.copy(); const thr = Math.min(1, Math.abs(p.ctl.mz) + Math.abs(p.ctl.mx) * .5); if (this.off) this.heat = Math.max(.03, this.heat - dt * m.by([.34, .29, .24, .19])); else this.heat = Math.min(1, this.heat + dt * (.03 + (this.still > 0 ? -.05 : thr * m.by([.050, .058, .068, .080]))));
  }
  private copy() { const T = this.m.p.v; for (const w of this.m.sim.wing) { if (!w.alive) continue; if (this.off && T) { if (!w.cold) { w.cold = true; w.mode = 'none'; } w.thr = 0; w.steer = 0; w.brake = 1; } else if (w.cold) { w.cold = false; if (T) { w.mode = 'follow'; w.leader = T; } } } }
  private warm(dt: number) {
    const m = this.m; this.cool = Math.max(0, this.cool - dt); for (const o of [...this.stoves]) { o.t += dt; const k = o.t < o.life ? 1 : Math.max(0, 1 - (o.t - o.life) / 6); const f = .8 + .2 * Math.sin(m.time * 9 + o.v.x) * Math.sin(m.time * 5.3); o.g.col[0] = 13 * k * f * o.s; o.g.col[1] = 6.4 * k * f * o.s; o.g.col[2] = 1.9 * k * f * o.s; o.q.tint = [1 + 1.1 * k * o.s, 1 + .42 * k * o.s, 1]; if (k <= 0) { o.g.gone = true; } for (const q of m.sim.vehicles) if (q !== o.v && q.alive && !q.def.prop && q.speed > 1 && q.def.tracked && dist2(q.x, q.z, o.v.x, o.v.z) < 4.4 && o.t > 1.6) { this.pop(o); break; } }
    const T = m.p.v, ok = !!T && this.rule && this.left > 0 && this.cool <= 0 && T.speed < 5 && !m.inCut && m.state === 'run'; if (ok) { const L = `Put up a balloon with a stove in it (${this.left} left)`; if (!m.p.carUse) m.p.carUse = { label: L, act: () => this.put() }; else m.p.carUse.label = L; } else if (m.p.carUse) m.p.carUse = null;
  }
  /** A warm balloon, right behind the tank. */
  put() {
    const m = this.m, s = m.sim, T = m.p.v; if (!T || !this.left || this.cool > 0) return; this.left--; this.cool = 2.4; m.p.carUse = null; const a = T.yaw, d = T.half[2] + 5.6, x = T.x + Math.sin(a) * d, z = T.z + Math.cos(a) * d; m.ui.sound('hiss', x, T.y + 1, z, .8); m.ui.sound('thunk', x, T.y + 1, z, .5); this.stove(x, z, a); this.on.out?.(this.left); void s;
  }
  stove(x: number, z: number, a: number, o: { life?: number; full?: boolean } = {}) {
    const m = this.m, s = m.sim, v = s.vehicle('balloon', x, z, a, { team: 'rir', name: 'NUMBER ' + this.no++, ghost: true, tag: 'air' }); v.mover.soft = true; v.mode = 'none'; const q0 = { v, q: null as unknown as Thing, g: null as unknown as Glow, t: o.full ? 9 : 0, s: o.full ? 1 : .14, life: o.life ?? m.by([95, 80, 65, 55]) }, seed = x + z; q0.g = m.scene.glow(() => [v.x, v.y + 1.3, v.z], [0, 0, 0], 9);
    q0.q = m.scene.thing('inflatank', x, v.y, z, a, { s: q0.s, run: (dt, q) => { const w = m.time + seed; q0.s = Math.min(1, q0.s + dt * .5); q.s = q0.s; q.x = v.x; q.z = v.z; q.y = v.y + (1 - q0.s) * .1; q.yaw = v.yaw + Math.sin(w * 1.1) * .015; q.roll = Math.sin(w * 1.9) * .03; q.pitch = -v.pitch + Math.sin(w * 1.4 + 1) * .018; if (q0.s >= .8) v.ghost = false; } }); v.faint = () => this.pop(q0); this.stoves.push(q0); return q0;
  }
  pop(o: Stove) { if (!o.v.alive) return; o.v.alive = false; o.v.removed = true; o.g.gone = true; this.stoves = this.stoves.filter(k => k !== o); this.popped++; whoosh(this.m, o.q); this.on.pop?.(this.popped); }
  private show(dt: number) {
    const m = this.m, T = m.p.v; let lit = false; if (T) for (const l of this.lamps) if (l.on && !l.over && l.sees({ v: T }, .085)) lit = true; this.litT = lit ? .5 : Math.max(0, this.litT - dt); this.lit = this.litT > 0; if (!this.gauge || !T || m.inCut || !this.rule) { if (this.gauge && m.gauge?.label.startsWith('Engine')) m.gauge = null; return; } const hot = this.heat > COLD;
    m.gauge = { label: this.lit ? hot ? 'Engine heat: they can see you' : 'Engine heat: you are a rock' : this.crank ? 'Engine: starting' : this.off ? 'Engine off' : 'Engine heat', k: this.heat, bad: COLD };
  }
  /** Ends it: no lamps, no rule. */
  end() { this.live = false; this.rule = false; this.off = false; const T = this.m.p.v; if (T) T.cold = false; this.m.p.canMove = true; this.m.gauge = null; this.gauge = false; this.m.p.carUse = null; this.copy(); }
}
