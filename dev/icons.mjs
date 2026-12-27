// node dev/icons.mjs [ids...] : side views of the weapons with a clear background, for the loadout screen. Writes public/assets/art/gun_<id>.webp
import { createRequire } from 'module'; import { mkdirSync } from 'fs'; import { execFileSync } from 'child_process'; const { chromium } = createRequire('/opt/node-tools/')('playwright'); mkdirSync('/tmp/film', { recursive: true });
const all = ['m4a1', 'm249', 'm14', 'm9', 'at4', 'rq47', 'raqqat', 'longrucky', 'qirq', 'supreme', 'fist'], ids = process.argv.slice(2).length ? process.argv.slice(2) : all;
const PISTOL = new Set(['m9', 'supreme']), LONG = new Set(['m249', 'qirq', 'longrucky', 'm14', 'at4', 'fist']);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
await Promise.all(ids.map(async n => { const p = await b.newPage({ viewport: { width: 640, height: 240 }, deviceScaleFactor: 1 }); p.on('pageerror', e => console.log(n, e.message.slice(0, 200)));
  await p.goto(`http://localhost:5173/viewer.html?pack=weapons&m=${n}&yaw=90&key&nofloor&pitch=1&fov=12&sky=golden&exp=1.35&dist=${n.startsWith('m9') || n === 'supreme' || PISTOL.has(n) ? .9 : LONG.has(n) ? 4.6 : 3.4}`); await p.waitForFunction(() => window.ready, null, { timeout: 60000 }); await p.screenshot({ path: `/tmp/film/gun_${n}.png` }); await p.close(); })); await b.close();
for (const n of ids) execFileSync('python3', ['-I', '-c', `
import sys; from PIL import Image; import numpy as np
im=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)/255; r,g,b=im[...,0],im[...,1],im[...,2]
k=g-np.maximum(r,b); a=1-np.clip((k-.03)/.12,0,1); g2=np.minimum(g,np.maximum(r,b)+.02); o=np.dstack([r,g2,b,a]); ys,xs=np.where(a>.5)
o=Image.fromarray((o*255).astype('uint8'),'RGBA').crop((max(0,xs.min()-4),max(0,ys.min()-4),xs.max()+5,ys.max()+5)); o.save(sys.argv[2],quality=84)`, `/tmp/film/gun_${n}.png`, `public/assets/art/gun_${n}.webp`]);
