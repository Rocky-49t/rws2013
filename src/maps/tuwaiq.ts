import type { MapDef } from '../world/maptypes';
import { clamp, sat, smooth } from '../core/math';

/** The Tuwaiq escarpment, west of Riyadh. Real elevation, 6 x 6 km: plain in the southwest, plateau in the northeast. */
export const TQ = {
  start: { x: -360, z: 1800 }, village: { x: 820, z: 1640 }, outpost: { x: 120, z: 1010 }, hq: { x: 1360, z: -1120 }, relay: { x: -390, z: -625 }, rim: { x: 722, z: 552 },
  sams: [{ x: -930, z: 420 }, { x: 640, z: 60 }, { x: 960, z: -1700 }],
  passes: { cut: { mouth: { x: -260, z: -1520 }, top: { x: 700, z: -1640 } }, stairs: { mouth: { x: 1240, z: 900 }, top: { x: 1170, z: -560 } }, gully: { mouth: { x: 2150, z: 1330 }, top: { x: 2130, z: -160 } } },
};
export const tuwaiq: MapDef = {
  id: 'tuwaiq', name: 'Tuwaiq Escarpment', size: 6000, n: 1537, m: 1024, seed: 88, packs: ['desert', 'airbase', 'props', 'nature', 'parade'],
  dem: { lat: 24.5464, lon: 46.3592, km: 6, scale: .62 },
  look: { sky: 'golden', turn: 128, exposure: 0.57, fog: .00012, fogFall: .0045, fogBase: 395, fogTint: [1.04, .97, .88], contrast: 1.16, saturation: 1.24, gain: [1.05, 1.0, .93], dust: [.52, .38, .25, .38], shaft: .06, haze: .4, vignette: .3 },
  ground: { layers: ['sand', 'gravelsand', 'rocky', 'dirt', 'scrub', 'cliff'], tints: ['#cda06c', '#bd9468', '#ab8258', '#94724e', '#b39664', '#c09262'], tiles: [3.2, 3, 5, 3, 3.4, 17], strata: .85 },
  roads: [
    { pts: [[-3000, 1250], [-2100, 760], [-1500, 120], [-1050, -620], [-700, -1180], [-260, -1520], [80, -1800], [330, -1760], [700, -1640], [1080, -1420], [1360, -1120], [2000, -1040], [3000, -1260]], w: 11, kind: 'asphalt', marks: 'dash', blend: 26 },
    { pts: [[-360, 2700], [-360, 1800], [120, 1010], [700, 980], [1240, 900], [1290, 420], [1215, 60], [1195, -260], [1170, -560], [1240, -860], [1330, -1090]], w: 8, kind: 'dirt', blend: 18 },
    { pts: [[-360, 1800], [300, 1760], [820, 1640], [1500, 1560], [2150, 1330], [2120, 880], [2010, 470], [2060, 120], [2130, -160], [1900, -700], [1980, -1030]], w: 7, kind: 'dirt', blend: 18 },
    { pts: [[1080, -1410], [620, -1220], [200, -960], [-60, -820], [-250, -720], [-380, -640]], w: 6, kind: 'dirt', blend: 14 }, { pts: [[1240, -860], [980, -420], [760, -60], [690, 220], [735, 470]], w: 6, kind: 'dirt', blend: 14 }, { pts: [[700, -1640], [850, -1690], [960, -1700]], w: 6, kind: 'dirt', blend: 12 },
  ],
  shape(s) {
    // the scarp: gentle scree below, a near-vertical cap above
    s.each((_x, _z, h) => { const lo = 418, hi = 526, t = (h - lo) / (hi - lo); if (t <= 0 || t >= 1) return h; return lo + (hi - lo) * (t < .58 ? t * .72 : .4176 + .5824 * smooth(.58, .86, t)); });
    s.noise(1.6, 90, 4); s.noise(.35, 22, 3); s.each((x, z, h) => h + (h < 415 ? 1.7 * Math.pow(Math.abs(Math.sin((x * .7 + z * .5) * .013 + Math.sin(z * .008 + x * .003) * 1.4)), 3) : 0));
    s.flat(TQ.village.x, TQ.village.z, 170, 150, 0, 80); s.flat(TQ.hq.x, TQ.hq.z, 230, 200, 0, 90); s.flat(TQ.relay.x, TQ.relay.z, 62, 52, 40, 26); s.flat(745, 500, 60, 80, 0, 26); // The headland tips gently toward the plain, so tanks can see and aim over the edge.
    s.each((x, z, h) => { if (x < 660 || x > 800 || z < 400 || z > 730) return h; const k = clamp((784 - x) / 84, 0, 1) * smooth(425, 480, z) * clamp((h - 474) / 46, 0, 1); return h - 11 * k * k * (3 - 2 * k) ; });
    for (const p of TQ.sams) s.flat(p.x, p.z, 70, 70, 0, 40);
    // dug-in outpost on the plain
    const o = TQ.outpost; for (const [dx, dz] of [[-260, 40], [-130, 10], [130, -10], [260, 30]]) s.berm([[o.x + dx - 13, o.z + dz + 5], [o.x + dx, o.z + dz + 8], [o.x + dx + 13, o.z + dz + 5]], 1.9, 6);
    const c: [number, number, number][] = [[-200, 1400, 5], [-90, 1290, 4], [40, 1220, 5.4], [240, 1180, 4.4], [360, 1300, 5], [150, 860, 5], [-20, 900, 4.6], [980, 960, 5], [1300, 640, 4.6], [1240, 240, 4], [-820, 300, 5], [-1080, 520, 5], [1290, -980, 4.6], [1470, -1220, 4], [2090, 1010, 4.4], [1600, 1500, 5]]; for (const [x, z, r] of c) { s.crater(x, z, r); s.paint(2, x, z, r * 2.6, .9); }
  },
  splat: (_x, _z, sl, n1, n2, hol, y) => { const plateau = smooth(500, 530, y), scree = smooth(.22, .5, sl); return [sat(smooth(.45, .66, n1) * .85 + scree * .7), sat(smooth(.42, .7, sl) + plateau * smooth(.52, .7, n1) * .7), sat(plateau * smooth(.4, .6, n2) * .25), sat((hol * .6 + smooth(.66, .84, n2) * .4) * (1 - scree))]; },
  place(p) {
    const V = TQ.village, H = TQ.hq, R = TQ.relay;
    // abandoned village on the plain, where the scouts are stuck
    const wash: [number, number, number][] = [[1, .92, .78], [.93, .82, .66], [.98, .87, .70]]; const vl: [string, number, number, number][] = [['house_a', -40, -26, 0], ['house_b', -14, -34, 180], ['house_a', 18, -30, 0], ['house_a', 46, -22, 90], ['house_b', -46, 22, 90], ['house_a', -16, 26, 180], ['ruin_a', 14, 30, 0], ['house_b', 44, 28, -90], ['ruin_b', 66, 4, 0], ['shed', -66, -4, 90], ['house_a', -10, 58, 0], ['ruin_a', 34, 60, 90]];
    for (const [m, x, z, y] of vl) p.put(m, V.x + x, V.z + z, y, { tint: p.rng.pick(wash) }); for (const [x, z] of [[-28, 4], [4, -14], [30, 6], [-58, 40], [60, -40], [22, 48]]) p.put('palm', V.x + x, V.z + z, p.rng.range(0, 360), { s: p.rng.range(.8, 1.15) }); for (const [m, x, z, y] of [['jersey', -30, 10, 10], ['sandbags', 0, 12, 0], ['crate_l', 28, -12, 30], ['stall', -6, -10, 0], ['stall', 10, 12, 180], ['barrel', 40, 8, 0]] as [string, number, number, number][]) p.put(m, V.x + x, V.z + z, y);
    // relay station on the headland
    p.put('mast', R.x, R.z, 0, { tag: 'relay' }); p.put('radar', R.x + 16, R.z - 8, 40, { tag: 'relay' }); p.put('booth', R.x - 12, R.z + 6, 220); for (const [m, x, z, y] of [['sandbags', -20, 12, 220], ['sandring', -24, 0, 260], ['hesco4', 4, 18, 210], ['sandbags', 12, 16, 200], ['tent', 20, 6, 30], ['generator', -4, -10, 0], ['crate_l', 8, -10, 20], ['ammo', 12, 4, 0], ['hesco4', -14, -14, 40], ['camonet', 0, 8, 30]] as [string, number, number, number][]) p.put(m, R.x + x, R.z + z, y);
    p.put('flagpole', R.x - 8, R.z + 14, 0); p.sign('flag_rir', R.x - 8, p.height(R.x - 8, R.z + 14) + 8, R.z + 14, 200, 4.4, 2.7, { flag: true });
    // division headquarters at the plateau junction
    const hq = p.put('office', H.x - 46, H.z + 34, 180); p.put('office', H.x + 52, H.z - 40, 0); for (const [x, z, y] of [[-70, -20, 0], [-70, -36, 0], [-52, -20, 0], [-52, -36, 0], [30, 44, 90], [48, 44, 90], [30, 60, 90], [48, 60, 90]]) p.put('tent', H.x + x, H.z + z, y); p.put('mast', H.x - 66, H.z + 54, 0); p.put('gasstation', H.x + 60, H.z + 12, 180); p.sign('sign_gas', H.x + 60, p.height(H.x + 60, H.z + 12) + 5.5, H.z + 12 + 7.8, 180, 6, .9);
    for (const [m, x, z, y] of [['hesco4', -96, 20, 90], ['hesco4', -96, 26, 90], ['hesco4', -96, -24, 90], ['hesco4', 20, 92, 0], ['hesco4', 26, 92, 0], ['hesco4', -20, 88, 0], ['sandring', -84, 34, 250], ['sandring', 14, 80, 180], ['sandbags', -20, 40, 180], ['container', -20, -50, 0], ['container', -8, -50, 0], ['crate_l', -30, -46, 20], ['generator', -58, 40, 0], ['jersey', -12, 22, 60], ['jersey', 10, 26, 120], ['ammo', -30, -36, 0], ['fuelbarrel', 40, 20, 0], ['barrel', 41, 21, 0], ['speaker', -14, 14, 0], ['sandbags', -40, 60, 200]] as [string, number, number, number][]) p.put(m, H.x + x, H.z + z, y); p.put('flagpole', H.x - 8, H.z + 14, 0); p.sign('flag_rir', H.x - 8, p.height(H.x - 8, H.z + 14) + 8, H.z + 14, 200, 5, 3.1, { flag: true }); p.put('bigsign', H.x - 20, H.z - 24, 100); { const h = p.height(H.x - 20, H.z - 24), a = 100 * Math.PI / 180; p.sign('bill_onward', H.x - 20 + Math.sin(a) * .18, h + 5.2, H.z - 24 + Math.cos(a) * .18, 100, 9.6, 3.2); } p.inside(hq, 'table', 0, 0, 0); p.inside(hq, 'desk', -7, -3, 0);
    // air-defense sites
    TQ.sams.forEach((s, i) => { p.put('samstatic', s.x, s.z, 150 + i * 60, { tag: `sam${i}` }); p.put('samstatic', s.x + 24, s.z + 14, 190 + i * 60, { tag: `sam${i}` }); p.put('container', s.x - 20, s.z + 6, 20); p.put('generator', s.x - 12, s.z - 14, 0); p.put('camonet', s.x - 6, s.z + 18, 0); for (const a of [20, 80, 140, 200, 260, 320]) p.put('hesco4', s.x + Math.sin(a / 57.3) * 38, s.z + Math.cos(a / 57.3) * 38, a); p.put('crate_l', s.x + 10, s.z - 16, 30); });
    // The Cut: roadblocks and signs
    { const x = -300, z = -1490, h = p.height(x, z - 16); p.put('bigsign', x, z - 16, 225); const a = 225 * Math.PI / 180; p.sign('sign_riyadh', x - Math.sin(a) * .0 + Math.sin(a) * -.18, h + 5.2, z - 16 + Math.cos(a) * -.18, 225 + 0, 9.6, 3.2, { both: true }); } for (const [x, z, y] of [[84, -1822, 70], [112, -1788, 110], [414, -1756, 80], [440, -1714, 100], [604, -1694, 60], [646, -1648, 110]]) p.put('jersey', x, z, y); for (const [x, z, y] of [[380, -1782, 80], [380, -1722, 80], [590, -1706, 70], [606, -1642, 70]]) p.put('sandring', x, z, y); p.put('hesco4', 696, -1662, 70); p.put('hesco4', 706, -1618, 70); p.put('guardtower', 720, -1604, 90);
    // The Stairs and the gully
    for (const [x, z, y] of [[1262, 380, 180], [1330, 300, 180], [1196, -20, 200], [1240, -300, 180], [1150, -520, 180]]) p.put('sandring', x, z, y); for (const [x, z, y] of [[2140, 760, 180], [2030, 400, 190], [2090, 80, 180]]) p.put('sandring', x, z, y); p.put('tent', 1210, -620, 0); p.put('crate_l', 1196, -606, 30); p.put('tent', 2170, -210, 40);
    // the rim, where it ends
    for (const [x, z, y] of [[-24, 34, 160], [-12, 40, 170], [2, 42, 180], [16, 38, 200], [28, 28, 220]]) p.put('hesco4', TQ.rim.x + x, TQ.rim.z + z, y); p.put('sandring', TQ.rim.x - 6, TQ.rim.z + 26, 180);
    for (let i = 0; i < 22; i++) { const t = i / 21; p.put('pylon', -2900 + t * 3300 + Math.sin(t * 9) * 30, 900 - t * 2300 + 120, -52); }
    // scree: big rocks collect under the cliffs
    for (let i = 0; i < 5200; i++) { const x = p.rng.range(-2900, 2900), z = p.rng.range(-2900, 2900), y = p.height(x, z); if (y < 402 || y > 520 || p.onWay(x, z)) continue; const e = 9, sl = Math.hypot(p.height(x + e, z) - p.height(x - e, z), p.height(x, z + e) - p.height(x, z - e)) / (2 * e); if (sl < .14 || sl > .95 || !p.rng.chance(.8)) continue; const m = p.rng.pick(['rock_m', 'rock_l', 'rock_m', 'boulder', 'outcrop']); p.put(m, x, z, p.rng.range(0, 360), { s: p.rng.range(.8, 2.6), dy: -.4, pitch: p.rng.range(-14, 14), roll: p.rng.range(-14, 14), tint: [1.02, .92, .80], tag: 'scree' }); }
  },
  zones: [{ name: 'village', x: 820, z: 1650, w: 190, d: 170 }, { name: 'hq', x: 1360, z: -1120, w: 260, d: 240 }, { name: 'relay', x: -390, z: -625, w: 110, d: 100 }],
  scatter: [{ m: 'scrub', per: 4200, min: .42, s: [.8, 1.8] }, { m: 'rock_s', per: 15000, min: .4, s: [.6, 1.8] }, { m: 'rock_m', per: 60000, min: .45, s: [.7, 2] }, { m: 'acacia', per: 90000, min: .5, s: [.7, 1.2], slope: .2 }, { m: 'bush', per: 60000, min: .5, s: [.7, 1.2] }],
};
