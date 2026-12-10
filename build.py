#!/usr/bin/env python3
"""Build the Medicine Master Review app into docs/ (one index.html + img/).

Content lives in content/:
  book.json            book details, chapters (colour) and topic list
  topics/<id>.html     one file per topic: <page sub="..."> ... <aside> side column </aside></page>
  decks/<id>.json      flashcards: [[section, question, answer], ...]
A topic without a topics/<id>.html file is listed in Contents as "coming soon".
"""
import hashlib, html, json, os, re, shutil
from pathlib import Path

ROOT = Path(__file__).parent
SRC, CONTENT = ROOT / 'src', ROOT / 'content'
OUT = Path(os.environ['SRR_OUT']) if os.environ.get('SRR_OUT') else ROOT / 'docs'  # SRR_OUT: private build dir (parallel work)

ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
        'stroke-linejoin="round"><path d="M3 21l7.5-7.5"/><path d="M10.5 13.5L20 4c1 1 1 3-.5 4.5L13 15z"/></svg>')
ECG = ('<svg class="ecgmini" viewBox="0 0 90 12"><path d="M0 6 C8 1,14 11,22 6 S36 1,44 6 S58 11,66 6 S80 1,88 6" '
       'fill="none" stroke="var(--ch)" stroke-width="1.4"/><circle cx="88" cy="6" r="2" fill="var(--ch)"/></svg>')
LAYOUT_FILE = Path(__file__).parent / 'content' / 'layout.json'  # page plan made by paginate.js
LAYOUT = json.loads(LAYOUT_FILE.read_text()) if LAYOUT_FILE.exists() else {}
MEASURE = bool(os.environ.get('SRR_MEASURE'))
COLW_FILE = Path(__file__).parent / 'content' / 'colw.json'   # column widths of split tables, measured by paginate.js
COLW = json.loads(COLW_FILE.read_text()) if COLW_FILE.exists() else {}
MTK = {}  # table key -> the whole table (measured for its column widths)
RR_COL_UNITS = 37  # rough height budget of one rapid-review column, checked by check.py


def mix(hex_, other, t):
    a = [int(hex_[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(other[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join('%02x' % round(x + (y - x) * t) for x, y in zip(a, b))


def chapter_css(no, c):
    """Every chapter gets its own shade; tints are mixed from one base colour."""
    w, k = '#ffffff', '#000000'
    v = dict(ch=c, dark=mix(c, k, .45), mid=mix(c, w, .35), tint=mix(c, w, .88), tint2=mix(c, w, .95),
             line=mix(c, w, .78), line2=mix(c, w, .89), wash=mix(c, w, .975), hdr=mix(c, w, .8))
    return (f'.page.c{no},.rvk.c{no},.rrb.c{no},.page .rqc{no}{{--ch:{v["ch"]};--ch-dark:{v["dark"]};--ch-mid:{v["mid"]};--ch-tint:{v["tint"]};'
            f'--ch-tint-2:{v["tint2"]};--ch-line:{v["line"]};--ch-line2:{v["line2"]};--ch-wash:{v["wash"]};--hdr-topic:{v["hdr"]}}}\n'
            f'.tp.ch{no},.hch.ch{no} summary{{background:linear-gradient(135deg,{v["dark"]} 0,{v["ch"]} 100%)}}\n'
            f'.hch.ch{no} .htp .tn{{color:{v["ch"]}}}\n'
            f'.trow.c{no} .n{{background:{v["ch"]}}}\n'
            f'.qx{no}{{--qc:{v["ch"]};--qd:{v["dark"]}}}\n'
            f'.lc{no}{{--ch:{v["ch"]}}}\n'
            f'.tabs .tb.c{no}{{--t:{v["ch"]};--tt:{v["tint"]}}}\n'
            f'.toc .row.c{no},.toc .cc.c{no},.toc .tch.c{no}{{--ch:{v["ch"]};--ch-tint:{v["tint"]};--ch-dark:{v["dark"]};--ch-line:{v["line"]};--ch-wash:{v["tint2"]}}}\n'
            f'.toc .part.c{no}{{color:{v["ch"]}}}.toc .part.c{no}::after{{background:linear-gradient(90deg,{v["ch"]} 0,{v["tint"]} 100%)}}\n')


# Topic references with their names (owner, 14 Nov 2026: "show the topic name with all of them"): a topic number used as a
# cross-reference ("(10.1)", "see 9.4", "described in 2.2") is written "10.1 <topic title>" as a link (a.xr data-t, page set by app.js);
# measurements (BMI below 18.5, ABPI over 1.3, 2.2–2.6 mmol/L) and figure numbers are left alone.
XR_UNIT=r'\s*(?:times|or less|or more|or lower|or higher|=|mmol|mg|g\b|kg|cm|mm|mL|L\b|%|°|µ|ng|U\b|x\b|×|h\b|hours|days|weeks|years|mmHg|kPa|IU|/|–|-)'
XR_BAD=re.compile(r'(?:over|below|above|under|pH|ABPI|INR|BMI|Figure|Table|version|edition|to|than|activity|score|–|−|-|<|>|≥|≤|&gt;|&lt;|±|×|\d)\s*$',re.I)
XR_GOOD=re.compile(r'(?:\bsee|\bin|\bat|\band|\bor|:|·|,)\s*$',re.I)
def xrname(src, titles, own, log=None):
    """Every topic number used as a reference gets its topic name and becomes a link: '(10.1)' -> '(10.1 Small Bowel: …)'."""
    parts=re.split(r'(<svg.*?</svg>|<[^>]+>)',src,flags=re.S)
    depth=0; inA=0; out=[]
    for p in parts:
        if p.startswith('<'):
            if re.match(r'<a\b',p): inA+=1
            elif p.startswith('</a'): inA=max(0,inA-1)
            out.append(p); continue
        res=[];last=0;d=depth
        pos=0
        for m in re.finditer(r'(?<![\d.])(\d{1,2}\.\d{1,2})(?![\d.]\d)',p):
            # paren depth at match
            seg=p[pos:m.start()]; d+=seg.count('(')-seg.count(')'); d=max(d,0); pos=m.start()
            no=m.group(1)
            if no not in titles or inA: continue
            before=p[max(0,m.start()-14):m.start()]; after=p[m.end():m.end()+8]
            if XR_BAD.search(before) or re.match(XR_UNIT,after): continue
            if d==0 and not XR_GOOD.search(before): continue
            if no==own: continue
            rep=f'<a class="xr" data-t="{no}">{no} {titles[no]}</a>'
            if log is not None: log.append((before+'['+no+']'+after))
            res.append(p[last:m.start()]); res.append(rep); last=m.end()
        seg=p[pos:]; d+=seg.count('(')-seg.count(')'); depth=max(d,0)
        res.append(p[last:]); out.append(''.join(res))
    return ''.join(out)


def text(s):
    """Plain text of an HTML fragment (for labels and rapid-review rows)."""
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def footer(book):
    return (f'<div class="ftr"><span><b>{book["subject"]} Master Review</b> · {book["edition"]}</span>{ECG}'
            f'<span>{book["series"]}</span></div>')


def cardify(main):
    """Book look: every top-level h2.s section becomes a boxed card (header bar + body)."""
    cuts = []
    for m in re.finditer(r'<h2 class="s"[^>]*>.*?</h2>', main, re.S):
        before = main[:m.start()]
        if before.count('<div') - before.count('</div>') == 0:
            cuts.append(m)
    if not cuts:
        return main
    out = [main[:cuts[0].start()]]
    for i, m in enumerate(cuts):
        end = cuts[i + 1].start() if i + 1 < len(cuts) else len(main)
        title = re.sub(r'^<h2 class="s"[^>]*>|</h2>$', '', m.group(0))
        out.append(f'<div class="card"><div class="cardh">{title}</div><div class="cardb">{main[m.end():end].strip()}</div></div>\n')
    return ''.join(out)


def tabs(book, ch, pno):
    """Thumb-index tabs on the outer page edge: one per chapter, the current one highlighted."""
    cells = ''.join(f'<span class="tb c{c["no"]}{" on" if c["no"] == ch["no"] else ""}">{c.get("tab", c["short"])}</span>'
                    for c in book['chapters'])
    return f'<div class="tabs{" left" if pno % 2 == 0 else ""}">{cells}</div>'



def split_sections(main):
    """(intro, [(title, body), ...]) from a page's main column: top-level h2.s headings start sections."""
    cuts = [m for m in re.finditer(r'<h2 class="s"[^>]*>(.*?)</h2>', main, re.S)
            if main[:m.start()].count('<div') == main[:m.start()].count('</div>')]
    if not cuts:
        return main.strip(), []
    intro = main[:cuts[0].start()].strip()
    secs = [(m.group(1), main[m.end():(cuts[i + 1].start() if i + 1 < len(cuts) else len(main))].strip())
            for i, m in enumerate(cuts)]
    if not intro and text(secs[0][0]).lower() == 'definition' and secs[0][1].startswith('<p'):
        intro, secs = secs[0][1], secs[1:]
    return intro, secs


def is_wide(body):
    if body.startswith('<div class="photo">') and body.count('<img') == 1:
        return False  # a single photo box sits beside another box
    first_row = re.search(r'<tr>(.*?)</tr>', body, re.S)
    cols = len(re.findall(r'<t[hd][ >]', first_row.group(1))) if first_row else 0
    # owner (Nov 2026): no cramped half-width boxes; a box goes beside another only when it is short and simple
    n = len(text(body))
    return (cols >= 3 or n > 420 or (n > 220 and ('<table' in body or body.count('<li') > 3)) or '<ul' in body and '<table' in body or
            any(k in body for k in ('class="photos"', 'class="fig"', 'class="two"', 'class="ladder"')))


DRUG_COL = [4, 1, 9, 3, 2, 12, 6, 5]


def drug_atoms(sub0):
    """Drug section (owner, 7 Nov 2026, as in the Obstetrics and Pediatrics books): content/drugs.json → the opening text, then one
    whole card per drug (name, class, use, dose, side effects, cautions) under a coloured band per group (kind 'gtitle':
    paginate.js keeps a group together when it fits and shares a bigger group evenly over its pages)."""
    D = json.loads((CONTENT / 'drugs.json').read_text())
    atoms = [(k, h, w, sub0) for k, h, w in auto_mosaic(D['intro'])]
    for gi, g in enumerate(D['groups']):
        c = DRUG_COL[gi % len(DRUG_COL)]
        band = f'<div class="dgb rqc{c}"><span>{gi + 1}</span>{g["title"]}</div>'
        for k, d in enumerate(g['drugs']):
            card = (f'<div class="dk rqc{c}"><div class="dkh"><b>{d["name"]}</b>' + (f'<i>{d["class"]}</i>' if d.get('class') else '') + '</div>'
                    f'<div class="dkg"><div class="dkf"><h5>Main use</h5>{d["use"]}</div><div class="dkf dkd"><h5>Dose · route · how long</h5>{d["dose"]}</div>'
                    f'<div class="dkf"><h5>Side effects · monitor</h5>{d["side"]}</div><div class="dkf dkw"><h5>Cautions</h5>{d["warn"]}</div></div></div>')
            if k == 0:
                atoms.append(('raw' if gi == 0 else 'gtitle', band, True, g['title']))
            atoms.append(('box', card, True, g['title']))
    return atoms


def auto_mosaic(main):
    """Old two-column page → atoms: ('raw', html) blocks and ('box', html, wide) section boxes."""
    intro, secs = split_sections(main)
    intro = re.sub(r'^<p[^>]*>', '<p class="lead">', intro) if intro.startswith('<p') else intro
    atoms = [('raw', b, True) for b in (top_blocks(intro) or ([intro] if intro.strip() else []))]
    for title, body in secs:
        wide = is_wide(body)
        parts = split_box(body) if wide else [body]  # owner (Nov 2026): only big sections may continue, in two balanced halves
        atoms.append(('box', f'<div class="mb"><div class="mh"># {title}</div><div class="mc">{parts[0]}</div></div>', wide))
        for part in parts[1:]:  # owner (Nov 2026): a long box may continue on the next page instead of leaving a gap
            atoms.append(('cbox', f'<div class="mb mcont" data-h="{html.escape(text(title))}"><div class="mc">{part}</div></div>', True))
    return atoms


VOID = {'br', 'img', 'hr', 'input', 'wbr', 'col', 'source'}


def top_li(h):
    """Top-level <li> items of a list body (nested lists stay inside their item)."""
    out, d, st = [], 0, None
    for m in re.finditer(r'<(/?)(li|ul|ol)\b[^>]*>', h):
        if m.group(2) == 'li' and not m.group(1):
            if d == 0:
                st = m.start()
            d += 1
        elif m.group(2) == 'li':
            d -= 1
            if d == 0:
                out.append(h[st:m.end()])
    return out


def tab_h(tb, ncol):
    """Rough height (px) of a new-design table at 13 pt: rows of lines in equal columns of a 730 px wide table."""
    ncol = max(ncol, 1); cpl = max(8, (730 / ncol - 24) / 7.6); h = 40
    for r in re.findall(r'<tr>.*?</tr>', tb, re.S):
        cells = re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, re.S)
        lines = max([sum(-(-len(text(x)) // int(cpl)) or 1 for x in re.split(r'<br\s*/?>|</li>', c)) for c in cells] or [1])
        h += lines * 28 + 17
    return h


NB_ABBR = {'e.g', 'i.e', 'vs', 'dr', 'approx', 'cf', 'st', 'no', 'fig', 'etc', 'mr', 'mrs', 'prof', 'spp', 'sp', 'al'}


def split_top(h, sep):
    """Split html at sep where it is not inside brackets or a tag."""
    out, d, intag, st, i = [], 0, False, 0, 0
    while i < len(h):
        ch = h[i]
        if ch == '<':
            intag = True
        elif ch == '>':
            intag = False
        elif not intag and ch in '([':
            d += 1
        elif not intag and ch in ')]':
            d = max(0, d - 1)
        elif not intag and d == 0 and h.startswith(sep, i):
            out.append(h[st:i]); i += len(sep); st = i; continue
        i += 1
    out.append(h[st:])
    return out


def sentences(h):
    """Sentences of an html run: a stop followed by a space and a capital; not after one capital letter (E. coli) or a short form."""
    parts, st = [], 0
    for m in re.finditer(r'([.!?])((?:</b>|</i>|</span>)*)\s+(?=(?:<b>|<i>|<span[^>]*>)*["“(]?[A-Z0-9])', h):
        before = re.sub(r'<[^>]+>', '', h[st:m.start()])
        w = re.findall(r'([A-Za-z.]+)$', before)
        w = w[0].lower().rstrip('.') if w else ''
        if (len(w) == 1) or w in NB_ABBR:
            continue
        if before.count('(') > before.count(')'):
            continue
        parts.append(h[st:m.end(2)].strip()); st = m.end()
    parts.append(h[st:].strip())
    return [x for x in parts if x]


def cap1(h):
    """Capital first letter of a run that starts with a plain lower-case word."""
    m = re.match(r'((?:<[^>]+>)*)([a-z]+)\b', h)
    return m.group(1) + m.group(2)[0].upper() + h[m.end(1) + 1:] if m else h


_NBF = {}
def _wordw(w, bold):
    from PIL import ImageFont
    k = 700 if bold else 400
    if k not in _NBF:
        _NBF[k] = ImageFont.truetype(str(Path(__file__).parent / 'content' / 'img' / 'fonts' / f'inter-{k}.woff'), 17)
    return _NBF[k].getlength(w)


def nb_colw(src, W=724):
    """Medicine (owner, 9 Dec 2026: "Benzodiazepine s" broke over two lines): every column of a table is at least as wide as its longest
    word (measured with the shipped Inter at 13 pt, bold where the word is bold); the room is taken from columns that have some to spare."""
    def fix(m):
        tb = m.group(0)
        cg = re.search(r'<colgroup>(.*?)</colgroup>', tb, re.S)
        if not cg:
            return tb
        cols = re.findall(r'<col(?:\s+style="width:([\d.]+)%")?\s*/?>', cg.group(1))
        n = len(cols)
        need = [0.0] * n
        for r in re.findall(r'<tr[^>]*>(.*?)</tr>', tb, re.S):
            cells = re.findall(r'<(t[hd])[^>]*>(.*?)</t[hd]>', r, re.S)
            if len(cells) != n:
                continue
            for k, (tag, c) in enumerate(cells):
                c = re.sub(r'<span class="dose">', '<b>', c)
                for part, bold in [(x, True) for x in re.findall(r'<b>(.*?)</b>', c, re.S)] + [(re.sub(r'<b>.*?</b>', ' ', c, flags=re.S), tag == 'th' or k == 0)]:
                    for w in re.split(r'[\s/–—-]+', text(part)):
                        if len(w) > 7:
                            need[k] = max(need[k], _wordw(w, bold or tag == 'th' or k == 0) + 26)
        fixed = [float(x) if x else None for x in cols]
        free = 100 - sum(x for x in fixed if x)
        auto = [k for k in range(n) if fixed[k] is None]
        pct = [fixed[k] if fixed[k] is not None else free / max(1, len(auto)) for k in range(n)]
        req = [100 * x / W for x in need]
        if all(pct[k] >= req[k] - .01 for k in range(n)):
            return tb
        # the set columns keep their width (wider if a word needs it); the others share the rest as equally as their words allow
        set_ = [max(fixed[k], req[k]) for k in range(n) if fixed[k] is not None]
        rest = 100 - sum(set_)
        if auto and sum(req[k] for k in auto) <= rest:
            lo, hi = 0.0, rest
            for _ in range(40):
                x = (lo + hi) / 2
                if sum(max(req[k], x) for k in auto) > rest: hi = x
                else: lo = x
            new = [max(fixed[k], req[k]) if fixed[k] is not None else max(req[k], lo) for k in range(n)]
            d = (100 - sum(new)) / len(auto)
            new = [x + (d if fixed[k] is None else 0) for k, x in enumerate(new)]
            return tb.replace(cg.group(0), '<colgroup>' + ''.join(f'<col style="width:{x:.1f}%">' for x in new) + '</colgroup>', 1)
        new = [max(pct[k], req[k]) for k in range(n)]
        over = sum(new) - 100
        slack = [new[k] - req[k] if new[k] > req[k] else 0 for k in range(n)]
        sl = sum(slack)
        if sl <= over:
            return tb
        new = [new[k] - over * slack[k] / sl for k in range(n)]
        return tb.replace(cg.group(0), '<colgroup>' + ''.join(f'<col style="width:{x:.1f}%">' for x in new) + '</colgroup>', 1)
    return re.sub(r'<table class="nbtab[^"]*">.*?</table>', fix, src, flags=re.S)


def nb_tidy(src):
    """owner, 15 Nov 2026 ("even the text inside the boxes is not organized well"): one point per line inside boxes.
    A callout written as a paragraph of 3+ sentences becomes a bullet list; a table cell holding 3+ points joined by
    semicolons shows each point on its own line; two side-by-side blocks that are too long for half a page width are
    stacked (a picture beside a long text becomes a picture row with its caption beside it)."""
    def callout(m):
        kind, lab, body = m.group(1), m.group(2), m.group(3)
        if kind in ('pat', 'loc') or re.search(r'<(ul|ol|table|div|p)\b', body):
            return m.group(0)
        ss = sentences(body)
        if len(ss) < 3:
            return m.group(0)
        return f'<div class="nbx {kind}"><span>{lab}</span><div><ul class="nbl">' + ''.join(f'<li>{x}</li>' for x in ss) + '</ul></div></div>'
    src = re.sub(r'<div class="nbx (\w+)"><span>(.*?)</span><div>((?:(?!</div>).)*)</div></div>', callout, src, flags=re.S)

    def row(m):
        cells = re.findall(r'(<td[^>]*>)(.*?)(</td>)', m.group(0), re.S)
        if len(cells) < 2:
            return m.group(0)
        out = m.group(0)
        # Medicine (owner, 9 Dec 2026: "disorganized text"): in a comparison table (3+ columns) the cells of one row are laid out alike: when
        # one cell shows its points one per line, so does every other cell of that row that holds two or more points
        def pts(c):
            ps = [x.strip() for x in split_top(c, '; ')]
            if len(ps) < 3 or len(text(c)) < 90:
                ps = sentences(c)
                if len(ps) < 2 or len(text(c)) < 140:
                    return None
            return ps
        cmp_ = len(cells) >= 3 and any(k and not re.search(r'<(ul|ol|br|table|div)\b', c) and pts(c) for k, (a, c, z) in enumerate(cells))
        for k, (a, c, z) in enumerate(cells):
            if k == 0 or re.search(r'<(ul|ol|br|table|div)\b', c):
                continue
            ps = pts(c)
            if not ps and cmp_:
                ps = [x.strip() for x in split_top(c, '; ')]
                if len(ps) < 2:
                    ps = sentences(c)
                    if len(ps) < 2:
                        continue
            elif not ps:
                continue
            if len(ps) == len(split_top(c, '; ')) and not re.search(r'[.!?](?:</\w+>)*\s*\S.*\.\s*$', text(ps[-1])):
                ps[-1] = re.sub(r'\.((?:</\w+>)*)\s*$', r'\1', ps[-1])   # points (not sentences): no full stop after the last one only
            new = a + '<span class="nbcl">' + '</span><span class="nbcl">'.join(cap1(x) for x in ps) + '</span>' + z
            ln = sorted(len(text(x)) for x in ps)
            if len(cells) == 2 and len(ps) >= 5 and ln[-1] <= 50 and ln[len(ln) // 2] <= 26:   # Medicine (Dec 2026): short points run in two columns
                new = a + '<span class="nbcg">' + new[len(a):-len(z)] + '</span>' + z
            out = out.replace(a + c + z, new, 1)
        return out
    src = re.sub(r'<tr>.*?</tr>', row, src, flags=re.S)

    def nb2(m):
        op, inner = m.group(1), m.group(2)
        kids = top_level(inner)
        if len(kids) != 2 or 'nbpics' in op:
            return m.group(0)
        pic = [bool(re.search(r'<(img|svg)\b', k)) and k.strip().startswith('<figure') for k in kids]
        svg = [('<svg' in k) and not p_ for k, p_ in zip(kids, pic)]
        tl = [len(re.sub(r'<svg.*?</svg>', '', text(k), flags=re.S)) for k in kids]
        if any(svg) or any(p_ and '<img' not in k for k, p_ in zip(kids, pic)):
            # owner, 15 Nov 2026 ("the small text inside the bars is not visible"): a drawing beside text was drawn at half width, so its
            # labels came out at 7 px; every drawing now takes the full width (two drawings side by side are stacked too)
            return unwrap(op, kids, 'stk stkd ')
        if any(pic):
            other = tl[pic.index(False)] if False in pic else 0
            if all(pic) or other < 250:
                return m.group(0)
            fig = kids[pic.index(True)]; rest = kids[pic.index(False)]
            return unwrap(op, [rest, fig], 'stk stkf ')
        if sum(tl) < 420 and max(tl) < 260 and min(tl) >= 0.6 * max(tl):   # two short, similar boxes stay side by side
            return m.group(0)
        if sum(tl) < 420 and max(tl) < 120:
            return m.group(0)
        return unwrap(op, kids, 'stk ')

    def unwrap(op, kids, cls):
        # a stacked pair inside a section is written as its blocks one after another, so a page may break between them
        # (owner, 15 Nov 2026: a page ended half empty because two stacked boxes could only move together); a plain <div>
        # wrapper is opened too. A top-level block (mnb) keeps its wrapper, because the page planner needs it.
        if 'mnb' in op:
            return op.replace('class="', 'class="' + cls) + ''.join(kids) + '</div>'
        out = []
        for k in kids:
            k2 = k.strip()
            if k2.startswith('<div>') and k2.endswith('</div>'):
                out.append(k2[5:-6])
            else:
                out.append(k2)
        return '\n'.join(out)

    def keep(blk):   # pictures of a pair that stays side by side keep their size
        return blk.replace('<figure class="nbfig"', '<figure class="nbfig" data-k="1"')
    # innermost-first is not needed: nb2 blocks are never nested
    def walk(src):
        out, i = [], 0
        for m in re.finditer(r'<div class="(?:mnb )?nb2[^"]*"[^>]*>', src):
            if m.start() < i:
                continue
            d, j = 1, m.end()
            while d:
                n = re.search(r'<div\b|</div>', src[j:]); j += n.end(); d += 1 if n.group(0) != '</div>' else -1
            blk = src[m.start():j]
            mm = re.match(r'(<div class="[^"]*"[^>]*>)(.*)</div>$', blk, re.S)
            nb = nb2(mm)
            out.append(src[i:m.start()]); out.append(keep(nb) if nb == blk else nb); i = j
        out.append(src[i:])
        return ''.join(out)
    src = walk(src)
    # Medicine (Dec 2026, owner: "a whole page just has the risk factors"): a list of 4+ short items runs in two columns
    def c2(lim):
        def f(m):
            lis = re.findall(r'<li\b[^>]*>(.*?)</li>', m.group(1), re.S)
            ln = sorted(len(text(x)) for x in lis)
            if len(lis) >= 4 and '<ul' not in m.group(1) and ln[-1] <= lim + 15 and ln[len(ln) // 2] <= lim - 6:
                return '<ul class="nbl c2">' + m.group(1) + '</ul>'
            return m.group(0)
        return f
    src = re.sub(r'<tr>.*?</tr>', lambda m: m.group(0).replace('<ul class="nbl">', '<ul class="nbl" data-nc="1">') if len(re.findall(r'<td\b', m.group(0))) != 2 else re.sub(r'<td[^>]*>.*?</td>', lambda m: re.sub(r'<ul class="nbl">((?:(?!</?ul\b).)*)</ul>', c2(30), m.group(0), flags=re.S), m.group(0), flags=re.S), src, flags=re.S)
    src = re.sub(r'<ul class="nbl">((?:(?!</?ul\b).)*)</ul>', c2(40), src, flags=re.S)
    src = re.sub(r'<figure class="nbfig"(?: style="[^"]*")?>(.*?)</figure>', figrow, src, flags=re.S)
    src = figruns(src)
    return src.replace('<figure class="nbfig" data-k="1"', '<figure class="nbfig"')


IMGAR, IMGW, IMGPX = {}, {}, {}


def figrow(m):
    """owner, 15 Nov 2026 ("try not to leave empty space below pictures"): a picture and its caption form one row whose sizes come from
    the picture's own shape: the caption column is made about as tall as the picture, the picture keeps its whole width (or loses at
    most a fifth to cropping), and a very wide picture takes the full width with the caption underneath."""
    inner = m.group(1)
    cap = re.search(r'<figcaption>(.*?)</figcaption>', inner, re.S)
    if not cap:
        return m.group(0)
    im = re.search(r'<img src="img/([^"]+)"[^>]*>', inner)
    sv = re.search(r'<svg[^>]*viewBox="[\d.\s-]*?([\d.]+)\s+([\d.]+)"', inner)
    if im:
        f = os.path.join(ROOT, 'content', 'img', im.group(1))
        if f not in IMGAR:
            try:
                from PIL import Image
                with Image.open(f) as I:
                    g = I.convert('L').resize((40, 40)); px = list(g.getdata())
                    edge = [px[i] for i in range(1600) if i < 40 or i >= 1560 or i % 40 in (0, 39)]
                    IMGAR[f] = I.width / I.height; IMGPX[f] = I.width
                    IMGW[f] = sum(edge) / len(edge) > 225   # a chart or drawing on white: shown on white, not on a blurred copy
            except Exception:
                IMGAR[f] = None
        a = IMGAR[f]; ks = (1.0, 0.9, 0.8, 1.12, 1.25)
        contain = 'contain' in im.group(0)
        if contain:
            ks = (1.0,)
    elif sv:
        a = float(sv.group(1)) / float(sv.group(2)); ks = (1.0,)
    else:
        return m.group(0)
    if not a:
        return m.group(0)
    W, L = 718, len(text(cap.group(1)))
    ch = lambda cw: -(-L * 7.6 // (cw - 34)) * 25 + 26   # caption height in a column cw px wide
    if not im:   # a drawing keeps the full width, caption underneath (its labels must be readable)
        return m.group(0)
    if not im:
        best = None
        for H in range(150, 341, 5):
            wi = H * a; cw = W - wi
            if cw < 190 or wi < 430:
                continue
            cost = abs(H - ch(cw)) + max(0, ch(cw) - H) * 2
            if best is None or cost < best[0]:
                best = (cost, H, round(wi))
        if not best:
            return m.group(0)
        _, H, wi = best
        inner = inner.replace('<div class="nbsvg"', f'<div class="nbsvg" style="width:{wi}px"', 1)
        return f'<figure class="nbfig nbfr" style="grid-template-columns:{wi}px 1fr">{inner}</figure>'
    # a photo (owner, 22 Nov 2026: "very very bad … fix this for good"): as in a printed textbook, the picture keeps its own shape with
    # its caption directly under it (no panel beside it); pictures that follow each other share one row (figruns)
    base = re.sub(r'\sstyle="[^"]*"', '', im.group(0))
    inner = inner.replace(im.group(0), base)
    return f'<figure class="nbfig nbfc" data-a="{a:.4f}" data-px="{IMGPX.get(f, 9999)}">{inner}</figure>'


def figruns(src):
    """Pictures in a row of their own (owner, 22 Nov 2026): a run of 1–3 photo figures standing together becomes one row at a common
    height, each picture at its own shape with the caption under it; a single picture is centred and large enough to read."""
    W, G = 718, 16
    def lay(figs):
        A = [float(re.search(r'data-a="([\d.]+)"', f).group(1)) for f in figs]
        P = [int(re.search(r'data-px="(\d+)"', f).group(1)) for f in figs]
        k = len(figs)
        H = (W - G * (k - 1)) / sum(A)
        H = min(H, 280 if k == 1 else 240, *[2.2 * px / x for px, x in zip(P, A)])   # Medicine: compact pictures (owner: no wasted space)   # owner's mock-ups, 23 Nov 2026: larger pictures
        H = max(H, 120)
        out = []
        for f, x in zip(figs, A):
            wi = round(H * x)
            fw = max(wi, min(W, 440)) if k == 1 else wi
            f = re.sub(r' data-a="[^"]*" data-px="[^"]*"', f' style="width:{fw}px"', f, count=1)
            f = f.replace('<img ', f'<img style="width:{wi}px;height:{round(H)}px" ', 1)
            out.append(f)
        return out
    def run(m):
        figs = re.findall(r'<figure class="nbfig nbfc"[^>]*>.*?</figure>', m.group(0), re.S)
        rows, i = [], 0
        while i < len(figs):
            k = 3 if len(figs) - i >= 3 and len(figs) - i != 4 else min(2, len(figs) - i)
            grp = lay(figs[i:i + k]); i += k
            rows.append(grp[0] if len(grp) == 1 else '<div class="nbfrow">' + ''.join(grp) + '</div>')
        return ''.join(rows)
    return re.sub(r'(?:<figure class="nbfig nbfc"[^>]*>.*?</figure>\s*)+', run, src, flags=re.S)


def nb_split(body):
    """New book design (owner, 13 Nov 2026: larger text, no half-empty pages): a long section holding a big table is cut into pieces
    that may go on different pages: [heading + text before the table] [first half of the table] [second half + what follows], each
    table half with its header row. paginate.js then places each piece like a row."""
    parts = top_level(body)
    if parts is None:
        return body
    out = []
    for part in parts:
        m = re.match(r'<div class="mnb (nbs|nbc)">(.*)</div>$', part.strip(), re.S)
        kids = top_level(m.group(2)) if m else None
        ti = next((k for k, c in enumerate(kids or []) if c.strip().startswith('<table class="nbtab')), None)
        # owner, 13 Nov 2026 ("why is the hypokalaemia vs hyperkalaemia table split?"): a table is NEVER cut; a long section may only
        # be cut between its blocks (paragraph, list, table, figure), each table staying whole
        if m and kids and len(text(part)) >= 450 and len(kids) > (1 if m.group(1) == 'nbs' else 0):
            # every boundary between two blocks is a possible page break (paginate.js picks the best ones; pieces on one page join again).
            # A callout or a note stays with the block before it, a small title with the block after it, the section heading with its first
            # block. Tables: a COMPARISON table (first header cell empty, 4+ columns, or fewer than 6 rows) is never cut; a long LIST table
            # (2–3 columns, 6+ rows that stand alone) may continue on the next page between rows, with its header shown again there.
            first = 2 if m.group(1) == 'nbs' else 1
            units = []   # (html, kid index, starts a kid, table continuation)
            for k, c in enumerate(kids):
                tb = c.strip()
                hd = re.match(r'(<table class="nbtab[^"]*">)\s*(<colgroup>.*?</colgroup>)?\s*(<tr>(?:(?!</tr>).)*?<th.*?</tr>)', tb, re.S) if tb.startswith('<table') else None
                rows = re.findall(r'<tr>.*?</tr>', tb[hd.end():], re.S) if hd else []
                ncol = len(re.findall(r'<th', hd.group(3))) if hd else 0
                # owner, 15 Nov 2026 (text 13 pt everywhere): a comparison table that would fill most of a page may now continue on the next
                # page too (header shown again), otherwise it cannot fit at the larger size
                big = hd and len(rows) >= 2 and tab_h(tb, ncol) > (560 if (ncol >= 3 or re.search(r'<th>\s*</th>', hd.group(3))) else 200)   # owner, 9 Dec 2026: a short comparison table stays whole   # Medicine (Dec 2026): tall tables of few long rows were unbreakable blocks that left big gaps
                if hd and ((len(rows) >= 4 and ncol <= 3 and not re.search(r'<th>\s*</th>', hd.group(3))) or big):
                    op, cg, th = hd.group(1), hd.group(2) or '', hd.group(3)
                    grp = [[r] for r in rows]   # Medicine (Dec 2026): any row boundary may be a page break (paginate.js charges for it)
                    for g_, rs in enumerate(grp):
                        if g_ == 0:
                            units.append((op + cg + th + ''.join(rs) + '</table>', k, True, False))
                        else:
                            units.append((op + '<!--cg-->' + cg + '<!--/cg--><!--th:' + th + '-->' + ''.join(rs) + '</table>', k, False, True))
                elif re.match(r'<ul class="nbl( c2)?">', tb) and len(re.findall(r'<li\b', tb)) >= 3 and len(text(tb)) > 160:
                    # owner, 15 Nov 2026 ("a lot of bad spaces" at 13 pt): a long bullet list may continue on the next page between its items
                    uo = tb[:tb.index('>') + 1]; lis = top_li(tb[len(uo):tb.rindex('</ul>')])
                    grp = [lis[:1]] + [[x] for x in lis[1:]]
                    for g_, ls in enumerate(grp):
                        units.append((uo + ('' if g_ == 0 else '<!--lc-->') + ''.join(ls) + '</ul>', k, g_ == 0, False if g_ == 0 else 'l'))
                else:
                    units.append((c, k, True, False))
            groups = [[]]
            for u_, (h_, k, st_, tc) in enumerate(units):
                c = kids[k].strip()
                # a short text that introduces a table or figure stays on its page (no heading + one line left at the foot of a page)
                lead_in = k >= 1 and re.match(r'<(table|figure|div class="nb2)', c) and re.match(r'<p\b', kids[k - 1].strip()) and len(text(kids[k - 1])) < 320
                # owner, 15 Nov 2026 ("bad spaces" at 13 pt): a callout may also start the next page (still inside its section), but
                # paginate.js charges for it, so it happens only when keeping it with the block before would leave a big gap
                isx = st_ and k >= first and not lead_in and c.startswith('<div class="nbx')
                brk = (tc or isx or (st_ and k >= first and not lead_in and not (c.startswith('<div class="nbx') or c.startswith('<p class="nbnote') or re.match(r'<h4', kids[k - 1].strip())))) and groups[-1]
                if brk:
                    groups.append([])
                groups[-1].append((h_, 'x' if (isx and brk and not tc) else tc))
            def cls(g):
                return 'mnb nbc nbj nbtc' if g[0][1] is True else 'mnb nbc nbj nbxc' if g[0][1] == 'x' else 'mnb nbc nbj'
            out.append(f'<div class="mnb {m.group(1)}">{"".join(h for h, _ in groups[0])}</div>' + ''.join(f'<div class="{cls(g)}">{"".join(h for h, _ in g)}</div>' for g in groups[1:]))
            continue
        if True:   # no table halves any more
            out.append(part); continue
        tb = kids[ti].strip()
        head = re.match(r'(<table[^>]*>\s*(<colgroup>.*?</colgroup>)?\s*<tr>(?:(?!</tr>).)*<th.*?</tr>)', tb, re.S)
        rows = re.findall(r'<tr>.*?</tr>', tb[head.end():], re.S) if head else []
        if len(rows) < 4:
            out.append(part); continue
        tot = sum(len(text(r)) for r in rows); acc, cut = 0, 1
        for k, r in enumerate(rows[:-1]):
            acc += len(text(r))
            if acc >= tot / 2:
                cut = k + 1; break
        cut = min(max(cut, 2), len(rows) - 2)
        t1 = head.group(1) + ''.join(rows[:cut]) + '</table>'
        t2 = head.group(1) + ''.join(rows[cut:]) + '</table>'
        before, after = ''.join(kids[:ti]), ''.join(kids[ti + 1:])
        pieces = []
        if len(text(before)) > 420:
            pieces += [before, t1]
        else:
            pieces += [before + t1]
        pieces.append(t2 + after)
        out.append(f'<div class="mnb {m.group(1)}">{pieces[0]}</div>' + ''.join(f'<div class="mnb nbc nbj">{x}</div>' for x in pieces[1:]))
    return '\n'.join(out)


def top_level(body):
    """Top-level pieces of an HTML fragment (text before an element joins it); None if the markup is unbalanced."""
    out, depth, start = [], 0, 0
    for m in re.finditer(r'<(/?)([a-zA-Z][a-zA-Z0-9]*)\b[^>]*?(/?)>', body):
        tag = m.group(2).lower()
        if tag in VOID or m.group(3):
            if depth == 0:
                out.append(body[start:m.end()]); start = m.end()
            continue
        if m.group(1):
            depth -= 1
            if depth < 0:
                return None
            if depth == 0:
                out.append(body[start:m.end()]); start = m.end()
        else:
            depth += 1
    if depth:
        return None
    if body[start:].strip():
        out.append(body[start:])
    return out


def split_box(body, rows_per=2, min_chars=170):
    """Pieces of a long box body that may fall on different pages: top-level blocks; long tables and lists in row groups."""
    if len(text(body)) < 500:
        return [body]
    tops = top_level(body)
    if not tops or ''.join(tops).strip() != body.strip():
        return [body]
    pieces = []
    for t in tops:
        m = re.match(r'\s*(<table\b[^>]*>)(.*)(</table>)\s*$', t, re.S)
        if m and 'rowspan' not in t and '<table' not in m.group(2):
            ocg = re.search(r'<colgroup>.*?</colgroup>', m.group(2), re.S)   # tables with their own column widths can split too
            inner = re.sub(r'</?(thead|tbody)>|<colgroup>.*?</colgroup>', '', m.group(2), flags=re.S)
            trs = re.findall(r'<tr\b.*?</tr>', inner, re.S)
            if trs and ''.join(trs) == re.sub(r'\s+(?=<)', '', inner).strip() or (trs and len(''.join(trs)) > .95 * len(inner.strip())):
                head = [r for r in trs[:1] if '<th' in r and '<td' not in r]
                rows = trs[len(head):]
                if len(rows) > rows_per + 2:
                    # same column widths in every piece, so the pieces line up when they join on one page
                    cells = [[len(text(c)) for c in re.findall(r'<t[hd]\b.*?</t[hd]>', r, re.S)] for r in rows]
                    ncol = max(len(c) for c in cells)
                    if any(len(c) != ncol for c in cells) or 'colspan' in t:
                        pieces.append((None, t)); continue
                    tk = hashlib.md5(t.encode()).hexdigest()[:10]
                    MTK[tk] = t
                    cw = COLW.get(tk)
                    cg = ('<colgroup>' + ''.join(f'<col style="width:{x:.2f}%">' for x in cw) + '</colgroup>') if cw and len(cw) == ncol else ''
                    if ocg: cg = ocg.group(0)
                    open_ = m.group(1).replace('<table', f'<table data-tk="{tk}"' + (' style="table-layout:fixed"' if cg else ''), 1)
                    for k in range(0, len(rows), rows_per):
                        grp = rows[k:k + rows_per]
                        if k and len(grp) < 2 and pieces:   # no single orphan row
                            pieces[-1] = (pieces[-1][0], pieces[-1][1].replace('</tbody>', ''.join(grp) + '</tbody>')); continue
                        hd = ''.join(head) if not k else ''.join(r.replace('<tr', '<tr class="rh"', 1) for r in head)
                        pieces.append((tk, f'{open_}{cg}<thead>{hd}</thead><tbody>{"".join(grp)}</tbody>{m.group(3)}'))
                    continue
        pieces.append((None, t))
    # a page may break only between row groups of one table (owner: no orphan notes, pictures stay with their text)
    merged = []
    def can_break(k, pc):   # owner (Nov 2026): long boxes may also break between their blocks, so pages do not end half empty
        if not merged or len(text(merged[-1])) < min_chars:
            return False
        tk = pieces[k][0]
        if tk and pieces[k - 1][0] == tk:
            return True                                  # between row groups of one table
        if len(text(pc)) < 90 or re.match(r'\s*<(p class="small"|div class="photo|div class="cap)', pc):
            return False                                 # short notes and pictures stay with what is above them
        if text(merged[-1]).rstrip().endswith(':') or re.search(r'<p[^>]*>\s*<b>[^<]{0,40}</b>\s*</p>\s*$', merged[-1]):
            return False                                 # a lead-in line stays with its list
        return True
    for k, (tk, pc) in enumerate(pieces):
        if merged and not can_break(k, pc):
            merged[-1] += pc
        else:
            merged.append(pc)
    if len(merged) > 1 and len(text(merged[-1])) < 120:
        last = merged.pop(); merged[-1] += last
    # owner (Nov 2026): never cut a short box (e.g. the examination table) or leave a stub on the next page:
    # only long boxes may continue, in at most two pieces, each at least 40% of the box
    total = len(text(body))
    if len(merged) > 1:
        if total < 1300:
            return [body]
        # keep only break points with a substantial part on both sides (30-70%); the page planner picks the one that fits
        out, acc = [merged[0]], len(text(merged[0]))
        for pc in merged[1:]:
            if .4 * total <= acc <= .6 * total and len(out) == 1:
                out.append(pc)
            else:
                out[-1] += pc
            acc += len(text(pc))
        return _onehead(out) if len(out) > 1 else [body]
    return _onehead(merged)


def _onehead(chunks):
    """Table pieces joined in one chunk show their repeated header only once (at the start of a continuation)."""
    res = []
    for i, c in enumerate(chunks):
        # keep the rh row only if it belongs to the very first table of a continuation chunk
        ft = c.find('<table')
        kept = False
        out = []
        pos = 0
        for m in re.finditer(r'<tr class="rh".*?</tr>', c, re.S):
            out.append(c[pos:m.start()])
            if i and not kept and c.rfind('<table', 0, m.start()) == ft:
                out.append(m.group(0)); kept = True
            pos = m.end()
        out.append(c[pos:])
        res.append(''.join(out))
    return res


def exam_parts(side, ex):
    """Collect a page's exam material (formula, numbers, clue switch, try it) into the topic's exam dict."""
    ex['formula'] += re.findall(r'<div class="formula">.*?</div></div>', side, re.S)
    ex['numbers'] += re.findall(r'<tr>.*?</tr>', ''.join(re.findall(r'<table class="numt">(.*?)</table>', side, re.S)), re.S)
    # key numbers kept only for the Rapid Review (rewritten chapters keep their numbers in the text): <table class="rvnums"> in the aside
    ex.setdefault('rvnums', [])
    ex['rvnums'] += re.findall(r'<tr>.*?</tr>', ''.join(re.findall(r'<table class="rvnums">(.*?)</table>', side, re.S)), re.S)
    ex['clues'] += re.findall(r'<div class="r">.*?</div>', side, re.S)
    ex['try'] += re.findall(r'<div class="try">.*?</div></div>', side, re.S)


def exam_rows(ex, title):
    """One exam section at the end of the topic (owner): key points, numbers, formulas, test yourself."""
    rows = []
    if ex['clues']:
        rows.append(f'<div class="mb keys"><div class="mh">Exam corner · {title}: the detail that flips the answer</div>'
                    f'<div class="mc"><div class="rs">{"".join(ex["clues"])}</div></div></div>')
    left = ''
    if ex['formula']:
        fl = ''.join(f.replace('<div class="formula">', '<div class="formula fl">') for f in ex['formula'])
        left += f'<div class="mb fbox"><div class="mh">Exam formulas</div><div class="mc">{fl}</div></div>'
    if ex['try']:
        qa = ''.join(re.sub(r'<div class="a"><span>ANSWER</span>', '<div class="a">', q).replace('class="try"', 'class="qa"')
                     for q in ex['try'])
        left += f'<div class="mb"><div class="mh">Test yourself</div><div class="mc">{qa}</div></div>'
    right = (f'<div class="mb"><div class="mh">Key numbers</div><div class="mc"><table class="numt">{"".join(ex["numbers"])}</table></div></div>'
             if ex['numbers'] else '')
    if left or right:
        rows.append(f'<div class="mrow"><div class="col">{left}</div><div class="col">{right}</div></div>')
    return rows


def rv_rows(ex):
    """Rapid Review rows of one topic: (clue or question, answer, kind) from Clue switch rows, Formula strips and Try it."""
    rows = []
    for r in ex['clues']:
        m = re.search(r'<div class="r"><span>(.*?)</span><span class="to">(.*?)</span></div>', r, re.S)
        if m:
            rows.append((m.group(1), m.group(2), 'c'))
    for f in ex['formula']:
        parts = re.findall(r'<span class="(c|p|ans)">(.*?)</span>', f, re.S)
        lab = re.search(r'<div class="lab">(.*?)</div>', f, re.S)
        left = ' '.join(h if k != 'p' else f'<i>{h}</i>' for k, h in parts if k != 'ans' and h != '=')
        ans = next((h for k, h in parts if k == 'ans'), '')
        if left and ans:
            rows.append(((f'<b class="rvl">{lab.group(1)}:</b> ' if lab else '') + left, ans, 'c'))
    for q in ex['try']:
        m = re.search(r'<div class="q">(.*?)</div><div class="a"><span>ANSWER</span>(.*?)</div>', q, re.S)
        if m:
            rows.append((m.group(1), m.group(2), 'q'))
    return rows


def rq_items(h):
    """Split a recap field into its facts at the top-level " · " (not inside brackets), so each fact gets its own line."""
    out, depth, cur, i = [], 0, '', 0
    while i < len(h):
        c = h[i]
        if c in '([':
            depth += 1
        elif c in ')]':
            depth = max(0, depth - 1)
        if depth == 0 and h.startswith(' · ', i):
            out.append(cur.strip()); cur = ''; i += 3; continue
        cur += c; i += 1
    out.append(cur.strip())
    return [x for x in out if x]


def rq_card(t, d, chno):
    """Exam recap card of one topic (owner, 7 Nov 2026; redesigned 15 Nov 2026: "very small text and bad design"):
    the topic title as a chapter-colour tab, the exam scenarios in a tinted box, then one full-width row per field
    (label on the left, every fact on its own line at reading size), then the exam traps in their own box.
    Written in content/rr/<topic>.json."""
    vis = lambda h: len(re.sub(r'&\w+;', 'x', re.sub(r'<[^>]+>', '', h)))

    def fact(x):   # first word capitalised; a run-in label ("Low:", "Sites:") in bold; "1." keeps its number as the marker
        x = re.sub(r'^((?:<[^>]+>)*)([a-z])(?=[a-z]{1,}[-\s:,;)</]|[a-z]{1,}$)', lambda m: m.group(1) + m.group(2).upper(), x)
        m = re.match(r'^(\d+)\.\s+(.*)$', x, re.S)
        if m:
            return f'<li class="rqo"><i>{m.group(1)}</i>{m.group(2)}</li>'
        x = re.sub(r'^([A-Z0-9][^:<>]{1,48}?):(?=\s)', r'<b class="rqrl">\1:</b>', x)   # a run-in label ("Hyponatraemia (Na⁺ below 135):", "Step 1, the pH:") in bold
        return f'<li>{x}</li>'

    def lst(v):
        it = rq_items(v)
        if len(it) == 1 and not it[0][:1].isdigit():
            return f'<p>{fact(it[0])[4:-5]}</p>'
        c2 = ' class="c2"' if len(it) >= 4 and max(vis(x) for x in it) <= 40 else ''
        return f'<ul{c2}>{"".join(fact(x) for x in it)}</ul>'

    # owner (15 Nov 2026: "start like a normal topic with ordered titles, from the definition and types to management;
    # scenarios and other important things come inside as breaks where suitable"): each field is a numbered section
    # with a designed title, its facts one per line, and its own exam-scenario and exam-trap boxes underneath.
    def box(kind, items):
        if not items:
            return ''
        if kind == 'sc':
            lab = 'Clinical scenario' + ('s' if len(items) > 1 else '')
            return f'<div class="rqc rqcs"><div class="rqch"><span class="nbi">🩺</span>{lab}</div><ul>{"".join(fact(x) for x in items)}</ul></div>'
        lab = 'Common mistake' + ('s' if len(items) > 1 else '')
        return f'<div class="rqc rqct"><div class="rqch"><span class="nbi">⚠️</span>{lab}</div><ul>{"".join(fact(x) for x in items)}</ul></div>'

    groups = []
    for k, row in enumerate([r for r in d.get('f', []) if r[1]]):
        l, v, cx = row[0], row[1], (row[2] if len(row) > 2 else {})
        it = rq_items(v)
        # a long list may go on over the page in small pieces of 3 facts (owner, 15 Nov 2026: big pieces left half-empty pages at 13 pt)
        chunks = [it] if len(it) <= 4 else [it[i:i + 3] for i in range(0, len(it), 3)]
        if len(chunks) > 1 and len(chunks[-1]) < 2:
            chunks[-2] += chunks.pop()
        for ci, ch in enumerate(chunks):
            body = lst(' · '.join(ch))
            if ci == 0:
                groups.append(f'<div class="rqsec{" rqn" if l == "Key numbers" else ""}"><div class="rqst"><span class="rqsn">{k + 1}</span>'
                              f'<span class="rqstt">{l}</span></div><div class="rqsb">{body}</div></div>')
            else:
                groups.append(f'<div class="rqsec rqsx rqsl"><div class="rqsb">{body}</div></div>')
        for kind in ('sc', 'tr'):   # each box may start the next piece, so a long section does not leave a page half empty
            if cx.get(kind):
                groups.append(f'<div class="rqsec rqsx"><div class="rqsb">{box(kind, cx[kind])}</div></div>')
    if d.get('sc') or d.get('trap'):   # an older card with its scenarios and traps kept apart
        groups.append(f'<div class="rqsec">{box("sc", d.get("sc", []))}{box("tr", rq_items(d["trap"]) if d.get("trap") else [])}</div>')
    tl = lambda h: len(re.sub(r'<[^>]+>', '', h)) + 70 * h.count('<li>')
    head = (f'<div class="rqh"><span class="rvn">{t["no"]}</span><span class="rqht">{t["title"]}</span></div>'
            + (f'<div class="rqlead">{d["lead"]}</div>' if d.get('lead') else ''))   # opening line, like the topic's first paragraph
    # a long card is cut between its rows into pieces; a piece that follows its card on the same page joins on with no
    # gap and no title (.rqm / .rqk, CSS "rapid review pieces"); no piece is left as a small stub.
    pieces, cur, n = [], [head], tl(head) + 120
    for g in groups:
        if n + tl(g) > 260 and len(cur) > (1 if not pieces and not d.get('lead') else 0):   # title + opening line may close a page
            pieces.append(cur); cur, n = [], 0
        cur.append(g); n += tl(g) + 40
    if pieces and n < 150:   # a small last piece joins the one before it
        pieces[-1] += cur
    else:
        pieces.append(cur)
    out = []
    for k, pc in enumerate(pieces):
        cls = (' rqk' if k else '') + (' rqm' if k < len(pieces) - 1 else '')
        out.append((f'<div class="mb rv rq rqa rqz rq2 rq3 rqc{chno}{cls}">{"".join(pc)}</div>', True))
    return out


def chapter_exam(t, chno):
    """Rapid Review card of one topic (owner, Nov 2026, as in the Obstetrics book): a card in the chapter colour with the topic
    number and title once, then 'clue -> answer' rows, Key numbers, and Test yourself (answers hidden until tapped).
    A long card is cut into pieces of a few rows so the two columns fill; a piece that starts a new column has no title."""
    f = CONTENT / 'rr' / f'{t["id"]}.json'
    if f.exists():   # owner (7 Nov 2026): exam recap card replaces the clue rows
        return rq_card(t, json.loads(f.read_text()), chno)
    rows = rv_rows(t['_exam'])
    if not rows:
        return []
    fr = lambda a, b, c='': f'<div class="frow{c}"><span>{a}</span><span class="ans">{b}</span></div>'
    out_rows = [fr(a, b) for a, b, k in rows if k == 'c']
    nums = []
    for r in t['_exam'].get('rvnums', []) + t['_exam']['numbers']:
        m = re.search(r'<td class="v">(.*?)</td><td>(.*?)</td>', r, re.S)
        if m:
            nums.append(fr(m.group(2), m.group(1), ' kn'))
    if nums:
        out_rows += ['<div class="rvsub">Key numbers</div>'] + nums
    qs = [fr(a, b, ' q') for a, b, k in rows if k == 'q']
    if qs:
        out_rows += ['<div class="rvsub">Test yourself · tap to see the answer</div>'] + qs
    parts, cur, n = [], [], 0   # pieces of 2 rows; a sub-heading always stays with the row under it
    for r in out_rows:
        sub = r.startswith('<div class="rvsub">')
        if n >= 2:   # small pieces join on seamlessly, so the columns fill to the bottom
            parts.append(cur); cur, n = [], 0
        cur.append(r); n += 0 if sub else 1
    if cur:
        parts.append(cur)
    out = []
    for k, part in enumerate(parts):
        head = f'<div class="rvh"><span class="rvn">{t["no"]}</span><span class="rvt">{t["title"]}</span></div>' if k == 0 else ''
        out.append((f'<div class="rvk c{chno}{"" if k == 0 else " rvkc"}" data-t="{t["id"]}">{head}{"".join(part)}</div>', False))
    return out


def top_blocks(body):
    """Split hand-written mosaic HTML into its top-level blocks (rows)."""
    blocks, depth, start = [], 0, 0
    for m in re.finditer(r'<(/?)(div|p|table|ul|ol)\b[^>]*>', body):
        if m.group(1):
            depth -= 1
            if depth == 0:
                blocks.append(body[start:m.end()].strip())
        else:
            if depth == 0:
                start = m.start()
            depth += 1
    return blocks


def mosaic_page(book, ch, sub, body, pno, pid, orig='', t=None):
    """New book layout (owner, Oct 2026): full-width rows of coloured boxes, written directly in the topic file
    as <page sub="..." layout="mosaic"> with .mrow rows and .mb boxes."""
    m = re.match(r'<div class="vj" style="([^"]*)"></div>', body)
    vj = f' vjs" style="{m.group(1)}' if m else ''
    body = body[m.end():] if m else body
    if t and t.get('nb') and sub != 'Rapid Review':   # new book design (owner, 13 Nov 2026): chapters rebuilt one by one
        return (f'<section class="page mz nb c{ch["no"]}" id="p{pno}" data-id="{pid}" data-orig="{orig or pid}">'
                f'<div class="mzh"><span><i>{book["subject"]} Master Review</i> · {ch["title"]}</span>'
                f'<span>{t["no"]} {t["title"]}<b>{pno}</b></span></div>'
                f'<div class="body"><div class="main mzm{vj}">{body}\n</div></div>{footer(book)}</section>\n')
    return (f'<section class="page mz c{ch["no"]}" id="p{pno}" data-id="{pid}" data-orig="{orig or pid}">'
            # running head (owner, Nov 2026, as in the Pediatrics app): same side on every page, topic named in bold
            f'<div class="mzh"><span>Chapter {ch["no"]} · '
            + (f'<b class="tt">{t["no"]} {t["title"]}</b>' if t and sub != 'Rapid Review' else ch['title']) + '</span>'
            f'<span>{sub}<b>{pno}</b></span></div>'
            f'<div class="body"><div class="main mzm{vj}">'
            f'{body}\n</div></div>'
            f'{footer(book)}</section>\n')


def topic_page(book, ch, t, sub, main, side, pno, pid):
    side_html = f'<div class="side">{side}</div>' if side.strip() else ''
    grid = 'grid' if side_html else 'grid wide'
    return (f'<section class="page c{ch["no"]}" id="p{pno}" data-id="{pid}">'
            f'<div class="hdr{" left" if pno % 2 == 0 else ""}"><div class="chap">{ICON}{ch["short"]}</div>'
            f'<div class="topic">{t["no"]} · {sub}</div><div class="pno">{pno}</div></div>'
            f'<div class="body"><div class="{grid}"><div class="main">'
            f'<div class="kicker"><span class="num">{t["no"]}</span>{ch["title"]}</div>'
            f'<h1 class="t">{t["title"]}</h1><p class="sub">{sub}</p>\n{cardify(main)}\n</div>{side_html}</div></div>'
            f'{tabs(book, ch, pno)}{footer(book)}</section>\n')


CH_IMG = {n: f'chart_{n}' for n in range(1, 12)}   # chapter art (owner's mock-ups, 9 Dec 2026)  # faded picture at the right end of each chapter band in the contents
N_CONTENTS = 2  # Medicine (Dec 2026): 11 chapters fit on two pages; three pages spread them with big gaps
LOGO = ('<svg viewBox="0 0 64 46" aria-hidden="true"><g fill="none" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M31 41C24 35 14 33 5 34V9C14 8 24 10 31 16" stroke="#fff" stroke-width="3.6"/><path d="M33 41C40 35 50 33 59 34V9C50 8 40 10 33 16" stroke="#fff" stroke-width="3.6"/>'
        '<path d="M31 35C25 30 18 28 11 28.5V4C18 4 25 6 31 11" stroke="#d4a62a" stroke-width="3.2"/><path d="M33 35C39 30 46 28 53 28.5V4C46 4 39 6 33 11" stroke="#d4a62a" stroke-width="3.2"/></g>'
        '<path d="M37 3h6v13l-3-2.6-3 2.6z" fill="#d4a62a"/></svg>')
PARTS = 'I II III IV V'.split()


# Line icons for the chapter opening pages (Medicine, owner's mock-up, 9 Dec 2026): 24 x 24, drawn with the current colour
ICO = {
 'heart': '<path d="M12 20.5S3.5 15.3 3.5 9.2A4.3 4.3 0 0 1 12 7a4.3 4.3 0 0 1 8.5 2.2c0 6.1-8.5 11.3-8.5 11.3z"/>',
 'heartpulse': '<path d="M12 20.5S3.5 15.3 3.5 9.2A4.3 4.3 0 0 1 12 7a4.3 4.3 0 0 1 8.5 2.2c0 6.1-8.5 11.3-8.5 11.3z"/><path d="M6.5 12h3l1.4-2.6 2 5 1.6-2.4h3"/>',
 'pulse': '<path d="M1.5 12h4.5l2-5.5 3.5 11 3-8.5 1.8 3H22.5"/>',
 'gauge': '<path d="M3.5 17a8.5 8.5 0 1 1 17 0"/><path d="M12 17l4.5-5.5"/><circle cx="12" cy="17" r="1.3"/><path d="M6.5 17H5M19 17h-1.5M12 9.5V8"/>',
 'aorta': '<path d="M7.5 21.5v-9a4.5 4.5 0 0 1 9 0v3"/><path d="M9.5 8.6V3.5M12 8V3M14.5 8.6V3.5"/><path d="M16.5 15.5v6"/>',
 'lungs': '<path d="M12 3v9M12 9.5c-1 1.6-2 2.3-3 2.5M12 9.5c1 1.6 2 2.3 3 2.5"/><path d="M8.5 6.5C5.5 7 3.5 11 3.5 16c0 2.3 1.2 3.5 3.2 3.5 2.2 0 3.3-1.4 3.3-3.6V8.3c0-1.1-.6-1.9-1.5-1.8zM15.5 6.5c3 .5 5 4.5 5 9.5 0 2.3-1.2 3.5-3.2 3.5-2.2 0-3.3-1.4-3.3-3.6V8.3c0-1.1.6-1.9 1.5-1.8z"/>',
 'virus': '<circle cx="12" cy="12" r="5"/><path d="M12 7V3.5M12 17v3.5M7 12H3.5M17 12h3.5M8.5 8.5 6 6M15.5 15.5 18 18M8.5 15.5 6 18M15.5 8.5 18 6"/><circle cx="10.5" cy="11" r=".8"/><circle cx="13.5" cy="13.2" r=".8"/>',
 'kidney': '<path d="M15.5 3c3.2 0 5 3.4 5 8.2 0 5.3-2.2 9.8-6.2 9.8-2.6 0-3.8-1.8-3.8-3.6 0-1.6 1.1-2.4 1.1-5.2s-1.1-3.2-1.1-4.8C10.5 4.8 12.6 3 15.5 3z"/><path d="M11 12.3c-2.5 0-4.5 1.3-5.5 4.2v5"/>',
 'brain': '<path d="M11 4.6a2.7 2.7 0 0 0-4.6 1.6 3 3 0 0 0-2.2 4.4 3 3 0 0 0 .6 4.8 3 3 0 0 0 4 3.9A2.5 2.5 0 0 0 11 18.5zM13 4.6a2.7 2.7 0 0 1 4.6 1.6 3 3 0 0 1 2.2 4.4 3 3 0 0 1-.6 4.8 3 3 0 0 1-4 3.9 2.5 2.5 0 0 1-2.2-.8z"/><path d="M7.5 10.5c1 .3 1.8 1 2 2M16.5 10.5c-1 .3-1.8 1-2 2"/>',
 'bolt': '<path d="M13.5 2.5 5 13.5h6.2l-1.2 8 8.5-11h-6.3z"/>',
 'spine': '<rect x="9" y="2.5" width="6" height="4" rx="1.2"/><rect x="8.5" y="8.2" width="7" height="4" rx="1.2"/><rect x="8.5" y="13.9" width="7" height="4" rx="1.2"/><path d="M12 19.5v2.5M6 4.5h3M15 4.5h3M5.5 10.2h3M15.5 10.2h3"/>',
 'drop': '<path d="M12 3s6.2 7.2 6.2 11.5a6.2 6.2 0 0 1-12.4 0C5.8 10.2 12 3 12 3z"/><path d="M9.2 14.5a2.8 2.8 0 0 0 2.8 2.8"/>',
 'cells': '<circle cx="8" cy="9" r="4.2"/><circle cx="16.5" cy="15" r="4.2"/><circle cx="8" cy="9" r="1.6"/><circle cx="16.5" cy="15" r="1.6"/>',
 'flask': '<path d="M9 3h6M10 3v6.2L4.8 18.4A1.8 1.8 0 0 0 6.4 21h11.2a1.8 1.8 0 0 0 1.6-2.6L14 9.2V3"/><path d="M7.4 15h9.2"/>',
 'thyroid': '<path d="M12 7.5v9"/><path d="M12 9.5C10.2 6 4.5 6 4.5 11.5c0 4.4 3.8 7 7.5 4.5M12 9.5C13.8 6 19.5 6 19.5 11.5c0 4.4-3.8 7-7.5 4.5"/>',
 'syringe': '<path d="M18 2.5 21.5 6M16.2 4.3l3.5 3.5M17.9 6.1 8.4 15.6l-3.3.8.8-3.3 9.5-9.5M10.8 9.6l1.6 1.6M8.6 11.8l1.6 1.6M5.9 18.1 2.5 21.5"/>',
 'siren': '<path d="M6 18v-5.5a6 6 0 0 1 12 0V18"/><path d="M4 18h16v3H4zM12 2.5v2.5M4.2 6.2 6 8M19.8 6.2 18 8M9.5 12.5a2.5 2.5 0 0 1 2.5-2.5"/>',
 'bone': '<path d="M8.6 6.2a2.6 2.6 0 1 0-3.3 3.3L14.5 18.7a2.6 2.6 0 1 0 3.3-3.3 2.6 2.6 0 1 0-3.3-3.3L5.3 9.5"/><path d="M8.6 6.2a2.6 2.6 0 1 0-3.3 3.3"/>',
 'joint': '<path d="M9 2.5v6.5a3 3 0 0 0 6 0V2.5"/><path d="M9 21.5V15a3 3 0 0 1 6 0v6.5"/><path d="M7 12h10"/>',
 'stomach': '<path d="M8.5 2.5v3.8c0 1.8-2.6 3-3.6 5.6-1.4 3.7.7 8.4 5.7 9.3 4.6.8 9-2 9.4-6.6.3-3.4-2.1-5.6-4.6-5.3-1.9.2-2.7 1.9-4.7 2"/><path d="M19.6 13.5l2 .7"/>',
 'liver': '<path d="M2.5 9.8C2.5 7 4.7 5.5 8.3 5.5c4.2 0 8.6-.4 11.4.1 1.3.2 1.9 1.1 1.9 2.2 0 3.2-3.2 6.6-7.7 8.7-2.4 1.1-4.6 1.7-6.5 1.7-3.2 0-4.9-3.2-4.9-8.4z"/><path d="M12.5 5.7c-1 2.6-1 5.4.3 8"/><path d="M13.2 16.2c.3 1.6 1.3 2.3 2.3 2.1"/>',
 'thermo': '<path d="M14 14.3V5a2 2 0 0 0-4 0v9.3a4 4 0 1 0 4 0z"/><path d="M12 9v7"/>',
 'shield': '<path d="M12 2.8 4.5 5.8v5.6c0 4.8 3.2 8.4 7.5 9.8 4.3-1.4 7.5-5 7.5-9.8V5.8z"/><path d="M8.8 12l2.2 2.2 4.4-4.4"/>',
 'poison': '<path d="M9.5 2.5h5v3.8l2.5 3.2v10.3a1.7 1.7 0 0 1-1.7 1.7H8.7A1.7 1.7 0 0 1 7 19.8V9.5l2.5-3.2z"/><path d="M10 13l4 4M14 13l-4 4"/>',
 'steth': '<path d="M5.5 3v5.5a4.5 4.5 0 0 0 9 0V3"/><path d="M10 13v2.2a4.2 4.2 0 0 0 8.4 0V12.4"/><circle cx="18.4" cy="10.3" r="2.1"/><path d="M4 3h3M13 3h3"/>',
 'clip': '<rect x="5" y="4" width="14" height="17.5" rx="2"/><path d="M9 4V2.8h6V4M8.5 9.5h7M8.5 13h7M8.5 16.5h4.5"/>',
}
TICO = {'angina': 'heart', 'acs': 'heartpulse', 'heart-failure': 'heart', 'rheumatic-fever': 'joint', 'valvular': 'heart', 'endocarditis': 'virus',
        'arrhythmias': 'pulse', 'hypertension': 'gauge', 'cardiomyopathy': 'heart', 'pericardial': 'heart', 'aorta': 'aorta',
        'asthma': 'lungs', 'copd': 'lungs', 'pneumonia': 'virus', 'bronchiectasis': 'lungs', 'ild': 'lungs', 'sarcoidosis': 'lungs', 'pe': 'drop',
        'pulm-htn': 'gauge', 'pleura': 'lungs', 'lung-cancer': 'lungs', 'resp-failure': 'gauge',
        'diabetes': 'syringe', 'dm-emergencies': 'siren', 'hypoglycaemia': 'syringe', 'thyrotoxicosis': 'thyroid', 'hypothyroidism': 'thyroid',
        'pituitary': 'brain', 'cushing': 'kidney', 'adrenal-insufficiency': 'kidney', 'endocrine-htn': 'gauge', 'calcium': 'bone',
        'peptic': 'stomach', 'ugib': 'drop', 'jaundice': 'liver', 'hepatitis': 'virus', 'cirrhosis': 'liver', 'ibd': 'stomach', 'malabsorption': 'stomach',
        'aki': 'kidney', 'ckd': 'kidney', 'nephrotic': 'kidney', 'glomerulonephritis': 'kidney', 'electrolytes': 'flask', 'acid-base': 'flask',
        'stroke': 'brain', 'epilepsy': 'bolt', 'headache': 'brain', 'cns-infection': 'virus', 'spinal-cord': 'spine', 'neuropathy': 'bolt',
        'neuromuscular': 'bolt', 'parkinson': 'brain', 'ms': 'brain', 'other-neuro': 'brain',
        'anaemia': 'drop', 'haemolytic': 'cells', 'sickle': 'cells', 'thalassaemia': 'cells', 'bleeding': 'drop', 'thrombosis': 'drop',
        'haem-malignancy': 'cells',
        'malaria': 'virus', 'tb': 'lungs', 'hiv': 'shield', 'kala-azar': 'virus', 'schisto': 'drop', 'gi-infection': 'stomach', 'typhoid': 'thermo',
        'brucellosis': 'thermo', 'viral-fevers': 'thermo', 'puo': 'thermo',
        'joint-approach': 'joint', 'ra': 'joint', 'osteoarthritis': 'bone', 'sle': 'shield', 'ctd': 'shield', 'spa': 'bone', 'gout': 'joint',
        'vasculitis': 'drop', 'poisoning': 'poison', 'envenomation': 'poison', 'shock': 'siren', 'sepsis': 'virus', 'anaphylaxis': 'siren',
        'osce-history': 'clip'}
CHICO = {1: 'heartpulse', 2: 'lungs', 3: 'kidney', 4: 'liver', 5: 'brain', 6: 'virus', 7: 'thyroid', 8: 'drop', 9: 'joint', 10: 'siren', 11: 'steth'}


def ico(name, cls=''):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true">{ICO.get(name, ICO["steth"])}</svg>')


CHHD = {1: ('#3a0508', '#8e1b1b'), 2: ('#012949', '#0b5a72'), 3: ('#03301b', '#0e5f30'), 4: ('#0b1e2e', '#173d5a'), 5: ('#04265a', '#0b4ea0'),
        6: ('#5a1800', '#b84a00'), 7: ('#36063f', '#64168a'), 8: ('#4a0120', '#8f0a3e'), 9: ('#18293d', '#2c4560'), 10: ('#1f2a33', '#3b4b58'),
        11: ('#141c5e', '#2f3d9c')}   # header and band shades of each chapter (owner's mock-ups, 9 Dec 2026)


def chapter_open(book, ch, pno, part_no, part, tops):
    """Chapter opening page in the owner's mock-ups (Medicine, 9 Dec 2026: "be creative and make like these cover pages … use the perfect
    design made by ChatGPT even the cardiology one, and the new chapter colours"): a header in the chapter's own dark shade with the emblem and
    the book title, the chapter's glowing organ picture (content/img/chart_<no>.jpg, cut from his mock-ups; Cardiology from his heart emblem) or a
    glowing line drawing, gold waves, the part pill, the chapter band, "In this chapter" with a line icon, title, description and page for every
    topic, and a series band in the chapter shade."""
    n = ch['no']; h1, h2 = CHHD.get(n, ('#021c33', '#0a4f7a'))
    art = CONTENT / 'img' / f'chart_{n}.jpg'
    if art.exists():
        hero = f'<img class="c2art" src="img/chart_{n}.jpg" alt="">'
    else:
        hero = (f'<svg class="c2hero" viewBox="0 0 340 230" aria-hidden="true"><defs><filter id="c2g{n}" x="-30%" y="-30%" width="160%" height="160%">'
                f'<feGaussianBlur stdDeviation="3.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
                f'<pattern id="c2p{n}" width="17" height="17" patternUnits="userSpaceOnUse"><path d="M17 0H0V17" fill="none" stroke="#fff" stroke-opacity=".10"/></pattern></defs>'
                f'<rect x="0" y="0" width="340" height="230" fill="url(#c2p{n})"/>'
                f'<path d="M0 132h70l12-26 16 58 18-92 16 76 10-16h30M198 132h30l10-22 14 44 14-58 12 36h62" class="ecg" fill="none" stroke-width="2.4" filter="url(#c2g{n})"/>'
                f'<g transform="translate(108 30) scale(5.3)" fill="none" stroke="#fff" stroke-width=".55" stroke-linecap="round" stroke-linejoin="round" filter="url(#c2g{n})">{ICO[CHICO.get(n, "steth")]}</g></svg>')
    rows = ''.join(f'<div class="cvr" data-p="{t["p"]}"><i>{t["no"]}</i><s></s><u>{ico(TICO.get(t["id"], CHICO.get(n, "steth")), "c2i")}</u>'
                   f'<div><b>{t["title"]}</b><span>{t.get("sub", "")}</span></div><em>{t["p"]}</em></div>' for t in tops)
    intro = f'<p class="c2intro">{ch.get("intro", "")}</p>' if len(tops) <= 5 and ch.get('intro') else ''
    k = (' few' if len(tops) <= 5 else '') + (' long' if len(ch['title']) > 22 else '') + (' lots' if len(tops) > 9 else '')
    wave = 'M0 262C150 300 270 250 410 232 560 214 690 300 816 236'
    foot = 'M0 1062C170 1022 320 1078 470 1054 610 1032 720 1006 816 1030'
    return (f'<section class="page chcov cop{k} c{n}" id="p{pno}" data-id="p{pno}" style="--hd1:{h1};--hd2:{h2}">'
            f'<svg class="c2bg" viewBox="0 0 816 1152" preserveAspectRatio="none" aria-hidden="true">'
            f'<defs><linearGradient id="c2n{n}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--hd1)"/><stop offset="1" style="stop-color:var(--hd2)"/></linearGradient></defs>'
            f'<path d="M0 0H816V236C690 300 560 214 410 232 270 250 150 300 0 262Z" fill="url(#c2n{n})"/>'
            f'<path d="{foot}V1152H0Z" fill="url(#c2n{n})"/></svg>{hero}'
            f'<svg class="c2wv" viewBox="0 0 816 1152" preserveAspectRatio="none" aria-hidden="true">'
            f'<defs><linearGradient id="c2o{n}" x1="0" x2="1"><stop offset="0" stop-color="#b8892e"/><stop offset=".5" stop-color="#f3d27a"/><stop offset="1" stop-color="#b8892e"/></linearGradient></defs>'
            f'<path d="M0 262C150 300 270 250 410 232 560 214 690 300 816 236V300H0Z" fill="#f4f7f9" class="lip"/>'
            f'<path d="{wave}" fill="none" stroke="url(#c2o{n})" stroke-width="5"/>'
            f'<path class="acc" d="M0 244C130 276 250 236 380 222" fill="none" stroke-width="6"/>'
            f'<path d="{foot}" fill="none" stroke="url(#c2o{n})" stroke-width="4"/>'
            f'<path class="acc" d="M0 1046C140 1016 250 1050 360 1044" fill="none" stroke-width="5"/></svg>'
            f'<div class="c2brand"><img src="img/{"logo_ch%d.webp" % n if (CONTENT / "img" / ("logo_ch%d.webp" % n)).exists() else "logo3.webp"}" alt=""><i></i><div><b>{book["subject"].upper()}</b><span>Master Review</span></div></div>'
            f'<div class="c2body"><div class="c2part">Part {PARTS[part_no - 1]}: {part}</div>'
            f'<div class="c2band"><span class="c2no">Chapter {n}</span>{ico(CHICO.get(n, "steth"), "c2bi")}<i></i><h1 class="cvt">{ch["title"]}</h1></div>'
            f'{intro}<div class="c2in"><span>{ico("clip")}In this chapter</span></div><div class="c2list">{rows}</div></div>'
            f'<div class="c2foot">{book["subject"].upper()} MASTER REVIEW<i></i>{book["edition"].upper().replace(" · ", "<i></i>")}</div></section>\n')


def chapter_cover(book, ch, pno):
    """Opening page of a chapter (owner, Nov 2026): book title band, chapter number and title, picture
    (content/img/chcover_<no>.jpg), the chapter's topics with their pages, series band."""
    part_no = sum(1 for c in book['chapters'] if c.get('part') and c['no'] <= ch['no'])
    part = next(c['part'] for c in reversed(book['chapters']) if c.get('part') and c['no'] <= ch['no'])
    tops = [t for t in ch['topics'] if t.get('p')]
    rows = ''.join(f'<div class="cvr" data-p="{t["p"]}"><i>{t["no"]}</i><div><b>{t["title"]}</b><span>{t.get("sub", "")}</span></div><em>{t["p"]}</em></div>' for t in tops)
    many = ' many' if len(tops) > 5 else ''   # long chapters (OSCE): two-column topic list, shorter picture
    if not (CONTENT / 'img' / f'chcover_{ch["no"]}.jpg').exists():
        return chapter_open(book, ch, pno, part_no, part, tops)
    if not (CONTENT / 'img' / f'chcover_{ch["no"]}.jpg').exists():
        many = ' chop'   # typographic opening page: full topic list with descriptions
    return (f'<section class="page chcov{many} c{ch["no"]}" id="p{pno}" data-id="p{pno}">'
            f'<div class="cvtop"><div class="cvlogo"><span>Student Master Note Series</span></div>'
            f'<div class="cvbook"><b>{book["subject"].upper()}</b><span>Master Review</span></div>'
            f'<div class="cvtag">A concise revision guide for medical students · {book["edition"]}</div></div>'
            f'<div class="cvhead"><div class="cvno"><span>Part {PARTS[part_no - 1]} · {part}</span><b>Chapter {ch["no"]}</b></div>'
            f'<h1 class="cvt">{ch["title"]}</h1></div>'
            + (f'<img class="cvseal" src="img/logo3.webp" alt=""><div class="cvimg"><img src="img/chcover_{ch["no"]}.jpg" alt=""></div>'
               if (CONTENT / 'img' / f'chcover_{ch["no"]}.jpg').exists() else
               f'<img class="cvseal" src="img/logo3.webp" alt=""><div class="cvintro"><b>{ch["no"]:02d}</b><p>{ch.get("intro", "")}</p></div>') +
            f'<div class="cvin"><h3>In this chapter</h3>{rows}</div>'
            f'<div class="cvbot"><span>Medicine Master Review</span><i></i><span>{book["edition"]}</span></div></section>\n')


def toc_page_count(book):
    """How many Contents pages contents_pages() will make (Medicine, Dec 2026: the count follows the topics written, not a fixed 3)."""
    blocks = []
    for ch in book['chapters']:
        w = [t for t in ch['topics'] if (CONTENT / 'topics' / f"{t['id']}.html").exists()]
        if w:
            blocks.append(80 + 32 * (-(-len(w) // 3) - 1) + (26 if ch.get('part') else 0))
    blocks.append(56)
    lim = max(sum(blocks) // N_CONTENTS, max(blocks))
    while True:
        n, run = 1, 0
        for h in blocks:
            if run and run + h > lim:
                n += 1; run = 0
            run += h
        if n <= N_CONTENTS or lim >= 960:
            return n
        lim += 10


def contents_pages(book, rr_page):
    """Contents (owner, Nov 2026: like the Obstetrics book): one colour band per chapter (chapter no., title, topic count and
    page range, a faded picture), its topics as small boxes three to a row; parts as slim labels; Rapid review at the end."""
    chs = [(ch, [t for t in ch['topics'] if t.get('p')]) for ch in book['chapters']]
    chs = [(ch, w) for ch, w in chs if w]
    n_topics = sum(len(w) for _, w in chs)
    blocks = []  # (estimated height, html)
    roman = iter('I II III IV V VI'.split())
    for i, (ch, w) in enumerate(chs):
        nxt = chs[i + 1][0].get('_cover', chs[i + 1][1][0]['p']) if i + 1 < len(chs) else rr_page
        last, start = nxt - 1, ch.get('_cover', w[0]['p'])
        part = (f'<div class="tpart"><span>Part {next(roman)}</span>{ch["part"]}</div>' if ch.get('part') else '')
        img = CH_IMG.get(ch['no'])
        bg = f'<i class="tbi" style="background-image:url(img/{img}.jpg)"></i>' if img and (CONTENT / 'img' / f'{img}.jpg').exists() else ''
        cells = ''.join(f'<div class="tc" data-p="{t["p"]}"><i>{t["no"]}</i><span>{t["title"]}</span><em>{t["p"]}</em></div>' for t in w)
        html_ = (f'<div class="tgrp">{part}<div class="tch c{ch["no"]}"><div class="tbh" data-p="{start}">{bg}<small>Chapter {ch["no"]}</small>'
                 f'<b>{ch["title"]}</b><span class="tpg">{len(w)} topic{"s" * (len(w) > 1)} · p {start}–{last}</span></div>'
                 f'<div class="tcg">{cells}</div></div></div>')
        blocks.append((80 + 32 * (-(-len(w) // 3) - 1) + (26 if part else 0), html_))
    rr = (f'<div class="trr"><div class="tc" data-p="{rr_page}"><i>RR</i><span>Rapid review · a summary of every topic: '
          f'key facts, numbers, clinical scenarios and common mistakes, chapter by chapter</span><em>{rr_page}</em></div></div>')
    blocks.append((56, rr))
    total = sum(h for h, _ in blocks)  # share the chapters evenly over N_CONTENTS pages (each ≤ 960 px estimated)
    lim = max(total // N_CONTENTS, max(h for h, _ in blocks))
    while True:
        halves, run = [[]], 0
        for h, b in blocks:
            if halves[-1] and run + h > lim:
                halves.append([]); run = 0
            halves[-1].append((h, b)); run += h
        if len(halves) <= N_CONTENTS or lim >= 960:
            break
        lim += 10
    out = []
    for n, part in enumerate(halves):
        sub = (f'{len(chs)} chapters · {n_topics} topics · tap any topic' if n == 0 else 'continued · tap any topic')
        out.append(f'<section class="page tocp" id="pc{n}" data-id="contents-{n + 1}">'
                   f'<div class="toc-h"><div><b>Contents</b><span>{sub}</span></div></div>'
                   f'<div class="toc tcv">{"".join(h for _, h in part)}</div>{footer(book)}</section>\n')
    return out


def abbr_pages(book, pages=3):
    """Abbreviations (content/abbreviations.txt: 'ABBR | meaning'), alphabetical, two columns per page."""
    f = CONTENT / 'abbreviations.txt'
    if not f.exists():
        return []
    rows = [l.split('|', 1) for l in f.read_text().splitlines() if '|' in l]
    rows.sort(key=lambda r: re.sub(r'[^A-Z0-9]', '', r[0].upper()))
    per_page = -(-len(rows) // pages)  # filled evenly
    chunks = [rows[i:i + per_page] for i in range(0, len(rows), per_page)]
    out = []
    for n, chunk in enumerate(chunks):
        items = ''.join(f'<div class="ab1"><b>{html.escape(a.strip())}</b><span>{html.escape(b.strip())}</span></div>' for a, b in chunk)
        out.append(f'<section class="page abbr" id="pa{n}" data-id="abbr-{n + 1}">'
                   f'<div class="toc-h"><div><b>Abbreviations</b><span>{book["edition"]} · page {n + 1} of {len(chunks)}</span></div></div>'
                   f'<div class="abl">{items}</div>{footer(book)}</section>\n')
    return out


def terms():
    """Hover / tap definitions: abbreviations (case-sensitive) and the glossary of medical words."""
    def rows(name):
        f = CONTENT / name
        if not f.exists():
            return []
        out = []
        for l in f.read_text().splitlines():
            if '|' not in l or l.startswith('#'):
                continue
            k, d = (x.strip() for x in l.split('|', 1))
            forms = [x.strip() for x in re.sub(r'\s*\(.*?\)', '', k).split('/') if len(x.strip()) > 1]
            out.append([forms, k, d])
        return out
    return {'ab': rows('abbreviations.txt'), 'gl': rows('glossary.txt')}


def page_keys(meta_pages):
    """Stable key of each page: '<topic>:<n>' (n = page of the topic) or 'ex<ch>:<n>' for an Exam corner; same rule as app.js PKEY."""
    n, keys = {}, []
    for p in meta_pages:
        g = f'ex{p["ch"]}' if p.get('ex') else p.get('topic')
        if g:
            n[g] = n.get(g, 0) + 1
            keys.append(f'{g}:{n[g]}')
        else:
            keys.append(p['id'])
    return keys


def audio_meta(meta_pages, topics_meta, book):
    """Audio lectures: content/audio/<topic>-<n>.mp3 = the author explaining page n of that topic (tools/audio.py makes them).
    Durations and sizes come from content/audio/index.json (written by tools/audio.py) so the build needs no ffprobe."""
    ad = CONTENT / 'audio'
    if not ad.exists():
        return []
    idx = json.loads((ad / 'index.json').read_text()) if (ad / 'index.json').exists() else {}
    keys = page_keys(meta_pages)
    at = {k: i for i, k in enumerate(keys)}
    titles = {t['id']: t for t in topics_meta}
    groups = {}
    for f in sorted(ad.glob('*.mp3')):
        m = re.match(r'(.+)-(\d+)$', f.stem)
        if not m or f'{m[1]}:{m[2]}' not in at or f.name not in idx:
            print(f'  audio {f.name}: no such page or not in index.json, skipped')
            continue
        i = at[f'{m[1]}:{m[2]}']
        groups.setdefault(m[1], []).append([i, f'audio/{f.name}', round(idx[f.name]['sec'], 1), idx[f.name]['bytes']])
    out = []
    for g, parts in groups.items():
        parts.sort()
        p0 = meta_pages[parts[0][0]]
        if g.startswith('ex'):
            ch = next(c for c in book['chapters'] if c['no'] == p0['ch'])
            title, no = f'Rapid Review · {text(ch["title"])}', f'{ch["no"]}'
        else:
            title, no = titles[g]['title'], titles[g]['no']
        out.append({'g': g, 'title': title, 'no': no, 'ch': p0['ch'], 'n': sum(1 for k in keys if k.startswith(g + ':')), 'parts': parts})
    out.sort(key=lambda x: x['parts'][0][0])
    return out


def rr_items(topic_html):
    """Formula strips and clue-switch rows of one topic, as (clue, answer) pairs."""
    pairs = []
    for eq in re.findall(r'<div class="eq">(.*?)</div>', topic_html, re.S):
        clues = [text(c) for c in re.findall(r'<span class="c">(.*?)</span>', eq, re.S)]
        ans = re.search(r'<span class="ans">(.*?)</span>', eq, re.S)
        if clues and ans:
            pairs.append((' + '.join(clues), text(ans.group(1))))
    for clue, ans in re.findall(r'<div class="r"><span>(.*?)</span><span class="to">(.*?)</span></div>', topic_html, re.S):
        pairs.append((text(clue), text(ans)))
    return pairs


def rr_pages(book, groups, first_pno):
    """Rapid review: every clue -> answer, grouped by topic, two columns per page."""
    cols, cur, used = [], [], 0
    for (t, ch), pairs in groups:
        for j, (clue, ans) in enumerate(pairs):
            units = 1 + (len(clue) + len(ans) > 48) + (len(clue) + len(ans) > 96)
            head = j == 0 or used == 0
            need = units + (2 if head else 0)
            if used + need > RR_COL_UNITS and cur:
                cols.append(cur)
                cur, used, head = [], 0, True
                need = units + 2
            if head:
                cur.append(f'<h2 class="s" style="color:{ch["color"]}">{t["no"]} · {t["title"]}</h2>')
            cur.append(f'<div class="frow"><span>{html.escape(clue)}</span><span class="ans">{html.escape(ans)}</span></div>')
            used += need
    if cur:
        cols.append(cur)
    cols = cols or [['<p class="small">Rapid-review rows appear here as topics are written.</p>']]
    pages = []
    for n in range(0, len(cols), 2):
        pno = first_pno + n // 2
        left, right = ''.join(cols[n]), ''.join(cols[n + 1]) if n + 1 < len(cols) else ''
        pages.append(f'<section class="page" id="p{pno}" data-id="rapid-review-{n // 2 + 1}">'
                     f'<div class="hdr{" left" if pno % 2 == 0 else ""}"><div class="chap">{ICON}Rapid review</div>'
                     f'<div class="topic">Every clue → answer</div><div class="pno">{pno}</div></div>'
                     f'<div class="body"><div class="grid wide"><div class="main">'
                     f'<div class="kicker"><span class="num">RR</span>Last-minute revision</div>'
                     f'<h1 class="t">Rapid Review</h1><p class="sub">Every clue → answer</p>'
                     f'<div class="rr"><div>{left}</div><div>{right}</div></div></div></div></div>{footer(book)}</section>\n')
    return pages


def video_meta(topics):
    """Explicit topic-video catalogue; an empty list means recordings are coming soon."""
    path = CONTENT / 'video' / 'index.json'
    if not path.exists():
        return []
    records = json.loads(path.read_text())
    if not isinstance(records, list):
        raise ValueError('content/video/index.json must be a list of topic videos')
    ids, seen, result = {t['id'] for t in topics}, set(), []
    for record in records:
        if not isinstance(record, dict) or record.get('topic') not in ids:
            raise ValueError('Every video must name an existing published topic')
        topic = record['topic']
        if topic in seen:
            raise ValueError(f'Duplicate topic video: {topic}')
        seen.add(topic)
        src = record.get('src', '')
        if not isinstance(src, str) or not src:
            raise ValueError(f'Video source missing: {topic}')
        if not src.startswith('https://'):
            local = Path(src)
            if not src.startswith('video/') or '..' in local.parts or not (CONTENT / local).is_file():
                raise ValueError(f'Video must use HTTPS or an existing content/video file: {topic}')
        item = {'topic': topic, 'src': src}
        for name in ('title', 'poster', 'publishedAt'):
            if record.get(name) is not None:
                if not isinstance(record[name], str):
                    raise ValueError(f'Video {name} must be text: {topic}')
                item[name] = record[name]
        if record.get('duration') is not None:
            if not isinstance(record['duration'], (int, float)) or record['duration'] < 0:
                raise ValueError(f'Video duration must be seconds: {topic}')
            item['duration'] = record['duration']
        result.append(item)
    return result


def en_css(css):
    """English app language (as in the Obstetrics build): every v2 rule that sets right-to-left direction, right alignment or a mirrored
    icon gets a left-to-right twin under html[data-lang="en"]."""
    out = []
    for sel, body in re.findall(r'([^{}@]+)\{([^{}]*)\}', css):
        d = []
        if 'direction:rtl' in body: d.append('direction:ltr')
        if 'text-align:right' in body: d.append('text-align:left')
        if 'transform:scaleX(-1)' in body: d.append('transform:none')
        if d and '%' not in sel:
            out.append(','.join('html[data-lang="en"] ' + x.strip() for x in sel.split(',') if x.strip()) + '{' + ';'.join(d) + '}')
    out.append('html[data-lang="en"] #app [lang="ar"]:not(.page):not(.page *),html[data-lang="en"] .sheet [lang="ar"],html[data-lang="en"] .v2wel [dir="rtl"]{direction:ltr}')
    out.append('html[data-lang="en"] .v2bk .v2ic{transform:scaleX(-1)}')
    return '\n/* English language: left-to-right twins (build.py en_css) */\n' + '\n'.join(out) + '\n'


def v2_layer(page, app_js, decks, qbank, meta, html_pages, access):
    """The new app (owner, 11 Nov 2026: "exactly like Obstetrics"): src/v2.css, v2.html and v2.js are the Obstetrics app code copied by
    tools/port_v2.py; src/v2.book.js (start), v2.book.post.js (end) and v2.book.css adapt it to this book. Laid over the old shell:
    header and side menu after <div class="app">, the new screens before the player, the bottom navigation after the old tabs, and the
    whole v2 closure (with search, tools, language) at the end of app.js's closure."""
    rd = lambda n: (SRC / n).read_text() if (SRC / n).exists() else ''
    v2html = rd('v2.html')
    top, rest = v2html.split('<!--TOP-->')[1].split('<!--VIEWS-->')
    views, nav = rest.split('<!--NAV-->')
    def ins(s, anchor, new, before=True):
        assert s.count(anchor) == 1, anchor
        return s.replace(anchor, new + anchor if before else anchor + new)
    css = rd('v2.css') + '\n' + rd('v2.book.css')
    page = ins(page, '{{CHAPTER_CSS}}', '\n' + css + en_css(css), False)
    page = ins(page, '<div class="app" id="app">', top, False)
    page = ins(page, '<div class="player" id="player" hidden>', views)
    j = page.index('</nav>', page.index('<nav class="tabs" id="tabs"')) + 6
    page = page[:j] + nav + page[j:]
    bkset = json.loads((ROOT / 'tools' / 'v2book.json').read_text())
    access.update({k: v for k, v in bkset.get('access', {}).items() if k != '_' and v != ''})   # shared subscription settings
    chimg = sorted(int(m.group(1)) for f in (CONTENT / 'img').glob('chart_*.jpg') for m in [re.match(r'chart_(\d+)\.jpg', f.name)] if m)
    free = set(access.get('free_topics') or [])
    order = [t['id'] for t in meta['topics']]
    tt = {t['id']: t['title'] for t in meta['topics']}
    timg = {}
    for p, h in zip(meta['pages'], html_pages):
        t = p.get('topic')
        if t and not p.get('ex') and t not in timg:
            m = re.search(r'<img[^>]+src="(img/[^"]+)"', h)
            if m: timg[t] = m.group(1)
    tot = {'cards': sum(len(d['cards']) for d in decks.values()), 'qs': len(qbank['qs'])}
    info = {'locked': {t: 1 for t in order if t not in free}, 'free_names': [tt[t] for t in order if t in free], 'order': order,
            'tot': tot, 'timg': timg, 'chimg': chimg, 'bk': bkset['bk']}
    cfg = {k: access.get(k) for k in ('price', 'trial_hours', 'whatsapp', 'whatsapp_local', 'bankak_account', 'bankak_name', 'contact_name')}
    cfg.update({'bankak': access.get('bankak_account'), 'contact': access.get('contact_name'), 'plans': access.get('plans') or bkset.get('plans', []),
                'url': access.get('supabase_url', ''), 'anon': access.get('supabase_anon', '')})
    page = ins(page, '<script type="application/json" id="meta">',
               '<script>window.BOOK_INFO=' + json.dumps(info, ensure_ascii=False) + ';window.BOOK_CFG=' + json.dumps(cfg, ensure_ascii=False) + '</script>\n')
    pal = bkset['pal']
    px = bkset['prefix']
    page, n = re.subn(r'<meta name="theme-color" content="[^"]*">', lambda m: '<meta name="theme-color" content="' + pal[3] + '"><script>(function(){try{var r=document.documentElement,p=localStorage.getItem("' + px + '-pal")||"' + pal[0] + '",m=localStorage.getItem("' + px + '-mode")||"day";r.setAttribute("data-pal",p);r.setAttribute("data-theme",m==="night"||(m==="auto"&&matchMedia("(prefers-color-scheme: dark)").matches)?"dark":"light")}catch(e){}})()</script>', page, count=1)
    assert n == 1
    v2 = rd('v2.js').rstrip()
    assert v2.startswith('/*') and v2.endswith('})();')
    k = v2.index('(function(){') + len('(function(){')
    v2 = v2[:k] + '\n' + rd('v2.book.js') + v2[k:-5] + '\n' + rd('v2.search.js') + '\n' + rd('v2.tools.js') + '\n' + rd('v2.lang.js') + '\n' + rd('v2.book.post.js') + '\n})();'
    s = app_js.rstrip()
    assert s.endswith('})();')
    return page, s[:-5] + '\n' + v2 + '\n})();\n'


def build():
    book = json.loads((CONTENT / 'book.json').read_text())
    book['chapters'] = [c for c in book['chapters'] if c.get('edition', 1) == 1]  # specialties wait for edition 2
    css = (SRC / 'app.css').read_text()
    chapter_css_all = ''.join(chapter_css(ch['no'], ch['color']) for ch in book['chapters'])

    # Read written topics → a stream of atoms per chapter (titles, boxes, raw blocks).
    written, chapters = [], []
    XR_TITLES = {t['no']: t['title'] for ch in book['chapters'] if not ch.get('edition') for t in ch['topics']
                 if isinstance(t, dict) and (CONTENT / 'topics' / f'{t["id"]}.html').exists()}
    skip = {int(n) for n in os.environ.get('SRR_SKIP_CH', '').split(',') if n}  # chapters still being written
    for ch in book['chapters']:
        for t in ch['topics']:
            f = CONTENT / 'topics' / f'{t["id"]}.html'
            if not f.exists() or ch['no'] in skip:
                continue
            src = f.read_text()
            if t.get('nb'):   # new book design: sections numbered 01, 02 … through the topic
                k = [0]
                def _n(m):
                    k[0] += 1
                    return f'<span class="nbn">{k[0]:02d}</span>'
                src = re.sub(r'<span class="nbn"></span>', _n, src)
                # the heading text in one box, so the gap of the flex heading falls only after the number (an abbreviation inside
                # the title used to stand apart with spaces: "Surgical site infection ( SSI )")
                src = re.sub(r'(<span class="nbn">\d+</span>)(.*?)</div>', r'\1<span class="nbht">\2</span></div>', src)
                src = nb_colw(nb_tidy(src))
                SVGFS = json.loads((CONTENT / 'svgfs.json').read_text()) if (CONTENT / 'svgfs.json').exists() else {}
                kk = [0]
                def _sv(mm, tid=t['id']):
                    key = f'{tid}:{kk[0]}'; kk[0] += 1
                    f = SVGFS.get(key, 1)
                    body = mm.group(0)
                    if f != 1:
                        body = re.sub(r'font-size="([\d.]+)"', lambda q: f'font-size="{round(float(q.group(1)) * f, 2)}"', body)
                        body = re.sub(r'font-size:\s*([\d.]+)px', lambda q: f'font-size:{round(float(q.group(1)) * f, 2)}px', body)
                    return body.replace('<svg ', f'<svg data-sv="{key}" ', 1)
                src = re.sub(r'<svg\b.*?</svg>', _sv, src, flags=re.S)
                src = re.sub(r'(<page [^>]*>)(.*?)(</page>)', lambda m: m.group(1) + nb_split(m.group(2)) + m.group(3), src, flags=re.S)
                # callouts take the layout their content needs (owner, 13 Nov 2026: a long list of exam traps beside a tall, empty label
                # column with tiny text looked ugly): a short note keeps its label at the side; a list or a long note gets the label as a
                # title band across the top and the full width for the text
                src = re.sub(r'<div class="nbx (\w+)"><span>(.*?)</span><div>(.*?)</div></div>',
                             lambda m: (f'<div class="nbx {m.group(1)} nbxw"><span>{m.group(2)}</span><div>{m.group(3)}</div></div>'
                                        if True else m.group(0)), src, flags=re.S)   # owner, 13 Nov 2026: every callout has its title as a band on top (side labels with a sign looked misplaced)
                # callouts that stand together take the same (stacked) style
                for _ in range(3):
                    src = re.sub(r'<div class="nbx (\w+)">(<span>(?:(?!</span>).)*</span><div>(?:(?!</div>).)*</div></div>\s*<div class="nbx \w+ nbxw">)', r'<div class="nbx \1 nbxw">\2', src, flags=re.S)
                    src = re.sub(r'(<div class="nbx \w+ nbxw"><span>(?:(?!</span>).)*</span><div>(?:(?!</div>).)*</div></div>\s*)<div class="nbx (\w+)">', r'\1<div class="nbx \2 nbxw">', src, flags=re.S)
                # each callout label carries a small sign of its kind (owner, 13 Nov 2026: the round discs looked bad; "write Mnemonic,
                # not Memory aid, with a symbol such as 💡")
                NBI = {'common mistake': '⚠️', 'common mistakes': '⚠️', 'pitfall': '⚠️', 'pitfalls': '⚠️', 'key points': '🔑', 'next step in management': '👉', 'exam point': '🎯', 'exam trap': '⚠️', 'exam traps': '⚠️', 'clinical caution': '🚩', 'key point': '🔑',
                       'best next step': '👉', 'mnemonic': '💡', 'distinguishing features': '🔍', 'end-points of resuscitation': '✅', 'local practice': '🏥', 'local guideline': '🏥', 'sudanese practice': '🏥'}
                src = re.sub(r'(<div class="nbx \w+(?: nbxw)?"><span>)(.*?)(</span>)',
                             lambda m: m.group(1) + f'<i class="nbi">{NBI.get(text(m.group(2)).strip().lower(), "📌")}</i>' + m.group(2) + m.group(3), src)
            src = re.sub(r'(<div class="mnl">.*?</div>)', lambda m: re.sub(r'<span><i>(.*?)</i>(.*?)</span>', r'<span><i>\1</i><span class="mw">\2</span></span>', m.group(1)), src, flags=re.S)  # tile text in one box, so definition marks do not split it
            src = xrname(src, XR_TITLES, t['no'])
            pages = re.findall(r'<page sub="(.*?)"( layout="mosaic")?>(.*?)</page>', src, re.S)
            atoms, ex = [], {'formula': [], 'numbers': [], 'clues': [], 'try': []}
            for sub, hand, body in pages:
                main, _, side = body.partition('<aside>')
                exam_parts(side, ex)
                got = [('row' if r.startswith('<div class="m') else 'raw', r, True) for r in top_blocks(main)] if hand else auto_mosaic(main.strip())
                atoms += [(k, h, w, sub) for k, h, w in got]
            if t['id'] == 'drugs' and (CONTENT / 'drugs.json').exists():
                atoms = drug_atoms(pages[0][0])
            if ex['numbers']:
                nr, half = ex['numbers'], -(-len(ex['numbers']) // 2)
                tables = ''.join(f'<table class="numt">{"".join(nr[i:i + half])}</table>' for i in (0, half) if nr[i:i + half])
                atoms.append(('box', f'<div class="mb nums"><div class="mh">Key numbers</div><div class="mc"><div class="ng">{tables}</div></div></div>', len(nr) > 6, pages[-1][0]))
            t['_exam'] = ex
            written.append((ch, t, src))
            if not chapters or chapters[-1][0] is not ch:
                chapters.append((ch, []))
            ttl = (f'<h1 class="mzt nbt"><span class="no">{t["no"]}</span>'
                   f'<span class="tt">{t["title"]}</span></h1>') if t.get('nb') else f'<h1 class="mzt"><span class="no">{t["no"]}</span>{t["title"]}</h1>'
            chapters[-1][1].append(('title', ttl, True, pages[0][0], t))
            chapters[-1][1].extend((k, h, w, sb, t) for k, h, w, sb in atoms)
    # owner (Nov 2026): no Exam corner after each chapter; every chapter's exam material is gathered in the
    # Rapid Review section at the end of the book, chapter by chapter, one block per topic
    # owner (Nov 2026, as in the Obstetrics and Pediatrics books): one Rapid Review in two columns that runs on from chapter to
    # chapter; each chapter opens with a band in its colour with its cover picture, each topic is one card
    rs, rr_ch = [], None
    for ch, stream in chapters:
        tps = [a[4] for a in stream if a[0] == 'title']
        exam = [(x, t) for t in tps for x in chapter_exam(t, ch['no'])]
        if not exam:
            continue
        if not rs:
            rr_ch = ch
            rs.append(('title', '<h1 class="mzt rrh"><img class="rrlogo" src="img/logo3.webp" alt="">Rapid Review<small>Summary of every topic, chapter by chapter</small></h1>', True, 'Rapid Review', tps[0]))
        cv = f'<img src="img/chcover_{ch["no"]}.jpg" alt="">' if (CONTENT / 'img' / f'chcover_{ch["no"]}.jpg').exists() else ''
        rs.append(('rvb', f'<div class="rrb c{ch["no"]}">{cv}<div class="rcn"><small>Chapter</small>{ch["no"]}</div><div class="rct">{ch["title"]}</div></div>', False, 'Rapid Review', tps[0]))
        rs.extend(('rvt', r, w, 'Rapid Review', t) for (r, w), t in exam)
    T2CH = {t['id']: c for c, stream in chapters for a in stream if a[0] == 'title' for t in [a[4]]}
    chapters = [(ch, stream, f'ch{ch["no"]}') for ch, stream in chapters] + ([(rr_ch, rs, 'rr')] if rs else [])

    def compose(stream, rows):
        """HTML of one page from its rows of atom indexes; boxes are renumbered per topic in reading order."""
        out = []
        for row in rows:
            items = [stream[i] for i in row]
            if len(items) == 1 and items[0][0] in ('title', 'raw', 'row', 'gtitle'):
                out.append(items[0][1])
            else:
                out.append(f'<div class="mrow{" c1" if len(items) == 1 else ""}">{"".join(x[1] for x in items)}</div>')
        return '\n'.join(out)

    def compose_rr(stream, cols):
        """Rapid Review page: the banner across the top, then two columns; a piece of the same topic as the one above it
        joins on under it (no gap, no title)."""
        out = [stream[i][1] for i in cols[0]]
        cs = []
        for col in cols[1:]:
            items, prev = [], None
            for i in col:
                k, h, w, sb, t = stream[i]
                if k == 'rvt' and prev is not None and stream[prev][0] == 'rvt' and stream[prev][4]['id'] == t['id']:
                    h = h.replace(' rvkc"', ' rvkc rvj"', 1)
                items.append(h); prev = i
            cs.append(f'<div class="rrcol">{"".join(items)}</div>')
        return ''.join(out) + f'<div class="rrcols">{"".join(cs)}</div>'

    n_contents = toc_page_count(book)
    refs = (CONTENT / 'references.html').read_text() if (CONTENT / 'references.html').exists() else ''  # owner, Nov 2026
    refs2 = (CONTENT / 'references-2.html').read_text() if (CONTENT / 'references-2.html').exists() else ''  # owner, 16 Nov 2026: two pages
    howto = [(CONTENT / f'howto-{k}.html').read_text() for k in ('app', 'tools') if (CONTENT / f'howto-{k}.html').exists()]
    authors = (CONTENT / 'authors.html').read_text() if (CONTENT / 'authors.html').exists() else ''
    about = (CONTENT / 'about.html').read_text() if (CONTENT / 'about.html').exists() else ''
    reviewers = (CONTENT / 'reviewers.html').read_text() if (CONTENT / 'reviewers.html').exists() else ''  # owner, Nov 2026
    n_abbr = 0   # abbreviations are shown by tapping them on the page (meta 'abbr'), no list pages
    pno = 1 + bool(authors) + bool(about) + bool(reviewers) + len(howto) + bool(refs) + bool(refs2) + n_contents + n_abbr + 1
    paged = []
    rr_first = None
    for ch, stream, key in chapters:
        if key.startswith('rr') and rr_first is None:
            rr_first = pno
            if (CONTENT / 'img' / 'rrcover.jpg').exists():  # owner (Nov 2026): a cover page opens the Rapid Review
                paged.append(('rrcover', ch, pno))
                pno += 1
        if key.startswith('ch') and ch.get('poster') and (CONTENT / 'img' / ch['poster']).exists():  # owner (Nov 2026): a full poster opens the chapter
            ch['_cover'] = pno
            paged.append(('poster', ch, pno))
            pno += 1
        elif key.startswith('ch') and ((CONTENT / 'img' / f'chcover_{ch["no"]}.jpg').exists() or ch.get('intro')):  # owner (Nov 2026): chapter opening cover; Medicine (Dec 2026): a typographic opening page when there is no picture
            ch['_cover'] = pno
            paged.append(('cover', ch, pno))
            pno += 1
        plan = LAYOUT.get(key)
        if MEASURE or not plan or plan.get('n') != len(stream):
            plan = {'pages': [[[i] for i in range(len(stream))]]}
        numbering = {}
        for rows in plan['pages']:
            first = stream[rows[0][0]]
            head = ''  # owner (Nov 2026): no repeated topic title on continuation pages; the running head names the topic
            for row in rows:
                for i in row:
                    k, h, w, sb, t = stream[i]
                    if k == 'title' and 'p' not in t and sb != 'Rapid Review':
                        t['p'] = pno
                    if k in ('raw', 'row'):
                        numbering[t['id']] = numbering.get(t['id'], 0) + len(re.findall(r'<div class="mh">\d+\.', h))
                    if '<div class="mh"># ' in h:
                        numbering[t['id']] = numbering.get(t['id'], 0) + 1
                        stream[i] = (k, h.replace('<div class="mh"># ', f'<div class="mh">{numbering[t["id"]]}. ', 1), w, sb, t)
            sub = next((stream[i][3] for row in rows for i in row if stream[i][0] != 'title'), first[3])
            cols = (plan.get('cols') or [None] * len(plan['pages']))[len([x for x in paged if x[0] not in ('cover', 'rrcover', 'poster') and x[5] == key])]
            body = head + (compose_rr(stream, cols) if cols and not MEASURE else compose(stream, rows))
            if not MEASURE and first[4].get('nb'):   # pieces of one section that landed on the same page join again (one table, one header)
                body = re.sub(r'</table></div>\s*<div class="mnb nbc nbj nbtc"><table[^>]*><!--cg-->.*?<!--/cg--><!--th:.*?-->', '', body, flags=re.S)
                body = re.sub(r'<!--cg-->(.*?)<!--/cg--><!--th:(.*?)-->', r'\1\2', body, flags=re.S)
                body = body.replace('<div class="mnb nbc nbj nbtc">', '<div class="mnb nbc nbj">').replace('<div class="mnb nbc nbj nbxc">', '<div class="mnb nbc nbj">')
                body = re.sub(r'</ul>\s*</div>\s*<div class="mnb nbc nbj"><ul class="nbl(?: c2)?"><!--lc-->', '', body)
                body = body.replace('<!--lc-->', '')
                body = re.sub(r'</div>\s*<div class="mnb nbc nbj">', '<!--j-->', body)
                body = body.replace('<!--j-->', '')
            if MEASURE:
                body = ''.join(f'<div class="ms" data-a="{i}" data-k="{a[0]}" data-w="{int(a[2])}" data-t="{a[4]["id"]}">'
                               f'<div class="msf">{compose(stream, [[i]])}</div>'
                               f'<div class="msh"><div class="mrow">{a[1]}<div></div></div></div>'
                               + ''.join(f'<div class="mtk" data-tk="{tk}"><div class="mb"><div class="mc">{MTK[tk]}</div></div></div>'
                                         for tk in dict.fromkeys(re.findall(r'data-tk="(\w+)"', a[1])) if tk in MTK) + '</div>'
                               for i, a in enumerate(stream))
            fills = plan.get('fills') or []
            k_ = len(paged_keys := [x for x in paged if x[0] not in ('cover', 'rrcover', 'poster') and x[5] == key])
            vj = min(30, int(max(0, fills[k_] - 40) * .85 / max(1, len(rows) - 1))) if k_ < len(fills) and not MEASURE and not first[4].get("nb") else 0
            rqx = 0
            if key == 'rr' and k_ < len(fills) and not MEASURE and 'class="mb rv rq' in body:
                # owner (Nov 2026, as in Pediatrics): whole recap cards; the page's spare height goes between the cards
                # and then into roomier cards (more padding in every row), never an empty block at the bottom
                spare = max(0, fills[k_] + 40)
                vj = min(36, int(spare * .3 / max(1, len(rows) - 1))) if len(rows) > 1 else 0
                left = spare - vj * max(0, len(rows) - 1)
                slots = sum(2 + len(re.findall(r'class="rqg', c)) + len(re.findall(r'class="rqt"', c))
                            for c in re.findall(r'class="mb rv rq.*?(?=class="mb rv rq|$)', body, re.S))
                rqx = min(20, round(left / max(1, 2 * slots), 1))
            if '<div class="dk ' in body and k_ < len(fills) and fills[k_] and not MEASURE:
                # drug pages (owner, 7 Nov 2026): spare height between the cards, then into roomier cards
                spare = fills[k_] + 30
                vj = min(30, int(spare * .3 / max(1, len(rows) - 1)))
                left = spare - vj * max(0, len(rows) - 1)
                rqx = min(14, round(left / max(1, 2 * (body.count('class="dkf') / 2 + body.count('class="dkh'))), 1))
            if vj > 1 or rqx > 0:  # spread the page's spare height evenly between its rows (no empty block at the bottom)
                body = f'<div class="vj" style="--vj:{vj}px;--rqx:{rqx}px"></div>' + body
            pch = T2CH.get(next((stream[i][4]['id'] for row in rows for i in row if stream[i][0] != 'title'), ''), ch) if key == 'rr' else ch
            paged.append((pch, first[4], sub, body, pno, key, {stream[i][4]['id'] for row in rows for i in row if stream[i][3] != 'Rapid Review'}))
            pno += 1
    rr_first = rr_first or pno

    meta_pages = [{'id': 'cover', 'label': 'Cover'}]
    meta_pages += [{'id': f'contents-{i + 1}', 'label': 'Contents'} for i in range(n_contents)]
    html_pages = [f'<section class="page" id="p1" data-id="cover"><div class="covbg" style="background-image:url(img/cover_med.jpg)"></div>'
                  f'<img class="covimg" src="img/cover_med.jpg" alt="{book["subject"]} Master Review, {book["edition"]}, cover"></section>\n']
    if authors:
        meta_pages.insert(1, {'id': 'authors', 'label': 'About the authors'})
        html_pages.append(f'<section class="page ab" id="p2" data-id="authors">{authors}{footer(book)}</section>\n')
    if about:
        meta_pages.insert(1 + bool(authors), {'id': 'about', 'label': 'About this edition'})
        html_pages.append(f'<section class="page fmp" id="pab" data-id="about">{about}{footer(book)}</section>\n')
    if reviewers:
        meta_pages.insert(1 + bool(authors) + bool(about), {'id': 'reviewers', 'label': 'Reviewers'})
        html_pages.append(f'<section class="page fmp rvw" id="prv" data-id="reviewers">{reviewers}{footer(book)}</section>\n')
    for k, h in enumerate(howto):  # owner (Nov 2026): Arabic how-to pages (the app; study tools) before the contents
        meta_pages.insert(1 + bool(authors) + bool(about) + bool(reviewers) + k, {'id': f'howto-{k + 1}', 'label': 'How to use the book'})
        html_pages.append(f'<section class="page howto" id="ph{k}" data-id="howto-{k + 1}">{h}{footer(book)}</section>\n')
    if refs:  # after the how-to pages, before the contents (as in the Obstetrics book)
        meta_pages.insert(1 + bool(authors) + bool(about) + bool(reviewers) + len(howto), {'id': 'references', 'label': 'References'})
        html_pages.append(f'<section class="page refp" id="prf" data-id="references">{refs}{footer(book)}</section>\n')
    if refs2:
        meta_pages.insert(1 + bool(authors) + bool(about) + bool(reviewers) + len(howto) + 1, {'id': 'references-2', 'label': 'References'})
        html_pages.append(f'<section class="page refp" id="prf2" data-id="references-2">{refs2}{footer(book)}</section>\n')
    html_pages += contents_pages(book, rr_first)
    topic_pages = {}
    # where each Rapid Review card starts (owner, 15 Nov 2026: "the contents bar should have the Rapid Review's sub-chapters to move fast")
    rr_topics = [[m, it[4]] for it in paged if len(it) > 5 and it[5] == 'rr' for m in re.findall(r'<div class="rqh"><span class="rvn">([\d.]+)</span>', it[3])]
    TLAST = {}
    for item in paged:
        if item[0] == 'rrcover':
            _, ch, n = item
            html_pages.append(f'<section class="page rrcov" id="p{n}" data-id="p{n}" style="overflow:hidden"><div class="covbg" style="background-image:url(img/rrcover.jpg)"></div>'
                              f'<img class="covimg" src="img/rrcover.jpg" alt="Rapid Review"></section>\n')
            meta_pages.append({'id': f'p{n}', 'label': 'Rapid Review', 'ch': ch['no'], 'chcover': 1})
            continue
        if item[0] == 'poster':
            _, ch, n = item
            html_pages.append(f'<section class="page rrcov" id="p{n}" data-id="p{n}" style="overflow:hidden"><div class="covbg" style="background-image:url(img/{ch["poster"]})"></div>'
                              f'<img class="covimg" src="img/{ch["poster"]}" alt="{text(ch["title"])}"></section>\n')
            meta_pages.append({'id': f'p{n}', 'label': f'Chapter {ch["no"]} · {text(ch["title"])}', 'ch': ch['no'], 'chcover': 1})
            continue
        if item[0] == 'cover':
            _, ch, n = item
            html_pages.append(chapter_cover(book, ch, n))
            meta_pages.append({'id': f'p{n}', 'label': f'Chapter {ch["no"]} · {text(ch["title"])}', 'ch': ch['no'], 'chcover': 1})
            continue
        ch, t0, sub, body, n, key, tids = item
        pid = f'p{n}'
        html_pages.append(mosaic_page(book, ch, sub, body, n, pid, key, t0))
        if sub != 'Rapid Review':
            TLAST[t0['id']] = len(html_pages) - 1   # last page of each topic (class tend: only that page may end short)
        meta_pages.append({'id': pid, 'label': f'{t0["no"]} · {text(sub)}', 'topic': t0['id'], 'ch': ch['no'], **({'ex': 1} if sub == 'Rapid Review' else {})})
        for tid in tids:
            topic_pages.setdefault(tid, []).append(pid)
    topics_meta, rr_groups = [], []
    for ch, t, src in written:
        topics_meta.append({'id': t['id'], 'no': t['no'], 'title': text(t['title']), 'sub': text(t.get('sub', '')),
                            'ch': ch['no'], 'p': t.get('p', 0), 'pages': topic_pages.get(t['id'], [])})
        rr_groups.append(((t, ch), rr_items(src)))
    rr = []  # owner (Nov 2026): the Rapid Review section is built per chapter above (exam material moved there)
    html_pages += rr
    meta_pages += [{'id': f'rapid-review-{i + 1}', 'label': 'Rapid review'} for i in range(len(rr))]

    decks = {}
    for ch, t, src in written:
        f = CONTENT / 'decks' / f'{t["id"]}.json'
        if f.exists():
            decks[t['id']] = {'short': t.get('short', text(t['title'])), 'cards': json.loads(f.read_text())}

    # Question bank: content/qbank/<topic>.json → [[topic, stem, options, answer, explanation, page, source]]
    page_text = [re.sub(r'\s+([,;:.)])', r'\1', re.sub(r'\(\s+', '(', re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))))).lower() for h in html_pages]
    pidx = {p['id']: i for i, p in enumerate(meta_pages)}
    qbank = {'topics': [], 'qs': [], 'parts': []}
    for c in book['chapters']:   # question bank screen groups the chapters by part
        if c.get('part') or not qbank['parts']:
            qbank['parts'].append([c.get('part') or '', []])
        qbank['parts'][-1][1].append(c['no'])
    for ch, t, src in written:
        f = CONTENT / 'qbank' / f'{t["id"]}.json'
        if not f.exists():
            continue
        pages = [pidx[x] for x in topic_pages.get(t['id'], []) if x in pidx]
        qbank['topics'].append({'id': t['id'], 'no': t['no'], 'ch': ch['no'], 'short': t.get('short', text(t['title']))})
        for q in json.loads(f.read_text()):
            assert len(q['o']) == 5 and 0 <= q['a'] < 5, (t['id'], q['q'][:60])
            k = re.sub(r'\s+([,;:.)])', r'\1', re.sub(r'\s+', ' ', q.get('k', ''))).lower().strip()
            hit = next((i for i in pages if k and k in page_text[i]), None)
            if hit is None:  # Formula / Clue switch / Numbers moved to the Exam corner or Key numbers
                hit = next((i for i in range(len(page_text)) if k and k in page_text[i]), None)
            if hit is None:
                print(f'  qbank {t["id"]}: link text not found: {q.get("k")!r}')
                hit = pages[0] if pages else 0
            qbank['qs'].append([t['id'], q['q'], q['o'], q['a'], q['e'], hit + 1, q.get('s', 'new')] + ([q.get('d', 0), q['id']] if q.get('id') else [q['d']] if q.get('d') else []))

    # Free trial: chosen topics, then ~equal flashcards and questions from those topics (evenly spread in each)
    acc = book.get('access', {})
    free_t = [t for t in acc.get('free_topics', []) if t in decks]
    def spread(n_items, k):
        return [round(i * n_items / k) for i in range(k)] if k < n_items else list(range(n_items))
    def share(total, ids, size):
        out, per = {}, -(-total // max(1, len(ids)))
        for t in ids:
            take = min(per, size(t), total - sum(len(v) for v in out.values()))
            if take > 0:
                out[t] = spread(size(t), take)
        return out
    every = 10 ** 6  # 'all': every card / question of the free topics
    free_cards = share(every if acc.get('free_cards') == 'all' else acc.get('free_cards', 50), free_t, lambda t: len(decks[t]['cards']))
    qidx = {}
    for i, q in enumerate(qbank['qs']):
        qidx.setdefault(q[0], []).append(i)
    qt = [t for t in acc.get('free_topics', []) if t in qidx]
    nq = every if acc.get('free_questions') == 'all' else acc.get('free_questions', 50)
    free_qs = [qidx[t][j] for t, js in share(nq, qt, lambda t: len(qidx[t])).items() for j in js]
    access = {k: v for k, v in acc.items() if k not in ('free_cards', 'free_questions')}
    fs = set(acc.get('free_topics', []))
    access.update({'cards': free_cards, 'qs': free_qs,
                   'free_chapters': [ch['no'] for ch in book['chapters'] if ch['topics'] and all(t['id'] in fs for t in ch['topics'])],
                   'free_names': [text(ch['title']) if all(t['id'] in fs for t in ch['topics']) else None for ch in book['chapters']]})
    access['free_names'] = [n for n in access['free_names'] if n] + [text(t['title']) for ch in book['chapters'] for t in ch['topics']
                            if t['id'] in fs and not all(x['id'] in fs for x in ch['topics'])]

    tp = {t['id']: t for t in topics_meta if t.get('p')}
    xf = CONTENT / 'links.json'
    xref = {k: v for k, v in json.loads(xf.read_text()).items() if not k.startswith('_')} if xf.exists() else {}
    meta = {
        'access': access, 'terms': terms(),
        'review': bool(os.environ.get('SRR_REVIEW')),  # authors' review copy: whole book open (never for docs/)
        'audio': audio_meta(meta_pages, topics_meta, book),
        'videos': video_meta(topics_meta),
        'edition': book['edition'], 'pages': meta_pages, 'topics': topics_meta, 'rr': rr_first, 'rrt': rr_topics, 'dr': next((c['_cover'] for c in book['chapters'] if c.get('poster') and c.get('_cover')), 0),
        'chips': book.get('search_chips', []),
        # cross-links (content/links.json): [phrase, topic id, first page]; topic numbers like (6.2) link too
        'xref': [[ph, tid, tp[tid]['p'], tp[tid]['no']] for tid, phs in xref.items() if tid in tp for ph in phs],
        'tnos': {t['no']: [t['id'], t['p']] for t in topics_meta if t.get('p')},
        # 'terms': abbreviations + glossary, shown on hover / tap (app.js termify)
        'pill': f'{len(topics_meta)} topic{"s" * (len(topics_meta) != 1)} · {len(meta_pages)} pages',
        'contents': [{'no': ch['no'], 'title': text(ch['title']), 'short': ch.get('short') or text(ch['title']), 'part': ch.get('part', ''), 'color': ch['color'],
                      'topics': [{'id': t['id'], 'no': t['no'], 'title': text(t['title']), 'sub': text(t.get('sub', '')),
                                  'p': t.get('p')} for t in ch['topics']]} for ch in book['chapters']],
    }

    def js_json(o):
        return json.dumps(o, ensure_ascii=False).replace('</', '<\\/')

    # Speed (owner, 13 Nov 2026: "Surgery and Obstetrics open slower than Pediatrics"): how the spare room of a page is spread (app.js
    # fillPage: --ft, --fgap, picture heights) used to be measured on the phone every time a page was opened, 20-50 layouts a page. It is
    # now measured ONCE by `node tools/fill.js` (the app's own fillPage, in a browser) and kept in content/fill.json. Every page carries
    # data-h (a hash of its HTML); a page whose HTML and the styles are the same as when it was measured also carries data-fl, and the
    # phone just applies it. After a change of content or styles the hash differs, data-fl is left out and the phone measures as before
    # until fill.js is run again:  python3 build.py && node tools/fill.js && python3 build.py
    v2css = ''.join((SRC / n).read_text() for n in ('v2.css', 'v2.book.css') if (SRC / n).exists())
    flcss = hashlib.sha1((css + chapter_css_all + v2css).encode()).hexdigest()[:12]
    try:
        fl = json.loads((CONTENT / 'fill.json').read_text())
        fl = fl.get('pages', {}) if fl.get('css') == flcss else {}
    except Exception:
        fl = {}
    def _mark(s):
        if s.count('<section') != 1:
            return s
        h = hashlib.sha1(s.encode()).hexdigest()[:10]
        return s.replace('<section', '<section data-h="%s"' % h + (' data-fl="%s"' % fl[h] if h in fl else ''), 1)
    for k_ in TLAST.values():
        html_pages[k_] = html_pages[k_].replace('class="page mz ', 'class="page mz tend ', 1)
    html_pages = [_mark(s) for s in html_pages]
    meta['flcss'] = flcss
    page = (SRC / 'shell.html').read_text()
    app_js = (SRC / 'app.js').read_text()
    for marker, name in [('UI_LANGUAGE', 'ui-language.js'), ('TOPIC_VIDEO', 'video-lectures.js'), ('INSTALL_GUIDE', 'install-guide.js')]:
        token = '/* {{' + marker + '}} */'
        if token in app_js:
            app_js = app_js.replace(token, (SRC / name).read_text())
    if os.environ.get('SRR_V2', '1') != '0':   # the new app (owner, 11 Nov 2026: exactly like Obstetrics); preview builds until the owner approves
        page, app_js = v2_layer(page, app_js, decks, qbank, meta, html_pages, meta.get('access', {}))
    for k, v in {'CSS': css, 'CHAPTER_CSS': chapter_css_all, 'JS': app_js,
                 'PAGES': ''.join(html_pages).replace('</script', '<\\/script').replace('<!--', '<\\!--'), 'META': js_json(meta), 'DECKS': js_json(decks), 'QBANK': js_json(qbank),
                 'TITLE': f'{book["subject"]} Master Review', 'SUBJECT': book['subject'], 'EDITION': book['edition'],
                 'SERIES': book['series'], 'BLURB': book['blurb'],
                 'SEARCH_PLACEHOLDER': book.get('search_placeholder', 'Search the book')}.items():
        page = page.replace('{{' + k + '}}', v)

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'index.html').write_text(page)
    if (CONTENT / 'img').exists():
        shutil.copytree(CONTENT / 'img', OUT / 'img', dirs_exist_ok=True)
    if (CONTENT / 'audio').exists():
        shutil.copytree(CONTENT / 'audio', OUT / 'audio', dirs_exist_ok=True, ignore=shutil.ignore_patterns('*.json'))
    if (CONTENT / 'video').exists():
        shutil.copytree(CONTENT / 'video', OUT / 'video', dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns('*.json', '*.md'))
    for f in ('manifest.json', 'sw.js'):
        shutil.copy(SRC / f, OUT / f)
    # the service worker saves every file of the book at the first opening (owner, 12 Nov 2026: fast opening); a new build = a new cache name
    ver = hashlib.sha1((OUT / 'index.html').read_bytes()).hexdigest()[:10]
    assets = ['./', 'index.html', 'manifest.json'] + sorted('img/' + str(f.relative_to(OUT / 'img')) for f in (OUT / 'img').rglob('*')
                                                        if f.is_file() and f.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp', '.svg', '.woff', '.woff2', '.gif'))
    sw = (OUT / 'sw.js').read_text()
    # hash of every picture: the worker copies a saved picture from an older copy only when it is unchanged (9 Dec 2026, old logo kept on phones)
    hs = {a: hashlib.sha1((OUT / a).read_bytes()).hexdigest()[:10] for a in assets if a.startswith('img/')}
    # chapter pictures and logos saved stale on phones before 10 Dec 2026 (the browser's 4-hour store, see src/sw.js): a new mark makes every
    # phone download them once again instead of copying the saved (old) copy
    hs = {a: ('r1' + h[:8] if re.match(r'img/(chart_|logo|v2_logo|brand|med_logo)', a) else h) for a, h in hs.items()}
    ver = hashlib.sha1(((OUT / 'index.html').read_text() + json.dumps(hs, sort_keys=True)).encode()).hexdigest()[:10]   # a changed picture = a new copy too
    sw = re.sub(r"var C='[^']*',ASSETS=\[.*?\],H=\{.*?\};", lambda m: "var C='mrr-" + ver + "',ASSETS=" + json.dumps(assets) + ",H=" + json.dumps(hs) + ";", sw, count=1, flags=re.S)
    (OUT / 'sw.js').write_text(sw)
    # Authors' review copy for the claude.ai Artifact preview: a full HTML document with the whole book open (meta review = true).
    art, nrev = re.subn(r'"review":\s*false', '"review": true', page, count=1)
    assert nrev == 1 or os.environ.get('SRR_REVIEW'), 'review flag not found in meta'
    if os.environ.get('SRR_OUT'):   # preview builds get their own whole-book review copy beside index.html
        (OUT / 'review.html').write_text(art)
    else:
        (ROOT / 'artifact').mkdir(exist_ok=True)
        (ROOT / 'artifact' / 'index.html').write_text(art)
    print(f'Built docs/index.html: {len(meta_pages)} pages, {len(topics_meta)} topics, '
          f'{sum(len(d["cards"]) for d in decks.values())} flashcards, '
          f'{len(qbank["qs"])} questions')


if __name__ == '__main__':
    build()
