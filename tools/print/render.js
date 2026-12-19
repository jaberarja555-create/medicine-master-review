// Surgery print book → PDF on A4 in the design of the Obstetrics print book (owner, 12 Dec 2026). Usage:
//   python3 tools/print/build.py && node tools/print/render.js            (PREVIEW=1: the PDF stops after chapter 1)
// Lays build/print/srg_print.html out with tools/print/paginate.js (our own page maker), searches per topic for the layout that leaves the
// fewest bad page feet, writes each topic's page into its chapter cover, puts the running head (the book · the page's chapter) and the
// page number on every page and prints body.pdf. The front pages are the app's cover as a print-quality picture, then About the authors,
// About this edition, Reviewers and References written for the print book (tools/print/frontmatter.js, texts in content/print/front.json;
// owner, 12 Dec 2026), followed by a Contents in the style of a printed textbook; the body pages are numbered from 1 (front pages carry no number). Contents rows and «In this chapter» rows link to their pages.
const path = require('path'), fs = require('fs');
const { chromium } = require('playwright');
const ROOT = path.resolve(__dirname, '..', '..');
const OUT = path.join(ROOT, 'build/print'), TAG = process.env.TAG ? '_' + process.env.TAG : (process.env.PART === 'osce' ? '_osce' : '');   // TAG: a second run beside the first
const MM = 96 / 25.4, HM = Math.floor(262.6 * MM);
const PREVIEW = +(process.env.PREVIEW || 0);     // 1 = the PDF ends with chapter 1 (the whole book is still laid out for the page numbers)
const CFG = JSON.parse(fs.readFileSync(path.join(ROOT, 'content/print/print.json'), 'utf8'));   // the book's name, files, cover (same tools in every book)
const PART = process.env.PART || '';             // osce: only the OSCE part, numbered from START, with the OSCE book's running head; no front pages
const START = +(process.env.START || 1);
const BOOKHEAD = PART === 'osce' ? '<b>OSCE Master Review</b> · 1st edition' : '<b>' + CFG.name + '</b> · ' + CFG.edition;
const FRONT_IDS = CFG.front_ids || ['p1'];          // the app's cover; the other front pages come from tools/print/frontmatter.js
const fm = require('./frontmatter');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 800, height: 1000 } });
  const SRC = process.env.SRC || CFG.stem + (PART === 'osce' ? '_osce' : '') + '.html';     // SRC: another build of the book (build.py with OUTNAME), to compare layouts side by side
  const load = async () => { await p.goto('file://' + path.join(OUT, SRC), { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250); };
  // every title on one line (owner, 9 Dec 2026): a title that wraps is set a little smaller, step by step, down to its floor
  const FIT = [['.cov h1', .6], ['.cov li span', .72], ['.tt b', .7], ['h2 .st', .74], ['h4', .78], ['.box .bh', .8], ['.pb', .8]];
  const fitTitles = () => p.evaluate((FIT) => {
    const nl = el => { const r = document.createRange(), tops = []; const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      for (let t = w.nextNode(); t; t = w.nextNode()) { if (!t.textContent.trim()) continue; r.selectNodeContents(t);
        [...r.getClientRects()].forEach(q => { if (q.height > 2 && q.width > 1 && !tops.some(x => Math.abs(x - q.top) < 4)) tops.push(q.top); }); }
      return tops.length; };
    const still = [];
    FIT.forEach(([sel, floor]) => document.querySelectorAll(sel).forEach(el => {
      if (nl(el) <= 1) return;
      const f0 = parseFloat(getComputedStyle(el).fontSize); let k = 1;
      while (nl(el) > 1 && k > floor) { k = Math.max(floor, k - 0.02); el.style.setProperty('font-size', (f0 * k).toFixed(2) + 'px', 'important'); }
      if (nl(el) > 1) { el.style.removeProperty('font-size'); still.push(el.textContent.trim().slice(0, 60)); }
    }));
    return still;
  }, FIT);
  const lay = async (tight, hlim, tabp, cutx, pcut) => { await load(); const still = await fitTitles(); if (still.length && !lay.said) { lay.said = 1; console.log('titles on two lines:', still.join(' | ')); }
    await p.evaluate(([t, h, tp, cx, dbg, fs, nf, fm, ul, lx, pc]) => { window.__pcut = pc || {}; window.__tight = t; window.__loose = {}; window.__hlim = h || {}; window.__tabp = tp || {}; window.__cutx = cx || {}; window.__dbg = dbg; window.__figswap = fs; window.__nofigtext = nf; if (fm !== '') window.__figmove = +fm; window.__underlow = ul; window.__lxpage = lx; }, [tight, hlim || {}, tabp || {}, cutx || {}, process.env.DBG || '', +(process.env.FIGSWAP || 0), +(process.env.NOFIGTEXT || 0), process.env.FIGMOVE || '', +(process.env.UNDERLOW || 0), +(process.env.LXPAGE || 0), pcut || {}]);
    await p.addScriptTag({ path: path.join(__dirname, 'paginate.js') }); return p.evaluate(() => window.paginate()); };
  if (process.env.DBG || process.env.DUMPENDS) p.on('console', m => { if (/^(chain|low|sq|TAIL)/.test(m.text())) console.log(m.text()); });
  const ends = () => p.evaluate(() => Object.fromEntries((window.__topicEnds || []).filter(t => !/^(Abbreviations|Glossary)/.test(t.tp)).map(t => [t.tp, t])));
  let n;
  // each topic is judged on its own (a topic follows on the same page when there is room, so its choice also moves the next one): a topic whose last page holds only a few lines is first tried a
  // little tighter; then every topic is laid out with its pages cut at a few heights (CUTS × page) and keeps the one that leaves the least
  // badly empty page feet (a gap beyond ABSORB counts by its square; a nearly empty last page, each extra page, table stubs, low titles,
  // section ends carried to the top of the next page and pictures parted from their text count too)
  const ABSORB = 85, CUTS = process.env.CUTS ? process.env.CUTS.split(',').map(Number) : [1];   // (owner, 18 Dec 2026: «why divide it and put it in the next page»: pages are no longer cut shorter to share a topic evenly)
  const SEPW = (+process.env.SEPW || 210) ** 2;
  const cost = t => t.gaps.reduce((a, g) => a + Math.max(0, g - ABSORB) ** 2, 0) + (t.fill < 40 ? ((40 - t.fill) * 10) ** 2 : 0) + t.pages * (+process.env.PAGEW || 360) ** 2 + t.stubs * 150 ** 2 + t.low
    + (t.tails || []).reduce((a, h) => a + ((190 - h) * 2) ** 2, 0)
    + (t.seps || []).reduce((a, x) => a + (x.k === 'apart' ? SEPW : SEPW / 2), 0);
  let tight = [], hlim = {}, tabp = {};
  // (owner, 11 Dec 2026: «some pages look crowded while there is enough space in the next page»): a mostly empty last page takes the
  // foot of a full page before it (window.__pcut), kept per topic when nothing else gets worse
  const BALF = 60, BALG = 95, BALT = 160;
  const gapc = gs => gs.reduce((a, g) => a + Math.max(0, g - ABSORB) ** 2, 0);
  const better = (b, a) => b.pages <= a.pages && b.fill > a.fill + 2 && (b.seps || []).length <= (a.seps || []).length && b.stubs <= a.stubs
    && b.low <= a.low + 2000 && gapc(b.gaps.slice(0, -1)) <= gapc(a.gaps.slice(0, -1)) + 1 && b.gaps[b.gaps.length - 1] <= Math.max(285, a.gaps[a.gaps.length - 1]);
  const balance = async (cutx, pcut, cur) => {
    const tries = {};
    for (let round = 0; round < 3; round++) {
      const tryp = Object.assign({}, pcut), tried = {};
      Object.values(cur).forEach(t => { const pn = t.pen, g = t.gaps[t.gaps.length - 1];
        if (!pn || t.pages < 2 || t.fill >= BALF || g == null || g >= BALG) return;
        const k = t.tp + '|' + (t.pages - 2); if (pcut[k]) return;
        const n0 = tries[k] = (tries[k] || 0) + 1; if (n0 > 2) return;
        const room = (100 - t.fill) * HM / 100, X = Math.round(Math.min(BALT - g, (room - g) / 2) / n0);
        if (X < 40) return;
        tryp[k] = Math.round(pn.foot - X); tried[t.tp] = k; });
      if (!Object.keys(tried).length) break;
      await lay(tight, hlim, tabp, cutx, tryp);
      const e2 = await ends(); let kept = 0;
      Object.keys(tried).forEach(tp => { if (e2[tp] && better(e2[tp], cur[tp])) { pcut[tried[tp]] = tryp[tried[tp]]; kept++; } });
      console.log('balanced topic ends, round', round + 1, '· tried', Object.keys(tried).length, '· kept', kept);
      n = await lay(tight, hlim, tabp, cutx, pcut); cur = await ends();
    }
    return cur;
  };
  if (process.env.USEPLAN) {           // USEPLAN=1: lay the book out with the last plan (build/print/plan.json) instead of searching again
    const pl = JSON.parse(fs.readFileSync(path.join(OUT, 'plan' + TAG + '.json'), 'utf8'));
    tight = pl.tight || []; hlim = pl.hlim || {}; tabp = pl.tabp || {}; const cutx = pl.cutx || {}, pcut = process.env.REBAL ? {} : (pl.pcut || {});
    n = await lay(tight, hlim, tabp, cutx, pcut); console.log('laid out with the last plan · pages', n);
    if (process.env.DUMPENDS) { const e = await ends(); Object.values(e).forEach(t => console.log('END', t.tp, '| pages', t.pages, '| fill', Math.round(t.fill), '| gaps', (t.gaps || []).map(Math.round).join(','), '| hlim', hlim[t.tp] || '-', '| tails', (t.tails || []).join(','), '| seps', (t.seps || []).map(x => x.k).join(','), '| low', t.low)); }
    if (process.env.REBAL) { await balance(cutx, pcut, await ends()); fs.writeFileSync(path.join(OUT, 'plan' + TAG + '.json'), JSON.stringify({ tight, hlim, tabp, cutx, pcut })); }
  } else {
    n = await lay([]);
    console.log('pages', n);
    if (process.env.STATS) console.log(JSON.stringify(await p.evaluate(() => { const o = {};
      document.querySelectorAll('.pg>*, .pg>*>*').forEach(e => { if (!e.parentElement.matches('.pg') && !e.parentElement.parentElement.matches('.pg')) return;
        const k = (e.parentElement.matches('.pg') ? '' : '  ') + e.tagName + '.' + (e.className || '').toString().split(' ').filter(c => !/split|tg/.test(c)).slice(0, 2).join('.');
        const r = e.getBoundingClientRect(); o[k] = (o[k] || 0) + Math.round(r.height); }); return Object.entries(o).sort((a, b) => b[1] - a[1]).slice(0, 30); })));
    if (process.env.QUICK) { console.log('chapters:', (await p.evaluate(() => window.__chapEnds)).map(c => c.ch + ':' + c.pages).join(' ')); await b.close(); return; }      // QUICK=1: one layout only, for comparing page counts
    const e1 = await ends();
    const cand = Object.values(e1).filter(t => t.pages > 1 && t.fill < 25).map(t => t.tp);
    if (cand.length) {
      n = await lay(cand);
      const e2 = await ends();
      tight = cand.filter(tp => e2[tp] && e2[tp].pages < e1[tp].pages);
      console.log('tighter topics:', tight.join(' · ') || 'none');
    }
    const best = {}, all1 = Object.fromEntries(Object.keys(e1).map(tp => [tp, 1]));
    for (const f of CUTS) for (const strict of [0, 1]) {
      const hl = {}; if (f < 1) Object.keys(e1).forEach(tp => { hl[tp] = Math.round(HM * f); });
      n = await lay(tight, hl, strict ? all1 : {});
      const e = await ends();
      Object.values(e).forEach(t => { const c = cost(t); if (!best[t.tp] || c < best[t.tp].c) best[t.tp] = { c, f, strict }; });
    }
    Object.keys(best).forEach(tp => { if (best[tp].f < 1) hlim[tp] = Math.round(HM * best[tp].f); if (best[tp].strict) tabp[tp] = 1; });
    n = await lay(tight, hlim, tabp);
    // then a page break that still leaves a short section end at the top of the next page is moved up, kept when its topic costs less
    const cutx = {};
    let cur = await ends();
    for (let round = 0; round < 3; round++) {
      const tryx = Object.assign({}, cutx); let any = false;
      Object.values(cur).forEach(t => (t.tails || []).forEach((h, k) => { const id = t.tbid[k]; if (id) { tryx[id] = (tryx[id] || 0) + Math.max(40, 220 - h); any = true; } }));
      Object.values(cur).forEach(t => (t.seps || []).forEach(x => { if (x.bid && !tryx[x.bid]) { tryx[x.bid] = x.need; any = true; } }));
      if (!any) break;
      n = await lay(tight, hlim, tabp, tryx);
      const e2 = await ends(); let kept = 0;
      Object.values(e2).forEach(t => { if (cur[t.tp] && cost(t) < cost(cur[t.tp]) - 1) { Object.keys(tryx).filter(id => id.split(':')[0] === t.tp).forEach(id => { cutx[id] = tryx[id]; }); kept++; } });
      console.log('moved page breaks, round', round + 1, '· topics better', kept);
      n = await lay(tight, hlim, tabp, cutx); cur = await ends();
      if (!kept) break;
    }
    const pcut = {};
    cur = await balance(cutx, pcut, cur);
    // a topic set shorter than the page (hlim) can push the topic that follows it on the same page onto an extra page: each such topic is
    // tried again at the full page height and kept so when its chapter ends a page sooner (judging a topic alone does not see this)
    if (!process.env.NOCHAP) {
      const chp = async () => Object.fromEntries((await p.evaluate(() => window.__chapEnds || [])).map(c => [String(c.ch), c.pages]));
      let base = await chp(), kept = [];
      for (const tp of Object.keys(hlim)) {
        const ch = tp.split('.')[0], h0 = hlim[tp]; delete hlim[tp];
        const pc = {}; Object.keys(pcut).forEach(k => { if (k.split('|')[0] !== tp) pc[k] = pcut[k]; });
        n = await lay(tight, hlim, tabp, cutx, pc); const c2 = await chp();
        if (c2[ch] < base[ch]) { base = c2; kept.push(tp); Object.keys(pcut).forEach(k => { if (k.split('|')[0] === tp) delete pcut[k]; }); }
        else hlim[tp] = h0;
      }
      n = await lay(tight, hlim, tabp, cutx, pcut); cur = await ends();
      console.log('topics set to the full page height to save a chapter page:', kept.join(' · ') || 'none');
    }
    console.log('pictures with their text on the next page:', Object.values(cur).reduce((a, t) => a + (t.seps || []).length, 0));
    console.log('section ends under 190 px at the top of a page:', Object.values(cur).reduce((a, t) => a + (t.tails || []).length, 0),
      '· small (under 130 px):', Object.values(cur).reduce((a, t) => a + (t.tails || []).filter(h => h < 130).length, 0));
    fs.writeFileSync(path.join(OUT, 'plan' + TAG + '.json'), JSON.stringify({ tight, hlim, tabp, cutx, pcut }));
    const cnt = {}; Object.values(best).forEach(x => { cnt[x.f] = (cnt[x.f] || 0) + 1; });
    console.log('topics by cut height:', Object.keys(cnt).sort().reverse().map(f => f + ' ×' + cnt[f]).join(' · '), '· pages', n);
  }
  // no text may run past the foot of a page (it would be hidden)
  { const over = await p.evaluate(() => window.__over || []); if (over.length) {
      const at = await p.evaluate(over => over.map(o => { const k = parseInt(o) - 1, s = document.querySelectorAll('.pg')[k]; if (!s) return o;
        const top = s.getBoundingClientRect().top, H = s.getBoundingClientRect().height;
        const bad = [...s.children].filter(c => c.getBoundingClientRect().bottom - top > H + 1).map(c => (c.className || c.tagName) + ' «' + c.textContent.trim().slice(0, 50) + '»');
        return o + ' [' + ((s.querySelector('[data-tp]') || {}).dataset || {}).tp + (s.dataset.sq ? ' · closer ' + s.dataset.sq : '') + '] ' + bad.join(' | '); }), over);
      console.error('STOP: text runs past the page foot on body pages\n  ' + at.join('\n  ')); process.exit(1); } }
  // titles in the lower part of a page, and mid-topic pages more than 60 px short (a list for checking)
  { const st = await p.evaluate((HM) => { const sh = [...document.querySelectorAll('.pg')], lows = [], gaps = [];
      sh.forEach((s, i) => { const top = s.getBoundingClientRect().top, l = s.lastElementChild, u = l ? l.getBoundingClientRect().bottom - top : 0;
        if (s.dataset.mid && !s.dataset.tend && !s.querySelector('.abl,.gll') && HM - u > 60) gaps.push('p' + (i + 1) + ':' + Math.round(HM - u));
        [...s.children].forEach((c, k) => { if (!k || !c.matches('h2,h3,h4,.pb')) return; const y = c.getBoundingClientRect().top - top;
          if (y > 0.6 * HM) lows.push('p' + (i + 1) + ' ' + Math.round(100 * y / HM) + '% (' + Math.round(u - c.getBoundingClientRect().bottom + top) + ' px under) ' + c.textContent.trim().slice(0, 40)); }); });
      return { lows, gaps }; }, HM);
    console.log('titles below 60 % of a page:', st.lows.length, st.lows.join(' · '));
    console.log('mid-topic pages more than 60 px short:', st.gaps.length, st.gaps.join(' ')); }
  if (process.env.LAYONLY) { console.log('laid out only (LAYONLY)'); await b.close(); return; }

  // topic pages into the chapter covers (body pages are numbered from 1)
  await p.evaluate(() => {
    const sh = [...document.querySelectorAll('.pg')], map = {};
    sh.forEach((s, i) => s.querySelectorAll('.tt:not(.bm) span').forEach(t => { const no = t.textContent.trim(); if (!map[no]) map[no] = i + 1; }));
    document.querySelectorAll('em[data-pg]').forEach(e => { e.textContent = map[e.dataset.pg] || ''; });
  });
  // each text area goes on a sheet with its running head (the book · the chapter of that page) and its page number; covers have neither
  const toc = await p.evaluate(([BOOKHEAD, START]) => {
    let k = 0; const out = [], links = [];
    document.querySelectorAll('.pg').forEach(pg => {
      k++;
      const sh = document.createElement('div'); sh.className = 'sheet'; sh.setAttribute('style', pg.getAttribute('style') || ''); pg.before(sh); sh.appendChild(pg);
      const cov = pg.querySelector('.cov');
      // a chapter starts with its cover page (no running head, no page number)
      if (cov) out.push({ n: pg.dataset.ch, name: cov.querySelector('h1').textContent, part: (cov.querySelector('.cpart,.cpt') || {}).textContent || '', style: pg.getAttribute('style') || '', page: k, topics: [] });
      const c = out[out.length - 1];
      if (pg.dataset.head === 'Abbreviations') { if (!out.ab) out.ab = k; }
      else if (c) { pg.querySelectorAll('.tt:not(.bm)').forEach(t => c.topics.push({ no: t.querySelector('span').textContent.trim(), title: t.querySelector('b').textContent.trim(), page: k }));
        if (pg.querySelector('.tt.glo') && !c.glo) c.glo = k; c.last = k; }
      if (!cov) { sh.insertAdjacentHTML('afterbegin', '<div class="rh"><span>' + BOOKHEAD + '</span><span></span></div>');
        sh.querySelector('.rh span:last-child').textContent = pg.dataset.head || ''; }
      if (!cov) sh.insertAdjacentHTML('beforeend', '<div class="rf"><span>Student Master Review Series</span><b>' + (k + START - 1) + '</b></div>');
    });
    // «In this chapter» rows link to their topic
    [...document.querySelectorAll('.sheet')].forEach((s, i) => s.querySelectorAll('.cov li').forEach(li => { const em = li.querySelector('em'), t = +(em && em.textContent);
      const r = li.getBoundingClientRect(), o = s.getBoundingClientRect(); if (t) links.push({ body: i, x: r.left - o.left, y: r.top - o.top, w: r.width, h: r.height, to: t }); }));
    return { chapters: out, ab: out.ab || 0, pages: k, links };
  }, [BOOKHEAD, START]);
  // ---- chapter covers: the app's own chapter cover pages (owner, 12 Dec 2026: «don't make up bad looking covers, I want the originals»),
  // taken from docs/index.html at three times the screen size with each topic's PRINT page written in, put on the cover's sheet ----
  {
    const cvs = await p.evaluate(() => [...document.querySelectorAll('.sheet')].map((s, i) => s.querySelector('.cov') ? i : -1).filter(i => i >= 0));
    const appNo = c => PART === 'osce' ? (CFG.osce || [])[0] : +c.n;
    const g = await b.newPage({ viewport: { width: 816, height: 1152 }, deviceScaleFactor: 3 });
    await g.addInitScript(() => { try { for (const k of Object.keys(localStorage)) if (/-lang$/.test(k)) localStorage.removeItem(k);
      ['mrr', 'srr', 'prr', 'orr'].forEach(x => localStorage.setItem(x + '-lang', 'en')); localStorage.setItem('smr-langown', '1'); } catch (e) {} });
    await g.goto('file://' + path.join(ROOT, 'docs', 'index.html'));
    await g.waitForTimeout(2500);
    const want = toc.chapters.map(c => ({ app: appNo(c), tops: c.topics.map(t => ({ no: t.no, title: t.title, page: t.page + START - 1 })) }));
    const r = await g.evaluate((want) => {
      const t = document.getElementById('bookPagesTxt'), d = document.createElement('div');
      d.innerHTML = (t ? t.textContent.replace(/<\\\/script/g, '</script').replace(/<\\!--/g, '<!--') : document.getElementById('bookPages').innerHTML).replace(/Student Master Note Series/g, 'Student Master Review Series');   // the series is «Review» (owner, 13 Dec 2026)
      document.body.innerHTML = ''; document.body.className = '';
      const st = document.createElement('style');
      st.textContent = `html,body{margin:0;padding:0;background:#fff;overflow:visible!important;height:auto!important}.pp{position:relative;width:816px;height:1152px;overflow:hidden}`;
      document.head.appendChild(st);
      const miss = [], hold = document.createElement('div'); hold.id = 'pages'; document.body.appendChild(hold);
      want.forEach((w, k) => {
        const sec = [...d.querySelectorAll('section.page.chcov')].find(x => x.classList.contains('c' + w.app));
        if (!sec) { miss.push(w.app); return; }
        const rows = [...sec.querySelectorAll('.cvr')];
        rows.forEach((row, j) => { const tp = w.tops[j] || w.tops.find(x => (row.querySelector('b') || {}).textContent === x.title); const em = row.querySelector('em'); if (em) em.textContent = tp ? tp.page : ''; });
        const pp = document.createElement('div'); pp.className = 'pp bk'; pp.dataset.k = k; pp.appendChild(sec); hold.appendChild(pp);
      });
      return { miss };
    }, want);
    if (r.miss.length) { console.error('STOP: app chapter cover missing for chapter', r.miss.join(' ')); process.exit(1); }
    await g.evaluate(() => document.fonts.ready);
    await g.evaluate(() => Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))));
    await g.waitForTimeout(1500);
    const pps = await g.$$('.pp'), rects = [];
    for (let i = 0; i < pps.length; i++) {
      const fn = 'chcover_print_' + (i + 1) + '.jpg';
      await pps[i].screenshot({ path: path.join(OUT, fn), type: 'jpeg', quality: 92 });
      rects.push(await pps[i].evaluate((pp, tops) => { const o = pp.getBoundingClientRect();
        return [...pp.querySelectorAll('.cvr')].map((row, j) => { const q = row.getBoundingClientRect(); return { x: q.left - o.left, y: q.top - o.top, w: q.width, h: q.height, j }; }); }));
    }
    await g.close();
    // the cover sheets show the pictures; their «In this chapter» rows link to the topics
    const W = await p.evaluate(([cvs, OUTDIR]) => {
      const sh = [...document.querySelectorAll('.sheet')];
      cvs.forEach((i, k) => { sh[i].innerHTML = '<img src="file://' + OUTDIR + '/chcover_print_' + (k + 1) + '.jpg" style="position:absolute;left:0;top:0;width:100%;height:100%;display:block" alt="">'; });
      return sh[0].getBoundingClientRect().width;
    }, [cvs, OUT]);
    const sc = W / 816;
    toc.links = toc.links.filter(l => !cvs.includes(l.body));
    cvs.forEach((i, k) => { const c = toc.chapters[k]; (rects[k] || []).forEach(q => { const tp = c && c.topics[q.j]; if (tp) toc.links.push({ body: i, x: q.x * sc, y: q.y * sc, w: q.w * sc, h: q.h * sc, to: tp.page }); }); });
    await p.evaluate(() => Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))));
    console.log('chapter covers from the app:', cvs.length);
  }
  // anything wider than the sheet would make Chrome shrink EVERY page (Obstetrics, 1 Dec 2026): list it and stop
  const wide = await p.evaluate(() => { const W = document.querySelector('.sheet').getBoundingClientRect().width, out = [];
    document.querySelectorAll('.sheet *').forEach(e => { const r = e.getBoundingClientRect(); if (r.width && r.right > W + 2 && out.length < 8) out.push('page ' + ([...document.querySelectorAll('.sheet')].indexOf(e.closest('.sheet')) + 1) + ' ' + (e.getAttribute('src') || e.className || e.tagName) + ' ' + Math.round(r.right)); });
    document.documentElement.style.cssText += ';width:210mm;overflow:hidden'; document.body.style.cssText += ';width:210mm;overflow:hidden;margin:0'; return out; });
  if (wide.length) { console.error('STOP: wider than the page:', wide.join(' · ')); process.exit(1); }
  // a colour named in a drawing or a style that the print does not define (an undefined fill prints black: Hinchey and Strasberg
  // drawings, 14 Dec 2026)
  const undef = await p.evaluate(() => { const out = new Set();
    document.querySelectorAll('.sheet [fill*="var("],.sheet [stroke*="var("],.sheet [style*="var("]').forEach(e => {
      const cs = getComputedStyle(e);
      [e.getAttribute('fill'), e.getAttribute('stroke'), e.getAttribute('style')].forEach(v => (v || '').replace(/var\((--[\w-]+)\s*(,[^)]*)?\)/g, (m, n, f) => {
        if (!f && !cs.getPropertyValue(n).trim()) out.add(n + ' in ' + (e.closest('.pg') ? 'page ' + ([...document.querySelectorAll('.pg')].indexOf(e.closest('.pg')) + 1) : '?')); })); });
    return [...out]; });
  if (undef.length) { console.error('STOP: colours not defined in print:', undef.slice(0, 20).join(' · ')); if (!process.env.CUTOK) process.exit(1); }
  // anything running past the right edge of its text area is cut off by it (13 Dec 2026: on a narrower page a wide table lost its last column)
  const cut = await p.evaluate(() => { const out = [];
    document.querySelectorAll('.pg').forEach((g, i) => { const R = g.getBoundingClientRect().right;
      g.querySelectorAll('table,figure,img,svg,.box,p,li').forEach(e => { const r = e.getBoundingClientRect();
        if (r.width && r.right > R + 1.5 && !e.parentElement.closest('table,figure,svg')) out.push('page ' + (i + 1) + ' ' + e.tagName + '.' + (e.className.baseVal ?? e.className) + ' +' + Math.round(r.right - R) + 'px ' + (e.textContent || '').trim().slice(0, 40)); }); });
    return out; });
  if (cut.length) { console.error('STOP: past the right edge of the text:', cut.length, '\n' + cut.join('\n')); if (!process.env.CUTOK) process.exit(1); }
  // no see-through shades in the PDF (owner, 10 Dec 2026: «please remove these pink from the book»): a drawing that uses a half-clear
  // colour is replaced, in the same box, by a sharp picture of itself taken at three times the screen size
  const cdp = await p.context().newCDPSession(p);
  await cdp.send('Emulation.setDeviceMetricsOverride', { width: 800, height: 1000, deviceScaleFactor: 3, mobile: false });
  const nsv = await p.evaluate(() => {
    const clear = el => [...el.attributes].some(a => (/opacity$/.test(a.name) && parseFloat(a.value) < 1) || /#[0-9a-f]{6}(?![f]{2})[0-9a-f]{2}\b/i.test(a.value))
      || /opacity\s*:\s*0?\.\d/.test(el.getAttribute('style') || '');
    let k = 0;
    document.querySelectorAll('.sheet svg').forEach(svg => {
      if (svg.parentElement.closest('svg')) return;
      if (![svg, ...svg.querySelectorAll('*')].some(e => clear(e) || parseFloat(getComputedStyle(e).opacity) < 1)) return;
      svg.dataset.raster = ++k;
    });
    return k;
  });
  for (let i = 1; i <= nsv; i++) {
    const el = await p.$('svg[data-raster="' + i + '"]');
    await el.scrollIntoViewIfNeeded();
    const r = await el.evaluate(e => { const q = e.getBoundingClientRect(); return { w: q.width, h: q.height }; });
    if (!r.w || !r.h) continue;
    const png = (await el.screenshot({ type: 'png' })).toString('base64');
    await el.evaluate((e, [png, w, h]) => {
      e.style.width = w + 'px'; e.style.height = h + 'px';
      e.setAttribute('viewBox', '0 0 ' + w + ' ' + h); e.setAttribute('preserveAspectRatio', 'none');
      e.innerHTML = '<image x="0" y="0" width="' + w + '" height="' + h + '" preserveAspectRatio="none" href="data:image/png;base64,' + png + '"/>';
    }, [png, r.w, r.h]);
  }
  const nimg = await p.evaluate(() => { let k = 0; document.querySelectorAll('.sheet img[src$=".svg"]').forEach(i => { i.dataset.raster = ++k; }); return k; });
  for (let i = 1; i <= nimg; i++) {
    const el = await p.$('img[data-raster="' + i + '"]');
    await el.scrollIntoViewIfNeeded();
    const r = await el.evaluate(e => { const q = e.getBoundingClientRect(); return { w: q.width, h: q.height }; });
    if (!r.w || !r.h) continue;
    const png = (await el.screenshot({ type: 'png' })).toString('base64');
    await el.evaluate((e, [png, w, h]) => { e.style.width = w + 'px'; e.style.height = h + 'px'; e.style.objectFit = 'fill'; e.src = 'data:image/png;base64,' + png; }, [png, r.w, r.h]);
  }
  await p.evaluate(() => Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))));
  await cdp.send('Emulation.setDeviceMetricsOverride', { width: 800, height: 1000, deviceScaleFactor: 1, mobile: false });
  console.log('drawings with see-through shades, printed as pictures:', nsv + nimg);
  await p.pdf({ path: path.join(OUT, 'body.pdf'), preferCSSPageSize: true, format: 'A4', scale: 1, printBackground: true, margin: { top: 0, bottom: 0, left: 0, right: 0 } });
  console.log('body pages', toc.pages);
  if (PART === 'osce') {           // the OSCE part: its pages and topics (numbered from START) for the OSCE book's Contents; no front pages
    fs.copyFileSync(path.join(OUT, 'body.pdf'), path.join(OUT, CFG.stem + '_osce.pdf'));
    const sh = x => x + START - 1;
    fs.writeFileSync(path.join(OUT, CFG.stem + '_osce.json'), JSON.stringify({ subject: CFG.subject, pages: toc.pages, start: START,
      chapters: toc.chapters.map(c => Object.assign({}, c, { page: sh(c.page), last: sh(c.last), topics: c.topics.map(t => Object.assign({}, t, { page: sh(t.page) })) })) }));
    console.log(CFG.stem + '_osce.pdf: pages', START, '–', sh(toc.pages));
    await b.close(); return;
  }

  // ---- the front pages: the app's own pages from docs/index.html as pictures, their dark panels made light (Obstetrics print book:
  // «fewer solid bars and heavy areas»); the cover is left as it is. Taken at three times the screen size (about 300 dpi on A4). ----
  const f = await b.newPage({ viewport: { width: 816, height: 1152 }, deviceScaleFactor: 3 });
  await f.goto('file://' + path.join(ROOT, 'docs', 'index.html'));
  await f.waitForTimeout(2500);
  const COVER = 'file://' + path.join(ROOT, CFG.cover_print);
  const fl = await f.evaluate(([ids, COVER, CAPP]) => {
    const t = document.getElementById('bookPagesTxt'), d = document.createElement('div');
    d.innerHTML = (t ? t.textContent.replace(/<\\\/script/g, '</script').replace(/<\\!--/g, '<!--') : document.getElementById('bookPages').innerHTML)
      .split(CAPP).join(COVER);      // the cover with each chapter name on one line (owner, 9 Dec 2026)
    const secs = ids.map(id => d.querySelector('section.page#' + id));
    if (secs.some(s => !s)) return { err: 'front page missing: ' + ids.filter((id, i) => !secs[i]).join(' ') };
    document.body.innerHTML = ''; document.body.className = '';
    const st = document.createElement('style');
    st.textContent = `@page{size:816px 1152px;margin:0}
      html,body{margin:0;padding:0;background:#fff;overflow:visible!important;height:auto!important}
      :root{--rose:#1f4e8c;--rose-soft:#eaf0f8}
      .pp{position:relative;width:816px;height:1152px;overflow:hidden}`;
    document.head.appendChild(st);
    secs.forEach(s => { const w = document.createElement('div'); w.className = 'pp bk'; w.appendChild(s); document.body.appendChild(w); });
    return { ok: 1 };
  }, [FRONT_IDS, COVER, CFG.cover_app]);
  if (fl.err) { console.error('STOP:', fl.err); process.exit(1); }
  await f.evaluate(() => document.fonts.ready); await f.waitForTimeout(2500);
  const light = await f.evaluate(() => {
    const lum = c => { const m = (c || '').match(/rgba?\(\s*([\d.]+)[ ,]+([\d.]+)[ ,]+([\d.]+)(?:[ ,\/]+([\d.]+))?/); if (!m) return null;
      if (m[4] !== undefined && +m[4] < 0.5) return null; return (0.299 * m[1] + 0.587 * m[2] + 0.114 * m[3]) / 255; };
    let k = 0;
    [...document.querySelectorAll('.pp')].slice(1).forEach(pp => {
      const dark = [];
      pp.querySelectorAll('*').forEach(el => {
        const cs = getComputedStyle(el), r = el.getBoundingClientRect();
        if (r.width * r.height < 1500 || el.tagName === 'IMG') return;
        let L = lum(cs.backgroundColor);
        if (/gradient/.test(cs.backgroundImage)) { const g = cs.backgroundImage.match(/rgba?\([^)]*\)/g) || []; const ls = g.map(lum).filter(x => x !== null); if (ls.length) L = ls.reduce((a, b) => a + b) / ls.length; }
        if (L !== null && L < 0.4) dark.push(el);
      });
      dark.forEach(el => { el.style.setProperty('background', '#eef1f7', 'important'); el.style.setProperty('box-shadow', 'none', 'important'); k++; });
      dark.forEach(el => [el, ...el.querySelectorAll('*')].forEach(x => { const L = lum(getComputedStyle(x).color); if (L !== null && L > 0.72) x.style.setProperty('color', '#1c2b4a', 'important'); }));
    });
    return k;
  });
  console.log('front pages: dark panels made light', light);
  await f.evaluate(() => Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))));
  const shots = [];
  const pps = await f.$$('.pp');
  for (let i = 0; i < pps.length; i++) {
    const fn = 'front_' + String(i + 1).padStart(2, '0') + '.jpg';
    await pps[i].screenshot({ path: path.join(OUT, fn), type: 'jpeg', quality: 90 });
    shots.push(fn);
  }

  // ---- Contents in the style of a printed textbook (Obstetrics print book, owner, 11 Dec 2026: «like in a textbook, with nice design»):
  // two columns; each chapter a heading (its number on a tab in the chapter's own light colour, «Chapter N», the title in the book's
  // serif, its first page) over its glossary and its topics, each a line with a dotted leader to the page number; the Abbreviations open
  // the list. One page when the list can be read at that size, otherwise two; each page is scaled to end above its footer. ----
  const chs = toc.chapters;
  const ntop = chs.reduce((a, c) => a + c.topics.length, 0);
  const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const css = fs.readFileSync(path.join(OUT, SRC), 'utf8').match(/<style>([\s\S]*?)<\/style>/)[1];
  const row = (no, title, pg, cls, to) => `<div class="cl ${cls || ''}" data-to="${to || pg}">${no ? `<i>${esc(no)}</i>` : ''}<b>${esc(title)}</b><span class="ld"></span><em>${pg}</em></div>`;
  const chapBlock = c => `<div class="cc" style="${c.style}"><div class="ch" data-to="${c.page}"><span class="cn">${c.n}</span><div class="ct"><small>Chapter ${c.n}</small><b>${esc(c.name)}</b></div><em>${c.page}</em></div>` +
      (c.glo ? row('', 'Glossary of the chapter', c.glo, 'gl') : '') + c.topics.map(t => row(t.no, t.title, t.page)).join('') + '</div>';
  const lines = c => 2.2 + (c.glo ? 1 : 0) + c.topics.length;
  const split2 = (list, extra) => { const tot = list.reduce((a, c) => a + lines(c), 0) + extra; const L = [], R = []; let acc = extra;
    list.forEach(c => { if (!R.length && (acc + lines(c) / 2 <= tot / 2 || !L.length)) { L.push(c); acc += lines(c); } else R.push(c); }); return [L, R]; };
  const page = (list, first, k, of) => { const [L, R] = split2(list, first ? 1.2 : 0);
    return `<section class="ctc"><div class="ctc-h"><div><b>Contents</b><span>${CFG.name} · ${chs.length} chapters · ${ntop} topics${of > 1 ? ' · ' + k + ' of ' + of : ''}</span></div><img src="flat/smra-mark.png" alt=""></div>` +
      `<div class="ctc-l">${first && toc.ab ? `<div class="ctc-ab">${row('', 'Abbreviations', toc.ab, 'ab')}</div>` : ''}` +
      `<div class="ctc-c"><div>${L.map(chapBlock).join('')}</div><div>${R.map(chapBlock).join('')}</div></div></div>` +
      `<div class="ctc-f"><span>${CFG.name} · ${CFG.edition} · ${CFG.year}</span><span>Student Master Review Series</span></div></section>`; };
  const FM = fm.build(JSON.parse(fs.readFileSync(path.join(ROOT, 'content/print/front.json'), 'utf8')), { root: ROOT });
  const frontHtml = pagesHtml => `<!doctype html><html><head><meta charset="utf-8"><style>${css}
    .fp{width:210mm;height:297mm;break-after:page;overflow:hidden}.fp img{width:100%;height:100%;object-fit:fill;display:block}
    .ctc{position:relative;width:210mm;height:297mm;padding:11mm 14mm 0;break-after:page;overflow:hidden;background:#fff}
    .ctc:last-child{break-after:auto}
    .ctc-h{position:relative;display:flex;align-items:flex-end;justify-content:space-between;padding-bottom:3mm;border-bottom:1.2pt solid #1c2b4a}
    .ctc-h b{display:block;font:700 30pt/1 'Src',serif;color:#1c2b4a;letter-spacing:.01em}
    .ctc-h span{display:block;margin-top:2mm;font:700 7.2pt Inter,sans-serif;letter-spacing:.3em;text-transform:uppercase;color:#6b7280}
    .ctc-h img{height:15mm}
    .ctc-l{margin-top:5mm;transform-origin:0 0}
    .ctc-ab{margin-bottom:3.5mm}
    .ctc-c{display:grid;grid-template-columns:1fr 1fr;column-gap:9mm}
    .ctc-c>div{display:flex;flex-direction:column;gap:4.2mm}
    .cl{display:flex;align-items:baseline;gap:2mm;font:400 9pt/1.38 'Src',serif;color:#1c1917;padding:.55mm 0}
    .cl i{flex:none;width:8.5mm;font:700 7.8pt Inter,sans-serif;font-style:normal;color:#374151}
    .cl b{font-weight:400;flex:0 1 auto}
    .cl .ld{flex:1 1 4mm;min-width:4mm;border-bottom:1pt dotted #9aa3ad;transform:translateY(-.8mm)}
    .cl em{flex:none;font:700 8.4pt Inter,sans-serif;font-style:normal;color:#1c1917;min-width:6mm;text-align:right}
    .cl.gl b{font-style:italic;color:#374151}
    .cl.ab b{font:700 10.5pt 'Src',serif}
    .cc .ch{display:flex;align-items:center;gap:3mm;padding:1.6mm 0;margin-bottom:1.4mm;background:linear-gradient(90deg,var(--tbl) 0,var(--tbl) 55%,#fff 100%);border-radius:1.4mm 0 0 1.4mm}
    .cc .cn{flex:none;width:9mm;align-self:stretch;display:flex;align-items:center;justify-content:center;background:var(--tb);color:#fff;
      font:800 13pt/1 Inter,sans-serif;border-radius:1.4mm 0 0 1.4mm;margin:-1.6mm 0}
    .cc .ct{flex:1;min-width:0}
    .cc .ct small{display:block;font:800 6.6pt Inter,sans-serif;letter-spacing:.24em;text-transform:uppercase;color:#4b5563}
    .cc .ct b{display:block;font:700 11.6pt/1.2 'Src',serif;color:#1c1917}
    .cc .ch em{flex:none;font:800 9pt Inter,sans-serif;font-style:normal;color:#1c1917;padding-right:1mm}
    .cc .cl{padding-left:1.2mm}
    .ctc-f{position:absolute;left:14mm;right:14mm;bottom:8mm;display:flex;justify-content:space-between;border-top:.5pt solid #d6dce5;padding-top:2mm;
      font:700 6.8pt Inter,sans-serif;letter-spacing:.18em;text-transform:uppercase;color:#6b7280}
    ${FM.css}</style></head><body>` + shots.map(fn => `<div class="fp"><img src="${fn}"></div>`).join('') + FM.html + pagesHtml + '</body></html>';
  const g = await b.newPage({ viewport: { width: 800, height: 1000 } });
  // scale each Contents page to end 3 mm above its footer (at most 1.15); one page if that page can be read at 0.88 or more
  const fit = () => g.evaluate(() => [...document.querySelectorAll('.ctc')].map(sec => {
    const l = sec.querySelector('.ctc-l'), ft = sec.querySelector('.ctc-f');
    const W = l.getBoundingClientRect().width, lim = ft.getBoundingClientRect().top - 3 * 96 / 25.4;
    const set = k => { l.style.transform = 'scale(' + k + ')'; l.style.width = (W / k) + 'px'; };
    let lo = 0.5, hi = 1.15;
    for (let n = 0; n < 14; n++) { const m = (lo + hi) / 2; set(m); if (l.getBoundingClientRect().bottom <= lim) lo = m; else hi = m; }
    set(lo); return lo; }));
  let ctPages = 1, scales;
  for (const np of [1, 2, 3]) {
    const per = Math.ceil(chs.length / np), parts = [];
    // pages divided by lines, not by chapters
    const tot = chs.reduce((a, c) => a + lines(c), 0); let cur = [], acc = 0;
    chs.forEach(c => { if (cur.length && acc + lines(c) / 2 > tot / np * (parts.length + 1) && parts.length < np - 1) { parts.push(cur); cur = []; } cur.push(c); acc += lines(c); });
    parts.push(cur);
    fs.writeFileSync(path.join(OUT, 'front.html'), frontHtml(parts.map((x, k) => page(x, k === 0, k + 1, parts.length)).join('')));
    await g.goto('file://' + path.join(OUT, 'front.html'), { waitUntil: 'load' }); await g.evaluate(() => document.fonts.ready);
    if (np === 1) console.log('front pages (scale, mm over the foot):', (await g.evaluate(fm.fit)).map(x => x.k + (x.over > 0 ? ' OVER ' + x.over : '')).join(' · ')); else await g.evaluate(fm.fit);
    scales = await fit(); ctPages = parts.length;
    if (Math.min(...scales) >= 0.88 || np === 3) break;
    void per;
  }
  console.log('contents pages', ctPages, '· scale', scales.map(x => x.toFixed(2)).join(' '));
  const NFRONT = shots.length + FM.count + ctPages;
  const clinks = await g.evaluate(() => { const out = [];
    [...document.querySelectorAll('.fp,.fm,.ctc')].forEach((w, i) => { const o = w.getBoundingClientRect();
      w.querySelectorAll('[data-to]').forEach(r => { const q = r.getBoundingClientRect(); out.push({ page: i, x: q.left - o.left, y: q.top - o.top, w: q.width, h: q.height, to: +r.dataset.to }); }); });
    return out; });
  await g.pdf({ path: path.join(OUT, 'front.pdf'), format: 'A4', preferCSSPageSize: true, scale: 1, printBackground: true, margin: { top: 0, bottom: 0, left: 0, right: 0 } });
  fs.writeFileSync(path.join(OUT, 'toc.json'), JSON.stringify(toc));

  // ---- one PDF: front + body (PREVIEW: up to the end of chapter PREVIEW), with the links (body page k = PDF page NFRONT + k) ----
  const lastBody = PREVIEW ? ((toc.chapters.find(c => +c.n === PREVIEW) || {}).last || toc.pages) : toc.pages;
  const links = clinks.map(l => Object.assign(l, { to: NFRONT + l.to })).concat(toc.links.map(l => ({ page: NFRONT + l.body, x: l.x, y: l.y, w: l.w, h: l.h, to: NFRONT + l.to })));
  fs.writeFileSync(path.join(OUT, 'links.json'), JSON.stringify(links));
  require('child_process').execFileSync('python3', ['-c', `
import json
from pypdf import PdfWriter, PdfReader
from pypdf.annotations import Link
from pypdf.generic import Fit
w = PdfWriter()
w.append('${OUT}/front.pdf')
body = PdfReader('${OUT}/body.pdf')
for i in range(${lastBody}):
    w.add_page(body.pages[i])
n = len(w.pages); k = 0
for l in json.load(open('${OUT}/links.json')):
    t = l['to'] - 1
    if l['page'] >= n or t < 0 or t >= n:
        continue
    H = float(w.pages[l['page']].mediabox.height); s = 0.75
    w.add_annotation(page_number=l['page'], annotation=Link(rect=(l['x'] * s, H - (l['y'] + l['h']) * s, (l['x'] + l['w']) * s, H - l['y'] * s), target_page_index=t, fit=Fit.fit()))
    k += 1
w.write('${OUT}/${CFG.pdf}'); print('${CFG.pdf}:', n, 'pages ·', k, 'links')`], { stdio: 'inherit' });
  await b.close();
})();
