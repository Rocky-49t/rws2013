import type { MapDef } from '../world/maptypes';
import { sat, smooth } from '../core/math';

/** The Empty Quarter where three countries claim nothing. Real dunes and salt flats, 6 x 6 km. */
export const EQ = {
  farp: { x: -2080, z: 1330 }, salt: { x: -1390, z: -2080 }, stage: { x: -470, z: -690 }, well: { x: 1500, z: 520 }, camp: { x: 2090, z: -600 }, nursery: { x: 690, z: 2170 },
  /** Where the carrier on the road comes from and where it hides. */
  road: [[2090, -500], [1960, -200], [1790, 180], [1700, 640], [1570, 1060], [1490, 1420], [1370, 1800], [1060, 2060], [860, 2160]] as [number, number][],
};
export const quarter: MapDef = {
  id: 'quarter', name: 'The Empty Quarter', size: 6000, n: 1537, m: 1024, seed: 67, packs: ['desert', 'airbase', 'props', 'parade', 'nature', 'dunes', 'scud'],
  dem: { lat: 22.62, lon: 54.25, km: 9, scale: .58, zoom: 1.5, smooth: 5 },
  look: { sky: 'golden', turn: 205, exposure: .56, fog: .00016, fogFall: .008, fogBase: 40, fogTint: [1.06, .95, .80], contrast: 1.18, saturation: 1.22, gain: [1.06, .99, .90], dust: [.62, .42, .26, .42], shaft: .05, haze: .5, vignette: .3 },
  ground: { layers: ['sand', 'dirt', 'gravelsand', 'gravelsand', 'sand', 'sand'], tints: ['#dca06a', '#efe6d6', '#c9a27a', '#b98e62', '#c98a56', '#d4955e'], tiles: [2.6, 8, 3, 3.4, 3.2, 3.4], strata: 0 },
  roads: [
    { pts: EQ.road, w: 8, kind: 'dirt', blend: 34 },
    { pts: [[2960, -900], [2620, -760], [2330, -620], [2090, -500]], w: 6, kind: 'dirt', blend: 26 },
  ],
  shape(s) {
    const P = 34; // the salt pans are flat enough to land a rumor on
    s.each((_x, _z, h) => P + Math.max(0, h - P) * smooth(P - 2, P + 22, h));
    // crescent dunes riding on the big ones: a long windward back and a short, steep lee
    s.each((x, z, h) => { const k = smooth(P + 8, P + 34, h); if (k <= 0) return h + .10 * Math.sin(x * .09 + z * .05); const u = (x * .82 + z * .57) / 96 + .55 * Math.sin(z * .0105 + x * .0032) + .3 * Math.sin(x * .017 - z * .012), f = u - Math.floor(u); return h + k * 9.5 * (f < .76 ? smooth(0, .80, f) * 1.02 : 1 - (f - .76) / .24) * (.55 + .45 * Math.sin(x * .0061 - z * .0083)); });
    s.noise(.5, 60, 3, (x, z) => smooth(P + 4, P + 24, s.height(x, z)));
    for (const [q, w, d] of [[EQ.farp, 170, 130], [EQ.salt, 260, 220], [EQ.stage, 230, 170], [EQ.well, 210, 170], [EQ.camp, 230, 190], [EQ.nursery, 300, 220]] as const) s.flat(q.x, q.z, w, d, 0, 90);
    for (const [x, z, r] of [[-1330, -2020, 4], [-1460, -2130, 5], [610, 2100, 5], [760, 2240, 4], [1640, 660, 4]] as const) s.crater(x, z, r);
    // revetments bulldozed out of the salt: cover for people on foot
    for (const [x, z, a, L] of [[-1452, -2062, 70, 26], [-1330, -2090, 110, 26], [-1390, -2012, 0, 30], [-1300, -1990, 40, 24], [-1500, -2130, 130, 24], [-1420, -2170, 20, 26], [620, 2110, 60, 24], [760, 2110, 120, 24], [690, 2240, 0, 40], [580, 2230, 140, 22], [800, 2230, 40, 22], [-530, -700, 90, 22], [-410, -640, 30, 18], [2010, -560, 80, 24], [2160, -520, 110, 22], [2060, -500, 10, 26], [1440, 480, 100, 20], [1590, 560, 60, 20]] as const) { const c = Math.cos(a / 57.3) * L / 2, k = Math.sin(a / 57.3) * L / 2; s.berm([[x - c, z - k], [x + 1, z + 1], [x + c, z + k]], 1.7, 5); }
  },
  splat: (_x, _z, sl, n1, n2, _h, y) => { const salt = 1 - smooth(37, 46, y); return [sat(salt * (.55 + .7 * smooth(.35, .6, n1))), sat(smooth(.40, .62, sl) * .5), 0, sat((1 - salt) * smooth(.68, .86, n2) * .25 + salt * smooth(.6, .8, 1 - n1) * .7)]; },
  place(p) {
    const at = (o: { x: number; z: number }, l: [string, number, number, number][]) => { for (const [m, x, z, y] of l) p.put(m, o.x + x, o.z + z, y); };
    // refuel point: a fuel sack, two tents and a folding chair with a view
    at(EQ.farp, [['bladder', -22, -20, 0], ['bladder', -22, -34, 0], ['tent', 30, -34, 0], ['tent', 44, -34, 0], ['camonet', 38, -14, 0], ['container', 60, -20, 90], ['generator', 52, 2, 0], ['crate_l', 28, -16, 20], ['crate', 31, -14, 50], ['crate_l', 46, -12, 80], ['ammo', 40, -18, 0], ['table', 36, -10, 0], ['chair', 34, -8.6, 20], ['chair', 38, -8.4, 340], ['mast', 66, 12, 0], ['windsock', -36, 14, 0], ['sandbags', -40, -10, 90], ['sandbags', 16, 36, 180], ['sandbags', 70, -40, 270], ['fuelbarrel', -10, -40, 0], ['barrel', -8.6, -41, 0], ['floodlight', 14, -40, 0], ['camel_s', 52, 28, 210], ['camel', 58, 32, 160], ['camel', -58, 30, 80]]);
    for (const [x, z] of [[-4, 8], [22, 14]]) for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + .78; p.put('cone', EQ.farp.x + x + Math.cos(a) * 7, EQ.farp.z + z + Math.sin(a) * 7, 0); }
    // the salt: a launcher in the open, guns in a ring around it
    at(EQ.salt, [['sandring', -90, 40, 220], ['sandring', 86, 60, 140], ['sandring', 20, -92, 10], ['hesco4', -60, -40, 300], ['hesco4', 60, -36, 40], ['hesco4', -20, 70, 180], ['hesco4', 26, 72, 170], ['tent', 44, 30, 60], ['tent', 58, 18, 60], ['crate_l', 36, 22, 10], ['ammo', 30, 40, 0], ['generator', 14, 34, 0], ['camonet', -34, 26, 0], ['fuelbarrel', -30, 30, 0], ['fuelbarrel', -28.6, 31, 0], ['barrel', -29, 28.8, 0], ['sandbags', -44, 12, 250], ['sandbags', 40, -10, 60], ['sandbags', 4, -46, 0], ['mast', 72, 34, 0]]);
    // the stage: three launchers made of plywood, one theater company
    const S = EQ.stage; for (const [x, z, y] of [[-62, -20, 24], [-20, -44, 10], [30, -38, -14]]) p.put('decoy', S.x + x, S.z + z, y, { tag: 'decoy' });
    at(S, [['tent', 40, 34, 20], ['tent', 56, 28, 20], ['rack', 28, 26, 20], ['rack', 31, 30, 24], ['parasol', 14, 24, 0], ['parasol', 6, 28, 0], ['chair', 12.4, 23, 60], ['chair', 15.4, 25, 230], ['chair', 5, 27, 90], ['chair', 7.4, 29.4, 260], ['table', 10, 26, 30], ['table', 22, 32, 0], ['crate', 24, 34, 10], ['floodlight', -40, 10, 0], ['speaker', -2, 16, 0], ['speaker', 48, 6, 0], ['crate_l', -8, 32, 0], ['generator', 64, 14, 0], ['barrel', -44, 24, 0], ['barrel', -42.8, 25, 0], ['barrel', -43.6, 26.2, 0], ['bench', 18, 38, 10], ['bench', 12, 40, 10], ['sandbags', -84, 6, 260], ['sandbags', 74, -20, 100]]);
    // the well: people live here, more or less at the moment
    const W = EQ.well; at(W, [['well', 0, 0, 20], ['goattent', -34, -14, 200], ['goattent', -30, 22, 160], ['goattent', 28, -28, 230], ['goattent', 40, 18, 120], ['goattent', -4, 48, 180], ['camel', -10, -14, 40], ['camel_s', -14, -8, 100], ['camel', 12, 12, 250], ['camel', 16, 18, 300], ['camel_s', 20, 8, 200], ['camel_s', -14, 34, 10], ['crate', -24, -6, 20], ['barrel', 30, -12, 0], ['stall', 12, -20, 200], ['pickup_', 0, 0, 0]].filter(q => q[0] !== 'pickup_') as [string, number, number, number][]);
    for (const [x, z, k] of [[-6, 8, 1], [8, -8, .9], [10, 4, 1.1], [-14, 6, .85], [22, -6, 1], [-20, 14, 1.05], [6, 26, .9], [-22, -26, 1], [34, 2, .95], [16, 34, 1.1], [-46, 4, .9], [2, -30, 1]]) p.put('palm', W.x + x, W.z + z, p.rng.range(0, 360), { s: k }); for (const [x, z] of [[4, 10], [-9, 1], [14, -3], [-4, -9]]) p.put('bush', W.x + x, W.z + z, p.rng.range(0, 360));
    p.put('camonet', W.x + 62, W.z - 30, 0, { s: 1.25 }); p.put('camonet', W.x + 62, W.z - 18, 0, { s: 1.25 });
    // the survey camp: an oil company left in 1986 and forgot to turn off the pumpjack
    const C = EQ.camp; p.put('hangar', C.x + 8, C.z - 26, 180); at(C, [['shed', -44, 10, 90], ['shed', -44, 24, 90], ['house_b', -30, -36, 90], ['pumpjack', 62, 34, 40], ['pumpjack', -74, -20, 120], ['pumpjack', 90, -30, 200], ['fueltank', 66, -26, 0], ['fueltank', 66, -42, 0], ['container', 40, 20, 10], ['container', 44, 26, 100], ['container', -20, 40, 0], ['pipes', 26, 34, 0], ['pipes', 26, 38, 0], ['generator', 34, -4, 0], ['crate_l', -12, 14, 20], ['crate', -10, 16, 60], ['jersey', 8, 60, 0], ['jersey', 16, 61, 6], ['sandring', -8, 66, 180], ['sandring', 78, 6, 90], ['sandring', -70, 30, 270], ['guardtower', 48, 52, 200], ['mast', -52, -10, 0], ['barrel', 20, 14, 0], ['fuelbarrel', 22, 15, 0], ['tent', -6, 34, 0], ['locker', -34, 14, 90], ['sandbags', 0, 24, 180], ['sandbags', 20, 6, 150]]);
    p.sign('sign_didco', C.x + 8, p.height(C.x + 8, C.z) + 6.2, C.z - 10.0, 180, 7, 1.7);
    // the nursery: where the missiles sleep until the weather is bad enough
    const N = EQ.nursery; for (const [x, z, y] of [[-70, -40, 0], [0, -56, 0], [70, -40, 0]]) { p.put('camonet', N.x + x, N.z + z, 0, { s: 1.5 }); p.box('hesco4', N.x + x, N.z + z, 17, 23, 0, 6, { gap: (_t, X, Z) => Z > N.z + z + 9 && Math.abs(X - N.x - x) < 7 }); void y; }
    at(N, [['container', -30, 30, 0], ['container', -22, 30, 0], ['container', -26, 38, 90], ['shelter', 30, 40, 180], ['tent', 60, 30, 0], ['tent', 74, 30, 0], ['tent', 60, 46, 0], ['tent', 74, 46, 0], ['generator', 10, 20, 0], ['generator', -44, 20, 0], ['crate_l', 44, 24, 20], ['crate_l', 4, 34, 70], ['ammo', 40, 20, 0], ['ammo', -10, 24, 0], ['mast', 4, 48, 0], ['sandring', -110, 30, 260], ['sandring', 116, 20, 100], ['sandring', 0, 92, 180], ['sandring', -40, 84, 190], ['sandbags', -16, -10, 0], ['sandbags', 26, -12, 20], ['sandbags', -60, 8, 330], ['sandbags', 60, 6, 30], ['fuelbarrel', 52, 16, 0], ['fuelbarrel', 53.2, 17, 0], ['barrel', 51, 18, 0], ['hesco4', -90, 60, 220], ['hesco4', 96, 64, 140], ['jersey', 10, 72, 0], ['jersey', -10, 72, 0], ['floodlight', -48, -8, 0], ['floodlight', 48, -8, 0]]);
    p.put('flagpole', N.x + 16, N.z + 46, 0); p.sign('flag_rir', N.x + 16, p.height(N.x + 16, N.z + 46) + 8, N.z + 46, 200, 4.4, 2.7, { flag: true });
    // a line of poles that used to carry somebody's telephone
    for (let i = 0; i < 26; i++) { const t = i / 25, x = 700 + t * 1250, z = -1250 + t * 560; if (p.rng.chance(.8)) p.put('flagpole', x, z, 0, { s: .8, pitch: p.rng.range(-9, 9), roll: p.rng.range(-9, 9), tint: [.55, .45, .36] }); }
    // things the desert kept
    for (const [m, x, z, y] of [['wreckwing', -1000, 900, 40], ['wreckwing', -996, 912, 200], ['container', 420, 700, 30], ['pumpjack', 1080, 160, 70], ['pumpjack', 1130, 230, 40], ['camel', 2700, 900, 10], ['camel', 2708, 908, 40], ['camel', 2716, 902, 350], ['camel', -1500, -300, 90], ['camel', -1492, -306, 110]] as [string, number, number, number][]) p.put(m, x, z, y);
  },
  zones: [{ name: 'farp', x: EQ.farp.x, z: EQ.farp.z, w: 200, d: 160 }, { name: 'salt', x: EQ.salt.x, z: EQ.salt.z, w: 330, d: 300 }, { name: 'stage', x: EQ.stage.x, z: EQ.stage.z, w: 260, d: 220 }, { name: 'well', x: EQ.well.x, z: EQ.well.z, w: 230, d: 210 }, { name: 'camp', x: EQ.camp.x, z: EQ.camp.z, w: 270, d: 240 }, { name: 'nursery', x: EQ.nursery.x, z: EQ.nursery.z, w: 360, d: 340 }],
  scatter: [{ m: 'scrub', per: 16000, min: .5, s: [.7, 1.4], slope: .25 }, { m: 'rock_s', per: 90000, min: .5, s: [.5, 1.2] }],
};
