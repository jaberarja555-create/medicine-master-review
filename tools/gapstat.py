"""Summarise tools/gaps.js output: mid-topic pages with big gaps (run: node tools/gaps.js > /tmp/g.txt; python3 tools/gapstat.py /tmp/g.txt)."""
import re, json, sys
h = open('docs/index.html', encoding='utf8').read()
pages = json.loads(re.search(r'"pages":\s*(\[.*?\])\s*,\s*"', h, re.S).group(1))
topic = {p['id']: p.get('topic') for p in pages}
g = dict(x.split(':') for x in open(sys.argv[1]).read().split())
ids = [p['id'] for p in pages if p.get('topic') and p['id'] in g]
mid = [(pid, topic[pid], int(g[pid])) for i, pid in enumerate(ids) if i + 1 < len(ids) and topic[ids[i + 1]] == topic[pid]]
big = [x for x in mid if x[2] >= 200]
print(f'pages {len(ids)} · mid-topic {len(mid)} · median gap {sorted(x[2] for x in mid)[len(mid)//2]} · >=200 px: {len(big)}')
print(big)
