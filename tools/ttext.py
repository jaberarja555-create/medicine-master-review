"""Compact plain text of a topic (for writing flashcards and questions): section titles, paragraphs, table rows, callouts."""
import re, sys, html
for tid in sys.argv[1:]:
    s = open(f'content/topics/{tid}.html').read()
    s = re.sub(r'<svg.*?</svg>|<figure.*?</figure>|<colgroup>.*?</colgroup>', '', s, flags=re.S)
    s = re.sub(r'<div class="nbhd"><span class="nbn"></span>(.*?)</div>', r'\n## \1\n', s)
    s = re.sub(r'<div class="nbb">(.*?)</div>', r'\n# \1\n', s)
    s = re.sub(r'<h4>(.*?)</h4>', r'\n### \1\n', s)
    s = re.sub(r'<tr>', '\n| ', s); s = re.sub(r'</t[dh]>', ' | ', s)
    s = re.sub(r'<li>', '\n- ', s); s = re.sub(r'<p[^>]*>', '\n', s)
    s = re.sub(r'<div class="nbx [a-z]+"><span>(.*?)</span>', r'\n[\1] ', s)
    s = re.sub(r'<[^>]+>', '', s); s = html.unescape(s)
    s = re.sub(r'[ \t]+', ' ', s); s = re.sub(r'\n\s*\n+', '\n', s)
    print(f'===== {tid}\n{s.strip()}')
