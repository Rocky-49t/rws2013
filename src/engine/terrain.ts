/** Draws the landscape: a quadtree of instanced grid patches that morph between levels, textured by splat map and slope. */
import * as THREE from 'three';
import { COMMON, LIGHTING, LAYERS_GLSL } from './glsl';
import { LAYER } from './models';
import { Q } from './quality';
import { trackMaterial, untrackMaterial } from './solid';
import { U, qualityDefines } from './uniforms';
import type { Culler, Gfx } from './gfx';
import type { HeightMap } from '../world/height';
import { hexRgb } from '../core/math';

/** Six ground surfaces: base, then the four splat channels, then steep slopes. */
export interface GroundLook { layers: [string, string, string, string, string, string]; tints: [string, string, string, string, string, string]; tiles?: number[]; strata?: number; far?: string }

const VERT = /* glsl */ `
${COMMON}
uniform highp sampler2D uHgt; uniform vec4 uHS; uniform float uK, uGN; attribute vec4 iPatch; varying vec3 vW;
vec2 smp(ivec2 p){ vec4 t = texelFetch(uHgt, p, 0); return vec2((t.r*255.*256. + t.g*255.)/65535., t.b); }
vec2 hgt(vec2 w){ vec2 g = clamp((w/uHS.w+.5)*(uHS.z-1.), vec2(0.), vec2(uHS.z-1.001)); vec2 i = floor(g), f = g-i; ivec2 p = ivec2(i); vec2 r = mix(mix(smp(p), smp(p+ivec2(1,0)), f.x), mix(smp(p+ivec2(0,1)), smp(p+ivec2(1,1)), f.x), f.y); return vec2(r.x*uHS.x + uHS.y, r.y); }
void main(){
  vec2 g = position.xz; vec2 w = iPatch.xy + g/uGN*iPatch.z; float y = hgt(w).x; float d = distance(vec3(w.x,y,w.y), uCam); float s = iPatch.z*uK; float k = smoothstep(s*1.42, s*1.94, d);
  g -= fract(g*.5)*2.*k; w = iPatch.xy + g/uGN*iPatch.z; vec2 h = hgt(w); y = h.x - h.y*.10; 
  vec2 o = max(abs(w) - uHS.w*.5, 0.); float out_ = length(o); y += (vnoise(w*.0021)-.5)*min(out_*.12, 60.) + (vnoise(w*.009)-.5)*min(out_*.03, 9.);
  vW = vec3(w.x, y, w.y); gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.);
}`;
const FRAG = /* glsl */ `
${COMMON}
${LIGHTING}
${LAYERS_GLSL}
uniform sampler2D uSplat; uniform vec4 uTL[6]; uniform float uTile[6]; uniform float uStrata; uniform vec4 uHS; varying vec3 vW;
vec3 gA; vec2 gN; float gR, gW;
void lay(int i, float w, vec2 p, vec2 dx, vec2 dy, float far){
  if (w < .025) return; float t = 1./uTile[i]; float L = uTL[i].w; vec3 a = textureGrad(uAlb, vec3(p*t, L), dx*t, dy*t).rgb, m = textureGrad(uNrm, vec3(p*t, L), dx*t, dy*t).rgb;
  #if Q > 0
  { float q = t*.217; vec3 a2 = textureGrad(uAlb, vec3(p.yx*q, L), dx.yx*q, dy.yx*q).rgb, m2 = textureGrad(uNrm, vec3(p.yx*q, L), dx.yx*q, dy.yx*q).rgb; float k = .5 + .5*far; a = mix(a, a2, k); m = mix(m, vec3(m2.gr, m2.b), k*.85); }
  #endif
  float l = dot(a, vec3(.33)); w *= .35 + l*1.3; w = w*w; vec3 c = uTL[i].rgb; gA += c*c*a*2.*w; gN += (m.rg*2.-1.)*w; gR += m.b*w; gW += w;
}
void main(){
  vec4 ts = terrShade(vW); vec2 e = abs(vW.xz)/uHS.w*2.; float inside = step(max(e.x, e.y), 1.); vec3 gn; gn.xz = (ts.rg*2.-1.)*inside; gn.y = sqrt(max(.02, 1.-dot(gn.xz, gn.xz)));
  float dist = distance(vW, uCam); vec4 sp = texture2D(uSplat, vW.xz/uHS.w+.5); float nz = vnoise(vW.xz*.31)*.6 + vnoise(vW.xz*1.27)*.4; float big = vnoise(vW.xz*.0062)*.6 + vnoise(vW.xz*.023)*.4;
  sp = smoothstep(vec4(.18), vec4(.82), sp + (nz-.5)*.42*step(.02, sp)); float cl = smoothstep(.80, .66, gn.y + (nz-.5)*.14);
  float base = max(0., 1.-sp.r-sp.g-sp.b-sp.a); vec2 p = vW.xz, dx = dFdx(p), dy = dFdy(p); float far = smoothstep(18., 95., dist);
  gA = vec3(0); gN = vec2(0); gR = 0.; gW = 1e-4; float g = 1.-cl;
  #if Q == 0
  float m0 = max(base, max(max(sp.r, sp.g), max(sp.b, sp.a)))*.5; p *= dist > 60. ? .22 : 1.; dx *= dist > 60. ? .22 : 1.; dy *= dist > 60. ? .22 : 1.;
  lay(0, base*g*step(m0, base), p, dx, dy, 0.); lay(1, sp.r*g*step(m0, sp.r), p, dx, dy, 0.); lay(2, sp.g*g*step(m0, sp.g), p, dx, dy, 0.); lay(3, sp.b*g*step(m0, sp.b), p, dx, dy, 0.); lay(4, sp.a*g*step(m0, sp.a), p, dx, dy, 0.);
  #else
  lay(0, base*g, p, dx, dy, far); lay(1, sp.r*g, p, dx, dy, far); lay(2, sp.g*g, p, dx, dy, far); lay(3, sp.b*g, p, dx, dy, far); lay(4, sp.a*g, p, dx, dy, far);
  #endif
  vec3 dn = vec3(gN.x, 0., gN.y);
  if (cl > .02) { vec3 an = abs(gn); vec2 q = an.x > an.z ? vW.zy : vW.xy; vec2 a = dFdx(vW.xy), b = dFdy(vW.xy), c = dFdx(vW.zy), d = dFdy(vW.zy); vec2 qx = an.x > an.z ? c : a, qy = an.x > an.z ? d : b; vec2 on = gN; gN = vec2(0); lay(5, cl, q, qx, qy, far); vec2 cn = gN; dn = an.x > an.z ? vec3(on.x, cn.y, on.y + cn.x) : vec3(on.x + cn.x, cn.y, on.y); }
  Surf s; s.alb = gA/gW; s.rough = .5 + .5*sat(gR/gW); s.metal = 0.; s.emis = vec3(0); s.trans = 0.;
  s.alb *= .66 + big*.64; s.alb = mix(s.alb, s.alb*vec3(1.08,.96,.82), vnoise(vW.xz*.0031+7.)); { float rp = vnoise(vec2(vW.x*.9+vW.z*.35+vnoise(vW.xz*.12)*3., vW.z*.10)); s.alb *= 1. - .10*rp*base*(1.-far); } 
  if (uStrata > 0.) { float b = vnoise(vec2(vW.y*.23 + vnoise(vW.xz*.01)*2.5, 3.)); s.alb *= mix(1., .66 + b*.62, uStrata*smoothstep(.93, .72, gn.y)); }
  float sn = uSnow.z > 0. ? snowAt(vW, gn.y, nz*.7 + big*.3 + (dot(gA/gW, vec3(.33))-.15)*.5) : 0.; sn *= 1. - .75*sat(sp.b*1.4); if (sn > .01) { sn = smoothstep(.15, .75, sn); s.alb = mix(s.alb, vec3(.74,.78,.84)*(.90 + .14*nz), sn); s.rough = mix(s.rough, .82, sn); dn *= 1. - .72*sn; s.trans = .12*sn; }
  float k = 1. - .72*smoothstep(30., 260., dist); s.n = normalize(gn + dn/gW*k*.95); s.ao = mix(ts.a, 1., 1.-inside); wetten(s, vW, gn, dot(gA/gW, vec3(.33))*1.6, 1., dist, 1.);
  vec3 c = shade(s, vW, gn, dist, mix(1., ts.b, inside)); c = applyFog(c, vW); gl_FragColor = vec4(c, 1.);
}`;

export class Terrain implements Culler {
  mesh: THREE.Mesh; private mat: THREE.ShaderMaterial; private geo: THREE.InstancedBufferGeometry; private buf: THREE.InstancedBufferAttribute; private n = 0; private mm: { lo: Float32Array; hi: Float32Array; n: number }[] = []; hg: THREE.DataTexture; /** Height range, lowest point, samples, size. */ hs = new THREE.Vector4(); private sp: THREE.DataTexture; private shadeTex: THREE.DataTexture; private levels: number; private leaf: number; private lo = 1e9; private hi = -1e9; private grid = 0;
  constructor(private gfx: Gfx, public map: HeightMap, look: GroundLook, sun: ArrayLike<number>) {
    const { n, h, size, m } = map; for (let i = 0; i < h.length; i++) { if (h[i] < this.lo) this.lo = h[i]; if (h[i] > this.hi) this.hi = h[i]; } const R = Math.max(1, this.hi - this.lo); this.hs.set(R, this.lo, n, size); const d = new Uint8Array(n * n * 4); for (let i = 0; i < n * n; i++) { const v = Math.round((h[i] - this.lo) / R * 65535); d[i * 4] = v >> 8; d[i * 4 + 1] = v & 255; d[i * 4 + 2] = map.road[i]; d[i * 4 + 3] = 255; }
    this.hg = new THREE.DataTexture(d, n, n, THREE.RGBAFormat); this.hg.needsUpdate = true; this.sp = new THREE.DataTexture(map.splat as any, m, m, THREE.RGBAFormat); this.sp.minFilter = THREE.LinearMipmapLinearFilter; this.sp.magFilter = THREE.LinearFilter; this.sp.generateMipmaps = true; this.sp.needsUpdate = true;
    this.shadeTex = new THREE.DataTexture(map.shade(sun) as any, n, n, THREE.RGBAFormat); this.shadeTex.minFilter = THREE.LinearMipmapLinearFilter; this.shadeTex.magFilter = THREE.LinearFilter; this.shadeTex.generateMipmaps = true; this.shadeTex.anisotropy = 4; this.shadeTex.needsUpdate = true; U.uTerrShade.value = this.shadeTex; const half = map.cell * .5; U.uTerrMap.value.set(-size / 2 - half, -size / 2 - half, 1 / (size + 2 * half), 1 / (size + 2 * half));
    const mean = (l: string, t: string) => { const c = hexRgb(t); return new THREE.Vector4(c[0], c[1], c[2], LAYER[l]); };
    this.mat = trackMaterial(new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, defines: { ...qualityDefines(), GROUND: 1 }, uniforms: { ...U, uHgt: { value: this.hg }, uHS: { value: new THREE.Vector4(R, this.lo, n, size) }, uK: { value: 2 }, uGN: { value: 32 }, uSplat: { value: this.sp }, uTL: { value: look.layers.map((l, i) => mean(l, look.tints[i])) }, uTile: { value: look.tiles ?? [3.2, 3, 5, 3, 3.4, 11] }, uStrata: { value: look.strata ?? 0 } } }));
    this.levels = 0; this.leaf = 1; this.geo = new THREE.InstancedBufferGeometry(); this.buf = new THREE.InstancedBufferAttribute(new Float32Array(4 * 900), 4); this.buf.setUsage(THREE.DynamicDrawUsage); this.mesh = new THREE.Mesh(this.geo, this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 500; this.setup(); gfx.add(this.mesh); gfx.cullers.add(this);
  }
  /** Rebuilds the patch grid. Call again after changing the preset. */
  setup() {
    const N = Q.terrainQuad; this.grid = N; const { cell, n } = this.map; let L = 0, s = N * cell; while (s < this.map.size * 2.6) { s *= 2; L++; } this.levels = L; this.leaf = N * cell; this.mat.uniforms.uK.value = Q.terrainLod; this.mat.uniforms.uGN.value = N;
    const v = new Float32Array((N + 1) ** 2 * 3), ix: number[] = []; for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) { const k = (j * (N + 1) + i) * 3; v[k] = i; v[k + 2] = j; } for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const a = j * (N + 1) + i, b = a + N + 1; if ((i + j) & 1) ix.push(a, b, a + 1, a + 1, b, b + 1); else ix.push(a, b, b + 1, a, b + 1, a + 1); }
    this.geo.dispose(); this.geo = new THREE.InstancedBufferGeometry(); this.geo.setAttribute('position', new THREE.BufferAttribute(v, 3)); this.geo.setIndex(ix); this.geo.setAttribute('iPatch', this.buf); this.mesh.geometry = this.geo;
    // height range per quadtree node, so culling is tight
    this.mm = []; const w = Math.pow(2, L), S = this.leaf * w / 2; const lo = new Float32Array(w * w).fill(1e9), hi = new Float32Array(w * w).fill(-1e9), h = this.map.h; const half = this.map.size / 2;
    for (let j = 0; j < n; j++) { const b = Math.min(w - 1, Math.floor((j * cell - half + S) / this.leaf)); for (let i = 0; i < n; i++) { const a = Math.min(w - 1, Math.floor((i * cell - half + S) / this.leaf)), k = b * w + a, y = h[j * n + i]; if (y < lo[k]) lo[k] = y; if (y > hi[k]) hi[k] = y; } } for (let k = 0; k < w * w; k++) if (lo[k] > hi[k]) { lo[k] = this.lo - 30; hi[k] = this.hi + 30; } this.mm.push({ lo, hi, n: w });
    for (let l = 1; l <= L; l++) { const p = this.mm[l - 1], q = p.n / 2, a = new Float32Array(q * q), b = new Float32Array(q * q); for (let j = 0; j < q; j++) for (let i = 0; i < q; i++) { const k = j * 2 * p.n + i * 2; a[j * q + i] = Math.min(p.lo[k], p.lo[k + 1], p.lo[k + p.n], p.lo[k + p.n + 1]); b[j * q + i] = Math.max(p.hi[k], p.hi[k + 1], p.hi[k + p.n], p.hi[k + p.n + 1]); } this.mm.push({ lo: a, hi: b, n: q }); }
  }
  cull(pass: number, P: THREE.Plane[], cam: THREE.Vector3, zoom: number) {
    if (pass) return; if (this.grid !== Q.terrainQuad) this.setup(); this.n = 0; const K = Q.terrainLod / Math.max(.35, Math.min(1, zoom)), S = this.leaf * Math.pow(2, this.levels) / 2, a = this.buf.array as Float32Array; this.mat.uniforms.uK.value = K;
    const rec = (l: number, i: number, j: number) => {
      const s = this.leaf * Math.pow(2, l), x = i * s - S, z = j * s - S, m = this.mm[l], lo = m.lo[j * m.n + i] - 3, hi = m.hi[j * m.n + i] + 1; for (let p = 0; p < 6; p++) { const n = P[p].normal; if (n.x * (n.x > 0 ? x + s : x) + n.y * (n.y > 0 ? hi : lo) + n.z * (n.z > 0 ? z + s : z) + P[p].constant < 0) return; }
      const dx = Math.max(x - cam.x, 0, cam.x - x - s), dy = Math.max(lo - cam.y, 0, cam.y - hi), dz = Math.max(z - cam.z, 0, cam.z - z - s);
      if (l > 0 && Math.sqrt(dx * dx + dy * dy + dz * dz) < s * K) { rec(l - 1, i * 2, j * 2); rec(l - 1, i * 2 + 1, j * 2); rec(l - 1, i * 2, j * 2 + 1); rec(l - 1, i * 2 + 1, j * 2 + 1); return; } if (this.n < 900) { a.set([x, z, s, l], this.n++ * 4); }
    }; rec(this.levels, 0, 0); this.geo.instanceCount = this.n; this.buf.clearUpdateRanges(); this.buf.addUpdateRange(0, this.n * 4); this.buf.needsUpdate = true;
  }
  dispose() { this.gfx.cullers.delete(this); this.gfx.remove(this.mesh); this.geo.dispose(); untrackMaterial(this.mat); this.hg.dispose(); this.sp.dispose(); this.shadeTex.dispose(); }
}
