/** Oil wells on fire: a roaring column of flame, and black smoke that leans with the wind for a kilometre. Two draw calls, however many wells there are. */
import * as THREE from 'three';
import { COMMON, LIGHTING } from '../engine/glsl';
import type { Gfx } from '../engine/gfx';
import { Q } from '../engine/quality';
import { trackMaterial, untrackMaterial } from '../engine/solid';
import { qualityDefines, U } from '../engine/uniforms';
import type { Blaze, Scene } from '../game/scene';
import type { Fx } from './fx';
const MAX = 40;
const FBM = /* glsl */ `float fbm(vec2 p){ float a = vnoise(p)*.56 + vnoise(p*2.07 + 7.3)*.28;
#ifdef FINE
a += vnoise(p*4.21 + 1.7)*.16;
#else
a += .08;
#endif
return a; }`;
const FV = /* glsl */ `${COMMON} uniform vec2 uWind; attribute vec4 iA, iB; varying vec2 vP; varying vec4 vI; varying float vZ;
void main(){ vec3 c = uCam - iA.xyz; vec2 r = normalize(vec2(c.z, -c.x) + 1e-4); float H = iA.w, v = position.y; vec2 w = uWind*H*.16*pow(max(v, 0.), 1.7); vec3 p = iA.xyz + vec3(r.x, 0., r.y)*position.x*H*.95 + vec3(w.x, v*H, w.y); vP = vec2(position.x*2., v); vI = iB; vec4 e = viewMatrix*vec4(p, 1.); vZ = -e.z; gl_Position = projectionMatrix*e; }`;
/* The jet is thin and fast at the bottom, then it rolls over itself. Every flame is one card that faces the camera. */
const FF = /* glsl */ `${COMMON} ${FBM} varying vec2 vP; varying vec4 vI; varying float vZ;
void main(){ float t = uTime*(1.25 + vI.y*.3) + vI.y*37., k = vI.x, v = vP.y, x = vP.x; if (k < .01) discard;
  float sway = (vnoise(vec2(v*2.2 - t*1.3, vI.y*9.)) - .5)*.34*smoothstep(.10, 1., v); float X = x - sway;
  float w = mix(.022, .25, smoothstep(.0, .55, v))*(1. - .72*smoothstep(.45, 1.12, v)); vec2 q = vec2(X*4.2/(.45 + v*.6) + vI.y*13., v*3.4 - t*2.3); float n = fbm(q), n2 = fbm(q*2.3 + vec2(3.1, -t*1.1));
  float edge = w*(.10 + 1.75*n) - abs(X)*(1. + .1*n2); float body = smoothstep(-.012, .10 + .10*v, edge); float holes = smoothstep(.16, .50, n2 + (1. - v)*.42 - smoothstep(.40, 1.08, v)*.62); float a = body*holes*smoothstep(1.12, .78, v);
  float heat = sat(a*(1.25 - v*.72) + edge*1.6 - (n2 - .5)*.5); vec3 col = mix(vec3(.55, .05, .004), vec3(1., .30, .035), smoothstep(.12, .48, heat)); col = mix(col, vec3(1., .66, .20), smoothstep(.45, .92, heat)); col = mix(col, vec3(1., .86, .56), smoothstep(.85, 1.25, heat)*smoothstep(.45, .0, v));
  float lum = 2.2 + 13.*heat*heat; float soot = smoothstep(.50, 1.05, v)*(1. - n)*.85; col *= lum*(1. - soot); float ha = exp(-dot(vec2(x*1.15, (v - .36)*1.25), vec2(x*1.15, (v - .36)*1.25))*5.2); ha *= smoothstep(1., .72, abs(x))*smoothstep(1.25, .95, v)*smoothstep(-.25, .05, v); vec3 halo = vec3(1., .34, .07)*ha*.55*(.82 + .18*vnoise(vec2(t*4., vI.y)));
  float al = a*(.9 - .25*v); gl_FragColor = vec4((col*al + halo*vI.w)*k, al*k*.86); }`;
const SV = /* glsl */ `
#define VTX
${COMMON}
${LIGHTING}
uniform vec2 uWind; attribute vec4 iA, iB; varying vec2 vP; varying vec4 vI; varying float vZ, vR, vUp; varying vec2 vQ; varying vec4 vFog; varying vec3 vAmb;
vec3 at(float t){ float H = iA.w, L = 1050.*iB.z, rise = 250.*iB.z*(1. - exp(-2.6*t)); vec2 w = normalize(uWind + 1e-4)*L*pow(t, 1.35) + uWind*H*.16*.55; float m = sin(t*7. + iB.y*20.)*26.*t; return iA.xyz + vec3(w.x - w.y/L*m, H*.62 + rise, w.y + w.x/L*m); }
void main(){ float t = position.y; vec3 p = at(t), T = normalize(at(t + .02) - p), V = normalize(uCam - p), s = cross(T, V), rb = normalize(vec3(uCam.z - iA.z, 0., iA.x - uCam.x) + 1e-4); float ls = length(s), end = smoothstep(.62, .30, ls); s = normalize(s + rb*.45*smoothstep(.6, .05, ls)); vQ = vec2(position.z, abs(position.z) > .5 ? end : 1. - end); float R = (iA.w*.16 + 92.*iB.z*pow(t, .72)); vR = R; if (abs(position.z) > .5) { vec3 r = normalize(cross(vec3(0., 1., 0.), V) + 1e-4), u = cross(V, r); vUp = position.z; p += (r*position.x + u*position.z)*R*1.15*step(.02, end); } else { vUp = s.y*position.x; p += s*position.x*R*1.25; } vP = vec2(position.x, t); vI = iB; vec3 vd = normalize(p - uCam); vFog = vec4(fogColor(vd), fogAmount(p)*.55); vAmb = shAmbient(vec3(0., 1., 0.))*.42 + uSunCol*.05; vec4 e = viewMatrix*vec4(p, 1.); vZ = -e.z; gl_Position = projectionMatrix*e; }`;
const SF = /* glsl */ `${COMMON} ${FBM} uniform sampler2D uDepth; uniform vec2 uNF, uPx; varying vec2 vP; varying vec4 vI; varying float vZ, vR, vUp; varying vec2 vQ; varying vec4 vFog; varying vec3 vAmb;
void main(){ float k = vI.x*vI.z; if (k < .01) discard; float t = vP.y, x = vP.x, tm = uTime*.42 + vI.y*51.; vec2 q = vec2(x*1.7 + vI.y*9., pow(t, .62)*13. - tm + vQ.x*1.3); float n = fbm(q + fbm(q*.6 + 4.)*1.1), e = 1. - x*x - vQ.x*vQ.x*step(.001, abs(vQ.x)); float a = smoothstep(.30, .74, n*.72 + e*.62 - t*.22)*smoothstep(0., .02, t)*smoothstep(1., .55, t)*(.96 - .52*t)*vQ.y;
  float d = texture2D(uDepth, gl_FragCoord.xy*uPx).r, z = uNF.x*uNF.y/(uNF.y - d*(uNF.y - uNF.x)); a *= sat((z - vZ)/(4. + vR*.35))*smoothstep(4., 60., vZ)*k; if (a < .006) discard;
  vec3 c = mix(vec3(.018, .015, .013), vec3(.07, .058, .05), n)*(vAmb*1.6); float under = sat(.62 - vUp*.75 + (n - .5)*1.2); c += vec3(1., .30, .055)*(exp(-t*15.)*2.6*n*n + exp(-t*4.6)*.20*under*n)*vI.w; c = mix(c, vFog.rgb, vFog.a); gl_FragColor = vec4(c*a, a); }`;
export class Blazes {
  private a = new Float32Array(MAX * 8); private flame: THREE.Mesh; private smoke: THREE.Mesh; private bf: THREE.InstancedInterleavedBuffer; private wind = new THREE.Vector2(1, 0); private t = new Map<Blaze, number>();
  constructor(private gfx: Gfx, fx: Fx) {
    this.bf = new THREE.InstancedInterleavedBuffer(this.a, 8); this.bf.setUsage(THREE.DynamicDrawUsage); const geo = (nv: number, x: number, y0: number, y1: number, puffs = 0) => { const g = new THREE.InstancedBufferGeometry(), p: number[] = [], ix: number[] = []; for (let j = 0; j <= nv; j++) for (const s of [-1, 0, 1]) p.push(s * x, y0 + (y1 - y0) * j / nv, 0); for (let j = 0; j < nv; j++) for (let i = 0; i < 2; i++) { const o = j * 3 + i; ix.push(o, o + 1, o + 3, o + 1, o + 4, o + 3); } for (let j = 0; j < puffs; j++) { const o = p.length / 3, t = .03 + .82 * ((j + .5) / puffs) ** 1.25; p.push(-1, t, -1, 1, t, -1, -1, t, 1, 1, t, 1); ix.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); } g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.setAttribute('iA', new THREE.InterleavedBufferAttribute(this.bf, 4, 0)); g.setAttribute('iB', new THREE.InterleavedBufferAttribute(this.bf, 4, 4)); g.instanceCount = 0; return g; };
    const P = fx.parts.mat.uniforms, w = { uWind: { value: this.wind } }, def = () => ({ ...qualityDefines(), ...(Q.level > 0 ? { FINE: 1 } : {}) }); const mk = (vertexShader: string, fragmentShader: string, extra: Record<string, THREE.IUniform>) => trackMaterial(new THREE.ShaderMaterial({ vertexShader, fragmentShader, defines: def(), uniforms: { ...U, ...w, ...extra }, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor }));
    this.flame = new THREE.Mesh(geo(6, .5, -.06, 1.2), mk(FV, FF, {})); this.flame.renderOrder = 640; const sm = mk(SV, SF, { uDepth: P.uDepth, uNF: P.uNF, uPx: P.uPx }); sm.depthTest = false; this.smoke = new THREE.Mesh(geo([12, 18, 24, 30][Q.level], 1, 0, 1, [7, 9, 11, 12][Q.level]), sm); this.smoke.renderOrder = -5; for (const m of [this.flame, this.smoke]) { m.frustumCulled = false; m.matrixAutoUpdate = false; } gfx.add(this.flame, null); gfx.parts.add(this.smoke);
  }
  step(dt: number, sc: Scene, fx: Fx) {
    const c = U.uCam.value, w = sc.wind; this.wind.set(w[0], w[1]); if (this.wind.length() > 2.2) this.wind.setLength(2.2); const l = sc.blazes.map(b => { let k = this.t.get(b) ?? (b.t0 ? 0 : 1); k += Math.max(-dt * 2.4, Math.min(dt * .8, (b.on ? b.k : 0) - k)); this.t.set(b, k); return { b, k, d: Math.hypot(b.x - c.x, b.z - c.z) }; }).filter(q => q.k > .01).sort((p, q) => q.d - p.d).slice(-MAX);
    l.forEach(({ b, k }, i) => this.a.set([b.x, b.y, b.z, b.h, k, b.seed, b.smoke, b.glow], i * 8)); for (const { b, k, d } of l) if (d < 130 && k > .3) fx.lights.add(b.x, b.y + b.h * .3, b.z, [260 * k * b.h / 45, 105 * k * b.h / 45, 26 * k * b.h / 45], 34 + b.h, .08, .25);
    for (const m of [this.flame, this.smoke]) { (m.geometry as THREE.InstancedBufferGeometry).instanceCount = l.length; m.visible = l.length > 0; } this.bf.clearUpdateRanges(); this.bf.addUpdateRange(0, l.length * 8); this.bf.needsUpdate = true; for (const b of this.t.keys()) if (!sc.blazes.includes(b)) this.t.delete(b);
  }
  dispose() { this.gfx.remove(this.flame); this.smoke.removeFromParent(); for (const m of [this.flame, this.smoke]) { m.geometry.dispose(); untrackMaterial(m.material as THREE.ShaderMaterial); (m.material as THREE.ShaderMaterial).dispose(); } }
}
