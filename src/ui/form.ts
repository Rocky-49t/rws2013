/** Paper that wants something from you. The Ministry of Victory runs on it: cross out a word, choose a number, decide where a letter goes.
 *  A red pencil follows the mouse; every page can also be filled in from the keyboard. */
import type { Mission } from '../game/mission';
import { clamp } from '../core/math';
import { signRect } from '../view/signs';
import type { Copy, Dial, Form, Word } from '../game/form';
import type { Input } from '../game/input';
import { cls, css, el, txt } from './dom';
import { bind } from '../game/store';

const ICON: Record<string, string> = {
  clip: '<path d="M22 58 h76 a8 8 0 0 1 8 8 v10 H18 V66 Z M24 54 L96 30 a10 10 0 0 1 12 8 l1 8 L26 58Z"/>', drawer: '<path d="M14 34 h92 v52 H14Z M22 42 v36 h76 V42Z" fill-rule="evenodd"/><circle cx="60" cy="60" r="7"/>',
  fire: '<path d="M60 14 C78 36 94 46 90 70 C88 90 74 100 60 100 C44 100 30 88 30 70 C30 56 40 52 42 38 C52 44 52 54 54 60 C62 50 64 34 60 14Z"/>', stamp: '<path d="M50 20 a14 14 0 0 1 22 0 c4 8-4 16-4 30 h26 v22 H28 V50 h26 c0-14-8-22-4-30Z M26 82 h70 v8 H26Z"/>', phone: '<path d="M16 44 C20 24 100 24 104 44 L102 58 L84 58 L82 46 C72 42 48 42 38 46 L36 58 L18 58Z M34 62 L86 62 L98 92 L22 92Z"/>',
};
const PENCIL = '<svg viewBox="0 0 64 64"><g transform="rotate(38 4 4)"><path d="M4 4 L11 20 L-3 20Z" fill="#e9cfa2"/><path d="M4 4 L6.6 10 L1.4 10Z" fill="#8a1410"/><path d="M-3 20 h14 v44 h-14Z" fill="#a81c1c"/><path d="M1.6 20 h4.8 v44 h-4.8Z" fill="#cf3a30"/></g></svg>';
export class FormUi {
  root = el('div.form'); private pen = el('div.pen', { html: PENCIL }); private x = .62; private y = .55; private f: Form | null = null; private at = 0; private sel = 0; private over: HTMLElement | null = null; private held = 0; private upd: (() => void) | null = null; private leave = 0; private sheet: HTMLElement | null = null; private act: Record<string, () => void> = {};
  constructor(private m: Mission) { this.root.style.display = 'none'; }
  private snd(n: string, v = .6) { this.m.ui.sound(n, undefined, undefined, undefined, v); }
  /** Called every frame with whatever page is on the desk. */
  step(dt: number) {
    const f = this.m.form as Form | null; if (f !== this.f) { this.f = f; if (f) { this.root.style.display = ''; this.leave = 0; this.build(f); } else if (this.sheet) { this.sheet.classList.add('off'); this.leave = .5; } }
    if (this.leave > 0 && (this.leave -= dt) <= 0) { this.root.style.display = 'none'; this.root.replaceChildren(); this.sheet = null; } if (f) { if (this.size !== innerWidth * 1e4 + innerHeight) this.fit(); this.upd?.(); }
  }
  /** Mouse and keys, while a page is open. */
  input(I: Input, dt: number) {
    const f = this.f; if (!f || f.done) { I.dx = I.dy = 0; return; } this.x = clamp(this.x + I.dx / innerWidth * 1.05, 0, .995); this.y = clamp(this.y + I.dy / innerHeight * 1.05, 0, .99); const moved = Math.abs(I.dx) + Math.abs(I.dy) > 0; I.dx = I.dy = 0; css(this.pen, 'transform', `translate(${(this.x * innerWidth).toFixed(1)}px,${(this.y * innerHeight).toFixed(1)}px)`);
    const e = (document.elementFromPoint(this.x * innerWidth, this.y * innerHeight) as HTMLElement | null)?.closest<HTMLElement>('[data-k]') ?? null; if (e !== this.over) { this.over && cls(this.over, 'hov', false); this.over = e; if (e) { cls(e, 'hov', true); if (moved) this.snd('tap', .12); } }
    if (I.was('fire')) { I.eat('fire'); this.held = 0; if (e) this.act[e.dataset.k!]?.(); css(this.pen, '--dip', '1'); } else if (I.is('fire') && e?.dataset.k?.startsWith('d')) { this.held += dt; if (this.held > .32) { this.held -= .07; this.act[e.dataset.k]?.(); } } if (!I.is('fire')) css(this.pen, '--dip', '0');
    (['s1', 's2', 's3', 's4'] as const).forEach((k, i) => { if (I.was(k)) { I.eat(k); this.act['n' + i]?.(); } });
    if (f.k === 'dial') { if (I.wheel && e?.dataset.d) { this.turn(+e.dataset.d, I.wheel < 0 ? 1 : -1); } if (I.was('left')) { this.sel = Math.min(f.digits - 1, this.sel + 1); this.snd('tap', .3); } if (I.was('right')) { this.sel = Math.max(0, this.sel - 1); this.snd('tap', .3); } if (I.was('fwd')) this.turn(this.sel, 1); if (I.was('back')) this.turn(this.sel, -1); } I.wheel = 0; for (const k of ['left', 'right', 'fwd', 'back'] as const) I.eat(k);
    if (I.was('use') || f.k !== 'copy' && I.was('jump')) { I.eat('use'); I.eat('jump'); this.act.go?.(); }
  }
  /** A typed letter. True when the page wanted it. */
  key(c: string): boolean { const f = this.f; if (!f || f.done) return false; if (f.k !== 'copy') { if (c === 'Enter') { this.act.go?.(); return true; } return false; } if (c.length !== 1 && c !== 'Enter') return false; if (f.i >= f.l.length) return true; if (c === 'Enter' && f.i >= f.need) { this.act.go?.(); return true; } this.write(f); return true; }
  private write(f: Copy) { if (f.i >= f.l.length) return; const l = f.l[f.i]; f.c++; while (f.c < l.length && l[f.c] === ' ') f.c++; this.snd('scratch', .10 + Math.random() * .08); if (f.c >= l.length) { f.i++; f.c = 0; this.snd('scratch', .5); } }
  private turn(d: number, by: number) { const f = this.f as Dial, u = 10 ** d; this.sel = d; let v = f.n + by * u; if (v < 0) return; if (v > f.max) { v = f.max; this.warn(f.full); } if (v !== f.n) { f.n = v; this.snd('mode', .5); } }
  private warnT = 0; private warnE: HTMLElement | null = null; private warn(t: string) { const e = this.warnE; if (!e || !t) return; txt(e, t); e.classList.remove('go'); void e.offsetWidth; e.classList.add('go'); this.snd('beep', .3); }
  private finish(f: Form) { if (f.done) return; f.done = true; this.snd('stamp', 1); this.sheet?.classList.add('stamped'); }
  /** Whatever the window, all of the page is in it. */ private size = 0;
  private fit() { const s = this.sheet; if (!s) return; css(this.root, '--fit', '1'); css(this.root, '--fit', String(Math.min(1, (innerHeight * .95) / s.offsetHeight, (innerWidth * .96) / s.offsetWidth).toFixed(3))); this.size = innerWidth * 1e4 + innerHeight; }
  private build(f: Form) {
    this.act = {}; this.over = null; this.sel = 0; this.at = 0; const more = el('i'), go = el('div.fgo', { 'data-k': 'go' }, more, el('span', null, f.go), el('kbd', null, bind('use'))), left = (n: number, w = '') => { txt(more, n > 0 ? `${n} ${w || 'left'}` : ''); cls(go, 'ready', n <= 0); }; this.warnE = el('div.fwarn'); const body = el('div.fbody'), side = el('div.fside');
    this.sheet = el('div.fsheet.' + f.k, null, el('div.fhd', null, el('i.fstar', null, '★'), el('b', null, 'MINISTRY OF VICTORY'), el('small', null, f.no)), el('h3', null, f.head), f.note ? el('div.fnote', null, f.note) : null, body, this.warnE, go, el('div.fseal', null, 'VICTORY'));
    if (f.k === 'words') {
      const W = f.text.filter((q): q is Word => typeof q !== 'string'), es = W.map((w, i) => { const e = el('span.fw', { 'data-k': 'w' + i }, el('s', null, w.w), el('em')); this.act['w' + i] = () => { this.at = i; w.got = -1; this.snd('paper', .4); }; return e; }); this.at = Math.max(0, W.findIndex(q => q.got < 0)); let i = 0; const P = el('p'); for (const q of f.text) { if (typeof q === 'string') { q.split('\n').forEach((t, k) => { if (k) P.append(el('br')); P.append(t); }); } else P.append(es[i++]); } body.append(P);
      const O = [0, 1, 2].map(k => { const e = el('div.fopt', { 'data-k': 'o' + k }, el('kbd', null, String(k + 1)), el('span')); const pick = () => { const w = W[this.at]; if (!w || w.got >= 0 || !w.o[k]) return; w.got = k; this.snd('scratch', .8); setTimeout(() => this.snd('stamp', .55), 190); const n = W.findIndex(q => q.got < 0); this.at = n < 0 ? W.length : n; }; this.act['o' + k] = this.act['n' + k] = pick; return e; }), T = el('h4', null, 'Approved replacements'); side.append(T, ...O); body.after(side);
      this.act.go = () => { if (W.every(w => w.got >= 0)) this.finish(f); else this.warn('Some of these words are still true.'); };
      this.upd = () => { const w = W[this.at]; W.forEach((q, j) => { cls(es[j], 'cur', q === w && q.got < 0); cls(es[j], 'done', q.got >= 0); txt(es[j].lastChild as HTMLElement, q.got >= 0 ? q.o[q.got] : ''); }); O.forEach((e, k) => txt(e.lastChild as HTMLElement, w && w.got < 0 ? w.o[k] ?? '' : '')); cls(side, 'idle', !w || w.got >= 0); txt(T, w && w.got < 0 ? `Instead of "${w.w}"` : 'Nothing left to correct'); left(W.filter(q => q.got < 0).length); };
    } else if (f.k === 'dial') {
      const D = Array.from({ length: f.digits }, (_, i) => f.digits - 1 - i), es = D.map(d => { const b = el('b'), n = el('i.nx'), p = el('i.pv'); this.act['du' + d] = () => this.turn(d, 1); this.act['dd' + d] = () => this.turn(d, -1); const e = el('div.fdig', { 'data-k': 'x' + d, 'data-d': d }, el('div.fup', { 'data-k': 'du' + d, 'data-d': d }, '▲'), el('div.fwin', null, n, b, p), el('div.fdn', { 'data-k': 'dd' + d, 'data-d': d }, '▼')); e.dataset.d = String(d); for (const c of e.querySelectorAll<HTMLElement>('[data-k]')) c.dataset.d = String(d); return { e, b, n, p, d }; });
      body.append(el('div.flab', null, f.label), el('div.fdial', null, ...es.map(q => q.e)), el('div.fwas', null, ...(f.was ?? []).map(n => el('s', null, n.toLocaleString('en-US'))))); this.act.go = () => { if (f.n > f.min) this.finish(f); else this.warn(f.low); };
      this.upd = () => { for (const q of es) { const v = Math.floor(f.n / 10 ** q.d) % 10; txt(q.b, String(v)); txt(q.n, String((v + 1) % 10)); txt(q.p, String((v + 9) % 10)); cls(q.e, 'zero', f.n < 10 ** q.d && q.d > 0); cls(q.e, 'sel', q.d === this.sel); } left(f.n > f.min ? 0 : 1); if (f.n <= f.min) txt(more, `more than ${f.min.toLocaleString('en-US')}`); };
    } else if (f.k === 'place') {
      const pic = el('div.fpic'), { url, r } = signRect(f.img); if (r) { const im = new Image(); im.onload = () => { css(pic, 'aspect-ratio', `${r[2] * im.naturalWidth} / ${r[3] * im.naturalHeight}`); css(pic, 'background', `url(${url}) ${r[0] / (1 - r[2]) * 100}% ${r[1] / (1 - r[3]) * 100}% / ${100 / r[2]}% ${100 / r[3]}% no-repeat`); }; im.src = url; }
      const es = f.l.map((q, i) => { const e = el('div.fplace', { 'data-k': 'p' + i }, el('div.fic', { html: `<svg viewBox="0 0 120 110">${ICON[q.i]}</svg>` }), el('div', null, el('b', null, q.t), el('small', null, q.d)), el('kbd', null, String(i + 1))); this.act['p' + i] = this.act['n' + i] = () => { if (f.got !== i) this.snd('paper', .6); f.got = i; }; return e; }); body.append(pic, el('div.fplaces', null, ...es)); this.act.go = () => { if (f.got >= 0) this.finish(f); else this.warn('Paper has to be somewhere.'); };
      this.upd = () => { es.forEach((e, i) => cls(e, 'on', f.got === i)); left(f.got >= 0 ? 0 : 1); if (f.got < 0) txt(more, 'choose one'); };
    } else {
      const es = f.l.map(t => { const a = el('span'), b = el('i'); return { e: el('div.fline', null, a, b), a, b, t }; }); body.append(el('div.flines', null, ...es.map(q => q.e))); this.act.go = () => { if (f.i >= f.need) this.finish(f); else this.warn('Any key writes the next letter.'); }; for (let k = 0; k < 4; k++) this.act['n' + k] = () => this.write(f);
      this.upd = () => { es.forEach((q, j) => { const n = j < f.i ? q.t.length : j === f.i ? f.c : 0; txt(q.a, q.t.slice(0, n)); txt(q.b, q.t.slice(n)); cls(q.e, 'cur', j === f.i); }); const c = es[Math.min(f.i, es.length - 1)]?.e; if (c && (c as { _seen?: number })._seen !== f.i) { (c as { _seen?: number })._seen = f.i; const L = c.parentElement!; L.scrollTo({ top: c.offsetTop - L.clientHeight * .45, behavior: 'smooth' }); } left(f.need - f.i, f.need - f.i > 1 ? 'lines to go' : 'line to go'); if (f.i >= f.l.length) this.finish(f); };
    }
    this.root.replaceChildren(this.sheet, this.pen); this.fit(); this.snd('paper', .8); css(this.pen, 'transform', `translate(${(this.x * innerWidth).toFixed(1)}px,${(this.y * innerHeight).toFixed(1)}px)`); this.upd();
  }
}
