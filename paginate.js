// Usage: node paginate.js
// Plans every chapter's pages: measures each box at full and half width, then packs rows so pages fill well.
// Each topic starts on a new page; boxes never split across pages; short boxes pair side by side; the topic's Key numbers box may move up into a gap.
// Writes content/layout.json and rebuilds the book.
const path = require('path'), fs = require('fs'), os = require('os'), { execSync } = require('child_process');
const pw = (() => { try { return require('playwright'); } catch (e) { return require('/opt/node-tools/node_modules/playwright'); } })();
const ROOMY = {ch11: 70, ch7: 60, ch3: 55, ch4: 55, ch6: 55};   // owner, 13 Nov 2026 ("avoid crowding"): chapters rebuilt in the new design keep more room on every page, which fillPage turns into air between lines and sections
const MARGIN = 75, GAP = 10, CONT_TOP = 48, JOIN = 40;  // a box piece at the top of a page gets a 'continued' heading and its table header
(async () => {
  let data;
  const PC = process.env.PCACHE;   // tuning aid: PCACHE=<file> reuses the measurements of an earlier run
  if (PC && fs.existsSync(PC)) data = JSON.parse(fs.readFileSync(PC, 'utf8'));
  else for (let pass = 0; pass < 3; pass++) {   // pass 1 learns the column widths of split tables; then measure again with them
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'mrr-measure-'));
    execSync('python3 build.py', { cwd: __dirname, stdio: 'ignore', env: { ...process.env, SRR_MEASURE: '1', SRR_OUT: tmp } });
    const browser = await pw.chromium.launch();
    const page = await browser.newPage({ viewport: { width: 900, height: 1200 } });
    await page.goto('file://' + path.join(tmp, 'index.html'));
    await page.waitForTimeout(1500);
    await page.evaluate(() => Promise.all([...document.fonts].filter(f => /Inter|NB Serif/.test(f.family)).map(f => f.load().catch(() => 0))).then(() => document.fonts.ready));  // measure with the shipped Inter
    const res = await page.evaluate(() => {
      const box = document.createElement('div'); box.className = 'bk';
      box.style.cssText = 'position:absolute;left:0;top:0;width:816px';
      document.body.appendChild(box);
      const out = {}, colw = {};
      document.querySelectorAll('section.page.mz').forEach(s => {
        box.innerHTML = ''; const c = s.cloneNode(true); box.appendChild(c);
        const bd = c.querySelector('.body').getBoundingClientRect();
        const mzc = document.createElement('h1'); mzc.className = 'mzt mzc'; mzc.textContent = 'X';
        c.querySelector('.mzm').prepend(mzc);
        const cont = 0;  // owner: continuation pages have no repeated topic title
        mzc.remove();
        const ms = [...c.querySelectorAll('.ms')];
        // a split box: measure its pieces joined together, so the saving of each join is exact
        const joinSave = {};
        for (let i = 0; i < ms.length; i++) {
          if (ms[i].dataset.k !== 'box' || !ms[i + 1] || ms[i + 1].dataset.k !== 'cbox') continue;
          let j = i + 1; while (ms[j] && ms[j].dataset.k === 'cbox') j++;
          const holder = document.createElement('div'); holder.className = 'main mzm'; holder.style.cssText = 'position:static;display:flow-root';
          const h1 = document.createElement('h1'); h1.className = 'mzt mzc'; h1.textContent = 'X'; holder.appendChild(h1);
          let sum = 0;
          for (let k = i; k < j; k++) { sum += ms[k].querySelector('.msf').getBoundingClientRect().height; holder.append(...[...ms[k].querySelector('.msf').children].map(x => x.cloneNode(true))); }
          const tail = document.createElement('div'); holder.appendChild(tail);
          c.querySelector('.mzm').appendChild(holder);
          const rows = [...holder.children].slice(1, -1);
          const joined = rows[rows.length - 1].getBoundingClientRect().bottom - rows[0].getBoundingClientRect().top + 10;
          holder.remove();
          for (let k = i + 1; k < j; k++) joinSave[k] = (sum - joined) / (j - i - 1);
        }
        c.querySelectorAll('.mtk').forEach(m => {
          const tb = m.querySelector('table'), W = tb.getBoundingClientRect().width;
          const row = [...tb.rows].sort((a, b) => b.cells.length - a.cells.length)[0];
          colw[m.dataset.tk] = [...row.cells].map(td => +(100 * td.getBoundingClientRect().width / W).toFixed(2));
        });
        out[s.dataset.orig] = { cap: bd.height, cont, atoms: ms.map((m, ix) => ({ js: joinSave[ix] || 0,
          k: m.dataset.k, w: m.dataset.w === '1', t: m.dataset.t, tc: !!m.querySelector('.msf .nbtc'), xc: !!m.querySelector('.msf .nbxc'),
          rq: !!m.querySelector('.mb.rq'), rqk: !!m.querySelector('.mb.rq.rqk'), nums: !!m.querySelector('.mb.nums'), nm: (m.querySelector('.mh,.bh')||{}).textContent||'', ph: !!m.querySelector('.msf .mb > .mc > .photo:only-child'),
          full: m.querySelector('.msf').getBoundingClientRect().height,
          half: m.querySelector('.msh').getBoundingClientRect().height })) };
      });
      return { out, colw };
    });
    await browser.close();
    data = res.out;
    const cf = path.join(__dirname, 'content', 'colw.json');
    const prev = fs.existsSync(cf) ? fs.readFileSync(cf, 'utf8') : '';
    const next = JSON.stringify(res.colw) + '\n';
    if (prev === next) break;
    fs.writeFileSync(cf, next);
  }
  if (PC && !fs.existsSync(PC)) fs.writeFileSync(PC, JSON.stringify(data));
  const NBT = new Set(JSON.parse(fs.readFileSync(path.join(__dirname, 'content', 'book.json'), 'utf8')).chapters.filter(c => (c.topics || []).some(t => t.nb)).map(c => 'ch' + c.no));  // layout keys are chapters
  const layout = {}, report = [];
  for (const [key, ch] of Object.entries(data)) {
    const A = ch.atoms, cap = ch.cap - (ROOMY[key] || (NBT.has(key) ? 32 : MARGIN)), pages = [];   // new-design chapters keep 150 px for air
    if (key === 'rr' && A.some(a => a.k === 'rvt' && a.rq)) {   // owner (7 Nov 2026): exam recap cards, whole, full width, one
      // flowing stream; a chapter band stays with its first card; the page's spare height is shared between its cards
      const GP = 14, P = [], F = []; let cur = [], h = 0;
      const cap = ch.cap - 48;   // owner (15 Nov 2026): the recap cards take the page's spare room themselves (app.js fillRq), so pages are planned fuller
      const units = [];
      for (let i = 0; i < A.length; i++) {
        if ((A[i].k === 'title' || A[i].k === 'rvb') && i + 1 < A.length) {
          let j = i, hh = 0; const rr = [];
          while (j < A.length && (A[j].k === 'title' || A[j].k === 'rvb')) { rr.push(j); hh += A[j].full + 10; j++; }
          if (j < A.length) { rr.push(j); hh += A[j].full; }
          if (j + 1 < A.length && A[j + 1].rqk && A[j].full < 160) { j++; rr.push(j); hh += A[j].full; }   // a band never stands at a page foot with only a card title under it
          units.push({ rows: rr, h: hh }); i = j; continue;
        }
        units.push({ rows: [i], h: A[i].full });
      }
      // Medicine (owner, 9 Dec 2026: "a new topic appears at the bottom of a page, or a topic ends on a new page"): every topic starts on a
      // new page (a chapter band with its first card) and its pieces are shared evenly over the fewest pages it needs, so no topic opens
      // at a page foot and no short tail of a topic is left on a page of its own; app.js fillRq opens up each page to its foot
      const topics = [];
      for (const u of units) {
        const a = A[u.rows[0]], starts = !a.rqk || a.k === 'title' || a.k === 'rvb';
        if (starts || !topics.length) topics.push([]);
        topics[topics.length - 1].push(u);
      }
      const pack = (us, capX) => {
        const out = []; let c = [], hh = 0;
        for (const u of us) {
          const gp = A[u.rows[0]].rqk ? 0 : GP;
          if (c.length && hh + gp + u.h > capX) { out.push([c, hh]); c = []; hh = 0; }
          hh += (c.length ? gp : 0) + u.h; c.push(...u.rows);
        }
        if (c.length) out.push([c, hh]);
        return out;
      };
      for (const us of topics) {
        let best = pack(us, cap); const N = best.length;
        if (N > 1) for (let capX = cap - 8; capX > cap * 0.45; capX -= 8) { const t = pack(us, capX); if (t.length > N) break; best = t; }
        for (const [rows, hh] of best) { P.push(rows); F.push(cap - hh); }
      }
      if (F.length) F[F.length - 1] = 0;
      layout[key] = { n: A.length, pages: P.map(p => p.map(i => [i])), fills: F.map((f, k) => k === F.length - 1 ? 0 : Math.max(0, Math.round(f))) };
      continue;
    }
    if (key === 'rr') {   // owner (Nov 2026): banner, then each chapter starts on its own page with its band across the top;
      // two columns filled in reading order; the chapter's last page has its two columns balanced
      const CG = 9, cap2 = ch.cap - 40, P = [];
      const hOf = (i, prev) => A[i].half + (prev == null ? 0 : (A[i].k === 'rvt' && A[prev].k === 'rvt' && A[prev].t === A[i].t) ? -1 : CG);
      const colH = (list) => list.reduce((h, i, k) => h + hOf(i, k ? list[k - 1] : null), 0);
      let head = [];
      const chs = [];
      for (let i = 0; i < A.length; i++) {
        if (A[i].k === 'title') { head.push(i); continue; }
        if (A[i].k === 'rvb') { chs.push({ band: i, items: [] }); continue; }
        chs[chs.length - 1].items.push(i);
      }
      for (const c of chs) {
        const top0 = head.reduce((h, i) => h + A[i].full + 10, 0) + A[c.band].full + 10, h0 = [...head, c.band]; head = [];
        const pack = (capX) => {
          let top = top0, pg = [h0.slice(), [], []], col = 0; const pages = [pg];
          for (const i of c.items) {
            while (top + colH([...pg[col + 1], i]) > capX && pg[col + 1].length) {
              if (col === 0) col = 1; else { pg = [[], [], []]; pages.push(pg); col = 0; top = 0; }
            }
            pg[col + 1].push(i);
          }
          return pages;
        };
        // fewest pages first; then spread the rows evenly over them (no stub page at the chapter's end)
        let pages = pack(cap2); const N = pages.length;
        for (let capX = cap2 - 10; capX > cap2 * 0.4; capX -= 10) { const t = pack(capX); if (t.length > N) break; pages = t; }
        // balance the last page: split its items so the taller column is as short as possible
        const last = pages[pages.length - 1], items = [...last[1], ...last[2]];
        let best = null;
        for (let k = 0; k <= items.length; k++) {
          const a = items.slice(0, k), b = items.slice(k), m = Math.max(colH(a), colH(b));
          if (best == null || m < best.m || (m === best.m && k > best.k)) best = { m, k };
        }
        last[1] = items.slice(0, best.k); last[2] = items.slice(best.k);
        P.push(...pages);
      }
      layout[key] = { n: A.length, pages: P.map(p => [...p[0], ...p[1], ...p[2]].map(i => [i])), cols: P, fills: [] };
      continue;
    }
    let rows = [], used = 0;
    const done = new Set();
    const newPage = (midTopic) => { if (rows.length) pages.push(rows); rows = []; used = midTopic ? ch.cont : 0; };
    const place = (row, h) => { rows.push(row); used += h; row.forEach(i => done.add(i)); };
    const pairable = (i, j) => j < A.length && A[i].k === 'box' && A[j].k === 'box' && !A[i].w && !A[j].w && A[i].t === A[j].t;
    // best way to set atom i (and maybe i+1) as the next row
    const option = (i) => {
      let j = i + 1;
      if (A[i].ph && A[i].k === 'box') {   // a photo box pairs with the nearest following short box of its topic
        for (let k = i + 1; k < A.length && k <= i + 4 && A[k].t === A[i].t; k++)
          if (!done.has(k) && A[k].k === 'box' && !A[k].w) { const pair = Math.max(A[i].half, A[k].half) + GAP; return { row: [i, k], h: pair }; }
      }
      if (A[i].k === 'box' && !A[i].w && pairable(i, j) && !done.has(j)) {
        const pair = Math.max(A[i].half, A[j].half) + GAP, short = Math.min(A[i].half, A[j].half);
        if (pair < A[i].full + A[j].full && short > 0.45 * (pair - GAP)) return { row: [i, j], h: pair };
      }
      return { row: [i], h: A[i].full };
    };
    // before a page break, fill a big gap with the topic's Key numbers box (it may move up); never split a box
    const fill = (i) => {
      if (cap - used <= 0.15 * cap) return;
      const n = A.findIndex((a, j) => j > i && !done.has(j) && a.nums && a.t === A[i].t && a.full <= cap - used);
      if (n >= 0) place([n], A[n].full);
    };
    // 1) rows in reading order (short boxes paired); an opening sentence is glued to the row after it
    const units = [];  // {rows, h, title, seg}
    let seg = -1, glue = null;
    for (let i = 0; i < A.length; i++) {
      if (done.has(i)) continue;
      const opt = option(i); opt.row.forEach(j => done.add(j));
      const isTitle = A[i].k === 'title';
      if (isTitle) seg++;
      const h = opt.h + (A[i].k === 'rvt' ? GAP : 0) - (A[i].k === 'cbox' ? A[i].js : 0);
      if (A[i].k === 'raw' && !isTitle) { glue = glue ? { rows: [...glue.rows, opt.row], h: glue.h + h } : { rows: [opt.row], h }; continue; }
      const u = { rows: [opt.row], h, title: isTitle, rv: A[i].k === 'rvt', cb: A[i].k === 'cbox', tc: A[i].tc, xc: A[i].xc, gt: A[i].k === 'gtitle', seg: Math.max(seg, 0) };
      if (glue && !isTitle && glue.h + u.h <= cap - ch.cont) { u.rows = [...glue.rows, ...u.rows]; u.h += glue.h; glue = null; }
      else if (glue) { units.push({ rows: glue.rows, h: glue.h, seg: isTitle ? Math.max(seg - 1, 0) : u.seg }); glue = null; }
      units.push(u);
    }
    if (glue) units.push({ rows: glue.rows, h: glue.h, seg: Math.max(seg, 0) });
    if (process.env.DBG === key) console.log(cap, ch.cont, JSON.stringify(units.map(u => [u.seg, u.rows.flat().join('+'), Math.round(u.h), u.tc ? 'tc' : ''])));
    // 2) per topic, choose the page breaks that leave the most even pages (least sum of squared gaps): no nearly empty last page
    const fills = []; const LASTW = NBT.has(key) ? 1 : +(process.env.LASTW || 0.25);  // new-design topics (owner, 13 Nov 2026: no half-empty last page, no filler content): the last page counts like the others, so the spare room is shared over the topic's pages  // a topic's last page may end short (gap counts half) unless it would be less than about half full
    for (let sg = 0; sg <= seg; sg++) {
      const all = units.filter(u => u.seg === sg); if (!all.length) continue;
      const numsU = all.filter(u => u.rows.length === 1 && u.rows[0].length === 1 && A[u.rows[0][0]].nums);
      for (const tryNums of [false, true]) {   // Key numbers box (old chapters): first try to tuck it into a gap
      const U = tryNums ? all : all.filter(u => !numsU.includes(u));
      const cont = U.some(u => u.rv) ? 0 : ch.cont;  // Rapid Review pages have no continued title
      const n = U.length, best = new Array(n + 1).fill(Infinity), prev = new Array(n + 1).fill(-1); best[0] = 0;
      for (let e = 1; e <= n; e++) for (let st = e - 1; st >= 0; st--) {
        let h = (st === 0 ? 0 : cont) - (U[st].rv ? GAP : 0) + (U[st].cb ? CONT_TOP : 0) + (U[st].tc ? 52 : 0); for (let k = st; k < e; k++) h += U[k].h;
        if (h > cap && e - st > 1) break;
        if (h > cap) report.push(`${key} a box is taller than a page: ${A[U[st].rows[0][0]].t} «${(A[U[st].rows[0][0]].nm||"").slice(0,50)}» ${Math.round(h)}/${cap}`);
        const gp = Math.max(cap - h, 0), rest = NBT.has(key) ? Math.max(0, gp - 0.08 * h) : gp;   // new design: the page's own fill (spacing only since the 13 pt standard) absorbs a little of the gap; the rest looks empty
        const c = best[st] + cap * cap * 20 + (e === n ? LASTW : 1) * (NBT.has(key) ? rest * rest * 4 + gp * gp * 0.2 : gp * gp) + (U[st].cb ? Math.pow(0.14 * cap, 2) : 0) + (U[st].tc ? Math.pow(0.12 * cap, 2) : 0) + (U[st].xc ? Math.pow(0.15 * cap, 2) : 0);  // splitting a box costs something  // fewest pages first, then the most even
        if (c < best[e]) { best[e] = c; prev[e] = st; }
      }
      const cuts = []; for (let e = n; e > 0; e = prev[e]) cuts.unshift([prev[e], e]);
      const P = [], F = [];
      if (U.some(u => u.gt)) {   // drug groups (owner, 7 Nov 2026, as in Obstetrics/Pediatrics): a group stays on one page when it fits;
        // a bigger group starts a new page and its cards are shared evenly; a small group joins the page before only when all of it fits
        const G = []; U.forEach(u => { if (u.gt || !G.length) G.push([]); G[G.length - 1].push(u); });
        let cur = null, used = 0;
        const open = () => { P.push([]); F.push(0); cur = P.length - 1; used = P.length === 1 ? 0 : cont; };
        const put = (u) => { P[cur].push(...u.rows); used += u.h; F[cur] = cap - used; };
        for (const g of G) {
          const T = g.reduce((a, u) => a + u.h, 0);
          if (cur !== null && used + T <= cap) { g.forEach(put); continue; }
          open(); if (T <= cap - used) { g.forEach(put); continue; }
          let k = 1; for (; k < 12; k++) { let pg = 1, hh = used; for (const u of g) { if (hh + u.h > cap) { pg++; hh = cont; } hh += u.h; } if (pg <= k) break; }
          const target = T / k; let acc = 0, pi = 0;
          g.forEach(u => { if (used + u.h > cap || (pi < k - 1 && acc + u.h / 2 > target * (pi + 1) && P[cur].length)) { open(); pi++; } put(u); acc += u.h; });
        }
      } else
      for (const [st, e] of cuts) {
        let h = (st === 0 ? 0 : cont) - (U[st].rv ? GAP : 0) + (U[st].cb ? CONT_TOP : 0) + (U[st].tc ? 52 : 0); const rs = [];
        for (let k = st; k < e; k++) { h += U[k].h; rs.push(...U[k].rows); }
        P.push(rs); F.push(cap - h);
      }
      let ok = true;
      if (!tryNums) for (const nu of numsU) {
        let bi = -1; F.forEach((f, i) => { if (f >= nu.h && (bi < 0 || f > F[bi])) bi = i; });
        if (bi < 0) { ok = false; break; }
        P[bi].push(...nu.rows); F[bi] -= nu.h;
      }
      if (!ok) continue;
      P.forEach((p, i) => { pages.push(p); fills.push(Math.max(0, Math.round(F[i]))); });
      break;
      }
    }
    layout[key] = { n: A.length, pages, fills };
  }

  fs.writeFileSync(path.join(__dirname, 'content', 'layout.json'), JSON.stringify(layout) + '\n');
  execSync('python3 build.py', { cwd: __dirname, stdio: 'ignore' });
  console.log(`planned ${Object.values(layout).reduce((s, l) => s + l.pages.length, 0)} pages` + (report.length ? '\n' + report.join('\n') : ''));
})();
