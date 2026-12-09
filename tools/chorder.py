"""New chapter order (owner, 9 Dec 2026): 1 Cardiology · 2 Respiratory · 3 Nephrology · 4 Gastroenterology · 5 Neurology ·
6 Infectious · 7 Endocrinology · 8 Haematology · 9 Rheumatology · 10 Emergencies · 11 OSCE.
Run ONCE (already run): reorders book.json and renumbers topic numbers in topics, Rapid Review cards and generator scripts.
The generator scripts tools/rr/chN.py and tools/qc/chN.py keep their OLD file numbers (chN = old chapter N)."""
import json, re, glob, sys
sys.path.insert(0, '.')
from build import XR_BAD, XR_UNIT
MAP = {1: 1, 2: 2, 5: 3, 4: 4, 6: 5, 8: 6, 3: 7, 7: 8, 9: 9, 10: 10, 11: 11}   # old -> new
b = json.load(open('content/book.json'))
nos = {t['no'] for c in b['chapters'] for t in c['topics']}
def nn(no):
    a, c = no.split('.'); return f'{MAP[int(a)]}.{c}'
def sub_refs(s, html_mode):
    out = []; last = 0
    for m in re.finditer(r'(?<![\d.])(\d{1,2}\.\d{1,2})(?![\d.]\d)', s):
        no = m.group(1)
        if no not in nos: continue
        before = s[max(0, m.start() - 14):m.start()]; after = s[m.end():m.end() + 8]
        if html_mode:
            if XR_BAD.search(before) or re.match(XR_UNIT, after): continue
        elif not re.search(r'\bsee\s*$|\(see\s*$', before) and not re.search(r'(?:see|,|and|or) [^()]{0,40}$', before[-14:]) : continue
        out.append(s[last:m.start()]); out.append(nn(no)); last = m.end()
    out.append(s[last:]); return ''.join(out)
def figs(s):
    return re.sub(r'(Figure\s+)(\d{1,2})\.(\d{1,2})\.(\d{1,2})', lambda m: f'{m.group(1)}{MAP[int(m.group(2))]}.{m.group(3)}.{m.group(4)}', s)
n = 0
for f in glob.glob('content/topics/*.html'):
    s = open(f).read(); o = figs(sub_refs(s, True))
    if o != s: open(f, 'w').write(o); n += 1
for f in glob.glob('content/rr/*.json') + glob.glob('tools/rr/ch*.py'):
    s = open(f).read(); o = re.sub(r'\(see (\d{1,2}\.\d{1,2})\)|see (\d{1,2}\.\d{1,2})\b',
        lambda m: m.group(0).replace(m.group(1) or m.group(2), nn(m.group(1) or m.group(2))) if (m.group(1) or m.group(2)) in nos else m.group(0), s)
    if o != s: open(f, 'w').write(o); n += 1
# book.json
chs = {c['no']: c for c in b['chapters']}
new = []
for old in sorted(MAP, key=lambda k: MAP[k]):
    c = chs[old]; c['no'] = MAP[old]
    for t in c['topics']: t['no'] = nn(t['no'])
    new.append(c)
b['chapters'] = new
json.dump(b, open('content/book.json', 'w'), ensure_ascii=False, indent=1)
print('files changed', n)
