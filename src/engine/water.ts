/** Sea, harbor and canal: one mesh around the camera, lit by the same sun, sky and lamps as everything else, and the wakes boats leave on it. */
import * as THREE from 'three';
import { hexRgb } from '../core/math';
import type { HeightMap } from '../world/height';
import { WAVE_GLSL, type WaterLook } from '../world/waves';
import { COMMON, LAYERS_GLSL, LIGHTING } from './glsl';
import type { Gfx } from './gfx';
import { LAYER } from './models';
import { Q } from './quality';
import { trackMaterial, untrackMaterial } from './solid';
import { U, qualityDefines } from './uniforms';

const HEAD = /* glsl */ `uniform vec4 uSea; uniform float uSeaT; ${WAVE_GLSL}`;
const VERT = /* glsl */ `${COMMON} ${HEAD} uniform vec2 uAt; varying vec3 vW;
void main(){ vec2 w = position.xz + uAt; float d = length(position.xz); float k = 1. - smoothstep(260., 900., d); vW = vec3(w.x, uSea.x + waveAt(w, uSeaT).x * uSea.y * k, w.y); gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`;
const FRAG = /* glsl */ `${COMMON} ${LIGHTING} ${LAYERS_GLSL} ${HEAD}
uniform highp sampler2D uHgt; uniform vec4 uHS; uniform vec3 uDeep, uShal; uniform float uRip; varying vec3 vW;
float smp(ivec2 p){ vec4 t = texelFetch(uHgt, p, 0); return (t.r*255.*256. + t.g*255.)/65535.; }
float bed(vec2 w){ vec2 g = (w/uHS.w+.5)*(uHS.z-1.); if (g.x < 0. || g.y < 0. || g.x > uHS.z-1. || g.y > uHS.z-1.) return uSea.x - 14.; g = min(g, vec2(uHS.z-1.001)); vec2 i = floor(g), f = g-i; ivec2 p = ivec2(i); return mix(mix(smp(p), smp(p+ivec2(1,0)), f.x), mix(smp(p+ivec2(0,1)), smp(p+ivec2(1,1)), f.x), f.y)*uHS.x + uHS.y; }
vec2 rip(vec2 p){ return texture(uNrm, vec3(p, uRip)).rg*2.-1.; }
void main(){
  float dist = distance(vW, uCam); vec3 wv = waveAt(vW.xz, uSeaT); float near = 1. - smoothstep(30., 420., dist);
  vec2 d = rip(vW.xz*.062 + vec2(uSeaT*.011, uSeaT*.017)) * .55 + rip(vW.zx*.021 - vec2(uSeaT*.006, -uSeaT*.009)) * .60;
  #if Q > 0
  d += rip(vW.xz*vec2(.19,.17) + vec2(-uSeaT*.032, uSeaT*.021)) * .38 * near;
  #endif
  float chop = .10 + min(uSea.y, 1.)*.22; vec2 sl = wv.yz*uSea.y*(.35+.65*near) + d*chop*(.30+.70*near); vec3 n = normalize(vec3(-sl.x, 1., -sl.y)); bool below = uCam.y < vW.y; if (below) n = -n;
  float depth = max(vW.y - bed(vW.xz), 0.); vec3 V = normalize(uCam - vW); float nv = max(dot(n, V), .02);
  float path = depth / max(.30, abs(V.y)); float hide = 1. - exp(-path*uSea.z); vec3 body = mix(uShal, uDeep, 1. - exp(-depth*.32)); body += uShal*max(0., wv.x)*uSea.y*.35;
  // foam where the sea meets the land and on the crests
  float fn = vnoise(vW.xz*1.7 + uSeaT*.25)*.55 + vnoise(vW.xz*5.1 - uSeaT*.4)*.45; float lap = sin(uSeaT*.9 + vnoise(vW.xz*.12)*6.)*.10; float foam = smoothstep(.62 + lap, .05, depth + fn*.40) * smoothstep(.30, .62, fn); foam += smoothstep(.52, .95, wv.x + (fn-.5)*.5) * smoothstep(.35, 1.2, uSea.y) * .55 * uSea.w * near; foam = sat(foam);
  Surf s; s.alb = mix(body, vec3(.62,.66,.66), foam); s.n = n; s.metal = 0.; s.rough = mix(mix(.10, .30, smoothstep(20., 600., dist)), .8, foam); s.ao = 1.; s.emis = vec3(0); s.trans = 0.;
  vec4 ts = terrShade(vW); vec3 c = shade(s, vW, vec3(0.,1.,0.), dist, 1.); float F = .02 + .98*pow(1.-nv, 5.); float al = sat(max(hide, F*.9) + foam); if (below) { al = .80; c = c*.45 + body*.25; } else al *= smoothstep(0., .10, depth + .02);
  c = applyFog(c, vW); gl_FragColor = vec4(c, al);
}`;
const WVERT = /* glsl */ `${COMMON} ${HEAD} attribute vec4 iW; varying vec3 vW; varying vec3 vA; void main(){ vec2 w = position.xz; vW = vec3(w.x, uSea.x + waveAt(w, uSeaT).x*uSea.y + .035, w.y); vA = iW.xyz; gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); gl_Position.z -= .0004*gl_Position.w; }`;
const WFRAG = /* glsl */ `${COMMON} ${LIGHTING} varying vec3 vW; varying vec3 vA; void main(){ float e = 1.-abs(vA.x); float n = vnoise(vW.xz*1.3+uTime*.1)*.5 + vnoise(vW.xz*4.3-uTime*.2)*.5; float core = smoothstep(0., .5, e), rim = smoothstep(.0,.16,e)*smoothstep(.42,.20,e); float a = (core*smoothstep(.95,.10,vA.y)*.85 + rim*.6) * smoothstep(.24 + vA.y*.42, .66 + vA.y*.22, n + .22) * vA.z * (1.-vA.y); if (a < .01) discard; float d = distance(vW, uCam); float sv = uSunDir.y > 0. ? sunShadow(vW, vec3(0.,1.,0.), d) : 0.; vec3 c = vec3(.70,.74,.74)*(shAmbient(vec3(0.,1.,0.)) + uSunCol*max(uSunDir.y,0.)*sv/PI*1.6); 
  if (uLampMap.w > 0.) { vec2 lu = (vW.xz - uLampMap.xy) * uLampMap.z; if (lu.x > 0. && lu.y > 0. && lu.x < 1. && lu.y < 1.) c += texture2D(uLampTex, lu).rgb*uLampMap.w*.3; } gl_FragColor = vec4(applyFog(c, vW), sat(a)); }`;

interface Trail { p: { x: number; z: number; t: number; w: number; k: number; nx: number; nz: number }[]; seen: number }
const MAXT = 10, SEG = 46;
export class Water {
  private mesh: THREE.Mesh; private mat: THREE.ShaderMaterial; private wake: THREE.Mesh; private wmat: THREE.ShaderMaterial; private trails = new Map<object, Trail>(); private pos: THREE.BufferAttribute; private att: THREE.BufferAttribute; private sea = { value: new THREE.Vector4() }; private seaT = { value: 0 }; private at = { value: new THREE.Vector2() };
  constructor(private gfx: Gfx, public look: WaterLook, hm: HeightMap, hgt: THREE.Texture, hs: THREE.Vector4) {
    const R = Q.level > 1 ? 118 : Q.level ? 84 : 56, A = Q.level > 1 ? 144 : Q.level ? 104 : 72, p: number[] = [0, 0, 0], ix: number[] = []; for (let r = 1; r <= R; r++) { const d = r * (Q.level > 1 ? .8 : 1.2) * Math.exp(Math.pow(r / R, 1.6) * 4.6); for (let a = 0; a < A; a++) { const t = (a + (r & 1) * .5) / A * Math.PI * 2; p.push(Math.cos(t) * d, 0, Math.sin(t) * d); } }
    for (let a = 0; a < A; a++) ix.push(0, 1 + (a + 1) % A, 1 + a); for (let r = 0; r < R - 1; r++) for (let a = 0; a < A; a++) { const i = 1 + r * A, b = (a + 1) % A; ix.push(i + a, i + b, i + A + a, i + b, i + A + b, i + A + a); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); const D = hexRgb(look.deep), S = hexRgb(look.shallow); this.sea.value.set(look.y, look.amp, look.murk ?? .55, look.foam ?? 1);
    this.mat = trackMaterial(new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, defines: qualityDefines(), side: THREE.DoubleSide, transparent: true, depthWrite: true, uniforms: { ...U, uSea: this.sea, uSeaT: this.seaT, uAt: this.at, uHgt: { value: hgt }, uHS: { value: hs }, uDeep: { value: new THREE.Vector3(...D) }, uShal: { value: new THREE.Vector3(...S) }, uRip: { value: LAYER.sand } } })); this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 10; gfx.add(this.mesh);
    const N = MAXT * SEG * 2; this.pos = new THREE.BufferAttribute(new Float32Array(N * 3), 3).setUsage(THREE.DynamicDrawUsage) as THREE.BufferAttribute; this.att = new THREE.BufferAttribute(new Float32Array(N * 4), 4).setUsage(THREE.DynamicDrawUsage) as THREE.BufferAttribute; const w = new THREE.BufferGeometry(), wi: number[] = []; for (let t = 0; t < MAXT; t++) for (let i = 0; i < SEG - 1; i++) { const o = (t * SEG + i) * 2; wi.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); } w.setAttribute('position', this.pos); w.setAttribute('iW', this.att); w.setIndex(wi);
    this.wmat = trackMaterial(new THREE.ShaderMaterial({ vertexShader: WVERT, fragmentShader: WFRAG, defines: qualityDefines(), side: THREE.DoubleSide, transparent: true, depthWrite: false, uniforms: { ...U, uSea: this.sea, uSeaT: this.seaT } })); this.wake = new THREE.Mesh(w, this.wmat); this.wake.frustumCulled = false; this.wake.renderOrder = 11; gfx.add(this.wake); void hm;
  }
  set amp(v: number) { this.look.amp = v; this.sea.value.y = v; } get amp() { return this.look.amp; }
  /** Adds to the trail behind a boat, a swimmer or a splash. */
  mark(o: object, x: number, z: number, yaw: number, w: number, k: number) { let t = this.trails.get(o); if (!t) { if (this.trails.size >= MAXT) return; this.trails.set(o, t = { p: [], seen: 0 }); } t.seen = this.seaT.value; const l = t.p[t.p.length - 1], nx = Math.cos(yaw), nz = -Math.sin(yaw); if (l && Math.hypot(l.x - x, l.z - z) < Math.max(.7, w * .9)) return; t.p.push({ x, z, t: this.seaT.value, w, k, nx, nz }); if (t.p.length > SEG - 1) t.p.shift(); }
  step(time: number, cx: number, cz: number) {
    this.seaT.value = time; this.at.value.set(Math.round(cx / 2) * 2, Math.round(cz / 2) * 2); const P = this.pos.array as Float32Array, A = this.att.array as Float32Array; let k = 0; A.fill(0); let any = false;
    for (const [o, t] of this.trails) { while (t.p.length && time - t.p[0].t > 11) t.p.shift(); if (!t.p.length && time - t.seen > 1) { this.trails.delete(o); continue; } const n = t.p.length; if (n > 1) any = true; for (let i = 0; i < SEG; i++) { const q = t.p[Math.min(i, n - 1)], v = (k * SEG + i) * 2; if (!q) continue; const a = clamp01((time - q.t) / 11), w = q.w * (.5 + a * 5.2 * Math.min(1, q.k)); for (const s of [0, 1]) { const g = s ? 1 : -1, j = v + s; P[j * 3] = q.x + q.nx * w * g; P[j * 3 + 1] = 0; P[j * 3 + 2] = q.z + q.nz * w * g; A[j * 4] = g; A[j * 4 + 1] = a; A[j * 4 + 2] = i >= n ? 0 : q.k; } } if (++k >= MAXT) break; }
    this.wake.visible = any; if (any) { this.pos.needsUpdate = this.att.needsUpdate = true; }
  }
  dispose() { for (const m of [this.mesh, this.wake]) { this.gfx.remove(m); m.geometry.dispose(); } for (const m of [this.mat, this.wmat]) { untrackMaterial(m); m.dispose(); } }
}
const clamp01 = (x: number) => x < 0 ? 0 : x > 1 ? 1 : x;
