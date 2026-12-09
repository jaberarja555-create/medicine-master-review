"""Write a topic's flashcards (content/decks/<id>.json) and questions (content/qbank/<id>.json) and check them.
cards: [(section, question, answer, level 1–3)]; qs: [(stem, [5 options], answer index, explanation, link text from the topic, level)]."""
import json, os, re, subprocess, random
R = os.path.join(os.path.dirname(__file__), '..', '..')
def norm(s): return re.sub(r'\s+', ' ', s).lower().strip()
def put(tid, cards, qs):
    import html as H
    raw = open(os.path.join(R, 'content', 'topics', tid + '.html')).read()
    txt = re.sub(r'\s+([,;:.)])', r'\1', re.sub(r'\(\s+', '(', norm(H.unescape(re.sub(r'<[^>]+>', ' ', raw)))))
    seen = set()
    for c in cards:
        assert len(c) == 4 and c[3] in (1, 2, 3), c
        assert c[1] not in seen, c[1]; seen.add(c[1])
    out = []
    for q in qs:
        stem, o, a, e, k, d = q
        assert len(o) == 5 and len(set(o)) == 5 and 0 <= a < 5 and d in (1, 2, 3), stem
        if re.sub(r'\s+([,;:.)])', r'\1', norm(k)) not in txt: print(f'  {tid}: link text not in topic: {k!r}')
        rnd = random.Random(stem)            # options in a fixed shuffled order, so the answers are spread over A–E
        idx = list(range(5))
        if not all(re.match(r'(Below |Over |Under )?[\d.]', x) for x in o): rnd.shuffle(idx)   # numbers stay in order
        o2 = [o[i] for i in idx]; a2 = idx.index(a)
        out.append({'q': stem, 'o': o2, 'a': a2, 'e': e, 'k': k, 's': 'new', 'd': d})
    os.makedirs(os.path.join(R, 'content', 'decks'), exist_ok=True); os.makedirs(os.path.join(R, 'content', 'qbank'), exist_ok=True)
    json.dump([list(c) for c in cards], open(os.path.join(R, 'content', 'decks', tid + '.json'), 'w'), ensure_ascii=False, indent=0)
    qf = os.path.join(R, 'content', 'qbank', tid + '.json')
    keep = [q for q in json.load(open(qf)) if q.get('x')] if os.path.exists(qf) else []   # case questions added by tools/qc/x*.py stay
    json.dump(out + keep, open(qf, 'w'), ensure_ascii=False, indent=0)
    ans = [q['a'] for q in out]
    print(f'{tid}: {len(cards)} cards, {len(qs)} questions, answer positions {[ans.count(i) for i in range(5)]}')


def add(tid, qs):
    """Case-based questions added to a topic (tools/qc/x<chapter>.py, owner 9 Dec 2026: "make the question bank bigger").
    Same tuple as put(); they are kept in content/qbank/<id>.json with "x": 1, so re-running put() or add() never loses or doubles them."""
    import html as H
    raw = open(os.path.join(R, 'content', 'topics', tid + '.html')).read()
    txt = re.sub(r'\s+([,;:.)])', r'\1', re.sub(r'\(\s+', '(', norm(H.unescape(re.sub(r'<[^>]+>', ' ', raw)))))
    qf = os.path.join(R, 'content', 'qbank', tid + '.json')
    base = [q for q in json.load(open(qf)) if not q.get('x')]
    stems = {norm(q['q']) for q in base}
    out = []
    for stem, o, a, e, k, d in qs:
        assert len(o) == 5 and len(set(o)) == 5 and 0 <= a < 5 and d in (1, 2, 3), stem
        assert norm(stem) not in stems, stem; stems.add(norm(stem))
        if re.sub(r'\s+([,;:.)])', r'\1', norm(k)) not in txt: print(f'  {tid}: link text not in topic: {k!r}')
        rnd = random.Random(stem); idx = list(range(5))
        if not all(re.match(r'(Below |Over |Under )?[\d.]', x) for x in o): rnd.shuffle(idx)
        out.append({'q': stem, 'o': [o[i] for i in idx], 'a': idx.index(a), 'e': e, 'k': k, 's': 'new', 'd': d, 'x': 1})
    json.dump(base + out, open(qf, 'w'), ensure_ascii=False, indent=0)
    print(f'{tid}: +{len(out)} case questions (levels {[sum(q["d"] == l for q in out) for l in (1, 2, 3)]}), total {len(base) + len(out)}')
