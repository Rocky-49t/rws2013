/** Artillery, smoke, air strikes and supplies. Each call is earned in a mission and used once. */
import { dist2, RAD } from '../core/math';
import { Mt } from '../world/solids';
import type { Team } from './defs';
import type { Sim } from './sim';
import type { Vehicle } from './vehicle';
export interface Call { id: string; name: string; desc: string; n: number; cool: number; wait: number }
export const CALLS: Record<string, { name: string; desc: string; cool: number; min: number; r: number; eta: number }> = {
  arty: { name: 'Artillery', desc: '155 mm battery, eight rounds', cool: 45, min: 35, r: 24, eta: 6 }, smoke: { name: 'Smoke', desc: 'A wall of smoke', cool: 30, min: 10, r: 16, eta: 4 }, a10: { name: 'A-10 gun run', desc: 'One pass along your line of sight', cool: 50, min: 40, r: 14, eta: 7 }, jet: { name: 'Air strike', desc: 'Two bombs, one spot', cool: 60, min: 70, r: 18, eta: 9 }, supply: { name: 'Resupply', desc: 'Ammunition and dressings', cool: 40, min: 0, r: 3, eta: 3 },
  tank: { name: 'Bad Decision', desc: 'One 120 mm round, wherever you point', cool: 15, min: 13, r: 7, eta: 3 },
  pike: { name: 'Pike', desc: 'One quiet round, whoever you point at', cool: 5, min: 0, r: 3, eta: 2 }, navy: { name: 'Five-inch gun', desc: 'Three naval shells, from very far away', cool: 9, min: 30, r: 9, eta: 3 },
  gun6: { name: 'The gun', desc: 'One shell. There are six of them.', cool: 7, min: 24, r: 11, eta: 5 },
  raqrain: { name: 'Raqrain', desc: 'Forty rockets, approximately there', cool: 55, min: 60, r: 42, eta: 5 }, glory: { name: 'Glorious Air Wing', desc: 'Several jets. All of them, actually.', cool: 45, min: 60, r: 26, eta: 6 },
};
/** `prop` crates are part of the map and already drawn. */
export interface Crate { x: number; y: number; z: number; n: number; prop?: boolean; rockets?: boolean }
export class Support {
  /** The tank that answers when somebody points at something. */ tank: Vehicle | null = null; onTank?: (x: number, y: number, z: number) => void; /** Calls that a mission answers itself. False gives the call back. */ onCall?: (id: string, x: number, y: number, z: number) => boolean; list: Call[] = []; crates: Crate[] = [];
  constructor(private s: Sim) { }
  give(id: string, n = 1) { const c = this.list.find(q => q.id === id); if (c) c.n += n; else { const d = CALLS[id]; this.list.push({ id, name: d.name, desc: d.desc, n, cool: d.cool, wait: 0 }); } this.s.emit({ t: 'note', m: CALLS[id].name + ' available', k: 'call' }); }
  step(dt: number) { for (const c of this.list) c.wait = Math.max(0, c.wait - dt); }
  /** Tries to call something down on a point. Refuses when friends would be hit. */
  call(id: string, x: number, y: number, z: number, yaw: number): boolean {
    const s = this.s, c = this.list.find(q => q.id === id), d = CALLS[id], p = s.player!.s; if (!c || c.n <= 0 || c.wait > 0) { s.emit({ t: 'call', id, k: 'no' }); return false; } if (dist2(p.x, p.z, x, z) < d.min) { s.emit({ t: 'note', m: 'Too close to your position', k: 'bad' }); s.emit({ t: 'call', id, k: 'no' }); return false; } if ((id === 'pike' || id === 'navy' || id === 'gun6') && !this.onCall?.(id, x, y, z)) { s.emit({ t: 'call', id, k: 'no' }); return false; } c.n--; c.wait = c.cool; s.emit({ t: 'call', id, k: 'ok' }); this.run(id, x, y, z, yaw, p.team); return true;
  }
  shell(x: number, z: number, team: Team, r = 9, dmg = 260, pen = 90, from = 'Artillery') { const s = this.s, y = s.world.solids.floor(x, z, s.height(x, z) + 40, 42); s.shots.add(x + s.rng.range(-20, 20), y + 320, z + s.rng.range(-20, 20), 0, -300, 0, { kind: 'shell', dmg: dmg / .42, pen, r, team, by: team === s.player?.s.team ? s.player.s : null, life: 4, g: 9.8, from }); s.emit({ t: 'sound', n: 'incoming', x, y: y + 2, z, v: 1 }); }
  run(id: string, x: number, y: number, z: number, yaw: number, team: Team) {
    const s = this.s, R = s.rng; if (id === 'arty') { s.after(4.2, () => this.shell(x, z, team)); for (let i = 0; i < 8; i++) s.after(7.5 + i * .62 + R.next() * .3, () => { const a = R.next() * 6.28, r = 17 * Math.sqrt(R.next()); this.shell(x + Math.cos(a) * r, z + Math.sin(a) * r, team); }); }
    else if (id === 'smoke') { for (let i = -2; i <= 2; i++) s.after(3.4 + Math.abs(i) * .4, () => { const px = x + Math.cos(yaw) * i * 9, pz = z - Math.sin(yaw) * i * 9; s.addSmoke(px, s.height(px, pz), pz); s.emit({ t: 'sound', n: 'smokepop', x: px, y, z: pz, v: 1 }); }); }
    else if (id === 'a10') this.gunrun(x, y, z, yaw, team);
    else if (id === 'jet' || id === 'glory') { const N = id === 'jet' ? 1 : 4, fx = -Math.sin(yaw + 1.2), fz = -Math.cos(yaw + 1.2); for (let k = 0; k < N; k++) { const ox = (k - (N - 1) / 2) * 26, sx = x - fz * ox, sz = z + fx * ox, P = (d: number, h: number): [number, number, number] => [sx + fx * (d - k * 60), y + h, sz + fz * (d - k * 60)]; s.after(k * .35, () => { s.flyer('jet', [P(-2600, 520), P(-900, 300), P(0, 240), P(900, 330), P(2800, 900)], { speed: 270, team, hp: 9e9 }); }); s.after(9.2 + k * .5, () => { for (let i = 0; i < 2; i++) { const a = R.next() * 6.28, r = (id === 'jet' ? 4 : 17) * Math.sqrt(R.next()); this.shell(sx + Math.cos(a) * r, sz + Math.sin(a) * r, team, 17, 620, 500, id === 'jet' ? 'Air strike' : 'Glorious Air Wing'); } }); } }
    else if (id === 'raqrain') { for (let i = 0; i < 40; i++) s.after(4 + i * .16 + R.next() * .2, () => { const a = R.next() * 6.28, r = 46 * Math.sqrt(R.next()); this.shell(x + Math.cos(a) * r, z + Math.sin(a) * r, team, 7, 170, 60, 'Raqrain'); }); }
    else if (id === 'tank') { this.tank?.strike(x, y + .3, z, () => this.onTank?.(x, y, z)); }
    else if (id === 'supply') { s.after(2.5, () => { this.crate(x, z); }); } void RAD;
  }
  /** One pass with the gun, along `yaw`. `far`: how far out it starts. `h`: height over the target on the way in, for hills in between. `at`: where the target is by then. */
  gunrun(x: number, y: number, z: number, yaw: number, team: Team, o: { far?: number; h?: [number, number, number]; at?: () => [number, number]; end?: () => void; /** Half the length of the strip that gets hit. */ len?: number; /** How hard it hits, against the real thing. */ k?: number } = {}) {
    const s = this.s, R = s.rng, fx = -Math.sin(yaw), fz = -Math.cos(yaw), [h0, h1, h2] = o.h ?? [420, 300, 130], F = o.far ?? 2100, P = (d: number, h: number): [number, number, number] => [x + fx * d, y + h, z + fz * d], f = s.flyer('a10', [P(-F, h0), P(-F * .52, h1), P(-420, h2), P(60, 78), P(420, 170), P(1300, 430), [x + fx * 2300 + fz * 700, y + 600, z + fz * 2300 - fx * 700]], { speed: 165, team, hp: 9e9 }); f.tag = 'a10'; let n = 0; const go = () => { if (n === 0 && o.at) [x, z] = o.at(); if (n === 0) { s.emit({ t: 'sound', n: 'brrt', x: f.x, y: f.y, z: f.z, v: 1 }); } const k = n / 62, d = (o.len ?? 58) * (k * 2 - 1), px = x + fx * d + R.gauss() * 2.4, pz = z + fz * d + R.gauss() * 2.4, py = s.height(px, pz) + .5; let dx = px - f.x, dy = py - f.y, dz = pz - f.z; const L = Math.hypot(dx, dy, dz) || 1; s.shots.add(f.x, f.y - .6, f.z, dx / L * 1000, dy / L * 1000, dz / L * 1000, { kind: 'cannon', dmg: 180 * (o.k ?? 1), pen: 150, r: 3, team, by: s.player!.s, tracer: n % 3 ? 0 : 2, life: 2, from: 'A-10' }); if (n % 2 === 0) s.explode(px, py, pz, 4.5, 90 * (o.k ?? 1), { by: s.player!.s, team, ground: true, mat: Mt.sand, small: true, pen: 60, from: 'A-10' }); if (n++ < 62) s.after(.032, go); else o.end?.(); }; const wait = () => { if (dist2(f.x, f.z, x, z) < 640) go(); else if (!f.gone) s.after(.03, wait); }; s.after(1, wait); return f;
  }
  /** Ammunition crate that refills whoever uses it. */
  crate(x: number, z: number, n = 3, o: { y?: number; prop?: boolean; rockets?: boolean } = {}): Crate { const s = this.s, y = o.y ?? s.world.solids.floor(x, z, s.height(x, z) + 2, 3), c: Crate = { x, y, z, n, prop: o.prop, rockets: o.rockets }; this.crates.push(c); s.use({ x, y: y + .5, z, r: 2.4, label: 'Resupply', id: 'crate' + this.crates.length, on: () => c.n > 0 && this.low(), hold: .6, act: () => { c.n--; this.refill(); } }); return c; }
  /** Every ammunition box that stands around on the map can be opened. */
  stock(n = 3) { for (const o of this.s.world.objs) if (o.p.m === 'ammo' && !this.crates.some(c => dist2(c.x, c.z, o.p.x, o.p.z) < .5)) this.crate(o.p.x, o.p.z, n, { y: o.p.y, prop: true }); }
  low() { const p = this.s.player!; return p.slots.some(g => g && (g.spare < g.def.spare)) || p.frags < 3 || p.dressings < 3 || p.smokes < 2; }
  /** Running out of something that matters. */
  need() { const p = this.s.player!, [a, , c] = p.slots; return !!a && a.spare < a.def.spare * .4 || !!c && c.mag + c.spare === 0 || p.dressings === 0; }
  refill() { const p = this.s.player!; for (const g of p.slots) if (g) { g.spare = g.def.spare; } p.frags = Math.max(p.frags, 3); p.smokes = Math.max(p.smokes, 2); p.dressings = Math.max(p.dressings, 3); this.s.emit({ t: 'sound', n: 'ammo', x: p.s.x, y: p.s.y, z: p.s.z, v: 0 }); this.s.emit({ t: 'note', m: 'Resupplied', k: 'ammo' }); }
}
