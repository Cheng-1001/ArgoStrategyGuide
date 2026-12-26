# W2-A 附錄 A：UI 元件清冊 R0.2（收尾版 v5）

- 日期：2026-12-26。收尾版 v4 依 GPT〈W2-A 原始範圍收尾審查 v1〉修正 M01-R1、M03-R1、M04-R1。
- 取代附錄 A v3 作為**現行查閱依據**；v3 是第一批的審查附件，原檔保留不動。
- 收尾基準：main `bfc95b4f56a07190bec87fcf7f2d958919cbf6e0`（v3 的基準是 `cf149068…`）。
- 列數：A1 308 列、A2 35 列，共 343 列。順序和舊 key 都和 v3 相同，沒有刪列。
- 命名規則：v4.1，沒有修改。這份清冊沒有新增任何 `data-ui`。

## 1. 從 v3 的基準到收尾基準，元件有什麼變動

- `src/index.html` 的元件 id：新增 0 個、刪除 0 個。`data-*` 屬性：只多了 `data-ui`，沒有刪除。
- 行為變動 1 處：Esc 改成一次只關一層（`657b4a187`，2026-12-22），影響 `global.esc-order` 那一列。
- 其他變動是三批 `data-ui`，和 NPC 資料、座標（不影響元件清冊）。

## 2. 更正（v3 的錯誤）

| 舊 key／元素 | v3 寫的 | 正確內容 | 正式 key |
|---|---|---|---|
| `jmfix.layout.steps`／`#jfLeft` | 左欄（步驟卡片） | 第 6 步「仍有未處理項目」的提示。真正的步驟外框是 `.jmhow.jfsteps`，沒有標 | `jmfix.left-note` |
| `jmfix.kept`／`#jfKept` | 待放入的批次 | 已放好、經網站核對的批次和驗收清單 | 不改名 |
| `jmfix.reset`／`#jfReset` | 重新開始 | 「本頁步驟已重設，請重新選取 mp…」的提示 | 不改名 |
| `jmfix.batch.self-check`／`[data-jfself]` | 自己勾選的驗收項目 | 第 1、3 步的自我確認按鈕「遊戲已關閉」「我已完成備份」（**這次收尾新發現**） | 沒有標，舊 key 只作紀錄 |
| `jmfix.wrap`／`#jfWrap` | （說明沒錯） | 修復分流地圖內容外框 | `jmfix.view.wrap` |

## 3. 處理結果統計

| 處理結果 | A1 | A2 | 合計 |
|---|---|---|---|
| 已標記 | 51 | 12 | 63 |
| 已涵蓋但名稱不同 | 20 | 2 | 22 |
| 部分涵蓋 | 50 | 1 | 51 |
| 別名或重複描述 | 16 | 0 | 16 |
| 非獨立 DOM 元件 | 33 | 1 | 34 |
| 已由既有識別契約處理 | 0 | 8 | 8 |
| 屬其他工作線 | 3 | 0 | 3 |
| 原始元件已刪除或改寫 | 2 | 0 | 2 |
| 目前不納入標記 | 133 | 11 | 144 |
| 尚無法確認 | 0 | 0 | 0 |
| **合計** | **308** | **35** | **343** |

「尚無法確認」是 0 列：每一列的處理結果都能決定。但**處理結果和核對程度是兩件事**，有些列只看到原始碼，見第 4 節。

### 「目前不納入標記」的理由

| 代號 | 理由 | 列數 |
|---|---|---|
| N1 | 只是文字、件數、標題或說明，不是控制項或容器（沿用站長 D-B1＝A 的收錄原則） | 11 |
| N2 | 清單卡片、清單裡的列或地圖標記：會重複出現，v4.1 的驗收契約不能完整表達；帶資料身份的還要等 W1、W2-B | 27 |
| N3 | 右側資料或彈出視窗裡的內容區塊：每次開啟都重新產生，同一種區塊可同時出現在兩處 | 64 |
| N4 | 選了資料夾或開始處理後才產生、會隨操作重建的元件（打包工具、修復分流地圖） | 17 |
| N5 | 第四批候選；站長 2026-12-26 選 E，不做 | 10 |
| N6 | 只有網址加 ?edit 的校正模式才用（D-B1＝A 不收） | 1 |
| N7 | 舊的 GitHub 回報流程，表單網址存在時不會走到 | 1 |
| N8 | 看不到的樣式元素，列在清冊只是避免被當成沒用的 id 刪掉 | 1 |
| N9 | 由程式依畫面寬度或篩選狀態產生、搬移或重建的外框，各分頁各有一份 | 6 |
| N10 | 沒有 id，只能靠順序定位（命名規則 v4.1 §6 不能當主要定位方式） | 1 |
| N11 | 換樓層或特定操作時才產生、重建的元件，前三批都沒有提出；沒有查到必須加標記的用途 | 4 |
| N12 | 說明性內容，包含可展開收合的區塊；R0.1 原始清冊就建議不處理，目前也沒有必要的標記需求 | 1 |

## 4. 核對程度

| 程度 | 列數 | 意思 |
|---|---|---|
| 這次找到 | 301 | 這一列可查的每一段選擇器都有找到元素。**這是選擇器有命中，不等於該列描述的元件已獨立驗證** |
| 部分找到 | 6 | 有些段找到，其他段沒有觸發或已不在（列在該列） |
| 原始碼有，沒有觸發 | 22 | 原始碼裡有，但這次沒有操作到會出現的狀態，**沒有實際看到** |
| 原始碼有 | 12 | 函式或規則，只確認原始碼還在，沒有驗證行為 |
| 已不在 | 1 | 已刪除 |
| 沒有可查的選擇器 | 1 | 這一列本來就沒有對應的元素 |

核對限制：

- 「面板內容樣板」表示是用 `__detail` 產生的內容核對，不是實際打開面板。有 4 列有這種情形：其中 3 列完全只有樣板證據，其他是實際頁面和樣板混合，各列已分開寫。
- 有 64 列至少有一段選擇器寫法通用（只有單一屬性或 class、和其他列共用同一種寫法，或在別種面板也找得到）。找到只代表有這種元素，**沒有證明就是該列描述的那一個**，各列已標明。判斷規則偏嚴，但仍不保證找出所有模糊的情形；沒標的列也不代表已完整驗證。
- 寫「屬性值沒有逐一核對」的列，只確認有這種屬性的元素，沒有確認每一個值。
- 寫「只代入裝備分頁核對」的列，其他分頁沒有逐一核對。
- 「目前行號」是程式依選擇器搜尋到的第一個相關位置，供查找用，不保證是唯一位置；空白＝沒有搜尋到，或寫法通用、行號會誤導，所以不列。
- 「舊證據等級」是 v3 在 `cf149068` 的評等，只供對照，不是這次的結果。

## A1. R0.1 各列（308 列）

| # | 舊 key | 優先度 | 選擇器（節錄） | 處理結果 | 正式 key | 說明 | 這次核對 | 舊證據等級 | 目前行號 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `global.header` | P0 | `header#top.top` | 已標記 | `global.header` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :741 |
| 2 | `global.header.brand` | P2 | `#top .brand` | 目前不納入標記 |  | N1：只是文字、件數、標題或說明，不是控制項或容器 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :742 |
| 3 | `global.floor.trigger` | P0 | `#flTrig`（文字 `#flNo`、`#flNm`） | 部分涵蓋 | `global.floor.trigger` | 沒標的部分——文字、件數或說明：`#flNo`、`#flNm` | 這次找到 3／3 段（實際頁面，寬度 390／1280） | 已核對存在 | :744 |
| 4 | `global.floor.popup` | P1 | `#flPop` | 已標記 | `global.floor.popup` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :745 |
| 5 | `global.floor.jump-form` | P1 | `#flForm`、`#flJump`、`#flMsg` | 已標記 | `global.floor.jump-form`、`global.floor.jump-form.input`、`global.floor.jump-form.message` |  | 這次找到 3／3 段（實際頁面，寬度 390／1280） | 已核對存在 | :746 |
| 6 | `global.floor.cell` | P1 | `#flGrid .flcell[data-f="<N>"]`（class `open/soon/lock/cur`） | 部分涵蓋 | `global.floor.grid` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#flGrid .flcell[data-f="<N>"]` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :4491 |
| 7 | `global.floor.legend` | P2 | `.fllegend` | 目前不納入標記 |  | N1：只是文字、件數、標題或說明，不是控制項或容器 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`.fllegend` | 已核對存在 |  |
| 8 | `global.nav.tabs` | P0 | `nav.tabs a[data-v]`（`data-v` 值：map、codex、quests、recipes、dungeons、classes、bosses） | 部分涵蓋 | `global.nav.tabs` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`nav.tabs a[data-v]` | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 部分核對 | :753 |
| 9 | `global.nav.count` | P2 | `#nQuest`、`#nRec` | 目前不納入標記 |  | N1：只是文字、件數、標題或說明，不是控制項或容器 | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :755 |
| 10 | `global.codextabs` | P0 | `#codexTabs a[data-v]`（monsters、equip、props、items、npcs） | 部分涵蓋 | `global.codextabs` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#codexTabs a[data-v]` | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :753 |
| 11 | `global.codextabs.count` | P1 | `#nMon`、`#nEquip`、`#nProp`、`#nItem`、`#nNpc` | 目前不納入標記 |  | N1：只是文字、件數、標題或說明，不是控制項或容器 | 這次找到 5／5 段（實際頁面，寬度 390／1280） | 已核對存在 | :770 |
| 12 | `global.codextabs.vtabs` | P1 | `.filters>.vtabs a[data-v]` | 目前不納入標記 |  | N9：由程式依畫面寬度或篩選狀態產生、搬移或重建的外框，各分頁各有一份 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :753 |
| 13 | `global.search` | P0 | `#q` | 已標記 | `global.search` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :765 |
| 14 | `global.collab-btn` | P0 | `#collabBtn[data-v="report"]` | 已標記 | `global.collab-btn` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :761 |
| 15 | `global.about.button` | P0 | `#aboutBtn` | 已標記 | `global.about.button` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :761 |
| 16 | `global.about.menu` | P1 | `#aboutMenu`（項目 `#aboutInfo`、`#logBtn`、`#tourBtn`，文字包 `.amq`） | 部分涵蓋 | `global.about.menu`、`global.about.menu.info`、`global.about.menu.changelog`、`global.about.menu.tour` | 沒標的部分——文字、件數或說明：`.amq` | 這次找到 5／5 段（實際頁面，寬度 390／1280） | 已核對存在 | :762 |
| 17 | `global.theme` | P2 | `:root[data-theme]`（只有 CSS） | 非獨立 DOM 元件 |  | 只有 CSS 規則，網站沒有切換主題的元件 | 沒有可查的選擇器 | 初步找到識別 |  |
| 18 | `global.update-bar` | P1 | `#updBar`（`.ub-go`、`.ub-x`） | 部分涵蓋 | `global.update-bar` | 沒標的部分——其他內部零件：`.ub-go`、`.ub-x` | 這次找到 3／3 段（實際頁面，寬度 390／1280） | 已核對存在 | :4606 |
| 19 | `global.pause-bar` | P2 | `#floorInfo .pausebar#pauseBar` | 目前不納入標記 |  | N11：換樓層或特定操作時才產生、重建的元件，前三批都沒有提出；沒有查到必須加標記的用途 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 初步找到識別 | :4503 |
| 20 | `global.floorinfo` | P1 | `#floorInfo`（`span`、`.soon`、`#legalBtn`） | 部分涵蓋 | `global.floorinfo` | 沒標的部分——文字、件數或說明：`span`、`.soon`；其他內部零件：`#legalBtn` | 這次找到 4／4 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`span`、`.soon` | 已核對存在 | :768 |
| 21 | `global.floorinfo.legal` | P1 | `#legalBtn` | 目前不納入標記 |  | N11：換樓層或特定操作時才產生、重建的元件，前三批都沒有提出；沒有查到必須加標記的用途 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#legalBtn` | 已核對存在 |  |
| 22 | `global.tour` | P1 | `#tour .tour-hole`、`#tour .tour-card button[data-a]`（n／p／x）；另插 `style#tourCss` | 目前不納入標記 |  | N11：換樓層或特定操作時才產生、重建的元件，前三批都沒有提出；沒有查到必須加標記的用途 | 這次找到 3／3 段（實際頁面，寬度 390／1280） | 初步找到識別 | :4653 |
| 23 | `global.route.hash` | P0 | `#f{樓層}-{view}`；第 1 層正規形式**沒有前綴**（`#equip`），`#f1-equip` 也接受 | 非獨立 DOM 元件 |  | 網址規則或函式，不是 DOM 元件 | 原始碼有 | 程式行為存在 | :4519 |
| 24 | `global.route.views` | P0 | `section.view#view-<view>`（14 個） | 已涵蓋但名稱不同 | `map.view`、`monsters.view`、`items.view`、`npcs.view`、`props.view`、`recipes.view`、`dungeons.view`、`quests.view`、`equip.view`、`classes.view`、`bosses.view`、`report.view`、`jmfix.view`、`about.view`、`changelog.view` | 15 個 view 容器各自標成 `<view>.view` | 這次找到 | 已核對存在 | :778 |
| 25 | `global.route.show` | P0 | `show()` | 非獨立 DOM 元件 |  | 網址規則或函式，不是 DOM 元件 | 原始碼有 | 程式行為存在 | :2308 |
| 26 | `global.route.go` | P0 | `go(v,f)` | 非獨立 DOM 元件 |  | 網址規則或函式，不是 DOM 元件 | 原始碼有 | 程式行為存在 | :1323 |
| 27 | `global.route.goview` | P1 | `goView(v,t,i)` | 非獨立 DOM 元件 |  | 網址規則或函式，不是 DOM 元件 | 原始碼有 | 程式行為存在 | :1570 |
| 28 | `global.route.floor-switch` | P0 | `setFloor(f)`（樓層選擇 `pickFloor` → `go(view,f)` → `show()` → `setFloor`） | 非獨立 DOM 元件 |  | 網址規則或函式，不是 DOM 元件 | 原始碼有 | 程式行為存在 | :4500 |
| 29 | `global.link.data-go` | P0 | `[data-go="<type>\|<id>"]`；type＝m 怪物、e 裝備（官網 oid 或 x…）、p 道具（oid 或 g…）、i 素材（ITEMS 英文 key）、r 配方（ALLREC 索引）、n NPC（… | 屬其他工作線 |  | 資料連結或資料身份屬性：身份由 W1 決定，引用遷移屬 W2-B | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1274 |
| 30 | `global.link.data-goview` | P0 | `[data-goview="<view>\|<type>\|<id>"]` | 屬其他工作線 |  | 資料連結或資料身份屬性：身份由 W1 決定，引用遷移屬 W2-B | 這次找到 1／1 段（實際頁面，寬度 1280）；屬性值沒有逐一核對 | 初步找到識別 | :1277 |
| 31 | `global.link.data-repgo` | P0 | `[data-repgo="R000N"]` | 非獨立 DOM 元件 |  | 共用的連結或操作屬性，散在很多按鈕上，不是單一元件 | 這次找到 1／1 段（實際頁面，寬度 1280）；屬性值沒有逐一核對 | 初步找到識別 | :1351 |
| 32 | `global.link.data-rep` | P1 | `[data-rep="<樓層>\|<x>\|<z>"]` | 非獨立 DOM 元件 |  | 共用的連結或操作屬性，散在很多按鈕上，不是單一元件 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1281 |
| 33 | `global.link.data-route` | P1 | `[data-route="<任務 id>"]` | 非獨立 DOM 元件 |  | 共用的連結或操作屬性，散在很多按鈕上，不是單一元件 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1283 |
| 34 | `global.link.data-imap` | P1 | `[data-imap="<ITEMS key>"]` | 非獨立 DOM 元件 |  | 共用的連結或操作屬性，散在很多按鈕上，不是單一元件 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1292 |
| 35 | `global.link.data-spot` | P1 | `[data-spot="<地點 id>"]` | 非獨立 DOM 元件 |  | 共用的連結或操作屬性，散在很多按鈕上，不是單一元件 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1298 |
| 36 | `global.link.data-town` | P1 | `[data-town="<城鎮 id>"]` | 非獨立 DOM 元件 |  | 共用的連結或操作屬性，散在很多按鈕上，不是單一元件 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1299 |
| 37 | `global.link.data-eqcls` | P1 | `[data-eqcls="<職業 id>"]` | 非獨立 DOM 元件 |  | 共用的連結或操作屬性，散在很多按鈕上，不是單一元件 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1291 |
| 38 | `global.link.data-imgzoom` | P1 | `a[data-imgzoom][href]` | 非獨立 DOM 元件 |  | 共用的連結或操作屬性，散在很多按鈕上，不是單一元件 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 初步找到識別 | :2133 |
| 39 | `global.link.data-dgmap@f1` | P1 | `[data-dgmap="<地下城 id>"]` | 非獨立 DOM 元件 |  | 共用的連結或操作屬性，散在很多按鈕上，不是單一元件 | 這次找到 1／1 段（實際頁面，寬度 1280）；屬性值沒有逐一核對 | 初步找到識別 | :1427 |
| 40 | `global.link.data-under@f1` | P1 | `[data-under][data-ux][data-uz]` | 非獨立 DOM 元件 |  | 共用的連結或操作屬性，散在很多按鈕上，不是單一元件 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 初步找到識別 | :4146 |
| 41 | `global.selection.data-key` | P0 | `[data-key="<type>\|<id>"]`（卡片同時有 `data-go`） | 屬其他工作線 |  | 資料連結或資料身份屬性：身份由 W1 決定，引用遷移屬 W2-B | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1319 |
| 42 | `panel.back` | P0 | `#pBack` | 原始元件已刪除或改寫 |  | `#pBack` 已在 2026-12-10 刪除；右側資料不再有上一層 | 已不在 | 刪除 |  |
| 43 | `global.route.cross-floor` | P1 | 換樓層只有 3 條路：① 樓層選擇 `.flcell`／`#flForm` → `pickFloor` → `go(view,f)`（保留目前分頁）；② 直接改 hash（含選單 `href`，`show()` 每次把選… | 非獨立 DOM 元件 |  | 網址規則或函式，不是 DOM 元件 | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 部分核對 | :4491 |
| 44 | `global.route.back-controls` | P1 | `#pBack`（面板堆疊）、`.gvprev`（彈出視窗 `hist`）、`#cwBack`（職業裝備視窗回清單）、`#dgBack`（地下城地圖回第 1 層地圖） | 原始元件已刪除或改寫 |  | `#pBack` 已刪；`.gvprev`、`#cwBack` 仍在、沒有標；`#dgBack` 已標成 `map.legend.dungeon-back@f1` | 部分找到 3／4 段（實際頁面，寬度 390／1280）；沒觸發：`#pBack` | 改寫 | :2026 |
| 45 | `panel.root` | P0 | `#panel` | 已標記 | `panel.root` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :941 |
| 46 | `panel.crumb` | P1 | `#pCrumb` | 已標記 | `panel.crumb` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :942 |
| 47 | `panel.close` | P0 | `#pClose` | 已標記 | `panel.close` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :942 |
| 48 | `panel.body` | P0 | `#pBody` | 已標記 | `panel.body` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :943 |
| 49 | `panel.inline` | P0 | `body.cls-inline`、`body.cls-one`；CSS 變數 `--clsw/--clsl/--clst` | 非獨立 DOM 元件 |  | 只是 `body` 或 `#stage` 上的狀態 class | 這次找到 1／1 段（實際頁面，寬度 1280） | 部分核對 | :1260 |
| 50 | `popup.layer` | P0 | `#gvLayer` | 已標記 | `popup.layer` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :938 |
| 51 | `popup.window` | P0 | `.gvback>.gvbox`（`.gvhead`、`.gvprev`、`.gvtitle`、`.gvx`、`.gvbody`） | 部分涵蓋 | `popup.window` | 沒標的部分——文字、件數或說明：`.gvtitle`；其他內部零件：`.gvhead`、`.gvprev`、`.gvx`、`.gvbody` | 這次找到 6／6 段（實際頁面，寬度 1280） | 已核對存在 | :1528 |
| 52 | `popup.menu-rule` | P1 | `gvMenu([t,i])` | 非獨立 DOM 元件 |  | 行為規則或函式 | 原始碼有 | 程式行為存在 | :1520 |
| 53 | `floatmap.window` | P0 | `#rwin`（`#rwHead`、`#rwTitle`、`#rwIn`、`#rwOut`、`#rwFit`、`#rwX`、`#rwBody`、`#rwSvg`） | 部分涵蓋 | `floatmap.window`、`floatmap.head`、`floatmap.zoom-in`、`floatmap.zoom-out`、`floatmap.zoom-fit`、`floatmap.close`、`floatmap.body`、`floatmap.svg` | 沒標的部分——文字、件數或說明：`#rwTitle` | 這次找到 9／9 段（實際頁面，寬度 390／1280） | 已核對存在 | :940 |
| 54 | `floatmap.gomap` | P1 | `goMapThen(f,fn)` | 非獨立 DOM 元件 |  | 行為規則或函式 | 原始碼有 | 程式行為存在 | :1249 |
| 55 | `cwin.window` | P1 | `#cwin`（`#cwHead`、`#cwTitle`、`#cwX`、`#cwBody`；卡片 `[data-cwe]`、部位膠囊 `[data-cwp]`、返回 `#cwBack`） | 部分涵蓋 | `cwin.window`、`cwin.head`、`cwin.close`、`cwin.body` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`[data-cwe]`、`[data-cwp]`；文字、件數或說明：`#cwTitle`；其他內部零件：`#cwBack` | 這次找到 8／8 段（實際頁面，寬度 390／1280） | 部分核對 | :939 |
| 56 | `imgzoom.viewer` | P1 | `.imgzoom`（`.imx`、`.imnav.imp/.imn`、`img`） | 部分涵蓋 | `imgzoom.viewer` | 沒標的部分——其他內部零件：`.imx`、`.imnav.imp/.imn`、`img` | 這次找到 4／4 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`img` | 部分核對 | :3708 |
| 57 | `global.esc-order` | P1 | 見下表 | 非獨立 DOM 元件 |  | 2026-12-22 改成一次只關一層（W3_ESC_SPEC_v3），R0.1 寫的順序不能再用 | 原始碼有 | 程式行為存在 | :1308 |
| 58 | `global.list.filters` | P1 | `#view-<v>>.filters` | 目前不納入標記 |  | N9：由程式依畫面寬度或篩選狀態產生、搬移或重建的外框，各分頁各有一份 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；只代入裝備分頁核對 | 部分核對 | :819 |
| 59 | `global.list.filters.chips` | P1 | `.chips#<id>>.chip[data-v][aria-pressed]`；預設值 `data-def`（只有 `#fEqFl`、`#fPrFl` 是 `here`，其他是 `all`） | 部分涵蓋 | `monsters.filter.type`、`items.filter.group`、`items.filter.rarity`、`npcs.filter.group`、`quests.filter.kind`、`quests.filter.town`、`equip.filter.part`、`equip.filter.sub`、`equip.filter.class`、`equip.filter.floor`、`equip.filter.rarity`、`props.filter.group`、`props.filter.sub`、`props.filter.sub2`、`props.filter.floor`、`props.filter.rarity`、`recipes.filter.category`、`recipes.filter.subtype` | 膠囊按鈕本身沒標（會重複）；各篩選的容器都已標 | 這次找到 3／3 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；只代入裝備分頁核對 | 部分核對 | :753 |
| 60 | `global.list.topf` | P1 | `.results>.topf`（裝 `TOPF` 列的 `.fgroup`） | 目前不納入標記 |  | N9：由程式依畫面寬度或篩選狀態產生、搬移或重建的外框，各分頁各有一份 | 這次找到 2／2 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`.fgroup` | 部分核對 |  |
| 61 | `global.list.rsel` | P1 | `.rhead>.rsel`（含 `<select>` 或 `.torsel` 的 `.fgroup`） | 目前不納入標記 |  | N9：由程式依畫面寬度或篩選狀態產生、搬移或重建的外框，各分頁各有一份 | 這次找到 3／3 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`.torsel`、`.fgroup` | 部分核對 |  |
| 62 | `global.list.actf` | P1 | `.rhead>.actf`（`.af[data-i]`、`.afm[data-p]`、`.afgl`、`.afx`） | 目前不納入標記 |  | N9：由程式依畫面寬度或篩選狀態產生、搬移或重建的外框，各分頁各有一份 | 這次找到 5／5 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`.afgl`、`.afx` | 部分核對 |  |
| 63 | `global.list.fbar` | P1 | `.filters>.fbar .fbtn[data-t="fopen"]`、`[data-t="nopen"]`；狀態 class `.filters.fopen`／`.nopen` | 目前不納入標記 |  | N9：由程式依畫面寬度或篩選狀態產生、搬移或重建的外框，各分頁各有一份 | 部分找到 2／4 段（實際頁面，寬度 390／1280）；沒觸發：`.filters.fopen`、`.nopen` | 部分核對 | :4508 |
| 64 | `global.list.grid` | P1 | `.browse .grid`（`#lMon`、`#lItem`、`#lNpc`、`#lEq`、`#lPr`、`#lRc`、`#lDg`、`#lCls`；任務是 `#lQ`，不是 `.grid`） | 已涵蓋但名稱不同 | `monsters.list.container`、`items.list.container`、`npcs.list.container`、`quests.list.container`、`equip.list.container`、`props.list.container`、`recipes.list.container`、`dungeons.list.container`、`classes.list.container` | 各分頁的清單容器已各自標成 `<view>.list.container` | 這次找到 11／11 段（實際頁面，寬度 390／1280） | 已核對存在 | :825 |
| 65 | `global.list.card` | P2 | `#l<X> .card[data-key="<type>\|<id>"][data-go="<type>\|<id>"]`（任務 `.qcard`） | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 2／2 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；只代入裝備分頁核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`.qcard` | 部分核對 |  |
| 66 | `global.codex-nav.subtabs` | P0 | `#codexTabs`；項目 `#codexTabs a[data-v="<view>"]` | 別名或重複描述 | `global.codextabs` | 正式清冊列：`global.codextabs` | 這次找到 2／2 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 部分核對 | :769 |
| 67 | `global.codex-nav.vtabs` | P0 | `#view-<v> .filters>.vtabs a[data-v="<view>"]` | 別名或重複描述 |  | 正式清冊列：`global.codextabs.vtabs` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；只代入裝備分頁核對 | 初步找到識別 | :753 |
| 68 | `global.codex-nav.count` | P2 | `#nMon` `#nEquip` `#nProp` `#nItem` `#nNpc` | 別名或重複描述 |  | 正式清冊列：`global.codextabs.count` | 這次找到 5／5 段（實際頁面，寬度 390／1280） | 已核對存在 | :770 |
| 69 | `global.browse.fbar` | P1 | `#view-<v> .filters>.fbar .fbtn[data-t="fopen"]` | 別名或重複描述 |  | 正式清冊列：`global.list.fbar` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；只代入裝備分頁核對 | 初步找到識別 | :4508 |
| 70 | `global.browse.topf` | P1 | `#view-<v> .results>.topf` | 別名或重複描述 |  | 正式清冊列：`global.list.topf` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；只代入裝備分頁核對 | 部分核對 | :4536 |
| 71 | `global.browse.rsel` | P1 | `#view-<v> .rhead>.rsel` | 別名或重複描述 |  | 正式清冊列：`global.list.rsel` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；只代入裝備分頁核對 | 部分核對 | :4541 |
| 72 | `global.browse.active-filters` | P1 | `#view-<v> .actf .af[data-i="<序號>"]` | 別名或重複描述 |  | 正式清冊列：`global.list.actf` | 這次找到 1／1 段（實際頁面，寬度 1280）；屬性值沒有逐一核對；只代入裝備分頁核對 | 初步找到識別 | :1292 |
| 73 | `global.search.codex-behavior` | P1 | `#q` | 別名或重複描述 | `global.search` | 正式清冊列：`global.search` | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :765 |
| 74 | `global.chips.factory` | P1 | `#<容器 id> .chip[data-v="<值>"]` | 別名或重複描述 |  | 正式清冊列：`global.list.filters.chips` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；只代入裝備分頁核對 | 初步找到識別 | :753 |
| 75 | `global.list.bindgo` | P0 | `[data-go]`、`[data-goview]` | 別名或重複描述 |  | 正式清冊列：`global.link.data-go`、`global.link.data-goview` | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 部分核對 | :1274 |
| 76 | `panel.shared.router` | P0 | `#pBody`（右側）、`#gvLayer .gvback:last-child .gvbody`（彈出） | 非獨立 DOM 元件 |  | 行為規則或函式 | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 部分核對 | :943 |
| 77 | `monsters.view.container` | P0 | `#view-monsters` | 已涵蓋但名稱不同 | `monsters.view` | 依正式名稱標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :818 |
| 78 | `monsters.list.header` | P2 | `#view-monsters .rhead`、`#cMon` | 目前不納入標記 |  | N1：只是文字、件數、標題或說明，不是控制項或容器 | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :825 |
| 79 | `monsters.filter.type` | P1 | `#fMonType .chip[data-v="all"\|"Boss"\|"Mini-Boss"\|"Monster"\|"Minion"]` | 部分涵蓋 | `monsters.filter.type` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fMonType .chip[data-v="all"\|"Boss"\|"Mini-Boss"\|"Monster"\|"Minion"]` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :753 |
| 80 | `monsters.filter.zone` | P1 | `#fMonZone`；值 `all`／`@dg`／`@wild`／區域 key | 已標記 | `monsters.filter.zone` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 部分核對 | :821 |
| 81 | `monsters.sort` | P1 | `#fMonSort`（num／diff／name／lv） | 已標記 | `monsters.sort` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :822 |
| 82 | `monsters.search` | P1 | `#q` | 非獨立 DOM 元件 |  | 搜尋比對規則；元素 `#q` 已標成 `global.search` | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :765 |
| 83 | `monsters.list.container` | P1 | `#lMon` | 已標記 | `monsters.list.container` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :825 |
| 84 | `monsters.list.card` | P2 | `#lMon .card[data-key="m\|<monster id>"]`（同值也在 `data-go`） | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1319 |
| 85 | `monsters.list.card.drops` | P2 | `#lMon .card .minis .slot` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :1090 |
| 86 | `monsters.avatar` | P2 | `.th img.face` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :1203 |
| 87 | `panel.monster.header` | P1 | `#pBody .phead`（無專屬 hook） | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody .phead` | 已核對存在 |  |
| 88 | `panel.monster.location` | P1 | `#pBody dl.facts button[data-go^="s\|"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody dl.facts button[data-go^="s\|"]` | 初步找到識別 |  |
| 89 | `panel.monster.spawns` | P1 | `#pBody button[data-rep="<f>\|<x>\|<z>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody button[data-rep="<f>\|<x>\|<z>"]` | 初步找到識別 |  |
| 90 | `panel.monster.map-link` | P1 | `#pBody button[data-spot="<spot id>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody button[data-spot="<spot id>"]` | 初步找到識別 |  |
| 91 | `panel.monster.drops` | P0 | `#pBody ul.rows button.lrow[data-go="i\|<ITEMS key>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody ul.rows button.lrow[data-go="i\|<ITEMS key>"]` | 初步找到識別 |  |
| 92 | `panel.monster.quests` | P1 | `#pBody button.lrow[data-go="t\|<town id>"]`（在「相關任務」下） | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody button.lrow[data-go="t\|<town id>"]` | 初步找到識別 |  |
| 93 | `panel.monster.hints` | P2 | `#pBody .hint`、`#pBody .hint.cdx` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 初步找到識別 | :1214 |
| 94 | `panel.monster.photo-note` | P2 | `#pBody .hint.mph` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 1280） | 初步找到識別 | :1214 |
| 95 | `panel.monster.reports` | P1 | `#pBody .repfig`、`button[data-rep]`、`a.replink[data-repgo="R000N"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 3／3 段（實際頁面，寬度 390／1280；其中 `#pBody .repfig` 只有面板內容樣板）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`button[data-rep]`、`a.replink[data-repgo="R000N"]` | 部分核對 |  |
| 96 | `panel.monster.sources` | P2 | `#pBody .srcn.srcend`（手機 `details.srcfold`） | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 2／2 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody .srcn.srcend` | 部分核對 |  |
| 97 | `equip.view.container` | P0 | `#view-equip` | 已涵蓋但名稱不同 | `equip.view` | 依正式名稱標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :867 |
| 98 | `equip.list.header` | P2 | `#view-equip .rhead`、`#cEq` | 目前不納入標記 |  | N1：只是文字、件數、標題或說明，不是控制項或容器 | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :825 |
| 99 | `equip.filter.part` | P1 | `#fEqPart .chip[data-v="all"\|"weapon"\|"off"\|"armor"\|"acc"]` | 部分涵蓋 | `equip.filter.part` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fEqPart .chip[data-v="all"\|"weapon"\|"off"\|"armor"\|"acc"]` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :753 |
| 100 | `equip.filter.sub` | P1 | `#gEqSub`、`#fEqSub .chip[data-v="<cat 或 slot>"]` | 部分涵蓋 | `equip.filter.sub.group`、`equip.filter.sub` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fEqSub .chip[data-v="<cat 或 slot>"]` | 這次找到 2／2 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 部分核對 | :870 |
| 101 | `equip.filter.class` | P1 | `#fEqClass .chip[data-v="guerrier"\|"archer"\|…]` | 部分涵蓋 | `equip.filter.class` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fEqClass .chip[data-v="guerrier"\|"archer"\|…]` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :753 |
| 102 | `equip.filter.floor` | P1 | `#fEqFl .chip[data-v="here"\|"only"\|"all"]` | 部分涵蓋 | `equip.filter.floor` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fEqFl .chip[data-v="here"\|"only"\|"all"]` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :753 |
| 103 | `equip.filter.rarity` | P1 | `#fEqRar .chip[data-v="c"\|"b"\|"a"\|"s"\|"splus"]` | 部分涵蓋 | `equip.filter.rarity` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fEqRar .chip[data-v="c"\|"b"\|"a"\|"s"\|"splus"]` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :753 |
| 104 | `equip.filter.level` | P1 | `#fEqMin`、`#fEqMax` | 已涵蓋但名稱不同 | `equip.filter.level.min`、`equip.filter.level.max` | 依正式名稱標記 | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :874 |
| 105 | `equip.sort` | P1 | `#fEqSort`（lv／lvd／rar／name） | 已標記 | `equip.sort` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :875 |
| 106 | `equip.filter.effect-input` | P1 | `#fEqEff` | 已標記 | `equip.filter.effect-input` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :877 |
| 107 | `equip.filter.effect-popup` | P1 | `#effPop`；模式 `#effPop [data-effm="and"\|"or"]`；選項 `#effPop .effo[data-eff="<中文效果名>"]`；清除 `#effPop .effo.clr[dat`… | 部分涵蓋 | `equip.filter.effect-popup` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#effPop [data-effm="and"\|"or"]`、`#effPop .effo[data-eff="<中文效果名>"]`、`#effPop .effo.clr[data-eff=""]` | 這次找到 4／4 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 部分核對 | :877 |
| 108 | `equip.search` | P1 | `#q` | 非獨立 DOM 元件 |  | 搜尋比對規則；元素 `#q` 已標成 `global.search` | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :765 |
| 109 | `equip.list.container` | P1 | `#lEq` | 已標記 | `equip.list.container` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :880 |
| 110 | `equip.list.card` | P2 | `#lEq .card[data-key="e\|<oid>"]` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1319 |
| 111 | `equip.list.card.stat` | P2 | `#lEq .card .estat` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :2396 |
| 112 | `panel.equip.header` | P1 | `#pBody .phead` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody .phead` | 已核對存在 |  |
| 113 | `panel.equip.stats` | P2 | `#pBody dl.stats` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody dl.stats` | 初步找到識別 |  |
| 114 | `panel.equip.patch-note` | P2 | `#pBody .note.warn`（無專屬 hook） | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody .note.warn` | 初步找到識別 |  |
| 115 | `panel.equip.gst-note` | P2 | `#pBody .note`（以文字「🎮」開頭辨認） | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody .note` | 已核對存在 |  |
| 116 | `panel.equip.set` | P1 | `#pBody table.settbl`、成員 `#pBody button.linkbtn[data-go]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 2／2 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody table.settbl`、`#pBody button.linkbtn[data-go]` | 部分核對 |  |
| 117 | `panel.equip.obtain` | P1 | `#pBody ul.glist`、`#pBody ul.rows button[data-go]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 2／2 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody ul.glist`、`#pBody ul.rows button[data-go]` | 部分核對 |  |
| 118 | `panel.equip.dungeon-chest` | P1 | `#pBody button.lrow[data-go^="s\|"]`（在「地下城寶箱」下） | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（只有面板內容樣板，沒有實際打開）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody button.lrow[data-go^="s\|"]` | 初步找到識別 |  |
| 119 | `panel.equip.gacha` | P2 | `#pBody ul.glist`（「轉蛋」下） | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody ul.glist` | 初步找到識別 |  |
| 120 | `panel.equip.how` | P0 | NPC 列 `#pBody ul.recipes button.lrow[data-go="n\|n<f>_<i>"]`；查看配方 `#pBody .gobtns button[data-goview="recipes\|r`… | 目前不納入標記 |  | D6（2026-12-13）之後改成 `data-d6="craft"`／`"sell"` 兩段，見 A2。N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 2／2 段（實際頁面，寬度 1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody ul.recipes button.lrow[data-go="n\|n<f>_<i>"]`、`#pBody .gobtns button[data-goview="recipes\|r\|<N>"]` | 初步找到識別 |  |
| 121 | `panel.equip.sources` | P2 | `#pBody .srcn.srcend` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody .srcn.srcend` | 已核對存在 |  |
| 122 | `props.view.container` | P0 | `#view-props` | 已涵蓋但名稱不同 | `props.view` | 依正式名稱標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :884 |
| 123 | `props.list.header` | P2 | `#cPr` | 目前不納入標記 |  | N1：只是文字、件數、標題或說明，不是控制項或容器 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :895 |
| 124 | `props.filter.group` | P1 | `#fPrGroup .chip[data-v="all"\|"消耗品"\|"符文・強化"\|"工具"\|"鑰匙"\|"活動"]` | 部分涵蓋 | `props.filter.group` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fPrGroup .chip[data-v="all"\|"消耗品"\|"符文・強化"\|"工具"\|"鑰匙"\|"活動"]` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :753 |
| 125 | `props.filter.sub` | P1 | `#gPrSub`、`#fPrSub .chip[data-v="<中文細分名>"]` | 部分涵蓋 | `props.filter.sub.group`、`props.filter.sub` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fPrSub .chip[data-v="<中文細分名>"]` | 這次找到 2／2 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 部分核對 | :887 |
| 126 | `props.filter.sub2` | P1 | `#gPrSub2`、`#fPrSub2 .chip[data-v="tool_pick"\|"tool_axe"\|"tool_hoe"]` | 部分涵蓋 | `props.filter.sub2.group`、`props.filter.sub2` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fPrSub2 .chip[data-v="tool_pick"\|"tool_axe"\|"tool_hoe"]` | 這次找到 2／2 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 部分核對 | :888 |
| 127 | `props.filter.floor` | P1 | `#fPrFl .chip[data-v="here"\|"only"\|"all"]` | 部分涵蓋 | `props.filter.floor` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fPrFl .chip[data-v="here"\|"only"\|"all"]` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :753 |
| 128 | `props.filter.rarity` | P1 | `#fPrRar .chip[data-v="c"…"splus"]` | 部分涵蓋 | `props.filter.rarity` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fPrRar .chip[data-v="c"…"splus"]` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :753 |
| 129 | `props.sort` | P1 | `#fPrSort`（name／rar／lv） | 已標記 | `props.sort` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :891 |
| 130 | `props.search` | P1 | `#q` | 非獨立 DOM 元件 |  | 搜尋比對規則；元素 `#q` 已標成 `global.search` | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :765 |
| 131 | `props.list.container` | P1 | `#lPr` | 已標記 | `props.list.container` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :895 |
| 132 | `props.list.card` | P2 | `#lPr .card[data-key="p\|<oid>"]` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1319 |
| 133 | `panel.prop.header` | P1 | `#pBody .phead` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody .phead` | 已核對存在 |  |
| 134 | `panel.prop.effects` | P2 | `#pBody ul.gieff` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody ul.gieff` | 初步找到識別 |  |
| 135 | `panel.prop.obtain` | P1 | `#pBody ul.rows button[data-go]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody ul.rows button[data-go]` | 已核對存在 |  |
| 136 | `panel.prop.dungeon-chest` | P1 | `#pBody button[data-go^="s\|"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody button[data-go^="s\|"]` | 初步找到識別 |  |
| 137 | `panel.prop.gacha` | P2 | `#pBody ul.glist` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody ul.glist` | 初步找到識別 |  |
| 138 | `panel.prop.how` | P0 | `#pBody ul.recipes button[data-go="n\|…"]`、`#pBody .gobtns button[data-goview="recipes\|r\|<N>"]` | 目前不納入標記 |  | 同上，見 A2。N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 2／2 段（實際頁面，寬度 1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody ul.recipes button[data-go="n\|…"]`、`#pBody .gobtns button[data-goview="recipes\|r\|<N>"]` | 初步找到識別 |  |
| 139 | `panel.prop.sources` | P2 | `#pBody .srcn.srcend` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody .srcn.srcend` | 已核對存在 |  |
| 140 | `items.view.container` | P0 | `#view-items` | 已涵蓋但名稱不同 | `items.view` | 依正式名稱標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :829 |
| 141 | `items.list.header` | P2 | `#cItem` | 目前不納入標記 |  | N1：只是文字、件數、標題或說明，不是控制項或容器 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :841 |
| 142 | `items.filter.group` | P1 | `#fItemGroup .chip[data-v="all"\|"怪物掉落物"\|"材料"\|"作物"\|"礦物"\|"木材"\|"漁獲"\|"官網未收錄"]` | 部分涵蓋 | `items.filter.group` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fItemGroup .chip[data-v="all"\|"怪物掉落物"\|"材料"\|"作物"\|"礦物"\|"木材"\|"漁獲"\|"官網未收錄"]` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :753 |
| 143 | `items.filter.rarity` | P1 | `#fItemRar .chip[data-v="c"…"splus"]` | 部分涵蓋 | `items.filter.rarity` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fItemRar .chip[data-v="c"…"splus"]` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :753 |
| 144 | `items.filter.quest` | P1 | `#fItemQuest` | 已標記 | `items.filter.quest` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :834 |
| 145 | `items.filter.drop` | P1 | `#fItemDrop` | 已標記 | `items.filter.drop` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :835 |
| 146 | `items.filter.floor-only` | P1 | `#fItemAll` | 已標記 | `items.filter.floor-only` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :836 |
| 147 | `items.sort` | P1 | `#fItemSort`（name／rar／src／need） | 已標記 | `items.sort` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :837 |
| 148 | `items.note` | P2 | `#view-items .filters>.note` | 目前不納入標記 |  | N1：只是文字、件數、標題或說明，不是控制項或容器 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :839 |
| 149 | `items.search` | P1 | `#q` | 非獨立 DOM 元件 |  | 搜尋比對規則；元素 `#q` 已標成 `global.search` | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :765 |
| 150 | `items.list.container` | P1 | `#lItem` | 已標記 | `items.list.container` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :841 |
| 151 | `items.list.card` | P2 | 本站：`#lItem .card[data-key="i\|<ITEMS key>"]`；官網材料：`#lItem .card[data-key="p\|<oid>"]` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 2／2 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1319 |
| 152 | `items.list.monster-heading` | P2 | `#lItem .npcgh` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 1280） | 初步找到識別 | :1636 |
| 153 | `panel.item.header` | P1 | `#pBody .phead` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody .phead` | 已核對存在 |  |
| 154 | `panel.item.stats` | P2 | `#pBody dl.stats`、`#pBody table.settbl` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 2／2 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody dl.stats`、`#pBody table.settbl` | 部分核對 |  |
| 155 | `panel.item.obtain` | P1 | 怪物 `#pBody button.lrow[data-go="m\|<id>"]`；採集點 `#pBody button.lrow[data-go="s\|<id>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 2／2 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody button.lrow[data-go="m\|<id>"]`、`#pBody button.lrow[data-go="s\|<id>"]` | 初步找到識別 |  |
| 156 | `panel.item.obtain-map` | P1 | `#pBody .qmap`、`#pBody button[data-imap="<ITEMS key>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 2／2 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody .qmap`、`#pBody button[data-imap="<ITEMS key>"]` | 初步找到識別 |  |
| 157 | `panel.item.uses` | P1 | `#pBody button.lrow[data-go="t\|<town id>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody button.lrow[data-go="t\|<town id>"]` | 初步找到識別 |  |
| 158 | `panel.item.crafts` | P0 | `#pBody ul.recipes button.lrow[data-go="e\|…"\|"p\|…"\|"r\|<N>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody ul.recipes button.lrow[data-go="e\|…"\|"p\|…"\|"r\|<N>"]` | 初步找到識別 |  |
| 159 | `panel.item.sources` | P2 | `#pBody .note.warn`（最後的配方提示） | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody .note.warn` | 初步找到識別 |  |
| 160 | `npcs.view.container` | P0 | `#view-npcs` | 已涵蓋但名稱不同 | `npcs.view` | 依正式名稱標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :844 |
| 161 | `npcs.list.header` | P2 | `#cNpc` | 目前不納入標記 |  | N1：只是文字、件數、標題或說明，不是控制項或容器 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :850 |
| 162 | `npcs.filter.group` | P1 | `#fNpcGrp .chip[data-v="all"\|"potion"\|"loot"\|"key"\|"acc"\|"gear"\|"mat"\|"tool"\|"travel"\|"beggar"\|"other"]` | 部分涵蓋 | `npcs.filter.group` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fNpcGrp .chip[data-v="all"\|"potion"\|"loot"\|"key"\|"acc"\|"gear"\|"mat"\|"tool"\|"travel"\|"beggar"\|"other"]` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :753 |
| 163 | `npcs.filter.area` | P1 | `#fNpcArea`；值＝最近城鎮／地點的**英文名 `b.n`**、`~wild`、`~nopos` | 已標記 | `npcs.filter.area` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 部分核對 | :847 |
| 164 | `npcs.search` | P1 | `#q` | 非獨立 DOM 元件 |  | 搜尋比對規則；元素 `#q` 已標成 `global.search` | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :765 |
| 165 | `npcs.list.container` | P1 | `#lNpc` | 已標記 | `npcs.list.container` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :850 |
| 166 | `npcs.list.area-heading` | P2 | `#lNpc .npcgh` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :1636 |
| 167 | `npcs.list.card` | P2 | `#lNpc .card[data-key="n\|n<f>_<i>"]` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1319 |
| 168 | `panel.npc.header` | P1 | `#pBody .phead` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody .phead` | 已核對存在 |  |
| 169 | `panel.npc.map-link` | P1 | `#pBody button[data-rep="<f>\|<x>\|<z>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody button[data-rep="<f>\|<x>\|<z>"]` | 初步找到識別 |  |
| 170 | `panel.npc.crafts` | P0 | `#pBody ul.recipes button.lrow[data-go="e\|…"\|"p\|…"\|"r\|<N>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody ul.recipes button.lrow[data-go="e\|…"\|"p\|…"\|"r\|<N>"]` | 初步找到識別 |  |
| 171 | `panel.npc.shop` | P1 | 同上 | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 只由原始碼確認：NPC 面板用 `isShop` 分出「販售」段（:2122）；沒有實際核對畫面 | 程式行為存在 | :2122 |
| 172 | `panel.npc.buyback` | P1 | `#pBody ul.bbl button.lrow[data-go]`（沒對到的是 `div.lrow`） | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 2／2 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`div.lrow` | 部分核對 |  |
| 173 | `panel.npc.note` | P2 | `#pBody .note`；回收表 `#pBody ul.rows button.lrow[data-go]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 2／2 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody .note`、`#pBody ul.rows button.lrow[data-go]` | 已核對存在 |  |
| 174 | `panel.npc.sources` | P2 | `#pBody .srcn.srcend` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody .srcn.srcend` | 已核對存在 |  |
| 175 | `map.view.section` | P0 | `#view-map` | 已涵蓋但名稱不同 | `map.view` | 依正式名稱標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :778 |
| 176 | `map.view.stage` | P0 | `#stage` | 已標記 | `map.view.stage` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :779 |
| 177 | `map.view.world` | P0 | `#world` | 已標記 | `map.view.world` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :780 |
| 178 | `map.base.image` | P1 | `#mapImg`、`#mapLo` | 已標記 | `map.base.image`、`map.base.preview` |  | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :780 |
| 179 | `map.overlay.no-map` | P2 | `#noMap` | 已標記 | `map.overlay.no-map` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :781 |
| 180 | `map.base.tiles` | P1 | `#tiles`（`data-base`、`data-f`），子 img class `l0`/`l1`/`mid`/`hi` | 已標記 | `map.base.tiles` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 部分核對 | :780 |
| 181 | `map.legend.base-button@f1-2` | P1 | `#baseBtn` | 已涵蓋但名稱不同 | `map.legend.base-button` | 依正式名稱標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :787 |
| 182 | `map.legend.filter-button` | P1 | `#filterBtn`（`aria-controls=fpanel`） | 已標記 | `map.legend.filter-button` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 部分核對 | :786 |
| 183 | `map.legend.dungeon-select@f1` | P2 | `#dgSel` | 已標記 | `map.legend.dungeon-select@f1` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :788 |
| 184 | `map.legend.dungeon-back@f1` | P1 | `#dgBack` | 已標記 | `map.legend.dungeon-back@f1` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :788 |
| 185 | `map.legend.layer-select@f1` | P1 | `#layerSel` | 已標記 | `map.legend.layer-select@f1` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :789 |
| 186 | `map.filter.panel` | P1 | `#fpanel`、`#fpCats`、`#fpAll`、`#fpX` | 已標記 | `map.filter.panel`、`map.filter.panel.all`、`map.filter.panel.close`、`map.filter.panel.categories` |  | 這次找到 4／4 段（實際頁面，寬度 390／1280） | 已核對存在 | :791 |
| 187 | `map.filter.npc-groups` | P1 | `#fpNpcWrap`、`#fpNpcBody`、`#fpNpc [data-k="npc:<組>"]`、`#fpNpcAll`、`#fpNpcNone` | 部分涵蓋 | `map.filter.npc-groups`、`map.filter.npc-groups.body`、`map.filter.npc-groups.all`、`map.filter.npc-groups.list`、`map.filter.npc-groups.none` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fpNpc [data-k="npc:<組>"]` | 這次找到 5／5 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 部分核對 | :794 |
| 188 | `map.filter.npc-flyout` | P2 | `#fpFly` | 已標記 | `map.filter.npc-flyout` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :798 |
| 189 | `map.overlay.note` | P2 | `#mapNote` | 已標記 | `map.overlay.note` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :782 |
| 190 | `map.overlay.credit` | P2 | `#jmCredit`（`.r`、`.r.f`、`.r.o`） | 部分涵蓋 | `map.overlay.credit` | 沒標的部分——文字、件數或說明：`.r`、`.r.f`、`.r.o` | 部分找到 3／4 段（實際頁面，寬度 390／1280）；沒觸發：`.r.o`；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`.r`、`.r.f` | 部分核對 | :783 |
| 191 | `map.overlay.search-hint` | P1 | `#srchHint`、`#srchTxt`、`#srchClr` | 部分涵蓋 | `map.overlay.search-hint`、`map.overlay.search-hint.clear` | 沒標的部分——文字、件數或說明：`#srchTxt` | 這次找到 3／3 段（實際頁面，寬度 390／1280） | 已核對存在 | :784 |
| 192 | `map.hud.coord` | P2 | `#coord` | 目前不納入標記 |  | N1：只是文字、件數、標題或說明，不是控制項或容器 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :800 |
| 193 | `map.zoom.buttons` | P1 | `.zoombtns #zin`、`#zout`、`#zfit` | 已涵蓋但名稱不同 | `map.zoom.in`、`map.zoom.out`、`map.zoom.fit` | 依正式名稱標記 | 這次找到 3／3 段（實際頁面，寬度 390／1280） | 已核對存在 | :802 |
| 194 | `map.overlay.route-bar` | P2 | `#routeBar`、`#routeName`、`#routeX` | 部分涵蓋 | `map.overlay.route-bar`、`map.overlay.route-bar.close` | 沒標的部分——文字、件數或說明：`#routeName` | 這次找到 3／3 段（實際頁面，寬度 390／1280） | 已核對存在 | :801 |
| 195 | `map.marker.town` | P2 | `#world .town[data-t="<town.id>"]` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1299 |
| 196 | `map.marker.spot` | P2 | `#world .town[data-s="<spot.id>"]`、`#world .zone[data-s="<spot.id>"]` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 2／2 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1298 |
| 197 | `map.marker.area-outline` | P2 | `.areas path[data-s="<spot.id>"]` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1298 |
| 198 | `map.marker.monster-thumb` | P2 | `[data-id="<m.id>"][data-key="m\|<m.id>"]` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :2650 |
| 199 | `map.marker.boss-spawn` | P2 | `#world .bsp[data-id][data-key="m\|<m.id>"]` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :2650 |
| 200 | `map.marker.npc` | P2 | `#world .npc[data-n="n<f>_<i>"]` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :4443 |
| 201 | `map.marker.rpin` | P2 | `#world .rpin` | 目前不納入標記 |  | 座標提示，一次只有一個：`repPin()`（:4436）先移除舊的再建立新的。N11：換樓層或特定操作時才產生、重建的元件，前三批都沒有提出；沒有查到必須加標記的用途 | 原始碼有，沒有觸發 | 初步找到識別 | :4436 |
| 202 | `map.marker.declutter` | P2 | `.tname`、`.zlabel` 加 `.moved` | 非獨立 DOM 元件 |  | 行為規則或函式 | 這次找到 3／3 段（實際頁面，寬度 390／1280） | 已核對存在 | :4327 |
| 203 | `map.side.list` | P1 | `#zlist` | 已標記 | `map.side.list` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :805 |
| 204 | `map.side.section` | P2 | `#zlist .zsec[data-k="<標題文字>"]` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1319 |
| 205 | `map.side.row` | P2 | `#zlist .zrow[data-s]`（地點）、`.zrow[data-tp]`（城鎮／首領／NPC，值是**搜尋用文字**）、`.zrow[data-z]`（位置未知的區域 key） | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 3／3 段（實際頁面，寬度 390／1280） | 已核對存在 | :1298 |
| 206 | `map.edit.calibration` | P2 | `#editToggle`、`#exportBtn`、`#resetBtn`、`#exportBox`、`#editbar`、`.zrow .place` | 目前不納入標記 |  | N6：只有網址加 ?edit 的校正模式才用 | 這次找到 6／6 段（實際頁面，寬度 390／1280） | 部分核對 | :808 |
| 207 | `map.dungeon-mode@f1` | P1 | `#stage.dgmode`；入口 `[data-dgmap="<dg id>"]` | 非獨立 DOM 元件 |  | 只是 `body` 或 `#stage` 上的狀態 class | 這次找到 2／2 段（實際頁面，寬度 1280）；屬性值沒有逐一核對 | 初步找到識別 | :779 |
| 208 | `map.panel.under-button@f1` | P2 | `[data-under="<顯示名稱>"][data-ux][data-uz]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`[data-under="<顯示名稱>"][data-ux][data-uz]` | 初步找到識別 |  |
| 209 | `map.base.tile-loader` | P2 | N/A | 非獨立 DOM 元件 |  | 行為規則或函式 | 原始碼有 | 程式行為存在 | :4155 |
| 210 | `quests.view.section` | P0 | `#view-quests` | 已涵蓋但名稱不同 | `quests.view` | 依正式名稱標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :854 |
| 211 | `quests.filter.kind` | P1 | `#fQKind .chip[data-v="main"\|"side"]` | 部分涵蓋 | `quests.filter.kind` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fQKind .chip[data-v="main"\|"side"]` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :753 |
| 212 | `quests.filter.town` | P1 | `#gQTown`、`#fQTown .chip[data-v="<town.id>"\|"all"]` | 部分涵蓋 | `quests.filter.town.group`、`quests.filter.town` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fQTown .chip[data-v="<town.id>"\|"all"]` | 這次找到 2／2 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 部分核對 | :857 |
| 213 | `quests.filter.sort` | P1 | `#gQSort`、`#fQSort`（town/xp/col） | 已涵蓋但名稱不同 | `quests.sort.group`、`quests.sort` | 依正式名稱標記 | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :858 |
| 214 | `quests.filter.notes` | P2 | `#qNoteMain`、`#qNoteSide` | 已涵蓋但名稱不同 | `quests.filter.notes.main`、`quests.filter.notes.side` | 依正式名稱標記 | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :860 |
| 215 | `quests.list.container` | P1 | `#lQ`、`#hQ`、`#cQ` | 部分涵蓋 | `quests.list.container` | 沒標的部分——文字、件數或說明：`#hQ`、`#cQ` | 這次找到 3／3 段（實際頁面，寬度 390／1280） | 已核對存在 | :863 |
| 216 | `quests.list.main-card` | P2 | `#lQ [data-key="q\|mq<f>_<i>"]`（同值 `data-go`） | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#lQ [data-key="q\|mq<f>_<i>"]` | 初步找到識別 |  |
| 217 | `quests.list.side-card` | P2 | `#lQ [data-key="q\|q<i>"]`（第 1 層）／`[data-key="q\|f<f>q<i>"]`（第 2、3 層） | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 2／2 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#lQ [data-key="q\|q<i>"]`、`[data-key="q\|f<f>q<i>"]` | 初步找到識別 |  |
| 218 | `quests.list.town-heading` | P2 | `#lQ .qtown h3 [data-go="t\|<town.id>"]` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 1280）；屬性值沒有逐一核對 | 初步找到識別 | :1274 |
| 219 | `panel.quest.body` | P1 | `#pBody`（`stack` 最上層 type `q`） | 部分涵蓋 | `panel.body` | 內容放在 `#pBody`，容器已標成 `panel.body`；裡面的內容區塊沒標 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 部分核對 | :943 |
| 220 | `panel.quest.step-coord` | P2 | `#pBody .mqs [data-rep="<f>\|<x>\|<z>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1281 |
| 221 | `panel.quest.route-mini` | P2 | `#pBody .qmap svg g[data-xz="x,z …"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`#pBody .qmap svg g[data-xz="x,z …"]` | 初步找到識別 |  |
| 222 | `panel.quest.route-button` | P1 | `#pBody [data-route="<quest id>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1283 |
| 223 | `floatmap.route-window` | P0 | `#rwin`、`#rwHead`、`#rwTitle`、`#rwIn`、`#rwOut`、`#rwFit`、`#rwX`、`#rwBody`、`#rwSvg` | 別名或重複描述 | `floatmap.window` | 正式清冊列：`floatmap.window` | 這次找到 9／9 段（實際頁面，寬度 390／1280） | 已核對存在 | :940 |
| 224 | `panel.quest.town-link` | P2 | `[data-go="t\|<qq.town>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`[data-go="t\|<qq.town>"]` | 初步找到識別 |  |
| 225 | `panel.quest.images@f1` | P2 | `#pBody .stimg a[data-imgzoom]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 初步找到識別 | :2133 |
| 226 | `recipes.view.section` | P0 | `#view-recipes` | 已涵蓋但名稱不同 | `recipes.view` | 依正式名稱標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :899 |
| 227 | `recipes.filter.category` | P1 | `#fRcCat .chip[data-v="all\|weapon\|armor\|acc\|potion\|key\|other"]` | 部分涵蓋 | `recipes.filter.category` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fRcCat .chip[data-v="all\|weapon\|armor\|acc\|potion\|key\|other"]` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :753 |
| 228 | `recipes.filter.subtype` | P1 | `#gRcSub`、`#fRcSub .chip[data-v="<eqSub>\|?\|all"]` | 部分涵蓋 | `recipes.filter.subtype.group`、`recipes.filter.subtype` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fRcSub .chip[data-v="<eqSub>\|?\|all"]` | 這次找到 2／2 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 部分核對 | :902 |
| 229 | `recipes.filter.npc` | P1 | `#fRcNpc option[value="<NPC 名稱>"]` | 部分涵蓋 | `recipes.filter.npc` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`#fRcNpc option[value="<NPC 名稱>"]` | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :903 |
| 230 | `recipes.filter.sort` | P1 | `#fRcSort`（npc/lv/name） | 已涵蓋但名稱不同 | `recipes.sort` | 依正式名稱標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :904 |
| 231 | `recipes.list.container` | P1 | `#lRc`、`#cRc` | 部分涵蓋 | `recipes.list.container` | 沒標的部分——文字、件數或說明：`#cRc` | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :908 |
| 232 | `recipes.list.card` | P2 | `#lRc [data-key="r\|<ALLREC 索引>"]`（同值 `data-go`） | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1319 |
| 233 | `panel.recipe.body` | P1 | `#pBody`（type `r`） | 部分涵蓋 | `panel.body` | 內容放在 `#pBody`，容器已標成 `panel.body`；裡面的內容區塊沒標 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 部分核對 | :943 |
| 234 | `panel.recipe.npc-link` | P2 | `[data-go="n\|n<f>_<i>"]`、`[data-rep="<f>\|<x>\|<z>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 2／2 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`[data-go="n\|n<f>_<i>"]`、`[data-rep="<f>\|<x>\|<z>"]` | 初步找到識別 |  |
| 235 | `panel.recipe.material-row` | P2 | `[data-go="i\|<ITEMS key>"\|"e\|<oid>"\|"p\|<oid>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`[data-go="i\|<ITEMS key>"\|"e\|<oid>"\|"p\|<oid>"]` | 初步找到識別 |  |
| 236 | `panel.recipe.dungeon-use` | P2 | `[data-go="s\|<spot.id>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`[data-go="s\|<spot.id>"]` | 初步找到識別 |  |
| 237 | `panel.recipe.goview` | P2 | `[data-goview="equip\|e\|<oid>"\|"props\|p\|<oid>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`[data-goview="equip\|e\|<oid>"\|"props\|p\|<oid>"]` | 初步找到識別 |  |
| 238 | `panel.item.recipe-goview` | P1 | `[data-goview="recipes\|r\|<ALLREC 索引>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`[data-goview="recipes\|r\|<ALLREC 索引>"]` | 初步找到識別 |  |
| 239 | `recipes.logic.is-shop` | P1 | N/A | 非獨立 DOM 元件 |  | 行為規則或函式 | 原始碼有 | 程式行為存在 | :1839 |
| 240 | `recipes.logic.miss-of` | P2 | `.mats` 裡的「??? ×?」 | 非獨立 DOM 元件 |  | 行為規則或函式 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :1808 |
| 241 | `dungeons.view.section` | P0 | `#view-dungeons` | 已涵蓋但名稱不同 | `dungeons.view` | 依正式名稱標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :912 |
| 242 | `dungeons.list.container` | P1 | `#lDg`、`#cDg` | 部分涵蓋 | `dungeons.list.container` | 沒標的部分——文字、件數或說明：`#cDg` | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :916 |
| 243 | `dungeons.list.card` | P2 | `#lDg [data-key="d\|<event.id>"]`、`#lDg [data-key="s\|<spot.id>"]` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 2／2 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1319 |
| 244 | `panel.inline.mode` | P0 | `body.cls-inline`、`body.cls-one`、CSS 變數 `--clsw/--clsl/--clst` | 別名或重複描述 |  | 和 `panel.inline` 是同一件事 | 這次找到 1／1 段（實際頁面，寬度 1280） | 部分核對 | :1260 |
| 245 | `panel.dungeon.body` | P1 | `#pBody .dgsplit` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 1280） | 已核對存在 | :1469 |
| 246 | `panel.dungeon.entry-map-link` | P2 | `[data-spot="<spot.id>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`[data-spot="<spot.id>"]` | 初步找到識別 |  |
| 247 | `panel.dungeon.map@f1` | P1 | `.dgmap [data-dgmap="<dg id>"]`（圖和文字連結各一個） | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 1280）；屬性值沒有逐一核對 | 初步找到識別 | :1427 |
| 248 | `panel.dungeon.key-row` | P2 | `[data-go="r\|<ALLREC 索引>"]` 或 `[data-go="p\|<oid>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 2／2 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`[data-go="r\|<ALLREC 索引>"]`、`[data-go="p\|<oid>"]` | 初步找到識別 |  |
| 249 | `panel.dungeon.loot-row` | P2 | `.dgloot [data-go]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 1280） | 已核對存在 | :1274 |
| 250 | `panel.event-dungeon.body@f1` | P1 | `#pBody`（type `d`） | 部分涵蓋 | `panel.body` | 內容放在 `#pBody`，容器已標成 `panel.body`；裡面的內容區塊沒標 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 部分核對 | :943 |
| 251 | `panel.item.dungeon-source` | P2 | `[data-go="s\|<spot.id>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`[data-go="s\|<spot.id>"]` | 初步找到識別 |  |
| 252 | `classes.view.section` | P0 | `#view-classes` | 已涵蓋但名稱不同 | `classes.view` | 依正式名稱標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :920 |
| 253 | `classes.list.container` | P1 | `#lCls`、`#cCls` | 部分涵蓋 | `classes.list.container` | 沒標的部分——文字、件數或說明：`#cCls` | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :925 |
| 254 | `classes.list.card` | P2 | `#lCls [data-key="c\|<class.id>"]` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1319 |
| 255 | `panel.class.body` | P1 | `#pBody .cls2`、`details.clsfold`、`details.gskwiki`、`details.gskup` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 4／4 段（實際頁面，寬度 390／1280） | 部分核對 | :1980 |
| 256 | `panel.class.equip-button` | P1 | `[data-eqcls="<class.id>"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`[data-eqcls="<class.id>"]` | 初步找到識別 |  |
| 257 | `panel.class.builds-link` | P2 | `.clsbtns a[href*="saominecraft.com/builds"]` | 目前不納入標記 |  | N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :1984 |
| 258 | `cwin.class-equipment.window` | P1 | `#cwin`、`#cwHead`、`#cwTitle`、`#cwX`、`#cwBody`、`[data-cwp="<cat>"]`、`[data-cwe="<oid>"][data-key="e\|<oid>"]`、`#`… | 別名或重複描述 | `cwin.window` | 正式清冊列：`cwin.window` | 這次找到 8／8 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 部分核對 | :939 |
| 259 | `bosses.view.section` | P0 | `#view-bosses`、`#bWrap` | 已涵蓋但名稱不同 | `bosses.view`、`bosses.view.wrap` | 依正式名稱標記 | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :929 |
| 260 | `bosses.view.card` | P2 | `#bWrap article.bcard` | 目前不納入標記 |  | N5：第四批候選；站長 2026-12-26 選 E，不做 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :2065 |
| 261 | `bosses.card.figure-toggle` | P2 | `.bfig img[data-v34][data-vf]`、`.bview [data-bv="34"\|"f"]` | 目前不納入標記 |  | N5：第四批候選；站長 2026-12-26 選 E，不做 | 這次找到 2／2 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 部分核對 | :2567 |
| 262 | `bosses.card.schedule` | P2 | `#bWrap ul.sched` | 目前不納入標記 |  | N5：第四批候選；站長 2026-12-26 選 E，不做 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :2582 |
| 263 | `bosses.card.floor-boss-link` | P2 | `#bWrap .flboss [data-go="m\|<m.id>"]` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 初步找到識別 | :1274 |
| 264 | `report.view` | P0 | `#view-report`（內層 `#rWrap`） | 已標記 | `report.view`、`report.view.wrap` |  | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :932 |
| 265 | `report.route` | P0 | `#report`、`#feedback`、`#f{N}-report`、`#f{N}-feedback` | 非獨立 DOM 元件 |  | 網址規則或函式，不是 DOM 元件 | 原始碼有 | 程式行為存在 | :4519 |
| 266 | `report.head.collab-btn` | P0 | `#collabBtn`（`data-v="report"`） | 別名或重複描述 | `global.collab-btn` | 正式清冊列：`global.collab-btn` | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 部分核對 | :761 |
| 267 | `report.subtabs` | P0 | `.csub a[data-sub="data"]`、`.csub a[data-sub="feedback"]` | 已涵蓋但名稱不同 | `report.subtabs.data`、`report.subtabs.feedback` | 依正式名稱標記 | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :2746 |
| 268 | `report.data.panel` | P0 | `#rData` | 已標記 | `report.data.panel` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :3910 |
| 269 | `report.feedback.panel` | P0 | `#rFeedW`（內層 `#rFeed`） | 已標記 | `report.feedback.panel`、`report.feedback.panel.body` |  | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :3909 |
| 270 | `report.form.go-button` | P1 | `#formGo` | 已標記 | `report.form.go-button` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :3913 |
| 271 | `report.form.howto` | P2 | `.rform .steps.big`、`details.rhow` | 目前不納入標記 |  | N12：說明性內容，包含可展開收合的區塊；R0.1 原始清冊就建議不處理，目前也沒有必要的標記需求 | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :3916 |
| 272 | `report.form.review-steps` | P2 | `.rc-form article.bcard:nth-of-type(2)`（沒有 id） | 目前不納入標記 |  | N10：沒有 id，只能靠順序定位 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 部分核對 | :3911 |
| 273 | `report.queue.list` | P1 | `#qCard`（`#qC` 件數、`#qL` 清單） | 部分涵蓋 | `report.queue.list`、`report.queue.list.items` | 沒標的部分——文字、件數或說明：`#qC` | 這次找到 3／3 段（實際頁面，寬度 390／1280） | 已核對存在 | :3953 |
| 274 | `report.done.list` | P1 | `#doneL`、件數 `#doneC` | 部分涵蓋 | `report.done.list` | 沒標的部分——文字、件數或說明：`#doneC` | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :2723 |
| 275 | `report.done.card` | P2 | `#doneL li.replist[data-rid="<回報編號>"]`；連結 `.rgo [data-go]`、`.rgo [data-rep="f\|x\|z"]` | 目前不納入標記 |  | N2：清單卡片、清單裡的列或地圖標記 | 這次找到 3／3 段（實際頁面，寬度 390／1280）；屬性值沒有逐一核對 | 部分核對 | :4110 |
| 276 | `global.report-ref.link` | P0 | `a.replink[data-repgo="<回報編號>"]` | 別名或重複描述 |  | 正式清冊列：`global.link.data-repgo` | 這次找到 1／1 段（實際頁面，寬度 1280）；屬性值沒有逐一核對 | 初步找到識別 | :1351 |
| 277 | `report.legacy.github-form` | P2 | `#rf_form` 等 | 目前不納入標記 |  | N7：舊的 GitHub 回報流程，表單網址存在時不會走到 | 原始碼有，沒有觸發 | 初步找到識別 | :2697 |
| 278 | `report.feedback.idea-button` | P1 | `#ideaGo` | 已標記 | `report.feedback.idea-button` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :2753 |
| 279 | `report.feedback.bug-button` | P1 | `#rFeed a[href*="template=5-bug.yml"]`（沒有 id） | 已標記 | `report.feedback.bug-button` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :2747 |
| 280 | `report.feedback.idea-queue` | P2 | `#ideaQ` | 已標記 | `report.feedback.idea-queue` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :2763 |
| 281 | `report.feedback.ideas` | P2 | `#ideaL`、`#ideaC` | 部分涵蓋 | `report.feedback.ideas` | 沒標的部分——文字、件數或說明：`#ideaC` | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :2764 |
| 282 | `report.feedback.github-list` | P1 | `#fbL`、`#fbC` | 部分涵蓋 | `report.feedback.github-list` | 沒標的部分——文字、件數或說明：`#fbC` | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :2765 |
| 283 | `report.jmpack.card` | P0 | `#jmPack` | 已標記 | `report.jmpack.card` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :3938 |
| 284 | `report.jmpack.howto` | P2 | `#jmHow`（內含 `.jmscope`） | 部分涵蓋 | `report.jmpack.howto` | 沒標的部分——文字、件數或說明：`.jmscope` | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :3940 |
| 285 | `report.jmpack.folder-picker` | P1 | `#jmPick`（label）、`#jmDir`（`webkitdirectory`） | 已標記 | `report.jmpack.folder-picker`、`report.jmpack.folder-picker.input` |  | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 部分核對 | :3948 |
| 286 | `report.jmpack.download` | P1 | `#jmDl`；按鈕 `[data-jmpart="<n>"]`（更新打包）、`[data-jmfull="<n>"]`（全地圖） | 部分涵蓋 | `report.jmpack.download` | 沒標的部分——個別按鈕、選項或操作後才產生的項目：`[data-jmpart="<n>"]`、`[data-jmfull="<n>"]` | 部分找到 1／3 段（實際頁面，寬度 390／1280）；沒觸發：`[data-jmpart="<n>"]`、`[data-jmfull="<n>"]` | 部分核對 | :3948 |
| 287 | `report.jmpack.note` | P2 | `#jmDlNote` | 已標記 | `report.jmpack.note` |  | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :3949 |
| 288 | `report.jmpack.output` | P1 | `#jmOut`（內層 `#jmHead`、`#jmOpts`、`#jmRows`） | 部分涵蓋 | `report.jmpack.output` | 沒標的部分——其他內部零件：`#jmHead`、`#jmOpts`、`#jmRows` | 部分找到 1／4 段（實際頁面，寬度 390／1280）；沒觸發：`#jmHead`、`#jmOpts`、`#jmRows` | 部分核對 | :3950 |
| 289 | `report.jmpack.mode` | P1 | `[data-jmmode="new"]`、`[data-jmmode="full"]` | 目前不納入標記 |  | N4：選了資料夾或開始處理後才產生、會隨操作重建的元件 | 原始碼有，沒有觸發 | 初步找到識別 | :3017 |
| 290 | `report.jmpack.mode-switch` | P2 | `[data-jmsw="full"\|"new"]` | 目前不納入標記 |  | N4：選了資料夾或開始處理後才產生、會隨操作重建的元件 | 原始碼有，沒有觸發 | 初步找到識別 | :3020 |
| 291 | `report.jmpack.floor-box` | P1 | `#jmFloorIn`、`#jmFloorBtn`、`#jmFloorList [data-jmfl="<N>"]` | 目前不納入標記 |  | N4：選了資料夾或開始處理後才產生、會隨操作重建的元件 | 原始碼有，沒有觸發 | 初步找到識別 | :3837 |
| 292 | `report.jmpack.selected-button` | P1 | `#jmNamesBtn`（內 `#jmRegSum`）、`#jmNames` | 目前不納入標記 |  | N4：選了資料夾或開始處理後才產生、會隨操作重建的元件 | 原始碼有，沒有觸發 | 初步找到識別 | :3839 |
| 293 | `report.jmpack.help` | P2 | `#jmHelpBtn`、`#jmHelp` | 目前不納入標記 |  | N4：選了資料夾或開始處理後才產生、會隨操作重建的元件 | 原始碼有，沒有觸發 | 初步找到識別 | :3786 |
| 294 | `report.jmpack.region-square` | P2 | `#jmOpts [data-jmreg="<rx,rz>"]`（第 1 層）或 `"<f>:<rx,rz>"`（其他層） | 目前不納入標記 |  | N4：選了資料夾或開始處理後才產生、會隨操作重建的元件 | 原始碼有，沒有觸發 | 初步找到識別 | :3801 |
| 295 | `report.jmpack.region-all` | P2 | `#jmRegAll`、`#jmRegNone`、`#jmDgAll`、`#jmDgNone` | 目前不納入標記 |  | N4：選了資料夾或開始處理後才產生、會隨操作重建的元件 | 原始碼有，沒有觸發 | 初步找到識別 | :3795 |
| 296 | `report.jmpack.dungeon-tile` | P2 | `.jmdgt[data-jmdg="<資料夾名>"]`、縮圖 `[data-jmdgth="<同上>"]` | 目前不納入標記 |  | N4：選了資料夾或開始處理後才產生、會隨操作重建的元件 | 原始碼有，沒有觸發 | 初步找到識別 | :3807 |
| 297 | `report.jmpack.newfloor` | P2 | `#jmNfOn` | 目前不納入標記 |  | N4：選了資料夾或開始處理後才產生、會隨操作重建的元件 | 原始碼有，沒有觸發 | 初步找到識別 | :3840 |
| 298 | `report.jmpack.folders` | P2 | `#jmRows details.jmfold` | 目前不納入標記 |  | N4：選了資料夾或開始處理後才產生、會隨操作重建的元件 | 原始碼有，沒有觸發 | 初步找到識別 | :3377 |
| 299 | `report.jmpack.preview` | P1 | `#jmPop`（`#jmPopT`、`#jmPopB`、`#jmPopX`） | 目前不納入標記 |  | N4：選了資料夾或開始處理後才產生、會隨操作重建的元件 | 原始碼有，沒有觸發 | 初步找到識別 | :3662 |
| 300 | `report.jmpack.zoom` | P2 | 觸發 `[data-jmzoom]`；視窗 `.jmzoom`（`.jmzx` ✕） | 目前不納入標記 |  | N4：選了資料夾或開始處理後才產生、會隨操作重建的元件 | 原始碼有，沒有觸發 | 初步找到識別 | :3714 |
| 301 | `about.view` | P0 | `#view-about`（內層 `#aWrap`） | 已標記 | `about.view`、`about.view.wrap` |  | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :934 |
| 302 | `about.menu` | P0 | `#aboutBtn`、`#aboutMenu`、`#aboutInfo`、`#logBtn`、`#tourBtn` | 別名或重複描述 | `global.about.button`、`global.about.menu` | 正式清冊列：`global.about.button`、`global.about.menu` | 這次找到 5／5 段（實際頁面，寬度 390／1280） | 已核對存在 | :761 |
| 303 | `about.site` | P2 | `#aboutSite`；內含 `<a href="#report">協作區</a>` | 目前不納入標記 |  | N5：第四批候選；站長 2026-12-26 選 E，不做 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 部分核對 | :2075 |
| 304 | `about.legal` | P1 | `#legal` | 目前不納入標記 |  | N5：第四批候選；站長 2026-12-26 選 E，不做 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | 已核對存在 | :2082 |
| 305 | `about.sources` | P2 | `#aboutSrc`（`ul.srcl` 9 列，來自 `ABOUT_SRC`） | 目前不納入標記 |  | N5：第四批候選；站長 2026-12-26 選 E，不做 | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 部分核對 | :2094 |
| 306 | `changelog.view` | P0 | `#view-changelog`（內層 `#clWrap`） | 已標記 | `changelog.view`、`changelog.view.wrap` |  | 這次找到 2／2 段（實際頁面，寬度 390／1280） | 已核對存在 | :935 |
| 307 | `changelog.mode` | P1 | `.clmode [data-clm="sum"]`、`.clmode [data-clm="full"]`；另有卡片內 `.clwait [data-clm="full"]`（沒有 aria-pressed） | 目前不納入標記 |  | N5：第四批候選；站長 2026-12-26 選 E，不做 | 這次找到 3／3 段（實際頁面，寬度 390／1280） | 部分核對 | :2068 |
| 308 | `changelog.card` | P2 | `#clCard`；每天 `article.bcard.clday`；較早的 `details.clold` | 目前不納入標記 |  | N5：第四批候選；站長 2026-12-26 選 E，不做 | 這次找到 3／3 段（實際頁面，寬度 390／1280） | 已核對存在 | :2066 |

## A2. R0.2 新增（35 列）

| # | 舊 key | 優先度 | 選擇器（節錄） | 處理結果 | 正式 key | 說明 | 這次核對 | 舊證據等級 | 目前行號 |
|---|---|---|---|---|---|---|---|---|---|
| 309 | `global.jmfix-btn` |  | `#jmfixBtn` | 已標記 | `global.jmfix-btn` | 2026-12-04 頁首按鈕 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | —（v3 沒有評等） | :761 |
| 310 | `jmfix.view` |  | `section#view-jmfix` | 已標記 | `jmfix.view` | 2026-12-04 獨立頁面 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | —（v3 沒有評等） | :933 |
| 311 | `jmfix.wrap` |  | `#jfWrap` | 已涵蓋但名稱不同 | `jmfix.view.wrap` | 修復分流地圖內容外框。正式名稱 `jmfix.view.wrap`（第三批核准附錄 B 的名稱） | 這次找到 1／1 段（實際頁面，寬度 390／1280） | —（v3 沒有評等） | :933 |
| 312 | `jmfix.root` |  | `#jmFix` | 已標記 | `jmfix.root` | 整頁的包裝 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | —（v3 沒有評等） | :4053 |
| 313 | `jmfix.layout.steps` |  | `#jfLeft` | 已涵蓋但名稱不同 | `jmfix.left-note` | **更正**：第 6 步「仍有未處理項目」的提示（原寫「左欄（步驟卡片）」）；這個舊 key 停用，真正的步驟外框是 `.jmhow.jfsteps` | 這次找到 1／1 段（實際頁面，寬度 390／1280） | —（v3 沒有評等） | :3995 |
| 314 | `jmfix.layout.side` |  | `#jfSide` | 已標記 | `jmfix.layout.side` | 右欄（開始前先了解） | 這次找到 1／1 段（實際頁面，寬度 390／1280） | —（v3 沒有評等） | :4054 |
| 315 | `jmfix.step.card` |  | `[data-jfs]` | 目前不納入標記 |  | 6 張步驟卡片（可重複）。N5：第四批候選；站長 2026-12-26 選 E，不做 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`[data-jfs]` | —（v3 沒有評等） |  |
| 316 | `jmfix.batch.card` |  | `.jfbatch[data-jfjob]` | 目前不納入標記 |  | 已核對批次（可重複）。N4：選了資料夾或開始處理後才產生、會隨操作重建的元件 | 原始碼有，沒有觸發 | —（v3 沒有評等） | :4035 |
| 317 | `jmfix.batch.self-check` |  | `[data-jfself]` | 目前不納入標記 |  | **更正**：第 1、3 步的自我確認按鈕「遊戲已關閉」「我已完成備份」（原寫「自己勾選的驗收項目」；舊 key 的 `batch` 也不貼切）。N5：第四批候選；站長 2026-12-26 選 E，不做 | 這次找到 1／1 段（實際頁面，寬度 390／1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`[data-jfself]` | —（v3 沒有評等） |  |
| 318 | `jmfix.restore` |  | `#jfRestore` | 已標記 | `jmfix.restore` | 「開始前先了解」第 4 題 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | —（v3 沒有評等） | :4071 |
| 319 | `jmfix.reset` |  | `#jfReset` | 已標記 | `jmfix.reset` | **更正**：「本頁步驟已重設，請重新選取 mp…」的提示（原寫「重新開始」） | 這次找到 1／1 段（實際頁面，寬度 390／1280） | —（v3 沒有評等） | :4083 |
| 320 | `jmfix.kept` |  | `#jfKept` | 已標記 | `jmfix.kept` | **更正**：已放好、經網站核對的批次和驗收清單（原寫「待放入的批次」） | 這次找到 1／1 段（實際頁面，寬度 390／1280） | —（v3 沒有評等） | :3995 |
| 321 | `jmfix.style.font-up` |  | `style#jfFontUp` | 目前不納入標記 |  | 本頁字級 +2px 的樣式（不是可見元件，列出是為了避免被當成無用 id 刪掉）。N8：看不到的樣式元素，列在清冊只是避免被當成沒用的 id 刪掉 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | —（v3 沒有評等） | :4101 |
| 322 | `jmfix.tool.dir` |  | `#jmFixDir` | 已標記 | `jmfix.tool.dir` | 選資料夾 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | —（v3 沒有評等） | :3974 |
| 323 | `jmfix.tool.state` |  | `#jmFixState` | 已標記 | `jmfix.tool.state` | 處理狀態文字 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | —（v3 沒有評等） | :4082 |
| 324 | `jmfix.tool.out` |  | `#jmFixOut` | 已標記 | `jmfix.tool.out` | 結果區（依狀態搬到第 2／4／5 步） | 這次找到 1／1 段（實際頁面，寬度 390／1280） | —（v3 沒有評等） | :3987 |
| 325 | `jmfix.tool.note` |  | `#jmFixNote` | 已標記 | `jmfix.tool.note` | 說明文字 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | —（v3 沒有評等） | :3987 |
| 326 | `jmfix.tool.list` |  | `#jmFixList` | 已標記 | `jmfix.tool.list` | 檔案清單 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | —（v3 沒有評等） | :3995 |
| 327 | `jmfix.tool.download` |  | `#jmFixDl`（按鈕 `[data-jmfix]`、`[data-jmaudit]`） | 部分涵蓋 | `jmfix.tool.download` | 下載修復檔、來源追蹤。沒標的部分——個別按鈕、選項或操作後才產生的項目：`[data-jmfix]`、`[data-jmaudit]` | 部分找到 1／3 段（實際頁面，寬度 390／1280）；沒觸發：`[data-jmfix]`、`[data-jmaudit]` | —（v3 沒有評等） | :3984 |
| 328 | `jmfix.tool.download-msg` |  | `#jmFixDlMsg` | 目前不納入標記 |  | 下載訊息。N4：選了資料夾或開始處理後才產生、會隨操作重建的元件 | 原始碼有，沒有觸發 | —（v3 沒有評等） | :3592 |
| 329 | `jmfix.tool.cell-check` |  | `#jmFixOut [data-jmc]` | 目前不納入標記 |  | 逐格核對按鈕（可重複）。N4：選了資料夾或開始處理後才產生、會隨操作重建的元件 | 原始碼有，沒有觸發 | —（v3 沒有評等） | :3341 |
| 330 | `jmfix.tool.ref-retry` |  | `#jmFixOut [data-jmrefretry]` | 目前不納入標記 |  | 參考地圖重試。N4：選了資料夾或開始處理後才產生、會隨操作重建的元件 | 原始碼有，沒有觸發 | —（v3 沒有評等） | :3341 |
| 331 | `report.jmpack.names` |  | `[data-jmnames]` | 目前不納入標記 |  | 已選區塊的名稱項目（可重複）。N4：選了資料夾或開始處理後才產生、會隨操作重建的元件 | 原始碼有，沒有觸發 | —（v3 沒有評等） | :3404 |
| 332 | `global.link.data-cp` |  | `[data-cp]` | 非獨立 DOM 元件 |  | 路徑複製按鈕（截圖、打包、修復第 2 步）。共用的連結或操作屬性，散在很多按鈕上，不是單一元件 | 這次找到 1／1 段（實際頁面，寬度 390／1280） | —（v3 沒有評等） | :3901 |
| 333 | `panel.item.source-craft` |  | `[data-d6="craft"]` | 已由既有識別契約處理 |  | 保留 `data-d6`，不另加 `data-ui`（D3） | 這次找到 1／1 段（實際頁面，寬度 1280） | —（v3 沒有評等） | :1863 |
| 334 | `panel.item.source-sell` |  | `[data-d6="sell"]` | 已由既有識別契約處理 |  | 保留 `data-d6`，不另加 `data-ui`（D3） | 這次找到 1／1 段（實際頁面，寬度 1280） | —（v3 沒有評等） | :1864 |
| 335 | `panel.item.source-row` |  | `[data-ri]` | 目前不納入標記 |  | 來源列（可重複）。N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 1280）；**寫法通用，只確認有這種元素，沒有證明就是這一列描述的那一個**：`[data-ri]` | —（v3 沒有評等） |  |
| 336 | `panel.recipe.floor-select` |  | `select.rcfl[data-rcfl]` | 目前不納入標記 |  | 配方視窗「製作樓層」下拉。N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（實際頁面，寬度 1280） | —（v3 沒有評等） | :2113 |
| 337 | `panel.recipe.where` |  | `[data-d6="where"]` | 已由既有識別契約處理 |  | 保留 `data-d6`，不另加 `data-ui`（D3） | 這次找到 1／1 段（實際頁面，寬度 1280） | —（v3 沒有評等） | :2113 |
| 338 | `panel.recipe.src-same-floor` |  | `[data-d6="samefl"]` | 已由既有識別契約處理 |  | 保留 `data-d6`，不另加 `data-ui`（D3） | 原始碼有；目前的資料沒有任何一筆會顯示這一段 | —（v3 沒有評等） | :1868 |
| 339 | `panel.recipe.src-also-buy` |  | `[data-d6="alsobuy"]` | 已由既有識別契約處理 |  | 保留 `data-d6`，不另加 `data-ui`（D3） | 原始碼有；目前的資料沒有任何一筆會顯示這一段 | —（v3 沒有評等） | :1869 |
| 340 | `panel.recipe.src-other-buy` |  | `[data-d6="othbuy"]` | 已由既有識別契約處理 |  | 保留 `data-d6`，不另加 `data-ui`（D3） | 這次找到 1／1 段（只有面板內容樣板，沒有實際打開） | —（v3 沒有評等） | :1870 |
| 341 | `panel.recipe.src-also-craft` |  | `[data-d6="alsocraft"]` | 已由既有識別契約處理 |  | 保留 `data-d6`，不另加 `data-ui`（D3） | 原始碼有；目前的資料沒有任何一筆會顯示這一段 | —（v3 沒有評等） | :1871 |
| 342 | `panel.npc.candidates` |  | `[data-d6="npccand"]` | 已由既有識別契約處理 |  | 保留 `data-d6`，不另加 `data-ui`（D3） | 這次找到 1／1 段（實際頁面，寬度 1280） | —（v3 沒有評等） | :2122 |
| 343 | `panel.item.obtain-floor-map` |  | `[data-imap][data-imapf]` | 目前不納入標記 |  | 每一層的取得地點按鈕（可重複）。N3：右側資料或彈出視窗裡的內容區塊 | 這次找到 1／1 段（只有面板內容樣板，沒有實際打開） | —（v3 沒有評等） | :1292 |

## 5. 清冊沒有單獨列出的 id

比對原始碼後，有這些 id 沒有自己的一列。沒有新增列，記在這裡：

- 舊的 GitHub 回報流程：`#rf_*` 各欄、`#pendC`、`#pendL`（屬於 `report.legacy.github-form` 那一列）。
- `#jmClip`：打包工具小地圖的 SVG 裁切路徑，不是可操作的元件。
