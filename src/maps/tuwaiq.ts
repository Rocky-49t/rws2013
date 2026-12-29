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

/** West of Riyadh in September, when it's somebody else's turn to be afraid of the plain. Same ground as in June, with what June left behind. */
export const TN = {
  camp: { x: -900, z: 1740 }, truck: { x: -1210, z: 1000 }, four: { x: -1660, z: 520 }, nine: { x: -930, z: 420 }, rope: [[-250, 640], [-330, 480], [-470, 330], [-600, 190], [-720, 60]] as [number, number][], meet: { x: -1120, z: -270 }, june: { x: -838, z: -930, yaw: -.62 }, hide: { x: -1010, z: -640 },
  /** The four at the mouth of the Cut, and which way they like to look. */ cut: [[-452, -1330, 2.55], [-120, -1352, 3.35], [-214, -1560, 2.2], [-20, -1734, 1.9]] as [number, number, number][], top: { x: 330, z: -1760 }, end: { x: 1235, z: -1255 }, meal: { x: 1196, z: -1368 },
};
const night: MapDef['place'] = p => {
  tuwaiq.place(p); const { rng } = p, C = TN.camp, H = p.height, free = [TN.camp, TN.truck, TN.four, TN.nine, TN.meet, TN.june, TN.hide];
  // rocks to stand behind, or to be
  for (let i = 0, k = 0; k < 78 && i < 900; i++) { const x = rng.range(-2050, 260), z = rng.range(-1380, 1620); if (free.some(f => (f.x - x) ** 2 + (f.z - z) ** 2 < 62 ** 2) || TN.cut.some(f => (f[0] - x) ** 2 + (f[1] - z) ** 2 < 30 ** 2) || H(x, z) > 420) continue; const n = rng.int(2, 5); let any = false; for (let j = 0; j < n; j++) { const a = x + rng.range(-15, 15), b = z + rng.range(-11, 11); if (p.onWay(a, b) || p.onWay(a + 8, b) || p.onWay(a - 8, b) || p.onWay(a, b + 8) || p.onWay(a, b - 8)) continue; any = true; p.put(j ? rng.pick(['rock_l', 'rock_m', 'boulder', 'rock_l']) : rng.pick(['outcrop', 'boulder', 'outcrop']), a, b, rng.range(0, 360), { s: rng.range(.75, 1.35), dy: -.5, pitch: rng.range(-8, 8), roll: rng.range(-8, 8), tint: [1.02, .92, .80] }); } if (any) k++; }
  // the camp: a brigade that fits around one kettle
  const put = (l: [string, number, number, number][], o: { x: number; z: number }) => { for (const [m, x, z, y] of l) p.put(m, o.x + x, o.z + z, y); };
  put([['tent', -30, 10, 80], ['tent', -30, -6, 95], ['camonet', 2, 0, 20], ['table', -1, -1, 8], ['cratetable', 3.4, 1.6, 40], ['crate_l', -5, 4, 25], ['crate', -6.4, 2.2, 60], ['ammo', -3.4, 5.2, 0], ['ammo', 6, -3, 90], ['fuelbarrel', 16, 9, 0], ['fuelbarrel', 17, 9.6, 0], ['fuelbarrel', 16.6, 8, 0], ['generator', -18, 14, 0], ['bench', 2.4, 4.2, 200], ['bench', -3.4, -3.8, 20], ['drum', 8, 6, 30]], C); p.put('lamp', C.x - 9, C.z - 6, 60); p.light(C.x + .5, H(C.x, C.z) + 2.0, C.z, [16, 11, 6], 13); p.light(C.x - 9, H(C.x, C.z) + 6.6, C.z - 6, [20, 15, 9], 17); p.put('flagpole', C.x - 14, C.z + 4, 0); p.sign('flag_rir', C.x - 14, H(C.x - 14, C.z + 4) + 7.4, C.z + 4, 210, 4, 2.5, { flag: true });
  // the supply truck, where the road gave up on it
  put([['tankbox', 4.4, 1.4, 20], ['tankbox', 4.8, 1.6, 80], ['tankbox', 6.4, -1.6, 140], ['crate_l', -5, 3, 10], ['crate', -6, .4, 50], ['ammo', -4.6, -2.2, 20], ['barrel', 6, 4.2, 0], ['bladder', 11, 8, 30], ['sandbags', -9, 8, 40]], TN.truck);
  put([['ruin_a', -14, 12, 30], ['ruin_b', 16, 16, 110], ['yard', 0, 0, 0]].filter(q => q[0] !== 'yard') as [string, number, number, number][], TN.four); put([['crate', 12, 4, 20], ['barrel', 9, -8, 0], ['sandring', -26, -20, 230]], TN.nine);
  // the mouth of the Cut: a roadblock that nobody came back for
  put([['jersey', -272, -1440, 40], ['jersey', -236, -1462, 60], ['hesco4', -318, -1452, 45], ['hesco4', -206, -1418, 50], ['sandring', -330, -1470, 200], ['crate_l', -300, -1428, 0], ['barrel', -246, -1428, 0], ['barrel', -244, -1426, 0]], { x: 0, z: 0 });
};
const DUST = { packs: [...tuwaiq.packs, 'dunes', 'office14', 'pearl'], place: night };
export const tuwaiqEve: MapDef = { ...tuwaiq, ...DUST, id: 'tuwaiq2', base: 'tuwaiq3', name: 'West of Riyadh, September', look: { sky: 'dusk', turn: 200, exposure: .50, sunK: 1.1, ambK: .72, fog: .00022, fogFall: .005, fogBase: 392, fogTint: [1.06, .92, .84], contrast: 1.18, saturation: 1.12, gain: [1.06, .98, .94], dust: [.50, .38, .27, .3], shaft: .05, haze: .2, vignette: .34 }, night: { x: TN.camp.x, z: TN.camp.z, size: 220, k: 3.4, windows: 0, glow: 1.6 } };
export const tuwaiqNight: MapDef = { ...tuwaiq, ...DUST, id: 'tuwaiq3', name: 'West of Riyadh, in the dust', look: { sky: 'night', turn: 30, exposure: .46, sunK: .34, ambK: .30, fog: .0009, fogFall: .004, fogBase: 392, fogTint: [.118, .100, .087], contrast: 1.12, saturation: 1.0, gain: [1.05, .99, .95], dust: [.10, .078, .060, .22], shaft: 0, haze: .06, vignette: .38, adapt: .25, adaptMax: 1.5 }, night: { x: TN.truck.x, z: TN.truck.z, size: 220, k: 3.4, windows: 0, glow: 1.6 } };
export const tuwaiqDawn: MapDef = { ...tuwaiq, ...DUST, id: 'tuwaiq4', base: 'tuwaiq3', name: 'The Cut, morning', look: { sky: 'dawn', turn: -40, exposure: .52, sunK: 1.6, ambK: .78, fog: .00034, fogFall: .006, fogBase: 395, fogTint: [1.06, .94, .90], contrast: 1.16, saturation: 1.14, gain: [1.06, .99, .94], dust: [.52, .40, .30, .3], shaft: .06, haze: .3, vignette: .32 } };
