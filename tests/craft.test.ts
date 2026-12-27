/** Helicopters, boats, water and missiles, without a screen. */
import { describe, expect, it } from 'vitest';
import { simOn } from './env'; import { Player } from '../src/sim/player'; import type { Sim } from '../src/sim/sim'; import { dist2 } from '../src/core/math'; import { JD, LANE } from '../src/maps/jeddah';
const run = (s: Sim, t: number, f?: (t: number) => boolean | void) => { for (let i = 0; i < t * 30; i++) { if (f?.(i / 30)) return i / 30; s.step(1 / 30); s.events.length = 0; } return t; };
const PK = ['harbor', 'ships', 'boats', 'helis', 'bird'];
describe('craft', () => {
  it('a transport flies a route and lands where it was told to', async () => {
    const s = await simOn('jeddah', PK), v = s.vehicle('blackhawk', 260, 160, 0, { team: 'us' }); let down = false; run(s, 3); v.flyTo([[260, 40, 160], [250, 40, -120], [180, 30, -190], [139, 0, -190]], 34, { land: true, yaw: 1, done: () => { down = true; } }); const t = run(s, 70, () => down); expect(down).toBe(true); expect(t).toBeLessThan(60); expect(dist2(v.x, v.z, 139, -190)).toBeLessThan(6); expect(v.agl).toBeLessThan(.3); expect(v.hp).toBeGreaterThan(v.def.hp * .95);
  }, 30000);
  it('the player can take off, fly somewhere and set down gently', async () => {
    const s = await simOn('jeddah', PK), me = s.man('us', 262, 150, {}), p = new Player(s, me); p.give('m4a1', 'm9', null); const v = s.vehicle('littlebird', 260, 150, 0, { team: 'us', enter: true, crewed: false }); p.enter(v); expect(p.v).toBe(v); let hi = 0; run(s, 14, t => { p.ctl.clear(); p.ctl.jump = t > 1 && t < 7; p.ctl.mz = t > 5 && t < 9 ? 1 : 0; hi = Math.max(hi, v.agl); }); expect(hi).toBeGreaterThan(15); expect(dist2(v.x, v.z, 260, 150)).toBeGreaterThan(40); expect(v.alive).toBe(true); run(s, 25, () => { p.ctl.clear(); p.ctl.sink = true; return v.agl < .1; }); expect(v.agl).toBeLessThan(.2); expect(v.hp).toBeGreaterThan(v.def.hp * .85);
  }, 30000);
  it('climbs just as fast when a slow computer needs two steps for every picture', async () => {
    const h: number[] = []; for (const per of [1, 2]) { const s = await simOn('jeddah', PK), me = s.man('us', 262, 150, {}), p = new Player(s, me); p.give('m4a1', 'm9', null); const v = s.vehicle('littlebird', 260, 150, 0, { team: 'us', enter: true, crewed: false }); p.enter(v); for (let f = 0; f < 600 / per; f++) { p.ctl.rise = true; p.ctl.jump = true; for (let i = 0; i < per; i++) { s.step(1 / 60); p.ctl.clear(); } s.events.length = 0; } h.push(v.agl); } expect(h[0]).toBeGreaterThan(20); expect(h[1]).toBeGreaterThan(h[0] * .95);
  }, 30000);
  it('boats follow the lane through the minefield without touching a mine', async () => {
    const s = await simOn('jeddah', PK), n = s.world.standing('mine').length, v = s.vehicle('rhib', LANE[2][0] - 8, LANE[2][1], 1.57, { team: 'us' }); expect(n).toBeGreaterThan(25); v.ride(LANE.slice(2), 14); run(s, 60, () => dist2(v.x, v.z, LANE[LANE.length - 1][0], LANE[LANE.length - 1][1]) < 14); expect(dist2(v.x, v.z, LANE[LANE.length - 1][0], LANE[LANE.length - 1][1])).toBeLessThan(20); expect(s.world.standing('mine').length).toBe(n); expect(Math.abs(v.y)).toBeLessThan(1.6); expect(Math.abs(v.roll)).toBeLessThan(.5);
  }, 30000);
  it('people float, dive under the harbor boom, run out of air and climb out', async () => {
    const s = await simOn('jeddah', PK), me = s.man('us', JD.start.x, JD.start.z, { y: 0 }), p = new Player(s, me); p.give('m4a1', 'm9', null); run(s, 2); expect(p.swim).toBe(1); expect(me.y + 1.6).toBeGreaterThan(-.6); me.ay = -Math.PI / 2; run(s, 26, () => { p.ctl.clear(); p.ctl.mz = 1; p.ctl.sprint = true; return me.x > -172; }); const x0 = me.x; run(s, 6, () => { p.ctl.clear(); p.ctl.mz = 1; }); expect(me.x).toBeLessThan(-165.5); me.ap = -1.0; const t = run(s, 26, () => { p.ctl.clear(); p.ctl.mz = 1; if (me.y < -5.6) me.ap = 0; return me.x > -158; }); expect(t).toBeLessThan(18); expect(x0).toBeLessThan(-165); expect(p.swim).toBe(2); expect(p.air).toBeLessThan(.95); run(s, 60, () => { p.ctl.clear(); p.ctl.sink = true; return me.hp < 60 || p.dead; }); expect(me.hp).toBeLessThan(100);
  }, 30000);
  it('a shoulder-fired missile finds a helicopter, and flares fool it', async () => {
    for (const fl of [false, true]) { const s = await simOn('jeddah', PK), v = s.vehicle('blackhawk', 200, 0, 0, { team: 'us' }); v.y = 60; v.place(); v.spool = 1; v.hover(200, 60, 0, 0); const g = s.man('rir', 330, 0, { gun: 'rq47', alt: 'qarrow', yaw: Math.PI / 2 }); g.tgt = v; run(s, 1); const hp = v.hp; let shot = false; s.on(e => { if (e.t === 'shot' && e.snd === 'launcher') { shot = true; if (fl) v.flare(s); } }); run(s, 22, () => v.hp < hp - 60); expect(shot).toBe(true); if (fl) expect(v.hp).toBeGreaterThan(hp - 60); else expect(v.hp).toBeLessThan(hp - 60); }
  }, 60000);
});
