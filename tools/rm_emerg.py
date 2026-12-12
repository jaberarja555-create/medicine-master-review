"""Owner, 12 Dec 2026: «Remove emergency medicine chapter, add shock, sepsis and septic shock and anaphylaxis as topics to
cardiology, no need for poisoning, snakes and scorpions bites» (app and print). Run ONCE (already run):
- shock, sepsis (now «Sepsis and Septic Shock»), anaphylaxis become 1.12–1.14 of Cardiology;
- poisoning and envenomation leave the book: their topic, flashcards, questions, Rapid Review and print texts go to
  archive/removed-topics/ (way back in its README);
- chapter 11 (OSCE) becomes chapter 10: topic numbers, figure numbers, chapter pictures (chart_, logo_ch), CHHD / CHICO / ROOMY / layout keys,
  print osce chapter list."""
import json, re, os, shutil, glob
A = 'archive/removed-topics'
b = json.load(open('content/book.json'))
chs = b['chapters']
em = next(c for c in chs if c['no'] == 10); os_ = next(c for c in chs if c['no'] == 11)
card = next(c for c in chs if c['no'] == 1)
keep = {t['id']: t for t in em['topics']}
n = len(card['topics'])
for i, tid in enumerate(['shock', 'sepsis', 'anaphylaxis']):
    t = keep[tid]; t['no'] = f'1.{n + i + 1}'
    if tid == 'sepsis': t['title'] = 'Sepsis and Septic Shock'
    card['topics'].append(t)
card['intro'] = (card['intro'].rstrip('.') + '. Shock, sepsis and anaphylaxis, the circulatory emergencies seen in every acute medical '
                 'ward, close the chapter.')
os_['no'] = 10
for t in os_['topics']: t['no'] = '10.' + t['no'].split('.')[1]
b['chapters'] = [c for c in chs if c is not em]
gone = ['poisoning', 'envenomation']
b['access']['free_topics'] = [x for x in b['access']['free_topics'] if x not in gone]
json.dump(b, open('content/book.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'removed': [keep[g] for g in gone], 'chapter10': {k: v for k, v in em.items() if k != 'topics'}},
          open(f'{A}/chapter10.json', 'w'), ensure_ascii=False, indent=1)
for g in gone:
    for d in ['content/topics', 'content/decks', 'content/qbank', 'content/rr', 'content/print/short']:
        for f in glob.glob(f'{d}/{g}.*'):
            os.makedirs(f'{A}/{d}', exist_ok=True); shutil.move(f, f'{A}/{f}')
# chapter pictures keyed by number: the emergency picture goes to the archive, OSCE 11 -> 10
os.makedirs(f'{A}/content/img', exist_ok=True)
for f in ['chart_10.jpg', 'logo_ch10.webp']:
    shutil.move(f'content/img/{f}', f'{A}/content/img/{f}')
os.rename('content/img/chart_11.jpg', 'content/img/chart_10.jpg'); os.rename('content/img/logo_ch11.webp', 'content/img/logo_ch10.webp')
# figure numbers and references
MAP = {'10.3': '1.12', '10.4': '1.13', '10.5': '1.14', **{f'11.{k}': f'10.{k}' for k in range(1, 6)}}
def figs(s):
    return re.sub(r'(Figure\s+)(1[01]\.\d)\.(\d{1,2})', lambda m: m.group(1) + MAP.get(m.group(2), m.group(2)) + '.' + m.group(3), s)
for f in glob.glob('content/topics/*.html') + glob.glob('content/rr/*.json') + glob.glob('content/print/short/*.html'):
    s = open(f).read()
    o = figs(s).replace(' (see 10.1)', '')
    o = re.sub(r'\(see (1[01]\.\d)\)|see (1[01]\.\d)\b', lambda m: m.group(0).replace(m.group(1) or m.group(2), MAP[m.group(1) or m.group(2)])
               if (m.group(1) or m.group(2)) in MAP else m.group(0), o)
    if o != s: open(f, 'w').write(o); print('changed', f)
# build.py, paginate.js, print.json, layout.json
s = open('build.py').read()
s = s.replace("range(1, 12)}", "range(1, 11)}")
s = s.replace("9: ('#18293d', '#2c4560'), 10: ('#1f2a33', '#3b4b58'),\n        11: ('#141c5e', '#2f3d9c')}",
              "9: ('#18293d', '#2c4560'),\n        10: ('#141c5e', '#2f3d9c')}")
s = s.replace("9: 'joint', 10: 'siren', 11: 'steth'}", "9: 'joint', 10: 'steth'}")
open('build.py', 'w').write(s)
p = open('paginate.js').read().replace('{ch11: 70,', '{ch10: 70,'); open('paginate.js', 'w').write(p)
pj = json.load(open('content/print/print.json')); pj['osce'] = [10]; json.dump(pj, open('content/print/print.json', 'w'), ensure_ascii=False, indent=1)
L = json.load(open('content/layout.json')); L.pop('ch10', None); L['ch10'] = L.pop('ch11'); json.dump(L, open('content/layout.json', 'w'), ensure_ascii=False)
print('done')
