/** Small, allocation-free helpers for posing skeletons. Matrices are 9 numbers, row by row. */
export type M3 = Float64Array; export type V3 = [number, number, number];
export const m3 = (): M3 => { const m = new Float64Array(9); m[0] = m[4] = m[8] = 1; return m; };
export function euler(o: M3, yaw: number, pitch: number, roll: number): M3 { // yaw, then pitch, then roll, all in the body's own frame
  const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch), cr = Math.cos(roll), sr = Math.sin(roll);
  o[0] = cy * cr + sy * sp * sr; o[1] = -cy * sr + sy * sp * cr; o[2] = sy * cp; o[3] = cp * sr; o[4] = cp * cr; o[5] = -sp; o[6] = -sy * cr + cy * sp * sr; o[7] = sy * sr + cy * sp * cr; o[8] = cy * cp; return o;
}
export function mul(o: M3, a: M3, b: M3): M3 { const [a0, a1, a2, a3, a4, a5, a6, a7, a8] = a, [b0, b1, b2, b3, b4, b5, b6, b7, b8] = b; o[0] = a0 * b0 + a1 * b3 + a2 * b6; o[1] = a0 * b1 + a1 * b4 + a2 * b7; o[2] = a0 * b2 + a1 * b5 + a2 * b8; o[3] = a3 * b0 + a4 * b3 + a5 * b6; o[4] = a3 * b1 + a4 * b4 + a5 * b7; o[5] = a3 * b2 + a4 * b5 + a5 * b8; o[6] = a6 * b0 + a7 * b3 + a8 * b6; o[7] = a6 * b1 + a7 * b4 + a8 * b7; o[8] = a6 * b2 + a7 * b5 + a8 * b8; return o; }
export const app = (m: M3, x: number, y: number, z: number, o: V3): V3 => { const a = m[0] * x + m[1] * y + m[2] * z, b = m[3] * x + m[4] * y + m[5] * z, c = m[6] * x + m[7] * y + m[8] * z; o[0] = a; o[1] = b; o[2] = c; return o; };
/** Frame with its first axis along d and its second as close to p as possible. */
export function frame(o: M3, dx: number, dy: number, dz: number, px: number, py: number, pz: number): M3 {
  let l = Math.hypot(dx, dy, dz) || 1; dx /= l; dy /= l; dz /= l; let k = px * dx + py * dy + pz * dz; px -= k * dx; py -= k * dy; pz -= k * dz; l = Math.hypot(px, py, pz); if (l < 1e-5) { px = dy; py = -dx; pz = 0; l = Math.hypot(px, py); if (l < 1e-5) { px = 1; l = 1; } } px /= l; py /= l; pz /= l; void k; o[0] = dx; o[3] = dy; o[6] = dz; o[1] = px; o[4] = py; o[7] = pz; o[2] = dy * pz - dz * py; o[5] = dz * px - dx * pz; o[8] = dx * py - dy * px; return o;
}
/** a times b transposed. */
export function mulT(o: M3, a: M3, b: M3): M3 { const [a0, a1, a2, a3, a4, a5, a6, a7, a8] = a, [b0, b1, b2, b3, b4, b5, b6, b7, b8] = b; o[0] = a0 * b0 + a1 * b1 + a2 * b2; o[1] = a0 * b3 + a1 * b4 + a2 * b5; o[2] = a0 * b6 + a1 * b7 + a2 * b8; o[3] = a3 * b0 + a4 * b1 + a5 * b2; o[4] = a3 * b3 + a4 * b4 + a5 * b5; o[5] = a3 * b6 + a4 * b7 + a5 * b8; o[6] = a6 * b0 + a7 * b1 + a8 * b2; o[7] = a6 * b3 + a7 * b4 + a8 * b5; o[8] = a6 * b6 + a7 * b7 + a8 * b8; return o; }
/** Middle joint of a two-bone limb reaching from a to t, bending toward the pole. Shortens t if it is out of reach. */
export function ik(a: V3, t: V3, l1: number, l2: number, px: number, py: number, pz: number, out: V3) {
  let dx = t[0] - a[0], dy = t[1] - a[1], dz = t[2] - a[2], D = Math.hypot(dx, dy, dz) || 1e-4; const m = (l1 + l2) * .998, mn = Math.abs(l1 - l2) + .02; dx /= D; dy /= D; dz /= D; if (D > m || D < mn) { D = D > m ? m : mn; t[0] = a[0] + dx * D; t[1] = a[1] + dy * D; t[2] = a[2] + dz * D; }
  const x = (l1 * l1 - l2 * l2 + D * D) / (2 * D), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)); const k = px * dx + py * dy + pz * dz; px -= k * dx; py -= k * dy; pz -= k * dz; const l = Math.hypot(px, py, pz) || 1; out[0] = a[0] + dx * x + px / l * h; out[1] = a[1] + dy * x + py / l * h; out[2] = a[2] + dz * x + pz / l * h;
}
export function toQuat(m: M3, o: { qx: number; qy: number; qz: number; qw: number }) {
  const t = m[0] + m[4] + m[8]; if (t > 0) { const s = Math.sqrt(t + 1) * 2; o.qw = s / 4; o.qx = (m[7] - m[5]) / s; o.qy = (m[2] - m[6]) / s; o.qz = (m[3] - m[1]) / s; } else if (m[0] > m[4] && m[0] > m[8]) { const s = Math.sqrt(1 + m[0] - m[4] - m[8]) * 2; o.qw = (m[7] - m[5]) / s; o.qx = s / 4; o.qy = (m[1] + m[3]) / s; o.qz = (m[2] + m[6]) / s; } else if (m[4] > m[8]) { const s = Math.sqrt(1 + m[4] - m[0] - m[8]) * 2; o.qw = (m[2] - m[6]) / s; o.qx = (m[1] + m[3]) / s; o.qy = s / 4; o.qz = (m[5] + m[7]) / s; } else { const s = Math.sqrt(1 + m[8] - m[0] - m[4]) * 2; o.qw = (m[3] - m[1]) / s; o.qx = (m[2] + m[6]) / s; o.qy = (m[5] + m[7]) / s; o.qz = s / 4; }
}
export const nlerp = (a: number[], b: number[], t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
