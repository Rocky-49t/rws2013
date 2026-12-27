/** Keyboard and mouse, translated into the player's intentions. */
import type { Ctl } from '../sim/player';
import { ACTIONS, keyOf, save, type Action } from './store';
export class Input {
  private down = new Set<string>(); private hit = new Set<Action>(); private map = new Map<string, Action[]>(); dx = 0; dy = 0; wheel = 0; locked = false; active = false; private aimT = false; private crT = false; private spT = false; onLock?: (on: boolean) => void; onKey?: (code: string, e: KeyboardEvent) => boolean | void; private lastMove = 0;
  constructor(private el: HTMLElement) {
    this.rebind(); const o = { passive: false } as const;
    addEventListener('keydown', e => { if (this.onKey?.(e.code, e)) { e.preventDefault(); return; } if (!this.active) return; if (e.code === 'Tab' || e.code === 'Space' || e.altKey || /^F\d+$/.test(e.code) === false && !e.ctrlKey && !e.metaKey) e.preventDefault(); if (!e.repeat) this.press(e.code); }, o); addEventListener('keyup', e => this.release(e.code));
    addEventListener('mousedown', e => { if (!this.active) return; if (!this.locked) { this.lock(); return; } e.preventDefault(); this.press('Mouse' + e.button); }, o); addEventListener('mouseup', e => this.release('Mouse' + e.button)); addEventListener('contextmenu', e => { if (this.active) e.preventDefault(); });
    addEventListener('mousemove', e => { if (!this.locked) return; /* some browsers report one huge jump after locking */ if (Math.abs(e.movementX) > 500 || Math.abs(e.movementY) > 500) return; this.dx += e.movementX; this.dy += e.movementY; this.lastMove = performance.now(); }); addEventListener('wheel', e => { if (this.active && this.locked) { this.wheel += Math.sign(e.deltaY); e.preventDefault(); } }, o);
    document.addEventListener('pointerlockchange', () => { this.locked = document.pointerLockElement === this.el; if (!this.locked) this.clear(); this.onLock?.(this.locked); }); addEventListener('blur', () => this.clear());
  }
  rebind() { this.map.clear(); for (const { a } of ACTIONS) { const k = keyOf(a), l = this.map.get(k); if (l) l.push(a); else this.map.set(k, [a]); } const t = this.map.get('Tab'); if (!t) this.map.set('Tab', ['map']); }
  lock() { if (this.locked) return; const f = (this.el as HTMLElement & { requestPointerLock(o?: object): Promise<void> | void }).requestPointerLock({ unadjustedMovement: true }); if (f) f.catch(() => { try { (this.el.requestPointerLock() as unknown as Promise<void> | undefined)?.catch?.(() => { }); } catch { /* the next click tries again */ } }); }
  unlock() { if (document.pointerLockElement) document.exitPointerLock(); }
  private press(k: string) { this.down.add(k); for (const a of this.map.get(k) ?? []) this.hit.add(a); }
  private release(k: string) { this.down.delete(k); }
  clear() { this.down.clear(); this.hit.clear(); this.dx = this.dy = this.wheel = 0; this.aimT = this.spT = false; }
  is(a: Action) { return this.down.has(keyOf(a)) || (a === 'map' && this.down.has('Tab')); }
  /** True once per press. */
  was(a: Action) { return this.hit.has(a); }
  eat(a: Action) { this.hit.delete(a); }
  /** Fills in one frame of controls. Vehicles use some keys differently. */
  read(c: Ctl, fovK: number, veh: boolean, crouched: boolean) {
    const s = save.settings, k = .0022 * s.sens * (fovK < .97 ? s.aimSens : 1); c.lx = this.dx * k; c.ly = this.dy * k * (s.invert ? -1 : 1); c.mx = (this.is('right') ? 1 : 0) - (this.is('left') ? 1 : 0); c.mz = (this.is('fwd') ? 1 : 0) - (this.is('back') ? 1 : 0); c.fire = this.is('fire'); if (s.toggleAim) { if (this.was('aim')) this.aimT = !this.aimT; if (this.was('sprint') || this.was('reload')) this.aimT = false; c.aim = this.aimT; } else c.aim = this.is('aim');
    if (s.toggleSprint) { if (this.was('sprint')) this.spT = !this.spT; if (c.mz <= 0) this.spT = false; c.sprint = this.spT; } else c.sprint = this.is('sprint'); c.rise = this.is('jump'); c.jump = this.was('jump') || (veh && this.is('jump')); if (s.toggleCrouch) c.crouch = this.was('crouch'); else { const w = this.is('crouch'); c.crouch = w !== this.crT && (w ? !crouched : crouched); this.crT = w; } c.sink = this.is('crouch'); c.prone = this.was('prone');
    c.lean = veh ? 0 : (this.is('leanR') ? 1 : 0) - (this.is('leanL') ? 1 : 0); c.coax = veh && this.is('leanR'); c.smoke = veh && this.was('leanL'); c.reload = this.was('reload'); c.mode = this.was('mode'); c.melee = this.was('melee'); c.nade = this.is('nade'); c.nadeSwap = this.was('nadeSwap'); c.slot = this.was('s1') ? 1 : this.was('s2') ? 2 : this.was('s3') ? 3 : this.was('s4') ? 4 : 0; c.wheel = this.wheel; c.use = this.was('use'); c.useHold = this.is('use'); c.dress = this.was('dress'); c.view = this.was('view'); c.light = this.was('light'); c.order = this.was('order');
  }
  end() { this.hit.clear(); this.dx = this.dy = 0; this.wheel = 0; }
}
