/** Quick checks that run before every publish. Longer play-throughs are in tests/walk.ts. */
import { existsSync, readFileSync } from 'node:fs'; import { beforeAll, describe, expect, it } from 'vitest';
import { simOn } from './env'; import { mapAt, Mission, SILENT } from '../src/game/mission'; import { MISSIONS } from '../src/missions'; import { CAST } from '../src/missions/cast'; import { barks, mission, missions } from '../tools/voice/lines'; import { DIFFS, GUNS, VEHS } from '../src/sim/defs';
const index = (f: string) => { const b = readFileSync(f), n = b.readUInt32LE(0); return { idx: JSON.parse(b.subarray(4, 4 + n).toString()).idx as Record<string, [number, number, number?][]>, body: b.length - 4 - n }; };
describe('voices', () => {
  for (const id of [...missions(), 'barks']) it(`every line of ${id} was recorded`, () => { const { idx, body } = index(`public/assets/audio/voice/${id}.pak`), l = id === 'barks' ? barks() : mission(id); expect(l.length).toBeGreaterThan(10); expect(l.filter(q => !idx[q.key]).map(q => q.text)).toEqual([]); for (const e of Object.values(idx).flat()) { expect(e[0] + e[1]).toBeLessThanOrEqual(body); expect(e[2]).toBeGreaterThan(.15); expect(e[2]).toBeLessThan(30); } });
});
describe('tables', () => {
  it('guns make sense', () => { for (const g of Object.values(GUNS)) { expect(g.name.length).toBeGreaterThan(1); expect(g.mag).toBeGreaterThan(0); expect(g.dmg).toBeGreaterThan(0); } });
  it('vehicles make sense', () => { for (const v of Object.values(VEHS)) { expect(v.hp).toBeGreaterThan(0); expect(v.name.length).toBeGreaterThan(1); } });
  it('difficulty rises', () => { for (let i = 1; i < DIFFS.length; i++) { expect(DIFFS[i].dmg).toBeGreaterThan(DIFFS[i - 1].dmg); expect(DIFFS[i].err).toBeLessThan(DIFFS[i - 1].err); } });
  it('menus have their pictures', () => { for (const n of ['title_us', 'title_rir', ...Object.keys(MISSIONS)]) expect(existsSync(`public/assets/art/${n}.webp`), n).toBe(true); });
});
for (const def of Object.values(MISSIONS)) describe(def.title, () => {
  beforeAll(() => { Math.random = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(99); });
  it.each(def.stages.map((s, i) => [i, s.name] as const))('stage %i, %s, starts and runs', async i => {
    const sim = await simOn(mapAt(def, i)), said: string[] = [], ui = { ...SILENT, dur: (_: string, t: string) => .4 + t.length / 40, say: (l: { who: string; text: string }) => { if (l) said.push(l.who); } } as unknown as typeof SILENT, m = new Mission(def, sim, ui, 1); m.start(null, i);
    for (let n = 0; n < 90 * 30 && (n < 1000 || !m.goals.length); n++) { m.p.s.hp = m.p.s.max; m.step(1 / 30); sim.step(1 / 30); sim.events.length = 0; if (m.p.v) m.p.v.hp = m.p.v.def.hp; if (m.state !== 'run') break; }
    expect(['run', 'travel']).toContain(m.state); expect(Number.isFinite(m.p.s.x + m.p.s.y + m.p.s.z)).toBe(true); expect(m.p.s.y).toBeGreaterThan(sim.height(m.p.s.x, m.p.s.z) - 1.2); expect(m.goals.length).toBeGreaterThan(0); for (const w of said) expect(CAST[w], w).toBeTruthy(); m.dispose();
  }, 60000);
});
