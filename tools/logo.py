"""Medicine app logo files from the owner's emblem content/img/med_logo_master.png (owner, 9 Dec 2026: stethoscope over lungs,
liver and kidneys with an ECG, navy/teal rings). Run after the master changes."""
from PIL import Image, ImageDraw, ImageFont
import base64, io
D = 'content/img/'
m = Image.open(D + 'med_logo_master.png').convert('RGBA')
bb = m.split()[3].getbbox(); m = m.crop(bb)
s = max(m.size); sq = Image.new('RGBA', (s, s), (0, 0, 0, 0)); sq.paste(m, ((s - m.width) // 2, (s - m.height) // 2)); m = sq
def logo(n, pad=0):
    c = Image.new('RGBA', (n, n), (0, 0, 0, 0)); k = n - 2 * pad
    c.alpha_composite(m.resize((k, k), Image.LANCZOS), (pad, pad)); return c
for f, n in [('v2_logo.webp', 320), ('logo2.webp', 320), ('logo3.webp', 512)]:
    logo(n).save(D + f, quality=92)
BG = (242, 247, 249)
def icon(n, f, pad):
    c = Image.new('RGBA', (n, n), BG + (255,)); c.alpha_composite(logo(n, pad)); c.convert('RGB').save(D + f)
for f, n in [('icon.png', 512), ('brand-icon-512.png', 512), ('v2-icon-512.png', 512), ('icon-192.png', 192), ('brand-icon-192.png', 192),
             ('v2-icon-192.png', 192), ('apple-touch-icon.png', 180), ('brand-apple-touch.png', 180)]:
    icon(n, f, round(n * .06))
# logo with the title
W, H = 640, 634; c = Image.new('RGB', (W, H), (255, 255, 255)); c.paste(logo(420), ((W - 420) // 2, 22), logo(420))
d = ImageDraw.Draw(c)
f1 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 58)
f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 24)
def ctr(y, t, f, col, sp=0):
    w = sum(d.textlength(ch, font=f) for ch in t) + sp * (len(t) - 1); x = (W - w) / 2
    for ch in t: d.text((x, y), ch, font=f, fill=col); x += d.textlength(ch, font=f) + sp
ctr(458, 'MEDICINE', f1, (8, 40, 68), 6); ctr(538, 'MASTER REVIEW', f2, (14, 94, 128), 8)
d.rectangle([200, 582, 440, 585], fill=(31, 160, 170)); c.save(D + 'v2_logo_full.webp', quality=92)
for f, n in [('brand-mark.svg', 256), ('brand-icon.svg', 256)]:
    b = io.BytesIO(); (logo(n) if f == 'brand-mark.svg' else Image.open(D + 'icon.png').resize((n, n))).save(b, 'PNG')
    open(D + f, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {n} {n}" width="{n}" height="{n}"><image width="{n}" height="{n}" href="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}"/></svg>')
print('logo files written')
