import type { MapDef } from '../world/maptypes';
import { smooth } from '../core/math';

/** One street on the east side of Detroit, on a Saturday in June. */
export const DT = { house: { x: -27, z: 0 }, bay: { x: -17.4, z: -6.2 }, door: { x: -32, z: -6.3 }, hoop: { x: 9.4, z: 26 }, porch: { x: 14.2, z: -20 }, car: { x: 6, z: -4 }, mail: { x: -8, z: 62 }, mower: { x: 17, z: -128 }, lou: { x: 14, z: -78 } };
export const detroit: MapDef = {
  id: 'detroit', name: 'Detroit, Michigan', size: 1536, n: 257, m: 1024, seed: 23, packs: ['detroit', 'cars', 'city', 'home', 'props', 'nature'],
  look: { sky: 'glory', turn: 58, exposure: .52, sunK: 1.25, ambK: 1.0, fog: .00016, fogFall: .010, fogTint: [1.0, 1.0, 1.02], contrast: 1.12, saturation: 1.10, gain: [1.05, 1.0, .93], dust: [.38, .40, .34, .12], shaft: .05, haze: .02, vignette: .26 },
  ground: { layers: ['scrub', 'dirt', 'concworn', 'gravelsand', 'dirt', 'dirt'], tints: ['#7f9a4c', '#8a8456', '#b3ada0', '#9d9480', '#8a7a58', '#8a7a58'] },
  roads: [
    { pts: [[0, 768], [0, 0], [0, -768]], w: 9.4, kind: 'asphalt', marks: 'dash', blend: 3 }, ...[-70, 92, -230, 240].map(z => ({ pts: [[-768, z], [0, z], [768, z]] as [number, number][], w: 9, kind: 'asphalt' as const, marks: 'none' as const, blend: 3 })),
    ...[-84, 84].map(x => ({ pts: [[x, 768], [x, -768]] as [number, number][], w: 8, kind: 'asphalt' as const, marks: 'none' as const, blend: 3 })), ...[-7.6, 7.6].map(x => ({ pts: [[x, 420], [x, 0], [x, -420]] as [number, number][], w: 1.9, kind: 'concrete' as const, marks: 'none' as const, blend: 1 })),
    { pts: [[-4, 0], [-18, 0]], w: 18, kind: 'concrete', marks: 'none', blend: 1 }, { pts: [[4, 26], [20, 26]], w: 4.4, kind: 'concrete', marks: 'none', blend: 1 },
  ],
  shape(s) { s.each(() => 0); s.noise(.12, 60, 2, (x, z) => Math.min(1, Math.max(0, (Math.abs(x) - 12) / 20)) * (z > -14 && z < 14 && x < 0 ? 0 : 1)); for (const [x, z, r] of [[-20, 64, 9], [18, -52, 8], [22, 58, 10], [-22, -112, 9]] as const) s.paint(0, x, z, r, .5); },
  splat: (_x, _z, _s, n1, n2) => [smooth(.55, .8, n1) * .45, 0, smooth(.8, .95, n2) * .3, 0],
  place(p) {
    const R = p.rng, T: [number, number, number][] = [[1, 1, 1], [.92, .86, .78], [.80, .86, .88], [.95, .92, .80], [.86, .78, .74], [.76, .82, .74]], C: [number, number, number][] = [[.62, .1, .08], [.12, .2, .4], [.86, .86, .84], [.2, .22, .24], [.55, .5, .4], [.16, .34, .22]], h = (x: number, z: number) => p.height(x, z); const kinds = ['dhouse_a', 'dhouse_b', 'dhouse_c']; let k = 0;
    const lot = (x: number, z: number, yaw: number, o: { tag?: string; m?: string } = {}) => { const s = yaw > 0 ? 1 : -1, m = o.m ?? kinds[k++ % 3]; p.put(m, x + s * R.range(0, 1.2), z, yaw, { tint: T[R.int(0, 5)], tag: o.tag }); if (R.chance(.35)) p.put('bush', x - s * 6.8, z + R.range(-5, 5), R.range(0, 360), { s: .8 }); };
    // both sides of the street; here and there a house is missing, and somebody mows the lawn anyway
    for (const z of [-20, 26, 42, 72]) lot(21, z, 90, z === -20 ? { tag: 'okafor', m: 'dhouse_b' } : {}); lot(21, 10, 90, { m: 'dhouse_a' }); lot(21, -36, 90); for (const z of [-34, 32, 48, 78]) lot(-21, z, -90); for (const z of [110, 126, 158, 174, 206, 222]) { lot(21, z, 90); if (z !== 158) lot(-21, z, -90); } for (const z of [-112, -128, -144, -176, -192, -208]) { if (z !== -112) lot(21, z, 90); if (z !== -128 && z !== -176) lot(-21, z, -90); }
    for (const s of [-1, 1]) for (const [x0, y] of [[63, -90], [105, 90], [148, -90], [190, 90]] as const) for (let z = -320; z <= 330; z += 16.5) { if ([-70, 92, -230, 240].some(c => Math.abs(c - z) < 12) || R.chance(.24)) continue; p.put(R.pick(kinds), s * x0, z, s * y, { tint: T[R.int(0, 5)] }); if (R.chance(.3)) p.put('maple', s * (x0 + 11), z + R.range(-6, 6), R.range(0, 360), { s: R.range(.9, 1.4) }); }
    // Engine 23
    const F = p.put('firehouse', DT.house.x, DT.house.z, -90, { tag: 'house', hp: 1e6 }); const at = (x: number, z: number) => p.local(F, x, z); { const [x, z] = at(0, -9.40); p.sign('sign_engine', x, F.y + 5.35, z, -90, 9.6, .92); const [a, b] = at(-6.3, 2.46); p.sign('sign_shelter', a, F.y + 3.1, b, -90, .9, .9); const [c, d] = at(7.4, -9.27); p.sign('flag_us', c, F.y + 3.6, d, -90, 1.9, 1.0); }
    { const [x, z] = at(-.7, -14.6); p.put('engine23', x, z, -90, { tag: 'engine', hp: 1e6 }); } for (const [m, x, z, y] of [['table', 5.6, -1.2, 0], ['chair', 4.6, -1.0, 90], ['chair', 6.6, -1.4, -90], ['chair', 5.8, .2, 180], ['fridge', 8.2, -4.2, 90], ['counter', 7.0, -6.6, 0], ['tv', 3.0, 2.2, 180], ['sofa', 5.4, 5.4, 180], ['locker', 8.3, .8, 90]] as [string, number, number, number][]) p.inside(F, m, x, z, y); p.put('bench', -17.2, 6.6, -90); p.put('dumpster', -30, 12.4, 0); p.put('hydrant', -6.1, -12, 0); p.put('siren', -11, 15.5, 90);
    // Lou's
    { const L = p.put('diner', 23, -84, 180, { tag: 'diner', hp: 1e6 }); const [x, z] = p.local(L, 0, -5.23); p.sign('sign_diner', x, L.y + 3.6, z, 180, 7.4, .84); } p.put('trafficlight', -6.4, -63.6, 90); p.put('trafficlight', 6.4, -76.4, -90); p.sign('card_detroit', -8.8, h(-9, 100) + 2.7, 100, -20, 2.6, .86); p.put('busstop', 9.6, -52, 90);
    // what a street leaves lying around on a Saturday
    p.put('hoop', DT.hoop.x + 2.4, DT.hoop.z + .2, 90); p.put('bike', 10.6, 31.4, 65, { tint: [1, 1, 1] }); p.put('bike', 11.8, 21.2, -20, { tint: [1, .5, .5] }); p.put('chair', 14.4, -21.4, 80); p.put('chair', 14.4, -18.4, 100); for (const [x, z, c] of [[6.0, -4, 0], [-6.0, 36, 1], [6.0, 48, 2], [-6.0, 82, 3], [6.0, 118, 5], [-6.0, -40, 4], [6.0, -34, 3], [-6.0, -96, 2], [6.0, -150, 1], [-6.0, -190, 0], [6.0, 180, 4], [-6.0, 200, 2]] as const) p.put(R.pick(['car_a', 'car_b', 'car_a', 'van']), x - Math.sign(x) * 2.3, z, x > 0 ? 180 : 0, { tint: C[c], tag: z === -4 ? 'wash' : undefined });
    for (const s of [-1, 1]) for (let z = -400; z < 400; z += 24) { if ([-70, 92, -230, 240].some(c => Math.abs(c - z) < 11) || s < 0 && Math.abs(z) < 17 || s > 0 && (Math.abs(z - 26) < 6 || Math.abs(z + 52) < 6) || R.chance(.15)) continue; p.put('maple', s * 10.6, z + R.range(-3, 3), R.range(0, 360), { s: R.range(.95, 1.4) }); } for (let z = 400; z > -400; z -= 32) p.put('powerpole', -9.8, z, 0);
    p.put('skyline', 70, -760, 0, { s: .8, y: -4 });
  },
  zones: [{ name: 'street', x: 0, z: 0, w: 60, d: 180 }], scatter: [{ m: 'bush', per: 5200, min: .4, s: [.5, .9] }],
};
