/** Turns a map description into objects and collision boxes. Used by the game, the baker and the tests alike. */
import { noise2, Rng } from '../core/math';
import { model } from '../engine/models';
import type { HeightMap } from './height';
import { Placer, type MapDef, type Placed } from './maptypes';
import { FLAGS_DEFAULT, propOf } from './props';
import { quatToMat, type Solids } from './solids';

export function expand(def: MapDef, hm: HeightMap) {
  const p = new Placer((x, z) => hm.height(x, z), def.seed); p.roads = def.roads; def.place(p); const fixed = p.items.slice();
  // natural clutter, kept off roads and away from placed objects
  const occ = new Map<number, Placed[]>(), C = 24, K = (x: number, z: number) => (Math.floor(x / C) + 512) * 1024 + Math.floor(z / C) + 512; for (const i of fixed) { const r = Math.min(40, model(i.m).radius * i.s); for (let a = -Math.ceil(r / C); a <= Math.ceil(r / C); a++) for (let b = -Math.ceil(r / C); b <= Math.ceil(r / C); b++) { const k = K(i.x + a * C, i.z + b * C); (occ.get(k) ?? occ.set(k, []).get(k)!).push(i); } }
  for (const s of def.scatter ?? []) {
    const rng = new Rng(def.seed * 31 + s.m.length * 977 + s.per), area = def.size * def.size, n = Math.floor(area / s.per), r0 = model(s.m).radius;
    for (let k = 0; k < n; k++) {
      const x = rng.range(-.5, .5) * def.size, z = rng.range(-.5, .5) * def.size, sc = rng.range(s.s?.[0] ?? .8, s.s?.[1] ?? 1.3), yaw = rng.range(0, 360), roll = rng.next(); if (noise2(x * .011 + s.m.length, z * .011) * .5 + .5 < (s.min ?? .35)) continue; if (s.where ? !s.where(x, z, hm.height(x, z)) : def.water && hm.height(x, z) < def.water.y + .5) continue; if (hm.onRoad(x, z) || p.onWay(x, z) || hm.slope(x, z) > (s.slope ?? .5)) continue;
      const near = occ.get(K(x, z)); if (near?.some(i => Math.hypot(i.x - x, i.z - z) < Math.min(40, model(i.m).radius * i.s) * .9 + r0 * sc + (s.avoid ?? .5))) continue; p.put(s.m, x, z, yaw, { s: sc, dy: -.05 * r0 * sc, tint: [.88 + roll * .24, .9 + roll * .16, .9 + roll * .1] });
    }
  }
  return p;
}
/** Adds an object's boxes to the collision world and returns their ids. */
export function addSolids(w: Solids, i: Placed, owner: number): number[] {
  const d = propOf(i.m), fl = d.flags ?? FLAGS_DEFAULT; if (!fl) return []; const m = quatToMat(i.q), ids: number[] = []; const [ax, ay, az, aw] = i.q;
  for (const c of model(i.m).cols) { const x = c[0] * i.s, y = c[1] * i.s, z = c[2] * i.s; const [bx, by, bz, bw] = [c[6], c[7], c[8], c[9]]; const q = [aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz]; ids.push(w.add(i.x + m[0] * x + m[3] * y + m[6] * z, i.y + m[1] * x + m[4] * y + m[7] * z, i.z + m[2] * x + m[5] * y + m[8] * z, c[3] * i.s, c[4] * i.s, c[5] * i.s, q, d.mat, fl, owner)); } return ids;
}
