import { spline } from '../core/math';
/** Paved surfaces: ribbons laid over the terrain, with painted markings. */
import * as THREE from 'three';
import { solidMaterial } from '../engine/solid';
import { LAYER } from '../engine/models';
import type { Gfx } from '../engine/gfx';
import type { HeightMap } from '../world/height';
import type { P2, Road } from '../world/maptypes';

class Buf { p: number[] = []; n: number[] = []; u: number[] = []; c: number[] = []; d: number[] = []; i: number[] = []; 
  v(x: number, y: number, z: number, nx: number, ny: number, nz: number, u: number, v: number, c: number[], ao: number, layer: number, rough = 128) { this.p.push(x, y, z); this.n.push(nx, ny, nz); this.u.push(u, v); this.c.push(c[0], c[1], c[2], ao); this.d.push(layer, 0, rough, 0); return this.p.length / 3 - 1; }
  geo() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); g.setAttribute('aCol', new THREE.Float32BufferAttribute(this.c, 4)); g.setAttribute('aDat', new THREE.Float32BufferAttribute(this.d, 4)); g.setIndex(this.i); return g; } }

export class Roads {
  private meshes: THREE.Mesh[] = [];
  constructor(private gfx: Gfx, hm: HeightMap, roads: Road[]) {
    const s = new Buf(), m = new Buf();
    roads.forEach((r, ri) => {
      if (r.kind === 'dirt') return; if (r.kind === 'stream') { this.stream(s, hm, r); return; } const step = Math.max(3, hm.cell), c = spline(r.pts, step), lay = r.kind === 'asphalt' ? LAYER.asphalt : LAYER.concrete, tint = r.kind === 'asphalt' ? [.47, .45, .425] : r.kind === 'runway' ? [.44, .425, .405] : [.66, .625, .565], tile = r.kind === 'asphalt' ? 4 : 6; const lift = .018 + ri * .004, K = Math.max(2, Math.ceil(r.w / 6)); let len = 0; const rows: { x: number; z: number; nx: number; nz: number; l: number }[] = [];
      c.forEach((q, i) => { const a = c[Math.max(0, i - 1)], b = c[Math.min(c.length - 1, i + 1)], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; if (i) len += Math.hypot(q[0] - c[i - 1][0], q[1] - c[i - 1][1]); rows.push({ x: q[0], z: q[1], nx: -(b[1] - a[1]) / L, nz: (b[0] - a[0]) / L, l: len }); });
      const at = (w: { x: number; z: number; nx: number; nz: number }, o: number, up: number): [number, number, number] => { const x = w.x + w.nx * o, z = w.z + w.nz * o; return [x, hm.height(x, z) + up, z]; };
      const base = s.p.length / 3; for (const w of rows) for (let k = 0; k <= K; k++) { const o = (k / K - .5) * r.w, [x, y, z] = at(w, o, lift), n = hm.normal(x, z), e = Math.abs(k / K - .5) * 2, wear = .96 + .06 * Math.cos(e * 9); s.v(x, y, z, ...n, w.l / tile, o / tile, tint.map(t => t * wear), e > .97 ? .8 : 1, lay); } for (let i = 0; i < rows.length - 1; i++) for (let k = 0; k < K; k++) { const a = base + i * (K + 1) + k; s.i.push(a, a + 1, a + K + 1, a + 1, a + K + 2, a + K + 1); }
      // paint
      const line = (o0: number, o1: number, l0: number, l1: number, col: number[]) => { let prev = -1; const pt = (l: number) => { let i = 0; while (i < rows.length - 2 && rows[i + 1].l < l) i++; const a = rows[i], b = rows[i + 1], t = Math.min(1, Math.max(0, (l - a.l) / (b.l - a.l || 1))); return { x: a.x + (b.x - a.x) * t, z: a.z + (b.z - a.z) * t, nx: a.nx + (b.nx - a.nx) * t, nz: a.nz + (b.nz - a.nz) * t }; }; const n = Math.max(1, Math.ceil((l1 - l0) / step)); for (let i = 0; i <= n; i++) { const l = l0 + (l1 - l0) * i / n, w = pt(l); const id: number[] = []; for (const o of [o0, o1]) { const [x, y, z] = at(w, o, lift + .012); id.push(m.v(x, y, z, 0, 1, 0, l * .6, o * .6, col, 1, LAYER.plaster ?? 0)); } if (prev >= 0) m.i.push(prev, prev + 1, id[0], prev + 1, id[1], id[0]); prev = id[0]; } };
      const W = [.90, .89, .85], Y = [.88, .66, .20], h = r.w / 2; if (r.marks === 'dash') { for (let l = 4; l < len - 6; l += 12) line(-.08, .08, l, l + 4, W); line(-h + .35, -h + .47, 1, len - 1, W); line(h - .47, h - .35, 1, len - 1, W); }
      if (r.marks === 'lanes') { for (let l = 4; l < len - 6; l += 10) for (const o of [-h / 2, h / 2]) line(o - .1, o + .1, l, l + 4, W); line(-.36, -.16, 1, len - 1, Y); line(.16, .36, 1, len - 1, Y); line(-h + .4, -h + .56, 1, len - 1, W); line(h - .56, h - .4, 1, len - 1, W); }
      if (r.marks === 'taxi') { line(-.12, .12, 4, len - 4, Y); line(-h + .8, -h + .98, 2, len - 2, Y); line(h - .98, h - .8, 2, len - 2, Y); }
      if (r.marks === 'runway') { for (let l = 90; l < len - 90; l += 60) line(-.45, .45, l, l + 34, W); line(-h + 1.2, -h + 2.1, 20, len - 20, W); line(h - 2.1, h - 1.2, 20, len - 20, W); for (const e of [0, 1]) for (let k = 0; k < 12; k++) { const o = (k - 5.5) * 3.2; if (Math.abs(o) > 1) e ? line(o - .9, o + .9, len - 56, len - 26, W) : line(o - .9, o + .9, 26, 56, W); } for (const e of [220, len - 260]) for (const q of [-7, 7]) line(q - 2.4, q + 2.4, e, e + 40, W); for (const e of [330, 420, len - 330, len - 420]) for (const q of [-9, -5.6, 5.6, 9]) line(q - .9, q + .9, e, e + 20, W); }
    });
    if (!s.i.length) return; for (const [b, o] of [[s, 501], [m, 502]] as const) if (b.i.length) { const mat = solidMaterial({ kind: 'mesh', road: true }); const mesh = new THREE.Mesh(b.geo(), mat); mesh.renderOrder = o; mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; gfx.add(mesh); this.meshes.push(mesh); }
  }
  /** Shallow running water: a ribbon at one height across its bed, never climbing on the way down. */
  private stream(s: Buf, hm: HeightMap, r: Road) {
    const c = spline(r.pts, 6), y = c.map(q => hm.height(q[0], q[1]) + (r.blend ?? .4)); if (y[0] < y[y.length - 1]) { for (let i = y.length - 2; i >= 0; i--) y[i] = Math.min(y[i], y[i + 1]); } else for (let i = 1; i < y.length; i++) y[i] = Math.min(y[i], y[i - 1]); const K = 4, base = s.p.length / 3; let len = 0;
    c.forEach((q, i) => { const a = c[Math.max(0, i - 1)], b = c[Math.min(c.length - 1, i + 1)], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / L, nz = (b[0] - a[0]) / L; if (i) len += 6; for (let k = 0; k <= K; k++) { const o = (k / K - .5) * r.w, e = Math.abs(k / K - .5) * 2, W = r.w > 9 ? .22 : 1, w = .07 * W * Math.sin(i * 1.9 + k * 2.3 + 5 * Math.sin(i * .37)), t = .16 + .10 * e; s.v(q[0] + nx * o, y[i], q[1] + nz * o, w, 1, .06 * W * Math.cos(i * 1.3 + k * 1.7 + 4 * Math.sin(i * .29 + 1)), len * .08, o * .16, r.tint ? [r.tint[0] * (1 + e * .5), r.tint[1] * (1 + e * .35), r.tint[2] * (1 + e * .2)] : [t * .74, t * .98, t], 1, LAYER.marble ?? 0, 18); } });
    for (let i = 0; i < c.length - 1; i++) for (let k = 0; k < K; k++) { const a = base + i * (K + 1) + k; s.i.push(a, a + 1, a + K + 1, a + 1, a + K + 2, a + K + 1); }
  }
  dispose() { for (const m of this.meshes) { this.gfx.remove(m); m.geometry.dispose(); } }
}
