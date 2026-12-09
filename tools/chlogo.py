"""Chapter-coloured emblems (owner, 9 Dec 2026: "the logo colour must match the colour of the place").

The emblem's navy and teal parts take the hue of the chapter's header (build.py CHHD); the silver stethoscope, the white lines and the
lightness of every part stay as they are. Writes content/img/logo_ch<N>.webp, used on the chapter opening pages (build.py chapter_open).
Run after tools/logo.py whenever the emblem or the chapter shades change: python3 tools/chlogo.py
"""
import re, sys, colorsys
import numpy as np
from PIL import Image

sys.path.insert(0, '.')
src = open('build.py').read()
CHHD = eval(re.search(r'^CHHD = (\{.*?\})\s', src, re.S | re.M).group(1))

im = Image.open('content/img/med_logo_master.png').convert('RGBA').resize((320, 320), Image.LANCZOS)
a = np.asarray(im).astype(float) / 255
rgb, al = a[..., :3], a[..., 3:]
mx, mn = rgb.max(-1), rgb.min(-1)
v = mx; s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
d = np.maximum(mx - mn, 1e-6)
h = np.select([mx == r, mx == g], [((g - b) / d) % 6, (b - r) / d + 2], (r - g) / d + 4) / 6   # 0..1
blue = (s > 0.18) & (h > 0.40) & (h < 0.70)          # navy and teal parts of the emblem
BASE_H, BASE_S = 0.56, 0.80                           # their middle hue and usual saturation


def hsv2rgb(h, s, v):
    i = np.floor(h * 6) % 6; f = h * 6 - np.floor(h * 6)
    p, q, t = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    return np.stack([np.choose(i.astype(int), c) for c in ((v, q, p, p, t, v), (t, v, v, q, p, p), (p, p, t, v, v, q))], -1)


for n, (_, mid) in CHHD.items():
    th, ts, _ = colorsys.rgb_to_hsv(*(int(mid[i:i + 2], 16) / 255 for i in (1, 3, 5)))
    nh = (th + (h - BASE_H) * 0.45) % 1               # keep a little of the navy/teal two-tone
    ns = np.clip(s * (ts / BASE_S) ** 0.7, 0, 1)
    out = np.where(blue[..., None], hsv2rgb(nh, ns, v), rgb)
    Image.fromarray((np.concatenate([out, al], -1) * 255).round().astype('uint8'), 'RGBA').save(f'content/img/logo_ch{n}.webp', quality=92)
    print('logo_ch%d' % n, mid)
