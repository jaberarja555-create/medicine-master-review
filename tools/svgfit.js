// node tools/svgfit.js  (after python3 build.py)
// owner, 15 Nov 2026 ("the small text inside the bars is not visible"): for every drawing (svg[data-sv]) finds the largest label scale
// (1.0–2.0) that brings the labels towards 15 px on the page without new overlaps between labels, without a label leaving the drawing,
// and without a label spilling out of the box it sat in. Writes content/svgfs.json {"topic:index": factor}; build.py multiplies the
// drawing's font-size attributes by it. Run build.py again afterwards (and re-plan the pages).
const path = require('path'), fs = require('fs');
const pw = (() => { try { return require('playwright'); } catch (e) { return require('/opt/node-tools/node_modules/playwright'); } })();
(async () => {
  const root = path.join(__dirname, '..');
  const b = await pw.chromium.launch(), p = await b.newPage({ viewport: { width: 816, height: 1152 } });
  await p.goto('file://' + path.join(root, 'artifact', 'index.html')); await p.waitForTimeout(1200);
  await p.evaluate(() => Promise.all([...document.fonts].map(f => f.load().catch(() => 0))));
  const prev = fs.existsSync(path.join(root, 'content', 'svgfs.json')) ? JSON.parse(fs.readFileSync(path.join(root, 'content', 'svgfs.json'), 'utf8')) : {};
  const out = await p.evaluate((prev) => {
    const res = {}, box = document.createElement('div'); box.className = 'bk'; box.style.cssText = 'position:absolute;left:0;top:0;width:816px'; document.body.appendChild(box);
    const inter = (a, c) => Math.max(0, Math.min(a.x + a.width, c.x + c.width) - Math.max(a.x, c.x)) * Math.max(0, Math.min(a.y + a.height, c.y + c.height) - Math.max(a.y, c.y));
    document.getElementById('bookPages').content.querySelectorAll('section.page.nb').forEach(sec => {
      if (!sec.querySelector('svg[data-sv]')) return;
      box.innerHTML = ''; const s = sec.cloneNode(true); box.appendChild(s);
      s.querySelectorAll('svg[data-sv]').forEach(v => {
        const key = v.getAttribute('data-sv'), vb = v.viewBox.baseVal, w = v.getBoundingClientRect().width;
        if (!vb || !vb.width || !w || res[key]) return;
        const f0 = prev[key] || 1;   // the build already applied this factor: measure relative to the original sizes
        const els = [v, ...v.querySelectorAll('*')].filter(e => e.getAttribute('font-size') || (e.style && e.style.fontSize));   // every element the build rescales (groups too)
        const orig = els.map(e => [e.getAttribute('font-size'), e.style.fontSize]);
        const set = f => els.forEach((e, i) => { const [a, st] = orig[i]; if (a) e.setAttribute('font-size', (parseFloat(a) / f0 * f).toFixed(2)); if (st) e.style.fontSize = (parseFloat(st) / f0 * f).toFixed(2) + 'px'; });
        const texts = [...v.querySelectorAll('text')];
        const shapes = [...v.querySelectorAll('rect,ellipse,circle,polygon,path,image')].map(sh => { try { return { b: sh.getBBox(), fill: (getComputedStyle(sh).fill || '') !== 'none' || sh.tagName === 'image' }; } catch (e) { return null; } }).filter(q => q && q.b.width > 2 && q.b.height > 2 && q.b.width < vb.width * 0.95);
        const bb = () => texts.map(t => { try { return t.getBBox(); } catch (e) { return null; } });
        set(1); const B0 = bb(), sc = w / vb.width;
        const sizes = texts.map(t => parseFloat(getComputedStyle(t).fontSize) * sc).filter(x => x > 0).sort((a, c) => a - c);
        if (!sizes.length) return;
        const med = sizes[Math.floor(sizes.length / 2)];
        // each label's box: the smallest shape around its centre; overflow beyond it may not grow
        const sides = (r, q) => [q.x - r.x, r.x + r.width - q.x - q.width, q.y - r.y, r.y + r.height - q.y - q.height].map(x => Math.max(0, x));
        const home = B0.map(r => { if (!r) return null; const cx = r.x + r.width / 2, cy = r.y + r.height / 2;
          const h = shapes.filter(q => cx > q.b.x && cx < q.b.x + q.b.width && cy > q.b.y && cy < q.b.y + q.b.height).sort((a, c) => a.b.width * a.b.height - c.b.width * c.b.height)[0];
          return h ? { q: h.b, o: sides(r, h.b) } : null; });
        // filled shapes a label does not sit in: the label may not cover more of them than before
        const cover = B => B.map((r, i) => r ? shapes.filter(q => q.fill && !(home[i] && q.b === home[i].q)).reduce((t, q) => t + inter(r, q.b), 0) : 0);
        const C0 = cover(B0);
        const outAmt = r => Math.max(0, vb.x - r.x, vb.y - r.y, r.x + r.width - vb.x - vb.width, r.y + r.height - vb.y - vb.height);
        const ov = B => { let n = 0; for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) { const a = B[i], c = B[j]; if (a && c && inter(a, c) > 0.12 * Math.min(a.width * a.height, c.width * c.height)) n++; } return n; };
        const base = ov(B0);
        const want = Math.min(2, Math.max(1, 15 / med));   // target: labels about 15 px (the text is 17 px)
        let best = 1;
        for (let f = want; f > 1.01; f -= 0.04) {
          set(f); const B = bb();
          if (ov(B) > base) continue;
          if (B.some((r, i) => r && B0[i] && outAmt(r) > outAmt(B0[i]) + 1)) continue;
          if (B.some((r, i) => r && home[i] && sides(r, home[i].q).some((x, k) => x > home[i].o[k] + 1))) continue;
          const C = cover(B); if (C.some((c, i) => c > C0[i] + 6)) continue;
          best = Math.round(f * 100) / 100; break;
        }
        set(f0); res[key] = { f: best, med: Math.round(med / f0 * 10) / 10 };
      });
    });
    return res;
  }, prev);
  await b.close();
  const keep = {}; let n = 0, small = 0;
  for (const [k, v] of Object.entries(out)) { if (v.f > 1.01) { keep[k] = v.f; n++; } if (v.med * v.f < 11) small++; }
  fs.writeFileSync(path.join(root, 'content', 'svgfs.json'), JSON.stringify(keep, null, 0).replace(/,"/g, ',\n"') + '\n');
  console.log('drawings:', Object.keys(out).length, 'labels enlarged in', n, '; still under 11 px:', small);
  console.log(Object.entries(out).filter(([k, v]) => v.med * v.f < 11).map(([k, v]) => k + ' ' + v.med + '→' + Math.round(v.med * v.f * 10) / 10).join('  '));
})();
