/** Puts posters and mailboxes into the world, and takes them away again once somebody has picked them up. */
import { RAD } from '../core/math';
import { FINDS, kindOf, type Find } from '../missions/finds';
import type { Mission } from './mission';
import { save, store } from './store';
export const has = (id: string) => save.found.includes(id);
/** Where it is: the middle of the picture, or the top of the box. */
const spot = (m: Mission, f: Find): [number, number, number] => { const [x, z] = f.at, s = m.sim; if (f.k === 'poster' && !f.board) return [x, f.y!, z]; const g = s.height(x, z), top = s.world.solids.floor(x, z, (f.y ?? g) + 1.3, 4); return [x, Math.max(g, top) + (f.board ? 1.52 : .36), z]; };
export function layOut(m: Mission) {
  const S = m.scene; for (const f of FINDS) {
    const there = f.m === m.def.id && f.from <= m.stage && m.stage <= (f.to ?? f.from), old = m.finds.get(f.id); if (!there) { old?.(); continue; } if (old || has(f.id)) continue;
    const [x, y, z] = spot(m, f), n: [number, number] = [-Math.sin(f.yaw * RAD), -Math.cos(f.yaw * RAD)], parts: { gone: boolean }[] = []; const pin = (img: string, X: number, Y: number, Z: number, w: number, h: number, pitch = 0) => { const q = S.flag(img, X, Y, Z, f.yaw, w, h); q.still = q.keep = true; /* Never quite dark, or nobody would find it at night. */ q.lit = .09; q.pitch = pitch; parts.push(q); };
    if (f.k === 'poster') { if (f.board) { const b = S.thing('noticeboard', x, y - 1.52, z, f.yaw * RAD); b.keep = true; parts.push(b); } const o = f.board ? .09 : .025; pin('po_' + f.id, x + n[0] * o, y, z + n[1] * o, .86, 1.21); }
    else { const b = S.thing('ammo', x, y - .36, z, f.yaw * RAD, { s: .7, tint: [.62, .8, 1.25] }); b.keep = true; parts.push(b); pin('po_env', x, y + .015, z, .34, .22, 90); pin('po_mail', x + n[0] * .225, y - .17, z + n[1] * .225, .46, .15); }
    let off = () => { }; const gone = () => { off(); m.unlabel('find_' + f.id); for (const q of parts) q.gone = true; m.finds.delete(f.id); }; m.finds.set(f.id, gone);
    const take = (by: string) => { if (has(f.id)) return; gone(); save.found.push(f.id); store(); const all = FINDS.filter(q => q.k === f.k); m.ui.sound('paper', x, y, z, .9); m.ui.note(`${by}${kindOf(f)} ${all.filter(q => has(q.id)).length} of ${all.length}`); m.ui.find(f); };
    off = m.sim.use({ x: x + n[0] * .5, y, z: z + n[1] * .5, r: 2.1, id: 'find_' + f.id, label: f.k === 'poster' ? 'Tear down the poster' : 'Take the letter', on: () => !m.inCut && m.p.canUse, act: () => take('') });
    m.go(function* () { for (; m.finds.get(f.id) === gone;) { yield .35; const me = m.p.v ?? m.p.s, d = Math.hypot(me.x - x, me.z - z), c = m.p.cam, see = !m.inCut && d > 3 && d < (f.road ? 60 : 15) && Math.abs(me.y - y) < 9 && m.sim.world.solids.clear(c.x, c.y, c.z, x + n[0] * .3, y + .1, z + n[1] * .3); if (see) m.label('find_' + f.id, kindOf(f), [x, y + (f.k === 'poster' ? .85 : .45), z], 'find'); else m.unlabel('find_' + f.id); if (f.road && m.p.v && d < 13 && Math.abs(m.p.v.v) < 7) { take('The loader climbs down and brings it back. '); return; } } }());
  }
}
