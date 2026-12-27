"""Keys the green backdrop out of the rendered portraits."""
import sys; from PIL import Image; import numpy as np
for a, b in zip(sys.argv[1::2], sys.argv[2::2]):
    i = np.asarray(Image.open(a).convert('RGB')).astype(float); g = i[..., 1] - np.maximum(i[..., 0], i[..., 2]); bg = np.percentile(g[:60], 20); al = 1 - np.clip((g - bg * .2) / (bg * .62), 0, 1); i[..., 1] = np.minimum(i[..., 1], np.maximum(i[..., 0], i[..., 2]) * 1.06 + (al > .98) * 60)
    o = np.dstack([i, al * 255]).clip(0, 255).astype(np.uint8); Image.fromarray(o).crop(Image.fromarray(o[..., 3]).getbbox()).save(b)
