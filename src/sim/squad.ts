import type { Order, Soldier, Target } from './soldier';
import type { Team } from './defs';
export class Squad {
  m: Soldier[] = []; alert = 0; lk: [number, number, number] | null = null; tgt: Target | null = null; last = 99; size = 0; broken = false; canBreak = true; surrender = .5; retreat: [number, number] | null = null; leader: Soldier | null = null; smokeT = 0;
  constructor(public id: number, public team: Team, public name = '') { }
  add(s: Soldier) { this.m.push(s); s.squad = this; this.size = Math.max(this.size, this.m.length); this.leader ??= s; return s; }
  get alive() { let n = 0; for (const s of this.m) if (s.alive && s.down <= 0 && !s.surr) n++; return n; }
  /** Gives everyone the same order, spread out around the point. */
  order(o: Partial<Order> & { mode: Order['mode'] }) { this.m.forEach((s, i) => { if (!s.alive) return; const a = i * 2.4, r = Math.min(o.r ?? 8, 1.6 + i * 1.2); s.order = { mode: o.mode, x: (o.x ?? s.x) + Math.cos(a) * r * (o.mode === 'follow' ? 0 : .8), z: (o.z ?? s.z) + Math.sin(a) * r * (o.mode === 'follow' ? 0 : .8), r: o.r ?? 8, pts: o.pts, yaw: o.yaw, at: 0, push: o.push }; s.cover = -1; s.path = null; s.boundT = Math.random() * 2; s.script = null; }); }
  contact(t: Target, x: number, y: number, z: number) { this.alert = Math.max(this.alert, 12); this.tgt = t; this.lk = [x, y, z]; this.last = 0; }
  step(dt: number) { this.alert = Math.max(0, this.alert - dt); this.last += dt; this.smokeT -= dt; const n = this.alive; if (this.canBreak && !this.broken && this.size >= 4 && n > 0 && n <= Math.max(1, Math.floor(this.size * .3))) this.broken = true; }
}
