/** Skirmish: five places, three sets of rules, either side. The Coalition calls it a sand table exercise, the Ministry calls it a film.
 *  Nobody stays dead, nothing is saved halfway, and none of it happened. */
import { clamp, dist2, yawOf } from '../core/math';
import type { Mission, MissionDef, Script } from '../game/mission';
import { bind } from '../game/store';
import type { Soldier } from '../sim/soldier';
import type { Squad } from '../sim/squad';
import type { Vehicle } from '../sim/vehicle';
import { nearest, seen } from './kit';

export type Side = 'us' | 'rir'; export type Mode = 'sectors' | 'armor' | 'hold';
type P2 = [number, number]; type Spot = [x: number, z: number, yaw: number];
interface Field {
  id: string; map: string; name: string; place: string; lat: number; lon: number; packs: string[]; about: Record<Side, string>;
  /** Three places to fight over, and where each side comes from. */ sectors?: { z: [id: string, name: string, x: number, z: number, r: number][]; us: Spot[]; rir: Spot[]; crates: P2[]; /** A light vehicle for whoever wants one: where each side parks it. */ cars?: Record<Side, Spot>; /** Something with tracks joins in later. */ ifv?: Record<Side, Spot> };
  /** Tank country: two bases, and trucks with tools. */ armor?: { us: Spot; rir: Spot; fix: [name: string, x: number, z: number][] };
  /** One place to keep, and all the ways to get there. */ hold?: { name: string; at: P2; r: number; yaw: number; from: [name: string, x: number, z: number][]; posts: P2[]; crates: P2[]; tracks: boolean };
}
const N = Math.PI, S0 = 0, E = -Math.PI / 2, W = Math.PI / 2;
export const FIELDS: Field[] = [
  { id: 'raqqum', map: 'raqqum', name: 'Tel Raqqum', place: 'Northern Ririqia', lat: 35.6, lon: 42.7, packs: [], about: { us: 'A market town with short streets and long memories. Most fights here start at a corner.', rir: 'A market town. The Ministry has asked the residents to act natural, and they have left.' },
    sectors: { z: [['A', 'West crossing', -111, 0, 20], ['B', 'The market', 10, 0, 22], ['C', 'Station square', 226, -52, 22]], us: [[-60, -172, N], [60, -172, N], [160, -172, N]], rir: [[-60, 172, S0], [60, 172, S0], [160, 172, S0]], crates: [[0, -150], [0, 150], [22, 6], [206, -30]], cars: { us: [112, -186, N], rir: [112, 186, S0] } },
    hold: { name: 'The market', at: [10, 0], r: 20, yaw: W, from: [['west', -150, 0], ['east', 178, 0], ['north', 0, -156], ['south', 0, 156], ['northwest', -111, -118], ['southeast', 112, 118]], posts: [[-22, 3], [40, -3], [8, -20], [10, 20]], crates: [[14, 7], [4, -8]], tracks: true } },
  { id: 'capital', map: 'capital', name: 'Raqhrad', place: 'The ring road', lat: 33.3, lon: 44.4, packs: [], about: { us: 'One long avenue, one ring road, and an underpass that everybody wants.', rir: 'The avenue was built for parades. It is exactly wide enough for two tanks and one opinion.' },
    sectors: { z: [['A', 'The avenue', 0, -215, 22], ['B', 'Exit 9', 0, -60, 22], ['C', 'The underpass', 0, 100, 20]], us: [[-140, -92, E], [-87, -200, E], [-87, 190, E]], rir: [[178, -92, W], [95, -200, W], [95, 190, W]], crates: [[-118, -92], [150, -92], [8, -52], [6, 118]], cars: { us: [-160, -96, E], rir: [200, -96, W] }, ifv: { us: [-190, -92, E], rir: [230, -92, W] } },
    hold: { name: 'The underpass', at: [0, 100], r: 20, yaw: S0, from: [['north', 0, -86], ['northeast', 95, -70], ['northwest', -87, -60], ['south', 0, 286], ['southeast', 95, 236], ['southwest', -87, 236]], posts: [[-8, 72], [8, 72], [-8, 130], [8, 130]], crates: [[8, 92], [-8, 110]], tracks: true } },
  { id: 'oil', map: 'oildawn', name: 'Khurrayq', place: 'The oil field', lat: 25.1, lon: 48.2, packs: [], about: { us: 'Pipes, pumps and black smoke. You will see them late, and they will see you late.', rir: 'The fires were not lit for us, but the light is very good.' },
    sectors: { z: [['A', 'The workshop', -125, 128, 20], ['B', 'The pumps', -14, 165, 20], ['C', 'The tanks', -84, 236, 20]], us: [[-150, 12, N], [-60, 8, N], [44, 24, N]], rir: [[-190, 318, S0], [-60, 338, S0], [60, 318, S0]], crates: [[-60, 26], [-60, 316], [-22, 150], [-100, 220]], cars: { us: [-30, -14, N], rir: [6, 350, S0] }, ifv: { us: [-30, -70, N], rir: [16, 410, S0] } },
    armor: { us: [90, -560, E], rir: [690, -500, W], fix: [['North', 400, -650], ['South', 370, -400]] } },
  { id: 'border', map: 'border', name: 'Kilometer 15', place: 'The border', lat: 29.1, lon: 45.6, packs: [], about: { us: 'A village, an old fort and a line of holes in the sand. Whoever has the fort has the walls.', rir: 'This is where it all began. It looked bigger on the day.' },
    sectors: { z: [['A', 'The village', 4, -180, 24], ['B', 'The fort', 0, 110, 24], ['C', 'The trenches', 0, 214, 22]], us: [[-136, -150, E], [-128, 20, E], [-120, 200, E]], rir: [[136, -150, W], [128, 20, W], [120, 200, W]], crates: [[-122, 24], [122, 24], [8, 118], [6, -166]], cars: { us: [-150, -20, E], rir: [150, -20, W] }, ifv: { us: [-230, -10, E], rir: [230, -10, W] } },
    armor: { us: [-430, -30, E], rir: [430, -30, W], fix: [['Village', 0, -76], ['Fort', 0, 40]] },
    hold: { name: 'The fort', at: [0, 110], r: 24, yaw: S0, from: [['north', 0, -96], ['northeast', 120, -50], ['northwest', -120, -50], ['south', 0, 296], ['east', 190, 110], ['west', -190, 110]], posts: [[0, 82], [0, 138], [-26, 110], [26, 112]], crates: [[8, 118], [-10, 104]], tracks: true } },
  { id: 'zagros', map: 'zagros2', name: 'Kani Sard', place: 'The mountains', lat: 35.4, lon: 46.2, packs: [], about: { us: 'Terraces, stone houses and a small fort. Everything here is uphill, in both directions.', rir: 'The village is empty. Somebody has watered the flowers.' },
    sectors: { z: [['A', 'Upper village', -448, 626, 18], ['B', 'The square', -370, 640, 18], ['C', 'The old fort', -290, 612, 22]], us: [[-460, 506, N], [-380, 496, N], [-310, 510, N]], rir: [[-470, 750, S0], [-390, 764, S0], [-320, 742, S0]], crates: [[-380, 512], [-388, 744], [-362, 634], [-296, 604]] },
    hold: { name: 'The old fort', at: [-290, 612], r: 22, yaw: W, from: [['north', -330, 484], ['northwest', -420, 520], ['west', -440, 612], ['southwest', -420, 706], ['south', -320, 748]], posts: [[-302, 600], [-278, 600], [-302, 624], [-278, 624]], crates: [[-296, 604], [-284, 620]], tracks: false } },
];
export const MODES: Record<Mode, { name: string; us: string; rir: string; rules: string }> = {
  sectors: { name: 'Sectors', us: 'Three sectors', rir: 'Three glorious places', rules: 'Stand in a sector to take it. Every soldier lost costs a reinforcement, and so does every moment with fewer sectors than the other side.' },
  armor: { name: 'Armored clash', us: 'Tank exercise', rir: 'The tank scene', rules: 'Tanks against tanks. The first side to reach the score wins. Park beside a repair truck to have the holes filled.' },
  hold: { name: 'Hold', us: 'Defensive exercise', rir: 'The scene without a retreat', rules: 'Eight waves, each bigger than the last. Between them you can ask for one thing. If they stay inside the line, the line breaks.' },
};

// ---- what the announcers say
type L = [string, string][];
const SAY: Record<Side, Record<string, L[]>> = {
  us: {
    open: [[['range', 'All stations, this is Range Control. This is a sand table exercise. Nobody is really here.'], ['lutz', 'Then who\'s shooting at us?'], ['range', 'Private Lutz, put the colonel back on the table.']]],
    sectors: [[['range', 'Three sectors. Hold more of them than the other side, and they run out of people before you do.']]],
    armor: [[['range', 'Tanks today. First side to reach the score wins. The repair trucks work for anybody who parks nicely.']]],
    hold: [[['range', 'Defensive exercise. They come in waves, and you stay where you are. It reads better than it feels.']]],
    raqqum: [[['range', 'Tel Raqqum. The market is a shoebox. Respect the shoebox.']]], capital: [[['range', 'Raqhrad. The ring road is two rulers and some tape. Do not stand on the rulers.']]],
    oil: [[['range', 'Khurrayq. The smoke is real. Lutz was told not to use real smoke.']]], border: [[['range', 'The border fort. It came as a kit. There were four pieces left over, and we don\'t discuss that.']]], zagros: [[['range', 'Kani Sard. The mountain is a blanket over some books. Please do not ask which books.']]],
    take: [[['range', 'Sector taken. Lutz, turn the little flag around.']], [['range', 'That\'s ours now. I have moved a thimble.']], [['range', 'Good. The map agrees with you for once.']]],
    lose: [[['range', 'We lost a sector. Lutz, the other little flag.']], [['range', 'They have one of ours. I\'m told it was a very good thimble.']], [['range', 'Somebody go back for that, please.']]],
    all: [[['range', 'That is all three. I have run out of little flags.']], [['range', 'Everything on the table is ours. Do not get used to it.']]],
    none: [[['range', 'They hold all three. This is the part of the exercise where we learn something.']]],
    half: [[['range', 'Half of your people are back on the shelf. Take your time, but also hurry.']]],
    low: [[['range', 'We are nearly out of soldiers. I have two left, and one of them is a chess piece.']]],
    foe: [[['range', 'They are nearly out. One more push, and then there is lunch.']]],
    win: [[['range', 'Exercise over. You win.'], ['lutz', 'What do we win?'], ['range', 'You get to put everything back in the box.']]],
    lost: [[['range', 'Exercise over. They take this one.'], ['lutz', 'Can we do it again?'], ['range', 'That\'s the only good thing about a table, Lutz.']]],
    die: [[['range', 'You\'re out. Walk to the edge of the table and count to five.']], [['range', 'I saw that. I\'m not going to say anything.']], [['range', 'One down. Dust them off, Lutz.']], [['range', 'That was brave. Don\'t do it again the same way.']]],
    gift: [[['range', 'You have earned something loud.']], [['range', 'Support is available. It comes out of my own drawer.']]],
    tlost: [[['range', 'Your tank is broken. There is another one in the drawer.']], [['range', 'That was the second nicest tank I had.']]],
    tkill: [[['range', 'That\'s one of theirs. Write it down, Lutz.']], [['range', 'Good hit. It rolled under the radiator.']]],
    track: [[['range', 'They have put a vehicle on the table. That is allowed, I checked.']]],
    wave: [[['range', 'Here they come.']], [['range', 'More of them. Lutz, how many did you unpack?']], [['range', 'Next group. They look annoyed.']]],
    rest: [[['range', 'Quiet. Drink something, and tell me what you need.']], [['range', 'That\'s all of them for now. The table is open for requests.']]],
    weak: [[['range', 'They are inside the line. Get them out of there!']]],
    last: [[['range', 'Last one. After this, I need the table back.']]],
    more: [[['range', 'You want to go on? I\'ll tell the next class to wait.']]],
  },
  rir: {
    open: [[['director', 'This is a film about a battle that we have already won. Please win it again, but in better light.'], ['clapper', 'Comrade Director, the enemy is not following the script.'], ['director', 'Nobody does. That is why we are filming it.']]],
    sectors: [[['director', 'Three places, all of them glorious. Hold more of them than the enemy, until he runs out of actors.']]],
    armor: [[['director', 'Today is the tank scene. The first side to reach the score wins. It will be us, so take your time.']]],
    hold: [[['director', 'In this scene nobody retreats. We have taken the retreat out of the script.']]],
    raqqum: [[['director', 'Tel Raqqum. In the original, this street was lost. We have cut that part.']]], capital: [[['director', 'Raqhrad, the ring road. We asked for it to be closed to traffic. The traffic asked who we were.']]],
    oil: [[['director', 'Khurrayq. The fires are not ours, but they are free, and they look expensive.']]], border: [[['director', 'The border fort. The walls are real. Please do not fall off them, we have only insured the camera.']]], zagros: [[['director', 'Kani Sard. The mountains have not signed a contract, so try not to look at them.']]],
    take: [[['director', 'Beautiful! Hold that place, and hold your chin a little higher.']], [['director', 'The flag is up. Somebody film the flag.']], [['director', 'We have it. As we always did.']]],
    lose: [[['director', 'They have taken one. We will say that we lent it.']], [['director', 'That place is lost. Cut! No, do not cut, shoot!']], [['director', 'Leave it out of the wide shot, and somebody please go back for it.']]],
    all: [[['director', 'All three! This is the poster.']], [['director', 'Nobody move. This is exactly what I described to the Ministry.']]],
    none: [[['director', 'They hold all three. I am pointing the camera at the sky.']]],
    half: [[['director', 'Half of our extras are used up. The casting office is sending cousins.']]],
    low: [[['director', 'We have almost nobody left. Stand further apart, so that you look like more.']]],
    foe: [[['director', 'Their actors are running out. Finish it before the sun goes down. I only have one sun.']]],
    win: [[['director', 'Cut! That was perfect.'], ['clapper', 'The camera was not running.'], ['director', 'Then we will say that it was even better.']]],
    lost: [[['director', 'Cut. We lost.'], ['clapper', 'What do we tell the Ministry?'], ['director', 'Play it backwards. Then they are the ones who are leaving.']]],
    die: [[['director', 'You died very well. Come back, and do it on the other side of the wall.']], [['director', 'That was not in the script, but I am keeping it.']], [['director', 'Somebody help our hero up. The next scene needs one.']], [['director', 'A lovely fall. Now please stop falling.']]],
    gift: [[['director', 'The Ministry has approved an explosion. Use it where the camera can see.']], [['director', 'You may have something from the effects department.']]],
    tlost: [[['director', 'The tank is finished. We have another one. This time it is painted on both sides.']], [['director', 'Walk away from it slowly, and do not look back. Perfect.']]],
    tkill: [[['director', 'There! Did we film that? Do another one, to be safe.']], [['director', 'One less. The editor will make it six.']]],
    track: [[['director', 'They have brought a vehicle. It was not in our budget, so it must be theirs.']]],
    wave: [[['director', 'Action! And here they come.']], [['director', 'More of them. I only asked for ten.']], [['director', 'Again, from the top, with more running.']]],
    rest: [[['director', 'Cut. Drink some water, and ask the prop department for something.']], [['director', 'That was a good take. What do you need for the next one?']]],
    weak: [[['director', 'They are inside the set! Get them out of the set!']]],
    last: [[['director', 'Last scene. Hold it, and you can all go home by bus.']]],
    more: [[['director', 'You want to continue? At last, somebody with ambition.']]],
  },
};

const NAMES: Record<Side, string[]> = { us: ['Alvarez', 'Boone', 'Castle', 'Dunn', 'Ellis', 'Foley', 'Grant', 'Hodge', 'Ingram', 'Jarvis'], rir: ['Barruq', 'Daqqar', 'Farruq', 'Hurriq', 'Karraq', 'Marruq', 'Narriq', 'Qassim', 'Sarriq', 'Zurraq'] };
const LIGHT: Record<Side, string> = { us: 'humvee', rir: 'qirriq' }, TRACKS: Record<Side, string> = { us: 'bradley', rir: 'raqqan' }, CALL: Record<Side, string[]> = { us: ['arty', 'supply', 'a10', 'smoke'], rir: ['raqrain', 'supply', 'glory', 'smoke'] };
const other = (s: Side): Side => s === 'us' ? 'rir' : 'us';
type Sector = NonNullable<Mission['board']>['zones'][number] & { /** −1 theirs, 1 ours. */ p: number };

class Match {
  we: Side; they: Side; done = false; pts = 0; private next = 500; private gifts = 0; private said: Record<string, number> = {}; private quiet = 0; taken = 0; out = 0; wrecks: { v: Vehicle; t: number }[] = []; /** Where to come back to. */ home: () => Spot = () => [0, 0, 0]; onBack?: () => void; private mateN = 0;
  constructor(public m: Mission, public f: Field, public mode: Mode) { this.we = m.def.side; this.they = other(this.we); }
  /** One of several ways to say it, never twice in a row, and never on top of something else. */
  say(k: string, hurry = false) { const m = this.m; if (!hurry && (m.line || m.time < this.quiet)) return; const l = SAY[this.we][k], i = this.said[k] = (this.said[k] ?? m.sim.rng.int(0, l.length - 1)) + 1; this.quiet = m.time + 11; m.chat(...l[i % l.length]); }
  score(n: number, why = '') { this.pts += n; if (why) this.m.ui.note(`+${n}  ${why}`); if (this.pts >= this.next && this.mode !== 'armor') { const l = CALL[this.we]; this.m.sim.support.give(l[this.gifts++ % l.length], 1); this.next += 550 + this.gifts * 100; if (this.gifts < 5) this.say('gift'); } }
  /** A place nobody is watching: not next to an enemy, and not in front of the player. */
  spot(l: Spot[], team: Side, to?: P2): Spot {
    const s = this.m.sim, p = this.m.p.s, foe = s.soldiers.filter(q => q.alive && q.team === other(team)); const near = (q: Spot) => foe.reduce((a, f) => Math.min(a, dist2(f.x, f.z, q[0], q[1])), 1e9); const ok = l.filter(q => near(q) > 42 && (team === this.we || dist2(p.x, p.z, q[0], q[1]) > 60 && !seen(this.m, q[0], q[1])));
    const L = ok.length ? ok : [...l].sort((a, b) => near(b) - near(a)).slice(0, 1); if (!to) return s.rng.pick(L); return L.reduce((a, b) => dist2(a[0], a[1], ...to) < dist2(b[0], b[1], ...to) ? a : b);
  }
  // ---- the player
  begin() {
    const m = this.m, s = m.sim, p = m.p; p.kits = 2; s.fair = .62; s.mates ??= s.newSquad(this.we, 'Your squad'); if (!s.mates.m.includes(p.s)) s.mates.add(p.s);
    m.onDeath = () => { if (!this.done) m.go(this.back()); return true; };
    s.on(e => { if (e.t === 'down' && e.s === p.s) { p.s.down = Math.min(p.s.down, 14); m.ui.hint(`Somebody is coming. Hold [${bind('use')}] to start again from the back instead.`, 7); } });
    m.go(function* () { let k = 0; for (; ;) { yield .1; k = p.s.down > 0 && !p.dead && p.ctl.useHold ? k + .1 : 0; if (k > .7) { k = 0; p.die(null); } } }());
    const me = this; s.on(e => { if (e.t === 'die' && e.w?.by && (e.w.by === p.s || e.w.by === p.v) && e.s.team === this.they) me.score(50); });
    m.go(function* () { for (; ;) { yield 1; me.wrecks = me.wrecks.filter(w => { w.t++; if (w.t < 45 || w.v === p.v || w.t < 120 && dist2(w.v.x, w.v.z, p.s.x, p.s.z) < 120 && seen(m, w.v.x, w.v.z)) return true; s.drop(w.v); return false; }); } }());
    m.on('vdie', q => { const v = q as Vehicle; this.wrecks.push({ v, t: 0 }); if ((v.lastBy as unknown) === p.s || v.lastBy && v.lastBy === p.v) this.score(150, `${v.def.name} destroyed`); });
  }
  /** Friends who come along. The dead are replaced by somebody with a different name. */
  mates(n: number, x: number, z: number) {
    const m = this.m, s = m.sim, q = s.mates!; let k = q.m.filter(a => a !== m.p.s && a.alive).length; for (; k < n; k++) { const a = this.mateN * 2.4, r = 2.4 + k; let X = x + Math.cos(a) * r, Z = z + Math.sin(a) * r; const c = s.nav.snap(X, s.height(X, Z), Z, 3); if (c) { X = c[0]; Z = c[2]; } const i = this.mateN++; q.add(s.man(this.we, X, Z, { name: NAMES[this.we][i % 10], vital: true, hp: 170, skill: .9, yaw: m.p.s.ay, gun: k === 1 ? this.we === 'us' ? 'm249' : 'qirq' : undefined, alt: k === 0 ? this.we === 'us' ? 'at4' : 'fist' : undefined })); }
    q.m = q.m.filter(a => a.alive); q.order({ mode: 'follow' });
  }
  private *back(): Script {
    const m = this.m, p = m.p, s = m.sim; p.s.ghost = p.s.calm = true; if (s.stats.deaths % 2 === 1) this.say('die'); this.out++; m.ui.hint('Back in a moment', 3); yield 2.4; m.black(true, 3); yield .7; if (this.done) return;
    const [x, z, yaw] = this.home(); p.respawn(x, s.world.solids.floor(x, z, s.height(x, z) + 1.5, 3), z, yaw); p.s.ghost = p.s.calm = false; p.revives = s.diff.revives; const L = (s.mates?.m ?? []).filter(q => q !== p.s && q.alive); L.forEach((q, i) => { if (q.seat || dist2(q.x, q.z, x, z) < 30) return; const a = i * 2.1 + 1, c = s.nav.snap(x + Math.cos(a) * 3.2, s.height(x, z), z + Math.sin(a) * 3.2, 3); if (!c) return; q.down = 0; q.at(c[0], c[1], c[2], yaw); q.path = null; q.cover = -1; }); this.onBack?.(); m.black(false, 3);
  }
  // ---- the first look and the last
  *open(c: P2, r: number): Script {
    const m = this.m, s = m.sim, y = s.height(c[0], c[1]), p = m.p.s, me = this, a = yawOf(p.x - c[0], p.z - c[1]); m.ui.title(this.f.name, MODES[this.mode][this.we], this.f.place);
    yield* m.cut(function* () { m.go(m.shot({ from: [c[0] + Math.sin(a + .9) * r, y + r * .55, c[1] + Math.cos(a + .9) * r], to: [c[0] - Math.sin(a) * r * .75, y + r * .42, c[1] - Math.cos(a) * r * .75], look: [c[0], y, c[1]], fov: 52, d: 11 }), true); yield* m.talk(SAY[me.we].open[0]); });
    /* the rules were in the briefing */ this.quiet = m.time + 6;
  }
  *end(won: boolean, c: P2, r: number, bonus: number): Script {
    if (this.done) return; this.done = true; const m = this.m, s = m.sim, me = this, y = s.height(c[0], c[1]); m.timer = null; m.gauge = null; m.hush(); m.choice = null; for (const q of s.soldiers) q.noFire = true; for (const v of s.vehicles) { v.holdFire = true; if (!v.player) v.mode = 'hold'; } m.ui.big(won ? this.we === 'us' ? 'Exercise won' : 'A perfect take' : this.we === 'us' ? 'Exercise lost' : 'Cut!', '', won ? 'good' : 'bad'); m.ui.music(won ? this.we === 'us' ? 'us_calm' : 'rir_calm' : 'none'); yield 1.6;
    yield* m.cut(function* () { m.black(false, 3); m.go(m.shot({ from: [c[0] + r * .5, y + r * .28, c[1] + r * .5], to: [c[0] + r * .8, y + r * .62, c[1] + r * .8], look: [c[0], y + 1, c[1]], fov: 48, d: 13 }), true); yield* m.talk(SAY[me.we][won ? 'win' : 'lost'][0]); m.black(true, 1.4); yield .9; });
    if (won) for (const g of m.goals) if (g.state === 'on') m.done(g.id); m.scored = { won, pts: Math.max(0, Math.round((this.pts + bonus + (won ? 1500 : 0) - this.out * 60) * [.7, 1, 1.3, 1.7][m.diff] / 10) * 10) }; m.win();
  }
}

// ---- three sectors
function* sectors(m: Mission, f: Field): Script {
  const s = m.sim, F = f.sectors!, M = new Match(m, f, 'sectors'), we = M.we, they = M.they, T0 = 130, R = s.rng; const Z: Sector[] = F.z.map(([id, name, x, z, r]) => ({ id, name, x, y: s.height(x, z), z, r, own: 0, k: 0, hot: false, p: 0 })), mid: P2 = [Z[1].x, Z[1].z];
  M.begin(); M.home = () => { const p = m.p.s, l: Spot[] = [...F[we], ...Z.filter(z => z.own === 1 && !z.hot).map(z => { const a = Math.atan2(F[we][1][1] - z.z, F[we][1][0] - z.x), c = s.nav.snap(z.x + Math.cos(a) * z.r * .7, z.y, z.z + Math.sin(a) * z.r * .7, 5); return [c?.[0] ?? z.x, c?.[2] ?? z.z, 0] as Spot; })]; const aim = Z.filter(z => z.own < 1 || z.hot).sort((a, b) => dist2(a.x, a.z, p.x, p.z) - dist2(b.x, b.z, p.x, p.z))[0] ?? Z[1], [x, z] = M.spot(l, we, [aim.x, aim.z]); return [x, z, yawOf(aim.x - x, aim.z - z)]; };
  const [hx, hz] = F[we][1]; M.mates(4, hx, hz); M.onBack = () => M.mates(4, m.p.s.x, m.p.s.z); s.support.give('smoke', 1); s.support.give(CALL[we][0], 1);
  const crates = F.crates.map(([x, z]) => s.support.crate(x, z, 4, { rockets: true }));
  const B = m.board = { a: T0, b: T0, max: T0, zones: Z } as NonNullable<Mission['board']>;
  // Two armies. Each side sends squads until its reinforcements run out.
  const men: Record<Side, number> = { us: 0, rir: 0 }; men[we] = Math.round(m.by([15, 13, 12, 11]) * m.crowd); men[they] = Math.round(m.by([15, 18, 21, 23]) * m.crowd);
  interface Group { q: Squad; to: Sector | null; t: number } const G: Record<Side, Group[]> = { us: [], rir: [] }; const own = (t: Side) => t === we ? 1 : -1;
  const choose = (g: Group, t: Side) => { const l = g.q.m.find(a => a.alive); if (!l) return; const o = own(t); let best: Sector | null = null, bs = -1e9; for (const z of Z) { const n = G[t].filter(q => q !== g && q.to === z && q.q.alive).length, v = (z.own !== o ? 90 : z.hot ? 105 : 30) - dist2(l.x, l.z, z.x, z.z) * .22 - n * 34 + R.range(0, 26); if (v > bs) { bs = v; best = z; } } if (best === g.to && g.q.m.every(a => !a.alive || a.order.mode === 'attack')) return; g.to = best; const a = R.range(0, 6.28), r = best!.r * .45; g.q.order({ mode: 'attack', push: false, x: best!.x + Math.cos(a) * r, z: best!.z + Math.sin(a) * r, r: 9 }); };
  const send = (t: Side, at?: Spot) => { const l = Z.filter(z => z.own !== own(t)), to = l.length ? R.pick(l) : R.pick(Z), [x, z, yaw] = at ?? M.spot([...F[t], ...Z.filter(q => q.own === own(t) && !q.hot && t === we).map(q => [q.x, q.z, 0] as Spot)], t, [to.x, to.z]); const n = R.int(4, 5), q = s.squad(t, n, x, z, { spread: 5, yaw, mg: R.chance(.35) ? 1 : 0, dmr: R.chance(.15) ? 1 : 0, at: f.sectors!.ifv && R.chance(.4) ? 1 : 0, hp: 100, skill: t === we ? 1.7 : m.by([1.9, 1.35, 1.1, .95]) }); q.canBreak = false; const g: Group = { q, to: null, t: 0 }; G[t].push(g); choose(g, t); };
  const count = (t: Side) => G[t].reduce((n, g) => n + g.q.m.filter(a => a.alive).length, 0);
  M.score(0); m.goal('zones', we === 'us' ? 'Hold more sectors than they do' : 'Hold more places than the enemy', { at: () => { const p = m.p.s, l = Z.filter(z => z.own < 1 || z.hot), z = (l.length ? l : Z).reduce((a, b) => dist2(a.x, a.z, p.x, p.z) < dist2(b.x, b.z, p.x, p.z) ? a : b); return [z.x, z.y, z.z]; }, r: 9, hint: 'go', n: () => [Z.filter(z => z.own === 1).length, 3] });
  for (const t of ['us', 'rir'] as Side[]) for (let i = 0; count(t) + 3 < men[t]; i++) send(t, F[t][i % F[t].length]);
  m.on('die', q => { const a = q as Soldier; if (M.done) return; if (a.team === we) B.a--; else if (a.team === they) B.b--; }); s.on(e => { if (e.t === 'dead' && !M.done) B.a--; if (e.t === 'revived' && e.s !== m.p.s) M.score(50); });
  yield* M.open(mid, 150); m.mood = 'auto'; m.timer = { label: we === 'us' ? 'left in the exercise' : 'until the light goes', t: 720, bad: 60 }; m.ui.hint('Stand in a sector to take it. The more of you, the faster.', 8);
  m.go(cars(M, F.cars)); if (F.ifv) m.go(tracks(M, F.ifv, () => { const l = Z.filter(z => z.own > -1), z = l.length ? R.pick(l) : R.pick(Z); return [z.x, z.z]; }, () => { const l = Z.filter(z => z.own < 1 || z.hot), z = l.length ? R.pick(l) : R.pick(Z); return [z.x, z.z]; }));
  // People move in and out of the sectors.
  let tick = 0, bleed = 0; const wait: Record<Side, number> = { us: 6, rir: 6 }, told = { half: false, low: false, foe: false }; let lead = 0, plan = 70;
  while (B.a > 0 && B.b > 0 && m.timer!.t > 0) {
    yield .25; tick++; for (const z of Z) {
      let a = 0, b = 0; for (const q of s.soldiers) { if (!q.up || q.ghost || q.surr || Math.abs(q.y - z.y) > 7 || dist2(q.x, q.z, z.x, z.z) > z.r) continue; if (q === m.p.s) a += 2; else if (q.team === we) a++; else if (q.team === they) b++; } const d = clamp(a - b, -4, 4); z.hot = z.own === 1 ? b > 0 : z.own === -1 ? a > 0 : a > 0 && b > 0; const was = z.own; if (d) z.p = clamp(z.p + Math.sign(d) * (.028 + Math.abs(d) * .012) * .5, -1, 1); else if (!a && !b && z.own) z.p = clamp(z.p + z.own * .01, -1, 1);
      if (z.p >= 1) z.own = 1; else if (z.p <= -1) z.own = -1; else if (z.own * z.p < 0) z.own = 0; z.k = z.own ? 1 - Math.abs(z.p) : Math.abs(z.p);
      if (z.own !== was) { const n = Z.filter(q => q.own === 1).length, e = Z.filter(q => q.own === -1).length; if (z.own === 1) { const near = dist2(m.p.s.x, m.p.s.z, z.x, z.z) < z.r + 8; if (near) { M.taken++; M.score(200, z.name); } else m.ui.note(`${z.name} taken`); s.emit({ t: 'sound', n: 'u_obj', x: z.x, y: z.y, z: z.z, v: .4 }); M.say(n === 3 ? 'all' : 'take'); } else if (z.own === -1) { m.ui.note(`${z.name} lost`, 'bad'); M.say(e === 3 ? 'none' : 'lose'); } for (const t of ['us', 'rir'] as Side[]) for (const g of G[t]) if (g.to === z) g.t = R.range(1, 5); }
    }
    if (tick % 4) continue; const n = Z.filter(q => q.own === 1).length, e = Z.filter(q => q.own === -1).length; bleed += (n - e) * .10; if (bleed >= 1) { bleed--; B.b--; } else if (bleed <= -1) { bleed++; B.a--; }
    for (const t of ['us', 'rir'] as Side[]) { wait[t]--; for (const g of G[t]) { g.t--; if (g.t <= 0) { g.t = R.range(9, 16); choose(g, t); } } G[t] = G[t].filter(g => g.q.m.some(a => a.alive)); const left = (t === we ? B.a : B.b); /* whoever is behind gets a little more help */ const cap = men[t] * (1 + clamp(((t === we ? B.b : B.a) - left) / T0, -.3, .3) * .9); if (wait[t] <= 0 && count(t) + 3 < Math.min(cap, left)) { send(t); wait[t] = 5; } }
    /* now and then somebody has a plan */ if (--plan <= 0) { plan = R.range(75, 120); const side = B.a > B.b || !R.chance(.4) ? they : we, l = Z.filter(q => q.own !== own(side)); if (l.length && e + n > 1) { const z = l.sort((a, b) => dist2(a.x, a.z, ...mid) - dist2(b.x, b.z, ...mid))[R.int(0, l.length - 1)]; for (const g of G[side]) { g.to = z; g.t = 40; g.q.order({ mode: 'attack', x: z.x, z: z.z, r: 8, push: true }); } if (side === they) m.ui.note(`They are massing at ${z.name}`, 'bad'); else m.ui.note(`Our people are going for ${z.name}`); } }
    if (tick % 160 === 0) for (const c of crates) c.n = Math.min(4, c.n + 1);
    if (!told.half && B.a < T0 / 2) { told.half = true; M.say('half'); } if (!told.low && B.a < 18) { told.low = true; M.say('low', true); } if (!told.foe && B.b < 18) { told.foe = true; M.say('foe', true); } const L = Math.sign(B.a - B.b); if (L !== lead) { lead = L; if (Math.abs(B.a - B.b) > 0 && m.time > 120) m.ui.note(L > 0 ? 'You are ahead' : 'They are ahead', L > 0 ? '' : 'bad'); }
  }
  const won = B.a > B.b; m.vars.out = { taken: M.taken, left: B.a }; yield* M.end(won, mid, 90, Math.max(0, B.a) * 12);
}
/** Something with wheels at each base, for whoever gets there first. */
function* cars(M: Match, at?: Record<Side, Spot>): Script {
  if (!at) return; const m = M.m, s = m.sim, [x, z, yaw] = at[M.we]; let v: Vehicle | null = null, t = 0; while (!M.done) { if (!v || !v.alive) { if (!v || (t += 1) > 45) { t = 0; v = s.vehicle(LIGHT[M.we], x, z, yaw, { team: M.we, crewed: false, enter: true }); } } else if (v !== m.p.v && dist2(v.x, v.z, x, z) > 90 && dist2(v.x, v.z, m.p.s.x, m.p.s.z) > 80) { if ((t += 1) > 60) { s.drop(v); v = null; t = 0; } } else t = 0; yield 1; }
}
/** An armored vehicle for each side, that comes back a while after it is lost. */
function* tracks(M: Match, at: Record<Side, Spot>, foeTo: () => P2, ourTo: () => P2): Script {
  const m = M.m, s = m.sim; const run = function* (t: Side, first: number): Script { yield first; for (let n = 0; !M.done; n++) { const [x, z, yaw] = at[t], v = s.vehicle(TRACKS[t], x, z, yaw, { team: t, tag: 'sk', skill: t === M.we ? 1.6 : m.by([2.8, 2.2, 1.6, 1.25]) }); if (t === M.they) { v.hp *= m.by([.6, .75, 1, 1.1]); if (n === 0) M.say('track'); } while (v.alive && !M.done) { const [a, b] = t === M.we ? ourTo() : foeTo(); v.drive(s, a + s.rng.range(-6, 6), b + s.rng.range(-6, 6), .7); v.mode = 'attack'; for (let i = 0; i < 24 && v.alive && !M.done; i++) yield 1; } yield t === M.we ? 60 : m.by([110, 90, 70, 55]); } };
  m.go(run(M.we, 60)); m.go(run(M.they, m.by([130, 100, 75, 60])));
}

// ---- tanks
function* armor(m: Mission, f: Field): Script {
  const s = m.sim, F = f.armor!, M = new Match(m, f, 'armor'), we = M.we, they = M.they, R = s.rng, goal = 20; const kind: Record<Side, string[]> = { us: ['m1a2', 'm1a2', 'm1a2', 'bradley'], rir: ['rucky1', 'rucky1', 'qarraq', 'rucky1', 'qarraq'] }, mid: P2 = [(F.us[0] + F.rir[0]) / 2, (F.us[1] + F.rir[1]) / 2];
  const base = (t: Side, i: number): Spot => { const [x, z, yaw] = F[t], k = (i % 2 ? 1 : -1) * Math.ceil(i / 2) * 26; return [x + (i % 2) * 8 * Math.sign(x - mid[0]), z + k, yaw]; }; let T: Vehicle; const B = m.board = { a: 0, b: 0, max: goal, text: `First to ${goal}`, zones: [] } as NonNullable<Mission['board']>;
  const mount = () => { const [x, z, yaw] = base(we, 0); for (const v of s.vehicles) if (v !== T && dist2(v.x, v.z, x, z) < 9) if (!v.alive) s.drop(v); T = s.vehicle(kind[we][0], x, z, yaw, { team: we, name: we === 'us' ? 'TABLE ONE' : 'TAKE ONE', tag: 'me' }); T.tough = m.by([2.4, 2, 1.7, 1.4]) * (we === 'rir' ? 1.15 : 1); m.p.enter(T); m.p.kits = 2; };
  M.begin(); s.mates = null; mount(); M.home = () => base(we, 0); M.onBack = mount;
  // Trucks with tools in the back. They work for both sides.
  const fix = F.fix.map(([name, x, z], i) => { const v = s.vehicle(i % 2 ? 'rtruck' : 'ustruck', x + 7, z, 0, { team: 'civ', crewed: false, god: true, tag: 'fix' }); v.enter = false; m.label('fix' + i, 'Repairs', [x, s.height(x, z) + 3, z], 'friend'); s.support.crate(x + 3, z + 4, 3, { rockets: true }); return { name, x, z, by: null as Vehicle | null }; });
  interface Seat { v: Vehicle | null; t: number; k: string; think: number; i: number } const team = (t: Side, from: number): Seat[] => kind[t].slice(from).map((k, i) => ({ v: null, t: 0, k, think: 0, i: i + from })); const all: Record<Side, Seat[]> = { us: team('us', we === 'us' ? 1 : 0), rir: team('rir', we === 'rir' ? 1 : 0) };
  const field = (q: Seat, t: Side) => { const [x, z, yaw] = base(t, q.i); /* never from the same place twice */ const off = R.range(-1, 1) * 190, v = q.v = s.vehicle(q.k, x, z + off, yaw, { team: t, tag: t === we ? 'ally' : 'foe', skill: (t === we ? 2 : m.by([3, 2.3, 1.7, 1.3])) * (t === 'us' ? 1.3 : .85) }); v.stopD = 330; v.reach = 700; /* on this table, everybody's tanks are equally good */ v.tough = (t === they ? m.by([1.2, 1.5, 1.8, 2]) : 1.6) * (t === 'us' ? t === we ? .7 : .58 : t === we ? 1.6 : 2); q.think = 0; };
  for (const t of ['us', 'rir'] as Side[]) for (const q of all[t]) field(q, t); s.wing = all[we].slice(0, 2).map(q => q.v!);
  const foes = (t: Side) => s.vehicles.filter(v => v.alive && v.team === other(t) && v.def.tracked);
  M.score(0); m.goal('tanks', `Be the first to ${goal}`, { at: () => { const p = m.p.v ?? m.p.s, l = foes(we); if (T.hp < T.def.hp * .35) { const q = fix.reduce((a, b) => dist2(a.x, a.z, p.x, p.z) < dist2(b.x, b.z, p.x, p.z) ? a : b); return [q.x, s.height(q.x, q.z), q.z]; } if (!l.length) return null; const v = l.reduce((a, b) => dist2(a.x, a.z, p.x, p.z) < dist2(b.x, b.z, p.x, p.z) ? a : b); return [v.x, v.y + 1.5, v.z]; }, r: 260, hint: 'kill', n: () => [B.a, goal] });
  let lost = 0, kills = 0, back = false; m.on('vdie', q => { const v = q as Vehicle; if (M.done || !v.def.tracked) return; if (v.team === they) { B.a++; kills++; if (v.lastBy === T || (v.lastBy as unknown) === m.p.s) M.say('tkill'); } else if (v.team === we) { B.b++; if (v === T) { lost++; M.say('tlost'); } } });
  yield* M.open(mid, 260); m.ui.hint('Sabot is for tanks. Aim at the side when you can, and keep your own front to them.', 8); m.mood = 'auto'; m.timer = { label: we === 'us' ? 'left in the exercise' : 'until the light goes', t: 780, bad: 60 }; let foot = 0;
  while (B.a < goal && B.b < goal && m.timer!.t > 0) {
    yield .5; const p = m.p; if (!T!.alive || T!.tracks <= 0 && !p.v) { foot += .5; if (foot > 3.5 && !p.dead && !back) { back = true; m.black(true, 3); yield .5; if (!p.dead) { const [x, z, yaw] = base(we, 0); p.respawn(x, s.height(x, z), z, yaw); mount(); } m.black(false, 3); back = false; } } else foot = 0;
    for (const q of fix) { if (q.by && (!q.by.alive || dist2(q.by.x, q.by.z, q.x, q.z) > 40)) q.by = null; for (const v of s.vehicles) if (v.alive && v.def.tracked && v.team !== 'civ' && dist2(v.x, v.z, q.x, q.z) < 13 && Math.abs(v.v) < 1.6 && v.hp < v.def.hp) { v.hp = Math.min(v.def.hp, v.hp + v.def.hp * .045); if (v.tracks < 1) v.tracks = 1; if (v === p.v) { m.gauge = { label: 'Repairs', k: v.hp / v.def.hp, bad: 2 }; } } } if (m.gauge && (!p.v || p.v.hp >= p.v.def.hp || !fix.some(q => dist2(p.v!.x, p.v!.z, q.x, q.z) < 13))) m.gauge = null;
    for (const t of ['us', 'rir'] as Side[]) for (const q of all[t]) {
      const v = q.v; if (!v || !v.alive) { q.t += .5; if (q.t > (t === we ? 14 : m.by([20, 16, 13, 10]))) { q.t = 0; const old = s.wing.indexOf(v!); field(q, t); if (old >= 0) s.wing[old] = q.v!; } continue; } q.think -= .5; if (q.think > 0) continue; q.think = R.range(9, 15); if (s.wing.includes(v) && v.mode === 'follow') continue; const g = fix.find(a => a.by === v) ?? (v.hp < v.def.hp * .38 ? fix.find(a => !a.by) : undefined); if (g) { if (v.hp > v.def.hp * .85) g.by = null; else { g.by = v; if (dist2(v.x, v.z, g.x, g.z) > 9) v.drive(s, g.x, g.z, 1); continue; } }
      const l = foes(t); if (!l.length) continue; const e = l.reduce((a, b) => dist2(a.x, a.z, v.x, v.z) < dist2(b.x, b.z, v.x, v.z) ? a : b), a = yawOf(v.x - e.x, v.z - e.z) + (q.i % 2 ? .7 : -.7), D = Math.min(170, dist2(v.x, v.z, e.x, e.z) * .6); v.drive(s, e.x - Math.sin(a) * D, e.z - Math.cos(a) * D, .85); v.mode = 'attack';
    }
  }
  m.vars.out = { kills, lost }; yield* M.end(B.a > B.b, [m.p.s.x, m.p.s.z], 60, B.a * 90);
}

// ---- one place, eight waves
interface Aid { id: string; name: string; act: () => void }
function* hold(m: Mission, f: Field): Script {
  const s = m.sim, F = f.hold!, M = new Match(m, f, 'hold'), we = M.we, they = M.they, R = s.rng, [cx, cz] = F.at, cy = s.height(cx, cz), need = 8; let line = 1, wave = 0, live: Squad[] = [], cavalry: Vehicle[] = [], ours: Squad[] = [];
  const near = (r: number): Spot => { for (let i = 0; i < 20; i++) { const a = R.range(0, 6.28), c = s.nav.snap(cx + Math.cos(a) * r, cy, cz + Math.sin(a) * r, 3); if (c && Math.abs(c[1] - cy) < 2.5) return [c[0], c[2], F.yaw]; } return [cx, cz, F.yaw]; }; const { x: px, z: pz } = m.p.s;
  M.begin(); M.home = () => near(6); M.mates(4, px, pz); s.mates!.order({ mode: 'hold', x: cx, z: cz, r: 12 }); M.onBack = () => { line = Math.max(.05, line - .07); };
  const post = (n: number, at: P2, mg = 0) => { const q = m.post(we, n, at[0], at[1], { r: 9, spread: 4, skill: 1.4, mg, hp: 110, yaw: yawOf(at[0] - cx, at[1] - cz) }); q.canBreak = false; ours.push(q); return q; }; post(3, F.posts[0]); post(3, F.posts[1]); if (m.diff < 2) post(3, F.posts[2]);
  const crates = F.crates.map(([x, z]) => s.support.crate(x, z, 5, { rockets: true })); s.support.give(CALL[we][0], 1); s.support.give('smoke', 1);
  const B = m.board = { a: 0, b: 0, max: need, text: '', plain: true, zones: [{ id: '★', name: F.name, x: cx, y: cy, z: cz, r: F.r, own: 1, k: 0, hot: false }] } as NonNullable<Mission['board']>, Z = B.zones[0]; m.board = null;
  const alive = () => live.reduce((n, q) => n + q.m.filter(a => a.alive && !a.surr).length, 0) + cavalry.filter(v => v.alive).length;
  const AID: Aid[] = [
    { id: 'men', name: 'Six more people', act: () => { ours = ours.filter(q => q.alive); const l = [...F.posts].sort((a, b) => ours.filter(q => q.m.some(c => c.alive && dist2(c.x, c.z, ...a) < 14)).length - ours.filter(q => q.m.some(c => c.alive && dist2(c.x, c.z, ...b) < 14)).length); post(3, l[0]); post(3, l[1]); M.mates(4, ...(near(5).slice(0, 2) as P2)); s.mates!.order({ mode: 'hold', x: cx, z: cz, r: 12 }); } },
    { id: 'mg', name: 'Two machine gun teams', act: () => { post(2, F.posts[R.int(0, F.posts.length - 1)], 2); post(2, F.posts[R.int(0, F.posts.length - 1)], 2); } },
    { id: 'big', name: we === 'us' ? 'Artillery, twice' : 'Raqrain, twice', act: () => s.support.give(CALL[we][0], 2) },
    { id: 'air', name: we === 'us' ? 'Two A-10 passes' : 'The Glorious Air Wing, twice', act: () => s.support.give(CALL[we][2], 2) },
    { id: 'rock', name: 'Rockets and grenades', act: () => { const c = near(5); s.support.crate(c[0], c[1], 6, { rockets: true }); m.p.frags = Math.max(m.p.frags, 6); s.support.stock(); } },
    { id: 'med', name: 'A medic and a quiet minute', act: () => { line = Math.min(1, line + .35); m.p.dressings = 5; m.p.revives += 2; for (const q of s.soldiers) if (q.team === we && q.alive) { q.hp = q.max; if (q.down > 0) s.reviveSoldier(q); } } },
  ];
  M.score(0); const G = m.goal('hold', we === 'us' ? `Hold ${F.name.toLowerCase()}` : `Do not leave ${F.name.toLowerCase()}`, { at: () => { const l = alive(); if (l > 0 && l < 7) { const n = nearest(m, live); if (n) return n; const v = cavalry.find(q => q.alive); if (v) return [v.x, v.y + 1.5, v.z]; } return [cx, cy, cz]; }, r: 14, hint: 'go', label: '', n: () => [Math.min(need, wave), need] });
  yield* M.open([cx, cz], 90); m.board = B; m.mood = 'auto'; m.go(function* () { let warned = -99; for (; !M.done;) { yield .5; const few = alive(); G.hint = few > 0 && few < 7 ? 'kill' : 'go'; G.label = few > 0 && few < 7 ? 'The last of them' : ''; let a = 0, b = 0; for (const q of s.soldiers) if (q.up && !q.surr && !q.ghost && Math.abs(q.y - cy) < 7 && dist2(q.x, q.z, cx, cz) < F.r) { if (q.team === they) b++; else if (q.team === we) a++; } Z.hot = b > 0; Z.k = 1 - line; if (b) { line = Math.max(0, line - (b > a ? .010 : .0045) * Math.min(5, b) * m.by([.7, 1, 1.2, 1.4])); if (line < .6 && m.time - warned > 40) { warned = m.time; M.say('weak', true); } } m.gauge = { label: we === 'us' ? 'The line' : 'The set', k: line, bad: -.35 }; } }());
  yield 2; let endless = false; m.ui.hint('Enemies inside the line wear it down. Your squad holds with you: give them orders with the command wheel.', 8); yield 5;
  for (wave = 0; ;) {
    const w = wave, size = Math.round((m.by([7, 10, 13, 16]) + w * m.by([1.5, 2.3, 3, 3.6])) * m.crowd), ways = [...F.from].sort(() => R.next() - .5).slice(0, w < 2 ? 1 : w < 5 ? 2 : 3); live = live.filter(q => q.m.some(a => a.alive)); cavalry = cavalry.filter(v => v.alive); const last = wave === need - 1 && !endless; B.text = endless ? `Wave ${w + 1}` : `Wave ${w + 1} of ${need}`; M.say(last ? 'last' : 'wave', true); m.ui.big(last ? 'The last wave' : `Wave ${wave + 1}`, `From the ${ways.map(q => q[0]).join(' and the ')}`, 'bad');
    /* as close as they can get without anybody watching them appear */ const way = ([, x0, z0]: [string, number, number]): P2 => { for (const q of [.68, .8, .92, 1, 1.15, 1.3]) { const x = cx + (x0 - cx) * q, z = cz + (z0 - cz) * q; if (dist2(x, z, m.p.s.x, m.p.s.z) < 62 || seen(m, x, z) || (s.nav.zoneAt(x, z) && !s.nav.snap(x, s.height(x, z), z, 3))) continue; return [x, z]; } return [x0, z0]; };
    const push = (n: number, k: number) => { const [x, z] = way(ways[k % ways.length]), q = s.squad(they, n, x, z, { spread: 7, mg: w > 2 && R.chance(.5) ? 1 : 0, dmr: w > 3 && R.chance(.25) ? 1 : 0, hp: 100, skill: m.by([2.1, 1.6, 1.3, 1.1]) }); q.canBreak = false; q.order({ mode: 'attack', x: cx, z: cz, r: F.r * .6 }); live.push(q); };
    let left = size; for (let k = 0; left > 0; k++) { const n = left > 7 ? 5 : left; push(n, k); left -= n; if (left > 0) yield* m.until(() => alive() < m.by([7, 9, 13, 18]), 14); if (line <= 0) break; }
    if (F.tracks && w >= 3 && (w % 2 === 1 || endless)) { const [, x, z] = ways[0], c = 1.35, v = s.vehicle(w >= 5 ? TRACKS[they] : LIGHT[they], cx + (x - cx) * c, cz + (z - cz) * c, yawOf(cx - x, cz - z), { team: they, tag: 'sk', skill: m.by([2.8, 2.2, 1.6, 1.25]) }); v.hp *= m.by([.6, .75, 1, 1.1]); v.drive(s, cx + (x - cx) * .32, cz + (z - cz) * .32, .6); v.mode = 'attack'; cavalry.push(v); M.say('track'); }
    /* the last few join whoever comes next */ const few = last || endless ? 0 : 2; let t = 0, thin = 0; while (alive() > few && line > 0 || thin < 6 && alive() > 0 && line > 0) { if (alive() <= few) thin += .5; yield .5; t += .5; if (t >= 30 && t % 15 === 0) for (const q of live) for (const a of q.m) if (a.alive && R.chance(t > 60 ? 1 : .5)) a.order = { mode: 'attack', x: cx + R.range(-7, 7), z: cz + R.range(-7, 7), r: 5, push: true }; /* nobody is left standing behind a wall for ever */ if (t > 100 && alive() < 3 && !cavalry.some(v => v.alive)) { for (const q of live) for (const a of q.m) if (a.alive && !seen(m, a.x, a.z)) a.removed = true, a.alive = false; } if (t > 150) for (const v of cavalry) if (v.alive && !seen(m, v.x, v.z)) s.drop(v); }
    if (line <= 0) break; wave++; M.score(150 + wave * 40, `Wave ${wave} stopped`); line = Math.min(1, line + .3); for (const c of crates) c.n = Math.min(5, c.n + 2); if (m.p.revives < s.diff.revives) m.p.revives++;
    if (wave >= need && !endless) { let on = -1; const j = m.go(function* () { on = yield* m.ask(we === 'us' ? 'The line held. That was the whole exercise.' : 'That was the last scene.', [we === 'us' ? 'Call it a day' : 'Cut', 'Keep going until it breaks'], 0); }()); yield* m.until(() => on >= 0, 25); if (on < 0) { m.stop(j); m.choice = null; } if (on !== 1) break; endless = true; M.say('more', true); }
    else M.say('rest', true);
    const crowd = ours.reduce((n, q) => n + q.m.filter(a => a.alive).length, 0) > 12, l = AID.filter(q => !crowd || q.id !== 'men' && q.id !== 'mg').sort(() => R.next() - .5).slice(0, 3); const b = Math.max(0, l.findIndex(q => q.id === 'men')); let got = -1; const j = m.go(function* () { got = yield* m.ask('One thing before the next wave', l.map(q => q.name), b); }()); m.timer = { label: 'until the next wave', t: m.by([32, 28, 24, 20]), bad: 6 }; yield () => got >= 0 || m.timer!.t <= 0; if (got < 0) { m.stop(j); m.choice = null; got = b; } l[got].act(); m.ui.note(l[got].name); if (m.timer!.t > 9) m.timer!.t = 9; yield () => m.timer!.t <= 0; m.timer = null;
  }
  m.vars.out = { waves: wave }; const won = wave >= need; if (won) wave = Math.max(wave, need); yield* M.end(won, [cx, cz], 70, wave * 120);
}

// ---- the list
const RUN: Record<Mode, (m: Mission, f: Field) => Script> = { sectors, armor, hold };
export const modes = (f: Field) => (['sectors', 'armor', 'hold'] as Mode[]).filter(k => f[k]);
const make = (f: Field, mode: Mode, side: Side): MissionDef => ({
  id: `sk-${f.id}-${mode}-${side}`, side, skirmish: true, voice: 'sk', no: '', title: f.name, chapter: MODES[mode].name, who: side === 'us' ? 'Range Control' : 'Ministry film unit', role: side === 'us' ? 'sand table exercise' : 'the corrected war', place: f.place, date: 'Skirmish', map: f.map, packs: ['armor', 'wheeled', 'air', ...f.packs], minutes: mode === 'hold' ? 'About 12 minutes' : 'About 10 minutes', art: 'sk_' + f.id, hud: side === 'us' ? 'std' : 'ministry', music: side === 'us' ? 'us' : 'rir', team: side,
  blurb: f.about[side], ambient: { loops: [['wind', .22]] }, kit: mode === 'armor' ? [] : side === 'us' ? ['m4a1', 'm249', 'm14', 'tavor'] : ['rq47', 'raqqat', 'longrucky', 'qirq'], loadout: side === 'us' ? { a: 'm4a1', b: 'm9', c: 'at4', frags: 3, smokes: 2 } : { a: 'rq47', b: 'supreme', c: 'fist', frags: 3, smokes: 2 }, begin: m => { const at = mode === 'hold' ? [...f.hold!.at, 0] as Spot : mode === 'armor' ? f.armor![side] : f.sectors![side][1]; m.player(...at); }, tips: [MODES[mode].rules], challenges: [],
  brief: { kind: side, view: { lat: f.lat, lon: f.lon, span: 6 }, points: [{ name: f.name, lat: f.lat, lon: f.lon, at: 0, k: 'target' }], arrows: [], lines: [SAY[side][f.id][0][0], SAY[side][mode][0][0]] },
  stages: [{ id: mode, name: MODES[mode].name, run: m => RUN[mode](m, f) }],
});
export const SKIRMISH: Record<string, MissionDef> = Object.fromEntries(FIELDS.flatMap(f => modes(f).flatMap(k => (['us', 'rir'] as Side[]).map(s => make(f, k, s)))).map(d => [d.id, d]));
