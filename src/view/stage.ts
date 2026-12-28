/** Everything you see during a mission: listens to the simulation and drives the renderer. */
import { clamp, damp, hexRgb, rnd } from '../core/math';
import type { Gfx, Look } from '../engine/gfx';
import { Batch, Item } from '../engine/batch';
import { model } from '../engine/models';
import type { Ev, Sim } from '../sim/sim';
import type { Shot } from '../sim/shots';
import { Mt } from '../world/solids';
import { U } from '../engine/uniforms';
import { Fx } from './fx';
import { Machines } from './machines';
import { People } from './people';
import { ViewModel } from './viewmodel';
import { WorldView } from './worldview';

export interface Cine { x: number; y: number; z: number; tx: number; ty: number; tz: number; fov: number; roll?: number }
export class Stage {
  people: People; machines: Machines; fx: Fx; vm: ViewModel; world!: WorldView; cine: Cine | null = null; shakeK = 1; flashK = 1; private off: () => void; private nades = new Map<Shot, { b: Batch; i: Item }>(); private crates = new Map<object, { b: Batch; i: Item }>(); private t = 0; look: Look; private sm = 0; nv = 0; dmg = 0; casings = true;
  private constructor(public gfx: Gfx, public sim: Sim) {
    this.look = sim.world.def.look; this.fx = new Fx(gfx, m => this.world.batch(m), () => sim.world.solids, (m, x, y, z) => { if (m === 'case556' && Math.random() < .5) sim.emit({ t: 'sound', n: 'casing', x, y, z, v: .5 }); }); this.people = new People(gfx, () => sim.world.solids); this.machines = new Machines(gfx, this.people, this.fx); this.vm = new ViewModel(gfx); this.people.onBlood = (x, y, z) => this.fx.splat(x, y + .02, z, 0, 1, 0, rnd(.7, 1.2)); this.off = sim.on(e => this.on(e));
  }
  static async create(gfx: Gfx, sim: Sim) { const s = new Stage(gfx, sim); const [w] = await Promise.all([WorldView.create(gfx, sim.world), s.fx.load(), gfx.loadSky(sim.world.def.look.sky)]); s.world = w; gfx.setLook(sim.world.def.look); return s; }
  private on(e: Ev) {
    const fx = this.fx, sim = this.sim, p = sim.player; switch (e.t) {
      case 'shot': { let { x, y, z } = e; const o: [number, number, number] = [x, y, z]; if (e.own && !e.v) { this.vm.kick(p!.gun.def.kick); if (p!.gun.def.scope && p!.ads > .8) { o[1] -= .05; } else this.vm.muzzle(p!, o); if (p!.gun.def.cls !== 'launcher' && this.casings) { const c = this.vm.eject(p!); if (c) fx.debris.add('case556', c.p[0], c.p[1], c.p[2], c.v[0] * rnd(1.6, 2.6) + p!.s.vx, c.v[1] * 2 + rnd(.6, 1.4), c.v[2] * rnd(1.6, 2.6) + p!.s.vz, p!.gun.def.cls === 'pistol' ? .5 : .66, 2.5); } } else if (e.s) this.people.muzzle(e.s, o); [x, y, z] = o; if (e.snd !== 'm9') fx.muzzle(x, y, z, e.dx, e.dy, e.dz, e.k * (e.own && !e.v ? this.flashK * (.8 - .5 * p!.ads) : 1), e.supp, e.own && !e.v, e.own && !!e.v); if (e.snd === 'launcher') fx.backblast(x - e.dx * 1.6, y - e.dy * 1.6, z - e.dz * 1.6, -e.dx, -e.dy, -e.dz); break; }
      case 'impact': fx.impact(e.h, e.dx, e.dy, e.dz, e.k); break; case 'flesh': fx.hitFlesh(e.x, e.y, e.z, e.dx, e.dy, e.dz, e.big || e.head); break;
      case 'boom': fx.explode(e.x, e.y, e.z, e.r, { fire: e.fire, ground: e.ground, mat: e.mat, air: e.air }); break; case 'show': this.world.refresh(e.o, e.signs); break; case 'break': { const o = e.o, d = o.def, was = e.was, m = model(was); this.world.refresh(o, true); fx.breakUp('chunk_a', Math.min(16, 4 + m.radius * 3), o.cx, o.cy, o.cz, Math.min(5, m.radius), e.power, sim.world.solids.mat[o.solids[0] ?? 0] ?? Mt.wood); void d; if (o.burnt) { fx.fire(o.cx, o.cy, o.cz, clamp(m.radius * .4, .5, 2), 40); fx.column(o.cx, o.cy + m.radius * .5, o.cz, clamp(m.radius * .35, .6, 2.4), 120); } break; }
      case 'die': this.people.die(e.s, e.w); break; case 'gone': this.people.gone(e.s); break; case 'vdie': this.machines.die(e.v, e.pop); break; case 'dust': fx.trackDust(e.x, e.y, e.z, e.vx, e.vz, e.s); break; case 'splash': fx.splash(e.x, e.y, e.z, e.k); break; case 'slam': for (let i = 0; i < 14; i++) { const s = i & 1 ? 1 : -1, c = Math.cos(e.v.yaw), S = Math.sin(e.v.yaw); fx.bow(e.v.x + c * s * e.v.half[0], sim.water, e.v.z - S * s * e.v.half[0], e.v.vx * .5 + c * s * rnd(2, 6), e.v.vz * .5 - S * s * rnd(2, 6), 1 + e.k * .2); } if (e.v === p?.v) fx.shake = Math.max(fx.shake, Math.min(.7, e.k * .14)); break; case 'thud': for (const i of [-1, 1]) for (let k = -2; k < 3; k++) { const v = e.v, c = Math.cos(v.yaw), S = Math.sin(v.yaw), o = v.half[0] * i, l = k * v.half[2] * .45; fx.trackDust(v.x + c * o - S * l, v.y, v.z - S * o - c * l, v.vx * .4 + c * i * 5, v.vz * .4 - S * i * 5, 1.6); if (k & 1) fx.streaks.spark(v.x + c * o - S * l, v.y + .2, v.z - S * o - c * l, v.vx * .6 + rnd(-3, 3), rnd(1, 4), v.vz * .6 + rnd(-3, 3), .5); } if (e.v === p?.v) fx.shake = Math.max(fx.shake, Math.min(.9, e.k * .13)); break; case 'flare': this.flT.push({ v: e.v, n: 5, t: 0 }); break; case 'crash': for (let i = 0; i < 6; i++) fx.streaks.spark(e.x + rnd(-1, 1), e.y, e.z + rnd(-1, 1), rnd(-4, 4), rnd(1, 5), rnd(-4, 4), .5); break;
    }
  }
  update(dt: number) {
    const sim = this.sim, p = sim.player, g = this.gfx, cam = g.cam, fx = this.fx; this.t += dt; const c = this.cine, k = p?.cam; let x = 0, y = 0, z = 0; if (c) { x = c.x; y = c.y; z = c.z; cam.position.set(x, y, z); cam.lookAt(c.tx, c.ty, c.tz); if (c.roll) cam.rotateZ(c.roll); this.fov(c.fov); } else if (k) { x = k.x; y = k.y; z = k.z; cam.position.set(x, y, z); cam.rotation.set(k.pitch, k.yaw, k.roll, 'YXZ'); this.fov(k.fov); }
    const sh = (fx.shake * .016 + (c ? 0 : (p?.shake ?? 0) ** 2 * .011) + (!c && p?.v && p.v.speed > 2 ? .0008 * Math.min(12, p.v.speed) * .4 : 0)) * this.shakeK; if (sh > 1e-5) { const t = this.t * 31; cam.rotateX((Math.sin(t * 1.1) + Math.sin(t * 2.3 + 1)) * sh * .5); cam.rotateY((Math.sin(t * .9 + 2) + Math.sin(t * 1.9)) * sh * .5); cam.rotateZ(Math.sin(t * 1.3 + 4) * sh * .4); } cam.updateMatrixWorld();
    this.people.update(sim, dt, x, y, z); this.machines.hide = !c && p?.v && (p.vcam === 1 || p.ads > .5) && (p.v.def.small || !['car', 'truck', 'heli', 'boat'].includes(p.v.def.type)) ? p.v : null; this.machines.hideCrew = !c && p?.v && (p.vcam === 1 || p.ads > .5) ? p.v : null; this.machines.update(sim, dt, x, y, z);
    if (p && !c) { this.vm.show = !p.s.hidden; this.vm.update(p, dt, p.cam.fov); g.viewFov = this.vm.fov; } else if (p) { this.vm.show = false; this.vm.update(p, dt, 60); this.vm.show = true; }
    fx.streaks.begin(); this.flight(dt); fx.streaks.step(dt); fx.streaks.end(); this.sm += dt; if (this.sm > .11) { this.sm = 0; for (const s of sim.smokes) if (s.t < 19) { fx.smokePuff(s.x + rnd(-1, 1), s.y + .5, s.z + rnd(-1, 1), Math.max(2, s.r)); if (s.t > 1 && Math.random() < .5) fx.smokePuff(s.x + rnd(-4, 4), s.y + rnd(.5, 2.5), s.z + rnd(-4, 4), 5); } }
    for (const q of sim.support.crates) if (!q.prop && !this.crates.has(q)) { const b = this.world.batch('ammo'), i = b.add(new Item().at(q.x, q.y, q.z)); this.crates.set(q, { b, i }); }
    this.world.step(dt); this.sea(dt, x, y, z); this.torch(c ? null : p ?? null); fx.step(dt); const f = g.fx; if (p) { const low = p.dead ? 1 : p.s.down > 0 ? .75 : clamp((38 - p.s.hp) / 38, 0, 1) * .6; this.dmg = damp(this.dmg, low + clamp(.5 - p.hurtT, 0, .5) * .7, 9, dt); f.damage = c ? 0 : this.dmg; f.supp = c ? 0 : damp(f.supp, clamp(p.s.supp, 0, 1) * .8, 6, dt); f.scope = !c && !p.v && p.gun.def.scope && p.ads > .82 && !p.binoc ? 1 : 0; }
  }
  under = false; private flT: { v: { x: number; y: number; z: number; vx: number; vy: number; vz: number; yaw: number }; n: number; t: number }[] = [];
  /** Waves, wakes and what it looks like below them. */
  private sea(dt: number, x: number, y: number, z: number) {
    for (const f of this.flT) { f.t -= dt; if (f.t <= 0 && f.n-- > 0) { f.t = .16; for (const s of [-1, 1]) this.fx.flare(f.v.x, f.v.y + .6, f.v.z, f.v.vx * .5 + Math.cos(f.v.yaw) * s * 9, f.v.vy * .4 - 2, f.v.vz * .5 - Math.sin(f.v.yaw) * s * 9); } } this.flT = this.flT.filter(f => f.n > 0);
    const W = this.world.water, sim = this.sim, g = this.gfx; if (!W) return; W.step(sim.time, x, z); for (const v of sim.vehicles) if (v.def.type === 'boat' && v.alive && v.speed > 1.5) { const f = Math.min(1, v.speed / 11); W.mark(v, v.x + Math.sin(v.yaw) * v.half[2] * .75, v.z + Math.cos(v.yaw) * v.half[2] * .75, v.yaw, v.half[0] * .9, f); } const p = sim.player; if (p && p.swim === 1 && p.s.speed > .8) W.mark(p, p.s.x, p.s.z, p.s.ay, .28, .45); for (const f of sim.flyers) if (f.tag === 'ship') W.mark(f, f.x + Math.sin(f.yaw) * 60, f.z + Math.cos(f.yaw) * 60, f.yaw, 8, .8);
    const u = y < sim.water + sim.wave(x, z) - .02; if (u !== this.under) { this.under = u; if (u) { const c = W.look, h = hexRgb(c.deep), s = hexRgb(c.shallow); U.uFogCol.value.set((h[0] + s[0]) * .5, (h[1] + s[1]) * .5, (h[2] + s[2]) * .5).multiplyScalar(this.look.exposure && this.look.exposure < .5 ? .12 : .9); U.uFogSun.value.copy(U.uFogCol.value).multiplyScalar(1.5); U.uFog.value.set(.11, 0, 0, 1); } else g.setLook(this.look); sim.emit({ t: 'sound', n: 'splash_s', x, y, z, v: 0 }); }
  }
  /** Is the camera under water? */ get submerged() { return this.under; }
  /** The flashlight on the player's weapon, or the lights of the car. */
  private torch(p: Sim['player']) {
    const S = U.uSpotPos.value, D = U.uSpotDir.value, C = U.uSpotCol.value; const v = p?.v; if (!p || !p.torch || p.dead) { S.w = 0; return; } if (v) { const c = Math.cos(v.yaw), s = Math.sin(v.yaw), f = v.half[2]; S.set(v.x - s * f, v.y + 1.1, v.z - c * f, 75); D.set(-s, -.09, -c, .80); C.set(150, 138, 112); return; }
    const c = p.cam, cp = Math.cos(c.pitch - .03); S.set(c.x + Math.cos(c.yaw) * .14, c.y - .12, c.z - Math.sin(c.yaw) * .14, 34); D.set(-Math.sin(c.yaw) * cp, Math.sin(c.pitch - .03), -Math.cos(c.yaw) * cp, .90); const gd = p.torchD = damp(p.torchD, p.aimWall(), 9, 1 / 60), k = clamp((gd - .3) / 4.2, .10, 1); C.set(60 * k, 58 * k, 52 * k);
  }
  private fov(f: number) { const c = this.gfx.cam; if (Math.abs(c.fov - f) > .01) { c.fov = f; c.updateProjectionMatrix(); } }
  /** Tracers, rockets, shells and grenades. */
  private flight(dt: number) {
    const fx = this.fx, s = fx.streaks, p = this.sim.player; for (const q of this.sim.shots.l) {
      if (q.nade) { let e = this.nades.get(q); if (!e) { const b = this.world.batch(q.nade.model); this.nades.set(q, e = { b, i: b.add(new Item()) }); } const i = e.i, a = q.t * 9; i.at(q.x, q.y, q.z); i.qx = Math.sin(a) * (q.rest ? 0 : 1); i.qw = Math.cos(a); if (q.rest) { i.qx = .7; i.qw = .7; } e.b.touch(i); continue; } const v = Math.hypot(q.vx, q.vy, q.vz) || 1, red = q.team !== 'rir', own = q.by && q.by === p?.s;
      if (q.kind === 'rocket' || q.kind === 'missile') { q.rest += v * dt; let n = 0; while (q.rest > 1.1 && n++ < 8) { q.rest -= 1.1; const b = q.rest / v; fx.trail(q.x - q.vx * b, q.y - q.vy * b, q.z - q.vz * b, 1.1); } s.line(q.x, q.y, q.z, q.x - q.vx / v * 1.6, q.y - q.vy / v * 1.6, q.z - q.vz / v * 1.6, .10, 40, 22, 8, 0); continue; } if (q.kind === 'shell' || q.kind === 'bomb') { s.line(q.x, q.y, q.z, q.x, q.y + 3, q.z, .06, .3, .28, .25, 0); continue; } if (!q.tracer) continue;
      const big = q.tracer, L = Math.min(q.dist + 1, big === 1 ? 9 : big === 2 ? 14 : 24), w = big === 1 ? .016 : big === 2 ? .045 : .09, k = big === 3 ? 34 : big === 2 ? 26 : 17; let ox = 0, oy = 0, oz = 0; if (own) { const m: [number, number, number] = [0, 0, 0]; this.vm.muzzle(p!, m); const f = Math.exp(-q.dist / 26); ox = (m[0] - q.ox) * f; oy = (m[1] - q.oy) * f; oz = (m[2] - q.oz) * f; } if (q.dist < 1.5) continue; s.line(q.x + ox, q.y + oy, q.z + oz, q.x - q.vx / v * L + ox, q.y - q.vy / v * L + oy, q.z - q.vz / v * L + oz, w, red ? k : k * .18, red ? k * .34 : k, red ? k * .12 : k * .25, 0);
    } if (this.nades.size) for (const [q, e] of this.nades) if (!q.on || !this.sim.shots.l.includes(q)) { e.b.remove(e.i); this.nades.delete(q); }
  }
  dispose() { this.off(); this.people.dispose(); this.machines.dispose(); this.vm.dispose(); this.fx.clear(); this.world.dispose(); this.fx.dispose(); }
}
