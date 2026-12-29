import * as THREE from 'three';
import { Q } from './quality';
import { U, WHITE, qualityDefines } from './uniforms';
import { refreshMaterials, trackMaterial } from './solid';
import * as P from './post';
import skies from './skies.json';

const turned = (v: number[], a: number) => { const c = Math.cos(a), s = Math.sin(a); return [v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c]; };
/** Turns the ambient light (nine spherical harmonics per colour) around the vertical axis. */
/** Where the light of a look comes from. The shadows of the mountains are worked out with it before the look itself is set. */
export function sunOf(k: Look): number[] { const v = k.sunDir ?? turned((skies[k.sky] as any).sun, (k.turn ?? 0) * Math.PI / 180), l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; }
function turnSH(L: number[][], a: number) {
  if (!a) return L; const o = L.map(q => [...q]), c = Math.cos(a), s = Math.sin(a), A = 1.092548 / 2, B = .315392, C = .546274;
  for (let k = 0; k < 3; k++) { const [x, , z] = turned([L[3][k], 0, L[2][k]], a); o[3][k] = x; o[2][k] = z; const xy = A * L[4][k], yz = A * L[5][k], xz = A * L[7][k], zz = 2 * B * L[6][k], xx = -B * L[6][k] + C * L[8][k]; const p = turned([xy, 0, yz], a), xx2 = c * c * xx + 2 * c * s * xz + s * s * zz, zz2 = s * s * xx - 2 * c * s * xz + c * c * zz, xz2 = -c * s * xx + (c * c - s * s) * xz + c * s * zz; o[4][k] = p[0] / A; o[5][k] = p[2] / A; o[7][k] = xz2 / A; o[6][k] = zz2 / (2 * B); o[8][k] = (xx2 + B * o[6][k]) / C; } return o;
}
export interface Look { sky: keyof typeof skies; exposure?: number; gain?: [number, number, number]; lift?: [number, number, number]; contrast?: number; saturation?: number; vignette?: number; fog?: number; fogFall?: number; fogBase?: number; fogMax?: number; fogTint?: [number, number, number]; haze?: number; sunK?: number; ambK?: number; dust?: [number, number, number, number]; /** Snow: the height where it starts, how gradual that is, and how much of it there is. */ snow?: [number, number, number]; /** Rain: how wet everything is, how much of the level ground is puddles (0.3 some, 0.5 plenty), and whether drops still fall into them. */ wet?: [number, number, number]; adapt?: number; /** How much brighter the eye may make a dark room. */ adaptMax?: number; shaft?: number; smoke?: [number, number, number, number]; sunDir?: [number, number, number]; /** Turns the whole sky to the left, in degrees, sun included. */ turn?: number }
const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
const fsCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

class Pass {
  mat: THREE.ShaderMaterial; scene = new THREE.Scene();
  constructor(frag: string, public uni: Record<string, THREE.IUniform>, defines: Record<string, any> = {}, vert = P.FSQ) {
    this.mat = new THREE.ShaderMaterial({ vertexShader: vert, fragmentShader: frag, uniforms: uni, defines, depthTest: false, depthWrite: false }); const m = new THREE.Mesh(tri, this.mat); m.frustumCulled = false; this.scene.add(m);
  }
}
/** Things that choose their own visible set. Pass 0 is the main view, 1-4 are shadow cascades. */
export interface Culler { cull(pass: number, planes: THREE.Plane[], cam: THREE.Vector3, zoom: number, range: number): void }
export interface GfxStats { fps: number; ms: number; calls: number; tris: number; scale: number }

export class Gfx {
  r: THREE.WebGLRenderer; scene = new THREE.Scene(); cam = new THREE.PerspectiveCamera(65, 1.6, .2, 12000); parts = new THREE.Scene();
  viewFov = 54; scale = 1; w = 1; h = 1; stats: GfxStats = { fps: 0, ms: 0, calls: 0, tris: 0, scale: 1 };
  private rt!: THREE.WebGLRenderTarget; private part!: THREE.WebGLRenderTarget; private ldr!: THREE.WebGLRenderTarget; private ao: THREE.WebGLRenderTarget | null = null; private ao2: THREE.WebGLRenderTarget | null = null; private bloom: THREE.WebGLRenderTarget[] = []; private adapt: THREE.WebGLRenderTarget[] = []; private shadow!: THREE.WebGLRenderTarget;
  private pAO!: Pass; private pBlur!: Pass; private pDown!: Pass; private pUp!: Pass; private pAdapt!: Pass; private pComp!: Pass; private pFinal!: Pass; private sky!: THREE.Mesh; skyMat!: THREE.ShaderMaterial;
  private sCams = Array.from({ length: 4 }, () => new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1)); private frame = 0; private twins = new Map<THREE.Object3D, THREE.Mesh>(); shadowScene = new THREE.Scene(); cullers = new Set<Culler>(); private fr6 = new THREE.Frustum(); private pm = new THREE.Matrix4();
  fx = { damage: 0, flash: 0, flashCol: new THREE.Vector3(1, 1, 1), black: 0, supp: 0, nv: 0, scope: 0, haze: 0, rad: 0 }; adaptReset = true; look: Look = { sky: 'golden' }; private skyTex: THREE.Texture | null = null;
  constructor(public canvas: HTMLCanvasElement) {
    this.r = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance' });
    this.r.autoClear = false; this.r.info.autoReset = false; this.r.outputColorSpace = THREE.LinearSRGBColorSpace; this.r.toneMapping = THREE.NoToneMapping; this.r.setPixelRatio(1);
    this.r.getContext().getExtension('EXT_color_buffer_float'); this.r.getContext().getExtension('OES_texture_float_linear');
    this.skyMat = trackMaterial(new THREE.ShaderMaterial({ vertexShader: P.SKY_VERT, fragmentShader: P.SKY_FRAG, defines: qualityDefines(), uniforms: { ...U, uSky: { value: WHITE }, uSkyMax: { value: 14 }, uSkyK: { value: 1 }, uSunDisc: { value: 1 }, uInvView2: { value: new THREE.Matrix4() }, uTan2: { value: new THREE.Vector2() }, uSmokeSky: { value: new THREE.Vector4() } }, depthWrite: false, depthFunc: THREE.LessEqualDepth }));
    this.sky = new THREE.Mesh(tri, this.skyMat); this.sky.frustumCulled = false; this.sky.renderOrder = 900; this.scene.add(this.sky);
    this.scene.matrixWorldAutoUpdate = this.shadowScene.matrixWorldAutoUpdate = false; this.build();
  }
  get aspect() { return this.w / this.h; }
  /** Registers a mesh. Pass a depth material to have it cast shadows. */
  add(o: THREE.Object3D, depth: THREE.Material | null = null) { this.scene.add(o); if (depth) { const t = new THREE.Mesh((o as THREE.Mesh).geometry, depth); t.matrixAutoUpdate = false; t.matrixWorld = o.matrixWorld; t.frustumCulled = o.frustumCulled; this.twins.set(o, t); this.shadowScene.add(t); } }
  remove(o: THREE.Object3D) { this.twins.get(o)?.removeFromParent(); this.twins.delete(o); o.removeFromParent(); }
  private cullAll(pass: number, cam: THREE.Camera, zoom: number, range: number) { this.pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); this.fr6.setFromProjectionMatrix(this.pm); for (const c of this.cullers) c.cull(pass, this.fr6.planes, U.uCam.value, zoom, range); }

  build() {
    for (const t of [this.rt, this.part, this.ldr, this.ao, this.ao2, this.shadow, ...this.bloom, ...this.adapt]) t?.dispose(); this.bloom = [];
    const n = THREE.NearestFilter, l = THREE.LinearFilter, hf = THREE.HalfFloatType; const hdr = Q.hdr16 ? { type: hf, format: THREE.RGBAFormat } : { type: THREE.UnsignedInt101111Type as THREE.TextureDataType, format: THREE.RGBFormat };
    const mk = (o: THREE.RenderTargetOptions) => new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false, minFilter: l, magFilter: l, generateMipmaps: false, ...o });
    this.rt = mk({ ...hdr, depthBuffer: true, samples: Q.msaa }); this.rt.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType); this.rt.depthTexture.minFilter = this.rt.depthTexture.magFilter = n;
    this.part = mk({ type: hf }); this.ldr = mk({ type: THREE.UnsignedByteType });
    this.ao = this.ao2 = null; if (Q.ssao) { this.ao = mk({ type: THREE.UnsignedByteType, format: THREE.RGFormat }); this.ao2 = mk({ type: THREE.UnsignedByteType, format: THREE.RGFormat }); }
    if (Q.bloom) for (let i = 0; i < 5; i++) this.bloom.push(mk(hdr)); this.adapt = [mk({ type: hf, minFilter: n, magFilter: n }), mk({ type: hf, minFilter: n, magFilter: n })]; for (const a of this.adapt) a.setSize(1, 1); this.adaptReset = true;
    const S = Q.shadowSize * (Q.cascades > 1 ? 2 : 1); this.shadow = new THREE.WebGLRenderTarget(S, S, { format: THREE.RedFormat, type: THREE.UnsignedByteType, depthBuffer: true, minFilter: n, magFilter: n }); const dt = new THREE.DepthTexture(S, S, THREE.UnsignedIntType); dt.compareFunction = THREE.LessEqualCompare; dt.minFilter = dt.magFilter = l; this.shadow.depthTexture = dt; U.uShadow.value = dt;
    const d = Q.shadowDist; U.uShadowR.value.set(Q.cascades === 1 ? d : d * (Q.cascades === 2 ? .28 : Q.cascades === 3 ? .1 : .055), Q.cascades === 2 ? d : d * (Q.cascades === 3 ? .36 : .17), Q.cascades === 3 ? d : d / 3.2, 1 / S); if (Q.cascades === 4) U.uShadowR.value.z = d / 3.2;
    const nf = { value: new THREE.Vector2(this.cam.near, this.cam.far) }, dep = { value: this.rt.depthTexture };
    this.pAO = new Pass(P.AO_FRAG, { ...U, uNF: nf, uDepth: dep, uPx: { value: new THREE.Vector2() }, uTan: { value: new THREE.Vector2() }, uInvView: { value: new THREE.Matrix4() }, uInvVP: { value: new THREE.Matrix4() } }, { ...qualityDefines(), AO_N: Q.level >= 3 ? 16 : Q.level === 2 ? 11 : 7, SHAFTS: Q.shafts });
    this.pBlur = new Pass(P.AOBLUR_FRAG, { ...U, uNF: nf, uDepth: dep, uTex: { value: null }, uPx: { value: new THREE.Vector2() } });
    this.pDown = new Pass(P.BLOOM_DOWN, { uTex: { value: null }, uPx: { value: new THREE.Vector2() }, uThr: { value: 0 } }); this.pUp = new Pass(P.BLOOM_UP, { uTex: { value: null }, uPx: { value: new THREE.Vector2() } }); this.pUp.mat.blending = THREE.AdditiveBlending; this.pUp.mat.transparent = true;
    this.pAdapt = new Pass(P.ADAPT_FRAG, { uTex: { value: null }, uPrev: { value: null }, uK: { value: .1 } });
    this.pComp = new Pass(P.COMPOSITE_FRAG, { ...U, uNF: nf, uDepth: dep, uScene: { value: this.rt.texture }, uAO: { value: this.ao2?.texture ?? null }, uPart: { value: this.part.texture }, uBloom: { value: this.bloom[0]?.texture ?? null }, uAdapt: { value: null }, uRes: { value: new THREE.Vector2() }, uExp: { value: 1 }, uAdaptAmt: { value: .6 }, uExpLim: { value: new THREE.Vector2(.45, 2.6) }, uGain: { value: new THREE.Vector3(1, 1, 1) }, uLift: { value: new THREE.Vector3() }, uGrade: { value: new THREE.Vector4(1.05, 1, .4, .02) }, uShaftCol: { value: new THREE.Vector3() }, uHaze: { value: 0 }, uDamage: { value: 0 }, uFlash: { value: 0 }, uBlack: { value: 0 }, uSupp: { value: 0 }, uNV: { value: 0 }, uScope: { value: 0 }, uRad: { value: 0 }, uFlashCol: { value: this.fx.flashCol }, uPartPx: { value: new THREE.Vector2() } }, { AO_ON: Q.ssao ? 1 : 0, BLOOM: Q.bloom ? 1 : 0, HAZE: Q.haze ? 1 : 0 });
    this.pFinal = new Pass(P.FINAL_FRAG, { uTex: { value: this.ldr.texture }, uPx: { value: new THREE.Vector2() }, uSharp: { value: Q.sharpen }, uAA: { value: Q.fxaa ? 1 : 0 } });
    this.scale = Q.scale; refreshMaterials(); this.resize(true); this.setLook(this.look);
  }
  resize(force = false) {
    const w = Math.max(2, Math.round(innerWidth * Math.min(devicePixelRatio || 1, Q.level >= 2 ? 1.5 : 1))), h = Math.max(2, Math.round(innerHeight * Math.min(devicePixelRatio || 1, Q.level >= 2 ? 1.5 : 1)));
    if (!force && w === this.w && h === this.h) return; this.w = w; this.h = h; this.r.setSize(w, h, false); this.setScale(this.scale);
  }
  setScale(s: number) {
    this.scale = s; const w = Math.max(2, Math.round(this.w * s)), h = Math.max(2, Math.round(this.h * s)); this.rt.setSize(w, h); this.ldr.setSize(w, h); this.part.setSize(Math.max(2, w * Q.particleScale | 0), Math.max(2, h * Q.particleScale | 0));
    this.ao?.setSize(w >> 1, h >> 1); this.ao2?.setSize(w >> 1, h >> 1); let bw = w >> 1, bh = h >> 1; for (const b of this.bloom) { b.setSize(Math.max(2, bw), Math.max(2, bh)); bw >>= 1; bh >>= 1; }
    this.pComp.uni.uRes.value.set(w, h); this.pFinal.uni.uPx.value.set(1 / w, 1 / h); this.stats.scale = s;
  }
  setLook(k: Look) {
    this.look = k; const s = skies[k.sky] as any; const sunK = k.sunK ?? 1, ambK = k.ambK ?? 1; const ta = (k.turn ?? 0) * Math.PI / 180; U.uTurn.value.set(Math.cos(ta), Math.sin(ta)); U.uSunDir.value.fromArray(sunOf(k)); U.uSunCol.value.fromArray(s.sunE).multiplyScalar(sunK); const sh = turnSH(s.sh, ta); U.uSH.value.forEach((v, i) => v.fromArray(sh[i]).multiplyScalar(ambK)); U.uEnvK.value = ambK;
    const ft = k.fogTint ?? [1, 1, 1]; U.uFogCol.value.fromArray(s.horizonAway).lerp(new THREE.Vector3().fromArray(s.horizon), .5).multiply(new THREE.Vector3(...ft)).multiplyScalar(.8); U.uFogSun.value.fromArray(s.horizonSun).multiply(new THREE.Vector3(...ft)).multiplyScalar(.9);
    U.uFog.value.set(k.fog ?? .00035, k.fogFall ?? .012, k.fogBase ?? 0, k.fogMax ?? 1); if (k.dust) U.uDust.value.fromArray(k.dust); U.uSnow.value.fromArray(k.snow ?? [0, 1, 0]); U.uWet.value.fromArray(k.wet ?? [0, 0, 0]); const c = this.pComp.uni; c.uExp.value = k.exposure ?? 1; c.uGain.value.fromArray(k.gain ?? [1, 1, 1]); c.uLift.value.fromArray(k.lift ?? [0, 0, 0]); c.uGrade.value.set(k.contrast ?? 1.06, k.saturation ?? 1, k.vignette ?? .35, .022); c.uAdaptAmt.value = k.adapt ?? .55; c.uExpLim.value.y = k.adaptMax ?? 2.6; this.fx.haze = k.haze ?? 0; this.skyMat.uniforms.uSkyK.value = ambK; (this.skyMat.uniforms.uSmokeSky.value as THREE.Vector4).fromArray(k.smoke ?? [0, 0, 0, 0]);
    c.uShaftCol.value.copy(U.uSunCol.value).multiplyScalar(k.shaft ?? .035);
  }
  async loadSky(name: string) {
    const [env, img] = await Promise.all([fetch(`${import.meta.env.BASE_URL}assets/sky/${name}.env`).then(r => r.arrayBuffer()), new THREE.TextureLoader().loadAsync(`${import.meta.env.BASE_URL}assets/sky/${name}_${Q.level > 0 ? 'hi' : 'lo'}.webp`)]);
    const u = new Uint16Array(env); const mips: { data: Uint16Array; width: number; height: number }[] = []; let o = 0; for (let n = 128; n >= 4; n >>= 1) { mips.push({ data: u.subarray(o, o + n * n * 4), width: n, height: n }); o += n * n * 4; } for (let n = 2; n >= 1; n >>= 1) mips.push({ data: mips[5].data.slice(0, n * n * 4), width: n, height: n });
    const t = new THREE.DataTexture(mips[0].data as any, 128, 128, THREE.RGBAFormat, THREE.HalfFloatType); t.mipmaps = mips as any; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true; (U.uEnv.value as THREE.Texture | null)?.dispose(); U.uEnv.value = t;
    img.wrapS = THREE.RepeatWrapping; img.colorSpace = THREE.NoColorSpace; img.generateMipmaps = true; this.skyTex?.dispose(); this.skyTex = img; this.skyMat.uniforms.uSky.value = img;
  }
  private f = new THREE.Vector3(); private c = new THREE.Vector3(); private m = new THREE.Matrix4();
  private shadows() {
    if (!Q.cascades) return; const r = this.r, cam = this.cam; cam.getWorldDirection(this.f); const ty = Math.tan(cam.fov * Math.PI / 360), tx = ty * cam.aspect; const cosT = Math.max(1 / Math.sqrt(1 + ty * ty + tx * tx), .52); const S = Q.shadowSize, multi = Q.cascades > 1; const R = U.uShadowR.value; const rad = [R.x, R.y, R.z, R.z * 3.2]; let any = false;
    for (let i = 0; i < Q.cascades; i++) {
      if (i >= 2 && (this.frame + i) % 2 && this.frame > 4) continue; const rr = rad[i] / (2 * cosT) * 1.04; const sc = this.sCams[i]; this.c.copy(U.uCam.value).addScaledVector(this.f, rr); const texel = 2 * rr / S; (U.uShadowTexel.value as any).setComponent(i, texel);
      sc.position.set(0, 0, 0); sc.up.set(0, 1, 0); if (Math.abs(U.uSunDir.value.y) > .99) sc.up.set(1, 0, 0); sc.lookAt(U.uSunDir.value.clone().negate()); sc.updateMatrixWorld(true); this.m.copy(sc.matrixWorld).invert(); this.c.applyMatrix4(this.m); this.c.x = Math.round(this.c.x / texel) * texel; this.c.y = Math.round(this.c.y / texel) * texel; this.c.applyMatrix4(sc.matrixWorld);
      sc.position.copy(this.c).addScaledVector(U.uSunDir.value, rr + 220); sc.left = sc.bottom = -rr; sc.right = sc.top = rr; sc.near = 0; sc.far = rr * 2 + 260; sc.updateProjectionMatrix(); sc.updateMatrixWorld(true); sc.matrixWorldInverse.copy(sc.matrixWorld).invert();
      const ox = multi ? (i & 1) * .5 : 0, oy = multi ? (i >> 1) * .5 : 0, k = multi ? .25 : .5; U.uShadowMat.value[i].set(k, 0, 0, ox + k, 0, k, 0, oy + k, 0, 0, .5, .5 - .00035 * (i + 1), 0, 0, 0, 1).multiply(sc.projectionMatrix).multiply(sc.matrixWorldInverse);
      if (!any) { any = true; for (const [o, t] of this.twins) t.visible = o.visible; } this.cullAll(i + 1, sc, 1, rad[i]);
      const vx = multi ? (i & 1) * S : 0, vy = multi ? (i >> 1) * S : 0; this.shadow.viewport.set(vx, vy, S, S); this.shadow.scissor.set(vx, vy, S, S); this.shadow.scissorTest = true; r.setRenderTarget(this.shadow); r.clear(true, true, false); r.render(this.shadowScene, sc);
    }
  }
  private pass(p: Pass, t: THREE.WebGLRenderTarget | null) { this.r.setRenderTarget(t); this.r.render(p.scene, fsCam); }
  render(dt: number) {
    const r = this.r, cam = this.cam; this.frame++; r.info.reset(); cam.aspect = this.w / this.h; cam.far = Q.viewDist; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); cam.matrixWorldInverse.copy(cam.matrixWorld).invert(); this.scene.updateMatrixWorld(); U.uCam.value.setFromMatrixPosition(cam.matrixWorld); U.uTime.value += dt;
    const ty = Math.tan(cam.fov * Math.PI / 360), tx = ty * cam.aspect; const s = this.skyMat.uniforms; s.uInvView2.value.copy(cam.matrixWorld); s.uTan2.value.set(tx, ty); const vf = 1 / Math.tan(this.viewFov * Math.PI / 360); U.uViewProj.value.set(vf / cam.aspect, 0, 0, 0, 0, vf, 0, 0, 0, 0, -1.004, -.02, 0, 0, -1, 0);
    this.shadows(); this.cullAll(0, cam, ty / .637, cam.far);
    r.setRenderTarget(this.rt); r.clear(true, true, false); r.render(this.scene, cam);
    const u = this.pAO.uni; u.uNF.value.set(cam.near, cam.far);
    if (this.ao && this.ao2) { u.uPx.value.set(1 / this.ao.width, 1 / this.ao.height); u.uTan.value.set(tx, ty); u.uInvView.value.copy(cam.matrixWorld); this.pass(this.pAO, this.ao); this.pBlur.uni.uTex.value = this.ao.texture; this.pBlur.uni.uPx.value.copy(u.uPx.value); this.pass(this.pBlur, this.ao2); }
    r.setRenderTarget(this.part); r.setClearColor(0, 0); r.clear(true, false, false); this.onParticles?.(this.rt.depthTexture!, cam); r.render(this.parts, cam);
    if (this.bloom.length) { let src: THREE.Texture = this.rt.texture, sw = this.rt.width, sh = this.rt.height; const d = this.pDown.uni; this.bloom.forEach((b, i) => { d.uTex.value = src; d.uPx.value.set(1 / sw, 1 / sh); d.uThr.value = i === 0 ? 1.6 : 0; this.pass(this.pDown, b); if (i === 0) { /* fire and tracers glow too */ this.pUp.uni.uTex.value = this.part.texture; this.pUp.uni.uPx.value.set(1 / this.part.width, 1 / this.part.height); this.pass(this.pUp, b); } src = b.texture; sw = b.width; sh = b.height; }); for (let i = this.bloom.length - 1; i > 0; i--) { this.pUp.uni.uTex.value = this.bloom[i].texture; this.pUp.uni.uPx.value.set(1 / this.bloom[i].width, 1 / this.bloom[i].height); this.pass(this.pUp, this.bloom[i - 1]); } }
    const a = this.pAdapt.uni; a.uTex.value = this.rt.texture; a.uPrev.value = this.adapt[0].texture; a.uK.value = this.adaptReset ? 1 : 1 - Math.exp(-dt * 1.8); this.adaptReset = false; this.pass(this.pAdapt, this.adapt[1]); this.adapt.reverse();
    const c = this.pComp.uni, fx = this.fx; c.uAdapt.value = this.adapt[0].texture; c.uHaze.value = fx.haze; c.uDamage.value = fx.damage; c.uFlash.value = fx.flash; c.uBlack.value = fx.black; if (fx.black > .97) this.adaptReset = true; c.uSupp.value = fx.supp; c.uNV.value = fx.nv; c.uScope.value = fx.scope; c.uRad.value = fx.rad; this.pass(this.pComp, this.ldr); this.pass(this.pFinal, null);
    this.stats.calls = r.info.render.calls; this.stats.tris = r.info.render.triangles;
  }
  onParticles?: (depth: THREE.DepthTexture, cam: THREE.PerspectiveCamera) => void;
  private acc = 0; private fr = 0; private slow = 0;
  /** Tracks frame time and nudges render scale towards the preset's target. */
  tick(ms: number) {
    this.acc += ms; this.fr++; if (this.acc < 500) return; const avg = this.acc / this.fr; this.stats.ms = avg; this.stats.fps = 1000 / avg; this.acc = this.fr = 0; if (!Q.dynamic) return; const t = 1000 / Q.targetFps;
    if (avg > t * 1.08) { if (++this.slow >= 1 && this.scale > Q.minScale) this.setScale(Math.max(Q.minScale, this.scale - .06)); } else if (avg < t * .8) { this.slow--; if (this.slow < -4 && this.scale < Q.scale) { this.setScale(Math.min(Q.scale, this.scale + .04)); this.slow = 0; } } else this.slow = 0;
  }
}
