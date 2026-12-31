/** Runs a mission: scripts, objectives, dialogue, cutscenes, checkpoints and the result. Contains no graphics, so tests can play missions too. */
import { layOut } from './finds';
import type { Find } from '../missions/finds';
import type { Period } from '../ui/ministry';
import { clamp, dist2, lerp } from '../core/math';
import { DIFFS, GUNS, hostile, LEVEL, type Team } from '../sim/defs';
import type { Player } from '../sim/player';
import { Player as PlayerC } from '../sim/player';
import type { Sim } from '../sim/sim';
import { Gun, type Soldier } from '../sim/soldier';
import type { Squad } from '../sim/squad';
import type { Vehicle } from '../sim/vehicle';
import { Scene } from './scene';
import { PACKS, type Checkpoint, type Kit, type Result } from './store';

/** What a script can wait for: seconds, or something becoming true. */
export type Wait = number | (() => unknown);
export type Script = Generator<Wait, void, unknown>;
export type P3 = [number, number, number];
export type Hint = 'go' | 'use' | 'clear' | 'drive' | 'kill' | 'wait' | 'mark';
export interface Goal { id: string; text: string; opt: boolean; state: 'on' | 'done' | 'failed'; at?: () => P3 | null; r: number; hint: Hint; n?: () => [number, number]; label?: string; t: number; /** What a tester without eyes should point the laser at. */ bot?: () => P3 | null }
export interface GoalOpts { opt?: boolean; at?: P3 | (() => P3 | null); r?: number; hint?: Hint; n?: () => [number, number]; label?: string; quiet?: boolean; bot?: () => P3 | null }
export interface Label { id: string; at: () => P3; text: string; k: 'friend' | 'info' | 'liberated' | 'danger' | 'army' | /** Something to pick up. */ 'find' }
/** What the command wheel offers in place of the usual six orders. `on` gets the entry and the point that the player looks at. */
export interface Wheel { items: { id: string; short: string; name: string; /** A second line in the middle: what they are doing. */ sub?: () => string; /** Cannot be picked now. */ off?: () => boolean }[]; on(id: string, x: number, y: number, z: number): void; /** What the tests would order just now. */ bot?: () => [string, P3] | null }
/** Two numbers at the top of the screen, and the places they are fighting for. `own` is 1 for ours and -1 for theirs; `k` says how far a flag has been pulled the other way. */
export interface Board { a: number; b: number; max: number; /** Words in the middle instead of the places. */ text?: string; /** No numbers, only the words. */ plain?: boolean; zones: { id: string; name: string; x: number; y: number; z: number; r: number; own: number; k: number; hot: boolean }[] }
export interface Line { who: string; text: string; t: number; dur: number; x?: () => P3 }
export interface CamShot { from: P3 | (() => P3); to?: P3 | (() => P3); look: P3 | (() => P3); lookTo?: P3 | (() => P3); fov?: number; fovTo?: number; d: number; roll?: number; ease?: 'io' | 'lin' | 'out' }
export interface Challenge { id: string; text: string; test(m: Mission): boolean }
export interface Brief { kind: 'us' | 'rir'; lines: [who: string, text: string][]; /** What the news adds because of something the player did earlier. */ more?: (past: Record<string, Record<string, any>>) => [who: string, text: string][]; arrows: { side: 'us' | 'rir'; pts: [lat: number, lon: number][]; at: number }[]; points: { name: string; lat: number; lon: number; at: number; k?: 'base' | 'target' | 'city' }[]; view: { lat: number; lon: number; span: number } }
export interface MissionDef {
  id: string; side: 'us' | 'rir'; /** Not part of the story: never saved halfway, and nobody stays dead. */ skirmish?: boolean; /** Whose recordings it uses, when not its own. */ voice?: string; /** A side operation: listed on its own, and nothing waits for it. */ op?: boolean; no: string; title: string; chapter: string; who: string; role: string; place: string; date: string; map: string; /** Some missions leave their first map behind. */ map2?: { from: number; /** The last stage there. */ to?: number; map: string }; /** And once more, for a mission that goes down and comes up somewhere else. */ /** One map for each stage, for missions that need more than three. */ maps?: string[]; map3?: { from: number; /** The last stage there. */ to?: number; map: string }; packs: string[]; minutes: string; blurb: string; /** 'none': no weapons, no markers, no score. */ hud: 'std' | 'ministry' | 'none'; /** What the Ministry admits to. In May there are no losses; by July they are 'volunteers for heaven'. */ period?: Period; /** With 'none': shows where to go all the same. */ guide?: boolean; /** What the Ministry's news ticker adds during this mission. */ ticker?: string[]; music: string; ambient: { loops: [string, number][] }; brief: Brief; challenges: Challenge[]; tips: string[]; art: string;
  /** Nobody here speaks Ririqian, so the subtitles do not either. */ foreign?: boolean; team: Team; stages: { id: string; name: string; /** Somebody else, or somewhere else: the world is set up again, instead of carrying on from where the player stands. */ fresh?: boolean; run(m: Mission): Script }[]; /** Builds the world as it should look at the start of a stage. */ begin(m: Mission, stage: number): void;
  /** Rifles offered before the mission, best fit first. Empty when the kit is fixed. */ kit: string[];
  /** Below 1 for missions that should go easy on people: fewer and less accurate enemies. */ ease?: number;
  loadout: { a: string | null; b: string | null; c: string | null; frags?: number; smokes?: number; /** No say in what to bring. */ fixed?: boolean; /** Screwed onto everything that is handed out. */ att?: string[] };
}
export const mapAt = (d: MissionDef, stage: number) => d.maps ? d.maps[Math.min(stage, d.maps.length - 1)] : d.map3 && stage >= d.map3.from && stage <= (d.map3.to ?? 99) ? d.map3.map : d.map2 && stage >= d.map2.from && stage <= (d.map2.to ?? 99) ? d.map2.map : d.map;
/** What the mission needs from the interface. Tests pass a silent one. */
import type { Form } from './form';
export interface Ui { say(l: Line): void; hush(): void; goal(g: Goal, k: 'new' | 'done' | 'failed' | 'update'): void; note(text: string, k?: string): void; title(a: string, b: string, c: string): void; /** A line or two in the middle of a dark screen, for endings. Also shows during cutscenes. */ card(a: string, b?: string, d?: number): void; /** Something to read, held up to the light: a picture from the sign sheets, or null to put it away. */ paper(img: string | null, side?: 'left' | 'right'): void; big(text: string, sub?: string, k?: string): void; checkpoint(): void; music(k: string): void; dur(who: string, text: string): number; sound(n: string, x?: number, y?: number, z?: number, v?: number): void; hint(text: string, d?: number): void; over(m: Mission): void; /** The next stage happens somewhere else. */ travel(c: Checkpoint): void; /** Something to keep: a poster or a letter. */ find(f: Find): void }
export const SILENT: Ui = { say() { }, hush() { }, goal() { }, note() { }, title() { }, card() { }, paper() { }, big() { }, checkpoint() { }, music() { }, dur: (_, t) => .5 + t.length / 15, sound() { }, hint() { }, over() { }, travel() { }, find() { } };
class Task { wait: Wait | null = null; dead = false; constructor(public g: Script, public cut = false) { } }
const val = (p: P3 | (() => P3)) => typeof p === 'function' ? p() : p;
const eases = { lin: (t: number) => t, io: (t: number) => t * t * (3 - 2 * t), out: (t: number) => 1 - (1 - t) ** 3 };

export class Mission {
  /** Posters and letters that are lying around, and how to take each of them away. */ finds = new Map<string, () => void>();
  stage = 0; vars: Record<string, any> = {}; goals: Goal[] = []; labels: Label[] = []; line: Line | null = null; state: 'run' | 'dead' | 'fail' | 'won' | 'travel' = 'run'; why = ''; cam: { x: number; y: number; z: number; tx: number; ty: number; tz: number; fov: number; roll: number } | null = null; inCut = false; skipping = false; letterbox = 0; fade = 0; fadeTo = 0; fadeK = 2; cheated = false; mood: string | number = 'auto'; time = 0; heat = 0; crew: Record<string, Soldier> = {}; fell: Record<string, boolean> = {}; last: Checkpoint | null = null; base: Record<string, number> = {};
  private tasks: Task[] = []; private busy = false; private wasGod = false; result: Result | null = null; onCheckpoint?: (c: Checkpoint) => void; private stops: (() => void)[] = []; safe = true;
  private map = ''; kit: Kit | null = null; scene: Scene;
  /** In a skirmish nobody stays dead. True when the mission takes care of it. */ onDeath: (() => boolean) | null = null; /** The score of a skirmish. */ board: Board | null = null; /** How a skirmish ended. */ scored: { won: boolean; pts: number } | null = null;
  constructor(public def: MissionDef, public sim: Sim, public ui: Ui = SILENT, diff = 1) { sim.diff = DIFFS[diff]; this.scene = new Scene((x, z) => sim.height(x, z)); this.stops.push(sim.on(e => { if (e.t === 'dead' && this.state === 'run') { if (this.onDeath?.()) return; this.state = 'dead'; this.why = e.w?.from ? `Killed by ${e.w.from}` : e.w?.kind === 'fall' ? 'The ground was further away than it looked' : 'Killed in action'; ui.over(this); } if (e.t === 'fail') { if (def.skirmish) { ui.note(e.m, 'bad'); sim.ff = 0; this.p.die(null); } else this.fail(e.m); } if (e.t === 'careful') ui.note(e.m || 'Check your fire! Civilians!', 'bad'); if (e.t === 'die' && e.s.name && this.crew[e.s.role]) { this.fell[e.s.role] = true; } })); }
  get diff() { return DIFFS.indexOf(this.sim.diff); }
  /** Four numbers from easiest to hardest, read at where the chosen difficulty stands between them. Whole numbers stay whole. */
  by(l: readonly [number, number, number, number]): number { const k = LEVEL[this.diff], i = Math.max(0, Math.min(2, Math.floor(k))), v = l[i] + (l[i + 1] - l[i]) * (k - i); if (!l.every(Number.isInteger)) return k < 0 && v * l[0] <= 0 ? l[0] : v; const n = Math.round(v); return k < 0 && n * l[0] <= 0 ? l[0] : n; }
  get p(): Player { return this.sim.player!; }
  // ---- starting and saving
  /** Begins at a checkpoint, or at the start. */
  start(c: Checkpoint | null = null, stage = 0) {
    const d = this.def; this.stage = stage; if (c) { this.stage = c.stage; this.vars = structuredClone(c.vars); this.cheated = c.cheated; this.fell = Object.fromEntries(Object.entries(c.mates).map(([k, v]) => [k, !v])); this.base = { ...c.stats }; } this.map = mapAt(d, this.stage); d.begin(this, this.stage); this.sim.support.stock(); const p = this.p; if (c) {
      if (!p.v) { p.slots = c.slots.map(s => { if (!s) return null; const g = new Gun(GUNS[s.id], s.spare); g.mag = s.mag; g.att = [...s.att]; return g; }); p.cur = p.slots[c.cur] ? c.cur : Math.max(0, p.slots.findIndex(q => q)); p.s.gun = p.gun; } p.frags = Math.max(c.frags, 1); p.smokes = c.smokes; p.dressings = Math.max(c.dressings, 1); p.segs = Math.max(c.segs, 3); p.s.hp = p.segs * 25; p.kits = c.kits; for (const s of c.support) if (s.n > 0) this.sim.support.give(s.id, s.n); this.sim.events.length = 0; for (const g of c.goals) this.goals.push({ id: g.id, text: g.text, opt: g.opt, state: g.state as Goal['state'], r: 5, hint: 'go', t: 0 }); this.sim.stats = { ...this.sim.stats, ...c.stats }; } else { this.equip(p); }
    this.last = this.snap(); this.onCheckpoint?.(this.last); const self = this; this.go((function* (): Script { for (; self.stage < d.stages.length; self.stage++) { self.vars.cp = self.stage; if (mapAt(d, self.stage) !== self.map || d.stages[self.stage].fresh && self.stage > (c?.stage ?? stage)) { self.last = self.snap(); self.state = 'travel'; self.onCheckpoint?.(self.last); self.ui.travel(self.last); return; } if (self.stage > (c?.stage ?? stage)) { self.last = self.snap(); self.onCheckpoint?.(self.last); self.ui.checkpoint(); } layOut(self); yield* d.stages[self.stage].run(self); if (self.state !== 'run') return; } self.win(); })());
  }
  snap(): Checkpoint { const p = this.p; return { mission: this.def.id, stage: this.stage, vars: structuredClone(this.vars), diff: this.diff, slots: p.slots.map(g => g && { id: g.def.id, mag: g.mag, spare: g.spare, att: [...g.att] }), cur: p.cur, frags: p.frags, smokes: p.smokes, dressings: p.dressings, segs: p.segs, kits: p.kits, mates: Object.fromEntries(Object.keys(this.crew).map(k => [k, !this.fell[k]])), support: this.sim.support.list.map(s => ({ id: s.id, n: s.n })), stats: { ...this.sim.stats }, goals: this.goals.filter(g => g.state !== 'on' || g.opt).map(g => ({ id: g.id, text: g.text, state: g.state, opt: g.opt })), cheated: this.cheated, when: Date.now() }; }
  /** Saves in the middle of a stage. The mission must be able to pick up from its variables. */
  save() { if (this.state !== 'run') return; this.last = this.snap(); this.onCheckpoint?.(this.last); this.ui.checkpoint(); }
  player(x: number, z: number, yaw = 0, o: { mask?: number; y?: number } = {}) { const s = this.sim.man(this.def.team, x, z, { yaw, y: o.y, name: this.def.who }); if (o.mask !== undefined) s.mask = o.mask; const p = new PlayerC(this.sim, s); this.equip(p); return p; }
  /** Hands out the mission's weapons, or what the player picked instead. */
  private equip(p: Player) {
    const L = this.def.loadout, k = this.kit, own = !!k && this.def.kit.length > 0; p.give(own && this.def.kit.includes(k.a) ? k.a : L.a, L.b, L.c); if (own && k.att && p.slots[0]) p.slots[0].att = [k.att]; if (L.att) for (const g of p.slots) if (g && g.def.cls !== 'launcher') g.att = [...new Set([...g.att, ...L.att])]; p.frags = L.frags ?? 3; p.smokes = L.smokes ?? 2; if (!own || L.fixed) return;
    const g = PACKS.find(q => q.id === (k.pack ?? ''))?.give; if (!g) return; const [a, , c] = p.slots; if (g.mags && a) a.spare += a.def.cls === 'mg' ? a.def.mag : a.def.mag * g.mags; if (g.rockets && c) c.spare += g.rockets; p.frags += g.frags ?? 0; p.smokes += g.smokes ?? 0; p.dressings += g.dressings ?? 0;
  }
  /** A squadmate with a name. Anyone who died before the checkpoint stays dead. */
  mate(role: string, x: number, z: number, o: Parameters<Sim['man']>[3] = {}): Soldier | null { if (this.fell[role]) return null; const s = this.sim.man(this.def.team, x, z, { vital: true, role, hp: 160, skill: .8, ...o }); this.crew[role] = s; if (this.sim.mates) this.sim.mates.add(s); return s; }
  // ---- scripts
  go(g: Script, cut = false) { const t = new Task(g, cut); this.tasks.push(t); return t; }
  stop(t: Task | null | undefined) { if (t) t.dead = true; }
  step(dt: number) {
    this.time += dt; const sk = this.skipping; if (this.line) { this.line.t += dt * (sk ? 100 : 1); if (this.line.t >= this.line.dur) this.line = null; } this.heat = Math.max(0, this.heat - dt); this.fade += clamp(this.fadeTo - this.fade, -dt * this.fadeK, dt * this.fadeK); this.letterbox += clamp((this.inCut ? 1 : 0) - this.letterbox, -dt * 2.4, dt * 2.4); for (const g of this.goals) g.t += dt;
    this.scene.step(dt); this.boarding(dt); if (this.timer && this.state === 'run' && !this.inCut) this.timer.t = Math.max(0, this.timer.t - dt);
    if (this.state === 'dead' || this.state === 'fail' || this.state === 'travel') return; this.busy = true; for (const t of [...this.tasks]) { if (t.dead) continue; for (let guard = 0; guard < 400; guard++) { const w = t.wait; if (typeof w === 'number') { t.wait = this.skipping && t.cut ? 0 : w - dt * (guard ? 0 : 1); if (t.wait > 0) break; } else if (w && !w()) break; this.now = t; const r = t.g.next(); if (r.done) { t.dead = true; break; } t.wait = r.value ?? 0; if (typeof t.wait === 'number' && t.wait <= 0 && !(this.skipping && t.cut)) { t.wait = 1e-4; break; } } } this.busy = false; this.tasks = this.tasks.filter(t => !t.dead);
  }
  /** The screen of the remote control: what its buttons do and how the machine feels. */ pad: { mood: string; low?: boolean; b: { n: number; label: string; k: number; off?: boolean }[]; drop?: [number, number, number] | null; static?: number } | null = null;
  /** Somebody is filming: the frame around the picture, which take it is, and what is wrong with it. */ film: { take: number; ok: boolean; why: string; /** Instead of the number of the take. */ name?: string } | null = null;
  /** A bar on screen: dose, breath, suspicion. Red above `bad`; a negative `bad` makes it a health bar that turns red below. */ gauge: { label: string; k: number; bad?: number } | null = null; /** Other people to command. */ wheel: Wheel | null = null; /** Silences what the mission normally sounds like in the background. */ hushed = false; /** Counts down on screen. */ timer: { label: string; t: number; bad?: number } | null = null; /** What happened in earlier missions: choices, and who fell. */ past: Record<string, Record<string, any>> = {}; /** Groups that climb into the player's vehicle besides the squad. */ riders: Squad[] = [];
  /** Sounds that keep going until the script takes them away. */ loops: { id: string; n: string; v: number; rate?: number; at?: P3 | (() => P3); ref?: number; max?: number }[] = []; loop(id: string, n: string, v: number, o: { rate?: number; at?: P3 | (() => P3); ref?: number; max?: number } = {}) { this.loops = this.loops.filter(l => l.id !== id); if (v > 0) this.loops.push({ id, n, v, ...o }); }
  /** At the levers of a machine that a script moves: what the tests would press just now. */ helm: { mx: number; mz: number } | null = null;
  /** Something to say, picked with the number keys. The tests take `best`. */ choice: { title: string; l: string[]; best: number; got: number } | null = null;
  /** Waits for an answer and returns its place in the list. */
  *ask(title: string, l: string[], best = 0): Generator<Wait, number, unknown> { yield () => !this.line; /* a question ends the skipping: nobody else can answer it */ if (this.inCut) this.skipping = false; const c = this.choice = { title, l, best, got: -1 }; yield () => c.got >= 0; this.choice = null; this.ui.sound('tap'); return c.got; }
  /** A sheet of paper on the desk, waiting to be filled in: see ui/form.ts. */ form: Form | null = null;
  *fill<T extends Form>(f: T): Generator<Wait, T, unknown> { yield () => !this.line; this.form = f; yield () => f.done; yield .75; this.form = null; yield .4; return f; }
  private boardT = 0;
  /** Squadmates climb into the player's car or truck, and out again. */
  private boarding(dt: number) {
    const v = this.sim.player?.v, all = [...(this.sim.mates?.m ?? []), ...this.riders.flatMap(q => q.m)]; if (!all.length) return; for (const s of all) { const t = s.seat; if (!t) continue; if (!s.alive) { s.seat = null; continue; } s.x = t.v.x; s.y = t.v.y + .4; s.z = t.v.z; s.vx = s.vz = 0; if ((t.v === v || t.v.tag === 'bus') && t.v.alive) continue; t.v.riders = t.v.riders.filter(r => r !== s); s.seat = null; const a = t.v.yaw + (t.i % 2 ? 1 : -1) * 1.57, w = this.sim.world.solids, x = t.v.x - Math.sin(a) * (t.v.half[0] + 1 + t.i * .3), z = t.v.z - Math.cos(a) * (t.v.half[0] + 1 + t.i * .3) + t.i * .7; s.x = x; s.z = z; s.y = w.floor(x, z, t.v.y + 1.6, 4, t.v); s.path = null; }
    this.boardT -= dt; if (this.boardT > 0 || !v || v.def.tracked || v.def.type === 'aa') return; this.boardT = .4; const N = v.def.type === 'truck' ? Math.max(4, v.def.seats) : v.def.seats; for (const s of all) { if (s.seat || !s.up || v.speed > 5 || s.order.mode !== 'follow') continue; if (dist2(s.x, s.z, v.x, v.z) > 9) continue; const used = new Set(v.riders.map(r => r.seat?.i)); let i = v.def.type === 'truck' ? 0 : 1; while (used.has(i)) i++; if (i >= N + (v.def.type === 'truck' ? 0 : 1)) break; s.seat = { v, i }; s.path = null; s.tgt = null; s.stance = 0; v.riders.push(s); break; }
  }
  /** How many squadmates are on board. */
  get aboard() { return this.sim.mates?.m.filter(s => s.seat).length ?? 0; }
  /** Waits until the condition holds or time runs out. */
  *until(f: () => unknown, max = 1e9): Script { const t0 = this.time; yield () => f() || this.time - t0 > max; }
  // ---- objectives
  goal(id: string, text: string, o: GoalOpts = {}): Goal { let g = this.goals.find(q => q.id === id); const at = o.at && typeof o.at !== 'function' ? (() => o.at as P3) : o.at as (() => P3 | null) | undefined; if (g) { Object.assign(g, { text, at, state: 'on', n: o.n, bot: o.bot, label: o.label, hint: o.hint ?? g.hint, r: o.r ?? g.r, t: 0 }); if (!o.quiet) this.ui.goal(g, 'update'); return g; } g = { id, text, opt: !!o.opt, state: 'on', at, r: o.r ?? 5, hint: o.hint ?? 'go', n: o.n, bot: o.bot, label: o.label, t: 0 }; this.goals.push(g); if (!o.quiet) this.ui.goal(g, 'new'); return g; }
  done(id: string) { const g = this.goals.find(q => q.id === id); if (!g || g.state !== 'on') return; g.state = 'done'; g.t = 0; this.ui.goal(g, 'done'); }
  failGoal(id: string) { const g = this.goals.find(q => q.id === id); if (!g || g.state !== 'on') return; g.state = 'failed'; g.t = 0; this.ui.goal(g, 'failed'); }
  drop(id: string) { this.goals = this.goals.filter(q => q.id !== id); }
  isDone(id: string) { return this.goals.find(q => q.id === id)?.state === 'done'; }
  label(id: string, text: string, at: P3 | (() => P3), k: Label['k'] = 'info') { this.labels = this.labels.filter(l => l.id !== id); this.labels.push({ id, text, k, at: typeof at === 'function' ? at : () => at }); }
  unlabel(id: string) { this.labels = this.labels.filter(l => l.id !== id); }
  // ---- speech
  /** Whoever is speaking keeps the floor for a moment after each line, so that two conversations never mix. */ private now: Task | null = null; private floor: Task | null = null; private floorT = 0; private free(me: Task | null) { return !this.line && (!this.floor || this.floor === me || this.floor.dead || this.time > this.floorT); }
  /** Speaks one line and waits for it to end. Lines never talk over each other. */
  *say(who: string, text: string, o: { gap?: number; at?: Soldier | P3 | (() => P3) } = {}): Script { const me = this.now; yield () => this.free(me); if (this.skipping) return; const pt = Array.isArray(o.at) ? o.at : null, at = pt ? undefined : (o.at as Soldier | (() => P3) | undefined) ?? this.crew[who]; const l: Line = { who, text, t: 0, dur: this.ui.dur(who, text), x: pt ? () => pt : at ? (typeof at === 'function' ? at : () => [at.x, at.y + 1.6, at.z]) : undefined }; this.line = l; this.floor = me; this.floorT = 1e9; const s = at && typeof at !== 'function' ? at : null; if (s && s.anim === 'none' && s.speed < .5 && !s.tgt) { s.anim = 'talk'; } this.ui.say(l); yield () => this.line !== l; if (this.floor === me) this.floorT = this.time + (o.gap ?? .22) + .4; if (s && s.anim === 'talk') s.anim = 'none'; yield o.gap ?? .22; }
  /** A conversation. Every entry is [who, line] or a pause. */
  *talk(l: ([string, string] | number)[]): Script { for (const q of l) { if (typeof q === 'number') yield q; else yield* this.say(q[0], q[1]); } }
  /** Speaks without holding up the script. */
  chat(...l: ([string, string] | number)[]) { return this.go(this.talk(l)); }
  hush() { this.line = null; this.floor = null; this.ui.hush(); }
  // ---- places
  near(x: number, z: number, r: number) { const s = this.p.v ?? this.p.s; return dist2(s.x, s.z, x, z) < r; }
  h(x: number, z: number, up = 0): P3 { return [x, this.sim.height(x, z) + up, z]; }
  on(t: 'die', f: (s: Soldier) => void): void; on(t: 'vdie', f: (v: Vehicle) => void): void;
  on(t: string, f: (a: any) => void) { this.stops.push(this.sim.on(e => { if (e.t === t) f((e as any).s ?? (e as any).v); })); }
  /** A thing the player can use, removed after its first use unless told otherwise. */
  use(id: string, label: string, at: P3 | (() => P3), f: () => void, o: { r?: number; hold?: number; keep?: boolean; on?: () => boolean } = {}) { const fn = typeof at === 'function' ? at : null, q = fn ? fn() : at as P3; const u = { x: q[0], y: q[1], z: q[2], r: o.r ?? 2.4, label, id, hold: o.hold, on: o.on, act: () => { if (!o.keep) off(); f(); } }; const off0 = this.sim.use(u); let on = true; const off = () => { on = false; off0(); this.offs.delete(id); }; this.offs.set(id, off); if (fn) this.go(function* () { while (on) { [u.x, u.y, u.z] = fn(); yield .05; } }()); return off; }
  private offs = new Map<string, () => void>(); /** Takes a use point away. */ unuse(id: string) { this.offs.get(id)?.(); }
  // ---- fights
  /** Counts who is still fighting. */
  /** Beaten and total, counting reinforcements as soon as they arrive. */
  tally(l: Squad[]): [number, number] { const n = l.reduce((a, q) => a + q.size, 0); return [Math.max(0, n - this.left(l)), n]; }
  left(l: Squad[]) { let n = 0; for (const q of l) for (const s of q.m) if (s.alive && !s.surr) n++; return n; }
  /** Enemies who come at a place. */
  wave(team: Team, n: number, x: number, z: number, to: [number, number], o: Parameters<Sim['squad']>[4] & { r?: number; keep?: boolean } = {}) { const q = this.sim.squad(team, this.fit(n, team), x, z, { spread: 6, ...o }); q.order({ mode: 'attack', x: to[0], z: to[1], r: o.r ?? 14 }); if (o.keep) q.canBreak = false; return q; }
  /** Enemies who stay where they are. */
  post(team: Team, n: number, x: number, z: number, o: Parameters<Sim['squad']>[4] & { r?: number; yaw?: number } = {}) { const q = this.sim.squad(team, this.fit(n, team), x, z, { spread: 5, ...o }); if (o.inside) { for (const w of q.m) w.order = { mode: 'hold', x: w.x, z: w.z, r: 6, yaw: w.ay, at: 0 }; return q; } q.order({ mode: 'hold', x, z, r: o.r ?? 10, yaw: o.yaw }); return q; }
  /** Weaker computers get slightly smaller groups, never fewer than two people. */
  crowd = 1; /** Squads shrink on the slowest computers, and enemy squads follow the difficulty and the mission. */ private fit(n: number, team: Team) { const foe = hostile(team, this.def.team); return Math.max(Math.min(n, 2), Math.round(n * this.crowd * (foe ? [.66, .77, .9, 1.05][this.diff] * (this.def.ease ?? 1) : 1))); }
  /** Removes people nobody can see any more. */
  tidy(l: Squad[]) { for (const q of l) for (const s of q.m) if (s.alive) { s.removed = true; s.alive = false; } }
  // ---- cutscenes
  /** Runs a scene with the player's hands off the controls. Holding the skip key jumps to its end. */
  *cut(f: () => Script): Script { const p = this.p; this.inCut = true; this.skipping = false; this.wasGod = p.s.god; p.s.god = true; const V = p.v, was = V?.god; if (V) V.god = true; const a = [p.canMove, p.canShoot, p.canUse]; p.canMove = p.canShoot = p.canUse = false; p.ctl.clear(); const t = this.go(f(), true); yield () => t.dead; for (const q of this.tasks) if (q.cut) q.dead = true; if (this.skipping) { this.line = null; this.ui.hush(); this.fade = this.fadeTo; } this.inCut = false; this.skipping = false; this.cam = null; p.s.god = this.wasGod; if (V) V.god = !!was; /* some are never meant to break */ p.safeT = Math.max(p.safeT, 1.5); [p.canMove, p.canShoot, p.canUse] = a; }
  *shot(o: CamShot): Script { let t = 0; const e = eases[o.ease ?? 'io'], d = o.d; const put = (k: number) => { const f = val(o.from), g = o.to ? val(o.to) : f, l = val(o.look), m = o.lookTo ? val(o.lookTo) : l, q = e(k); this.cam = { x: lerp(f[0], g[0], q), y: lerp(f[1], g[1], q), z: lerp(f[2], g[2], q), tx: lerp(l[0], m[0], q), ty: lerp(l[1], m[1], q), tz: lerp(l[2], m[2], q), fov: lerp(o.fov ?? 45, o.fovTo ?? o.fov ?? 45, q), roll: o.roll ?? 0 }; }; let last = this.time; put(0); while (t < d && !this.skipping) { yield 0; t += this.time - last; last = this.time; put(clamp(t / d, 0, 1)); } put(1); }
  black(on: boolean, k = 2) { this.fadeTo = on ? 1 : 0; this.fadeK = k; }
  // ---- ending
  fail(why: string) { if (this.state !== 'run') return; this.state = 'fail'; this.why = why; this.ui.over(this); }
  win() { if (this.state !== 'run') return; this.state = 'won'; this.result = this.score(); this.ui.over(this); }
  score(): Result { const s = this.sim.stats, opt = this.goals.filter(g => g.opt && g.state === 'done').length, acc = s.shots ? Math.min(1, s.hits / s.shots) : 0, ch = this.def.challenges.map(c => c.test(this)), mul = [.7, 1, 1.3, 1.7][this.diff]; const pts = 5000 + s.kills * 40 + s.vkills * 220 + s.heads * 30 + opt * 1500 + Math.round(acc * 2500) + s.revives * 150 + ch.filter(Boolean).length * 1000 - s.deaths * 400 + Math.max(0, 1800 - s.time) * 1.5; return { score: this.scored?.pts ?? Math.max(0, Math.round(pts * mul / 10) * 10), won: this.scored?.won, time: s.time, diff: this.diff, ch, opt, acc, kills: s.kills + s.vkills }; }
  dispose() { for (const f of this.stops) f(); this.tasks.length = 0; }
}
