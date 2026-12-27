import { inflateSync, deflateSync, crc32 } from 'node:zlib';
export function decodePng(b: Buffer) {
  let o = 8, width = 0, height = 0, ct = 0, bits = 8; const id: Buffer[] = []; while (o < b.length) { const n = b.readUInt32BE(o), t = b.toString('latin1', o + 4, o + 8), d = b.subarray(o + 8, o + 8 + n); if (t === 'IHDR') { width = d.readUInt32BE(0); height = d.readUInt32BE(4); bits = d[8]; ct = d[9]; if (d[12]) throw new Error('interlaced'); } else if (t === 'IDAT') id.push(d); o += 12 + n; }
  if (bits !== 8 || (ct !== 2 && ct !== 6)) throw new Error('unsupported png'); const channels = ct === 6 ? 4 : 3, s = width * channels, raw = inflateSync(Buffer.concat(id)), data = new Uint8Array(s * height);
  for (let y = 0; y < height; y++) { const f = raw[y * (s + 1)]; for (let x = 0; x < s; x++) { const v = raw[y * (s + 1) + 1 + x], a = x >= channels ? data[y * s + x - channels] : 0, u = y ? data[(y - 1) * s + x] : 0, c = x >= channels && y ? data[(y - 1) * s + x - channels] : 0; let p = 0; if (f === 1) p = a; else if (f === 2) p = u; else if (f === 3) p = (a + u) >> 1; else if (f === 4) { const q = a + u - c, pa = Math.abs(q - a), pb = Math.abs(q - u), pc = Math.abs(q - c); p = pa <= pb && pa <= pc ? a : pb <= pc ? u : c; } data[y * s + x] = v + p; } }
  return { data, width, height, channels };
}
export function encodePng(rgb: Uint8Array, w: number, h: number): Buffer {
  const raw = Buffer.alloc((w * 3 + 1) * h); for (let y = 0; y < h; y++) Buffer.from(rgb.buffer, rgb.byteOffset + y * w * 3, w * 3).copy(raw, y * (w * 3 + 1) + 1); const ch = (t: string, d: Buffer) => { const b = Buffer.alloc(12 + d.length); b.writeUInt32BE(d.length, 0); b.write(t, 4, 'latin1'); d.copy(b, 8); b.writeUInt32BE(crc32(b.subarray(4, 8 + d.length)), 8 + d.length); return b; };
  const ih = Buffer.alloc(13); ih.writeUInt32BE(w, 0); ih.writeUInt32BE(h, 4); ih[8] = 8; ih[9] = 2; return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), ch('IHDR', ih), ch('IDAT', deflateSync(raw)), ch('IEND', Buffer.alloc(0))]);
}
