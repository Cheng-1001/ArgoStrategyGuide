/**
 * Aincrad 回報審核網頁（Apps Script Web App）
 *
 * 這是「另一個」獨立的 Apps Script 專案，和放 GitHub 金鑰的「Aincrad 回報自動化」分開，
 * 以「存取網頁的使用者」身分執行：審核員用自己的 Google 帳號登入，只有試算表的編輯者能用，
 * 而且只會改「狀態」和「審核備註」兩欄（就是審核員在試算表本來就能改的欄位）。
 * 真正上線（寫到 GitHub）由主程式的 processQueue 每分鐘處理，這個專案碰不到 GitHub 金鑰。
 *
 * 設定步驟寫在 google/SETUP.md「審核網頁」。
 * 這個檔案由 tools/build_review.py 和 google/review.html 合成 google/review.gs，請貼 review.gs。
 */

const SHEET_URL = '';   // ← 貼上「Aincrad 查詢工具・回報審核」試算表的網址（設定資訊分頁第 4 列）

const H = {
  TIME: '時間戳記', TYPE: '回報種類', FLOOR: '樓層', NAME: '名稱', SHOT: '截圖',
  ID: '回報編號', STATUS: '狀態', NOTE: '審核備註', RESULT: '處理結果', PREVIEW: '截圖預覽', SUMMARY: '內容摘要'
};
const SHEET_NAME = '回報';
// 2026-11-02 起樓層、名稱在各種類頁（主程式 CFG.HEAD）；舊回報在第 1 頁的「樓層」「名稱」
const HEAD_FLOOR = ['怪物・樓層', '物品・樓層', '地點・樓層', '配方・樓層', '任務・樓層'];
const HEAD_NAME = ['怪物・名稱', '物品・名稱', '地點・名稱', '配方・物品名稱', '任務・標題', '技能・名稱', '建議・標題'];

function sheet_() {
  const m = String(SHEET_URL).match(/\/d\/([\w-]+)/);
  if (!m) throw new Error('還沒設定：請在程式第一行的 SHEET_URL 貼上審核試算表的網址');
  const sh = SpreadsheetApp.openById(m[1]).getSheetByName(SHEET_NAME);
  if (!sh) throw new Error('試算表裡找不到「' + SHEET_NAME + '」分頁');
  return sh;
}

function doGet() {
  return HtmlService.createHtmlOutput(REVIEW_HTML)
    .setTitle('艾恩葛朗特 回報審核')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1');
}

/** 所有回報（前端自己分「待審核／已處理」和分類）。 */
function apiList() {
  const me = Session.getActiveUser().getEmail();
  let sh;
  try { sh = sheet_(); } catch (e) {
    return { me: me, error: '打不開審核試算表：' + e.message + '\n\n請確認你是「Aincrad 查詢工具・回報審核」試算表的編輯者。' };
  }
  const dr = sh.getDataRange();
  const vals = dr.getDisplayValues();
  // 試算表把「505,1408」當成千位分隔存成數字時，顯示值可能是 5051408 或 5,051,408：座標欄是數字就改送純數字，並標記（第 3 欄 1），審核頁才知道要拆
  const raws = dr.getValues();
  const hdr = vals[0];
  const hn = x => String(x == null ? '' : x).replace(/[\s\u3000]+/g, '').replace(/[·･‧•⋅]/g, '・');   // 忽略空白和中點寫法
  const ix = n => hdr.findIndex(x => hn(x) === hn(n));
  const skip = Object.keys(H).map(k => H[k]).concat(HEAD_FLOOR, HEAD_NAME).map(x => String(x).replace(/[\s\u3000]+/g, ''));
  const first = (v, list, old) => { for (const h of list) { const x = ix(h) < 0 ? '' : String(v[ix(h)]).trim(); if (x) return x; } return ix(old) < 0 ? '' : String(v[ix(old)]).trim(); };
  const items = [];
  for (let r = 1; r < vals.length; r++) {
    const v = vals[r];
    const id = v[ix(H.ID)];
    if (!id) continue;
    const fields = [];
    hdr.forEach((h, i) => {
      if (!h || i === 0 || skip.indexOf(hn(h)) >= 0) return;
      const x = String(v[i]).trim(), rv = raws[r] && raws[r][i];
      if (/座標/.test(h) && typeof rv === 'number' && Number.isInteger(rv)) fields.push([String(h).trim(), String(rv), 1]);
      else if (x && x !== '不確定') fields.push([String(h).trim(), x]);
    });
    items.push({
      row: r + 1, id: id, time: v[0], type: v[ix(H.TYPE)], floor: first(v, HEAD_FLOOR, H.FLOOR) || (v[ix(H.TYPE)] === '探索地圖' ? '1' : ''),
      name: first(v, HEAD_NAME, H.NAME) || (v[ix(H.TYPE)] === '探索地圖' ? '探索地圖' : ''),
      fields: fields, shots: (String(v[ix(H.SHOT)]).match(/id=([\w-]+)/g) || []).map(s => s.slice(3)),
      status: v[ix(H.STATUS)], note: v[ix(H.NOTE)], result: v[ix(H.RESULT)]
    });
  }
  return { me: me, items: items };
}

/** 截圖縮圖（以審核員自己的權限讀雲端硬碟，所以截圖資料夾要分享給審核員：主程式的 enableReviewQueue 會做）。
 *  先用 Drive API 拿縮圖（小、快）；拿不到時改用 DriveApp 直接讀原檔（2026-11-02：擁有者自己打開也出現 403/404，
 *  原因不明，所以加上備援，並把 Google 回傳的原始錯誤顯示出來）。 */
function apiShot(fileId, size) {
  const auth = { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() };
  const px = Math.min(Number(size) || 1200, 1600), notes = [], t0 = Date.now();
  const jpeg = (r, via) => ({ src: 'data:image/jpeg;base64,' + Utilities.base64Encode(r.getBlob().getAs(MimeType.JPEG).getBytes()),
                              via: via, why: notes.join('；'), ms: Date.now() - t0 });
  const isImg = r => r.getResponseCode() === 200 && /^image\//.test(String(r.getHeaders()['Content-Type'] || r.getHeaders()['content-type'] || ''));
  // 1) 進階服務「Drive」（資訊清單有開）拿 thumbnailLink
  let link = '';
  try {
    if (typeof Drive !== 'undefined') {
      const f = Drive.Files.get(fileId, { fields: 'thumbnailLink' });
      link = f && f.thumbnailLink || '';
      if (!link) notes.push('進階服務：沒有縮圖連結');
    } else notes.push('進階服務沒開');
  } catch (e) { notes.push('進階服務：' + e.message); }
  // 2) 直接呼叫 Drive API 拿 thumbnailLink
  if (!link) try {
    const res = UrlFetchApp.fetch('https://www.googleapis.com/drive/v3/files/' + encodeURIComponent(fileId) + '?fields=thumbnailLink',
      { headers: auth, muteHttpExceptions: true });
    let meta = {};
    try { meta = JSON.parse(res.getContentText() || '{}'); } catch (e) {}
    link = meta.thumbnailLink || '';
    if (!link) notes.push('Drive API ' + res.getResponseCode() + (meta.error && meta.error.message ? '：' + meta.error.message : '：沒有縮圖連結'));
  } catch (e) { notes.push('Drive API：' + e.message); }
  if (link) try {
    const r = UrlFetchApp.fetch(link.replace(/=s\d+$/, '=s' + px), { headers: auth, muteHttpExceptions: true });
    if (isImg(r)) return jpeg(r, '縮圖');
    notes.push('縮圖連結回應 ' + r.getResponseCode());
  } catch (e) { notes.push('縮圖連結：' + e.message); }
  // 3) 雲端硬碟的縮圖網址（另一個入口）
  try {
    const r = UrlFetchApp.fetch('https://drive.google.com/thumbnail?id=' + encodeURIComponent(fileId) + '&sz=w' + px,
      { headers: auth, muteHttpExceptions: true, followRedirects: true });
    if (isImg(r)) return jpeg(r, '縮圖（第二入口）');
    notes.push('第二入口回應 ' + r.getResponseCode() + ' ' + String(r.getHeaders()['Content-Type'] || ''));
  } catch (e) { notes.push('第二入口：' + e.message); }
  // 4) 備援：直接讀原檔（截圖通常 1～3 MB，慢）
  console.log('apiShot 改讀原檔：' + notes.join('；'));
  let file;
  try { file = DriveApp.getFileById(fileId); }
  catch (e) {
    throw new Error('你還沒有這張截圖的檢視權限（' + notes.join('；') + '；DriveApp：' + e.message + '）。請試算表擁有者在「Aincrad 回報自動化」執行 enableReviewQueue');
  }
  if (file.getSize() > 15 * 1024 * 1024) throw new Error('截圖太大（' + Math.round(file.getSize() / 1048576) + ' MB），請用下面的連結在雲端硬碟開啟（' + notes.join('；') + '）');
  const blob = file.getBlob();
  return { src: 'data:' + (blob.getContentType() || 'image/png') + ';base64,' + Utilities.base64Encode(blob.getBytes()),
           via: '原檔', why: notes.join('；'), ms: Date.now() - t0 };
}

/** 核准或退回一筆。只改「狀態」「審核備註」；別人已經處理過就不覆蓋。 */
function apiDecide(row, id, decision, note) {
  if (decision !== '核准' && decision !== '退回') throw new Error('不明的動作');
  const lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    const sh = sheet_();
    const hdr = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
    const c = n => hdr.indexOf(n) + 1;
    if (String(sh.getRange(row, c(H.ID)).getValue()) !== String(id)) throw new Error('資料位置變了，請按「重新整理」');
    const cur = String(sh.getRange(row, c(H.STATUS)).getValue());
    if (cur && cur !== '待審核') return { ok: false, msg: id + ' 已經被處理過了（目前狀態：' + cur + '），已重新整理' };
    const who = (Session.getActiveUser().getEmail() || '').split('@')[0];
    const text = '審核：' + (who || '?') + (note ? '｜' + String(note).slice(0, 300) : '');
    sh.getRange(row, c(H.NOTE)).setValue(text);
    sh.getRange(row, c(H.STATUS)).setValue(decision);
    SpreadsheetApp.flush();
    return { ok: true, note: text, msg: decision === '核准' ? id + ' 已核准，約 1 分鐘內自動上線' : id + ' 已退回' };
  } finally {
    lock.releaseLock();
  }
}
