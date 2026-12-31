import type { Look } from '../engine/gfx';
import type { MapDef, P2, Placed, PutOpts } from '../world/maptypes';
import { capital, CP } from './capital';

/**
 * The capital on Thursday, November 28, seen from a truck that carries a nine-metre Leader. He comes down Glorious Avenue, has to get under
 * the ring road, turns west and ends at the Old Bridge, which nobody has ever mentioned, because he didn't build it. X runs east, Z runs south.
 */
type T3 = [number, number, number];
/** Something that hangs across the street. `y` is how high its lowest part is; `yaw` 0 crosses the avenue, 90 crosses the road to the river. */
export interface Low { m: 'garland9' | 'cable9' | 'washing9'; x: number; z: number; yaw: number; y: number }
export const OB = {
  start: { x: 7, z: -330 }, plinth: { x: 26, z: -330 }, crowd: { x: -9, z: -196 }, /** Under the ring road, and as low as it gets. */ under: { x: 0, z0: 85.6, z1: 114.4, y: 6.0 },
  corner: { x: 0, z: 230 }, pose: { x: -206, z: 231 }, last: { x: -318, z: 230 }, shore: { x: -384, z: 230 },
  /** The broken bridge: where its deck ends on this side and on the other. */ gap: { e: -430, w: -438 }, deck: .12, z: 230,
  low: [
    { m: 'garland9', x: 0, z: -262, yaw: 0, y: 6.7 }, { m: 'cable9', x: 0, z: -98, yaw: 0, y: 6.7 }, { m: 'cable9', x: 0, z: -58, yaw: 0, y: 6.7 }, { m: 'garland9', x: 0, z: 34, yaw: 0, y: 6.7 },
    { m: 'washing9', x: -52, z: 230, yaw: 90, y: 5.9 }, { m: 'cable9', x: -112, z: 230, yaw: 90, y: 6.7 }, { m: 'washing9', x: -258, z: 230, yaw: 90, y: 5.9 }, { m: 'cable9', x: -290, z: 230, yaw: 90, y: 6.7 },
  ] as Low[],
};
const DECK: [number, 'highway' | 'highwaycut', number][] = [[-375, 'highway', 90], [-399, 'highway', 90], [OB.gap.e + 7, 'highwaycut', 270], [OB.gap.w - 7, 'highwaycut', 90], [OB.gap.w - 31, 'highway', 90], [OB.gap.w - 55, 'highway', 90], [OB.gap.w - 79, 'highway', 90], [OB.gap.w - 103, 'highway', 90]];

function place(p: Parameters<typeof capital.place>[0]) {
  const q = Object.create(p) as typeof p, none = (m: string, x: number, z: number): Placed => ({ m, x, y: 0, z, yaw: 0 } as unknown as Placed), J = (l: [string, number, number, number, PutOpts?][]) => l.forEach(([m, x, z, y, o]) => p.put(m, x, z, y, o));
  // nobody has got ready for a visit at exit nine yet, the street to the river is still a street, and the quay has an opening where the bridge begins
  q.put = (m: string, x: number, z: number, yaw = 0, o?: PutOpts) => {
    if (m === 'statue' && z === OB.plinth.z) return p.put('plinth9', x, z, yaw);
    if (Math.abs(x) < 19 && z > -90 && z < 175 && Math.abs(z - 100) > 12 && !['curb', 'fancylamp', 'palm', 'speaker', 'kiosk', 'bench', 'dumpster', 'busstop'].includes(m)) return none(m, x, z);
    if (Math.abs(z - 230) < 6 && x < 20 && x > -384 && !['curb'].includes(m) || m === 'bus' && x === 14 || /^(wreck|car|van|bus)/.test(m) && Math.abs(x) < 9 && z < 0) return none(m, x, z);
    if (m === 'rampart' && Math.abs(z - 230) < 16 || Math.abs(z - 230) < 24 && x < -384 && x > -640) return none(m, x, z);
    if (!CP || /^highway(cut|ramp|fall)$/.test(m)) return m === 'highwaycut' ? p.put('highway', x, z, 90, o) : none(m, x, z); if (o?.tag === 'gate' || (m === 'wreck_a' || m === 'wreck_b' || m === 'bus') && o?.y === CP.deck) return none(m, x, z);
    return p.put(m, x, z, yaw, o);
  };
  capital.place(q);
  p.sign('s10_plinth', 22.58, 2.9, OB.plinth.z, 90, 2.6, 1.24);
  // ---- whatever hangs over a street hangs on two poles. The mission hangs it
  for (const l of OB.low) { const w = l.m === 'washing9' ? 9 : 12, s = l.yaw ? 0 : 1; for (const k of [-1, 1]) p.put('pole9', l.x + k * w * s, l.z + k * w * (1 - s), l.yaw); }
  for (const s of [-1, 1]) p.sign('s10_height', s * 13.2, 5.0, OB.under.z0 + (s > 0 ? -.35 : -.35), 0, 1.8, 1.3);
  // ---- the old bridge
  for (const [x, m, yaw] of DECK) p.put(m, x, OB.z, yaw, { y: OB.deck, tag: 'oldbridge' });
  J([['bigsign', -352, 246, 270, { s: .7 }]]); p.sign('s10_old', -351.86, 3.7, 246, 270, 6.2, 2.62);
  // ---- on the other side: everything that people carried this far
  const W = OB.gap.w, R = p.rng, D = OB.deck, tint = (): T3 => R.pick([[.8, .3, .25], [.35, .5, .45], [.75, .68, .5], [.35, .4, .55], [.85, .8, .7]]) as T3;
  J([['cart', W - 22, 222, 80, { y: D }], ['cart', W - 34, 238, 100, { y: D }], ['car_b', W - 46, 224, 84, { y: D, tint: [.86, .84, .78] }], ['van', W - 56, 236, 96, { y: D, tint: [.40, .52, .44] }], ['bus', W - 76, 226, 88, { y: D, tint: [.8, .72, .5] }], ['bags', W - 14, 220.5, 20, { y: D }], ['bags', W - 16, 239, 110, { y: D }], ['bags', W - 27, 241, 60, { y: D }], ['crate', W - 24, 240.4, 15, { y: D }], ['sofa', W - 38, 220.6, 0, { y: D }], ['bicycle', W - 12, 241, 200, { y: D }], ['burnbarrel', W - 19, 232.5, 0, { y: D }]]);
  for (let i = 0; i < 5; i++) p.put('tarp', W - 30 - i * 9, i % 2 ? 219.6 : 240.8, i % 2 ? 180 : 0, { y: D, tint: tint() });
  // ---- corners of the road to the river: cover for people who have been waiting for a missile
  J([['bus', -9, 196, 62, { tag: 'block', tint: [.86, .82, .7] }], ['jersey', 7, 204, 8], ['jersey', 11, 212, 60], ['wreck_a', 14, 224, 20], ['jersey', -15, 214, 30], ['sandbags', -20, 224, 90], ['jersey', -22, 236, 90], ['wreck_b', 13, 243, 100], ['crate_l', -4, 246, 14], ['jersey', 2, 250, 0], ['dumpster', -17, 252, 40]] as [string, number, number, number, PutOpts?][]);
  J([['jersey', 6, 150, 4], ['jersey', -6, 152, -6], ['sandbags', 10, 164, 0], ['dumpster', -11, 168, 80], ['wreck_a', 11, 178, 160], ['jersey', -3, 176, 0], ['kiosk', -16, 186, 60]]);
  J([['jersey', -300, 224.5, 90], ['sandbags', -308, 234.8, 90], ['jersey', -315, 225.2, 90], ['crate_l', -306, 224.2, 10], ['wreck_b', -320, 224.4, 95], ['wreck_b', -326, 236, 70], ['jersey', -334, 223.6, 84], ['sandbags', -340, 237.4, 90], ['jersey', -341, 241, 96], ['crate_l', -345, 219, 20], ['dumpster', -312, 240, 100], ['wreck_a', -351, 221.6, 24]]);
  J([['car_a', -36, 224.6, 88, { tint: [.92, .9, .86] }], ['car_b', -92, 235.6, 94, { tint: [.10, .22, .42] }], ['van', -140, 224.4, 92, { tint: [.72, .62, .44] }], ['car_a', -170, 235.4, 86, { tint: [.45, .08, .06] }], ['bags', -76, 238, 20], ['bench', -150, 239, 0], ['palm', -190, 243, 40], ['palm', -226, 243, 140], ['palm', -190, 217, 10], ['palm', -226, 217, 90], ['kiosk', -232, 240, 200]]);
}
/** A clear, cold afternoon, and gold everywhere. */
const LOOK: Look = { sky: 'golden', turn: 160, exposure: .52, sunK: 1.55, ambK: .86, fog: .00075, fogFall: .008, fogTint: [1.08, .95, .82], contrast: 1.2, saturation: 1.16, gain: [1.05, .99, .94], dust: [.50, .40, .30, .06], shaft: .06, haze: .3, vignette: .32 };
export const oldbridge: MapDef = { ...capital, id: 'oldbridge', name: 'Raqhrad, the old bridge', base: 'capital', packs: [...capital.packs, 'scud', 'leader10', 'mail', 'dunes'], place, look: LOOK };
