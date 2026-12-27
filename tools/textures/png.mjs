// Minimal PNG decoder for 8-bit RGB/RGBA images written by our own tools.
import zlib from 'zlib';
export function PNG(buf) {
  const b = Buffer.from(buf); let p = 8, w, h, ct; const idat = [];
  while (p < b.length) { const l = b.readUInt32BE(p), t = b.toString('latin1', p + 4, p + 8), d = b.subarray(p + 8, p + 8 + l); if (t === 'IHDR') { w = d.readUInt32BE(0); h = d.readUInt32BE(4); ct = d[9]; } else if (t === 'IDAT') idat.push(d); p += 12 + l; }
  const ch = ct === 6 ? 4 : ct === 2 ? 3 : 1, raw = zlib.inflateSync(Buffer.concat(idat)), s = w * ch, o = new Uint8Array(w * h * 4).fill(255), prev = new Uint8Array(s), cur = new Uint8Array(s);
  for (let y = 0, q = 0; y < h; y++) {
    const f = raw[q++];
    for (let x = 0; x < s; x++) { const a = x >= ch ? cur[x - ch] : 0, u = prev[x], c = x >= ch ? prev[x - ch] : 0; let v = raw[q++];
      if (f === 1) v += a; else if (f === 2) v += u; else if (f === 3) v += (a + u) >> 1; else if (f === 4) { const pr = a + u - c, pa = Math.abs(pr - a), pb = Math.abs(pr - u), pc = Math.abs(pr - c); v += pa <= pb && pa <= pc ? a : pb <= pc ? u : c; } cur[x] = v; }
    for (let x = 0; x < w; x++) for (let c = 0; c < 4; c++) o[(y * w + x) * 4 + c] = c < ch ? cur[x * ch + c] : ch === 1 && c < 3 ? cur[x] : 255; prev.set(cur);
  }
  return { data: o, width: w, height: h };
}
