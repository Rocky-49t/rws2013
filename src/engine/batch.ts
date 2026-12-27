/**
 * Instanced drawing. A Batch draws every copy of one model with one call per level of detail, and picks what is
 * visible for the main view and for each shadow cascade. A RigBatch adds animated nodes or bones per copy.
 */
import * as THREE from 'three';
import type { Culler, Gfx } from './gfx';
import type { ModelDef } from './models';
import { Q } from './quality';
import { solidMaterial, untrackMaterial } from './solid';

export class Item {
  x = 0; y = 0; z = 0; s = 1; qx = 0; qy = 0; qz = 0; qw = 1; r = 1; g = 1; b = 1; a = 1; row = 0; mask = 0; visible = true; shadow = true; /** Below 1, simpler models are used sooner. */ lod = 1;
  /** World-space bounding sphere, refreshed by `Batch.touch`. */
  cx = 0; cy = 0; cz = 0; cr = 1; idx = -1;
  yaw(a: number) { this.qx = this.qz = 0; this.qy = Math.sin(a / 2); this.qw = Math.cos(a / 2); return this; }
  at(x: number, y: number, z: number) { this.x = x; this.y = y; this.z = z; return this; }
}
const STRIDE = 14;
interface Slot { mesh: THREE.Mesh; geo: THREE.InstancedBufferGeometry; buf: THREE.InstancedInterleavedBuffer; n: number }
const mats: Record<string, THREE.ShaderMaterial> = {};
const shared = (k: string, o: Parameters<typeof solidMaterial>[0]) => mats[k] ??= solidMaterial(o);

const INST = ['iPos', 'iRot', 'iTint', 'iRow'];
export class Batch implements Culler {
  items: Item[] = []; protected slots = new Map<number, Slot>(); protected mat: THREE.Material; protected dep: THREE.Material; private bx: number; private by: number; private bz: number; private br: number;
  /** Multiplies the distance at which this model drops detail or disappears. */
  far = 1; detail = 1; casts = true; shadowMin = 0; protected own: THREE.ShaderMaterial[] = [];
  constructor(protected gfx: Gfx, public def: ModelDef, rig?: { value: THREE.DataTexture | null }, protected view = false) {
    if (rig) { this.mat = solidMaterial({ kind: 'rig', skinned: def.skinned, bones: rig, view }); this.dep = solidMaterial({ kind: 'rig', skinned: def.skinned, bones: rig, depth: true }); this.own.push(this.mat as any, this.dep as any); } else { this.mat = shared('inst', { kind: 'inst' }); this.dep = shared('instd', { kind: 'inst', depth: true }); }
    const s = def.lods[0].boundingSphere!; this.bx = s.center.x; this.by = s.center.y; this.bz = s.center.z; this.br = s.radius; gfx.cullers.add(this);
  }
  add(i = new Item()): Item { i.idx = this.items.length; this.items.push(i); this.touch(i); return i; }
  remove(i: Item) { if (i.idx < 0 || this.items[i.idx] !== i) return; const l = this.items.pop()!; if (l !== i) { this.items[i.idx] = l; l.idx = i.idx; } i.idx = -1; }
  /** Call after moving an item. */
  touch(i: Item) { const { qx, qy, qz, qw } = i, x = this.bx, y = this.by, z = this.bz; const tx = 2 * (qy * z - qz * y), ty = 2 * (qz * x - qx * z), tz = 2 * (qx * y - qy * x); i.cx = i.x + (x + qw * tx + qy * tz - qz * ty) * i.s; i.cy = i.y + (y + qw * ty + qz * tx - qx * tz) * i.s; i.cz = i.z + (z + qw * tz + qx * ty - qy * tx) * i.s; i.cr = this.br * i.s; }
  protected slot(pass: number, lod: number): Slot {
    const k = pass * 4 + lod; let s = this.slots.get(k); if (s) return s; const geo = this.shell(lod);
    const buf = new THREE.InstancedInterleavedBuffer(new Float32Array(STRIDE * 8), STRIDE); buf.setUsage(THREE.DynamicDrawUsage); this.bind(geo, buf); geo.instanceCount = 0;
    const mesh = new THREE.Mesh(geo, pass ? this.dep : this.mat); mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; mesh.visible = false; (pass ? this.gfx.shadowScene : this.gfx.scene).add(mesh); s = { mesh, geo, buf, n: 0 }; this.slots.set(k, s); return s;
  }
  /** A geometry that borrows the model's own buffers. They belong to the model, so they must be let go before disposing. */
  private shell(lod: number) { const src = this.def.lods[lod], geo = new THREE.InstancedBufferGeometry(); for (const [n, a] of Object.entries(src.attributes)) geo.setAttribute(n, a); geo.setIndex(src.index); return geo; }
  private loose(geo: THREE.InstancedBufferGeometry) { for (const n of Object.keys(geo.attributes)) if (!INST.includes(n)) geo.deleteAttribute(n); geo.setIndex(null); geo.dispose(); }
  private bind(geo: THREE.InstancedBufferGeometry, b: THREE.InstancedInterleavedBuffer) { geo.setAttribute('iPos', new THREE.InterleavedBufferAttribute(b, 4, 0)); geo.setAttribute('iRot', new THREE.InterleavedBufferAttribute(b, 4, 4)); geo.setAttribute('iTint', new THREE.InterleavedBufferAttribute(b, 4, 8)); geo.setAttribute('iRow', new THREE.InterleavedBufferAttribute(b, 2, 12)); }
  cull(pass: number, P: THREE.Plane[], cam: THREE.Vector3, zoom: number, range: number) {
    for (const [k, s] of this.slots) { s.n = 0; if (k >> 2 !== pass) { if (pass) s.mesh.visible = false; } }
    if (pass && !this.casts) return this.finish(pass); const nl = this.def.lods.length, L0 = 7 * Q.lodBias * this.detail, L1 = 26 * Q.lodBias * this.detail, cut = 285 * Q.propDist * this.far; const cx = cam.x, cy = cam.y, cz = cam.z;
    for (const i of this.items) {
      if (!i.visible || (pass && !i.shadow)) continue; const X = i.cx, Y = i.cy, Z = i.cz, r = i.cr; const d = Math.sqrt((X - cx) ** 2 + (Y - cy) ** 2 + (Z - cz) ** 2) * zoom; const m = this.view ? 0 : Math.max(0, d - r) / r; if (m > cut) continue; if (pass && (d - r > range * 2.4 || r < this.shadowMin)) continue;
      let out = false; if (!this.view) for (let p = 0; p < 6; p++) { if (pass && p === 5) continue; const n = P[p]; if (n.normal.x * X + n.normal.y * Y + n.normal.z * Z + n.constant < -r) { out = true; break; } } if (out) continue;
      let l = m < L0 * i.lod ? 0 : m < L1 * i.lod ? 1 : 2; if (pass) l = i.lod < 1 ? 2 : l + (Q.level < 3 || pass > 1 ? 1 : 0); if (l >= nl) l = nl - 1; const s = this.slot(pass, l); let a = s.buf.array as Float32Array; const o = s.n * STRIDE;
      if (o + STRIDE > a.length) { const b = new THREE.InstancedInterleavedBuffer(new Float32Array(a.length * 2), STRIDE); (b.array as Float32Array).set(a); b.setUsage(THREE.DynamicDrawUsage); const g = this.shell(l); this.bind(g, b); this.loose(s.geo); s.geo = s.mesh.geometry = g; s.buf = b; a = b.array as Float32Array; }
      a[o] = i.x; a[o + 1] = i.y; a[o + 2] = i.z; a[o + 3] = i.s; a[o + 4] = i.qx; a[o + 5] = i.qy; a[o + 6] = i.qz; a[o + 7] = i.qw; a[o + 8] = i.r; a[o + 9] = i.g; a[o + 10] = i.b; a[o + 11] = i.a; a[o + 12] = i.row; a[o + 13] = i.mask; s.n++;
    }
    this.finish(pass);
  }
  private finish(pass: number) { for (const [k, s] of this.slots) if (k >> 2 === pass) { s.mesh.visible = s.n > 0; s.geo.instanceCount = s.n; if (s.n) { s.buf.clearUpdateRanges(); s.buf.addUpdateRange(0, s.n * STRIDE); s.buf.needsUpdate = true; } } }
  dispose() { this.gfx.cullers.delete(this); for (const s of this.slots.values()) { s.mesh.removeFromParent(); this.loose(s.geo); } this.slots.clear(); for (const m of this.own) untrackMaterial(m); this.items.length = 0; }
}

/** Copies with moving parts. Every row of the bone texture holds one pose; several items may share a row (crowds do). */
export class RigBatch extends Batch {
  readonly nb: number; readonly w: number; data: Float32Array; private tex: THREE.DataTexture; private free: number[] = []; private uni: { value: THREE.DataTexture | null }; private dirty = false;
  constructor(gfx: Gfx, def: ModelDef, public rows = 16, view = false) {
    const uni = { value: null as THREE.DataTexture | null }; super(gfx, def, uni, view); this.uni = uni; this.nb = def.nodes.length; this.w = this.nb * 3 + 1; this.data = new Float32Array(this.w * rows * 4); this.tex = this.make(); for (let i = rows - 1; i >= 0; i--) { this.free.push(i); this.rest(i); }
  }
  private make() { const t = new THREE.DataTexture(this.data as any, this.w, this.rows, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; this.uni.value = t; return t; }
  alloc(): number { if (!this.free.length) { const old = this.data, r = this.rows; this.rows *= 2; this.data = new Float32Array(this.w * this.rows * 4); this.data.set(old); this.tex.dispose(); this.tex = this.make(); for (let i = this.rows - 1; i >= r; i--) this.free.push(i); } const r = this.free.pop()!; this.rest(r); return r; }
  release(r: number) { this.free.push(r); }
  rest(row: number) { const o = row * this.w * 4; this.data.fill(0, o, o + this.w * 4); for (let b = 0; b < this.nb; b++) { this.data[o + b * 12] = 1; this.data[o + b * 12 + 5] = 1; this.data[o + b * 12 + 10] = 1; } this.dirty = true; }
  /** Stores the two scrolling-belt offsets of a tracked vehicle. */
  scroll(row: number, l: number, r: number) { const o = (row * this.w + this.w - 1) * 4; this.data[o] = l; this.data[o + 1] = r; this.dirty = true; }
  /** Copies 12 floats per bone (three rows of a 3x4 matrix). */
  write(row: number, m: Float32Array) { this.data.set(m.subarray(0, this.nb * 12), row * this.w * 4); this.dirty = true; }
  cull(pass: number, P: THREE.Plane[], cam: THREE.Vector3, zoom: number, range: number) { if (this.dirty) { this.tex.needsUpdate = true; this.dirty = false; } super.cull(pass, P, cam, zoom, range); }
  dispose() { super.dispose(); this.tex.dispose(); }
}
