/** Particles, tracers, decals, flying debris and short-lived lights. */
import * as THREE from 'three';
import { COMMON, LIGHTING } from '../engine/glsl';
import { trackMaterial } from '../engine/solid';
import { U, qualityDefines, WHITE } from '../engine/uniforms';
import { BASE } from '../engine/models';
import { Q } from '../engine/quality';
import type { Gfx } from '../engine/gfx';
import { Item, type Batch } from '../engine/batch';
import { clamp, rnd } from '../core/math';
import { Mt, type Hit, type Solids } from '../world/solids';

export const enum Sp { smoke0, smoke1, smoke2, smoke3, fire0, fire1, glow, streak, spray0, spray1, blood, star, side, ring, chip, haze, /** Drawn by the shader: a tumbling piece of paper. */ paper }
export const enum Dc { concrete0, concrete1, metal, wood, glass, dirt, scorch0, scorch1, blood0, blood1, blood2, oil, track }
type C3 = readonly [number, number, number];
const PV = /* glsl */ `
#define VTX
${COMMON}
${LIGHTING}
attribute vec4 iA; attribute vec4 iB; attribute vec4 iC; attribute vec4 iD; varying vec2 vUv; varying vec4 vC; varying float vHeat, vZ; varying vec3 vSun, vAmb, vL; varying vec4 vFog; uniform vec4 uDust;
/* iA: position, size · iB: velocity dir (streaks), rotation · iC: colour, alpha · iD: sprite, heat, stretch, lit */
void main(){ vec3 wp = iA.xyz; vec4 ev = viewMatrix*vec4(wp, 1.); vec2 q = position.xy; float pap = step(15.5, iD.x), tum = cos(iB.w*2.3 + iA.w*90.); q.y *= mix(1., .12 + .88*abs(tum), pap); q.x *= mix(1., .62, pap); float c = cos(iB.w), s = sin(iB.w); vec2 r = vec2(q.x*c - q.y*s, q.x*s + q.y*c); 
  if (iD.z > 0.) { vec3 v = mat3(viewMatrix)*iB.xyz; vec2 d = length(v.xy) > .001 ? normalize(v.xy) : vec2(0., 1.); r = vec2(d.y, -d.x)*q.x + d*q.y*(1. + iD.z*length(v.xy)/max(length(iB.xyz), .001)); }
  ev.xy += r*iA.w; vec3 vd = normalize(wp - uCam); gl_Position = projectionMatrix*ev; vZ = -ev.z; vec2 cell = vec2(mod(iD.x + .5, 4.) - .5, floor((iD.x + .5)/4.)); vUv = (vec2(position.x*.5+.5, .5-position.y*.5) + floor(cell + .25))/4.; vC = iC; vHeat = iD.y; if (pap > .5) { vUv = vec2(3.); vC.rgb *= tum > 0. ? 1. : .55; }
  float sv = terrShade(wp).b; vSun = uSunCol*sv*iD.w; vAmb = (shAmbient(vec3(0,1,0))*.7 + shAmbient(-vd)*.3)*iD.w; vL = normalize(mat3(viewMatrix)*uSunDir); float cs = cos(-iB.w), sn = sin(-iB.w); vL.xy = vec2(vL.x*cs - vL.y*sn, vL.x*sn + vL.y*cs);
  for (int i = 0; i < NPL; i++) { if (i >= uPLN) break; vec3 L = uPLPos[i].xyz - wp; float d2 = dot(L, L), rr = uPLPos[i].w; if (d2 < rr*rr) { float w = 1.-d2/(rr*rr); vAmb += uPLCol[i]*w*w/(d2+3.)*.35*iD.w; } }
  float f = fogAmount(wp); vFog = vec4(fogColor(vd), f); }`;
const PF = /* glsl */ `
precision highp float; uniform sampler2D uTex, uDepth; uniform vec2 uNF, uPx; varying vec2 vUv; varying vec4 vC; varying float vHeat, vZ; varying vec3 vSun, vAmb, vL; varying vec4 vFog;
void main(){ vec4 t = texture2D(uTex, vUv); if (vUv.x > 2.) t = vec4(.5, .5, .6, 1.); float a = t.a*vC.a; if (a < .004) discard; float d = texture2D(uDepth, gl_FragCoord.xy*uPx).r; float z = uNF.x*uNF.y/(uNF.y - d*(uNF.y - uNF.x)); a *= clamp((z - vZ)/(.25 + vZ*.012) , 0., 1.)*clamp((vZ - .25)*1.6, 0., 1.); if (a < .004) discard;
  vec3 n = vec3(t.rg*2.-1., 0.); n.z = sqrt(max(.05, 1.-dot(n.xy, n.xy))); float l = dot(n, vL)*.5 + .5; vec3 c = vC.rgb*(.55 + t.b*.8)*(vSun*(l*l*.75 + .10 + pow(clamp(-vL.z, 0., 1.), 3.)*.5) + vAmb);
  float h = vHeat; vec3 em = vec3(0.); if (h > 0.) { float k = clamp(t.b*1.35 - (1.-h)*.85, 0., 1.4); em = vec3(1., .20 + k*.34, .03 + k*k*.16)*k*k*h*15.; c *= 1.-min(1., h*.6); }
  c = mix(c, vFog.rgb, vFog.a); gl_FragColor = vec4(c*a + em*a, a*(h > 1. ? 0. : 1.)); }`;
/** One particle record. Fields are flat arrays so hundreds of updates stay cheap. */
const F = 24; const enum K { x, y, z, vx, vy, vz, s0, s1, rot, rv, life, age, r, g, b, a, sp, heat, str, lit, drag, grav, fin, wind }
export interface PartOpts { v?: C3; s0?: number; s1?: number; life?: number; col?: C3; a?: number; heat?: number; stretch?: number; lit?: number; drag?: number; grav?: number; rot?: number; rv?: number; fin?: number; wind?: number }

export class Particles {
  private d: Float32Array; private n = 0; private ord: Uint16Array; private key: Float32Array; private geo = new THREE.InstancedBufferGeometry(); private buf!: THREE.InstancedInterleavedBuffer; mesh: THREE.Mesh; mat: THREE.ShaderMaterial; private max: number; wind = [1.2, 0, .5];
  constructor(private gfx: Gfx) {
    this.max = Q.particles; this.d = new Float32Array(this.max * F); this.ord = new Uint16Array(this.max); this.key = new Float32Array(this.max); this.geo.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); this.geo.setIndex([0, 1, 2, 0, 2, 3]); this.buf = new THREE.InstancedInterleavedBuffer(new Float32Array(this.max * 16), 16); this.buf.setUsage(THREE.DynamicDrawUsage); ['iA', 'iB', 'iC', 'iD'].forEach((k, i) => this.geo.setAttribute(k, new THREE.InterleavedBufferAttribute(this.buf, 4, i * 4)));
    this.mat = trackMaterial(new THREE.ShaderMaterial({ vertexShader: PV, fragmentShader: PF, defines: qualityDefines(), uniforms: { ...U, uTex: { value: WHITE }, uDepth: { value: null }, uNF: { value: new THREE.Vector2() }, uPx: { value: new THREE.Vector2() } }, transparent: true, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor }));
    this.mesh = new THREE.Mesh(this.geo, this.mat); this.mesh.frustumCulled = false; gfx.parts.add(this.mesh); gfx.onParticles = (depth, cam) => { this.mat.uniforms.uDepth.value = depth; this.mat.uniforms.uNF.value.set(cam.near, cam.far); const t = gfx.r.getRenderTarget()!; this.mat.uniforms.uPx.value.set(1 / t.width, 1 / t.height); this.upload(cam); };
  }
  async load() { const t = await new THREE.TextureLoader().loadAsync(`${BASE}fx_${Q.level ? 'hi' : 'lo'}.png`); t.flipY = false; t.premultiplyAlpha = false; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; this.mat.uniforms.uTex.value = t; }
  get count() { return this.n; }
  add(sp: Sp, x: number, y: number, z: number, o: PartOpts = {}) {
    if (this.n >= this.max) { let w = 0, best = -1; for (let i = 0; i < 12; i++) { const j = Math.random() * this.n | 0, t = this.d[j * F + K.age] / this.d[j * F + K.life]; if (t > best) { best = t; w = j; } } this.kill(w); }
    const d = this.d, i = this.n++ * F; d[i] = x; d[i + 1] = y; d[i + 2] = z; const v = o.v; d[i + 3] = v ? v[0] : 0; d[i + 4] = v ? v[1] : 0; d[i + 5] = v ? v[2] : 0; d[i + K.s0] = o.s0 ?? .5; d[i + K.s1] = o.s1 ?? o.s0 ?? .5; d[i + K.rot] = o.rot ?? rnd(6.28); d[i + K.rv] = o.rv ?? rnd(-.4, .4); d[i + K.life] = o.life ?? 1; d[i + K.age] = 0; const c = o.col; d[i + K.r] = c ? c[0] : 1; d[i + K.g] = c ? c[1] : 1; d[i + K.b] = c ? c[2] : 1; d[i + K.a] = o.a ?? 1; d[i + K.sp] = sp; d[i + K.heat] = o.heat ?? 0; d[i + K.str] = o.stretch ?? 0; d[i + K.lit] = o.lit ?? 1; d[i + K.drag] = o.drag ?? 0; d[i + K.grav] = o.grav ?? 0; d[i + K.fin] = o.fin ?? .08; d[i + K.wind] = o.wind ?? 0;
  }
  private kill(i: number) { const l = --this.n; if (i !== l) this.d.copyWithin(i * F, l * F, l * F + F); }
  step(dt: number) { const d = this.d, w = this.wind; for (let q = this.n - 1; q >= 0; q--) { const i = q * F; if ((d[i + K.age] += dt) >= d[i + K.life]) { this.kill(q); continue; } const k = Math.exp(-d[i + K.drag] * dt), wd = d[i + K.wind]; d[i + 3] = (d[i + 3] - w[0] * wd) * k + w[0] * wd; d[i + 4] = d[i + 4] * k - d[i + K.grav] * dt; d[i + 5] = (d[i + 5] - w[2] * wd) * k + w[2] * wd; d[i] += d[i + 3] * dt; d[i + 1] += d[i + 4] * dt; d[i + 2] += d[i + 5] * dt; d[i + K.rot] += d[i + K.rv] * dt; } }
  private upload(cam: THREE.PerspectiveCamera) {
    const d = this.d, n = this.n, c = U.uCam.value, e = cam.matrixWorldInverse.elements, key = this.key; let m = 0; for (let q = 0; q < n; q++) { const i = q * F, z = -(e[2] * d[i] + e[6] * d[i + 1] + e[10] * d[i + 2] + e[14]); if (z < -d[i + K.s1]) continue; key[q] = z; this.ord[m++] = q; } void c;
    const o = this.ord.subarray(0, m); o.sort((a, b) => key[b] - key[a]); const a = this.buf.array as Float32Array;
    for (let r = 0; r < m; r++) { const i = o[r] * F, j = r * 16, t = d[i + K.age] / d[i + K.life], g = 1 - (1 - t) * (1 - t), fin = d[i + K.fin]; a[j] = d[i]; a[j + 1] = d[i + 1]; a[j + 2] = d[i + 2]; a[j + 3] = d[i + K.s0] + (d[i + K.s1] - d[i + K.s0]) * g; a[j + 4] = d[i + 3]; a[j + 5] = d[i + 4]; a[j + 6] = d[i + 5]; a[j + 7] = d[i + K.rot]; a[j + 8] = d[i + K.r]; a[j + 9] = d[i + K.g]; a[j + 10] = d[i + K.b]; const f = t < fin ? t / fin : 1 - (t - fin) / (1 - fin); a[j + 11] = d[i + K.a] * Math.min(1, f * 1.5); a[j + 12] = d[i + K.sp]; a[j + 13] = d[i + K.heat] > 1 ? d[i + K.heat] : d[i + K.heat] * Math.max(0, 1 - t * 1.15); a[j + 14] = d[i + K.str]; a[j + 15] = d[i + K.lit]; }
    this.geo.instanceCount = m; this.mesh.visible = m > 0; this.buf.clearUpdateRanges(); this.buf.addUpdateRange(0, m * 16); this.buf.needsUpdate = true;
  }
  clear() { this.n = 0; }
}

/** Bright lines: tracers, sparks and laser marks. Drawn at full resolution in the main pass. */
export class Streaks {
  private a = new Float32Array(400 * 12); private n = 0; private geo = new THREE.InstancedBufferGeometry(); private buf: THREE.InstancedInterleavedBuffer; mesh: THREE.Mesh; private sp: { x: number; y: number; z: number; vx: number; vy: number; vz: number; t: number; l: number; w: number; c: C3 }[] = [];
  constructor(private gfx: Gfx) {
    this.geo.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); this.geo.setIndex([0, 1, 2, 0, 2, 3]); this.buf = new THREE.InstancedInterleavedBuffer(this.a, 12); this.buf.setUsage(THREE.DynamicDrawUsage); this.geo.setAttribute('iA', new THREE.InterleavedBufferAttribute(this.buf, 4, 0)); this.geo.setAttribute('iB', new THREE.InterleavedBufferAttribute(this.buf, 4, 4)); this.geo.setAttribute('iC', new THREE.InterleavedBufferAttribute(this.buf, 4, 8));
    const m = new THREE.ShaderMaterial({ uniforms: { uCam: U.uCam }, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, vertexShader: `uniform vec3 uCam; attribute vec4 iA, iB, iC; varying vec2 vP; varying vec3 vC; void main(){ vec3 p = mix(iA.xyz, iB.xyz, position.y); vec3 d = normalize(iB.xyz-iA.xyz+1e-5); float z = distance(p, uCam); vec3 s = normalize(cross(d, p-uCam)+1e-6); float w = max(iA.w, z*.0011); vP = position.xy; vC = iC.rgb*(iA.w/w*.6+.4)*mix(iC.w, 1., position.y); gl_Position = projectionMatrix*viewMatrix*vec4(p + s*position.x*w, 1.); }`, fragmentShader: `precision highp float; varying vec2 vP; varying vec3 vC; void main(){ float a = 1.-abs(vP.x); gl_FragColor = vec4(vC*a*a, 0.); }` });
    this.mesh = new THREE.Mesh(this.geo, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 960; gfx.add(this.mesh);
  }
  begin() { this.n = 0; }
  line(ax: number, ay: number, az: number, bx: number, by: number, bz: number, w: number, r: number, g: number, b: number, tail = 0) { if (this.n >= 400) return; const o = this.n++ * 12, a = this.a; a[o] = ax; a[o + 1] = ay; a[o + 2] = az; a[o + 3] = w; a[o + 4] = bx; a[o + 5] = by; a[o + 6] = bz; a[o + 8] = r; a[o + 9] = g; a[o + 10] = b; a[o + 11] = tail; }
  spark(x: number, y: number, z: number, vx: number, vy: number, vz: number, l: number, w = .008, c: C3 = [14, 7, 2]) { if (this.sp.length < 140) this.sp.push({ x, y, z, vx, vy, vz, t: 0, l, w, c }); }
  step(dt: number) { for (let i = this.sp.length - 1; i >= 0; i--) { const s = this.sp[i]; s.t += dt; if (s.t > s.l) { this.sp[i] = this.sp[this.sp.length - 1]; this.sp.pop(); continue; } s.vy -= 9.8 * dt; const k = Math.exp(-1.4 * dt); s.vx *= k; s.vy *= k; s.vz *= k; s.x += s.vx * dt; s.y += s.vy * dt; s.z += s.vz * dt; const f = 1 - s.t / s.l; this.line(s.x - s.vx * .022, s.y - s.vy * .022, s.z - s.vz * .022, s.x, s.y, s.z, s.w, s.c[0] * f, s.c[1] * f, s.c[2] * f); } }
  end() { this.geo.instanceCount = this.n; this.mesh.visible = this.n > 0; this.buf.clearUpdateRanges(); this.buf.addUpdateRange(0, this.n * 12); this.buf.needsUpdate = true; }
  clear() { this.sp.length = 0; }
}

/** Bullet holes, scorch marks and blood. A ring buffer of flat quads that hug surfaces. */
export class Decals {
  private n = 0; private at = 0; private geo = new THREE.InstancedBufferGeometry(); private buf: THREE.InstancedInterleavedBuffer; mesh: THREE.Mesh; mat: THREE.ShaderMaterial; private max: number;
  constructor(gfx: Gfx) {
    this.max = Q.decals; this.geo.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); this.geo.setIndex([0, 1, 2, 0, 2, 3]); this.buf = new THREE.InstancedInterleavedBuffer(new Float32Array(this.max * 12), 12); this.buf.setUsage(THREE.DynamicDrawUsage); ['iA', 'iB', 'iC'].forEach((k, i) => this.geo.setAttribute(k, new THREE.InterleavedBufferAttribute(this.buf, 4, i * 4)));
    this.mat = trackMaterial(new THREE.ShaderMaterial({ defines: qualityDefines(), uniforms: { ...U, uTex: { value: WHITE } }, transparent: true, depthWrite: false, side: THREE.DoubleSide, vertexShader: `${COMMON}\nattribute vec4 iA, iB, iC; varying vec2 vUv; varying vec3 vW, vN; varying float vA, vS; void main(){ vec3 n = iB.xyz; vec3 t = normalize(abs(n.y) > .7 ? cross(n, vec3(0,0,1)) : cross(n, vec3(0,1,0))), b = cross(t, n); float c = cos(iC.x), s = sin(iC.x); vec2 q = vec2(position.x*c-position.y*s, position.x*s+position.y*c)*iA.w; vec3 p = iA.xyz + (t*q.x*iC.z + b*q.y) + n*.006; vW = p; vN = n; vA = iC.y; vS = iB.w; vec2 cell = floor(vec2(mod(iB.w+.5, 4.), (iB.w+.5)/4.)); vUv = (vec2(position.x*.5+.5, .5-position.y*.5)*.98+.01 + cell)/4.; vec4 ev = viewMatrix*vec4(p, 1.); ev.xyz *= 1.-clamp(-ev.z*.00006, .0012, .012); gl_Position = projectionMatrix*ev; }`,
      fragmentShader: `${COMMON}\n${LIGHTING}\nuniform sampler2D uTex; varying vec2 vUv; varying vec3 vW, vN; varying float vA, vS; void main(){ vec4 t = texture2D(uTex, vUv); float a = t.a*vA; if (a < .01) discard; Surf s; s.alb = t.rgb*t.rgb; s.n = vN; s.rough = vS > 7.5 && vS < 10.5 ? .35 : .9; s.metal = 0.; s.ao = 1.; s.emis = vec3(0); s.trans = 0.; vec3 c = shade(s, vW, vN, distance(vW, uCam), terrShade(vW).b); gl_FragColor = vec4(applyFog(c, vW), a); }` }));
    this.mesh = new THREE.Mesh(this.geo, this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 700; gfx.add(this.mesh); this.geo.instanceCount = 0;
  }
  async load() { const t = await new THREE.TextureLoader().loadAsync(`${BASE}decals.png`); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; this.mat.uniforms.uTex.value = t; }
  add(kind: Dc, x: number, y: number, z: number, nx: number, ny: number, nz: number, size: number, a = 1, rot = rnd(6.28), wide = 1) { const o = this.at * 12, d = this.buf.array as Float32Array; d.set([x, y, z, size, nx, ny, nz, kind, rot, a, wide, 0], o); this.buf.addUpdateRange(o, 12); this.buf.needsUpdate = true; this.at = (this.at + 1) % this.max; this.n = Math.min(this.max, this.n + 1); this.geo.instanceCount = this.n; }
  flush() { this.buf.clearUpdateRanges(); }
  clear() { this.n = this.at = 0; this.geo.instanceCount = 0; }
}

/** Flash lights: the strongest few win a slot each frame. */
export class Lights {
  private l: { x: number; y: number; z: number; r: number; g: number; b: number; R: number; t: number; life: number; fl: number }[] = [];
  add(x: number, y: number, z: number, c: C3, R: number, life: number, flicker = 0) { if (this.l.length > 40) this.l.shift(); this.l.push({ x, y, z, r: c[0], g: c[1], b: c[2], R, t: 0, life, fl: flicker }); }
  step(dt: number, cam: THREE.Vector3) { for (let i = this.l.length - 1; i >= 0; i--) { const a = this.l[i]; if (a.life < 0) continue; a.t += dt; if (a.t >= a.life) this.l.splice(i, 1); } const w = this.l.map(a => { const f = a.life < 0 ? 1 : (1 - a.t / a.life) * (a.fl ? 1 - a.fl * Math.random() : 1), d = Math.hypot(a.x - cam.x, a.y - cam.y, a.z - cam.z); return { a, f, k: (a.r + a.g) * f * a.R / (d + 8) }; }).sort((p, q) => q.k - p.k); const n = Math.min(Q.pointLights, w.length); for (let i = 0; i < n; i++) { const { a, f } = w[i]; U.uPLPos.value[i].set(a.x, a.y, a.z, a.R); U.uPLCol.value[i].set(a.r * f, a.g * f, a.b * f); } U.uPLN.value = n; this.l = this.l.filter(a => a.life >= 0); }
  clear() { this.l.length = 0; U.uPLN.value = 0; }
}

/** Chunks, splinters and shell casings that bounce around and come to rest. */
export class Debris {
  private l: { i: Item; b: Batch; vx: number; vy: number; vz: number; ax: number; ay: number; az: number; w: number; t: number; life: number; sm: number; rest: number }[] = [];
  constructor(private batch: (m: string) => Batch, private solids: () => Solids | null, private parts: Particles, private clink?: (m: string, x: number, y: number, z: number) => void) { }
  add(m: string, x: number, y: number, z: number, vx: number, vy: number, vz: number, s = 1, life = 9, smoke = 0, burnt = 1) { if (this.l.length >= Q.debris) { const o = this.l.shift()!; o.b.remove(o.i); } let b: Batch; try { b = this.batch(m); } catch { return; } b.far = Math.max(b.far, .5); const i = new Item(); i.at(x, y, z); i.s = s; i.a = burnt; const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(rnd(6), rnd(6), rnd(6))); i.qx = q.x; i.qy = q.y; i.qz = q.z; i.qw = q.w; b.add(i); const a = new THREE.Vector3(rnd(-1, 1), rnd(-1, 1), rnd(-1, 1)).normalize(); this.l.push({ i, b, vx, vy, vz, ax: a.x, ay: a.y, az: a.z, w: rnd(4, 16), t: 0, life: life * rnd(.7, 1.2), sm: smoke, rest: 0 }); }
  private q = new THREE.Quaternion(); private p = new THREE.Quaternion(); private v = new THREE.Vector3();
  step(dt: number) {
    const w = this.solids(); for (let k = this.l.length - 1; k >= 0; k--) {
      const d = this.l[k], i = d.i; d.t += dt; if (d.t > d.life) { d.b.remove(i); this.l.splice(k, 1); continue; } if (d.rest > 3) { if (d.t > d.life - 1) { i.s *= 1 - dt * 2.5; d.b.touch(i); } continue; }
      d.vy -= 9.8 * dt; const nx = i.x + d.vx * dt, nz = i.z + d.vz * dt; let ny = i.y + d.vy * dt; const f = w ? w.floor(nx, nz, i.y + .25, 4) : 0; if (ny < f + .02 && f > -1e8) { ny = f + .02; if (d.vy < -2.2 && d.rest === 0) this.clink?.(d.b.def.name, nx, ny, nz); if (Math.abs(d.vy) < 1.2) d.rest++; d.vy *= -.32; d.vx *= .55; d.vz *= .55; d.w *= .5; } i.x = nx; i.y = ny; i.z = nz; this.v.set(d.ax, d.ay, d.az); this.p.setFromAxisAngle(this.v, d.w * dt); this.q.set(i.qx, i.qy, i.qz, i.qw).premultiply(this.p); i.qx = this.q.x; i.qy = this.q.y; i.qz = this.q.z; i.qw = this.q.w; d.b.touch(i);
      if (d.sm > 0 && d.t < 1.1 && Math.random() < dt * 26) this.parts.add(Sp.smoke0 + (Math.random() * 3 | 0), i.x, i.y, i.z, { s0: .12 * d.sm, s1: .8 * d.sm, life: 1.3, col: [.22, .20, .18], a: .4, wind: .6, drag: 1 });
    }
  }
  clear() { for (const d of this.l) d.b.remove(d.i); this.l.length = 0; }
}

const DUST: Record<number, C3> = { [Mt.sand]: [.62, .50, .34], [Mt.dirt]: [.42, .32, .22], [Mt.rock]: [.55, .46, .36], [Mt.concrete]: [.58, .56, .52], [Mt.plaster]: [.72, .66, .56], [Mt.metal]: [.4, .4, .4], [Mt.wood]: [.46, .34, .22], [Mt.glass]: [.8, .85, .88], [Mt.fabric]: [.45, .42, .36], [Mt.flesh]: [.3, .02, .02], [Mt.armor]: [.4, .4, .4], [Mt.sandbag]: [.60, .50, .36] };
interface Emitter { x: number; y: number; z: number; kind: 'fire' | 'smoke' | 'column'; s: number; t: number; acc: number; follow?: { x: number; y: number; z: number }; id: number }
export class Fx {
  parts: Particles; streaks: Streaks; decals: Decals; lights = new Lights(); debris: Debris; private em: Emitter[] = []; shake = 0; blood = true; private ids = 1; scale: number;
  constructor(public gfx: Gfx, batch: (m: string) => Batch, public solids: () => Solids | null, clink?: (m: string, x: number, y: number, z: number) => void) { this.parts = new Particles(gfx); this.streaks = new Streaks(gfx); this.decals = new Decals(gfx); this.debris = new Debris(batch, solids, this.parts, clink); this.scale = Q.level === 0 ? .5 : Q.level === 1 ? .8 : 1; }
  async load() { await Promise.all([this.parts.load(), this.decals.load()]); }
  private near(x: number, y: number, z: number) { const c = U.uCam.value; return Math.hypot(x - c.x, y - c.y, z - c.z); }
  private n(k: number) { return Math.max(1, Math.round(k * this.scale)); }
  /** Muzzle flash, smoke and light. `s` is 1 for a rifle, about 6 for a tank gun. */
  muzzle(x: number, y: number, z: number, dx: number, dy: number, dz: number, s: number, supp = false, own = false, mine = false) {
    const d = this.near(x, y, z); if (d > 900 && s < 3) return; if (!supp) { const k = own ? .55 : 1; this.parts.add(Sp.star, x + dx * .06 * s, y + dy * .06 * s, z + dz * .06 * s, { s0: .16 * s * k, s1: .22 * s * k, life: .045, heat: 1.3, a: own ? .6 : .9, lit: 0, fin: .01 }); this.parts.add(Sp.glow, x + dx * .2 * s, y + dy * .2 * s, z + dz * .2 * s, { s0: .35 * s * k, s1: .1, life: .05, heat: 1.2, a: own ? .22 : .5, lit: 0, fin: .01 }); if (d < 140) this.lights.add(x + dx * .4, y + dy * .4 + .1, z + dz * .4, [9 * s, 5.5 * s, 2.2 * s], 5 + s * 3, .06); }
    if (d < 120 || s > 3) for (let i = 0; i < (s > 3 ? this.n(mine ? 5 : 9) : 1); i++) this.parts.add(Sp.smoke0 + (Math.random() * 3 | 0), x + dx * .2 * s, y + dy * .2 * s, z + dz * .2 * s, { v: [dx * rnd(1, 4) * s + rnd(-.4, .4) * s, dy * 2 * s + rnd(.1, .5) * s, dz * rnd(1, 4) * s + rnd(-.4, .4) * s], s0: .05 * s, s1: rnd(.35, .6) * s, life: rnd(.5, .9) * Math.sqrt(s) * (mine ? .55 : 1), col: [.66, .63, .58], a: s > 3 ? (mine ? .3 : .5) : own ? .10 : .2, drag: 4, wind: .5 });
    if (s > 3) { const w = this.solids(), g = w?.ground?.height(x, z) ?? -1e9; if (y - g < 4) for (let i = 0; i < this.n(mine ? 9 : 14); i++) { const a = rnd(6.28); this.parts.add(Sp.smoke0 + (Math.random() * 4 | 0), x + Math.cos(a) * 1.2 + dx * 2, g + .2, z + Math.sin(a) * 1.2 + dz * 2, { v: [Math.cos(a) * rnd(4, 9) + dx * 6, rnd(.4, 1.8), Math.sin(a) * rnd(4, 9) + dz * 6], s0: .5, s1: rnd(2, 3.6), life: rnd(1.4, 3) * (mine ? .55 : 1), col: DUST[Mt.sand], a: mine ? .2 : .34, drag: 2.4, wind: .5 }); } }
  }
  /** Smoke and fire behind a launcher. */
  backblast(x: number, y: number, z: number, dx: number, dy: number, dz: number) { for (let i = 0; i < this.n(12); i++) this.parts.add(Sp.smoke0 + (Math.random() * 3 | 0), x, y, z, { v: [dx * rnd(4, 14) + rnd(-1, 1), dy * 8 + rnd(-.5, 1), dz * rnd(4, 14) + rnd(-1, 1)], s0: .2, s1: rnd(1, 2), life: rnd(.8, 1.8), col: [.7, .68, .64], a: .4, drag: 3.4, wind: .5 }); this.parts.add(Sp.glow, x, y, z, { s0: .8, s1: .3, life: .08, heat: 1.4, lit: 0 }); this.lights.add(x, y, z, [30, 18, 8], 12, .1); }
  /** A bullet or shell fragment striking something. */
  impact(h: Hit, dx: number, dy: number, dz: number, k = 1) {
    const d = this.near(h.x, h.y, h.z); if (d > 260) return; const { x, y, z, nx, ny, nz } = h, m = h.mat, c = DUST[m] ?? DUST[0], r = dx * nx + dy * ny + dz * nz, rx = dx - 2 * r * nx, ry = dy - 2 * r * ny, rz = dz - 2 * r * nz;
    if (m === Mt.metal || m === Mt.armor) { for (let i = 0; i < this.n(d < 60 ? 6 : 2); i++) this.streaks.spark(x, y, z, rx * rnd(3, 11) + rnd(-3, 3), ry * rnd(3, 9) + rnd(0, 4), rz * rnd(3, 11) + rnd(-3, 3), rnd(.12, .4)); this.parts.add(Sp.glow, x + nx * .03, y + ny * .03, z + nz * .03, { s0: .12 * k, s1: .04, life: .06, heat: 1.2, lit: 0 }); this.parts.add(Sp.smoke0, x + nx * .05, y + ny * .05, z + nz * .05, { v: [nx * .6, ny * .6 + .2, nz * .6], s0: .04, s1: .3 * k, life: .6, col: c, a: .3, drag: 2 }); if (m === Mt.metal) this.decals.add(Dc.metal, x, y, z, nx, ny, nz, .045 * k); else this.decals.add(Dc.metal, x, y, z, nx, ny, nz, .03 * k, .6); return; }
    const soft = m === Mt.sand || m === Mt.dirt; for (let i = 0; i < this.n(d < 70 ? 4 : 2); i++) this.parts.add(Sp.smoke0 + (Math.random() * 4 | 0), x + nx * .05, y + ny * .05, z + nz * .05, { v: [nx * rnd(.6, 2.6) + rx * .7 + rnd(-.4, .4), ny * rnd(.6, 2.8) + .3 + rnd(0, .4), nz * rnd(.6, 2.6) + rz * .7 + rnd(-.4, .4)], s0: .05 * k, s1: rnd(.3, .65) * k * (soft ? 1.4 : 1), life: rnd(.5, 1.1), col: c, a: soft ? .5 : .42, drag: 3, wind: .5 });
    if (soft && ny > .5) this.parts.add(Sp.spray0 + (Math.random() * 2 | 0), x, y + .34 * k, z, { v: [0, .5, 0], s0: .16 * k, s1: .5 * k, life: .34, col: c, a: .8, rot: rnd(-.2, .2), rv: 0 }); else for (let i = 0; i < this.n(3); i++) this.parts.add(Sp.chip, x, y, z, { v: [nx * rnd(1, 4) + rnd(-1.4, 1.4), ny * rnd(1, 4) + rnd(0, 2.4), nz * rnd(1, 4) + rnd(-1.4, 1.4)], s0: .018 * k, s1: .016 * k, life: rnd(.4, .8), col: c, grav: 9.8, rv: rnd(-20, 20) });
    if (h.mover) return; this.decals.add(m === Mt.wood ? Dc.wood : m === Mt.glass ? Dc.glass : soft || m === Mt.sandbag ? Dc.dirt : Math.random() < .5 ? Dc.concrete0 : Dc.concrete1, x, y, z, nx, ny, nz, (m === Mt.glass ? .16 : soft ? .10 : .065) * k);
  }
  hitFlesh(x: number, y: number, z: number, dx: number, dy: number, dz: number, big = false) { if (!this.blood) { this.parts.add(Sp.smoke0, x, y, z, { v: [dx, .3, dz], s0: .05, s1: .3, life: .4, col: [.5, .42, .32], a: .4, drag: 3 }); return; } this.parts.add(Sp.blood, x, y, z, { v: [dx * .9, dy * .5 + .3, dz * .9], s0: .06, s1: big ? .5 : .28, life: .38, col: [.32, .014, .012], a: .85, drag: 3 }); for (let i = 0; i < this.n(3); i++) this.parts.add(Sp.chip, x, y, z, { v: [dx * rnd(.5, 3) + rnd(-.8, .8), rnd(0, 2), dz * rnd(.5, 3) + rnd(-.8, .8)], s0: .012, s1: .01, life: .7, col: [.22, .008, .008], grav: 9.8 }); }
  splat(x: number, y: number, z: number, nx: number, ny: number, nz: number, s: number) { if (this.blood) this.decals.add(Dc.blood0 + (Math.random() * 3 | 0), x, y, z, nx, ny, nz, s, .95); }
  explode(x: number, y: number, z: number, p: number, o: { fire?: boolean; ground?: boolean; mat?: Mt; air?: boolean } = {}) {
    const P = this.parts, d = this.near(x, y, z), c = DUST[o.mat ?? Mt.sand] ?? DUST[0], ground = o.ground !== false && !o.air, s = p / 9, far = d > 700; const q = Math.sqrt(s);
    P.add(Sp.glow, x, y + .3 * s, z, { s0: 1.4 * p * .5, s1: .5, life: .13, heat: 2.2, lit: 0, fin: .01 }); P.add(Sp.star, x, y + .3, z, { s0: p * .35, s1: p * .5, life: .09, heat: 1.6, lit: 0, fin: .01 }); this.lights.add(x, y + 1.2, z, [170 * s, 96 * s, 38 * s], 16 + p * 3.4, .16); this.lights.add(x, y + 1.6, z, [26 * s, 11 * s, 3 * s], 10 + p * 2, .8 * q, .4);
    for (let i = 0; i < this.n(far ? 6 : 13); i++) { const a = rnd(6.28), e = rnd(.1, 1.1), v = rnd(3, 11) * q; P.add(Sp.fire0 + (Math.random() * 2 | 0), x + rnd(-.3, .3) * s, y + .3 * s, z + rnd(-.3, .3) * s, { v: [Math.cos(a) * Math.cos(e) * v, Math.sin(e) * v * 1.15, Math.sin(a) * Math.cos(e) * v], s0: .5 * s, s1: rnd(1.4, 2.4) * s, life: rnd(.35, .8) * q, col: [.12, .10, .09], heat: 1, a: .95, drag: 4.2, rv: rnd(-1.5, 1.5) }); }
    for (let i = 0; i < this.n(far ? 7 : 15); i++) { const a = rnd(6.28), v = rnd(1.5, 6) * q, up = rnd(2, 9) * q; P.add(Sp.smoke0 + (Math.random() * 4 | 0), x + rnd(-.5, .5) * s, y + rnd(.2, 1) * s, z + rnd(-.5, .5) * s, { v: [Math.cos(a) * v, up, Math.sin(a) * v], s0: .7 * s, s1: rnd(2.6, 5) * s, life: rnd(2.2, 5) * q, col: o.fire ? [.055, .05, .047] : [c[0] * .42, c[1] * .40, c[2] * .38], a: .62, drag: 1.7, wind: 1, grav: -.35, heat: o.fire ? .28 : .12, fin: .04 }); }
    if (ground) { for (let i = 0; i < this.n(far ? 6 : 18); i++) { const a = i / 18 * 6.28 + rnd(-.2, .2), v = rnd(7, 15) * q; P.add(Sp.smoke0 + (Math.random() * 4 | 0), x + Math.cos(a) * s * .6, y + .3, z + Math.sin(a) * s * .6, { v: [Math.cos(a) * v, rnd(.4, 2.2), Math.sin(a) * v], s0: .6 * s, s1: rnd(2, 3.8) * s, life: rnd(1.6, 3.6) * q, col: c, a: .42, drag: 2.6, wind: .8 }); } for (let i = 0; i < this.n(5); i++) P.add(Sp.spray0 + (i & 1), x + rnd(-.4, .4), y + p * .24, z + rnd(-.4, .4), { v: [rnd(-1, 1), rnd(4, 9) * q, rnd(-1, 1)], s0: p * .14, s1: p * rnd(.4, .62), life: rnd(.5, .9) * q, col: [c[0] * .6, c[1] * .55, c[2] * .5], a: .95, rot: rnd(-.35, .35), rv: 0, drag: 1.5, grav: 6 }); this.decals.add(Dc.scorch0 + (Math.random() * 2 | 0), x, y + .03, z, 0, 1, 0, p * .34, .95); }
    if (!far) { for (let i = 0; i < this.n(16); i++) { const a = rnd(6.28), v = rnd(6, 26) * q; this.streaks.spark(x, y + .3, z, Math.cos(a) * v, rnd(3, 18) * q, Math.sin(a) * v, rnd(.4, 1.2), .014 * q, [22, 10, 3]); } if (d < 220) for (let i = 0; i < this.n(6); i++) { const a = rnd(6.28), v = rnd(4, 13) * q; this.debris.add(o.fire ? 'metalbit' : Math.random() < .5 ? 'chunk_b' : 'chunk_a', x, y + .4, z, Math.cos(a) * v, rnd(5, 13) * q, Math.sin(a) * v, rnd(.35, .9) * q * .7, 7, o.fire ? .8 : .4, o.fire ? .2 : 1); } }
    this.shake = Math.max(this.shake, clamp(p * p * .55 / (d + 6), 0, 2.2)); if (o.fire) this.fire(x, y, z, clamp(s, .6, 2), 14);
  }
  /** Smoke grenade or screen. Returns nothing; the simulation tracks how much it hides. */
  smokePuff(x: number, y: number, z: number, r: number, c: C3 = [.78, .78, .76]) { const a = rnd(6.28); this.parts.add(Sp.smoke0 + (Math.random() * 3 | 0), x, y, z, { v: [Math.cos(a) * r * .5, rnd(.3, 1.1), Math.sin(a) * r * .5], s0: .5, s1: r * rnd(.7, 1), life: rnd(5, 9), col: c, a: .72, drag: .9, wind: .35, fin: .1 }); }
  breakUp(m: string, count: number, x: number, y: number, z: number, r: number, power: number, col: Mt) { const n = this.n(Math.min(count, 18)), v = clamp(power / 40, 1.5, 8); for (let i = 0; i < n; i++) this.debris.add(m === 'chunk_a' && Math.random() < .5 ? 'chunk_b' : m, x + rnd(-r, r) * .6, y + rnd(-r, r) * .4, z + rnd(-r, r) * .6, rnd(-v, v), rnd(1, v * 1.4), rnd(-v, v), rnd(.6, 1.3), 10); const c = DUST[col] ?? DUST[0]; for (let i = 0; i < this.n(4 + r * 3); i++) this.parts.add(Sp.smoke0 + (Math.random() * 4 | 0), x + rnd(-r, r) * .6, y + rnd(-r * .4, r * .4), z + rnd(-r, r) * .6, { v: [rnd(-1.6, 1.6), rnd(.3, 2), rnd(-1.6, 1.6)], s0: r * .3, s1: r * rnd(.7, 1.2) + .4, life: rnd(1.6, 4), col: c, a: .5, drag: 1.3, wind: .6 }); }
  fire(x: number, y: number, z: number, s: number, time: number, follow?: Emitter['follow']) { this.em.push({ x, y, z, kind: 'fire', s, t: time, acc: 0, follow, id: this.ids }); return this.ids++; }
  column(x: number, y: number, z: number, s: number, time: number, follow?: Emitter['follow']) { this.em.push({ x, y, z, kind: 'column', s, t: time, acc: 0, follow, id: this.ids }); return this.ids++; }
  stop(id: number) { const i = this.em.findIndex(e => e.id === id); if (i >= 0) this.em.splice(i, 1); }
  /** Dust thrown up by tracks, wheels and running feet. */
  trackDust(x: number, y: number, z: number, vx: number, vz: number, s: number) { if (this.near(x, y, z) > 900) return; this.parts.add(Sp.smoke0 + (Math.random() * 4 | 0), x, y + .15, z, { v: [vx * .25 + rnd(-.7, .7), rnd(.5, 1.5), vz * .25 + rnd(-.7, .7)], s0: .4 * s, s1: rnd(1.8, 3.4) * s, life: rnd(1.6, 3.4), col: DUST[Mt.sand], a: .28, drag: 1, wind: .8 }); }
  trail(x: number, y: number, z: number, s: number, c: C3 = [.72, .70, .66], life = 2.2) { this.parts.add(Sp.smoke0 + (Math.random() * 3 | 0), x, y, z, { v: [rnd(-.2, .2), rnd(0, .3), rnd(-.2, .2)], s0: .12 * s, s1: rnd(.6, 1) * s, life: life * rnd(.7, 1.2), col: c, a: .42, wind: .6, drag: .6 }); }
  /** Water thrown up by a hull, a hand, a bullet or a shell. */
  splash(x: number, y: number, z: number, k: number) {
    if (k <= 0) return; const col: C3 = [.72, .77, .78]; if (k > 2.5) { for (let i = 0; i < this.n(14); i++) { const a = rnd(6.28), r = rnd(0, k * .28); this.parts.add(Sp.spray0 + (Math.random() * 2 | 0), x + Math.cos(a) * r, y + rnd(0, k * .5), z + Math.sin(a) * r, { v: [Math.cos(a) * rnd(.4, 1.6), k * rnd(1.4, 3.4), Math.sin(a) * rnd(.4, 1.6)], s0: k * .35, s1: k * rnd(.7, 1.2), life: rnd(1.3, 2.2), col, a: .75, grav: 7, drag: .25, rot: rnd(-.3, .3), rv: 0 }); } this.parts.add(Sp.smoke1, x, y + .4, z, { v: [0, .3, 0], s0: k, s1: k * 2.6, life: 2.4, col, a: .35, drag: 2 }); return; }
    this.parts.add(Sp.spray0 + (Math.random() * 2 | 0), x, y + .28 * k, z, { v: [0, 1.4 * k, 0], s0: .22 * k + .06, s1: .9 * k + .1, life: .45 + .2 * k, col, a: .7, grav: 5, rot: rnd(-.2, .2), rv: 0 }); for (let i = 0; i < this.n(4); i++) this.parts.add(Sp.chip, x, y + .05, z, { v: [rnd(-1.6, 1.6) * k, rnd(1.4, 4) * Math.sqrt(k), rnd(-1.6, 1.6) * k], s0: .028, s1: .014, life: rnd(.4, .8), col, a: .8, grav: 9.8 });
  }
  /** Spray off the bow of a boat at speed. */
  bow(x: number, y: number, z: number, vx: number, vz: number, k: number) { this.parts.add(Sp.smoke0 + (Math.random() * 3 | 0), x, y + .15, z, { v: [vx + rnd(-.8, .8), rnd(.8, 2.6) * k, vz + rnd(-.8, .8)], s0: .25 * k, s1: rnd(1.0, 1.9) * k, life: rnd(.5, 1.0), col: [.74, .79, .80], a: .34, grav: 4, drag: 1.2 }); }
  /** One burning flare falling away from an aircraft. */
  flare(x: number, y: number, z: number, vx: number, vy: number, vz: number) { this.parts.add(Sp.glow, x, y, z, { v: [vx, vy, vz], s0: 1.8, s1: .7, life: 2.6, col: [1, .86, .62], a: 1, heat: 34, lit: 0, grav: 6, drag: .9 }); for (let i = 0; i < this.n(7); i++) this.parts.add(Sp.smoke0 + (i % 3), x, y, z, { v: [vx * (1 - i * .08) + rnd(-.4, .4), vy * (1 - i * .08), vz * (1 - i * .08) + rnd(-.4, .4)], s0: .3, s1: rnd(1.4, 2.4), life: rnd(1.8, 3.2), col: [.82, .81, .78], a: .32, grav: 5 - i * .4, drag: .9, wind: .4 }); this.lights.add(x, y, z, [30, 22, 12], 40, 1.2); }
  /** Rotor wash on water. */
  wash(x: number, y: number, z: number, r: number) { const a = rnd(6.28); this.parts.add(Sp.smoke0 + (Math.random() * 3 | 0), x + Math.cos(a) * r, y + .15, z + Math.sin(a) * r, { v: [Math.cos(a) * 11, rnd(.4, 1.6), Math.sin(a) * 11], s0: .4, s1: rnd(1.6, 2.8), life: rnd(.6, 1.2), col: [.74, .79, .80], a: .26, drag: 1.1 }); }
  downwash(x: number, y: number, z: number, r: number) { const a = rnd(6.28); this.parts.add(Sp.smoke0 + (Math.random() * 4 | 0), x + Math.cos(a) * r, y + .4, z + Math.sin(a) * r, { v: [Math.cos(a) * 13, rnd(.5, 2.4), Math.sin(a) * 13], s0: 1, s1: rnd(3, 5), life: rnd(1.2, 2.2), col: DUST[Mt.sand], a: .22, drag: .9 }); }
  step(dt: number) {
    for (let i = this.em.length - 1; i >= 0; i--) {
      const e = this.em[i]; e.t -= dt; if (e.t <= 0) { this.em.splice(i, 1); continue; } if (e.follow) { e.x = e.follow.x; e.y = e.follow.y; e.z = e.follow.z; } const d = this.near(e.x, e.y, e.z); if (e.kind !== 'column' && d > 700) continue; const rate = (e.kind === 'fire' ? (d < 150 ? 26 : 9) : (d < 900 ? 3.4 : 2)) * this.scale, f = Math.min(1, e.t * .5); e.acc += dt * rate;
      while (e.acc > 1) { e.acc--; if (e.kind === 'fire') { const r = e.s * .55; this.parts.add(Sp.fire0 + (Math.random() * 2 | 0), e.x + rnd(-r, r), e.y + .1 * e.s, e.z + rnd(-r, r), { v: [rnd(-.3, .3), rnd(1.4, 3) * Math.sqrt(e.s), rnd(-.3, .3)], s0: rnd(.3, .6) * e.s, s1: .16 * e.s, life: rnd(.4, .9) * Math.sqrt(e.s), heat: 1, col: [.1, .08, .07], a: .85 * f, wind: .7, fin: .2 }); if (Math.random() < .35) this.parts.add(Sp.smoke0 + (Math.random() * 4 | 0), e.x + rnd(-r, r), e.y + 1.4 * e.s, e.z + rnd(-r, r), { v: [rnd(-.3, .3), rnd(1.6, 3) * Math.sqrt(e.s), rnd(-.3, .3)], s0: .6 * e.s, s1: rnd(2, 3.4) * e.s, life: rnd(3, 5.5), col: [.06, .055, .05], a: .5 * f, wind: 1.2, drag: .25 }); if (Math.random() < .3 && d < 90) this.streaks.spark(e.x + rnd(-r, r), e.y + e.s * .6, e.z + rnd(-r, r), rnd(-1, 1), rnd(2, 5), rnd(-1, 1), rnd(.5, 1.2), .008); } else this.parts.add(Sp.smoke0 + (Math.random() * 4 | 0), e.x + rnd(-1, 1) * e.s, e.y + e.s, e.z + rnd(-1, 1) * e.s, { v: [rnd(-.4, .4), rnd(3.4, 5.6) * Math.sqrt(e.s) * .8, rnd(-.4, .4)], s0: 1.4 * e.s, s1: rnd(7, 11) * e.s, life: rnd(11, 17), col: [.05, .047, .045], a: .66 * f, wind: 2.4, drag: .09, fin: .06, rv: rnd(-.12, .12) }); }
      if (e.kind === 'fire' && d < 80 && Math.random() < dt * 14) this.lights.add(e.x, e.y + 1, e.z, [10 * e.s, 4.6 * e.s, 1.2 * e.s], 7 + e.s * 4, .12, .4);
    }
    this.parts.step(dt); this.debris.step(dt); this.lights.step(dt, U.uCam.value); this.shake *= Math.exp(-3.2 * dt);
  }
  /** Removes everything from the renderer. */
  dispose() { this.gfx.onParticles = undefined; for (const m of [this.parts.mesh, this.streaks.mesh, this.decals.mesh]) { m.removeFromParent(); m.geometry.dispose(); const t = (m.material as THREE.ShaderMaterial).uniforms.uTex?.value; if (t && t !== WHITE) t.dispose(); (m.material as THREE.Material).dispose(); } U.uPLN.value = 0; }
  clear() { this.em.length = 0; this.parts.clear(); this.streaks.clear(); this.decals.clear(); this.debris.clear(); this.lights.clear(); this.shake = 0; }
}
