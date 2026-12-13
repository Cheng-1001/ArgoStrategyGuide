// JM-RECEIPT-STOP-01 gates RS-01..RS-12 for google/apps-script.gs, offline: fake spreadsheet, fake Drive, fake GitHub.
// Usage: node tests/receipt_stop_test.js [path/to/apps-script.gs]   (default: google/apps-script.gs; prints ALL PASSED, exits 1 on failure)
// Every account, file id and report here is fake. Nothing is sent anywhere.
const fs = require('fs'), vm = require('vm'), path = require('path'), crypto = require('crypto');
const ROOT = path.dirname(__dirname);
const SRC_PATH = process.argv[2] || path.join(ROOT, 'google', 'apps-script.gs');
const SRC = fs.readFileSync(SRC_PATH, 'utf8');
const ROLLBACK = /JM-RECEIPT-STOP-01 safe rollback/.test(SRC);   // the safe rollback refuses explored maps instead of receiving them
let fails = 0; const check = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };

const H = ['時間戳記', '回報者・遊戲內暱稱', '回報種類', '怪物・樓層', '怪物・名稱', '怪物・等級', '探索地圖・說明', '探索地圖・壓縮檔', '截圖', '回報編號', '截圖預覽', '內容摘要', '狀態', '審核備註', '處理結果'];
const C = n => H.indexOf(n);
const DRIVE = id => 'https://drive.google.com/open?id=' + id;

function world(opt) {
  opt = opt || {};
  const rows = [H].concat((opt.rows || []).map(o => H.map(h => o[h] ?? '')));
  const g = { rows };
  const range = (r, c, nr = 1, nc = 1) => ({
    getValue: () => (g.rows[r - 1] || [])[c - 1] ?? '',
    getValues: () => Array.from({ length: nr }, (_, i) => Array.from({ length: nc }, (_, j) => (g.rows[r - 1 + i] || [])[c - 1 + j] ?? '')),
    setValue: v => { while (g.rows.length < r) g.rows.push([]); g.rows[r - 1][c - 1] = v; return range(r, c); },
    setNumberFormat: () => range(r, c),
  });
  const sh = { g, getRange: range, getLastColumn: () => H.length, getLastRow: () => g.rows.length, getName: () => '回報' };
  const net = [];            // every URL fetched
  const gh = { files: { 'reports.js': 'window.SAO_REPORTS = [];\n' }, puts: [] };
  const resp = (code, obj) => ({ getResponseCode: () => code, getContentText: () => JSON.stringify(obj) });
  const props = {};
  // fake Drive: zips with sizes; screenshots in "截圖 (File responses)", zips in "探索地圖・壓縮檔 (File responses)", both under one root
  const shared = [];
  const folder = (name, parent) => ({ name, getName: () => name, getId: () => 'F:' + name, addViewers: e => shared.push([name, e.slice()]),
    getParents: () => { let d = false; return { hasNext: () => !d && !!parent, next: () => { d = true; return parent; } }; } });
  const root = folder('Aincrad 查詢工具・資料回報 (File responses)', null);
  const fShot = folder('截圖 (File responses)', root), fZip = folder('探索地圖・壓縮檔 (File responses)', root);
  const sizes = Object.assign({}, opt.sizes);
  const driveCalls = [];
  const DriveApp = { getFileById: id => {
    driveCalls.push(id);
    if (opt.driveDown) throw new Error('Drive 暫時無法使用');
    const p = /^SR/.test(id) ? root : /^S/.test(id) ? fShot : /^ZIN/.test(id) ? fZip : /^SJ/.test(id) ? fZip : fZip;
    return { getSize: () => sizes[id] ?? 1000, getName: () => (opt.names && opt.names[id]) || id + '.zip',
      getBlob: () => ({ getBytes: () => { throw new Error('getBytes called'); } }),
      getParents: () => { let d = false; return { hasNext: () => !d, next: () => { d = true; return p; } }; } };
  } };
  const triggers = [{ getHandlerFunction: () => 'processQueue' }];
  const logs = [];           // everything written to Logger / console (RS-08: logs must not carry private data either)
  const L = (...a) => logs.push(a.map(String).join(' '));
  const ctx = { console: { log: L, warn: L, error: L, info: L }, Logger: { log: L },
    PropertiesService: { getScriptProperties: () => ({ getProperty: k => k === 'GITHUB_TOKEN' ? 't' : k === 'REVIEWER_IDS_EXTRA' ? null : k === 'SHOT_FOLDER_ID' ? (opt.shotFolder || null) : props[k] ?? 'X',
      setProperty: (k, v) => { props[k] = v; }, deleteProperty: k => { delete props[k]; } }) },
    SpreadsheetApp: { openById: () => ({ getSheetByName: () => sh, getEditors: () => [{ getEmail: () => 'rev.a@example.test' }], getOwner: () => ({ getEmail: () => 'owner@example.test' }) }) },
    Session: { getEffectiveUser: () => ({ getEmail: () => 'owner@example.test' }) },
    ScriptApp: { getProjectTriggers: () => triggers.slice(), newTrigger: () => { throw new Error('no new trigger expected'); }, getOAuthToken: () => 'o' },
    LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) },
    FormApp: { openById: () => { throw new Error('no form in this test'); } },
    DriveApp,
    Utilities: { formatDate: () => '2026-12-14 10:00', sleep: () => {}, Charset: { UTF_8: 'UTF-8' }, DigestAlgorithm: { MD5: 'MD5' },
      computeDigest: (a, x) => [...crypto.createHash('md5').update(String(x)).digest()],
      base64Encode: x => Buffer.from(typeof x === 'string' ? x : '', 'utf8').toString('base64'),
      base64Decode: x => Array.from(Buffer.from(x, 'base64')), newBlob: b => ({ getDataAsString: () => Buffer.from(b).toString('utf8') }) },
    UrlFetchApp: { fetch: (url, o) => {
      o = o || {}; const m = (o.method || 'get').toLowerCase(); net.push(m + ' ' + url);
      if (/\/releases|uploads\.github\.com/.test(url)) return resp(201, { id: 1, upload_url: 'https://uploads.github.com/x{?name}', assets: [], draft: true });
      const f = decodeURI(url.split('/contents/')[1] || '').split('?')[0];
      if (/\/commits\/main$/.test(url)) return resp(200, { sha: 'feedface00' });
      if (m === 'get') return gh.files[f] != null ? resp(200, { sha: 'sha-' + f, content: Buffer.from(gh.files[f], 'utf8').toString('base64') }) : resp(404, {});
      if (opt.failPut && opt.failPut.f === f && opt.failPut.n-- > 0) return resp(500, { message: 'fake server error' });
      const body = JSON.parse(o.payload); gh.puts.push({ f, body }); gh.files[f] = Buffer.from(body.content, 'base64').toString('utf8');
      return resp(201, { commit: { sha: 'c0ffee1234' } });
    } } };
  vm.createContext(ctx);
  vm.runInContext(SRC + `
    this.onReportSubmit=onReportSubmit;this.onReviewEdit=onReviewEdit;this.processQueue=processQueue;this.retryApproved=retryApproved;
    this.publishRow_=publishRow_;this.publishJmap_=publishJmap_;this.enableReviewQueue=enableReviewQueue;this.done_=done_;this.pendingList_=pendingList_;
    this.PAGE_HELP=PAGE_HELP;
    imageBlob_=function(){return{ext:'jpg',blob:{getBytes:function(){return[]}}}};decorateRow_=function(){};`, ctx);
  const releaseCalls = () => net.filter(u => /\/releases|uploads\.github\.com/.test(u));
  const publicText = () => gh.puts.map(p => p.f + '\n' + Buffer.from(p.body.content, 'base64').toString('utf8') + '\n' + p.body.message).join('\n');
  const reportIds = () => { const t = gh.files['reports.js']; return JSON.parse(t.replace(/^window\.SAO_REPORTS = /, '').replace(/;\s*$/, '')).map(e => e.id); };
  return { ctx, sh, g, net, gh, logs, releaseCalls, publicText, reportIds, shared, driveCalls, sizes, res: r => g.rows[r - 1][C('處理結果')] };
}
const JM = (id, zip, extra) => Object.assign({ '時間戳記': '2026/12/14 9:00', '回報者・遊戲內暱稱': 'Tester', '回報種類': '探索地圖', '探索地圖・壓縮檔': zip, '回報編號': id }, extra || {});
const MON = (id, extra) => Object.assign({ '時間戳記': '2026/12/14 9:05', '回報種類': '怪物', '怪物・樓層': '1', '怪物・名稱': 'Test Wolf', '怪物・等級': '5', '截圖': DRIVE('S1'), '回報編號': id }, extra || {});
const submit = (w, r) => w.ctx.onReportSubmit({ range: { getSheet: () => w.sh, getRow: () => r } });
const received = v => ROLLBACK ? /^錯誤：/.test(String(v)) : String(v) === '已接收，目前暫停自動合併，等待站長處理';
console.log('source: ' + path.relative(ROOT, SRC_PATH) + (ROLLBACK ? ' (safe rollback: explored maps are refused, never published)' : ''));

// RS-01 a normal upload: received, zero release calls
{
  const w = world({ rows: [JM('', DRIVE('ZIPA1'))] });
  submit(w, 2);
  check(received(w.res(2)) && w.releaseCalls().length === 0, 'RS-01 normal explored-map upload: ' + (ROLLBACK ? 'refused' : 'received') + ', 0 release / asset calls (' + w.res(2) + ')');
  check(ROLLBACK ? !w.reportIds().length : w.reportIds().join() === 'R0001', 'RS-01 ' + (ROLLBACK ? 'nothing is added to reports.js' : 'the report itself is listed in reports.js (no merge result yet)'));
}
// RS-02 the four entry points never publish a zip; publishJmap_ itself refuses
{
  const w = world({ rows: [JM('R0001', DRIVE('ZIPB1'), { '狀態': '核准' }), JM('R0002', DRIVE('ZIPB2'), { '狀態': '核准' }), JM('R0003', DRIVE('ZIPB3'), { '狀態': '核准' }), JM('', DRIVE('ZIPB4'))] });
  w.ctx.onReviewEdit({ range: { getSheet: () => w.sh, getNumRows: () => 1, getColumn: () => C('狀態') + 1, getRow: () => 2, getValue: () => '核准' } });
  w.ctx.processQueue();                 // row 3 (and 4: result still empty)
  w.g.rows[3][C('處理結果')] = '錯誤：舊的錯誤';
  w.ctx.retryApproved();               // row 4 retried
  submit(w, 5);
  let err = ''; try { w.ctx.publishJmap_('R0009', 'ZIPX'); } catch (e) { err = e.message; }
  check([2, 3, 4, 5].every(r => received(w.res(r))) && w.releaseCalls().length === 0,
    'RS-02 onReviewEdit, processQueue, retryApproved and onReportSubmit: no zip is published (' + [2, 3, 4, 5].map(w.res).map(v => String(v).slice(0, 3)).join('/') + ')');
  check(/JM-RECEIPT-STOP-01/.test(err) && w.releaseCalls().length === 0, 'RS-02 publishJmap_ itself refuses and makes no call');
}
// RS-03 after a successful receipt, every retry path leaves it alone
if (!ROLLBACK) {
  const w = world({ rows: [JM('', DRIVE('ZIPC1'))] });
  submit(w, 2);
  const first = w.res(2), puts = w.gh.puts.length, dc = w.driveCalls.length;
  w.ctx.retryApproved(); w.ctx.processQueue();
  w.ctx.onReviewEdit({ range: { getSheet: () => w.sh, getNumRows: () => 1, getColumn: () => C('狀態') + 1, getRow: () => 2, getValue: () => '核准' } });
  w.ctx.publishRow_(w.sh, 2);
  check(w.res(2) === first && w.gh.puts.filter(p => p.f === 'reports.js').length === 1 && w.driveCalls.length === dc && w.releaseCalls().length === 0,
    'RS-03 retryApproved, processQueue, onReviewEdit and a direct publishRow_ do not redo a received upload');
  const L = w.ctx.pendingList_(w.sh, new Date('2026-12-14T12:00:00+08:00'));
  check(!L.some(e => e.id === 'R0001'), 'RS-03 a received upload is not listed as pending / in progress on the site');
}
// RS-04 a failed receipt (Drive down) keeps the row retryable and publishes nothing; the retry then succeeds
if (!ROLLBACK) {
  const opt = { rows: [JM('', DRIVE('ZIPD1'))], driveDown: true };
  const w = world(opt);
  submit(w, 2);
  check(/^錯誤：/.test(w.res(2)) && !w.reportIds().length && w.releaseCalls().length === 0, 'RS-04 Drive unreadable: an error, nothing written to reports.js, no release (' + w.res(2) + ')');
  check(!w.ctx.done_(w.res(2)) && w.ctx.pendingList_(w.sh, new Date('2026-12-14T12:00:00+08:00')).some(e => e.id === 'R0001' && e.status === 'error'),
    'RS-04 the failed row stays retryable and shows as an error in the pending list');
  opt.driveDown = false; w.ctx.retryApproved();
  check(received(w.res(2)) && w.reportIds().join() === 'R0001' && w.releaseCalls().length === 0, 'RS-04 after the fix, retryApproved receives it once');
  // the zip link stays in the private sheet (the original is still in Drive)
  check(w.g.rows[1][C('探索地圖・壓縮檔')] === DRIVE('ZIPD1'), 'RS-04 the private upload link is kept in the sheet row');
}
// RS-04b the reports.js write fails once (after the Drive check): error, retryable; the retry leaves exactly one entry and one receipt
if (!ROLLBACK) {
  const w = world({ rows: [JM('', DRIVE('ZIPD2'))], failPut: { f: 'reports.js', n: 1 } });
  submit(w, 2);
  const first = w.res(2);
  w.ctx.retryApproved(); w.ctx.retryApproved();
  check(/^錯誤：/.test(first) && received(w.res(2)) && w.reportIds().join() === 'R0001' && w.gh.puts.filter(p => p.f === 'reports.js').length === 1 && w.releaseCalls().length === 0,
    'RS-04b reports.js write fails once: error first (' + String(first).slice(0, 30) + '), then one retry receives it, a second retry does nothing; one entry, no release');
}
// RS-05 missing, oversized and several attachments: an explicit error, nothing published or listed
{
  const w = world({ rows: [JM('', ''), JM('', DRIVE('ZIPE2')), JM('', DRIVE('ZIPE3') + ', ' + DRIVE('ZIPE4'))], sizes: { ZIPE2: 46 * 1048576 } });
  [2, 3, 4].forEach(r => submit(w, r));
  const r = [2, 3, 4].map(w.res);
  check(/沒有附壓縮檔/.test(r[0]) && /超過 45 MB/.test(r[1]) && (ROLLBACK ? /^錯誤：/.test(r[2]) : /附了 2 個壓縮檔/.test(r[2])),
    'RS-05 missing / over 45 MB / two zips each end in a clear error: ' + r.map(x => String(x).slice(0, 22)).join(' | '));
  check(!w.reportIds().length && w.releaseCalls().length === 0 && r.every(x => !w.ctx.done_(x)), 'RS-05 none of them is written to reports.js, released or counted as done');
}
// RS-06 old "sent to merge" rows are not redone; other report types still go online as before
{
  const w = world({ rows: [JM('R0040', DRIVE('ZIPF1'), { '狀態': '核准', '處理結果': '已送去合併 2026-12-03 19:02（GitHub 約 3～5 分鐘自動合併；結果會顯示在網站協作區的這筆回報上）' }), MON('R0041', { '狀態': '核准' })] });
  w.ctx.retryApproved(); w.ctx.processQueue();
  check(/^已送去合併/.test(w.res(2)) && !w.driveCalls.includes('ZIPF1') && w.releaseCalls().length === 0, 'RS-06 an old 已送去合併 row is left as it is');
  check(/^已上線 /.test(w.res(3)) && w.reportIds().join() === 'R0041', 'RS-06 a monster report still goes online (' + String(w.res(3)).slice(0, 20) + ')');
}
// RS-08 nothing public (reports.js, pending.js, commit messages, the public review note) and no log line carries the Drive id, link, file name or size;
// also on the error paths (oversize, several zips, Drive down)
{
  const SECRET = /ZIPSECRET\d|drive\.google|open\?id=|12345678|47185920|11\.8 ?MB/;
  const w = world({ rows: [JM('', DRIVE('ZIPSECRET1')), JM('', DRIVE('ZIPSECRET2')), JM('', DRIVE('ZIPSECRET3') + ', ' + DRIVE('ZIPSECRET4'))], sizes: { ZIPSECRET1: 12345678, ZIPSECRET2: 47185920 } });
  [2, 3, 4].forEach(r => submit(w, r));
  const w2 = world({ rows: [JM('', DRIVE('ZIPSECRET5'))], driveDown: true }); submit(w2, 2);
  const pub = w.publicText() + '\n' + w2.publicText() + '\n' + [w, w2].map(x => x.g.rows.slice(1).map(r => r[C('審核備註')] + ' ' + r[C('處理結果')]).join('\n')).join('\n');
  const logs = w.logs.concat(w2.logs).join('\n');
  check(w.gh.puts.length >= 1 && !SECRET.test(pub), 'RS-08 reports.js / pending.js / commit messages / public note and result columns: no Drive id, link, file name or size (' + w.gh.puts.map(p => p.f).join(', ') + ')');
  const n0 = w.logs.length; w.ctx.Logger.log('capture-probe'); w.ctx.console.log('capture-probe');
  check(w.logs.length === n0 + 2, 'RS-08 control: the Logger / console capture works (a probe line is recorded)');
  check(!SECRET.test(logs), 'RS-08 Logger / console output (' + (w.logs.length + w2.logs.length) + ' lines) has no Drive id, link, file name or size');
}
// RS-09 the form text in the repo says the merge is paused (the live form gets the same text by hand, see the apply steps)
{
  const w = world({});
  const h = w.ctx.PAGE_HELP['探索地圖'];
  check(/暫停探索地圖的自動合併/.test(h) && !/網站會自動檢查並合併/.test(h) && !/3～5 分鐘/.test(SRC), 'RS-09 PAGE_HELP 探索地圖 has the pause text and no "3～5 分鐘" promise remains in the script');
}
// RS-11 / RS-M03 enableReviewQueue shares only the owner-approved screenshot folder (script property SHOT_FOLDER_ID), and only when
// it really is the folder a screenshot sits in; unset / unknown / explored-map folders are never shared, the parent is never looked up
{
  const SHOT = 'F:截圖 (File responses)', ROOTF = 'F:Aincrad 查詢工具・資料回報 (File responses)', ZIPF = 'F:探索地圖・壓縮檔 (File responses)';
  const run = (opt, rows) => { const w = world(Object.assign({ rows }, opt)); w.ctx.enableReviewQueue(); return w.shared.map(x => x[0]); };
  const normal = [MON('R0001'), JM('R0002', DRIVE('ZIPG1'))];
  check(JSON.stringify(run({}, normal)) === '[]', 'RS-M03 no approved folder set: nothing is shared');
  check(JSON.stringify(run({ shotFolder: SHOT }, normal)) === '["截圖 (File responses)"]', 'RS-M03 approved folder = the screenshots\' folder: only it is shared');
  // a screenshot whose direct parent is the common form folder (unexpected parent): not shared, even if that folder were approved by mistake
  check(JSON.stringify(run({ shotFolder: SHOT }, [MON('R0001', { '截圖': DRIVE('SR1') })])) === '[]', 'RS-M03 unexpected parent (form root) with the screenshot folder approved: nothing is shared');
  check(JSON.stringify(run({ shotFolder: 'F:somewhere-else' }, normal)) === '[]', 'RS-M03 approved id that matches no screenshot folder (unknown folder): nothing is shared');
  check(JSON.stringify(run({ shotFolder: ZIPF }, [MON('R0001', { '截圖': DRIVE('SJ1') })])) === '[]', 'RS-M03 approved id set to the explored-map folder by mistake: not shared');
  // not tested as a pass: if the owner approves a wrong folder id that really holds screenshots, it is shared (the id is the owner's decision)
}
// RS-M01 the upload cell must be fully understood: mixed link formats, extra text or two zips never get the receipt
if (!ROLLBACK) {
  const cells = {
    mixed: DRIVE('ZIPONE') + ', https://drive.google.com/file/d/ZIPTWO/view',
    trailing: DRIVE('ZIPONE') + ' 另外一份在雲端',
    plain: 'ZIPONE.zip',
    otherFormat: 'https://drive.google.com/file/d/ZIPONE/view',
    two: DRIVE('ZIPONE') + ', ' + DRIVE('ZIPTWO'),
  };
  const keys = Object.keys(cells);
  const w = world({ rows: keys.map(k => JM('', cells[k])) });
  keys.forEach((k, i) => submit(w, i + 2));
  const res = keys.map((k, i) => w.res(i + 2));
  check(res.every(r => /^錯誤：/.test(r) && !w.ctx.done_(r)), 'RS-M01 ' + keys.join(' / ') + ': every one is an error, none counts as received');
  check(res.slice(0, 4).every(r => /無法辨識/.test(r)) && /附了 2 個壓縮檔/.test(res[4]), 'RS-M01 reasons: unreadable content x4, two zips x1');
  check(!w.reportIds().length && w.releaseCalls().length === 0, 'RS-M01 nothing is written to reports.js and no release is made');
  check(res.every(r => !/ZIPONE|ZIPTWO|雲端/.test(r)), 'RS-M01 the error text does not repeat the cell content');
  check(keys.every((k, i) => w.g.rows[i + 1][C('探索地圖・壓縮檔')] === cells[k]), 'RS-M01 the upload cells are left as they were (originals stay in Drive)');
  const ok = world({ rows: [JM('', DRIVE('ZIPOK1'))] }); submit(ok, 2);
  check(received(ok.res(2)), 'RS-M01 control: one normal form link is still received');
}
// RS-M02 the private attachment id / link / file name never reaches the public entry, whatever field it is in; explored maps publish only the nickname
if (!ROLLBACK) {
  const names = { ZIPSECRET1: 'mymap_2026-12-14.zip' };
  const cases = [
    ['link in nickname', { '回報者・遊戲內暱稱': DRIVE('ZIPSECRET1') }],
    ['id in nickname', { '回報者・遊戲內暱稱': 'me ZIPSECRET1' }],
    ['file name in nickname', { '回報者・遊戲內暱稱': 'mymap_2026-12-14' }],
    ['any drive link in nickname', { '回報者・遊戲內暱稱': 'https://drive.google.com/file/d/OTHER/view' }],
  ];
  const w = world({ rows: cases.map(c => JM('', DRIVE('ZIPSECRET1'), c[1])), names });
  cases.forEach((c, i) => submit(w, i + 2));
  const res = cases.map((c, i) => w.res(i + 2));
  check(res.every(r => /^錯誤：.*附件的連結、ID 或檔名/.test(r) && !w.ctx.done_(r)), 'RS-M02 ' + cases.map(c => c[0]).join(' / ') + ': error, not received');
  check(!w.reportIds().length && !/ZIPSECRET1|mymap_|drive\.google/.test(w.publicText()), 'RS-M02 nothing of them reaches reports.js / pending.js / commit messages');
  // RS-M02-R a file name with characters JSON escapes (here a double quote) is still found in the public entry
  const we = world({ rows: [JM('', DRIVE('ZIPQ1'), { '回報者・遊戲內暱稱': 'map"private.zip' })], names: { ZIPQ1: 'map"private.zip' } });
  submit(we, 2);
  check(/^錯誤：.*附件的連結、ID 或檔名/.test(we.res(2)) && !we.reportIds().length && !/private/.test(we.publicText()) && we.releaseCalls().length === 0,
    'RS-M02-R a file name needing JSON escaping (map"private.zip) in the nickname: error, nothing published, no release');
  // a reviewer note with the link (manual approval path): stopped too
  const w2 = world({ rows: [JM('R0001', DRIVE('ZIPSECRET1'), { '狀態': '核准', '審核備註': '審核：看過 ' + DRIVE('ZIPSECRET1') })], names });
  w2.ctx.processQueue();
  check(/^錯誤：.*附件的連結、ID 或檔名/.test(w2.res(2)) && !w2.reportIds().length && !/ZIPSECRET1/.test(w2.publicText()), 'RS-M02 a review note carrying the link (processQueue): error, nothing published');
  // whitelist: the description and any other column are not published; the nickname is
  const w3 = world({ rows: [JM('', DRIVE('ZIPOK2'), { '回報者・遊戲內暱稱': 'Kirito_TW', '探索地圖・說明': '我家在 (120, 64)' })] });
  submit(w3, 2);
  const t = w3.gh.files['reports.js'];
  const e = JSON.parse(t.replace(/^window\.SAO_REPORTS = /, '').replace(/;\s*$/, ''))[0];
  check(received(w3.res(2)) && JSON.stringify(Object.keys(e.raw)) === '["回報者・遊戲內暱稱"]' && e.raw['回報者・遊戲內暱稱'] === 'Kirito_TW',
    'RS-M02 whitelist: explored-map raw carries only the nickname (description and other columns stay private): ' + JSON.stringify(e.raw));
}
console.log(fails ? '\n' + fails + ' FAILED' : '\nALL PASSED');
process.exit(fails ? 1 : 0);
