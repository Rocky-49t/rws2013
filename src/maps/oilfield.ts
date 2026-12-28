import type { MapDef, P2 } from '../world/maptypes';
import { sat, smooth } from '../core/math';

/** The Khurrayq oil field at night. South is +z, and the road to Riyadh goes there. Everything that burns is in `fires`: x, z, height of the flame. */
export const KF = {
  start: { x: -14, z: -1430 }, /** Where the sand wall crosses the road. */ block: { x: 0, z: -800 }, /** The gap in the embankment and the well that stands in it. */ gap: { x: -20, z: -290 }, nine: { x: -42, z: -268 }, lot: { x: 800, z: -330 }, station: { x: -60, z: 170 }, house: { x: -128, z: 118 }, farm: { x: 900, z: 430 }, candles: { x: 60, z: 640 }, south: { x: 130, z: 1330 },
  fires: [
    [-42, -268, 52], [-430, -1010, 44], [330, -940, 50], [-760, -640, 56], [430, -560, 40], [-330, -520, 38], [1180, -760, 58], [-1080, 40, 50], [560, 60, 46], [-560, 420, 44],
    [-330, 590, 40], [-130, 660, 46], [90, 610, 42], [290, 690, 48], [480, 600, 40], [-820, 980, 58], [760, 1150, 54], [-240, 1290, 46], [1330, 330, 52], [-1300, -900, 60],
  ] as [number, number, number][],
  /** The three tanks that burn on the farm. */ vats: [[860, 380], [960, 380], [910, 490]] as P2[],
  main: [[-60, -1800], [-36, -1600], [-14, -1430], [0, -1100], [0, -800], [-6, -560], [-20, -290], [-34, -120], [-30, 60], [10, 260], [40, 480], [40, 700], [90, 1000], [130, 1330], [170, 1800]] as P2[],
};
const pit = (x: number, z: number) => { let d = 1e9; for (const [a, b] of KF.fires) d = Math.min(d, Math.hypot(x - a, z - b)); return d; };
const POOLS: [string, number, number, number][] = [['pool_b', -372, -1046, 20], ['pool_a', 372, -902, 70], ['pool_b', -700, -600, 130], ['pool_a', 396, -520, 40], ['pool_a', -362, -492, 100], ['pool_b', 600, 100, 20], ['pool_a', -600, 380, 60], ['pool_b', -386, 640, 0], ['pool_a', -92, 706, 30], ['pool_a', 128, 652, 90], ['pool_b', 344, 742, 140], ['pool_a', 520, 560, 20], ['pool_b', -760, 1030, 60], ['pool_b', 700, 1200, 0], ['pool_a', -200, 1330, 45], ['pool_a', -96, -330, 70]];
const PACKS = ['oil', 'plant', 'dunes', 'airbase', 'desert', 'props', 'nature', 'cars', 'parade'];
export const oilfield: MapDef = {
  id: 'oilfield', name: 'Khurrayq oil field', size: 3600, n: 1025, m: 1024, seed: 67, packs: PACKS,
  look: { sky: 'night', turn: 20, exposure: .30, sunK: .34, ambK: .30, fog: .00046, fogFall: .013, fogMax: .84, fogTint: [.95, .50, .28], contrast: 1.14, saturation: 1.02, gain: [1.05, .99, .93], dust: [.10, .08, .06, .22], shaft: 0, haze: .1, vignette: .32 },
  night: { x: 0, z: 0, size: 3600, k: 5.2, windows: .3, glow: 2.0 },
  ground: { layers: ['sand', 'gravelsand', 'rocky', 'dirt', 'dirt', 'cliff'], tints: ['#b08f68', '#a08462', '#94785a', '#7a6248', '#2a211a', '#a08058'], tiles: [3.2, 3, 5, 3, 3.4, 12] },
  roads: [
    { pts: KF.main, w: 11, kind: 'asphalt', marks: 'dash', blend: 22 },
    { pts: [[0, -800], [180, -700], [420, -640], [640, -500], [760, -390], [850, -240], [900, -40], [890, 180], [820, 300], [640, 480], [380, 520], [40, 480]], w: 8, kind: 'dirt', blend: 16 },
    { pts: [[0, -800], [-200, -720], [-470, -560], [-660, -300], [-700, 0], [-600, 260], [-380, 440], [-160, 480], [40, 480]], w: 8, kind: 'dirt', blend: 16 },
    { pts: [[40, 700], [-300, 860], [-560, 1160], [-700, 1800]], w: 7, kind: 'dirt', blend: 14 }, { pts: [[40, 700], [360, 900], [600, 1330], [760, 1800]], w: 7, kind: 'dirt', blend: 14 },
    { pts: [[-30, 60], [-90, 90], [-150, 100]], w: 6, kind: 'dirt', blend: 8 },
  ],
  shape(s) {
    s.noise(9, 620, 3); s.noise(2.2, 120, 3); s.noise(.35, 26, 3); s.each((x, z, h) => { const e = Math.max(Math.abs(x), Math.abs(z)); return h + (e > 1380 ? 26 * smooth(1380, 1760, e) * (.6 + .4 * Math.sin(x * .012 + z * .009)) : 0); });
    s.flat(KF.start.x, KF.start.z - 20, 150, 260, 0, 60); s.flat(KF.station.x, KF.station.z, 280, 240, 0, 70); s.flat(KF.lot.x, KF.lot.z, 130, 90, 0, 40); s.flat(KF.farm.x, KF.farm.z, 230, 250, 0, 60); for (const [x, z] of KF.fires) s.flat(x, z, 44, 44, 0, 22);
    // the sand wall, with a road through it, and hollows for the vehicles behind it
    for (const k of [-1, 1]) { s.berm([[k * 13, -806], [k * 60, -800], [k * 150, -792], [k * 250, -806]], 3.1, 11); for (const x of [38, 104, 176]) s.flat(k * x, -778, 9, 12, 0, 6); }
    // the embankment that carries the pipeline from one side of the field to the other
    for (const [a, b] of [[-760, -58], [4, 660]]) s.berm([[a, KF.gap.z + (a < -100 ? 40 : 0)], [(a + b) / 2, KF.gap.z + 12], [b, KF.gap.z]], 4.6, 17);
    // tank farm: a wall around each pair
    { const { x, z } = KF.farm, a = 108, b = 116; s.berm([[x - a, z - b], [x + a, z - b]], 2.2, 9); s.berm([[x - a, z + b], [x + a, z + b]], 2.2, 9); s.berm([[x + a, z - b], [x + a, z + b]], 2.2, 9); s.berm([[x - a, z - b], [x - a, z - 20]], 2.2, 9); s.berm([[x - a, z + 30], [x - a, z + b]], 2.2, 9); }
    for (const [m, x, z] of POOLS) { const r = m === 'pool_b' ? 27 : 16; s.flat(x, z, r * 2, r * 1.6, 0, 12); s.paint(3, x, z, r * 1.9, 1); }
    for (const [x, z] of KF.fires) { s.crater(x, z, 8, 1.0); s.paint(3, x, z, 46, 1); } for (const [x, z] of KF.vats) s.paint(3, x, z, 44, .9); s.paint(3, KF.station.x + 40, KF.station.z + 40, 60, .6); for (const [x, z, r] of [[60, -930, 5], [-80, -900, 4.4], [140, -700, 5], [-120, 0, 4.6], [90, 40, 5], [-160, 330, 5], [130, 380, 4.4], [0, 860, 6], [-90, 960, 5], [210, 1040, 6]] as const) { s.crater(x, z, r); s.paint(2, x, z, r * 2.4, .9); }
  },
  splat: (x, z, sl, n1, n2, hol) => { const soot = smooth(120, 30, pit(x, z)); return [sat(smooth(.45, .66, n1) * .8), sat(smooth(.4, .7, sl)), 0, sat(soot * .75 + smooth(.70, .86, n2) * .25 * (1 - soot) + hol * .2)]; },
  place(p) {
    const H = (x: number, z: number) => p.height(x, z), S = KF.station;
    // ---- fire: light first, wreckage second
    for (const [x, z, h] of KF.fires) { p.light(x, H(x, z) + 11 + h * .22, z, [2600 * h / 46, 1000 * h / 46, 240 * h / 46], 170 + h * 2); p.put('wellburn', x, z, x * 7 % 360, { tag: 'well' }); }
    for (const [x, z] of KF.vats) p.light(x, H(x, z) + 24, z, [2000, 760, 180], 230);
    for (const [m, x, z, y] of POOLS) p.put(m, x, z, y);
    // ---- wells that still behave, and the machines that feed them
    for (const [x, z, y] of [[-190, -1190, 20], [210, -1240, 200], [-300, -870, 90], [560, -760, 30], [230, -430, 0], [-520, -250, 140], [330, -120, 60], [-330, 60, 210], [420, 330, 20], [-420, 250, 300], [260, 420, 80], [-700, 640, 0], [560, 900, 120], [-60, 1130, 40]] as const) { p.put('xtree', x, z, y); p.put('pumpjack', x + 26, z + 8, y + 40); }
    for (const [x, z, y] of [[-210, -1010, 0], [250, -1080, 70], [-560, -860, 200], [690, -900, 20], [-860, -330, 90], [170, -560, 160], [-170, -470, 10], [620, -160, 240], [-240, 300, 120], [700, 560, 30], [-480, 760, 60], [240, 930, 300], [-1000, 600, 0], [980, 840, 80]] as const) p.put('pumpjack', x, z, y); for (const [x, z, y] of [[-470, -720, 20], [470, -1010, 200], [-980, 250, 100], [330, 180, 330], [620, 820, 60]] as const) p.put('derrick', x, z, y);
    // ---- roads, pipes and wires
    for (const [a, b] of [[[-15.6, -1240], [-15.6, -830]], [[-22, -760], [-34, -330]], [[-50, -80], [-48, 40]]] as [P2, P2][]) p.line('pipeline', a, b, 12, { turn: 0 }); for (const [a, b] of [[[-740, -248], [-70, -280]], [[16, -290], [640, -286]]] as [P2, P2][]) p.line('pipeline', a, b, 12);
    for (let i = 0; i < 17; i++) p.put('pylon', 74 + Math.sin(i) * 6, -1700 + i * 205, 88); p.line('lamp', [9, -1500], [9, -1300], 40, { turn: 90 });
    // ---- the parade ground, where the tanks are counted
    { const { x, z } = KF.start; p.put('flagpole', x - 32, z + 34, 0); p.sign('flag_rir', x - 32, H(x - 32, z + 34) + 8, z + 34, 200, 4.4, 2.7, { flag: true }); for (const k of [-1, 1]) p.put('floodlight', x + k * 44, z + 26, 180 - k * 30); p.put('bigsign', x + 30, z + 46, 0); p.sign('ban_10k', x + 30, H(x + 30, z + 46) + 5.2, z + 45.82, 0, 10.4, 1.5); p.put('speaker', x - 24, z + 30, 0); p.put('speaker', x + 18, z + 30, 0); for (const [m, a, b, y] of [['tent', -62, -20, 90], ['tent', -62, 6, 90], ['tent', -62, 32, 90], ['crate_l', -50, 18, 20], ['ammo', -50, 14, 0], ['fuelbarrel', -52, -4, 0], ['fuelbarrel', -51, -5.2, 0], ['barrel', -50.6, -3.6, 0], ['generator', -56, 48, 0], ['table', -46, 26, 0], ['camonet', -60, -46, 0]] as const) p.put(m, x + a, z + b, y); for (const [m, a, b, y] of [['mocktank', 38, -34, 184], ['stripped', 38, -48, 178], ['mocktank', 38, -62, 176], ['stripped', 38, -76, 182], ['mocktank', 50, -40, 178], ['stripped', 50, -55, 181], ['mocktank', 50, -70, 184]] as const) p.put(m, x + a, z + b, y); }
    p.put('bigsign', 22, -1080, 0); p.sign('kf_gate', 22, H(22, -1080) + 5.2, -1080.18, 0, 9.8, 2.2); p.put('booth', 14, -1064, 270); p.put('bigsign', -30, -1000, 0); p.sign('kf_days', -30, H(-30, -1000) + 5.2, -1000.18, 0, 5.0, 3.1);
    // ---- the line
    for (const [m, x, z, y] of [['jersey', -5, -812, 8], ['jersey', 5, -806, -6], ['hedgehog', -9, -822, 0], ['hedgehog', 9, -820, 30], ['sandring', -20, -790, 0], ['sandring', 22, -790, 0], ['tent', -46, -752, 0], ['tent', 52, -750, 0], ['crate_l', -28, -762, 20], ['ammo', 30, -764, 0], ['ammo', -112, -764, 0], ['guardtower', -14, -772, 0], ['hesco4', 74, -776, 0], ['hesco4', -72, -776, 0], ['camonet', -104, -770, 0], ['camonet', 104, -770, 0], ['container', 70, -738, 30], ['fuelbarrel', 60, -742, 0], ['sandbags', -60, -792, 0], ['sandbags', 60, -792, 0], ['sandbags', 140, -786, 0], ['sandbags', -140, -786, 0], ['generator', -36, -744, 0], ['mast', -70, -740, 0]] as const) p.put(m, x, z, y); p.put('flagpole', -30, -746, 0, { tag: 'pole1' }); p.sign('flag_sad', -30, H(-30, -746) + 8, -746, 200, 3.6, 2.2, { flag: true });
    // ---- Well Nine
    p.put('bigsign', 14, -330, 0); p.sign('kf_well', 14, H(14, -330) + 5.2, -330.18, 0, 4.4, 2.9); for (const [m, x, z, y] of [['wreck_a', 6, -246, 40], ['engine', 0, 0, 0], ['jersey', -8, -304, 80], ['barrel', 8, -318, 0], ['crate_l', 16, -300, 20], ['container', 28, -258, 20]] as [string, number, number, number][]) if (m !== 'engine') p.put(m, x, z, y);
    // ---- the lot
    { const L = KF.lot, y = H(L.x, L.z); for (const z of [-34, 34]) for (const x of [-42, -21, 0, 21, 42]) p.put('pennants', L.x + x, L.z + z, 0); for (const z of [-23, 0, 23]) { p.put('pennants', L.x + 53, L.z + z, 90); } p.put('caravan', L.x + 36, L.z - 16, 0); p.sign('qash_sign', L.x + 34.86, y + 3.35, L.z - 16, 270, 5.6, 1.18, { lit: true }); p.put('bigsign', L.x - 58, L.z - 34, 60); { const a = 60 * Math.PI / 180; p.sign('qash_sign', L.x - 58 - Math.sin(a) * .18, y + 5.2, L.z - 34 - Math.cos(a) * .18, 60, 9.6, 2.03); p.sign('qash_board', L.x - 58 + Math.sin(a) * .18, y + 5.2, L.z - 34 + Math.cos(a) * .18, 240, 5.2, 3.1); } for (const [x, z] of [[-44, -30], [44, -30], [-44, 30], [44, 30], [0, 32]]) p.put('floodlight', L.x + x, L.z + z, Math.atan2(x, z) * 57.3); for (const [m, x, z, r] of [['stripped', -30, 20, 20], ['stripped', -16, 22, 200], ['mocktank', 0, 22, 10], ['parasol', 28, -10, 0], ['table', 28, -10.6, 0], ['chair', 27, -9.6, 200], ['chair', 29.4, -11, 30], ['crate_l', 40, 2, 20], ['ammo', 38, 4, 0], ['barrel', 41, 8, 0], ['fuelbarrel', 42, 9, 0], ['generator', 46, -12, 0], ['stall', 14, -28, 0]] as const) p.put(m, L.x + x, L.z + z, r); }
    // ---- gathering station
    for (const [x, z] of [[-60, -40], [-60, -24], [-60, -8], [-60, 8], [-60, 24]]) p.put('separator', S.x + 60 + x + 30, S.z + z, 0); p.put('manifold', S.x + 86, S.z - 30, 90); p.put('manifold', S.x + 86, S.z + 6, 90); for (let i = 0; i < 6; i++) p.put('piperack', S.x + 58, S.z - 62 + i * 18, 0); for (let i = 0; i < 4; i++) p.put('piperack', S.x + 8 + i * 15, S.z + 62, 90);
    { const h = p.put('office', KF.house.x, KF.house.z, 90, { tag: 'house' }); for (const [m, x, z, y] of [['desk', -7, -3, 0], ['desk', -4, 3.6, 180], ['table', 5.6, -1, 0], ['locker', 9.6, 3.6, 90], ['locker', 9.6, 2.6, 90], ['locker', -9.6, 3.6, -90], ['chair', -7, -1.8, 180], ['ammo', 3.2, 3.8, 0]] as [string, number, number, number][]) p.inside(h, m, x, z, y); for (const x of [-6, 0, 6]) { const [a, b] = p.local(h, x, 0); p.light(a, h.y + 3.1, b, [6.4, 7, 7.2], 9); } }
    p.put('bigsign', S.x + 128, S.z - 116, 90); p.sign('kf_station', S.x + 127.82, H(S.x + 128, S.z - 116) + 5.2, S.z - 116, 90, 9.6, 1.8, { both: true }); for (const [x, z] of [[118, -84], [-110, -84], [118, 92], [-110, 92], [8, -86], [8, 92]]) p.put('floodlight', S.x + x, S.z + z, Math.atan2(x, z) * 57.3); for (const [x, z] of [[-118, 60], [-104, 78]]) { p.put('flare', S.x + x, S.z + z, 0); p.light(S.x + x, H(S.x + x, S.z + z) + 31, S.z + z, [700, 290, 80], 120); }
    for (const [x, z] of [[-86, 40], [-86, 60]]) p.put('fueltank', S.x + x + 24, S.z + z + 16, 40); for (const [m, x, z, y] of [['hesco4', -30, -104, 0], ['hesco4', -22, -104, 0], ['hesco4', 56, -106, 0], ['hesco4', 64, -106, 0], ['sandring', -6, -100, 0], ['sandring', 48, -98, 0], ['sandring', 116, -40, 90], ['sandring', -112, 0, 270], ['sandbags', 10, -92, 0], ['sandbags', 30, -92, 0], ['jersey', 20, -96, 0], ['jersey', 40, -90, 20], ['container', 12, 0, 90], ['container', 12, 14, 90], ['crate_l', 20, 24, 10], ['crate_l', 4, -52, 30], ['ammo', -38, -70, 0], ['ammo', 24, 32, 0], ['ammo', 100, 40, 0], ['barrel', 18, -20, 0], ['fuelbarrel', 19, -21, 0], ['fuelbarrel', 20, -20, 0], ['shed', 100, 62, 0], ['wreck_b', 40, 84, 30], ['bus', -60, -94, 80], ['tent', -100, -40, 0], ['tent', -100, -56, 0], ['generator', -88, -20, 0], ['sandbags', 60, 90, 180], ['sandbags', 20, 96, 180], ['hesco4', 40, 104, 180], ['hesco4', -20, 102, 180]] as const) p.put(m, S.x + x, S.z + z, y); p.put('flagpole', S.x + 20, S.z - 74, 0, { tag: 'pole2' });
    // ---- tank farm
    for (const [x, z] of KF.vats) p.put('bigtankb', x, z, x * 3 % 360); for (const [x, z, y] of [[860, 490, 0], [960, 490, 90]] as const) p.put('bigtank', x, z, y, { tint: [.9, .86, .8] }); p.put('bigsign', 784, 296, 40); { const a = 40 * Math.PI / 180; p.sign('kf_farm', 784 - Math.sin(a) * .18, H(784, 296) + 5.2, 296 - Math.cos(a) * .18, 40, 7, 2.2); } for (let i = 0; i < 5; i++) p.put('piperack', 768, 380 + i * 24, 0);
    // ---- the plain in the south, where the wells stand in a row like candles
    for (const [m, x, z, y] of [['wreck_a', 60, 860, 40], ['bus', 74, 960, 20], ['container', 20, 740, 60], ['jersey', 34, 560, 10], ['jersey', 48, 566, -14], ['hesco4', 0, 548, 180], ['hesco4', 84, 552, 180], ['ammo', 10, 520, 0], ['ammo', 200, 540, 0], ['ammo', -210, 520, 0], ['crate_l', 14, 524, 30], ['crate_l', 206, 546, 10], ['fuelbarrel', 90, 530, 0]] as const) p.put(m, x, z, y); for (const x of [-250, -190, -30, 160, 230, 380]) p.put('sandring', x, 536 + (x % 7), 180);
    p.put('bigsign', 110, 1180, 0); p.sign('sign_riyadh', 110, H(110, 1180) + 5.2, 1179.82, 0, 9.6, 3.2);
  },
  zones: [{ name: 'line', x: 0, z: -780, w: 420, d: 150 }, { name: 'station', x: -50, z: 170, w: 320, d: 270 }, { name: 'lot', x: 800, z: -330, w: 150, d: 110 }, { name: 'gap', x: -20, z: -290, w: 150, d: 130 }],
  scatter: [{ m: 'rock_s', per: 9000, min: .45, s: [.5, 1.4] }, { m: 'rock_m', per: 60000, min: .5, s: [.6, 1.6] }, { m: 'scrub', per: 9000, min: .55, s: [.6, 1.2] }],
};
