/** Vehicles and aircraft on screen, with turning turrets, rolling tracks, crews and wrecks. */
import { clamp, damp, rnd } from '../core/math';
import { Batch, Item, RigBatch } from '../engine/batch';
import type { Gfx } from '../engine/gfx';
import { model, type ModelDef } from '../engine/models';
import type { Flyer } from '../sim/air';
import type { Sim } from '../sim/sim';
import type { Vehicle } from '../sim/vehicle';
import type { Fx } from './fx';
import type { Actor, People } from './people';
import { euler, m3, mul, toQuat, type M3 } from './rig';

interface VE { rb: RigBatch; i: Item; row: number; abs: number[][]; out: Float32Array; fire: number; col: number; pop: { x: number; y: number; z: number; vx: number; vy: number; vz: number; a: number; w: number; land: boolean } | null; crew: { a: Actor; k: 'gun' | 'cmd' | 'drive' | 'seat'; n?: string }[]; manned: boolean; tick: number; burnt: boolean; steer: number }
interface FE { b: Batch; i: Item; row: number; def: ModelDef; trail: number }
const Mt = m3(), Mg = m3(), Mw = m3(), Mm = m3(), T = m3();
const set = (o: Float32Array, k: number, r: M3, a: number[], x: number, y: number, z: number) => { const i = k * 12; o[i] = r[0]; o[i + 1] = r[1]; o[i + 2] = r[2]; o[i + 3] = x - (r[0] * a[0] + r[1] * a[1] + r[2] * a[2]); o[i + 4] = r[3]; o[i + 5] = r[4]; o[i + 6] = r[5]; o[i + 7] = y - (r[3] * a[0] + r[4] * a[1] + r[5] * a[2]); o[i + 8] = r[6]; o[i + 9] = r[7]; o[i + 10] = r[8]; o[i + 11] = z - (r[6] * a[0] + r[7] * a[1] + r[8] * a[2]); };
export class Machines {
  private rigs = new Map<string, RigBatch>(); private flat = new Map<string, Batch>(); map = new Map<Vehicle, VE>(); fly = new Map<Flyer, FE>(); hideCrew: Vehicle | null = null; hide: Vehicle | null = null;
  constructor(private gfx: Gfx, private people: People, private fx: Fx) { }
  rig(m: string) { let b = this.rigs.get(m); if (!b) { b = new RigBatch(this.gfx, model(m), 8); b.far = 2.6; b.detail = 1.1; this.rigs.set(m, b); } return b; }
  update(sim: Sim, dt: number, cx: number, cy: number, cz: number) {
    for (const v of sim.vehicles) { let e = this.map.get(v); if (!e) this.map.set(v, e = this.make(v)); this.show(sim, v, e, dt, Math.hypot(v.x - cx, v.z - cz)); } if (this.map.size !== sim.vehicles.length) for (const [v, e] of this.map) if (!sim.vehicles.includes(v)) this.kill(v, e);
    for (const f of sim.flyers) { let e = this.fly.get(f); if (!e) { const def = model(f.model), rig = def.nodes.length > 1; const b = rig ? this.rig(f.model) : this.plain(f.model); e = { b, i: b.add(new Item()), row: rig ? (b as RigBatch).alloc() : 0, def, trail: 0 }; e.i.row = e.row; this.fly.set(f, e); } const i = e.i; i.at(f.x, f.y, f.z); euler(T, f.yaw, f.pitch, f.roll); toQuat(T, i); e.b.touch(i); if (e.b instanceof RigBatch) { const o = new Float32Array(e.def.nodes.length * 12), nd = e.def.nodes; for (let k = 0; k < nd.length; k++) { const a = nd[k].t; euler(Mw, nd[k].n === 'rotor' ? f.spin : nd[k].n === 'rotor2' ? -f.spin : 0, nd[k].n === 'tail' ? f.spin * 2.1 : 0, 0); set(o, k, Mw, a, a[0], a[1], a[2]); } e.b.write(e.row, o); const g = f.y - sim.height(f.x, f.z); if (g < 22 && f.sr > .5 && Math.random() < dt * 40) { if (sim.water > f.y - g) this.fx.wash(f.x, sim.water, f.z, rnd(3, 9)); else this.fx.downwash(f.x, f.y - g, f.z, rnd(3, 9)); } } if (f.falling && (e.trail += dt) > .05) { e.trail = 0; this.fx.trail(f.x, f.y, f.z, 4, [.08, .07, .065], 5); } }
    if (this.fly.size !== sim.flyers.length) for (const [f, e] of this.fly) if (!sim.flyers.includes(f)) { e.b.remove(e.i); if (e.b instanceof RigBatch) e.b.release(e.row); this.fly.delete(f); }
  }
  private plain(m: string) { let b = this.flat.get(m); if (!b) { b = new Batch(this.gfx, model(m)); b.far = 6; b.detail = 1; this.flat.set(m, b); } return b; }
  private make(v: Vehicle): VE {
    const d = model(v.def.model), rb = this.rig(v.def.model), row = rb.alloc(), i = new Item(); i.row = row; rb.add(i); const abs: number[][] = []; for (const n of d.nodes) { const p = n.p < 0 ? [0, 0, 0] : abs[n.p]; abs.push([p[0] + n.t[0], p[1] + n.t[1], p[2] + n.t[2]]); }
    if (v.tint) [i.r, i.g, i.b] = v.tint; const e: VE = { rb, i, row, abs, out: new Float32Array(d.nodes.length * 12), fire: -1, col: -1, pop: null, crew: [], manned: false, tick: 0, burnt: false, steer: 0 }; return e;
  }
  /** People at the controls appear when somebody sits down there, and get out when they leave. */
  private man(v: Vehicle, e: VE) {
    e.manned = v.crewed; if (!v.crewed) { for (const c of e.crew) this.people.remove(c.a); e.crew = []; return; } const s = model(v.def.model).sockets, air = v.def.type === 'heli', sea = v.def.type === 'boat', m = v.team === 'rir' || v.team === 'front' ? 'rir' : v.team === 'civ' ? 'civ' : 'us'; const add = (k: VE['crew'][0]['k'], n?: string) => { const a = this.people.add(m); a.mask = m === 'rir' ? (k === 'cmd' ? 2 | 4 : 1 | 8) : air ? 2 : 1 | 4; a.show = false; e.crew.push({ a, k, n }); }; { if ((v.def.type === 'car' || sea) && s.hatch && v.def.main.length) add('gun'); if (s.driver) add(sea ? 'cmd' : 'drive', 'driver'); if (air && s.hatch) add('drive', 'hatch'); if (v.def.type === 'tank' && v.id % 2 === 0) add('cmd'); }
  }
  private show(sim: Sim, v: Vehicle, e: VE, dt: number, d: number) {
    const i = e.i, m = v.m; e.tick++; i.visible = v !== this.hide; i.at(v.x, v.y, v.z); T[0] = m[0]; T[1] = m[3]; T[2] = m[6]; T[3] = m[1]; T[4] = m[4]; T[5] = m[7]; T[6] = m[2]; T[7] = m[5]; T[8] = m[8]; toQuat(T, i); if (!v.alive && !e.burnt) { e.burnt = true; i.a = .10; } e.rb.touch(i);
    if (v.alive && e.manned !== v.crewed) this.man(v, e); for (const c of e.crew) { const a = c.a; if (!v.alive || !v.crewed || d > 260 || v === this.hideCrew) { a.show = false; if (!v.alive) { this.people.remove(a); e.crew = e.crew.filter(q => q !== c); } continue; } a.show = true; const o = [0, 0, 0], n = c.n ?? (c.k === 'drive' ? 'driver' : 'hatch'); v.sock(n, o); a.x = o[0]; a.z = o[2]; a.pi.speed = 0; if (c.k === 'drive') { a.y = o[1] - 1.18; a.yaw = v.yaw; a.pi.anim = 'drive'; } else if (c.n === 'driver') { a.y = o[1] - 1.62; a.yaw = v.yaw; a.pi.anim = 'type'; } else { a.y = o[1] - (c.k === 'cmd' ? 1.12 : v.def.type === 'boat' ? 1.5 : .98); a.yaw = v.yaw + v.ty + (c.k === 'gun' ? v.my : 0); a.pi.anim = c.k === 'gun' ? 'type' : 'none'; a.pi.aimPitch = c.k === 'gun' ? v.gp * .7 : 0; } }
    if (d > 900 && e.tick % 4) return; const nd = e.rb.def.nodes, o = e.out; const dk = v.def.tracked; if (v.def.type !== 'heli') e.steer = damp(e.steer, dk ? 0 : v.steer * .5, 6, dt); euler(Mt, v.ty, 0, 0); euler(Mw, 0, v.gp, 0); mul(Mg, Mt, Mw); let tj = [0, 0, 0]; const P = e.pop; if (P && !P.land) { P.vy -= 9.8 * dt; P.x += P.vx * dt; P.y += P.vy * dt; P.z += P.vz * dt; P.a += P.w * dt; if (P.y < -v.cy * .9 && P.vy < 0) { P.land = true; P.a = Math.round(P.a / Math.PI) * Math.PI + .25; this.fx.shake = Math.max(this.fx.shake, d < 40 ? .5 : 0); } }
    for (let k = 0; k < nd.length; k++) {
      const n = nd[k].n, a = e.abs[k]; if (n === 'rotor' || n === 'rotor2') { euler(Mw, n === 'rotor' ? v.spin : -v.spin, 0, 0); set(o, k, Mw, a, a[0], a[1], a[2]); } else if (n === 'tail') { euler(Mw, 0, v.spin * 2.1, 0); set(o, k, Mw, a, a[0], a[1], a[2]); } else if (n[0] === 'w') { const L = n[1] === 'L', roll = -(L ? v.tl : v.tr) / (dk ? v.def.wheelR : 1), front = !dk && a[2] < -.6; euler(Mw, front ? e.steer : 0, roll, 0); set(o, k, Mw, a, a[0], a[1], a[2]); }
      else if (n === 'turret') { tj = a; if (P) { euler(Mw, v.ty + P.a * .4, 0, P.a); set(o, k, Mw, a, a[0] + P.x, a[1] + P.y, a[2] + P.z); } else set(o, k, Mt, a, a[0], a[1], a[2]); }
      else if (n === 'mg' && v.empty) { Mw.fill(0); set(o, k, Mw, [0, 0, 0], 0, -900, 0); }
      else if (n === 'gun' || n === 'mg') { const r = n === 'gun' ? Mg : (euler(Mw, v.my, v.mp, 0), mul(Mm, Mt, Mw)); const x = a[0] - tj[0], y = a[1] - tj[1], z = a[2] - tj[2]; if (P) { euler(Mw, v.ty + P.a * .4, 0, P.a); const X = Mw[0] * x + Mw[1] * y + Mw[2] * z, Y = Mw[3] * x + Mw[4] * y + Mw[5] * z, Z = Mw[6] * x + Mw[7] * y + Mw[8] * z; set(o, k, Mw, a, tj[0] + P.x + X, tj[1] + P.y + Y, tj[2] + P.z + Z); } else { const X = Mt[0] * x + Mt[1] * y + Mt[2] * z, Y = Mt[3] * x + Mt[4] * y + Mt[5] * z, Z = Mt[6] * x + Mt[7] * y + Mt[8] * z, kb = n === 'gun' && v.def.type === 'tank' ? v.kick * .42 : n === 'gun' ? Math.max(0, .06 - v.muzzleT) * .8 : 0; set(o, k, r, a, tj[0] + X + r[2] * kb, tj[1] + Y + r[5] * kb, tj[2] + Z + r[8] * kb); } }
      else { euler(Mw, 0, 0, 0); set(o, k, Mw, [0, 0, 0], 0, 0, 0); }
    }
    if (v.def.type === 'heli' && v.spool > .5 && v.agl < 20 && d < 500 && Math.random() < dt * (46 - v.agl * 2)) { const g = Math.max(sim.height(v.x, v.z), sim.water); if (v.y - v.agl < g + .6) { if (g === sim.water) this.fx.wash(v.x, g, v.z, rnd(2, v.def.rotor * 1.1)); else this.fx.downwash(v.x, g, v.z, rnd(2, v.def.rotor * 1.1)); } } if (v.def.type === 'heli' && v.alive && (v.hp < v.def.hp * .4 || v.engine < .5)) { e.steer += dt; if (e.steer > .06) { e.steer = 0; this.fx.trail(v.x, v.y + v.cy + .5, v.z, 2.2, [.12, .11, .10], 3); } } else if (v.def.type === 'heli' && !v.alive && !v.fell && (e.steer += dt) > .04) { e.steer = 0; this.fx.trail(v.x, v.y + v.cy, v.z, 4, [.08, .07, .065], 5); }
    if (v.def.type === 'boat' && v.speed > 4 && d < 420 && v.y < sim.water + .5) { const n = Math.min(3, v.speed * dt * 3.2 + Math.random()) | 0; for (let q = 0; q < n; q++) { const s = Math.random() < .5 ? -1 : 1, c = Math.cos(v.yaw), S = Math.sin(v.yaw), z = -v.half[2] * rnd(.2, .75), x = v.half[0] * s; this.fx.bow(v.x + c * x + S * z, sim.water, v.z - S * x + c * z, v.vx * .45 + c * s * rnd(1.5, 4), v.vz * .45 - S * s * rnd(1.5, 4), Math.min(1.5, v.speed / 12) * (v.half[2] > 7 ? 1.3 : 1)); } }
    e.rb.write(e.row, o); if (dk) e.rb.scroll(e.row, v.tl * .5, v.tr * .5);
  }
  /** A destroyed vehicle: fire, smoke and sometimes a flying turret. */
  die(v: Vehicle, pop: boolean) { const e = this.map.get(v); if (!e) return; const up = { get x() { return v.x; }, get y() { return v.y + v.cy + v.half[1] * .8; }, get z() { return v.z; } }; e.fire = this.fx.fire(up.x, up.y, up.z, v.def.tracked ? 1.5 : 1.1, 45, up); e.col = this.fx.column(up.x, up.y + 1, up.z, v.def.tracked ? 1.5 : 1, 140, up); if (pop) e.pop = { x: 0, y: 0, z: 0, vx: rnd(-3, 3), vy: rnd(9, 14), vz: rnd(-1, 4), a: 0, w: rnd(1.5, 4) * (Math.random() < .5 ? -1 : 1), land: false }; }
  private kill(v: Vehicle, e: VE) { e.rb.remove(e.i); e.rb.release(e.row); for (const c of e.crew) this.people.remove(c.a); this.fx.stop(e.fire); this.fx.stop(e.col); this.map.delete(v); }
  dispose() { for (const [v, e] of this.map) this.kill(v, e); for (const b of [...this.rigs.values(), ...this.flat.values()]) b.dispose(); this.rigs.clear(); this.flat.clear(); this.fly.clear(); } }
void clamp;
