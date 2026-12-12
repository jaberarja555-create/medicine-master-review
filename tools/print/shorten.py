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
