"""Build compact Inter web fonts (WOFF, subset to the characters the book uses) into content/img/fonts/.
Run after big content changes: python3 tools/fonts.py  (needs fontTools and the system Inter OTFs).
The book ships its own Inter so every phone draws the pages with the same metrics paginate.js measured."""
import pathlib, re
from fontTools import subset
from fontTools.ttLib import TTFont
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = pathlib.Path('/usr/share/fonts/opentype/inter')
OUT = ROOT / 'content' / 'img' / 'fonts'; OUT.mkdir(parents=True, exist_ok=True)
text = (ROOT / 'docs' / 'index.html').read_text()
chars = set(text) | set(''.join(chr(c) for c in range(0x20, 0x7f))) | set('–—‘’“”…•·→←↑↓↔≥≤±×÷°µαβγδκλμπσΔ₀₁₂₃₄₅₆₇₈₉⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻½¼¾⅓⅔€£')
chars = {c for c in chars if ord(c) < 0x2c00}   # Latin, Greek, symbols; Arabic text uses Cairo
FACES = [('Regular', 400, 'normal'), ('Medium', 500, 'normal'), ('SemiBold', 600, 'normal'), ('Bold', 700, 'normal'),
         ('ExtraBold', 800, 'normal'), ('Black', 900, 'normal'), ('Italic', 400, 'italic'), ('SemiBoldItalic', 600, 'italic'), ('BoldItalic', 700, 'italic')]
css = []
for name, w, st in FACES:
    f = TTFont(SRC / f'Inter-{name}.otf')
    o = subset.Options(); o.flavor = 'woff'; o.layout_features = ['kern', 'liga', 'calt', 'tnum', 'case', 'frac', 'sups', 'subs']
    o.name_IDs = ['*']; o.notdef_outline = True
    s = subset.Subsetter(o); s.populate(text=''.join(sorted(chars))); s.subset(f)
    fn = f'inter-{w}{"i" if st == "italic" else ""}.woff'
    f.flavor = 'woff'; f.save(OUT / fn)
    css.append(f"@font-face{{font-family:'Inter';font-style:{st};font-weight:{w};font-display:block;src:url(img/fonts/{fn}) format('woff')}}")
(OUT / 'inter.css').write_text('\n'.join(css) + '\n')
print('fonts:', sum(p.stat().st_size for p in OUT.glob('*.woff')) // 1024, 'KB')
