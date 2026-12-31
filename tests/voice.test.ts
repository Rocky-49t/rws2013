/** Nobody in this game is silent. Every sentence in the mission files needs a recording, and the tool that collects them must understand every place where somebody speaks. */
import { describe, expect, it } from 'vitest'; import { readFileSync } from 'node:fs';
import { barks, mission, missions } from '../tools/voice/lines';
/** Places where the sentence arrives in a variable. All of these read lists of [who, text], and the lists are collected where they stand. */
const READ = ['c12 ...d', 'ci w', 'ci x', 'ep t', 'r11 ...t', 'r11 { gap: .1 }', 'r11 q[0]', 'r11 q[1]', 's5 ...A[0]', 's6 line[0]', 's6 line[1]', 'r6 ...LAST[k]', 'r6 { gap: .3 }'];
const pack = (id: string) => { const b = readFileSync(`public/assets/audio/voice/${id}.pak`), n = b.readUInt32LE(0); return new Set(Object.keys(JSON.parse(b.subarray(4, 4 + n).toString()).idx)); };
describe.each(missions())('%s', id => {
  it('has a recording for every line, and no line that the collector cannot read', () => {
    const holes: string[] = [], lines = mission(id, holes); const have = pack(id); expect(lines.filter(l => !have.has(l.key)).map(l => `${l.who}: ${l.text}`)).toEqual([]);
    expect(holes.filter(h => !READ.includes(`${id} ${/`(.*?)` in /s.exec(h)![1]}`))).toEqual([]);
  });
});
it('has a recording for everything that soldiers shout', () => { const have = pack('barks'); expect(barks().filter(l => !have.has(l.key)).map(l => l.key)).toEqual([]); });
