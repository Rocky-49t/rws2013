/** The eleven divisions of the counteroffensive. They answer every order, they march across the map, and the enemy believes every word. */
import { dist2 } from '../core/math';
import type { Mission, P3, Script } from '../game/mission';
import type { Soldier } from '../sim/soldier';
import type { Vehicle } from '../sim/vehicle';

export const DIV: [string, string, string][] = [['d1', '1st', 'First Division'], ['d2', '2nd', 'Second Division'], ['d3', '3rd', 'Third Division'], ['d4', '4th', 'Fourth Division'], ['d5', '5th', 'Fifth Division'], ['d6', '6th', 'Sixth Division'], ['d7', '7th', 'Seventh Division'], ['d8', '8th', 'Eighth Division'], ['d9', '9th', 'Ninth Division'], ['d10', '10th', 'Tenth Division'], ['d11', '11th', 'Eleventh Division']];
type Say = [string, string][];
export const YES: Say = [
  ['d1', 'First Division! At once, General! Sooner, if possible!'], ['d1', 'The First Division salutes you while running!'], ['d1', 'First Division. In spirit, we\'re already there!'],
  ['d2', 'Second Division. We know the way.'], ['d2', 'The Second Division is coming. It was colder in the north.'], ['d2', 'Second Division. Yes.'],
  ['d3', 'Third Division! Both camels are ready, General!'], ['d3', 'The Third Division is on its way. One of the camels disagrees.'], ['d3', 'Third Division. We\'ll be there at camel speed!'],
  ['d4', 'Fourth Division. With pleasure, General. If you please.'], ['d4', 'Of course, General. Have you eaten?'], ['d4', 'Fourth Division. We\'d be delighted.'],
  ['d5', 'Fifth Division! It\'s raining! We feel at home!'], ['d5', 'The Fifth Division will swim, General!'], ['d5', 'Fifth Division. Is there water? Good.'],
  ['d6', 'Sixth Division. Nobody will hear us.'], ['d6', 'The Sixth Division is already moving. Please whisper.'], ['d6', 'Sixth Division. Yes. Quietly.'],
  ['d7', 'Seventh Division. Five minutes, General!'], ['d7', 'The Seventh Division is just leaving the house!'], ['d7', 'Seventh Division. We\'re nearly almost there!'],
  ['d8', 'Eighth Division. Is it uphill?'], ['d8', 'The Eighth Division is coming down from the mountain.'], ['d8', 'Eighth Division. Flat ground. How strange.'],
  ['d9', 'Ninth Division. Excuse me. Yes, General.'], ['d9', 'The Ninth Division is coming. It has a cold.'], ['d9', 'Ninth Division. Does anybody have a handkerchief?'],
  ['d10', 'Tenth Division. Is it our turn?'], ['d10', 'Yes, General. The Tenth Division is coming. We\'re new.'], ['d10', 'Tenth Division. We\'ve never done this before.'],
  ['d11', 'Eleventh Division! That\'s everybody else!'], ['d11', 'Eleventh Division. The bakers are coming, and the barbers too.'], ['d11', 'Eleventh Division. We\'ve closed the shops. We\'re on our way.'],
];
export const THERE: Say = [
  ['d1', 'First Division, in position! We look wonderful!'], ['d1', 'The First Division has arrived. Please tell the Second.'], ['d2', 'Second Division. We\'re here.'], ['d2', 'The Second Division is standing where you pointed.'],
  ['d3', 'Third Division, in place. The camels have sat down.'], ['d3', 'The Third Division has arrived. Mostly.'], ['d4', 'The Fourth Division has arrived, General. Thank you for asking.'], ['d4', 'Fourth Division, in position. We wiped our boots.'],
  ['d5', 'Fifth Division. We\'re here. We\'re wet.'], ['d5', 'The Fifth Division has come up for air.'], ['d6', 'We\'re here. Don\'t look.'], ['d6', 'Sixth Division. In position. You can\'t see us.'],
  ['d7', 'Seventh Division! Sorry! Traffic!'], ['d7', 'The Seventh Division has arrived. Did it start?'], ['d8', 'Eighth Division. We\'re here. We can see everything.'], ['d8', 'The Eighth Division stands like a rock.'],
  ['d9', 'Ninth Division. We\'re here. Don\'t stand too close.'], ['d9', 'The Ninth Division has arrived. Bless us.'], ['d10', 'Tenth Division. I think that we\'re here.'], ['d10', 'The Tenth Division is in position. Is this right?'],
  ['d11', 'Eleventh Division. Everybody\'s here. Nobody\'s in charge.'], ['d11', 'The Eleventh Division has arrived. By bus.'],
];
export const FIRE: Say = [
  ['d1', 'They\'re shooting at us, General! How flattering!'], ['d2', 'Second Division. It\'s loud here. We\'ve heard louder.'], ['d3', 'Third Division! They\'re shooting at the camels! Who shoots at camels?'], ['d4', 'They\'re shooting at us, General. I\'m sure that it\'s a misunderstanding.'],
  ['d5', 'Fifth Division! We\'re diving!'], ['d6', 'They\'re shooting at us. I think they heard you.'], ['d7', 'Seventh Division! They\'ve started without us, General!'], ['d8', 'Eighth Division. Mountains don\'t move, General.'],
  ['d9', 'Ninth Division! They heard us sneeze!'], ['d10', 'Tenth Division! Is it supposed to be this loud?'], ['d11', 'Eleventh Division! They\'re shooting at the barbers!'],
];
/** What each of them rings, when they are asked where they are. */
export const BELL: Say = [
  ['d1', 'First Division. This is our gong. It\'s a very large gong.'], ['d2', 'Second Division. We\'re knocking on something.'], ['d3', 'Third Division. That\'s the bell of the older camel.'], ['d4', 'Fourth Division. I\'m stirring your tea, General.'], ['d5', 'Fifth Division. That\'s us. Splashing.'], ['d6', 'Sixth Division. We\'d rather not. Oh, all right.'],
  ['d7', 'Seventh Division. We\'ll ring in a minute! There!'], ['d8', 'Eighth Division. That\'s a stone, falling off a mountain.'], ['d9', 'Ninth Division. That was the bell. The other one was me.'], ['d10', 'Tenth Division. Was that loud enough?'], ['d11', 'Eleventh Division. That\'s everybody\'s front door at once.'],
];
const TAPE = 'Acknowledged. We are moving.';
const RINGS: Record<string, [string, number, number]> = { d1: ['bong', 1, 0], d2: ['knock', 2, .7], d3: ['gbell', 3, .5], d4: ['ding', 4, .28], d5: ['splash', 2, .6], d6: ['tap', 3, .4], d7: ['phone', 1, 0], d8: ['thump', 2, .4], d9: ['gbell', 2, .6], d10: ['ding', 2, .8], d11: ['m_bell', 3, .5] };

const TURN = new WeakMap<Mission, Map<string, number>>();
/** The next thing that somebody has to say, without saying the same one twice in a row. */
function next(m: Mission, l: Say, id: string, key: string): [string, string] | null { const t = TURN.get(m) ?? new Map<string, number>(); TURN.set(m, t); const q = l.filter(a => a[0] === id), k = t.get(key + id) ?? 0; t.set(key + id, k + 1); return q.length ? q[k % q.length] : null; }

interface March { x: number; y: number; z: number; there: boolean; until: number }
export class Divisions {
  /** How many can march at the same time, how long they are believed, and how long they rest. */ lines = 2; hold = 24; rest = 75; /** The girl has gone home, and the tapes only know one sentence. */ tapes = false; /** Nobody answers any more. */ dead = false;
  sent = 0; arrived = 0; /** Marches that somebody shot at. */ fooled = 0; /** When they are asked to ring: who, instead of marching. */ bell: ((id: string) => void) | null = null; /** What the tests should order. */ bot: (() => [string, P3] | null) | null = null; onFool: ((id: string, x: number, z: number) => void) | null = null;
  at = new Map<string, March>(); private free = new Map<string, number>(); private talk = 0;
  constructor(private m: Mission) {
    m.wheel = { items: [...DIV.map(([id, short, name]) => ({ id, short, name, sub: () => this.sub(id), off: () => !this.can(id) })), { id: 'me', short: 'Us', name: 'The thirty', sub: () => 'The ones who are really here' }], on: (id, x, y, z) => this.order(id, x, y, z), bot: () => this.bot?.() ?? null };
  }
  close() { this.m.wheel = null; for (const id of [...this.at.keys()]) this.m.unlabel('div' + id); this.at.clear(); }
  can(id: string) { if (id === 'me') return true; if (this.dead) return false; if (this.bell) return true; return !this.at.has(id) && this.at.size < this.lines && (this.free.get(id) ?? 0) <= this.m.time; }
  /** The first one that could go now. */ ready() { return DIV.find(q => this.can(q[0]))?.[0] ?? null; }
  private sub(id: string) { if (this.dead) return 'No answer'; if (this.bell) return 'Ask them to ring'; const a = this.at.get(id); if (a) return a.there ? 'In position' : 'Marching'; const w = (this.free.get(id) ?? 0) - this.m.time; if (w > 0) return `Resting, ${Math.ceil(w)} s`; return this.at.size >= this.lines ? 'All lines are busy' : 'Waiting for your order'; }
  /** Speaks if nobody else does. Late answers are worse than none. */
  private say(q: [string, string] | null, wait = 1.5): void { if (!q || this.m.inCut) return; const m = this.m, n = ++this.talk, tape = this.tapes; m.go((function* (this: Divisions): Script { yield* m.until(() => !m.line, wait); if (m.line || n !== this.talk && wait < 3 || m.inCut) return; if (tape) yield* m.say('tapeg', TAPE); else yield* m.say(q[0], q[1], { gap: .1 }); }).call(this)); }
  order(id: string, x: number, y: number, z: number, o: { mute?: boolean; force?: boolean; t?: number } = {}) {
    const m = this.m, s = m.sim, p = m.p.s; if (id === 'me') { s.command(dist2(p.x, p.z, x, z) < 6 ? 'follow' : 'move', x, y, z); return; } if (this.bell) { this.bell(id); return; } if (!o.force && !this.can(id)) { m.ui.sound('dry'); return; }
    if (!o.force && dist2(p.x, p.z, x, z) < 28) { m.ui.note('Not that close to us. They\'ll shoot at it.', 'bad'); m.ui.sound('dry'); return; }
    this.sent++; m.ui.sound('radio_on'); if (!o.mute) this.say(next(m, YES, id, 'y')); m.go(this.march(id, x, y, z, o.t ?? 7));
  }
  /** One ring, or several, from wherever the telephone stands. */
  ring(id: string, at: P3) { const m = this.m, [n, k, gap] = RINGS[id]; for (let i = 0; i < k; i++) m.sim.after(.35 + i * gap, () => m.ui.sound(n, at[0], at[1], at[2], 1)); this.say(next(m, BELL, id, 'b'), 3); }
  private *march(id: string, x: number, y: number, z: number, T: number): Script {
    const m = this.m, s = m.sim, p = m.p.s, d = Math.max(1, dist2(p.x, p.z, x, z)), ux = (p.x - x) / d, uz = (p.z - z) / d, D = 250, w: March = { x: x + ux * D, y, z: z + uz * D, there: false, until: 0 }; const up = 2.2 + 3.4 * [...this.at.values()].filter(q => dist2(q.x, q.z, x, z) < 45 || dist2(q.x, q.z, w.x, w.z) < 45).length; this.at.set(id, w); const name = DIV.find(q => q[0] === id)![2]; m.label('div' + id, name, () => [w.x, w.y + up, w.z], 'army');
    for (let t = 0; t < T;) { yield .05; t += .05; const k = Math.min(1, t / T); w.x = x + ux * D * (1 - k); w.z = z + uz * D * (1 - k); } w.x = x; w.z = z; w.there = true; this.arrived++; w.until = m.time + this.hold; this.say(next(m, THERE, id, 't'));
    // nobody, three times
    const q = s.newSquad('rir', name), ids: Soldier[] = []; q.canBreak = false; for (let i = 0; i < 3; i++) { const b = s.man('rir', x + Math.cos(i * 2.1) * 3, z + Math.sin(i * 2.1) * 3, { y: y + .1, gun: 'supreme' }); b.bait = .2; b.ai = false; b.god = true; b.nades = 0; q.add(b); ids.push(b); }
    for (const e of s.squads) if (e.team === 'us' && e.alive && e.m.some(a => a.alive && dist2(a.x, a.z, x, z) < 130)) e.contact(ids[0], x, y, z);
    const slow: [Vehicle, number][] = s.vehicles.filter(v => v.alive && v.team === 'us' && v.crewed && dist2(v.x, v.z, x, z) < 200).map(v => [v, v.speedK]); for (const [v, k] of slow) v.speedK = k * .4; let hot = 0, told = false, n = 0, nt = 0;
    while (m.time < w.until && !this.dead) {
      yield .4; const eyes = s.soldiers.some(a => a.alive && a.team === 'us' && !!a.tgt && ids.includes(a.tgt as Soldier)) || s.vehicles.some(v => v.alive && v.team === 'us' && !!v.tgt && ids.includes(v.tgt as Soldier)); if (eyes) hot += .4;
      if (hot > 1.6 && !told) { told = true; this.fooled++; nt = m.time + 2.2; this.onFool?.(id, x, z); if (!this.tapes) this.say(next(m, FIRE, id, 'f')); }
      if (told && n < 5 && m.time > nt) { nt = m.time + 1.5 + s.rng.next(); n++; const a = s.rng.next() * 6.28, r = 9 * Math.sqrt(s.rng.next()), X = x + Math.cos(a) * r, Z = z + Math.sin(a) * r; if (!s.soldiers.some(f => f.up && !f.bait && f.team !== 'us' && dist2(f.x, f.z, X, Z) < 19)) s.support.shell(X, Z, 'us', 9, 190, 90, 'Coalition artillery'); }
    }
    for (const b of ids) { b.alive = false; b.removed = true; } for (const [v, k] of slow) if (v.alive) v.speedK = k; m.unlabel('div' + id); this.at.delete(id); this.free.set(id, m.time + this.rest);
  }
}
