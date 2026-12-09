import re,json,sys
h=open('docs/index.html').read()
pages=json.loads(re.search(r'"pages":\s*(\[.*?\])\s*,\s*"',h,re.S).group(1))
for t in sys.argv[1:]:
    print(t,[p['id'][1:] for p in pages if p.get('topic')==t])
