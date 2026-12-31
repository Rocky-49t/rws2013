/** Draws a World: terrain, roads, signs and every placed object. */
import { Batch, Item } from '../engine/batch';
import { sunOf, type Gfx } from '../engine/gfx';
import { Q } from '../engine/quality';
import { model } from '../engine/models';
import { Terrain } from '../engine/terrain';
import * as THREE from 'three';
import { Water } from '../engine/water';
import { U, WHITE } from '../engine/uniforms';
import type { LampMap } from '../world/lamps';
import type { Obj, World } from '../world/world';
import { Roads } from './roads';
import { makeSigns, type Signs } from './signs';

const FAR: Record<string, number> = { scrub: .28, rock_s: .24, bush: .4, crate: .5, crate_l: .6, chair: .3, cone: .3, sandbags: .8, barrier: .7, fence: .8, wire: .6, lamp: .8, ammo: .4, case556: .3 };
const SMALL = new Set(['scrub', 'rock_s', 'cone', 'chair', 'case556']);
/** Puts the baked street light on the graphics chip. */
class LampView {
  private a: THREE.DataTexture; private b: THREE.DataTexture; private t = 0;
  constructor(private m: LampMap, private k: number) { const f = (d: Float32Array) => { const h = new Uint16Array(d.length); for (let i = 0; i < d.length; i++) if (d[i]) h[i] = THREE.DataUtils.toHalfFloat(Math.max(-60000, Math.min(60000, d[i]))); const t = new THREE.DataTexture(h, m.n, m.n, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; }; this.a = f(m.col); this.b = f(m.dir); m.dirty = false; U.uLampTex.value = this.a; U.uLampDir.value = this.b; U.uLampMap.value.set(m.x0, m.z0, 1 / m.size, k); }
  /** Lamps that broke disappear from the picture a few times a second at most. */
  step(dt: number) { this.t += dt; if (!this.m.dirty || this.t < .15) return; this.t = 0; this.m.dirty = false; const h = this.a.image.data as unknown as Uint16Array, d = this.m.col; for (let i = 0; i < d.length; i++) h[i] = d[i] ? THREE.DataUtils.toHalfFloat(d[i]) : 0; this.a.needsUpdate = true; }
  dispose() { this.a.dispose(); this.b.dispose(); U.uLampTex.value = U.uLampDir.value = WHITE; U.uLampMap.value.w = 0; void this.k; }
}
export class WorldView {
  private lamps: LampView | null = null;
  terrain: Terrain; roads: Roads; signs: Signs[] = []; batches = new Map<string, Batch>(); private items = new Map<Obj, { i: Item; b: Batch }>();
  water: Water | null = null;
  private constructor(private gfx: Gfx, public world: World) { this.terrain = new Terrain(gfx, world.hm, world.def.ground, sunOf(world.def.look)); this.roads = new Roads(gfx, world.hm, world.def.roads); if (world.def.water) this.water = new Water(gfx, world.def.water, world.hm, this.terrain.hg, this.terrain.hs); for (const o of world.objs) this.show(o); const N = world.def.night; if (world.lamps) this.lamps = new LampView(world.lamps, N?.k ?? 1); U.uNight.value.set(N?.windows ?? 0, N?.glow ?? 0, 0, 0); }
  private power = 1; step(dt: number) { this.lamps?.step(dt); const N = this.world.def.night; if (N) { for (let i = 0; i < 4; i++) { const q = this.world.lit[i], u = U.uLit.value[i]; if (q) u.set(q.x, q.z, q.r, u.w + Math.max(-dt * 1.4, Math.min(dt * 1.4, q.k - u.w))); else u.set(0, 0, 0, 0); } this.power += Math.max(-dt * .8, Math.min(dt * .8, this.world.power - this.power)); U.uNight.value.x = (N.windows ?? 0) * this.power; if (N.dim) { U.uLampMap.value.w = (N.k ?? 1) * this.power; U.uNight.value.z = 1 - this.power; } } }
  static async create(gfx: Gfx, w: World) { const l = await makeSigns(gfx, w.signs); const v = new WorldView(gfx, w); v.signs = l; return v; }
  batch(m: string) { let b = this.batches.get(m); if (!b) { b = new Batch(this.gfx, model(m)); const R = b.def.radius; b.far = (FAR[m] ?? 1) * (R > 14 ? .45 : 1); b.detail = Math.max(.24, Math.min(1, 5 / R)); /* On weak chips a heavy building becomes a simple one sooner. */ if (!Q.level) b.detail *= Math.max(.5, Math.min(1, 6000 * 3 / (b.def.lods[1]?.index?.count ?? 1))); if (SMALL.has(m)) b.shadowMin = .3; this.batches.set(m, b); } return b; }
  show(o: Obj) { this.drop(o); if (!o.alive) return; const p = o.p, b = this.batch(p.m), i = new Item(); i.at(p.x, p.y, p.z); i.s = p.s; [i.qx, i.qy, i.qz, i.qw] = p.q; if (p.tint) [i.r, i.g, i.b] = p.tint; i.a = o.burnt ? .12 : 1; b.add(i); this.items.set(o, { i, b }); }
  drop(o: Obj) { const e = this.items.get(o); if (e) { e.b.remove(e.i); this.items.delete(o); } }
  /** Call when an object was destroyed or replaced. */
  refresh(o: Obj, gone = false) { this.show(o); if (gone) for (const s of this.signs) s.hide(o.cx, o.cy, o.cz, o.r * .75 + .6); }
  dispose() { this.lamps?.dispose(); this.water?.dispose(); U.uNight.value.set(0, 0, 0, 0); U.uSpotPos.value.w = 0; this.terrain.dispose(); this.roads.dispose(); for (const s of this.signs) s.dispose(); for (const b of this.batches.values()) b.dispose(); this.batches.clear(); this.items.clear(); }
}
