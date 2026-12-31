import * as THREE from 'three';
import { Q } from './quality';

const v4s = (n: number) => Array.from({ length: n }, () => new THREE.Vector4());
const v3s = (n: number) => Array.from({ length: n }, () => new THREE.Vector3());
const white = new THREE.DataTexture(new Uint8Array([128, 128, 255, 255]), 1, 1); white.needsUpdate = true;
export const WHITE = white;

/** Uniform objects shared by reference between every material. */
export const U = {
  uTime: { value: 0 }, uCam: { value: new THREE.Vector3() },
  uSunDir: { value: new THREE.Vector3(.5, .7, .3).normalize() }, uSunCol: { value: new THREE.Vector3(4, 3.8, 3.4) }, uSH: { value: v3s(9) },
  uEnv: { value: null as THREE.Texture | null }, uEnvK: { value: 1 }, /** Cosine and sine of the angle the sky is turned by. */ uTurn: { value: new THREE.Vector2(1, 0) },
  uShadow: { value: null as THREE.Texture | null }, uShadowMat: { value: Array.from({ length: 4 }, () => new THREE.Matrix4()) }, uShadowR: { value: new THREE.Vector4(20, 80, 250, 1 / 2048) }, uShadowTexel: { value: new THREE.Vector4() },
  uTerrShade: { value: white as THREE.Texture }, uTerrMap: { value: new THREE.Vector4(0, 0, 1, 1) },
  uPLPos: { value: v4s(8) }, uPLCol: { value: v3s(8) }, uPLN: { value: 0 },
  /** Street light baked for night maps: colour, direction, and where the picture lies (x, z, 1/size, strength). */ uLampTex: { value: white as THREE.Texture }, uLampDir: { value: white as THREE.Texture }, uLampMap: { value: new THREE.Vector4(0, 0, 1, 0) }, /** Share of lit windows and their brightness. */ uNight: { value: new THREE.Vector4() }, /** Blocks with a supply of their own: x, z, radius, share of windows. */ uLit: { value: v4s(4) },
  /** The player's flashlight or headlights. */ uSpotPos: { value: new THREE.Vector4() }, uSpotDir: { value: new THREE.Vector4(0, 0, -1, .8) }, uSpotCol: { value: new THREE.Vector3() },
  uFogCol: { value: new THREE.Vector3(.6, .6, .6) }, uFogSun: { value: new THREE.Vector3(1, .9, .7) }, uFog: { value: new THREE.Vector4(.0004, .01, 0, 1) }, uStorm: { value: new THREE.Vector4() },
  uAlb: { value: null as THREE.Texture | null }, uNrm: { value: null as THREE.Texture | null },
  uSnow: { value: new THREE.Vector3(0, 1, 0) }, /** Rain on the ground: how wet, how many puddles, and drops falling into them. */ uWet: { value: new THREE.Vector3() }, uDust: { value: new THREE.Vector4(.42, .33, .23, .4) }, uViewProj: { value: new THREE.Matrix4() },
  uWind: { value: new THREE.Vector3(1, 0, .3) },
};
export const DEBUG = { on: false };
export function qualityDefines(): Record<string, number> { return { ...(DEBUG.on ? { DEBUGVIEW: 1 } : {}), Q: Q.level, CASCADES: Q.cascades, PCF: Q.pcf, NPL: Q.pointLights }; }
