/** The surface of the sea. The same numbers move the picture (see WAVE_GLSL) and everything that floats on it. */
export interface WaterLook { /** Height of the calm surface. */ y: number; /** Half the height of the largest waves, in metres. */ amp: number; deep: string; shallow: string; /** How fast it hides what lies below. */ murk?: number; foam?: number }
/** direction x, z, wave number, speed, share */
const W: [number, number, number, number, number][] = [[.86, .51, .105, 1.02, .46], [-.42, .91, .19, 1.36, .26], [.97, -.24, .33, 1.80, .16], [.2, .98, .61, 2.45, .08], [-.88, -.47, .92, 3.0, .04]];
export const wave = (x: number, z: number, t: number, amp: number) => { let y = 0; for (const w of W) y += Math.sin((w[0] * x + w[1] * z) * w[2] + t * w[3]) * w[4]; return y * amp; };
export const WAVE_GLSL = `vec3 waveAt(vec2 p, float t){ vec3 r = vec3(0.); ${W.map(w => `{ float a = dot(vec2(${w[0].toFixed(3)}, ${w[1].toFixed(3)}), p) * ${w[2].toFixed(4)} + t * ${w[3].toFixed(3)}; r.x += sin(a) * ${w[4].toFixed(3)}; r.yz += vec2(${w[0].toFixed(3)}, ${w[1].toFixed(3)}) * cos(a) * ${(w[2] * w[4]).toFixed(5)}; }`).join(' ')} return r; }`;
