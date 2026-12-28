/** Victory Base: sixty-seven thousand silos as far as the eye can see, and what is under six of them. */
import { smooth } from '../core/math';
import type { MapDef, P2, Placer } from '../world/maptypes';

/** Things on the surface. North is -Z. Whatever lies below has the same x, and z less 100. */
export const VB = {
  start: [2.4, 760] as P2, gate: [0, 424] as P2, head: [0, 128] as P2, seven: [-54, 90] as P2, six: [0, 30] as P2, /** The real ones, by number. */ real: [[16, 82], [30, 4], [-17, 45], [-28, -2], [2, -26], [0, 30]] as P2[], pool: [270, -180] as P2,
  /** Hill from which one can see all of it. */ hill: [960, -178] as P2, /** Side of a block of twenty-five lids. */ block: 90,
  /** What the painter wrote on the posts of each block between six and the motor pool: [column, row, hundred]. Nobody told him to go from left to right. */
  blocks: [[0, -1, 100], [1, 0, 200], [1, -1, 300], [0, -2, 400], [2, 0, 500], [1, -2, 600], [1, -3, 700], [2, -2, 800], [2, -1, 900], [2, -3, 1000], [3, -1, 1100], [3, -3, 1200], [3, 0, 1300], [3, -2, 1400]] as [number, number, number][],
};
const RD: P2[] = [[0, 1200], [0, 760], [0, 420], [0, 156]], EX: P2[] = [[300, -180], [420, -180], [600, -168], [800, -160], [960, -178], [1200, -240]];
const nearRoad = (x: number, z: number, w = 9) => Math.abs(x) < w && z > 140 || x > 296 && Math.abs(z - (x < 420 ? -180 : x < 600 ? -180 + (x - 420) / 15 : x < 800 ? -168 + (x - 600) / 25 : -160 - (x - 800) * .11)) < w;
/** A number, painted on a board or a lid: `flat` lies on its back, to be read by somebody who walks north. */
const number = (p: Placer, n: number, x: number, y: number, z: number, yaw: number, h: number, flat = false) => { const s = String(n), w = h * .61, a = yaw * Math.PI / 180; [...s].forEach((d, i) => { const u = (i - (s.length - 1) / 2) * w; p.sign('r4_d' + d, x - Math.cos(a) * u, y, z + Math.sin(a) * u, yaw, w, h, flat ? { pitch: 90 } : {}); }); };
const make = (id: string, look: MapDef['look'], base?: string): MapDef => ({
  id, name: 'Victory Base', base, size: 2400, n: 769, m: 1024, seed: 67, packs: ['silo', 'airbase', 'desert', 'props', 'nature', 'plant', 'parade', 'cars'], look,
  ground: { layers: ['sand', 'gravelsand', 'rocky', 'dirt', 'scrub', 'cliff'], tints: ['#c9a57a', '#b59670', '#9c8060', '#8a7053', '#a88f66', '#a08262'] },
  roads: [{ pts: RD, w: 8, kind: 'concrete', blend: 10, loose: true }, { pts: EX, w: 6.5, kind: 'dirt', blend: 9, loose: true }],
  shape(s) {
    s.each((x, z) => { const r = Math.hypot(x - 60, z), k = smooth(620, 1180, r) * (z > 0 ? smooth(26, 230, Math.abs(x)) : 1); return k * (54 + 16 * Math.sin(Math.atan2(z, x) * 5 + 1.3) + 9 * Math.sin(x * .013 + z * .008)); }); s.noise(1.5, 150, 4, (x, z) => smooth(420, 760, Math.hypot(x - 60, z))); s.noise(.22, 46, 3); s.flat(0, 45, 92, 182, 0, 26, .4); s.flat(270, -180, 92, 92, 0, 26, .3);
    s.flat(VB.hill[0], VB.hill[1], 40, 26, 0, 46);
  },
  splat: (_x, _z, sl, n1, n2, hol) => [smooth(.40, .66, n1) * .85, smooth(.22, .5, sl) + smooth(.74, .9, n2) * .4, 0, hol * .5],
  place(p) {
    const R = p.rng, h = (x: number, z: number) => p.height(x, z), B = VB.block, J = (l: [string, number, number, number][]) => l.forEach(([m, x, z, y]) => p.put(m, x, z, y)), hundred = (a: number, b: number) => VB.blocks.find(q => q[0] === a && q[1] === b)?.[2];
    // the lids, twenty-five to a block, and whatever number was due
    for (let i = -27; i <= 32; i++) for (let j = -28; j <= 25; j++) {
      const x = i * 18, z = j * 18, a = Math.round(x / B), b = Math.round(z / B); if (Math.hypot(x - 60, z) > 492 || Math.abs(x) < 46 && z > -46 && z < 136 || a === 3 && b === -2 || nearRoad(x, z)) continue; if (x === VB.seven[0] && z === VB.seven[1]) { p.put('silolid', x, z, 180, { tag: 'seven' }); number(p, 7, x, h(x, z) + .425, z + .4, 180, 1.5, true); continue; }
      const N = hundred(a, b); p.put('silolid', x, z, [180, 180, 180, 0, 90, 270][R.int(0, 5)], { tag: N ? 'b' + N : undefined, dy: -.02 }); const n = N ? N + (i - a * 5 + 2) + (j - b * 5 + 2) * 5 + 1 : Math.abs(x) < 40 && z > 130 && z < 416 ? 41306 - (25 - j) * 4 + (x < 0 ? 0 : 2) + (Math.abs(x) > 20 ? 1 : 0) + 34 : 0; if (n) number(p, n, x, h(x, z) + .425, z + .2, 180, N ? 1.15 : .98, true);
    }
    for (let i = -46; i <= 50; i++) for (let j = -46; j <= 46; j++) { const x = i * 25 + (j % 2) * 12 + 60, z = j * 25, r = Math.hypot(x - 60, z); if (r < 508 || r > 1080 || nearRoad(x, z, 14) || Math.hypot(x - VB.hill[0], z - VB.hill[1]) < 34) continue; p.put('lidfar', x, z, R.range(0, 50), { dy: .05 }); }
    // boards at the edges of the blocks, so that one always knows which hundred one is standing on
    for (const [a, b, N] of VB.blocks) for (const [dx, dz, yaw] of [[0, 41.6, 180], [0, -41.6, 0], [41.6, 0, 270], [-41.6, 0, 90]] as const) { const x = a * B + dx, z = b * B + dz; if (a === 3 && b === -2 && dx > 0) continue; p.put('numpost', x, z, yaw + 180); const u = yaw * Math.PI / 180; number(p, N, x + -Math.sin(u) * .06, h(x, z) + 2.44, z - Math.cos(u) * .06, yaw, .86); }
    // the gate
    const g = h(0, 424); J([['booth', 9, 428, 90], ['gatearm', 6, 424, 0], ['guardtower', -16, 430, 20], ['guardtower', 22, 418, 200], ['jersey', -7, 440, 80], ['jersey', 8, 446, 96], ['sandring', 13, 436, 180], ['flagpole', 12, 422, 0], ['flagpole', -9, 422, 0]]); for (const s of [-1, 1]) { p.line('fence', [s * 8, 424], [s * 470, 424], 6); for (let x = 60; x < 460; x += 100) p.put('floodlight', s * x, 418, 180); } for (const s of [-1, 1]) p.put('lamp', s * 8.6, 404, s > 0 ? 270 : 90); p.put('bigsign', -11.5, 448, 180); p.sign('r4_gate', -11.5, g + 4.2, 448.4, 180, 7, 1.4);
    for (let z = 176; z < 410; z += 46) for (const s of [-1, 1]) p.put('lamp', s * 6.6, z, s > 0 ? 270 : 90); for (const [x, z, y] of [[-6.2, 330, 180], [6.2, 238, 180]] as const) p.put('speaker', x, z, y);
    // the plaza, with the way down and the six that were real
    p.put('headhouse', VB.head[0], VB.head[1], 180, { tag: 'head' }); VB.real.forEach(([x, z], i) => { p.put('silohatch', x, z, [160, 200, 120, 60, 20, 180][i], { tag: 'real' + (i + 1) }); number(p, i + 1, x + (x > 0 ? 8.4 : -8.4), h(x, z) + .06, z + 1, 180, 2.6, true); });
    J([['floodlight', -40, 128, 40], ['floodlight', 40, 128, 320], ['floodlight', -40, -36, 140], ['floodlight', 40, -36, 220], ['shed', -34, 112, 90], ['generator', -36, 96, 90], ['container', 36, 108, 90], ['container', 36, 101, 88], ['crate_l', 29, 111, 20], ['crate', 27, 108, 60], ['ammo', 31, 104, 0], ['pump', -38, 66, 0], ['fueltank', 40, 56, 0], ['pipes', -36, 24, 90], ['cart', 14, 116, 30], ['tent', 34, -14, 90], ['bench', -8, 136, 0], ['mast', -40, 48, 0], ['cone', 6, 74, 0], ['cone', 26, 74, 0], ['cone', 6, 92, 0], ['cone', 26, 92, 0], ['wreckwing', 38, 26, 30], ['barrel', 24, 116, 0], ['barrel', 25, 116.6, 0], ['sandbags', -9, 54, 20], ['sandbags', 10, 44, 330]]); p.put('ammo', -31, 118, 0);
    p.put('paintpots', VB.seven[0] + 2.2, VB.seven[1] + 4.2, 20); p.put('paintpots', VB.seven[0] - 3.9, VB.seven[1] + 1.4, 80); p.put('trestle', VB.seven[0] - 6.4, VB.seven[1] - 3, 30);
    // the motor pool stands on fourteen hundred
    const [X, Z] = VB.pool; J([['shed', X - 30, Z - 26, 0], ['shed', X - 12, Z - 26, 0], ['fueltank', X + 32, Z - 30, 0], ['container', X - 34, Z + 28, 0], ['container', X - 22, Z + 31, 10], ['crate_l', X - 16, Z - 12, 30], ['crate', X - 18, Z - 9, 70], ['ammo', X - 6, Z - 18, 0], ['generator', X + 14, Z - 28, 0], ['hesco4', X - 38, Z + 6, 90], ['hesco4', X - 38, Z - 8, 90], ['sandring', X - 34, Z + 16, 90], ['sandbags', X + 4, Z + 34, 0], ['lamp', X - 24, Z + 8, 0], ['lamp', X + 22, Z + 10, 180], ['barrel', X + 24, Z - 22, 0], ['barrel', X + 25, Z - 21, 0], ['speaker', X + 2, Z - 24, 180], ['cone', X + 40, Z + 5, 0], ['cone', X + 40, Z - 5, 0], ['pump', X + 26, Z - 34, 0]]);
    J([['guardtower', 440, -196, 90], ['jersey', 446, -170, 10], ['sandbags', 700, -154, 90], ['wreck_a', 640, -176, 40], ['rock_l', 930, -150, 20], ['rock_m', 944, -204, 80]]); for (let i = 0; i < 16; i++) { const a = R.range(0, 6.28), r = R.range(1010, 1130), x = 60 + Math.cos(a) * r, z = Math.sin(a) * r; if (Math.abs(x) < 1160 && Math.abs(z) < 1160 && !nearRoad(x, z, 20)) p.put('outcrop', x, z, R.range(0, 360), { s: R.range(.8, 1.7) }); }
  },
  zones: [{ name: 'plaza', x: 0, z: 45, w: 110, d: 200, cell: .8 }, { name: 'pool', x: VB.pool[0], z: VB.pool[1], w: 100, d: 100, cell: .8 }], scatter: [{ m: 'scrub', per: 1500, min: .42, s: [.5, 1] }, { m: 'rock_s', per: 2600, min: .4, s: [.5, 1.2] }],
});
export const victory = { ...make('victory', { sky: 'night', turn: 215, exposure: .52, sunK: .62, ambK: .40, fog: .00026, fogTint: [.42, .54, .84], contrast: 1.06, saturation: .92, gain: [.93, .98, 1.10], dust: [.35, .32, .28, .22], shaft: 0, haze: .1, vignette: .3 }), night: { x: 0, z: 200, size: 620, k: 1 } };
export const victorydawn = make('victorydawn', { sky: 'dawn', turn: 64, exposure: .40, sunK: .80, ambK: .78, fog: .00056, fogTint: [1.0, .88, .90], contrast: 1.05, saturation: 1.02, gain: [1.0, .97, 1.03], dust: [.55, .44, .34, .34], shaft: .06, haze: .5, vignette: .24 }, 'victory');

/** Fourteen metres further down. North is -Z: the lift, the corridor, the crossing, and at the end of it number six. */
export const VU = {
  start: [0, 28] as P2, table: [0, -70.4] as P2, one: [16.4, -18] as P2, three: [-17, -55] as P2, /** The two doors across the corridor. */ doorA: -25.4, doorB: -49.2, board: [-20.1, 12.8] as P2, phone: [-10.6, -4.4] as P2, wc: [-14.2, -3.2] as P2, clerk: [-11, -13] as P2,
  /** Where people are when the lights go out. */ who: { dorm: [11, 16.5], mess: [10.4, -4.6], power: [-13, -38], paint: [10.6, -39.6] } as Record<string, P2>, crank: [-1.2, -48.2] as P2, six: [2.8, -61.6] as P2,
};
export const under: MapDef = {
  id: 'under', name: 'Under Victory Base', size: 240, n: 65, m: 256, seed: 68, cell: .25, packs: ['silo', 'bunker', 'props', 'home', 'palace', 'cars', 'ministry'], night: { x: 0, z: -22, size: 124, k: 1 },
  look: { sky: 'night', turn: 40, exposure: .86, sunK: .10, ambK: .17, fog: .0019, fogFall: .01, fogTint: [.92, .95, 1], contrast: 1.10, saturation: .96, gain: [1.0, 1.0, .97], dust: [.3, .3, .28, .06], shaft: 0, haze: 0, vignette: .38, adaptMax: 1.35 },
  ground: { layers: ['dirt', 'dirt', 'dirt', 'dirt', 'dirt', 'cliff'], tints: ['#3a342c', '#3a342c', '#3a342c', '#3a342c', '#3a342c', '#3a342c'], tiles: [3, 3, 3, 3, 3, 8] },
  roads: [], shape(s) { s.each(() => -.4); },
  place(p) {
    const R = p.rng, I = (m: string, x: number, z: number, yaw = 0, y = .02, o: Parameters<Placer['put']>[4] = {}) => p.put(m, x, z, yaw, { y, ...o }), N = 180, S = 0, E = 90, W = 270; p.put('underbase', 0, 0, 0, { y: 0 });
    const lamp = (l: [number, number, number][], m = 'bulb', y = 2.45) => { for (const [x, z, a] of l) I(m, x, z, a, y); };
    lamp([[-4.98, 27, W], [4.98, 27, E], [1.98, 17, E], [-1.98, 3, W], [1.98, -9, E], [-1.98, -22, W], [1.98, -31, E], [-1.98, -42, W], [-11, 21.58, S], [-11, 4.02, N], [10, 21.58, S], [10, 5.02, N], [-8, 3.58, S], [-15.6, 3.58, S], [8, 4.58, S], [8, -7.98, N], [-14, -6.22, S], [-6, -23.98, N], [6, -16.02, S], [8.3, -28.02, S], [8.3, -43.98, N], [-9.4, -28.02, S], [-9.4, -43.98, N], [6.18, -55, E], [-8.4, -53.02, S], [-1.98, -46.4, W], [2.7, -49.42, N]]); lamp([[0, 21.98, N], [-1.98, 10, W], [1.98, -24.4, E], [-2.6, -49.42, N], [3.4, -61.02, N], [-6.18, -51.4, W], [16.4, -11.4, S], [-17, -48.4, S], [6.4, -64.6, N], [-6.4, -64.6, N]], 'bulbr');
    // the lift hall: a base that expected thirty thousand people
    I('desk', -3.2, 24.2, 30); I('lantern', -2.8, 23.8, 0, .80); I('chair', -4.0, 25.1, 210); p.sign('r4_roster', 3.6, 1.75, 22.02, N, 1.7, 1.29); p.sign('seal_rir', -3.5, 1.8, 22.02, N, 1.6, 1.09); p.sign('r4_smoke', 5.0, 1.7, 29.6, E, 1.1, .72); I('bench', 4.2, 25, 90); for (const x of [-4.4, -3.7]) I('locker', x, 31.4, S); I('crate', 4.1, 30.9, 12);
    // launch control
    p.sign('r4_board', VU.board[0] - .05, 1.75, VU.board[1], W, 9.4, 2.82, { lit: true }); for (const z of [8, 11.2, 14.4, 17.6]) I('console', -15.6, z, W, .02); for (const z of [8.3, 11, 14.8, 17.4]) I('chair', -14.0, z + R.range(-.3, .3), R.range(60, 130)); I('table', -7, 18.6, 90); I('chair', -7.8, 17.6, 200); I('cup', -7.1, 18.3, 30, .78); I('desk', -5, 6, 180); I('tv', -5, 5.9, 180, .78); p.sign('poster_map', -9, 1.8, 4.02, N, 1.8, 1.22); p.sign('r4_medal', -3.4, 1.75, 21.58, S, .92, 1.14); I('locker', -19.7, 20.9, S); I('locker', -19.0, 20.9, S); I('crate', -18.6, 5, 10);
    // sixteen beds are slept in
    for (let i = 0; i < 6; i++) { I('bunkbed', 17.4 - i * 2.3, 20.4, 0); if (i !== 2) I('bunkbed', 17.4 - i * 2.3, 6.2, 0); } for (const x of [14, 9.4, 4.8]) I('locker', x + .4, 13.4, 90); I('table', 11.6, 12.2, 0); I('chair', 10.8, 11.3, 170); I('chair', 12.6, 13.2, 10); I('cup', 11.4, 12.2, 0, .78); I('lantern', 12.2, 12.3, 0, .78); I('crate', 16.8, 13, 24);
    // the mess
    I('counter', 11.8, -1.2, 90); I('fridge', 13.8, 2.6, E); I('fridge', 13.8, 3.6, E); I('shelf', 13.9, -5.4, E); for (const x of [4.8, 8.2]) { I('table', x, -4.6, 90); for (const s of [-1, 1]) for (const d of [-.7, .7]) I('chair', x + s * .95, -4.6 + d, s > 0 ? 90 : 270); } I('table', 6.2, 2.0, 0); I('teacart', 9.6, 1.8, 20); I('cup', 8.2, -4.3, 0, .78); for (let i = 0; i < 5; i++) I('teacrate', 3.4 + i * 1.45, 4.0, R.range(-6, 6)); for (let i = 0; i < 3; i++) I('teacrate', 4.0 + i * 1.45, 4.0, R.range(-6, 6), .72);
    // the commandant's office, and the door that is closed
    I('desk', -10.6, -4.4, 180); I('gchair', -10.6, -3.0, 0); I('ophone', VU.phone[0] + .45, VU.phone[1], 160, .80); I('bust', -13.4, 2.8, 225); I('bust', -3.2, -5.2, 45); p.sign('por_council', -8, 1.95, 3.58, S, 3.4, 1.59); p.sign('banner_rir', -13.96, 1.85, 1.6, W, .95, 2.5); I('sofa', -5.4, 2.6, 180); I('locker', -4, -5.4, N); I('rug', -9, -.8, 0, .025); p.sign('r4_wc', -13.99, 1.62, -4.3, W, .72, .39);
    // the inventory: every silo has a page
    for (const z of [-22.6, -20.0, -17.4]) for (let x = -19; x < -5; x += 2.1) if (Math.abs(x + 11) > .8 || z !== -15) I('shelf', x, z, N); for (let i = 0; i < 9; i++) I('ledger', -19.2 + i * .52, -7.2 + R.range(-.1, .1), R.range(-10, 10), .02 + (i % 3) * .12); I('desk', VU.clerk[0] - .2, VU.clerk[1] - .9, 0); I('ledgeropen', VU.clerk[0] - .3, VU.clerk[1] - .85, 180, .795); I('ledger', VU.clerk[0] + .55, VU.clerk[1] - .95, 200, .79); I('lantern', VU.clerk[0] - 1.0, VU.clerk[1] - 1.1, 0, .80); I('chair', VU.clerk[0] - .2, VU.clerk[1] + .1, 0); I('chair', VU.clerk[0] + 2.2, VU.clerk[1] + .5, 60); for (const x of [-5.2, -4.5, -3.8]) I('locker', x, -6.7, S); I('table', -16, -11.2, 0); for (let i = 0; i < 6; i++) I('ledger', -16.6 + (i % 3) * .5, -11.3 + (i > 2 ? .1 : 0), R.range(-20, 20), .78 + (i > 2 ? .12 : 0)); p.sign('r4_page', -8.6, 1.7, -6.22, S, .85, 1.1);
    I('shaftdoor', 0, VU.doorA, 0, 0, { tag: 'doorA', s: 1.1 }); I('shaftdoor', 0, VU.doorB, 0, 0, { tag: 'doorB' });
    // one: the way in that nobody planned
    I('launchtable', VU.one[0], VU.one[1], 0, .02); p.sign('r4_d1', VU.one[0] + 6.9, 7.8, VU.one[1], E, 1.9, 3.1); I('crate_l', 5.6, -19.1, 6); I('sandbags', 6.6, -16.5, 0);
    // paint, and a shortage of sevens
    for (const [x, z, a] of [[4, -30, 10], [5.2, -31, 60], [12.6, -29.6, 120], [9.2, -41.6, 200], [6.4, -33.6, 300]] as const) I('paintpots', x, z, a); I('trestle', 8.4, -32.8, 20); I('lidply', 11.6, -40.2, 40, 1.0, { pitch: 68, s: .62 }); I('table', 5, -41.6, 90); I('shelf', 13.6, -35, E); I('shelf', 13.6, -33, E); p.sign('r4_paint', 7, 1.75, -43.98, N, 1.5, 1.0); [7, 7, 1, 7].forEach((d, i) => p.sign('r4_d' + d, 3.6 + i * .7, 1.7 - i * .05, -28.02, S, .52, .85)); I('crate', 12.8, -42.8, 14); I('ammo', 3.6, -43, 0);
    // power
    I('dynamo', -13.2, -33, 90); I('dynamo', -13.2, -41, 90); I('breaker', -9.4, -28.3, S, 0); for (const [x, z] of [[-4, -43], [-4.8, -43.2], [-4.2, -42.2]]) I('fuelbarrel', x, z); I('fan', -6, -40, 140); I('locker', -3, -31, E); I('crate_l', -4, -29.6, 0);
    // the crossing, and three
    I('crate_l', 4.6, -51.4, 8); I('sandbags', 3.6, -58.6, 200); I('sandbags', -3.8, -52.2, 20); I('barrel', 5.6, -59.8); I('barrel', 5.0, -60.2); I('ammo', 5.4, -55.6, 90); p.sign('r4_exit', 0, 2.95, -61.0, S, 1.5, .52); I('launchtable', VU.three[0], VU.three[1], 0, .02); p.sign('r4_d3', VU.three[0] - 6.9, 7.8, VU.three[1], W, 1.9, 3.1);
    // six
    p.sign('r4_d6', VU.table[0], 8.6, VU.table[1] - 8.88, N, 2.6, 4.2); I('console', 4.6, -63.8, 210); I('ammo', -4.8, -64.2, 30); for (const [x, y, z] of [[0, 34, -70.4], [16.4, 34, -18], [-17, 34, -55]] as const) p.light(x, y - 3, z, [.34, .44, .66], 30);
  },
  zones: [{ name: 'under', x: -1, z: -24, w: 50, d: 116, cell: .25 }], scatter: [], splat: () => [0, 0, 0, 0],
};
