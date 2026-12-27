import type { MapDef, P2 } from '../world/maptypes';
import { clamp, smooth, spline } from '../core/math';

/** Point Nine: a squad, a crate, and a red canyon that is just wide enough. The outpost sits on the rim, the canyon runs north from the basin below it. */
export const RG = {
  post: { x: 0, z: 180, y: 32 }, pad: { x: 0, z: 163 }, table: { x: 8.4, z: 168 }, basin: { x: 0, z: 62, r: 66 }, hill: { x: 150, z: -640 },
  /** The middle of the canyon floor, from the basin to the northern valley. */
  way: [[0, 70], [12, 0], [-34, -62], [-72, -138], [-32, -212], [44, -262], [78, -336], [28, -412], [-46, -468], [-62, -560], [-40, -700]] as P2[],
  /** The track up to the rim. */
  ramp: [[-14, 62], [-62, 66], [-104, 104], [-100, 162], [-62, 206], [-22, 212]] as P2[],
  arches: [{ x: -63, z: -112, yaw: 22, s: 1 }, { x: 58, z: -286, yaw: -30, s: .95 }, { x: -20, z: -448, yaw: -52, s: 1.05 }] as const,
};
const LINE = spline(RG.way, 6), RAMP = spline(RG.ramp, 5), hyp = Math.hypot;
/** Distance to a line, and how far along it, 0 to 1. */
function near(L: P2[], x: number, z: number): [number, number] { let b = 1e9, t = 0; for (let i = 0; i < L.length - 1; i++) { const [ax, az] = L[i], [bx, bz] = L[i + 1], dx = bx - ax, dz = bz - az, k = clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1), 0, 1), d = hyp(x - ax - dx * k, z - az - dz * k); if (d < b) { b = d; t = (i + k) / (L.length - 1); } } return [b, t]; }
const n1 = (x: number, z: number) => Math.sin(x * .041 + 1.7 * Math.sin(z * .023)) * .6 + Math.sin(z * .057 + 1.3 * Math.sin(x * .031)) * .4;
/** Height of the ledges: cliffs come in steps, each a little further back. */
const cliff = (d: number, H: number) => { const s: [number, number, number][] = [[0, 2.6, .30], [5.2, 2.4, .34], [11.0, 2.8, .36]]; let y = 0; for (const [a, w, k] of s) y += k * smooth(a, a + w, d); return y * H + .06 * H * smooth(0, 14, d) * (1 - smooth(14, 20, d)); };
export const range: MapDef = {
  id: 'range', name: 'Point Nine', size: 1700, n: 1217, m: 1024, seed: 909, packs: ['range', 'gray', 'desert', 'props', 'nature', 'dunes', 'cars'],
  look: { sky: 'morning', turn: 24, exposure: .50, fog: .00046, fogFall: .012, fogTint: [1.06, .95, .86], contrast: 1.14, saturation: 1.16, gain: [1.05, .99, .93], dust: [.60, .40, .25, .34], shaft: .10, haze: .55, vignette: .3 },
  ground: { layers: ['sand', 'gravelsand', 'rocky', 'dirt', 'scrub', 'cliff'], tints: ['#cf9a68', '#c28e62', '#b37c54', '#a06d49', '#bd9a68', '#c98a5e'], tiles: [3, 3, 5, 3, 3.4, 15], strata: .95 },
  roads: [{ pts: RG.way, w: 6.5, kind: 'dirt', blend: 7, loose: true }, { pts: RG.ramp, w: 6, kind: 'dirt', blend: 6, grade: .24 }, { pts: [[-22, 212], [10, 224], [30, 330], [-20, 480], [40, 850]], w: 6, kind: 'dirt', blend: 10 }, { pts: [[-40, -700], [40, -690], [200, -720], [850, -700]], w: 7, kind: 'dirt', blend: 10 }],
  shape(s) {
    s.each(() => 32); s.noise(7, 340, 4, (x, z) => 1 - .92 * smooth(150, 40, hyp(x - RG.post.x, z - RG.post.z))); s.noise(1.1, 46, 3, (x, z) => 1 - smooth(90, 50, hyp(x - RG.post.x, z - RG.post.z))); s.noise(.25, 14, 3);
    // low table mountains on the plateau, so that the horizon has a shape
    const mesa: [number, number, number, number][] = [[-330, 60, 82, 46], [-250, -250, 70, 54], [290, 20, 90, 58], [240, -190, 62, 40], [360, 330, 110, 50], [-380, 420, 120, 62], [-250, -520, 90, 46], [420, -420, 120, 70], [-520, -140, 130, 80], [560, 120, 120, 84], [-120, 620, 100, 34], [230, 600, 90, 40]];
    s.each((x, z, h) => { let y = h; for (const [a, b, r, H] of mesa) { const d = hyp(x - a, z - b) + n1(x, z) * 16; if (d < r + 30) y = Math.max(y, h + cliff((r + 14 - d) * .55, H)); } return y; });
    s.flat(RG.post.x, RG.post.z, 124, 84, 0, 34, RG.post.y);
    // the basin, the canyon and the valley behind it
    s.each((x, z, h) => { const [d, t] = near(LINE, x, z), b = hyp(x - RG.basin.x, (z - RG.basin.z) * 1.12) - RG.basin.r, w = 12.5 + 3.5 * Math.sin(t * 23) + (t > .84 ? (t - .84) * 700 : 0) + (t < .06 ? 6 : 0), e = Math.min(d - w, b) + n1(x * 1.7, z * 1.7) * 3.2, F = 2 + .9 * n1(x * 2, z * 2) + 2.5 * clamp(t * 1.2, 0, 1); if (e >= 24) return h; return e <= 0 ? F : F + (h - F) * clamp(cliff(e, 1) / .985, 0, 1); });
    s.each((x, z, h) => { const [d, t] = near(RAMP, x, z); if (d > 26) return h; const y = 2.5 + (RG.post.y - 2.5) * smooth(.10, .86, t); return y + (h - y) * smooth(5.5, h > y ? 13 : 24, d); });
    // scree under the walls, and a hill for people who like to be seen
    s.each((x, z, h) => h + 24 * smooth(120, 30, hyp(x - RG.hill.x, (z - RG.hill.z) * 1.4))); s.flat(RG.hill.x, RG.hill.z, 60, 34, 0, 20);
    for (const [x, z, r] of [[-20, 40, 3.4], [26, 58, 4], [-6, 96, 3], [16, -20, 3.6], [-40, -84, 3.2], [36, 150, 0], [-46, 238, 3.4], [58, 226, 3]] as const) if (r) { s.crater(x, z, r); s.paint(2, x, z, r * 2.6, .9); }
  },
  splat: (_x, _z, sl, a, b, hol, y) => { const low = smooth(12, 5, y), st = smooth(.35, .7, sl); return [clamp(smooth(.45, .7, a) * .8 + low * .35 + st * .5, 0, 1), clamp(smooth(.36, .62, sl) + smooth(.62, .8, a) * .5, 0, 1), clamp((1 - st) * smooth(.52, .7, b) * .5, 0, 1), clamp(hol * .5 * (1 - st), 0, 1)]; },
  place(p) {
    const O = RG.post, P = RG.pad, T = RG.table, h = p.height, R = p.rng, J = (l: [string, number, number, number, Record<string, unknown>?][], ox = 0, oz = 0) => { for (const [m, x, z, y, o] of l) p.put(m, ox + x, oz + z, y, o ?? {}); };
    const OL: [number, number, number] = [.44, .47, .36], DU: [number, number, number] = [.92, .80, .62];
    for (const a of RG.arches) p.put('arch', a.x, a.z, a.yaw, { s: a.s, y: Math.min(h(a.x, a.z), 6) - 1 });
    J([['spire', -30, 30, 0, { s: .82, dy: -1 }], ['spire', 27, 22, 120, { s: 1.05, dy: -1 }], ['spire', 44, 78, 210, { s: .70, dy: -1 }], ['spire', -96, -196, 40, { s: .8, dy: -3 }], ['spire', 116, -352, 300, { s: .9, dy: -2 }], ['spire', -90, -430, 150, { s: .85, dy: -2 }], ['spire', 64, 122, 20, { s: .5, dy: -1 }], ['spire', -170, 60, 80, { s: 1.2, dy: -1 }], ['spire', 180, 130, 10, { s: 1.35, dy: -1 }]]);
    // the outpost
    J([['tent', -30, 18, 0, { tint: DU }], ['tent', -18, 22, 0, { tint: DU }], ['tent', 30, 20, 0, { tint: DU }], ['camonet', 27, -4, 0], ['table', 26, -3, 0], ['bench', 26, -4.3, 0], ['bench', 26, -1.6, 0], ['container', 44, 8, 90, { tint: OL }], ['generator', 38, 16, 0], ['mast', 46, 20, 0], ['ammo', 16, 4, 0], ['ammo', -34, -2, 90], ['crate_l', 19, 6, 20], ['crate', 21.4, 4.6, 60], ['fuelbarrel', 34, 27, 0], ['fuelbarrel', 35.1, 27.4, 0], ['barrel', 36, 26, 0], ['washline', -6, 25, 8], ['cart', -9, 30, 210], ['cone', -5.4, -11.6, 0], ['cone', 5.4, -11.6, 0], ['cone', -5.4, -22.4, 0], ['cone', 5.4, -22.4, 0],
      ['sandring', -46, -4, 90], ['sandring', 47, -14, 200], ['sandring', -26, -23, 0], ['sandbags', -40, -12, 60], ['sandbags', -44, 6, 100], ['sandbags', 14, -21, 0], ['sandbags', 20, -21, 0], ['sandbags', -12, -23.4, 4], ['sandbags', 36, -22, 0], ['hesco4', -50, 10, 90], ['hesco4', -50, 14.2, 90], ['hesco4', 52, 0, 90], ['hesco4', 52, 4.2, 90], ['hesco4', -24, 36, 0], ['hesco4', -19.8, 36, 0], ['hesco4', 12, 37, 0], ['hesco4', 16.2, 37, 0], ['jersey', -34, 32, 20], ['jersey', 4, 38, -10], ['sandbags', 3.2, -7.6, 90], ['sandbags', 8.6, -15.8, 0], ['sandbags', 13.6, -11.6, 270], ['crate', 11.8, -12.8, 12, { s: .7 }]], O.x, O.z);
    p.put('table', T.x, T.z, 0); p.put('chair', T.x, T.z + .95, 0); p.put('flagpole', O.x - 8, O.z + 8, 0); p.sign('flag_us', O.x - 8, h(O.x - 8, O.z + 8) + 8, O.z + 8, 200, 3.4, 1.8, { flag: true });
    p.put('board', O.x - 4.2, O.z - 4.6, 24); p.sign('rs_range', O.x - 4.2 - .0, h(O.x, O.z) + .60, O.z - 4.6 + .22, 24, .80, .25, { pitch: 14, both: true });
    // things people left in the basin
    J([['wreck_a', -36, 86, 40], ['wreck_b', 40, 50, 210], ['wreck_a', 18, 84, 100], ['crate_l', 10, 108, 30], ['barrel', 12, 106, 0], ['jersey', -16, 92, 80], ['goattent', -44, 48, 60], ['well', 30, 92, 0], ['jersey', 4, -28, 70], ['crate_l', -18, -50, 20], ['jersey', -66, -152, 30], ['crate_l', -40, -200, 0], ['jersey', 30, -254, 60], ['jersey', 70, -318, 10], ['crate_l', 34, -400, 40], ['jersey', -38, -470, 100]]);
    // the hill, and who is on it
    J([['sandring', -16, 6, 180], ['sandring', 0, 7, 180], ['sandring', 16, 6, 180], ['tent', -12, -8, 0, { tint: DU }], ['tent', 10, -9, 0, { tint: DU }], ['ammo', -8, 2, 0], ['ammo', 8, 2, 0], ['crate_l', 22, -4, 30], ['camonet', 0, -2, 0]], RG.hill.x, RG.hill.z); p.put('flagpole', RG.hill.x - 24, RG.hill.z + 4, 0); p.sign('flag_rir', RG.hill.x - 24, h(RG.hill.x - 24, RG.hill.z + 4) + 8, RG.hill.z + 4, 190, 4.4, 2.7, { flag: true });
    // fallen rock along the foot of the walls
    for (let i = 0; i < 2600; i++) { const x = R.range(-260, 260), z = R.range(-640, 180), y = h(x, z); if (p.onWay(x, z)) continue; const e = 5, sl = hyp(h(x + e, z) - h(x - e, z), h(x, z + e) - h(x, z - e)) / (2 * e); if (sl < .16 || sl > .95 || y > 24) continue; if (!R.chance(.55)) continue; p.put(R.pick(['rock_m', 'rock_l', 'rock_m', 'rock_l', 'boulder', 'rock_s']), x, z, R.range(0, 360), { s: R.range(.7, 2.0), dy: -.3, pitch: R.range(-14, 14), roll: R.range(-14, 14), tint: [1.12, .86, .66] }); }
  },
  zones: [{ name: 'post', x: -14, z: 178, w: 190, d: 124 }, { name: 'west', x: -160, z: 190, w: 150, d: 170 }, { name: 'basin', x: -20, z: 62, w: 190, d: 140 }, { name: 'south', x: 0, z: 300, w: 220, d: 140 }],
  scatter: [{ m: 'scrub', per: 1100, min: .42, s: [.7, 1.5] }, { m: 'rock_s', per: 2600, min: .42, s: [.5, 1.5] }, { m: 'rock_m', per: 15000, min: .46, s: [.6, 1.6] }, { m: 'bush', per: 15000, min: .5, s: [.6, 1.1] }, { m: 'acacia', per: 34000, min: .5, s: [.7, 1.2], slope: .2 }],
};
const LEN = (() => { const o = [0]; for (let i = 1; i < LINE.length; i++) o.push(o[i - 1] + hyp(LINE[i][0] - LINE[i - 1][0], LINE[i][1] - LINE[i - 1][1])); return o; })();
/** A place in the middle of the canyon, that many meters from the basin, and which way it goes on. */
export function along(d: number): [x: number, z: number, yaw: number] { let i = 1; while (i < LEN.length - 1 && LEN[i] < d) i++; const k = clamp((d - LEN[i - 1]) / (LEN[i] - LEN[i - 1] || 1), 0, 1), a = LINE[i - 1], b = LINE[i], c = LINE[Math.max(0, i - 3)], e = LINE[Math.min(LINE.length - 1, i + 2)]; return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, Math.atan2(-(e[0] - c[0]), -(e[1] - c[1]))]; }
/** How far down the canyon a place is. */
export function mark(x: number, z: number) { let b = 1e9, o = 0; for (let i = 0; i < LINE.length; i++) { const d = hyp(x - LINE[i][0], z - LINE[i][1]); if (d < b) { b = d; o = LEN[i]; } } return o; }
export const CANYON = LEN[LEN.length - 1];
