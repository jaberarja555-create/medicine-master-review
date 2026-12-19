"""Surgery Master Review: the print book (PDF) in the design of the Obstetrics print book (owner, 12 Dec 2026: «we need to work on the
surgery book as we did for the obstetric book: keep the surgery book images, but style and features as the obstetric print book»).

    python3 tools/print/build.py [chapters…]      → build/print/srg_print.html  (then: node tools/print/render.js)

Reads the SAME content as the app (content/book.json, content/topics/<id>.html in the new-design markup; the side column is not printed) and
writes one HTML file for A4 paper: Source Serif text, the chapter's own light colour on the topic and section title bars, table headers and list
letters, boxes with a light title bar (design A), every chapter opened by a cover page (no glossary pages: very difficult words get a short meaning at their first use), the book's abbreviations before
chapter 1, and each abbreviation written in full the first time it appears in a chapter. The pages are made by tools/print/paginate.js inside
Chromium (render.js). Print-only wording changes live in tools/print/fixes.py.
"""
import colorsys, html, json, os, re, sys
from bs4 import BeautifulSoup, NavigableString, Tag
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixes import FIX, WORD_FIX, LABEL_FIX, AB_FIX, AB_PAIR, AB_ONLY, NO_EXPAND, AB_CHAPTER      # noqa: E402

OUT = os.path.join(ROOT, 'build', 'print')
IMG = '../../content/img/'
FONTS = '../../content/print/fonts/'
TEXT_PX = 665.0               # the text width on A4 (176 mm)
# pictures as in the Obstetrics print book: a moderate height, sharp (never more than UPSCALE × the file), and a picture that leaves room
# beside it takes its caption there (owner, 11 Dec 2026: «it is just about good visibility, not the size»)
PIC_ONE = 200.0               # a single picture (about 53 mm, as in the Obstetrics print book; owner, 12 Dec 2026: fewer pages)
PIC_ROW = 178.0               # pictures side by side (about 47 mm)
SIDECAP = 235.0               # a picture narrower than the text width minus this takes its caption beside it
UPSCALE = 1.3
SEQ_GAP = 10.0                # between the pictures of a sequence (stages)
BOOK = json.load(open(os.path.join(ROOT, 'content', 'book.json'), encoding='utf-8'))
# the book's own settings (content/print/print.json): name, edition, file names, print colours, OSCE chapters. The print tools are the SAME
# files in Surgery, Medicine and Pediatrics (owner, 12 Dec 2026: four print books without OSCE and one OSCE book)
CFG = json.load(open(os.path.join(ROOT, 'content', 'print', 'print.json'), encoding='utf-8'))
PART = os.environ.get('PART', '')        # main = the book without its OSCE chapter · osce = only the OSCE chapter (for the OSCE book)
OSCE_NO = int(os.environ.get('OSCE_NO', '0') or 0)   # PART=osce: the chapter number this part has in the OSCE book


# ---------------------------------------------------------------- colours ---------------------------------------------------------------
def _rgb(h):
    h = h.lstrip('#'); return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def _hex(c):
    return '#%02x%02x%02x' % tuple(max(0, min(255, round(x))) for x in c)


def _mix(a, b, t):
    return _hex([x * (1 - t) + y * t for x, y in zip(_rgb(a), _rgb(b))])


# no pink anywhere in the print book (owner, 9 Dec 2026: «remove the pink from all the book»): the chapters whose colour was crimson or pink
# take colours far from red
PRINT_COLOR = {int(k): v for k, v in CFG.get('print_color', {}).items()}


def chcol(ch):
    return PRINT_COLOR.get(ch['no'], ch['color'])


# one scheme for the whole print book, from the cover's navy (as in the Obstetrics print book: «all the chapters the same design, not like
# the app»), and each chapter its own LIGHT colour (Obstetrics, owner, 11 Dec 2026: «each chapter keep their light unique colour»): the tab
# (--tb), the light bar (--tbl) and the table grid (--tbline) of topic and section titles, table headers and list letters take the
# chapter's hue, made light; the text stays black
PRINT_PAL = '--ch:#1f3a5f;--ch-dark:#14263f;--ch-mid:#4a6a92;--ch-tint:#e6ecf4;--ch-tint-2:#f3f6fa;--ch-line:#c9d5e4;--ch-line2:#dfe6ef'


def light(col):
    r, g, b = [x / 255 for x in _rgb(col)]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if 0.78 < h < 0.97:            # purple running into pink: kept on the blue side of purple
        h = 0.74

    def mk(L, S):
        return _hex([x * 255 for x in colorsys.hls_to_rgb(h, L, S)])
    return mk(0.56, min(0.6, max(0.42, s))), mk(0.935, 0.55), mk(0.76, 0.3)


def palette(col):
    tb, tbl, line = light(col)
    return PRINT_PAL + ';--tb:%s;--tbl:%s;--tbline:%s' % (tb, tbl, line)


# ---------------------------------------------------------------- pictures --------------------------------------------------------------
_SIZE = {}


def img_size(src):
    name = src.split('/')[-1]
    if name not in _SIZE:
        try:
            with Image.open(os.path.join(ROOT, 'content', 'img', name)) as im:
                _SIZE[name] = (im.width, im.height)
        except Exception:
            _SIZE[name] = (700, 500)
    return _SIZE[name]


def flatten_alpha(doc):
    """a picture with see-through parts is put on white and saved as a plain PNG (owner, 10 Dec 2026: some phone viewers drew the
    see-through parts and soft fades of the PDF as pink, so the printed book holds no transparency at all)"""
    os.makedirs(os.path.join(OUT, 'flat'), exist_ok=True)
    done = {}

    def one(m):
        name = m.group(2)
        if name not in done:
            done[name] = None
            try:
                with Image.open(os.path.join(ROOT, 'content', 'img', name)) as im:
                    if im.mode in ('RGBA', 'LA', 'PA') or (im.mode == 'P' and 'transparency' in im.info):
                        im = im.convert('RGBA')
                        bg = Image.new('RGB', im.size, (255, 255, 255))
                        bg.paste(im, mask=im.split()[3])
                        out = os.path.splitext(name)[0] + '.png'
                        bg.save(os.path.join(OUT, 'flat', out))
                        done[name] = 'flat/' + out
            except Exception:
                pass
        return m.group(1) + (done[name] or '../../content/img/' + name) + '"'
    return re.sub(r'(src=")\.\./\.\./content/img/([^"/]+\.(?:png|webp|gif))"', one, doc)


def img_ratio(src):
    w, h = img_size(src)
    return w / h


def svg_width_px(svg):
    """a drawing is printed so that its usual label is about 10.5 px and its smallest at least 9 px (the A4 text is 10.8 pt and the
    captions 9.1 pt), at most 400 px high and never wider than the text"""
    vb = (svg.get('viewbox') or svg.get('viewBox') or '').split()
    vbw = float(vb[2]) if len(vb) == 4 else float(svg.get('width') or 500)
    vbh = float(vb[3]) if len(vb) == 4 else float(svg.get('height') or 300)
    sizes = sorted(float(x) for x in re.findall(r'font-size[=:]"?\s*([\d.]+)', str(svg))) or [11.0]
    med = sizes[len(sizes) // 2]
    w = max(vbw * 9.0 / sizes[0], vbw * 10.5 / med)
    w = min(w, TEXT_PX, 400.0 * vbw / vbh if vbh else TEXT_PX)
    w = max(w, 280.0)
    return min(TEXT_PX, w), vbw


# ---------------------------------------------------------------- wording ---------------------------------------------------------------
def label_of(s):
    s = s.strip()
    for a, b in LABEL_FIX:
        s = re.sub(a, b, s)
    return s


def kind_of(label, default='key'):
    l = label.lower()
    for phrase, code in (('common mistake', 'mis'), ('key point', 'key'), ('next step', 'nxt'), ('caution', 'cau'), ('mnemonic', 'mnm'),
                         ('distinguishing', 'dis'), ('local practice', 'loc'), ('worked example', 'exm'), ('example', 'exm')):
        if phrase in l:
            return code
    return default


NBX_KIND = {'trap': 'mis', 'pat': 'key', 'next': 'nxt', 'cau': 'cau', 'dist': 'dis', 'loc': 'loc'}   # a callout with its own title keeps its colour'


ICON = {   # the sign before each box label, as in the Medicine book (a callout with a title of its own: 📌, as in the app)
    'key': '🔑', 'mis': '⚠️', 'cau': '🚩', 'nxt': '👉', 'mnm': '💡', 'dis': '🔍', 'loc': '🏥', 'exm': '📝',
}
ENDPOINT = '✅'


# ---------------------------------------------------------------- conversion ------------------------------------------------------------
class Topic:
    def __init__(self, ch, tno, title, tid):
        self.ch, self.tno, self.title, self.tid = ch, tno, title, tid
        self.sec = 0
        self.fig = 0
        self.svg = 0
        self.out = []          # html of the flat blocks

    def figno(self):
        self.fig += 1
        return '%s.%d' % (self.tno, self.fig)


def inner(el):
    return ''.join(str(c) for c in el.contents)


def clean_inline(s):
    """the app's inline marks become plain print text"""
    s = re.sub(r'<a [^>]*class="xr"[^>]*>(.*?)</a>', r'\1', s, flags=re.S)
    s = re.sub(r'<a\b[^>]*>(.*?)</a>', r'\1', s, flags=re.S)
    s = re.sub(r'<span class="dose">(.*?)</span>', r'<b>\1</b>', s, flags=re.S)
    s = s.replace('🚀', '')
    s = re.sub(r'\s+style="[^"]*"', '', s)
    return s.strip()


def text_len(el):
    return len(el.get_text(' ', strip=True)) if isinstance(el, Tag) else len(str(el).strip())


def short_list(ul):
    items = ul.find_all('li', recursive=False)
    if len(items) < 4 or ul.find(['ul', 'ol', 'table']):
        return False
    return all(len(li.get_text(' ', strip=True)) <= 52 for li in items)


def conv_list(el):
    tag = el.name
    cls = ['c2'] if tag == 'ul' and short_list(el) else []
    start = el.get('start')
    lis = ''.join('<li>%s</li>' % clean_inline(inner(li)) for li in el.find_all('li', recursive=False))
    st = ' start="%s" style="counter-reset:o %d"' % (start, int(start) - 1) if start and start.isdigit() else ''
    return '<%s%s%s>%s</%s>' % (tag, ' class="%s"' % ' '.join(cls) if cls else '', st, lis, tag)


def conv_table(el):
    plain = 'plain' in (el.get('class') or [])
    rows = el.find_all('tr')
    if not rows:
        return ''
    cg = el.find('colgroup')
    cols = ''
    if cg:
        ws = [c.get('style', '') for c in cg.find_all('col')]
        cols = '<colgroup>%s</colgroup>' % ''.join('<col style="%s">' % w for w in ws)
    head, body = [], []
    for i, tr in enumerate(rows):
        cells = tr.find_all(['th', 'td'], recursive=False)
        if i == 0 and all(c.name == 'th' for c in cells):
            head.append('<tr>%s</tr>' % ''.join('<th%s>%s</th>' % (' colspan="%s"' % c['colspan'] if c.get('colspan') else '', clean_inline(inner(c))) for c in cells))
        else:
            body.append('<tr>%s</tr>' % ''.join('<%s%s>%s</%s>' % ('td', ' colspan="%s"' % c['colspan'] if c.get('colspan') else '', clean_inline(inner(c)), 'td') for c in cells))
    ncol = max(len(r.find_all(['th', 'td'], recursive=False)) for r in rows)
    cls = 't' + (' pl' if plain else '') + (' n%d' % ncol)
    return '<table class="%s">%s%s<tbody>%s</tbody></table>' % (cls, cols, '<thead>%s</thead>' % ''.join(head) if head else '', ''.join(body))


def caption_html(fc):
    if not fc:
        return ''
    s = clean_inline(inner(fc))
    s = re.sub(r'^\s*<b>\s*Figure\s+[\d.]+\s*</b>\s*', '', s)
    s = re.sub(r'^\s*Figure\s+[\d.]+\s*', '', s)
    return s


SVGFS = json.load(open(os.path.join(ROOT, 'content', 'svgfs.json'))) if os.path.exists(os.path.join(ROOT, 'content', 'svgfs.json')) else {}


def figure_html(T, fig):
    """one figure: a drawing or a photo, its number and caption (under it, or beside it when the picture leaves room)"""
    no = T.figno()
    cap = caption_html(fig.find('figcaption'))
    svg = fig.find('svg')
    if svg is not None:
        f = SVGFS.get('%s:%d' % (T.tid, T.svg), 1)
        T.svg += 1
        if f != 1:
            svg = BeautifulSoup(re.sub(r'font-size="([\d.]+)"', lambda q: 'font-size="%s"' % round(float(q.group(1)) * f, 2), str(svg)), 'html.parser').svg
        w, vbw = svg_width_px(svg)
        s = str(svg)
        s = re.sub(r'^<svg\b[^>]*>', lambda m: re.sub(r'\s(width|height|style)="[^"]*"', '', m.group(0)), s)
        body = '<div class="dr" style="width:%.0fpx">%s</div>' % (w, s)
    else:
        img = fig.find('img')
        if img is None:
            return ''
        fw, fh = img_size(img['src'])
        r = fw / fh
        h = min(PIC_ONE, TEXT_PX / r, UPSCALE * fh)
        w = h * r
        body = '<img class="ph" src="%s%s" alt="%s" style="width:%.0fpx;height:%.0fpx">' % (IMG, img['src'].split('/')[-1], html.escape(img.get('alt', '')), w, h)
    if w <= TEXT_PX - SIDECAP:
        cw = min(300, TEXT_PX - w - 30)
        return '<figure class="fg fside"><div class="fb">%s</div><figcaption style="width:%.0fpx"><b>Figure %s</b>%s</figcaption></figure>' % (
            body, cw, no, (' ' + cap) if cap else '')
    cw = min(TEXT_PX, max(w, 420))
    return '<figure class="fg"><div class="fb">%s</div><figcaption style="width:%.0fpx"><b>Figure %s</b>%s</figcaption></figure>' % (
        body, cw, no, (' ' + cap) if cap else '')


def figure_row(T, figs):
    """pictures that stand together share one row of one height, each with its own number and caption"""
    if len(figs) > 4:                       # at most four pictures in a row; more make more rows
        k = (len(figs) + 3) // 4
        per = -(-len(figs) // k)
        return ''.join(figure_row(T, figs[i:i + per]) for i in range(0, len(figs), per))
    items = []
    n = len(figs)
    gap = 16.0
    sz = [img_size(f.find('img')['src']) for f in figs]
    rs = [w / h for w, h in sz]
    h = min([PIC_ROW, (TEXT_PX - gap * (n - 1)) / sum(rs)] + [UPSCALE * w / r for (w, _), r in zip(sz, rs)])
    # each caption is at least 150 px wide: the pictures get smaller until the row fits the text width
    while h > 60 and sum(max(h * r, 140) for r in rs) + gap * (n - 1) > TEXT_PX:
        h -= 2
    for f, r in zip(figs, rs):
        img = f.find('img')
        no = T.figno()
        cap = caption_html(f.find('figcaption'))
        items.append('<figure class="fr"><img class="ph" src="%s%s" alt="%s" style="width:%.0fpx;height:%.0fpx"><figcaption style="width:%.0fpx"><b>Figure %s</b> %s</figcaption></figure>' % (
            IMG, img['src'].split('/')[-1], html.escape(img.get('alt', '')), h * r, h, max(h * r, 140), no, cap))
    return '<div class="frow">%s</div>' % ''.join(items)


def seq_caption(fc):
    """a sequence picture's own label («1 Normal»), or None when it carries a figure number of its own"""
    if not fc:
        return ''
    t = fc.get_text(' ', strip=True)
    return None if re.match(r'^Figure\s+\d', t) else clean_inline(inner(fc))


def figure_seq(T, figs, note):
    """(owner, 11 Dec 2026: «the appendicitis stages can't be on different pages because they are stages»): the pictures of a sequence are
    ONE figure: one row, each picture with its short label under it, one number and one caption; never cut between pages"""
    n = len(figs)
    sz = [img_size(f.find('img')['src']) for f in figs]
    rs = [w / h for w, h in sz]
    h = min([PIC_ROW, (TEXT_PX - SEQ_GAP * (n - 1)) / sum(rs)] + [UPSCALE * h0 for _, h0 in sz])
    items = []
    for f, r in zip(figs, rs):
        img = f.find('img')
        items.append('<div class="fsi" style="width:%.0fpx"><img class="ph" src="%s%s" alt="%s" style="width:%.0fpx;height:%.0fpx"><span>%s</span></div>' % (
            h * r, IMG, img['src'].split('/')[-1], html.escape(img.get('alt', '')), h * r, h, seq_caption(f.find('figcaption'))))
    cap = clean_inline(inner(note)) if note is not None else ''
    cap = re.sub(r'^\s*<b>\s*Figure\s+[\d.]+\s*</b>\s*', '', cap)
    return '<figure class="fg fseq"><div class="fsq">%s</div><figcaption style="width:%.0fpx"><b>Figure %s</b> %s</figcaption></figure>' % (
        ''.join(items), TEXT_PX, T.figno(), cap)


def next_tag(c):
    n = c.next_sibling
    while n is not None and not isinstance(n, Tag):
        if isinstance(n, NavigableString) and n.strip():
            return None
        n = n.next_sibling
    return n


def is_photo(f):
    return isinstance(f, Tag) and f.name == 'figure' and f.find('img') is not None and f.find('svg') is None


def box_html(label, content_html, kind=None, sign=None):
    """a box: a light title bar in the colour of its kind and the text under it (kind nb = a plain box with a title of its own, the app's
    .nbbox, in the chapter's light colour)"""
    k = kind or kind_of(label)
    return '<div class="box k-%s"><div class="bh">%s</div>%s</div>' % (k, html.escape(label), content_html)


def paragraphs(el):
    """the inside of a box: inline runs become paragraphs; lists and tables stay"""
    out, run = [], []

    def flush():
        s = clean_inline(''.join(run)).strip()
        s = re.sub(r'^(<br\s*/?>)+|(<br\s*/?>)+$', '', s).strip()
        if s:
            out.append('<p>%s</p>' % s)
        run.clear()
    for c in el.contents:
        if isinstance(c, Tag) and c.name in ('ul', 'ol'):
            flush(); out.append(conv_list(c))
        elif isinstance(c, Tag) and c.name == 'table':
            flush(); out.append(conv_table(c))
        elif isinstance(c, Tag) and c.name == 'p':
            flush(); s = clean_inline(inner(c))
            if s:
                out.append('<p>%s</p>' % s)
        elif isinstance(c, Tag) and c.name == 'div':
            flush(); out.extend(paragraphs(c))
        elif isinstance(c, Tag) and c.name == 'h4':
            flush(); out.append('<h5>%s</h5>' % clean_inline(inner(c)))
        else:
            run.append(str(c))
    flush()
    return out


def flow_html(el):
    """the app's flow strips: a chain of short steps, or a Step | action table when the steps are long (Medicine rule: no cramped flows)"""
    steps = []
    for d in el.find_all('div', recursive=False):
        bs = d.find_all('b', recursive=False)
        title = bs[0].get_text(' ', strip=True) if bs else ''
        if bs:
            bs[0].extract()
        steps.append((title, clean_inline(inner(d))))
    longest = max(len(re.sub('<[^>]+>', '', s)) for _, s in steps) if steps else 0
    if len(steps) <= 4 and longest <= 70:
        return '<div class="flow n%d">%s</div>' % (len(steps), ''.join('<div><b>%s</b><span>%s</span></div>' % (html.escape(t), s) for t, s in steps))
    rows = ''.join('<tr><td>%s</td><td>%s</td></tr>' % (html.escape(t), re.sub(r'^(<br\s*/?>)+', '', s)) for t, s in steps)
    return '<table class="t n2 fl"><tbody>%s</tbody></table>' % rows


def two_ok(kids):
    """two blocks side by side only when both are compact and of similar size (owner of the Obstetrics print: no lopsided pairs)"""
    if len(kids) != 2:
        return False
    a, b = (text_len(k) for k in kids)
    if max(a, b) > 650:
        return False
    if any(k.find('svg') is not None for k in kids):
        return False
    return max(a, b) <= 2.6 * max(1, min(a, b))


def blocks_of(T, el, out):
    """the blocks inside a section (or a wrapper div)"""
    for c in el.children:
        if isinstance(c, NavigableString):
            if c.strip():
                out.append('<p>%s</p>' % c.strip())
            continue
        if not isinstance(c, Tag):
            continue
        cls = c.get('class') or []
        if c.get('data-used'):
            continue
        if c.name == 'p':
            s = clean_inline(inner(c))
            if s:
                out.append('<p class="note">%s</p>' % s if 'nbnote' in cls else '<p>%s</p>' % s)
        elif c.name in ('ul', 'ol'):
            out.append(conv_list(c))
        elif c.name == 'table':
            out.append(conv_table(c))
        elif c.name == 'h4':
            out.append('<h4>%s</h4>' % clean_inline(inner(c)))
        elif c.name == 'figure':
            # photographs that follow one another with nothing between them share one row when they fit side by side (McBurney's point and
            # Rovsing's sign), each at a size its file can show sharply
            run = [c]
            while is_photo(run[-1]) and is_photo(next_tag(run[-1])) and len(run) < 3:
                run.append(next_tag(run[-1]))
            if len(run) > 1:
                sz = [img_size(f.find('img')['src']) for f in run]
                h = min([PIC_ROW, (TEXT_PX - 16 * (len(run) - 1)) / sum(w / hh for w, hh in sz)] + [UPSCALE * hh for _, hh in sz])
                if h >= 150:
                    for f in run[1:]:
                        f['data-used'] = '1'
                    out.append(figure_row(T, run))
                    continue
            out.append(figure_html(T, c))
        elif 'nbsvg' in cls:
            fake = BeautifulSoup('<figure>%s</figure>' % str(c), 'html.parser').figure
            out.append(figure_html(T, fake))
        elif 'nbx' in cls:
            sp = c.find('span', recursive=False)
            label = label_of(sp.get_text(' ', strip=True)) if sp else 'Key point'
            body = c.find('div', recursive=False) or c
            if sp:
                sp.extract()
            known = kind_of(label, None)
            k = known or next((NBX_KIND[x] for x in cls if x in NBX_KIND), 'key')
            sign = None if known else (ENDPOINT if 'end-point' in label.lower() else '📌')
            out.append(box_html(label, ''.join(paragraphs(body)), k, sign))
        elif 'nbbox' in cls:
            b0 = c.find('b')
            label = b0.get_text(' ', strip=True) if b0 and c.contents and c.contents[0] is b0 else 'Note'
            if label != 'Note':
                b0.extract()
            out.append(box_html(label, ''.join(paragraphs(c)), kind_of(label, 'nb') if label != 'Note' else 'nb'))
        elif 'nbflow' in cls:
            out.append(flow_html(c))
        elif 'nbstages' in cls or 'nbpics' in cls:
            figs = c.find_all('figure')
            nx = next_tag(c)
            if figs and len(figs) > 2 and all(is_photo(f) for f in figs) and all(seq_caption(f.find('figcaption')) is not None for f in figs) \
                    and nx is not None and nx.name == 'p' and 'nbnote' in (nx.get('class') or []) and re.match(r'^\s*Figure\s+\d', nx.get_text(' ', strip=True)):
                nx['data-used'] = '1'
                out.append(figure_seq(T, figs, nx))
            elif figs and all(f.find('img') for f in figs):
                out.append(figure_row(T, figs))
            else:
                for f in figs:
                    out.append(figure_html(T, f))
        elif 'nb2' in cls:
            kids = [k for k in c.children if isinstance(k, Tag)]
            if all(k.name == 'figure' and k.find('img') for k in kids) and len(kids) > 1:
                out.append(figure_row(T, kids)); continue
            # (owner, 10 Dec 2026, on «Colloids | Blood» side by side: «why there in the same plane … which is which, looks disorganised»):
            # text blocks are set one under the other, each under its own title; only a photograph keeps its place beside its text
            if two_ok(kids) and any(k.find('img') is not None for k in kids):
                parts = []
                for k in kids:
                    sub = []
                    if k.name == 'div' and not (k.get('class') or []):
                        blocks_of(T, k, sub)
                    else:
                        wrap = BeautifulSoup('<div></div>', 'html.parser').div
                        wrap.append(k.__copy__() if False else BeautifulSoup(str(k), 'html.parser'))
                        blocks_of(T, wrap, sub)
                    parts.append('<div>%s</div>' % ''.join(sub))
                w = 'w21' if 'w21' in cls else ('w12' if 'w12' in cls else '')
                out.append('<div class="two %s">%s</div>' % (w, ''.join(parts)))
            else:
                for k in kids:
                    if k.name == 'div' and not (k.get('class') or []):
                        blocks_of(T, k, out)
                    else:
                        wrap = BeautifulSoup('<div>%s</div>' % str(k), 'html.parser').div
                        blocks_of(T, wrap, out)
        elif c.name == 'div':
            blocks_of(T, c, out)
        else:
            out.append(clean_inline(str(c)))


def apply_fixes(tid, s):
    for old, new in WORD_FIX:
        s = s.replace(old, new)
    for old, new in FIX.get(tid, []):
        if old not in s:
            raise SystemExit('fixes.py: text not found in %s: %r' % (tid, old[:90]))
        s = s.replace(old, new)
    return s


def topic_html(ch, tno, t):
    tid = t['id']
    # (owner, 12 Dec 2026: «the Surgery pages are many; can it come near the Obstetrics pages without cutting much content»): a topic with a
    # print-only text (content/print/short/<id>.html: the same facts and numbers in fewer words) prints that text; the app keeps its own
    short = os.path.join(ROOT, 'content', 'print', 'short', tid + '.html')
    if os.path.exists(short) and not os.environ.get('NOSHORT'):
        src = open(short, encoding='utf-8').read()
        for old, new in WORD_FIX:
            src = src.replace(old, new)
    else:
        src = open(os.path.join(ROOT, 'content', 'topics', tid + '.html'), encoding='utf-8').read()
        src = apply_fixes(tid, src)
    soup = BeautifulSoup(src, 'html.parser')
    T = Topic(ch, tno, t['title'], tid)
    out = ['<div class="tt"><span>%s</span><b>%s</b></div>' % (tno, html.escape(t['title']))]
    for page in soup.find_all('page'):
        for c in page.children:
            if not isinstance(c, Tag):
                continue
            cls = c.get('class') or []
            if 'nblead' in cls:
                out.append('<p class="lead">%s</p>' % clean_inline(inner(c)))
            elif 'nbb' in cls:
                out.append('<div class="pb"><span>%s</span></div>' % html.escape(c.get_text(' ', strip=True)))
            elif 'nbs' in cls or 'nbc' in cls or 'mnb' in cls:
                hd = c.find('div', class_='nbhd', recursive=False)
                if hd is not None:
                    n = hd.find('span', class_='nbn')
                    if n:
                        n.extract()
                    T.sec += 1
                    out.append('<h2><span class="sn">%s.%d</span><span class="st">%s</span></h2>' % (T.tno, T.sec, clean_inline(inner(hd))))
                    hd.extract()
                if 'nbx' in cls or 'nb2' in cls:
                    wrap = BeautifulSoup('<div>%s</div>' % str(c).replace('mnb ', '', 1), 'html.parser').div
                    blocks_of(T, wrap, out)
                else:
                    blocks_of(T, c, out)
            elif c.name == 'aside':
                continue
            else:
                wrap = BeautifulSoup('<div>%s</div>' % str(c), 'html.parser').div
                blocks_of(T, wrap, out)
    return '<article class="topic" data-tp="%s %s">%s</article>' % (tno, html.escape(t['title']), tidy_dots('\n'.join(out)))


SHORTLAB = re.compile(r'^\S{1,3} · \S[^·]{0,30}$')


def tidy_dots(doc):
    """(owner, 10 Dec 2026: «text professional and standard»): points run together with « · » read as notes; in print they are
    separated by semicolons, as in a textbook. Mnemonic boxes, drawings, titles and short letter labels («S · Sepsis») keep the dot."""
    if ' · ' not in doc:
        return doc
    soup = BeautifulSoup(doc, 'html.parser')
    for s in soup.find_all(string=lambda x: x and '·' in x):
        if s.find_parent(['svg', 'h2', 'h3', 'h4']) is not None:
            continue
        if s.find_parent(class_=['k-mnm', 'bh', 'pb', 'tt', 'flow']) is not None:
            continue
        blk = s.find_parent(['p', 'li', 'td', 'th', 'figcaption'])
        if blk is None or SHORTLAB.match(blk.get_text(' ', strip=True)):
            continue
        new = re.sub(r'\s+·\s+', '; ', str(s))
        if new != str(s):
            s.replace_with(new)
    return str(soup)


# ---------------------------------------------------------------- chapter cover -----------------------------------------------------------
PARTS = {}


def parts():
    cur, n = None, 0
    for c in BOOK['chapters']:
        if c.get('part'):
            n += 1; cur = (n, c['part'])
        PARTS[c['no']] = cur


ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII']


def flat(src, name=None):
    """a picture with see-through parts put on white (build/print/flat/<name>.png); returns its path from build/print"""
    name = name or os.path.splitext(os.path.basename(src))[0] + '.png'
    os.makedirs(os.path.join(OUT, 'flat'), exist_ok=True)
    with Image.open(os.path.join(ROOT, src)) as im:
        im = im.convert('RGBA')
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        bg.convert('RGB').save(os.path.join(OUT, 'flat', name))
    return 'flat/' + name


def opener(ch):
    """the chapter cover, on its own page (owner, 12 Dec 2026: «keep the chapter covers in every print book»): the SMRA logo and the book's
    name, Part, Chapter N, the title, the chapter picture and «In this chapter» with each topic's page (render.js fills the pages)."""
    pn = PARTS.get(ch['no'])
    part = 'Part %s · %s' % (ROMAN[pn[0]], pn[1]) if pn else ''
    no, title = ch['no'], ch['title']
    if PART == 'osce':           # in the OSCE book the part is named by its subject (Surgery, Medicine …)
        no, title, part = OSCE_NO or ch['no'], CFG['subject'], 'From %s' % CFG['name']
    pic = CFG.get('cover_pic', 'chcover_%d.jpg') % ch['no']        # the chapter picture (Medicine: chart_<no>.jpg)
    has_pic = os.path.exists(os.path.join(ROOT, 'content', 'img', pic))
    rows = ''.join('<li><i>%d.%d</i><span>%s</span><em data-pg="%d.%d"></em></li>' % (no, k + 1, html.escape(t['title']), no, k + 1)
                   for k, t in enumerate(ch['topics']))
    two = len(ch['topics']) > 5 and max(len(t['title']) for t in ch['topics']) <= 36
    book = CFG['name'] if PART != 'osce' else 'OSCE Master Review'
    return ('<section class="cov"%s><div class="ctop"><img src="%s" alt="SMRA"><div><b>%s</b>'
            '<span>Student Master Review Series · %s · %s</span></div></div>'
            '<div class="cpart">%s</div><div class="cno">Chapter %d</div><h1>%s</h1>%s'
            '<div class="cin"><h3>In this chapter</h3><ol>%s</ol></div>'
            '<div class="cbot"><span>%s</span><span>Chapter %d</span></div></section>') % (
        ' style="--cc:2"' if two else '', flat('content/print/logo-smra.webp'), html.escape(book), html.escape(str(CFG.get('edition', '1st edition'))),
        html.escape(str(CFG.get('year', '2026'))), html.escape(part), no, html.escape(title),
        '<div class="cpic"><img src="%s%s" alt=""></div>' % (IMG, pic) if has_pic else '<div class="cpic none"></div>', rows, html.escape(book), no)


# ---------------------------------------------------------------- abbreviations ----------------------------------------------------------
def ab_table():
    """every abbreviation of content/abbreviations.txt with its meaning; a line naming several (ALT / AST) is written out in full per
    abbreviation in fixes.py AB_PAIR; returns {abbreviation: [meanings]}"""
    ab = {}
    for line in open(os.path.join(ROOT, 'content', 'abbreviations.txt'), encoding='utf-8'):
        if line.startswith('#') or '|' not in line:
            continue
        k, v = [x.strip() for x in line.split('|', 1)]
        ks = [x.strip() for x in k.split(' / ') if x.strip()]
        for kk in ks:
            if kk in AB_PAIR:
                m = AB_PAIR[kk]
            elif len(ks) > 1:
                continue                 # a paired line that fixes.py does not write out: not used
            else:
                m = v
            ms = m if isinstance(m, list) else [m]
            for x in ms:
                if x and x.lower() not in (y.lower() for y in ab.get(kk, [])):
                    ab.setdefault(kk, []).append(x)
    for k, v in AB_ONLY.items():
        ab[k] = v if isinstance(v, list) else [v]
    for k, v in AB_FIX.items():
        ab[k] = [v]
    return ab


AB = None
AB_RE = None


def ab_init():
    global AB, AB_RE
    AB = ab_table()
    keys = sorted(AB, key=len, reverse=True)
    AB_RE = re.compile(r'(?<![\w\-–])(%s)(s?)(?![\w])(?!-[A-Z](?![a-z]))' % '|'.join(re.escape(k) for k in keys))


def ab_short(m):
    """the meaning written into the text at the first use: the name only (no explanation, nothing in brackets)"""
    m = re.split(r':\s', m)[0].strip()
    m = re.sub(r'\s*\([^()]*\)', '', m).strip()
    m = re.sub(r'\s*\([^()]*\)', '', m).strip()
    words = m.split()
    if len(m) > 1 and m[0].isupper() and m[1].islower() and not any(w[:1].isupper() for w in words[1:]):
        m = m[0].lower() + m[1:]
    return m


def ab_meaning(tok, ch):
    """the meaning of an abbreviation in this chapter (PR: per rectum, but progesterone receptor in the breast chapter)"""
    if tok in AB_CHAPTER and ch in AB_CHAPTER[tok]:
        return AB_CHAPTER[tok][ch]
    return AB[tok][0]


SKIP_AB = ('h2', 'h3', 'h4', 'h5', 'th', 'svg', 'figcaption')
SKIP_AB_CLS = {'tt', 'bh', 'pb', 'flow', 'dr', 'cov', 'k-mnm'}


def expand_first(root, ch):
    """each abbreviation is written in full the first time it appears in a chapter («ICU (intensive care unit)»), as in the Obstetrics
    print book; not in titles, box titles, drawings or narrow table cells, not inside brackets, and not when its meaning is already
    written in the same sentence block"""
    seen = set()
    for node in list(root.find_all(string=True)):
        if not node.strip():
            continue
        skip = node.find_parent(SKIP_AB) is not None or any(set(x.get('class') or []) & SKIP_AB_CLS for x in node.parents if isinstance(x, Tag))
        td = node.find_parent('td')
        if td is not None:
            tr = td.find_parent('tr')
            if tr is not None and len(tr.find_all(['td', 'th'], recursive=False)) > 3:
                skip = True
        if skip:
            # a title or cell that already gives the meaning («Enhanced recovery after surgery (ERAS)») counts as the first use
            hold = node.find_parent(['h2', 'h3', 'h4', 'h5', 'th', 'td', 'figcaption']) or node.parent
            ctx = hold.get_text(' ').lower() if hold is not None else ''
            for m in AB_RE.finditer(str(node)):
                tok = m.group(1)
                if tok in AB and ab_short(ab_meaning(tok, ch)).lower() in ctx:
                    seen.add(tok)
            continue
        block = node.find_parent(['p', 'li', 'td', 'div'])
        ctx = block.get_text(' ').lower() if block is not None else ''
        txt = str(node)
        out, last, changed = [], 0, False
        for m in AB_RE.finditer(txt):
            tok, pl = m.group(1), m.group(2)
            if pl and not tok[-1].isupper():
                continue
            if tok in seen or tok in NO_EXPAND:
                continue
            mean = ab_meaning(tok, ch)
            short = ab_short(mean)
            if not short or short.lower().startswith(tok.lower()):
                seen.add(tok); continue
            if short.lower() in ctx:
                seen.add(tok); continue
            before = ''
            for x in node.previous_elements:
                if x is block:
                    break
                if isinstance(x, NavigableString):
                    before = str(x) + before
            before += txt[:m.start()]
            if before.count('(') > before.count(')'):
                continue
            seen.add(tok)
            if pl and not short.endswith('s'):
                short += 's'
            out.append(html.escape(txt[last:m.end()], quote=False))
            out.append(' <span class="abx">(%s)</span>' % html.escape(short, quote=False))
            last = m.end()
            changed = True
        if changed:
            out.append(html.escape(txt[last:], quote=False))
            node.replace_with(BeautifulSoup(''.join(out), 'html.parser'))


# --------------------------------------------------- very difficult words: a short meaning at the first use ---------------------------------
# owner, 12 Dec 2026: «no glossary; only the very difficult words get a short, direct meaning the first time they appear; common words such
# as hypovolaemia or necrosis need none». content/print/hardwords.json = [forms, meaning]; written in brackets after the word the first time
# it appears in each chapter, as the abbreviations are; not in titles, box titles, wide tables, drawings or captions, not inside brackets,
# and not when the sentence explains the word itself («taxis: …», «taxis (gentle …)», «… is …») or already holds its meaning.
HW, HW_RE, HW_OF = [], None, {}
HW_USED, HW_SKIP = [], []


def hw_init():
    global HW, HW_RE, HW_OF
    HW = json.load(open(os.path.join(ROOT, 'content', 'print', 'hardwords.json'), encoding='utf-8'))['words']
    forms = []
    for i, (fs, m) in enumerate(HW):
        for f in fs:
            HW_OF[f.lower().replace('’', "'")] = i
            forms.append(f)
    pat = '|'.join(re.escape(f).replace("'", "['’]") for f in sorted(forms, key=len, reverse=True))
    HW_RE = re.compile(r'(?<![\w\-])(%s)(?![\w\-])' % pat, re.I)


HW_EXPLAINED = re.compile(r'^\s*(,\s*(a|an|the|i\.e\.|that is|meaning)\b|\s(is|are)\s+(a|an|the)\b|\s(means|refers to|describes)\b)', re.I)
HW_STOP = {'with', 'from', 'that', 'into', 'like', 'when', 'than', 'their', 'there', 'this', 'which', 'the', 'and', 'for', 'are', 'its', 'not', 'one'}
HW_SKIP_TAGS = SKIP_AB + ('figure',)
HW_SKIP_CLS = SKIP_AB_CLS | {'abx', 'tsub', 'lbt', 'fk', 'ge', 'fn'}


def hw_stems(t):
    return {w[:4] for w in re.findall(r'[a-z]{3,}', t.lower()) if w not in HW_STOP}


def hw_follow(node, block, n=110):
    """the text that follows a text piece inside its block (the next pieces, across bold and spans)"""
    out, x = '', node.next_element
    while x is not None and len(out) < n:
        if isinstance(x, Tag) and x is not block and block is not None and block not in x.parents:
            break
        if isinstance(x, NavigableString):
            out += str(x)
        x = x.next_element
    return out


def hard_first(root, ch, seen=None):
    seen = set() if seen is None else seen
    """the meaning goes in brackets after the word; when the word already has a bracket that does not explain it («quickening (16–20
    weeks)») the meaning opens that bracket («quickening (the first fetal movements felt by the mother; 16–20 weeks)»)"""
    root.smooth()        # one text piece where the app's marks were unwrapped
    for node in list(root.find_all(string=True)):
        if not node.strip():
            continue
        if node.find_parent(HW_SKIP_TAGS) is not None or any(set(x.get('class') or []) & HW_SKIP_CLS for x in node.parents if isinstance(x, Tag)):
            continue
        td = node.find_parent('td')
        tr = td.find_parent('tr') if td is not None else None
        if tr is not None and len(tr.find_all(['td', 'th'], recursive=False)) > 3:
            continue
        block = node.find_parent(['p', 'li', 'td', 'div'])
        ctx = (tr if tr is not None else block).get_text(' ').lower() if block is not None else ''
        txt = str(node)
        out, last, changed = [], 0, False
        for m in HW_RE.finditer(txt):
            i = HW_OF.get(m.group(1).lower().replace('’', "'"))
            if i is None or i in seen:
                continue
            mean = HW[i][1]
            after = txt[m.end():]
            if len(after.strip()) < 40:
                after += hw_follow(node, block)
            st = hw_stems(mean)
            why, into = '', None
            br = re.match(r'^(\s*)\(([^()]*)', after)
            if br:
                if st & hw_stems(br.group(2)[:80]):
                    why = 'explained in the bracket after it'
                elif m.end() + len(br.group(1)) < len(txt) and txt[m.end() + len(br.group(1))] == '(':
                    into = m.end() + len(br.group(1)) + 1          # the bracket is in this text piece: the meaning opens it
                else:
                    why = 'a bracket follows it'
            elif HW_EXPLAINED.match(after):
                why = 'explained after it'
            elif re.match(r'^\s*[:=–—-]', after) and st & hw_stems(after[:80]):
                why = 'explained after it'
            elif td is not None and td.find_previous_sibling(['td', 'th']) is None and len(tr.find_all(['td', 'th'], recursive=False)) > 1 \
                    and len(ctx) - len(td.get_text(' ')) > 30:
                why = 'row label explained by its row'
            else:
                keys = [w for w in re.findall(r'[a-z]{4,}', mean.lower()) if w not in HW_STOP]
                if keys and sum(w in ctx for w in keys) >= max(2, len(keys) * 0.6):
                    why = 'meaning already in the block'
            if why:
                seen.add(i)
                HW_SKIP.append((ch, HW[i][0][0], why, (txt[max(0, m.start() - 60):m.end()] + after[:40]).replace('\n', ' ')))
                continue
            before = ''
            for x in node.previous_elements:
                if x is block:
                    break
                if isinstance(x, NavigableString):
                    before = str(x) + before
            before += txt[:m.start()]
            if before.count('(') > before.count(')'):
                continue
            seen.add(i)
            HW_USED.append((ch, HW[i][0][0], (before[-70:] + '[' + m.group(1) + ']' + after[:50]).replace('\n', ' ')))
            if into is not None:
                out.append(html.escape(txt[last:into], quote=False))
                out.append('%s; ' % html.escape(mean, quote=False))
                last = into
            else:
                out.append(html.escape(txt[last:m.end()], quote=False))
                out.append(' <span class="abx">(%s)</span>' % html.escape(mean, quote=False))
                last = m.end()
            changed = True
        if changed:
            out.append(html.escape(txt[last:], quote=False))
            node.replace_with(BeautifulSoup(''.join(out), 'html.parser'))

def ab_used(body_text):
    """the abbreviations the printed text uses (a plural LFTs is filed under LFT)"""
    used = {}
    for m in AB_RE.finditer(body_text):
        tok, pl = m.group(1), m.group(2)
        if pl and not tok[-1].isupper():
            continue
        used[tok] = AB[tok]
    # one entry for the forms of one abbreviation (HCO₃ and HCO₃⁻, PCO₂ and PCO2)
    out, seen = [], set()
    for k in sorted(used, key=lambda k: (sortkey(k), k)):
        key = (re.sub(r'[^A-Za-z]', '', k.translate(str.maketrans('₀₁₂₃₄₅₆₇₈₉', '0123456789'))), used[k][0].lower())
        if key in seen:
            continue
        seen.add(key)
        out.append((k, used[k]))
    return out


# ---------------------------------------------------------------- the book's lists -----------------------------------------------------
GREEK = {'α': 'a', 'β': 'b', 'γ': 'g', 'δ': 'd', 'µ': 'm', 'μ': 'm'}


def sortkey(k):
    """alphabetical order that files β-hCG under B and ignores case, hyphens and brackets"""
    k = ''.join(GREEK.get(c, c) for c in k)
    return re.sub(r'[^a-z0-9 ]', '', k.lower())


def lettered(items, fmt):
    """entries grouped under their first letter (A, B, C …)"""
    out, cur = [], None
    for k, v in items:
        f = sortkey(k)[:1]
        L = f.upper() if f.isalpha() else '#'
        if L != cur:
            out.append('<div class="lt">%s</div>' % L)
            cur = L
        out.append(fmt(k, v))
    return ''.join(out)


BM_STYLE = PRINT_PAL + ';--tb:#5b8fc7;--tbl:#e6eff9;--tbline:#a9bccf'


def ab_section(used):
    def fmt(k, v):
        mean = v[0] if len(v) == 1 else '; '.join('%d. %s' % (i, x) for i, x in enumerate(v, 1))
        mean = mean[:1].upper() + mean[1:]
        return '<div class="ge"><b>%s</b><span>%s</span></div>' % (html.escape(k), html.escape(mean))
    return ('<section class="chap bm" data-head="Abbreviations" style="%s"><article class="topic" data-tp="Abbreviations">'
            '<div class="tt bm"><b>Abbreviations</b></div>'
            '<div class="tsub">Each abbreviation is also written in full the first time it appears in a chapter.</div>'
            '<div class="abl">%s</div></article></section>') % (BM_STYLE, lettered(used, fmt))


def gl_table():
    """content/glossary.txt: [(forms, term as printed, explanation)]"""
    out = []
    for line in open(os.path.join(ROOT, 'content', 'glossary.txt'), encoding='utf-8'):
        if line.startswith('#') or '|' not in line:
            continue
        k, v = line.split('|', 1)
        forms = [x.strip() for x in k.split(' / ') if x.strip()]
        if forms and v.strip():
            out.append((forms, forms[0], v.strip()))
    return out


def gl_entry(term, mean):
    """one glossary entry as a plain sentence (Obstetrics print book): «for example», «more than», «weeks»"""
    d = mean.strip()
    for a, b in ((r'\be\.g\.,?\s*', 'for example '), (r'\bi\.e\.,?\s*', 'that is, '), (r'\s+>\s*', ' more than '), (r'\s+<\s*', ' less than '),
                 (r'\s*→\s*', ' leads to '), (r'\s+=\s+', ': ')):
        d = re.sub(a, b, d)
    d = d[:1].upper() + d[1:]
    if not d.endswith('.'):
        d += '.'
    return term[:1].upper() + term[1:], d


def ch_glossary(entries, ch):
    items = sorted(entries.items(), key=lambda x: sortkey(x[0]))
    return ('<article class="topic glo" data-tp="Glossary %d"><div class="tt bm glo"><b>Glossary<small>Chapter %d</small></b></div>'
            '<div class="tsub">The medical words that first appear in this chapter, each with a short explanation; a word explained in an '
            'earlier chapter is in that chapter\'s glossary.</div>'
            '<div class="gll">%s</div></article>' % (ch, ch, lettered(items, lambda k, v: '<div class="ge"><b>%s</b> %s</div>' % (html.escape(k), html.escape(v)))))


# ---------------------------------------------------------------- page ----------------------------------------------------------------------
CSS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'print.css'), encoding='utf-8').read().replace('{{FONTS}}', FONTS)
if os.environ.get('EXTRACSS'):            # a trial style sheet laid over print.css (to compare page counts)
    CSS += open(os.environ['EXTRACSS'], encoding='utf-8').read()


def build(chs):
    parts()
    ab_init()
    hw_init()
    os.makedirs(OUT, exist_ok=True)
    body, alltext = [], []
    # the whole first edition is always made (the abbreviations are found in book order); only the chapters asked for are written
    for ch in BOOK['chapters']:
        if ch.get('edition') and ch.get('edition') != 1:
            continue
        osce = ch['no'] in CFG.get('osce', [])
        if (PART == 'main' and osce) or (PART == 'osce' and not osce):
            continue
        cno = (OSCE_NO or ch['no']) if PART == 'osce' else ch['no']
        tops = [topic_html(ch, '%d.%d' % (cno, k + 1), t) for k, t in enumerate(ch['topics'])]
        soup = BeautifulSoup('<div id="chx">%s</div>' % '\n'.join(tops), 'html.parser')
        root = soup.find(id='chx')
        expand_first(root, ch['no'])
        hard_first(root, ch['no'])
        text = html.unescape(root.get_text(' '))
        alltext.append(text)
        if ch['no'] not in chs:
            continue
        head = 'Chapter %d · %s' % (cno, CFG['subject'] if PART == 'osce' else ch['title'])
        body.append('<section class="chap c%d" data-head="%s" data-ch="%d" style="%s">%s%s</section>' % (
            ch['no'], html.escape(head), cno, palette(chcol(ch)), opener(ch),
            root.decode_contents()))
    ab = ab_section(ab_used('\n'.join(alltext))) if PART != 'osce' else ''    # the OSCE book spells every abbreviation out at its first use
    # the abbreviations open the book, before chapter 1 (Obstetrics print book, owner, 2 Dec 2026)
    doc = '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>%s</title><style>%s</style></head><body>%s%s</body></html>' % (
        CFG['name'], CSS, ab, '\n'.join(body))
    doc = flatten_alpha(doc)
    doc = doc.replace('✕', '×').replace('▬', '■')    # (not in the print fonts: Chrome would set them in a Type 3 font)
    name = os.environ.get('OUTNAME') or CFG['stem'] + ('_osce' if PART == 'osce' else '') + '.html'
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        f.write(doc)
    flat('content/print/smra-mark.webp')
    json.dump({'used': HW_USED, 'skipped': HW_SKIP}, open(os.path.join(OUT, 'hardwords_used.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(name + ': chapters', chs, '·', len(doc) // 1024, 'kB · very difficult words explained', len(HW_USED))


if __name__ == '__main__':
    build([int(x) for x in sys.argv[1:]] or [c['no'] for c in BOOK['chapters'] if not c.get('edition') or c.get('edition') == 1])
