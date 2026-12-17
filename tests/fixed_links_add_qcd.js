// W3 規格 v10 第 9 項（W1 處理）：tests/fixed_links.json 補 q|（任務）、c|（職業）、d|（活動地下城）三種連結。
// 只「追加」這三種的 entity 項目，原有 1,521 筆不重新產生、不改 expect；新項目的 expect 取自執行當下的樹。
// Usage (repo root): node tests/fixed_links_add_qcd.js   -> 改寫 tests/fixed_links.json（已存在的 id 跳過）
'use strict';
const fs = require('fs'), path = require('path');
const { resolveLinks, serve, openPage } = require('./baseline_capture.js');
const ROOT = path.resolve(__dirname, '..'), FIX = path.join(ROOT, 'tests', 'baseline', 'fixtures');
const FL = path.join(ROOT, 'tests', 'fixed_links.json');
(async () => {
  const { chromium } = require('playwright');
  const srv = await serve(ROOT, FIX), base = 'http://127.0.0.1:' + srv.address().port + '/';
  const browser = await chromium.launch();
  let ids;
  try {
    const p = await openPage(browser, base);
    ids = await p.evaluate(() => {
      const a = window.__auditIds();
      return { q: a.q, c: a.c, d: ((window.SAO_EVENTS && window.SAO_EVENTS.dungeons) || []).map(x => x.id) };
    });
  } finally { await browser.close(); srv.close(); }
  const doc = JSON.parse(fs.readFileSync(FL, 'utf8'));
  const have = new Set(doc.links.map(l => l.id));
  const want = [];
  for (const t of ['q', 'c', 'd']) for (const i of ids[t]) {
    const target = t + '|' + i, id = 'entity:' + target;
    if (!have.has(id)) want.push({ id, type: 'entity', target });
  }
  const res = await resolveLinks(ROOT, FIX, want);
  let bad = 0;
  for (const w of want) {
    const g = res[w.id];
    if (g.errs.length || !g.got || /^NO-|^GV-/.test(g.got)) bad++;
    doc.links.push({ id: w.id, type: 'entity', target: w.target, expect: g.errs.length ? 'ERROR:' + g.errs[0] : g.got,
      why: 'W3 規格 v10 第 9 項：補 q|／c|／d|；expect 取自追加當時的樹' });
  }
  fs.writeFileSync(FL, JSON.stringify(doc, null, 0).replace(/},\{/g, '},\n{') + '\n');
  const n = t => want.filter(w => w.target.startsWith(t + '|')).length;
  console.log('added q', n('q'), 'c', n('c'), 'd', n('d'), 'total', want.length, 'bad', bad, 'links now', doc.links.length);
  if (bad) { console.log(want.filter(w => { const g = res[w.id]; return g.errs.length || /^NO-|^GV-/.test(g.got || ''); }).slice(0, 10).map(w => w.id + ' ' + JSON.stringify(res[w.id])).join('\n')); process.exit(1); }
})().catch(e => { console.error(e); process.exit(1); });
