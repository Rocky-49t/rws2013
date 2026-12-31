/** Small things that several missions need. */
import { clamp, dist2, wrap, yawOf } from '../core/math';
import type { Mission, P3, Script } from '../game/mission';
import type { Glow, Thing } from '../game/scene';
import type { Soldier } from '../sim/soldier';
import type { Squad } from '../sim/squad';
import { F } from '../world/solids';

/** The closest enemy still fighting, so a marker always leads somewhere. */
export function nearest(m: Mission, l: Squad[]): P3 | null { let b: P3 | null = null, d = 1e9; const p = m.p.v ?? m.p.s; for (const q of l) for (const s of q.m) if (s.alive && !s.surr) { const e = dist2(s.x, s.z, p.x, p.z); if (e < d) { d = e; b = [s.x, s.y, s.z]; } } return b; }
/** The best of the family's jars, or a single lemon where the tree is still standing. */
export const jar = (m: Mission) => (m.past.c2?.home ?? 'stay') === 'stay' ? 'jar' : 'lemonfruit';
/** Can the player see this spot right now? */
export function seen(m: Mission, x: number, z: number, y?: number) { const c = m.p.cam, h = y ?? m.sim.height(x, z) + 1.4; return Math.abs(wrap(yawOf(x - c.x, z - c.z) - c.yaw)) < 1.05 && m.sim.world.solids.clear(c.x, c.y, c.z, x, h, z, F.sight); }
/** The closest of several places that is far enough away and out of sight. */
export function hidden(m: Mission, pts: [number, number][], min = 80): [number, number] { const p = m.p.v ?? m.p.s, l = [...pts].sort((a, b) => dist2(a[0], a[1], p.x, p.z) - dist2(b[0], b[1], p.x, p.z)); return l.find(q => dist2(q[0], q[1], p.x, p.z) > min && !seen(m, q[0], q[1])) ?? l.find(q => dist2(q[0], q[1], p.x, p.z) > min) ?? l[l.length - 1]; }
/** Tells whether the player is close to somebody on the same floor. */
export const beside = (m: Mission, s: { x: number; y: number; z: number }, r: number) => { const p = m.p.s; return !m.p.v && dist2(p.x, p.z, s.x, s.z) < r && Math.abs(p.y - s.y) < 1.7; };
export const clock = (t: number) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;
/** People who do not fight: they follow, they duck, they get on the bus. */
export function family(m: Mission, name: string, l: { x: number; z: number; y?: number; model: string; tint?: [number, number, number]; size?: number; pace?: number; yaw?: number; name?: string }[]): Squad { const q = m.sim.newSquad('civ', name); q.canBreak = false; for (const o of l) { const s = q.add(m.sim.man('civ', o.x, o.z, { y: o.y, model: o.model, tint: o.tint, yaw: o.yaw, name: o.name ?? '' })); s.god = true; s.size = o.size ?? 1; s.pace = o.pace ?? 1; } return q; }
/** Turns people toward whoever is close, like people do. */
export const face = (s: Soldier, x: number, z: number) => { s.face = yawOf(x - s.x, z - s.z); };
/** Has anybody unfriendly noticed? Counts up while the player stands in plain view of people who are not looking for trouble. */
export function* unseen(m: Mission, l: Soldier[], o: { r: number; t?: number; on: () => boolean; alarm: (why: 'seen' | 'heard' | 'hurt') => void }): Script {
  let k = 0, shot = 0; const hp = l.map(s => s.hp), off = m.sim.on(e => { if (e.t === 'shot' && e.own && !e.supp && l.some(s => s.alive && dist2(s.x, s.z, e.x, e.z) < 75)) shot = 1; }); const p = m.p;
  while (o.on()) { yield .12; if (shot) { off(); o.alarm('heard'); return; } if (l.some((s, i) => !s.alive || s.hp < hp[i])) { off(); o.alarm('hurt'); return; } let v = 0; for (const s of l) { const d = dist2(s.x, s.z, p.s.x, p.s.z), R = o.r * (p.s.stance === 2 ? .45 : p.s.stance ? .66 : 1); if (d > R) continue; const a = Math.abs(wrap(yawOf(p.s.x - s.x, p.s.z - s.z) - s.ay)); if (a > 1.25 && d > 2.2) continue; if (m.sim.world.solids.clear(s.x, s.y + 1.4, s.z, p.s.x, p.s.y + (p.s.stance === 2 ? .3 : p.s.stance ? .9 : 1.4), p.s.z, F.sight)) v = Math.max(v, 1.5 - d / R); } k = clamp(k + (v ? v * .12 : -.05), 0, 9); if (k > (o.t ?? .7)) { off(); o.alarm('seen'); return; } } off();
}
/** Night work: who has noticed something, how long until they tell everybody, and whether the whole place knows. */
export class Watch {
  l: Squad[] = []; loud = false; /** Set when anyone ever raised the alarm. */ ever = false; private fuse = -1; private body: { x: number; y: number; z: number; t: number }[] = []; private off: () => void; private last = 0; private told = false; stop = false; private was = new Map<Soldier, { o: Soldier['order']; a: Soldier['anim']; r: boolean }>(); /** Seconds since anybody saw the player. */ private cold = 0;
  constructor(private m: Mission, private o: { label?: string; grace?: number; /** They give up looking after this many seconds without a trace. */ forget?: number; onForget?: () => void; onLoud?: () => void; onNear?: () => void; onSave?: () => void } = {}) { this.off = m.sim.on(e => { if (e.t === 'die' && this.l.some(q => q.m.includes(e.s))) this.body.push({ x: e.s.x, y: e.s.y, z: e.s.z, t: m.time }); }); m.go(this.run()); }
  add(...q: Squad[]) { this.l.push(...q); for (const s of q) { s.canBreak = false; for (const a of s.m) this.was.set(a, { o: { ...a.order }, a: a.anim, r: a.relax }); } return q[0]; }
  /** Wakes everyone up. */
  raise() { if (this.loud) return; this.loud = this.ever = true; const p = this.m.p.s; /* Those who are close come looking; the rest wake up and stay at their posts. */ for (const q of this.l) if (q.alive) { const near = q.m.some(s => s.alive && dist2(s.x, s.z, p.x, p.z) < 75); if (near) q.contact(p, p.x + (Math.random() - .5) * 14, p.y, p.z + (Math.random() - .5) * 14); for (const s of q.m) { if (!s.surr) s.relax = false; if (s.anim === 'sit' || s.anim === 'type') s.anim = 'none'; if (!near) s.aware = Math.max(s.aware, .5); } } this.m.gauge = null; this.m.ui.note('You have been seen', 'bad'); this.o.onLoud?.(); }
  /** Back to sleep: for the next part of the night. */
  calm() { this.loud = false; this.fuse = -1; for (const q of this.l) { q.alert = 0; q.tgt = null; q.last = 99; for (const s of q.m) { s.aware = 0; s.tgt = null; s.seen = 99; } } }
  private home = new Set<Soldier>(); /** Those who were sitting down sit down again once they are back. */ private settle() { for (const s of this.home) { const w = this.was.get(s)!; if (!s.alive || s.surr || s.aware > .3) { this.home.delete(s); continue; } if (dist2(s.x, s.z, w.o.x, w.o.z) < .9 && s.speed < .2) { s.relax = true; s.anim = w.a; if (w.o.yaw !== undefined) s.face = w.o.yaw; this.home.delete(s); } } }
  /** Everyone goes back to what they were doing, and a little faster than before. */
  private forget() { this.calm(); this.body.length = 0; this.told = false; this.cold = 0; for (const q of this.l) for (const s of q.m) { const w = this.was.get(s); if (!s.alive || !w) continue; s.order = { ...w.o }; s.path = null; s.cover = -1; s.script = null; s.stance = 0; if (w.r) this.home.add(s); } }
  private *run(): Script {
    const m = this.m, sim = m.sim, G = (this.o.grace ?? 3.4) * m.by([1.5, 1.1, .8, .55]); for (; !this.stop;) { yield .15; if (m.inCut) continue; if (this.loud) { if (!this.o.forget) continue; const near = this.l.some(q => q.m.some(s => s.alive && !s.surr && s.tgt && s.seen < 3)); this.cold = near ? 0 : this.cold + .15; if (this.cold > this.o.forget) { this.forget(); this.o.onForget?.(); } continue; } this.settle(); const p = m.p.s; let k = 0, who = 0; for (const q of this.l) for (const s of q.m) { if (!s.alive || s.surr) continue; if (dist2(s.x, s.z, p.x, p.z) < 140) k = Math.max(k, Math.min(1, s.aware)); if (s.aware >= 1 && (s.tgt || q.last < 8)) who++; else if (s.aware < 1 && s.aware > 0 && s.seen > 3) s.aware = Math.max(0, s.aware - .15 * .09);
      if (this.body.length && s.aware < 1 && !s.relax) for (const b of this.body) if (m.time - b.t > 1.5 && Math.abs(b.y - s.y) < 2.5 && dist2(b.x, b.z, s.x, s.z) < (sim.dark < 1 ? 11 : 22) && Math.abs(wrap(yawOf(b.x - s.x, b.z - s.z) - s.ay)) < 1.1 && sim.world.solids.clear(s.x, s.y + 1.5, s.z, b.x, b.y + .3, b.z, F.sight)) { s.aware = 1; s.lk = [b.x, b.y, b.z]; q.contact(p, b.x, b.y, b.z); who++; if (this.fuse < 0) this.fuse = G * 1.9; break; } }
      if (k > .3 && !this.told) { this.told = true; this.o.onNear?.(); } m.gauge = k > .04 ? { label: this.o.label ?? 'Attention', k, bad: .55 } : null; if (who) { if (this.fuse < 0) this.fuse = G; this.fuse -= .15; if (this.fuse <= 0) this.raise(); } else if (this.fuse >= 0) { this.fuse = -1; if (m.time - this.last > 6) { this.last = m.time; this.o.onSave?.(); } } } this.off(); m.gauge = null;
  }
}
/** Takes the bridge in Riyadh down, one span after the other. */
export function dropBridge(m: Mission) { const s = m.sim, l = s.world.standing('bridge'); l.forEach((o, i) => s.after(.2 + i * .34, () => { s.explode(o.cx, -1, o.cz, 16, 50, { team: 'civ', fire: true, ground: true }); s.explode(o.cx + 5, -4, o.cz + 5, 9, 50, { team: 'civ', fire: true, ground: false }); s.world.break(o, 20); m.ui.sound('collapse', o.cx, 0, o.cz, 1); })); }
/** What the air in a balloon does when it gets the chance: the whole thing flies off, and what lands is flat. */
export function whoosh(m: Mission, q: Thing) {
  const s = m.sim, c = m.p.cam, dx = q.x - c.x, dy = q.y - c.y, dz = q.z - c.z, d = Math.hypot(dx, dy, dz), k = Math.min(1, 34 / d); m.ui.sound('hiss', c.x + dx * k, c.y + dy * k, c.z + dz * k, 1); m.ui.sound('smokepop', c.x + dx * k, c.y + dy * k, c.z + dz * k, .8);
  let u = 0, vy = 13, h = q.yaw, w = 0, sp = 17; const turn = () => { w = (s.rng.next() < .5 ? -1 : 1) * s.rng.range(2.4, 7); }; turn(); let nt = .5; const s0 = q.s;
  q.run = dt => { u += dt; nt -= dt; if (nt <= 0) { nt = s.rng.range(.25, .7); turn(); vy += s.rng.range(-4, 9) * Math.max(0, 1 - u / 2.6); } h += w * dt; vy -= dt * (u < 2.4 ? 5 : 11); sp = u < 2.6 ? 17 : sp * (1 - dt * 1.4); q.x -= Math.sin(h) * sp * dt; q.z -= Math.cos(h) * sp * dt; q.y += vy * dt; q.yaw = h; q.pitch = Math.sin(u * 9) * .8; q.roll += w * dt * 1.5; q.s = s0 * (1 - .45 * Math.min(1, u / 3)); const g = s.height(q.x, q.z); if (q.y < g + .1 && u > .3) { q.gone = true; m.scene.thing('inflatflat', q.x, g + .03, q.z, h, { s: .8, roll: s.rng.range(-.05, .05) }); } };
}
/** Something bright that goes up quickly and comes down slowly. */
export function flare(m: Mission, x: number, z: number, col: [number, number, number], up = 74, life = 22, /** How much of it reaches the ground. */ lit = 1) {
  const S = m.scene, y0 = m.sim.height(x, z) + 1.6, p: P3 = [x, y0, z], t0 = m.time; m.ui.sound('launcher', x, y0, z, .5); const g: Glow = S.glow(() => p, col, lit > 1 ? 190 : 150), f = S.spray('fire', x, y0, z, { s: lit > 1 ? .8 : .5, r: .1, rate: lit > 1 ? 5 : 1.6, tint: [col[0] / 14, col[1] / 14, col[2] / 14] }), k = S.spray('smoke', x, y0, z, { s: .5, r: .2, rate: .8 });
  m.go(function* () { for (; m.time - t0 < life;) { yield .03; const t = m.time - t0, u = clamp(t / 2.4, 0, 1); p[1] = y0 + up * (1 - (1 - u) * (1 - u)) - Math.max(0, t - 2.4) * 2.1; p[0] = x + Math.max(0, t - 2.4) * .5; f.x = k.x = p[0]; f.y = p[1]; k.y = p[1] + .5; const fl = (lit > 1 ? Math.max(1, lit * ((p[1] - y0) / up) ** 2) : 1) * (.85 + Math.sin(t * 31) * (lit > 1 ? .05 : .1)) * Math.min(1, (life - t) / 3); g.col = [col[0] * fl, col[1] * fl, col[2] * fl]; } g.gone = true; f.on = k.on = false; }());
}
