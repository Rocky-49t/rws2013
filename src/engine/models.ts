import * as THREE from 'three';
import layers from './layers.json';

export const BASE = ((import.meta as any).env?.BASE_URL ?? '/') + 'assets/';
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
/** Tests and build tools read files from disk instead of the network. */
let reader: ((path: string) => Promise<ArrayBuffer>) | undefined; export const setReader = (r?: typeof reader) => { reader = r; };
export async function fetchBin(path: string): Promise<ArrayBuffer> {
  if (reader) return reader(path);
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
    /* A smaller pack has a chessboard, which is also just a "board". */ if (n === 'board' && name === 'props') models.set('noticeboard', { ...models.get(n)!, name: 'noticeboard' });
  }
}
export function model(n: string): ModelDef { const m = models.get(n); if (!m) throw new Error(`Model not loaded: ${n}`); return m; }

