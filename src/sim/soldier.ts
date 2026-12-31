/** A person: body, weapon, health and senses. The player and every AI soldier are the same thing underneath. */
import { clamp, damp, wrap } from '../core/math';
import type { GunDef, Team } from './defs';
import type { Sim } from './sim';
import type { Squad } from './squad';
import type { Vehicle } from './vehicle';

export class Gun {
  mag: number; spare: number; cool = 0; rl = 0; rlT = 1; burst = 0; bt = 0; mode = 0; att: string[] = [];
  constructor(public def: GunDef, spare = def.spare) { this.mag = def.mag; this.spare = spare; }
  get reloading() { return this.rl > 0; }
  reload(): boolean { if (this.rl > 0 || this.spare <= 0 || this.mag >= this.def.mag) return false; this.rl = this.rlT = this.def.rl[this.mag ? 0 : 1] * (this.att.includes('mag') ? .78 : 1); return true; }
  step(dt: number): boolean { this.cool = Math.max(0, this.cool - dt); this.bt += dt; if (this.bt > .28) this.burst = 0; if (this.rl > 0) { this.rl -= dt; if (this.rl <= 0) { this.rl = 0; const keep = this.mag > 0 && this.def.cls !== 'mg' && this.def.cls !== 'launcher' ? 0 : 0; const n = Math.min(this.def.mag - this.mag + keep, this.spare); this.mag += n; this.spare -= n; return true; } } return false; }
}
export type Anim = 'none' | 'throw' | 'cheer' | 'salute' | 'surrender' | 'wounded' | 'sit' | 'ground' | 'wave' | 'march' | 'point' | 'type' | 'talk' | 'melee' | 'dead' | 'revive' | 'drive' | 'carry' | 'desk' | 'row' | /** A book in the left hand. */ 'read' | 'write';
export type Mode = 'idle' | 'hold' | 'attack' | 'follow' | 'patrol' | 'retreat' | 'script';
export interface Order { mode: Mode; x: number; z: number; r: number; /** Stop hiding and go there. */ push?: boolean; pts?: [number, number][]; yaw?: number; at?: number }
export type Target = Soldier | Vehicle;
export interface Wound { by?: Soldier | Vehicle | null; team?: Team; x: number; y: number; z: number; dx: number; dy: number; dz: number; head?: boolean; kind: 'bullet' | 'heavy' | 'blast' | 'fall' | 'crush' | 'melee' | 'script'; from?: string }
export const EYE = [1.64, 1.12, .34], TOP = [1.80, 1.28, .46];

export class Soldier {
  readonly isV = false; /** When this person can spare ammunition again. */ shareT = 0; x = 0; y = 0; z = 0; vx = 0; vz = 0; vy = 0; yaw = 0; ay = 0; ap = 0; stance = 0; eye = 1.64; lean = 0; hp = 100; max = 100; alive = true; down = 0; removed = false; ground = true; air = 0;
  gun: Gun; alt: Gun | null = null; nades = 1; nadeKind = 'rgren'; supp = 0; flinch = 0; squad: Squad | null = null; name = ''; role = ''; mask = 0; tint: [number, number, number] = [1, 1, 1]; player = false; god = false; /** Cannot be killed by stray fire, only knocked down. */ vital = false; hidden = false; ghost = false; /** Nobody is there, but the other side is sure of it: drawn nowhere, hit by nothing, and more interesting than anybody real. How interesting: metres count for this much. */ bait = 0; seat: { v: Vehicle; i: number } | null = null;
  anim: Anim = 'none'; animT = 0; phase = 0; reach = 0; aimW = 0; hold = 1; noHit = 0; lastHit: Wound | null = null; firedT = 9; stepAcc = 0;
  /** Body size, and how fast the legs are. Children are smaller, grandmothers slower. */ size = 1; pace = 1;
  // brain
  ai = true; order: Order = { mode: 'idle', x: 0, z: 0, r: 4 }; tgt: Target | null = null; vis = false; seen = 99; lk = [0, 0, 0]; aware = 0; think = 0; cover = -1; path: number[] | null = null; pi = 0; pk: 'hide' | 'peek' = 'hide'; pkT = 0; boundT = 4; burstN = 0; pauseT = 0; onT = 0; ex = 0; ey = 0; run = 1; stuck = 0; /** Failed attempts to get somewhere. */ stuckN = 0; sx = 0; sz = 0; dodge = 0; nadeT = 8; barkT = 0; skill = 1; react = 0; noFire = false; relax = false; surr = false; /** Has not decided yet: friends of the player leave this one alone. */ calm = false; script: { x: number; z: number; run: number; done?: () => void } | null = null; reviveT: Soldier | null = null; blind = false; dist = 0; face: number | null = null;
  constructor(public id: number, public team: Team, public model: string, gun: GunDef) { this.gun = new Gun(gun); }
  get speed() { return Math.hypot(this.vx, this.vz); }
  get up() { return this.alive && this.down <= 0; }
  at(x: number, y: number, z: number, yaw = this.yaw) { this.x = this.sx = x; this.y = y; this.z = this.sz = z; this.yaw = this.ay = yaw; this.order.x = x; this.order.z = z; this.vx = this.vz = this.vy = 0; return this; }
  eyePos(o: number[] = [0, 0, 0]) { const s = this.lean * .42, c = Math.cos(this.ay), n = Math.sin(this.ay); o[0] = this.x + c * s; o[1] = this.y + this.eye - Math.abs(this.lean) * .10; o[2] = this.z - n * s; return o; }
  /** Where to aim: 0 head, 1 chest. */
  aim(o: number[], part = 1) { if (this.down > 0 || this.stance === 2) { o[0] = this.x; o[1] = this.y + .25; o[2] = this.z; return o; } this.eyePos(o); if (part) o[1] -= this.eye * .23; return o; }
  /** Body as three capsules: ax ay az bx by bz r, for head, torso and legs. */
  body(o: Float32Array) {
    const s = this.lean * .42, c = Math.cos(this.ay), n = Math.sin(this.ay), lx = c * s, lz = -n * s, x = this.x, y = this.y, z = this.z, e = this.eye, fx = -Math.sin(this.yaw), fz = -Math.cos(this.yaw);
    if (this.stance === 2 || this.down > 0) { o.set([x + fx * .72, y + .26, z + fz * .72, x + fx * .80, y + .28, z + fz * .80, .13, x + fx * .55, y + .20, z + fz * .55, x - fx * .05, y + .18, z - fz * .05, .20, x - fx * .1, y + .13, z - fz * .1, x - fx * .85, y + .10, z - fz * .85, .14]); return o; }
    const h = e + .04; o.set([x + lx, y + h, z + lz, x + lx, y + h + .05, z + lz, .125, x + lx * .9, y + h - .24, z + lz * .9, x + lx * .2, y + h * .58, z + lz * .2, .205, x, y + h * .52, z, x, y + .12, z, .16]); return o;
  }
  /** Moves with collision against the world. `wx, wz` is the wanted velocity. */
  move(sim: Sim, wx: number, wz: number, dt: number, acc = 11, cheap = false) {
    const k = this.ground ? 1 - Math.exp(-acc * dt) : 1 - Math.exp(-1.4 * dt); this.vx += (wx - this.vx) * k; this.vz += (wz - this.vz) * k; const w = sim.world.solids, hm = sim.world.hm, x0 = this.x, z0 = this.z; this.x += this.vx * dt; this.z += this.vz * dt;
    if (!cheap) { const ox = this.x, oz = this.z; const top = this.stance === 2 ? .5 : this.stance === 1 ? 1.15 : 1.66; if (w.push(this, this.stance === 2 ? .32 : .34, /* anything lower than a step is walked over, the same as on the navigation maps */ this.stance === 2 ? .52 : .78, Math.max(.56, top - .3), this.seat?.v ?? null)) { const px = this.x - ox, pz = this.z - oz, L = Math.hypot(px, pz); if (L > 1e-5) { const nx = px / L, nz = pz / L, d = this.vx * nx + this.vz * nz; if (d < 0) { this.vx -= d * nx; this.vz -= d * nz; } } } }
    // Ground too steep to step up is a wall: without this somebody running or falling into a cliff ends up behind it, and under the world.
    if (hm.height(this.x, this.z) > this.y + .5) { const gx = hm.height(x0 + .5, z0) - hm.height(x0 - .5, z0), gz = hm.height(x0, z0 + .5) - hm.height(x0, z0 - .5), L = Math.hypot(gx, gz); if (L > .01) { const d = Math.max(0, (this.vx * gx + this.vz * gz) / L); this.vx -= d * gx / L; this.vz -= d * gz / L; } this.x = x0; this.z = z0; const h = hm.height(x0, z0); if (h > this.y + .5) { this.y = h; this.vy = 0; } }
    let f = w.floor(this.x, this.z, this.y + .55, 1.6); if (!cheap) { const r = .2; for (const [a, b] of [[r, 0], [-r, 0], [0, r], [0, -r]]) { const g = w.floor(this.x + a, this.z + b, this.y + .55, 1.2); if (g > f && g < this.y + .5) f = g; } }
    if (this.ground && this.vy <= 0 && f > this.y - .5) { this.y = f > this.y ? damp(this.y, f, 18, dt) : Math.max(f, this.y - 6 * dt); this.vy = 0; this.air = 0; } else { this.ground = false; this.air += dt; this.vy -= 13.5 * dt; this.y += this.vy * dt; if (this.y <= f) { const n = f - hm.height(this.x, this.z) < .05 ? hm.normal(this.x, this.z)[1] : 1, v = this.vy * n; /* down a slope is not down a well */ this.y = f; this.vy = 0; this.ground = true; this.air = 0; if (v < -9.5) sim.wound(this, (-v - 9.5) * 13, { x: this.x, y: this.y, z: this.z, dx: 0, dy: -1, dz: 0, kind: 'fall' }); if (v < -3) sim.emit({ t: 'land', s: this, v: -v }); } }
    const L = sim.world.hm.size / 2 - 4; this.x = clamp(this.x, -L, L); this.z = clamp(this.z, -L, L);
  }
  tick(dt: number) { this.eye = damp(this.eye, EYE[this.stance], this.stance === 2 || this.eye < .7 ? 5.5 : 9, dt); this.flinch = Math.max(0, this.flinch - dt * 3); this.firedT += dt; this.noHit = Math.max(0, this.noHit - dt); this.animT += dt; const sp = this.speed; this.phase += dt * (sp < .1 ? 0 : sp < 2.2 ? sp * .62 + .35 : sp * .36 + .9); }
  /** Turns the head and weapon toward a direction at a limited rate; returns the remaining angle. */
  look(yaw: number, pitch: number, rate: number, dt: number) { const d = wrap(yaw - this.ay), m = rate * dt; this.ay = wrap(this.ay + clamp(d, -m, m)); this.ap += clamp(pitch - this.ap, -m, m); return Math.hypot(wrap(yaw - this.ay), pitch - this.ap); }
}
