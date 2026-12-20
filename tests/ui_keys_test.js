// W2-A UI 元件識別（data-ui）的檢查。規格：第一批 docs/uiinv/r0.2/W2A_規格_v6.md §5；第二批 docs/uiinv/r0.2/b2/W2A_第二批_規格_v2.md §5；
// 第三批 docs/uiinv/r0.2/b3/W2A_第三批_規格_v2.md §5。
// 清單 tests/ui_keys.json＝核准版完整清單（第一批 49＋第二批 93＋第三批 32），由 W2-A 的 Gate（第三批 G-C2）保證和核准版逐位元組相同。
//
// 用法：
//   node tests/ui_keys_test.js --static              靜態檢查（只用 Node 內建模組，smoke.py 會跑）
//   node tests/ui_keys_test.js [--mode cand|base] [--root <網站根目錄>]
//                                                    執行時檢查（Playwright；預設 cand、root＝這支測試上一層）
//     cand：每個檢查點對清單全部 key 做雙向比對，數量＝狀態表；always 的元素要一直是載入時那個節點，
//           persist 的元素出現後要一直是第一次出現時那個節點（第三批）
//     base：給上一批的基準網站用；<root>/tests/ui_keys.json 列的 key 照 cand 比對，其他 key 只比選擇器數量、不能有 data-ui
// 回傳：0＝通過；1＝有項目不符；2＝停止（參數、來源確認失敗或程式出錯）
'use strict';
const fs = require('fs'), path = require('path'), crypto = require('crypto'), http = require('http'), os = require('os');

const EXPECT_TOTAL = 174, EXPECT_ATTR = 172, EXPECT_SET = 2;   // 寫死，不從清單長度推算（第三批規格 §5.2）
const EXPECT_CPS = 172;   // 執行時檢查點，兩種寬度合計（第三批規格 §5.3）
// 生命週期的寫法（命名規則 v4.1 §9）；persist／transient 的觸發名稱照 key 的寫法
const PRESENT_RE = /^(always|(persist|transient):[a-z][a-z0-9-]*)$/;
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
  // 5. 生命週期的寫法（第三批）
  for (const m of M) if (!PRESENT_RE.test(m.present)) bad.push(`${m.key}：present「${m.present}」不是 always／persist:<觸發>／transient:<觸發>`);
  return bad;
}

const sha = b => crypto.createHash('sha256').update(b).digest('hex');
const get = u => new Promise((res, rej) => http.get(u, r => {
  const c = []; r.on('data', d => c.push(d)); r.on('end', () => res([r.statusCode, Buffer.concat(c)]));
}).on('error', rej));

async function runtimeCheck(root, M, MODE) {
  const { chromium } = require('playwright');
  // 已標記的 key：cand＝清單全部；base＝基準網站自己的 tests/ui_keys.json
  let LAB = M.map(m => m.key);
  if (MODE === 'base') {
    const BM = JSON.parse(fs.readFileSync(path.join(root, 'tests', 'ui_keys.json'), 'utf8'));
    const mk = new Set(M.map(m => m.key));
    if (!Array.isArray(BM) || !BM.length || BM.length >= M.length) stop('基準的 tests/ui_keys.json 要是比這份清單短的上一批清單');
    for (let i = 0; i < BM.length; i++) if (JSON.stringify(BM[i]) !== JSON.stringify(M[i])) stop('基準清單第 ' + (i + 1) + ' 筆和這份清單不同（上一批要是這份清單的前段）');
    LAB = BM.map(m => m.key); if (!LAB.every(k => mk.has(k))) stop('基準清單有這份清單沒有的 key');
    console.log('base 模式：基準已標記', LAB.length, '個，未標記', M.length - LAB.length, '個');
  }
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
  // 第三批 C2、C5 用的暫存資料夾（測試結束刪掉，不放進 repo）：沒有地圖的 mp、圖檔壞掉的 mp
  const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'uikeys-')), DIR = { nomap: path.join(TMP, 'nomap', 'mp'), badpng: path.join(TMP, 'badpng', 'mp') };
  fs.mkdirSync(path.join(DIR.nomap, 'junk'), { recursive: true }); fs.writeFileSync(path.join(DIR.nomap, 'junk', 'readme.txt'), 'not a map\n');
  const bd = path.join(DIR.badpng, 'Triggers_uitest', 'overworld', 'day'); fs.mkdirSync(bd, { recursive: true }); fs.writeFileSync(path.join(bd, '0,0.png'), 'not a png\n');
  const b = await chromium.launch();
  for (const [w, h] of [[1280, 900], [390, 844]]) {
    const ctx = await b.newContext({ viewport: { width: w, height: h }, locale: LOCALE, timezoneId: TZ });
    await ctx.clock.setFixedTime(CLOCK);
    const p = await ctx.newPage(); const errs = []; let step = '載入';
    p.on('pageerror', e => errs.push(step + '：' + String(e.stack || e).split('\n').slice(0, 3).join(' ')));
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
    // persist:<分頁>：第一次進那個分頁後一直是 1 個（第三批：persist:report、persist:jmfix）
    const trig = v => { for (const m of M) if (m.present === 'persist:' + v) S[m.key] = 1; };
    const cp = async label => {
      cps++; step = '檢查點「' + label + '」之後';
      const r = await p.evaluate(([M, S, LAB]) => {
        const out = [], known = new Set(M.map(m => m.key)), lab = new Set(LAB);
        for (const m of M) {
          const bySel = [...document.querySelectorAll(m.selector)], byUi = [...document.querySelectorAll(`[data-ui="${m.key}"]`)];
          if (bySel.length !== S[m.key]) out.push(`${m.key}: 選擇器 ${bySel.length} 個，狀態表要 ${S[m.key]}`);
          // always 的元素：要一直是載入時記下的那個節點（第二批規格 §5.3「同一個節點」）
          if (m.present === 'always' && bySel.length === 1 && bySel[0] !== window.__uiNode[m.key]) out.push(`${m.key}: 元素被換成另一個節點`);
          // persist 的元素：觸發後第一次出現時記下，之後要一直是那個節點（第三批規格 §5.3）
          if (m.present.startsWith('persist:') && S[m.key] === 1 && bySel.length === 1) {
            if (!window.__uiNode[m.key]) window.__uiNode[m.key] = bySel[0];
            else if (bySel[0] !== window.__uiNode[m.key]) out.push(`${m.key}: 元素被換成另一個節點`);
          }
          if (!lab.has(m.key)) { if (byUi.length) out.push(`${m.key}: 還沒標記的 key 不該有 data-ui`); continue; }
          if (byUi.length !== S[m.key]) out.push(`${m.key}: data-ui ${byUi.length} 個，狀態表要 ${S[m.key]}`);
          for (const e of bySel) if (e.getAttribute('data-ui') !== m.key) out.push(`${m.key}: 選擇器找到的元素沒有正確的 data-ui`);
          for (const e of byUi) if (!e.matches(m.selector)) out.push(`${m.key}: 帶 data-ui 的元素不符合選擇器`);
        }
        document.querySelectorAll('[data-ui]').forEach(e => { if (!lab.has(e.getAttribute('data-ui'))) out.push((known.has(e.getAttribute('data-ui')) ? '還沒標記的值 ' : '清單外的值 ') + e.getAttribute('data-ui')); });
        if (document.querySelector('.vtabs [data-ui], .vtabs[data-ui]')) out.push('.vtabs 有 data-ui');
        return out;
      }, [M, S, LAB]);
      if (r.length) { bad += r.length; console.log(w, label, 'NG', r.slice(0, 6)); } else console.log(w, label, 'OK');
    };
    const wait = t => p.waitForTimeout(t);
    // 操作失敗（例如元素重複、找不到）記成不符合，不讓程式崩潰
    const clk = async sel => { try { await p.locator(sel).first().click({ timeout: 5000 }); }
      catch (e) { bad++; console.log(w, '操作失敗 NG', sel, String(e.message).split('\n')[0]); } };
    // 第二批（規格 v2 §5.4）：操作要真的生效；樓層、分頁要真的換過去
    const go = async (h, t) => { await p.evaluate(x => { location.hash = x; }, h); await wait(t || 700); };
    // 用 element.click()：手機版有些控制項收在「更多篩選」裡，看不到但程式照常反應
    const tap = async sel => { const ok = await p.evaluate(s => { const e = document.querySelector(s); if (!e) return false; e.click(); return true; }, sel);
      if (!ok) { bad++; console.log(w, '操作失敗 NG（找不到）', sel); } await wait(250); };
    // 選資料夾（webkitdirectory）：用暫存資料夾，失敗記成不符合
    const pick = async (sel, dir) => { try { await p.setInputFiles(sel, dir); } catch (e) { bad++; console.log(w, '操作失敗 NG', sel, String(e.message).split('\n')[0]); } };
    const must = async (label, fn, arg) => { if (!(await p.evaluate(fn, arg))) { bad++; console.log(w, label, '操作沒有生效 NG'); } };
    // 樓層和分頁的實際狀態：body 的 data-view、該分頁區塊顯示、其他分頁區塊隱藏、#flNo 是「nF」
    const here = async (fl, v) => must(`第 ${fl} 層 ${v} 狀態`, ([fl, v]) => { const vv = v === 'feedback' ? 'report' : v;
      if (document.body.dataset.view !== vv) return false;
      if ([...document.querySelectorAll('[id^="view-"]')].some(e => e.hidden !== (e.id !== 'view-' + vv))) return false;
      return document.getElementById('flNo').textContent.trim() === fl + 'F'; }, [fl, v]);
    // 按 chip：記下它的 data-v，按完後同一組裡那個 data-v 的 chip 要是 aria-pressed="true"
    const chip = async (grp, sel) => { const v = await p.evaluate(([g, s]) => { const e = document.querySelector(g + ' ' + s); return e ? e.getAttribute('data-v') : null; }, [grp, sel]);
      if (v === null) { bad++; console.log(w, '操作失敗 NG（找不到）', grp, sel); return; }
      await tap(`${grp} .chip[data-v="${v}"]`);
      await must(`${grp} 選 ${v}`, ([g, v]) => { const e = document.querySelector(`${g} .chip[data-v="${v}"]`); return !!e && e.getAttribute('aria-pressed') === 'true'; }, [grp, v]); };
    await p.goto(U + '#f1-map'); await wait(2500);
    // 記下 always 元素載入時的節點
    await p.evaluate(M => { window.__uiNode = {}; for (const m of M) if (m.present === 'always') window.__uiNode[m.key] = document.querySelector(m.selector); }, M);
    // 15 個分頁
    for (const v of VIEWS) { await p.evaluate(x => { location.hash = '#f1-' + x; }, v); await wait(700);
      trig(v); await here(1, v); await cp('分頁 ' + v); }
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
      await here(1, hh); await cp('打包卡片持續 ' + hh); }
    // ── 第二批（第二批規格 v2 §5.4）──
    // 第 2、3 層的 15 個分頁
    for (const fl of [2, 3]) for (const v of VIEWS) { await go('#f' + fl + '-' + v); await here(fl, v); await cp(`第 ${fl} 層 ${v}`); }
    // B1 樓層跳轉表單
    await go('#f1-map', 900); await tap('#flTrig');
    await p.evaluate(() => { document.getElementById('flJump').value = '2'; document.getElementById('flForm').requestSubmit(); }); await wait(900);
    await must('樓層跳轉', () => location.hash.startsWith('#f2')); await here(2, 'map'); await cp('樓層跳轉 到第 2 層');
    // B2 地圖篩選
    await go('#f1-map', 900); await here(1, 'map'); await tap('#filterBtn');
    const cats = () => [...document.querySelectorAll('#fpCats [aria-pressed]')].filter(e => !e.closest('#fpNpc'));
    const catsJs = cats.toString();
    // 先關掉一個分類，確定「全部顯示」之前至少有一個是關的
    if (await p.evaluate(f => !eval(f)().some(e => e.getAttribute('aria-pressed') === 'false'), catsJs))
      await p.evaluate(f => { eval(f)()[0].click(); }, catsJs);
    await must('篩選先有關閉的分類', f => eval(f)().some(e => e.getAttribute('aria-pressed') === 'false'), catsJs);
    await tap('#fpAll');
    await must('全部顯示', f => { const a = eval(f)(); return a.length > 0 && a.every(e => e.getAttribute('aria-pressed') === 'true'); }, catsJs);
    await tap('#fpNpcNone');
    await must('NPC 全不選', () => { const a = [...document.querySelectorAll('#fpNpc [aria-pressed]')]; return a.length > 0 && a.every(e => e.getAttribute('aria-pressed') === 'false'); });
    await tap('#fpNpcAll');
    await must('NPC 全選', () => { const a = [...document.querySelectorAll('#fpNpc [aria-pressed]')]; return a.length > 0 && a.every(e => e.getAttribute('aria-pressed') === 'true'); });
    await cp('地圖篩選 全部顯示、NPC 全不選／全選');
    // B3 底圖切換
    const b0 = await p.$eval('#baseBtn', e => e.textContent); await tap('#baseBtn'); await wait(600);
    await must('換底圖', t => document.getElementById('baseBtn').textContent !== t, b0); await cp('地圖 換底圖');
    await tap('#baseBtn'); await wait(400);
    // B4 縮放
    // 縮放倍率從 #world 的 transform 讀
    const sc = () => p.evaluate(() => { const m = document.getElementById('world').style.transform.match(/scale\(([-\d.e]+)\)/); return m ? +m[1] : NaN; });
    await tap('#zfit'); const z0 = await sc(); await tap('#zin'); const z1 = await sc(); await tap('#zin'); const z2 = await sc();
    await tap('#zout'); const z3 = await sc(); await tap('#zfit'); const z4 = await sc();
    const zok = [z0 > 0, z1 > z0, z2 > z1, z3 < z2, Math.abs(z3 - z0) > 1e-6, Math.abs(z4 - z0) < 1e-6];
    if (!zok.every(Boolean)) { bad++; console.log(w, '縮放 操作沒有生效 NG', [z0, z1, z2, z3, z4], zok); }
    await cp('地圖 縮放');
    // B5 地圖搜尋提示
    await p.fill('#q', 'Wolf'); await wait(900);
    await must('搜尋提示出現', () => !document.getElementById('srchHint').hidden && getComputedStyle(document.getElementById('srchHint')).display !== 'none');
    await cp('地圖搜尋提示'); await tap('#srchClr'); await wait(600);
    await must('清除搜尋', () => document.getElementById('q').value === ''); await cp('清除搜尋');
    // B6 裝備：部位、細分、效果清單
    await go('#f1-equip', 1000); await here(1, 'equip'); await chip('#fEqPart', '.chip[data-v="weapon"]'); await chip('#fEqSub', '.chip:not([data-v="all"])');
    await p.evaluate(() => { const e = document.getElementById('fEqEff'); e.focus(); e.click(); }); await wait(400);
    await must('效果清單打開', () => !document.getElementById('effPop').hidden); await cp('裝備 部位、細分、效果清單');
    await p.keyboard.press('Escape'); await wait(300);
    // B7 道具：分類、細分、種類
    await go('#f1-props', 1000); await here(1, 'props'); await chip('#fPrGroup', '.chip[data-v="工具"]'); await chip('#fPrSub', '.chip[data-v="採集"]');
    await must('道具種類出現', () => !document.getElementById('gPrSub2').hidden); await chip('#fPrSub2', '.chip:not([data-v="all"])');
    await cp('道具 分類、細分、種類');
    // B8 任務：支線、主線
    await go('#f1-quests', 1000); await here(1, 'quests'); await chip('#fQKind', '.chip[data-v="side"]'); await chip('#fQKind', '.chip[data-v="main"]'); await cp('任務 支線、主線');
    // B9 配方：分類、細分
    await go('#f1-recipes', 1000); await here(1, 'recipes'); await chip('#fRcCat', '.chip[data-v="acc"]'); await chip('#fRcSub', '.chip:not([data-v="all"])'); await cp('配方 分類、細分');
    // B10 浮動地圖
    await go('#f1-quests', 900);
    for (const k of await p.$$eval('#lQ .card', a => a.map(e => e.getAttribute('data-key')))) {
      if (await p.evaluate(() => !!document.querySelector('#pBody [data-route]'))) break; await tap(`#lQ .card[data-key="${k}"]`); }
    await tap('#pBody [data-route]'); await wait(600);
    await must('浮動地圖打開', () => !document.getElementById('rwin').hidden);
    // 浮動地圖的 viewBox：放大、縮小都要改變；放大後按「顯示整條路線」要回到打開時的範圍
    const vb = () => p.evaluate(() => document.getElementById('rwSvg').getAttribute('viewBox'));
    const v0 = await vb(); await tap('#rwIn'); const v1 = await vb(); await tap('#rwOut'); const v2 = await vb();
    await tap('#rwIn'); const v3 = await vb(); await tap('#rwFit'); const v4 = await vb();
    const vok = [!!v0, v1 !== v0, v2 !== v1, v3 !== v0, v4 === v0];
    if (!vok.every(Boolean)) { bad++; console.log(w, '浮動地圖縮放 操作沒有生效 NG', [v0, v1, v2, v3, v4], vok); }
    await cp('浮動地圖 打開、縮放');
    await tap('#rwX'); await must('浮動地圖關閉', () => document.getElementById('rwin').hidden); await cp('浮動地圖 關閉');
    // B11 職業裝備視窗
    await go('#f1-classes', 1200); await here(1, 'classes'); if (await p.evaluate(() => !document.querySelector('#pBody [data-eqcls]'))) await tap('#lCls .card');
    await tap('#pBody [data-eqcls]'); await wait(500);
    await must('職業裝備視窗打開', () => !document.getElementById('cwin').hidden); await cp('職業裝備視窗 打開');
    await tap('#cwX'); await must('職業裝備視窗關閉', () => document.getElementById('cwin').hidden);
    // B12 地下城地圖
    await go('#f1-dungeons', 1200); await here(1, 'dungeons'); if (await p.evaluate(() => !document.querySelector('#pBody [data-dgmap]'))) await tap('#lDg .card');
    if (await p.evaluate(() => !document.querySelector('#pBody [data-dgmap]'))) {
      const ks = await p.$$eval('#lDg .card', a => a.map(e => e.getAttribute('data-key')));
      for (const k of ks) { await tap(`#lDg .card[data-key="${k}"]`); if (await p.evaluate(() => !!document.querySelector('#pBody [data-dgmap]'))) break; } }
    await tap('#pBody [data-dgmap]'); await wait(1200);
    await must('地下城地圖', () => /(^#|-)map$/.test(location.hash) && !document.getElementById('dgBack').hidden); await here(1, 'map'); await cp('地下城地圖');
    await tap('#dgBack'); await wait(800); await must('回到第 1 層', () => document.getElementById('dgBack').hidden); await cp('地下城地圖 回到第 1 層');
    // ── 第三批（第三批規格 §5.4）──
    // C1 協作區的兩個子分頁
    await go('#f1-report', 900); await here(1, 'report');
    await tap('.csub a[data-sub="feedback"]'); await wait(600);
    await must('子分頁 問題回報及建議', () => !document.getElementById('rFeedW').hidden && document.getElementById('rData').hidden);
    await here(1, 'feedback'); await cp('協作區 子分頁 問題回報及建議');
    await tap('.csub a[data-sub="data"]'); await wait(600);
    await must('子分頁 攻略資料維護', () => document.getElementById('rFeedW').hidden && !document.getElementById('rData').hidden);
    await here(1, 'report'); await cp('協作區 子分頁 攻略資料維護');
    // C2 打包卡片選一個沒有地圖的資料夾：結果區、說明改寫自己的內容
    await pick('#jmDir', DIR.nomap); await wait(1500);
    await must('打包卡片 讀資料夾', () => /找不到/.test(document.getElementById('jmOut').textContent) && /找不到/.test(document.getElementById('jmDlNote').textContent));
    await cp('打包卡片 選資料夾（沒有地圖）');
    // C3 修復分流地圖「修壞了怎麼回復？」打開、收起
    await go('#f1-jmfix', 900); await here(1, 'jmfix');
    await tap('#jfRestore > summary'); await must('打開「修壞了怎麼回復？」', () => document.getElementById('jfRestore').open);
    await cp('修復分流地圖 打開「修壞了怎麼回復？」');
    await tap('#jfRestore > summary'); await must('收起「修壞了怎麼回復？」', () => !document.getElementById('jfRestore').open);
    await cp('修復分流地圖 收起「修壞了怎麼回復？」');
    // C4 展開第 2 步、第 1 步自己勾選（jfRender 重畫狀態，結果區留在原位）
    await tap('#jfS2 .jftog'); await must('第 2 步展開', () => !document.getElementById('jfB2').hidden && document.querySelector('#jfS2 .jftog').getAttribute('aria-expanded') === 'true');
    await tap('[data-jfself="1"]'); await must('第 1 步自己勾選', () => document.querySelector('[data-jfself="1"]').getAttribute('aria-pressed') === 'true' && document.getElementById('jfS1').classList.contains('self'));
    await cp('修復分流地圖 展開步驟、自己勾選');
    // C5 選一個圖檔壞掉的資料夾（第三批規格 v2 §5.4 C5）：分析結束時的結果是「有未處理的項目」（認不出樓層的資料夾不處理），
    // jfRender 把結果區和說明從第 4 步搬到第 2 步（同一個節點）。分析中 jfRender 就會先搬，所以要等分析真的結束再判斷。
    await must('結果區原本在第 4 步', () => ['jmFixOut', 'jmFixNote'].every(i => document.getElementById(i).parentNode.id === 'jfSlot4'));
    await pick('#jmFixDir', DIR.badpng);
    // 分析結束＝狀態回到 idle、資料夾按鈕可以再按、結果是 done_left；等不到就由下一行記成「操作沒有生效」
    const C5END = () => { const s = window.__jmFixState, d = document.getElementById('jmFixDir'), J = window.__jmFix;
      return !!s && s.phase === 'idle' && !!d && !d.disabled && !!J && J.result === 'done_left'; };
    await p.waitForFunction(C5END, null, { timeout: 15000 }).catch(() => {});
    await must('C5 分析結束', C5END);
    await must('C5 結果區、說明搬到第 2 步並顯示分析結果', () => {
      const o = document.getElementById('jmFixOut'), n = document.getElementById('jmFixNote');
      if (o.parentNode.id !== 'jfSlot2' || n.parentNode.id !== 'jfSlot2') return false;
      if (document.getElementById('jfT2').textContent !== '分析完成：有未處理的項目') return false;
      return o.textContent.includes('Triggers_uitest') && o.textContent.includes('認不出是哪一層') && n.textContent.trim() !== ''; });
    // 記下兩個元素的節點、位置、內容，離開再回來後逐項比對
    await p.evaluate(() => { const o = document.getElementById('jmFixOut'), n = document.getElementById('jmFixNote');
      window.__c5 = { o, n, oh: o.innerHTML, nt: n.textContent }; });
    await cp('修復分流地圖 結果區搬到第 2 步');
    await go('#f1-map', 900); await here(1, 'map');
    await must('C5 離開修復分流地圖', () => document.body.dataset.view === 'map' && document.getElementById('view-jmfix').hidden);
    await go('#f1-jmfix', 900); await here(1, 'jmfix');
    await must('C5 回來後兩個元素還是同一個節點、都在第 2 步', () => { const c = window.__c5, o = document.getElementById('jmFixOut'), n = document.getElementById('jmFixNote');
      return !!c && o === c.o && n === c.n && o.parentNode.id === 'jfSlot2' && n.parentNode.id === 'jfSlot2'; });
    await must('C5 回來後兩個元素的內容和離開前相同', () => { const c = window.__c5, o = document.getElementById('jmFixOut'), n = document.getElementById('jmFixNote');
      return !!c && o.innerHTML === c.oh && n.textContent === c.nt; });
    await cp('修復分流地圖 離開再回來');
    // 同一頁改變視窗寬度再改回來（規格 v2 §5.4 B13）：電腦版和手機版的版面會搬動節點
    const other = w === 1280 ? { width: 390, height: 844 } : { width: 1280, height: 900 };
    await p.setViewportSize(other); await wait(900); await go('#f1-map', 900); await here(1, 'map'); await cp(`改成 ${other.width} 寬`);
    await p.setViewportSize({ width: w, height: h }); await wait(900); await go('#f1-equip', 1000); await here(1, 'equip'); await cp(`改回 ${w} 寬`);
    if (MODE === 'cand') {
      const mx = await p.evaluate(() => window.__uiMax);
      const over = M.filter(m => !m.multi && (mx[m.key] || 0) > 1).map(m => m.key + '=' + mx[m.key]);
      const seen = M.filter(m => mx[m.key]).length;
      console.log(w, 'MutationObserver：唯一 key 超過 1 的', over.length, over, '；出現過的 key', seen, '／', M.length);
      bad += over.length; if (seen !== M.length) bad++;
    }
    console.log(w, '頁面錯誤', errs.length, errs.slice(0, 2)); bad += errs.length; await ctx.close();
  }
  await b.close(); srv.close(); fs.rmSync(TMP, { recursive: true, force: true });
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
  if (cps !== EXPECT_CPS) { console.log('檢查點不是 ' + EXPECT_CPS + ' 個'); process.exit(1); }
  if (bad) { console.log('UI KEYS FAILED ' + bad); process.exit(1); }
  console.log('UI KEYS ALL PASSED'); process.exit(0);
})().catch(e => { console.error(e); process.exit(2); });
