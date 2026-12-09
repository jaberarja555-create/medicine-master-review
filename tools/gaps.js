// Usage: node tools/gaps.js — free space (px) under the content of every topic page before the page fill spreads it (planner view)
const path = require('path');
const pw = (() => { try { return require('playwright'); } catch (e) { return require('/opt/node-tools/node_modules/playwright'); } })();
(async () => {
  const b = await pw.chromium.launch(); const page = await b.newPage({ viewport: { width: 900, height: 1200 } });
  await page.goto('file://' + path.join(__dirname, '..', 'docs', 'index.html')); await page.waitForTimeout(1500);
  await page.evaluate(() => document.fonts.ready);
  const r = await page.evaluate(() => {
    const out = []; const box = document.createElement('div'); box.className = 'bk';
    box.style.cssText = 'position:absolute;left:0;top:0;width:816px'; document.body.appendChild(box);
    document.getElementById('bookPages').content.querySelectorAll('section.page.mz').forEach(sec => {
      const s = sec.cloneNode(true); box.innerHTML = ''; box.appendChild(s);
      const body = s.querySelector('.body'); const col = s.querySelector('.main'); if (!body || !col) return;
      let bottom = 0; [...col.children].forEach(c => { bottom = Math.max(bottom, c.getBoundingClientRect().bottom); });
      out.push(s.dataset.id + ':' + Math.round(body.getBoundingClientRect().bottom - bottom));
    });
    return out;
  });
  console.log(r.join(' ')); await b.close();
})();
