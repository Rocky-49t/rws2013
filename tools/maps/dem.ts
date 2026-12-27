/** Downloads and caches real elevation tiles (AWS terrain tiles, public domain sources) and resamples them. */
import { execFileSync } from 'node:child_process'; import { existsSync, mkdirSync, readFileSync } from 'node:fs'; import { decodePng } from './png';
const Z = 13; const cache = new Map<string, Float32Array>();
function tile(x: number, y: number): Float32Array {
  const k = `${Z}_${x}_${y}`; let t = cache.get(k); if (t) return t; mkdirSync('.cache/dem', { recursive: true }); const f = `.cache/dem/${k}.png`; if (!existsSync(f)) execFileSync('curl', ['-sfL', '--retry', '3', '-o', f, `https://elevation-tiles-prod.s3.amazonaws.com/terrarium/${Z}/${x}/${y}.png`]);
  const { data, width, channels } = decodePng(readFileSync(f)); t = new Float32Array(256 * 256); for (let i = 0; i < 65536; i++) { const o = i * channels; t[i] = data[o] * 256 + data[o + 1] + data[o + 2] / 256 - 32768; } if (width !== 256) throw new Error('tile size'); cache.set(k, t); return t;
}
/** Elevation sampler in metres around a centre point: x east, z south. */
export function demSampler(lat: number, lon: number, km: number, scale = 1) {
  const n = 2 ** Z, r = lat * Math.PI / 180, cx = (lon + 180) / 360 * n * 256, cy = (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * n * 256; const mpp = 40075016.7 * Math.cos(r) / (n * 256);
  const px = (i: number, j: number) => { const tx = Math.floor(i / 256), ty = Math.floor(j / 256); return tile(tx, ty)[(j - ty * 256) * 256 + (i - tx * 256)]; }; void km;
  const cub = (a: number, b: number, c: number, d: number, t: number) => b + .5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)));
  return (x: number, z: number) => { const u = cx + x / mpp - .5, v = cy + z / mpp - .5, i = Math.floor(u), j = Math.floor(v), f = u - i, g = v - j; const row = (q: number) => cub(px(i - 1, q), px(i, q), px(i + 1, q), px(i + 2, q), f); return cub(row(j - 1), row(j), row(j + 1), row(j + 2), g) * scale; };
}
