import type { Look } from '../engine/gfx';
import type { MapDef, P2, Placed, PutOpts } from '../world/maptypes';
import { capital, CP } from './capital';

/**
 * The capital on November 22. There is no blackout: the city is saving its light for the victory. Sixty-seven megawatts leave the power
 * plant across the river, six of them arrive somewhere, and this map is about the others. X runs east, Z runs south.
 */
export type Wire = { id: string; pts: P2[]; /** Amperes, as the meter reads them. */ a: number; m: 'kab1' | 'kab4' | 'kab43' | 'kab49' };
export const BO = {
  office: { x: -284, z: 146 }, j1: { x: -262, z: 133.6 }, j2: { x: -221.2, z: 220 }, board: { x: -342, z: 221.6 }, screen: { x: -330, z: 190 }, j3: { x: -139, z: -82.5 },
  clinic: { x: -300, z: 256 }, homes: { x: -352, z: 254 }, bakery: { x: -238, z: 251 }, seller: { x: -116, z: 224.6 }, statue: { x: -199, z: -77 },
  /** The house that is not on the plan. Its front looks east. */ house: { x: -178, z: -146 }, door: { x: -174.14, z: -146 },
  /** Under the ring road, where it is dry, and warm along the cable. */ warm: { x0: -330, x1: -134, z: 104 },
};
/** Everything that hums. The first letter says whether it belongs to the way there: m is the main line, d is somewhere else. */
export const WIRES: Wire[] = [
  { id: 'm0', a: 4489, m: 'kab43', pts: [[-396, 131.4], [-262, 131.4]] },
  { id: 'm1', a: 4106, m: 'kab43', pts: [[-262, 131.4], [-219, 131.4], [-219, 221]] },
  { id: 'm2', a: 4094, m: 'kab43', pts: [[-219, 221], [-219, 222.4], [-336, 222.4], [-336, 104], [-250, 104]] },
  { id: 'm3', a: 4094, m: 'kab43', pts: [[-250, 104], [-131, 104], [-131, 20], [-136.6, -20], [-136.6, -84]] },
  { id: 'm4', a: 3184, m: 'kab43', pts: [[-136.6, -84], [-136.6, -139]] },
  { id: 'm5', a: 15466, m: 'kab49', pts: [[-136.6, -139], [-136.6, -150.7], [-170.4, -150.7]] },
  // ten more like it, from everywhere else
  { id: 'n1', a: 4094, m: 'kab43', pts: [[-108, -146], [-120, -146], [-136, -148]] }, { id: 'n2', a: 4094, m: 'kab43', pts: [[-147, -240], [-147, -156]] }, { id: 'n3', a: 4094, m: 'kab43', pts: [[-106, -152.4], [-134, -152.4]] },
  // where some of it goes instead
  { id: 'd0', a: 3, m: 'kab1', pts: [[-263, 132.4], [-277, 136], [-278.6, 142]] },
  { id: 'd1', a: 380, m: 'kab4', pts: [[-261, 134], [-268, 138], [-268.6, 172], [-300, 181], [-326, 184]] },
  { id: 'd2', a: 12, m: 'kab4', pts: [[-219, 221], [-200, 221.6], [-117.4, 221.6]] },
  { id: 'd3', a: 0, m: 'kab43', pts: [[-219, 223], [-219, 287]] },
  { id: 'd4', a: 910, m: 'kab4', pts: [[-138, -84], [-150, -83.6], [-196, -80.6]] },
  { id: 'd5', a: 0, m: 'kab43', pts: [[-135, -84], [-106, -83.6], [-97, -83.6]] },
  // from the board to whoever is allowed tonight
  { id: 's0', a: 8, m: 'kab1', pts: [[-341, 223], [-330, 224], [-312, 236.6], [-303, 247]] }, { id: 's1', a: 8, m: 'kab1', pts: [[-343, 223], [-350, 230], [-351, 246]] }, { id: 's2', a: 8, m: 'kab1', pts: [[-340, 223], [-300, 224], [-250, 236.8], [-241, 245]] },
];
/** Corners the way cables take them. */
export function bend(pts: P2[], r = 6): P2[] { const o: P2[] = [pts[0]]; for (let i = 1; i < pts.length - 1; i++) { const [a, b, c] = [pts[i - 1], pts[i], pts[i + 1]], u = Math.hypot(a[0] - b[0], a[1] - b[1]), v = Math.hypot(c[0] - b[0], c[1] - b[1]), k = Math.min(r, u * .48, v * .48); for (let j = 0; j <= 6; j++) { const t = j / 6, p: P2 = [b[0] + (a[0] - b[0]) / u * k, b[1] + (a[1] - b[1]) / u * k], q: P2 = [b[0] + (c[0] - b[0]) / v * k, b[1] + (c[1] - b[1]) / v * k]; o.push([p[0] * (1 - t) ** 2 + 2 * b[0] * t * (1 - t) + q[0] * t * t, p[1] * (1 - t) ** 2 + 2 * b[1] * t * (1 - t) + q[1] * t * t]); } } o.push(pts[pts.length - 1]); return o; }
/** Points along a wire, evenly spaced. */
export function steps(pts: P2[], d: number): P2[] { const c = bend(pts), S = [0]; for (let i = 1; i < c.length; i++) S.push(S[i - 1] + Math.hypot(c[i][0] - c[i - 1][0], c[i][1] - c[i - 1][1])); const L = S[S.length - 1], n = Math.max(1, Math.ceil(L / d)), o: P2[] = []; let j = 1; for (let i = 0; i <= n; i++) { const s = L * i / n; while (j < S.length - 1 && S[j] < s) j++; const t = (s - S[j - 1]) / (S[j] - S[j - 1] || 1); o.push([c[j - 1][0] + (c[j][0] - c[j - 1][0]) * t, c[j - 1][1] + (c[j][1] - c[j - 1][1]) * t]); } return o; }
const LINE = WIRES.flatMap(w => steps(w.pts, 3).map(p => [...p, w.m === 'kab49' ? 1.6 : w.m === 'kab1' ? .6 : 1.1] as [number, number, number]));
const onLine = (x: number, z: number, r: number) => LINE.some(l => Math.abs(l[0] - x) < r + l[2] && Math.abs(l[1] - z) < r + l[2] && Math.hypot(l[0] - x, l[1] - z) < r + l[2]);
const JUNK: Record<string, number> = { crate: .8, crate_l: 1.1, bags: .8, barrel: .5, stall: 1.6, cart: 1.2, tarp: 0, wreck_a: 2.2, wreck_b: 2.2, car_a: 2.2, car_b: 2.2, van: 2.6, bus: 4, dumpster: 1.4, rubble: 1.8, rubble_l: 3, palm_s: .6, generator: 1.4, fuelbarrel: .5, jersey: 1.6, kiosk: 1.8 };
/** In December the Fourteenth Division will dig in here. In November people only wait here. */
const ARMY = new Set(['hesco4', 'sandbags', 'sandring', 'jersey', 'hedgehog', 'twall']);
type L5 = [string, number, number, number, PutOpts?][];
function place(p: Parameters<MapDef['place']>[0]) {
  const q = Object.create(p) as typeof p, none = (m: string): Placed => ({ m, x: 0, y: 0, z: 0, q: [0, 0, 0, 1], s: 1 }), O = BO.office;
  const near = (x: number, z: number, c: { x: number; z: number }, r: number) => Math.hypot(x - c.x, z - c.z) < r;
  q.put = (m, x, z, yaw, o) => {
    if (m === 'highwayramp' || m === 'highwayfall' || o?.tag === 'gate' || (m === 'wreck_a' || m === 'wreck_b' || m === 'bus' || ARMY.has(m)) && o?.y === CP.deck) return none(m);
    if (ARMY.has(m) && x > -390 && x < -108 && z > 60 && z < 180) return none(m); if (m in JUNK && x > -400 && x < -80 && o?.y === undefined && onLine(x, z, JUNK[m])) return none(m);
    if (m === 'rubble' && near(x, z, BO.house, 22) || m === 'rubble_l' && near(x, z, BO.house, 26)) return none(m);
    /* every street lamp is in order. There is only nothing in it */ const oo = o?.tag === 'dark' ? { ...o, tag: 'street' } : o; return p.put(m === 'highwaycut' ? 'highway' : m, x, z, yaw, oo);
  };
  q.sign = (id, x, y, z, yaw, w, h, o) => near(x, z, O, 11) ? undefined as never : p.sign(id === 'screen_counter' ? 's9_screen' : id, x, y, z, yaw, w, h, o); capital.place(q);
  const h = (x: number, z: number) => p.height(x, z), J = (l: L5) => l.forEach(([m, x, z, y, o]) => p.put(m, x, z, y, o));
  // ---- the cables themselves
  for (const w of WIRES) { const c = steps(w.pts, w.m === 'kab49' ? 3.9 : 3.8); for (let i = 1; i < c.length; i++) { const [ax, az] = c[i - 1], [bx, bz] = c[i]; p.put(w.m, (ax + bx) / 2, (az + bz) / 2, Math.atan2(-(bx - ax), -(bz - az)) * 180 / Math.PI + (i % 2 ? 180 : 0), {}); } }
  // ---- customer service, in a shop that used to sell telephones
  const S = p.items.find(o => o.m === 'shops' && near(o.x, o.z, O, 1))!, I = (m: string, x: number, z: number, yaw = 0, y?: number, o: PutOpts = {}) => p.inside(S, m, x, z, yaw, y, o);
  p.sign('s9_office', O.x, h(O.x, O.z) + 3.35, O.z - 4.52, 0, 4.6, .72); I('counter', -.4, -1.6, 180); I('counter', 1.6, -1.6, 180); I('locker', 2.5, 3.6, 180); I('locker', 1.8, 3.6, 180); I('shelf', -2.0, 3.6, 180); I('bicycle', .5, 1.4, 90); I('gen9', .5, 1.4, 90); I('desk', -2.0, 1.2, 90); I('chair', -1.0, 1.2, -90); for (let i = 0; i < 4; i++) I('chair', -7.6 + i * 1.1, -.6, 0); I('bags', 6.4, 2, 20); I('crate', 7, .5, 60);
  J([['jbox9', BO.j1.x, BO.j1.z, 0], ['jbox9', BO.j2.x, BO.j2.z, 270], ['jbox9', BO.j3.x, BO.j3.z, 90]]);
  // ---- the substation: across the street from everybody who needs it
  J([['trafo9', -347.6, 211.6, 90], ['trafo9', -341.6, 211.6, 90], ['board9', BO.board.x, BO.board.z, 0]]); p.box('fence', -345, 211.4, 15, 10, 0, 4); p.sign('s9_danger', -345, 1.5, 206.3, 0, .9, .9); for (let i = 0; i < 4; i++) p.sign('s9_b' + i, BO.board.x - .66 + i * .44, .78, BO.board.z - .072, 0, .36, .132);
  { const k = p.put('shops', BO.bakery.x, BO.bakery.z, 0, { tint: [.90, .80, .66], tag: 'bakery' }); p.sign('sign_bakery', BO.bakery.x, k.y + 3.35, BO.bakery.z - 4.52, 0, 4.6, .72); p.inside(k, 'counter', 0, -1.4, 180); p.inside(k, 'shelf', -2, 3.6, 180); p.inside(k, 'shelf', 1, 3.6, 180); p.inside(k, 'crate', 2, 1.5, 20); }
  p.sign('sign_clinic9', BO.clinic.x, 4.4, BO.clinic.z - 7.06, 0, 3.6, 1.2);
  // ---- light, one minute, one dinar
  J([['bulb9', BO.seller.x, BO.seller.z, 20], ['chair', BO.seller.x - 1.4, BO.seller.z + .6, -70], ['chair', BO.seller.x + 1.3, BO.seller.z + 1.0, 60], ['bench', BO.seller.x - 4, BO.seller.z + 1.6, 0], ['crate', BO.seller.x + 2.4, BO.seller.z - .4, 30]]); p.sign('s9_minute', BO.seller.x + 2.4, .95, BO.seller.z - .92, 30, .8, .55);
  // ---- under the road: bedrolls and kettles on both sides of the line
  for (let x = BO.warm.x0 + 8; x < BO.warm.x1 - 6; x += 2.3) { const i = Math.round((x + 400) / 2.3), s = i % 2 ? 1 : -1, z = 104 + s * (1.62 + (i % 3) * .12); if (i % 11 === 5) { p.put('primus', x, z, i * 40, {}); p.put('kettle', x + .5, 104 - s * .1, 40, { y: .33 }); continue; } if (i % 7 === 3) { p.put(i % 2 ? 'bags' : 'crate', x, z + s * .5, i * 33, {}); continue; } p.put('mat9', x, z, 90 + (i % 5 - 2) * 4, {}); }
  // ---- somebody made of gold, and somebody's idea of what he needs
  p.put('statue', BO.statue.x, BO.statue.z, 270, { s: .30 }); J([['heat9', BO.statue.x + 2.8, BO.statue.z + 1.4, 292], ['heat9', BO.statue.x + 2.8, BO.statue.z - 1.4, 248], ['bench', BO.statue.x + 5.4, BO.statue.z + .5, 90]]);
  // ---- it stops here: a cut, and a tag
  p.sign('s9_moved', -97.4, .5, -84.3, 0, .34, .22); J([['crate', -96, -83, 40]]);
  // ---- the house that is not on the plan
  const H = p.put('qhouse9', BO.house.x, BO.house.z, 270); p.sign('s9_q', H.x + 3.83, 2.72, H.z, 270, .62, .40); p.sign('s9_notplan', H.x + 5.03, 1.75, H.z + 3.6, 270, 1.3, .8); p.box('fence', -160, -146, 44, 34, 0, 4, { gap: (_: number, x: number, z: number) => x > -146 || Math.abs(x + 147) < 3 || x < -181 && z > -141 });
  // ---- lamps along every street, for the one minute in which they are needed
  { const own: P2[] = [[-206, 166], [-268, 236.6], [-302, 236.6], [-121.6, 34], [-176, -97.8]], row = (a: P2, b: P2, yaw: number) => { const n = Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 29); for (let i = 0; i <= n; i++) { const x = a[0] + (b[0] - a[0]) * i / n, z = a[1] + (b[1] - a[1]) * i / n; if (!onLine(x, z, .5) && !own.some(q => Math.hypot(q[0] - x, q[1] - z) < 13)) p.put('lamp', x, z, yaw, { tag: 'street' }); } };
    row([-388, 137.4], [-112, 137.4], 0); row([-384, 70], [-112, 70], 180); row([-380, 216.2], [-112, 216.2], 180); row([-394, 243], [-112, 243], 0); row([-203.4, 176], [-203.4, 312], 90); row([-322.6, 150], [-322.6, 320], 90); row([-94, -190], [-94, 60], -90); row([-203.4, -190], [-203.4, 50], 90); row([-384, -99.6], [-108, -99.6], 180); row([-130, -160], [-130, -112], -90); }
  /* the lamps that help wardens to see who has one */ J([['lampbox9', -205.0, 160, 90], ['lampbox9', -262, 218.4, 0], ['lampbox9', -296, 218.4, 0], ['lampbox9', -128.6, 40, 90], ['lampbox9', -168, -99.2, 180], ['lamp', -206, 166, 90, { tag: 'street' }], ['lamp', -268, 236.6, 180, { tag: 'street' }], ['lamp', -302, 236.6, 180, { tag: 'street' }], ['lamp', -121.6, 34, 90, { tag: 'street' }], ['lamp', -176, -97.8, 180, { tag: 'street' }]]);
}
/** Low clouds and no city underneath to light them. */
const NIGHT: Look = { sky: 'gray', turn: 40, adapt: .35, adaptMax: 1.5, exposure: .22, sunK: .30, ambK: 1.22, fog: .00190, fogFall: .012, fogMax: .97, fogTint: [.66, .80, 1.08], contrast: 1.18, saturation: .92, gain: [.84, .95, 1.2], dust: [.10, .12, .16, .14], wet: [.95, .40, 1], shaft: 0, haze: 0, vignette: .38 };
export const blackout: MapDef = { ...capital, id: 'blackout', name: 'Raqhrad, saving light', base: 'capital', packs: [...capital.packs, 'exchange', 'strom9', 'mail'], place, look: NIGHT, night: { x: -230, z: 60, size: 620, k: 8, windows: .8, glow: 5, dim: true } };
