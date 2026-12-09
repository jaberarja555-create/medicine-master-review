# Medicine Master Review (Internal Medicine), 1st edition 2026

Student book + app for Shendi University and Sudanese medical students, Student Master Note series, by Dr. Abdaljalil Abdalkareem Arja and
Dr. Alabass Abdulrahman. Fourth book after Obstetrics, Surgery and Pediatrics. **Built from the Surgery book's build system and its new design**
(owner, 9 Dec 2026: "build medicine book the same way as we build the other master review books, esp. the new design of obstetrics and surgery").
Read `/home/user/surgery-rapid-review/CLAUDE.md` (or the surgery repo) for every rule of the new design: they all apply here.

## Where the work lives (until the owner creates its own repo)
- No `medicine-master-review` GitHub repo exists yet (Claude cannot create repos). The project is developed in `/home/user/medicine-master-review`
  and saved with `/home/user/save_med.sh "<message>"` into the PRIVATE surgery repo, branch `ccr-38b3f943-ba1ode`, folder `medicine-master-review/`
  (worktree `/home/user/srg-ccr`). A new session: fetch that branch and copy the folder out. When the owner creates the repo
  (private, Claude GitHub app installed), move the folder there with its history.
- The copyrighted resource PDFs are only ever kept in a PRIVATE repo. `resources/Notes_and_Notes_MRCP_Hamad_2022.pdf` (115 MB) is over GitHub's
  limit and is not saved; its text is in `resources/text/notes_and_notes_2022.txt`.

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
`content/book.json`: 11 chapters, 56 topics (draft by Claude, 9 Dec 2026, owner to approve): 1 Cardiology · 2 Respiratory · 3 Endocrinology &
Diabetes · 4 Gastroenterology & Hepatology · 5 Nephrology · 6 Neurology · 7 Haematology · 8 Infectious & Tropical · 9 Rheumatology ·
10 Medical Emergencies · 11 Clinical Examination & OSCE. Every written topic is `"nb": true` (new design). A topic without a file shows "Coming soon".

## Build (same as Surgery)
`python3 build.py` → `docs/` (`SRR_OUT=build/prev` for a private build). After content changes:
`node paginate.js && python3 build.py && node tools/fill.js && python3 build.py && node check.js <shots dir>` (must print "All pages fit.").
Changes made to the Surgery build for Medicine: `toc_page_count()` (Contents pages follow the topics written; a fixed 3 crashed the app),
`ROOMY = {}` in paginate.js (Surgery's ch1/ch8 extra room removed).
Still Surgery's and to be replaced: front pages (tools/frontpages.py texts), cover `img/cover4.jpg`, chapter covers, app texts naming Surgery
(tools/v2book.json, src), glossary/abbreviations (Surgery's, add medicine terms), the Worker in server/, access keys.

## Writing (owner's rules, as in Surgery)
Formal textbook English, short complete sentences, every exam fact once per topic, numbers in the text, mg/dL first (mmol/L in brackets) for
glucose, calcium, etc.; haemoglobin and albumin in g/dL; standard headings; callout labels: Exam point · Exam trap(s) · Clinical caution · Key point ·
Best next step · Mnemonic · Distinguishing features · Local practice; callouts inside their section; tables instead of long inline lists;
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
- Still to do: flashcards and question bank (the app shows 0), chapter covers, the owner's reviewers.
