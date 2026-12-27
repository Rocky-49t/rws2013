/** Small things that several missions need. */
import { clamp, dist2, wrap, yawOf } from '../core/math';
import type { Mission, P3, Script } from '../game/mission';
import type { Soldier } from '../sim/soldier';
import type { Squad } from '../sim/squad';
import { F } from '../world/solids';

/** The closest enemy still fighting, so a marker always leads somewhere. */
export function nearest(m: Mission, l: Squad[]): P3 | null { let b: P3 | null = null, d = 1e9; const p = m.p.v ?? m.p.s; for (const q of l) for (const s of q.m) if (s.alive && !s.surr) { const e = dist2(s.x, s.z, p.x, p.z); if (e < d) { d = e; b = [s.x, s.y, s.z]; } } return b; }
/** Can the player see this spot right now? */
export function seen(m: Mission, x: number, z: number, y?: number) { const c = m.p.cam, h = y ?? m.sim.height(x, z) + 1.4; return Math.abs(wrap(yawOf(x - c.x, z - c.z) - c.yaw)) < 1.05 && m.sim.world.solids.clear(c.x, c.y, c.z, x, h, z, F.sight); }
/** The closest of several places that is far enough away and out of sight. */
export function hidden(m: Mission, pts: [number, number][], min = 80): [number, number] { const p = m.p.v ?? m.p.s, l = [...pts].sort((a, b) => dist2(a[0], a[1], p.x, p.z) - dist2(b[0], b[1], p.x, p.z)); return l.find(q => dist2(q[0], q[1], p.x, p.z) > min && !seen(m, q[0], q[1])) ?? l.find(q => dist2(q[0], q[1], p.x, p.z) > min) ?? l[l.length - 1]; }
/** Tells whether the player is close to somebody on the same floor. */
export const beside = (m: Mission, s: { x: number; y: number; z: number }, r: number) => { const p = m.p.s; return !m.p.v && dist2(p.x, p.z, s.x, s.z) < r && Math.abs(p.y - s.y) < 1.7; };
export const clock = (t: number) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, '0')}`;
/** People who do not fight: they follow, they duck, they get on the bus. */
export function family(m: Mission, name: string, l: { x: number; z: number; y?: number; model: string; tint?: [number, number, number]; size?: number; pace?: number; yaw?: number; name?: string }[]): Squad { const q = m.sim.newSquad('civ', name); q.canBreak = false; for (const o of l) { const s = q.add(m.sim.man('civ', o.x, o.z, { y: o.y, model: o.model, tint: o.tint, yaw: o.yaw, name: o.name ?? '' })); s.god = true; s.size = o.size ?? 1; s.pace = o.pace ?? 1; } return q; }
/** Turns people toward whoever is close, like people do. */
export const face = (s: Soldier, x: number, z: number) => { s.face = yawOf(x - s.x, z - s.z); };
/** Has anybody unfriendly noticed? Counts up while the player stands in plain view of people who are not looking for trouble. */
export function* unseen(m: Mission, l: Soldier[], o: { r: number; t?: number; on: () => boolean; alarm: (why: 'seen' | 'heard' | 'hurt') => void }): Script {
  let k = 0, shot = 0; const hp = l.map(s => s.hp), off = m.sim.on(e => { if (e.t === 'shot' && e.own && !e.supp && l.some(s => s.alive && dist2(s.x, s.z, e.x, e.z) < 75)) shot = 1; }); const p = m.p;
  while (o.on()) { yield .12; if (shot) { off(); o.alarm('heard'); return; } if (l.some((s, i) => !s.alive || s.hp < hp[i])) { off(); o.alarm('hurt'); return; } let v = 0; for (const s of l) { const d = dist2(s.x, s.z, p.s.x, p.s.z), R = o.r * (p.s.stance === 2 ? .45 : p.s.stance ? .66 : 1); if (d > R) continue; const a = Math.abs(wrap(yawOf(p.s.x - s.x, p.s.z - s.z) - s.ay)); if (a > 1.25 && d > 2.2) continue; if (m.sim.world.solids.clear(s.x, s.y + 1.4, s.z, p.s.x, p.s.y + (p.s.stance === 2 ? .3 : p.s.stance ? .9 : 1.4), p.s.z, F.sight)) v = Math.max(v, 1.5 - d / R); } k = clamp(k + (v ? v * .12 : -.05), 0, 9); if (k > (o.t ?? .7)) { off(); o.alarm('seen'); return; } } off();
}
