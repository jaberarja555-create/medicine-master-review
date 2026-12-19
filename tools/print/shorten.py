"""print-only short texts: helpers used while writing content/print/short/<id>.html (the app text is never changed)
  load(id)            the short text if it exists, else the app topic
  rep(s, pairs)       exact old → new replacements (each old must be found once)
  dropfig(s, imgs)    removes the figures showing these picture files and numbers the remaining figures again
  save(id, s)"""
import os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'content')
def load(tid):
    p = os.path.join(ROOT, 'print', 'short', tid + '.html')
    return open(p if os.path.exists(p) else os.path.join(ROOT, 'topics', tid + '.html'), encoding='utf-8').read()
def rep(s, pairs):
    for a, b in pairs:
        n = s.count(a)
        if n != 1: print('SKIPPED, found %d times: %s' % (n, a[:90])); continue
        s = s.replace(a, b)
    return s
def dropfig(s, imgs):
    for im in imgs:
        s, n = re.subn(r'<figure class="nbfig[^"]*"><img src="img/%s"[^>]*>.*?</figure>' % re.escape(im), '', s, flags=re.S)
        if n != 1: raise SystemExit('figure not found once: ' + im)
    nums = re.findall(r'<b>Figure (\d+\.\d+)\.(\d+)</b>', s)
    old = ['%s.%s' % x for x in nums]
    for k, o in enumerate(old):
        s = s.replace('Figure %s<' % o, 'Figure @%s.%d<' % (o.rsplit('.', 1)[0], k + 1), 1)
        s = s.replace('Figure %s ' % o, 'Figure @%s.%d ' % (o.rsplit('.', 1)[0], k + 1))
    return s.replace('Figure @', 'Figure ')
def save(tid, s):
    p = os.path.join(ROOT, 'print', 'short', tid + '.html'); open(p, 'w', encoding='utf-8').write(s)


def _plain(x):
    import html as H
    return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', x))).lower().strip()
def _callouts(s, kinds):
    out = []
    for m in re.finditer(r'<div class="nbx (%s)">' % '|'.join(kinds), s):
        i = m.start(); depth = 0
        for t in re.finditer(r'<(/?)div\b[^>]*>', s[i:]):
            depth += -1 if t.group(1) else 1
            if depth == 0: out.append((i, i + t.end())); break
    return out
def _dup(unit, rest, bigr):
    """a unit repeats the topic when every number and bold phrase in it, and most of its word pairs, are found in the rest"""
    p = _plain(unit)
    for n in re.findall(r'\d+(?:[.,]\d+)?', p):
        if not re.search(r'(?<![\d.])%s(?![\d.])' % re.escape(n), rest): return False
    for b in re.findall(r'<b>(.*?)</b>', unit, re.S):
        k = _plain(b)
        if k and k not in ('not', 'no', 'all', 'never', 'only', 'except') and k not in rest: return False
    w = re.findall(r'[a-z0-9]+', p); pairs = [(a, b) for a, b in zip(w, w[1:]) if len(a) > 2 or len(b) > 2]
    if len(pairs) < 3: return False
    return sum(1 for x in pairs if x in bigr) / len(pairs) >= bigr_min
bigr_min = 0.7
def prunecall(s, kinds=('trap', 'dist', 'next', 'cau'), keypoint=True, verbose=False):
    """print: callout lines (or whole one-paragraph callouts) that only repeat the topic text go; a callout left empty goes"""
    body = re.sub(r'<aside>.*?</aside>', '', s, flags=re.S)
    ks = list(kinds) + (['pat'] if keypoint else [])
    boxes = _callouts(s, ks)
    rest = body
    for a, b in reversed(_callouts(body, ks)): rest = rest[:a] + rest[b:]
    rest = _plain(rest); w = re.findall(r'[a-z0-9]+', rest); bigr = set(zip(w, w[1:]))
    for a, b in reversed(boxes):
        box = s[a:b]
        lab = re.match(r'<div class="nbx \w+"><span>(.*?)</span>', box)
        if lab and 'Mnemonic' in lab.group(1): continue
        lis = re.findall(r'<li>.*?</li>', box, re.S)
        if lis:
            keep = [li for li in lis if not _dup(li, rest, bigr)]
            if verbose: [print('  drop li:', _plain(li)[:110]) for li in lis if li not in keep]
            if not keep: s = s[:a] + s[b:]
            elif len(keep) < len(lis):
                for li in lis:
                    if li not in keep: box = box.replace(li, '', 1)
                s = s[:a] + box + s[b:]
        else:
            inner = re.sub(r'^<div class="nbx \w+"><span>.*?</span>', '', box, flags=re.S)
            if _dup(inner, rest, bigr):
                if verbose: print('  drop box:', _plain(inner)[:110])
                s = s[:a] + s[b:]
    return s
