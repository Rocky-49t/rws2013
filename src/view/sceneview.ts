/** Shows what a mission script placed in its scene. */
import { rnd } from '../core/math';
import { Q } from '../engine/quality';
import type { Act, Flag, Mob, Scene, Spray, Thing } from '../game/scene';
import { Crowd, type Actor } from './people';
import type { Stage } from './stage';
import { Sp } from './fx';
import { U } from '../engine/uniforms';
import { NukeView } from './nuke';
import { Batch, Item } from '../engine/batch';
import { euler, m3, toQuat } from './rig';
import { loadSigns, Signs } from './signs';
import { Beams } from './beams';
const M3 = m3();
export class SceneView {
  private a = new Map<Act, Actor>(); private m = new Map<Mob, Crowd>(); private acc = new Map<Spray, number>(); private f = new Map<Flag, { s: Signs | null; y: number }>(); private t = new Map<Thing, { b: Batch; i: Item }>(); private dead = false; onStep?: (n: string, x: number, z: number) => void;
  private beams: Beams | null = null;
  constructor(private st: Stage, public sc: Scene) { }
  update(dt: number) {
    this.weather(dt); const P = this.st.people; for (const a of this.sc.acts) { let v = this.a.get(a); if (!v) { v = P.add(a.model, a.gun); this.a.set(a, v); } v.x = a.x; v.y = a.y; v.z = a.z; v.yaw = a.yaw; v.s = a.s; v.tint = a.tint; v.mask = a.mask; v.show = a.show; const p = v.pi; if (p.anim !== a.anim) { p.anim = a.anim; p.animT = 0; } p.speed += (a.speed - p.speed) * Math.min(1, dt * 7); p.mz = -1; p.mx = 0; p.phase += dt * (p.speed < .1 ? 0 : p.speed < 2.2 ? p.speed * .62 + .35 : p.speed * .36 + .9); p.relax = a.relax; p.aim = a.aim; p.eye = a.eye; if (a.look) { const l = a.look(); v.look = { x: l[0], y: l[1], z: l[2] }; } else if (v.look) { v.look = null; p.aimYaw = p.aimPitch = 0; } P.arm(v, a.gun); }
    for (const [a, v] of this.a) if (a.gone) { P.remove(v); this.a.delete(a); }
    for (const m of this.sc.mobs) { let c = this.m.get(m); if (!c) { const men = m.men.length > Q.crowd ? m.men.filter((_, i) => i % Math.ceil(m.men.length / Q.crowd) === 0) : m.men; c = new Crowd(P, m.model, m.gun, m.poses, men.map(q => ({ ...q, x: q.x + m.dx, z: q.z + m.dz }))); if (m.step) { let t = 0; c.onStep = () => { if (t++ % 1 === 0) this.onStep?.(m.step, m.men[0].x + m.dx, m.men[0].z + m.dz); }; } this.m.set(m, c); } c.vx = m.vx; c.vz = m.vz; c.paused = m.paused; if (m.dirty) { m.dirty = false; m.poses.forEach((p, k) => Object.assign(c!.poses[k], p)); } }
    for (const [m, c] of this.m) if (m.gone) { c.dispose(); this.m.delete(m); }
    for (const f of this.sc.flags) { let e = this.f.get(f); if (!e) { const n = e = { s: null as Signs | null, y: f.y }; this.f.set(f, e); void loadSigns().then(t => { if (this.f.get(f) === n && !this.dead) { n.y = f.y; n.s = new Signs(this.st.gfx, [{ ...f, flag: true }], t); } }); } if (e.s && Math.abs(f.y - e.y) > .002) { e.s.lift(f.y - e.y); e.y = f.y; } } for (const [f, e] of this.f) if (f.gone) { e.s?.dispose(); this.f.delete(f); }
    for (const t of this.sc.things) { let e = this.t.get(t); if (!e) { const b = this.st.world.batch(t.model); this.t.set(t, e = { b, i: b.add(new Item()) }); } const i = e.i; i.at(t.x, t.y, t.z); euler(M3, t.yaw, t.pitch, t.roll); toQuat(M3, i); i.s = t.s; [i.r, i.g, i.b] = t.tint; i.visible = t.show; e.b.touch(i); } for (const [t, e] of this.t) if (t.gone || !this.sc.things.includes(t)) { e.b.remove(e.i); this.t.delete(t); }
    if (this.sc.beams.length || this.beams) (this.beams ??= new Beams(this.st.gfx)).step(this.sc.beams, this.st.fx);
    const fx = this.st.fx; for (const s of this.sc.sprays) { if (s.kind === 'confetti') { let t = (this.acc.get(s) ?? 0) + dt * s.rate * [.35, .6, 1, 1.5][Q.level]; while (t > 1) { t--; const c = ([[.85, .08, .08], [.95, .74, .2], [.95, .93, .86], [.08, .08, .08]] as const)[Math.random() * 4 | 0]; fx.parts.add(Sp.paper, s.x + rnd(-s.r, s.r), s.y + rnd(0, 7), s.z + rnd(-s.r, s.r), { v: [rnd(-.8, .8), rnd(-1.7, -.9), rnd(-.8, .8)], s0: .055, s1: .055, life: 7.5, col: [c[0], c[1], c[2]], a: 1, rv: rnd(-7, 7), fin: .3, drag: .1 }); } this.acc.set(s, t); } else if (s.id === undefined) { s.id = s.kind === 'fire' ? fx.fire(s.x, s.y, s.z, s.s, s.t, s) : fx.column(s.x, s.y, s.z, s.s, s.t, s); } }
  }
  private nuke: NukeView | null = null; private storm = 0; private rad = 0; private airT = 0;
  /** Weather, dust, ash, light: everything that belongs to the air rather than to a thing. */
  weather(dt: number) {
    const s = this.sc, fx = this.st.fx, g = this.st.gfx, c = U.uCam.value; if (s.nuke && !this.nuke) this.nuke = new NukeView(g, s.nuke); else if (!s.nuke && this.nuke) { this.nuke.dispose(); this.nuke = null; } this.nuke?.update(); this.storm += (s.storm - this.storm) * Math.min(1, dt * s.stormK); U.uStorm.value.x = this.storm * this.storm * .085; this.rad += (s.rad - this.rad) * Math.min(1, dt * 2); g.fx.rad = this.rad; g.fx.flash = Math.min(1, s.flash * this.st.flashK); if (s.quake > 0) fx.shake = Math.max(fx.shake, s.quake); const [wx, wz] = s.wind; fx.parts.wind[0] = wx; fx.parts.wind[2] = wz; if (!s.air) return;
    const { kind, k } = s.air, P = fx.parts, w = Math.hypot(wx, wz) || 1; this.airT += dt * k * (kind === 'sand' ? 34 : kind === 'rain' ? 210 : 46) * [.4, .7, 1, 1.4][Q.level]; let n = 0; while (this.airT > 1 && n++ < 40) {
      this.airT--; const a = rnd(6.28), r = 1.5 + Math.sqrt(Math.random()) * 15, x = c.x + Math.cos(a) * r, z = c.z + Math.sin(a) * r;
      if (kind === 'ash' || kind === 'snow') { const G = kind === 'ash' ? rnd(.10, .34) : .8; P.add(Sp.paper, x - wx * 1.5, c.y + rnd(-1, 5), z - wz * 1.5, { v: [wx * .8 + rnd(-.4, .4), rnd(-1.1, -.4), wz * .8 + rnd(-.4, .4)], s0: rnd(.010, .026), s1: .012, life: rnd(3, 5), col: [G, G * .97, G * .92], a: .9, rv: rnd(-4, 4), wind: .5, drag: .3, fin: .15 }); if (Math.random() < .05) P.add(Sp.smoke0 + (Math.random() * 4 | 0), x - wx * 2, c.y + rnd(-1.4, 1), z - wz * 2, { v: [wx * 1.4, .1, wz * 1.4], s0: 2, s1: 5, life: 4.5, col: [.42, .38, .33], a: .10, wind: 1, fin: .3 }); }
      else if (kind === 'sand') { if (Math.random() < .3) P.add(Sp.smoke0 + (Math.random() * 4 | 0), x - wx * 1.4, c.y + rnd(-1.7, .8), z - wz * 1.4, { v: [wx * rnd(1.4, 2), rnd(-.1, .3), wz * rnd(1.4, 2)], s0: 1.4, s1: rnd(3, 5), life: rnd(1.6, 2.6), col: [.60, .47, .32], a: .15, wind: 1.6, fin: .3 }); else P.add(Sp.chip, x - wx * .5, c.y + rnd(-1.5, 1.6), z - wz * .5, { v: [wx * rnd(1.8, 2.6), rnd(-.5, .5), wz * rnd(1.8, 2.6)], s0: .008, s1: .008, life: .9, col: [.6, .48, .33], a: .8, stretch: 3 }); }
      else P.add(Sp.streak, x, c.y + rnd(0, 6), z, { v: [wx * .6, -11 / Math.max(.6, 1), wz * .6], s0: .012, s1: .012, life: .55, col: [.5, .54, .6], a: .35, stretch: 22, fin: .05 }); void w; }
  }
  dispose() { this.beams?.dispose(); this.beams = null; this.nuke?.dispose(); this.nuke = null; U.uStorm.value.set(0, 0, 0, U.uStorm.value.w); this.st.gfx.fx.rad = this.st.gfx.fx.flash = 0; this.dead = true; for (const e of this.f.values()) e.s?.dispose(); this.f.clear(); }
}
