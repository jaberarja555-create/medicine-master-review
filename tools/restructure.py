"""Rebuild topic files from the sections of existing ones (Medicine, Dec 2026, owner: "the titles are bad … a real book is not like this").
A topic file is a list of top-level blocks: the opening paragraph (p.nblead), part bands (div.nbb) and numbered sections (div.mnb nbs).
`load(id)` returns them; `write(id, sub, lead, items)` writes a new file where items are ('band', title) or (section, new title) with
`section` taken from `pick(blocks, old title)`. `check_used()` fails if a section of a source file was left out or used twice."""
import re, pathlib, collections

T = pathlib.Path(__file__).resolve().parent.parent / 'content' / 'topics'
USED = collections.Counter()
SRC = {}


def blocks(src):
    body = re.sub(r'^\s*<page[^>]*>|</page>\s*$', '', src.strip(), flags=re.S)
    out, i = [], 0
    while i < len(body):
        m = re.compile(r'\s*').match(body, i); i = m.end()
        if i >= len(body):
            break
        tag = re.match(r'<(\w+)', body[i:]).group(1)
        d, j = 0, i
        while True:
            n = re.compile(rf'<{tag}\b|</{tag}>').search(body, j)
            d += 1 if not n.group(0).startswith('</') else -1
            j = n.end()
            if d == 0:
                break
        out.append(body[i:j]); i = j
    return out


def title(b):
    m = re.search(r'<span class="nbn"></span>(.*?)</div>', b)
    return re.sub(r'<[^>]+>', '', m.group(1)) if m else None


def load(tid):
    src = (T / f'{tid}.html').read_text()
    bl = blocks(src)
    secs = {title(b): b for b in bl if title(b)}
    lead = next((b for b in bl if b.startswith('<p class="nblead"')), '')
    SRC[tid] = set(secs)
    return {'secs': secs, 'lead': lead, 'id': tid}


def pick(src, old, new=None, drop=()):
    b = src['secs'][old]
    USED[(src['id'], old)] += 1
    if new:
        b = b.replace(f'<span class="nbn"></span>{re.search(r"<span class=.nbn.></span>(.*?)</div>", b).group(1)}</div>', f'<span class="nbn"></span>{new}</div>', 1)
    for d in drop:
        assert d in b, d
        b = b.replace(d, '')
    return b


def write(tid, sub, lead, items):
    out = [f'<page sub="{sub}" layout="mosaic">', lead]
    for it in items:
        if isinstance(it, tuple) and it[0] == 'band':
            out.append(f'<div class="nbb">{it[1]}</div>')
        else:
            out.append(it)
    (T / f'{tid}.html').write_text('\n'.join(out) + '\n</page>\n')


def check_used():
    bad = []
    for tid, names in SRC.items():
        for n in names:
            if USED[(tid, n)] != 1:
                bad.append((tid, n, USED[(tid, n)]))
    assert not bad, bad
