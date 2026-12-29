import type { MapDef } from '../world/maptypes';
/** The Ministry of Victory, Raqhrad: the writing hall on the third floor. North is where the Leader hangs. */
export const MV = {
  cols: [-5.2, -2.75, 2.75, 5.2], rows: [-7.4, -4.2, -1.0, 2.2, 5.4, 8.6], /** Raqi's desk. */ desk: { x: 2.75, z: 2.2 }, seat: { x: 2.75, z: 2.98 }, /** The drawer that is supposed to be for pencils: its front, closed. */ drawer: [3.28, .61, 2.552] as [number, number, number],
  /** Where the capsule lands. */ tube: [2.09, 1.13, 1.98] as [number, number, number], dirra: { x: 5.2, z: 2.98 }, door: { x: 0, z: 14 }, podium: { x: 2.1, y: .54, z: -12.7 }, tv: { x: -5.35, z: -10.1, yaw: 28 }, board: [-7.88, 3.55, -5.5] as [number, number, number], bin: { x: 4.02, z: 3.25 }, aisle: 0, /** Where the supervisor sits, facing everybody. */ boss: { x: 5.7, z: -11.4 },
};
export const ministry: MapDef = {
  id: 'ministry', name: 'Ministry of Victory, Raqhrad', size: 200, n: 33, m: 256, seed: 31, cell: .25, packs: ['ministry', 'props'], night: { x: 0, z: 0, size: 40, k: 1, dim: true },
  look: { sky: 'morning', turn: 24, sunDir: [.76, .60, .24], exposure: .50, sunK: 4.2, ambK: .34, fog: .0004, fogFall: .01, fogTint: [1.04, 1, .92], contrast: 1.08, saturation: 1.08, gain: [1.04, 1.0, .93], dust: [.62, .54, .42, .35], shaft: .5, haze: .1, vignette: .26, adaptMax: 1.5 },
  ground: { layers: ['dirt', 'dirt', 'dirt', 'dirt', 'dirt', 'dirt'], tints: ['#8a7a5e', '#8a7a5e', '#8a7a5e', '#8a7a5e', '#8a7a5e', '#8a7a5e'] },
  roads: [], shape(s) { s.each(() => -.4); },
  place(p) {
    const I = (m: string, x: number, z: number, yaw = 0, y = 0, o: Parameters<typeof p.put>[4] = {}) => p.put(m, x, z, yaw, { y, ...o }), N = 180, E = 90, W = 270; I('mvhall', 0, 0);
    for (const x of MV.cols) for (const z of MV.rows) { const me = x === MV.desk.x && z === MV.desk.z; I(me ? 'mdeskr' : 'mdesk', x, z); I('mchair', x + (me ? .34 : 0), z + (me ? .86 : .72), me ? 24 : 0, 0, me ? { tag: 'mine' } : {}); p.light(x - .40, 1.02, z - .24, [1.05, .78, .42], 1.7); }
    for (const z of [-11, -5.5, 0, 5.5, 11]) for (const x of [-3.9, 3.9]) { I('globes', x, z, 0, 7.2); p.light(x, 5.75, z, [15, 12.6, 9.2], 11); } I('globes', 0, 16.4, 0, 4); p.light(0, 2.5, 16.2, [5, 4.3, 3.2], 6);
    // the north wall
    p.sign('bill_rucky2', 0, 4.35, -13.855, N, 3.02, 4.02, { lit: true }); I('lectern', MV.podium.x, MV.podium.z, 180, MV.podium.y); I('mtv', MV.tv.x, MV.tv.z, MV.tv.yaw); { const a = MV.tv.yaw * Math.PI / 180, dx = -.10, dz = .285; p.sign('mv_tv', MV.tv.x + dx * Math.cos(a) + dz * Math.sin(a), 1.13, MV.tv.z - dx * Math.sin(a) + dz * Math.cos(a), MV.tv.yaw + 180, .76, .57, { lit: true }); p.light(MV.tv.x + Math.sin(a) * .9, 1.2, MV.tv.z + Math.cos(a) * .9, [1.1, 1.4, 1.35], 3); }
    I('mdesk', MV.boss.x, MV.boss.z, 180); I('mchair', MV.boss.x, MV.boss.z - .74, 180, 0, { tag: 'boss' }); p.light(MV.boss.x + .40, 1.02, MV.boss.z + .24, [1.05, .78, .42], 1.7);
    // the west wall: how many, which words, and what to think about both
    I('numboard', MV.board[0], MV.board[2], 90, MV.board[1]); p.sign('mv_board', MV.board[0] + .10, MV.board[1] + .36, MV.board[2], W, 2.5, .20); p.sign('mv_words', -7.90, 3.42, 0, W, 2.1, 2.8); p.sign('mv_slogan1', -7.90, 3.55, 5.5, W, 3.9, 1.5); p.sign('mv_slogan2', -7.90, 3.55, 11, W, 3.9, 1.5); p.sign('mv_clock', -3.6, 5.1, 13.90, 0, 1.3, 1.3); p.sign('mv_slogan3', 4.6, 3.6, 13.90, 0, 4.6, 1.4);
    p.sign('mv_plate', MV.desk.x + .02, .80, MV.desk.z + .305, 0, .20, .045, { pitch: -60 } as never);
    I('wordbin', -1.62, 4.0); I('wordbin', 1.62, -5.8, 40); I('fbin', MV.bin.x, MV.bin.z); I('fbin', -4.0, -2.5); for (const [x, z] of [[-7.2, 13.1], [7.2, 13.1]]) I('mchair', x, z, x > 0 ? 90 : 270); I('pages', 1.4, 4.9, 30, .026); I('pages', -6.9, 9.5, 70, .004);
  },
  zones: [{ name: 'hall', x: 0, z: 1, w: 17, d: 32, cell: .15 }],
};
