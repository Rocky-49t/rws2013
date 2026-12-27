import * as THREE from 'three';
import { KTX2Loader } from 'three/examples/jsm/loaders/KTX2Loader.js';
import { Q } from './quality';
import { U } from './uniforms';
import { BASE, fetchBin, layers } from './models';
export * from './models';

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
