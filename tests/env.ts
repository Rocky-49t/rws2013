/** Lets the headless simulation read game files from disk. */
import { readFileSync } from 'node:fs';
import { loadPack, setReader } from '../src/engine/models';
import { MAPS } from '../src/maps';
import { initNav } from '../src/sim/nav';
import { Sim } from '../src/sim/sim';
import { World } from '../src/world/world';
setReader(async p => { const b = readFileSync('public/assets/' + p); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer; });
export async function simOn(map: string, packs: string[] = []) { await initNav(); await Promise.all(['weapons', 'armor', 'wheeled', 'air', 'soldiers', 'cast', ...packs].map(loadPack)); return new Sim(await World.load(MAPS[map])); }
export const log = (...a: unknown[]) => console.log(...a);

/** The same, with nothing loaded that the game wouldn't load. */
export async function gameOn(map: string, packs: string[] = []) { await initNav(); await Promise.all(['weapons', 'arms', 'soldiers', 'cast', 'props', ...packs].map(loadPack)); return new Sim(await World.load(MAPS[map])); }
