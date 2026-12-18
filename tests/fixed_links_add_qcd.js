// W3 規格 v10 第 9 項（W1 處理）：tests/fixed_links.json 補 q|（任務）、c|（職業）、d|（活動地下城）三種連結。
// 只「追加」這三種的 entity 項目，原有項目不重新產生、不改 expect、不改順序。
//
// 只供核准的基準補充作業使用（W1 QCD v2，GPT M01）：新項目的 expect 必須取自基準版本 BASE 的網站行為。
// 執行前檢查：網站檔案（tests/ 以外的所有追蹤檔案）和 BASE 完全相同，工作區也沒有 tests/ 以外的未提交改動；
// 不符合就停止，不改 fixed_links.json。所以這個工具不能在網站功能修改之後拿來重擷取 expect。
// 全部新結果先驗證（GPT M02）：空值、ERROR、NO-、GV-、重複 id／target 任何一項不合格就停止，不寫入；
// 全部通過才一次寫入（先寫暫存檔再改名）。取得紀錄寫在 fixed_links.json 的 qcd 欄位。
// Usage (repo root): node tests/fixed_links_add_qcd.js
'use strict';
const fs = require('fs'), path = require('path'), crypto = require('crypto'), cp = require('child_process');
const BASE = 'cf14906877bc7b3287ea1566c77317b4eb463fef';   // main 基準（W3 規格 v10 第 9 項開工時）
const KINDS = ['q', 'c', 'd'];
const WHY = 'W3 規格 v10 第 9 項：補 q|／c|／d|；expect 取自基準 ' + BASE.slice(0, 8) + ' 的網站行為';

function sourceProblems(root) {
  const git = a => cp.execFileSync('git', a, { cwd: root, encoding: 'utf8' });
  const out = [];
  try { git(['cat-file', '-e', BASE + '^{commit}']); } catch (e) { return ['基準 commit ' + BASE + ' 不存在']; }
  const diff = git(['diff', '--name-only', BASE, '--', '.', ':(exclude)tests']).trim();
  if (diff) out.push('網站檔案和基準不同：' + diff.split('\n').slice(0, 10).join(', '));
  const dirty = git(['status', '--porcelain', '--', '.', ':(exclude)tests']).trim();
  if (dirty) out.push('tests/ 以外有未提交的改動：' + dirty.split('\n').slice(0, 10).join(', '));
  return out;
}

// returns a list of problems; empty = every new entry can be written
function validate(want, res, haveIds) {
  const bad = [], ids = new Set(), targets = new Set();
  for (const w of want) {
    if (haveIds.has(w.id)) bad.push(w.id + '：已經在清單裡');
    if (ids.has(w.id)) bad.push(w.id + '：id 重複'); ids.add(w.id);
    if (targets.has(w.target)) bad.push(w.id + '：target 重複'); targets.add(w.target);
    if (!KINDS.includes(w.target.split('|')[0])) bad.push(w.id + '：不是 q|／c|／d|');
    const g = res[w.id];
    if (!g) { bad.push(w.id + '：沒有結果'); continue; }
    if (g.errs && g.errs.length) bad.push(w.id + '：頁面錯誤 ' + g.errs[0]);
    const t = String(g.got || '');
    if (!t.trim()) bad.push(w.id + '：結果是空的');
    else if (/^(ERROR|NO-|GV-)/.test(t)) bad.push(w.id + '：' + t);
  }
  const exp = new Set();
  for (const w of want) { const t = res[w.id] && res[w.id].got; if (t && exp.has(t)) bad.push(w.id + '：結果和另一筆相同'); exp.add(t); }
  return bad;
}

function writeAtomic(file, text) {
  const tmp = file + '.tmp-' + process.pid;
  fs.writeFileSync(tmp, text);
  fs.renameSync(tmp, file);
}

async function main() {
  const { resolveLinks, serve, openPage } = require('./baseline_capture.js');
  const ROOT = path.resolve(__dirname, '..'), FIX = path.join(ROOT, 'tests', 'baseline', 'fixtures');
  const FL = path.join(ROOT, 'tests', 'fixed_links.json');
  const before = fs.readFileSync(FL);
  const sp = sourceProblems(ROOT);
  if (sp.length) { console.error('STOP（基準來源不符，fixed_links.json 沒有改）：\n' + sp.join('\n')); return 2; }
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
  const doc = JSON.parse(before.toString('utf8'));
  const have = new Set(doc.links.map(l => l.id));
  const want = [];
  for (const t of KINDS) for (const i of ids[t]) {
    const target = t + '|' + i, id = 'entity:' + target;
    if (!have.has(id)) want.push({ id, type: 'entity', target });
  }
  const n = t => want.filter(w => w.target.startsWith(t + '|')).length;
  if (!want.length) { console.log('nothing to add (q|／c|／d| 全部已在清單), links', doc.links.length, '; fixed_links.json 沒有改'); return 0; }
  const res = await resolveLinks(ROOT, FIX, want);
  const bad = validate(want, res, have);
  if (bad.length) { console.error('STOP（' + bad.length + ' 筆結果不合格，fixed_links.json 沒有改）：\n' + bad.slice(0, 20).join('\n')); return 1; }
  for (const w of want) doc.links.push({ id: w.id, type: 'entity', target: w.target, expect: res[w.id].got, why: WHY });
  const sha = crypto.createHash('sha256').update(before).digest('hex');
  doc.qcd = { base: BASE, before_sha256: sha, added: { q: n('q'), c: n('c'), d: n('d') },
    note: 'W1 依 W3 規格 v10 第 9 項追加；執行時網站檔案和 base 相同（tests/ 以外 git diff 為空）' };
  writeAtomic(FL, JSON.stringify(doc, null, 0).replace(/},\{/g, '},\n{') + '\n');
  console.log('added q', n('q'), 'c', n('c'), 'd', n('d'), 'total', want.length, 'links now', doc.links.length, 'base', BASE.slice(0, 8));
  return 0;
}

module.exports = { validate, sourceProblems, BASE, KINDS };
if (require.main === module) main().then(c => process.exit(c), e => { console.error(e); process.exit(1); });
