/** Flags, posters and signs: one mesh, one atlas. Flags wave in the vertex shader. */
import * as THREE from 'three';
import { COMMON, LIGHTING } from '../engine/glsl';
import { trackMaterial, untrackMaterial } from '../engine/solid';
import { U, qualityDefines } from '../engine/uniforms';
import { BASE } from '../engine/models';
import { Q } from '../engine/quality';
import type { Gfx } from '../engine/gfx';
import type { Sign } from '../world/maptypes';
import rects1 from '../world/signs.json';
import rects2 from '../world/signs2.json';
import rects3 from '../world/signs3.json';
import rects4 from '../world/signs4.json';
import rects5 from '../world/signs5.json';
import rects6 from '../world/signs6.json';
import rects7 from '../world/signs7.json'; import rects8 from '../world/signs8.json'; import rects9 from '../world/signs9.json';
import { RAD } from '../core/math';

const VERT = /* glsl */ `
${COMMON}
uniform vec3 uWind; attribute vec4 aS; varying vec3 vW, vN; varying vec2 vUv; varying float vL, vF;
void main(){ vec3 p = position, n = normal; vL = aS.z; vF = aS.x;
  if (aS.x > 0.) { float a = aS.x, ph = uTime*5.2 - a*7. + aS.w*9.; float k = a*.20*aS.y; float s = sin(ph)*.7 + sin(ph*1.7 + 1.3)*.3; p += n*s*k; p.y -= a*a*aS.y*.07 + sin(ph*.6)*k*.12; vec3 along = vec3(n.z, 0., -n.x); n = normalize(n - along*cos(ph)*.9*(.3+a)); }
  vW = p; vN = n; vUv = uv; gl_Position = projectionMatrix*viewMatrix*vec4(p, 1.); }`;
const FRAG = /* glsl */ `
${COMMON}
${LIGHTING}
uniform sampler2D uTex; uniform vec4 uDust; varying vec3 vW, vN; varying vec2 vUv; varying float vL, vF;
void main(){ vec3 n = normalize(vN); if (dot(n, uCam - vW) < 0.) { if (vF <= 0.) discard; n = -n; } vec3 t = texture2D(uTex, vUv).rgb; Surf s; s.alb = t*t*.86; float d = uDust.a*.45*vnoise(vW.xy*2.+vW.z); s.alb = mix(s.alb, uDust.rgb, d*(1.-vL)); s.n = n; s.rough = .62; s.metal = 0.; s.ao = 1.; s.emis = t*t*(vL > .5 ? 2.4 : vL); s.trans = .55*(1.-vL); 
  vec3 c = shade(s, vW, n, distance(vW, uCam), terrShade(vW).b); gl_FragColor = vec4(applyFog(c, vW), 1.); }`;
type Rects = Record<string, number[]>; /** The second sheet holds the palace and the bunker, the third an office wall, the fourth the side operations, the fifth to eighth the Ririqian campaign, the ninth everything that can be collected. They only load where they are seen. */ const SHEETS = [rects1, rects2, rects3, rects4, rects5, rects6, rects7, rects8, rects9] as unknown as Rects[], sheetOf = (img: string) => Math.max(0, SHEETS.findIndex(s => img in s));
/** Where a picture is: which file, and which part of it. */
export const signRect = (img: string) => { const k = sheetOf(img); return { url: `${BASE}signs${k ? k + 1 : ''}_hi.webp`, r: SHEETS[k][img] }; };
const atlas: (Promise<THREE.Texture> | null)[] = SHEETS.map(() => null), level = SHEETS.map(() => -1);
export function loadSigns(k = 0): Promise<THREE.Texture> { const hi = Q.level > 0 ? 1 : 0; if (!atlas[k] || level[k] !== hi) { level[k] = hi; atlas[k] = new THREE.TextureLoader().loadAsync(`${BASE}signs${k ? k + 1 : ''}_${hi ? 'hi' : 'lo'}.webp`).then(t => { t.colorSpace = THREE.NoColorSpace; t.anisotropy = hi ? 8 : 2; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.flipY = false; return t; }); } return atlas[k]!; }
/** Everything in the list, spread over the sheets it needs. */
export async function makeSigns(gfx: Gfx, list: Sign[]): Promise<Signs[]> { const out: Signs[] = []; for (let k = 0; k < SHEETS.length; k++) { const l = list.filter(s => sheetOf(s.img) === k); if (l.length || !k) out.push(new Signs(gfx, l, await loadSigns(k))); } return out; }
export const signsFor = async (gfx: Gfx, s: Sign) => new Signs(gfx, [s], await loadSigns(sheetOf(s.img)));
export class Signs {
  mesh: THREE.Mesh; private mat: THREE.ShaderMaterial; private ranges: { x: number; y: number; z: number; a: number; b: number }[] = [];
  constructor(private gfx: Gfx, list: Sign[], tex: THREE.Texture) {
    const p: number[] = [], n: number[] = [], u: number[] = [], a: number[] = [], ix: number[] = [];
    for (const s of list) {
      const r = SHEETS[sheetOf(s.img)][s.img]; if (!r) { console.warn('No such sign', s.img); continue; } const cp = Math.cos((s.pitch ?? 0) * RAD), sp = Math.sin((s.pitch ?? 0) * RAD), c = Math.cos(s.yaw * RAD), sn = Math.sin(s.yaw * RAD), start = p.length / 3, nx = s.flag ? 14 : 1, ny = s.flag ? 6 : 1, ph = Math.abs(s.x * .37 + s.z * .73) % 1;
      const quad = (flip: boolean) => { const o = p.length / 3; for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const U = i / nx, V = j / ny; let lx = s.flag ? U * s.w : (.5 - U) * s.w, lz = 0; if (flip) { lx = -lx; lz = .06; } let y = s.flag ? -V * s.h : (.5 - V) * s.h; if (s.pitch) { lz = y * sp; y *= cp; } p.push(s.x + lx * c + lz * sn, s.y + y, s.z - lx * sn + lz * c); n.push(-sn * cp * (flip ? -1 : 1), sp, -c * cp * (flip ? -1 : 1)); u.push(r[0] + U * r[2], r[1] + V * r[3]); a.push(s.flag ? Math.max(.001, U) : 0, s.w, +(s.lit ?? 0), ph); } for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const k = o + j * (nx + 1) + i; ix.push(k, k + nx + 1, k + 1, k + 1, k + nx + 1, k + nx + 2); } };
      quad(false); if (s.both) quad(true); this.ranges.push({ x: s.x, y: s.y, z: s.z, a: start, b: p.length / 3 });
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setAttribute('aS', new THREE.Float32BufferAttribute(a, 4)); g.setIndex(ix);
    this.mat = trackMaterial(new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, defines: qualityDefines(), uniforms: { ...U, uTex: { value: tex } }, side: THREE.DoubleSide })); this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; this.mesh.matrixAutoUpdate = false; this.mesh.renderOrder = 300; this.mesh.visible = ix.length > 0; gfx.add(this.mesh);
  }
  /** Moves everything up or down, for a flag on its rope. */
  lift(dy: number) { const p = this.mesh.geometry.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) p.setY(i, p.getY(i) + dy); p.needsUpdate = true; }
  /** Hides signs attached to something that has been destroyed. */
  hide(x: number, y: number, z: number, r: number) { const p = this.mesh.geometry.attributes.position as THREE.BufferAttribute; let any = false; for (const s of this.ranges) if (s.b > s.a && Math.hypot(s.x - x, (s.y - y) * .5, s.z - z) < r) { for (let i = s.a; i < s.b; i++) p.setXYZ(i, 0, -9999, 0); s.b = s.a; any = true; } if (any) p.needsUpdate = true; }
  dispose() { this.gfx.remove(this.mesh); this.mesh.geometry.dispose(); untrackMaterial(this.mat); }
}
