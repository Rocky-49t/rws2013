/** Numbers for everything that shoots, drives or explodes. */
export type Team = 'us' | 'sad' | 'rir' | 'civ';
export const sideOf = (t: Team) => t === 'rir' ? 1 : t === 'civ' ? 2 : 0;
export const hostile = (a: Team, b: Team) => { const x = sideOf(a), y = sideOf(b); return x !== y && x !== 2 && y !== 2; };
export type FireMode = 'auto' | 'burst' | 'semi';
export interface GunDef {
  id: string; name: string; cls: 'rifle' | 'mg' | 'dmr' | 'pistol' | 'launcher'; model: string; modes: FireMode[]; rpm: number; dmg: number; vel: number; mag: number; spare: number; /** Seconds for a partial and an empty reload. */ rl: [number, number]; ads: number; zoom: number; scope?: boolean;
  /** Degrees: hip spread, aimed spread, upward kick, sideways kick. */ hip: number; aim: number; up: number; side: number; /** Horizontal drift per shot in a long burst; the learnable part of recoil. */ drift: number[]; kick: number; weight: number; pen: number; range: number; tracer: number; snd: string; move: number; ico: string;
}
const g = (o: Partial<GunDef> & Pick<GunDef, 'id' | 'name' | 'cls' | 'rpm' | 'dmg' | 'vel' | 'mag' | 'spare' | 'rl'>): GunDef => ({ model: o.id, modes: ['auto', 'semi'], ads: .24, zoom: .74, hip: 2.4, aim: .05, up: .42, side: .14, drift: [0, .1, .2, .1, -.1, -.3, -.3, -.1, .2, .4, .3, 0], kick: 1, weight: 1, pen: .3, range: 160, tracer: 4, snd: 'rifle', move: 1, ico: o.cls, ...o });
export const GUNS: Record<string, GunDef> = {
  m4a1: g({ id: 'm4a1', name: 'M4A1', cls: 'rifle', rpm: 780, dmg: 30, vel: 880, mag: 30, spare: 210, rl: [2.0, 2.6], up: .40, side: .13, snd: 'm4', zoom: .62 }),
  m249: g({ id: 'm249', name: 'M249', cls: 'mg', modes: ['auto'], rpm: 750, dmg: 29, vel: 900, mag: 200, spare: 400, rl: [4.6, 5.4], ads: .42, zoom: .66, hip: 3.6, aim: .10, up: .34, side: .22, weight: 1.9, move: .88, range: 260, tracer: 3, snd: 'm249', kick: 1.1 }),
  m9: g({ id: 'm9', name: 'M9', cls: 'pistol', modes: ['semi'], rpm: 420, dmg: 24, vel: 380, mag: 15, spare: 45, rl: [1.4, 1.8], ads: .16, zoom: .84, hip: 2, aim: .16, up: .9, side: .3, weight: .5, range: 40, tracer: 0, snd: 'pistol', pen: .12 }),
  rq47: g({ id: 'rq47', name: 'RQ-47', cls: 'rifle', rpm: 620, dmg: 34, vel: 715, mag: 30, spare: 180, rl: [2.2, 2.9], zoom: .68, up: .56, side: .20, snd: 'ak', kick: 1.25, drift: [0, .2, .3, .4, .4, .2, 0, -.2, -.4, -.3, 0, .2], aim: .08, pen: .4 }),
  raqqat: g({ id: 'raqqat', name: 'Raqqat', cls: 'rifle', rpm: 720, dmg: 27, vel: 640, mag: 30, spare: 180, rl: [2.0, 2.6], ads: .2, zoom: .72, hip: 2.0, up: .44, side: .22, snd: 'carbine', weight: .8, range: 110, aim: .1 }),
  longrucky: g({ id: 'longrucky', name: 'Long Rucky', cls: 'dmr', modes: ['semi'], rpm: 210, dmg: 74, vel: 830, mag: 10, spare: 50, rl: [2.5, 3.1], ads: .36, zoom: .26, scope: true, hip: 4, aim: .015, up: 1.5, side: .4, weight: 1.3, range: 420, tracer: 0, snd: 'dmr', pen: .7, kick: 1.7 }),
  qirq: g({ id: 'qirq', name: 'Qirq', cls: 'mg', modes: ['auto'], rpm: 660, dmg: 37, vel: 825, mag: 100, spare: 300, rl: [4.8, 5.8], ads: .46, zoom: .70, hip: 4, aim: .12, up: .44, side: .30, weight: 2.1, move: .85, range: 280, tracer: 2, snd: 'pkm', pen: .5, kick: 1.3 }),
  supreme: g({ id: 'supreme', name: 'Supreme Pistol', cls: 'pistol', modes: ['semi'], rpm: 300, dmg: 46, vel: 420, mag: 8, spare: 32, rl: [1.5, 2.0], ads: .18, zoom: .84, hip: 2, aim: .14, up: 1.9, side: .6, weight: .6, range: 45, tracer: 1, snd: 'supreme', pen: .2, kick: 1.9 }),
  at4: g({ id: 'at4', name: 'AT4', cls: 'launcher', modes: ['semi'], rpm: 30, dmg: 620, vel: 285, mag: 1, spare: 2, rl: [4.2, 4.2], ads: .4, zoom: .72, hip: 3, aim: .08, up: 3, side: .5, weight: 1.8, move: .86, range: 280, tracer: 0, snd: 'launcher', kick: 3, pen: 420 }),
  fist: g({ id: 'fist', name: "Rucky's Fist", cls: 'launcher', modes: ['semi'], rpm: 30, dmg: 520, vel: 165, mag: 1, spare: 3, rl: [3.6, 3.6], ads: .36, zoom: .72, hip: 3, aim: .3, up: 3, side: .8, weight: 1.6, move: .88, range: 240, tracer: 0, snd: 'launcher', kick: 3, pen: 340 }),
};
export interface NadeDef { id: string; name: string; model: string; kind: 'frag' | 'smoke'; fuse: number; dmg: number; r: number }
export const NADES: Record<string, NadeDef> = { m67: { id: 'm67', name: 'M67', model: 'm67', kind: 'frag', fuse: 3.6, dmg: 150, r: 9 }, rgren: { id: 'rgren', name: 'Little Fist', model: 'rgren', kind: 'frag', fuse: 3.8, dmg: 135, r: 8 }, smoke: { id: 'smoke', name: 'Smoke', model: 'smoke', kind: 'smoke', fuse: 1.6, dmg: 0, r: 7 } };

export type ShotKind = 'bullet' | 'cannon' | 'ap' | 'he' | 'rocket' | 'missile' | 'shell' | 'bomb';
/** A weapon fixed to a vehicle. */
export interface MountDef { id: string; name: string; kind: ShotKind; rpm: number; vel: number; dmg: number; pen: number; r: number; mag: number; rl: number; spread: number; snd: string; sock: string; node: 'gun' | 'mg' | 'turret'; tracer?: number; own?: boolean }
const M = (id: string, name: string, kind: ShotKind, o: Partial<MountDef>): MountDef => ({ id, name, kind, rpm: 600, vel: 800, dmg: 30, pen: 1, r: 0, mag: 400, rl: 6, spread: .12, snd: 'm249', sock: 'muzzle', node: 'gun', tracer: 3, ...o });
export const MOUNTS: Record<string, MountDef> = {
  g120: M('g120', '120 mm sabot', 'ap', { rpm: 60, vel: 1500, dmg: 900, pen: 720, r: 2.2, mag: 1, rl: 5.2, spread: .02, snd: 'tank', tracer: 1 }), g120he: M('g120he', '120 mm HEAT', 'he', { rpm: 60, vel: 1050, dmg: 620, pen: 420, r: 9, mag: 1, rl: 5.2, spread: .03, snd: 'tank', tracer: 1 }),
  g125: M('g125', '125 mm sabot', 'ap', { rpm: 60, vel: 1350, dmg: 640, pen: 470, r: 2, mag: 1, rl: 7.2, spread: .05, snd: 'tank2', tracer: 1 }), g125he: M('g125he', '125 mm HE', 'he', { rpm: 60, vel: 850, dmg: 520, pen: 160, r: 9.5, mag: 1, rl: 7.2, spread: .06, snd: 'tank2', tracer: 1 }), g100: M('g100', '100 mm', 'ap', { rpm: 60, vel: 1050, dmg: 420, pen: 260, r: 2.4, mag: 1, rl: 8.4, spread: .09, snd: 'tank2', tracer: 1 }), g100he: M('g100he', '100 mm HE', 'he', { rpm: 60, vel: 780, dmg: 430, pen: 90, r: 8, mag: 1, rl: 8.4, spread: .1, snd: 'tank2', tracer: 1 }),
  c25: M('c25', '25 mm', 'cannon', { rpm: 200, vel: 1100, dmg: 62, pen: 75, r: 1.4, mag: 70, rl: 5, spread: .08, snd: 'c25', tracer: 1 }), c30: M('c30', '30 mm', 'cannon', { rpm: 240, vel: 960, dmg: 64, pen: 62, r: 1.6, mag: 60, rl: 6, spread: .12, snd: 'c25', tracer: 1 }), aa23: M('aa23', 'Twin 23 mm', 'cannon', { rpm: 700, vel: 970, dmg: 34, pen: 30, r: 1.0, mag: 160, rl: 8, spread: .35, snd: 'aa', tracer: 1 }),
  coax: M('coax', 'Coaxial', 'bullet', { rpm: 700, dmg: 38, vel: 840, sock: 'coax', snd: 'm249', mag: 800, spread: .14 }), coaxr: M('coaxr', 'Coaxial', 'bullet', { rpm: 650, dmg: 36, vel: 820, sock: 'coax', snd: 'pkm', mag: 600, spread: .18 }),
  m2: M('m2', '.50 cal', 'bullet', { rpm: 520, dmg: 78, vel: 890, pen: 18, sock: 'mgmuzzle', node: 'mg', snd: 'm2', mag: 100, rl: 5.5, spread: .16, tracer: 2 }), dshk: M('dshk', '12.7 mm', 'bullet', { rpm: 480, dmg: 72, vel: 850, pen: 16, sock: 'mgmuzzle', node: 'mg', snd: 'm2', mag: 80, rl: 6, spread: .24, tracer: 2 }),
  tow: M('tow', 'TOW', 'missile', { rpm: 30, vel: 260, dmg: 780, pen: 800, r: 4, mag: 2, rl: 14, spread: 0, sock: 'missile', node: 'turret', snd: 'launcher' }), konk: M('konk', 'Guided missile', 'missile', { rpm: 30, vel: 200, dmg: 520, pen: 520, r: 4, mag: 1, rl: 18, spread: .1, sock: 'missile', node: 'turret', snd: 'launcher' }),
};
export interface VehDef {
  id: string; name: string; model: string; team: Team; type: 'tank' | 'ifv' | 'car' | 'truck' | 'aa'; tracked: boolean; hp: number; /** Millimetres of effective armour: front, side, rear, top. */ armor: [number, number, number, number]; speed: number; rev: number; acc: number; turn: number; mass: number; tslew: number; pitch: [number, number]; main: string[]; sec: string[]; crew: number; seats: number; snd: string; wheelR: number;
}
const V = (o: Partial<VehDef> & Pick<VehDef, 'id' | 'name' | 'team' | 'type' | 'hp' | 'armor'>): VehDef => ({ model: o.id, tracked: true, speed: 17, rev: 7, acc: 3.4, turn: .72, mass: 50, tslew: .62, pitch: [-10, 20], main: [], sec: [], crew: 4, seats: 0, snd: 'tank', wheelR: .36, ...o });
export const VEHS: Record<string, VehDef> = {
  m1a2: V({ id: 'm1a2', name: 'M1A2 Abrams', team: 'us', type: 'tank', hp: 1000, armor: [680, 260, 90, 60], speed: 18.5, acc: 4, tslew: .75, main: ['g120', 'g120he'], sec: ['coax'], snd: 'turbine', mass: 62 }),
  bradley: V({ id: 'bradley', name: 'M2A3 Bradley', team: 'us', type: 'ifv', hp: 520, armor: [90, 45, 30, 25], speed: 18, acc: 4.4, turn: .95, tslew: 1.0, main: ['c25', 'tow'], sec: ['coax'], crew: 3, seats: 6, pitch: [-9, 50], snd: 'diesel', mass: 30 }),
  rucky1: V({ id: 'rucky1', name: 'Rucky-1', team: 'rir', type: 'tank', hp: 820, armor: [430, 150, 60, 40], speed: 16, tslew: .5, pitch: [-6, 14], main: ['g125', 'g125he'], sec: ['coaxr'], crew: 3, snd: 'diesel', mass: 44 }),
  supremetank: V({ id: 'supremetank', name: 'Rucky-2 Supreme', team: 'rir', type: 'tank', hp: 700, armor: [330, 110, 50, 30], speed: 17, tslew: .55, pitch: [-6, 14], main: ['g125', 'g125he'], sec: ['coaxr'], crew: 3, snd: 'diesel', mass: 44 }),
  qarraq: V({ id: 'qarraq', name: 'Qarraq-62', team: 'rir', type: 'tank', hp: 560, armor: [230, 90, 45, 30], speed: 13.5, acc: 2.6, tslew: .34, pitch: [-5, 16], main: ['g100', 'g100he'], sec: ['coaxr'], snd: 'diesel', mass: 38 }),
  raqqan: V({ id: 'raqqan', name: 'Raqqan', team: 'rir', type: 'ifv', hp: 380, armor: [60, 30, 18, 15], speed: 18, acc: 4.4, turn: .95, tslew: .8, main: ['c30', 'konk'], sec: ['coaxr'], crew: 3, seats: 6, pitch: [-5, 60], snd: 'diesel', mass: 15 }),
  borkle: V({ id: 'borkle', name: 'Borkle', team: 'rir', type: 'aa', hp: 330, armor: [40, 25, 15, 12], speed: 15, turn: .9, tslew: 1.1, main: ['aa23'], sec: [], crew: 3, pitch: [-4, 80], snd: 'diesel', mass: 16 }),
  humvee: V({ id: 'humvee', name: 'Humvee', team: 'us', type: 'car', tracked: false, hp: 260, armor: [14, 11, 8, 6], speed: 26, rev: 8, acc: 5.5, turn: .62, tslew: 1.7, main: ['m2'], pitch: [-18, 40], crew: 2, seats: 2, snd: 'car', wheelR: .46, mass: 4 }),
  fahd: V({ id: 'fahd', name: 'Al-Fahd', team: 'sad', type: 'car', tracked: false, hp: 620, armor: [26, 18, 14, 12], speed: 22, rev: 7, acc: 3.6, turn: .52, tslew: 1.5, main: ['m2'], pitch: [-14, 50], crew: 2, seats: 10, snd: 'diesel', wheelR: .54, mass: 18 }),
  qirriq: V({ id: 'qirriq', name: 'Qirriq', team: 'rir', type: 'car', tracked: false, hp: 170, armor: [6, 5, 5, 4], speed: 28, rev: 8, acc: 6.5, turn: .66, tslew: 1.9, main: ['dshk'], pitch: [-14, 50], crew: 2, seats: 0, snd: 'car', wheelR: .38, mass: 2.4 }),
  pickup: V({ id: 'pickup', name: 'Pickup', team: 'civ', type: 'car', tracked: false, hp: 150, armor: [5, 4, 4, 3], speed: 29, rev: 8, acc: 6.5, turn: .66, main: [], crew: 1, seats: 1, snd: 'car', wheelR: .38, mass: 2 }),
  sedan: V({ id: 'sedan', name: 'Car', team: 'civ', type: 'car', tracked: false, hp: 120, armor: [4, 3, 3, 3], speed: 31, rev: 8, acc: 7, turn: .7, main: [], crew: 1, seats: 1, snd: 'car', wheelR: .33, mass: 1.5 }),
  bus: V({ id: 'bus', name: 'Bus', team: 'civ', type: 'truck', tracked: false, hp: 900, armor: [6, 5, 5, 4], speed: 17, rev: 5, acc: 2.6, turn: .42, main: [], crew: 1, seats: 12, snd: 'truck', wheelR: .5, mass: 12 }),
  ambulance: V({ id: 'ambulance', name: 'Ambulance', team: 'civ', type: 'car', tracked: false, hp: 420, armor: [6, 5, 5, 4], speed: 24, rev: 7, acc: 4.6, turn: .6, main: [], crew: 1, seats: 6, snd: 'car', wheelR: .4, mass: 4 }),
  rtruck: V({ id: 'rtruck', name: 'Army truck', team: 'rir', type: 'truck', tracked: false, hp: 230, armor: [7, 5, 5, 4], speed: 21, rev: 6, acc: 3.2, turn: .46, main: [], crew: 2, seats: 4, snd: 'truck', wheelR: .52, mass: 9 }),
  ustruck: V({ id: 'ustruck', name: 'Cargo truck', team: 'us', type: 'truck', tracked: false, hp: 320, armor: [9, 7, 6, 5], speed: 23, rev: 7, acc: 3.8, turn: .5, main: [], crew: 2, seats: 4, snd: 'truck', wheelR: .52, mass: 9 }),
  fueltruck: V({ id: 'fueltruck', name: 'Fuel truck', team: 'us', type: 'truck', tracked: false, hp: 190, armor: [7, 5, 5, 4], speed: 20, acc: 3, turn: .46, main: [], crew: 1, snd: 'truck', wheelR: .52, mass: 10 }),
};
export interface Difficulty { id: string; name: string; desc: string; dmg: number; err: number; react: number; regen: number; revives: number; hint: boolean }
export const DIFFS: Difficulty[] = [
  { id: 'tourist', name: 'Tourist', desc: 'You are here for the scenery.', dmg: .42, err: 1.75, react: 1.6, regen: 3.0, revives: 99, hint: true }, { id: 'regular', name: 'Regular', desc: 'A fair fight. Recommended.', dmg: .72, err: 1.2, react: 1.15, regen: 4.2, revives: 3, hint: true },
  { id: 'veteran', name: 'Veteran', desc: 'They have been practicing.', dmg: 1.0, err: .92, react: .85, regen: 5.4, revives: 1, hint: true }, { id: 'inconsolable', name: 'Inconsolable', desc: 'Nobody is coming to help. Nobody is sorry.', dmg: 1.4, err: .72, react: .62, regen: 7, revives: 0, hint: false },
];
