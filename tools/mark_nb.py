"""Mark every topic that has a file as new-design (nb). Medicine book: all topics are written in the new design."""
import json
from pathlib import Path
R = Path(__file__).resolve().parent.parent
b = json.loads((R / 'content/book.json').read_text())
n = 0
for ch in b['chapters']:
    for t in ch['topics']:
        if (R / 'content/topics' / f"{t['id']}.html").exists():
            n += not t.get('nb'); t['nb'] = True
(R / 'content/book.json').write_text(json.dumps(b, ensure_ascii=False, indent=1))
print('marked', n)
