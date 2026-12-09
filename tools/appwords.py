# Lists text in book pages that exactly matches an app word (src/v2.lang.js T_AR); the language layer would translate it.
import re,html
from collections import Counter
src=open('src/v2.lang.js').read()
m=re.search(r'var T_AR=\{(.*?)\};',src,re.S)
keys={k.lower() for k in re.findall(r'"((?:[^"\\]|\\.)*)":',m.group(1))}
d=open('docs/index.html').read()
i=d.find('bookPagesTxt'); j=d.find('</script>',i); b=d[i:j]
c=Counter()
for t in re.findall(r'>([^<>]+)<',b):
    s=html.unescape(t).strip().strip(';,.:').strip().lower()
    if s in keys: c[s]+=1
print(c)
