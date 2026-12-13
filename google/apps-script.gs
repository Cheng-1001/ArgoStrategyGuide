/**
 * Aincrad 查詢工具：回報表單 → 審核試算表 → 自動上線到 GitHub
 *
 * 這是「獨立」的 Apps Script 專案（在 script.google.com 建立），不要放在試算表裡面，
 * 這樣有試算表編輯權限的審核員看不到 GitHub 金鑰，也改不了這份程式。
 *
 * 需要的指令碼屬性（專案設定 → 指令碼屬性）：
 *   GITHUB_TOKEN  只限 Cheng-1001/ArgoStrategyGuide、Contents 可讀寫的 GitHub 金鑰
 * setup() 會自動寫入：SHEET_ID、FORM_ID
 *
 * 這份程式不解讀回報內容：除了種類、樓層、名稱、截圖之外，其他題目都以「題目名稱：答案」
 * 原封不動送到網站，由網站（index.html 的 normRep）解讀。所以之後新增或調整題目，通常只要改網站。
 */

const CFG = {
  OWNER: 'Cheng-1001',
  REPO: 'ArgoStrategyGuide',
  BRANCH: 'main',
  REPORTS_FILE: 'reports.js',
  PENDING_FILE: 'pending.js',   // 網站「處理中的回報」：只有編號、種類、樓層、送出時間、狀態
  PENDING_REJECT_DAYS: 14,      // 退回的回報在網站上留幾天
  IMG_DIR: 'reports',
  TZ: 'Asia/Taipei',
  TYPES: { '怪物': 'monster', '物品': 'item', '地點': 'place', '配方': 'recipe', '任務追蹤': 'quest', '技能': 'skill', '探索地圖': 'jmap', '建議': 'idea' },
  Q_NICK: '回報者・遊戲內暱稱',   // 選填，會公開顯示在網站上
  Q_JMAP: '探索地圖・壓縮檔',   // 上傳題目，要手動加在「探索地圖」頁（Google 不允許程式建立上傳題目）
  JMAP_MAX_MB: 45,
  // 試算表欄位名稱（前四個是表單題目，後四個是審核用欄位）
  Q_TYPE: '回報種類', Q_FLOOR: '樓層', Q_NAME: '名稱', Q_SHOT: '截圖',   // 樓層、名稱：舊表單第 1 頁的題目（舊回報還在這兩欄）
  // 2026-11-02 起第 1 頁只問暱稱和回報種類，樓層、名稱放在各種類頁的開頭。floor: [題目, 必填]，null＝這個種類不問。
  HEAD: {
    '怪物': { floor: ['怪物・樓層', true], name: ['怪物・名稱', '照遊戲裡的名稱寫，例如 Young Spider'] },
    '物品': { floor: ['物品・樓層', false], name: ['物品・名稱', '照遊戲裡的名稱寫，例如 Leg of a Spider'] },
    '地點': { floor: ['地點・樓層', true], name: ['地點・名稱', '例如 Wolf Valley，可以寫中文'] },
    '配方': { floor: ['配方・樓層', true], name: ['配方・物品名稱', '做出來的物品名稱，例如 Quality Health Potion I'] },
    '任務追蹤': { floor: ['任務・樓層', true], name: ['任務・標題', '任務標題，不含前面的數字，例如 The Truth About the Seal'] },
    '技能': { floor: null, name: ['技能・名稱', '技能名稱原文，例如 Combinaison Brutale'] },
    '探索地圖': { floor: null, name: null },   // 固定第 1 層；貢獻名單用第 1 頁的「回報者・遊戲內暱稱」（2026-11-03 使用者：原本的「探索地圖・貢獻者名稱」和暱稱重複，已刪）
    '建議': { floor: null, name: ['建議・標題', '一句話的標題，例如「地圖可以標記自己的位置」'] }
  },
  C_ID: '回報編號', C_STATUS: '狀態', C_NOTE: '審核備註', C_RESULT: '處理結果',
  C_PREVIEW: '截圖預覽', C_SUMMARY: '內容摘要',   // upgradeSheet() 加的兩欄，只給審核員看，不送到網站
  STATUS: ['待審核', '核准', '退回'],
  SHEET_NAME: '回報'
};

const P = () => PropertiesService.getScriptProperties();
/** 比對題目／欄位名稱用：忽略空白（手動加題目時常多打空白）和不同寫法的中點。 */
const hn_ = s => String(s == null ? '' : s).replace(/[\s\u3000]+/g, '').replace(/[·･‧•⋅]/g, '・');
/** 「處理結果」表示已經完成，不再重做：已上線；探索地圖的舊紀錄「已送去合併」（2026-12 以前，交給 GitHub 合併）；
 *  探索地圖的「已接收」（JM-RECEIPT-STOP-01：原始壓縮檔只留在表單的私人 Drive，不再放到公開的 GitHub Release）。 */
const JMAP_RECEIVED = '已接收';
const done_ = v => /^(已上線|已送去合併|已接收)/.test(String(v || ''));

/** 表單「截圖」頁的說明：教玩家用遊戲內建的 F2 截圖。upgradeSheet() 會把現有表單的說明換成這段。 */
const SHOT_HELP = '用遊戲內建截圖就好：在遊戲裡按 F2（有些筆電要按 Fn+F2）。聊天框會出現「Saved screenshot as ….png」，點檔名可以直接打開。\n檔案在：%APPDATA%\\.Triggers Client\\instances\\Sword Art Online\\screenshots（按 Win+R，貼上這一行按 Enter 就會打開資料夾）。\n按「新增檔案」→「瀏覽」選檔，按住 Ctrl 可以一次選多張（最多 5 張）。不用裁切。\n拍怪物時不要按 F1，F1 會把等級和座標一起藏起來。';

const FORM_DESC = '回報 SAO Minecraft 的怪物、物品、地點、配方、任務追蹤、技能資料，或上傳 JourneyMap 探索地圖。每筆都要附遊戲截圖，審核員核對後會更新到查詢工具網站。工具裡還沒有的也可以回報。';
const FLOOR_HELP = '只填數字，例如 1';
const FLOOR_OPT_HELP = '只填數字。各樓層都拿得到的通用道具（例如藥水、水晶）不用填。';
const NAME_HELP = '照遊戲裡的名稱寫，例如怪物 Young Spider、物品 Leg of a Spider、配方填做出來的物品名稱、任務填任務標題、技能填技能名稱。地點可以寫中文。';
const PLACE_KINDS = ['村鎮', '傳送點', 'NPC', '採集點', '地下城或礦坑', '首領位置', '怪物區', '怪物重生點', '其他'];
const NPC_KINDS = ['鍊金術士', '收購商', '鑰匙鐵匠', '飾品鐵匠', '伐木工', '武器收購商', '旅行商人', '裝備商人', '工具商人', '飾品商人', '神秘商人', '消耗品商人', '武器鐵匠', '防具鐵匠', '金屬錠鐵匠', '材料工匠', '裝備鐵匠', '隱藏飾品鐵匠', '其他'];
const NEW_TYPES = ['配方', '任務追蹤', '技能', '探索地圖', '建議'];   // 建議一定要放最後：它填完直接送出，不經過截圖頁
const NICK_HELP = '選填。填了會顯示在網站上，表示這筆資料是你提供的（上傳探索地圖時也會列在貢獻名單上）；不想公開就留空。請不要填 Google 帳號或真實姓名。';
const JMAP_OLD_NAME = '探索地圖・貢獻者名稱';   // 2026-11-02 加、2026-11-03 刪（和暱稱重複）；upgradeForm 會刪掉，試算表的舊欄位和資料保留
const NUM = () => FormApp.createTextValidation().requireWholeNumber().setHelpText('只填數字').build();
/** 座標題（4 題，題目名稱不變）：只收 X、Z 兩個整數，中間用逗號、頓號或空白隔開（2026-12-12 站長）。
 *  多填高度 Y、填文字會在送出前擋下。玩家填對的「505,1408」仍會被試算表轉成數字 5051408，由 keepCoordText_ 寫回原文。網站和審核頁都取前兩個數字當 X、Z，這個格式兩邊都讀得對。 */
const COORD_TITLES = ['怪物・座標 x, z', '物品・座標 x, z', '地點・座標 x, z', '任務・座標 x, z'];
const COORD_RE = '^\\s*-?\\d+\\s*(?:[,，、]\\s*|\\s+)-?\\d+\\s*$';
const COORD_VAL = () => FormApp.createTextValidation().requireTextMatchesPattern(COORD_RE)
  .setHelpText('請填 X 和 Z 兩個數字，中間用逗號隔開，例如 505, 1408（不用填高度 Y）').build();
const FLOOR_VAL = () => FormApp.createTextValidation().requireNumberBetween(1, 100).setHelpText('請填 1 到 100 的數字').build();
/** 所有種類頁的樓層、名稱題目（摘要和送到網站的原始欄位都略過它們，因為已經是 floor、name）。 */
const HEAD_TITLES = Object.keys(CFG.HEAD).reduce((a, k) => a.concat([CFG.HEAD[k].floor, CFG.HEAD[k].name].filter(Boolean).map(x => x[0])), []);

/** 一列回報的樓層和名稱：先看這個種類頁的題目，沒有再看舊表單第 1 頁的「樓層」「名稱」。get(題目) 回傳那一欄的文字。 */
function headOf_(get, typeLabel) {
  const h = CFG.HEAD[typeLabel] || {};
  let floor = parseInt((h.floor && get(h.floor[0])) || get(CFG.Q_FLOOR), 10) || null;
  let name = (h.name && get(h.name[0])) || get(CFG.Q_NAME);
  if (typeLabel === '探索地圖') { floor = 1; name = name || '探索地圖'; }
  return { floor: floor, name: name, needFloor: !!(h.floor && h.floor[1]), needName: typeLabel !== '探索地圖' };
}

/** 種類頁開頭的樓層、名稱題目（新增在表單最後面，呼叫的人再搬到定位）。 */
function addHead_(form, typeLabel) {
  const h = CFG.HEAD[typeLabel];
  return [h.floor && addHeadQ_(form, h.floor, true), h.name && addHeadQ_(form, h.name, false)].filter(Boolean);
}
function addHeadQ_(form, q, isFloor) {
  if (isFloor) return form.addTextItem().setTitle(q[0]).setRequired(q[1]).setHelpText(q[1] ? FLOOR_HELP : FLOOR_OPT_HELP).setValidation(FLOOR_VAL());
  return form.addTextItem().setTitle(q[0]).setRequired(true).setHelpText(q[1]);
}

/** 地點頁在座標後面多的三題。 */
function addPlaceExtras_(form) {
  return [
    form.addListItem().setTitle('地點・在地下嗎').setChoiceValues(['不確定', '地面', '地下（要從入口走下去）']),
    form.addTextItem().setTitle('地點・傳送選單名稱').setHelpText('種類是「傳送點」才填：遊戲傳送選單上顯示的名稱，照抄原文，例如 Vallée des Loups'),
    form.addListItem().setTitle('地點・NPC 類別').setHelpText('種類是「NPC」才填').setChoiceValues(NPC_KINDS)
  ];
}

/** 各種類頁的說明（upgradeForm 會把現有表單的說明換成這些）。 */
const PAGE_HELP = {
  '怪物': '野外截圖才看得到等級（名字上方的 LV）；圖鑑（Codex）截圖看得到編號、區域、掉落機率，但沒有等級。',
  '物品': '各樓層都拿得到的通用道具（例如藥水、水晶）「樓層」不用填。',
  '地點': '',
  '配方': '打開 NPC 的製作或購買選單，點到那個物品按 F2 截圖（要看得到材料、數量、費用、時間）。',
  '任務追蹤': '任務追蹤畫面（右側 Tracked quest）或任務選單按 F2 截圖。',
  '技能': '打開技能選單，點到那個技能按 F2 截圖。技能和樓層無關，不用填樓層。',
  '探索地圖': '上傳 JourneyMap 記錄的地圖，不用截圖、不用等審核。因應第 1 層雪地地圖更新，網站目前暫停探索地圖的自動合併，以避免不同樓層的圖資發生錯誤合併；仍可正常提交，收到的資料會保留，等修正和驗證完成後再處理，目前沒有確定的恢復時間。合併後第 1 頁填的暱稱和貢獻比例會列在網站探索地圖的貢獻名單上（沒填暱稱就顯示「未具名玩家」）。\n' +
    '1. 到查詢工具網站「協作區 → 攻略資料維護」，用「打包探索地圖」選 JourneyMap 的 mp 資料夾，它會自動找出第 1 層、只留網站還沒有的區域，下載壓縮檔。\n' +
    '2. 把壓縮檔上傳到下面的「探索地圖・壓縮檔」，送出。\n' +
    '結果（合併了多少、或為什麼沒合併）會顯示在網站協作區的「已收錄」。',
  '建議': '對查詢工具網站的建議：想要的新功能、版面或操作上的改善、任何讓攻略更好用的想法。不用截圖，填完直接送出。\n' +
    '審核員看過後會公開在網站「協作區 → 問題回報及建議」，你的 Google 帳號不會公開。'
};

/** 新種類的分頁，每頁一個函式。回傳那一頁的分頁。 */
const PAGE_BUILDERS = {
  '配方': form => {
  const pg = form.addPageBreakItem().setTitle('配方')
    .setHelpText(PAGE_HELP['配方']);
  addHead_(form, '配方');
  form.addTextItem().setTitle('配方・NPC').setRequired(true).setHelpText('製作選單上方的 NPC 名稱，照抄原文，例如 Bandit Accessories');
  form.addListItem().setTitle('配方・分類').setChoiceValues(['武器', '防具', '飾品', '藥水', '鑰匙', '其他']);
  form.addParagraphTextItem().setTitle('配方・材料').setRequired(true).setHelpText('一行一個「名稱 數量」，例如：\nShark Shell 8\nBirch String 1');
  form.addTextItem().setTitle('配方・費用 Col').setHelpText('免費寫 0').setValidation(NUM());
  form.addTextItem().setTitle('配方・製作時間（秒）').setValidation(NUM());
  form.addTextItem().setTitle('配方・需求等級').setValidation(NUM());
  form.addListItem().setTitle('配方・稀有度').setChoiceValues(['不確定', '普通', '稀有', '史詩', '傳說']);
  form.addParagraphTextItem().setTitle('配方・備註');
  return pg;
  },
  '任務追蹤': form => {
  const pg = form.addPageBreakItem().setTitle('任務追蹤')
    .setHelpText(PAGE_HELP['任務追蹤']);
  addHead_(form, '任務追蹤');
  form.addListItem().setTitle('任務・種類').setRequired(true).setChoiceValues(['主線', '支線']);
  form.addTextItem().setTitle('任務・編號').setHelpText('追蹤畫面上任務標題前面的數字，例如「24. The Truth About the Seal」就填 24').setValidation(NUM());
  form.addParagraphTextItem().setTitle('任務・目前步驟').setHelpText('照抄追蹤畫面上的步驟原文，例如 Speak with Catherine to continue the main story');
  form.addTextItem().setTitle('任務・NPC');
  form.addTextItem().setTitle('任務・座標 x, z').setHelpText('步驟目標的位置（小地圖座標），例如 2382, 2415').setValidation(COORD_VAL());
  form.addTextItem().setTitle('任務・獎勵');
  form.addParagraphTextItem().setTitle('任務・備註');
  return pg;
  },
  '技能': form => {
  const pg = form.addPageBreakItem().setTitle('技能')
    .setHelpText(PAGE_HELP['技能']);
  addHead_(form, '技能');
  form.addListItem().setTitle('技能・職業').setRequired(true).setChoiceValues(['Guerrier', 'Assassin', 'Mage', 'Shaman', 'Archer', 'Martial Artist']);
  form.addListItem().setTitle('技能・主動或被動').setChoiceValues(['不確定', '主動', '被動']);
  form.addTextItem().setTitle('技能・解鎖等級').setValidation(NUM());
  form.addParagraphTextItem().setTitle('技能・說明原文').setHelpText('照抄遊戲裡的技能說明');
  form.addTextItem().setTitle('技能・冷卻或消耗').setHelpText('例如 冷卻 12 秒、魔力 30');
  form.addParagraphTextItem().setTitle('技能・備註');
  return pg;
  },
  '探索地圖': form => {
  const pg = form.addPageBreakItem().setTitle('探索地圖').setHelpText(PAGE_HELP['探索地圖']);
  form.addParagraphTextItem().setTitle('探索地圖・說明').setHelpText('例如這次新探索的地方（可不填）');
  return pg;
  },
  '建議': form => {
  const pg = form.addPageBreakItem().setTitle('建議').setHelpText(PAGE_HELP['建議']);
  addHead_(form, '建議');
  form.addParagraphTextItem().setTitle('建議・內容').setRequired(true).setHelpText('想要什麼、在哪裡、為什麼有幫助');
  form.addTextItem().setTitle('建議・相關頁面').setHelpText('例如 地圖、圖鑑、任務、配方（可不填）');
  return pg;
  }
};

/** 建立所有新種類的分頁（setup 用）。回傳 {種類: 分頁}。 */
function addNewPages_(form) {
  const pages = {};
  NEW_TYPES.forEach(n => { pages[n] = PAGE_BUILDERS[n](form); });
  return pages;
}

/**
 * 更新「已經建立好」的表單：加入配方、任務追蹤、技能三頁，地點頁多三題、種類多「傳送點」「怪物區」。
 * 只要執行一次；重複執行也不會重複新增。舊題目和已收到的回報都不會動。
 */
function upgradeForm() {
  const form = FormApp.openById(P().getProperty('FORM_ID'));
  const items = () => form.getItems();
  const byTitle = (t, type) => items().find(i => i.getTitle() === t && (!type || i.getType() === type));
  const shot = byTitle(CFG.Q_SHOT, FormApp.ItemType.PAGE_BREAK);
  if (!shot) throw new Error('找不到「截圖」分頁');
  const typeQ = byTitle(CFG.Q_TYPE, FormApp.ItemType.MULTIPLE_CHOICE);
  if (!typeQ) throw new Error('找不到「回報種類」題目');
  form.setDescription(FORM_DESC);
  // 第 1 頁：選填的遊戲內暱稱，放在「回報種類」前面
  if (!byTitle(CFG.Q_NICK)) form.addTextItem().setTitle(CFG.Q_NICK).setHelpText(NICK_HELP);
  const nick = byTitle(CFG.Q_NICK);
  if (nick.getIndex() > typeQ.getIndex()) form.moveItem(nick.getIndex(), typeQ.getIndex());

  // 地點頁：種類選項、三個新題目放在座標後面
  const kind = byTitle('地點・種類', FormApp.ItemType.LIST);
  if (kind) kind.asListItem().setChoiceValues(PLACE_KINDS);
  if (!byTitle('地點・在地下嗎')) {
    const coords = byTitle('地點・座標 x, z');
    const added = addPlaceExtras_(form);
    let at = coords ? coords.getIndex() + 1 : shot.getIndex();
    added.forEach(it => { form.moveItem(it.getIndex(), at); at++; });
  }

  // 新種類的頁面依序放在截圖頁前面；已經有的頁面不重複新增
  const pages = {};
  NEW_TYPES.forEach(n => {
    const have = byTitle(n, FormApp.ItemType.PAGE_BREAK);
    if (have) { pages[n] = have.asPageBreakItem(); return; }
    const before = items().length;
    pages[n] = PAGE_BUILDERS[n](form);
    const created = items().slice(before);   // 新增的題目都在最後面，依序搬到截圖頁前面
    created.forEach(it => form.moveItem(it.getIndex(), byTitle(CFG.Q_SHOT, FormApp.ItemType.PAGE_BREAK).getIndex()));
  });
  const pShot = byTitle(CFG.Q_SHOT, FormApp.ItemType.PAGE_BREAK).asPageBreakItem();
  NEW_TYPES.forEach(n => pages[n].setGoToPage(pShot));   // 前一頁（地點、配方、任務追蹤…）填完 → 截圖頁
  pShot.setGoToPage(FormApp.PageNavigationType.SUBMIT);   // 截圖頁前面一頁是「建議」：建議填完直接送出，不用截圖
  pages['建議'].setGoToPage(FormApp.PageNavigationType.SUBMIT);   // 建議頁前面一頁是「探索地圖」：填完直接送出，不用截圖

  // 樓層、名稱搬到各種類頁的開頭（2026-11-02）；舊的第 1 頁題目刪掉（試算表裡的舊欄位和資料會留著）
  Object.keys(CFG.HEAD).forEach(n => {
    const h = CFG.HEAD[n];
    [[h.floor, true], [h.name, false]].filter(x => x[0]).forEach(([q, isFloor], k) => {
      if (byTitle(q[0])) return;
      const it = addHeadQ_(form, q, isFloor);
      form.moveItem(it.getIndex(), byTitle(n, FormApp.ItemType.PAGE_BREAK).getIndex() + 1 + k);
    });
    const pb = byTitle(n, FormApp.ItemType.PAGE_BREAK);
    if (pb && PAGE_HELP[n] !== undefined) pb.asPageBreakItem().setHelpText(PAGE_HELP[n]);
  });
  [CFG.Q_FLOOR, CFG.Q_NAME, JMAP_OLD_NAME].forEach(t => { const it = byTitle(t, FormApp.ItemType.TEXT); if (it) form.deleteItem(it); });
  // 座標題加格式檢查（題目名稱不變；重複執行只是再設一次）
  COORD_TITLES.forEach(t => { const it = byTitle(t, FormApp.ItemType.TEXT); if (it) it.asTextItem().setValidation(COORD_VAL()); });

  // 回報種類：保留原本三個選項的跳頁，再加三個新的
  const mc = typeQ.asMultipleChoiceItem();
  const old = {};
  mc.getChoices().forEach(c => { old[c.getValue()] = c.getGotoPage(); });
  const pageOf = n => old[n] || byTitle(n, FormApp.ItemType.PAGE_BREAK).asPageBreakItem();
  mc.setChoices(['怪物', '物品', '地點'].concat(NEW_TYPES).map(n => mc.createChoice(n, pageOf(n))));
  Logger.log('表單已更新：回報種類 ' + mc.getChoices().map(c => c.getValue()).join('、') + '；共 ' + items().length + ' 題');
  publishFormConfig_(form);
  if (!byTitle(CFG.Q_JMAP)) Logger.log('還要手動在「探索地圖」頁加上傳題目「' + CFG.Q_JMAP + '」，步驟在 SETUP.md。');
}

/* ===================== 一次性設定 ===================== */

function setup() {
  if (P().getProperty('SHEET_ID')) throw new Error('已經設定過了。要重新設定，請先到「專案設定 → 指令碼屬性」刪掉 SHEET_ID 和 FORM_ID。');

  const form = FormApp.create('Aincrad 查詢工具・資料回報');
  form.setDescription(FORM_DESC)
    .setCollectEmail(false).setAllowResponseEdits(false).setProgressBar(true)
    .setConfirmationMessage('收到了，謝謝！審核員核對截圖後，資料會自動更新到查詢工具網站。');

  // 第 1 頁：暱稱和回報種類（樓層、名稱在各種類頁的開頭）
  form.addTextItem().setTitle(CFG.Q_NICK).setHelpText(NICK_HELP);
  const type = form.addMultipleChoiceItem().setTitle(CFG.Q_TYPE).setRequired(true);

  // 怪物
  const pMon = form.addPageBreakItem().setTitle('怪物').setHelpText(PAGE_HELP['怪物']);
  addHead_(form, '怪物');
  form.addMultipleChoiceItem().setTitle('怪物・截圖種類').setRequired(true)
    .setChoiceValues(['野外截圖（看得到等級和座標）', '圖鑑截圖（Codex）', '兩種都有']);
  form.addTextItem().setTitle('怪物・等級').setHelpText('只填數字；每隻怪物只有一個等級。圖鑑截圖不用填。')
    .setValidation(FormApp.createTextValidation().requireWholeNumber().setHelpText('只填數字').build());
  form.addTextItem().setTitle('怪物・座標 x, z').setHelpText('截圖時小地圖上的座標，例如 1340, 3569').setValidation(COORD_VAL());
  form.addTextItem().setTitle('怪物・圖鑑編號').setHelpText('圖鑑截圖才填，例如 #012');
  form.addTextItem().setTitle('怪物・圖鑑區域').setHelpText('圖鑑截圖才填，例如 Forêts du 1er Palier');
  form.addListItem().setTitle('怪物・類型').setChoiceValues(['不確定', '一般怪物', '小首領', '首領']);
  form.addListItem().setTitle('怪物・行為').setChoiceValues(['不確定', '主動攻擊（看到就打）', '中立（被打才還手）', '被動（不會攻擊）']);
  form.addParagraphTextItem().setTitle('怪物・掉落物和機率').setHelpText('一行一個，例如：\nWolf Fangs 100%\nWolf Fur 100%\n還沒解鎖的寫 ??? 3%');
  form.addParagraphTextItem().setTitle('怪物・圖鑑描述或 LOCATION HINT').setHelpText('照抄原文即可');
  form.addParagraphTextItem().setTitle('怪物・備註');

  // 物品
  const pItem = form.addPageBreakItem().setTitle('物品').setHelpText(PAGE_HELP['物品']);
  addHead_(form, '物品');
  form.addListItem().setTitle('物品・怎麼拿到的').setRequired(true).setChoiceValues(['怪物掉落', '採集', '任務獎勵', '商店購買', '合成或鍛造', '其他']);
  form.addTextItem().setTitle('物品・來源').setHelpText('怪物名稱、NPC 或地點');
  form.addTextItem().setTitle('物品・座標 x, z').setValidation(COORD_VAL());
  form.addParagraphTextItem().setTitle('物品・備註').setHelpText('例如數值、用途、合成配方、價格');

  // 地點
  const pPlace = form.addPageBreakItem().setTitle('地點');
  addHead_(form, '地點');
  form.addListItem().setTitle('地點・種類').setRequired(true).setChoiceValues(PLACE_KINDS);
  form.addTextItem().setTitle('地點・座標 x, z').setRequired(true).setHelpText('小地圖上的座標，例如 4309, 3697').setValidation(COORD_VAL());
  addPlaceExtras_(form);
  form.addParagraphTextItem().setTitle('地點・說明');

  // 配方、任務追蹤、技能
  const extra = addNewPages_(form);

  // 截圖（上傳題目要手動加在這一頁，Google 不允許程式建立上傳題目）
  const pShot = form.addPageBreakItem().setTitle('截圖').setHelpText(SHOT_HELP);

  type.setChoices([type.createChoice('怪物', pMon), type.createChoice('物品', pItem), type.createChoice('地點', pPlace)]
    .concat(NEW_TYPES.map(n => type.createChoice(n, extra[n]))));
  // 每個種類的頁面填完都跳到截圖頁：「下一個分頁」的 setGoToPage 決定前一頁填完要去哪裡
  [pItem, pPlace].concat(NEW_TYPES.map(n => extra[n])).forEach(pb => pb.setGoToPage(pShot));
  pShot.setGoToPage(FormApp.PageNavigationType.SUBMIT);   // 截圖頁前面是「建議」頁：建議填完直接送出
  extra['建議'].setGoToPage(FormApp.PageNavigationType.SUBMIT);   // 建議頁前面是「探索地圖」頁：填完直接送出，不用截圖

  // 試算表
  const ss = SpreadsheetApp.create('Aincrad 查詢工具・回報審核');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
  SpreadsheetApp.flush();
  Utilities.sleep(3000);
  const sh = ss.getSheets().find(s => s.getFormUrl()) || ss.getSheets()[0];
  if (sh.getLastColumn() < 3) throw new Error('試算表還沒出現表單欄位，請等一分鐘後到「專案設定 → 指令碼屬性」刪掉 SHEET_ID、FORM_ID（若有），刪除剛建立的表單和試算表，再執行一次 setup');
  sh.setName(CFG.SHEET_NAME);
  ss.getSheets().forEach(s => { if (s.getSheetId() !== sh.getSheetId() && s.getLastRow() === 0 && ss.getSheets().length > 1) ss.deleteSheet(s); });
  const last = sh.getLastColumn();
  sh.getRange(1, last + 1, 1, 4).setValues([[CFG.C_ID, CFG.C_STATUS, CFG.C_NOTE, CFG.C_RESULT]]).setFontWeight('bold').setBackground('#fff2cc');
  sh.setFrozenRows(1);
  applySheetRules_(sh);

  const prefill = prefillUrl_(form);

  P().setProperties({ SHEET_ID: ss.getId(), FORM_ID: form.getId() });
  ScriptApp.newTrigger('onReportSubmit').forSpreadsheet(ss).onFormSubmit().create();
  ScriptApp.newTrigger('onReviewEdit').forSpreadsheet(ss).onEdit().create();

  const info = ss.insertSheet('設定資訊');
  info.getRange(1, 1, 5, 2).setValues([
    ['表單（給玩家填）', form.getPublishedUrl()],
    ['表單（編輯）', form.getEditUrl()],
    ['預先填好樓層的網址（交給 Claude）', prefill],
    ['試算表', ss.getUrl()],
    ['說明', '審核員只能改「狀態」和「審核備註」兩欄。把狀態改成「核准」就會自動上線。']
  ]);
  info.autoResizeColumns(1, 1);
  Logger.log('表單（編輯）：' + form.getEditUrl());
  Logger.log('試算表：' + ss.getUrl());
  Logger.log('預先填好樓層的網址（交給 Claude）：' + prefill);
}

/**
 * 網站「填寫回報表單」按鈕用的網址：各種類頁的必填樓層題目都先填好目前樓層（網站把 {floor} 換成樓層）。
 * 物品的樓層是選填（通用道具不填），所以不預填。
 */
function prefillUrl_(form) {
  const r = form.createResponse();
  const texts = form.getItems(FormApp.ItemType.TEXT);
  let n = 0;
  Object.keys(CFG.HEAD).forEach(k => {
    const f = CFG.HEAD[k].floor;
    if (!f || !f[1]) return;
    const it = texts.find(i => i.getTitle() === f[0]);
    if (it) { r.withItemResponse(it.asTextItem().createResponse('1')); n++; }
  });
  if (!n) {   // 舊表單：第 1 頁的「樓層」
    const old = texts.find(i => i.getTitle() === CFG.Q_FLOOR);
    if (!old) return '';
    r.withItemResponse(old.asTextItem().createResponse('1'));
  }
  return r.toPrefilledUrl().replace(/=1(?=&|$)/g, '={floor}');
}

/** 把預填網址寫到 GitHub 的 formcfg.js，網站的「填寫回報表單」按鈕會自動用新網址（不用再手動交給 Claude）。 */
function publishFormConfig_(form) {
  const url = prefillUrl_(form);
  if (!url) return;
  try {
    const info = SpreadsheetApp.openById(P().getProperty('SHEET_ID')).getSheetByName('設定資訊');
    if (info) info.getRange(3, 1, 1, 2).setValues([['預先填好樓層的網址（已自動寫到網站）', url]]);
  } catch (e) { /* 設定資訊分頁不在也沒關係 */ }
  const text = '// 回報表單的預填網址（{floor} 會換成目前樓層）。Google Apps Script 的 upgradeForm 自動產生，不要手改。\n'
    + 'window.SAO_FORM = ' + JSON.stringify({ prefill: url, updated: Utilities.formatDate(new Date(), CFG.TZ, 'yyyy-MM-dd HH:mm') }, null, 1) + ';\n';
  try {
    putFile_('formcfg.js', Utilities.base64Encode(text, Utilities.Charset.UTF_8), '回報表單：更新預填網址');
    Logger.log('網站的表單網址已更新（formcfg.js）：' + url);
  } catch (e) {
    Logger.log('formcfg.js 沒有寫成（' + e.message + '），請把這個網址交給 Claude：' + url);
  }
}

/** 補做 setup 沒完成的部分：自動處理（觸發器）、「設定資訊」分頁、三個網址。可以重複執行，不會重複建立。 */
function repair() {
  const props = P().getProperties();
  if (!props.SHEET_ID || !props.FORM_ID) throw new Error('找不到表單或試算表的記錄，請把執行記錄截圖給 Claude');
  const ss = SpreadsheetApp.openById(props.SHEET_ID);
  const form = FormApp.openById(props.FORM_ID);
  const have = ScriptApp.getProjectTriggers().map(t => t.getHandlerFunction());
  if (have.indexOf('onReportSubmit') < 0) ScriptApp.newTrigger('onReportSubmit').forSpreadsheet(ss).onFormSubmit().create();
  if (have.indexOf('onReviewEdit') < 0) ScriptApp.newTrigger('onReviewEdit').forSpreadsheet(ss).onEdit().create();
  const prefill = prefillUrl_(form) || '（找不到樓層題目）';
  const info = ss.getSheetByName('設定資訊') || ss.insertSheet('設定資訊');
  info.getRange(1, 1, 5, 2).setValues([
    ['表單（給玩家填）', form.getPublishedUrl()],
    ['表單（編輯）', form.getEditUrl()],
    ['預先填好樓層的網址（交給 Claude）', prefill],
    ['試算表', ss.getUrl()],
    ['說明', '審核員只能改「狀態」和「審核備註」兩欄。把狀態改成「核准」就會自動上線。']
  ]);
  info.autoResizeColumns(1, 1);
  Logger.log('自動處理（觸發器）：' + ScriptApp.getProjectTriggers().map(t => t.getHandlerFunction()).join('、'));
  Logger.log('表單（編輯）：' + form.getEditUrl());
  Logger.log('試算表：' + ss.getUrl());
  Logger.log('預先填好樓層的網址（交給 Claude）：' + prefill);
}

/** 狀態下拉選單 + 保護：審核員只能改「狀態」「審核備註」。上傳題目加好之後要再執行一次。 */
function applySheetRules_(sh) {
  const col = headers_(sh);
  const maxRows = sh.getMaxRows();
  const st = sh.getRange(2, col[CFG.C_STATUS], maxRows - 1, 1);
  st.setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(CFG.STATUS, true).setAllowInvalid(false).build());
  sh.getProtections(SpreadsheetApp.ProtectionType.SHEET).forEach(p => p.remove());
  const prot = sh.protect().setDescription('審核員只能改狀態和審核備註');
  prot.setUnprotectedRanges([st, sh.getRange(2, col[CFG.C_NOTE], maxRows - 1, 1)]);
  prot.removeEditors(prot.getEditors());
  prot.addEditor(Session.getEffectiveUser());
  if (prot.canDomainEdit()) prot.setDomainEdit(false);
}

/** 加好「截圖」上傳題目後執行：檢查欄位並重新套用保護。 */
function checkSetup() {
  const sh = sheet_();
  const col = headers_(sh);
  const miss = [CFG.Q_TYPE, CFG.Q_SHOT, CFG.C_ID, CFG.C_STATUS, CFG.C_NOTE, CFG.C_RESULT].filter(h => !col[h]);
  applySheetRules_(sh);
  if (!P().getProperty('GITHUB_TOKEN')) miss.push('指令碼屬性 GITHUB_TOKEN');
  else gh_('GET', ''); // 金鑰無效會在這裡報錯
  if (miss.length) throw new Error('還缺：' + miss.join('、'));
  Logger.log('設定都正確。');
}

/* ===================== 觸發器 ===================== */

function onReportSubmit(e) {
  const sh = e.range.getSheet();
  const row = e.range.getRow();
  const col = headers_(sh);
  sh.getRange(row, col[CFG.C_ID]).setValue('R' + String(row - 1).padStart(4, '0'));
  sh.getRange(row, col[CFG.C_STATUS]).setValue('待審核');
  try { keepCoordText_(sh, row); } catch (err) { console.warn('keepCoordText_: ' + err.message); }
  if (col[CFG.C_PREVIEW]) { try { decorateRow_(sh, row); } catch (err) { console.warn('decorateRow_: ' + err.message); } }
  // 探索地圖不用人工審核：審核員看不出 zip 裡是哪個世界。暫停自動合併期間只收件（原始壓縮檔留在私人 Drive），由站長之後處理
  if (CFG.TYPES[String(sh.getRange(row, col[CFG.Q_TYPE]).getValue()).trim()] === 'jmap') {
    sh.getRange(row, col[CFG.C_STATUS]).setValue('核准');
    sh.getRange(row, col[CFG.C_NOTE]).setValue('自動收件：探索地圖目前暫停自動合併，資料保留待處理');
    publishRow_(sh, row);
  }
  syncPending_();
}

/** 座標題寫回玩家打的原文（2026-12-12 站長）：試算表收到「505,1408」會把逗號當成千位分隔、存成數字 5051408（R0019～R0025）。
 *  只處理被轉成數字的座標格：依時間戳記（前後 5 秒）找表單裡的回答，把數字以外的字拿掉後和儲存格相同才算同一份；
 *  找到的回答都寫一樣的原文才寫回（先把那一格設成純文字）。找不到、對不上、有兩種寫法就不動，審核頁仍會推測拆法。 */
function keepCoordText_(sh, row) {
  const hdr = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
  const cols = COORD_TITLES.map(t => [t, hdr.findIndex(h => hn_(h) === hn_(t)) + 1])
    .filter(x => x[1] > 0 && typeof sh.getRange(row, x[1]).getValue() === 'number');
  if (!cols.length) return;
  const ts = sh.getRange(row, 1).getValue();
  if (Object.prototype.toString.call(ts) !== '[object Date]') return;
  const dig = v => String(v).replace(/[^\d-]/g, '');
  const form = FormApp.openById(P().getProperty('FORM_ID'));
  const ans = form.getResponses(new Date(ts.getTime() - 5000)).filter(r => Math.abs(r.getTimestamp().getTime() - ts.getTime()) <= 5000)
    .map(r => { const o = {}; r.getItemResponses().forEach(ir => { o[hn_(ir.getItem().getTitle())] = String(ir.getResponse()); }); return o; });
  cols.forEach(([t, c]) => {
    const cell = sh.getRange(row, c), d = dig(cell.getValue());
    const hit = ans.map(o => o[hn_(t)]).filter(a => a != null && dig(a) === d);
    if (!hit.length || hit.some(a => a !== hit[0])) { console.warn('keepCoordText_：' + t + ' 找不到唯一的表單原文，維持原樣'); return; }
    cell.setNumberFormat('@').setValue(hit[0].trim());
  });
}

function onReviewEdit(e) {
  const sh = e.range.getSheet();
  if (sh.getName() !== CFG.SHEET_NAME || e.range.getNumRows() !== 1) return;
  const col = headers_(sh);
  if (e.range.getColumn() !== col[CFG.C_STATUS] || e.range.getRow() < 2) return;
  const v = String(e.range.getValue());
  const row = e.range.getRow();
  if (v === '核准') publishRow_(sh, row);
  else if (v === '退回') sh.getRange(row, col[CFG.C_RESULT]).setValue(rejectText_());
  syncPending_();
}

/** 手動重試：處理所有「核准」但還沒成功上線的列（在編輯器選這個函式按「執行」）。 */
function retryApproved() {
  const sh = sheet_();
  const col = headers_(sh);
  const n = sh.getLastRow();
  for (let r = 2; r <= n; r++) {
    const st = sh.getRange(r, col[CFG.C_STATUS]).getValue();
    const res = String(sh.getRange(r, col[CFG.C_RESULT]).getValue());
    if (st === '核准' && !done_(res)) publishRow_(sh, r);
  }
  syncPending_();
}

/* ===================== 網站上的「處理中的回報」 ===================== */

const rejectText_ = () => '已退回，不會上線 ' + Utilities.formatDate(new Date(), CFG.TZ, 'yyyy-MM-dd');

/** 表單的時間戳記（Date 或「2026/11/01 0:20」這種文字）→ yyyy-MM-dd HH:mm（玩家用送出時間認出自己的回報） */
function stamp_(v) {
  if (v instanceof Date) return Utilities.formatDate(v, CFG.TZ, 'yyyy-MM-dd HH:mm');
  const m = String(v || '').match(/(\d{4})[\/-](\d{1,2})[\/-](\d{1,2})(?:\D+(\d{1,2}):(\d{2}))?/);
  if (!m) return '';
  return m[1] + '-' + m[2].padStart(2, '0') + '-' + m[3].padStart(2, '0') + (m[4] ? ' ' + m[4].padStart(2, '0') + ':' + m[5] : '');
}

/**
 * 從試算表整理出還沒上線的回報。為了不公開沒審核過的文字，只放：
 * 回報編號、種類、樓層、送出時間、狀態（pending 待審核／approved 已核准、上線中／error 核准但上線出錯／rejected 退回）。
 * 不放名稱、內容、暱稱、截圖、審核備註（備註裡有審核員帳號）。已上線的不列（網站的「已收錄」會顯示）。
 */
function pendingList_(sh, now) {
  const col = headers_(sh);
  const n = sh.getLastRow();
  if (n < 2) return [];
  const t = (now || new Date()).getTime();
  const vals = sh.getRange(2, 1, n - 1, sh.getLastColumn()).getValues();
  const out = [];
  vals.forEach(v => {
    const at = h => col[h] ? v[col[h] - 1] : '';
    const id = String(at(CFG.C_ID)).trim();
    if (!/^R\d+$/.test(id)) return;
    const st = String(at(CFG.C_STATUS)).trim(), res = String(at(CFG.C_RESULT)).trim();
    const tl = String(at(CFG.Q_TYPE)).trim();
    const e = { id: id, type: CFG.TYPES[tl] || 'other', floor: headOf_(h => String(at(h)).trim(), tl).floor, date: stamp_(v[0]) };
    if (st === '退回') {
      const m = res.match(/\d{4}-\d{2}-\d{2}/);
      e.rdate = m ? m[0] : e.date.slice(0, 10);
      if (!e.rdate || t - new Date(e.rdate + 'T00:00:00+08:00').getTime() > CFG.PENDING_REJECT_DAYS * 864e5) return;
      e.status = 'rejected';
    } else if (st === '核准') {
      if (done_(res)) return;
      e.status = /^錯誤/.test(res) ? 'error' : 'approved';
    } else e.status = 'pending';
    out.push(e);
  });
  return out;
}

/** 有變動才寫進 GitHub 的 pending.js（每分鐘的 processQueue 也會呼叫，沒變就不會產生 commit）。失敗不影響審核流程。 */
function syncPending_() {
  try {
    const list = pendingList_(sheet_());
    const json = JSON.stringify(list);
    const sig = Utilities.base64Encode(Utilities.computeDigest(Utilities.DigestAlgorithm.MD5, json, Utilities.Charset.UTF_8));
    if (P().getProperty('PENDING_SIG') === sig) return;
    const text = '// 處理中的玩家回報。Google Apps Script 自動產生，不要手改。\n'
      + '// 只公開回報編號、種類、樓層、送出時間、狀態；名稱和內容要等審核員核准後，才會出現在 reports.js。\n'
      + 'window.SAO_PENDING = ' + JSON.stringify({ updated: Utilities.formatDate(new Date(), CFG.TZ, 'yyyy-MM-dd HH:mm'), list: list }, null, 1) + ';\n';
    for (let attempt = 0; ; attempt++) {
      try { putFile_(CFG.PENDING_FILE, Utilities.base64Encode(text, Utilities.Charset.UTF_8), '處理中的回報：' + list.length + ' 則'); break; }
      catch (e) { if ((e.code === 409 || e.code === 422) && attempt < 2) { Utilities.sleep(1500); continue; } throw e; }
    }
    P().setProperty('PENDING_SIG', sig);
  } catch (err) {
    console.warn('syncPending_: ' + err.message);
  }
}

/** 手動更新網站上的「處理中的回報」（第一次設定時在編輯器選這個函式按「執行」）。 */
function syncPending() {
  P().deleteProperty('PENDING_SIG');
  syncPending_();
  Logger.log('已更新 ' + CFG.PENDING_FILE + '：' + pendingList_(sheet_()).length + ' 則處理中的回報。');
}

/* ===================== 審核網頁用的佇列 ===================== */

/**
 * 審核網頁（另一個專案，見 SETUP.md「審核網頁」）只會把「狀態」改成核准／退回；
 * 用程式改儲存格不會觸發 onReviewEdit，所以由這個函式每分鐘把「核准但還沒處理」的列送上線。
 * 「處理結果」已經有字（已上線、錯誤…）的列不會重做；錯誤修好後照舊執行 retryApproved。
 */
function processQueue() {
  const sh = sheet_();
  const col = headers_(sh);
  const n = sh.getLastRow();
  if (n < 2) return;
  const vals = sh.getRange(2, 1, n - 1, sh.getLastColumn()).getValues();
  vals.forEach((v, i) => {
    const st = String(v[col[CFG.C_STATUS] - 1]);
    const res = String(v[col[CFG.C_RESULT] - 1]).trim();
    if (res) return;
    if (st === '核准') publishRow_(sh, i + 2);
    else if (st === '退回') sh.getRange(i + 2, col[CFG.C_RESULT]).setValue(rejectText_());
  });
  syncPending_();
}

/**
 * 啟用審核網頁：① 建立每分鐘執行 processQueue 的觸發器（只建一次）；
 * ② 把表單的截圖資料夾以「檢視者」分享給試算表的所有編輯者，審核網頁才看得到截圖。
 * 之後新增審核員：先在試算表「共用」加他為編輯者，再執行一次這個函式。
 */
function enableReviewQueue() {
  if (!ScriptApp.getProjectTriggers().some(t => t.getHandlerFunction() === 'processQueue')) {
    ScriptApp.newTrigger('processQueue').timeBased().everyMinutes(1).create();
  }
  const sh = sheet_();
  const me = Session.getEffectiveUser().getEmail();
  const editors = SpreadsheetApp.openById(P().getProperty('SHEET_ID')).getEditors().map(u => u.getEmail()).filter(e => e && e !== me);
  const col = headers_(sh);
  const shots = sh.getRange(2, col[CFG.Q_SHOT], Math.max(1, sh.getLastRow() - 1), 1).getValues().map(r => String(r[0])).join(' ');
  // JM-RECEIPT-STOP-01 RECEIPT-M3／RS-M03：只分享站長核准的截圖資料夾（指令碼屬性 SHOT_FOLDER_ID），而且它必須真的是截圖檔案所在的資料夾。
  // 沒設定、對不上、或是探索地圖的資料夾，一律不分享（不再往上找上一層，也不改任何既有的共用設定）。
  const approved = String(P().getProperty('SHOT_FOLDER_ID') || '').trim();
  const roots = {};
  if (approved) (shots.match(/id=([\w-]+)/g) || []).slice(0, 20).forEach(s => {
    try {
      const q = DriveApp.getFileById(s.slice(3)).getParents();          // 截圖檔案的直接上層資料夾
      while (q.hasNext()) {
        const qf = q.next();
        if (qf.getId() !== approved) continue;
        if (hn_(qf.getName()).indexOf(hn_(CFG.Q_JMAP)) >= 0) continue;   // 設定錯成探索地圖的資料夾也不分享
        roots[qf.getId()] = qf;
      }
    } catch (e) { /* 找不到就略過 */ }
  });
  const folders = Object.keys(roots).map(k => roots[k]);
  if (editors.length) folders.forEach(f => f.addViewers(editors));
  Logger.log('每分鐘處理佇列：已啟用。');
  Logger.log(!approved ? '沒有分享任何資料夾：還沒設定站長核准的截圖資料夾（指令碼屬性 SHOT_FOLDER_ID）。審核員要看截圖，請站長自己確認截圖資料夾後再設定。'
    : folders.length ? '截圖資料夾「' + folders.map(f => f.getName()).join('、') + '」已分享給：' + (editors.join('、') || '（目前沒有其他編輯者）')
    : '沒有分享任何資料夾：核准的截圖資料夾和試算表裡截圖檔案所在的資料夾對不上（或還沒有附截圖的回報）。');
}

/* ===================== 上線 ===================== */

function publishRow_(sh, row) {
  const col = headers_(sh);
  const out = sh.getRange(row, col[CFG.C_RESULT]);
  if (done_(out.getValue())) return;
  const lock = LockService.getScriptLock();
  lock.waitLock(60000);
  try {
    // 拿到鎖之後再看一次：試算表觸發器和 processQueue 可能同時想處理同一列，先拿到鎖的那次已經上線就不重做。
    // （這時看到「處理中…」代表之前某次執行中途中斷，持鎖的只有自己，所以照常重試。）
    if (done_(out.getValue())) return;
    out.setValue('處理中…');
    const hdr = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
    const val = sh.getRange(row, 1, 1, sh.getLastColumn()).getValues()[0];
    const get = h => { const i = hdr.findIndex(x => hn_(x) === hn_(h)); return i < 0 ? '' : String(val[i]).trim(); };
    const id = get(CFG.C_ID) || ('R' + String(row - 1).padStart(4, '0'));
    const type = CFG.TYPES[get(CFG.Q_TYPE)];
    if (!type) throw new Error('回報種類沒填好');
    const head = headOf_(get, get(CFG.Q_TYPE));
    const floor = head.floor, name = head.name;
    if ((head.needFloor && !floor) || (head.needName && !name)) throw new Error('樓層或名稱沒填好');

    const skip = [CFG.Q_TYPE, CFG.Q_FLOOR, CFG.Q_NAME, CFG.Q_SHOT, CFG.Q_JMAP, CFG.C_ID, CFG.C_STATUS, CFG.C_NOTE, CFG.C_RESULT, CFG.C_PREVIEW, CFG.C_SUMMARY].concat(HEAD_TITLES);
    const zipIds = type === 'jmap' ? jmapZipIds_(get(CFG.Q_JMAP)) : [];
    if (type === 'jmap' && !zipIds.length) throw new Error('探索地圖回報沒有附壓縮檔（' + CFG.Q_JMAP + '）');
    const zipNames = type === 'jmap' ? jmapCheck_(zipIds) : [];   // 先檢查附件（數量、大小、讀得到），任何寫入 GitHub 之前
    const raw = {};
    const skipN = skip.map(hn_);
    // RS-M02：探索地圖只公開白名單欄位（第 1 頁的暱稱；舊的「貢獻者名稱」題目），其他欄位不帶到網站
    const onlyN = type === 'jmap' ? JMAP_PUBLIC_RAW.map(hn_) : null;
    hdr.forEach((h, i) => { if (i === 0 || skipN.includes(hn_(h)) || !h || (onlyN && !onlyN.includes(hn_(h)))) return; const v = String(val[i]).trim(); if (v && v !== '不確定') raw[String(h).trim()] = v; });

    // 截圖：Google Drive 上的檔案 → 縮成約 1600px 的 JPEG → 存進網站的 reports 資料夾
    const ids = (get(CFG.Q_SHOT).match(/id=([\w-]+)/g) || []).map(s => s.slice(3));
    if (!ids.length && type !== 'idea' && type !== 'jmap') throw new Error('沒有截圖');

    // 公開前檢查放在第一次寫入 GitHub（上傳截圖）之前：審核員名單、審核備註、回報內容、目前的 reports.js，
    // 看得出來的個資問題都在這裡停下，不會留下已上傳的截圖。寫入 reports.js 時會用最新內容再檢查一次。
    const rid = reviewerIds_();
    const review = get(CFG.C_NOTE) ? publicReview_(get(CFG.C_NOTE), rid) : null;
    const draft = { id: id, type: type, floor: floor, name: name, raw: raw, source: 'form' };
    if (review) draft.review = review;
    if (type === 'jmap') jmapPublicCheck_(draft, zipIds, zipNames);
    buildReports_(readReports_().text, draft, rid);
    const imgs = [];
    ids.forEach((fid, k) => {
      const img = imageBlob_(fid);
      const path = CFG.IMG_DIR + '/' + id + (k ? '-' + (k + 1) : '') + '.' + img.ext;
      putFile_(path, Utilities.base64Encode(img.blob.getBytes()), '回報 ' + id + '：截圖');
      imgs.push(path);
    });

    const entry = {
      id: id, type: type, floor: floor, name: name,
      date: Utilities.formatDate(new Date(), CFG.TZ, 'yyyy-MM-dd'),
      img: imgs[0] || null, imgs: imgs, raw: raw, source: 'form'
    };
    if (review) entry.review = review;
    if (type === 'jmap') jmapPublicCheck_(entry, zipIds, zipNames);
    const sha = upsertReport_(entry);
    if (type === 'jmap') {
      // JM-RECEIPT-STOP-01：只收件。原始壓縮檔留在表單的私人 Drive（這一列的上傳題連結），不上傳到 GitHub
      out.setValue(JMAP_RECEIVED + '，目前暫停自動合併，等待站長處理');
      return;
    }
    out.setValue('已上線 ' + Utilities.formatDate(new Date(), CFG.TZ, 'yyyy-MM-dd HH:mm') + '（網站約 1～3 分鐘後更新，' + sha.slice(0, 7) + '）');
  } catch (err) {
    out.setValue('錯誤：' + err.message + '（修正後在程式編輯器執行 retryApproved 重試）');
  } finally {
    lock.releaseLock();
  }
}

function imageBlob_(fileId) {
  const file = DriveApp.getFileById(fileId);
  const auth = { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() };
  try {
    const meta = JSON.parse(UrlFetchApp.fetch('https://www.googleapis.com/drive/v3/files/' + fileId + '?fields=thumbnailLink', { headers: auth, muteHttpExceptions: true }).getContentText());
    if (meta.thumbnailLink) {
      const r = UrlFetchApp.fetch(meta.thumbnailLink.replace(/=s\d+$/, '=s1600'), { headers: auth, muteHttpExceptions: true });
      if (r.getResponseCode() === 200 && r.getBlob().getBytes().length > 5000) {
        return { blob: r.getBlob().getAs(MimeType.JPEG), ext: 'jpg' };
      }
    }
  } catch (e) { /* 改用原始檔 */ }
  const b = file.getBlob();
  if (b.getBytes().length > 8 * 1024 * 1024) throw new Error('截圖超過 8 MB，而且無法縮圖');
  try { return { blob: b.getAs(MimeType.JPEG), ext: 'jpg' }; } catch (e) { /* 無法轉檔就照原格式 */ }
  const t = b.getContentType() || '';
  return { blob: b, ext: t.indexOf('png') >= 0 ? 'png' : t.indexOf('webp') >= 0 ? 'webp' : 'jpg' };
}

/* ===================== 審核畫面（試算表） ===================== */

/**
 * 讓「回報」分頁更好審：在「回報編號」右邊加「截圖預覽」「內容摘要」兩欄，把原始題目欄位收起來，
 * 狀態用顏色標示（待審核黃、核准綠、退回紅），每一列放大到看得清楚截圖。
 * 重新貼上程式後在編輯器執行一次；可以重複執行，會重畫所有列。新回報會自動套用。
 */
function upgradeSheet() {
  const sh = sheet_();
  let col = headers_(sh);
  if (!col[CFG.C_PREVIEW]) {
    sh.insertColumnsAfter(col[CFG.C_ID], 2);
    sh.getRange(1, col[CFG.C_ID] + 1, 1, 2).setValues([[CFG.C_PREVIEW, CFG.C_SUMMARY]]);
    col = headers_(sh);
  }
  const last = sh.getLastColumn();
  // 表單回應常被 Google 自動轉成「表格」，表格標題預設白字，在淺黃底上看不清楚，所以明確設成深色字
  sh.getRange(1, col[CFG.C_ID], 1, last - col[CFG.C_ID] + 1).setFontWeight('bold').setBackground('#fff2cc').setFontColor('#3b2f00');
  // 收起表單原始欄位（時間戳記留著）；內容都整理在「內容摘要」，要看原始答案可以按欄位上方的 + 展開
  const firstReview = Math.min(col[CFG.C_ID], col[CFG.C_STATUS], col[CFG.C_NOTE], col[CFG.C_RESULT]);
  if (firstReview > 2) {
    sh.getColumnGroupDepth(2) > 0 || sh.getRange(1, 2, 1, firstReview - 2).shiftColumnGroupDepth(1);
    sh.hideColumns(2, firstReview - 2);
  }
  sh.setColumnWidth(col[CFG.C_ID], 80);
  sh.setColumnWidth(col[CFG.C_PREVIEW], 300);
  sh.setColumnWidth(col[CFG.C_SUMMARY], 320);
  sh.setColumnWidth(col[CFG.C_STATUS], 90);
  sh.setColumnWidth(col[CFG.C_NOTE], 200);
  sh.setColumnWidth(col[CFG.C_RESULT], 260);
  sh.setFrozenColumns(0);
  // 狀態顏色：整列（回報編號到最後一欄）
  const L = (n) => sh.getRange(1, n).getA1Notation().replace(/\d+/, '');
  const rng = sh.getRange(2, col[CFG.C_ID], sh.getMaxRows() - 1, last - col[CFG.C_ID] + 1);
  const st = '$' + L(col[CFG.C_STATUS]) + '2';
  const keep = sh.getConditionalFormatRules().filter(r => !r.getRanges().some(x => x.getA1Notation() === rng.getA1Notation()));
  sh.setConditionalFormatRules(keep.concat([
    SpreadsheetApp.newConditionalFormatRule().whenFormulaSatisfied('=' + st + '="待審核"').setBackground('#fff4cc').setRanges([rng]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenFormulaSatisfied('=' + st + '="核准"').setBackground('#dcf3e3').setRanges([rng]).build(),
    SpreadsheetApp.newConditionalFormatRule().whenFormulaSatisfied('=' + st + '="退回"').setBackground('#fbe0e0').setRanges([rng]).build()
  ]));
  sh.getRange(2, col[CFG.C_STATUS], sh.getMaxRows() - 1, 1).setFontWeight('bold').setFontSize(12).setHorizontalAlignment('center');
  sh.getRange(2, col[CFG.C_SUMMARY], sh.getMaxRows() - 1, 1).setWrap(true).setVerticalAlignment('top');
  sh.getRange(2, col[CFG.C_RESULT], sh.getMaxRows() - 1, 1).setWrap(true).setVerticalAlignment('top');
  for (let r = 2; r <= sh.getLastRow(); r++) decorateRow_(sh, r);
  applySheetRules_(sh);
  // 表單「截圖」頁的說明改成 F2 截圖教學
  try {
    const form = FormApp.openById(P().getProperty('FORM_ID'));
    const pb = form.getItems(FormApp.ItemType.PAGE_BREAK).find(i => i.getTitle() === CFG.Q_SHOT);
    if (pb) pb.asPageBreakItem().setHelpText(SHOT_HELP);
  } catch (err) { Logger.log('表單說明沒有更新：' + err.message); }
  Logger.log('審核畫面已更新：' + Math.max(0, sh.getLastRow() - 1) + ' 筆回報。');
}

/** 一列的「截圖預覽」（第一張截圖的縮圖，直接嵌在儲存格裡，Drive 檔案不必公開）和「內容摘要」。 */
function decorateRow_(sh, row) {
  const col = headers_(sh);
  const hdr = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
  const val = sh.getRange(row, 1, 1, sh.getLastColumn()).getValues()[0];
  const get = h => { const i = hdr.findIndex(x => hn_(x) === hn_(h)); return i < 0 ? '' : String(val[i]).trim(); };
  if (!get(CFG.Q_TYPE)) return;
  const head = headOf_(get, get(CFG.Q_TYPE));
  const skip = [CFG.Q_TYPE, CFG.Q_FLOOR, CFG.Q_NAME, CFG.Q_SHOT, CFG.C_ID, CFG.C_STATUS, CFG.C_NOTE, CFG.C_RESULT, CFG.C_PREVIEW, CFG.C_SUMMARY].concat(HEAD_TITLES).map(hn_);
  const lines = [get(CFG.Q_TYPE) + '｜' + (head.floor ? '第 ' + head.floor + ' 層' : get(CFG.Q_TYPE) === '物品' ? '各層通用' : '不分樓層') + '｜' + head.name, ''];
  hdr.forEach((h, i) => {
    if (i === 0 || !h || skip.includes(hn_(h))) return;
    const v = String(val[i]).trim();
    if (v && v !== '不確定') lines.push(String(h).trim().replace(/^(怪物|物品|地點|配方|任務|技能|探索地圖|建議)・/, '') + '：' + v);
  });
  const ids = (get(CFG.Q_SHOT).match(/id=([\w-]+)/g) || []).map(s => s.slice(3));
  lines.push('', '截圖 ' + ids.length + ' 張' + (ids.length > 1 ? '（預覽只顯示第一張，其他請點「截圖」欄的連結）' : ''));
  sh.getRange(row, col[CFG.C_SUMMARY]).setValue(lines.join('\n'));
  const cell = sh.getRange(row, col[CFG.C_PREVIEW]);
  if (!ids.length) { cell.setValue('（沒有截圖）'); return; }
  try {
    const auth = { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() };
    const meta = JSON.parse(UrlFetchApp.fetch('https://www.googleapis.com/drive/v3/files/' + ids[0] + '?fields=thumbnailLink', { headers: auth, muteHttpExceptions: true }).getContentText());
    if (!meta.thumbnailLink) throw new Error('Drive 還沒產生縮圖');
    const r = UrlFetchApp.fetch(meta.thumbnailLink.replace(/=s\d+$/, '=s480'), { headers: auth, muteHttpExceptions: true });
    if (r.getResponseCode() !== 200) throw new Error('縮圖下載失敗 ' + r.getResponseCode());
    const jpg = r.getBlob().getAs(MimeType.JPEG);
    const img = SpreadsheetApp.newCellImage().setSourceUrl('data:image/jpeg;base64,' + Utilities.base64Encode(jpg.getBytes()))
      .setAltTextTitle(get(CFG.C_ID) + ' 截圖').build();
    cell.setValue(img);
    sh.setRowHeight(row, 175);
  } catch (err) {
    cell.setFormula('=HYPERLINK("https://drive.google.com/file/d/' + ids[0] + '/view","開啟截圖（預覽失敗：' + String(err.message).replace(/"/g, "'").slice(0, 60) + '）")');
  }
}

/* ===================== GitHub ===================== */

/**
 * 探索地圖的附件檢查（JM-RECEIPT-STOP-01 RECEIPT-M2，原本在 publishJmap_ 裡）：一筆回報只收一個壓縮檔；
 * 壓縮檔要讀得到，大小用 Drive 的檔案資訊（不要 blob.getBytes()：2026-11-07 R0007 記憶體不足），不超過 CFG.JMAP_MAX_MB。
 * 只讀 metadata，不讀內容、不上傳。有問題就丟出錯誤：這一列不算收件完成，修好後可以照舊用 retryApproved 重試。
 */
function jmapCheck_(zipIds) {
  if (zipIds.length !== 1) throw new Error('探索地圖回報附了 ' + zipIds.length + ' 個壓縮檔，一筆只收一個（先保留，請站長處理）');
  const f = DriveApp.getFileById(zipIds[0]);
  const mb = f.getSize() / 1048576;
  if (mb > CFG.JMAP_MAX_MB) throw new Error('壓縮檔 ' + mb.toFixed(1) + ' MB，超過 ' + CFG.JMAP_MAX_MB + ' MB。請用網站的「打包探索地圖」產生壓縮檔（會自動分成 40 MB 以內的幾份）');
  return [String(f.getName() || '')];   // 檔名只用來做公開前檢查（jmapPublicCheck_），不寫到任何地方
}

/**
 * RS-M01：探索地圖上傳題的內容要整格都認得。Google 表單的檔案上傳題寫進試算表的格式是
 * 「https://drive.google.com/open?id=檔案ID」，多個檔案用「, 」隔開。只要有一段不是這個格式（別的連結格式、多餘的文字），
 * 就整筆停下記為錯誤（不算收件完成），附件都留在 Drive 由站長處理。錯誤訊息不包含格子的內容。
 */
function jmapZipIds_(cell) {
  const v = String(cell || '').trim();
  if (!v) return [];
  return v.split(/\s*,\s*/).map(part => {
    const m = part.match(/^https:\/\/drive\.google\.com\/open\?id=([\w-]+)$/);
    if (!m) throw new Error('探索地圖上傳題有無法辨識的內容（不是表單上傳的檔案連結），先保留，請站長處理');
    return m[1];
  });
}

/** RS-M02：探索地圖公開的欄位白名單（raw 只帶這些）。 */
const JMAP_PUBLIC_RAW = [CFG.Q_NICK, JMAP_OLD_NAME];

/**
 * RS-M02：探索地圖的公開內容（要寫到 reports.js 的這一筆）不能含有這筆附件的私人識別資料：
 * Drive 檔案 ID、檔名（含去掉副檔名的部分）、任何 Google Drive 連結。有的話整筆停下記為錯誤，不寫入 GitHub。
 */
function jmapPublicCheck_(entry, zipIds, zipNames) {
  const text = JSON.stringify(entry);
  const names = (zipNames || []).reduce((a, n) => a.concat([n, n.replace(/\.[^.]*$/, '')]), []).filter(n => n.length >= 4);
  const bad = (zipIds || []).concat(names).some(t => t && text.indexOf(JSON.stringify(t).slice(1, -1)) >= 0)   // 用和 text 相同的 JSON 跳脫寫法比對（RS-M02-R）
    || /drive\.google\.com|docs\.google\.com|open\?id=|\/file\/d\//i.test(text);
  if (bad) throw new Error('探索地圖回報的公開內容含有附件的連結、ID 或檔名，不公開，先保留，請站長處理');
}

/**
 * 已停用（JM-RECEIPT-STOP-01，2026-12）：以前會把玩家上傳的 zip 放到公開的 GitHub Release「jmap-回報編號」。
 * 壓縮檔裡有玩家電腦上的資料夾路徑和檔案時間，不能公開，所以這個函式不再呼叫 GitHub，任何地方呼叫都會停下。
 */
function publishJmap_(id, fileId) {
  throw new Error('JM-RECEIPT-STOP-01：探索地圖不再上傳到公開的 GitHub Release');
}

function gh_(method, path, body, allow404) {
  const token = P().getProperty('GITHUB_TOKEN');
  if (!token) throw new Error('還沒設定 GITHUB_TOKEN（專案設定 → 指令碼屬性）');
  const opt = {
    method: method, muteHttpExceptions: true,
    headers: { Authorization: 'Bearer ' + token, Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28' }
  };
  if (body) { opt.contentType = 'application/json'; opt.payload = JSON.stringify(body); }
  const r = UrlFetchApp.fetch('https://api.github.com/repos/' + CFG.OWNER + '/' + CFG.REPO + path, opt);
  const c = r.getResponseCode();
  if (c === 404 && allow404) return null;
  if (c === 401) throw new Error('GitHub 金鑰無效或已過期，請重新產生並更新 GITHUB_TOKEN');
  if (c === 403) throw new Error('GitHub 金鑰沒有寫入權限（Contents 要設成 Read and write）');
  if (c >= 300) { const e = new Error('GitHub 回應 ' + c + '：' + r.getContentText().slice(0, 200)); e.code = c; throw e; }
  return JSON.parse(r.getContentText() || '{}');
}

// 站長 2026-12-10「個人資料全部消除」：程式寫入 GitHub 的提交一律用 GitHub 代用信箱，
// 不讓 GitHub 自動帶入帳號的主要信箱（私人 Gmail）。
const COMMIT_ID = { name: 'Cheng-1001', email: '333451992+Cheng-1001@users.noreply.github.com' };

/**
 * 審核員的身分（完整信箱、@ 前面的帳號名稱，一律小寫）：
 * 試算表的每一位編輯者、擁有者、執行這支程式的帳號，加上指令碼屬性 REVIEWER_IDS_EXTRA（站長自己填的
 * 以前的審核員，信箱或帳號名稱，用逗號或換行分開；真的帳號不寫進程式或 GitHub）。
 * 任何一位該讀到的人讀不到（例外或空白）就停下來、不公開；只有「沒有擁有者」（共用雲端硬碟）是合法的。
 * 審核網頁寫進「審核備註」的開頭是「審核：帳號名稱」（review_server.js 的 apiDecide）。
 */
let REVIEWER_IDS_ = null;
function reviewerIds_() {
  if (REVIEWER_IDS_) return REVIEWER_IDS_;
  const emails = [];
  const need = (u, who) => {
    let e = '';
    try { e = u.getEmail(); } catch (err) { throw new Error('讀不到' + who + '的帳號，無法確認審核備註裡有沒有帳號；先不公開'); }
    e = String(e || '').trim().toLowerCase();
    if (!e) throw new Error('讀不到' + who + '的帳號（空白），無法確認審核備註裡有沒有帳號；先不公開');
    emails.push(e);
  };
  const ss = SpreadsheetApp.openById(P().getProperty('SHEET_ID'));
  let editors;
  try { editors = ss.getEditors(); } catch (err) { throw new Error('讀不到試算表的編輯者；先不公開'); }
  if (!editors || !editors.length) throw new Error('讀不到試算表的編輯者；先不公開');
  editors.forEach((u, k) => need(u, '第 ' + (k + 1) + ' 位編輯者'));
  let owner;
  try { owner = ss.getOwner(); } catch (err) { throw new Error('讀不到試算表的擁有者；先不公開'); }
  if (owner) need(owner, '擁有者');                     // null＝共用雲端硬碟，沒有擁有者
  need(Session.getEffectiveUser(), '執行程式的帳號');
  const extra = String(P().getProperty('REVIEWER_IDS_EXTRA') || '').split(/[,，\n\r]+/).map(x => x.trim().toLowerCase()).filter(Boolean);
  const all = emails.concat(extra);
  REVIEWER_IDS_ = {
    emails: Array.from(new Set(all.filter(x => x.indexOf('@') > 0))),
    locals: Array.from(new Set(all.map(x => x.split('@')[0]).filter(Boolean)))
  };
  return REVIEWER_IDS_;
}

const EMAIL_RE_ = /[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)+/;
/**
 * 文字裡有沒有個資。o.emails：審核員的完整信箱；o.anyEmail：任何信箱；o.locals：審核員的帳號名稱
 * （前後不能是英數字、點、底線、減號，避免 IICHENGII 這種名字誤判）。帳號名稱只拿來檢查審核備註，
 * 不掃整份檔案（帳號名稱可能剛好是遊戲名稱或欄位名稱）。
 */
function privateHit_(text, ids, o) {
  const t = String(text).toLowerCase();
  if (o.anyEmail && EMAIL_RE_.test(t)) return '信箱';
  if (o.emails && ids.emails.some(e => t.indexOf(e) >= 0)) return '審核員信箱';
  const esc = x => x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  if (o.locals && ids.locals.some(l => new RegExp('(^|[^a-z0-9._-])' + esc(l) + '($|[^a-z0-9._-])').test(t))) return '審核員帳號';
  return '';
}

/**
 * 公開到 reports.js 的審核備註（試算表裡的原文保留，不公開）：
 * 開頭「審核：<X>」的 X 完全等於審核員帳號名稱、完整信箱或 ?（審核網頁沒登入）才換成「審核：審核員」，後面的備註原樣保留；
 * X 是像帳號的一串英數字（例如已經不是編輯者的舊審核員）但認不得 → 停下來給人看，不公開；
 * 其他寫法（手寫的「審核：已確認座標」、「審核：舊名：X」、「自動核准：…」）原樣公開。
 * 換完之後只要還看得到審核員的帳號、信箱或任何信箱，就丟出錯誤、不公開（這一列顯示錯誤，改好備註後 retryApproved）。
 */
function publicReview_(note, ids) {
  ids = ids || reviewerIds_();
  let s = String(note);
  const m = s.match(/^審核[:：][ \t]*([^｜|]*?)[ \t]*(?:([｜|])([\s\S]*))?$/);
  if (m) {
    const who = m[1].toLowerCase();
    if (who === '?' || ids.locals.indexOf(who) >= 0 || ids.emails.indexOf(who) >= 0) s = '審核：審核員' + (m[2] ? m[2] + m[3] : '');
    else if (/^[a-z0-9._%+-]+$/.test(who)) throw new Error('審核備註開頭「審核：' + m[1].replace(/[^.]/g, '＊').slice(0, 3) + '…」像帳號但不在審核員名單，不能公開；請站長確認（以前的審核員加進 REVIEWER_IDS_EXTRA，或改寫備註）後執行 retryApproved');
  }
  const hit = privateHit_(s, ids, { anyEmail: true, emails: true, locals: true });
  if (hit) throw new Error('審核備註裡有' + hit + '，不能公開到網站；請改寫「審核備註」後執行 retryApproved');
  return s;
}

/**
 * 這一筆回報除了頂層的審核備註（已經由 publicReview_ 處理）以外的文字（玩家填的內容、欄位名）不能有信箱。
 * 舊的回報不在這裡檢查：舊回報其他欄位裡的一般信箱不擋整份寫入（站長 2026-12-11 前盤點為 0 筆，
 * 新的回報都會在這裡擋下，所以不會再增加）；審核員的完整信箱不論在哪裡都由 buildReports_ 擋下。
 */
function entryCheck_(entry, ids) {
  const walk = v => {
    if (v == null) return;
    if (typeof v === 'object') { Object.keys(v).forEach(x => { walk(x); walk(v[x]); }); return; }
    if (privateHit_(v, ids, { anyEmail: true, emails: true })) throw new Error('回報內容裡有信箱，不能公開到網站；請站長確認後改寫或退回');
  };
  Object.keys(entry).forEach(k => { if (k !== 'review') { walk(k); walk(entry[k]); } });
}

/**
 * 由目前的 reports.js 文字組出新的內容（加入或取代 entry），並做公開前的全部檢查：
 * 每一筆（含舊的）審核備註都過 publicReview_；這一筆的內容不能有信箱；整份檔案不能有審核員的完整信箱。
 */
function buildReports_(text, entry, ids) {
  const m = text.match(/^([\s\S]*?window\.SAO_REPORTS\s*=\s*)(\[[\s\S]*\])\s*;?\s*$/);
  if (!m) throw new Error(CFG.REPORTS_FILE + ' 的格式不對，無法自動加入');
  const list = JSON.parse(m[2]);
  entryCheck_(entry, ids);
  const i = list.findIndex(x => x.id === entry.id);
  if (i >= 0) list[i] = entry; else list.push(entry);
  list.forEach(x => { if (x && x.review) x.review = publicReview_(x.review, ids); });
  const next = m[1] + JSON.stringify(list, null, 1) + ';\n';
  if (privateHit_(next, ids, { emails: true })) throw new Error(CFG.REPORTS_FILE + ' 裡有審核員的信箱，先不寫入；請通知站長檢查');
  return next;
}

function readReports_() {
  const cur = gh_('GET', '/contents/' + CFG.REPORTS_FILE + '?ref=' + CFG.BRANCH);
  return { sha: cur.sha, text: Utilities.newBlob(Utilities.base64Decode(cur.content.replace(/\n/g, ''))).getDataAsString('UTF-8') };
}

/**
 * 切換新版程式後恢復自動處理（站長在編輯器執行；表單「接受回應」要先保持關閉）：
 * 1. 記下 T0（UTC 時間、main 的提交 SHA）寫進執行記錄，之後的驗收從這裡起算；
 * 2. 確認讀得到所有審核員帳號、目前的 reports.js 通過公開前檢查（不寫入）；
 * 3. 補建三個觸發器（送出表單、改狀態、每分鐘處理佇列），已經有的不重建；
 *    任何一個建立失敗，就把這次建立的全部刪掉（不動原本就有的觸發器），刪不掉的列出來；
 * 4. 讀回實際的觸發器，三個都要剛好一個，事件類型、對象（這份試算表／時間）都對，否則同樣刪掉這次建立的。
 * 不改表單、試算表或其他設定。
 */
function resumeTriggers() {
  const sheetId = P().getProperty('SHEET_ID');
  const head = gh_('GET', '/commits/' + CFG.BRANCH);
  Logger.log('T0 ' + new Date().toISOString() + ' main ' + head.sha);
  const ids = reviewerIds_();
  buildReports_(readReports_().text, { id: '__check__' }, ids);
  const ss = SpreadsheetApp.openById(sheetId);
  const E = ScriptApp.EventType;
  const want = [
    { fn: 'onReportSubmit', ev: E.ON_FORM_SUBMIT, sheet: true, make: () => ScriptApp.newTrigger('onReportSubmit').forSpreadsheet(ss).onFormSubmit().create() },
    { fn: 'onReviewEdit', ev: E.ON_EDIT, sheet: true, make: () => ScriptApp.newTrigger('onReviewEdit').forSpreadsheet(ss).onEdit().create() },
    { fn: 'processQueue', ev: E.CLOCK, sheet: false, make: () => ScriptApp.newTrigger('processQueue').timeBased().everyMinutes(1).create() }
  ];
  const created = [];
  const undo = why => {
    const left = [];
    created.forEach(t => { try { ScriptApp.deleteTrigger(t); } catch (e) { left.push(t.getHandlerFunction()); } });
    throw new Error(why + (left.length
      ? '；這次建立的觸發器有刪不掉的：' + left.join('、') + '。請保持表單關閉，到「觸發條件」頁面手動刪除，再把執行記錄交給 W1'
      : '；這次建立的觸發器已全部刪除。請保持表單關閉，把執行記錄交給 W1'));
  };
  const before = ScriptApp.getProjectTriggers().map(t => t.getHandlerFunction());
  want.forEach(w => {
    if (before.indexOf(w.fn) >= 0) return;
    let t;
    try { t = w.make(); } catch (e) { undo('建立觸發器 ' + w.fn + ' 失敗'); }
    created.push(t);
  });
  // 讀回本身出錯（API 或 getter 丟例外）也一樣刪掉這次建立的
  let now, bad;
  try {
    now = ScriptApp.getProjectTriggers();
    bad = want.filter(w => {
      const mine = now.filter(t => t.getHandlerFunction() === w.fn);
      if (mine.length !== 1) return true;
      const t = mine[0];
      if (t.getEventType() !== w.ev) return true;
      if (w.sheet) return t.getTriggerSource() !== ScriptApp.TriggerSource.SPREADSHEETS || t.getTriggerSourceId() !== sheetId;
      return t.getTriggerSource() !== ScriptApp.TriggerSource.CLOCK;
    }).map(w => w.fn);
  } catch (e) { undo('讀回觸發器時發生錯誤'); }
  if (bad.length) undo('讀回的觸發器不對：' + bad.join('、'));
  let list = '';
  try { list = now.map(t => t.getHandlerFunction()).join('、'); } catch (e) { undo('讀回觸發器時發生錯誤'); }
  Logger.log('T1 ' + new Date().toISOString() + ' 公開前檢查通過（審核員 ' + ids.emails.length + ' 個信箱）；觸發器：' + list + '。現在可以打開表單「接受回應」。');
}

function putFile_(path, base64, message) {
  const cur = gh_('GET', '/contents/' + encodeURI(path) + '?ref=' + CFG.BRANCH, null, true);
  const body = { message: message, content: base64, branch: CFG.BRANCH, author: COMMIT_ID, committer: COMMIT_ID };
  if (cur && cur.sha) body.sha = cur.sha;
  return gh_('PUT', '/contents/' + encodeURI(path), body);
}

/** 讀 reports.js、加入或取代同編號的回報、寫回。遇到同時寫入的衝突會重試。 */
function upsertReport_(entry) {
  for (let attempt = 0; attempt < 3; attempt++) {
    const cur = readReports_();
    // 每次都用最新的 reports.js 重新做公開前檢查（衝突重試時也一樣）
    const next = buildReports_(cur.text, entry, reviewerIds_());
    try {
      const res = gh_('PUT', '/contents/' + CFG.REPORTS_FILE, {
        message: '收錄回報 ' + entry.id + '：' + entry.name, branch: CFG.BRANCH, sha: cur.sha,
        author: COMMIT_ID, committer: COMMIT_ID,
        content: Utilities.base64Encode(next, Utilities.Charset.UTF_8)
      });
      return res.commit.sha;
    } catch (e) {
      if (e.code === 409 || e.code === 422) { Utilities.sleep(1500); continue; }
      throw e;
    }
  }
  throw new Error('寫入 ' + CFG.REPORTS_FILE + ' 時一直發生衝突，請稍後執行 retryApproved');
}

/* ===================== 小工具 ===================== */

function sheet_() {
  const id = P().getProperty('SHEET_ID');
  if (!id) throw new Error('還沒執行 setup');
  return SpreadsheetApp.openById(id).getSheetByName(CFG.SHEET_NAME);
}

function headers_(sh) {
  const h = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
  const o = {};
  h.forEach((v, i) => { if (v && !o[v]) o[v] = i + 1; });
  // 名稱多了空白或中點寫法不同也找得到（例如手動加的「探索地圖・壓縮檔 」）
  Object.keys(CFG).forEach(k => { const t = CFG[k]; if (typeof t !== 'string' || o[t]) return; const i = h.findIndex(v => hn_(v) === hn_(t)); if (i >= 0) o[t] = i + 1; });
  return o;
}
