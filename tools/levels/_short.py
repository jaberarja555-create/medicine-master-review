"""Short form of a chapter file: D = {topic: [(level, question or None, answer or None), ...]} lists every card in its old order
(None keeps the old wording; a row that is None drops a duplicate card); QL = {topic: 'one level digit per question'}; QR = {topic: {index: dict(q=, o=, e=)}} rewords a question.
build(D, QL, QR) returns CARDS and QS in the form tools/levels/apply.py reads."""
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'content')


def build(D, QL, QR=None):
    CARDS, QS = {}, {}
    for t, rows in D.items():
        old = json.load(open(os.path.join(R, 'decks', t + '.json')))
        if any(len(c) > 3 for c in old):
            continue
        assert len(rows) == len(old), (t, len(rows), len(old))
        CARDS[t] = [(i, c[0], r[1] or c[1], r[2] or c[2], r[0]) for i, (c, r) in enumerate(zip(old, rows)) if r]
    for t, digits in QL.items():
        n = len(json.load(open(os.path.join(R, 'qbank', t + '.json'))))
        assert len(digits) == n, (t, len(digits), n)
        QS[t] = {i: dict(d=int(x), **((QR or {}).get(t, {}).get(i, {}))) for i, x in enumerate(digits)}
    return CARDS, QS
