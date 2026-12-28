/** A small nuclear weapon, seen from far too close: the light, the cloud and the wall of dust that runs along the ground. */
import * as THREE from 'three';
import { COMMON, LIGHTING } from '../engine/glsl';
import type { Gfx } from '../engine/gfx';
import { Q } from '../engine/quality';
import { trackMaterial } from '../engine/solid';
import { qualityDefines, U } from '../engine/uniforms';
import { clamp } from '../core/math';
import type { Nuke } from '../game/scene';

const NOISE = /* glsl */ `
float h31(vec3 p){ p = fract(p*.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y)*p.z); }
float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(mix(h31(i), h31(i+vec3(1,0,0)), f.x), mix(h31(i+vec3(0,1,0)), h31(i+vec3(1,1,0)), f.x), f.y), mix(mix(h31(i+vec3(0,0,1)), h31(i+vec3(1,0,1)), f.x), mix(h31(i+vec3(0,1,1)), h31(i+vec3(1,1,1)), f.x), f.y), f.z); }
float bil(vec3 p){ return abs(n3(p)*2.-1.)*.56 + abs(n3(p*2.03+11.)*2.-1.)*.28 + abs(n3(p*4.1+5.)*2.-1.)*.16; }`;
const V = /* glsl */ `
#define VTX
${COMMON}
${LIGHTING}
${NOISE}
uniform float uT, uSpeed, uAz, uS; uniform vec3 uC; attribute vec3 aP; varying vec3 vW, vN, vO; varying float vK, vB, vV; varying vec4 vFog;
float grow(float s){ return 1.-exp(-uT/s); }
/* u: around, v: along the outline, k: 0 cap, 1 stem, 2 base surge, 3 dust front */
vec3 at(float u, float v, float k, out vec3 q, out float b){
  float a = u*6.2831853; vec3 d = vec3(cos(a), 0., sin(a)); float R = 52. + 600.*grow(9.) + uT*3.; float H = 1480.*grow(9.) + uT*10.; float r1 = R*.60;
  if (k < .5) { float f = v*6.2831853, g = f + 9.*grow(9.); float e = 1.5 + .62*cos(g); q = vec3(d.x*e, sin(g)*1.0, d.z*e)*1.75; b = bil(q)*.8 + n3(q*.8 + 9.)*.3; float r = r1*(.80 + .52*b); float y = max(H, r1*.55); return uC + vec3(0., y, 0.) + d*(R*.50 + r*cos(f)) + vec3(0., 1., 0.)*r*(sin(f) > 0. ? .92 : .62)*sin(f); }
  if (k < 1.5) { float y = max(H, r1*.55)*v; q = vec3(d.x*1.7, y/R*5.2 - 11.*grow(14.), d.z*1.7); b = bil(q); float r = R*(.13 + .30*exp(-v*8.) + .20*smoothstep(.70, 1., v))*(.70 + .8*b); return uC + d*r + vec3(0., y - 6., 0.); }
  if (k < 2.5) { float f = v*3.1415927, L = 90. + 760.*grow(9.); q = vec3(d.x*4., sin(f) - uT*.16, d.z*4.) + vec3(0., 0., cos(f)); b = bil(q); float r = (30. + 105.*grow(6.))*(.55 + .95*b); return uC + d*(L + r*1.5*cos(f)) + vec3(0., r*sin(f) - 8., 0.); }
  float A = uAz + (u-.5)*1.7, Rw = max(20., uSpeed*uT); vec3 e = vec3(cos(A), 0., sin(A)); q = vec3(A*Rw*.016, v*2.2 - uT*.9, Rw*.004); b = bil(q*.8)*.55 + n3(q*.6)*.5; float h = (16. + 92.*smoothstep(.4, 6., uT))*(.35 + n3(vec3(q.x*.45, uT*.35, 3.))*.75 + n3(vec3(q.x*1.3, uT*.6, 8.))*.3); return uC + e*(Rw - 26.*v*v + 30.*(b-.5) + 20.*sin(v*3.14)) + vec3(0., v*h - 14., 0.); }
void main(){ vec3 q, q2; float b, b2; vec3 p = at(aP.x, aP.y, aP.z, q, b), p0 = p; float e = .012; vec3 pu = at(aP.x + e*(aP.z > 2.5 ? .3 : 1.), aP.y, aP.z, q2, b2) - p0, pv = at(aP.x, aP.y + e*1.5, aP.z, q2, b2) - p0; p = uC + (p - uC)*uS; vec3 n = normalize(cross(pv, pu) + 1e-6); if (aP.z > .5 && aP.z < 1.5 || aP.z > 2.5) n = -n; if (aP.z > 2.5) n = -n; vW = p; vN = n; vO = q; vK = aP.z; vB = b; vV = aP.y; vec3 vd = normalize(p - uCam); vFog = vec4(fogColor(vd), fogAmount(p)); gl_Position = projectionMatrix*viewMatrix*vec4(p, 1.); }`;
const F = /* glsl */ `
${COMMON}
${LIGHTING}
${NOISE}
uniform float uT, uGlow, uHot; uniform vec3 uSunB; varying vec3 vW, vN, vO; varying float vK, vB, vV; varying vec4 vFog;
void main(){ vec3 V = normalize(uCam - vW), n = normalize(vN); vec3 q = vO*(vK > 2.5 ? 2.6 : 3.4); float a = n3(q), b = n3(q + 17.3), c = n3(q*2.3 + 4.); n = normalize(n + (vec3(a, b, c)-.5)*.75); float nv = dot(n, V); float f = vB*.75 + c*.25;
  float edge = smoothstep(-.02, vK > 2.5 ? .30 : .22, abs(nv) + (c-.5)*.24); float al = edge; if (vK > 2.5) al *= smoothstep(1., .45, vV + (c-.5)*.5)*.94*smoothstep(0., 1.2, uT); if (vK > 1.5 && vK < 2.5) al *= smoothstep(.05, .5, vB + .25); if (al < .03) discard;
  vec3 dust = mix(vec3(.30,.245,.20), vec3(.60,.545,.49), f); if (vK < .5) dust = mix(dust, vec3(.74,.70,.66), smoothstep(6., 26., uT)*.55*smoothstep(-.2, .6, n.y)); if (vK > 1.5) dust = mix(vec3(.40,.30,.20), vec3(.64,.52,.37), f);
  float l = dot(n, uSunDir); vec3 lit = uSunB*(sat(l*.72 + .28)*.62 + pow(sat(-dot(V, uSunDir)), 4.)*(1.-abs(nv))*.35) + shAmbient(vec3(0., n.y*.6 + .4, 0.))*(.55 + .45*f); vec3 col = dust*lit*(.42 + .75*f);
  // whatever still burns inside shows between the folds
  float cr = pow(sat(1.05 - f*1.35), 2.2), k = vK < .5 ? 1. : vK < 1.5 ? .55*smoothstep(.0, .9, vV) + .25 : vK < 2.5 ? .12 : .0; vec3 hot = mix(vec3(1., .16, .02), vec3(1., .62, .22), sat(uGlow*1.4*cr)); col += hot*cr*k*uGlow*9.; col += mix(vec3(1., .55, .2), vec3(1., .93, .82), sat(uHot))*uHot*(vK < .5 ? 90. : vK < 1.5 ? 34. : vK < 2.5 ? 10. : 0.)*(.55 + f);
  col = mix(col, vFog.rgb, vFog.a*.72); gl_FragColor = vec4(col, al); }`;

export class NukeView {
  private mesh: THREE.Mesh; private mat: THREE.ShaderMaterial; private sun = U.uSunDir.value.clone(); private col = U.uSunCol.value.clone(); private fog = U.uFogCol.value.clone(); private fogS = U.uFogSun.value.clone(); private amb = U.uSH.value.map((v: THREE.Vector3) => v.clone()); private lum: number; private restored = false;
  constructor(private gfx: Gfx, private n: Nuke) {
    const P: number[] = [], I: number[] = [], S = [56, 84, 112, 144][Q.level]; const part = (k: number, nu: number, nv: number) => { const o = P.length / 3; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) P.push(i / nu, j / nv, k); for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = o + j * (nu + 1) + i, b = a + nu + 1; I.push(a, b, a + 1, a + 1, b, b + 1); } }; part(1, S, S >> 1); part(2, S, S >> 2); part(0, S, (S * .6) | 0); if (!n.far) part(3, S * 2, S >> 3);
    const g = new THREE.BufferGeometry(); g.setAttribute('aP', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(P.length), 3)); g.setIndex(I);
    this.mat = trackMaterial(new THREE.ShaderMaterial({ defines: qualityDefines(), uniforms: { ...U, uT: { value: 0 }, uSpeed: { value: n.speed }, uS: { value: n.s }, uAz: { value: 0 }, uC: { value: new THREE.Vector3(n.x, n.y, n.z) }, uGlow: { value: 1 }, uHot: { value: 1 }, uSunB: { value: this.col.clone() } }, vertexShader: V, fragmentShader: F, transparent: true, side: THREE.DoubleSide })); this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 650; gfx.add(this.mesh); this.lum = this.col.x + this.col.y + this.col.z;
  }
  update() {
    const t = this.n.t, c = U.uCam.value, u = this.mat.uniforms, H = (1480 * (1 - Math.exp(-t / 9)) + t * 10 + 60) * this.n.s; u.uT.value = Math.max(.02, t); u.uAz.value = Math.atan2(c.z - this.n.z, c.x - this.n.x); u.uHot.value = Math.exp(-t * 1.15); u.uGlow.value = clamp(1.5 * Math.exp(-t / 7), 0, 1.4);
    // for a few seconds there are two suns, and this one is closer
    const k = (1500 * Math.exp(-t * 2.4) + 95 * Math.exp(-t / 2.1)) * this.n.k, S = U.uSunDir.value, C = U.uSunCol.value; const burst = k * 2.2 > this.lum * .5 && t < 14; if (burst) { S.set(this.n.x - c.x, this.n.y + H - c.y, this.n.z - c.z).normalize(); const w = Math.exp(-t * .9); C.set(k, k * (.52 + .42 * w), k * (.20 + .62 * w)); U.uStorm.value.y = 1; this.restored = false; } else if (!this.restored) { const e = clamp((t - 8) / 5, 0, 1); S.copy(this.sun); C.copy(this.col).multiplyScalar(e); U.uStorm.value.y = 1 - e; if (e >= 1) this.restored = true; }
    const a = 1 + k * .010 / Math.max(.12, this.lum * .06); U.uSH.value.forEach((v: THREE.Vector3, i: number) => v.copy(this.amb[i]).multiplyScalar(Math.min(a, 40))); const f = Math.min(a, 60) - 1; U.uFogCol.value.set(this.fog.x * (1 + f * .8), this.fog.y * (1 + f * .55), this.fog.z * (1 + f * .34)); U.uFogSun.value.set(this.fogS.x * (1 + f), this.fogS.y * (1 + f * .7), this.fogS.z * (1 + f * .4)); (u.uSunB.value as THREE.Vector3).copy(this.col).multiplyScalar(1);
  }
  dispose() { this.mesh.removeFromParent(); this.mesh.geometry.dispose(); this.mat.dispose(); U.uStorm.value.y = 0; this.gfx.setLook(this.gfx.look); }
}
