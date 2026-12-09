"""Shared helper for the chapter files of tools/levels (Surgery, 12 Nov 2026, as in Obstetrics and Pediatrics).

A chapter file gives
  LV   = {topic: 'digits'}                 one level per card, in order (1 easy, 2 medium, 3 hard)
  REW  = {topic: {card index: (question or None, answer or None)}}   cards reworded into complete sentences
  DROP = {topic: [card index, ...]}        exact duplicates left out (optional)
  QLV  = {topic: 'digits'}                 one level per question, in order
  QREW = {topic: {question index: dict(q=..., o=[...], e=...)}}      optional rewording of a question
and calls make() to turn them into CARDS and QS for tools/levels/apply.py. Facts, numbers and doses are not changed."""
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'content')


def make(LV, REW, QLV, QREW=None, DROP=None):
    QREW, DROP = QREW or {}, DROP or {}
    cards, qs = {}, {}
    for t, digits in LV.items():
        old = json.load(open(os.path.join(R, 'decks', t + '.json')))
        if any(len(c) > 3 for c in old):
            continue
        assert len(digits) == len(old), (t, 'levels', len(digits), 'cards', len(old))
        out = []
        for i, c in enumerate(old):
            if i in DROP.get(t, []):
                continue
            q, a = REW.get(t, {}).get(i, (None, None))
            out.append((i, c[0], q or c[1], a or c[2], int(digits[i])))
        cards[t] = out
    for t, digits in QLV.items():
        old = json.load(open(os.path.join(R, 'qbank', t + '.json')))
        assert len(digits) == len(old), (t, 'levels', len(digits), 'questions', len(old))
        qs[t] = {i: dict(d=int(digits[i]), **QREW.get(t, {}).get(i, {})) for i in range(len(old))}
    return cards, qs
