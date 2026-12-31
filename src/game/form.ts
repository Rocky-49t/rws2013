/** Paper that wants something from you: what is printed on it, and what has been written so far. Drawn by ui/form.ts. */
export interface Word { w: string; /** What it may say instead. */ o: string[]; got: number }
interface Page { /** Printed at the top. */ head: string; no: string; done: boolean; /** On the button. */ go: string; note?: string }
export interface Words extends Page { k: 'words'; text: (string | Word)[]; /** Said when some are left, and when there are none left. */ warn?: string; none?: string }
export interface Dial extends Page { k: 'dial'; label: string; n: number; /** The answer has to be larger than this. */ min: number; max: number; /** Said when it is not large enough, and when it is too large. */ low: string; full: string; digits: number; /** Written under the wheels: earlier answers. */ was?: number[] }
export interface Place extends Page { k: 'place'; /** The thing in question, from the sign sheets. */ img: string; l: { t: string; d: string; i: 'clip' | 'drawer' | 'fire' | 'stamp' | 'phone' | 'lamp' | 'shoe' | 'ink' }[]; got: number }
/** Copying something out by hand. Any key writes the next letter. */
export interface Copy extends Page { k: 'copy'; l: string[]; i: number; c: number; /** Enough of them to be allowed to stop. */ need: number; /** Letters for every key, if not one. */ by?: number }
/** Reports, one after another, and the tubes that they can go into. */
export interface Sort extends Page { k: 'sort'; l: { from: string; t: string }[]; bins: string[]; got: number[] }
/** A group photograph with somebody in it who was never there. */
export interface Paint extends Page { k: 'paint'; /** Everybody in it, from left to right: a name, or nothing for the Leader. */ l: string[]; /** Who has to go, in this order. */ out: number[]; got: number[]; /** Already gone, and how: painted out, all but the shoes, or lost under a bottle of ink. */ gone: number[]; shoes?: number; ink?: boolean; /** Only to be looked at. */ show?: boolean }
/** Numbers in print, and what they should have been. One key or one click for each. */
export interface Tally extends Page { k: 'tally'; l: { t: string; was: string; is: string; n: string }[]; got: number[]; /** Over the two columns. */ cols: [string, string] }
export type Form = Words | Dial | Place | Copy | Sort | Paint | Tally;
/** What the tests write. */
export function fillIn(f: Form, pick?: number) { if (f.k === 'words') { for (const w of f.text) if (typeof w !== 'string' && w.got < 0) w.got = pick ?? 0; } else if (f.k === 'dial') f.n = Math.min(f.max, Math.max(f.min + 1, f.min * 4)); else if (f.k === 'place') { if (f.got < 0) f.got = Math.min(pick ?? 1, f.l.length - 1); } else if (f.k === 'sort') { while (f.got.length < f.l.length) f.got.push(pick ?? f.got.length % f.bins.length); } else if (f.k === 'paint') { f.got = [...f.out]; } else if (f.k === 'tally') { f.got = f.l.map((_, i) => i); } else { f.i = Math.max(f.i, f.need); f.c = 0; } f.done = true; }
