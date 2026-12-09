"""Give every topic file one <page> whose sub is the topic's description from book.json (one flowing source per topic)."""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent
b = json.loads((R / 'content/book.json').read_text())
for ch in b['chapters']:
    for t in ch['topics']:
        p = R / 'content/topics' / f"{t['id']}.html"
        if not p.exists(): continue
        s = p.read_text()
        s = re.sub(r'\s*</page>\s*<page [^>]*>\s*', '\n', s)
        sub = t.get('sub', t['title']).replace('"', "'")
        s = re.sub(r'<page sub="[^"]*"', f'<page sub="{sub}"', s, count=1)
        p.write_text(s)
print('ok')
