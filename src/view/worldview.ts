/** Draws a World: terrain, roads, signs and every placed object. */
import { Batch, Item } from '../engine/batch';
import type { Gfx } from '../engine/gfx';
import { model } from '../engine/models';
import { Terrain } from '../engine/terrain';
import { U } from '../engine/uniforms';
import type { Obj, World } from '../world/world';
import { Roads } from './roads';
import { loadSigns, Signs } from './signs';

const FAR: Record<string, number> = { scrub: .28, rock_s: .24, bush: .4, crate: .5, crate_l: .6, chair: .3, cone: .3, sandbags: .8, barrier: .7, fence: .8, wire: .6, lamp: .8, ammo: .4, case556: .3 };
const SMALL = new Set(['scrub', 'rock_s', 'cone', 'chair', 'case556']);
export class WorldView {
  terrain: Terrain; roads: Roads; signs!: Signs; batches = new Map<string, Batch>(); private items = new Map<Obj, { i: Item; b: Batch }>();
  private constructor(private gfx: Gfx, public world: World) { this.terrain = new Terrain(gfx, world.hm, world.def.ground, U.uSunDir.value.toArray()); this.roads = new Roads(gfx, world.hm, world.def.roads); for (const o of world.objs) this.show(o); }
  static async create(gfx: Gfx, w: World) { const tex = await loadSigns(); const v = new WorldView(gfx, w); v.signs = new Signs(gfx, w.signs, tex); return v; }
  batch(m: string) { let b = this.batches.get(m); if (!b) { b = new Batch(this.gfx, model(m)); const R = b.def.radius; b.far = (FAR[m] ?? 1) * (R > 14 ? .45 : 1); b.detail = Math.max(.24, Math.min(1, 5 / R)); if (SMALL.has(m)) b.shadowMin = .3; this.batches.set(m, b); } return b; }
  show(o: Obj) { this.drop(o); if (!o.alive) return; const p = o.p, b = this.batch(p.m), i = new Item(); i.at(p.x, p.y, p.z); i.s = p.s; [i.qx, i.qy, i.qz, i.qw] = p.q; if (p.tint) [i.r, i.g, i.b] = p.tint; i.a = o.burnt ? .12 : 1; b.add(i); this.items.set(o, { i, b }); }
  drop(o: Obj) { const e = this.items.get(o); if (e) { e.b.remove(e.i); this.items.delete(o); } }
  /** Call when an object was destroyed or replaced. */
  refresh(o: Obj, gone = false) { this.show(o); if (gone) this.signs.hide(o.cx, o.cy, o.cz, o.r * .75 + .6); }
  dispose() { this.terrain.dispose(); this.roads.dispose(); this.signs.dispose(); for (const b of this.batches.values()) b.dispose(); this.batches.clear(); this.items.clear(); }
}
