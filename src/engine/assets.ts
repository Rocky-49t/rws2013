import * as THREE from 'three';
import { KTX2Loader } from 'three/examples/jsm/loaders/KTX2Loader.js';
import { Q } from './quality';
import { U } from './uniforms';
import layers from './layers.json';

export const BASE = import.meta.env.BASE_URL + 'assets/';
export interface ModelNode { n: string; p: number; t: [number, number, number] }
export interface ModelDef { name: string; lods: THREE.BufferGeometry[]; nodes: ModelNode[]; cols: number[][]; sockets: Record<string, number[]>; min: number[]; max: number[]; skinned: boolean; extra: any; radius: number }
export const models = new Map<string, ModelDef>();
export const LAYER: Record<string, number> = Object.fromEntries(layers.map((l, i) => [l.name, i]));
export { layers };

export async function gunzip(buf: ArrayBuffer): Promise<ArrayBuffer> {
  const u = new Uint8Array(buf); if (u[0] !== 0x1f || u[1] !== 0x8b) return buf; // some servers already decompress
  return new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
export type Progress = (loaded: number) => void; let onBytes: Progress | undefined; export const setProgress = (p?: Progress) => { onBytes = p; };
export async function fetchBin(path: string): Promise<ArrayBuffer> {
  let err: unknown; for (let i = 0; i < 3; i++) { try { const r = await fetch(BASE + path); if (!r.ok) throw new Error(`${r.status} ${path}`); const b = await r.arrayBuffer(); onBytes?.(b.byteLength); return b; } catch (e) { err = e; await new Promise(r => setTimeout(r, 400 * (i + 1))); } } throw err;
}
const packs = new Map<string, Promise<void>>();
export function loadPack(name: string): Promise<void> { let p = packs.get(name); if (!p) { p = parsePack(name); packs.set(name, p); p.catch(() => packs.delete(name)); } return p; }
async function parsePack(name: string) {
  const buf = await gunzip(await fetchBin(`models/${name}.pak`)); const hl = new DataView(buf).getUint32(0, true); const h = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hl))); const b0 = 4 + hl;
  for (const [n, d] of Object.entries<any>(h.models)) {
    const { lods, nodes, cols, sockets, min, max, ...extra } = d; const g = lods.map((l: any) => {
      const q = new Uint16Array(buf, b0 + l.pos, l.nv * 4), pos = new Float32Array(l.nv * 3); for (let i = 0; i < l.nv; i++) for (let k = 0; k < 3; k++) pos[i * 3 + k] = l.lo[k] + q[i * 4 + k] / 65535 * l.sc[k];
      const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(buf.slice(b0 + l.nrm, b0 + l.nrm + l.nv * 4)), 4, true)); geo.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(buf.slice(b0 + l.uv, b0 + l.uv + l.nv * 8)), 2));
      geo.setAttribute('aCol', new THREE.BufferAttribute(new Uint8Array(buf.slice(b0 + l.col, b0 + l.col + l.nv * 4)), 4, true)); geo.setAttribute('aDat', new THREE.BufferAttribute(new Uint8Array(buf.slice(b0 + l.dat, b0 + l.dat + l.nv * 4)), 4, false));
      if (l.bone !== undefined) geo.setAttribute('aBone', new THREE.BufferAttribute(new Uint8Array(buf.slice(b0 + l.bone, b0 + l.bone + l.nv * 4)), 4, false)); if (l.wgt !== undefined) geo.setAttribute('aWeight', new THREE.BufferAttribute(new Uint8Array(buf.slice(b0 + l.wgt, b0 + l.wgt + l.nv * 4)), 4, true));
      const wide = l.nv >= 65536; geo.setIndex(new THREE.BufferAttribute(wide ? new Uint32Array(buf.slice(b0 + l.idx, b0 + l.idx + l.ni * 4)) : new Uint16Array(buf.slice(b0 + l.idx, b0 + l.idx + l.ni * 2)), 1));
      const c = new THREE.Vector3((min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2); geo.boundingSphere = new THREE.Sphere(c, new THREE.Vector3(...(max as [number, number, number])).sub(c).length()); geo.boundingBox = new THREE.Box3(new THREE.Vector3(...(min as [number, number, number])), new THREE.Vector3(...(max as [number, number, number]))); return geo;
    });
    models.set(n, { name: n, lods: g, nodes, cols, sockets, min, max, skinned: lods[0].wgt !== undefined, extra, radius: g[0].boundingSphere.radius });
  }
}
export function model(n: string): ModelDef { const m = models.get(n); if (!m) throw new Error(`Model not loaded: ${n}`); return m; }

let ktx: KTX2Loader | null = null; let texLoaded = 0;
/** Loads the surface layers for the current quality level into two texture arrays. */
export async function loadLayers(r: THREE.WebGLRenderer) {
  if (texLoaded === Q.tex) return; ktx ??= new KTX2Loader().setTranscoderPath(BASE + 'basis/').detectSupport(r).setWorkerLimit(Q.level === 0 ? 2 : 4);
  const one = async (p: string) => { const u = URL.createObjectURL(new Blob([await fetchBin(p)])); try { return await ktx!.loadAsync(u) as THREE.CompressedTexture; } finally { URL.revokeObjectURL(u); } };
  const arr = async (k: string) => {
    const ts: THREE.CompressedTexture[] = new Array(layers.length); let next = 0; await Promise.all(Array.from({ length: 4 }, async () => { while (next < layers.length) { const i = next++; ts[i] = await one(`tex/${k}${String(i).padStart(2, '0')}_${Q.tex}.ktx2`); } }));
    const t0 = ts[0], n = t0.mipmaps!.length; const mips = Array.from({ length: n }, (_, m) => { const L = (t0.mipmaps![m] as any).data.byteLength, d = new Uint8Array(L * ts.length); ts.forEach((t, i) => { const s = (t.mipmaps![m] as any).data; d.set(new Uint8Array(s.buffer, s.byteOffset, s.byteLength), i * L); }); return { data: d, width: (t0.mipmaps![m] as any).width, height: (t0.mipmaps![m] as any).height }; });
    const a = new THREE.CompressedArrayTexture(mips as any, Q.tex, Q.tex, ts.length, t0.format, THREE.UnsignedByteType); a.wrapS = a.wrapT = THREE.RepeatWrapping; a.minFilter = THREE.LinearMipmapLinearFilter; a.magFilter = THREE.LinearFilter; a.anisotropy = Math.min(r.capabilities.getMaxAnisotropy(), Q.level === 0 ? 2 : Q.level === 1 ? 4 : 8); a.colorSpace = k === 'a' ? THREE.SRGBColorSpace : THREE.NoColorSpace; a.generateMipmaps = false; a.needsUpdate = true;
    a.onUpdate = () => { for (const m of a.mipmaps as any[]) m.data = null; a.onUpdate = null; }; // the GPU owns the pixels now
    ts.forEach(t => t.dispose()); return a;
  };
  const [a, n] = await Promise.all([arr('a'), arr('n')]); (U.uAlb.value as THREE.Texture | null)?.dispose(); (U.uNrm.value as THREE.Texture | null)?.dispose(); U.uAlb.value = a; U.uNrm.value = n; r.initTexture(a); r.initTexture(n); texLoaded = Q.tex;
}
