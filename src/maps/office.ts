import type { MapDef } from '../world/maptypes';
/** Room B-14, Washington, D.C., in December 2022. One desk, one intern, one wall. */
export const OF = {
  desk: { x: -.3, z: .95 }, phone: [-.95, .80, 1.12] as [number, number, number], sheet: [-.52, .782, 1.10] as [number, number, number], lamp: [.42, .757, .64] as [number, number, number], cab: { x: 3.88, z: [-2.72, -2.22, -1.72, -1.22, -.72, -.22] }, door: { x: 4.325, z: 1.36 }, wall: -3.15,
  /** Where the photographs hang: five across, two down. */
  px: [-2.95, -1.55, -.15, 1.25, 2.65], py: [2.02, 1.24], pw: .66, ph: .474,
};
export const office: MapDef = {
  id: 'office', name: 'Room B-14, Washington, D.C.', size: 160, n: 33, m: 256, seed: 22, cell: .25, packs: ['b14', 'bunker'], night: { x: 1, z: 1, size: 24, k: 1 },
  look: { sky: 'night', turn: 0, exposure: .80, sunK: 0, ambK: .22, fog: .0004, fogFall: .01, fogTint: [.9, .95, 1], contrast: 1.10, saturation: 1.0, gain: [1.02, 1.0, .96], dust: [.3, .3, .28, 0], shaft: 0, haze: 0, vignette: .34, adaptMax: 1.4 },
  ground: { layers: ['dirt', 'dirt', 'dirt', 'dirt', 'dirt', 'dirt'], tints: ['#3a342c', '#3a342c', '#3a342c', '#3a342c', '#3a342c', '#3a342c'] },
  roads: [], shape(s) { s.each(() => -.02); },
  place(p) {
    const I = (m: string, x: number, z: number, yaw = 0, y = 0, o: Parameters<typeof p.put>[4] = {}) => p.put(m, x, z, yaw, { y, ...o }), N = 180, S = 0, E = 90, W = 270; I('b14', 0, 0); for (const x of [-1.9, 1.5]) I('tube22', x, .3, 0, 2.75, { tag: 'tube' }); I('tube22', 5.4, 1.6, 90, 2.75, { tag: 'hall' }); I('tube22', 5.4, 4.4, 90, 2.75, { tag: 'hall' });
    // Juniper's desk looks at the wall; the intern's looks at the map
    I('desk22', OF.desk.x, OF.desk.z); I('swivel', -.25, 1.86, 12); I('desklamp', OF.lamp[0], OF.lamp[2], 0, OF.lamp[1], { tag: 'lamp' }); I('phone22', OF.phone[0], OF.phone[2], 14, .757); I('inkpad', -.20, 1.16, 6, .757); p.sign('of_name', -.42, .795, .545, S, .24, .06); I('desk22b', 1.75, 2.78, 180); I('swivel', 1.75, 2.06, 172);
    OF.cab.z.forEach((z, i) => { I('filecab', OF.cab.x, z, E); p.sign('of_dr' + (i + 1), OF.cab.x - .345, 1.235, z, E, .24, .105); }); I('folder', 3.86, -1.2, 80, 1.34); I('folder', 3.88, -1.24, 96, 1.356); I('folder', 3.86, -.24, 88, 1.34); I('dome22', 3.86, -2.22, 0, 1.34); I('cup', 3.86, -2.22, 200, 1.38); p.sign('of_exh', 3.60, 1.40, -2.22, E, .24, .10);
    for (const z of [-1.3, 1.1]) I('glim', -4.16, z, 0, 1.90, { tag: 'glim' }); I('radiator', -4.08, -.15); I('lemonpot', -3.72, 1.55, 40); I('coats', 3.72, 2.86, 20); I('door22', OF.door.x, OF.door.z, 0, 0, { tag: 'door' });
    // the south wall: everywhere he isn't
    p.sign('of_map', -1.55, 1.86, 3.18, S, 3.0, 1.32); p.sign('of_cal', .62, 1.88, 3.18, S, .5, .55); p.sign('of_budget', 1.62, 1.86, 3.18, S, .86, .586); p.sign('of_wanted', 4.18, 1.72, .72, E, .60, .806); p.sign('of_n2', 2.38, 1.60, 3.18, S, .15, .15); p.sign('of_exit', 4.17, 2.36, 1.83, E, .34, .118);
    // paper between the photographs
    const w = OF.wall + .012; p.sign('of_receipt', .55, 1.60, w, N, .36, .457); p.sign('of_bill', -.85, 1.60, w, N, .33, .454); p.sign('of_news1', 1.96, 1.18, w, N, .5, .403); p.sign('of_news2', -2.25, 2.10, w, N, .46, .348); p.sign('of_news3', 1.96, 2.12, w, N, .48, .343); p.sign('of_n1', -2.12, 1.52, w, N, .17, .17); p.sign('of_n3', -2.36, 1.30, w, N, .17, .17); I('yarns', 0, OF.wall, 0, 0);
  },
  zones: [{ name: 'room', x: 1, z: .8, w: 13, d: 11, cell: .12 }],
};
