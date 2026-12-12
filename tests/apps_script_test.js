// Node test for the Apps Script server code with a fake spreadsheet (no Google services needed).
// Usage: node tests/apps_script_test.js   (prints ALL PASSED, exits 1 on failure)
const fs = require('fs'), vm = require('vm'), path = require('path');
const ROOT = path.dirname(__dirname);
let fails = 0; const check = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };

function fakeSheet(rows) {
  const g = { rows };
  const range = (r, c, nr = 1, nc = 1) => ({
    getValue: () => (g.rows[r - 1] || [])[c - 1] ?? '',
    getValues: () => Array.from({ length: nr }, (_, i) => Array.from({ length: nc }, (_, j) => (g.rows[r - 1 + i] || [])[c - 1 + j] ?? '')),
    setValue: v => { while (g.rows.length < r) g.rows.push([]); g.rows[r - 1][c - 1] = v; return range(r, c); },
  });
  return { g, getRange: range, getLastColumn: () => g.rows[0].length, getLastRow: () => g.rows.length,
    getDataRange: () => ({ getDisplayValues: () => g.rows.map(r => g.rows[0].map((_, j) => typeof r[j] === 'number' ? r[j].toLocaleString('en-US') : String(r[j] ?? ''))),
      getValues: () => g.rows.map(r => g.rows[0].map((_, j) => r[j] ?? '')) }) };
}
const HDR = ['時間戳記', '樓層', '名稱', '回報種類', '怪物・等級', '怪物・座標 x, z', '截圖', '回報編號', '截圖預覽', '內容摘要', '狀態', '審核備註', '處理結果'];
const rows = () => [HDR,
  ['2026/11/01 0:20', '1', 'Young Spider', '怪物', '3', '', 'https://drive.google.com/open?id=AAA', 'R0001', '', '', '核准', '', '已上線 x'],
  ['2026/11/01 1:00', '1', 'Albal', '怪物', '8', '2513, 3722', 'https://drive.google.com/open?id=BBB, https://drive.google.com/open?id=CCC', 'R0002', '', '', '待審核', '', ''],
  ['2026/11/01 1:05', '2', 'Hidden Well', '地點', '', '', 'https://drive.google.com/open?id=DDD', 'R0003', '', '', '待審核', '', '']];

// ---- review web app server ----
{
  const sh = fakeSheet(rows());
  const ctx = { console, Session: { getActiveUser: () => ({ getEmail: () => 'rev@example.test' }) },
    SpreadsheetApp: { openById: () => ({ getSheetByName: () => sh }), flush() {} },
    LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) } };
  vm.createContext(ctx);
  const src = fs.readFileSync(path.join(ROOT, 'google', 'review.gs'), 'utf8')
    .replace("const SHEET_URL = '';", "const SHEET_URL = 'https://docs.google.com/spreadsheets/d/TEST123/edit';");
  vm.runInContext(src + '\nthis.apiList=apiList;this.apiDecide=apiDecide;', ctx);
  const L = ctx.apiList();
  check(L.me === 'rev@example.test' && L.items.length === 3, 'apiList returns every report and the reviewer');
  const a = L.items.find(x => x.id === 'R0002');
  check(a.row === 3 && a.type === '怪物' && a.floor === '1' && a.shots.join() === 'BBB,CCC', 'apiList reads row, type, floor and screenshot ids');
  check(JSON.stringify(a.fields) === JSON.stringify([['怪物・等級', '8'], ['怪物・座標 x, z', '2513, 3722']]), 'apiList keeps only the answer fields');
  sh.g.rows[3][5] = 5051408;   // 試算表把「505,1408」轉成數字，顯示成 5,051,408
  const b = ctx.apiList().items.find(x => x.id === 'R0003');
  check(JSON.stringify(b.fields) === JSON.stringify([['怪物・座標 x, z', '5051408', 1]]), 'apiList sends a coordinate the sheet turned into a number as plain digits, marked for splitting');
  sh.g.rows[3][5] = '';
  const r = ctx.apiDecide(3, 'R0002', '核准', '清楚');
  check(r.ok && sh.g.rows[2][10] === '核准' && sh.g.rows[2][11] === '審核：rev｜清楚' && sh.g.rows[2][12] === '', 'apiDecide sets status and note only');
  const r2 = ctx.apiDecide(3, 'R0002', '退回', '');
  check(!r2.ok && sh.g.rows[2][10] === '核准', 'apiDecide does not overwrite a report someone already handled');
  let threw = false; try { ctx.apiDecide(4, 'R0099', '核准', ''); } catch (e) { threw = /位置變了/.test(e.message); }
  check(threw, 'apiDecide refuses when the row no longer holds that report');
  threw = false; try { ctx.apiDecide(4, 'R0003', '刪除', ''); } catch (e) { threw = true; }
  check(threw, 'apiDecide only accepts approve or reject');
}

// ---- review web app with the new per-type floor / name questions ----
{
  const H3 = ['時間戳記', '樓層', '名稱', '回報種類', '物品・樓層', '物品・名稱', '物品・來源', '技能・名稱', '截圖', '回報編號', '狀態', '審核備註', '處理結果'];
  const sh = fakeSheet([H3,
    ['2026/11/02 9:10', '', '', '物品', '', 'Health Potion I', 'Shop', 'https://drive.google.com/open?id=Q1', 'R0010', '待審核', '', ''],
    ['2026/11/02 9:20', '', '', '技能', '', '', '', 'https://drive.google.com/open?id=Q2', 'R0011', '待審核', '', '']]);
  sh.g.rows[2][7] = 'Combinaison Brutale';
  const ctx = { console, Session: { getActiveUser: () => ({ getEmail: () => 'rev@example.test' }) },
    SpreadsheetApp: { openById: () => ({ getSheetByName: () => sh }), flush() {} } };
  vm.createContext(ctx);
  vm.runInContext(fs.readFileSync(path.join(ROOT, 'google', 'review.gs'), 'utf8')
    .replace("const SHEET_URL = '';", "const SHEET_URL = 'https://docs.google.com/spreadsheets/d/T/edit';") + '\nthis.apiList=apiList;', ctx);
  const L = ctx.apiList().items;
  check(L[0].name === 'Health Potion I' && L[0].floor === '' && L[1].name === 'Combinaison Brutale' && JSON.stringify(L[0].fields) === JSON.stringify([['物品・來源', 'Shop']]),
    'review web app reads the per-type name / floor questions (and does not repeat them as fields)');
}
// ---- main script: processQueue ----
{
  const sh = fakeSheet(rows());
  sh.g.rows[2][10] = '核准';   // approved from the web app, result still empty
  sh.g.rows[3][10] = '退回';
  const published = [];
  const ctx = { console, PropertiesService: { getScriptProperties: () => ({ getProperty: () => 'X' }) },
    SpreadsheetApp: { openById: () => ({ getSheetByName: () => sh }) },
    Utilities: { formatDate: () => '2026-11-01' } };
  vm.createContext(ctx);
  const src = fs.readFileSync(path.join(ROOT, 'google', 'apps-script.gs'), 'utf8');
  vm.runInContext(src + '\nthis.processQueue=processQueue;publishRow_=function(s,r){__pub.push(r)};syncPending_=function(){__sync.n++};', Object.assign(ctx, { __pub: published, __sync: { n: 0 } }));
  ctx.processQueue();
  check(JSON.stringify(published) === '[3]', 'processQueue publishes approved rows whose result is empty (not R0001, already online)');
  check(sh.g.rows[3][12] === '已退回，不會上線 2026-11-01', 'processQueue marks rejected rows with the date');
  check(ctx.__sync.n === 1, 'processQueue refreshes the public pending list');
}

// ---- upgradeForm on a fake Google Form shaped like the live one (built by the old setup) ----
{
  const T = { TEXT: 'TEXT', PARAGRAPH_TEXT: 'PARAGRAPH_TEXT', LIST: 'LIST', MULTIPLE_CHOICE: 'MULTIPLE_CHOICE', PAGE_BREAK: 'PAGE_BREAK', FILE_UPLOAD: 'FILE_UPLOAD' };
  const list = [];
  const mk = (type, title) => {
    const it = { type, title, help: '', choices: [], goto: null };
    const self = {
      _it: it, getTitle: () => it.title, getType: () => it.type, getIndex: () => list.indexOf(self),
      setTitle: v => { it.title = v; return self; }, setHelpText: v => { it.help = v; return self; }, setRequired: () => self,
      setValidation: v => { it.val = v; return self; }, setChoiceValues: v => { it.choices = v.map(x => ({ getValue: () => x, getGotoPage: () => null })); return self; },
      setGoToPage: pg => { it.goto = pg; return self; }, getChoices: () => it.choices, setChoices: c => { it.choices = c; return self; },
      createChoice: (v, pg) => ({ getValue: () => v, getGotoPage: () => pg }),
      asListItem: () => self, asPageBreakItem: () => self, asMultipleChoiceItem: () => self, asTextItem: () => self,
      createResponse: v => ({ item: self, v }), getId: () => list.indexOf(self) + 1000, req: false,
    };
    self.setRequired = r => { it.req = r; return self; };
    list.push(self); return self;
  };
  const form = {
    getItems: ty => ty ? list.filter(i => i.getType() === ty) : list.slice(), setDescription: () => form,
    addTextItem: () => mk(T.TEXT, ''), addParagraphTextItem: () => mk(T.PARAGRAPH_TEXT, ''), addListItem: () => mk(T.LIST, ''),
    addMultipleChoiceItem: () => mk(T.MULTIPLE_CHOICE, ''), addPageBreakItem: () => mk(T.PAGE_BREAK, ''),
    moveItem: (from, to) => { const [x] = list.splice(from, 1); list.splice(to, 0, x); },
    deleteItem: x => { list.splice(list.indexOf(x), 1); },
    createResponse: () => { const rs = []; const o = { withItemResponse: r => { rs.push(r); return o; },
      toPrefilledUrl: () => 'https://docs.google.com/forms/d/e/X/viewform?usp=pp_url&' + rs.map(r => 'entry.' + r.item.getId() + '=' + r.v).join('&') }; return o; },
  };
  // the live form
  mk(T.TEXT, '樓層'); mk(T.TEXT, '名稱'); const type = mk(T.MULTIPLE_CHOICE, '回報種類');
  const pMon = mk(T.PAGE_BREAK, '怪物'); mk(T.TEXT, '怪物・等級'); mk(T.TEXT, '怪物・座標 x, z');
  const pItem = mk(T.PAGE_BREAK, '物品'); mk(T.LIST, '物品・怎麼拿到的'); mk(T.TEXT, '物品・座標 x, z');
  const pPlace = mk(T.PAGE_BREAK, '地點'); mk(T.LIST, '地點・種類'); mk(T.TEXT, '地點・座標 x, z'); mk(T.PARAGRAPH_TEXT, '地點・說明');
  const pShot = mk(T.PAGE_BREAK, '截圖'); mk(T.FILE_UPLOAD, '截圖');
  type.setChoices([type.createChoice('怪物', pMon), type.createChoice('物品', pItem), type.createChoice('地點', pPlace)]);
  pItem.setGoToPage(pShot); pPlace.setGoToPage(pShot);
  const mkVal = () => { const v = {}; const b = { requireWholeNumber: () => (v.kind = 'num', b), requireNumberBetween: () => (v.kind = 'between', b),
    requireTextMatchesPattern: re => (v.kind = 'pattern', v.re = re, b), setHelpText: h => (v.help = h, b), build: () => v }; return b; };
  const puts = [];
  const ctx = { console, Logger: { log: () => {} }, PropertiesService: { getScriptProperties: () => ({ getProperty: () => 'F' }) },
    FormApp: { ItemType: T, PageNavigationType: { SUBMIT: 'SUBMIT' }, openById: () => form, createTextValidation: mkVal },
    Utilities: { formatDate: () => '2026-11-02 10:00', base64Encode: x => Buffer.from(String(x)).toString('base64'), Charset: { UTF_8: 'UTF-8' } },
    UrlFetchApp: { fetch: (url, opt) => { if ((opt.method || '').toLowerCase() === 'put') { puts.push(JSON.parse(opt.payload)); return { getResponseCode: () => 200, getContentText: () => '{}' }; }
      return { getResponseCode: () => 404, getContentText: () => '' }; } } };
  vm.createContext(ctx);
  vm.runInContext(fs.readFileSync(path.join(ROOT, 'google', 'apps-script.gs'), 'utf8') + '\nthis.upgradeForm=upgradeForm;', ctx);
  ctx.upgradeForm();
  const n1 = list.length;
  ctx.upgradeForm();
  check(list.length === n1, 'upgradeForm can run twice without adding anything twice (' + n1 + ' items)');
  const titles = list.map(i => i.getTitle());
  const ix = s => titles.indexOf(s);
  check(ix('地點・座標 x, z') < ix('地點・在地下嗎') && ix('地點・NPC 類別') < ix('地點・說明') && ix('地點・說明') < ix('配方'),
    'place page: the three new questions sit after the coordinates');
  check(ix('配方') < ix('任務追蹤') && ix('任務追蹤') < ix('技能') && ix('技能') < ix('截圖') && titles[titles.length - 1] === '截圖' && list[list.length - 1].getType() === T.FILE_UPLOAD,
    'new pages are placed before the screenshot page; the upload question stays last');
  check(list.find(i => i.getTitle() === '地點・種類')._it.choices.map(c => c.getValue()).includes('傳送點'), 'place kinds include 傳送點');
  check(JSON.stringify(titles.slice(0, 2)) === JSON.stringify(['回報者・遊戲內暱稱', '回報種類']) && !titles.includes('樓層') && !titles.includes('名稱'),
    'page 1 asks only the nickname and the report type (old 樓層 / 名稱 removed)');
  const after = (pg, n) => titles.slice(ix(pg) + 1, ix(pg) + 1 + n).join('|');
  const q = t => list.find(i => i.getTitle() === t)._it;
  check(after('怪物', 2) === '怪物・樓層|怪物・名稱' && after('物品', 2) === '物品・樓層|物品・名稱' && after('地點', 2) === '地點・樓層|地點・名稱'
    && after('配方', 2) === '配方・樓層|配方・物品名稱' && after('任務追蹤', 2) === '任務・樓層|任務・標題' && after('技能', 1) === '技能・名稱'
    && after('建議', 1) === '建議・標題' && after('探索地圖', 1) === '探索地圖・說明' && !titles.includes('探索地圖・貢獻者名稱'),
    'each type page starts with its own floor / name questions (skills, suggestions, explored map: no floor; explored map has no separate contributor name — the page-1 nickname is used)');
  // coordinate questions: same titles, a pattern that takes only X and Z
  const coordQ = ['怪物・座標 x, z', '物品・座標 x, z', '地點・座標 x, z', '任務・座標 x, z'].map(q);
  check(coordQ.every(c => c.val && c.val.kind === 'pattern' && /505, 1408/.test(c.val.help)),
    'upgradeForm adds the X, Z format check to all 4 coordinate questions, titles unchanged (' + coordQ.map(c => c.val && c.val.kind).join(',') + ')');
  const re = new RegExp(coordQ[0].val.re);
  const good = { '505, 1408': [505, 1408], '505,1408': [505, 1408], '-160, 725': [-160, 725], '505，1408': [505, 1408], '505、1408': [505, 1408],
    '505 1408': [505, 1408], ' 505 ,  -1408 ': [505, -1408], '-576 -288': [-576, -288] };
  const bad = ['5051408', '505, 64, 1408', '505 64 1408', '已經有', '505', 'X 505 Z 1408', '505.5, 1408', '505, ', ', 1408', '505--1408', ''];
  // the site (src/index.html normRep) and the review page (coords) both read the first two numbers like this
  const siteRe = /(-?\d+)[^\d-]+(-?\d+)/;
  check(Object.keys(good).every(s => re.test(s) && (m => m && +m[1] === good[s][0] && +m[2] === good[s][1])(s.match(siteRe))),
    'accepted coordinates pass the check and are read as the right X and Z by the site and the review page');
  check(bad.every(s => !re.test(s)), 'rejected: digits run together (5051408), a third number (Y), text, one number, decimals (' + bad.filter(s => re.test(s)).join(' | ') + ')');
  check(q('怪物・樓層').req && !q('物品・樓層').req && q('任務・樓層').req, 'floor is required except for items (shared items leave it empty)');
  const cfg = puts.length ? Buffer.from(puts[puts.length - 1].content, 'base64').toString() : '';
  const pre = (cfg.match(/"prefill": "([^"]+)"/) || [])[1] || '';
  check(/window\.SAO_FORM = /.test(cfg) && (pre.match(/=\{floor\}/g) || []).length === 4 && !pre.includes('entry.' + list.find(i => i.getTitle() === '物品・樓層').getId() + '='),
    'upgradeForm writes formcfg.js with a prefill URL for the 4 required floor questions (not the optional item floor): ' + pre);
  // walk the form: choose a type, fill its page, the next page must be 截圖
  const pages = list.filter(i => i.getType() === T.PAGE_BREAK);
  const nextAfter = pg => { const k = pages.indexOf(pg); const nx = pages[k + 1]; const g = nx ? (nx._it.goto || nx) : null; return g === 'SUBMIT' ? '送出' : g.getTitle(); };
  const route = type._it.choices.map(c => [c.getValue(), c.getGotoPage().getTitle(), nextAfter(c.getGotoPage())]);
  check(route.length === 8 && route.every(([v, pg, nx]) => v === pg && nx === (v === '建議' || v === '探索地圖' ? '送出' : '截圖')),
    'every report type opens its own page, then 截圖 (建議 and 探索地圖 go straight to 送出): ' + route.map(r => r.join('→')).join('，'));
  // a form that already got the first three new pages (upgradeForm of 2026-11-02) only gets 探索地圖 added
  const k = list.findIndex(i => i.getTitle() === '探索地圖');
  list.splice(k, 6);   // 探索地圖 and 建議: page breaks and their questions (2 + 4 items)
  type.setChoices(type._it.choices.filter(c => !['探索地圖', '建議'].includes(c.getValue())));
  list.find(i => i.getTitle() === '截圖')._it.goto = null;
  ctx.upgradeForm();
  const t2 = list.map(i => i.getTitle());
  check(t2.indexOf('技能・備註') < t2.indexOf('探索地圖') && t2.indexOf('探索地圖') < t2.indexOf('建議') && t2.indexOf('建議') < t2.indexOf('截圖')
    && list.length === n1 && type._it.choices.length === 8 && list.find(i => i.getTitle() === '截圖')._it.goto === 'SUBMIT'
    && list.find(i => i.getTitle() === '建議' && i.getType() === T.PAGE_BREAK)._it.goto === 'SUBMIT',
    'running the new upgradeForm on an already upgraded form adds only the missing pages (探索地圖, 建議) before 截圖; 建議 submits directly');
}
// ---- pending.js: only id, type, floor, date and status are published; written only when something changed ----
{
  const sh = fakeSheet([HDR.concat(['回報者・遊戲內暱稱']),
    ['2026/11/01 0:20', '1', 'Young Spider', '怪物', '3', '', 'x', 'R0001', '', '', '核准', '', '已上線 x', ''],
    ['2026/11/01 1:00', '1', 'Albal', '怪物', '8', '', 'x', 'R0002', '', '', '待審核', '', '', 'Kirito_TW'],
    ['2026/11/2 9:05', '2', 'Hidden Well', '地點', '', '', 'x', 'R0003', '', '', '核准', '審核：someone@example.test｜ok', '處理中…', ''],
    ['2026/10/01 1:00', '1', 'Old', '物品', '', '', 'x', 'R0004', '', '', '退回', '', '已退回，不會上線 2026-10-01', ''],
    ['2026/10/30 1:00', '1', 'Bad shot', '物品', '', '', 'x', 'R0005', '', '', '退回', '審核：a@example.test｜看不清楚', '已退回，不會上線 2026-10-31', ''],
    ['2026/11/01 2:00', '1', 'My map', '探索地圖', '', '', '', 'R0006', '', '', '核准', '', '已送去合併 2026-11-01', ''],
    ['2026/11/01 3:00', '1', 'Iron Sword', '配方', '', '', 'x', 'R0007', '', '', '核准', '', '錯誤：GitHub 金鑰無效', ''],
    ['2026/11/01 4:00', '1', 'Mark my position', '建議', '', '', '', 'R0008', '', '', '', '', '', '']]);
  const props = {}, puts = [];
  const resp = (code, obj) => ({ getResponseCode: () => code, getContentText: () => JSON.stringify(obj || {}) });
  const ctx = { console, Logger: { log: () => {} },
    PropertiesService: { getScriptProperties: () => ({ getProperty: k => k === 'GITHUB_TOKEN' ? 'tok' : k === 'SHEET_ID' ? 'S' : props[k] ?? null,
      setProperty: (k, v) => { props[k] = v; }, deleteProperty: k => { delete props[k]; } }) },
    SpreadsheetApp: { openById: () => ({ getSheetByName: () => sh }) },
    Utilities: { formatDate: () => '2026-11-02 10:00', base64Encode: x => Buffer.from(String(x)).toString('base64'), sleep() {},
      computeDigest: (a, x) => [...require('crypto').createHash('md5').update(String(x)).digest()], DigestAlgorithm: { MD5: 'MD5' }, Charset: { UTF_8: 'UTF-8' } },
    UrlFetchApp: { fetch: (url, opt) => { if ((opt.method || 'get').toLowerCase() === 'put') { puts.push(JSON.parse(opt.payload)); return resp(200, { commit: { sha: 'abc' } }); } return resp(404); } } };
  vm.createContext(ctx);
  vm.runInContext(fs.readFileSync(path.join(ROOT, 'google', 'apps-script.gs'), 'utf8') + '\nthis.pendingList_=pendingList_;this.syncPending_=syncPending_;this.syncPending=syncPending;', ctx);
  const L = ctx.pendingList_(sh, new Date('2026-11-02T12:00:00+08:00'));
  check(L.map(x => x.id + ':' + x.status).join(',') === 'R0002:pending,R0003:approved,R0005:rejected,R0007:error,R0008:pending',
    'pending list: waiting, approved-not-online, recently rejected and failed reports; online, merged and old rejections are left out');
  check(JSON.stringify(L[0]) === JSON.stringify({ id: 'R0002', type: 'monster', floor: 1, date: '2026-11-01 01:00', status: 'pending' }) && L[1].date === '2026-11-02 09:05' && L[2].rdate === '2026-10-31',
    'each entry has only id, type, floor, submit time and status (plus the rejection date)');
  const txt = JSON.stringify(L);
  check(!/Albal|Kirito|someone|example\.test|看不清楚|Bad shot/.test(txt), 'no names, nicknames, review notes or reviewer accounts are published');
  ctx.syncPending_();
  const body = puts.length === 1 ? Buffer.from(puts[0].content, 'base64').toString() : '';
  const m = body.match(/window\.SAO_PENDING = ([\s\S]*);\n$/);
  check(puts.length === 1 && puts[0].message === '處理中的回報：' + JSON.parse(m[1]).list.length + ' 則' && JSON.parse(m[1]).updated === '2026-11-02 10:00',
    'syncPending_ writes pending.js as window.SAO_PENDING = {updated, list}');
  ctx.syncPending_();
  check(puts.length === 1, 'syncPending_ does not commit again when nothing changed');
  sh.g.rows[2][10] = '退回'; sh.g.rows[2][12] = '已退回，不會上線 2026-11-02';
  ctx.syncPending_();
  check(puts.length === 2 && /"R0002"[\s\S]*?"rejected"/.test(Buffer.from(puts[1].content, 'base64').toString()), 'a status change is written again');
  ctx.syncPending();
  check(puts.length === 3, 'syncPending (manual) always rewrites the file');
}
// ---- publishRow_ with the new per-type floor / name questions (and the old page-1 ones); explored maps are auto-approved ----
{
  const H2 = ['時間戳記', '樓層', '名稱', '回報者・遊戲內暱稱', '回報種類', '怪物・樓層', '怪物・名稱', '怪物・等級', '物品・樓層', '物品・名稱', '物品・怎麼拿到的',
    '技能・名稱', '技能・職業', '探索地圖・說明', ' 探索地圖・壓縮檔 ', '截圖', '回報編號', '截圖預覽', '內容摘要', '狀態', '審核備註', '處理結果'];   // the upload question was added by hand with stray spaces (R0002)
  const row = o => H2.map(h => o[h] ?? '');
  const sh = fakeSheet([H2,
    row({ '時間戳記': '2026/11/01 0:20', '樓層': '1', '名稱': 'Young Spider', '回報種類': '怪物', '怪物・等級': '3', '截圖': 'https://drive.google.com/open?id=A1', '回報編號': 'R0001', '狀態': '核准' }),
    row({ '時間戳記': '2026/11/02 9:00', '回報種類': '怪物', '怪物・樓層': '2', '怪物・名稱': 'Kobold', '怪物・等級': '7', '截圖': 'https://drive.google.com/open?id=A2', '回報編號': 'R0002', '狀態': '核准' }),
    row({ '時間戳記': '2026/11/02 9:10', '回報種類': '物品', '物品・名稱': 'Health Potion I', '物品・怎麼拿到的': '商店購買', '截圖': 'https://drive.google.com/open?id=A3', '回報編號': 'R0003', '狀態': '核准' }),
    row({ '時間戳記': '2026/11/02 9:20', '回報種類': '技能', '技能・名稱': 'Combinaison Brutale', '技能・職業': 'Guerrier', '截圖': 'https://drive.google.com/open?id=A4', '回報編號': 'R0004', '狀態': '核准' }),
    row({ '時間戳記': '2026/11/02 9:30', '回報種類': '怪物', '怪物・名稱': 'No Floor', '截圖': 'https://drive.google.com/open?id=A5', '回報編號': 'R0005', '狀態': '核准' }),
    row({ '時間戳記': '2026/11/02 9:40', '回報者・遊戲內暱稱': 'Kirito_TW', '回報種類': '探索地圖', ' 探索地圖・壓縮檔 ': 'https://drive.google.com/open?id=Z1', '回報編號': '' })]);
  const entries = [], jm = [];
  const ctx = { console, Logger: { log: () => {} }, PropertiesService: { getScriptProperties: () => ({ getProperty: () => 'X' }) },
    SpreadsheetApp: { openById: () => ({ getSheetByName: () => sh, getEditors: () => [{ getEmail: () => 'fake.reviewer@example.test' }], getOwner: () => ({ getEmail: () => 'fake.owner@example.test' }) }) },
    Session: { getEffectiveUser: () => ({ getEmail: () => 'fake.owner@example.test' }) },
    LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) },
    Utilities: { formatDate: () => '2026-11-02', base64Encode: () => '' } };
  vm.createContext(ctx);
  vm.runInContext(fs.readFileSync(path.join(ROOT, 'google', 'apps-script.gs'), 'utf8') + `
    this.publishRow_=publishRow_;this.onReportSubmit=onReportSubmit;
    imageBlob_=function(){return{ext:'jpg',blob:{getBytes:function(){return[]}}}};putFile_=function(){};syncPending_=function(){};decorateRow_=function(){};
    upsertReport_=function(e){__e.push(e);return'abcdef0123'};publishJmap_=function(id,f){__jm.push([id,f])};
    readReports_=function(){return{sha:'s',text:'window.SAO_REPORTS = [];\\n'}};`, Object.assign(ctx, { __e: entries, __jm: jm }));
  const col = n => H2.indexOf(n);
  [2, 3, 4, 5, 6].forEach(r => ctx.publishRow_(sh, r));
  const E = id => entries.find(e => e.id === id);
  check(E('R0001') && E('R0001').floor === 1 && E('R0001').name === 'Young Spider', 'old reports still read the page-1 樓層 / 名稱');
  check(E('R0002') && E('R0002').floor === 2 && E('R0002').name === 'Kobold' && E('R0002').raw['怪物・等級'] === '7' && !('怪物・名稱' in E('R0002').raw) && !('怪物・樓層' in E('R0002').raw),
    'new reports read the type page floor / name (and do not repeat them in raw)');
  check(E('R0003') && E('R0003').floor === null && E('R0003').name === 'Health Potion I', 'an item without a floor goes online as shared by all floors (floor null)');
  check(E('R0004') && E('R0004').floor === null && E('R0004').name === 'Combinaison Brutale', 'skills have no floor');
  check(!E('R0005') && /樓層或名稱沒填好/.test(sh.g.rows[5][col('處理結果')]), 'a monster without a floor is refused with a clear message');
  ctx.onReportSubmit({ range: { getSheet: () => sh, getRow: () => 7 } });
  const r7 = sh.g.rows[6];
  check(r7[col('回報編號')] === 'R0006' && r7[col('狀態')] === '核准' && /自動核准/.test(r7[col('審核備註')]) && jm.length === 1 && jm[0][1] === 'Z1'
    && E('R0006') && E('R0006').floor === 1 && E('R0006').name === '探索地圖' && E('R0006').img === null && /^已送去合併/.test(r7[col('處理結果')]),
    'an explored-map report is approved on submit and sent to merge without a screenshot (floor 1), even with spaces around the upload question title');
  check(!Object.keys(E('R0006').raw).some(k => /壓縮檔/.test(k)), 'the zip link is not published in raw');
}
// ---- publishJmap_: zip to a GitHub release (created once), size limit; processQueue does not redo it ----
{
  const calls = [];
  let release = null;
  const resp = (code, obj) => ({ getResponseCode: () => code, getContentText: () => JSON.stringify(obj || {}) });
  const ctx = { console, Logger: { log: () => {} }, PropertiesService: { getScriptProperties: () => ({ getProperty: k => k === 'GITHUB_TOKEN' ? 'tok' : 'X' }) },
    // getBytes throws: a zip of tens of MB as a JavaScript array ran out of memory (2026-11-07 R0007), size comes from getSize
    DriveApp: { getFileById: id => ({ getSize: () => id === 'BIG' ? 46 * 1048576 : 1000, getBlob: () => ({ isBlob: true, getBytes: () => { throw new Error('getBytes called'); } }) }) },
    UrlFetchApp: { fetch: (url, opt) => {
      const m = (opt.method || 'get').toLowerCase();
      calls.push(m + ' ' + url.replace('https://api.github.com/repos/Cheng-1001/ArgoStrategyGuide', '') + (m === 'patch' ? ' ' + opt.payload : ''));
      if (url.includes('/releases?per_page')) return resp(200, release ? [release] : []);
      if (url.endsWith('/releases') && m === 'post') { release = { id: 9, tag_name: 'jmap-R0009', draft: JSON.parse(opt.payload).draft, upload_url: 'https://uploads.github.com/repos/x/y/releases/9/assets{?name,label}', assets: [] }; return resp(201, release); }
      if (url.includes('uploads.github.com')) { if (!(opt.payload && opt.payload.isBlob)) return resp(500, { m: 'payload is not the Drive blob' }); if (release.draft !== true) return resp(500, { m: 'published before the upload' }); release.assets.push({}); return resp(201, {}); }
      if (url.endsWith('/releases/9') && m === 'patch') { release.draft = false; return resp(200, release); }
      return resp(500);
    } } };
  vm.createContext(ctx);
  vm.runInContext(fs.readFileSync(path.join(ROOT, 'google', 'apps-script.gs'), 'utf8') + '\nthis.publishJmap_=publishJmap_;this.done_=done_;', ctx);
  ctx.publishJmap_('R0009', 'ZIP');
  check(calls.join(' | ') === 'get /releases?per_page=100 | post /releases | post https://uploads.github.com/repos/x/y/releases/9/assets?name=R0009.zip | patch /releases/9 {"draft":false}',
    'publishJmap_ creates a draft release, uploads R0009.zip, then publishes it (GitHub Actions starts only after the upload): ' + calls.join(' | '));
  calls.length = 0; ctx.publishJmap_('R0009', 'ZIP');
  check(calls.length === 1, 'a retry does not upload the zip twice');
  // a retry after a failure between upload and publish: the draft already has the zip -> only publish
  release.draft = true; calls.length = 0; ctx.publishJmap_('R0009', 'ZIP');
  check(calls.join(' | ') === 'get /releases?per_page=100 | patch /releases/9 {"draft":false}', 'a draft that already has the zip is just published');
  let err = ''; try { ctx.publishJmap_('R0010', 'BIG'); } catch (e) { err = e.message; }
  check(/超過 45 MB/.test(err), 'zips over 45 MB are refused with a clear message');
  check(ctx.done_('已送去合併 2026-11-02 10:00') && ctx.done_('已上線 x') && !ctx.done_('錯誤：x') && !ctx.done_(''), 'done_: sent-to-merge counts as done, errors do not');
}

// ---- 個資：程式寫入 GitHub 的提交用代用身分，公開的審核備註不含審核員帳號（站長 2026-12-10；PD_STOPGAP_v2 M01／M03）----
// 帳號全部是假的（example.test／example.org），不用真的帳號。
{
  // 提交身分也用假的（GPT 審查 2026-12-12）：測試時把程式的 COMMIT_ID 換成假身分，確認寫入都用它；正式值只檢查格式（GitHub noreply）
  const COMMIT_RE = /^const COMMIT_ID = \{ name: '[^']+', email: '[^']+' \};$/m;
  const COMMIT = JSON.stringify({ name: 'Test Bot', email: 'test.bot@example.test' });
  const SRC_FAKE_ID = fs.readFileSync(path.join(ROOT, 'google', 'apps-script.gs'), 'utf8').replace(COMMIT_RE, "const COMMIT_ID = { name: 'Test Bot', email: 'test.bot@example.test' };");
  check(COMMIT_RE.test(fs.readFileSync(path.join(ROOT, 'google', 'apps-script.gs'), 'utf8')) && /^const COMMIT_ID = \{ name: '[^']+', email: '\d+\+[^@']+@users\.noreply\.github\.com' \};$/m.test(fs.readFileSync(path.join(ROOT, 'google', 'apps-script.gs'), 'utf8')),
    'PD: the real commit identity in apps-script.gs is a GitHub noreply address (test replaces it with a fake one)');
  const EDITORS = ['alice.rev@example.test', 'bob_r@example.org', 'chen@example.test'], OWNER = 'Owner.X@example.test';
  const BANNED = ['alice.rev', 'bob_r', 'owner.x', '@example.test', '@example.org'];
  const HP = ['時間戳記', '回報種類', '怪物・樓層', '怪物・名稱', '怪物・等級', '截圖', '回報編號', '截圖預覽', '內容摘要', '狀態', '審核備註', '處理結果'];
  const SITE_IDEA = /^審核[:：][^｜|]*[｜|]?/, OLDNAME_RE = /舊名[:：]\s*([^｜|\n,，;；]+)/;   // src/index.html 的寫法
  const reportsText = list => 'window.SAO_REPORTS = ' + JSON.stringify(list, null, 1) + ';\n';
  // 假的 GitHub（記住 reports.js 的內容，記下每次 PUT）＋假的試算表（一列怪物回報）
  function harness(opt) {
    opt = opt || {};
    const gh = { files: { 'reports.js': reportsText(opt.existing || []) }, puts: [] };
    const resp = (code, obj) => ({ getResponseCode: () => code, getContentText: () => JSON.stringify(obj) });
    const row = HP.map(h => ({ '時間戳記': '2026/12/11 9:00', '回報種類': '怪物', '怪物・樓層': '1', '怪物・名稱': 'Test Wolf', '怪物・等級': opt.level || '5',
      '截圖': 'https://drive.google.com/open?id=S1', '回報編號': 'R0900', '狀態': '核准', '審核備註': opt.note || '' })[h] ?? '');
    const sh = fakeSheet([HP, row]);
    const user = e => (typeof e === 'function' ? { getEmail: e } : { getEmail: () => e });
    const editors = (opt.editors || EDITORS).map(user);
    const owner = opt.owner === null ? null : user(opt.owner || OWNER);
    let listCalls = 0;
    const mkTrig = sp => ({ getHandlerFunction: () => sp.n, getEventType: () => { if (opt.failGetter && sp.made) throw new Error('getter error'); return sp.ev; },
      getTriggerSource: () => sp.src, getTriggerSourceId: () => sp.id });
    const triggers = (opt.preTriggers || []).map(mkTrig);
    const ctx = { console, Logger: { log: () => {} },
      PropertiesService: { getScriptProperties: () => ({ getProperty: k => (k === 'GITHUB_TOKEN' ? 't' : k === 'REVIEWER_IDS_EXTRA' ? (opt.extra || null) : 'X') }) },
      SpreadsheetApp: { openById: () => ({ getSheetByName: () => sh, getEditors: () => editors, getOwner: () => owner }) },
      Session: { getEffectiveUser: () => user('effective' in opt ? opt.effective : OWNER) },
      ScriptApp: {
        EventType: { ON_FORM_SUBMIT: 'ON_FORM_SUBMIT', ON_EDIT: 'ON_EDIT', CLOCK: 'CLOCK' }, TriggerSource: { SPREADSHEETS: 'SPREADSHEETS', CLOCK: 'CLOCK' },
        getProjectTriggers: () => { listCalls++; if (opt.failList && listCalls >= opt.failList) throw new Error('service error'); return triggers.slice(); },
        deleteTrigger: t => { if (opt.failDelete && opt.failDelete === t.getHandlerFunction()) throw new Error('denied'); triggers.splice(triggers.indexOf(t), 1); },
        newTrigger: n => {
          const spec = { n, ev: null, src: null, id: null };
          const b = { forSpreadsheet: x => { spec.src = 'SPREADSHEETS'; spec.id = opt.wrongSheet && n === opt.wrongSheet ? 'OTHER' : 'X'; return b; },
            onFormSubmit: () => { spec.ev = 'ON_FORM_SUBMIT'; return b; }, onEdit: () => { spec.ev = 'ON_EDIT'; return b; },
            timeBased: () => { spec.src = 'CLOCK'; spec.ev = 'CLOCK'; return b; }, everyMinutes: () => b,
            create: () => { if (opt.failCreate === n) throw new Error('quota'); spec.made = true; const t = mkTrig(spec); triggers.push(t); return t; } };
          return b;
        } },
      LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) },
      Utilities: { formatDate: () => '2026-12-11', sleep: () => {}, Charset: { UTF_8: 'UTF-8' },
        base64Encode: (x) => Buffer.from(typeof x === 'string' ? x : '', 'utf8').toString('base64'),
        base64Decode: x => Array.from(Buffer.from(x, 'base64')),
        newBlob: bytes => ({ getDataAsString: () => Buffer.from(bytes).toString('utf8') }) },
      UrlFetchApp: { fetch: (url, o) => {
        const f = decodeURI(url.split('/contents/')[1] || '').split('?')[0], m = (o.method || 'get').toLowerCase();
        if (/\/commits\/main$/.test(url)) return resp(200, { sha: 'feedface00' });
        if (m === 'get') return gh.files[f] != null ? resp(200, { sha: 'sha-' + f, content: Buffer.from(gh.files[f], 'utf8').toString('base64') }) : resp(404, {});
        const body = JSON.parse(o.payload); gh.puts.push({ f, body });
        gh.files[f] = Buffer.from(body.content, 'base64').toString('utf8');
        if (opt.onPut) opt.onPut(f, gh);
        return resp(201, { commit: { sha: 'c0ffee1234' } });
      } } };
    vm.createContext(ctx);
    vm.runInContext(SRC_FAKE_ID + `
      this.publishRow_=publishRow_;this.putFile_=putFile_;this.upsertReport_=upsertReport_;this.publicReview_=publicReview_;this.resumeTriggers=resumeTriggers;this.buildReports_=buildReports_;
      imageBlob_=function(){return{ext:'jpg',blob:{getBytes:function(){return[]}}}};syncPending_=function(){};decorateRow_=function(){};`, ctx);
    const run = () => ctx.publishRow_(sh, 2);
    const result = () => sh.g.rows[1][HP.indexOf('處理結果')], note = () => sh.g.rows[1][HP.indexOf('審核備註')];
    const reportPut = () => gh.puts.filter(p => p.f === 'reports.js').pop();
    const published = () => { const p = reportPut(); return p ? JSON.parse(Buffer.from(p.body.content, 'base64').toString('utf8').replace(/^window\.SAO_REPORTS = /, '').replace(/;\s*$/, '')) : null; };
    return { ctx, gh, run, result, note, reportPut, published, triggers, names: () => triggers.map(t => t.getHandlerFunction()).sort().join() };
  }
  const clean = text => !BANNED.some(x => text.toLowerCase().includes(x));

  // (1) 提交身分：截圖和 reports.js 都用代用信箱
  {
    const h = harness({ note: '審核：alice.rev' }); h.run();
    check(h.gh.puts.length === 2 && h.gh.puts.every(p => JSON.stringify(p.body.author) === COMMIT && JSON.stringify(p.body.committer) === COMMIT),
      'PD: the screenshot and reports.js commits use the COMMIT_ID identity (a fake one in this test), never the account email');
  }
  // (2) 從 publishRow_ 到最後寫入 reports.js 的內容（整合）
  const pub = (note, want, label) => {
    const h = harness({ note }); h.run();
    const e = (h.published() || []).find(x => x.id === 'R0900');
    const put = h.reportPut(), text = put ? Buffer.from(put.body.content, 'base64').toString('utf8') : '';
    check(e && e.review === want && /^已上線/.test(h.result()) && h.note() === note && clean(text),
      'PD publish: ' + label + ' → ' + JSON.stringify(want) + ' (sheet note unchanged, final PUT has no reviewer account)');
    return e;
  };
  pub('審核：alice.rev', '審核：審核員', 'standard reviewer prefix');
  pub('審核:alice.rev|清楚', '審核：審核員|清楚', 'half-width colon and separator');
  pub('審核： ALICE.REV ｜等級對', '審核：審核員｜等級對', 'account in another case and with spaces');
  pub('審核：alice.rev@example.test｜ok', '審核：審核員｜ok', 'full email as the prefix');
  pub('審核：?｜沒登入', '審核：審核員｜沒登入', 'review page without a signed-in account (?)');
  const old = pub('審核：bob_r｜舊名：Old Wolf', '審核：審核員｜舊名：Old Wolf', 'old-name note');
  check(old && (OLDNAME_RE.exec(old.review) || [])[1] === 'Old Wolf', 'PD: the site still reads 舊名 from the published note');
  const idea = pub('審核：alice.rev｜謝謝建議，已加入', '審核：審核員｜謝謝建議，已加入', 'idea reply');
  check(idea && idea.review.replace(SITE_IDEA, '') === '謝謝建議，已加入', 'PD: the site idea reply strips the prefix and keeps the reply');
  pub('審核：已確認座標正確', '審核：已確認座標正確', 'hand-written note is not altered');
  pub('審核：舊名：Old Wolf', '審核：舊名：Old Wolf', 'hand-written old-name note is not altered');
  pub('審核：已確認｜玩家 IICHENGII 提供', '審核：已確認｜玩家 IICHENGII 提供', 'a name that only contains an account as part of a word is not blocked');
  {
    const h = harness({ note: '' }); h.run();
    const e = (h.published() || []).find(x => x.id === 'R0900');
    check(e && !('review' in e) && /^已上線/.test(h.result()), 'PD publish: no note → no review field');
  }
  // 自動核准（探索地圖）的備註原樣
  check(harness().ctx.publicReview_('自動核准：探索地圖由程式比對網站地圖檢查') === '自動核准：探索地圖由程式比對網站地圖檢查', 'PD: the auto-approve note is unchanged');
  // (3) 擋下：帳號或信箱出現在其他位置 → 這一列顯示錯誤、reports.js 不寫入、試算表備註不變
  const blocked = (note, label) => {
    const h = harness({ note }); h.run();
    check(h.gh.puts.length === 0 && /^錯誤：審核備註/.test(h.result()) && h.note() === note, 'PD blocked before any GitHub write (no screenshot either): ' + label);
  };
  blocked('審核：alice.rev｜請找 alice.rev 確認', 'reviewer account repeated in the trailing note');
  blocked('審核：已確認｜owner.x@example.test', 'reviewer email in the trailing note');
  blocked('審核：已確認｜聯絡 someone@else.example', 'any other email in the note');
  blocked('已確認 by bob_r', 'reviewer account outside the standard prefix');
  blocked('審核：bob_r 和 alice.rev', 'ambiguous prefix with two accounts');
  // (4) reports.js 裡舊的回報：還留著帳號前綴的整理掉；帳號在別的地方就整份不寫入
  {
    const h = harness({ note: '審核：alice.rev', existing: [{ id: 'R0001', type: 'monster', review: '審核：bob_r｜舊名：A' }, { id: 'R0002', type: 'jmap', review: '自動核准：探索地圖由程式比對網站地圖檢查' }] });
    h.run();
    const L = h.published() || [];
    check(L.length === 3 && L[0].review === '審核：審核員｜舊名：A' && L[1].review === '自動核准：探索地圖由程式比對網站地圖檢查' && clean(h.gh.files['reports.js']),
      'PD: existing reports.js entries with a reviewer prefix are cleaned in the same write');
  }
  {
    const h = harness({ note: '審核：alice.rev', existing: [{ id: 'R0001', type: 'monster', raw: { '怪物・名稱': 'x alice.rev@example.test' } }] });
    h.run();
    check(h.gh.puts.length === 0 && /^錯誤：/.test(h.result()), 'PD: a reviewer email left anywhere in reports.js blocks before any GitHub write');
  }
  {
    const h = harness({ note: '審核：alice.rev', existing: [{ id: 'R0001', type: 'monster', review: '審核：已確認｜bob_r 說的' }] });
    h.run();
    check(h.gh.puts.length === 0 && /^錯誤：審核備註裡有/.test(h.result()), 'PD: an existing entry with an account in its trailing note blocks before any GitHub write');
  }
  // (5) 讀不到編輯者 → 不公開
  {
    const h = harness({ note: '審核：alice.rev', editors: [] }); h.run();
    check(h.gh.puts.length === 0 && /^錯誤：讀不到試算表的編輯者/.test(h.result()), 'PD: without the editor list nothing is published');
  }
  // (6) v3 M01-R2：任何一位該讀到的人讀不到 → 不公開（只有沒有擁有者是合法的）
  const failClosed = (o, label) => {
    const h = harness(Object.assign({ note: '審核：alice.rev' }, o)); h.run();
    check(h.gh.puts.length === 0 && /^錯誤：讀不到/.test(h.result()), 'PD fail-closed: ' + label);
  };
  failClosed({ editors: ['alice.rev@example.test', () => { throw new Error('denied'); }] }, 'one editor throws while the others are read');
  failClosed({ editors: ['alice.rev@example.test', ''] }, 'one editor comes back blank');
  failClosed({ owner: () => { throw new Error('denied'); } }, 'the owner cannot be read');
  failClosed({ effective: '' }, 'the running account is blank');
  {
    const h = harness({ note: '審核：alice.rev', owner: null }); h.run();
    check(/^已上線/.test(h.result()) && ((h.published() || []).find(x => x.id === 'R0900') || {}).review === '審核：審核員', 'PD: a spreadsheet without an owner (shared drive) still publishes');
  }
  // (7) v3 M01-R1：已經不是編輯者的審核員（REVIEWER_IDS_EXTRA，站長自己填，不進程式）
  {
    const h = harness({ note: '審核：former.rev｜舊名：Old Wolf' }); h.run();
    check(h.gh.puts.length === 0 && /^錯誤：審核備註開頭/.test(h.result()), 'PD: an account-like prefix that is not a known reviewer is held for the owner (not published)');
    const h2 = harness({ note: '審核：former.rev｜舊名：Old Wolf', extra: 'someone.else@example.test, former.rev' }); h2.run();
    const e2 = (h2.published() || []).find(x => x.id === 'R0900');
    check(e2 && e2.review === '審核：審核員｜舊名：Old Wolf' && /^已上線/.test(h2.result()), 'PD: a former reviewer listed in REVIEWER_IDS_EXTRA (account name) is anonymised');
    const h3 = harness({ note: '審核：Former.Rev', extra: 'former.rev@example.test' }); h3.run();
    check(((h3.published() || []).find(x => x.id === 'R0900') || {}).review === '審核：審核員' && clean(h3.gh.files['reports.js']), 'PD: a former reviewer listed by email is anonymised and never published');
    const h4 = harness({ note: '審核：已確認｜former.rev 說的', extra: 'former.rev' }); h4.run();
    check(h4.gh.puts.length === 0, 'PD: a former reviewer account in the trailing note is blocked');
  }
  // (8) v3 M03-R1：帳號名稱剛好是遊戲名稱或 JSON 欄位名稱時，不會擋住正常回報
  {
    const h = harness({ note: '審核：wolf｜等級對', editors: ['wolf@example.test', 'review@example.test', 'name@example.test'],
      existing: [{ id: 'R0001', type: 'monster', name: 'Old Wolf', raw: { '怪物・名稱': 'Old Wolf', 'type': 'name review' } }] });
    h.run();
    const L = h.published() || [];
    check(/^已上線/.test(h.result()) && L.length === 2 && L[0].name === 'Old Wolf' && L[1].review === '審核：審核員｜等級對' && !/@example/.test(h.gh.files['reports.js']),
      'PD: reviewer accounts named like game words or JSON keys (wolf, review, name) do not block ordinary data');
  }
  // (9) v3：玩家填的內容有信箱 → 截圖前就停下
  {
    const h = harness({ note: '審核：alice.rev', level: '5（聯絡 x.player@example.net）' }); h.run();
    check(h.gh.puts.length === 0 && /^錯誤：回報內容裡有信箱/.test(h.result()), 'PD: an email in the player-written fields is blocked before any GitHub write');
  }
  // (10) v3 M03-R2：預檢之後、寫入之前 reports.js 被別人改了（競爭）→ 寫入時再檢查一次，擋下 reports.js；
  //      已上傳的截圖保留（retryApproved 會覆蓋同一路徑，不刪正式資料）
  {
    const h = harness({ note: '審核：alice.rev', onPut: (f, gh) => { if (f.startsWith('reports/')) gh.files['reports.js'] = reportsText([{ id: 'R0002', raw: { x: 'alice.rev@example.test' } }]); } });
    h.run();
    check(!h.reportPut() && h.gh.puts.length === 1 && h.gh.puts[0].f.startsWith('reports/') && /^錯誤：/.test(h.result()),
      'PD: a race that adds a reviewer email after the pre-check is caught at the final write; only the screenshot was written');
  }
  // (11) M04：resumeTriggers 先做公開前檢查，通過才建觸發器；建到一半失敗就刪掉這次建的；讀回核對
  {
    const h = harness({});
    h.ctx.resumeTriggers();
    check(h.names() === 'onReportSubmit,onReviewEdit,processQueue' && h.gh.puts.length === 0, 'PD: resumeTriggers checks then creates the three triggers and writes nothing');
    h.ctx.resumeTriggers();
    check(h.triggers.length === 3, 'PD: resumeTriggers does not duplicate triggers');
    const h2 = harness({ existing: [{ id: 'R0001', review: '審核：已確認｜bob_r' }] });
    let err = ''; try { h2.ctx.resumeTriggers(); } catch (e) { err = e.message; }
    check(err && h2.triggers.length === 0, 'PD: resumeTriggers refuses (and creates no trigger) when reports.js fails the check');
    const h3 = harness({ editors: ['alice.rev@example.test', ''] });
    err = ''; try { h3.ctx.resumeTriggers(); } catch (e) { err = e.message; }
    check(err && h3.triggers.length === 0, 'PD: resumeTriggers refuses when a reviewer cannot be read');
    const tryResume = o => { const x = harness(o); let m = ''; try { x.ctx.resumeTriggers(); } catch (e) { m = e.message; } return { x, m }; };
    let r = tryResume({ failCreate: 'onReviewEdit' });
    check(/建立觸發器 onReviewEdit 失敗/.test(r.m) && /已全部刪除/.test(r.m) && r.x.triggers.length === 0, 'PD: the 2nd trigger failing removes the 1st one created this run');
    r = tryResume({ failCreate: 'processQueue' });
    check(/processQueue 失敗/.test(r.m) && r.x.triggers.length === 0, 'PD: the 3rd trigger failing removes the two created this run');
    r = tryResume({ failCreate: 'processQueue', failDelete: 'onReportSubmit' });
    check(/刪不掉的：onReportSubmit/.test(r.m) && /保持表單關閉/.test(r.m) && r.x.names() === 'onReportSubmit', 'PD: a failed clean-up is reported by name (form stays closed)');
    const pre = { n: 'someOtherJob', ev: 'CLOCK', src: 'CLOCK', id: null };
    r = tryResume({ failCreate: 'processQueue', preTriggers: [pre] });
    check(r.x.names() === 'someOtherJob', 'PD: clean-up keeps triggers that existed before this run');
    r = tryResume({ wrongSheet: 'onReviewEdit' });
    check(/讀回的觸發器不對：onReviewEdit/.test(r.m) && r.x.triggers.length === 0, 'PD: a trigger pointing at another spreadsheet fails the read-back and is removed');
    r = tryResume({ preTriggers: [{ n: 'processQueue', ev: 'CLOCK', src: 'CLOCK', id: null }, { n: 'processQueue', ev: 'CLOCK', src: 'CLOCK', id: null }] });
    check(/讀回的觸發器不對：processQueue/.test(r.m) && r.x.names() === 'processQueue,processQueue', 'PD: a duplicated pre-existing trigger fails the read-back; only this run\'s triggers are removed');
    r = tryResume({ failList: 2, preTriggers: [{ n: 'keepMe', ev: 'CLOCK', src: 'CLOCK', id: null }] });
    check(/讀回觸發器時發生錯誤/.test(r.m) && /已全部刪除/.test(r.m) && r.x.names() === 'keepMe', 'PD: the read-back API throwing removes all triggers created this run (0 left) and keeps the old one');
    r = tryResume({ failGetter: true, preTriggers: [{ n: 'keepMe', ev: 'CLOCK', src: 'CLOCK', id: null }] });
    check(/讀回觸發器時發生錯誤/.test(r.m) && /已全部刪除/.test(r.m) && r.x.names() === 'keepMe', 'PD: a trigger getter throwing during read-back removes all triggers created this run (0 left)');
    r = tryResume({ preTriggers: [{ n: 'onEdit2', ev: 'ON_EDIT', src: 'SPREADSHEETS', id: 'X' }] });
    check(!r.m && r.x.triggers.length === 4, 'PD: unrelated existing triggers are left alone on success');
  }
  // (12) M03-R1a：舊回報其他欄位的一般信箱保留、不擋整份寫入；新回報的同樣內容（含巢狀的 review 欄位）擋下
  {
    const h = harness({ note: '審核：alice.rev', existing: [{ id: 'R0001', type: 'monster', raw: { '備註': 'old x.player@example.net' } }] }); h.run();
    check(/^已上線/.test(h.result()) && /x\.player@example\.net/.test(h.gh.files['reports.js']), 'PD: a general email in an old entry\'s other fields is kept and does not block the write');
    const h2 = harness({ note: '審核：alice.rev', level: 'x.player@example.net' }); h2.run();
    check(h2.gh.puts.length === 0 && /^錯誤：回報內容裡有信箱/.test(h2.result()), 'PD: the same email in the new report is blocked');
    const c = harness();
    let err = ''; try { c.ctx.buildReports_('window.SAO_REPORTS = [];\n', { id: 'R1', raw: { review: 'y.player@example.net' } }, { emails: [], locals: [] }); } catch (e) { err = e.message; }
    check(/回報內容裡有信箱/.test(err), 'PD: a nested field named review in player data is still checked');
  }
  // 錯誤訊息不帶平台的原始例外內容
  {
    const h = harness({ note: '審核：alice.rev', editors: ['alice.rev@example.test', () => { throw new Error('secret.detail@example.test'); }] }); h.run();
    check(!/secret/.test(h.result()), 'PD: reviewer-read errors use a fixed message, not the platform exception text');
  }
  check(!/@gmail\.com/i.test(fs.readFileSync(path.join(ROOT, 'reports.js'), 'utf8')) && !/"審核：(?!審核員)/.test(fs.readFileSync(path.join(ROOT, 'reports.js'), 'utf8')),
    'reports.js publishes no reviewer account');
}
// ---- 2026-12-12：試算表把「505,1408」轉成數字 5051408，送出時從表單回答寫回原文 ----
{
  const H = ['時間戳記', '回報種類', '地點・名稱', '地點・座標 x, z', '任務・座標 x, z', '回報編號', '狀態', '審核備註', '處理結果'];
  const T0 = new Date('2026-12-12T10:00:00Z');
  const resp = (sec, ans) => ({ getTimestamp: () => new Date(T0.getTime() + sec * 1000),
    getItemResponses: () => Object.keys(ans).map(k => ({ getItem: () => ({ getTitle: () => k }), getResponse: () => ans[k] })) });
  const run = (cells, responses, opt = {}) => {
    const g = { rows: [H, H.map(h => cells[h] ?? '')], fmt: {} };
    const range = (r, c, nr = 1, nc = 1) => ({
      getValue: () => g.rows[r - 1][c - 1] ?? '',
      getValues: () => Array.from({ length: nr }, (_, i) => Array.from({ length: nc }, (_, j) => g.rows[r - 1 + i][c - 1 + j] ?? '')),
      setValue: v => { g.rows[r - 1][c - 1] = v; return range(r, c); },
      setNumberFormat: f => { g.fmt[r + ',' + c] = f; return range(r, c); } });
    const sh = { g, getRange: range, getLastColumn: () => H.length, getLastRow: () => g.rows.length };
    let opened = 0;
    const ctx = { console: { warn() {}, log() {} }, Logger: { log: () => {} },
      PropertiesService: { getScriptProperties: () => ({ getProperty: k => k === 'FORM_ID' ? 'F' : null }) },
      FormApp: { openById: () => { opened++; if (opt.formFails) throw new Error('no access'); return { getResponses: d => responses.filter(x => x.getTimestamp() >= d) }; } } };
    vm.createContext(ctx);
    vm.runInContext(fs.readFileSync(path.join(ROOT, 'google', 'apps-script.gs'), 'utf8') +
      '\nthis.onReportSubmit=onReportSubmit;decorateRow_=function(){};syncPending_=function(){};', ctx);
    ctx.onReportSubmit({ range: { getSheet: () => sh, getRow: () => 2 } });
    const v = n => g.rows[1][H.indexOf(n)];
    return { v, fmt: n => g.fmt['2,' + (H.indexOf(n) + 1)], opened };
  };
  const C = '地點・座標 x, z', Q = '任務・座標 x, z';
  let r = run({ '時間戳記': T0, '回報種類': '地點', [C]: 5051408 }, [resp(1, { [C]: '505,1408' })]);
  check(r.v(C) === '505,1408' && r.fmt(C) === '@' && r.v('回報編號') === 'R0001', 'COORD: a coordinate the sheet turned into 5051408 is written back as the player typed it, as plain text');
  r = run({ '時間戳記': T0, '回報種類': '地點', [C]: -521196 }, [resp(-2, { [C]: ' -521, 196 ' }), resp(30, { [C]: '1, 1' })]);
  check(r.v(C) === '-521, 196', 'COORD: negative X works; a response outside 5 seconds is not used');
  r = run({ '時間戳記': T0, '回報種類': '地點', [C]: '505, 1408' }, [resp(0, { [C]: '505, 1408' })]);
  check(r.v(C) === '505, 1408' && r.opened === 0 && !r.fmt(C), 'COORD: a cell that is already text is left alone and the form is not opened');
  r = run({ '時間戳記': T0, '回報種類': '地點', [C]: 5051408 }, [resp(0, { [C]: '505,1409' })]);
  check(r.v(C) === 5051408 && !r.fmt(C), 'COORD: an answer whose digits differ from the cell is not written');
  r = run({ '時間戳記': T0, '回報種類': '地點', [C]: 5051408 }, [resp(0, { [C]: '505,1408' }), resp(1, { [C]: '50,51408' })]);
  check(r.v(C) === 5051408, 'COORD: two responses with the same digits but different text leave the cell unchanged');
  r = run({ '時間戳記': T0, '回報種類': '地點', [C]: 5051408 }, []);
  check(r.v(C) === 5051408 && r.v('回報編號') === 'R0001' && r.v('狀態') === '待審核', 'COORD: no matching response leaves the cell unchanged and the report is still numbered');
  r = run({ '時間戳記': T0, '回報種類': '地點', [C]: 5051408 }, [], { formFails: true });
  check(r.v(C) === 5051408 && r.v('回報編號') === 'R0001' && r.v('狀態') === '待審核', 'COORD: if the form cannot be opened, submitting still works');
  r = run({ '時間戳記': T0, '回報種類': '任務追蹤', [C]: '', [Q]: 33041645 }, [resp(0, { [Q]: '3304，1645' })]);
  check(r.v(Q) === '3304，1645' && r.v(C) === '', 'COORD: the other coordinate questions are handled too; empty ones are skipped');
}
console.log('\n' + (fails ? fails + ' FAILED' : 'ALL PASSED'));
process.exit(fails ? 1 : 0);
