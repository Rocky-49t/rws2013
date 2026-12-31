/** Posters and letters: the card in the corner, and the wall where they all end up. */
import type { App } from '../game/app';
import { has } from '../game/finds';
import { MISSIONS } from '../missions';
import { CAST } from '../missions/cast';
import { FINDS, LETTERS, POSTERS, type Find } from '../missions/finds';
import { signRect } from '../view/signs';
import { el } from './dom';
const front = (f: Find) => { const { url, r } = signRect('po_' + f.id); return el('div.po', { role: 'img', 'aria-label': f.name, style: `background-image:url(${url});background-size:${100 / r[2]}% ${100 / r[3]}%;background-position:${r[0] / (1 - r[2]) * 100}% ${r[1] / (1 - r[3]) * 100}%` }); };
/** The back of a poster, or a letter. */
const written = (f: Find) => el('div.wr.' + (f.k === 'poster' ? 'pencil' : f.style ?? 'ink'), null, f.id === 'l21' ? el('em', null, 'Opened by the censor. Approved.') : null, el('p', null, f.text));
export const count = (k: Find['k'], m?: string) => { const l = FINDS.filter(f => f.k === k && (!m || f.m === m)); return [l.filter(f => has(f.id)).length, l.length] as const; };
export const counted = (k: Find['k'], m?: string) => { const [a, b] = count(k, m); return `${k === 'poster' ? 'Posters' : 'Letters'} ${a} of ${b}`; };
/** What slides in when somebody picks one up: the front, and then what's on the back. */
export const card = (f: Find) => el('div.got.' + f.k, null, f.k === 'poster' ? front(f) : null, el('div.fb', null, el('b', null, f.name), written(f)));
/** The collection. */
export function wall(app: App, k: Find['k'], back: () => void, put: (e: HTMLElement, b: () => void) => void, seg: <T extends string | number>(l: [T, string][], cur: T, f: (v: T) => void) => HTMLElement, sel?: Find) {
  const list = k === 'poster' ? POSTERS : LETTERS, got = list.filter(f => has(f.id)); let cur = sel ?? got[0] ?? list[0]; const grid = el('div.wall.' + k), det = el('div.wd'); const no = (f: Find) => MISSIONS[f.m];
  const show = () => {
    app.audio.quiet(); grid.replaceChildren(...list.map(f => { const on = has(f.id); return el('button.wi1' + (on ? '' : '.away') + (f === cur ? '.sel' : ''), { 'aria-label': on ? f.name : `Missing, from ${no(f).title}`, onclick: () => { cur = f; show(); } }, on ? k === 'poster' ? front(f) : el('div.env', null, el('span', null, f.name)) : el('div.gap', null, el('b', null, no(f).no), el('small', null, no(f).title))); }));
    if (!has(cur.id)) det.replaceChildren(el('div.wn', null, el('h2', null, 'Not found yet'), el('p', null, k === 'poster' ? `It's still hanging somewhere in "${no(cur).title}". Look at the walls, and at the notice boards along the way.` : `It's still lying somewhere in "${no(cur).title}". Look for a small blue mailbox next to the way.`), el('p', null, 'Everything that you pick up stays here, even if you leave the mission.')));
    else det.replaceChildren(el('div.wf', null, k === 'poster' ? front(cur) : null, el('div.wb', null, el('h2', null, cur.name), el('small', null, `${no(cur).title}, ${no(cur).date}`), written(cur), el('div', { style: 'display:flex;gap:14px;align-items:center;flex-wrap:wrap' }, el('button.lnk', { 'data-s': 'u_note', onclick: () => app.audio.read(cur) }, 'Read it aloud'), el('small', null, CAST[cur.who]?.name ?? '')))));
  };
  show(); const all = got.length === list.length; put(el('div.scr.page' + (k === 'poster' ? '.r' : ''), null, el('header', null, el('h1', null, k === 'poster' ? 'Posters' : 'Letters'), el('p', null, all ? k === 'poster' ? 'All twenty-four. Miss Dirra says that you\'ll need a bigger wall.' : 'All twenty-four. The Major has read your file and approves.' : `${got.length} of ${list.length} found. Two are hidden in every ${k === 'poster' ? 'Ririqian' : 'Coalition'} mission.`), el('span', { style: 'flex:1' }), seg([['poster', 'Posters'], ['letter', 'Letters']], k, v => wall(app, v as Find['k'], back, put, seg))), el('div.wcols', null, grid, det), el('footer', null, el('button.lnk', { 'data-s': 'u_back', 'data-first': 1, onclick: () => { app.audio.quiet(); back(); } }, 'Back'))), () => { app.audio.quiet(); back(); });
}
