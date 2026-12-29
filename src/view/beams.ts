/** Searchlights: a soft cone of lit haze from the lamp to wherever it points. */
import * as THREE from 'three';
import type { Beam } from '../game/scene';
import type { Gfx } from '../engine/gfx';
import { COMMON } from '../engine/glsl';
import { trackMaterial, untrackMaterial } from '../engine/solid';
import { qualityDefines, U } from '../engine/uniforms';
import type { Fx } from './fx';
const V = /* glsl */ `${COMMON} uniform vec3 uA, uB; uniform float uR; varying vec3 vN, vP; varying float vT; void main(){ vec3 d = uB - uA; float L = length(d); vec3 f = d / L, r = normalize(cross(f, abs(f.y) > .9 ? vec3(1.,0.,0.) : vec3(0.,1.,0.))), u = cross(r, f); vT = position.z; vN = r * position.x + u * position.y; vP = uA + d * vT + vN * mix(.35, uR, vT); gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.); }`;
const FR = /* glsl */ `${COMMON} uniform vec4 uStorm; uniform vec3 uCol, uA, uB; varying vec3 vN, vP; varying float vT; void main(){ vec3 v = normalize(uCam - vP), f = normalize(uB - uA), w = v - f * dot(v, f); float e = abs(dot(normalize(vN), w / max(length(w), .02))), ph = .75 + 2.2 * pow(max(dot(v, f), 0.), 5.); vec2 q = vP.xz * .055 + vec2(vP.y * .09, -vP.y * .07); float n = .62 + .5 * vnoise(q + uTime * vec2(.10, .16)) + .26 * vnoise(q * 2.7 - uTime * vec2(.21, .13)); n = mix(n, .95, .85 * smoothstep(.55, .95, abs(dot(v, f)))); float a = pow(e, 2.2) * mix(1., .22, sqrt(vT)) * n * ph; a *= smoothstep(1., .86, vT) * smoothstep(1., 6., distance(vP, uCam)) * (1. - .72 * (1. - exp(-uStorm.x * distance(vP, uCam)))); gl_FragColor = vec4(uCol * a, 1.); }`;
export class Beams {
  private m = new Map<Beam, THREE.Mesh>(); private geo: THREE.BufferGeometry;
  constructor(private gfx: Gfx) { const p: number[] = [], ix: number[] = [], N = 26, R = 6; for (let j = 0; j <= R; j++) for (let i = 0; i <= N; i++) { const a = i / N * Math.PI * 2; p.push(Math.cos(a), Math.sin(a), j / R); } for (let j = 0; j < R; j++) for (let i = 0; i < N; i++) { const a = j * (N + 1) + i, b = a + N + 1; ix.push(a, b, a + 1, a + 1, b, b + 1); } this.geo = new THREE.BufferGeometry(); this.geo.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); this.geo.setIndex(ix); }
  step(l: Beam[], fx: Fx) {
    for (const b of l) { let o = this.m.get(b); if (!o) { const mat = trackMaterial(new THREE.ShaderMaterial({ vertexShader: V, fragmentShader: FR, defines: qualityDefines(), side: THREE.DoubleSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { ...U, uA: { value: new THREE.Vector3() }, uB: { value: new THREE.Vector3() }, uR: { value: 1 }, uCol: { value: new THREE.Vector3() } } })); o = new THREE.Mesh(this.geo, mat); o.frustumCulled = false; o.matrixAutoUpdate = false; o.renderOrder = 12; this.gfx.add(o); this.m.set(b, o); } o.visible = b.on; if (!b.on) continue; const u = (o.material as THREE.ShaderMaterial).uniforms; (u.uA.value as THREE.Vector3).set(b.x, b.y, b.z); (u.uB.value as THREE.Vector3).set(b.tx, b.ty, b.tz); u.uR.value = b.r; (u.uCol.value as THREE.Vector3).set(.62, .70, .78).multiplyScalar(b.k * 1.7); fx.lights.add(b.tx, b.ty + 3.4, b.tz, [70 * b.k, 78 * b.k, 86 * b.k], b.r * 2.1, -1); }
    for (const [b, o] of this.m) if (b.gone || !l.includes(b)) { this.gfx.remove(o); untrackMaterial(o.material as THREE.ShaderMaterial); (o.material as THREE.ShaderMaterial).dispose(); this.m.delete(b); }
  }
  dispose() { for (const o of this.m.values()) { this.gfx.remove(o); untrackMaterial(o.material as THREE.ShaderMaterial); (o.material as THREE.ShaderMaterial).dispose(); } this.m.clear(); this.geo.dispose(); }
}
