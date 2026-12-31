/** Shared GLSL. Every surface in the game goes through `shade()` and `applyFog()` so lighting always matches. */
export const COMMON = /* glsl */ `
precision highp float; precision highp int; precision highp sampler2DArray; precision highp sampler2DShadow;
#define PI 3.14159265
#define sat(x) clamp(x, 0.0, 1.0)
uniform float uTime;
uniform vec3 uCam;
float hash12(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(hash12(i), hash12(i+vec2(1,0)), f.x), mix(hash12(i+vec2(0,1)), hash12(i+vec2(1,1)), f.x), f.y); }
`;

export const LIGHTING = /* glsl */ `
uniform vec3 uSunDir, uSunCol; uniform vec3 uSH[9]; uniform sampler2D uEnv; uniform float uEnvK; uniform vec2 uTurn;
uniform sampler2DShadow uShadow; uniform mat4 uShadowMat[4]; uniform vec4 uShadowR; uniform vec4 uShadowTexel;
uniform sampler2D uTerrShade; uniform vec4 uTerrMap;
uniform vec4 uPLPos[NPL]; uniform vec3 uPLCol[NPL]; uniform int uPLN;
uniform vec3 uFogCol, uFogSun; uniform vec4 uFog;
uniform vec4 uStorm; uniform vec3 uSnow, uWet;
uniform sampler2D uLampTex, uLampDir; uniform vec4 uLampMap, uNight; uniform vec4 uLit[4]; uniform vec4 uSpotPos, uSpotDir; uniform vec3 uSpotCol;

vec3 shAmbient(vec3 n){ return max(vec3(0), uSH[0]*.282095 + .488603*(uSH[1]*n.y + uSH[2]*n.z + uSH[3]*n.x) + 1.092548*(uSH[4]*n.x*n.y + uSH[5]*n.y*n.z + uSH[7]*n.x*n.z) + uSH[6]*.315392*(3.*n.z*n.z-1.) + uSH[8]*.546274*(n.x*n.x-n.y*n.y)); }
vec2 octUV(vec3 d){ d /= abs(d.x)+abs(d.y)+abs(d.z); vec2 o = d.y >= 0. ? d.xz : (1.-abs(d.zx))*vec2(d.x>=0.?1.:-1., d.z>=0.?1.:-1.); return o*.5+.5; }
vec3 skyDir(vec3 d){ return vec3(d.x*uTurn.x - d.z*uTurn.y, d.y, d.x*uTurn.y + d.z*uTurn.x); }
vec3 envSpec(vec3 r, float rough){ r = skyDir(r); return textureLod(uEnv, octUV(r), rough*5.).rgb; }

float shTap(vec3 c){ return texture(uShadow, c); }
/* Cascades live in a 2x2 atlas. Returns sun visibility. */
float sunShadow(vec3 wp, vec3 n, float dist){
  #if CASCADES == 0 || defined(VTX)
  return 1.0;
  #else
  int c = dist < uShadowR.x ? 0 : dist < uShadowR.y ? 1 : dist < uShadowR.z ? 2 : 3;
  if (c >= CASCADES) return 1.0;
  float tx = uShadowTexel[c]; float ndl = sat(dot(n, uSunDir));
  vec3 p = wp + n * tx * (1.2 + 2.2 * (1.0 - ndl));
  vec4 q = uShadowMat[c] * vec4(p, 1.0);
  float s = 0.0; float px = uShadowR.w;
  #if PCF == 0
  s = shTap(q.xyz);
  #elif PCF == 1
  s = (shTap(q.xyz + vec3(-.5,-.5,0)*px) + shTap(q.xyz + vec3(.5,-.5,0)*px) + shTap(q.xyz + vec3(-.5,.5,0)*px) + shTap(q.xyz + vec3(.5,.5,0)*px)) * .25;
  #else
  float a = hash12(gl_FragCoord.xy) * 6.2831; mat2 R = mat2(cos(a), sin(a), -sin(a), cos(a)); float r = px * (c == 0 ? 2.2 : 1.5);
  s = shTap(q.xyz) * 2.;
  s += shTap(q.xyz + vec3(R*vec2(.95,.1),0)*r) + shTap(q.xyz + vec3(R*vec2(-.8,.55),0)*r) + shTap(q.xyz + vec3(R*vec2(.15,-.92),0)*r) + shTap(q.xyz + vec3(R*vec2(-.35,-.4),0)*r) + shTap(q.xyz + vec3(R*vec2(.4,.7),0)*r) + shTap(q.xyz + vec3(R*vec2(.45,-.35),0)*r);
  s /= 8.;
  #endif
  float last = CASCADES == 1 ? uShadowR.x : CASCADES == 2 ? uShadowR.y : CASCADES == 3 ? uShadowR.z : uShadowR.z * 3.2;
  return mix(s, 1.0, smoothstep(last * .85, last, dist));
  #endif
}
/* how much snow lies here: higher up more, on ledges and hollows first, never on walls */
float snowAt(vec3 p, float up, float n){ if (uSnow.z <= 0.) return 0.; float h = smoothstep(-1., 1., (p.y - uSnow.x)/uSnow.y + (n-.5)*2.2 + (vnoise(p.xz*.017)-.5)*1.5); return uSnow.z*h*smoothstep(.60, .86, up + (n-.5)*.30); }
vec4 terrShade(vec3 wp){ vec2 u = (wp.xz - uTerrMap.xy) * uTerrMap.zw; vec4 t = texture2D(uTerrShade, u); t.b = max(t.b, uStorm.y); return t; }

struct Surf { vec3 alb; vec3 n; float rough; float metal; float ao; vec3 emis; float trans; };
float D_GGX(float nh, float a){ float a2 = a*a; float d = nh*nh*(a2-1.)+1.; return a2/(PI*d*d); }
float V_Smith(float nv, float nl, float a){ return .5/(mix(2.*nl*nv, nl+nv, a)+1e-4); }
vec3 envBRDF(vec3 f0, float r, float nv){ vec4 k = r*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04); float a = min(k.x*k.x, exp2(-9.28*nv))*k.x+k.y; vec2 ab = vec2(-1.04,1.04)*a+k.zw; return f0*ab.x+ab.y; }

/* rain: porous things darken, everything smooths out, and level ground keeps puddles. h is the height of the grain, open how much sky the place sees */
vec2 drop(vec2 p, float t){ vec2 c = floor(p), f = fract(p) - .5; float k = hash12(c), q = fract(t + k*7.); vec2 o = (vec2(fract(k*31.), fract(k*57.)) - .5)*.5; f -= o; float d = length(f), w = sin((d - q*.45)*60.)*smoothstep(.07, .0, abs(d - q*.45))*(1.-q); return f/(d + 1e-3)*w; }
void wetten(inout Surf s, vec3 wp, vec3 gn, float h, float open, float dist, float pud){
  if (uWet.x <= 0.) return; float up = smoothstep(.2, .95, gn.y), por = sat((s.rough - .3)*1.8)*(1.-s.metal), w = uWet.x*(.40 + .60*up)*open; s.alb *= mix(1., .50, por*w); s.rough = mix(s.rough, s.rough*.52 + .06, w*(.5 + .5*up)); s.ao *= 1. - .30*w*up;
  if (pud > 0. && gn.y > .97) { float n = vnoise(wp.xz*.13)*.62 + vnoise(wp.xz*.51 + 3.)*.38, p = smoothstep(.0, .11 + dist*.0012, n + (.5 - h)*.22 - 1. + uWet.y)*smoothstep(.97, .992, gn.y)*open*pud*(1. - .55*smoothstep(40., 260., dist)); vec2 r = vec2(0.);
    #if Q > 0
    if (uWet.z > 0. && dist < 26. && p > .1) { r = (drop(wp.xz*2.1, uTime*1.3) + drop(wp.xz*3.3 + 5., uTime*1.7))*uWet.z*.10*(1.-dist/26.); }
    #endif
    s.n = normalize(mix(s.n, vec3(r.x, 1., r.y), p)); s.rough = mix(s.rough, .055, p); s.alb *= 1. - .45*p; }
}

vec3 shade(Surf s, vec3 wp, vec3 gn, float dist, float sunVis){
  vec3 V = normalize(uCam - wp); vec3 n = s.n; float nv = max(dot(n, V), .02);
  vec3 f0 = mix(vec3(.04), s.alb, s.metal); vec3 dif = s.alb * (1.-s.metal); float a = max(s.rough*s.rough, .025);
  float nl = dot(n, uSunDir); float sv = sunVis;
  vec3 col = vec3(0);
  if (nl > 0. || s.trans > 0.) {
    if (sv > 0.) sv *= sunShadow(wp, gn, dist);
    vec3 H = normalize(V + uSunDir); float nh = sat(dot(n, H)), vh = sat(dot(V, H)); float nlc = sat(nl);
    vec3 F = f0 + (1.-f0)*pow(1.-vh, 5.);
    #ifdef GROUND
    F *= mix(1., .16, smoothstep(.45, .68, s.rough)); // dust hides its own reflections
    #endif
    col += uSunCol * sv * nlc * (dif + F * min(D_GGX(nh, a) * V_Smith(nv, nlc, a) * PI, 24.));
    col += uSunCol * sv * s.trans * dif * sat(-nl*.6+.35);
  }
  vec3 amb = shAmbient(n) * dif;
  vec3 R = reflect(-V, n); float so = sat(pow(nv + s.ao, exp2(-16.*a-1.)) - 1. + s.ao);
  amb = amb * s.ao + envSpec(R, s.rough) * envBRDF(f0, s.rough, nv) * so * uEnvK;
  col += amb;
  for (int i = 0; i < NPL; i++) { if (i >= uPLN) break;
    vec3 L = uPLPos[i].xyz - wp; float d2 = dot(L, L), rr = uPLPos[i].w; if (d2 > rr*rr) continue;
    float inv = inversesqrt(d2 + .01); L *= inv; float w = sat(1. - d2*d2/(rr*rr*rr*rr)); float att = w*w/(d2+.6); float l = sat(dot(n, L)*.85+.15);
    vec3 H = normalize(V+L); float sp = D_GGX(sat(dot(n,H)), max(a,.08)) * .25; col += uPLCol[i]*att*l*(dif + f0*min(sp, 8.));
  }
  if (uLampMap.w > 0.) { vec2 lu = (wp.xz - uLampMap.xy) * uLampMap.z;
    if (lu.x > 0. && lu.y > 0. && lu.x < 1. && lu.y < 1.) { vec4 lc = texture2D(uLampTex, lu);
      if (lc.r + lc.g + lc.b > .002) { vec4 ld = texture2D(uLampDir, lu); float D = ld.w, dy = ld.y * D + lc.a - wp.y, h2 = max(D * D * (1. - ld.y * ld.y), 0.), d2 = h2 + dy * dy; vec3 L = vec3(ld.x * D, dy, ld.z * D) * inversesqrt(d2 + .01); float at = min((D * D + 1.) / (d2 + 1.), 5.); float l = sat(dot(n, L)*.82+.18);
        vec3 H = normalize(V+L); float sp = D_GGX(sat(dot(n,H)), max(a,.1)) * .25; col += lc.rgb * at * uLampMap.w * (l * (dif + f0*min(sp, 6.)) + dif * s.ao * .10); } } }
  if (uSpotPos.w > 0.) { vec3 L = uSpotPos.xyz - wp; float d2 = dot(L, L); if (d2 < uSpotPos.w * uSpotPos.w) { float inv = inversesqrt(d2 + .001); L *= inv; float c = dot(-L, uSpotDir.xyz); float cone = smoothstep(uSpotDir.w, mix(uSpotDir.w, 1., .55), c); float w = sat(1. - d2/(uSpotPos.w*uSpotPos.w));
    if (cone > 0.) { vec3 H = normalize(V+L); float sp = D_GGX(sat(dot(n,H)), max(a,.08)) * .25; col += uSpotCol * cone * w * w / (d2 * .35 + 2.) * sat(dot(n, L)*.9+.1) * (dif + f0*min(sp, 8.)); } } }
  return col + s.emis;
}
vec3 fogColor(vec3 dir){ float m = sat(dot(dir, uSunDir)); return mix(uFogCol, uFogSun, pow(m, 6.)*.75 + pow(m, 2.)*.18); }
float fogAmount(vec3 wp){
  vec3 d = wp - uCam; float L = length(d); float b = uFog.y; float dy = d.y*b; float e = abs(dy) > 1e-3 ? (1.-exp(-dy))/dy : 1.;
  float od = uFog.x * exp(-b*max(uCam.y-uFog.z, -40.)) * L * e; od += uStorm.x * L; return min(1.-exp(-od), uFog.w);
}
vec3 applyFog(vec3 c, vec3 wp){ float f = fogAmount(wp); return mix(c, fogColor(normalize(wp-uCam)), f); }
`;

/** Material layer lookup: albedo detail with the mean divided out (vertex colour supplies the hue). */
export const LAYERS_GLSL = /* glsl */ `
uniform sampler2DArray uAlb; uniform sampler2DArray uNrm;
vec3 perturb(vec3 wp, vec3 N, vec2 uv, vec2 nxy, float k){
  vec3 dp1 = dFdx(wp), dp2 = dFdy(wp); vec2 d1 = dFdx(uv), d2 = dFdy(uv);
  vec3 p2 = cross(dp2, N), p1 = cross(N, dp1); vec3 T = p2*d1.x + p1*d2.x, B = p2*d1.y + p1*d2.y;
  float inv = inversesqrt(max(dot(T,T), dot(B,B)) + 1e-20); return normalize(N + (T*inv*nxy.x + B*inv*nxy.y)*k);
}
`;
