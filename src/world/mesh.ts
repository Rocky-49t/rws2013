/**
 * Shots and sight against the real shape of a model. The collision world is made of boxes, which is right for walking
 * and driving, but a box around a pylon, a stall or a desk is mostly air. Once a ray enters the box of an object,
 * this checks its triangles: what you can see through, you can shoot through.
 */
import { model } from '../engine/models';

interface Bvh { /** Six numbers per node: low and high corner. */ b: Float32Array; /** Left child or first triangle, and triangle count (0 for a branch). */ l: Int32Array; /** Corner and two edges per triangle. */ t: Float32Array }
const cache = new Map<string, Bvh | null>(), LEAF = 6, STACK = new Int32Array(64);
/** Builds the search tree of a model the first time something flies at it. Parts listed in `skip` are left out. */
function build(name: string, skip?: RegExp): Bvh | null {
  const m = model(name), g = m.lods[skip ? Math.min(1, m.lods.length - 1) : 0], p = g.attributes.position.array as Float32Array, ix = g.index!.array, bone = skip && g.attributes.aBone ? g.attributes.aBone.array : null, off = m.nodes.map(n => !!skip && skip.test(n.n)); const ids: number[] = []; for (let i = 0; i < ix.length; i += 3) if (!bone || !off[bone[ix[i] * 4]]) ids.push(i); const n = ids.length; if (!n) return null;
  const c = new Float32Array(n * 3); for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) c[i * 3 + k] = (p[ix[ids[i]] * 3 + k] + p[ix[ids[i] + 1] * 3 + k] + p[ix[ids[i] + 2] * 3 + k]) / 3;
  const o = Array.from({ length: n }, (_, i) => i), B: number[] = [], L: number[] = []; const make = (a: number, z: number): number => {
    const id = L.length / 2; L.push(0, 0); const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], cl = [1e9, 1e9, 1e9], ch = [-1e9, -1e9, -1e9]; for (let i = a; i < z; i++) for (let k = 0; k < 3; k++) { for (let q = 0; q < 3; q++) { const v = p[ix[ids[o[i]] + q] * 3 + k]; if (v < lo[k]) lo[k] = v; if (v > hi[k]) hi[k] = v; } const v = c[o[i] * 3 + k]; if (v < cl[k]) cl[k] = v; if (v > ch[k]) ch[k] = v; } B.push(...lo, ...hi);
    if (z - a <= LEAF) { L[id * 2] = a; L[id * 2 + 1] = z - a; return id; } let ax = 0; for (let k = 1; k < 3; k++) if (ch[k] - cl[k] > ch[ax] - cl[ax]) ax = k; const part = o.slice(a, z).sort((u, v) => c[u * 3 + ax] - c[v * 3 + ax]); for (let i = a; i < z; i++) o[i] = part[i - a]; const mid = (a + z) >> 1; make(a, mid); const r = make(mid, z); L[id * 2] = r; return id;
  }; make(0, n);
  const t = new Float32Array(n * 9); for (let i = 0; i < n; i++) { const q = ids[o[i]], A = ix[q] * 3, b = ix[q + 1] * 3, d = ix[q + 2] * 3; for (let k = 0; k < 3; k++) { t[i * 9 + k] = p[A + k]; t[i * 9 + 3 + k] = p[b + k] - p[A + k]; t[i * 9 + 6 + k] = p[d + k] - p[A + k]; } } return { b: Float32Array.from(B), l: Int32Array.from(L), t };
}
/** Builds the trees of these models ahead of time, so nothing stutters at the first shot. */
export function warmMeshes(names: Iterable<string>, skip?: RegExp) { for (const n of names) { const k = skip ? n + '~' : n; if (!cache.has(k)) cache.set(k, build(n, skip)); } }
/** Normal of the last triangle that was hit, in the model's own frame. */
export const NRM = [0, 1, 0];
/**
 * Distance to the first triangle facing the ray, in the model's own frame, or -1. Faces seen from behind do not count
 * unless `both` is set, just as they are not drawn.
 */
export function rayMesh(name: string, ox: number, oy: number, oz: number, dx: number, dy: number, dz: number, max: number, both = false, skip?: RegExp): number {
  const key = skip ? name + '~' : name; let m = cache.get(key); if (m === undefined) cache.set(key, m = build(name, skip)); if (!m) return -1; const { b, l, t } = m; if (!dx) dx = 1e-12; if (!dy) dy = 1e-12; if (!dz) dz = 1e-12; const ix = 1 / dx, iy = 1 / dy, iz = 1 / dz; let best = max, tri = -1, sp = 0; STACK[sp++] = 0;
  while (sp) {
    const n = STACK[--sp], o = n * 6; let a = (b[o] - ox) * ix, z = (b[o + 3] - ox) * ix, t0 = Math.min(a, z), t1 = Math.max(a, z); a = (b[o + 1] - oy) * iy; z = (b[o + 4] - oy) * iy; t0 = Math.max(t0, Math.min(a, z)); t1 = Math.min(t1, Math.max(a, z)); a = (b[o + 2] - oz) * iz; z = (b[o + 5] - oz) * iz; t0 = Math.max(t0, Math.min(a, z)); t1 = Math.min(t1, Math.max(a, z)); if (!(t1 >= Math.max(t0, 0)) || t0 > best) continue;
    const c = l[n * 2 + 1]; if (!c) { STACK[sp++] = l[n * 2]; STACK[sp++] = n + 1; continue; }
    for (let i = l[n * 2], e = i + c; i < e; i++) { const q = i * 9, ax = t[q + 3], ay = t[q + 4], az = t[q + 5], bx = t[q + 6], by = t[q + 7], bz = t[q + 8]; const px = dy * bz - dz * by, py = dz * bx - dx * bz, pz = dx * by - dy * bx, det = ax * px + ay * py + az * pz; if (both ? Math.abs(det) < 1e-10 : det < 1e-10) continue; const f = 1 / det, sx = ox - t[q], sy = oy - t[q + 1], sz = oz - t[q + 2], u = (sx * px + sy * py + sz * pz) * f; if (u < 0 || u > 1) continue; const vx = sy * az - sz * ay, vy = sz * ax - sx * az, vz = sx * ay - sy * ax, v = (dx * vx + dy * vy + dz * vz) * f; if (v < 0 || u + v > 1) continue; const w = (bx * vx + by * vy + bz * vz) * f; if (w > 1e-4 && w < best) { best = w; tri = q; } }
  }
  if (tri < 0) return -1; const x = t[tri + 4] * t[tri + 8] - t[tri + 5] * t[tri + 7], y = t[tri + 5] * t[tri + 6] - t[tri + 3] * t[tri + 8], z = t[tri + 3] * t[tri + 7] - t[tri + 4] * t[tri + 6], L = Math.hypot(x, y, z) || 1, s = x * dx + y * dy + z * dz > 0 ? -1 : 1; NRM[0] = x / L * s; NRM[1] = y / L * s; NRM[2] = z / L * s; return best;
}
