// Compresses the layer images to KTX2 (Basis). Run as: node encode.mjs <worker> <workers>
import { encodeToKTX2 } from 'ktx2-encoder'; import fs from 'fs'; import { execFileSync } from 'child_process'; import { PNG } from './png.mjs';
const [w, n] = process.argv.slice(2).map(Number); const src = '.cache/tex/out/', out = 'public/assets/tex/'; fs.mkdirSync(out, { recursive: true });
const files = fs.readdirSync(src).filter(f => f.endsWith('.png')).sort().filter((_, i) => i % n === w);
for (const f of files) {
  const dst = out + f.replace('.png', '.ktx2'); if (fs.existsSync(dst) && fs.statSync(dst).mtimeMs > fs.statSync(src + f).mtimeMs) continue;
  const isN = f[0] === 'n';
  const data = await encodeToKTX2(new Uint8Array(fs.readFileSync(src + f)), {
    isUASTC: isN, isPerceptual: !isN, isSetKTX2SRGBTransferFunc: !isN, generateMipmap: true, needSupercompression: isN,
    ...(isN ? { enableRDO: true, rdoQualityLevel: 1.5, uastcLDRQualityLevel: 1, isNormalMap: false } : { qualityLevel: 170, compressionLevel: 1 }),
    imageDecoder: async b => PNG(b),
  });
  fs.writeFileSync(dst, data);
}
