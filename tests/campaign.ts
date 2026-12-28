/** Plays a whole campaign in one save, so that every choice reaches the missions after it: npx tsx tests/campaign.ts [us|rir] [d=0-3] [from=id] [god] [ops]
 *  This looks for dead ends, not for fairness: after three lost lives in a mission the bot cannot be hurt any more, and the result says so.
 *  The save is kept in the file that `save=` names, and a later run goes on from it. */
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { simOn } from './env';
import { mapAt, Mission, SILENT } from '../src/game/mission';
import { Bot } from './bot';
import { MISSIONS } from '../src/missions';
(async () => {
  const f = process.argv.slice(2), opt = (k: string) => f.find(q => q.startsWith(k + '='))?.slice(k.length + 1), side = f.includes('rir') ? 'rir' : 'us', diff = +(opt('d') ?? 1), wall = +(opt('w') ?? 100) * 1000, file = opt('save'), t0 = Date.now(), dt = 1 / 30;
  let choices: Record<string, unknown> = file && existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : {}; const all = Object.values(MISSIONS).filter(m => m.side === side && (f.includes('ops') || !m.op)); let i = opt('from') ? all.findIndex(m => m.id === opt('from')) : all.findIndex(m => !(m.id in choices)), sum = 0; if (i < 0) { console.log('The campaign is finished.'); return; }
  for (; i < all.length; i++) {
    const def = all[i]; let sim = await simOn(mapAt(def, 0), def.packs), tries = 0; const make = (c: Mission['last']) => { const m = new Mission(def, sim, { ...SILENT, dur: (_: string, t: string) => 1 + t.length / 15 }, diff); m.past = choices as Mission['past']; m.start(c, 0); m.p.s.god = f.includes('god') || tries > 2; const b = new Bot(m); b.extra = !f.includes('min'); return { m, b }; }; let { m, b } = make(null);
    while (m.state !== 'won') {
      if (Date.now() - t0 > wall) { console.log(`Out of time in ${def.id}, stage ${m.stage}, ${m.time.toFixed(0)} s, ${b.note}`); process.exit(3); } if (m.time > 2400) { const p = m.p.s; console.log(`${def.id} got stuck in stage ${m.stage}: ${b.note}`); console.log(JSON.stringify({ at: [p.x, p.y, p.z], god: p.god, use: m.p.use?.id, canUse: m.p.canUse, canMove: m.p.canMove, line: m.line?.text, goals: m.goals.filter(g => g.state === 'on').map(g => g.id) }), sim.vehicles.filter(v => Math.hypot(v.x - p.x, v.z - p.z) < 40).map(v => `${v.def.id} ${v.tag} ${v.alive ? 'whole' : 'wreck'} hp ${v.hp | 0} at ${[v.x, v.y, v.z].map(q => q.toFixed(1))} enter ${v.enter}`)); process.exit(1); }
      b.step(dt); if (m.p.s.god && m.p.v) { m.p.v.god = true; m.p.v.hp = m.p.v.def.hp; } m.step(dt); sim.step(dt); m.p.ctl.clear(); sim.events.length = 0; const st = m.state as string;
      if (st === 'dead' || st === 'fail' || st === 'travel') { if (st !== 'travel') tries++; else sum += m.time; const c = m.last; m.dispose(); sim = await simOn(mapAt(def, c?.stage ?? 0), def.packs); ({ m, b } = make(c)); }
    }
    choices = { ...choices, [def.id]: { ...(m.vars.out as object ?? {}), fell: { ...m.fell } } }; sum += m.time; if (file) writeFileSync(file, JSON.stringify(choices)); console.log(`${def.title.padEnd(22)} ${(m.time / 60).toFixed(1).padStart(5)} min  lost ${tries}${tries > 2 ? ' (could not be hurt from the 4th life on)' : ''}  ${JSON.stringify(choices[def.id])}`); m.dispose();
  }
  console.log(`Finished in one save. ${(sum / 60).toFixed(0)} minutes of missions.`); process.exit(0);
})().catch(e => { console.error(e); process.exit(2); });
