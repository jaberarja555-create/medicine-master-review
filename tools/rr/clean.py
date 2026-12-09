"""Rapid Review wording (owner, 9 Dec 2026: "we don't need to say what older guideline or things no longer use, remove them"):
facts and traps about earlier guidelines or outdated practice are dropped; "no longer advised/used/recommended" becomes "not …".
Runs over every content/rr/*.json (called by /home/user/medbuild.sh before the build, and safe to run again)."""
import json, glob, os, re
D = os.path.join(os.path.dirname(__file__), '..', '..', 'content', 'rr')
DROP = re.compile(r'outdated|earlier guideline|earlier guidance|earlier teaching|earlier definition|former regimen|older (cut|threshold|rule)|old (XDR|threshold|definition)|is incorrect', re.I)
def fix(t):
    return re.sub(r'\bno longer\b(?= (advised|used|recommended|required|first choice|routine|needed|given))', 'not', t)
for f in glob.glob(os.path.join(D, '*.json')):
    d = json.load(open(f)); o = json.dumps(d, ensure_ascii=False)
    for sec in d.get('f', []):
        sec[1] = ' · '.join(fix(x) for x in sec[1].split(' · ') if not DROP.search(x))
        if len(sec) > 2:
            for k in ('tr', 'sc'):
                if k in sec[2]:
                    sec[2][k] = [fix(x) for x in sec[2][k] if not DROP.search(x)]
                    if not sec[2][k]: del sec[2][k]
            if not sec[2]: sec.pop()
    if json.dumps(d, ensure_ascii=False) != o:
        json.dump(d, open(f, 'w'), ensure_ascii=False, indent=1); print('cleaned', os.path.basename(f))
