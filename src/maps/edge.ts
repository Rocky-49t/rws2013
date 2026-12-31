import type { MapDef, P2 } from '../world/maptypes';
import { clamp, sat, smooth } from '../core/math';

/** The Edge of the World, northwest of Riyadh. Real elevation, 3.6 x 3.6 km: a stone fin above a dry sea floor, one path up. */
const FIN: P2[] = [[-336, 486], [-262, 446], [-200, 398], [-150, 356], [-112, 330]];
export const EDGE = {
  /** The hide at the western lip. */ post: { x: -188, z: 364 }, /** Where to lie down and look over: the end of a stone tongue with nothing under it. */ lip: { x: -223.4, z: 355.2 }, /** Where the path comes out on top. */ top: { x: -128, z: 372 }, camp: { x: -590, z: 260 }, /** Where a gun gets parked next to its own fuel. */ lunch: { x: -468, z: 148 }, saddle: { x: -52, z: 190 },
  path: [[190, 262], [90, 236], [10, 204], [-52, 190], [-70, 236], [-72, 300], [-80, 364], [-92, 416], [-108, 428], [-116, 404], [-128, 372]] as P2[], fin: FIN,
};
/** How far a point is from the climb between the saddle and the top, and how far up that is, 0 to 1. */
function climb(x: number, z: number): [number, number] { const P = EDGE.path.slice(3); let bd = 1e9, bs = 0, s = 0; for (let i = 0; i + 1 < P.length; i++) { const [ax, az] = P[i], dx = P[i + 1][0] - ax, dz = P[i + 1][1] - az, L = Math.hypot(dx, dz), t = clamp(((x - ax) * dx + (z - az) * dz) / (L * L), 0, 1), d = Math.hypot(x - ax - dx * t, z - az - dz * t); if (d < bd) { bd = d; bs = s + t * L; } s += L; } return [bd, bs / s]; }
/** Distance from the middle line of the fin, and how far along it is, 0 at the tip. */
function fin(x: number, z: number): [number, number] { let bd = 1e9, bt = 0; for (let i = 0; i + 1 < FIN.length; i++) { const [ax, az] = FIN[i], [bx, bz] = FIN[i + 1], dx = bx - ax, dz = bz - az, t = clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1), d = Math.hypot(x - ax - dx * t, z - az - dz * t); if (d < bd) { bd = d; bt = (i + t) / (FIN.length - 1); } } return [bd, bt]; }
export const edge: MapDef = {
  id: 'edge', name: 'The Edge of the World', size: 3600, n: 1025, m: 1024, seed: 67, packs: ['desert', 'props', 'nature'],
  dem: { lat: 24.9305, lon: 45.9815, km: 4 },
  look: { sky: 'golden', turn: 250, exposure: .56, fog: .00013, fogFall: .006, fogBase: 790, fogTint: [1.05, .97, .86], contrast: 1.16, saturation: 1.22, gain: [1.05, 1.0, .93], dust: [.52, .38, .25, .34], shaft: .07, haze: .45, vignette: .3 },
  ground: { layers: ['sand', 'gravelsand', 'rocky', 'dirt', 'scrub', 'cliff'], tints: ['#d0a470', '#c0976a', '#ad845a', '#96744f', '#b59866', '#c69766'], tiles: [3.2, 3, 5, 3, 3.4, 15], strata: .9 },
  roads: [
    { pts: EDGE.path, w: 5, kind: 'dirt', blend: 7, grade: .3 },
    { pts: [[1800, 700], [1200, 560], [700, 430], [380, 330], [190, 262]], w: 6, kind: 'dirt', blend: 16 },
    { pts: [[-1800, 620], [-1200, 420], [-860, 300], [-590, 250], [-430, 60], [-330, -260], [-360, -900], [-300, -1800]], w: 7, kind: 'dirt', blend: 16 }, { pts: [[-430, 60], [-280, 74], [-140, 118], [-52, 190]], w: 4, kind: 'dirt', blend: 10, loose: true },
  ],
  shape(s) {
    // scree below, a wall above: the elevation data is too coarse to know about walls
    s.each((x, z, h) => { const lo = 838, hi = x < 60 ? 916 : 938, t = (h - lo) / (hi - lo); if (t <= 0 || t >= 1) return h; return lo + (hi - lo) * (t < .5 ? t * .62 : .31 + .69 * smooth(.5, .80, t)); });
    s.each((x, z, h) => h > 924 && x < -40 && z > 250 ? 924 + (h - 924) * .22 : h);
    s.each((x, z, h) => { const [d, t] = fin(x, z); if (d > 70) return h; const w = 22 + 6 * Math.sin(t * 9 - 4.6), y = 912 + 14 * smooth(.05, .62, t) + 1.2 * Math.sin(x * .11) * Math.sin(z * .13); return h + (y - h) * (1 - smooth(w, w + 9, d)); });
    s.each((x, z, h) => { const ax = -180, az = 366, dx = -40, dz = -9.9, t = clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1), d = Math.hypot(x - ax - dx * t, z - az - dz * t); if (d > 18) return h; return Math.max(h, h + (925.4 - h) * (1 - smooth(6.2 - 1.6 * t, 11.6 - 2.4 * t, d))); });
    s.each((x, z, h) => { if (x < -190 || x > 20 || z < 120 || z > 500) return h; const [d, t] = climb(x, z); return Math.max(h, 860 + 64 * t - Math.max(0, d - 3.4) * .74); }); // rubble for the path to lie on
    s.noise(1.5, 80, 4, (x, z) => fin(x, z)[0] < 60 ? .3 : 1); s.noise(.35, 20, 3); s.each((x, z, h) => h + (h < 808 ? 1.3 * Math.pow(Math.abs(Math.sin((x * .6 + z * .6) * .015 + Math.sin(z * .008) * 1.4)), 3) : 0));
    s.flat(EDGE.top.x, EDGE.top.z, 14, 16, 0, 5, 925.6); s.flat(EDGE.camp.x, EDGE.camp.z, 260, 280, 0, 90); s.flat(EDGE.saddle.x + 14, EDGE.saddle.z - 4, 46, 30, 0, 16);
    for (const [x, z, r] of [[-690, 130, 5], [-505, 205, 4.6], [-610, 420, 5.4], [-760, 300, 5], [-440, 370, 4], [-540, 90, 4.6], [-820, 200, 5], [-655, 300, 4]] as [number, number, number][]) { s.crater(x, z, r); s.paint(2, x, z, r * 2.4, .9); }
  },
  splat: (x, z, sl, n1, n2, hol, y) => { const top = smooth(885, 912, y), scree = smooth(.22, .5, sl); return [sat(smooth(.45, .66, n1) * .85 + scree * .7), sat(smooth(.42, .7, sl) + top * smooth(.40, .62, n1) * .8), sat(top * smooth(.5, .7, n2) * .2), sat((hol * .6 + smooth(.66, .84, n2) * .4) * (1 - scree) * .4)]; },
  place(p) {
    const C = EDGE.camp, R = p.rng; const rocks = (l: [string, number, number, number, number, number?][]) => { for (const [m, x, z, y, s, dy = -.15] of l) p.put(m, x, z, y, { s, dy, tint: [1.02, .92, .80] }); };
    // the hide: rocks at the lip, a net, three days of living there
    const L = (a: number, b: number): P2 => [EDGE.lip.x - a * .24 + b * .97, EDGE.lip.z + a * .97 + b * .24], at = (m: string, a: number, b: number, y: number, o: Parameters<typeof p.put>[4] = {}) => { const [x, z] = L(a, b); p.put(m, x, z, y, o); }, K = { tint: [1.02, .92, .80] as [number, number, number] };
    at('rock_m', -2.6, .4, 70, { s: .85, dy: -.4, ...K }); at('rock_m', 2.5, .2, 200, { s: .8, dy: -.4, ...K }); at('rock_l', 4.6, 7, 150, { s: .95, dy: -.7, ...K }); at('rock_m', -5.0, 9, 10, { s: 1.3, dy: -.4, ...K }); at('rock_l', -7.6, 19, 100, { s: 1.1, dy: -.6, ...K }); at('boulder', 9, 28, 40, { s: .8, dy: -.4, ...K });
    at('camonet', .2, 13, 76, { s: .8 }); at('ammo', 2.8, 10.6, 60); at('crate_l', 3.6, 14.5, 25); at('sandbags', -3.4, 16.5, 150, { dy: -.1 });
    // the end of the path: cover for two people and a great many opinions
    const T = EDGE.top; rocks([['rock_l', T.x + 7.5, T.z - 9, 60, 1.2, -.5], ['rock_m', T.x + 9.5, T.z - 2, 10, 1.5, -.4], ['rock_l', T.x + 8.4, T.z + 7, 120, 1.15, -.6], ['rock_m', T.x - 1, T.z + 15, 30, 1.6, -.4], ['boulder', T.x + 3, T.z - 20, 80, .9], ['rock_m', T.x - 6, T.z - 14, 160, 1.4, -.4]]); p.put('ammo', T.x - 5.4, T.z - 4.5, 20); p.put('sandbags', T.x + 5.2, T.z + 1.6, 268, { dy: -.1 });
    // cover along the path, for whoever climbs it
    rocks([['rock_l', -62, 226, 10, 1.1, -.4], ['rock_l', -79, 262, 80, 1.1, -.4], ['boulder', -63, 296, 30, .8], ['rock_l', -88, 326, 200, 1.1, -.4], ['rock_m', -71, 356, 0, 1.8, -.4], ['rock_l', -98, 388, 60, 1.0, -.4], ['boulder', -40, 176, 0, 1], ['rock_l', -20, 214, 40, 1.3, -.4], ['boulder', 24, 190, 90, 1.1], ['rock_l', 40, 226, 130, 1.3, -.4]]);
    // the camp
    for (const [x, z, y] of [[-40, -96, 0], [-24, -98, 8], [58, 30, 90], [58, 44, 96], [-120, 6, 270], [-122, 22, 262], [6, 128, 180], [24, 130, 176], [-70, 96, 200]]) p.put('tent', C.x + x, C.z + z, y); for (const [x, z] of [[0, 0], [.9, .5], [.2, 1.1]]) p.put('fuelbarrel', EDGE.lunch.x + x, EDGE.lunch.z + z, 0, { tag: 'lunch' });
    for (const [m, x, z, y] of [['camonet', -62, -52, 20], ['camonet', 92, 84, 60], ['crate_l', -34, -84, 20], ['crate_l', -30, -82, 70], ['generator', -52, -90, 0], ['ammo', 40, 36, 0], ['barrel', 44, 54, 0], ['barrel', 45, 53, 0], ['fuelbarrel', -108, 30, 0], ['sandring', 108, -8, 90], ['sandring', 96, -120, 60], ['sandring', 70, 150, 120], ['sandbags', 120, 40, 90], ['sandbags', 116, -60, 80], ['container', -96, -84, 30], ['crate_l', 60, -46, 100]] as [string, number, number, number][]) p.put(m, C.x + x, C.z + z, y); p.put('flagpole', C.x + 30, C.z - 20, 0); p.sign('flag_rir', C.x + 30, p.height(C.x + 30, C.z - 20) + 8, C.z - 20, 90, 5, 3.1, { flag: true });
    // scree under the cliffs, and the odd house-sized piece that came down in one go
    for (let i = 0; i < 4200; i++) { const x = R.range(-1200, 1100), z = R.range(-1500, 1100), y = p.height(x, z); if (y < 806 || y > 906 || p.onWay(x, z)) continue; const e = 8, sl = Math.hypot(p.height(x + e, z) - p.height(x - e, z), p.height(x, z + e) - p.height(x, z - e)) / (2 * e); if (sl < .15 || sl > .95 || !R.chance(.8) || Math.hypot(x + 80, z - 330) < 60 && x > -110) continue; const k = R.range(.8, 2.6); p.put(R.pick(['rock_m', 'rock_l', 'rock_m', 'boulder', 'outcrop']), x, z, R.range(0, 360), { s: k, dy: -.3 - (.12 + sl * 1.15) * k, pitch: R.range(-14, 14), roll: R.range(-14, 14), tint: [1.02, .92, .80], tag: 'scree' }); }
  },
  zones: [{ name: 'fin', x: -120, z: 330, w: 210, d: 330 }, { name: 'camp', x: -590, z: 260, w: 330, d: 340 }],
  scatter: [{ m: 'scrub', per: 3000, min: .42, s: [.8, 1.7] }, { m: 'rock_s', per: 9000, min: .4, s: [.6, 1.8] }, { m: 'rock_m', per: 42000, min: .45, s: [.7, 1.8] }, { m: 'acacia', per: 60000, min: .5, s: [.7, 1.2], slope: .2 }, { m: 'bush', per: 42000, min: .5, s: [.7, 1.2] }],
};

/** August: somebody is making a film about June. The road, the cliffs and the light are the same; the hill at the western side of the camp has been given a war. */
export const FILM = { /** Bottom and top of the charge, and the line it runs along. */ lo: -816, hi: -738, z: 262, rail: 243, crate: { x: -824.5, z: 271 }, chair: { x: -728.5, z: 250.5 }, table: { x: -730.4, z: 254.6 }, /** Where somebody has to lie. */ mark: { x: -744.6, z: 262.6 } };
export const edgeFilm: MapDef = {
  ...edge, id: 'edgefilm', name: 'The Edge of the World', base: 'edge', packs: ['desert', 'props', 'nature', 'filmset', 'fieldm', 'bunker'], look: { ...edge.look, exposure: .54, saturation: 1.24, dust: [.52, .40, .27, .30] },
  place(p) {
    const F = FILM, q = Object.create(p) as typeof p; q.put = (m, x, z, yaw, o) => x < -690 && x > -900 && z > 150 && z < 330 && !/rock|boulder|outcrop/.test(m) ? { m, x: 0, y: 0, z: 0, q: [0, 0, 0, 1], s: 1 } : p.put(m, x, z, yaw, o); edge.place(q);
    const R = (l: [string, number, number, number, number, number][]) => { for (const [m, x, z, y, s, dy] of l) p.put(m, x, z, y, { s, dy, tint: [1.02, .92, .80] }); }, S = (l: [string, number, number, number, number?][]) => { for (const [m, x, z, y, s] of l) p.put(m, x, z, y, { s: s ?? 1, dy: /sand/.test(m) ? -.08 : 0 }); };
    // cover for people who turn out to need some
    R([['rock_l', -797, 251.5, 20, .9, -.4], ['rock_m', -789, 275, 80, 1.5, -.4], ['rock_l', -775, 250.5, 130, 1.0, -.45], ['rock_m', -769, 276.5, 210, 1.7, -.4], ['boulder', -757, 252.5, 40, .7, -.3], ['rock_m', -756, 272.5, 300, 1.4, -.35], ['rock_l', -806, 279, 60, 1.0, -.4]]);
    S([['sandbags', F.lo + 1, 257.6, 90], ['sandbags', F.lo + 1, 266.6, 90], ['sandbags', F.lo + 2, 270.4, 60], ['sandbags', -788, 256.4, 90], ['sandbags', -788, 267.8, 90], ['sandbags', -765, 256.6, 90], ['sandbags', -765, 267.4, 90], ['sandring', F.hi + 1.4, 255.8, 90], ['sandring', F.hi + 1.4, 268.8, 90]]);
    // the crew's own country: one tent, two armies' worth of clothes, and lunch
    S([['costumes', -826.5, 262, 96], ['crate_l', -829, 266.5, 20], ['crate', -827.6, 256.4, 60], ['crate', -826.2, 257.6, 15], ['ammo', F.crate.x, F.crate.z, 74], ['table', -829.4, 259.4, 90], ['tent', -845, 272, 95], ['generator', -838, 252, 0], ['tent', -712, 238, 270], ['tent', -711, 286, 274], ['camonet', -716, 262, 15], ['table', F.table.x, F.table.z, 90], ['dchair', F.chair.x, F.chair.z, 74], ['dchair', -727.6, 252.6, 50], ['crate', -729.6, 247.4, 30], ['crate_l', -722, 270, 60], ['crate', -723.6, 272.4, 10], ['barrel', -720.4, 256.4, 0], ['reflector', -733.4, 246.6, 120], ['reflector', -820.6, 249.6, 60]]);
  },
  zones: [{ name: 'film', x: -780, z: 262, w: 150, d: 110 }, { name: 'camp', x: -640, z: 262, w: 160, d: 200 }],
};
