#!/usr/bin/env python3
"""Front pages of the book in the new poster design (owner, 12 Nov 2026: "Pediatrics and Surgery still have the old design at the
beginning of the book: authors, reviewers, about this edition, how to use").

Writes content/authors.html, about.html, reviewers.html, howto-app.html, howto-tools.html and references.html (same pages and page
numbers as before), and the CSS block between /* fp:start */ and /* fp:end */ in src/app.css. The same file runs in Pediatrics and Surgery
(the book is found from content/book.json). A poster sent by the owner (content/img/ab_<name>.jpg listed in OWNER below) is shown as the
whole page instead of the generated design. After `python3 build.py`, `node tools/frontshots.js <served build>` makes the pictures the
About tiles open (content/img/ab_*.jpg, thumbnails abt_*.jpg).
Run: python3 tools/frontpages.py && python3 build.py
"""
import json, re, pathlib, html

ROOT = pathlib.Path(__file__).resolve().parent.parent
C = ROOT / 'content'
book = json.loads((C / 'book.json').read_text())
PED = book['subject'].lower().startswith('pediatric')

BK = {
    True: dict(name='Pediatric Master Review', ar='طب الأطفال', cover='cover5.jpg', subj='طب الأطفال',
               deep='#0E472C', pri='#1E7A4C', sel='#D5EEDF', bg='#F0F7F3', bd='#CFE4D7', gold='#C9A24A',
               series_line='وكتاب <b class="en">Pediatric Master Review</b> هو كتاب طب الأطفال في السلسلة، بعد كتابي النساء والتوليد والجراحة.',
               teach='طب الأطفال'),
    False: dict(name='Surgery Master Review', ar='الجراحة', cover='cover4.jpg', subj='الجراحة',
                deep='#092A46', pri='#1768B3', sel='#D6E7F6', bg='#EFF6FB', bd='#CFE0EE', gold='#C9A24A',
                series_line='وكتاب <b class="en">Surgery Master Review</b> هو كتاب الجراحة في السلسلة، بعد كتاب النساء والتوليد.',
                teach='الجراحة'),
}[PED]
# posters sent by the owner: shown as the whole page (Surgery references, 12 Nov 2026)
OWNER = {k: f'ab_{k}.jpg' for k in ('authors', 'reviewers', 'edition', 'howto', 'tools', 'refs')
         if (C / 'img' / f'owner_ab_{k}.jpg').exists()}

ed1 = [c for c in book['chapters'] if not c.get('edition')]
ids = [t['id'] if isinstance(t, dict) else t for c in ed1 for t in c.get('topics', [])]
HASDR = 'drugs' in ids  # Surgery archived its drugs chapter for the House Officer handbook (owner, 14 Nov 2026)
ncards = nq = 0
for i in ids:
    for d, kind in ((C / 'decks' / f'{i}.json', 'c'), (C / 'qbank' / f'{i}.json', 'q')):
        if d.exists():
            v = json.loads(d.read_text())
            n = len(v if isinstance(v, list) else v.get('cards', v.get('q', [])))
            if kind == 'c':
                ncards += n
            else:
                nq += n


def num(n):
    return f'{n:,}'


# ---------- small line icons (24 × 24, stroke = currentColor) ----------
P = {
    'book': '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z"/><path d="M4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5"/>',
    'q': '<circle cx="12" cy="12" r="9"/><path d="M9.5 9a2.5 2.5 0 1 1 3.5 2.3c-.7.3-1 .9-1 1.7"/><circle cx="12" cy="17" r=".6" fill="currentColor"/>',
    'cards': '<rect x="3" y="6" width="13" height="15" rx="2"/><path d="M8 3h11a2 2 0 0 1 2 2v13"/>',
    'video': '<rect x="2.5" y="5" width="15" height="14" rx="2"/><path d="M17.5 10l4-2.5v9l-4-2.5"/>',
    'slides': '<rect x="3" y="4" width="18" height="12" rx="1.5"/><path d="M12 16v4M8 20h8"/>',
    'note': '<path d="M5 3h10l4 4v14H5z"/><path d="M15 3v4h4M8 12h8M8 16h6"/>',
    'chart': '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    'pen': '<path d="M15.5 4.5l4 4L8 20l-5 1 1-5z"/><path d="M13 7l4 4"/>',
    'marker': '<path d="M14 4l6 6-8 8H8v-4z"/><path d="M4 22h16"/>',
    'text': '<path d="M5 6V4h14v2M12 4v16M9 20h6"/>',
    'page': '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M12 9v6M9 12h6"/>',
    'undo': '<path d="M9 14L4 9l5-5"/><path d="M4 9h10a6 6 0 0 1 0 12h-3"/>',
    'zoom': '<circle cx="11" cy="11" r="7"/><path d="M21 21l-5-5M11 8v6M8 11h6"/>',
    'full': '<path d="M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5"/>',
    'bm': '<path d="M6 3h12v18l-6-4-6 4z"/>',
    'hl': '<path d="M3 21h18"/><rect x="6" y="5" width="12" height="11" rx="1.5" fill="currentColor" opacity=".25"/><path d="M9 9h6M9 12h4"/>',
    'ul': '<path d="M7 4v7a5 5 0 0 0 10 0V4M5 21h14"/>',
    'check': '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.8 2.8L16.5 9"/>',
    'star': '<path d="M12 3l2.7 5.6 6.1.8-4.5 4.2 1.1 6-5.4-2.9-5.4 2.9 1.1-6L3.2 9.4l6.1-.8z"/>',
    'search': '<circle cx="11" cy="11" r="7"/><path d="M21 21l-5-5"/>',
    'sync': '<path d="M20 11a8 8 0 0 0-14.3-4.9L4 8"/><path d="M4 3v5h5M4 13a8 8 0 0 0 14.3 4.9L20 16"/><path d="M20 21v-5h-5"/>',
    'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    'phone': '<rect x="6" y="2.5" width="12" height="19" rx="2.5"/><path d="M11 18.5h2"/>',
    'home': '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/>',
    'list': '<path d="M8 6h13M8 12h13M8 18h13"/><circle cx="4" cy="6" r="1"/><circle cx="4" cy="12" r="1"/><circle cx="4" cy="18" r="1"/>',
    'shield': '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    'copy': '<circle cx="12" cy="12" r="9"/><path d="M15 9.5a4 4 0 1 0 0 5"/>',
    'heart': '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
    'wa': '<path d="M4 20l1.3-4A8 8 0 1 1 8 18.8z"/><path d="M9 9.5c.3 2 2 4 4.5 4.8l1.2-1.2 2 .9c-.2 1.3-1.3 2-2.5 1.8-3.3-.5-6-3.2-6.5-6.5-.2-1.2.5-2.3 1.8-2.5l.9 2z"/>',
    'uni': '<path d="M3 9l9-5 9 5-9 5z"/><path d="M6 11v5c3 2 9 2 12 0v-5"/>',
    'pill': '<rect x="3" y="8" width="18" height="8" rx="4" transform="rotate(-35 12 12)"/><path d="M9.5 8.5l5 7"/>',
    'steth': '<path d="M6 3v6a5 5 0 0 0 10 0V3"/><path d="M11 14v2a4 4 0 0 0 8 0v-2"/><circle cx="19" cy="12" r="2"/>',
    'bolt': '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    'eye': '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    'link': '<path d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1 1"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1-1"/>',
    'layers': '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
    'clip': '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V3h6v1M8.5 10l1.5 1.5 3-3M8.5 16l1.5 1.5 3-3"/>',
    'bed': '<path d="M2 12h15a3 3 0 0 1 3 3v1H2z"/><circle cx="6" cy="19" r="1.6"/><circle cx="17" cy="19" r="1.6"/><circle cx="18" cy="8" r="2.2"/><path d="M4 12V9"/>',
    'drip': '<rect x="7" y="2.5" width="10" height="11" rx="2"/><path d="M7 9h10M12 13.5V17M12 17c0 2 1 3 3 3M12 17c0 2-1 3-3 3"/>',
    'gut': '<path d="M8 3c-3 0-4 2-4 4s2 3 4 3h8c2 0 4 1 4 3s-2 3-4 3H8c-2 0-4 1-4 3s1 2 4 2h4"/>',
    'leaf': '<path d="M5 19c0-9 6-14 15-14 0 9-5 15-14 15"/><path d="M5 19c3-4 6-6 10-8"/>',
}


def ic(k, cls='fp-i'):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{P[k]}</svg>'


LANG = 'ar'   # the page being written: every front page is made in Arabic and in English (owner, 16 Nov 2026: "the language according to the
               # chosen language"); the app shows the one that matches html[data-lang]


def L(ar, en):
    return en if LANG == 'en' else ar


def head(ar, en, pill=True, sub='', side='', sub_en=''):
    big, small = (en, '') if LANG == 'en' else (ar, en)
    s = (f'<div class="fp-hd{" fp-hd2" if side else ""}">{side}<div class="fp-hdt">'
         f'<div class="fp-ser"><span>Student Master Note Series</span></div>'
         f'<h1 class="fp-t">{big}</h1>' + (f'<div class="fp-en"><span>{small}</span></div>' if small else ''))
    if pill:
        s += f'<div class="fp-pill">{BK["name"]}</div>'
    sb = sub_en if LANG == 'en' else sub
    if sb:
        s += f'<p class="fp-sub">{sb}</p>'
    return s + '</div></div>'


def hpill(t, k=None):
    return f'<div class="fp-h"><span>{ic(k) if k else ""}{t}</span></div>'


def sec(t, inner, k=None):
    return f'<div class="fp-sec">{hpill(t, k)}{inner}</div>'


def cover(cls='fp-cov'):
    return f'<div class="{cls}"><img src="img/{BK["cover"]}" alt="{BK["name"]} cover"><i></i></div>'


def wrap(key, body, cls=''):
    if key in OWNER:   # the owner's own poster fills the page
        im = OWNER[key]
        return (f'<div class="fp fpimg" data-fp="{key}"><div class="fpbg" style="background-image:url(img/{im})"></div>'
                f'<img src="img/{im}" alt=""></div>\n')
    if LANG == 'en':
        return f'<div class="fp fpen {cls}" data-fp="{key}" dir="ltr" lang="en">{body}</div>\n'
    return f'<div class="fp {cls}" data-fp="{key}" dir="rtl" lang="ar">{body}</div>\n'


SERIES_EN = (f'<b>{BK["name"]}</b> is the {"pediatrics" if PED else "surgery"} book of the series, after '
             + ('the Obstetrics and Surgery books.' if PED else 'the Obstetrics book.'))


# ---------- 1. authors ----------
def authors():
    b = head('عن المؤلفين', 'About the authors')
    b += ('<div class="fp-au">'
          '<div class="fp-aur">'
          + L('<div class="fp-names"><b>د. عبدالجليل ارجا</b><b>د. العباس عبدالرحمن</b></div>',
              '<div class="fp-names"><b>Dr. Abdaljalil Abdalkareem Arja</b><b>Dr. Alabass Abdulrahman</b></div>') +
          f'{cover()}'
          + L('<p class="fp-cap">خريجا كلية الطب — جامعة شندي<br>مؤسِّسا سلسلة <span class="en">Student Master Note</span></p>',
              '<p class="fp-cap">Graduates of the Faculty of Medicine, University of Shendi<br>Founders of the Student Master Note series</p>') +
          '</div>'
          '<div class="fp-ph"><img src="img/authors.webp" alt="The two authors"></div>'
          '</div>')
    b += sec(L('من نحن', 'Who we are'), L(
        '<div class="fp-c fp-lead"><p>نحن خريجا كلية الطب بجامعة شندي، ومؤسِّسا سلسلة <b class="en">Student Master Note</b>. عشنا سنوات '
        'الدراسة وسهر الليالي قبل الامتحانات، وأدركنا كيف يتشتّت وقت الطالب بين المراجع المطوّلة والملخّصات المتفرقة؛ فقرّرنا أن نُعِدّ '
        f'المرجع الذي تمنّينا أن يكون بين أيدينا حين كنّا طلابًا. {BK["series_line"]}</p></div>',
        '<div class="fp-c fp-lead"><p>We are graduates of the Faculty of Medicine, University of Shendi, and the founders of the '
        '<b>Student Master Note</b> series. We lived the years of study and the long nights before examinations, and we saw how a '
        "student's time is scattered between long textbooks and separate summaries. So we decided to prepare the book we wished we "
        f'had when we were students. {SERIES_EN}</p></div>'))
    g = [(L('رحلة تجمعنا', 'A shared journey'), L(
            'جمعتنا الجامعة، وتوطّدت بيننا صداقة تمتدّ لأكثر من ثماني سنوات، أساسها الاحترام والتقدير المتبادل. نعتزّ بقدرات بعضنا، '
            'ونتكامل في أفكارنا وجهودنا، ونتشارك رؤية واحدة: أن نقدّم علمًا نافعًا يليق بطالب الطب ويعينه في رحلته.',
            "University brought us together, and a friendship of more than eight years grew between us, built on mutual respect. We value "
            "each other's strengths, our ideas and efforts complete each other, and we share one aim: to offer useful knowledge worthy of "
            'the medical student and helpful on the way.')),
         (L('رسالتنا', 'Our mission'), L(
            'نؤمن بأن الفهم يسبق الحفظ، وبأن المعرفة تكتمل حين ترتبط بالممارسة. نسعى إلى تقريب العلم للطالب، وربط المراجع العالمية '
            'بواقع العمل الطبي في السودان، وتوجيه جهده إلى ما ينفعه في دراسته وامتحاناته.',
            'We believe that understanding comes before memorising, and that knowledge is complete only when it is linked to practice. We '
            'aim to bring knowledge closer to the student, to link international references with medical practice in Sudan, and to direct '
            "the student's effort to what helps in study and examinations.")),
         (L('منهجنا في العمل', 'How we work'), L(
            'نراجع المعلومة، وندقّق العبارة، ونعيد تنظيم المحتوى وتصميمه؛ إيمانًا بأن مشاركة العلم مسؤولية، وأن الطالب يستحق أدوات '
            'واضحة ومتقنة. ونرحّب بملاحظات زملائنا وطلابنا وأساتذتنا، ونتعلّم منها لنواصل التطوير.',
            'We check every fact, review every sentence, and reorganise and redesign the content, because sharing knowledge is a '
            'responsibility and students deserve clear, careful tools. We welcome the comments of colleagues, students and teachers, '
            'and learn from them to keep improving.'))]
    b += '<div class="fp-g3">' + ''.join(f'<div class="fp-c"><div class="fp-ct">{t}</div><p>{d}</p></div>' for t, d in g) + '</div>'
    b += sec(L('نيّتنا', 'Our intention'), L(
        '<div class="fp-c fp-in"><p>نسأل الله أن يكون هذا العمل خالصًا لوجهه الكريم، وعلمًا يُنتفع به، وصدقة جارية لنا ولوالدينا '
        'وأساتذتنا. فإن وجدت فيه نفعًا فلا تنسنا من دعوة صالحة، وإن وجدت خطأً فأعِنّا على تصحيحه.</p></div>',
        '<div class="fp-c fp-in"><p>We ask God to accept this work as sincere, to make it beneficial knowledge, and a lasting charity for us, '
        'our parents and our teachers. If you find it useful, remember us in your prayers; if you find an error, help us correct it.</p></div>'))
    return wrap('authors', b)


# ---------- 2. about this edition (with disclaimer, rights and thanks) ----------
def about():
    parts = L(('طب الأطفال العام (النمو والتطور والتطعيم، والتغذية، وحديثو الولادة، والوراثة)، والأمراض المعدية، وأمراض الأجهزة، '
               'والطوارئ والتسمم، والفحص السريري ومحطات OSCE، وأدوية الأطفال وجرعاتها') if PED else (
               'المبادئ العامة، والبطن، والثدي والغدة الدرقية، والجلد والأنسجة الرخوة، ' + ('والفحص السريري ومحطات OSCE، وأدوية الجراحة' if HASDR else 'والفحص السريري ومحطات OSCE')),
              ('general paediatrics (growth, development and immunisation, nutrition, the newborn and genetics), infectious diseases, '
               'the systems, emergencies and poisoning, clinical examination and OSCE stations, and paediatric drugs and doses') if PED else (
               'general principles, the abdomen, the breast and thyroid, skin and soft tissue, and clinical examination and OSCE stations'
               + (', and surgical drugs' if HASDR else '')))
    base = L(('المحتوى مبنيّ على الممارسة المعمول بها في المستشفيات السودانية والبرامج الوطنية، وتمّت مراجعته على أحدث إرشادات منظمة الصحة '
              'العالمية والمراجع المعتمدة في طب الأطفال.') if PED else (
              'المحتوى مبنيّ على أحدث الإرشادات العلمية والمراجع الجراحية المعتمدة، مع ملاحظات قصيرة عن الممارسة المحلية حيث تختلف.'),
             ('The content follows the practice of Sudanese hospitals and the national programmes, checked against the latest WHO '
              'guidelines and standard paediatric references.') if PED else (
              'The content follows the latest guidelines and standard surgical references, with short notes on local practice where it differs.'))
    nxt = '' if PED else ('<p class="fp-nx">' + ic("layers") + L(
        'في الطبعة الثانية بإذن الله: المسالك البولية، والأوعية الدموية، وجراحة الأطفال، وجراحة الصدر، وجراحة المخ والأعصاب.',
        'Coming in the second edition: urology, vascular surgery, paediatric surgery, thoracic surgery and neurosurgery.') + '</p>')
    dose = L('من كل جرعة دواء حسب وزن الطفل' if PED else 'من جرعات الأدوية وخطط العلاج',
             "every drug dose for the child's weight" if PED else 'drug doses and treatment plans')
    side = cover('fp-cov fp-covs')
    b = head('عن هذه الطبعة', 'About this edition', side=side)
    b += ('<div class="fp-stats">'
          f'<div><b>{len(ed1)}</b><span>{L("فصلًا", "chapters")}</span></div><div><b>{len(ids)}</b><span>{L("موضوعًا", "topics")}</span></div>'
          f'<div><b>{num(ncards)}</b><span>{L("بطاقة مراجعة", "flashcards")}</span></div><div><b>{num(nq)}</b><span>{L("سؤالًا مع الشرح", "questions with explanations")}</span></div></div>')
    b += L(f'<div class="fp-c fp-lead"><p>تغطّي <b>الطبعة الأولى</b> مادة {BK["subj"]} لطلاب الطب في <b>{len(ed1)} فصلًا</b>: {parts}. '
           'ومع الكتاب بطاقات مراجعة لكل موضوع، وبنك أسئلة مع شرح الإجابات، ومراجعة سريعة تلخّص كل موضوع استعدادًا للامتحان.</p>'
           f'<p>{base}</p>{nxt}</div>',
           f'<div class="fp-c fp-lead"><p>The <b>first edition</b> covers {"paediatrics" if PED else "surgery"} for medical students in '
           f'<b>{len(ed1)} chapters</b>: {parts}. With the book come flashcards for every topic, a question bank with explained answers, '
           'and a Rapid Review that summarises every topic for the examination.</p>'
           f'<p>{base}</p>{nxt}</div>')
    b += ('<div class="fp-g2">'
          f'<div class="fp-c"><div class="fp-ct">{ic("shield")}{L("إخلاء المسؤولية", "Disclaimer")}</div>'
          + L('<p>هذا الكتاب وسيلة مراجعة لطلاب الطب، ولا يغني عن المراجع الأساسية ولا عن التدريب السريري ولا عن توجيه الأطباء المشرفين.</p>'
              f'<p>الطب علم متجدّد والخطأ وارد؛ لذا يجب التحقق {dose} من الإرشادات الحالية وبروتوكولات المستشفى قبل استخدامها مع المرضى. '
              'ولا يتحمّل المؤلفان أي مسؤولية عن ضرر أو خسارة تنتج عن استخدام هذا المحتوى.</p>',
              '<p>This book is a revision aid for medical students. It does not replace the standard textbooks, clinical training or the '
              'guidance of supervising doctors.</p>'
              f'<p>Medicine changes and errors are possible, so check {dose} against current guidelines and hospital protocols before '
              'using them with patients. The authors accept no responsibility for any harm or loss arising from the use of this content.</p>')
          + '</div>'
          f'<div class="fp-c"><div class="fp-ct">{ic("copy")}{L("حقوق النشر والملكية الفكرية", "Copyright")}</div>'
          '<p class="fp-cr en">© 2026 Dr. Abdaljalil Abdalkareem Arja &amp; Dr. Alabass Abdulrahman</p>'
          + L('<p>جميع الحقوق محفوظة للمؤلفَين. الكتاب بكل محتواه — النصوص والجداول والرسومات، وبطاقات المراجعة، وبنك الأسئلة، والمراجعة '
              'السريعة، وتصميم التطبيق — ملكية فكرية خاصة بهما.</p>',
              '<p>All rights reserved by the authors. The whole book (text, tables and drawings, flashcards, question bank, Rapid Review '
              'and the design of the app) is their intellectual property.</p>') + '</div>'
          '</div>')
    b += L('<div class="fp-c fp-ban"><div class="fp-ct">يُمنع دون إذن مكتوب من المؤلفَين</div><ul>'
           '<li>نسخ أي جزء من الكتاب أو طباعته أو تصويره أو نشر لقطات شاشة منه.</li>'
           '<li>تحويله إلى ملف <span class="en">PDF</span> أو أي صيغة أخرى.</li>'
           '<li>مشاركته في مجموعات واتساب أو تيليجرام أو فيسبوك أو أي منصة أخرى.</li>'
           '<li>بيعه أو توزيعه أو استخدامه في دورات أو ملخّصات تجارية.</li></ul>'
           '<p><b>الاشتراك شخصي:</b> لطالب واحد على أجهزته فقط، ولا تجوز مشاركته مع شخص آخر؛ وأي مخالفة تؤدّي إلى إيقاف الاشتراك دون '
           'استرداد المبلغ. شراؤك للاشتراك الأصلي يدعم المؤلفَين ويضمن استمرار السلسلة وتحديثها.</p></div>',
           '<div class="fp-c fp-ban"><div class="fp-ct">Not allowed without the written permission of the authors</div><ul>'
           '<li>Copying, printing or photographing any part of the book, or sharing screenshots of it.</li>'
           '<li>Converting it to a PDF or any other format.</li>'
           '<li>Sharing it in WhatsApp, Telegram or Facebook groups or on any other platform.</li>'
           '<li>Selling or distributing it, or using it in courses or commercial summaries.</li></ul>'
           '<p><b>The subscription is personal:</b> for one student on their own devices only, and it may not be shared with anyone else; '
           'any breach ends the subscription without refund. Buying the original subscription supports the authors and keeps the series '
           'going and up to date.</p></div>')
    b += (f'<div class="fp-c fp-in"><div class="fp-ct">{ic("heart")}{L("شكر وتقدير", "Acknowledgements")}</div>' + L(
          '<p>الحمد لله الذي بنعمته تتمّ الصالحات. نشكر والدينا على '
          f'دعمهم الدائم، وأساتذتنا في كلية الطب بجامعة شندي الذين علّمونا {BK["teach"]} في العنابر وقاعات المحاضرات، والزملاء الذين أفادت '
          'ملخّصاتهم أجيالًا من الطلاب. وشكرًا لكل طالب يقرأ هذا الكتاب: ملاحظاتكم تجعل الطبعة القادمة أفضل — راسلونا على واتساب '
          '<b class="en">0116984258</b>.</p>',
          '<p>Praise be to God, by whose grace good works are completed. We thank our parents for their constant support, our teachers at '
          f'the Faculty of Medicine, University of Shendi, who taught us {"paediatrics" if PED else "surgery"} on the wards and in the '
          'lecture halls, and the colleagues whose notes have helped generations of students. Thank you to every student who reads this '
          'book: your comments make the next edition better. Write to us on WhatsApp <b>0116984258</b>.</p>') + '</div>')
    return wrap('edition', b)


# ---------- 3. reviewers ----------
SIL = {
    'm': '<path d="M8 100C10 80 20 72 36 69L50 74 64 69C80 72 90 80 92 100z" fill="var(--fpd)"/><path d="M38 68l12 24 12-24-5-3H43z" fill="#fff"/>'
         '<path d="M46.5 76h7l2 4-5.5 14-5.5-14z" fill="var(--fpg)"/><path d="M42 55h16v11l-8 5-8-5z" fill="var(--fpd)"/>'
         '<ellipse cx="34.5" cy="42" rx="3.6" ry="6" fill="var(--fpd)"/><ellipse cx="65.5" cy="42" rx="3.6" ry="6" fill="var(--fpd)"/>'
         '<ellipse cx="50" cy="40" rx="16" ry="19.5" fill="var(--fpd)"/>',
    'f': '<path d="M24 72c-6-14-5-32 0-42 5-11 15-16 26-16s21 5 26 16c5 10 6 28 0 42z" fill="var(--fpd)"/><path d="M10 100c2-18 12-26 26-29l14 9 14-9c14 3 24 11 26 29z" fill="var(--fpd)"/>'
         '<path d="M43 55h14v14l-7 7-7-7z" fill="#fff"/><ellipse cx="50" cy="42" rx="14.5" ry="17.5" fill="#fff"/>'
         '<path d="M35.4 41c-1-13 6-19 14.6-19 9 0 15.6 6 14.6 19-4-6-10-10-17-10-3 4-7 7-12.2 10z" fill="var(--fpd)"/>',
}


def reviewers():
    s = (C / 'reviewers.html').read_text()
    if 'data-fp=' in s:   # already generated: the list is kept in the generated page (the Arabic copy)
        s = s.split('lang="en"')[0]
        rows = [(m.group(1), html.unescape(m.group(2)), html.unescape(m.group(3)), html.unescape(m.group(4)))
                for m in re.finditer(r'data-g="(\w)"[^>]*>[\s\S]*?</svg><div class="fp-rvt"><b[^>]*>([^<]+)</b>[\s\S]*?class="fp-ua">([^<]+)<[\s\S]*?class="fp-ue en">([^<]+)<', s)]
    else:
        rows = []
        for m in re.finditer(r'class="rvc (\w)"[\s\S]*?(?=class="rvc |$)', s):
            t = [x.strip() for x in re.sub(r'<svg[\s\S]*?</svg>', '', m.group(0)).split('<') if '>' in x]
            t = [html.unescape(x.split('>', 1)[1]).strip() for x in t]
            t = [x for x in t if x and 'Reviewer' not in x and x not in ('★', '☆')]
            name = t[0]
            uni = [x for x in t[1:] if re.search('[A-Za-z]', x)][0]
            uni_ar = [x for x in t[1:] if not re.search('[A-Za-z]', x)][0]
            rows.append((m.group(1), name, uni_ar, uni))
    assert len(rows) >= 2, 'reviewers not found'
    fix = {'اريح يوسف': 'أريج يوسف', 'امنيه بكري على': 'امنيه بكري علي'}
    rows = [(g, fix.get(n, n), a, e) for g, n, a, e in rows]
    # owner's reviewers poster (16 Nov 2026): the two heads of the team are co-authors, with their photos
    heads = {} if PED else {'امنيه بكري علي': L('مؤلفة مشاركة', 'Co-author'), 'أريج يوسف': L('مؤلفة مشاركة', 'Co-author')}
    photos = {} if PED else {'امنيه بكري علي': 'rv_amnia.jpg', 'أريج يوسف': 'rv_areej.jpg'}

    def av(k, g):
        k = f'{LANG}{k}'
        return (f'<svg class="fp-av" viewBox="0 0 100 100" aria-hidden="true"><defs><clipPath id="fpa{k}">'
                f'<circle cx="50" cy="50" r="44"/></clipPath></defs><circle cx="50" cy="50" r="47" fill="#fff" stroke="var(--fpd)" stroke-width="3"/>'
                f'<circle cx="50" cy="50" r="43.5" fill="var(--fps)"/><g clip-path="url(#fpa{k})">{SIL[g]}</g></svg>')

    def nk(x):
        return re.sub(r'\s+', '', x).replace('ى', 'ي').replace('ة', 'ه').replace('أ', 'ا').replace('إ', 'ا')
    heads = {nk(k): v for k, v in heads.items()}
    photos = {nk(k): v for k, v in photos.items() if (C / 'img' / v).exists()}
    top = cards = ''
    for k, (g, name, uar, uen) in enumerate(rows):
        # the Arabic copy keeps both university names (the list is read back from it); the English copy shows the English one
        uni = (f'<span class="fp-u">{ic("uni")}<span class="fp-ua">{html.escape(uar)}</span></span><span class="fp-ue en">{html.escape(uen)}</span>'
               if LANG == 'ar' else f'<span class="fp-u">{ic("uni")}<span>{html.escape(uen)}</span></span>')
        nm = f'<b dir="rtl">{html.escape(name)}</b>'
        if nk(name) in heads:
            pic = (f'<div class="fp-av fp-avp"><img src="img/{photos[nk(name)]}" alt=""></div><svg class="fp-av" hidden></svg>'
                   if nk(name) in photos else av(k, g))
            top += (f'<div class="fp-rv fp-hv" data-g="{g}">{pic}<div class="fp-rvt">{nm}'
                    f'<span class="fp-role">{heads[nk(name)]}</span>{uni}</div></div>')
            continue
        cards += (f'<div class="fp-rv" data-g="{g}">{av(k, g)}'
                  f'<div class="fp-rvt">{nm}<span class="fp-ro">{L("عضو فريق المراجعة", "Member of the review team")}</span>{uni}</div></div>')
    b = head('فريق المراجعة', 'Reviewers', sub='بجهود مشتركة، أسهم فريق المراجعة في تدقيق المحتوى وتطويره، دعمًا لوضوح المادة العلمية وجودة تجربة التعلّم.',
             sub_en='Working together, the review team checked and improved the content, for clear science and a better learning experience.')
    if top:
        b += f'<div class="fp-rvg fp-heads">{top}</div>'
    b += sec(L('أعضاء فريق المراجعة', 'Members of the review team'), f'<div class="fp-rvg">{cards}</div>')
    b += (f'<div class="fp-rvend">{cover("fp-cov fp-covs")}<div class="fp-thk"><b>{L("شكر وتقدير", "Thank you")}</b><p>' + L(
          'نثمّن وقت المراجعين وجهودهم وملاحظاتهم البنّاءة، وإسهامهم في تحسين هذا العمل وتطويره. وتبقى مسؤولية الصياغة النهائية للمحتوى على عاتق المؤلفَين.',
          'We value the time, effort and constructive comments of the reviewers and their part in improving this work. The final wording of '
          'the content remains the responsibility of the authors.') + '</p></div></div>')
    return wrap('reviewers', b)


# ---------- 4. how to use the book and the app ----------
def phone(img, pos='top'):
    return f'<div class="fp-pho"><img src="img/{img}" alt="" style="object-position:center {pos}"></div>'


def howto():
    res_ar = 'المراجعة السريعة، ' + ('وأدوية الأطفال، ' if PED else 'وأدوية الجراحة، ' if HASDR else '') + 'ومحطات OSCE، والمحاضرات والفيديو، وملاحظاتك المحفوظة.'
    res_en = 'The Rapid Review, ' + ('paediatric drugs, ' if PED else 'surgical drugs, ' if HASDR else '') + 'OSCE stations, lectures and videos, and your saved notes.'
    steps = [
        (L('ابدأ بالفصل والموضوع', 'Start with a chapter and topic'), L('افتح «الفصول»، واختر الفصل ثم الموضوع، واقرأ صفحاته بالترتيب. يحفظ التطبيق آخر صفحة لتتابع منها.',
          'Open Chapters, choose a chapter and then a topic, and read its pages in order. The app keeps your last page so you can continue.'), 'help_chapters.jpg', 'top'),
        (L('ثبّت فهمك بالأسئلة', 'Test yourself with questions'), L('من «التدريب» أنشئ اختبارًا: الوضع، ونوع الأسئلة، والفصول، والمستوى، والعدد؛ واقرأ الشرح بعد كل إجابة.',
          'In Practice, build a test: mode, type of questions, chapters, level and number; read the explanation after each answer.'), 'help_practice.jpg', 'top'),
        (L('راجع بالبطاقات', 'Revise with flashcards'), L('بطاقات اليوم من الرئيسية، أو بطاقات فصل أو موضوع؛ اقلب البطاقة ثم اختر: أعرفها أو أعدها لاحقًا.',
          "Today's cards from Home, or the cards of a chapter or topic; turn the card, then choose: I know it, or show it again later."), 'help_home.jpg', '62%'),
        (L('المصادر', 'Resources'), L(res_ar, res_en), 'help_resources.jpg', 'top'),
        (L('علّم واحفظ', 'Mark and save'), L('حدّد النص لتظلّله أو تضع خطًّا تحته أو تكتب ملاحظة، واحفظ الموضوع بالعلامة لتعود إليه بسهولة.',
          'Select text to highlight it, underline it or add a note, and bookmark the topic to come back to it easily.'), 'help_reader.jpg', 'top'),
        (L('تابع تقدّمك', 'Follow your progress'), L('علّم الصفحة «قرأتها» أو «أتقنتها»، وتابع نسبة التقدّم وأيام المذاكرة المتتالية من الرئيسية.',
          'Mark a page Read or Mastered, and follow your progress and your days of study in a row from Home.'), 'help_home.jpg', '28%'),
    ]
    g = ''
    for k, (t, d, im, pos) in enumerate(steps, 1):
        g += f'<div class="fp-c fp-st"><div class="fp-stt"><span class="fp-n">{k}</span><b>{t}</b><p>{d}</p></div>{phone(im, pos)}</div>'
    b = head('كيفية استخدام الكتاب والتطبيق', 'How to use the book', sub='دليل مبسّط للاستفادة من الكتاب وأدوات الدراسة.',
             sub_en='A short guide to the book and its study tools.')
    b += f'<div class="fp-g2 fp-sts">{g}</div>'
    flow = L(['قراءة الموضوع', 'فهم الفكرة', 'حلّ الأسئلة', 'مراجعة البطاقات', 'العودة للنقاط الصعبة'],
             ['Read the topic', 'Understand the idea', 'Answer the questions', 'Revise the flashcards', 'Return to the difficult points'])
    arrow = L('←', '→')
    b += sec(L('طريقة مقترحة للمذاكرة', 'A suggested way to study'), '<div class="fp-flow">' + f'<i>{arrow}</i>'.join(f'<span>{x}</span>' for x in flow) + '</div>', 'book')
    b += sec(L('قبل الامتحان', 'Before the examination'), L(
        '<div class="fp-c fp-in"><p>استفد من <b>المراجعة السريعة</b> في آخر الكتاب، وتدرّب على <b>محطات OSCE</b>، وأعد الاختبار على '
        'الأسئلة التي أخطأت فيها، وركّز على المواضيع التي تحتاج إلى تعزيز.</p></div>',
        '<div class="fp-c fp-in"><p>Use the <b>Rapid Review</b> at the end of the book, practise the <b>OSCE stations</b>, repeat the '
        'questions you answered wrongly, and concentrate on the topics that need more work.</p></div>'), 'clip')
    b += f'<p class="fp-motto">{L("الفهم أولًا، ثم التدريب والمراجعة.", "Understanding first, then practice and revision.")}</p>'
    return wrap('howto', b)


# ---------- 5. study tools ----------
def tools():
    def row(k, t, d):
        return f'<div class="fp-tl">{ic(k, "fp-ti")}<div><b>{t}</b><p>{d}</p></div></div>'
    R = [
        ('hl', ('علّم على النص', 'Mark the text'), [
            ('hl', 'تظليل', 'حدّد الكلمات كما تفعل عادةً؛ يظهر شريط فيه ستة ألوان للتظليل.', 'Highlight', 'Select words as usual; a bar with six highlight colours appears.'),
            ('ul', 'خط تحت الكلام', 'من الشريط نفسه: أربعة ألوان للخط تحت النص.', 'Underline', 'From the same bar: four colours to underline the text.'),
            ('note', 'ملاحظة', 'اكتب ملاحظتك على الجملة المحدّدة، وتجد ملاحظاتك كلها في «ملاحظاتي».', 'Note', 'Write a note on the selected sentence; all your notes are in My notes.'),
            ('eye', 'تعديل أو حذف', 'المس أي علامة لتغيّر لونها أو تحذفها أو تضيف إليها ملاحظة.', 'Change or delete', 'Tap any mark to change its colour, delete it or add a note.')]),
        ('pen', ('أدوات القلم', 'Pen tools'), [
            ('pen', 'قلم', 'اكتب وارسم على الصفحة بسبعة ألوان وستة أحجام، ويعمل مع قلم الشاشة.', 'Pen', 'Write and draw on the page in seven colours and six sizes; works with a stylus.'),
            ('marker', 'ماركر', 'تظليل حرّ بإصبعك على أي جزء من الصفحة.', 'Marker', 'Free highlighting with your finger on any part of the page.'),
            ('text', 'نص', 'المس الصفحة واكتب نصًّا، ثم حرّكه أو عدّله.', 'Text', 'Tap the page and type, then move or edit the text.'),
            ('page', 'صفحة فارغة', 'أضف صفحة بيضاء أو مسطّرة بعد الصفحة الحالية لملاحظاتك.', 'Blank page', 'Add a plain or lined page after the current page for your notes.'),
            ('undo', 'تراجع وإعادة', 'تتراجع عن آخر تغيير أو تعيده.', 'Undo and redo', 'Undo the last change or bring it back.')]),
        ('book', ('في شاشة القراءة', 'On the reading screen'), [
            ('zoom', 'حجم الصفحة والصفحة الكاملة', 'كبّر الصفحة، أو أخفِ الأشرطة لتقرأ على الشاشة كلها.', 'Page size and full page', 'Enlarge the page, or hide the bars to read on the whole screen.'),
            ('bm', 'حفظ الموضوع', 'علامة الحفظ أعلى الصفحة، وتجد المحفوظ في «المحتويات».', 'Bookmark the topic', 'The bookmark is at the top of the page; saved topics are in Contents.'),
            ('list', 'المحتويات ورقم الصفحة', 'انتقل إلى أي موضوع، أو المس رقم الصفحة واكتب الصفحة التي تريدها.', 'Contents and page number', 'Go to any topic, or tap the page number and type the page you want.'),
            ('check', 'علامة الصفحة', '«قرأتها» أو «أتقنتها» لتتابع تقدّمك.', 'Page mark', 'Read or Mastered, to follow your progress.'),
            ('link', 'روابط المواضيع 🚀', 'المس كلمة بعدها 🚀 لتنتقل إلى موضوعها، ثم «رجوع إلى الصفحة» يعيدك إلى حيث كنت.', 'Topic links 🚀', 'Tap a word followed by 🚀 to go to its topic; Back to page returns you to where you were.'),
            ('video', 'المحاضرات والفيديو', 'محاضرة الموضوع وفيديو شرحه من شريط القراءة.', 'Lectures and videos', "The topic's lecture and video from the reading bar."),
            ('zoom', 'تكبير الصور', 'المس أي صورة في الكتاب لتراها كاملة بحجم الشاشة وتكبّرها.', 'Enlarge pictures', 'Tap any picture in the book to see it whole on the full screen and zoom in.')]),
        ('layers', ('وفي التطبيق أيضًا', 'Also in the app'), [
            ('search', 'البحث', 'في المواضيع وصفحات الكتاب والبطاقات والأسئلة، بالعربية أو الإنجليزية.', 'Search', 'Topics, book pages, flashcards and questions, in Arabic or English.'),
            ('sync', 'المزامنة', 'ملاحظاتك وتقدّمك على كل أجهزتك.', 'Sync', 'Your notes and progress on all your devices.'),
            ('globe', 'اللغة والمظهر', 'عربي أو إنجليزي، نهاري أو ليلي، ولون التطبيق.', 'Language and look', 'Arabic or English, day or night, and the colour of the app.'),
            ('phone', 'الاشتراك والأجهزة', 'اشترك من «الإعدادات ← الاشتراك»، وأضف جهازًا آخر برقم الربط.', 'Subscription and devices', 'Subscribe in Settings → Subscription, and add another device with a link number.')
        ]),
    ]
    b = head('أدوات الدراسة', 'Study tools', sub='كل ما تفعله في الكتاب يُحفظ ويُزامَن بين أجهزتك تلقائيًا عند الاتصال بالإنترنت.',
             sub_en='Everything you do in the book is saved and synced between your devices when you are online.')
    b += '<div class="fp-tw">'
    for col in (R[:2], R[2:]):
        b += '<div class="fp-tc">'
        for k, (tar, ten), rows in col:
            b += hpill(L(tar, ten), k) + '<div class="fp-c">' + ''.join(row(i, L(a, c), L(d_, e)) for i, a, d_, c, e in rows) + '</div>'
        b += '</div>'
    b += '</div>'
    b += (f'<div class="fp-help">{ic("wa")}<span>' + L('إن واجهتك مشكلة أو وجدت خطأً، راسلنا من «الإعدادات ← المساعدة» أو على واتساب ',
          'If you have a problem or find an error, write to us from Settings → Help or on WhatsApp ') + '<b class="en">0116984258</b>.</span></div>')
    return wrap('tools', b)


# ---------- 6. references, Surgery: two pages in the layout of the owner's posters (16 Nov 2026: "the resource page is congested, use
# these"). His posters named books that were not used (Clements & McKee, Oxford Handbook), wrong editions and "relied on significant parts of
# Case Files"; the pages say what resources/README.md lists. Covers are cut from his posters (content/img/ref_*.jpg).
SRG_BOOKS = [
    ('ref_bailey.jpg', "Bailey &amp; Love's Short Practice of Surgery", ('الطبعة 28', '28th edition'),
     ('للتحقق من المعلومات والتصنيفات الجراحية.', 'Fact-checking and surgical classifications.')),
    ('ref_ellis.jpg', 'Ellis: General Surgery Lecture Notes', ('الطبعة 13', '13th edition'),
     ('الفيزيولوجيا المرضية، والدقة والعمق.', 'Pathophysiology, accuracy and depth.')),
    ('', 'Pocket Surgery (Pocket Notebook)', ('الطبعة الثانية', '2nd edition'),
     ('القيم الطبيعية، والمقاييس، والتصنيفات، وخطوات العلاج.', 'Normal values, scores, classifications and management algorithms.')),
    ('ref_casefiles.jpg', 'Case Files: Surgery', ('الطبعة الرابعة', '4th edition'),
     ('حالات سريرية ونقاط القرار.', 'Clinical vignettes and decision points.')),
    ('ref_longcases.jpg', 'Long Cases in General Surgery', ('الطبعة الثانية', '2nd edition'),
     ('أخذ القصة المرضية والفحص وعرض الحالة.', 'History taking, examination and case presentation.')),
]
SRG_LOCAL = [
    ('ref_mojahid.jpg', None, 'Mojahid sheet', ('مذكّرة محاضرات مبنية على Bailey &amp; Love وقصر العيني: ترتيب الفصول، والممارسة في المستشفيات المحلية، ومنها خطط السوائل واختيار الأدوية.',
     'Lecture notes based on Bailey &amp; Love and Kasr Al-Ainy: chapter order and local hospital practice, including fluid regimens and drug choices.')),
    ('', 'clip', 'Surgery MCQ bank (6th year)', ('أسئلة امتحانات سابقة حدّدت ما يُركَّز عليه؛ وراجعنا الإجابات وصحّحنا الخاطئ منها.',
     'Past examination questions guided the emphasis and coverage; the answers were checked and corrected.')),
    ('ref_khcases.jpg', None, 'University of Khartoum: Surgery cases', ('حالات جمعتها وحلّتها الدفعة 89: لأسئلة الحالات و«الخطوة التالية».',
     'Cases collected and solved by Batch 89, for case questions and the best next step.')),
    ('', 'note', 'Surgical Problems (Brema, 2017)', ('ملاحظات مبنية على المشكلات الشائعة في المستشفى، مع تفاصيل الكبد والقنوات الصفراوية.',
     'Problem-based notes on common hospital presentations, with hepatobiliary detail.')),
]
SRG_OSCE = [
    ('', 'clip', 'University of Khartoum: OSCE', None, ('محطات الدفعة 89: الصور والأدوات وأسئلة الفحص.',
     'Batch 89 stations: spotters, instruments and examination questions.')),
    ('ref_shendi.jpg', None, 'University of Shendi: General Surgery OSCE stations', None, ('القصة المرضية المركّزة، والفحص، والإجراءات، والإرشاد، وتفسير الفحوص.',
     'Focused history, physical examination, procedures, counselling and data interpretation.')),
    ('ref_bedside.jpg', None, 'Bedside Techniques: Methods of Clinical Examination', ('الطبعة الرابعة', '4th edition'), ('طرق الفحص بجانب السرير ومهارات الفحص السريري.',
     'Bedside examination methods and clinical examination skills.')),
]
SRG_GUIDES = [
    ('bed', 'ATLS (American College of Surgeons)', ('المسح الأولي، ودرجات النزف، وإنعاش مرضى الإصابات.', 'Primary survey, classes of haemorrhage and trauma resuscitation.')),
    ('drip', 'Surviving Sepsis Campaign', ('التعرّف على الإنتان والصدمة الإنتانية وعلاجهما في الساعة الأولى.', 'Recognition and first-hour management of sepsis and septic shock.')),
    ('clip', 'NICE (UK)', ('السوائل الوريدية، ورعاية ما حول العملية، والوقاية من الجلطات الوريدية، وكثير من الحالات الشائعة.',
                          'IV fluid therapy, peri-operative care, VTE prophylaxis and many common conditions.')),
    ('gut', 'WSES (World Society of Emergency Surgery)', ('البطن الحاد، والتهاب الزائدة، والتهابات البطن، والإصابات.', 'Acute abdomen, appendicitis, intra-abdominal infection and trauma.')),
    ('layers', 'ACG · ESGE · Baveno VII', ('نزف الجهاز الهضمي، والتهاب البنكرياس، والمريء، وارتفاع ضغط الوريد البابي.',
                                          'Gastrointestinal bleeding, pancreatitis, the oesophagus and portal hypertension.')),
    ('steth', 'ATA · Bethesda 2023', ('عقيدات الغدة الدرقية وسرطانها.', 'Thyroid nodules and thyroid cancer.')),
    ('book', 'AJCC 8 · NCCN', ('تصنيف مراحل السرطان وعلاجه (الثدي، والقولون والمستقيم، والميلانوما).', 'Cancer staging and treatment (breast, colorectal, melanoma).')),
    ('shield', 'IWGDF / IDSA 2023 · Brain Trauma Foundation', ('القدم السكرية، وإصابات الرأس الشديدة.', 'The diabetic foot, and severe head injury.')),
]


def thumb(img, icon, cls='fp-th'):
    if img:
        return f'<div class="{cls}"><img src="img/{img}" alt=""></div>'
    return f'<div class="{cls} fp-thi">{ic(icon, "fp-i")}</div>'


def refs_srg(n):
    b = head('مراجع الكتاب', 'References', sub='المراجع العلمية والمصادر التعليمية التي استند إليها إعداد هذا الكتاب.',
             sub_en='The scientific references and teaching sources used to prepare this book.')
    if n == 1:
        bk = ''
        for img, t, ed, d in SRG_BOOKS:
            cv = (f'<img src="img/{img}" alt="">' if img else
                  '<div class="fp-pn"><span>POCKET NOTEBOOK</span><b>Pocket<br>Surgery</b><i>Second Edition</i></div>')
            bk += (f'<div class="fp-bk"><div class="fp-bkc">{cv}</div><div class="fp-bkt"><b class="en">{t}</b>'
                   f'<span class="fp-ed">{L(*ed)}</span><p>{L(*d)}</p></div></div>')
        b += sec(L('الكتب المرجعية', 'Textbooks'), f'<div class="fp-shelf">{bk}</div>'
                 + f'<p class="fp-rnote">{L("أسئلة هذا الكتاب مكتوبة من جديد، وليست منسوخة من Case Files.", "The questions in this book are original, not copied from Case Files.")}</p>', 'book')
        ls = ''.join(f'<div class="fp-c fp-ls">{thumb(img, icon)}<div><b class="en">{t}</b><p>{L(*d)}</p></div></div>' for img, icon, t, d in SRG_LOCAL)
        b += sec(L('المصادر المحلية', 'Local sources'), f'<div class="fp-g2">{ls}</div>', 'note')
        return wrap('refs', b, 'fp-refs')
    os_ = ''.join(f'<div class="fp-c fp-os">{thumb(img, icon, "fp-oth")}<b class="en">{t}</b>'
                  + (f'<span class="fp-ed">{L(*ed)}</span>' if ed else '') + f'<p>{L(*d)}</p></div>' for img, icon, t, ed, d in SRG_OSCE)
    b += sec(L('الفحص السريري ومحطات OSCE', 'OSCE and clinical examination'), f'<div class="fp-g3">{os_}</div>', 'steth')
    gd = ''.join(f'<div class="fp-c fp-gd"><div class="fp-gi">{ic(k, "fp-i")}</div><div><b class="en">{t}</b><p>{L(*d)}</p></div></div>' for k, t, d in SRG_GUIDES)
    b += sec(L('الإرشادات', 'Guidelines'), f'<div class="fp-g2">{gd}</div>', 'shield')
    b += ('<p class="fp-motto fp-sm">' + L('الصور السريرية من مصادر مفتوحة ومجموعات تعليمية، وكل صورة بجانب نصّها؛ والرسوم والمخطّطات رُسمت لهذا '
          'الكتاب. نقدّر إسهام أصحاب هذه المراجع في التعليم الطبي.',
          'Clinical pictures come from open sources and teaching collections, each beside its text; the drawings and charts were made for '
          'this book. We acknowledge the contribution of these authors and organisations to medical education.') + '</p>')
    return wrap('refs2', b, 'fp-refs')


# ---------- 6. references ----------
def references():
    if not PED:
        return refs_srg(1)
    if PED:
        local = [('Pediatric Summaries (Dr. Asma Hadida)', 'ملخّصات شاملة لطب الأطفال العام والأجهزة: أساس ترتيب أغلب المواضيع وعمقها.'),
                 ('Kibreet Notes in Pediatrics (A and B)', 'ملاحظات محلية مختصرة لكل جهاز، مع العلاج المعمول به في مستشفياتنا.'),
                 ('Aljazeera Pediatrics', 'محاضرات من مستشفيات التعليم السودانية: الممارسة المحلية والحالات الشائعة.'),
                 ('Neonatology notes (2024)', 'إنعاش المولود، واليرقان، والإنتان، ورعاية حديثي الولادة.'),
                 ('Pediatrics MCQs (MED 06)', 'أسئلة امتحانات سابقة لاختيار ما يُركَّز عليه؛ وصُحّحت الإجابات الخاطئة.'),
                 ('Shendi cases (Izzat Qaderi, 2022) · Osman cases', 'حالات سريرية بأسئلتها: للحالات و«الخطوة التالية».')]
        books = [('Illustrated Baby Nelson', 'المرجع للتحقق من المعلومات والتصنيفات والجرعات في كل موضوع.'),
                 ('Case Files: Pediatrics (5th ed)', 'حالات ونقاط قرار؛ وأسئلة هذا الكتاب مكتوبة من جديد وليست منسوخة.')]
        osce = [('Pediatrics OSCE notes · Obaidia OSCE sheet', 'محطات OSCE، والقصة المرضية المركّزة، وخطوات الفحص.')]
        guides = [('WHO', 'كتيّب رعاية الأطفال في المستشفى، وIMCI، وETAT، وسوء التغذية الحاد، ومعايير النمو، والملاريا، والسل، والالتهاب الرئوي.'),
                  ('EPI · CMAM', 'البرنامج الموسّع للتطعيم، والإدارة المجتمعية لسوء التغذية الحاد.'),
                  ('GINA · NICE · AHA', 'الربو، والتهاب القصيبات والحمّى، والحمّى الروماتيزمية والتهاب الشغاف.'),
                  ('ASH · TIF · WFH · ESPGHAN', 'نقص الصفائح وفقر الدم المنجلي، والثلاسيميا، والهيموفيليا، والإمساك.')]
    else:
        local, books, osce, guides = [], [], [], []
    def items(lst, k):
        return ''.join(f'<div class="fp-c fp-rf">{ic(k, "fp-ti")}<div><b class="en">{html.escape(a)}</b><p>{d}</p></div></div>' for a, d in lst)
    b = head('مراجع الكتاب', 'References', sub='المراجع العلمية والمصادر التعليمية التي استند إليها إعداد المحتوى.', sub_en='The scientific references and teaching sources used to prepare this book.')
    b += sec(L('الكتب المرجعية', 'Textbooks'), f'<div class="fp-g2">{items(books, "book")}</div>', 'book')
    b += sec(L('المذكّرات والمصادر المحلية', 'Local notes and sources'), f'<div class="fp-g2">{items(local, "note")}</div>', 'note')
    b += sec(L('الفحص السريري ومحطات OSCE', 'Clinical examination and OSCE'), f'<div class="fp-g2 fp-g1">{items(osce, "clip")}</div>', 'steth')
    b += sec(L('الإرشادات والبرامج', 'Guidelines and programmes'), f'<div class="fp-g2">{items(guides, "shield")}</div>', 'shield')
    b += ('<p class="fp-motto fp-sm">الصور السريرية من مصادر مفتوحة ومجموعات تعليمية، وكل صورة بجانب نصّها؛ والرسوم والمخطّطات رُسمت لهذا '
          'الكتاب. نقدّر إسهام أصحاب هذه المراجع في التعليم الطبي.</p>')
    return wrap('refs', b)


CSS = r'''
/* fp:start — front pages in the poster design (tools/frontpages.py; do not edit by hand) */
.fp{position:absolute;inset:0;z-index:1;display:flex;flex-direction:column;justify-content:space-between;padding:28px 42px 54px;box-sizing:border-box;direction:rtl;text-align:right;font-family:'Cairo','Inter',sans-serif;color:#1d2622;
  --fpd:DEEP;--fpp:PRI;--fps:SEL;--fpb:BG;--fpbd:BD;--fpg:GOLD;
  background:radial-gradient(520px 340px at 0% 0%,color-mix(in srgb,var(--fps) 80%,transparent),transparent 70%),
    radial-gradient(560px 360px at 100% 100%,color-mix(in srgb,var(--fps) 75%,transparent),transparent 70%),linear-gradient(180deg,var(--fpb),#fff 45%,var(--fpb))}
.page:has(>.fp) .ftr{z-index:2}
.page:has(>.fp) .ftr b{color:var(--fpd,#333)}
.fp *{box-sizing:border-box}
.fp .en{font-family:'Inter',sans-serif;direction:ltr;unicode-bidi:isolate}
.fp p{margin:0;font-size:10.4pt;line-height:1.72}
.fp p+p{margin-top:5px}
.fp-hd{text-align:center}
.fp-hd2{display:flex;align-items:center;gap:22px;text-align:center}
.fp-hd2 .fp-hdt{flex:1}
.fp-ser{display:flex;align-items:center;gap:14px;justify-content:center;color:var(--fpd);font:italic 600 12.5pt 'Source Serif 4',Georgia,serif;direction:ltr}
.fp-ser::before,.fp-ser::after,.fp-en::before,.fp-en::after{content:"";flex:0 1 110px;height:1px;background:color-mix(in srgb,var(--fpd) 35%,transparent)}
.fp-t{margin:2px 0 0;font:700 31pt/1.3 'Cairo',sans-serif;color:var(--fpd)}
.fp-en{display:flex;align-items:center;gap:14px;justify-content:center;font:600 9pt 'Inter',sans-serif;letter-spacing:4.5px;text-transform:uppercase;color:var(--fpp);direction:ltr;margin-top:2px}
.fp-pill{display:inline-block;margin-top:8px;padding:3px 26px;border-radius:30px;background:var(--fps);color:var(--fpd);font:italic 600 12.5pt 'Source Serif 4',Georgia,serif;direction:ltr}
.fp-sub{margin-top:7px!important;color:#55635c;font-size:10.6pt!important}
.fp-h{display:flex;align-items:center;gap:14px;margin:0 0 9px}
.fp-tc>.fp-h{margin-top:12px}
.fp-h::before,.fp-h::after{content:"";flex:1;height:1px;background:color-mix(in srgb,var(--fpd) 30%,transparent)}
.fp-h span{display:inline-flex;align-items:center;gap:8px;padding:4px 26px;border-radius:30px;background:var(--fpd);color:#fff;font:700 13pt/1.5 'Cairo',sans-serif;box-shadow:0 3px 10px color-mix(in srgb,var(--fpd) 25%,transparent)}
.fp-h .fp-i{width:17px;height:17px;color:var(--fpg)}
.fp-c{background:rgba(255,255,255,.88);border:1px solid var(--fpbd);border-radius:15px;padding:10px 16px;box-shadow:0 4px 14px rgba(20,40,30,.06)}
.fp-ct{display:flex;align-items:center;justify-content:center;gap:7px;margin:0 0 7px;padding:3px 10px;border-radius:10px;background:var(--fps);color:var(--fpd);font:700 12.5pt/1.5 'Cairo',sans-serif;text-align:center}
.fp-ct .fp-i{width:17px;height:17px}
.fp-g2{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.fp-g3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px}
.fp-g1{grid-template-columns:1fr}
.fp-lead p{font-size:10.8pt;text-align:justify}
.fp-in{background:linear-gradient(90deg,color-mix(in srgb,var(--fps) 60%,#fff),#fff,color-mix(in srgb,var(--fps) 60%,#fff))}
.fp-in p{text-align:center}
.fp-motto{text-align:center!important;color:var(--fpd);font-weight:700;font-size:11.5pt!important}
.fp-motto.fp-sm{font-weight:600;font-size:9.6pt!important;color:#55635c}
/* authors */
.fp-au{display:flex;gap:22px;align-items:stretch;height:340px}
.fp-aur{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:space-between;text-align:center}
.fp-names b{display:block;font:700 19pt/1.45 'Cairo',sans-serif;color:var(--fpd)}
.fp-names{border-bottom:1px solid color-mix(in srgb,var(--fpd) 25%,transparent);padding-bottom:6px;width:90%}
.fp-cov{position:relative;display:flex;justify-content:center;padding-bottom:14px}
.fp-cov img{height:170px;border-radius:5px;box-shadow:0 10px 22px rgba(0,0,0,.28),0 2px 4px rgba(0,0,0,.2);position:relative;z-index:1}
.fp-cov i{position:absolute;bottom:2px;left:50%;transform:translateX(-50%);width:210px;height:26px;border-radius:50%;background:radial-gradient(closest-side,#e9dcc6,#d8c6a6 70%,transparent)}
.fp-covs img{height:150px}.fp-covs i{width:170px}
.fp-cap{font-size:10.2pt!important;color:#3d4a43;line-height:1.6!important}
.fp-ph{width:330px;border-radius:22px;overflow:hidden;border:3px solid #fff;outline:2px solid var(--fpbd);box-shadow:0 10px 26px rgba(20,40,30,.16);background:linear-gradient(160deg,var(--fps),#fff)}
.fp-ph img{width:100%;height:100%;object-fit:cover;object-position:center 12%}
.fp-g3 .fp-c p{font-size:9.9pt;line-height:1.72;text-align:justify}
/* edition */
.fp-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:10px}
.fp-stats div{background:var(--fpd);color:#fff;border-radius:14px;padding:7px 4px;text-align:center;box-shadow:0 4px 12px color-mix(in srgb,var(--fpd) 25%,transparent)}
.fp-stats b{display:block;font:800 19pt/1.2 'Inter',sans-serif;color:var(--fpg)}
.fp-stats span{font:600 10pt 'Cairo',sans-serif}
.fp-nx{display:flex;gap:8px;align-items:flex-start;margin-top:6px!important;padding:5px 10px;border-radius:10px;background:var(--fpb);color:var(--fpd);font-size:10pt!important}
.fp-nx .fp-i{width:18px;height:18px;flex:none;margin-top:4px}

.fp-g2 .fp-c p{font-size:9.9pt;text-align:justify}
.fp-cr{font-size:8.6pt!important;font-weight:700;color:var(--fpd);text-align:center!important}
.fp-ban ul{margin:0 0 6px;padding:0 18px 0 0;columns:2;column-gap:26px}
.fp-ban li{font-size:9.9pt;line-height:1.65;margin-bottom:2px}
.fp-ban li::marker{color:var(--fpp)}
.fp-ban p{font-size:9.9pt;text-align:justify}
/* reviewers */
.fp-rvi{margin-top:4px}
.fp-rvg{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.fp-rv{display:flex;align-items:center;gap:14px;background:rgba(255,255,255,.92);border:1px solid var(--fpbd);border-radius:16px;padding:13px 14px;box-shadow:0 4px 14px rgba(20,40,30,.06)}
.fp-av{width:82px;height:82px;flex:none}
.fp-rvt{flex:1;border-right:2px solid var(--fps);padding-right:12px}
.fp-rvt b{display:block;font:700 15pt/1.4 'Cairo',sans-serif;color:var(--fpd)}
.fp-ro{display:block;font:600 9.6pt 'Cairo',sans-serif;color:var(--fpp)}
.fp-u{display:flex;align-items:center;gap:5px;font:600 10pt 'Cairo',sans-serif;color:#2b3631;margin-top:2px}
.fp-u .fp-i{width:15px;height:15px;color:var(--fpg)}
.fp-ue{display:block;font-size:8pt;color:#6b7771;text-align:right}

.fp-heads .fp-rv{padding:16px 16px;border:1.5px solid color-mix(in srgb,var(--fpp) 45%,transparent);background:linear-gradient(135deg,#fff,var(--fpb))}
.fp-heads .fp-av{width:92px;height:92px}
.fp-avp{border-radius:50%;overflow:hidden;border:3px solid var(--fpg);box-shadow:0 0 0 2px #fff,0 4px 12px rgba(0,0,0,.18)}.fp-avp img{width:100%;height:100%;object-fit:cover;display:block}
.fp-heads .fp-role{background:linear-gradient(180deg,#f3dc93,var(--fpg));color:#3a2a05}
.fp-heads .fp-rvt b{font-size:17pt}
.fp-role{display:inline-block;margin:3px 0 2px;padding:1px 16px;border-radius:20px;background:var(--fps);color:var(--fpd);font:700 10.4pt/1.6 'Cairo',sans-serif}
.fp-rvend{display:flex;align-items:center;gap:20px}
.fp-rvend .fp-cov{flex:none;width:200px}
.fp-thk{flex:1;padding:16px 26px;border-radius:22px;background:linear-gradient(135deg,var(--fpd),color-mix(in srgb,var(--fpd) 70%,var(--fpp)));color:#fff;text-align:center;box-shadow:0 8px 22px color-mix(in srgb,var(--fpd) 30%,transparent)}
.fp-thk b{display:block;color:#fff;font:700 20pt/1.5 'Cairo',sans-serif;border-bottom:1px solid rgba(255,255,255,.3);padding-bottom:4px;margin-bottom:6px}
.fp-thk p{font-size:11pt;line-height:1.8;text-align:center!important;color:#eef4f0!important}
/* how to */
.fp-sts{gap:10px}
.fp-st{display:flex;gap:12px;align-items:center;padding:10px 12px;min-height:178px}
.fp-stt{flex:1}
.fp-n{float:right;width:30px;height:30px;margin-left:8px;border-radius:50%;background:var(--fpd);color:#fff;display:grid;place-items:center;font:800 12pt 'Inter',sans-serif;box-shadow:0 0 0 3px var(--fps)}
.fp-stt b{display:block;font:700 13.5pt/1.5 'Cairo',sans-serif;color:var(--fpd);min-height:32px}
.fp-stt p{font-size:9.9pt;line-height:1.7;clear:both;padding-top:4px}
.fp-pho{width:88px;height:158px;flex:none;border-radius:14px;border:3px solid #1e2522;overflow:hidden;background:#fff;box-shadow:0 6px 14px rgba(0,0,0,.18)}
.fp-pho img{width:100%;height:100%;object-fit:cover}
.fp-flow{display:flex;align-items:center;justify-content:center;gap:6px;flex-wrap:wrap;padding:8px 10px;border-radius:14px;background:rgba(255,255,255,.88);border:1px solid var(--fpbd)}
.fp-flow span{padding:3px 12px;border-radius:20px;background:var(--fpb);border:1px solid var(--fpbd);font:700 10.4pt 'Cairo',sans-serif;color:var(--fpd)}
.fp-flow i{font-style:normal;color:var(--fpp);font-weight:700}
/* tools */
.fp-tw{display:flex;gap:12px;flex:1;margin:14px 0}
.fp-tc{flex:1;display:flex;flex-direction:column}
.fp-tc>.fp-h:first-child{margin-top:0}
.fp-tc>.fp-c{flex:1;padding:6px 14px;display:flex;flex-direction:column;justify-content:space-evenly}
.fp-tl{display:flex;gap:10px;align-items:flex-start;padding:5px 0;border-bottom:1px dashed var(--fpbd)}
.fp-tl:last-child{border-bottom:0}
.fp-ti{width:26px;height:26px;flex:none;padding:4px;border-radius:8px;background:var(--fps);color:var(--fpd)}
.fp-tl b{display:block;font:700 11.6pt/1.4 'Cairo',sans-serif;color:var(--fpd)}
.fp-tl p{font-size:10pt;line-height:1.6}
.fp-help{display:flex;align-items:center;gap:10px;margin-top:10px;padding:8px 16px;border-radius:14px;background:var(--fpd);color:#fff;font:600 10.2pt/1.6 'Cairo',sans-serif}
.fp-help .fp-i{width:22px;height:22px;color:var(--fpg);flex:none}
.fp-help b{color:var(--fpg)}
/* references */
.fp-rf{display:flex;gap:10px;align-items:flex-start;padding:8px 12px}
.fp-rf b{display:block;font:700 10.2pt/1.45 'Inter',sans-serif;color:var(--fpd);text-align:right}
.fp-rf p{font-size:9.6pt;line-height:1.6}
/* one language at a time (owner, 16 Nov 2026): the copy that matches the app language is shown */
html:not([data-lang=en]) .fp[lang=en],html[data-lang=en] .fp[lang=ar]{display:none}
.fp.fpen{direction:ltr;text-align:left}
.fp.fpen p,.fp.fpen li{font-family:'Inter',sans-serif;font-size:10pt;line-height:1.5}
.fp.fpen .fp-tl p{font-size:9.4pt;line-height:1.42}
.fp.fpen .fp-g3 .fp-c p,.fp.fpen .fp-g2 .fp-c p,.fp.fpen .fp-lead p,.fp.fpen .fp-ban p{text-align:left}.fp.fpen .fp-tl b{font-size:10.8pt}.fp.fpen .fp-tl{padding:4px 0}
.fp.fpen .fp-t{font-family:'Source Serif 4','NB Serif',Georgia,serif;font-weight:700;font-size:30pt;line-height:1.2;margin-top:4px}
.fp.fpen .fp-rvt{border-right:0;padding-right:0;border-left:2px solid var(--fps);padding-left:12px}
.fp.fpen .fp-ue,.fp.fpen .fp-rf b{text-align:left}
.fp.fpen .fp-n{float:left;margin-left:0;margin-right:8px}
.fp.fpen .fp-ban ul{padding:0 0 0 18px}
.fp.fpen .fp-names b{font-size:16pt}
.fp.fpen .fp-stats span{font-family:'Inter',sans-serif;font-size:9pt}
/* references (Surgery, two pages, the layout of the owner's posters) */
.fp-refs{gap:12px}
.fp-refs .fp-hd{margin-bottom:2px}
.fp-shelf{display:grid;grid-template-columns:repeat(5,1fr);gap:9px;position:relative;padding-top:2px}
.fp-shelf::before{content:"";position:absolute;left:-8px;right:-8px;top:196px;height:16px;border-radius:8px;background:linear-gradient(180deg,#fbf7ef,#e8dcc6);box-shadow:0 6px 12px rgba(60,40,10,.18)}
.fp-bk{display:flex;flex-direction:column;align-items:stretch;position:relative}
.fp-bkc{height:198px;display:flex;align-items:flex-end;justify-content:center;padding:0 6px}
.fp-bkc img{max-height:192px;max-width:100%;border-radius:3px;box-shadow:0 8px 16px rgba(0,0,0,.28)}
.fp-pn{width:128px;height:186px;border-radius:3px;background:linear-gradient(180deg,#fff 0 58%,#1e4f8a 58%);border:1px solid #c8d3e2;box-shadow:0 8px 16px rgba(0,0,0,.28);
  display:flex;flex-direction:column;align-items:center;padding:10px 6px;font-family:'Inter',sans-serif;color:#1e4f8a;text-align:center}
.fp-pn span{font-size:6pt;letter-spacing:1.5px;font-weight:800}.fp-pn b{font:800 15pt/1.05 'Inter',sans-serif;margin-top:12px}.fp-pn i{margin-top:auto;color:#fff;font-size:7pt;font-style:normal;font-weight:700}
.fp-bkt{margin-top:16px;flex:1;background:rgba(255,255,255,.92);border:1px solid var(--fpbd);border-radius:12px;padding:8px 7px;text-align:center;display:flex;flex-direction:column;align-items:center;gap:5px;box-shadow:0 4px 12px rgba(20,40,30,.06)}
.fp-bkt b{font:700 10.6pt/1.25 'Source Serif 4','NB Serif',Georgia,serif;color:var(--fpd)}
.fp-ed{display:inline-block;padding:1px 10px;border-radius:12px;background:var(--fpd);color:#fff;font:700 8.4pt/1.5 'Inter','Cairo',sans-serif}
.fp-bkt p{font-size:9.4pt!important;line-height:1.45!important;text-align:center!important}
.fp-rnote{margin:12px auto 0!important;width:max-content;max-width:100%;padding:5px 22px;border-radius:20px;background:var(--fps);color:var(--fpd);font:italic 600 9.8pt 'Inter','Cairo',sans-serif!important;text-align:center}
.fp-ls{display:flex;gap:14px;align-items:center;padding:14px 14px}
.fp-th{width:124px;height:100px;flex:none;border-radius:8px;overflow:hidden;background:#fff;box-shadow:0 3px 9px rgba(0,0,0,.16);display:grid;place-items:center}
.fp-th img{width:100%;height:100%;object-fit:cover;object-position:top}
.fp-thi{background:var(--fpb);border:1px solid var(--fpbd);box-shadow:none}.fp-thi .fp-i{width:40px;height:40px;color:var(--fpd)}
.fp-ls b,.fp-os b,.fp-gd b{display:block;font:700 11pt/1.35 'Source Serif 4','NB Serif',Georgia,serif;color:var(--fpd)}
.fp-ls p,.fp-gd p{font-size:9.6pt!important;line-height:1.5!important;text-align:start!important}
.fp-os{display:flex;flex-direction:column;align-items:center;text-align:center;gap:6px;padding:12px}
.fp-oth{width:100%;height:170px;display:grid;place-items:center}.fp-oth img{max-height:170px;max-width:100%;border-radius:4px;box-shadow:0 6px 14px rgba(0,0,0,.22)}
.fp-oth.fp-thi{border-radius:12px}.fp-oth .fp-i{width:64px;height:64px}
.fp-os p{font-size:9.3pt!important;line-height:1.5!important;text-align:center!important}
.fp-gd{display:flex;gap:12px;align-items:center;padding:10px 12px}
.fp-gi{width:46px;height:46px;flex:none;border-radius:12px;background:var(--fpb);border:1px solid var(--fpbd);display:grid;place-items:center}.fp-gi .fp-i{width:28px;height:28px;color:var(--fpd)}
.fp-gd>div:last-child{border-inline-start:2px solid var(--fps);padding-inline-start:12px}
/* a poster sent by the owner fills the page */
.fp.fpimg{padding:0;background:#fff}
.fpimg .fpbg{position:absolute;inset:-20px;background-size:cover;background-position:center;filter:blur(18px) saturate(1.1);opacity:.55}
.fpimg img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}
.page:has(>.fp.fpimg) .ftr{display:none}
/* fp:end */
'''


def main():
    global LANG
    makers = {'authors.html': authors, 'about.html': about, 'reviewers.html': reviewers,
              'howto-app.html': howto, 'howto-tools.html': tools, 'references.html': references}
    if not PED:
        makers['references-2.html'] = lambda: refs_srg(2)
    pages = {}
    for f, mk in makers.items():
        out = ''
        for LANG in ('ar', 'en'):
            out += mk()
        LANG = 'ar'
        pages[f] = out
    for f, s in pages.items():
        (C / f).write_text(s)
    css = CSS
    for k, v in (('DEEP', BK['deep']), ('PRI', BK['pri']), ('SEL', BK['sel']), ('BG', BK['bg']), ('BD', BK['bd']), ('GOLD', BK['gold'])):
        css = css.replace(k, v)
    ap = ROOT / 'src' / 'app.css'
    a = ap.read_text()
    a = re.sub(r'\n?/\* fp:start[\s\S]*?/\* fp:end \*/\n?', '\n', a).rstrip() + '\n' + css.strip() + '\n'
    ap.write_text(a)
    print(f'{BK["name"]}: {len(ed1)} chapters, {len(ids)} topics, {ncards} cards, {nq} questions; owner posters: {sorted(OWNER) or "none"}')


if __name__ == '__main__':
    main()
