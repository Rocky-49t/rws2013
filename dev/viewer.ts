// Development page: renders a grid of models with the real game shaders. ?pack=a,b&m=x,y&lod=0&yaw=30&sky=golden
import * as THREE from 'three';
import { Gfx } from '../src/engine/gfx'; import { applyPreset } from '../src/engine/quality'; import { loadLayers, loadPack, models } from '../src/engine/assets'; import { solidMaterial } from '../src/engine/solid';
const p = new URLSearchParams(location.search), num = (k: string, d: number) => +(p.get(k) ?? d);
applyPreset((p.get('q') ?? 'high') as any, { dynamic: false, shadowDist: 60 });
import { DEBUG, U } from '../src/engine/uniforms'; if (p.has('dbg')) { DEBUG.on = true; U.uStorm.value.w = num('dbg', 0); }
const g = new Gfx(document.getElementById('c') as HTMLCanvasElement);
(async () => {
  await Promise.all([loadLayers(g.r), g.loadSky(p.get('sky') ?? 'glory'), ...(p.get('pack') ?? 'weapons').split(',').map(loadPack)]);
  g.setLook({ sky: (p.get('sky') ?? 'glory') as any, fog: 0, exposure: num('exp', 1), dust: [.42, .33, .23, num('dust', .25)] });
  const names = p.get('m')?.split(',') ?? [...models.keys()]; const cols = num('cols', Math.ceil(Math.sqrt(names.length))), gap = num('gap', 0); const R = Math.max(...names.map(n => models.get(n)!.radius)); const s = gap || R * 2.1; const rows = Math.ceil(names.length / cols);
  const mat = solidMaterial({ kind: 'mesh' }), dep = solidMaterial({ kind: 'mesh', depth: true }); const lod = num('lod', 0);
  names.forEach((n, i) => { const m = models.get(n)!; let geo = m.lods[Math.min(lod, m.lods.length - 1)]; const mk = p.get('mask')?.split(',')[i]; if (mk !== undefined && m.skinned) { const ms = +mk, b = geo.attributes.aBone, ix = geo.index!, out: number[] = []; for (let k = 0; k < ix.count; k += 3) { const pt = b.getW(ix.getX(k)); if (!pt || (ms >> (pt - 1)) & 1) out.push(ix.getX(k), ix.getX(k + 1), ix.getX(k + 2)); } geo = geo.clone(); geo.setIndex(out); }
    const o = new THREE.Mesh(geo, mat); const x = (i % cols - (cols - 1) / 2) * s, z = (Math.floor(i / cols) - (rows - 1) / 2) * s * num('rowk', .5); o.position.set(x - (m.min[0] + m.max[0]) / 2 * 0, -m.min[1], z); o.rotation.y = num('yaw', 60) * Math.PI / 180; const c = new THREE.Vector3((m.min[0] + m.max[0]) / 2, 0, (m.min[2] + m.max[2]) / 2).applyAxisAngle(new THREE.Vector3(0, 1, 0), o.rotation.y); o.position.x -= c.x; o.position.z -= c.z; g.add(o, dep); });
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(200, 200).rotateX(-Math.PI / 2), mat); const nv = 4; const c = new Float32Array(nv * 4).map((_, i) => [.72, .62, .48, 1][i % 4]), d = new Float32Array(nv * 4).map((_, i) => [8, 0, 128, 0][i % 4]); const uv = fl.geometry.attributes.uv; for (let i = 0; i < 4; i++) uv.setXY(i, uv.getX(i) * 60, uv.getY(i) * 60); fl.geometry.setAttribute('aCol', new THREE.BufferAttribute(c, 4)); fl.geometry.setAttribute('aDat', new THREE.BufferAttribute(d, 4)); if (!p.has('nofloor')) g.add(fl, null);
  if (p.has('key')) { const k = new THREE.Mesh(new THREE.SphereGeometry(60, 16, 12), new THREE.MeshBasicMaterial({ color: new THREE.Color(0, .5, 0), side: THREE.BackSide })); k.renderOrder = 950; g.add(k, null); }
  const D = num('dist', Math.max(cols * s * .62, R * 1.7)), pit = num('pitch', 28) * Math.PI / 180, az = num('az', 0) * Math.PI / 180, ty = num('ty', R * .35), tz = num('tz', 0), tx = num('tx', 0); g.cam.fov = num('fov', 40); g.cam.near = Math.min(.2, D * .05); g.cam.position.set(tx + Math.sin(az) * Math.cos(pit) * D, ty + Math.sin(pit) * D, tz + Math.cos(az) * Math.cos(pit) * D); g.cam.lookAt(tx, ty, tz);
  for (let i = 0; i < 3; i++) g.render(.016); (window as any).ready = 1; (window as any).stats = g.stats;
})().catch(e => { console.error(e); (window as any).ready = 'err ' + e.stack; });
