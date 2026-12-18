// W2-A 第一批 UI 元件識別（data-ui）的檢查。規格：docs/uiinv/r0.2/W2A_規格_v6.md §5。
// 清單 tests/ui_keys.json＝核准版附錄 B v3（SHA-256 d27e6964…5fc7），由 W2-A 的 Gate G-A2 保證逐位元組相同。
//
// 用法：
//   node tests/ui_keys_test.js --static              靜態檢查（只用 Node 內建模組，smoke.py 會跑）
//   node tests/ui_keys_test.js [--mode cand|base] [--root <網站根目錄>]
//                                                    執行時檢查（Playwright；預設 cand、root＝這支測試上一層）
//     cand：每個檢查點對 49 個 key 做雙向比對，數量＝狀態表
//     base：只給尚未加 data-ui 的基準網站用；選擇器數量符合狀態表，頁面上不能有任何 data-ui
// 回傳：0＝通過；1＝有項目不符；2＝停止（參數、來源確認失敗或程式出錯）
'use strict';
const fs = require('fs'), path = require('path'), crypto = require('crypto'), http = require('http');

const EXPECT_TOTAL = 49, EXPECT_ATTR = 47, EXPECT_SET = 2;   // 寫死，不從清單長度推算（規格 v6 §5.2）
const KEY_RE = /^[a-z][a-z0-9-]*(\.[a-z0-9][a-z0-9-]*){1,4}(@f[1-9]\d*(-[1-9]\d*)?(,f[1-9]\d*(-[1-9]\d*)?)*)?$/;
const SCOPES = new Set(['global', 'panel', 'popup', 'floatmap', 'cwin', 'imgzoom', 'map', 'monsters', 'equip', 'props', 'items',
  'npcs', 'recipes', 'dungeons', 'quests', 'classes', 'bosses', 'report', 'jmfix', 'about', 'changelog']);
const CLOCK_SRC = "const CLOCK = new Date('2026-11-16T12:00:00+08:00'), LOCALE = 'zh-TW', TZ = 'Asia/Taipei';";
const CLOCK = new Date('2026-11-16T12:00:00+08:00'), LOCALE = 'zh-TW', TZ = 'Asia/Taipei';
const VIEWS = ['map', 'monsters', 'items', 'npcs', 'props', 'recipes', 'dungeons', 'quests', 'equip', 'classes', 'bosses',
  'report', 'jmfix', 'about', 'changelog'];

function stop(msg) { console.error('STOP：' + msg); process.exit(2); }

function args() {
  const a = process.argv.slice(2), o = { stat: false, mode: 'cand', root: path.resolve(__dirname, '..') };
  for (let i = 0; i < a.length; i++) {
    if (a[i] === '--static') o.stat = true;
    else if (a[i] === '--mode' && i + 1 < a.length) o.mode = a[++i];
    else if (a[i] === '--root' && i + 1 < a.length) o.root = path.resolve(a[++i]);
    else stop('不認得的參數：' + a[i]);
  }
  if (!['cand', 'base'].includes(o.mode)) stop('--mode 要是 cand 或 base');
  return o;
}

function keyProblem(k) {
  if (!KEY_RE.test(k)) return '格式不符';
  if (!SCOPES.has(k.split('.')[0].split('@')[0])) return 'scope 不在白名單';
  if (k.includes('@')) for (const part of k.split('@')[1].split(',')) {
    const m = /^f(\d+)-(\d+)$/.exec(part);
    if (m && +m[2] <= +m[1]) return '樓層範圍 ' + part + ' 要 M > N';
  }
  return null;
}

function loadManifest() {
  const M = JSON.parse(fs.readFileSync(path.join(__dirname, 'ui_keys.json'), 'utf8'));
  if (!Array.isArray(M)) stop('ui_keys.json 不是陣列');
  for (const m of M) for (const f of ['key', 'selector', 'anchor', 'insert', 'form', 'present'])
    if (typeof m[f] !== 'string' || !m[f]) stop('ui_keys.json 有一筆缺少欄位 ' + f);
  return M;
}

function staticCheck(root, M) {
  const src = fs.readFileSync(path.join(root, 'src', 'index.html'), 'utf8');
  const bad = [], cnt = (s, t) => s.split(t).length - 1;
  if (M.length !== EXPECT_TOTAL) bad.push(`清單 ${M.length} 筆，要 ${EXPECT_TOTAL} 筆`);
  const nAttr = M.filter(m => m.form === 'attribute').length, nSet = M.filter(m => m.form === 'setAttribute').length;
  if (nAttr !== EXPECT_ATTR || nSet !== EXPECT_SET) bad.push(`清單 屬性 ${nAttr}、setAttribute ${nSet}，要 ${EXPECT_ATTR}、${EXPECT_SET}`);
  // 1. 原始碼只有核准的宣告
  const total = cnt(src, 'data-ui');
  if (total !== EXPECT_TOTAL) bad.push(`src/index.html 的 data-ui 共 ${total} 次，要 ${EXPECT_TOTAL} 次`);
  const srcAttr = [...src.matchAll(/ data-ui="([^"]*)"/g)].map(x => x[1]);
  const srcSet = [...src.matchAll(/\.setAttribute\("data-ui","([^"]*)"\);/g)].map(x => x[1]);
  if (srcAttr.length !== EXPECT_ATTR) bad.push(`屬性形式 ${srcAttr.length} 次，要 ${EXPECT_ATTR} 次`);
  if (srcSet.length !== EXPECT_SET) bad.push(`setAttribute 形式 ${srcSet.length} 次，要 ${EXPECT_SET} 次`);
  for (const m of M) {
    const n = cnt(src, m.anchor + m.insert);
    if (n !== 1) bad.push(`${m.key}：宣告（錨點＋插入）出現 ${n} 次，要 1 次`);
    const want = m.form === 'attribute' ? ` data-ui="${m.key}"` : `.setAttribute("data-ui","${m.key}");`;
    if (!m.insert.endsWith(want)) bad.push(`${m.key}：插入字串和 key 不一致`);
  }
  // 2. 不能用 dataset.ui
  if (src.includes('dataset.ui')) bad.push('src/index.html 出現 dataset.ui');
  // 3. 清單和原始碼雙向相同
  const keys = M.map(m => m.key), ks = new Set(keys), srcAll = [...srcAttr, ...srcSet];
  for (const v of srcAll) if (!ks.has(v)) bad.push('原始碼有清單外的值：' + v);
  for (const k of keys) if (srcAll.filter(v => v === k).length !== 1) bad.push(`${k}：原始碼出現 ${srcAll.filter(v => v === k).length} 次，要 1 次`);
  // 4. key 驗證、不重複
  if (ks.size !== keys.length) bad.push('清單的 key 有重複');
  for (const k of keys) { const p = keyProblem(k); if (p) bad.push(`${k}：${p}`); }
  return bad;
}

const sha = b => crypto.createHash('sha256').update(b).digest('hex');
const get = u => new Promise((res, rej) => http.get(u, r => {
  const c = []; r.on('data', d => c.push(d)); r.on('end', () => res([r.statusCode, Buffer.concat(c)]));
}).on('error', rej));

async function runtimeCheck(root, M, MODE) {
  const { chromium } = require('playwright');
  const BC = path.join(root, 'tests', 'baseline_capture.js'), FIX = path.join(root, 'tests', 'baseline', 'fixtures');
  if (!fs.existsSync(BC) || !fs.readFileSync(BC, 'utf8').includes(CLOCK_SRC)) stop('baseline_capture.js 不存在，或時鐘、語系、時區和這支測試不同');
  const { serve, EXTERNAL } = require(BC);
  const srv = await serve(root, FIX); const U = 'http://127.0.0.1:' + srv.address().port + '/';
  // 開始前的來源確認：網站程式＝root 的 index.html；4 個外部資料檔＝fixtures
  {
    const [s, b] = await get(U + 'index.html'); const want = sha(fs.readFileSync(path.join(root, 'index.html')));
    if (s !== 200 || sha(b) !== want) stop('伺服器送出的 index.html 不是 ' + root + ' 的檔案');
    console.log('來源 index.html', want);
    if (EXTERNAL.length !== 4) stop('外部資料檔不是 4 個');
    for (const f of EXTERNAL) {
      const [s2, b2] = await get(U + f); const w = sha(fs.readFileSync(path.join(FIX, f)));
      if (s2 !== 200 || sha(b2) !== w) stop(f + ' 不是從 fixtures 送出');
      console.log('資料', f, w);
    }
  }
  let bad = 0, cps = 0;
  const b = await chromium.launch();
  for (const [w, h] of [[1280, 900], [390, 844]]) {
    const ctx = await b.newContext({ viewport: { width: w, height: h }, locale: LOCALE, timezoneId: TZ });
    await ctx.clock.setFixedTime(CLOCK);
    const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e)));
    let ver = 'ffffffffff';
    await p.route(/\/\?_=\d+/, r => r.fulfill({ status: 206, contentType: 'text/html',
      body: `<!doctype html><html><head><meta charset="utf-8">\n<meta name="sao-build" content="${ver}"></head>` }));
    await p.addInitScript(() => {
      try { localStorage.setItem('sao-tour-v1', '1'); } catch (e) {}
      window.__uiMax = {};
      const sc = () => { const c = {}; document.querySelectorAll('[data-ui]').forEach(e => { const k = e.getAttribute('data-ui'); c[k] = (c[k] || 0) + 1; });
        for (const k in c) window.__uiMax[k] = Math.max(window.__uiMax[k] || 0, c[k]); };
      new MutationObserver(sc).observe(document, { subtree: true, childList: true, attributes: true, attributeFilter: ['data-ui'] });
      document.addEventListener('DOMContentLoaded', sc);
    });
    // 狀態表：每個 key 目前應有幾個（always＝1；其他依觸發步驟改，規格 §3.2）
    const S = {}; for (const m of M) S[m.key] = m.present === 'always' ? 1 : 0;
    const cp = async label => {
      cps++;
      const r = await p.evaluate(([M, S, MODE]) => {
        const out = [], known = new Set(M.map(m => m.key));
        for (const m of M) {
          const bySel = [...document.querySelectorAll(m.selector)], byUi = [...document.querySelectorAll(`[data-ui="${m.key}"]`)];
          if (bySel.length !== S[m.key]) out.push(`${m.key}: 選擇器 ${bySel.length} 個，狀態表要 ${S[m.key]}`);
          if (MODE === 'base') { if (byUi.length) out.push(`${m.key}: base 模式不該有 data-ui`); continue; }
          if (byUi.length !== S[m.key]) out.push(`${m.key}: data-ui ${byUi.length} 個，狀態表要 ${S[m.key]}`);
          for (const e of bySel) if (e.getAttribute('data-ui') !== m.key) out.push(`${m.key}: 選擇器找到的元素沒有正確的 data-ui`);
          for (const e of byUi) if (!e.matches(m.selector)) out.push(`${m.key}: 帶 data-ui 的元素不符合選擇器`);
        }
        document.querySelectorAll('[data-ui]').forEach(e => { if (!known.has(e.getAttribute('data-ui'))) out.push('清單外的值 ' + e.getAttribute('data-ui')); });
        if (MODE === 'base' && document.querySelector('[data-ui]')) out.push('base 模式頁面上有 data-ui');
        if (document.querySelector('.vtabs [data-ui], .vtabs[data-ui]')) out.push('.vtabs 有 data-ui');
        return out;
      }, [M, S, MODE]);
      if (r.length) { bad += r.length; console.log(w, label, 'NG', r.slice(0, 6)); } else console.log(w, label, 'OK');
    };
    const wait = t => p.waitForTimeout(t);
    // 操作失敗（例如元素重複、找不到）記成不符合，不讓程式崩潰
    const clk = async sel => { try { await p.locator(sel).first().click({ timeout: 5000 }); }
      catch (e) { bad++; console.log(w, '操作失敗 NG', sel, String(e.message).split('\n')[0]); } };
    await p.goto(U + '#f1-map'); await wait(2500);
    // 15 個分頁
    for (const v of VIEWS) { await p.evaluate(x => { location.hash = '#f1-' + x; }, v); await wait(700);
      if (v === 'report') S['report.jmpack.card'] = 1; await cp('分頁 ' + v); }
    // 更新提示（transient:update）
    await p.evaluate(() => window.__updCheck()); await wait(600); S['global.update-bar'] = 1; await cp('更新提示 出現');
    await p.evaluate(() => window.__updCheck()); await wait(600); await cp('更新提示 同版號再檢查');
    ver = 'eeeeeeeeee'; await p.evaluate(() => window.__updCheck()); await wait(600); await cp('更新提示 不同新版號');
    await clk('#updBar .ub-x'); await wait(200); S['global.update-bar'] = 0; await cp('更新提示 關閉');
    // 彈出視窗（transient:popup，可重複）
    await p.evaluate(() => { location.hash = '#f1-equip'; }); await wait(1200);
    await clk('#lEq [data-key="e|1760"]'); await wait(500);
    await clk('#pBody [data-goview^="recipes|"]'); await wait(500); S['popup.window'] = 1; await cp('彈出視窗 1 層');
    await clk('#gvLayer .gvback:last-child .gvbody [data-go^="n|"]'); await wait(500); S['popup.window'] = 2; await cp('彈出視窗 2 層');
    await p.keyboard.press('Escape'); await wait(300); S['popup.window'] = 1; await cp('彈出視窗 Esc');
    await p.keyboard.press('Escape'); await wait(300); S['popup.window'] = 0; await cp('彈出視窗 再 Esc');
    // 看圖視窗（transient:imgzoom）
    await p.evaluate(() => { location.hash = '#f1-monsters'; }); await wait(1000);
    await clk('#lMon .card'); await wait(500);
    await p.evaluate(() => { const a = document.createElement('a'); a.href = 'img/codex/f1_001.png'; a.setAttribute('data-imgzoom', '');
      a.id = '__uiTestZoom'; a.textContent = 'z'; document.querySelector('#pBody').appendChild(a); });
    await clk('#__uiTestZoom'); await wait(400); S['imgzoom.viewer'] = 1; await cp('看圖 開');
    await p.keyboard.press('Escape'); await wait(300); S['imgzoom.viewer'] = 0; await cp('看圖 Esc');
    if (!(await p.$eval('#panel', e => !e.hidden))) { bad++; console.log(w, '看圖 Esc 後右側面板被關掉 NG'); }
    await clk('#__uiTestZoom'); await wait(400); S['imgzoom.viewer'] = 1; await cp('看圖 再開');
    await clk('body>.imgzoom .imx'); await wait(300); S['imgzoom.viewer'] = 0; await cp('看圖 ✕');
    await p.evaluate(() => document.getElementById('__uiTestZoom').remove());
    // 打包卡片（persist:report）
    for (const hh of ['map', 'report', 'feedback', 'report']) { await p.evaluate(x => { location.hash = '#f1-' + x; }, hh); await wait(700);
      await cp('打包卡片持續 ' + hh); }
    if (MODE === 'cand') {
      const mx = await p.evaluate(() => window.__uiMax);
      const over = M.filter(m => !m.multi && (mx[m.key] || 0) > 1).map(m => m.key + '=' + mx[m.key]);
      const seen = M.filter(m => mx[m.key]).length;
      console.log(w, 'MutationObserver：唯一 key 超過 1 的', over.length, over, '；出現過的 key', seen, '／', M.length);
      bad += over.length; if (seen !== M.length) bad++;
    }
    console.log(w, '頁面錯誤', errs.length, errs.slice(0, 2)); bad += errs.length; await ctx.close();
  }
  await b.close(); srv.close();
  return { bad, cps };
}

(async () => {
  const o = args(); const M = loadManifest();
  if (o.stat) {
    const bad = staticCheck(o.root, M);
    if (bad.length) { bad.forEach(x => console.log('NG', x)); console.log('UI KEYS STATIC FAILED ' + bad.length); process.exit(1); }
    console.log('UI KEYS STATIC PASSED（' + EXPECT_TOTAL + ' 個 key；屬性 ' + EXPECT_ATTR + '、setAttribute ' + EXPECT_SET + '）');
    process.exit(0);
  }
  console.log('模式', o.mode, '網站根目錄', o.root);
  const { bad, cps } = await runtimeCheck(o.root, M, o.mode);
  console.log('檢查點', cps);
  if (cps !== 62) { console.log('檢查點不是 62 個'); process.exit(1); }
  if (bad) { console.log('UI KEYS FAILED ' + bad); process.exit(1); }
  console.log('UI KEYS ALL PASSED'); process.exit(0);
})().catch(e => { console.error(e); process.exit(2); });
