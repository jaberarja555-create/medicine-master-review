# Medicine Master Review (Internal Medicine), 1st edition 2026

Student book + app for Shendi University and Sudanese medical students, Student Master Note series, by Dr. Abdaljalil Abdalkareem Arja and
Dr. Alabass Abdulrahman. Fourth book after Obstetrics, Surgery and Pediatrics. **Built from the Surgery book's build system and its new design**
(owner, 9 Dec 2026: "build medicine book the same way as we build the other master review books, esp. the new design of obstetrics and surgery").
Read `/home/user/surgery-rapid-review/CLAUDE.md` (or the surgery repo) for every rule of the new design: they all apply here.

## Where the work lives
- Repo **jaberarja555-create/medicine-master-review** (private, created by the owner 9 Dec 2026), branch `ccr-38b3f943-ba1ode`; the history
  of the first day (when the project lived in the surgery repo, folder `medicine-master-review/`) came with it. Save with
  `/home/user/save_med.sh "<message>"` (commits here and pushes) or plain git.
- The copyrighted resource PDFs are only ever kept in a PRIVATE repo. `resources/Notes_and_Notes_MRCP_Hamad_2022.pdf` (115 MB) is over GitHub's
  limit and is not saved; its text is in `resources/text/notes_and_notes_2022.txt`.
- Live copy: built docs/ are copied into SMRA (`tools/to_smra.sh`, see State).

## Resources (`resources/`, text in `resources/text/`)
| File | What it is | Use |
|---|---|---|
| Owner_Internal_Medicine_notes.docx (`owner_notes.txt`) | Owner's OneNote notebook: 20 pages, CVS, respiratory, renal, spinal cord, Parkinsonism | His base book; keep his points |
| Kibreet_Notes_Internal_Medicine_part1.pdf (`kibreet1.txt`) | Dr Mousab Ibrahim (Kibreet) Khartoum reviews, 260 p: endocrine, CVS, tropical, GIT, neuro, resp, renal, rheum | **Local exam spine** (like Mojahid for Surgery): local answers, MCQ favourites |
| Kibreet_Notes_part2.pdf (`kibreet2.txt`) | 64 p: haematology, cardiology, rheumatology, emergencies | Same |
| Khartoum_Medicine_Cases_Dr_Mayada.pdf (`khartoum_cases.txt`) | 70 p long cases with Q&A: resp, CVS, neuro, tropical, GIT | Cases, exam questions, traps |
| MRCP_Only_Notes_Abuelgasim_2012.pdf (`mrcp_only_notes.txt`) | The Only MRCP Notes, 4th ed 2012, 546 p, © SudaMediCa | Facts only (old guidelines); never copy text or pictures |
| Notes_and_Notes_MRCP_Hamad_2022 (`notes_and_notes_2022.txt`) | Dr Yousif Hamad, 3rd ed 2022, 1898 p | Updated facts; never copy |
| elzohry/Elzohry_*.pdf (`Elzohry_*.txt`) | El-Zohry internal medicine notes: cardiology, respiratory, gastro, nephrology, endocrine, neurology, rheumatology | Classic exam lists and classifications; never copy |
- Guideline first, local practice as a small note (`nbx loc`), old local answers as **Exam trap** (same rule as Surgery). Current guidelines used:
  ESC 2023 ACS, ESC 2024 chronic coronary syndromes, NICE, WHO (malaria, TB, HIV), KDIGO, GOLD, GINA, ADA, ESC HF 2021/2023.

## Book plan
`content/book.json`: 11 chapters, 90 topics. **Order (owner, 9 Dec 2026):** 1 Cardiology · 2 Respiratory Medicine · 3 Nephrology · 4 Gastroenterology ·
5 Neurology · 6 Infectious & Tropical Diseases · 7 Endocrinology · 8 Haematology · 9 Rheumatology · 10 Medical Emergencies ·
11 Clinical Examination & OSCE. Every written topic is `"nb": true` (new design). A topic without a file shows "Coming soon".

## Build (same as Surgery)
`python3 build.py` → `docs/` (`SRR_OUT=build/prev` for a private build). After content changes:
`node paginate.js && python3 build.py && node tools/fill.js && python3 build.py && node check.js <shots dir>` (must print "All pages fit.").
Changes made to the Surgery build for Medicine: `toc_page_count()` (Contents pages follow the topics written; a fixed 3 crashed the app),
`ROOMY = {}` in paginate.js (Surgery's ch1/ch8 extra room removed).
Still Surgery's and to be replaced: front pages (tools/frontpages.py texts), cover `img/cover4.jpg`, chapter covers, app texts naming Surgery
(tools/v2book.json, src), glossary/abbreviations (Surgery's, add medicine terms), the Worker in server/, access keys.

## Writing (owner's rules, as in Surgery)
Formal textbook English, short complete sentences, every exam fact once per topic, numbers in the text, mg/dL first (mmol/L in brackets) for
glucose, calcium, etc.; haemoglobin and albumin in g/dL; standard headings; callout labels: Key point(s) · Common mistake(s) · Clinical caution · Next step in management ·
Mnemonic · Distinguishing features · Local guideline (owner, 9 Dec 2026: "I don't like words such as exam trap, exam point; the book professional
in everything": no "exam", "MCQ" or "expected answer" in the text; Rapid Review boxes are "Clinical scenario(s)" and "Common mistake(s)"; owner, 9 Dec 2026: "pitfall is a difficult word for Sudanese students"); callouts inside their section; tables instead of long inline lists;
"Monitoring the response" wherever treatment is given; no cramped `.nbflow` with long text (use a Step | Treatment table).

## State
- 9 Dec 2026: project set up; model topic 1.1 `ihd` written. Owner asleep; asked: "build the book and go through all resources and make the
  best you can".
- 9 Dec 2026 (later): **all 11 chapters, 56 topics written in the new design** (650 pages, "All pages fit"). Rapid Review: one card per topic
  in `content/rr/<topic>.json` (short-topic format), written by `tools/rr/ch1.py … ch11.py` (helper `tools/rr/mk.py`; re-run a chapter script
  after changing its topics). About 250 medicine abbreviations and 500 glossary terms added (AR, MR, PR, PA re-defined for medicine).
  Mnemonic tiles enlarged to 12–12.5 pt (end of src/app.css).
- Build changes for Medicine: `ROOMY = {ch11: 70}` in paginate.js; pipeline `/home/user/medbuild.sh` (mark_nb, topic_sub, paginate, build,
  fill, build, check); helpers `tools/tpages.py <id>` (pages of a topic), `tools/pgtext.py <page>` (text of a page), `tools/appwords.py`
  (text nodes that are exactly an app word: they get translated by the language layer; the front-matter and Rapid Review running-head
  hits are expected).
- Rules learned: no rowspan in tables; never a cell that is exactly an app word ("Marked", "hard", "All", "Home"…); write cross-references
  as bare numbers ("see 8.4"), the build adds the topic name and link.
- Review copy (account jaberarja555): https://claude.ai/artifact/8mSQwMaHuDiEmPje4biGYV (artifact/index.html + content/img as img/<name>, fonts as img/fonts/<name>).
- **Live (9 Dec 2026, owner: «put it with the other books in the living and also in SMRA»; paid like the others):** own brand (prefix `mrr`,
  book 'med', codes MMR-, maroon palette, emblem drawn as SVG: stethoscope + heart with ECG over an open book, cover `img/cover_med.jpg` = the
  owner's cover), front pages for Medicine (tools/frontpages.py; no Reviewers page until the owner sends names; card/question counts hidden while
  there are none), key_hash = SHA-256 of the 'med' key (obstetrics migration 028), no Worker (book.json access.server null, no public_key).
  Hosted by SMRA: `tools/to_smra.sh <obstetrics checkout on ccr-38b3f943-ba1ode>` copies docs/ into ishrah/bk/medicine (served at
  https://studentmasterreview.com/books/medicine/); then release SMRA (bump SHELL in ishrah/sw.js, tools/ishrah/stamp.py, push both ccr branches).
  Old platform (obstetrics main platform/js/catalogue.js) opens that address. Admin shows Medicine.
- Still to do: chapter covers, the owner's reviewers.
- **Flashcards and question bank (owner, 9 Dec 2026: "make the q bank and flashcards"):** every topic has cards and single-best-answer
  questions, written by `tools/qc/ch1.py … ch11.py` with `tools/qc/w.py put(id, cards, questions)`: card = (section, question, answer, level 1–3);
  question = (stem, 5 options, correct index, explanation, k, level), `k` = a short exact phrase of the topic text (the build links the
  explanation to that place; w.py warns when it is not found). Options are shuffled per stem (fixed seed) so answers spread over A–E; lists
  of numbers stay in order. Re-run a chapter script after changing its topics. Original wording only (never copied from the MRCP books).
  Totals: 2,880 cards (1,353 easy, 1,377 medium, 150 hard) and 663 questions.
- **Larger case-based question bank (owner, 10 Dec 2026: "medicine is big … make the exam-related q bank bigger; only few hard questions"):**
  `tools/qc/x1.py … x10.py` (NEW chapter numbers: x1 Cardiology … x9 Rheumatology, x10 Emergencies and OSCE) add clinical-case questions with
  `w.add(id, questions)` (same tuple format; the correct option is written first and shuffled per stem; stored with `"x": 1`). `w.put` keeps
  the `x` questions, so the old chN.py scripts can still be re-run; re-running an x script replaces its own questions. Bank: 1,320 questions
  (458 easy, 644 medium, 218 hard; 657 new).
- **Denser pages (owner, 9 Dec 2026: "a lot of empty spaces, a whole page just has angina risk factors, over 600 pages, distortion from the
  beginning"):** 13 pt text kept; tighter base spacing (CSS block "Medicine density" before fp:start); fillNb stretches only up to --ft 4 and
  --fgap 16 px; short lists (4+ items) run in two columns (`ul.nbl.c2`, and `span.nbcg` inside two-column tables; never in 3+ column tables);
  tables of 2+ tall rows and lists of 3+ items may break between rows/items; planner reserve 32 px (ROOMY ch3/ch4 55, ch7 60, ch11 70: these
  ran over the footer); no build-time `vj` spacing on new-design pages. Book 660 → 576 topic pages; after the fill the median page ends 34 px
  above the footer. Contents on 2 pages (N_CONTENTS 2, packed from the top, maroon header); authors photo copied from Surgery. Topic links:
  numbers after "−", "activity", "score" or before "or less / =" are no longer turned into topic links (the T-score −2.5 had become a link to 2.5).
- **Textbook titles and structure, chapter 1 (owner, 9 Dec 2026: "titles are bad … real book is not like this; work on the beginning of the
  book and chapter one"):** one disease per topic with the title a textbook uses (1.1 Stable Angina, 1.2 Acute Coronary Syndromes, 1.3 Heart
  Failure, 1.4 Acute Rheumatic Fever, 1.5 Valvular Heart Disease, 1.6 Infective Endocarditis, 1.7 Cardiac Arrhythmias, 1.8 Hypertension,
  1.9 Cardiomyopathies, 1.10 Pericardial Disease, 1.11 Diseases of the Aorta); sections in textbook order (Definition → Causes → Clinical features →
  Investigations → Management → Complications) under part bands. Done with `tools/restructure.py` (load / pick / write blocks of a topic) and
  `tools/ch1_structure.py` (already run; old ihd / myo-peri files removed). Rapid Review cards follow (`tools/rr/ch1_split.py`, called from ch1.py).
  Every chapter in book.json has an `intro`: a chapter without a chcover picture opens with a typographic page (build.py `chapter_cover`, class
  `chop`: big chapter number, intro, "In this chapter" with each topic's sub line; CSS "Medicine chapter opening page"). Contents shows no
  tap-meaning marks (`.toc` in TSKIP). Chapters 2–10: same treatment (owner, 9 Dec 2026: "yes do that"), see below.
- **Professional wording, no old guidelines (owner, 9 Dec 2026: "we should [not] say such things [as] Older local notes; use professional
  language", then "we don't need to say what older guideline or things no longer used: remove them; if local guidelines, just say local
  guideline"):** never write "older notes", "local notes", "local MCQs", "earlier guidelines gave …", "the earlier definition …", "no longer
  used/recommended" or "outdated": state only the current fact (Exam point / Exam trap). A local protocol that differs is a callout
  `<div class="nbx loc"><span>Local guideline</span>…` (🏥) with the international guideline named after it. Former disease names (Wegener's,
  NAFLD) stay. Rapid Review cards are cleaned by `tools/rr/clean.py` (run by medbuild.sh).
- **Pictures from the resources (owner, 9 Dec 2026: "can't you add images from the resources I gave you"):** 71 pictures from the owner's
  OneNote notes and the Kibreet notes (clinical signs, X-rays, CT, ECGs, blood films, drawings) placed by `tools/addfigs.py <extracted dir>`
  (list F: source, name, topic, section, caption, crop; files `content/img/r_*.jpg`; re-running replaces them and renumbers every topic's
  figures). Printed labels, slide titles, copyright lines and eye bars cropped; shutterstock-marked ECGs not used. Not used: the published MRCP
  books and El-Zohry (copyrighted). Picture rows are compact for Medicine (build.py figruns: single 280 px, rows 240 px high).
- **Logo and colours (owner, 9 Dec 2026, his heart logo: "match the colors"):** emblem = the owner's heart with an ECG in navy/teal rings
  (`content/img/med_logo_master.png`; v2_logo, logo2/logo3, icons, brand-mark/brand-icon SVG made from it); app palette navy #032844 /
  blue #0E5E80 / ice #F2F7F9 with gold #C9A24A as the accent (his mock-up). Chapter colours stay (Cardiology red).
- **Chapter opening pages (owner's mock-up, 9 Dec 2026: "be creative about the chapter page like this, match the colour and logo"; "the
  cardiology colour red is ok, match the red colour to the chapter page"):** build.py `chapter_open` (class `cop`): navy header with the emblem
  and gold "Master Review", a glowing chapter drawing over an ECG line, Part pill, chapter band, "In this chapter" with a line icon per topic
  (`ICO`, `TICO`, `CHICO` in build.py), navy series band. Tab, badges, pill, page numbers, ECG glow and accent waves take the chapter colour.
  Chapters with 5 topics or fewer also show the chapter intro.
- **Textbook tables and Rapid Review pages (owner, 9 Dec 2026: "not like textbook design … bad empty space and disorganized text";
  "a new topic appears down in the page or a topic ends on a new page"; "Benzodiazepine s" broke over two lines):** a table that followed
  another table gets its own `<h4>` title (`tools/table_titles.py`, done); tables use fixed column widths and build.py `nb_colw` widens a
  column to its longest word (Inter measured with PIL); in a 3+ column row all cells are listed one point per line when one is; a short
  comparison table is never split; the last page of each topic has class `tend` and only it may end short (fillNb lets other pages open up
  to --ft 7 and --fgap 40). Rapid Review (paginate.js): every topic starts on a new page and is shared evenly over its pages; fillRq opens
  the lines and sections (CSS "Medicine Rapid Review" at the end of src/app.css).
- **Textbook structure, chapters 2–10 (owner, 9 Dec 2026: "yes do that", after chapter 1):** 59 → 90 topics in the book (667 pages). Joined topics
  were split into one disease per topic (2 Asthma · COPD · Pneumonia · Bronchiectasis and Lung Abscess · ILD · Sarcoidosis · PE · Pulmonary
  Hypertension · Diseases of the Pleura · Lung Cancer · Respiratory Failure; 3 Diabetes · Hyperglycaemic Emergencies · Hypoglycaemia ·
  Thyrotoxicosis · Hypothyroidism · Pituitary · Cushing's · Adrenal Insufficiency · Endocrine Hypertension · Calcium; 4 Dyspepsia and Peptic
  Ulcer · Upper GI Bleeding · Jaundice · Viral Hepatitis · Cirrhosis · IBD · Malabsorption; 5 AKI · CKD · Nephrotic Syndrome ·
  Glomerulonephritis · Sodium and Potassium · Acid–Base; 6 Stroke and TIA · Epilepsy · Headache · CNS Infections · Spinal Cord · Peripheral
  Neuropathy · Myasthenia and Myopathies · Parkinson's · MS · Other Neurological Disorders; 7 Anaemia · Haemolytic · Sickle Cell ·
  Thalassaemia · Bleeding Disorders · Thrombophilia and Anticoagulants · Haematological Malignancies; 8 Malaria · TB · HIV · Kala-azar ·
  Schistosomiasis · Dysentery and Intestinal Parasites · Enteric Fever · Brucellosis · Dengue and VHF · PUO; 9 Approach to Joint Disease and
  Septic Arthritis · RA · Osteoarthritis · SLE · Systemic Sclerosis and Other CTD · Spondyloarthritis · Gout and Pseudogout · Vasculitis;
  10 Poisoning · Snake Bite and Scorpion Sting · Shock · Sepsis · Anaphylaxis), with new opening paragraphs and part bands. Done by
  `tools/ch2_11_structure.py` (reads the sources from commit 95155a2 through `restructure.REV`, so it can be re-run; `split_at` cuts one
  section into several; a title used twice in a file is keyed "Title #2"). Rapid Review cards split by `tools/rr/ch2_11_split.py` (called at
  the end of ch2.py … ch10.py). Free topics = first topic of each chapter. 67 cross-references renumbered; figure captions renumbered;
  `tools/addfigs.py` rows point at the new topics (do not run addfigs without the extracted source folder). "N times" is never a topic
  link (XR_UNIT). Mid-topic pages may now open to --ft 12 and --fgap 56 (fillNb) so pages end near the footer.
- **New order, names, colours, logo and chapter pages (owner, 9 Dec 2026, with his ChatGPT mock-ups: "Cardiology is chapter 1, respiratory 2,
  Nephrology 3, Gastroenterology 4 (no need to say hepatology), Neurology 5, infectious 6, Endocrinology 7 (no need to say diabetes),
  Hematology 8, Rheumatology 9 … use the perfect design made by ChatGPT even the cardiology one, and the new chapter colours"):**
  `tools/chorder.py` (already run, do not run again) reordered book.json and renumbered topic numbers, cross-references ("see 3.1") and figure
  numbers in topics and Rapid Review cards; layout.json chapter keys and paginate.js ROOMY were re-keyed. **The generator scripts keep their OLD
  file numbers** (tools/rr/chN.py and tools/qc/chN.py: ch3 = Endocrinology, ch5 = Nephrology, ch6 = Neurology, ch7 = Haematology, ch8 =
  Infectious). Colours: 1 #C62828 · 2 #0F7C86 · 3 #1E7B34 · 4 #A8741A · 5 #1556B5 · 6 #D35400 · 7 #7B1FA2 · 8 #A3144F · 9 #9C6B30 ·
  10 #455A64 · 11 #3949AB; header shades in build.py `CHHD`. **Logo:** the owner's new emblem (stethoscope over lungs, liver and kidneys with an
  ECG, navy/teal rings) is `content/img/med_logo_master.png`; `python3 tools/logo.py` makes every logo and icon file from it (the old heart
  emblem is kept as med_heart_logo.png). **Chapter opening pages** (build.py `chapter_open`, CSS "Medicine chapter opening page in the owner's
  mock-ups"): header in the chapter shade with the emblem and "MEDICINE / Master Review", the chapter picture `content/img/chart_<no>.jpg`
  faded in on the right (2–9 cut from his mock-ups; 1 = the heart of his earlier emblem on a red glow; 10–11 drawn), gold waves, part pill,
  chapter band, "In this chapter" with an icon tile per topic, series band. The emblem on each chapter page takes the chapter's header colour
  (owner, 9 Dec 2026: "the logo colour must match the place colour"): `python3 tools/chlogo.py` writes `content/img/logo_ch<N>.webp`
  (navy/teal parts recoloured to CHHD, silver and white kept); re-run after tools/logo.py. The book's offline copy re-downloads a picture
  whose content changed under the same name (src/sw.js `H`, picture hashes from build.py). The same pictures are the app's chapter pictures (v2.book.js
  `chImg`, build.py `chimg`) and the faded pictures of the Contents bands (`CH_IMG`).

## HANDOVER (12 Dec 2026): print books without OSCE, ≤ 250 pages each, + one small OSCE book — unfinished, continue here
Owner (12 Dec 2026, after the Surgery print cost came out high): «I want all the OSCE to be as one separate pdf book … make pdf print for
all obstetric, surgery, pediatric and medicine without OSCE and try to make the pages like 200 for each book, and small OSCE book … 200 or
250 is the maximum for the books». How to shorten = his Obstetrics rule (1 Dec 2026): «keep the facts as much as possible, reduce the
wording, the unnecessary pictures and other things». Shortening is PRINT ONLY (the app keeps its full text). Every number of the app topic
must stay in the print text (`python3 tools/print/numcheck.py <topic ids>` in Surgery/Medicine: every number of the app topic main column must be found in content/print/short/<id>.html).
Work branch in all four repos: `ccr-6365750d-48evi6` (Medicine's own branch is ccr-38b3f943-ba1ode; this work is on ccr-6365750d-48evi6,
push with `git -c push.negotiate=true push -u origin ccr-6365750d-48evi6`). Nothing goes to a live branch without the owner's word.

**State per book (whole PDF pages = front + Contents + body):**
| Book | Command (main book, no OSCE) | Now | Target | What is left |
|---|---|---|---|---|
| Obstetrics | `PART=main python3 tools/print/build.py 1 2 3 4 5 6 && node tools/print/render.js` | **175 (done)** | ≤ 250 | nothing; OSCE part below |
| Surgery | `PART=main python3 tools/print/build.py && node tools/print/render.js` (`QUICK=1` = one layout, prints pages per chapter, ~1 min) | 359 body | ~200–240 | print-only short texts `content/print/short/<id>.html` for chapters 2–17 (chapter 1 done: 25 → 16 pages); about −35 % wording, fewer pictures/boxes, as Obstetrics |
| Medicine | `PART=main python3 tools/print/build.py && node tools/print/render.js` | 274 (3 front + 2 Contents + 268 body) | ≤ 250 | look at the PDF (fonts `pdffonts` = only CID TrueType, layout); cut ~25 pages: print-only short texts `content/print/short/<id>.html` (done: acs 1,995 → 1,692 words, −1 page; malaria 2,088 → 1,678, two spleen photos dropped; numcheck clean). Expect ~15 % fewer words in most of the ~60 other topics; biggest first: diabetes, tb, heart-failure, arrhythmias, valvular, stroke, hiv, poisoning, pleura (QUICK after acs: 1:45 2:35 3:16 4:20 5:27 6:33 7:30 8:19 9:19 10:11, 261 incl. 6 abbreviation pages) |
| Pediatrics | `PRINT=1 PART=main python3 tools/nd/build.py && node tools/nd/print.js` (`QUICK=1` too) | 288 body (QUICK) | ≤ 250 | full print.js run not tried yet; then: let a topic run on after the previous one (as Surgery `TTROOM`), maybe 10.4 pt, an Abbreviations list (others have one), shortening; ask the owner whether chapter 16 Drugs stays (it was archived for the House Officer handbook in Obstetrics and Surgery) |

**Tools made (12 Dec 2026):**
- Surgery and Medicine share the SAME print tools (book-neutral): `tools/print/{build.py, paginate.js, render.js, print.css, frontmatter.js,
  fixes.py}` + per-book `content/print/print.json` ({name, subject, edition, year, stem, pdf, print_color, osce: [chapter nos], front_ids,
  cover_app, cover_print}). Medicine got a copy of Surgery's (fixes.py emptied, hardwords.json = Surgery's list for now: make a medicine
  list). `PART=main` leaves out the chapters in `osce`; `PART=osce` builds only them, numbered `OSCE_NO` (env), with no abbreviations;
  render.js then takes `START` (first page number) and writes `build/print/<stem>_osce.pdf` + `<stem>_osce.json` (pages, start, chapters with
  their pages) and stops (no front pages). Running head in osce mode «OSCE Master Review · 1st edition».
- Obstetrics: `PART` in tools/print/build.py drops (main) or keeps only (osce) the short-text `<sec>` whose title matches «(OSCE» or «OSCE
  station» (PPH, eclampsia, shoulder dystocia, cord prolapse drills; normal delivery, episiotomy, partogram, CTG stations); chapter 7 is the
  OSCE chapter. **render.js has no PART/START yet** (add as in Surgery before making the OSCE book).
- Pediatrics: `tools/nd/build.py` with `PRINT=1` = A4 print (no med.css, slim chapter band instead of the chapter cover, writes
  build/nd/pd_print.html; `PART`, `OSCE_CH=[15]`, `OSCE_NO`); `tools/nd/paginate.js` takes `window.__hmax` (A4 = 992) and puts the slim band
  at the top of the chapter's first page; new `tools/nd/print.js` = A4 render (drawing sizes, per-topic search like pages.js, running head,
  `START`, checks, front = cover5.jpg + frontmatter.js + one-page Contents) → `build/nd/Pediatric_Master_Review.pdf`; PART osce →
  `pd_osce.pdf/json`. Front texts `content/print/front.json` (8 reviewers from page 004; OSCE named as a separate book).
- `tools/print/frontmatter.js` is the same file in the four repos (Reviewers page only when front.json has reviewers).
- Front texts of every book say the OSCE stations are in the separate book «OSCE Master Review».

**The OSCE book (not started):** run each book with PART=osce and running page numbers (START = 1 + pages before), e.g. Obstetrics (ch 7 +
the station sections, grouped into OSCE topics), Surgery ch 18 (~11k words ≈ 38 pages), Medicine ch 11, Pediatrics ch 15; then a small combiner
script (in obstetrics tools/print, e.g. osce_book.py) that makes a cover + Contents from the four `*_osce.json` files (Part I Obstetrics …
Part IV Pediatrics) and merges the PDFs (pypdf). Keep it small: Arabic only in the general frames (opening/closing, history frame,
counselling), condition stations as English «Ask | Points toward» tables, few photos (Obstetrics precedent, CLAUDE.md "About 200 pages").

**Word counts** (app text, all chapters): Surgery 117.8k (OSCE 10.8k), Medicine 85.8k (OSCE 7.9k), Pediatrics 75.2k (OSCE 11.4k, drugs 1.8k);
Obstetrics short text ≈ 348 words a page. Rule of thumb: ~300 words a page with pictures and tables.

**Order of work:** 1) Medicine to ≤ 250 (closest), 2) Pediatrics full run + reductions, 3) Surgery short texts ch 2–17, 4) OSCE book,
5) send the owner the five PDFs with a short Arabic report. Checks for every PDF: `pdffonts` only CID TrueType; no text past a page foot
(render stops); no picture lost from its text; titles not at the foot.

**Owner, 12 Dec 2026 (latest, overrides «remove the chapter beginning pages»): KEEP THE CHAPTER COVERS in every print book.**
- Surgery and Medicine (tools/print/build.py `opener()` now writes only a slim band): bring back the full chapter cover page on its own
  page (picture, Part, Chapter N, title, «In this chapter» with topic pages), as in the Obstetrics print book; the old cover code is in
  the git history just before the commit that made the slim band. Pediatrics (tools/nd/build.py, `PRINT=1` writes `cov slim`): use the
  normal `cov` chapter cover in print too.
- Each cover adds about one page per chapter (Surgery +17, Medicine +10, Pediatrics +15), so the print-only text cuts must be that much larger.
- Why Surgery and Pediatrics PDFs were not delivered yet: both are far above 250 pages (Surgery 359 body pages, Pediatrics about 288) and
  can only come down by rewriting each topic as a print-only short text (Surgery about −35 % words in chapters 2–17, Pediatrics about −20 %);
  that is many hours of topic-by-topic work and the previous account's limit ran out first. Medicine: acs and malaria short texts done.

## HANDOVER 2 (12 Dec 2026, evening) — read this first; it overrides parts of HANDOVER above
**Owner's latest instructions (12 Dec 2026, verbatim):**
1. «Remove emergency medicine chapter, add shock, sepsis and septic shock and anaphylaxis as topics to cardiology, no need for poisoning,
   snakes and scorpions bites» → Medicine book: chapter 10 «Medical Emergencies» (topics poisoning, envenomation, shock, sepsis, anaphylaxis)
   goes. `shock`, `sepsis` (title should read «Sepsis and Septic Shock») and `anaphylaxis` become topics 1.12–1.14 of Cardiology;
   `poisoning` and `envenomation` leave the book (archive their files, as Surgery did with its drugs chapter, do not delete history).
   NOT DONE YET. Not stated whether only the print book or also the app: the wording ("remove the chapter") reads as the book itself (app and
   print). If unsure, ask the owner in one line. Steps for the app: book.json (move the 3 topics into chapter 1, delete chapter 10, OSCE
   becomes chapter 10; chapter colours/CHHD/chart_<no>.jpg/logo_ch<N>.webp are keyed by chapter number: re-key 11 → 10), renumber topic
   numbers, cross-references ("see 10.3") and figure numbers (tools/chorder.py shows how it was done once — do not re-run it as is), flashcards /
   questions (`tools/qc/*`: decks follow topic ids, so they survive; chapter filters by number change), Rapid Review cards (content/rr/<id>.json),
   layout.json keys, then the normal pipeline `/home/user/medbuild.sh`, `tools/to_smra.sh` to update SMRA (owner's OK before any live push).
   Print: content/print/print.json `osce` list holds chapter numbers (11 → 10); PART=main rebuild; render.js.
2. «Don't force to short topics, the 250 rules is not like forced fix, I don't want to short in level that affect the content it self»
   → ≤ 250 pages is a target, NOT a hard limit. Shorten only wording, repeated points, unnecessary pictures; never cut content to reach a
   number. A print book a little over 250 is acceptable. Surgery must NOT be cut by 35 % (that was the old plan): do only the safe levers
   (spacing, repeated sentences, low-value pictures) and accept the page count that gives.
3. «Make notes for the other accounts because we are reaching limit» → this section.

**State of the print books (branch ccr-6365750d-48evi6 in all four repos):**
| Book | PDF | State |
|---|---|---|
| Obstetrics | 175 p | done |
| Medicine | 247 p (build/print/Medicine_Master_Review.pdf; sent to owner) | done, but must be rebuilt after instruction 1 (chapter 10 removed: about −15 pages) |
| Pediatrics | 250 p (build/nd/Pediatric_Master_Review.pdf; body 243, Contents 2 pages, fonts embedded) | DONE and sent to the owner on 12 Dec 2026. Open question for the owner: does chapter 16 Drugs stay in print (archived in the other books), and does the Medicine instruction (no emergency chapter) also apply to Pediatrics chapter 14? |
| Surgery | not made (QUICK 373 p) | see below |
| OSCE book | not started | see HANDOVER above (PART=osce per book + combiner) |

**Pediatrics print changes (print only, app untouched):** tools/nd/build.py `cols2()`: lists of 4+ short items in two columns (`ul.b.c2`),
short items in narrow cells of 3+ column tables run on with " · " (`span.run`); SLIM_CSS: 10.4 pt text and tighter print spacing (h2
4.6/1.8 mm, tables 2/3.2 mm, boxes 2.8/3.2 mm, figures 2.8/3.6 mm); topics run on after each other (`window.__runon`, MINTOPIC 70 mm);
print.js: cost weight PW 2000, falls back to the plain layout when it is shorter, QUICK prints free space (`FREE=1` per page, `STATS=1`
heights by element), 2-page Contents (`CT1=1` for one page). Print-only short texts content/print/short/<id>.html (36 topics): exam-trap and
next-step lines that only repeat the topic removed automatically (tools/print/shorten.py `prunetraps`: a line goes only when every bold phrase
and number in it is found elsewhere in the topic; boxes whose title holds a fact are kept), ~45 low-value photos removed (ORS sachets, normal
heart, pallor, liver stigmata, extra rash/film photos…), some leads shortened (upper-airway, development, limp, haemolytic, bleeding, liver,
constipation, etat, bites…). `python3 tools/print/numcheck.py $(ls content/print/short|sed 's/.html//')` = no number missing.
After instruction 2, do not shorten Pediatrics further.

**Surgery print:** tools/print/render.js = Medicine's (app chapter covers; `STATS=1` with QUICK added). QUICK 373 pages: tables ≈120 pages,
pictures ≈32, callouts ≈38, headings ≈21, covers 17. Callouts hold unique facts (automatic pruning finds no repeats: `prunecall` in
tools/print/shorten.py). Safe levers to try, in order: print spacing like Pediatrics (h2/table/box/figure margins in tools/print/print.css —
shared copy with Medicine, change Surgery's copy only or both and re-check Medicine), drop low-value pictures (stock-type, normal anatomy,
duplicated signs), ul.c2 for short lists, then light wording only (instruction 2). Report the resulting page count to the owner; no 35 % cut.

**Commands:** Surgery/Medicine `PART=main python3 tools/print/build.py && QUICK=1 node tools/print/render.js` (pages per chapter, ~1 min),
full `node tools/print/render.js` (10–15 min). Pediatrics `PRINT=1 PART=main python3 tools/nd/build.py && QUICK=1 node tools/nd/print.js`.
Checks: `pdffonts` all embedded; look at a few pages (`pdftoppm -r 50`); no "WARNING: text past the foot".
Then send the owner the PDFs (SendUserFile, attach) with a short Arabic report, and commit + push the branch.

**Owner, 12 Dec 2026 (latest, replaces shortening as the main way to save pages):** «Instead of forcing to short important topics we shall
focus on removing unpopular topics such as poison and scorpions bites and such things they don't come on exams, even in pediatric».
→ To reduce print pages, REMOVE whole topics that are not examined; do NOT shorten important topics. Done so far: nothing yet.
- Medicine: poisoning and envenomation go (see instruction 1 above; shock, sepsis, anaphylaxis move to Cardiology).
- Pediatrics: 14.3 Poisoning and 14.4 Snake & Scorpion Envenomation go (topic ids `poisoning`, `bites`); 14.1 Triage (ETAT) and 14.2 Status
  epilepticus stay (examined) — ask the owner where they go if chapter 14 is dissolved (e.g. ETAT to chapter 1 or 5, status to Neurology 11).
- Look for other rarely examined topics in every book (check the MCQ banks and Khartoum/Shendi cases in resources/ for how often a topic is
  asked) and give the owner a short list to approve BEFORE removing anything else. The removed topics' print short texts
  (content/print/short/) can simply be left unused.
- It is not yet confirmed whether removals are print only or also the app: ask the owner in one line (Medicine wording suggested the book itself).
**Owner answers (12 Dec 2026):** «Yes both app and pdf and yes move to related chapters» → the removals apply to the APP and the PRINT books.
Pediatrics: chapter 14 is dissolved; ETAT (`etat`) moves to a related chapter (Chapter 5 Infectious Diseases next to the febrile/seriously ill
child, or Chapter 1) and Status epilepticus (`status`) to Chapter 11 Neurology after Epilepsy; `poisoning` and `bites` leave the book
(archive the files with their cards/questions/RR cards, as Surgery's drugs). Medicine: chapter 10 removed, shock / sepsis and septic shock /
anaphylaxis → Cardiology, poisoning and envenomation archived. Renumber chapters, topics, cross-references, figures, chapter covers and
the print `osce` chapter numbers; rebuild apps and PDFs; the live apps change only after the owner sees a preview.

## Print book in the Surgery style, with OSCE (19 Dec 2026, owner: «Bring back the osce to the pediatric book and also start on medicine»)
- The print tools are again the SAME files as Surgery's (tools/print/build.py, render.js, paginate.js, print.css, frontmatter.js, shorten.py,
  shelf.py, cover_text.py, cover1line.py copied from surgery-rapid-review ccr-6365750d-48evi6); fixes.py and hardwords.json stay Medicine's.
- The OSCE chapter is in the print book again (content/print/print.json `osce: []`); build with `python3 tools/print/build.py && node
  tools/print/render.js` (no PART). → build/print/Medicine_Master_Review.pdf, 267 pages (6 front + 261 body, with 5 Abbreviations pages
  first and chapter 10 Clinical Examination & OSCE), all fonts embedded.
- «Student Master Review Series» everywhere: cover_med.jpg series line redrawn (tools/print/cover_text.py; the app uses the same picture).
- Front pages in Surgery's format (content/print/front.json): «هذه الطبعة» with the 10 chapters, the series shelf with the Obstetrics, Surgery
  and Pediatric covers (content/img/series_*.jpg) and the QR panel, disclaimer and copyright with the short ban list, thanks on the authors page.
