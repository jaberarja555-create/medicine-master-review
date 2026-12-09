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


REV = None   # a git commit to read the source files from (so a restructure can be re-run)


def load(tid):
    if REV:
        import subprocess
        src = subprocess.run(['git', 'show', f'{REV}:content/topics/{tid}.html'], cwd=T.parent.parent, capture_output=True, text=True, check=True).stdout
    else:
        src = (T / f'{tid}.html').read_text()
    bl = blocks(src)
    secs = {}
    for b in bl:
        t = title(b)
        if t:
            k, n = t, 1
            while k in secs:      # a title used twice (under two bands) is keyed "Title #2"
                n += 1; k = f'{t} #{n}'
            secs[k] = b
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


def sec(title_, inner):
    return f'<div class="mnb nbs"><div class="nbhd"><span class="nbn"></span>{title_}</div>\n{inner.strip()}\n</div>'


def split_at(src, old, first, cuts):
    """Cut one section into several: `first` is the title of the part before the first cut; cuts = [(text that starts the next part,
    its title)], in order. A cut on '<h4>Title</h4>' drops that small title (it becomes the section title)."""
    b = src['secs'][old]
    USED[(src['id'], old)] += 1
    inner = re.sub(r'^<div class="mnb nbs"><div class="nbhd"><span class="nbn"></span>.*?</div>', '', b, count=1, flags=re.S)
    inner = inner[:inner.rstrip().rfind('</div>')]
    out, title_ = [], first
    for mark, nt in cuts:
        i = inner.find(mark)
        assert i > 0, (old, mark)
        out.append(sec(title_, inner[:i]))
        inner = inner[i:]
        if mark.startswith('<h4>'):
            inner = inner[len(mark):]
        title_ = nt
    out.append(sec(title_, inner))
    return out
