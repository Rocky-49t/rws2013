/** Path finding: Recast meshes for people inside combat zones, a coarse cost grid for vehicles everywhere. */
import { init, importNavMesh, NavMeshQuery, type NavMesh } from '@recast-navigation/core';
import { clamp, spline } from '../core/math';
import type { World } from '../world/world';
import type { Zone } from '../world/maptypes';
import { F } from '../world/solids';
import { propOf } from '../world/props';

interface Z { z: Zone; q: NavMeshQuery; m: NavMesh }
let ready: Promise<void> | null = null; export const initNav = () => ready ??= init();
export class Nav {
  zones: Z[] = []; private g: Uint8Array; private n: number; private c: number; private cost: Float32Array; private from: Int32Array; private mark: Uint32Array; private run = 0; /** Middle of the road for every cell a road runs through, so that nobody drives up a ramp along its edge. */ private mid = new Map<number, [number, number]>();
  constructor(private w: World) {
    w.navs.forEach((d, i) => { const { navMesh } = importNavMesh(d); this.zones.push({ z: w.zones[i], m: navMesh, q: new NavMeshQuery(navMesh) }); });
    // vehicle grid: 0 blocked, else a cost from 1 (road) to 9 (steep)
    const hm = w.hm; this.c = Math.max(6, hm.size / 480); this.n = Math.floor(hm.size / this.c); const n = this.n; this.g = new Uint8Array(n * n); this.cost = new Float32Array(n * n); this.from = new Int32Array(n * n); this.mark = new Uint32Array(n * n);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = (i + .5) * this.c - hm.size / 2, z = (j + .5) * this.c - hm.size / 2, s = hm.slope(x, z); this.g[j * n + i] = s > .62 ? 0 : hm.onRoad(x, z) ? 1 : s > .36 ? 8 : s > .2 ? 4 : 2; }
    for (const r of w.def.roads) for (const [x, z] of spline(r.pts, 3)) { for (const [a, b] of [[0, 0], [3, 3], [-3, 3], [3, -3], [-3, -3]]) this.g[this.ci(z + b) * n + this.ci(x + a)] = 1; const i = this.ci(x), j = this.ci(z), k = j * n + i, o = this.mid.get(k), cx = (i + .5) * this.c - hm.size / 2, cz = (j + .5) * this.c - hm.size / 2; if (!o || Math.hypot(o[0] - cx, o[1] - cz) > Math.hypot(x - cx, z - cz)) this.mid.set(k, [x, z]); }
    for (const o of w.objs) { const p = propOf(o.p.m); if (p.crush || p.deck || !o.solids.length) continue; for (const id of o.solids) { if (!(w.solids.fl[id] & F.move)) continue; const s = w.solids, k = id * 3, a = s.a, m = id * 9, ex = Math.abs(a[m]) * s.h[k] + Math.abs(a[m + 6]) * s.h[k + 2] + 2.2, ez = Math.abs(a[m + 2]) * s.h[k] + Math.abs(a[m + 8]) * s.h[k + 2] + 2.2; if (s.c[k + 1] - s.h[k + 1] > hm.height(s.c[k], s.c[k + 2]) + 3.4) continue; for (let j = this.ci(s.c[k + 2] - ez); j <= this.ci(s.c[k + 2] + ez); j++) for (let i = this.ci(s.c[k] - ex); i <= this.ci(s.c[k] + ex); i++) this.g[j * n + i] = 0; } }
    for (const d of w.decks) for (let v = -d.l; v <= d.l; v += this.c * .4) for (let u = -d.w - 3; u <= d.w + 3; u += this.c * .4) { const x = d.x + u * d.c + v * d.s, z = d.z - u * d.s + v * d.c, i = this.ci(x), j = this.ci(z), k = j * n + i, cx = (i + .5) * this.c - hm.size / 2 - d.x, cz = (j + .5) * this.c - hm.size / 2 - d.z, a = cx * d.c - cz * d.s, b = cx * d.s + cz * d.c; if (Math.abs(a) < this.c * .75) { this.g[k] = 1; this.mid.set(k, [d.x + b * d.s, d.z + b * d.c]); } }
  }
  private ci(v: number) { return clamp(Math.floor((v + this.w.hm.size / 2) / this.c), 0, this.n - 1); }
  zoneAt(x: number, z: number, pad = 0) { return this.zones.find(q => Math.abs(x - q.z.x) < q.z.w / 2 + pad && Math.abs(z - q.z.z) < q.z.d / 2 + pad); }
  /** Way for a person, as x,y,z triples. Falls back to a straight line outside the baked zones. */
  path(ax: number, ay: number, az: number, bx: number, by: number, bz: number): number[] {
    const a = this.zoneAt(ax, az, 1), out: number[] = []; let sx = ax, sy = ay, sz = az; const end = this.zoneAt(bx, bz, 1); const z = a ?? end; if (z) {
      const hw = z.z.w / 2 - 1, hd = z.z.d / 2 - 1; const cl = (x: number, zz: number): [number, number] => [clamp(x, z.z.x - hw, z.z.x + hw), clamp(zz, z.z.z - hd, z.z.z + hd)]; if (!a) { [sx, sz] = cl(ax, az); sy = this.w.hm.height(sx, sz); }
      const [ex, ez] = cl(bx, bz), ey = ex === bx && ez === bz ? by : this.w.hm.height(ex, ez); const he = { halfExtents: { x: 3, y: 2.6, z: 3 } }; const s = z.q.findClosestPoint({ x: sx, y: sy, z: sz }, he), e = z.q.findClosestPoint({ x: ex, y: ey, z: ez }, he);
      if (s.success && e.success && s.polyRef && e.polyRef) { const r = z.q.computePath(s.point, e.point); if (r.success) for (const p of r.path) out.push(p.x, p.y, p.z); }
      if (ex !== bx || ez !== bz) out.push(bx, by, bz); if (out.length) return out;
    }
    return [bx, by, bz];
  }
  /** Nearest walkable point, or null outside every zone. */
  snap(x: number, y: number, z: number, r = 4): [number, number, number] | null { const q = this.zoneAt(x, z); if (!q) return null; const p = q.q.findClosestPoint({ x, y, z }, { halfExtents: { x: r, y: 3, z: r } }); return p.success && p.polyRef ? [p.point.x, p.point.y, p.point.z] : null; }
  drivable(x: number, z: number) { return this.g[this.ci(z) * this.n + this.ci(x)] > 0; }
  /** Way for a vehicle, as x,z pairs. */
  drive(ax: number, az: number, bx: number, bz: number): number[] {
    const n = this.n, S = this.ci(az) * n + this.ci(ax); let E = this.ci(bz) * n + this.ci(bx); if (!this.g[E]) { let best = 1e9, b = E; const ei = E % n, ej = (E / n) | 0; for (let j = Math.max(0, ej - 6); j <= Math.min(n - 1, ej + 6); j++) for (let i = Math.max(0, ei - 6); i <= Math.min(n - 1, ei + 6); i++) if (this.g[j * n + i]) { const d = (i - ei) ** 2 + (j - ej) ** 2; if (d < best) { best = d; b = j * n + i; } } E = b; }
    const run = ++this.run, heap: number[] = [], key = this.cost, f = new Map<number, number>(); const ei = E % n, ej = (E / n) | 0, H = (k: number) => Math.hypot(k % n - ei, ((k / n) | 0) - ej); const up = (i: number) => { while (i) { const p = (i - 1) >> 1; if (f.get(heap[p])! <= f.get(heap[i])!) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } }; const down = () => { let i = 0; for (; ;) { const l = 2 * i + 1; if (l >= heap.length) break; const m = l + 1 < heap.length && f.get(heap[l + 1])! < f.get(heap[l])! ? l + 1 : l; if (f.get(heap[i])! <= f.get(heap[m])!) break; [heap[m], heap[i]] = [heap[i], heap[m]]; i = m; } };
    key[S] = 0; this.from[S] = -1; this.mark[S] = run; f.set(S, H(S)); heap.push(S); let it = 0; while (heap.length && it++ < 60000) { const k = heap[0]; const l = heap.pop()!; if (heap.length) { heap[0] = l; down(); } if (k === E) break; const i = k % n, j = (k / n) | 0; for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) { if (!di && !dj) continue; const a = i + di, b = j + dj; if (a < 0 || b < 0 || a >= n || b >= n) continue; const q = b * n + a, c = this.g[q]; if (!c) continue; if (di && dj && (!this.g[j * n + a] || !this.g[b * n + i])) continue; const nc = key[k] + (di && dj ? 1.414 : 1) * (.7 + c * .32); if (this.mark[q] !== run || nc < key[q] - 1e-4) { const nw = this.mark[q] !== run; this.mark[q] = run; key[q] = nc; this.from[q] = k; f.set(q, nc + H(q) * 1.0); if (nw) heap.push(q); up(nw ? heap.length - 1 : Math.max(0, heap.indexOf(q))); } } }
    if (this.mark[E] !== run) return [bx, bz]; const cells: number[] = []; for (let k = E; k >= 0; k = this.from[k]) cells.push(k); cells.reverse(); const P: number[][] = cells.map(k => this.mid.get(k) ?? [((k % n) + .5) * this.c - this.w.hm.size / 2, (((k / n) | 0) + .5) * this.c - this.w.hm.size / 2]);
    // pull the string tight where the ground allows
    const o: number[] = []; let i = 0; while (i < P.length - 1) { let j = Math.min(P.length - 1, i + 26); while (j > i + 1 && !this.open(P[i], P[j])) j--; o.push(P[j][0], P[j][1]); i = j; } if (this.drivable(bx, bz)) { o.pop(); o.pop(); o.push(bx, bz); } return o.length ? o : [bx, bz];
  }
  /** Ground a formation can spread out on: nothing steep or blocked in between. */
  free(ax: number, az: number, bx: number, bz: number) { const L = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.ceil(L / (this.c * .5))); for (let i = 0; i <= n; i++) { const g = this.g[this.ci(az + (bz - az) * i / n) * this.n + this.ci(ax + (bx - ax) * i / n)]; if (!g || g >= 8) return false; } return true; }
  private open(a: number[], b: number[]) { const L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.ceil(L / (this.c * .5)); const c0 = this.g[this.ci(a[1]) * this.n + this.ci(a[0])]; for (let i = 0; i <= n; i++) { const g = this.g[this.ci(a[1] + (b[1] - a[1]) * i / n) * this.n + this.ci(a[0] + (b[0] - a[0]) * i / n)]; if (!g || g > Math.max(2, c0) || (c0 === 1 && g > 1)) return false; } return true; }
}
