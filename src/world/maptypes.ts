/** What a map file declares. The same description builds the terrain offline and places objects in the game. */
import type { WaterLook } from './waves';
import { Rng, RAD, spline } from '../core/math';
import type { GroundLook } from '../engine/terrain';
import type { Look } from '../engine/gfx';
import type { Lamp } from './lamps';

export type P2 = [number, number];
export interface Placed { m: string; x: number; y: number; z: number; q: [number, number, number, number]; s: number; tint?: [number, number, number]; tag?: string; hp?: number }
export interface Sign { img: string; x: number; y: number; z: number; yaw: number; w: number; h: number; pitch?: number; flag?: boolean; lit?: boolean | number; both?: boolean }
export type { Lamp } from './lamps';
export type RoadKind = 'asphalt' | 'dirt' | 'concrete' | 'runway' | 'plaza' | 'stream';
export interface Road { pts: P2[]; w: number; kind: RoadKind; marks?: 'dash' | 'runway' | 'taxi' | 'lanes' | 'none'; blend?: number; /** Lies on the land as it is, without cuts and embankments. */ loose?: boolean; /** Steepest it may get, as rise over run. */ grade?: number; curb?: number; /** Color of the water in a stream. */ tint?: [number, number, number] }
export interface Zone { name: string; x: number; z: number; w: number; d: number; /** Cell size, when this zone needs finer steps than the rest of the map. */ cell?: number }
export interface Shaper {
  /** Levels a rectangle. Without `y` it settles at the average height. */
  flat(x: number, z: number, w: number, d: number, yaw?: number, blend?: number, y?: number): void;
  /** Raises (or lowers) a ridge along a line. */
  berm(pts: P2[], height: number, width: number): void; crater(x: number, z: number, r: number, depth?: number): void; noise(amp: number, scale: number, oct?: number, mask?: (x: number, z: number) => number): void;
  paint(ch: 0 | 1 | 2 | 3, x: number, z: number, r: number, k?: number): void; each(f: (x: number, z: number, h: number) => number): void; height(x: number, z: number): number;
}
export interface MapDef {
  /** A sea, a harbor or a canal: everything lower than this is under water. */ water?: WaterLook;
  id: string; name: string; /** Where the compass says you look when you look along -Z, in degrees. */ north?: number; size: number; n: number; m: number; seed: number; /** Another map's baked terrain and navigation, when only the look or the light differs. */ base?: string;
  /** Lamps burn, windows glow. The light map covers a square around x, z. */ /** Cell size of the walkable mesh. Small cells find their way through narrow doors and stairwells. */ cell?: number; night?: { x: number; z: number; size: number; k?: number; windows?: number; glow?: number; /** The lamps, too, go out when the power does. */ dim?: boolean; /** Height of the floor indoors, when a building stands on a terrace. */ floor?: number };
  /** Real elevation data to start from. */
  dem?: { lat: number; lon: number; km: number; scale?: number; /** Real metres per map metre. */ zoom?: number; /** Passes of blur against stair steps in the source. */ smooth?: number }; packs: string[]; look: Look; ground: GroundLook; roads: Road[]; shape(s: Shaper): void; /** The last word on the height of the land, after the roads were cut into it. */ trim?(x: number, z: number, h: number): number; place(p: Placer): void; zones: Zone[]; scatter?: { m: string; per: number; min?: number; s?: P2; slope?: number; ch?: number; avoid?: number; /** Where it grows at all. Things with a place of their own may stand in shallow water. */ where?: (x: number, z: number, h: number) => boolean }[];
  /** Splat weights from slope, noise and hollows. */
  splat?(x: number, z: number, slope: number, n1: number, n2: number, hollow: number, h: number): [number, number, number, number];
}
export interface PutOpts { dy?: number; s?: number; tint?: [number, number, number]; tag?: string; pitch?: number; roll?: number; y?: number; hp?: number }
export function quat(yaw: number, pitch = 0, roll = 0): [number, number, number, number] { const y = yaw * RAD / 2, p = pitch * RAD / 2, r = roll * RAD / 2, cy = Math.cos(y), sy = Math.sin(y), cp = Math.cos(p), sp = Math.sin(p), cr = Math.cos(r), sr = Math.sin(r); return [cy * sp * cr + sy * cp * sr, sy * cp * cr - cy * sp * sr, cy * cp * sr - sy * sp * cr, cy * cp * cr + sy * sp * sr]; }
export class Placer {
  items: Placed[] = []; signs: Sign[] = []; lights: Lamp[] = []; rng: Rng;
  constructor(public height: (x: number, z: number) => number, seed: number) { this.rng = new Rng(seed); }
  private way: Set<number> | null = null; roads: Road[] = [];
  /** Close to a road or track, where nothing may block the way. */
  onWay(x: number, z: number) { const K = (a: number, b: number) => Math.round(a / 5) * 4096 + Math.round(b / 5); if (!this.way) { this.way = new Set(); for (const r of this.roads) { const n = Math.ceil((r.w / 2 + 1.5) / 5); for (const [a, b] of spline(r.pts, 4)) for (let i = -n; i <= n; i++) for (let j = -n; j <= n; j++) this.way.add(K(a + i * 5, b + j * 5)); } } return this.way.has(K(x, z)); }
  put(m: string, x: number, z: number, yaw = 0, o: PutOpts = {}): Placed { const i: Placed = { m, x, y: o.y ?? this.height(x, z) + (o.dy ?? 0), z, q: quat(yaw, o.pitch, o.roll), s: o.s ?? 1, tint: o.tint, tag: o.tag, hp: o.hp }; this.items.push(i); return i; }
  /** Repeats a model along a line, facing across it. */
  line(m: string, a: P2, b: P2, step: number, o: PutOpts & { turn?: number; gap?: (t: number, x: number, z: number) => boolean } = {}) { const L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(L / step)), yaw = Math.atan2(-(b[1] - a[1]), b[0] - a[0]) / RAD + (o.turn ?? 0); for (let i = 0; i < n; i++) { const t = (i + .5) / n, x = a[0] + (b[0] - a[0]) * t, z = a[1] + (b[1] - a[1]) * t; if (o.gap?.(t, x, z)) continue; this.put(m, x, z, yaw, o); } }
  box(m: string, x: number, z: number, w: number, d: number, yaw: number, step: number, o: Parameters<Placer['line']>[4] = {}) { const c = Math.cos(yaw * RAD), s = Math.sin(yaw * RAD); const p = (u: number, v: number): P2 => [x + u * c + v * s, z - u * s + v * c]; const q = [p(-w / 2, -d / 2), p(w / 2, -d / 2), p(w / 2, d / 2), p(-w / 2, d / 2)]; for (let i = 0; i < 4; i++) this.line(m, q[i], q[(i + 1) % 4], step, o); }
  /** A light without a lamp: a lit doorway, a screen, a fire. */
  light(x: number, y: number, z: number, c: [number, number, number], r: number) { this.lights.push({ x, y, z, c, r }); }
  sign(img: string, x: number, y: number, z: number, yaw: number, w: number, h: number, o: Partial<Sign> = {}) { this.signs.push({ img, x, y, z, yaw, w, h, ...o }); }
  /** Offsets in an object's own frame, for furnishing buildings. */
  local(o: Placed, x: number, z: number): P2 { const [, qy, , qw] = o.q, a = 2 * Math.atan2(qy, qw), c = Math.cos(a), s = Math.sin(a); return [o.x + x * c + z * s, o.z - x * s + z * c]; }
  inside(o: Placed, m: string, x: number, z: number, yaw = 0, y = .04, p: PutOpts = {}) { const a = 2 * Math.atan2(o.q[1], o.q[3]) / RAD, [X, Z] = this.local(o, x, z); return this.put(m, X, Z, a + yaw, { ...p, y: o.y + y }); }
}
