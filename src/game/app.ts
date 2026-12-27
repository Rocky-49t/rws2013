/** Ties everything together: menus, loading, the frame loop, pausing, checkpoints and results. */
import { clamp, damp, dist2 } from '../core/math';
import { Audio } from '../audio/audio';
import { loadLayers, loadPack } from '../engine/assets';
import { Gfx } from '../engine/gfx';
import { applyPreset, Q, type PresetName } from '../engine/quality';
import { tune, type Tuning } from '../engine/tune';
import { MAPS } from '../maps';
import { CAST } from '../missions/cast';
import { hostile } from '../sim/defs';
import { initNav } from '../sim/nav';
import { Sim } from '../sim/sim';
import { Hud, ORDERS } from '../ui/hud';
import { Menu } from '../ui/menu';
import { el } from '../ui/dom';
import { SceneView } from '../view/sceneview';
import { Stage } from '../view/stage';
import { Skeleton } from '../view/pose';
import { World } from '../world/world';
import { exec, type Host } from './cheats';
import { Input } from './input';
import { mapAt, Mission, type MissionDef, type Ui } from './mission';
import { save, store, vfov, type Checkpoint, type Settings } from './store';

type State = 'menu' | 'load' | 'play' | 'pause' | 'over' | 'won';
const COMMON = ['weapons', 'arms', 'soldiers', 'cast', 'props'];
export class App implements Host {
  audio = new Audio(); input: Input; menu: Menu; gfx: Gfx | null = null; hud: Hud | null = null; mission: Mission | null = null; sim: Sim | null = null; stage: Stage | null = null; private view: SceneView | null = null; state: State = 'menu'; timeScale = 1; tuned: Tuning | null = null; private last = 0; private dirty = false; private kit: { a: string; att: string } | null = null; private hidden = false; private con: HTMLElement | null = null; private conOut: HTMLElement | null = null; private hist: string[] = []; private endT = 0; private skipT = 0; private ordT = 0; private fireLock = false; private slowT = 0; private wheel = { x: 0, y: 0 }; private waitEl: HTMLElement; auto = false; private lvl = 0; private hot = 0; private statsOn = false; private loadK = 0; private benching = false;
  constructor(private canvas: HTMLCanvasElement, private ui: HTMLElement) {
    this.input = new Input(canvas); this.menu = new Menu(ui, this); this.waitEl = el('div.hint.on', { style: 'position:absolute;left:50%;top:46%;display:none;z-index:9' }, 'Click to continue'); ui.append(this.waitEl); this.style();
    this.input.onLock = on => { if (!on && this.state === 'play' && !this.con && !this.auto) this.pause(); }; this.input.onKey = (c, e) => this.key(c, e); addEventListener('resize', () => this.gfx?.resize()); document.addEventListener('visibilitychange', () => { if (document.hidden && this.state === 'play' && !this.auto) this.pause(); }); canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); this.fatal('The graphics driver restarted. Reload the page to continue from your last checkpoint.'); });
  }
  fatal(t: string) { this.state = 'menu'; this.input.unlock(); this.input.active = false; this.ui.append(el('div.dlg', { role: 'alertdialog' }, el('div', null, el('h3', null, 'Something broke'), el('p', { style: 'white-space:pre-wrap;user-select:text' }, t), el('div.acts', null, el('button.go', { onclick: () => location.reload() }, 'Reload'))))); }
  // ---- setup
  private style() { const s = save.settings; this.ui.style.setProperty('--k', String(s.subSize)); this.ui.style.setProperty('--xh', s.crosshair); this.ui.classList.toggle('cb', s.colorblind); }
  /** A setting changed. Graphics presets wait until play resumes, since they rebuild everything. */
  changed(k: keyof Settings) { this.style(); this.audio.volumes(); this.live(); if (k === 'preset') this.dirty = true; if (k === 'dynamic') { Q.dynamic = save.settings.dynamic && Q.preset !== 'ultra'; if (!Q.dynamic && this.gfx) this.gfx.setScale(Q.scale); } }
  private live() { const s = save.settings, p = this.mission?.p; if (p) { p.fov = vfov(s.fov); p.bobK = s.bob; } if (this.sim) this.sim.assist = s.assist; if (this.stage) { this.stage.shakeK = s.shake; this.stage.flashK = s.flash; this.stage.fx.blood = s.blood; } this.hud?.set('fps', s.fps); }
  /** Whether the browser draws on the processor because hardware acceleration is off. */
  software() { return (this.tuned ??= tune()).software; }
  private preset(): PresetName { const s = save.settings; if (s.preset !== 'auto') return s.preset; if (!s.tuned) { this.tuned ??= tune(); s.tuned = this.tuned.preset; store(); } return s.tuned; }
  private async graphics(name = this.preset()) { const same = this.gfx && Q.preset === name; if (!same) { applyPreset(name); Q.dynamic = Q.dynamic && save.settings.dynamic; if (this.gfx) this.gfx.build(); else this.gfx = new Gfx(this.canvas); } this.gfx!.resize(); await loadLayers(this.gfx!.r); this.dirty = false; }
  voices(id: string) { return this.audio.loadVoices(id); }
  // ---- starting a mission
  async brief(d: MissionDef) { this.clear(); this.loadK = 0; const job = this.prepare(d); job.catch(e => console.error(e)); const kit = await this.menu.briefing(d, job, () => this.loadK); if (!kit) { this.clear(); this.menu.campaign(d.side, d.id); return; } this.kit = kit; await job; this.begin(d, null); }
  async play(d: MissionDef, c: Checkpoint | null, stage = 0) { this.clear(); const p = this.menu.loading(d.title, d.side === 'rir'); const t = setInterval(() => p(this.loadK), 100); try { this.loadK = 0; await this.voices(d.id); await this.prepare(d, c?.stage ?? stage); clearInterval(t); this.begin(d, c, stage); } catch (e) { clearInterval(t); console.error(e); this.fatal(String((e as Error)?.stack ?? e)); } }
  private job = 0;
  private async prepare(d: MissionDef, stage = 0) {
    const id = ++this.job; this.state = 'load'; let n = 0; const T = 6, step = () => { this.loadK = ++n / T; }; await this.graphics(); step(); await Promise.all([initNav(), ...[...COMMON, ...d.packs].map(loadPack)]); step(); void this.audio.warm(); const w = await World.load(MAPS[mapAt(d, stage)]); if (id !== this.job) return; step(); await tick(); const sim = new Sim(w); const st = await Stage.create(this.gfx!, sim); if (id !== this.job) { st.dispose(); return; } step(); this.sim = sim; this.stage = st; await tick(); this.warm(d); step(); await this.audio.warm(); step();
  }
  /** Draws a frame before play starts, so that shaders are ready. */
  private warm(d: MissionDef) { const g = this.gfx!, s = this.stage!; s.cine = { x: 0, y: 40, z: 60, tx: 0, ty: 0, tz: 0, fov: 60 }; s.vm.warm([], d.team); s.update(1 / 60); g.adaptReset = true; g.render(1 / 60); s.cine = null; }
  private begin(d: MissionDef, c: Checkpoint | null, stage = 0) {
    const sim = this.sim!, m = this.mission = new Mission(d, sim, this.binding(), c?.diff ?? save.settings.diff); m.crowd = [.7, .88, 1, 1.12][Q.level]; this.seen(); m.kit = this.kit ?? save.kits[d.side] ?? null; m.onCheckpoint = k => { if (stage || m.cheated && !k.cheated) return; save.slot = k; store(); }; this.hud = new Hud(this.ui, this.gfx!, m, d.hud === 'ministry' && save.settings.ministry); this.hud.set('fps', save.settings.fps); this.ui.prepend(this.hud.root); this.audio.attach(sim, m); this.audio.onBark = (w, t, s, xx) => this.hud?.barkSay(w, t, xx); if (stage) { m.cheated = true; } m.start(c, stage); this.live(); this.menu.close(); this.state = 'play'; this.endT = 0; this.lvl = 0; this.timeScale = 1; this.gfx!.adaptReset = true; this.input.active = true; this.input.clear(); this.fireLock = true; if (!this.auto) this.input.lock(); this.audio.paused = false; void this.audio.music(d.music); this.last = performance.now();
  }
  private seen() { this.view?.dispose(); this.view = new SceneView(this.stage!, this.mission!.scene); this.view.onStep = (n, x, z) => { this.audio.play(n, { x, y: 1, z, v: .5, ref: 9, max: 90 }); }; }
  private binding(): Ui { const A = this.audio; return { say: l => { this.hud?.say(l); A.say(l); }, hush: () => { this.hud?.hush(); A.hush(); }, goal: (g, k) => { this.hud?.goal(g, k); A.uiPlay(k === 'done' ? 'u_done' : k === 'failed' ? 'u_fail' : 'u_obj', .8); }, note: (t, k) => this.hud?.notice(t, k), title: (a, b, c) => this.hud?.title(a, b, c), big: (a, b, k) => this.hud?.bigText(a, b, k), checkpoint: () => { this.hud?.checkpoint(); A.uiPlay('u_check', .7); }, music: k => void A.music(k), dur: (w, t) => A.dur(w, t), sound: (n, x, y, z, v) => A.play(n, { x, y, z, v }), hint: (t, d) => this.hud?.hint(t, d), over: m => this.ended(m), travel: c => { setTimeout(() => void this.play(this.mission!.def, c), 60); } }; }
  private clear() { this.job++; this.mission?.dispose(); this.mission = null; this.audio.detach(); this.hud?.dispose(); this.hud = null; this.view?.dispose(); this.view = null; this.stage?.dispose(); this.stage = null; this.sim = null; this.input.active = false; this.closeConsole(); this.waitEl.style.display = 'none'; if (this.state !== 'menu') this.state = 'menu'; }
  private ended(m: Mission) { if (m.state === 'won') { this.state = 'won'; this.endT = .1; const r = m.result!, old = save.done[m.def.id], best = !old || r.score > old.score; if (!m.cheated) { if (best) save.done[m.def.id] = { ...r, ch: r.ch.map((c, i) => c || !!old?.ch[i]) }; else old.ch = old.ch.map((c, i) => c || r.ch[i]); Object.assign(save.choices, { [m.def.id]: { ...(m.vars.out ?? {}), fell: { ...m.fell } } }); } if (save.slot?.mission === m.def.id) save.slot = null; store(); void this.audio.music(m.def.side === 'rir' ? 'win_rir' : 'win_us'); this.bestRun = best && !m.cheated; } else { this.state = 'over'; this.endT = 1.7; m.sim.stats.deaths++; if (save.slot && m.last) { save.slot.stats = { ...save.slot.stats, deaths: m.sim.stats.deaths }; store(); } void this.audio.music('fail'); } }
  private bestRun = false;
  // ---- pausing
  pause() { if (this.state !== 'play') return; this.state = 'pause'; this.audio.paused = true; this.input.unlock(); this.input.active = false; this.menu.pause(); void this.audio.ctx?.suspend().then(() => this.audio.ctx?.resume()); }
  resume() { if (this.state !== 'pause') return; const go = () => { this.menu.close(); this.state = 'play'; this.input.active = true; this.input.clear(); this.fireLock = true; this.audio.paused = false; if (!this.auto) this.input.lock(); this.last = performance.now(); }; if (this.dirty && (save.settings.preset === 'auto' ? this.preset() : save.settings.preset) !== Q.preset) { const p = this.menu.loading('Rebuilding graphics'); p(.3); void tick().then(async () => { const s = this.stage!; s.dispose(); await this.graphics(); p(.7); this.stage = await Stage.create(this.gfx!, this.sim!); for (const q of this.mission!.scene.sprays) q.id = undefined; this.seen(); this.live(); go(); }).catch(e => this.fatal(String(e))); } else { this.dirty = false; go(); } }
  reload() { const m = this.mission; if (!m) return; const c = m.last ? { ...m.last, stats: { ...m.last.stats, deaths: m.sim.stats.deaths } } : null; if (c && m.cheated) c.cheated = true; void this.play(m.def, c); }
  restart() { const m = this.mission; if (m) void this.play(m.def, null); }
  quit() { const m = this.mission; this.clear(); this.state = 'menu'; this.audio.paused = false; if (m) this.menu.campaign(m.def.side, m.def.id); else this.menu.title(); }
  // ---- keys that belong to the game itself
  private key(c: string, e: KeyboardEvent): boolean | void {
    if (this.con) { if (c === 'Backquote' || c === 'Escape') { this.closeConsole(); return true; } return; } if (c === 'Backquote' && this.state === 'play' && !(e.target instanceof HTMLInputElement)) { this.openConsole(); return true; } if (c === 'Escape' && this.state !== 'play') return this.menu.escape(); if (c === 'Escape' && this.state === 'play' && !this.input.locked) { this.pause(); return true; }
  }
  openConsole() { if (this.con || !this.mission) return; const inp = el<'input'>('input', { type: 'text', spellcheck: false, autocomplete: 'off', 'aria-label': 'Cheat console', placeholder: 'Type help' }); this.conOut ??= el('div.out', null, 'Ririqia War Simulator 2013 console. Type help for a list of commands.\nAnything that helps you switches off scoring for this run.\n'); let hi = this.hist.length; inp.addEventListener('keydown', e => { if (e.key === 'Enter' && inp.value.trim()) { this.hist.push(inp.value); hi = this.hist.length; exec(this, inp.value); inp.value = ''; } else if (e.key === 'ArrowUp') { hi = Math.max(0, hi - 1); inp.value = this.hist[hi] ?? ''; e.preventDefault(); } else if (e.key === 'ArrowDown') { hi = Math.min(this.hist.length, hi + 1); inp.value = this.hist[hi] ?? ''; e.preventDefault(); } if (e.key !== 'Escape' && e.key !== '`') e.stopPropagation(); }); this.con = el('div.con', null, this.conOut, inp); this.ui.append(this.con); this.input.active = false; this.input.clear(); this.audio.paused = true; setTimeout(() => inp.focus(), 0); }
  closeConsole() { if (!this.con) return; this.con.remove(); this.con = null; this.audio.paused = false; this.last = performance.now(); if (this.state === 'play') { this.input.active = true; if (!this.auto) this.input.lock(); } }
  print(s: string, k = '') { this.conOut?.append(el('div' + (k ? '.' + k : ''), null, s)); if (this.conOut) this.conOut.scrollTop = 1e9; }
  toggle(w: string) { const h = this.hud!; if (w === 'hud') { h.hidden = !h.hidden; return h.hidden ? 'Interface hidden' : 'Interface shown'; } if (w === 'fps') { save.settings.fps = !save.settings.fps; store(); h.set('fps', save.settings.fps); return 'Frame rate ' + (save.settings.fps ? 'on' : 'off'); } if (w === 'stats') { this.statsOn = !this.statsOn; h.set('stats', this.statsOn); return 'Details ' + (this.statsOn ? 'on' : 'off'); } if (w === 'ministry') { const m = this.mission!, on = !h.min; h.dispose(); this.hud = new Hud(this.ui, this.gfx!, m, on); this.ui.prepend(this.hud.root); return on ? 'The Ministry is handling it' : 'The Ministry has left the room'; } if (w === 'bighead') { Skeleton.head = Skeleton.head > 1 ? 1 : 2.3; return Skeleton.head > 1 ? 'Morale: inflated' : 'Morale: normal'; } return '?'; }
  run(w: string, a: string[]) { const m = this.mission!; if (w === 'preset') { const p = a[0] as PresetName; if (!['low', 'medium', 'high', 'ultra'].includes(p)) return 'low, medium, high or ultra'; save.settings.preset = p; store(); this.dirty = true; this.closeConsole(); this.pause(); return; } if (w === 'next') { const s = Math.min(m.stage + 1, m.def.stages.length - 1), c = m.snap(); c.stage = s; c.cheated = true; this.closeConsole(); void this.play(m.def, c); } }
  // ---- the frame loop
  start() { this.last = performance.now(); const f = (n: number) => { requestAnimationFrame(f); try { this.frame(n); } catch (e) { console.error(e); this.fatal(String((e as Error)?.stack ?? e)); } }; requestAnimationFrame(f); }
  private frame(now: number) {
    const raw = now - this.last; this.last = now; if (this.benching) return; const s = this.state, m = this.mission; if (!m || s !== 'play' && s !== 'over' && s !== 'won' || this.con) return; const wait = s === 'play' && !this.input.locked && !this.auto; this.waitEl.style.display = wait ? '' : 'none'; if (wait) { return; }
    this.advance(clamp(raw / 1000, .001, .05)); this.gfx!.tick(raw); this.perf(raw);
  }
  /** Moves the game forward and draws it. Tests call this directly. */
  advance(dt: number, draw = true) {
    const m = this.mission!, sim = this.sim!, st = this.stage!, hud = this.hud!, p = m.p, A = this.audio; const T = dt * this.timeScale * (this.state === 'over' ? .35 : 1); if (this.state === 'play') this.controls(dt); else p.ctl.clear(); const n = T > 1 / 44 ? 2 : 1; for (let i = 0; i < n; i++) { sim.step(T / n); p.ctl.clear(); } m.step(T); this.input.end(); sim.events.length = 0; const c = m.cam; st.cine = c; this.view?.update(T); st.update(T); const g = this.gfx!; g.fx.black = m.state === 'run' ? 0 : g.fx.black;
    this.mood(dt); hud.update(dt, this.input.is('map') && !m.inCut); const cam = g.cam, e = cam.matrixWorld.elements; A.update(dt, { x: cam.position.x, y: cam.position.y, z: cam.position.z, fx: -e[8], fy: -e[9], fz: -e[10] }); if (save.settings.fps && (hud as unknown as { _f: number })._f !== (g.stats.fps | 0)) { (hud as unknown as { _f: number })._f = g.stats.fps | 0; hud.set('fps', true, `${g.stats.fps.toFixed(0)} fps`); } if (this.statsOn) hud.set('stats', true, `${g.stats.ms.toFixed(1)} ms  scale ${g.stats.scale.toFixed(2)}\n${g.stats.calls} draws  ${(g.stats.tris / 1000).toFixed(0)}k tris\n${sim.soldiers.length} soldiers  ${sim.vehicles.length} vehicles\n${Q.preset}`); if (draw) g.render(T || 1e-3);
    if (this.endT > 0) { this.endT -= dt; if (this.endT <= 0) this.finish(); }
  }
  private finish() { const m = this.mission!; this.input.unlock(); this.input.active = false; if (m.state === 'won') { this.state = 'load'; this.audio.paused = true; this.menu.results(m, this.bestRun); } else { this.menu.over(m); } }
  private controls(dt: number) {
    const m = this.mission!, p = m.p, I = this.input, c = p.ctl, hud = this.hud!, sim = this.sim!; if (this.auto) return;
    if (m.inCut) { I.dx = I.dy = 0; this.skipT = I.is('jump') ? this.skipT + dt : 0; hud.skipK = clamp(this.skipT / .55, 0, 1); if (this.skipT > .55) { m.skipping = true; this.skipT = 0; } c.mx = c.mz = 0; c.fire = c.aim = c.sprint = false; return; } this.skipT = 0;
    // squad orders: tap for the obvious one, hold for the wheel
    if (I.was('order') && !p.dead) this.ordT = 1e-3; if (this.ordT > 0) { if (I.is('order')) { this.ordT += dt; if (this.ordT > .24) { if (!hud.wheel) { this.wheel = { x: 0, y: 0 }; } this.wheel.x = clamp(this.wheel.x + I.dx, -130, 130); this.wheel.y = clamp(this.wheel.y + I.dy, -130, 130); I.dx = I.dy = 0; hud.wheel = this.wheel; } } else { const w = hud.wheel; hud.wheel = null; this.ordT = 0; const l = p.lookAt(p.v ? 2500 : 260), t = l.t && hostile(l.t.team, p.s.team) ? l.t : null; if (!w) sim.command(t ? 'attack' : l.d < 5 || p.s.ap < -.75 ? 'follow' : 'move', l.x, l.y, l.z, t); else if (Math.hypot(w.x, w.y) > 26) { const i = Math.round((Math.atan2(w.y, w.x) + Math.PI / 2) / 6.2832 * 6 + 6) % 6; sim.command(ORDERS[i][0], l.x, l.y, l.z, t); } } }
    // support calls
    const L = sim.support.list.filter(q => q.n > 0); if (I.was('support')) { if (p.mark.on) p.mark.on = false; else if (hud.sup || !L.length) { hud.sup = false; if (!L.length) hud.notice('No support available'); } else hud.sup = true; } if (hud.sup) { (['s1', 's2', 's3', 's4'] as const).forEach((k, i) => { if (I.was(k)) { I.eat(k); const q = L[i]; if (q && q.wait <= 0) { hud.sup = false; if (p.binoc) c.slot = 0; p.mark.on = true; p.mark.id = q.id; hud.hint(`Aim, then [LMB] to confirm ${q.name}. [RMB] cancels.`, 4); } else this.audio.uiPlay('u_bad'); } }); if (!L.length) hud.sup = false; }
    I.read(c, p.cam.zoom > 1.1 ? .5 : 1, !!p.v, p.s.stance === 1); if (this.fireLock) { if (!I.is('fire')) this.fireLock = false; c.fire = false; } if (p.mark.on) { if (I.was('fire')) { const l = p.lookAt(p.v ? 3500 : 1600); if (sim.support.call(p.mark.id, l.x, l.y, l.z, p.s.ay)) { hud.notice('Marked', 'good'); } p.mark.on = false; this.fireLock = true; } else if (I.was('aim')) p.mark.on = false; c.fire = c.aim = false; }
  }
  /** How tense the music should be. */
  private mood(dt: number) {
    const m = this.mission!, p = m.p, sim = this.sim!; const me = p.v ?? p.s; let w = 0; if (typeof m.mood === 'number') w = m.mood; else if (m.mood === 'calm') w = 0; else if (m.mood === 'tense') w = 1; else if (m.mood === 'fight') w = 2; else { this.hot = Math.max(0, this.hot - dt); const R = p.v ? 1300 : 130; if ((sim.time * 2 | 0) !== ((sim.time - dt) * 2 | 0)) { let n = 0, near = 0; for (const s of sim.soldiers) if (s.ai && hostile(s.team, p.s.team) && s.alive && !s.surr) { const d = dist2(s.x, s.z, me.x, me.z); if (d < R * 1.6) near++; if (d < R && s.tgt && s.seen < 4) n++; } for (const v of sim.vehicles) if (v.alive && v.crewed && hostile(v.team, p.s.team) && v.mounts.length) { const d = dist2(v.x, v.z, me.x, me.z); if (d < 2600) near++; if (d < 1800 && v.tgt && v.seen < 5) n += 2; } if (n > 1 || p.hurtT < 1.5 || p.lastFire < 1.5 && near) this.hot = 7; this.calmN = near; } w = this.hot > 0 ? 2 : this.calmN ? 1 : .15; } this.lvl = damp(this.lvl, w, w > this.lvl ? .9 : .22, dt); this.audio.level = this.lvl;
  }
  private calmN = 0;
  /** Notices when "auto" chose too much. */
  private perf(ms: number) { const s = save.settings; if (s.preset !== 'auto' || Q.level === 0 || !this.gfx || this.state !== 'play') return; const bad = this.gfx.scale <= Q.minScale + .01 && ms > 1000 / 36; this.slowT = clamp(this.slowT + (bad ? 1 : -1.5) * ms / 1000, 0, 20); if (this.slowT > 9) { this.slowT = 0; const l = (['low', 'medium', 'high', 'ultra'] as const)[Q.level - 1]; s.tuned = l; store(); this.dirty = true; this.hud?.notice(`Graphics will switch to ${l} after the next pause or checkpoint reload`); } }
  // ---- graphics test
  async benchmark(l: PresetName[]) {
    const { battle } = await import('./benchmark'); this.clear(); this.benching = true; const p = this.menu.loading('Graphics test'); const note = el('div.bnote'); try { for (const name of l) { p(.1); await this.graphics(name); if (!this.gfx) break; p(.4); await Promise.all([initNav(), ...[...COMMON, 'armor', 'wheeled', 'air'].map(loadPack)]); const sim = new Sim(await World.load(MAPS.airbase)); p(.8); const st = await Stage.create(this.gfx, sim); this.menu.close(); this.ui.append(note); note.textContent = name[0].toUpperCase() + name.slice(1); const r = await battle(this.gfx, sim, st); note.remove(); st.dispose(); save.bench = [...save.bench.filter(b => b.preset !== name), { ...r, preset: name, gpu: (this.tuned ??= tune()).gpu, size: `${this.gfx.w}×${this.gfx.h}` }].sort((a, b) => ['low', 'medium', 'high', 'ultra'].indexOf(a.preset) - ['low', 'medium', 'high', 'ultra'].indexOf(b.preset)); store(); this.menu.loading('Graphics test')(.1); } } catch (e) { console.error(e); this.fatal(String((e as Error)?.stack ?? e)); } finally { this.benching = false; this.dirty = true; this.state = 'menu'; note.remove(); }
  }
}
const tick = () => new Promise<void>(r => setTimeout(r, 0));
void CAST;
