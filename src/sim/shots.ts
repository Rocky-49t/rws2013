/** Everything in flight. Bullets, shells, rockets, grenades and bombs share one pool and one update. */
import { clamp } from '../core/math';
import { F, Mt, newHit, type Hit } from '../world/solids';
import type { NadeDef, ShotKind, Team } from './defs';
import type { Float, Sim } from './sim';
import type { Soldier } from './soldier';
import type { Vehicle } from './vehicle';

export interface Shot { on: boolean; kind: ShotKind | 'frag' | 'smoke'; x: number; y: number; z: number; vx: number; vy: number; vz: number; px: number; py: number; pz: number; ox: number; oy: number; oz: number; g: number; drag: number; dmg: number; pen: number; r: number; team: Team; by: Soldier | Vehicle | null; t: number; life: number; tracer: number; dist: number; thrust: number; guide: (() => [number, number, number] | null) | null; near: boolean; nade: NadeDef | null; rest: number; snd: number; from: string }
export interface ShotOpts { kind?: Shot['kind']; dmg?: number; pen?: number; r?: number; team: Team; by?: Soldier | Vehicle | null; life?: number; tracer?: number; g?: number; drag?: number; thrust?: number; guide?: Shot['guide']; nade?: NadeDef; from?: string }
export class Shots {
  l: Shot[] = []; private hit: Hit = newHit(); private free: Shot[] = [];
  constructor(private s: Sim) { }
  add(x: number, y: number, z: number, vx: number, vy: number, vz: number, o: ShotOpts): Shot {
    const q = this.free.pop() ?? {} as Shot; Object.assign(q, { on: true, kind: o.kind ?? 'bullet', x, y, z, vx, vy, vz, px: x, py: y, pz: z, ox: x, oy: y, oz: z, g: o.g ?? 9.8, drag: o.drag ?? 0, dmg: o.dmg ?? 30, pen: o.pen ?? .3, r: o.r ?? 0, team: o.team, by: o.by ?? null, t: 0, life: o.life ?? 3, tracer: o.tracer ?? 0, dist: 0, thrust: o.thrust ?? 0, guide: o.guide ?? null, near: false, nade: o.nade ?? null, rest: 0, snd: 0, from: o.from ?? '' }); this.l.push(q); return q;
  }
  private end(i: number) { const q = this.l[i]; q.on = false; this.l[i] = this.l[this.l.length - 1]; this.l.pop(); q.by = null; q.guide = null; this.free.push(q); }
  step(dt: number) {
    const w = this.s.world.solids; for (let i = this.l.length - 1; i >= 0; i--) {
      const q = this.l[i]; q.t += dt; q.px = q.x; q.py = q.y; q.pz = q.z; if (q.nade) { if (this.nade(q, dt)) this.end(i); continue; } if (q.t > q.life) { if (q.r > 3) this.s.explode(q.x, q.y, q.z, q.r, q.dmg, { by: q.by, team: q.team, pen: q.pen, air: true, from: q.from }); this.end(i); continue; }
      let sp = Math.hypot(q.vx, q.vy, q.vz); if (q.thrust > 0 && sp < 320) { const k = 1 + q.thrust * dt / sp; q.vx *= k; q.vy *= k; q.vz *= k; } if (q.drag) { const k = Math.exp(-q.drag * dt); q.vx *= k; q.vz *= k; q.vy *= k; } q.vy -= q.g * dt;
      if (q.guide && q.t > .25) { const p = q.guide(); if (p) { let dx = p[0] - q.x, dy = p[1] - q.y, dz = p[2] - q.z; const L = Math.hypot(dx, dy, dz) || 1; dx /= L; dy /= L; dz /= L; sp = Math.hypot(q.vx, q.vy, q.vz); const k = Math.min(1, dt * 3.2); let nx = q.vx / sp * (1 - k) + dx * k, ny = q.vy / sp * (1 - k) + dy * k, nz = q.vz / sp * (1 - k) + dz * k; const M = Math.hypot(nx, ny, nz); q.vx = nx / M * sp; q.vy = ny / M * sp; q.vz = nz / M * sp; } }
      let left = dt, guard = 0; while (left > 0 && guard++ < 4) {
        sp = Math.hypot(q.vx, q.vy, q.vz); const L = sp * left; if (L < 1e-4) break; const dx = q.vx / sp, dy = q.vy / sp, dz = q.vz / sp; const own = q.by && 'def' in q.by && 'mover' in q.by ? q.by : null; const h = this.hit; this.s.world.blunt = q.r > 1.5 || q.dmg >= 200; const solid = w.ray(q.x, q.y, q.z, dx, dy, dz, L, F.shot, h, own); this.s.world.blunt = false; const lim = solid ? h.t : L;
        if (this.s.floats.length) { let F0: Float | null = null, ft = lim; for (const f of this.s.floats) { if (f.hot && q.r < 5) continue; const ax = f.x - q.x, ay = f.y - q.y, az = f.z - q.z, b = ax * dx + ay * dy + az * dz; if (b < 0 || b > ft + f.r) continue; if (ax * ax + ay * ay + az * az - b * b < f.r * f.r) { F0 = f; ft = Math.max(0, b - f.r); } } if (F0) { const own = !!q.by && (q.by === this.s.player?.s || !!(q.by as Vehicle).player); if (own || F0.hot || q.team !== 'rir') { q.x += dx * ft; q.y += dy * ft; q.z += dz * ft; this.s.emit({ t: 'ricochet', x: q.x, y: q.y, z: q.z } as never); if (q.r > 1) this.s.explode(q.x, q.y, q.z, q.r, q.dmg, { by: q.by, team: q.team, small: q.r < 3 }); else this.s.hurtFloat(F0, q.dmg, own); this.end(i); break; } } } const who = this.s.hitSoldier(q, dx, dy, dz, lim); if (who) { const d = who.t; q.x += dx * d; q.y += dy * d; q.z += dz * d; if (q.kind === 'bullet') { const far = clamp((q.dist - 60) / 340, 0, 1); this.s.wound(who.s, q.dmg * (1 - far * .45) * who.k, { by: q.by, team: q.team, x: q.x, y: q.y, z: q.z, dx, dy, dz, head: who.part === 0, kind: q.dmg > 60 ? 'heavy' : 'bullet', from: q.from }); q.dmg *= .45; if (q.dmg < 14) { this.end(i); break; } left -= d / sp; q.x += dx * .5; q.y += dy * .5; q.z += dz * .5; q.dist += d + .5; continue; } this.burst(q, dx, dy, dz, null); this.end(i); break; }
        if (dy < 0 && this.s.water > -1e5) { const sea = this.s.water, t = (sea - q.y) / dy; if (t >= 0 && t < lim && q.y > sea) { const x = q.x + dx * t, z = q.z + dz * t; q.x = x; q.y = sea; q.z = z; this.s.emit({ t: 'splash', x, y: sea, z, k: q.r > 3 ? 4 : q.dmg > 55 ? 1.1 : .5 }); if (q.r > 3) this.s.explode(x, sea + .2, z, q.r, q.dmg * .5, { by: q.by, team: q.team, from: q.from, small: true }); this.end(i); break; } }
        if (!solid) { q.x += dx * L; q.y += dy * L; q.z += dz * L; q.dist += L; break; }
        q.x = h.x; q.y = h.y; q.z = h.z; q.dist += h.t; left -= h.t / sp;
        if (q.kind === 'bullet') {
          if (h.mover) { const v = h.mover.owner as Vehicle; v.hitBy?.(q, h, dx, dy, dz); this.s.emit({ t: 'impact', h: { ...h }, dx, dy, dz, k: q.dmg > 60 ? 1.6 : 1 }); this.end(i); break; }
          const ob = h.id >= 0 ? this.s.world.objs[w.own[h.id]] : null; this.s.emit({ t: 'impact', h: { ...h }, dx, dy, dz, k: q.dmg > 60 ? 1.7 : 1 }); if (ob) this.s.world.hurt(ob, q.dmg * .6, true);
          const thin = h.id >= 0 && (w.fl[h.id] & F.thin) || h.mat === Mt.glass || h.mat === Mt.fabric; if (thin || (h.mat === Mt.wood && q.pen > .35) || (h.mat === Mt.plaster && q.pen > .6)) { const cost = h.mat === Mt.glass || h.mat === Mt.fabric ? .08 : h.mat === Mt.wood ? .3 : .42; q.dmg *= 1 - cost; if (q.dmg > 10) { const k = .24; q.x += dx * k; q.y += dy * k; q.z += dz * k; q.vx *= .8; q.vz *= .8; q.vy *= .8; continue; } }
          const gr = Math.abs(dx * h.nx + dy * h.ny + dz * h.nz); if (gr < .22 && (h.mat === Mt.metal || h.mat === Mt.concrete || h.mat === Mt.rock) && this.s.rng.chance(.4)) this.s.emit({ t: 'ricochet', x: h.x, y: h.y, z: h.z }); this.end(i); break;
        }
        this.burst(q, dx, dy, dz, h); this.end(i); break;
      }
    }
  }
  /** Shells, rockets and missiles arriving. */
  private burst(q: Shot, dx: number, dy: number, dz: number, h: Hit | null) {
    const s = this.s; if (h?.mover) { const v = h.mover.owner as Vehicle; v.hitBy?.(q, h, dx, dy, dz); s.emit({ t: 'impact', h: { ...h }, dx, dy, dz, k: 3 }); }
    if (q.kind === 'ap' && !h?.mover) { if (h) { s.emit({ t: 'impact', h: { ...h }, dx, dy, dz, k: 4 }); const ob = h.id >= 0 ? s.world.objs[s.world.solids.own[h.id]] : null; if (ob) s.world.hurt(ob, q.dmg * .5); } s.explode(q.x, q.y, q.z, 3.2, 80, { by: q.by, team: q.team, ground: !!h?.terrain, mat: h?.mat, from: q.from }); return; }
    if (q.kind === 'cannon') { if (!h?.mover) s.explode(q.x, q.y, q.z, 2.2, 46, { by: q.by, team: q.team, ground: !!h?.terrain, mat: h?.mat, small: true, from: q.from }); const ob = h && h.id >= 0 ? s.world.objs[s.world.solids.own[h.id]] : null; if (ob) s.world.hurt(ob, q.dmg); return; }
    if (q.kind === 'ap') { s.explode(q.x, q.y, q.z, 2.4, 50, { by: q.by, team: q.team, ground: false, mat: Mt.armor, small: true, from: q.from }); return; }
    const ob = h && h.id >= 0 ? s.world.objs[s.world.solids.own[h.id]] : null; if (ob) s.world.hurt(ob, q.dmg * .8); s.explode(q.x + (h?.nx ?? 0) * .3, q.y + (h?.ny ?? 0) * .3, q.z + (h?.nz ?? 0) * .3, Math.max(4, q.r), q.dmg * .42, { by: q.by, team: q.team, ground: !!h?.terrain || (h?.ny ?? 0) > .6, mat: h?.mat, skip: h?.mover?.owner as Vehicle ?? null, from: q.from });
  }
  private nade(q: Shot, dt: number): boolean {
    const n = q.nade!; if (n.kind === 'smoke' && q.t > n.fuse) { this.s.addSmoke(q.x, q.y, q.z); return true; } if (q.t > n.fuse) { this.s.explode(q.x, q.y + .1, q.z, n.r, n.dmg, { by: q.by, team: q.team, ground: true, mat: Mt.sand, from: q.from }); return true; } if (q.rest > 4) return false;
    q.vy -= 9.8 * dt; const sp = Math.hypot(q.vx, q.vy, q.vz), L = sp * dt; if (L < 1e-5) return false; const dx = q.vx / sp, dy = q.vy / sp, dz = q.vz / sp, h = this.hit; if (this.s.world.solids.ray(q.x, q.y, q.z, dx, dy, dz, L + .04, F.shot, h)) { q.x = h.x + h.nx * .05; q.y = h.y + h.ny * .05; q.z = h.z + h.nz * .05; const d = q.vx * h.nx + q.vy * h.ny + q.vz * h.nz; if (sp > 2) this.s.emit({ t: 'bounce', x: q.x, y: q.y, z: q.z }); const e = 1.36, fr = .62; q.vx = (q.vx - e * d * h.nx) * fr; q.vy = (q.vy - e * d * h.ny) * fr; q.vz = (q.vz - e * d * h.nz) * fr; if (sp < 1.4 && h.ny > .5) q.rest++; } else { q.x += dx * L; q.y += dy * L; q.z += dz * L; } return false;
  }
  clear() { this.l.length = 0; }
}
