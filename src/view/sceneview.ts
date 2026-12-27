/** Shows what a mission script placed in its scene. */
import { rnd } from '../core/math';
import { Q } from '../engine/quality';
import type { Act, Flag, Mob, Scene, Spray } from '../game/scene';
import { Crowd, type Actor } from './people';
import type { Stage } from './stage';
import { Sp } from './fx';
import { loadSigns, Signs } from './signs';
export class SceneView {
  private a = new Map<Act, Actor>(); private m = new Map<Mob, Crowd>(); private acc = new Map<Spray, number>(); private f = new Map<Flag, { s: Signs | null; y: number }>(); private dead = false; onStep?: (n: string, x: number, z: number) => void;
  constructor(private st: Stage, public sc: Scene) { }
  update(dt: number) {
    const P = this.st.people; for (const a of this.sc.acts) { let v = this.a.get(a); if (!v) { v = P.add(a.model, a.gun); this.a.set(a, v); } v.x = a.x; v.y = a.y; v.z = a.z; v.yaw = a.yaw; v.s = a.s; v.tint = a.tint; v.mask = a.mask; v.show = a.show; const p = v.pi; if (p.anim !== a.anim) { p.anim = a.anim; p.animT = 0; } p.speed += (a.speed - p.speed) * Math.min(1, dt * 7); p.mz = -1; p.mx = 0; p.phase += dt * (p.speed < .1 ? 0 : p.speed < 2.2 ? p.speed * .62 + .35 : p.speed * .36 + .9); p.relax = a.relax; p.aim = a.aim; p.eye = a.eye; if (a.look) { const l = a.look(); v.look = { x: l[0], y: l[1], z: l[2] }; } else if (v.look) { v.look = null; p.aimYaw = p.aimPitch = 0; } P.arm(v, a.gun); }
    for (const [a, v] of this.a) if (a.gone) { P.remove(v); this.a.delete(a); }
    for (const m of this.sc.mobs) { let c = this.m.get(m); if (!c) { const men = m.men.length > Q.crowd ? m.men.filter((_, i) => i % Math.ceil(m.men.length / Q.crowd) === 0) : m.men; c = new Crowd(P, m.model, m.gun, m.poses, men.map(q => ({ ...q, x: q.x + m.dx, z: q.z + m.dz }))); if (m.step) { let t = 0; c.onStep = () => { if (t++ % 1 === 0) this.onStep?.(m.step, m.men[0].x + m.dx, m.men[0].z + m.dz); }; } this.m.set(m, c); } c.vx = m.vx; c.vz = m.vz; c.paused = m.paused; if (m.dirty) { m.dirty = false; m.poses.forEach((p, k) => Object.assign(c!.poses[k], p)); } }
    for (const [m, c] of this.m) if (m.gone) { c.dispose(); this.m.delete(m); }
    for (const f of this.sc.flags) { let e = this.f.get(f); if (!e) { const n = e = { s: null as Signs | null, y: f.y }; this.f.set(f, e); void loadSigns().then(t => { if (this.f.get(f) === n && !this.dead) { n.y = f.y; n.s = new Signs(this.st.gfx, [{ ...f, flag: true }], t); } }); } if (e.s && Math.abs(f.y - e.y) > .002) { e.s.lift(f.y - e.y); e.y = f.y; } } for (const [f, e] of this.f) if (f.gone) { e.s?.dispose(); this.f.delete(f); }
    const fx = this.st.fx; for (const s of this.sc.sprays) { if (s.kind === 'confetti') { let t = (this.acc.get(s) ?? 0) + dt * s.rate * [.35, .6, 1, 1.5][Q.level]; while (t > 1) { t--; const c = ([[.85, .08, .08], [.95, .74, .2], [.95, .93, .86], [.08, .08, .08]] as const)[Math.random() * 4 | 0]; fx.parts.add(Sp.paper, s.x + rnd(-s.r, s.r), s.y + rnd(0, 7), s.z + rnd(-s.r, s.r), { v: [rnd(-.8, .8), rnd(-1.7, -.9), rnd(-.8, .8)], s0: .055, s1: .055, life: 7.5, col: [c[0], c[1], c[2]], a: 1, rv: rnd(-7, 7), fin: .3, drag: .1 }); } this.acc.set(s, t); } else if (s.id === undefined) { s.id = s.kind === 'fire' ? fx.fire(s.x, s.y, s.z, s.s, s.t) : fx.column(s.x, s.y, s.z, s.s, s.t); } }
  }
  dispose() { this.dead = true; for (const e of this.f.values()) e.s?.dispose(); this.f.clear(); }
}
