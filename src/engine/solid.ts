/**
 * The one surface material. Weapons, vehicles, soldiers, buildings and props all use it, so whole categories
 * of objects collapse into single draw calls. Per-vertex data picks a texture layer, metalness, wear and tint.
 */
import * as THREE from 'three';
import { COMMON, LIGHTING, LAYERS_GLSL } from './glsl';
import { U, qualityDefines } from './uniforms';

export type SolidKind = 'mesh' | 'batch' | 'rig' | 'inst';
export interface SolidOpts { kind: SolidKind; skinned?: boolean; view?: boolean; depth?: boolean; double?: boolean; road?: boolean; bones?: { value: THREE.DataTexture | null }; tint?: { value: THREE.Vector4 }; swap?: { value: THREE.Vector4 } }

const VERT = /* glsl */ `
${COMMON}
#include <batching_pars_vertex>
attribute vec4 aCol; attribute vec4 aDat;
#ifdef RIG
attribute vec4 iPos; attribute vec4 iRot; attribute vec4 iTint;
vec3 qrot(vec4 q, vec3 v){ return v + 2.*cross(q.xyz, cross(q.xyz, v) + q.w*v); }
#ifndef INST
uniform highp sampler2D uBones; attribute vec2 iRow; attribute vec4 aBone;
#ifdef SKINNED
attribute vec4 aWeight;
#endif
mat4 bone(int b, int row){ int x = b*3; vec4 a = texelFetch(uBones, ivec2(x,row),0), c = texelFetch(uBones, ivec2(x+1,row),0), d = texelFetch(uBones, ivec2(x+2,row),0); return mat4(a.x,c.x,d.x,0., a.y,c.y,d.y,0., a.z,c.z,d.z,0., a.w,c.w,d.w,1.); }
#endif
#else
uniform vec4 uTint;
#endif
#ifdef VIEW
uniform mat4 uViewProj;
#endif
varying vec3 vW; varying vec3 vN; varying vec2 vUv; varying vec4 vC; varying vec3 vD; flat varying ivec2 vL; varying vec4 vT; varying vec3 vO; flat varying float vH;
void main(){
  vH = 0.; vec3 p = position, n = normal; vO = p; vec4 tint; vec2 uvs = uv;
  #ifdef RIG
    #ifdef INST
    vec3 wp = qrot(iRot, p*iPos.w) + iPos.xyz; n = qrot(iRot, n); tint = iTint;
    #else
    int row = int(iRow.x + .5); int mask = int(iRow.y + .5);
    #ifdef SKINNED
    ivec4 bi = ivec4(aBone + .5); mat4 m = bone(bi.x,row)*aWeight.x; m += bone(bi.y,row)*aWeight.y; if (aWeight.z > 0.) m += bone(bi.z,row)*aWeight.z;
    int part = bi.w; if (part > 0 && ((mask >> (part-1)) & 1) == 0) m = mat4(0.);
    #else
    mat4 m = bone(int(aBone.x+.5), row);
    if (aBone.y > .5) uvs.y += texelFetch(uBones, ivec2(textureSize(uBones,0).x-1,row),0)[int(aBone.y-.5)];
    #endif
    p = (m*vec4(p,1.)).xyz; n = mat3(m)*n;
    vec3 wp = qrot(iRot, p*iPos.w) + iPos.xyz; n = qrot(iRot, n); tint = iTint;
    #endif
  #else
    mat4 mm = modelMatrix; tint = uTint;
    #ifdef USE_BATCHING
      float bid = getIndirectIndex(gl_DrawID); mm = mm * getBatchingMatrix(bid);
      #ifdef USE_BATCHING_COLOR
      tint = getBatchingColor(bid);
      #endif
    #endif
    #ifdef USE_INSTANCING
      mm = mm * instanceMatrix;
    #endif
    vH = hash12(floor(mm[3].xz*1.7)); vec3 wp = (mm*vec4(p,1.)).xyz; n = mat3(mm)*n;
  #endif
  vW = wp; vN = n; vUv = uvs; vC = aCol; vT = tint; int f = int(aDat.x+.5); vL = ivec2(f & 31, f >> 5); vD = vec3(aDat.y/255., aDat.z/128., aDat.w/255.);
  vUv = uvs;
  #ifdef VIEW
    gl_Position = uViewProj * viewMatrix * vec4(wp,1.); gl_Position.z = (gl_Position.z/gl_Position.w*.03 - .97)*gl_Position.w;
  #elif defined(ROAD)
    /* pulled toward the eye along its own ray, so coarse distant terrain never covers it */
    vec4 ev = viewMatrix * vec4(wp,1.); ev.xyz *= 1. - clamp(-ev.z*.00004, .0004, .02); gl_Position = projectionMatrix * ev;
  #else
    gl_Position = projectionMatrix * viewMatrix * vec4(wp,1.);
  #endif
}`;

const FRAG = /* glsl */ `
${COMMON}
#ifdef DEPTH
void main(){ gl_FragColor = vec4(1.); }
#else
${LIGHTING}
${LAYERS_GLSL}
uniform vec4 uDust;
#ifdef RIG
const float uSnowK = .0;
#elif defined(ROAD)
const float uSnowK = .35;
#else
const float uSnowK = 1.;
#endif
vec3 billow(vec2 p){ vec2 i = floor(p), o = vec2(0.); float m = 0.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 c = i + vec2(x, y); float k = hash12(c + 3.1), r = .66 + .34*fract(k*57.); vec2 d = p - c - .5 - (vec2(k, fract(k*91.)) - .5)*.8; float g = r*r - dot(d, d); if (g > m) { m = g; o = d/r; } } return vec3(o, sqrt(m)); }
varying vec3 vW; varying vec3 vN; varying vec2 vUv; varying vec4 vC; varying vec3 vD; flat varying ivec2 vL; varying vec4 vT; varying vec3 vO; flat varying float vH;
void main(){
  vec3 gn = normalize(vN);
  #ifdef DOUBLE
  if (!gl_FrontFacing) gn = -gn;
  #endif
  float dist = distance(vW, uCam);
  vec3 t = texture(uAlb, vec3(vUv, float(vL.x))).rgb; vec3 m = texture(uNrm, vec3(vUv, float(vL.x))).rgb;
  vec3 base = vC.rgb; if ((vL.y & 1) != 0) base *= vT.rgb;
  float lum = dot(t, vec3(.33));
  Surf s; s.alb = base*base*t*2.; s.metal = vD.x; s.rough = sat(m.b*vD.y); s.ao = vC.a; s.emis = vec3(0); s.trans = 0.;
  #if Q > 0
  s.n = perturb(vW, gn, vUv, m.rg*2.-1., 1. - .7*smoothstep(25., 120., dist));
  #else
  s.n = dist < 45. ? perturb(vW, gn, vUv, m.rg*2.-1., 1.-dist/45.) : gn;
  #endif
  /* edge wear: paint rubs down to bare metal on convex edges */
  float w = (vL.y & 6) == 6 ? 0. : smoothstep(.62, .95, vD.z*(.55 + lum*1.0)); 
  if (vL.x == 1) { s.alb = mix(s.alb, vec3(.30,.29,.28), w*.75); s.metal = mix(s.metal, .85, w*.75); s.rough = mix(s.rough, .42, w*.6); }
  else s.alb *= 1. + w*.18;
  /* burnt vehicles and scorched props */
  if (vT.a < .99) { float b = 1.-vT.a; float k = sat(b*(.75+vnoise(vO.xz*3.+vO.y)*.6)); s.alb = mix(s.alb, vec3(.018,.016,.015)+vec3(.10,.045,.02)*smoothstep(.55,.9,vnoise(vO.xy*5.+vO.z*3.)), k); s.rough = mix(s.rough,.92,k); s.metal *= 1.-k*.7; }
  #ifndef VIEW
  { float up = sat(gn.y); float d = uDust.a * (smoothstep(.35,.95,up)*.75 + .18) * (.55 + .9*vnoise(vW.xz*.7+vW.y*.5)) * (vL.x == 7 ? .4 : 1.); d = sat(d*(.7+lum)); s.alb = mix(s.alb, uDust.rgb, d*.75); s.rough = mix(s.rough, .95, d); s.metal *= 1.-d;
    if (uSnow.z > 0. && (vL.y & 6) == 0) { float sn = snowAt(vW, up, vnoise(vW.xz*1.9)*.6 + vnoise(vW.xz*.37)*.4)*uSnowK; sn = smoothstep(.2, .7, sn); s.alb = mix(s.alb, vec3(.76,.80,.86), sn); s.rough = mix(s.rough, .82, sn); s.metal *= 1.-sn; }
    #ifdef ROAD
    wetten(s, vW, gn, lum, 1., dist, 1.);
    #else
    wetten(s, vW, gn, lum, smoothstep(.30, .75, vC.a)*.85, dist, vL.x == 12 ? 1. : 0.);
    #endif
  }
  #endif
  int fl = vL.y & 6; if (fl == 2) s.emis = base*base*vD.y*6.*(1. - uNight.z*(1. - vD.x)); /* metal = 1: has its own battery */ else if (fl == 4) s.trans = .8;
  else if (fl == 6 && uNight.x > 0.) { /* windows: somebody is home, or not */ float wk = uNight.x; for (int i = 0; i < 4; i++) if (distance(vW.xz, uLit[i].xy) < uLit[i].z) wk = uLit[i].w; float h = fract(vD.z*7.31 + vH*3.7), h2 = fract(h*13.7); if (h < wk) s.emis = (h2 < .12 ? vec3(.42,.62,1.) : h2 < .3 ? vec3(1.,.92,.78) : vec3(1.,.66,.34)) * uNight.y * (.45 + .75*fract(h*31.)) * (.55 + .6*vnoise(vO.xy*1.6 + vO.zy*1.3 + h*40.)); }
  vec4 ts = terrShade(vW); float sv = ts.b;
  #ifdef VIEW
  sv = terrShade(uCam).b;
  #endif
  vec3 c = shade(s, vW, gn, dist, sv);
  #ifndef VIEW
  if (fl == 4 && vD.x > .95) { /* a dust storm: weather itself, so it is lit through and through, soft at the crest and thickest at the foot */
    vec2 q = vec2(vO.x + vO.z*.4, vO.y*1.15 + vO.z*.3); q += (vec2(vnoise(q*.006), vnoise(q*.006 + 9.)) - .5)*90.; q.y -= uTime*3.; float h = sat(vO.y/620.); vec3 vd = normalize(vW-uCam), fc = fogColor(vd), n = normalize(vN), b1 = billow(q/135.), b2 = billow(q/52. + 5.), b3 = billow(q/21. + 3.); float near = smoothstep(3200., 700., dist);
    vec2 bn = b1.xy*b1.z*1.35 + b2.xy*b2.z*.85 + b3.xy*b3.z*.42*near; n = normalize(n + vec3(bn.x, bn.y, 0.)); float cr = b1.z*b1.z*.62 + b2.z*b2.z*.36 + b3.z*b3.z*.10*near + vnoise(q/80.)*.12; float lum0 = dot(mix(uFogCol, fc, .22), vec3(.33)), L = (n.y*.5 + .5)*.66 + (dot(n, uSunDir)*.5 + .5)*.22 + (cr - .55)*.62;
    c = mix(vec3(.20,.122,.062)*lum0, vec3(.80,.545,.32)*lum0, smoothstep(.12, 1.0, L + h*.16 - .02)); c = mix(c, vec3(.60,.415,.25)*lum0, smoothstep(.30, .0, h + (cr-.5)*.16)*.8); c = mix(c, fc, sat(.02 + .36*fogAmount(vW) + smoothstep(.72, 1.15, h + (cr-.5)*.3)*.6)); }
  else c = applyFog(c, vW);
  #endif
  #ifdef DEBUGVIEW
  int dm = int(uStorm.w); if (dm == 1) c = s.alb; if (dm == 2) c = s.n*.5+.5; if (dm == 3) c = vec3(s.ao); if (dm == 4) c = vec3(s.metal, s.rough, 0.); if (dm == 5) c = envSpec(reflect(normalize(vW-uCam), s.n), s.rough); if (dm == 6) c = t;
  #endif
  gl_FragColor = vec4(c, 1.);
}
#endif`;

const pool: THREE.ShaderMaterial[] = [];
export function solidMaterial(o: SolidOpts): THREE.ShaderMaterial {
  const defines: Record<string, string | number> = { ...qualityDefines() };
  if (o.kind === 'rig' || o.kind === 'inst') defines.RIG = 1; if (o.kind === 'inst') defines.INST = 1; if (o.skinned) defines.SKINNED = 1; if (o.view) defines.VIEW = 1; if (o.depth) defines.DEPTH = 1; if (o.double) defines.DOUBLE = 1; if (o.road) defines.ROAD = 1;
  const m = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, defines, uniforms: { ...U, uTint: o.tint ?? { value: new THREE.Vector4(1, 1, 1, 1) }, uBones: o.bones ?? { value: null } }, side: o.double || o.depth ? THREE.DoubleSide : THREE.FrontSide });
  m.userData.solid = true; pool.push(m); if (o.depth) { m.colorWrite = false; }
  return m;
}
export function refreshMaterials() { for (const m of pool) { Object.assign(m.defines, qualityDefines()); m.needsUpdate = true; } }
export function trackMaterial(m: THREE.ShaderMaterial) { pool.push(m); return m; }
export function untrackMaterial(m: THREE.ShaderMaterial) { const i = pool.indexOf(m); if (i >= 0) pool.splice(i, 1); m.dispose(); }
