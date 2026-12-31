/** Posters and letters: they hang where somebody can see them, they can be reached, and they stay collected. */
import { afterEach, describe, expect, it, vi } from 'vitest';
import { gameOn } from './env'; import { mapAt, Mission, SILENT } from '../src/game/mission'; import { save } from '../src/game/store'; import { MISSIONS } from '../src/missions'; import { CAST } from '../src/missions/cast'; import { FINDS, LETTERS, POSTERS, type Find } from '../src/missions/finds'; import { F, newHit } from '../src/world/solids'; import signs from '../src/world/signs9.json';
const RAD = Math.PI / 180, run = (m: Mission, t: number) => { for (let i = 0; i < t * 30; i++) { m.skipping = m.inCut; m.step(1 / 30); m.sim.step(1 / 30); m.sim.events.length = 0; } };
afterEach(() => { save.found.length = 0; });
describe('the collection', () => {
  it('has two in every main mission, and each of them only once', () => {
    expect(new Set(FINDS.map(f => f.id)).size).toBe(FINDS.length); expect(new Set(FINDS.map(f => f.text)).size).toBe(FINDS.length); const main = (s: string) => Object.values(MISSIONS).filter(d => d.side === s && !d.op && d.hud !== 'none' && /^[cr]\d+$/.test(d.id)).map(d => d.id);
    for (const [l, s] of [[POSTERS, 'rir'], [LETTERS, 'us']] as const) { for (const id of main(s)) expect(l.filter(f => f.m === id).length, id).toBe(2); expect(l.length).toBe(main(s).length * 2); }
  });
  it('has a picture for every poster, a voice for every text, and stages that exist', () => { for (const f of FINDS) { expect(CAST[f.who], f.who).toBeTruthy(); if (f.k === 'poster') expect('po_' + f.id in signs, f.id).toBe(true); const d = MISSIONS[f.m]; expect(f.to ?? f.from).toBeGreaterThanOrEqual(f.from); expect(d.stages.length).toBeGreaterThan(f.to ?? f.from); } });
});
const maps = new Map<string, Find[]>(); for (const f of FINDS) { const id = mapAt(MISSIONS[f.m], f.from); maps.set(id, [...maps.get(id) ?? [], f]); }
describe('every spot', () => {
  for (const [id, l] of maps) it(`on ${id} can be seen, reached and picked up once`, async () => {
    for (const f of l) {
      const d = MISSIONS[f.m], s = await gameOn(id, d.packs), m = new Mission(d, s, { ...SILENT, find: vi.fn() }, 1), S = s.world.solids; m.start(null, f.from); run(m, .5); const u = s.uses.find(q => q.id === 'find_' + f.id)!; expect(u, f.id).toBeTruthy(); const [x, z] = f.at, n = [-Math.sin(f.yaw * RAD), -Math.cos(f.yaw * RAD)], hit = newHit();
      // flat against something, with nothing in front of it
      if (f.k === 'poster') { for (const [a, b] of f.board ? [[0, 0]] : [[0, 0], [.4, .55], [-.4, .55], [.4, -.55], [-.4, -.55]]) { const X = x + n[1] * a + n[0] * .5, Z = z - n[0] * a + n[1] * .5, h = S.ray(X, u.y + b, Z, -n[0], 0, -n[1], 1.5, F.shot, hit); if (!f.board) { expect(h, `${f.id} hangs on nothing at ${a}, ${b}`).toBeTruthy(); expect(hit.t, f.id).toBeGreaterThan(.46); expect(hit.t, f.id).toBeLessThan(.6); } } }
      // room to stand in front of it, and a way to get there on foot
      const fx = x + n[0] * 1.1, fz = z + n[1] * 1.1, base = u.y - (f.k === 'poster' ? 1.52 : .36), g = Math.max(s.height(fx, fz), S.floor(fx, fz, base + 1, 3)); expect(Math.abs(g - base), `${f.id}: the ground is ${(g - base).toFixed(2)} lower`).toBeLessThan(.75); expect(s.water > -1e5 && g < s.water, `${f.id} is under water`).toBe(false);
      const p = s.nav.snap(fx, g, fz); if (p) expect(Math.hypot(p[0] - fx, p[2] - fz), `${f.id}: nobody can stand there`).toBeLessThan(1.3); else for (const [a, b] of [[2, 0], [-2, 0], [0, 2], [0, -2]]) expect(Math.abs(s.height(fx + a, fz + b) - g), `${f.id} stands on a steep slope`).toBeLessThan(1);
      // picking it up
      if (m.p.v) m.p.exit(); u.act(); expect(save.found).toContain(f.id); expect(s.uses.some(v => v.id === u.id)).toBe(false); u.act(); expect(save.found.filter(v => v === f.id).length).toBe(1); expect(m.ui.find).toHaveBeenCalledTimes(1); run(m, .3); expect(m.scene.flags.filter(v => /^po_/.test(v.img) && !v.gone && Math.hypot(v.x - x, v.z - z) < 1).length).toBe(0); m.dispose();
      const again = new Mission(d, s, SILENT, 1); again.start(null, f.from); expect(again.finds.has(f.id)).toBe(false); again.dispose(); save.found.length = 0;
    }
  }, 60000);
});
describe('a crew', () => {
  it('gets the mail without anybody leaving the tank, as long as it slows down', async () => { for (const f of FINDS.filter(q => q.road)) { const d = MISSIONS[f.m], s = await gameOn(mapAt(d, f.from), d.packs), m = new Mission(d, s, { ...SILENT, find: vi.fn() }, 1); m.start(null, f.from); run(m, .5); const v = m.p.v!; expect(v, f.id).toBeTruthy(); const [x, z] = f.at; v.at(x + 8, s.height(x + 8, z), z, 0); const go = (speed: number) => { for (let i = 0; i < 20; i++) { v.x = x + 8; v.z = z; v.v = speed; m.step(1 / 30); } }; go(14); expect(save.found).not.toContain(f.id); go(3); expect(save.found, f.id).toContain(f.id); m.dispose(); } });
});
describe('scenes', () => {
  it('leave them where they are', async () => { const f = POSTERS.find(q => q.board)!, d = MISSIONS[f.m], s = await gameOn(mapAt(d, f.from), d.packs), m = new Mission(d, s, SILENT, 1); m.start(null, f.from); m.scene.clear(); run(m, .3); expect(m.scene.flags.some(q => q.img === 'po_' + f.id && !q.gone)).toBe(true); expect(m.scene.things.some(q => q.keep && !q.gone)).toBe(true); m.dispose(); });
});
