# The cover's chapter list on one line per pill (owner, 9 Dec 2026: «some titles split into 2 lines, which is bad even in the book cover»)
# Usage: python3 tools/print/cover1line.py content/img/cover4.jpg content/img/cover4_print.jpg  (render.js prints the cover with the result)
from PIL import Image, ImageDraw, ImageFont
import numpy as np, sys
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB'); a = np.array(im).astype(float)
pills = [('General Principles', 608, 657), ('Acute Abdomen', 686, 730), ('Trauma & Emergency', 766, 815), ('Surgical Oncology', 846, 897),
         ('Vascular Surgery', 926, 977), ('Orthopedics', 1018, 1042), ('Urology', 1089, 1113), ('Skin & Soft Tissue', 1155, 1201)]
X0, XR = 846, 1021
# colour of the old text (darkest pixels)
reg = a[600:1210, 848:1000]; d = reg.reshape(-1, 3); lum = d.sum(1); col = tuple(int(x) for x in np.median(d[lum < np.percentile(lum, 3)], 0))
print('text colour', col)
for name, y0, y1 in pills:            # clear the old text: each row is the pill's own colour, taken from both sides of the text
    for y in range(y0 - 4, y1 + 5):
        L = a[y, X0 - 6:X0 - 1].mean(0); R = a[y, XR:XR + 3].mean(0)
        t = np.linspace(0, 1, XR - X0)[:, None]
        a[y, X0:XR] = L * (1 - t) + R * t
im2 = Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
dr = ImageDraw.Draw(im2)
F = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
room = XR - 8 - 850
size = 40
while size > 8:
    f = ImageFont.truetype(F, size)
    if max(dr.textlength(n, font=f) for n, _, _ in pills) <= room: break
    size -= 0.5
print('font size', size)
f = ImageFont.truetype(F, size)
for name, y0, y1 in pills:
    cy = (y0 + y1) / 2
    bb = dr.textbbox((0, 0), name, font=f, anchor='ls')
    dr.text((850, cy + (-bb[1]) / 2), name, font=f, fill=col, anchor='ls')
im2.save(out, quality=93)
