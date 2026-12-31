/** Quick checks that run before every publish. Longer play-throughs are in tests/walk.ts. */
import { existsSync, readFileSync } from 'node:fs'; import { beforeAll, describe, expect, it } from 'vitest';
import { simOn } from './env'; import { mapAt, Mission, SILENT } from '../src/game/mission'; import { TQ } from '../src/maps/tuwaiq';
import { MISSIONS } from '../src/missions'; import { CAST } from '../src/missions/cast'; import { barks, mission, missions } from '../tools/voice/lines'; import { DIFFS, GUNS, VEHS } from '../src/sim/defs';
const index = (f: string) => { const b = readFileSync(f), n = b.readUInt32LE(0); return { idx: JSON.parse(b.subarray(4, 4 + n).toString()).idx as Record<string, [number, number, number?][]>, body: b.length - 4 - n }; };
describe('people the story needs', () => {
  it('survive a burst from anybody', async () => { const s = await simOn(mapAt(MISSIONS.c6, 1), MISSIONS.c6.packs), m = new Mission(MISSIONS.c6, s, SILENT, 1); m.start(null, 1); for (let i = 0; i < 90 && !m.crew.samir; i++) { m.step(1 / 30); s.step(1 / 30); } const N = m.crew.samir; expect(N.god).toBe(true); for (const by of [m.p.s, null]) for (let i = 0; i < 12; i++) s.wound(N, 60, { kind: 'bullet', by, x: N.x, y: N.y + 1, z: N.z, dx: 1, dy: 0, dz: 0, team: by ? 'us' : 'rir' } as never); expect(N.alive).toBe(true); m.dispose(); });
});
describe('vehicles the story needs', () => {
  it('stay whole after a scene if they were never meant to break', async () => { const s = await simOn(mapAt(MISSIONS.s1, 1), MISSIONS.s1.packs), m = new Mission(MISSIONS.s1, s, SILENT, 1); m.start(null, 1); (m as unknown as { tasks: unknown[] }).tasks.length = 0; m.inCut = false; const t = s.vehicles.find(v => v.tag === 'tug')!; for (const god of [true, false]) { t.god = god; m.p.enter(t); m.go(m.cut(function* () { yield .2; })); for (let i = 0; i < 20; i++) m.step(1 / 30); expect(m.inCut).toBe(false); expect(!!t.god).toBe(god); m.p.exit(true); } m.dispose(); });
  it('end the mission when the only way home is lost', async () => { for (const st of [0, 4]) { const s = await simOn(mapAt(MISSIONS.c7, st), MISSIONS.c7.packs), m = new Mission(MISSIONS.c7, s, SILENT, 0); m.start(null, st); const run = (n: number) => { for (let i = 0; i < n * 30 && m.state === 'run'; i++) { m.step(1 / 30); s.step(1 / 30); s.events.length = 0; } }; run(4); const B = s.vehicles.find(v => v.tag === 'bird')!; B.god = false; B.die(s, null); m.p.s.god = true; run(6); expect(m.state).toBe('fail'); m.dispose(); } });
});
describe('supplies', () => {
  const maps = new Map<string, string[]>(); for (const d of Object.values(MISSIONS)) d.stages.forEach((_, i) => { const id = mapAt(d, i); maps.set(id, [...new Set([...maps.get(id) ?? [], ...d.packs])]); });
  for (const [id, packs] of maps) it(`every ammunition crate on ${id} can be reached`, async () => { const s = await simOn(id, packs), W = s.world.solids, bad = s.world.objs.filter(o => o.p.m === 'ammo').filter(({ p }) => s.water > -1e5 && p.y < s.water - .4 || p.y < s.height(p.x, p.z) - .6 || ![[1.2, 0], [-1.2, 0], [0, 1.2], [0, -1.2]].some(([a, b]) => Math.abs(W.floor(p.x + a, p.z + b, p.y + 1.2, 3) - p.y) < .7)); expect(bad.map(({ p }) => [p.x, p.y, p.z])).toEqual([]); });
});
describe('published build', () => {
  // The compressor once dropped the line that centered the forms: the page hung below the edge of the screen, but only on the live site.
  it('no style that moves something is lost when the styles are compressed', async () => { const { transform } = await import('lightningcss'), src = readFileSync('src/ui/style.css', 'utf8'), out = transform({ filename: 'style.css', code: Buffer.from(src), minify: true }).code.toString(); for (const k of ['translate', 'rotate', 'scale']) { const n = (t: string) => (t.match(new RegExp(`[;{\\s]${k}:`, 'g')) ?? []).length; expect([k, n(out)]).toEqual([k, n(src)]); } });
});
describe('voices', () => {
  for (const id of [...missions(), 'barks']) it(`every line of ${id} was recorded`, () => { const { idx, body } = index(`public/assets/audio/voice/${id}.pak`), l = id === 'barks' ? barks() : mission(id); expect(l.length).toBeGreaterThan(10); expect(l.filter(q => !idx[q.key]).map(q => q.text)).toEqual([]); for (const e of Object.values(idx).flat()) { expect(e[0] + e[1]).toBeLessThanOrEqual(body); expect(e[2]).toBeGreaterThan(.15); expect(e[2]).toBeLessThan(30); } });
});
describe('tables', () => {
  it('guns make sense', () => { for (const g of Object.values(GUNS)) { expect(g.name.length).toBeGreaterThan(1); expect(g.mag).toBeGreaterThan(0); expect(g.dmg).toBeGreaterThan(0); } });
  it('vehicles make sense', () => { for (const v of Object.values(VEHS)) { expect(v.hp).toBeGreaterThan(0); expect(v.name.length).toBeGreaterThan(1); } });
  it('difficulty rises', () => { for (let i = 1; i < DIFFS.length; i++) { expect(DIFFS[i].dmg).toBeGreaterThan(DIFFS[i - 1].dmg); expect(DIFFS[i].err).toBeLessThan(DIFFS[i - 1].err); } });
  it('missions only hand out weapons that exist', () => { for (const d of Object.values(MISSIONS)) for (const g of [...d.kit, d.loadout?.a, d.loadout?.b, d.loadout?.c].filter(Boolean) as string[]) { expect(GUNS[g], `${d.id}: ${g}`).toBeTruthy(); expect(existsSync(`public/assets/art/gun_${g}.webp`), g).toBe(true); } });
  it('menus have their pictures', () => { for (const n of ['title_us', 'title_rir', ...Object.keys(MISSIONS)]) expect(existsSync(`public/assets/art/${n}.webp`), n).toBe(true); });
});
for (const def of Object.values(MISSIONS)) describe(def.title, () => {
  beforeAll(() => { Math.random = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(99); });
  it.each(def.stages.map((s, i) => [i, s.name] as const))('stage %i, %s, starts and runs', async i => {
    const sim = await simOn(mapAt(def, i), def.packs), said: string[] = [], ui = { ...SILENT, dur: (_: string, t: string) => .4 + t.length / 40, say: (l: { who: string; text: string }) => { if (l) said.push(l.who); } } as unknown as typeof SILENT, m = new Mission(def, sim, ui, 1); m.start(null, i);
    for (let n = 0; n < 90 * 30 && (n < 1000 || !m.goals.length); n++) { m.p.s.hp = m.p.s.max; m.step(1 / 30); sim.step(1 / 30); sim.events.length = 0; if (m.p.v) m.p.v.hp = m.p.v.def.hp; if (m.state !== 'run') break; }
    expect(i === def.stages.length - 1 ? ['run', 'travel', 'won'] : ['run', 'travel']).toContain(m.state); expect(Number.isFinite(m.p.s.x + m.p.s.y + m.p.s.z)).toBe(true); expect(m.p.s.y).toBeGreaterThan(sim.height(m.p.s.x, m.p.s.z) - 1.2); if (m.state !== 'won') expect(m.goals.length).toBeGreaterThan(0); for (const w of said) expect(CAST[w], w).toBeTruthy(); m.dispose();
  }, 60000);
});
describe('tank warfare', () => {
  it('everything an objective wants destroyed can be destroyed, by shooting where its marker points', async () => {
    const s = await simOn('tuwaiq'); for (const tag of ['relay', 'sam0', 'sam1', 'sam2']) { expect(s.world.standing(tag).length, tag).toBeGreaterThan(0); for (const o of s.world.standing(tag)) { const y = s.height(o.cx, o.cz) + (tag === 'relay' ? 4 : o.cy - s.height(o.cx, o.cz)); const h = [0, 1, 2, 3].filter(k => { const a = k * Math.PI / 2, x = o.cx + Math.cos(a) * 9, z = o.cz + Math.sin(a) * 9; return !s.world.solids.clear(x, y, z, o.cx, y, o.cz, 255); }); expect(h.length, tag + ' ' + o.p.m).toBeGreaterThan(1); s.world.hurt(o, 99999); } expect(s.world.standing(tag).length, tag).toBe(0); }
  }, 30000);
  it('enemy counters include reinforcements', async () => {
    const s = await simOn('border'), m = new Mission(MISSIONS.r1, s, SILENT, 1); m.start(null, 0); const e = [m.wave('sad', 6, 0, -150, [0, -150], {})], n = m.tally(e)[1]; expect(m.tally(e)).toEqual([0, n]); e.push(m.wave('sad', 6, 0, -200, [0, -200], {})); expect(m.tally(e)).toEqual([0, n * 2]); e[0].m[0].alive = false; expect(m.tally(e)).toEqual([1, n * 2]); m.dispose();
  }, 30000);
  it('the last position of the tank mission overlooks the plain', async () => {
    const s = await simOn('tuwaiq'), R = TQ.rim; for (const [dx, dz] of [[0, 14], [20, -40], [10, 60], [30, 20]]) { let n = 0, all = 0; const x = R.x + dx, z = R.z + dz, y = s.height(x, z) + 2.4; for (let px = -1200; px <= 480; px += 120) for (const pz of [1020, 1200, 1400]) { all++; if (s.world.solids.clear(x, y, z, px, s.height(px, pz) + 1.6, pz, 2, null, 3)) n++; } expect(n / all, `${dx} ${dz}`).toBeGreaterThan(.55); }
  }, 30000);
  it('a turret can aim at something closer than its barrel is long', async () => {
    const s = await simOn('tuwaiq'), v = s.vehicle('m1a2', -100, 1500, 0, { team: 'us' }), def = MISSIONS.c3, m = new Mission(def, s, SILENT, 1); m.start(null, 0); m.p.enter(v); m.p.s.ay = 0; m.p.s.ap = -.5; for (let i = 0; i < 90; i++) { m.p.step(1 / 30); s.step(1 / 30); s.events.length = 0; } expect(Math.abs(v.ty)).toBeLessThan(.4); m.dispose();
  }, 30000);
  it('a tank with no spare parts can still get moving again', async () => {
    const s = await simOn('tuwaiq'), m = new Mission(MISSIONS.c3, s, SILENT, 1); m.start(null, 0); for (let i = 0; i < 90; i++) { m.step(1 / 30); s.step(1 / 30); s.events.length = 0; } const p = m.p, v = p.v!; expect(v).toBeTruthy(); p.kits = 0; v.tracks = 0; p.ctl.clear(); p.ctl.dress = true; p.step(1 / 30); p.ctl.clear(); for (let i = 0; i < 400; i++) p.step(1 / 30); expect(v.tracks).toBe(1); m.dispose();
  }, 30000);
});
