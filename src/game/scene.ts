/** People and effects placed by mission scripts. Pure data, so scripts also run without graphics; the view copies it to the screen. */
import type { Look } from '../engine/gfx';
import { clamp, wrap, yawOf } from '../core/math';
import type { Anim } from '../sim/soldier';
export class Act {
  x = 0; y = 0; z = 0; yaw = 0; s = 1; tint: [number, number, number] = [1, 1, 1]; mask = 1; anim: Anim = 'none'; show = true; look: (() => [number, number, number]) | null = null; speed = 0; relax = 1; aim = 0; eye = 1.64; gone = false; private path: [number, number][] = []; private then: (() => void) | null = null; /** Rides on something that moves. */ on: { x: number; y: number; z: number; yaw: number } | null = null; ox = 0; oy = 0; oz = 0; oyaw = 0; turnTo: number | null = null; /** Rowers: where they are in the stroke, and on which side. */ stroke = 0; side = 1; /** Height of the floor, for people who walk indoors. */ floor: number | null = null;
  constructor(public model: string, public gun = '') { }
  at(x: number, y: number, z: number, yaw = this.yaw) { this.x = x; this.y = y; this.z = z; this.yaw = yaw; return this; }
  walk(pts: [number, number][], speed: number, then?: () => void) { this.path = [...pts]; this.speed = speed; this.then = then ?? null; return this; }
  ride(o: { x: number; y: number; z: number; yaw: number }, x: number, y: number, z: number, yaw = 0) { this.on = o; this.ox = x; this.oy = y; this.oz = z; this.oyaw = yaw; return this; }
  step(dt: number, h: (x: number, z: number) => number) {
    if (this.on) { const o = this.on, c = Math.cos(o.yaw), s = Math.sin(o.yaw); this.x = o.x + this.ox * c + this.oz * s; this.z = o.z - this.ox * s + this.oz * c; this.y = o.y + this.oy; this.yaw = o.yaw + this.oyaw; return; } if (this.turnTo !== null) { const e = wrap(this.turnTo - this.yaw); this.yaw = wrap(this.yaw + clamp(e, -dt * 3, dt * 3)); if (Math.abs(e) < .02) this.turnTo = null; }
    const p = this.path[0]; if (!p) return; const dx = p[0] - this.x, dz = p[1] - this.z, d = Math.hypot(dx, dz), m = this.speed * dt; if (d <= m + .05) { this.path.shift(); if (!this.path.length) { this.speed = 0; const t = this.then; this.then = null; t?.(); } return; } this.x += dx / d * m; this.z += dz / d * m; this.y = this.floor ?? h(this.x, this.z); this.yaw = wrap(this.yaw + clamp(wrap(yawOf(dx, dz) - this.yaw), -dt * 5, dt * 5));
  }
}
export interface CrowdSpot { x: number; y: number; z: number; yaw: number; pose: number; tint?: [number, number, number]; mask?: number; s?: number }
export interface CrowdPose { anim?: Anim; speed?: number; aimPitch?: number; aimYaw?: number }
/** Many people who share a few movements. */
export class Mob { vx = 0; vz = 0; gone = false; paused = false; dx = 0; dz = 0; dirty = false; constructor(public model: string, public gun: string, public poses: CrowdPose[], public men: CrowdSpot[], /** Sound of each step. */ public step = '') { } pose(k: number, p: CrowdPose) { Object.assign(this.poses[k], p); this.dirty = true; } }
export interface Spray { x: number; y: number; z: number; r: number; rate: number; kind: 'confetti' | 'fire' | 'smoke' | 'column' | /** Water from a pump, thrown at `to`. */ 'jet' | /** Fog that lies on the water, or dust with a `tint`. */ 'mist'; to?: [number, number, number]; tint?: [number, number, number]; a?: number; s: number; t: number; on: boolean; id?: number }
/** A flag that can be raised, lowered or taken away. */
export interface Flag { img: string; x: number; y: number; z: number; yaw: number; w: number; h: number; to: number; gone: boolean; /** Paper on a wall: it doesn't wave. */ still?: boolean; lit?: boolean; pitch?: number }
/** Any model a script moves by hand: a ball, a parachute, a hatch, a crate on a rope. */
export class Thing { pitch = 0; roll = 0; s = 1; tint: [number, number, number] = [1, 1, 1]; show = true; gone = false; vx = 0; vy = 0; vz = 0; /** Moves it every step. */ run: ((dt: number, t: Thing) => void) | null = null; constructor(public model: string, public x: number, public y: number, public z: number, public yaw = 0) { } }
/** A searchlight: a visible cone of light and the bright patch at its end. */
export class Beam { on = true; gone = false; k = 1; constructor(public x: number, public y: number, public z: number, public tx: number, public ty: number, public tz: number, /** Radius of the patch. */ public r = 7) { } }
/** A burning oil well, or a pool that caught fire. `h` is the height of the flame in metres; `smoke` scales the plume, 0 is none. */
export class Blaze { on = true; k = 1; seed = Math.random(); smoke = 1; glow = 1; /** Starts small and grows. */ t0 = false; constructor(public x: number, public y: number, public z: number, public h = 46) { } }
/** One nuclear weapon. Time runs from the first light; the wave leaves the ground zero at `speed`. */
export class Nuke { t = 0; paused = false; /** Size, for one that is much further away than the map is wide. */ s = 1; /** How bright. */ k = 1; /** Too far away for its wall of dust to be drawn. */ far = false; constructor(public x: number, public y: number, public z: number, public speed = 270) { } /** Distance the wave has covered. */ get front() { return this.t * this.speed; } }
/** A lamp that only the script knows about: a television in a dark room, or a little light on a face. */
export class Glow { on = true; gone = false; constructor(public at: () => [number, number, number], public col: [number, number, number], /** How far it reaches. */ public r: number) { } }
export class Scene {
  /** The light of another hour: what the map's look changes to. The sky stays the same. */ look: Partial<Look> | null = null;
  /** Dust in the air, 0 to 1, and how fast it follows. */ storm = 0; stormK = .4; /** What drifts past the camera. */ air: { kind: 'ash' | 'sand' | 'snow' | 'rain' | 'oil'; k: number } | null = null; /** Specks on the picture, near radiation. */ rad = 0; nuke: Nuke | null = null; /** White light on the eye; fades by itself. */ flash = 0; /** Shaking that lasts. */ quake = 0; /** Direction and strength of the wind. */ wind: [number, number] = [1.2, .5];
  acts: Act[] = []; mobs: Mob[] = []; sprays: Spray[] = []; flags: Flag[] = []; things: Thing[] = []; beams: Beam[] = []; blazes: Blaze[] = []; glows: Glow[] = []; constructor(private h: (x: number, z: number) => number) { }
  act(model: string, x: number, z: number, yaw = 0, o: Partial<Pick<Act, 'gun' | 'mask' | 'tint' | 'anim' | 's' | 'relax'>> & { y?: number } = {}) { const a = new Act(model, o.gun ?? ''); a.at(x, o.y ?? this.h(x, z), z, yaw); if (o.mask !== undefined) a.mask = o.mask; if (o.tint) a.tint = o.tint; if (o.anim) a.anim = o.anim; if (o.s) a.s = o.s; if (o.relax !== undefined) a.relax = o.relax; this.acts.push(a); return a; }
  thing(model: string, x: number, y: number, z: number, yaw = 0, o: Partial<Pick<Thing, 'pitch' | 'roll' | 's' | 'tint' | 'run' | 'show'>> = {}) { const t = Object.assign(new Thing(model, x, y, z, yaw), o); this.things.push(t); return t; }
  beam(x: number, y: number, z: number, tx: number, ty: number, tz: number, r = 7) { const b = new Beam(x, y, z, tx, ty, tz, r); this.beams.push(b); return b; }
  blaze(x: number, y: number, z: number, h = 46, o: Partial<Pick<Blaze, 'k' | 'seed' | 'smoke' | 'glow' | 't0' | 'on'>> = {}) { const b = Object.assign(new Blaze(x, y, z, h), o); this.blazes.push(b); return b; }
  glow(at: [number, number, number] | (() => [number, number, number]), col: [number, number, number], r = 6) { const g = new Glow(typeof at === 'function' ? at : () => at, col, r); this.glows.push(g); return g; }
  mob(model: string, gun: string, poses: CrowdPose[], men: CrowdSpot[], step = '') { const m = new Mob(model, gun, poses, men, step); this.mobs.push(m); return m; }
  spray(kind: Spray['kind'], x: number, y: number, z: number, o: Partial<Spray> = {}) { const s: Spray = { x, y, z, kind, r: 20, rate: 30, s: 1, t: 1e9, on: true, ...o }; this.sprays.push(s); return s; }
  flag(img: string, x: number, y: number, z: number, yaw = 200, w = 3.6, h = 2.2) { const f: Flag = { img, x, y, z, yaw, w, h, to: y, gone: false }; this.flags.push(f); return f; }
  step(dt: number) { if (this.nuke && !this.nuke.paused) this.nuke.t += dt; this.flash = Math.max(0, this.flash - dt * (this.flash > .5 ? .55 : .38)); for (const f of this.flags) f.y += clamp(f.to - f.y, -dt * 1.6, dt * 1.6); this.flags = this.flags.filter(f => !f.gone); for (const a of this.acts) a.step(dt, this.h); for (const t of this.things) t.run?.(dt, t); this.things = this.things.filter(t => !t.gone); this.beams = this.beams.filter(t => !t.gone); this.glows = this.glows.filter(t => !t.gone); for (const m of this.mobs) if (!m.paused) { m.dx += m.vx * dt; m.dz += m.vz * dt; } for (const s of this.sprays) if ((s.t -= dt) <= 0) s.on = false; this.acts = this.acts.filter(a => !a.gone); this.mobs = this.mobs.filter(a => !a.gone); this.sprays = this.sprays.filter(a => a.on); }
  clear() { this.nuke = null; this.storm = this.rad = this.flash = this.quake = 0; this.air = null; for (const a of this.acts) a.gone = true; for (const m of this.mobs) m.gone = true; for (const s of this.sprays) s.on = false; for (const f of this.flags) f.gone = true; for (const t of this.things) t.gone = true; for (const b of this.beams) b.gone = true; this.blazes = []; this.glows = []; }
}
