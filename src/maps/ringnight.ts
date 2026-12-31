import type { Look } from '../engine/gfx';
import type { MapDef, P2, Placed, PutOpts } from '../world/maptypes';
import { along, capital, CP } from './capital';

/** Three nights on the ring road, and the Monday after them, as General Qirro sees it: from the other side of C11. */
export const RN = {
  /** The line at exit five, measured along the road. */ five: { x: -930, bus: -908, gun: -868, table: [-914, 9.5] as P2 },
  /** The house with the exchange: second floor, over the bakery that has no flour. */ ex: { x: -272, z: 46, y: 3.3 },
  /** Where the bridge comes apart, the reel, and the box with the handle. */ cut: -496, plunger: { x: -424, z: 108.4 }, reel: { x: -452, z: 109 },
  /** Exit nine on Monday: tent, telephone, the pile. */ call: { x: 21.5, z: 62 }, post: { x: -30, z: 52 }, gun: { x: 3, z: -292 },
};
type T3 = [number, number, number];
type L5 = [string, number, number, number, PutOpts?][];
const EX = RN.ex, isEx = (o: Placed) => Math.abs(o.x - EX.x) < .1 && Math.abs(o.z - EX.z) < .1;
/** The base map, before the bridge was blown up, and with one flat full of telephones. */
function build(kind: 'five' | 'market' | 'bridge' | 'day') {
  return (p: Parameters<MapDef['place']>[0]) => {
    const q = Object.create(p) as typeof p, none = (m: string): Placed => ({ m, x: 0, y: 0, z: 0, q: [0, 0, 0, 1], s: 1 }), day = kind === 'day';
    q.put = (m, x, z, yaw, o) => !day && (m === 'highwayramp' || m === 'highwayfall') || !day && o?.tag === 'gate' || !day && (m === 'wreck_a' || m === 'wreck_b' || m === 'bus') && o?.y === CP.deck && x < -380 ? none(m) : p.put(!day && m === 'highwaycut' ? 'highway' : m, x, z, yaw, o);
    q.inside = (o, m, x, z, yaw, y, op) => isEx(o) ? none(m) : p.inside(o, m, x, z, yaw, y, op); capital.place(q);
    const h = (x: number, z: number) => p.height(x, z), J = (l: L5) => l.forEach(([m, x, z, y, o]) => p.put(m, x, z, y, o)), lan = (x: number, z: number, o: PutOpts = {}) => p.put('lantern', x, z, x * 7 % 360, o);
    // ---- the exchange: two bays of switchboard, relays that still click, a bed, and eleven cards on a string
    const B = p.items.find(o => o.m === 'flat4' && isEx(o))!, I = (m: string, x: number, z: number, yaw = 0, y = EX.y, o: PutOpts = {}) => p.inside(B, m, x, z, yaw, y, o);
    I('swbay', 3.0, 5.2); I('swbay', 5.5, 5.2); I('chair', 4.2, 3.9, 0); I('relay', 7.5, 2.4, 90); I('relay', 7.5, .8, 90); I('relay', 2.2, .1, 180); I('primus', 6.7, 3.6, 20, EX.y + .46, {}); I('crate', 6.7, 3.6, 8, EX.y, { s: .5 }); I('bed', 3.0, -4.3, 0); I('locker', 7.4, -2.4, 90); I('rug', 4.4, 2.6, 0); I('desk', 6.8, -4.9, 0); I('chair', 6.8, -3.9, 180); I('teaglass', 6.6, 4.9 - 1.2, 0, EX.y + .46);
    { const c = I('cardline', 4.25, 4.92, 0, EX.y + 2.28), a = Math.PI; p.sign('r11_cards', c.x - Math.sin(a) * .02, c.y - .10, c.z - Math.cos(a) * .02, 180, 2.45, .16); } p.sign('sign_exchange', EX.x, h(EX.x, EX.z) + 2.95, EX.z + 6.24, 180, 5.2, 1.04);
    for (const [x, z] of [[-6, -3], [-5, 3]] as P2[]) { I('crate', x, z, 14, .04); I('crate_l', x + 1.8, z + .3, 80, .04); } I('counter', 4.6, -1, 0, .04); I('shelf', 3, 5.2, 180, .04); I('bed', -4.6, 4, 90, EX.y); I('table', -4, -3, 0, EX.y); I('sofa', 4, 4.6, 180, 6.5); I('bed', -5, -3, 0, 6.5);
    if (!day) { I('lantern', 5.0, 4.3, 20, EX.y + .95); I('lantern', 6.7, -4.8, 60, EX.y + .84); I('lantern', 1.1, -2.6, 20, EX.y); I('lantern', -.8, 3.6, 20, .04); }
    if (kind === 'five') {
      const R = (l: [string, number, number, number, PutOpts?][]) => l.forEach(([m, x, off, y, o]) => { const c = along(x, off); p.put(m, c.x, c.z, c.yaw * 180 / Math.PI + y, o); });
      R([['sandbags', -935, 3.4, 0], ['sandbags', -935, .2, 0], ['sandbags', -934, -3, 6], ['hesco4', -927, 8, 0], ['jersey', -958, -1.5, 80], ['jersey', -961, 3, 100], ['hedgehog', -972, -6, 10], ['hedgehog', -975, -1, 40], ['hedgehog', -973, 4.6, 70], ['hedgehog', -988, 8, 20], ['ammo', -926, 5.4, 90], ['ammo', -925, -10.6, 90], ['crate_l', -922, 11.4, 20], ['crate', -920, 10.2, 60], ['cratetable', ...RN.five.table, 4], ['chair', -912.4, 9.4, 90], ['barrel', -917, -10.8, 0], ['fuelbarrel', -905, 12.2, 0], ['fuelbarrel', -904, 11.4, 0], ['camonet', -866, 8, 0], ['jersey', -890, -9, 90], ['jersey', -886, -11, 84], ['sandring', -876, -10.6, 0], ['tent', -845, 6.4, 0], ['generator', -852, -11, 0]]);
      for (const [x, off, dy] of [[-914.4, 9.5, .92], [-933.6, 1.8, .92], [-926.4, -10.5, .5], [-864.4, 9.6, 0], [-845, 5, 0], [-905, -8, 0], [-890, 11.6, 0]]) { const c = along(x, off); lan(c.x, c.z, { dy }); }
      for (const [x, z] of [[-986, 292], [-1004, 214], [-948, 288], [-900, 256], [-1048, 300], [-1052, 196], [-886, 132]] as P2[]) lan(x, z, { dy: .02 });
    } else if (kind === 'market') {
      for (const [x, z, dy] of [[-300, 124, 0], [-282, 88, 0], [-262, 72, 0], [-246, 112, 0], [-316, 104, 0], [-228, 96, 0], [-334, 88, 0], [-272, 54.4, 0], [-290, 60, 0], [-206, 108, 0], [CP.tea.x - 3.4, CP.tea.z - 7.4, 0], [-256, 146.6, 0], [-190, 62, 0], [-346, 120, 0]]) lan(x, z, { dy }); { const T = p.items.find(o => o.tag === 'tea')!; p.inside(T, 'lantern', -4.4, .0, 0, .82); p.inside(T, 'lantern', -5, -3.4, 0, .04); }
      /* eleven wires, and they all go to the same window */ J([['wirereel', -280, 74, 30], ['wirereel', -306, 118, 100], ['speaker', -262, 66, 20], ['ammo', -330, 120, 0], ['ammo', -258, 64, 90], ['ammo', -286, 57, 0], ['stall', -300, 92, 20], ['stall', -288, 107, 200], ['cart', -270, 90, 60]]);
    } else if (kind === 'bridge') {
      const D = { y: CP.deck }; J([['sandbags', -432, 95, 90, D], ['sandbags', -432, 104.5, 90, D], ['hesco4', -428, 90, 90, D], ['hesco4', -428, 110.4, 90, D], ['ammo', -425, 93, 0, D], ['ammo', -421, 107, 90, D], ['wirereel', RN.reel.x, RN.reel.z, 90, D], ['plunger', RN.plunger.x, RN.plunger.z, 90, D], ['jersey', -588, 96, 84, D], ['jersey', -592, 106, 96, D], ['hedgehog', -600, 100, 30, D], ['crate_l', -418, 92, 20, D], ['cratetable', -419, 104.6, 90, D], ['barrel', -415, 110, 0, D], ['bus', -396, 108, 82, { ...D, tint: [.7, .66, .5] }], ['camonet', -404, 94, 0, D]]);
      p.sign('r11_note', RN.plunger.x - .13, CP.deck + .2, RN.plunger.z, 90, .2, .2); for (const [x, z, y] of [[-431, 98.4, 0], [-420, 104.6, .94], [-452, 111.4, 0], [-476, 89.2, 0], [-500, 110.8, 0], [-524, 89.2, 0], [-548, 110.8, 0], [-572, 89.2, 0], [-404, 95, 0]]) lan(x, z, { y: CP.deck + y });
      for (const [x, z] of [[-398, 118], [-396, 84], [-640, 78], [-652, 126], [-690, 60], [-700, 150]] as P2[]) lan(x, z);
    } else {
      const C = RN.call, c = p.put('callbox', C.x, C.z, 90); p.sign('sign_call9', C.x - .084, c.y + 2.32, C.z, 90, .40, .20, { lit: true }); const G = RN.gun, g = p.put('gun6', G.x, G.z, 180); p.sign('r11_gun', G.x - .62, g.y + 1.22, G.z + .33, 180, .50, .24, { pitch: -15 } as object); J([['sandring', G.x, G.z + 4.4, 0], ['sandbags', G.x - 5, G.z + 2, 60], ['sandbags', G.x + 5, G.z + 2, -60], ['ammo', G.x + 5.4, G.z - 1, 90], ['crate', G.x - 5, G.z - 2, 20], ['camonet', G.x - 9, G.z - 6, 10]]);
      const P = RN.post; J([['cratetable', P.x, P.z, 0], ['chair', P.x, P.z + 1.2, 180], ['bench', P.x - 5, P.z + 2, 80], ['crate_l', P.x + 4, P.z - 2, 10], ['crate', P.x + 5.4, P.z - 1, 40], ['sandring', P.x + 1, P.z - 7, 0], ['camonet', P.x, P.z - 1, 0]]); lan(P.x + .4, P.z, { dy: .94 });
    }
  };
}
/** Clouds down to the rooftops: no moon, only what the city and the fires throw back at them. */
const NIGHT: Look = { sky: 'gray', turn: 40, adapt: .35, adaptMax: 1.5, exposure: .20, sunK: .30, ambK: 1.75, fog: .00200, fogFall: .012, fogMax: .97, fogTint: [.70, .82, 1.06], contrast: 1.18, saturation: .92, gain: [.86, .96, 1.18], dust: [.10, .12, .16, .14], wet: [.95, .34, 1], shaft: 0, haze: 0, vignette: .38 };
const packs = [...capital.packs, 'exchange'], V = (id: string, name: string, kind: Parameters<typeof build>[0], o: Partial<MapDef>): MapDef => ({ ...capital, id, name, base: 'capital', packs, place: build(kind), ...o });
const lit = (x: number, z: number, size: number, windows: number, floor?: number): MapDef['night'] => ({ x, z, size, k: 8, windows, glow: 5, floor });
/** Saturday. */ export const ring5 = V('ring5', 'Raqhrad, exit five', 'five', { look: NIGHT, night: lit(-930, 210, 420, .10) });
/** Sunday, very early. */ export const ringx = V('ringx', 'The market under the road', 'market', { look: { ...NIGHT, turn: 80 }, night: lit(-270, 92, 360, .14) });
/** Sunday night. The bridge is still whole here, so people have to be able to find their way across it. */ export const ringb = V('ringb', 'The Bridge of Unbroken Victory', 'bridge', { base: undefined, zones: capital.zones.slice(0, 3), look: { ...NIGHT, turn: 10 }, night: lit(-520, 100, 440, .10, CP.deck) });
/** Monday. */ export const ring9 = V('ring9', 'Exit nine', 'day', {});
void ([] as T3[]);
