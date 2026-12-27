import { COMMON, LIGHTING } from './glsl';
export const FSQ = /* glsl */ `varying vec2 vUv; void main(){ vUv = position.xy*.5+.5; gl_Position = vec4(position.xy, 1., 1.); }`;
const LIN = /* glsl */ `uniform vec2 uNF; float lin(float d){ d = d*2.-1.; return 2.*uNF.x*uNF.y/(uNF.y+uNF.x-d*(uNF.y-uNF.x)); }`;

/** Half-resolution ambient occlusion (r) and sun-shaft visibility (g). */
export const AO_FRAG = /* glsl */ `
${COMMON}
${LIGHTING}
${LIN}
varying vec2 vUv; uniform sampler2D uDepth; uniform vec2 uPx; uniform mat4 uInvVP; uniform vec2 uTan; uniform mat4 uInvView;
vec3 vp(vec2 uv, float z){ return vec3((uv*2.-1.)*uTan*z, -z); }
void main(){
  float d = texture2D(uDepth, vUv).r; float z = lin(d); float ao = 1.; float n0 = hash12(mod(gl_FragCoord.xy, 4.)+.5);
  if (d > .031 && d < 1. && z < 220.) {
    vec3 p = vp(vUv, z);
    float zl = lin(texture2D(uDepth, vUv-vec2(uPx.x,0)).r), zr = lin(texture2D(uDepth, vUv+vec2(uPx.x,0)).r), zb = lin(texture2D(uDepth, vUv-vec2(0,uPx.y)).r), zt = lin(texture2D(uDepth, vUv+vec2(0,uPx.y)).r);
    vec3 dx = abs(zr-z) < abs(z-zl) ? vp(vUv+vec2(uPx.x,0), zr)-p : p-vp(vUv-vec2(uPx.x,0), zl);
    vec3 dy = abs(zt-z) < abs(z-zb) ? vp(vUv+vec2(0,uPx.y), zt)-p : p-vp(vUv-vec2(0,uPx.y), zb);
    vec3 n = normalize(cross(dx, dy)); float occ = 0.; float R = .4 + z*.012; float sr = R/(z*uTan.y)*.5;
    for (int i = 0; i < AO_N; i++) { float a = (float(i)+n0)*2.39996; float r = (float(i)+.5+n0*.5)/float(AO_N); r *= r; vec2 o = vec2(cos(a), sin(a))*(r*sr+uPx.y*1.5); o.x *= uTan.y/uTan.x;
      vec2 u = vUv+o; float sd = texture2D(uDepth, u).r; if (sd <= .031) continue; vec3 q = vp(u, lin(sd))-p; float l = length(q); occ += max(0., dot(n, q)/l - .08) * sat(1.-l/(R*1.8)); }
    ao = max(.32, 1. - occ*1.45/float(AO_N)); ao = mix(ao, 1., smoothstep(140., 220., z));
  }
  float sh = 0.;
  #if SHAFTS > 0
  vec3 dir = normalize((uInvView*vec4((vUv*2.-1.)*uTan, -1., 0.)).xyz); float L = min(d < .031 ? 30. : z, uShadowR.z*.8); float n1 = hash12(mod(gl_FragCoord.xy, 8.)+.7);
  for (int i = 0; i < SHAFTS; i++) { float t = (float(i)+n1)/float(SHAFTS); t = t*t*L+.4; sh += sunShadow(uCam+dir*t, vec3(0,1,0), t); } sh /= float(SHAFTS); sh *= sat(L/60.);
  #endif
  gl_FragColor = vec4(ao, sh, 0., 1.);
}`;
export const AOBLUR_FRAG = /* glsl */ `
${COMMON}
${LIN}
varying vec2 vUv; uniform sampler2D uTex, uDepth; uniform vec2 uPx;
void main(){ float z = lin(texture2D(uDepth, vUv).r); vec3 s = vec3(0); for (int y=-1;y<=2;y++) for (int x=-1;x<=2;x++){ vec2 u = vUv+(vec2(x,y)-.5)*uPx; float w = 1./(.02*z+abs(lin(texture2D(uDepth,u).r)-z)+.02); vec2 t = texture2D(uTex,u).rg; s += vec3(t*w, w);} gl_FragColor = vec4(s.xy/s.z, 0., 1.); }`;

export const BLOOM_DOWN = /* glsl */ `
precision highp float; varying vec2 vUv; uniform sampler2D uTex; uniform vec2 uPx; uniform float uThr;
void main(){ vec3 c = texture2D(uTex, vUv).rgb*4.; c += texture2D(uTex, vUv+uPx*vec2(1,1)).rgb + texture2D(uTex, vUv+uPx*vec2(-1,1)).rgb + texture2D(uTex, vUv+uPx*vec2(1,-1)).rgb + texture2D(uTex, vUv+uPx*vec2(-1,-1)).rgb; c /= 8.;
 if (uThr > 0.) { float l = max(c.r, max(c.g, c.b)); c *= max(0., l-uThr)/max(l,1e-4); c = min(c, vec3(24.)); } gl_FragColor = vec4(c, 1.); }`;
export const BLOOM_UP = /* glsl */ `
precision highp float; varying vec2 vUv; uniform sampler2D uTex; uniform vec2 uPx;
void main(){ vec3 c = vec3(0); c += texture2D(uTex, vUv+uPx*vec2(-2,0)).rgb+texture2D(uTex, vUv+uPx*vec2(2,0)).rgb+texture2D(uTex, vUv+uPx*vec2(0,2)).rgb+texture2D(uTex, vUv+uPx*vec2(0,-2)).rgb; c += 2.*(texture2D(uTex, vUv+uPx*vec2(-1,1)).rgb+texture2D(uTex, vUv+uPx*vec2(1,1)).rgb+texture2D(uTex, vUv+uPx*vec2(1,-1)).rgb+texture2D(uTex, vUv+uPx*vec2(-1,-1)).rgb); gl_FragColor = vec4(c/12., 1.); }`;

/** Eye adaptation: smoothed average brightness in a 1x1 target. */
export const ADAPT_FRAG = /* glsl */ `
precision highp float; uniform sampler2D uTex, uPrev; uniform float uK;
void main(){ float s = 0., w = 0.; for (int y=0;y<7;y++) for (int x=0;x<9;x++){ vec2 u = (vec2(x,y)+.5)/vec2(9.,7.); float k = 1.-.6*length(u-.5); vec3 c = min(texture2D(uTex,u).rgb, vec3(12.)); s += log(max(dot(c, vec3(.25,.6,.15)), .002))*k; w += k; } float l = exp(s/w); float p = texture2D(uPrev, vec2(.5)).r; gl_FragColor = vec4(p > 0. ? mix(p, l, uK) : l); }`;

export const COMPOSITE_FRAG = /* glsl */ `
${COMMON}
${LIN}
varying vec2 vUv; uniform sampler2D uScene, uDepth, uAO, uPart, uBloom, uAdapt; uniform vec2 uRes; uniform float uExp, uAdaptAmt; uniform vec2 uExpLim; uniform vec3 uGain, uLift; uniform vec4 uGrade; /* contrast, saturation, vignette, grain */
uniform vec3 uShaftCol; uniform float uHaze, uDamage, uFlash, uBlack, uSupp, uNV, uScope, uRad; uniform vec3 uFlashCol; uniform vec2 uPartPx;
vec3 aces(vec3 v){ v = mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*v; vec3 a = v*(v+.0245786)-.000090537, b = v*(.983729*v+.432951)+.238081; return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(a/b), 0., 1.); }
vec4 partUp(vec2 uv, float z){ return texture2D(uPart, uv); }
void main(){
  vec2 uv = vUv; vec2 c = uv-.5; float asp = uRes.x/uRes.y; float d = texture2D(uDepth, uv).r; float z = lin(d);
  #if HAZE
  if (uHaze > 0. && d > .031) { float k = smoothstep(90., 700., z)*uHaze; vec2 q = uv*vec2(asp,1.)*vec2(38.,120.); float n = vnoise(q+vec2(0,-uTime*3.2))+vnoise(q*1.9+vec2(3.,-uTime*5.))-1.; uv += vec2(n*.0011, n*.0016)*k; }
  #endif
  if (uSupp > 0.) uv += c*dot(c,c)*uSupp*-.05;
  vec3 col = texture2D(uScene, uv).rgb;
  if (uSupp+uDamage > .02) { vec3 b = vec3(0); float k = (uSupp*.010+uDamage*.010)*dot(c,c)*4.; for (int i=1;i<5;i++) b += texture2D(uScene, uv-c*k*float(i)*.5).rgb; col = (col+b)/5.; }
  #if AO_ON
  vec2 ao = texture2D(uAO, uv).rg; float lum = dot(col, vec3(.3,.6,.1)); col *= mix(ao.r, 1., sat(lum*.22)); col += uShaftCol*ao.g;
  #endif
  vec4 p = partUp(uv, z); col = col*(1.-p.a)+p.rgb;
  #if BLOOM
  col += texture2D(uBloom, uv).rgb*.055;
  #endif
  float ad = texture2D(uAdapt, vec2(.5)).r; float e = uExp*mix(1., clamp(.42/max(ad,.001), uExpLim.x, uExpLim.y), uAdaptAmt); col *= e;
  if (uNV > 0.) { float l = dot(col, vec3(.4,.5,.1)); l = l*3.2/(1.+l*2.)+hash12(gl_FragCoord.xy+fract(uTime)*91.)*.07; col = mix(col, vec3(.18,1.,.32)*l, uNV); }
  col *= uGain; col = aces(col*1.35); col += uLift*(1.-col);
  float l = dot(col, vec3(.2126,.7152,.0722)); col = mix(vec3(l), col, uGrade.y*(1.-uDamage*.65)); col = max(col, 0.);
  float vg = dot(c*vec2(asp*.62,1.), c*vec2(asp*.62,1.)); col *= 1.-sat(vg*1.7)*(uGrade.z+uSupp*.7);
  col = mix(col, vec3(.32,.012,.008)*(.4+l), sat((vg*3.2-.25)*uDamage*1.1));
  if (uScope > 0.) { float r = length(c*vec2(asp,1.)); float m = smoothstep(.462,.452,r); col = mix(col, col*m*(1.-smoothstep(.36,.455,r)*.75), uScope); }
  if (uRad > 0.) col += (step(.9985, hash12(floor(gl_FragCoord.xy/1.5)+floor(uTime*24.)*7.3)))*uRad*vec3(.8,.85,.9);
  col = mix(col, uFlashCol, uFlash); col *= 1.-uBlack;
  col = pow(col, vec3(1./2.2)); col = mix(vec3(.46), col, uGrade.x); col += (hash12(gl_FragCoord.xy+fract(uTime*7.13)*311.)-.5)*uGrade.w;
  gl_FragColor = vec4(col, 1.);
}`;

/** Final pass: antialiasing, upscale and light sharpening. */
export const FINAL_FRAG = /* glsl */ `
precision highp float; varying vec2 vUv; uniform sampler2D uTex; uniform vec2 uPx; uniform float uSharp, uAA;
float L(vec3 c){ return dot(c, vec3(.299,.587,.114)); }
void main(){
  vec3 m = texture2D(uTex, vUv).rgb; vec3 n = texture2D(uTex, vUv+vec2(0,uPx.y)).rgb, s = texture2D(uTex, vUv-vec2(0,uPx.y)).rgb, e = texture2D(uTex, vUv+vec2(uPx.x,0)).rgb, w = texture2D(uTex, vUv-vec2(uPx.x,0)).rgb;
  float lm=L(m), ln=L(n), ls=L(s), le=L(e), lw=L(w); float mn=min(lm,min(min(ln,ls),min(le,lw))), mx=max(lm,max(max(ln,ls),max(le,lw))); vec3 c = m; float rg = mx-mn;
  if (uAA > 0. && rg > max(.045, mx*.13)) {
    /* edge direction is perpendicular to the luminance gradient */ vec2 dir = vec2(-(ln-ls), le-lw);
    float r = 1./(min(abs(dir.x),abs(dir.y))+.06); dir = clamp(dir*r, -6., 6.)*uPx;
    vec3 a = .5*(texture2D(uTex, vUv+dir*(1./3.-.5)).rgb+texture2D(uTex, vUv+dir*(2./3.-.5)).rgb); vec3 b = a*.5+.25*(texture2D(uTex, vUv-dir*.5).rgb+texture2D(uTex, vUv+dir*.5).rgb); float lb=L(b); c = (lb<mn||lb>mx)?a:b;
  } else if (uSharp > 0.) { vec3 av = (n+s+e+w)*.25; float k = uSharp*(1.-rg*2.); vec3 lo = min(m, min(min(n,s), min(e,w))), hi = max(m, max(max(n,s), max(e,w))); c = clamp(m+(m-av)*max(k,0.)*1.6, lo-.03, hi+.03); }
  gl_FragColor = vec4(c, 1.);
}`;
export const SKY_VERT = /* glsl */ `varying vec3 vDir; uniform mat4 uInvView2; uniform vec2 uTan2; void main(){ vDir = (uInvView2*vec4(position.xy*uTan2, -1., 0.)).xyz; gl_Position = vec4(position.xy, 1., 1.); }`;
export const SKY_FRAG = /* glsl */ `
${COMMON}
${LIGHTING}
varying vec3 vDir; uniform sampler2D uSky; uniform float uSkyMax, uSkyK, uSunDisc; uniform vec4 uSmokeSky;
void main(){ vec3 d = normalize(vDir), e = skyDir(d); vec2 uv = vec2(atan(e.x, -e.z)/6.2831853+.5, 1.-acos(clamp(d.y,-1.,1.))/PI/.53);
  vec2 dx = dFdx(uv), dy = dFdy(uv); if (abs(dx.x)>.5) dx.x = 0.; if (abs(dy.x)>.5) dy.x = 0.;
  vec3 c = textureGrad(uSky, vec2(uv.x, max(uv.y,.03)), dx, dy).rgb; c = c*c*uSkyMax*uSkyK;
  float m = dot(d, uSunDir); c += uSunCol*uSunDisc*(smoothstep(.99990,.99997,m)*60. + pow(sat(m),900.)*1.6 + pow(sat(m),90.)*.10);
  float h = max(d.y, 0.); float fk = 1.-exp(-uFog.x*2600./(h*18.+.35)); c = mix(c, fogColor(d), sat(fk)*uFog.w);
  if (d.y < .0) c = mix(c, fogColor(d), sat(-d.y*40.));
  if (uSmokeSky.a > 0.) { float n = vnoise(d.xz/(h+.12)*1.3+uTime*.01)*.6+vnoise(d.xz/(h+.12)*3.1-uTime*.016)*.4; c = mix(c, uSmokeSky.rgb, sat(uSmokeSky.a*(n*1.5-.1))*smoothstep(-.02,.12,d.y)); }
  c = mix(c, fogColor(d), sat(uStorm.x*300.)*(1.-smoothstep(.2,1.,h)*.35));
  gl_FragColor = vec4(c, 1.); }`;
