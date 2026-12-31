import type { MapDef, P2, Placer } from '../world/maptypes';
import { clamp, dist2, lerp, smooth, spline } from '../core/math';

/** The southern marsh highway: one road, three small bridges, and water on both sides that is not in a hurry. South is +Z, and everybody is walking north. */
export const MS = {
  /** The road from the south to the north. Every bridge has a leg in front of it that can be seen from the side by whoever stands behind the bridge. */
  road: [[-1560, 2160], [-1500, 1990], [-1260, 1600], [-960, 1350], [-700, 1282], [-420, 1240], [-150, 1200], [-34, 1140], [0, 1060], [0, 1000], [0, 940], [18, 872], [120, 792], [400, 668], [610, 570], [688, 490], [652, 412], [430, 340], [140, 280], [18, 232], [-20, 160], [-20, 130], [-20, 70], [-44, 4], [-170, -92], [-420, -196], [-620, -286], [-706, -366], [-672, -452], [-470, -524], [-150, -584], [-30, -630], [0, -700], [0, -720], [0, -780], [14, -860], [40, -1040], [-30, -1300], [10, -1600], [60, -2160]] as P2[],
  /** The middle of each bridge. They all run north, 36 meters each. */ b: [{ x: 0, z: 1000 }, { x: -20, z: 130 }, { x: 0, z: -720 }], half: 18, deck: 2.6,
  /** Places behind each bridge where a tank can stand: x, z, and where the barrel looks, in degrees. */
  posts: [[[-150, 906, -34], [-58, 890, -42], [92, 900, -50]], [[128, 34, 38], [44, 30, 46], [-112, 40, 54]], [[-120, -812, -46], [-42, -806, -50], [70, -812, -54]]] as [number, number, number][][],
  isles: [[-30, 870, 215, 78], [6, 10, 200, 74], [-20, -835, 190, 84], [-1010, 1470, 150, 90]] as [number, number, number, number][],
  village: { x: 150, z: -30 }, hall: { x: 176, z: -34 }, pump: { x: -168, z: -868 }, fuel: { x: -1080, z: 1500 }, start: { x: -640, z: 1274 }, end: { x: 10, z: -1600 },
};
const LINE = spline(MS.road, 6);
/** How far a spot is from the middle of the road. */
export const offRoad = (x: number, z: number) => {
  const l = NEAR.get(Math.floor(x / 64) * 4096 + Math.floor(z / 64)); let b = 1e9; if (!l) { for (let i = 0; i < LINE.length; i += 12) { const d = dist2(x, z, LINE[i][0], LINE[i][1]); if (d < b) b = d; } return b; }
  for (const i of l) { const [ax, az] = LINE[i - 1], [bx, bz] = LINE[i], dx = bx - ax, dz = bz - az, k = clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1), 0, 1), d = dist2(x, z, ax + dx * k, az + dz * k); if (d < b) b = d; } return b;
};
/** Which pieces of the road are close to a square of 64 meters. */
const NEAR = new Map<number, number[]>(); for (let i = 1; i < LINE.length; i++) { const cx = Math.floor(LINE[i][0] / 64), cz = Math.floor(LINE[i][1] / 64); for (let u = -2; u <= 2; u++) for (let v = -2; v <= 2; v++) { const k = (cx + u) * 4096 + cz + v; const l = NEAR.get(k); if (l) l.push(i); else NEAR.set(k, [i]); } }
/** Slow bends of open water between the reed beds: 0 in the middle of a channel, 1 deep in the reeds. */
const wiggle = (x: number, z: number) => { const u = x + 46 * Math.sin(z * .0071) + 22 * Math.sin(z * .019 + 2), v = z + 52 * Math.sin(x * .0063 + 1) + 19 * Math.sin(x * .021); return Math.min(Math.abs(Math.sin(u * .0137 + Math.sin(v * .0051) * 1.7)), Math.abs(Math.sin(v * .0119 + Math.sin(u * .0067 + 2) * 1.5)) * 1.15, 1); };
const isle = (x: number, z: number) => { let k = 0; for (const [a, b, w, d] of MS.isles) { const q = Math.hypot((x - a) / w, (z - b) / d) + .07 * Math.sin(x * .061 + z * .04) + .05 * Math.sin(z * .11); k = Math.max(k, 1 - smooth(.78, 1.12, q)); } return k; };
/** The channel under each bridge: it runs across the road, and it stays open. */
const cut = (x: number, z: number) => { let k = 0; for (const b of MS.b) { const c = b.z + 26 * Math.sin((x - b.x) * .008) * smooth(40, 200, Math.abs(x - b.x)); k = Math.max(k, 1 - smooth(MS.half - 3.4, MS.half + 3.2 + smooth(8, 90, Math.abs(x - b.x)) * 16, Math.abs(z - c))); } return k; };

export const marshLook: MapDef['look'] = { sky: 'dawn', turn: 128, exposure: .56, fog: .00115, fogFall: .075, fogBase: 1.2, fogMax: .93, fogTint: [1.02, .97, .92], contrast: 1.16, saturation: 1.16, gain: [1.04, 1.0, .95], dust: [.50, .46, .40, .06], shaft: .09, haze: .35, vignette: .34 };
export const marsh: MapDef = {
  id: 'marsh', name: 'Highway 6, the southern marshes', size: 4096, n: 1537, m: 1024, seed: 612, packs: ['marsh', 'props', 'nature', 'desert', 'cars', 'home', 'city'],
  water: { y: 0, amp: .025, deep: '#1b2a26', shallow: '#55604a', murk: .8, foam: .04 }, look: marshLook,
  ground: { layers: ['dirt', 'scrub', 'gravelsand', 'rubble', 'concworn', 'sand'], tints: ['#63563f', '#857849', '#94866a', '#8a7e6a', '#a49a86', '#a4916c'], tiles: [3.2, 3.6, 3, 3.4, 5, 3.2] },
  roads: [
    { pts: MS.road, w: 9, kind: 'asphalt', marks: 'dash', blend: 3 },
    { pts: [[18, 872], [-40, 880], [-150, 900]], w: 7, kind: 'dirt', blend: 5 }, { pts: [[10, 900], [60, 896], [100, 896]], w: 7, kind: 'dirt', blend: 5 },
    { pts: [[-30, 40], [44, 24], [128, 26], [150, 0]], w: 7, kind: 'dirt', blend: 5 }, { pts: [[-30, 40], [-112, 32]], w: 7, kind: 'dirt', blend: 5 },
    { pts: [[0, -790], [-42, -800], [-120, -806], [-164, -850]], w: 7, kind: 'dirt', blend: 5 }, { pts: [[4, -800], [70, -806]], w: 7, kind: 'dirt', blend: 5 },
  ],
  shape(s) {
    // flats a hand's width above the water, channels below it, islands a little higher, and the road on its bank
    s.each((x, z) => { const w = wiggle(x, z), e = Math.max(Math.abs(x), Math.abs(z)), k = smooth(.15, .36, w); return lerp(-1.5, .05, k) + smooth(1860, 2040, e) * .3; }); s.noise(.62, 46, 3); s.noise(.16, 11, 2);
    s.each((x, z, h) => lerp(h, 1.35 + .25 * Math.sin(x * .05) * Math.sin(z * .043), isle(x, z)));
    s.each((x, z, h) => { const d = offRoad(x, z), n = .5 * Math.sin(x * .09) * Math.sin(z * .08); return Math.max(h, 2.62 - Math.max(0, d - 7.4 - n) * .46); });
    // low earth walls to put a tank behind: they cover the hull and leave the barrel
    for (const l of MS.posts) for (const [x, z, a] of l) { const r = a * Math.PI / 180, c = Math.cos(r), q = Math.sin(r), P = (u: number, v: number): P2 => [x + u * c + v * q, z + -u * q + v * c]; s.flat(x, z, 13, 13, 0, 9); s.berm([P(-8.6, 0), P(-6.8, 6.8), P(0, 9.2), P(6.8, 6.8), P(8.6, 0)], 1.45, 4.2); }
    s.flat(MS.village.x, MS.village.z, 60, 46, 0, 18); s.flat(MS.pump.x, MS.pump.z, 26, 22, 0, 14);
    for (let i = 0; i < 46; i++) { const a = LINE[(i * 53 + 17) % LINE.length], o = (i % 2 ? 1 : -1) * (13 + (i * 7) % 34); s.crater(a[0] + o, a[1] + o * .4, 2 + (i % 4) * .8); }
  },
  /** The channels under the bridges have the last word, after the road was built across them. */
  trim: (x, z, h) => { const k = cut(x, z); return k <= 0 ? h : lerp(h, Math.min(h, -3.4), k); },
  splat: (x, z, _sl, n1, n2, hol, y) => { const d = offRoad(x, z), road = 1 - smooth(6, 15, d); return [clamp(smooth(.02, .22, y) * (.45 + .55 * smooth(.30, .55, n1)) * (1 - road), 0, 1), clamp(road * smooth(.35, .6, n2) * .9 + (y < -.2 ? .3 : 0), 0, 1), clamp(smooth(1.8, 2.3, y) * smooth(.62, .8, n1) * road, 0, 1), 0]; void hol; },
  place(p) {
    const R = p.rng, H = p.height; type It = [string, number, number, number, number?]; const at = (ox: number, oz: number, l: It[]) => { for (const [m, x, z, y, s] of l) p.put(m, ox + x, oz + z, y, s ? { s } : {}); };
    bridges(p);
    // ---- the south: a gas station without gas, and everything that stopped there
    const F = MS.fuel; { const g = p.put('gasstation', F.x + 40, F.z - 26, 215); p.sign('sign_marsh1', ...g3(p, g, 0, 5.0, -9.75), 215, 7.2, 1.8); } at(F.x, F.z, [['kiosk', -20, 10, 160], ['bigsign', 92, -78, 238], ['barrel', 28, 4, 0], ['barrel', 29.1, 4.4, 0], ['fuelbarrel', 27.6, 5.4, 0], ['bpile', 12, 20, 30], ['bench', 18, 12, 200], ['bench', 24, 14, 170]]);
    // ---- what the road is made of by now: cars that ran out of something
    const T: [number, number, number][] = [[.8, .78, .72], [.35, .42, .5], [.6, .22, .18], [.9, .88, .8], [.42, .46, .38], [.72, .6, .4]]; let n = 0; for (let i = 24; i < LINE.length - 6; i += R.int(5, 13)) { const [x, z] = LINE[i], [a, b] = LINE[i + 1], L = dist2(x, z, a, b) || 1, ux = (a - x) / L, uz = (b - z) / L, sd = R.chance(.5) ? 1 : -1, o = R.range(9.6, 13.4) * sd, X = x - uz * o, Z = z + ux * o; if (MS.b.some(q => dist2(q.x, q.z, X, Z) < 46) || MS.posts.flat().some(q => dist2(q[0], q[1], X, Z) < 24) || dist2(X, Z, MS.village.x, MS.village.z) < 70) continue; const y = Math.atan2(-ux, -uz) * 57.3 + R.range(-34, 34); p.put(R.pick(['car_a', 'car_b', 'van', 'wreck_a', 'wreck_b', 'car_a', 'handcart', 'bpile', 'handcart', 'bpile']), X, Z, y, { tint: R.pick(T), roll: sd * R.range(4, 15), dy: -.15 }); n++; }
    // telephone poles and stones that count the kilometers to a city that keeps changing its name
    for (let i = 0, k = 67; i < LINE.length - 1; i += 40, k--) { const [x, z] = LINE[i], [a, b] = LINE[i + 1], L = dist2(x, z, a, b) || 1, nx = -(b - z) / L, nz = (a - x) / L; if (cut(x + nx * 6.4, z + nz * 6.4) < .02) p.put('kmstone', x + nx * 6.2, z + nz * 6.2, Math.atan2(nx, nz) * 57.3 + 90, { dy: -.05 }); }
    for (let i = 14; i < LINE.length - 1; i += 23) { const [x, z] = LINE[i], [a, b] = LINE[i + 1], L = dist2(x, z, a, b) || 1, nx = (b - z) / L, nz = -(a - x) / L, X = x + nx * 19, Z = z + nz * 19; if (MS.posts.flat().some(q => dist2(q[0], q[1], X, Z) < 22)) continue; p.put('mast', X, Z, Math.atan2(nx, nz) * 57.3, { s: .34, dy: -.4, roll: R.range(-5, 5) }); }
    // ---- the first island: a checkpoint that checked
    at(-30, 870, [['booth', 66, -6, 200], ['hesco4', 84, 26, 20], ['hesco4', -98, 34, 10], ['jersey', 40, 18, 60], ['jersey', 38, -20, 80], ['gatearm', 42, 2, 100], ['tent', -120, -16, 30], ['crate_l', -104, -14, 12], ['crate', -100, -17, 40], ['bigsign', 106, -34, 330], ['palm', -150, -22, 0], ['palm', -138, -32, 120], ['palm_s', 128, -12, 40], ['palm', 142, 2, 200], ['reedhut', -60, -46, 160], ['reedpile', -46, -44, 70], ['bench', 60, -14, 200]]);
    p.sign('sign_marsh2', 76.09, H(76, 836) + 5.2, 835.84, 330, 9, 3); p.sign('sign_marsh2', 75.91, H(76, 836) + 5.2, 836.16, 150, 9, 3);
    // ---- the second island: a village that has seen armies before
    const V = MS.village; p.put('mudhif', MS.hall.x, MS.hall.z, 62, { tag: 'hall' }); at(V.x, V.z, [['reedhut', -40, -20, 200], ['reedhut', -18, -30, 170], ['reedhut', -62, 0, 100], ['reedhut', 46, 30, 300], ['reedpile', -30, -4, 30], ['reedpile', 8, -28, 100], ['reedpile', 50, 8, 10], ['palm', -52, -30, 0], ['palm', -26, -44, 90], ['palm', 66, 24, 20], ['palm', 70, 36, 220], ['palm_s', -72, 18, 0], ['bpile', -20, -12, 40], ['bench', 4, 8, 60], ['bench', -8, -10, 240]]);
    at(6, 10, [['palm', -150, 14, 0], ['palm', -162, 0, 70], ['palm_s', -140, -20, 0], ['reedhut', -132, -26, 20]]);
    for (const [x, z, y] of [[96, -86, 70], [132, -92, 84], [214, 14, 10], [222, 30, 350], [-160, 52, 30], [-186, 890, 100], [184, 842, 20], [-60, 794, 80]]) p.put('mashoof', x, z, y, { y: -.02 });
    // ---- the third island: a pumping station that used to decide how high the marsh was
    p.put('pumpstation', MS.pump.x, MS.pump.z, 118); p.sign('sign_marsh3', ...g3(p, { x: MS.pump.x, z: MS.pump.z, y: H(MS.pump.x, MS.pump.z), q: [0, Math.sin(118 * Math.PI / 360), 0, Math.cos(118 * Math.PI / 360)] }, 0, 3.72, -3.5), 118, 3.2, .8); p.put('watertank', -130, -892, 20); at(-20, -835, [['palm', 118, 20, 0], ['palm', 128, 8, 50], ['palm_s', 108, 34, 0], ['reedhut', 126, -20, 260], ['barrel', -122, -22, 0], ['barrel', -121, -23, 0], ['generator', -132, -12, 30], ['crate', -118, -30, 20], ['lamp', -96, 6, 90], ['jersey', 36, 6, 30], ['hesco4', 104, 44, 340], ['sandbags', -14, 24, 8], ['sandbags', -17.4, 24.4, 8]]);
    // ---- small islands with palms, out in the mist
    for (let i = 0; i < 60; i++) { const x = R.range(-1500, 1500), z = R.range(-1700, 1900); if (H(x, z) < .1 || offRoad(x, z) < 70 || isle(x, z) > .1) continue; const k = R.int(1, 4); for (let j = 0; j < k; j++) p.put(R.chance(.7) ? 'palm' : 'palm_s', x + R.range(-8, 8), z + R.range(-8, 8), R.range(0, 360), { s: R.range(.8, 1.2) }); if (R.chance(.45)) p.put('reedhut', x + R.range(-6, 6), z + 9, R.range(0, 360)); }
    reeds(p);
  },
  scatter: [
    { m: 'reeds_s', per: 170, min: .30, s: [.7, 1.4], slope: .5, where: (x, z, h) => h > -.32 && h < 1.2 && offRoad(x, z) < 230 && !nearView(x, z) }, { m: 'stubble', per: 90, min: .28, s: [.8, 1.7], slope: .5, where: (x, z, h) => h > -.2 && offRoad(x, z) < 130 },
    { m: 'reeds_d', per: 260, min: .34, s: [.75, 1.15], slope: .6, where: (x, z, h) => { const d = offRoad(x, z); return d > 11 && d < 30 && h > -.4 && h < 1.6 && !nearView(x, z); } }, { m: 'reeds', per: 620, min: .42, s: [.8, 1.2], slope: .4, where: (x, z, h) => h > -.5 && h < .6 && offRoad(x, z) < 420 && !nearView(x, z) }, { m: 'reedbank', per: 2300, min: .40, s: [1, 1.5], slope: .4, where: (x, z, h) => h > -.6 && h < .5 && offRoad(x, z) > 90 && offRoad(x, z) < 900 && !nearView(x, z) },
  ],
  zones: [{ name: 'south', x: -600, z: 1276, w: 460, d: 170 }, { name: 'one', x: -20, z: 990, w: 470, d: 420 }, { name: 'two', x: 30, z: 80, w: 480, d: 400 }, { name: 'three', x: -20, z: -790, w: 470, d: 420 }],
};
/** A spot on an object, in the world: across, up, and along. */
function g3(p: Placer, o: { x: number; y: number; z: number; q: [number, number, number, number] | number[] }, x: number, y: number, z: number): [number, number, number] { const [a, b] = p.local(o as never, x, z); return [a, o.y + y, b]; }
function bridges(p: Placer) {
  MS.b.forEach((b, i) => { for (const k of [-1, 0, 1]) p.put('mspan', b.x, b.z + k * 12, 0, { y: MS.deck, tag: 'span' + i, hp: 1e9 }); for (const k of [-6, 6]) p.put('mpier', b.x, b.z + k, 0, { y: MS.deck, tag: 'pier' + i, hp: 1e9 }); p.put('mabut', b.x, b.z + MS.half, 0, { y: MS.deck, hp: 1e9 }); p.put('mabut', b.x, b.z - MS.half, 180, { y: MS.deck, hp: 1e9 }); });
}
function reeds(p: Placer) {
  const R = p.rng, H = p.height, solid = p.items.filter(i => !/^(palm|mast|km)/.test(i.m)), busy = (x: number, z: number) => solid.some(i => Math.abs(i.x - x) < 9 && Math.abs(i.z - z) < 9) || MS.posts.flat().some(q => dist2(q[0], q[1], x, z) < 21) || cut(x, z) > .3; let n = 0;
  // along the road and the edges of the channels, where one can see the single stems
  for (let i = 0; i < 26000 && n < 2600; i++) { const a = LINE[R.int(0, LINE.length - 1)], x = a[0] + R.gauss() * 95, z = a[1] + R.gauss() * 95; if (Math.max(Math.abs(x), Math.abs(z)) > 1980) continue; const h = H(x, z), d = offRoad(x, z), w = wiggle(x, z), is = isle(x, z); if (h < -1.0 || d < 15 || is > .55 || busy(x, z)) continue; const edge = w > .15 && w < .5; if (!edge && R.chance(.72)) continue; if (d < 90 && nearView(x, z)) continue; n++; const m = is > .15 ? R.pick(['reeds_s', 'stubble', 'reeds_d']) : R.chance(.42) ? 'reedbank' : R.pick(['reeds', 'reeds', 'reeds_d', 'reeds_s']); p.put(m, x, z, R.range(0, 360), { s: R.range(.82, 1.2), y: Math.max(h, -.7), tint: [R.range(.88, 1.06), R.range(.90, 1.06), R.range(.84, 1)] }); }
  // farther out, in long banks
  for (let i = 0, k = 0; i < 9000 && k < 1100; i++) { const x = R.range(-1700, 1500), z = R.range(-1900, 1980), h = H(x, z), d = offRoad(x, z); if (h < -.8 || d < 130 || d > 900 || isle(x, z) > .2) continue; const w = wiggle(x, z); if (w > .42 && R.chance(.8)) continue; k++; p.put('reedbank', x, z, R.range(0, 360), { s: R.range(1.1, 1.6), y: Math.max(h, -.5), tint: [R.range(.86, 1.04), R.range(.88, 1.04), R.range(.82, 1)] }); }
}
/** The strips that a gunner has to see through: from the posts behind each bridge to the road in front of it. */
const VIEW: [number, number, number, number][] = [[-900, 930, 0, 1300], [40, 60, 640, 390], [-660, -800, 0, -470]];
const nearView = (x: number, z: number) => VIEW.some(([a, b, c, d]) => x > a && x < c && z > b && z < d);
/** The same water in the evening. */
export const marshDusk: MapDef = { ...marsh, id: 'marsh_d', base: 'marsh', look: { sky: 'dusk', turn: 60, exposure: .60, fog: .0010, fogFall: .06, fogBase: 1.4, fogMax: .92, fogTint: [1.04, .92, .84], contrast: 1.18, saturation: 1.14, gain: [1.06, .98, .92], dust: [.42, .36, .32, .06], shaft: .08, haze: .35, vignette: .4 } };
