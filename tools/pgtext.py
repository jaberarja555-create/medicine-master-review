import re,sys
h=open('docs/index.html').read()
for n in sys.argv[1:]:
    i=h.find('id="p%s"'%n); j=h.find('<section',i+10)
    s=re.sub(r'<[^>]+>',' ',h[i:j]); s=re.sub(r'\s+',' ',s)
    print(n,':',s[:int(400)],' ... ',s[-300:]); print()
