import type { MapDef } from '../world/maptypes';
import { RAD } from '../core/math';

/** Khurrayq air base, north of Riyadh. X runs east along the runway, Z runs south. */
export const AB = {
  plane: { x: -60, z: 186, yaw: 180 }, rampPitch: 16.6, terminal: { x: 0, z: -95 }, hangars: [-175, -235, -295], hangarZ: -92, tower: { x: 122, z: -112 }, fuel: { x: 330, z: -165 }, gate: { x: 0, z: -330 },
  runwayZ: 300, block: { x: 660, z: 300 }, missiles: { x: -250, z: -106 },
};
const steel: [number, number, number][] = [[.55, .30, .22], [.25, .38, .45], [.62, .56, .42], [.30, .40, .30], [.7, .68, .62]];
export const airbase: MapDef = {
  id: 'airbase', name: 'Khurrayq Air Base', size: 2400, n: 1025, m: 1024, seed: 41, packs: ['airbase', 'desert', 'props', 'nature', 'air'],
  dem: { lat: 25.02, lon: 46.95, km: 2.4, scale: .5 },
  look: { sky: 'morning', turn: -93, exposure: .60, sunK: 2.3, ambK: .72, fog: .00034, fogFall: .014, contrast: 1.14, saturation: 1.2, gain: [1.04, 1.0, .94], dust: [.44, .35, .25, .30], shaft: .05, haze: .35, fogTint: [1.0, .92, .84] },
  ground: { layers: ['sand', 'gravelsand', 'rocky', 'dirt', 'scrub', 'cliff'], tints: ['#cba87c', '#b89a74', '#a98a66', '#8f7657', '#b39a6e', '#a88a68'] },
  roads: [
    { pts: [[-1100, 300], [0, 300], [1100, 300]], w: 46, kind: 'runway', marks: 'runway', blend: 60 }, { pts: [[-900, 130], [0, 130], [900, 130]], w: 22, kind: 'concrete', marks: 'taxi', blend: 40 },
    ...[-900, -330, 330, 900].map(x => ({ pts: [[x, 130], [x, 215], [x, 300]] as [number, number][], w: 22, kind: 'concrete' as const, marks: 'taxi' as const, blend: 40 })),
    { pts: [[-430, 28], [0, 28], [430, 28]], w: 176, kind: 'concrete', marks: 'none', blend: 40 }, { pts: [[0, -1150], [0, -700], [0, -330], [0, -190]], w: 11, kind: 'asphalt', marks: 'dash', blend: 26 }, { pts: [[-150, -152], [0, -152], [230, -152], [330, -118]], w: 10, kind: 'asphalt', marks: 'none', blend: 18 }, { pts: [[0, -165], [0, -140]], w: 60, kind: 'asphalt', marks: 'none', blend: 14 },
    { pts: [[330, -118], [420, -20], [560, 60], [620, 250]], w: 8, kind: 'asphalt', marks: 'dash', blend: 20 }, { pts: [[-330, 300], [-330, 420], [-300, 480], [0, 500], [300, 480], [330, 420], [330, 300]], w: 18, kind: 'concrete', marks: 'taxi', blend: 30 },
  ],
  shape(s) {
    s.noise(2.2, 160, 4); s.flat(0, 90, 1500, 560, 0, 220, undefined); const y = s.height(0, 90); s.flat(0, 300, 2300, 120, 0, 90, y); s.flat(0, -190, 760, 330, 0, 90, y); s.flat(0, 540, 1100, 170, 0, 90, y); s.noise(.10, 26, 3);
    s.berm([[-700, -420], [-500, -400], [-120, -390], [-40, -385]], 3.2, 16); s.berm([[40, -385], [160, -390], [520, -400], [720, -380]], 3.2, 16); s.berm([[-560, 640], [0, 660], [560, 640]], 3, 18);
    for (const [x, z, r] of [[-120, 216, 4.2], [-22, 232, 3.2], [60, 200, 4.8], [140, 262, 3.6], [-210, 176, 3.4], [220, 222, 4], [470, 200, 5], [-420, 210, 3.8], [90, -240, 4], [-140, -260, 3.2], [250, -60, 2.8]]) { s.crater(x, z, r); s.paint(2, x, z, r * 2.6, .95); }
    for (const [x, z] of [[-60, 220], [330, -165], [-235, -60]]) s.paint(2, x, z, 34, .55);
  },
  place(p) {
    const t = p.put('terminal', AB.terminal.x, AB.terminal.z, 180); const hs = AB.hangars.map(x => p.put('hangar', x, AB.hangarZ, 180)); const tw = p.put('tower', AB.tower.x, AB.tower.z, 180); const o1 = p.put('office', 78, -188, 180), o2 = p.put('office', -82, -186, 180), o3 = p.put('office', -150, -222, 90);
    { const P = AB.plane, h = p.height(P.x, P.z); p.put('c17', P.x, P.z, P.yaw); p.put('c17ramp', P.x, P.z - 13, P.yaw, { y: h + 2.06, pitch: AB.rampPitch }); }
    p.put('radar', 430, -70, 0); p.put('mast', 200, -230, 0); p.put('mast', -330, -200, 0);
    for (const [x, z] of [[AB.fuel.x - 16, AB.fuel.z - 16], [AB.fuel.x + 16, AB.fuel.z - 16], [AB.fuel.x - 16, AB.fuel.z + 16], [AB.fuel.x + 16, AB.fuel.z + 16]]) p.put('fueltank', x, z, 45, { tag: 'fuel' }); p.put('pump', AB.fuel.x - 34, AB.fuel.z, 90); p.put('pump', AB.fuel.x - 34, AB.fuel.z + 14, 90); p.put('pipes', AB.fuel.x, AB.fuel.z + 34, 0); p.box('hesco4', AB.fuel.x, AB.fuel.z, 84, 84, 0, 4.6, { gap: (t, x) => Math.abs(x - AB.fuel.x) < 7 || p.rng.chance(.12) });
    [-420, -300, 300, 420].forEach(x => p.put('shelter', x, 565, 0));
    // perimeter and gate
    p.line('fence', [-640, -330], [-9, -330], 4); p.line('fence', [9, -330], [640, -330], 4); p.line('fence', [640, -330], [640, 90], 4, { gap: (_, x, z) => Math.abs(z - 80) < 8 }); p.line('fence', [-640, 90], [-640, -330], 4); p.put('booth', -8, -322, 0); p.put('gatearm', 5, -330, 0); for (const [x, z, y] of [[-3, -345, 20], [4, -356, -18], [-3, -368, 20], [4, -379, -16]]) p.put('jersey', x, z, y); [[-24, -322], [26, -322], [-632, -322], [632, -322], [632, 80]].forEach(([x, z]) => p.put('guardtower', x, z, z > 0 ? 180 : 0)); p.put('hesco4', -20, -340, 0); p.put('hesco4', 21, -340, 0);
    p.sign('sign_base', 0, p.height(0, -318) + 6.2, -318, 0, 9, 2.2, { both: true }); p.put('bigsign', 24, -430, 0); { const h = p.height(24, -430); p.sign('sign_airport', 24, h + 5.2, -430.18, 0, 9.6, 3.2); p.sign('bill_oil', 24, h + 5.2, -429.82, 180, 9.6, 3.2); }
    // terminal dressing
    p.sign('sign_terminal', 0, t.y + 10.9, -95 - 11.98, 0, 26, 2.2); p.sign('sign_terminal', 0, t.y + 10.9, -95 + 11.98, 180, 26, 2.2); p.sign('board_dep', 0, t.y + 6.7, -95 - .38 + .0, 0, 6.7, 1.45, { lit: true }); p.sign('board_dep', 0, t.y + 6.7, -95 + .64, 180, 6.7, 1.45, { lit: true });
    for (const [m, x, z, y] of [['crate', -9, 3, 12], ['crate_l', 9.5, 2.6, 80], ['sandbags', -3, 5.6, 0], ['sandbags', 3.4, 5.8, 4], ['cart', 14, -6.4, 90], ['crate', 12.4, 6.6, 30], ['sandbags', -14, 4, 90], ['bench', 5, 7.4, 90], ['desk', -8.6, -7.6, 180], ['locker', 30.8, -8, 90], ['crate', -29, 7.4, 0], ['crate_l', 28, 7, 10]] as [string, number, number, number][]) p.inside(t, m, x, z, y); for (const [x, z, y] of [[19, 4, 90], [-19, 4, 90], [22, -8, 0]]) p.inside(t, 'sandbags', x, z, y, 4.72);
    // offices
    for (const o of [o1, o2, o3]) { for (const [m, x, z, y] of [['desk', -7, -3, 0], ['desk', 6.5, -3.4, 180], ['chair', -7, -1.9, 180], ['table', -8, 3, 90], ['chair', -6.6, 3, 90], ['locker', 9.6, 2.4, 90], ['bunk', 5.6, 3.2, 0], ['locker', -2, -4.4, 0]] as [string, number, number, number][]) p.inside(o, m, x, z, y); }
    for (const [m, x, z, y] of [['desk', -4.6, -3.4, 0], ['chair', -4.6, -2.2, 180], ['desk', 4.6, 0, 90], ['locker', -6.2, 3, -90], ['table', -3.4, 3.6, 0], ['bunk', 5.6, 4, 90]] as [string, number, number, number][]) p.inside(tw, m, x, z, y);
    // hangars: supplies, a jet that never left, and the anti-tank missiles upstairs in the middle one
    const H = (h: typeof t, l: [string, number, number, number][]) => l.forEach(([m, x, z, y]) => p.inside(h, m, x, z, y));
    H(hs[0], [['crate_l', -16, -12, 8], ['crate_l', -16, -9.8, -4], ['crate', -13.5, -11, 30], ['container', 15, 4, 0], ['cart', -6, -4, 20], ['ammo', -15.6, -6.6, 90], ['barrel', 9, -14, 0], ['barrel', 9.7, -13.6, 0], ['generator', -18, 6, 0], ['crate_l', 4, 10, 45], ['crate', 6.2, 11, 10], ['pipes', -6, 17, 0], ['sandbags', 0, -15, 0], ['sandbags', 5, -15.4, 6], ['fuelbarrel', 10.4, -14.4, 0]]); const jy = hs[1].y + 1.9; { const [x, z] = p.local(hs[1], -4, 1); p.put('jet', x, z, 180, { y: jy }); } H(hs[1], [['crate_l', 15, -13, 0], ['crate', 13, -13.4, 25], ['ammo', 17.6, -10, 90], ['generator', -18, -10, 0], ['cart', -15, 8, 0], ['locker', 13, 18.6, 180], ['locker', 14.4, 18.6, 180], ['barrel', -19, 2, 0], ['sandbags', 9, -17, 0], ['sandbags', -9, -17.4, 0], ['crate', 6.4, 12, 40]]);
    H(hs[2], [['container', -14, 2, 0], ['container', -10.5, 3, 4], ['container', 14, -6, 90], ['crate_l', 2, 6, 15], ['crate_l', 4.4, 7, 70], ['barrel', 0, -14, 0], ['barrel', .8, -14.4, 0], ['fuelbarrel', 1.4, -13.6, 0], ['ammo', 8, 14, 0], ['cart', -3, 13, 90], ['sandbags', 3, -16, 0]]); for (const h of hs) { p.inside(h, 'desk', 17, 16.8, 180, 3.6); p.inside(h, 'locker', 20.6, 13, 90, 3.6); }
    // the apron: everything that rolls away from a plane is cover
    const C = (m: string, x: number, z: number, y: number, c?: number) => p.put(m, x, z, y, c === undefined ? {} : { tint: steel[c] });
    C('jersey', -70, 152, 4); C('jersey', -64, 150, -6); C('crate_l', -52, 150, 20); C('crate', -50, 152, 60); C('cart', -80, 138, 70); C('cart', -84, 134, 74); C('container', -44, 128, 80, 1); C('container', -96, 116, 12, 0); C('jersey', -72, 122, 0); C('jersey', -68.8, 122, 2); C('crate_l', -58, 112, 40); C('generator', -30, 112, 0);
    C('airstairs', -20, 92, 160); C('cart', -4, 100, 20); C('cart', 0, 97, 22); C('cart', 4, 94, 24); C('container', 22, 104, 90, 2); C('container', -120, 86, 4, 3); C('container', -117, 80, 0, 4); C('jersey', -90, 90, 90); C('jersey', -90, 93.2, 90); C('sandring', -40, 70, 0); C('sandbags', -62, 74, 0); C('sandbags', -20, 66, 0); C('hesco4', -100, 58, 0); C('hesco4', 18, 62, 0); C('hesco4', 60, 66, 0); C('crate_l', 44, 82, 12); C('crate', 46.4, 82.4, 70); C('barrel', 41, 84, 0); C('fuelbarrel', 40.2, 83.6, 0); C('fuelbarrel', -101, 54, 0); C('barrel', -99.6, 54.4, 0);
    C('sandbags', -30, 30, 0); C('sandbags', -4, 26, 0); C('container', -70, 26, 84, 1); C('container', 34, 30, 92, 0); C('crate_l', -50, 14, 5); C('crate_l', -47, 12, 50); C('jersey', 10, 6, 0); C('jersey', 13.2, 6, 0); C('jersey', -20, 2, 0); C('cart', 28, 4, 60); C('cart', -34, -14, 80); C('sandbags', -8, -34, 0); C('sandbags', 10, -36, 0); C('sandring', 0, -52, 0); C('hesco4', -26, -48, 0); C('hesco4', 26, -50, 0); C('crate', 40, -44, 20); C('generator', -44, -50, 0);
    C('container', -160, 40, 90, 2); C('container', -164, 43, 90, 3); C('jersey', -176, 20, 90); C('jersey', -176, 16.8, 90); C('crate_l', -196, 4, 0); C('crate_l', -194, 6.4, 50); C('sandbags', -210, -20, 0); C('sandbags', -236, -26, 0); C('hesco4', -200, -40, 0); C('hesco4', -262, -44, 0); C('container', -284, 0, 6, 0); C('cart', -262, 16, 30); C('airstairs', -310, 40, 90); C('barrel', -224, -34, 0); C('barrel', -223, -34.8, 0); C('generator', -270, -52, 0); C('crate', -186, -42, 9);
    C('container', 100, 40, 0, 4); C('container', 130, 10, 90, 1); C('hesco4', 104, -20, 0); C('sandbags', 122, -50, 0); C('sandbags', 90, -46, 0); C('crate_l', 150, -30, 0); C('jersey', 170, 30, 90); C('jersey', 170, 33.2, 90); C('samstatic', 210, 6, 150); C('hesco4', 200, 22, 10); C('hesco4', 224, 10, 80); C('sandring', 196, -14, 90);
    for (const x of [-400, -250, -100, 100, 250, 400]) p.put('floodlight', x, 116, 180); for (const x of [-120, 60, 180]) p.put('floodlight', x, -140, 0); p.put('windsock', -380, 252, 0); p.put('windsock', 520, 252, 0); p.line('lamp', [8, -320], [8, -180], 28, { turn: 90 });
    // car park and access road
    for (let i = 0; i < 9; i++) p.put('jersey', -26 + i * 6.4, -176, 0); p.put('tent', 130, -190, 0); p.put('tent', 146, -190, 0); p.put('tent', 130, -206, 0); p.put('container', 44, -205, 0, { tint: steel[3] }); p.put('hesco4', -46, -168, 0); p.put('hesco4', -40.6, -168, 0); p.put('hesco4', 42, -168, 0); p.put('sandbags', -12, -162, 180); p.put('sandbags', 13, -161, 180); p.put('sandring', 0, -196, 180); p.put('generator', 150, -178, 90); p.put('barrel', 58, -205, 0); p.put('fuelbarrel', 59, -205.7, 0);
    for (const [x, z] of [[-34, -118], [34, -118], [-60, -150], [60, -150], [-20, -240], [22, -262], [-26, -290], [96, -160], [-106, -150]]) p.put('palm', x, z, p.rng.range(0, 360), { s: p.rng.range(.85, 1.15) }); for (const x of [-60, 60]) p.put('shed', x * 3.4, -260, x > 0 ? 180 : 170); p.put('wreckwing', 74, 214, 30);
    p.put('flagpole', 0, -178, 0); p.sign('flag_rir', 0, p.height(0, -178) + 8, -178, 20, 3.4, 2.1, { flag: true });
    // the fight for the runway's far end
    for (const [x, z, y] of [[560, 262, 0], [596, 340, 10], [640, 262, 0], [520, 344, 0], [440, 258, 0], [420, 342, -6], [250, 254, 0], [180, 346, 0]]) p.put(p.rng.chance(.5) ? 'hesco4' : 'jersey', x, z, y); p.put('container', 700, 268, 30, { tint: steel[0] }); p.put('sandring', 616, 280, 120); p.put('sandring', 620, 322, 60);
  },
  zones: [{ name: 'base', x: -20, z: -20, w: 720, d: 400 }, { name: 'north', x: 0, z: -280, w: 400, d: 130 }, { name: 'east', x: 600, z: 290, w: 280, d: 150 }],
  scatter: [{ m: 'scrub', per: 1500, min: .42, s: [.7, 1.5] }, { m: 'rock_s', per: 5200, min: .45, s: [.4, 1.2] }, { m: 'rock_m', per: 38000, min: .5, s: [.6, 1.4] }, { m: 'bush', per: 21000, min: .5, s: [.6, 1.1] }],
};
void RAD;
