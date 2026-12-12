# Topics removed from Medicine Master Review (owner, 12 Dec 2026)

«Remove emergency medicine chapter, add shock, sepsis and septic shock and anaphylaxis as topics to cardiology, no need for poisoning,
snakes and scorpions bites» — app and print.

- `content/topics/poisoning.html`, `envenomation.html` (old 10.1, 10.2) with their flashcards (`content/decks`), questions (`content/qbank`),
  Rapid Review cards (`content/rr`) and print short text (`content/print/short`).
- `content/img/chart_10.jpg`, `logo_ch10.webp`: the old chapter 10 (Medical Emergencies) picture and emblem; `chapter10.json`: the old
  chapter entry and the two topic entries of book.json.
- Done by `tools/rm_emerg.py` (run once). Way back: move the files to the same paths under content/, put the entries back into book.json
  (a chapter of their own or another chapter), then the normal pipeline (`/home/user/medbuild.sh`).
