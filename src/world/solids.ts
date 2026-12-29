/**
 * The collision world. Everything solid is an oriented box: walls, crates, rocks, vehicles. A coarse grid keeps
 * queries cheap, and nothing here touches the renderer, so tests and build tools use the same code as the game.
 */
import { clamp } from '../core/math';
import { NRM, rayMesh } from './mesh';

export const enum Mt { sand, dirt, rock, concrete, plaster, metal, wood, glass, fabric, flesh, armor, sandbag }
export const enum F { move = 1, shot = 2, sight = 4, thin = 8, all = 7 }
export interface Hit { t: number; x: number; y: number; z: number; nx: number; ny: number; nz: number; mat: Mt; id: number; mover: Mover | null; terrain: boolean }
export const newHit = (): Hit => ({ t: Infinity, x: 0, y: 0, z: 0, nx: 0, ny: 1, nz: 0, mat: Mt.sand, id: -1, mover: null, terrain: false });
/** A moving body made of boxes, e.g. a vehicle. `m` is a column-major rotation. */
export interface Mover { x: number; y: number; z: number; m: Float32Array; r: number; boxes: Float32Array[]; mat: Mt; owner: unknown; off?: boolean; /** Stops bullets, but nobody bumps into it. */ soft?: boolean; /** Shots check this model instead of the boxes. */ mesh?: string }
export interface Ground { size: number; height(x: number, z: number): number; mat(x: number, z: number): Mt; cell: number }

export const MOVING = /^(turret|gun|mg)$/, CELL = 8, key = (i: number, j: number) => (i + 2048) * 4096 + (j + 2048);
export function quatToMat(q: ArrayLike<number>, o = new Float32Array(9)) {
  const [x, y, z, w] = [q[0], q[1], q[2], q[3]]; o[0] = 1 - 2 * (y * y + z * z); o[1] = 2 * (x * y + z * w); o[2] = 2 * (x * z - y * w); o[3] = 2 * (x * y - z * w); o[4] = 1 - 2 * (x * x + z * z); o[5] = 2 * (y * z + x * w); o[6] = 2 * (x * z + y * w); o[7] = 2 * (y * z - x * w); o[8] = 1 - 2 * (x * x + y * y); return o;
}
export class Solids {
  n = 0; c = new Float32Array(3 * 1024); h = new Float32Array(3 * 1024); a = new Float32Array(9 * 1024); mat = new Uint8Array(1024); fl = new Uint8Array(1024); own = new Int32Array(1024); private stamp = new Uint32Array(1024); private mark = 0;
  private grid = new Map<number, number[]>(); movers: Mover[] = []; ground: Ground | null = null; /** An open truck bed somebody is sitting in: lines that start inside it or come in from behind go through. */ bore: { v: unknown; d: number } | null = null;
  private grow() { const g = <T extends Float32Array | Uint8Array | Int32Array | Uint32Array>(o: T): T => { const N = new (o.constructor as any)(o.length * 2); N.set(o); return N; }; this.c = g(this.c); this.h = g(this.h); this.a = g(this.a); this.mat = g(this.mat); this.fl = g(this.fl); this.own = g(this.own); this.stamp = g(this.stamp); }
  add(cx: number, cy: number, cz: number, hx: number, hy: number, hz: number, q: ArrayLike<number>, mat: Mt, flags: number, owner = -1): number {
    if (this.n * 3 >= this.c.length) this.grow(); const i = this.n++; this.c.set([cx, cy, cz], i * 3); this.h.set([hx, hy, hz], i * 3); const m = quatToMat(q); this.a.set(m, i * 9); this.mat[i] = mat; this.fl[i] = flags; this.own[i] = owner;
    const ex = Math.abs(m[0]) * hx + Math.abs(m[3]) * hy + Math.abs(m[6]) * hz, ez = Math.abs(m[2]) * hx + Math.abs(m[5]) * hy + Math.abs(m[8]) * hz;
    for (let a = Math.floor((cx - ex) / CELL); a <= Math.floor((cx + ex) / CELL); a++) for (let b = Math.floor((cz - ez) / CELL); b <= Math.floor((cz + ez) / CELL); b++) { const k = key(a, b); let l = this.grid.get(k); if (!l) this.grid.set(k, l = []); l.push(i); } return i;
  }
  /** Drops a box out of the world, e.g. when a wall is destroyed. */
  drop(i: number) { this.fl[i] = 0; }
  /** Calls `f` for every live box whose cells touch the square around (x, z). */
  near(x: number, z: number, r: number, f: (i: number) => void) {
    const s = ++this.mark; for (let a = Math.floor((x - r) / CELL); a <= Math.floor((x + r) / CELL); a++) for (let b = Math.floor((z - r) / CELL); b <= Math.floor((z + r) / CELL); b++) { const l = this.grid.get(key(a, b)); if (l) for (const i of l) if (this.stamp[i] !== s) { this.stamp[i] = s; if (this.fl[i]) f(i); } }
  }
  /** Ray against a box in its own frame. Writes the hit normal into `nrm` and returns the distance, or -1. */
  private nrm = [0, 0, 0];
  private box(ox: number, oy: number, oz: number, dx: number, dy: number, dz: number, a: ArrayLike<number>, o: number, hx: number, hy: number, hz: number, max: number): number {
    let t0 = -1e9, t1 = max, ax = 0, sg = 1; const H = [hx, hy, hz];
    for (let k = 0; k < 3; k++) {
      const X = a[o + k * 3], Y = a[o + k * 3 + 1], Z = a[o + k * 3 + 2]; const e = ox * X + oy * Y + oz * Z, f = dx * X + dy * Y + dz * Z, h = H[k];
      if (Math.abs(f) < 1e-9) { if (Math.abs(e) > h) return -1; continue; } let p = (-h - e) / f, q = (h - e) / f, s = -1; if (p > q) { const w = p; p = q; q = w; s = 1; } if (p > t0) { t0 = p; ax = k; sg = s; } if (q < t1) t1 = q; if (t0 > t1) return -1;
    }
    if (t1 < 0) return -1; this.nrm[0] = a[o + ax * 3] * sg; this.nrm[1] = a[o + ax * 3 + 1] * sg; this.nrm[2] = a[o + ax * 3 + 2] * sg; return t0;
  }
  /** Real shape of a static object, for shots and sight: distance along the ray, -1 for a miss, or null to trust the box. Leaves the normal in NRM. */ fine: ((own: number, ox: number, oy: number, oz: number, dx: number, dy: number, dz: number, max: number) => number | null) | null = null; private asked: number[] = [];
  /** Nearest hit along a unit direction. `mask` picks which kinds of box count; `skip` ignores one mover. */
  ray(ox: number, oy: number, oz: number, dx: number, dy: number, dz: number, max: number, mask: number, out: Hit, skip: unknown = null, terrain = true): boolean {
    out.t = max; out.id = -1; out.mover = null; out.terrain = false; let hit = false; const s = ++this.mark, fine = mask & F.move ? null : this.fine, asked = this.asked; asked.length = 0;
    let i = Math.floor(ox / CELL), j = Math.floor(oz / CELL); const si = dx > 0 ? 1 : -1, sj = dz > 0 ? 1 : -1, ix = Math.abs(dx) < 1e-9 ? 1e18 : CELL / Math.abs(dx), iz = Math.abs(dz) < 1e-9 ? 1e18 : CELL / Math.abs(dz);
    let tx = Math.abs(dx) < 1e-9 ? 1e18 : ((i + (dx > 0 ? 1 : 0)) * CELL - ox) / dx, tz = Math.abs(dz) < 1e-9 ? 1e18 : ((j + (dz > 0 ? 1 : 0)) * CELL - oz) / dz, enter = 0;
    while (enter <= out.t) {
      const l = this.grid.get(key(i, j)); if (l) for (const b of l) {
        if (this.stamp[b] === s) continue; this.stamp[b] = s; if (!(this.fl[b] & mask)) continue; const c = b * 3;
        const t = this.box(ox - this.c[c], oy - this.c[c + 1], oz - this.c[c + 2], dx, dy, dz, this.a, b * 9, this.h[c], this.h[c + 1], this.h[c + 2], out.t);
        if (fine && t > -1e8 && t < out.t && (t >= 0 || this.within(ox, oy, oz, b))) { const w = this.own[b]; if (w >= 0) { if (asked.includes(w)) continue; const e = fine(w, ox, oy, oz, dx, dy, dz, out.t); if (e !== null) { asked.push(w); if (e >= 0 && e < out.t) { out.t = e; out.nx = NRM[0]; out.ny = NRM[1]; out.nz = NRM[2]; out.id = b; out.mat = this.mat[b]; hit = true; } continue; } } }
        if (t >= 0 && t < out.t) { out.t = t; out.nx = this.nrm[0]; out.ny = this.nrm[1]; out.nz = this.nrm[2]; out.id = b; out.mat = this.mat[b]; hit = true; }
      }
      if (tx < tz) { enter = tx; tx += ix; i += si; } else { enter = tz; tz += iz; j += sj; }
    }
    for (const m of this.movers) {
      if (m.off || m.owner === skip) continue; if (this.bore && m.owner === this.bore.v && -m.m[6] * dx - m.m[8] * dz > .8 * Math.hypot(dx, dz)) continue; if (this.bore && m.owner === this.bore.v && Math.hypot(m.x - ox, m.z - oz) < this.bore.d) continue; const px = m.x - ox, py = m.y - oy, pz = m.z - oz, along = px * dx + py * dy + pz * dz; if (along < -m.r || along > out.t + m.r) continue; if (px * px + py * py + pz * pz - along * along > m.r * m.r) continue;
      if (m.mesh && !(mask & F.move)) { const R = m.m, X = -px, Y = -py, Z = -pz, t = rayMesh(m.mesh, R[0] * X + R[1] * Y + R[2] * Z, R[3] * X + R[4] * Y + R[5] * Z, R[6] * X + R[7] * Y + R[8] * Z, R[0] * dx + R[1] * dy + R[2] * dz, R[3] * dx + R[4] * dy + R[5] * dz, R[6] * dx + R[7] * dy + R[8] * dz, out.t, false, MOVING); if (t >= 0 && t < out.t) { const [a, b, c] = NRM; out.t = t; out.nx = R[0] * a + R[3] * b + R[6] * c; out.ny = R[1] * a + R[4] * b + R[7] * c; out.nz = R[2] * a + R[5] * b + R[8] * c; out.id = -1; out.mover = m; out.mat = m.mat; hit = true; } continue; }
      for (const b of m.boxes) { const R = m.m; const wx = R[0] * b[0] + R[3] * b[1] + R[6] * b[2], wy = R[1] * b[0] + R[4] * b[1] + R[7] * b[2], wz = R[2] * b[0] + R[5] * b[1] + R[8] * b[2]; const t = this.box(-px - wx, -py - wy, -pz - wz, dx, dy, dz, R, 0, b[3], b[4], b[5], out.t); if (t >= 0 && t < out.t) { out.t = t; out.nx = this.nrm[0]; out.ny = this.nrm[1]; out.nz = this.nrm[2]; out.id = -1; out.mover = m; out.mat = m.mat; hit = true; } }
    }
    const g = this.ground; if (terrain && g) { const t = this.rayGround(ox, oy, oz, dx, dy, dz, out.t); if (t >= 0) { out.t = t; out.id = -1; out.mover = null; out.terrain = true; hit = true; const x = ox + dx * t, z = oz + dz * t, e = g.cell * .5; let nx = g.height(x - e, z) - g.height(x + e, z), nz = g.height(x, z - e) - g.height(x, z + e), ny = 2 * e; const L = Math.hypot(nx, ny, nz); out.nx = nx / L; out.ny = ny / L; out.nz = nz / L; out.mat = g.mat(x, z); } }
    if (hit) { out.x = ox + dx * out.t; out.y = oy + dy * out.t; out.z = oz + dz * out.t; } return hit;
  }
  /** Is this point inside a box? */
  private within(x: number, y: number, z: number, b: number) { const c = b * 3, o = b * 9, a = this.a, X = x - this.c[c], Y = y - this.c[c + 1], Z = z - this.c[c + 2]; for (let k = 0; k < 3; k++) if (Math.abs(X * a[o + k * 3] + Y * a[o + k * 3 + 1] + Z * a[o + k * 3 + 2]) > this.h[c + k]) return false; return true; }
  rayGround(ox: number, oy: number, oz: number, dx: number, dy: number, dz: number, max: number): number {
    const g = this.ground!; let t = 0, prev = 0, d = oy - g.height(ox, oz); if (d < 0) return d > -.6 ? 0 : -1; const lim = Math.min(max, 9000);
    while (t < lim) { prev = t; t = Math.min(lim, t + clamp(d * .45, g.cell * .35, 45)); const x = ox + dx * t, z = oz + dz * t; d = oy + dy * t - g.height(x, z); if (d < 0) { let a = prev, b = t; for (let i = 0; i < 9; i++) { const m = (a + b) / 2; if (oy + dy * m < g.height(ox + dx * m, oz + dz * m)) b = m; else a = m; } return (a + b) / 2; } if (dy > 0 && oy + dy * t > 1200) return -1; } return -1;
  }
  /** Quick yes or no: is the straight line between two points free? */
  private tmp = newHit();
  clear(ax: number, ay: number, az: number, bx: number, by: number, bz: number, mask: number = F.sight, skip: unknown = null, slack = .1): boolean { const dx = bx - ax, dy = by - ay, dz = bz - az, L = Math.hypot(dx, dy, dz); if (L < .01) return true; return !this.ray(ax, ay, az, dx / L, dy / L, dz / L, L - slack, mask, this.tmp, skip) || this.tmp.t >= L - slack; }
  /** Highest thing to stand on under (x, z), looking down from `top` no further than `depth`. */
  floor(x: number, z: number, top: number, depth: number, skip: unknown = null): number {
    const g = this.ground ? this.ground.height(x, z) : -1e9; let best = g <= top ? g : -1e9; if (this.ray(x, top, z, 0, -1, 0, depth, F.move, this.tmp, skip, false) && this.tmp.y > best) best = this.tmp.y; return best;
  }
  /** Pushes a vertical capsule (feet at y) out of everything it overlaps. Returns true if anything was touched. */
  push(p: { x: number; y: number; z: number }, r: number, y0: number, y1: number, skip: unknown = null, skip2: unknown = null): boolean {
    let any = false;
    for (let it = 0; it < 4; it++) {
      let moved = false;
      const solve = (cx: number, cy: number, cz: number, A: ArrayLike<number>, o: number, hx: number, hy: number, hz: number) => {
        if (r > 1 && A[o + 4] > .98 && cy + hy < p.y + .35) return; // a vehicle rolls over kerbs and the edges of a bridge
        // closest approach between the capsule's core segment and the box, found by ternary search (the distance is convex)
        const X = p.x - cx, Z = p.z - cz; if (r > 1 && A[o + 4] > .90 && A[o + 4] < .9995) { /* a slab to drive up: only what stands above its near edge is a wall */ const Y = p.y + y0 - cy, u = clamp(A[o] * X + A[o + 1] * Y + A[o + 2] * Z, -hx, hx), w = clamp(A[o + 6] * X + A[o + 7] * Y + A[o + 8] * Z, -hz, hz); if (cy + A[o + 1] * u + A[o + 4] * hy + A[o + 7] * w < p.y + .7) return; } const f = (y: number) => { const Y = p.y + y - cy; const u = A[o] * X + A[o + 1] * Y + A[o + 2] * Z, v = A[o + 3] * X + A[o + 4] * Y + A[o + 5] * Z, w = A[o + 6] * X + A[o + 7] * Y + A[o + 8] * Z; const a = Math.max(Math.abs(u) - hx, 0), b = Math.max(Math.abs(v) - hy, 0), c = Math.max(Math.abs(w) - hz, 0); return a * a + b * b + c * c; };
        let a = y0, b = y1; for (let k = 0; k < 9; k++) { const m = a + (b - a) / 3, n = b - (b - a) / 3; if (f(m) < f(n)) b = n; else a = m; } const y = (a + b) / 2; const d2 = f(y); if (d2 >= r * r) return;
        const Y = p.y + y - cy; const u = A[o] * X + A[o + 1] * Y + A[o + 2] * Z, v = A[o + 3] * X + A[o + 4] * Y + A[o + 5] * Z, w = A[o + 6] * X + A[o + 7] * Y + A[o + 8] * Z; let nu = u - clamp(u, -hx, hx), nv = v - clamp(v, -hy, hy), nw = w - clamp(w, -hz, hz), pen: number;
        if (d2 > 1e-8) { const d = Math.sqrt(d2); nu /= d; nv /= d; nw /= d; pen = r - d; } else { const px = hx - Math.abs(u), py = hy - Math.abs(v), pz = hz - Math.abs(w); nu = nv = nw = 0; if (px < pz && px < py * 3) { nu = Math.sign(u) || 1; pen = px + r; } else if (pz < py * 3) { nw = Math.sign(w) || 1; pen = pz + r; } else { nv = Math.sign(v) || 1; pen = py + r; } }
        const wx = A[o] * nu + A[o + 3] * nv + A[o + 6] * nw, wy = A[o + 1] * nu + A[o + 4] * nv + A[o + 7] * nw, wz = A[o + 2] * nu + A[o + 5] * nv + A[o + 8] * nw; const hl = Math.hypot(wx, wz);
        if (hl < .25) return; // floors and ceilings are handled by the ground check
        const k = Math.min(pen / hl, r + .3); p.x += wx / hl * k; p.z += wz / hl * k; void wy; moved = any = true;
      };
      this.near(p.x, p.z, r + .1, i => { if (this.fl[i] & F.move) { const c = i * 3; solve(this.c[c], this.c[c + 1], this.c[c + 2], this.a, i * 9, this.h[c], this.h[c + 1], this.h[c + 2]); } });
      for (const m of this.movers) { if (m.off || m.soft || m.owner === skip || skip2 && m.owner === skip2 || Math.abs(m.x - p.x) > m.r + r || Math.abs(m.z - p.z) > m.r + r) continue; const R = m.m; for (const b of m.boxes) solve(m.x + R[0] * b[0] + R[3] * b[1] + R[6] * b[2], m.y + R[1] * b[0] + R[4] * b[1] + R[7] * b[2], m.z + R[2] * b[0] + R[5] * b[1] + R[8] * b[2], R, 0, b[3], b[4], b[5]); }
      if (!moved) break;
    }
    return any;
  }
  /** Is there room for a capsule here? */
  room(x: number, y: number, z: number, r: number, y0: number, y1: number, skip: unknown = null, skip2: unknown = null): boolean { const p = { x, y, z }; return !this.push(p, r, y0, y1, skip, skip2) || Math.hypot(p.x - x, p.z - z) < .02; }
}
