"""Helper for writing Rapid Review cards: S(title, [facts], sc=[...], tr=[...]); card(id, lead, [S...])."""
import json, os
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'content', 'rr')
def S(title, facts, sc=None, tr=None):
    x = [title, ' · '.join(facts)]
    e = {}
    if sc: e['sc'] = sc
    if tr: e['tr'] = tr
    if e: x.append(e)
    return x
def card(tid, lead, secs):
    os.makedirs(OUT, exist_ok=True)
    json.dump({'lead': lead, 'f': secs}, open(os.path.join(OUT, tid + '.json'), 'w'), ensure_ascii=False, indent=1)
