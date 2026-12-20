# W2-A 附錄 A：UI 元件清冊 R0.2 對照表（v3）

- 版本：v3（2026-12-18，依 GPT 複審 M03 修訂；v1、v2 保留）
- 基準：main `cf14906877bc7b3287ea1566c77317b4eb463fef`，`src/index.html` 4,652 行
- 對照來源：UI-INV R0.1 A 元件清冊 v2（SHA-256 `476234b6a1a7f6b8f2ec805c47a5b8181bd9273b4688183bb4d3ee2c34162cd9`）
- 產生方式：`tools/r02inv_v3.py`（輸出 `r02inv_v3.md`、統計 `r02inv_v3_stats.json`）
  - 把每一列 R0.1 選擇器欄裡的每一段 `` `…` `` 分成 4 種，**全部留在分母裡**：
    - 符合：靜態 HTML 或執行時找得到；
    - 未對到：是合法的 CSS，但兩種方式都找不到；
    - 略過：含佔位（`<…>`、`…`）、函式呼叫或行號，不能直接拿來找；
    - 無法解析：不是合法的 CSS。
  - 執行時：`tools/rt_probe_v3.js` 記錄每個選擇器在哪個寬度、哪個分頁、對到幾個（`runtime_v3.json`）。
  - 要觸發才出現的元素：`tools/popup_parts_v3.js`（`dyn_parts_v3.json`）。開兩層彈出視窗後核對 R0.1 `popup.window` 列的 6 段；觸發新版提示後核對 `global.update-bar` 列的 3 段。
  - 代入實例的 4 列：讀 `rt_manual_v3.json` 實際判斷，而且只標「部分核對」。

## 證據等級（v3）

| 等級 | 條件 | 列數 |
|---|---|---|
| 已核對存在 | 這一列**每一段**都是「符合」（沒有略過、無法解析、未對到）；或 15 個 view 這種實例可以全部列舉的情況 | 132 |
| 部分核對 | 至少一段符合，但還有略過、無法解析或未對到的段，或只代入一個實例核對 | 52 |
| 初步找到識別 | 沒有任何一段完整符合，只找到其中一個 id 或屬性 | 110 |
| 程式行為存在 | 函式或規則，只確認函式名稱還在 | 12 |
| 刪除 | 已經不在 | 1 |
| 改寫 | 一部分還在、一部分刪掉 | 1 |

- 308 列全部分完，沒有「待人工確認」。
- 所有段數合計：符合 303、未對到 118、略過 120、無法解析 24。每一列的段數都寫在「證據」欄。
- **v2 → v3 的差別**：v2 先把略過和無法解析的段從分母拿掉，才判斷「全部符合」。所以像 `quests.filter.town`（容器符合，動態的篩選項目是佔位）這類的列被寫成「已核對存在 1／1」。v3 把它們歸為「部分核對」。
  - 統計從 v2 的「已核對存在 151、初步找到識別 143」改成上表。
  - 「已核對存在」→「部分核對」：19 列（原本是靠拿掉分母才變成全部符合）。
  - 「初步找到識別」→「部分核對」：33 列（v2 只要不是全部符合就歸到「初步找到識別」，v3 多分出「部分核對」這一級）。
  - 其他 256 列等級不變。`popup.window`、`global.update-bar` 這 2 列 v2 是靠「第一批逐一核對」寫成已核對；v3 改用觸發後的實際核對（`dyn_parts_v3.json`），結果仍然是全部段符合。
- R0.1 文件裡的行號全部不能再用。

## 第一批：R0.1 原始描述和實際標記分開核對（v3）

- A1 的「證據等級」欄評的是 **R0.1 原始描述**。例如 `global.nav.tabs` 的描述包含裡面每個 `a[data-v]`，所以是「部分核對」。
- 最後一欄「第一批實際標記的元素和核對」評的是**第一批真正要加 `data-ui` 的元素**：
  - 45 個 `always`：在靜態 HTML 裡剛好 1 個；
  - 4 個動態元件：觸發前後的數量見規格 v3 §5.4 的實測（`rt_v3_tests_output.txt` 的 P1、P2 兩案）。
- 兩者不會互相代替。第一批只保證最後一欄。

## 正式 key 和別名（v2 新增，GPT N02）

- R0.1 有 15 列是不同的人替同一個元素取了不同的 key（R0.1 A §0 已註明）。v2 在「正式 key」欄寫明以哪個為準；空白＝本列 key 就是正式 key。
- 第一批只用正式 key。別名不出現在 `tests/ui_keys.json`，也不出現在網站裡。

## 第一批縮小標記範圍的列（v2 新增，GPT N04）

R0.1 一列可能描述好幾個元素；第一批只在其中一個元素加 `data-ui`，見 A1 最後一欄。這 4 列的其餘元素**不在**第一批，之後要加的話另外列新 key：

| key | R0.1 描述 | 第一批實際標記 | 沒有標記的部分 |
|---|---|---|---|
| `global.nav.tabs` | `nav.tabs a[data-v]` | `nav.tabs` 這個容器 | 裡面每個 `a[data-v]` |
| `global.codextabs` | `#codexTabs a[data-v]` | `#codexTabs` 這個容器 | 裡面每個 `a[data-v]`（桌面複本 `.vtabs` 由 `syncVTabs` 複製 `a`，所以也不會帶到 `data-ui`） |
| `map.base.image` | `#mapImg`、`#mapLo` | `#mapImg` | `#mapLo`（512px 預覽圖） |
| `popup.window` | `.gvback>.gvbox`（含 `.gvhead`、`.gvprev`…） | `.gvbox` 本身 | 裡面的標題列、按鈕 |

## P0 沒有進第一批的原因（v2 補齊，GPT N03）

R0.1 標 P0、但這一列本身沒有進第一批的共 29 列，全部列出：

| R0.1 P0 key | 證據等級 | 原因 |
|---|---|---|
| `global.route.hash` | 程式行為存在 | 網址規則，不是 DOM 元素 |
| `global.route.show` | 程式行為存在 | 函式 |
| `global.route.go` | 程式行為存在 | 函式 |
| `global.route.floor-switch` | 程式行為存在 | 函式 |
| `report.route` | 程式行為存在 | 網址規則 |
| `global.route.views` | 已核對存在 | 「15 個 view 容器」這一整組；每個容器已經用 `<view>.view` 各自標記 |
| `global.link.data-go` | 初步找到識別 | 資料連結屬性，W1／W2-B 範圍 |
| `global.link.data-goview` | 初步找到識別 | 同上 |
| `global.link.data-repgo` | 初步找到識別 | 動態連結，散在各面板，沒有固定元素 |
| `global.selection.data-key` | 初步找到識別 | 資料身份屬性，W1／W2-B 範圍 |
| `global.list.bindgo` | 部分核對 | 別名（正式 key 是 `global.link.data-go`、`data-goview`），同上 |
| `global.report-ref.link` | 初步找到識別 | 別名（正式 key 是 `global.link.data-repgo`），同上 |
| `panel.back` | 刪除 | #pBack 已刪 |
| `panel.inline` | 部分核對 | 只是 `body` 上的 class，沒有自己的元素 |
| `panel.inline.mode` | 部分核對 | 同上（R0.1 重複列） |
| `panel.shared.router` | 部分核對 | 「右側或彈出視窗的內容容器」這條規則；兩個容器已經是 `panel.body`、`popup.window` |
| `panel.monster.drops` | 初步找到識別 | 面板內動態區塊，要先人工確認結構，留到之後的批次 |
| `panel.equip.how` | 初步找到識別 | 同上；而且 D6 之後這一區已經改成 `data-d6="craft"／"sell"` |
| `panel.prop.how` | 初步找到識別 | 同上 |
| `panel.item.crafts` | 初步找到識別 | 面板內動態區塊，留到之後的批次 |
| `panel.npc.crafts` | 初步找到識別 | 同上 |
| `global.codex-nav.vtabs` | 初步找到識別 | 別名（正式 key `global.codextabs.vtabs`）；每次重建、是複製出來的，加了會違反「不能複製 `data-ui`」 |
| `global.codex-nav.subtabs` | 部分核對 | 別名；正式 key `global.codextabs` 已在第一批 |
| `floatmap.route-window` | 已核對存在 | 別名；正式 key `floatmap.window` 已在第一批 |
| `report.head.collab-btn` | 部分核對 | 別名；正式 key `global.collab-btn` 已在第一批 |
| `about.menu` | 已核對存在 | 別名；正式 key `global.about.button`、`global.about.menu` 已在第一批 |
| `report.subtabs` | 已核對存在 | 沒有測試直接依賴，留到第二批 |
| `report.data.panel` | 已核對存在 | 同上 |
| `report.feedback.panel` | 已核對存在 | 同上 |

清單由 `tools/r02inv_v3.py` 的輸出篩選（優先度 P0、第一批 key 空白）產生，不是手寫。

## A1. R0.1 各列的現況（308 列）

欄位：R0.1 key｜R0.1 優先度｜正式 key（別名時才填）｜R0.1 選擇器（節錄）｜證據等級（R0.1 原始描述）｜證據（段數）｜第一批 key（「同左」＝不改名）｜第一批實際標記的元素和核對

| R0.1 key | 優先度 | 正式 key（R0.1 §0 別名） | R0.1 選擇器（節錄） | 證據等級（R0.1 原始描述） | 證據 | 第一批 key | 第一批實際標記的元素和核對 |
|---|---|---|---|---|---|---|---|
| `global.header` | P0 |  | `header#top.top` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `header#top`：靜態 1 個 |
| `global.header.brand` | P2 |  | `#top .brand` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `global.floor.trigger` | P0 |  | `#flTrig`（文字 `#flNo`、`#flNm`） | 已核對存在 | 符合 3／共 3 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#flTrig`：靜態 1 個 |
| `global.floor.popup` | P1 |  | `#flPop` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#flPop`：靜態 1 個 |
| `global.floor.jump-form` | P1 |  | `#flForm`、`#flJump`、`#flMsg` | 已核對存在 | 符合 3／共 3 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `global.floor.cell` | P1 |  | `#flGrid .flcell[data-f="<N>"]`（class `open/soon/lock/cur`） | 初步找到識別 | 符合 0／共 2 段；未對到 0；略過 1（佔位、函式）；無法解析 1；只找到 `#flGrid`（:748） |  |  |
| `global.floor.legend` | P2 |  | `.fllegend` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `global.nav.tabs` | P0 |  | `nav.tabs a[data-v]`（`data-v` 值：map、codex、quests、recipes、dungeons、clas | 部分核對 | 符合 1／共 2 段；未對到 1；略過 0（佔位、函式）；無法解析 0 | 同左 | `nav.tabs`：靜態 1 個 |
| `global.nav.count` | P2 |  | `#nQuest`、`#nRec` | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `global.codextabs` | P0 |  | `#codexTabs a[data-v]`（monsters、equip、props、items、npcs） | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#codexTabs`：靜態 1 個 |
| `global.codextabs.count` | P1 |  | `#nMon`、`#nEquip`、`#nProp`、`#nItem`、`#nNpc` | 已核對存在 | 符合 5／共 5 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `global.codextabs.vtabs` | P1 |  | `.filters>.vtabs a[data-v]` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `global.search` | P0 |  | `#q` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#q`：靜態 1 個 |
| `global.collab-btn` | P0 |  | `#collabBtn[data-v="report"]` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#collabBtn`：靜態 1 個 |
| `global.about.button` | P0 |  | `#aboutBtn` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#aboutBtn`：靜態 1 個 |
| `global.about.menu` | P1 |  | `#aboutMenu`（項目 `#aboutInfo`、`#logBtn`、`#tourBtn`，文字包 `.amq`） | 已核對存在 | 符合 5／共 5 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#aboutMenu`：靜態 1 個 |
| `global.theme` | P2 |  | `:root[data-theme]`（只有 CSS） | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `data-theme`（:20） |  |  |
| `global.update-bar` | P1 |  | `#updBar`（`.ub-go`、`.ub-x`） | 已核對存在 | 符合 3／共 3 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#updBar`：動態（transient:update），觸發前後的數量見 rt_v3_tests_output（P2） |
| `global.pause-bar` | P2 |  | `#floorInfo .pausebar#pauseBar` | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#floorInfo`（:768） |  |  |
| `global.floorinfo` | P1 |  | `#floorInfo`（`span`、`.soon`、`#legalBtn`） | 已核對存在 | 符合 4／共 4 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#floorInfo`：靜態 1 個 |
| `global.floorinfo.legal` | P1 |  | `#legalBtn` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `global.tour` | P1 |  | `#tour .tour-hole`、`#tour .tour-card button[data-a]`（n／p／x）；另插 `style# | 初步找到識別 | 符合 0／共 3 段；未對到 3；略過 0（佔位、函式）；無法解析 0；只找到 `#tour`（:4646） |  |  |
| `global.route.hash` | P0 |  | `#f{樓層}-{view}`；第 1 層正規形式**沒有前綴**（`#equip`），`#f1-equip` 也接受 | 程式行為存在 | `show()`（:4504）解析 `location.hash`；只確認函式存在 |  |  |
| `global.route.views` | P0 |  | `section.view#view-<view>`（14 個） | 已核對存在 | `section.view[id^=view-]` 靜態 15 個（15 個 view 全部列舉；R0.1 寫 14 個，多了 jmfix） |  |  |
| `global.route.show` | P0 |  | `show()` | 程式行為存在 | 找到函式 `show` |  |  |
| `global.route.go` | P0 |  | `go(v,f)` | 程式行為存在 | 找到函式 `go` |  |  |
| `global.route.goview` | P1 |  | `goView(v,t,i)` | 程式行為存在 | 找到函式 `goView` |  |  |
| `global.route.floor-switch` | P0 |  | `setFloor(f)`（樓層選擇 `pickFloor` → `go(view,f)` → `show()` → `setFloor`） | 程式行為存在 | 找到函式 `setFloor`、`go`、`show` |  |  |
| `global.link.data-go` | P0 |  | `[data-go="<type>\\|<id>"]`；type＝m 怪物、e 裝備（官網 oid 或 x…）、p 道具（oid 或 g…） | 初步找到識別 | 符合 0／共 3 段；未對到 0；略過 3（佔位、函式）；無法解析 0；只找到 `data-go`（:1271） |  |  |
| `global.link.data-goview` | P0 |  | `[data-goview="<view>\\|<type>\\|<id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-goview`（:1274） |  |  |
| `global.link.data-repgo` | P0 |  | `[data-repgo="R000N"]` | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `data-repgo`（:1335） |  |  |
| `global.link.data-rep` | P1 |  | `[data-rep="<樓層>\\|<x>\\|<z>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-rep`（:1278） |  |  |
| `global.link.data-route` | P1 |  | `[data-route="<任務 id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-route`（:175） |  |  |
| `global.link.data-imap` | P1 |  | `[data-imap="<ITEMS key>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-imap`（:175） |  |  |
| `global.link.data-spot` | P1 |  | `[data-spot="<地點 id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-spot`（:1295） |  |  |
| `global.link.data-town` | P1 |  | `[data-town="<城鎮 id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-town`（:1296） |  |  |
| `global.link.data-eqcls` | P1 |  | `[data-eqcls="<職業 id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-eqcls`（:1288） |  |  |
| `global.link.data-imgzoom` | P1 |  | `a[data-imgzoom][href]` | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `data-imgzoom`（:2117） |  |  |
| `global.link.data-dgmap@f1` | P1 |  | `[data-dgmap="<地下城 id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-dgmap`（:1411） |  |  |
| `global.link.data-under@f1` | P1 |  | `[data-under][data-ux][data-uz]` | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `data-under`（:4130） |  |  |
| `global.selection.data-key` | P0 |  | `[data-key="<type>\\|<id>"]`（卡片同時有 `data-go`） | 初步找到識別 | 符合 0／共 2 段；未對到 1；略過 1（佔位、函式）；無法解析 0；只找到 `data-key`（:1303） |  |  |
| `panel.back` | P0 |  | `#pBack` | 刪除 | #pBack 在 2026-12-10 刪除（W3 待辦 3） |  |  |
| `global.route.cross-floor` | P1 |  | 換樓層只有 3 條路：① 樓層選擇 `.flcell`／`#flForm` → `pickFloor` → `go(view,f)`（保留目 | 部分核對 | 符合 2／共 9 段；未對到 3；略過 4（佔位、函式）；無法解析 0 |  |  |
| `global.route.back-controls` | P1 |  | `#pBack`（面板堆疊）、`.gvprev`（彈出視窗 `hist`）、`#cwBack`（職業裝備視窗回清單）、`#dgBack`（地 | 改寫 | #pBack 已刪；.gvprev、#cwBack、#dgBack 仍在 |  |  |
| `panel.root` | P0 |  | `#panel` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `aside#panel`：靜態 1 個 |
| `panel.crumb` | P1 |  | `#pCrumb` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#pCrumb`：靜態 1 個 |
| `panel.close` | P0 |  | `#pClose` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#pClose`：靜態 1 個 |
| `panel.body` | P0 |  | `#pBody` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#pBody`：靜態 1 個 |
| `panel.inline` | P0 |  | `body.cls-inline`、`body.cls-one`；CSS 變數 `--clsw/--clsl/--clst` | 部分核對 | 符合 1／共 3 段；未對到 1；略過 1（佔位、函式）；無法解析 0 |  |  |
| `popup.layer` | P0 |  | `#gvLayer` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#gvLayer`：靜態 1 個 |
| `popup.window` | P0 |  | `.gvback>.gvbox`（`.gvhead`、`.gvprev`、`.gvtitle`、`.gvx`、`.gvbody`） | 已核對存在 | 符合 6／共 6 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#gvLayer .gvbox`：動態（transient:popup），觸發前後的數量見 rt_v3_tests_output（P2） |
| `popup.menu-rule` | P1 |  | `gvMenu([t,i])` | 程式行為存在 | 找到函式 `gvMenu` |  |  |
| `floatmap.window` | P0 |  | `#rwin`（`#rwHead`、`#rwTitle`、`#rwIn`、`#rwOut`、`#rwFit`、`#rwX`、`#rwBody | 已核對存在 | 符合 9／共 9 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#rwin`：靜態 1 個 |
| `floatmap.gomap` | P1 |  | `goMapThen(f,fn)` | 程式行為存在 | 找到函式 `goMapThen` |  |  |
| `cwin.window` | P1 |  | `#cwin`（`#cwHead`、`#cwTitle`、`#cwX`、`#cwBody`；卡片 `[data-cwe]`、部位膠囊 `[d | 部分核對 | 符合 5／共 8 段；未對到 3；略過 0（佔位、函式）；無法解析 0 | 同左 | `#cwin`：靜態 1 個 |
| `imgzoom.viewer` | P1 |  | `.imgzoom`（`.imx`、`.imnav.imp/.imn`、`img`） | 部分核對 | 符合 1／共 4 段；未對到 2；略過 0（佔位、函式）；無法解析 1 | 同左 | `body>.imgzoom`：動態（transient:imgzoom），觸發前後的數量見 rt_v3_tests_output（P2） |
| `global.esc-order` | P1 |  | 見下表 | 程式行為存在 | `e.key==="Escape"` 的監聽共 9 處；順序沒有逐一重新核對 |  |  |
| `global.list.filters` | P1 |  | `#view-<v>>.filters` | 部分核對 | 只代入一個實例 `#view-monsters>.filters` 核對：執行時符合；其他實例沒有逐一核對（符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0） |  |  |
| `global.list.filters.chips` | P1 |  | `.chips#<id>>.chip[data-v][aria-pressed]`；預設值 `data-def`（只有 `#fEqFl`、` | 部分核對 | 符合 2／共 6 段；未對到 3；略過 1（佔位、函式）；無法解析 0 |  |  |
| `global.list.topf` | P1 |  | `.results>.topf`（裝 `TOPF` 列的 `.fgroup`） | 部分核對 | 符合 2／共 3 段；未對到 0；略過 1（佔位、函式）；無法解析 0 |  |  |
| `global.list.rsel` | P1 |  | `.rhead>.rsel`（含 `<select>` 或 `.torsel` 的 `.fgroup`） | 部分核對 | 符合 3／共 4 段；未對到 0；略過 1（佔位、函式）；無法解析 0 |  |  |
| `global.list.actf` | P1 |  | `.rhead>.actf`（`.af[data-i]`、`.afm[data-p]`、`.afgl`、`.afx`） | 部分核對 | 符合 1／共 5 段；未對到 4；略過 0（佔位、函式）；無法解析 0 |  |  |
| `global.list.fbar` | P1 |  | `.filters>.fbar .fbtn[data-t="fopen"]`、`[data-t="nopen"]`；狀態 class `.f | 部分核對 | 符合 2／共 4 段；未對到 2；略過 0（佔位、函式）；無法解析 0 |  |  |
| `global.list.grid` | P1 |  | `.browse .grid`（`#lMon`、`#lItem`、`#lNpc`、`#lEq`、`#lPr`、`#lRc`、`#lDg`、` | 已核對存在 | 符合 11／共 11 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `global.list.card` | P2 |  | `#l<X> .card[data-key="<type>\\|<id>"][data-go="<type>\\|<id>"]`（任務 `. | 部分核對 | 符合 1／共 2 段；未對到 0；略過 1（佔位、函式）；無法解析 0 |  |  |
| `global.codex-nav.subtabs` | P0 | `global.codextabs` | `#codexTabs`；項目 `#codexTabs a[data-v="<view>"]` | 部分核對 | 符合 1／共 2 段；未對到 0；略過 1（佔位、函式）；無法解析 0 |  |  |
| `global.codex-nav.vtabs` | P0 | `global.codextabs.vtabs` | `#view-<v> .filters>.vtabs a[data-v="<view>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-v`（:197） |  |  |
| `global.codex-nav.count` | P2 | `global.codextabs.count` | `#nMon` `#nEquip` `#nProp` `#nItem` `#nNpc` | 已核對存在 | 符合 5／共 5 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `global.browse.fbar` | P1 | `global.list.fbar` | `#view-<v> .filters>.fbar .fbtn[data-t="fopen"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-t`（:20） |  |  |
| `global.browse.topf` | P1 | `global.list.topf` | `#view-<v> .results>.topf` | 部分核對 | 只代入一個實例 `#view-equip .results>.topf` 核對：執行時符合；其他實例沒有逐一核對（符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0） |  |  |
| `global.browse.rsel` | P1 | `global.list.rsel` | `#view-<v> .rhead>.rsel` | 部分核對 | 只代入一個實例 `#view-equip .rhead>.rsel` 核對：執行時符合；其他實例沒有逐一核對（符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0） |  |  |
| `global.browse.active-filters` | P1 | `global.list.actf` | `#view-<v> .actf .af[data-i="<序號>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-i`（:175） |  |  |
| `global.search.codex-behavior` | P1 | `global.search` | `#q` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `global.chips.factory` | P1 | `global.list.filters.chips` | `#<容器 id> .chip[data-v="<值>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-v`（:197） |  |  |
| `global.list.bindgo` | P0 | `global.link.data-go`、`global.link.data-goview` | `[data-go]`、`[data-goview]` | 部分核對 | 符合 1／共 2 段；未對到 1；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.shared.router` | P0 |  | `#pBody`（右側）、`#gvLayer .gvback:last-child .gvbody`（彈出） | 部分核對 | 符合 1／共 2 段；未對到 1；略過 0（佔位、函式）；無法解析 0 |  |  |
| `monsters.view.container` | P0 |  | `#view-monsters` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | `monsters.view` | `section#view-monsters`：靜態 1 個 |
| `monsters.list.header` | P2 |  | `#view-monsters .rhead`、`#cMon` | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `monsters.filter.type` | P1 |  | `#fMonType .chip[data-v="all"\\|"Boss"\\|"Mini-Boss"\\|"Monster"\\|"Mi | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 1；只找到 `#fMonType`（:820） |  |  |
| `monsters.filter.zone` | P1 |  | `#fMonZone`；值 `all`／`@dg`／`@wild`／區域 key | 部分核對 | 符合 1／共 4 段；未對到 1；略過 0（佔位、函式）；無法解析 2 |  |  |
| `monsters.sort` | P1 |  | `#fMonSort`（num／diff／name／lv） | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `monsters.search` | P1 |  | `#q` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `monsters.list.container` | P1 |  | `#lMon` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#lMon`：靜態 1 個 |
| `monsters.list.card` | P2 |  | `#lMon .card[data-key="m\\|<monster id>"]`（同值也在 `data-go`） | 初步找到識別 | 符合 0／共 2 段；未對到 1；略過 1（佔位、函式）；無法解析 0；只找到 `#lMon`（:825） |  |  |
| `monsters.list.card.drops` | P2 |  | `#lMon .card .minis .slot` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `monsters.avatar` | P2 |  | `.th img.face` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.monster.header` | P1 |  | `#pBody .phead`（無專屬 hook） | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.monster.location` | P1 |  | `#pBody dl.facts button[data-go^="s\\|"]` | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.monster.spawns` | P1 |  | `#pBody button[data-rep="<f>\\|<x>\\|<z>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.monster.map-link` | P1 |  | `#pBody button[data-spot="<spot id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.monster.drops` | P0 |  | `#pBody ul.rows button.lrow[data-go="i\\|<ITEMS key>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.monster.quests` | P1 |  | `#pBody button.lrow[data-go="t\\|<town id>"]`（在「相關任務」下） | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.monster.hints` | P2 |  | `#pBody .hint`、`#pBody .hint.cdx` | 初步找到識別 | 符合 0／共 2 段；未對到 2；略過 0（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.monster.photo-note` | P2 |  | `#pBody .hint.mph` | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.monster.reports` | P1 |  | `#pBody .repfig`、`button[data-rep]`、`a.replink[data-repgo="R000N"]` | 部分核對 | 符合 1／共 3 段；未對到 2；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.monster.sources` | P2 |  | `#pBody .srcn.srcend`（手機 `details.srcfold`） | 部分核對 | 符合 1／共 2 段；未對到 1；略過 0（佔位、函式）；無法解析 0 |  |  |
| `equip.view.container` | P0 |  | `#view-equip` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | `equip.view` | `section#view-equip`：靜態 1 個 |
| `equip.list.header` | P2 |  | `#view-equip .rhead`、`#cEq` | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `equip.filter.part` | P1 |  | `#fEqPart .chip[data-v="all"\\|"weapon"\\|"off"\\|"armor"\\|"acc"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 1；只找到 `#fEqPart`（:869） |  |  |
| `equip.filter.sub` | P1 |  | `#gEqSub`、`#fEqSub .chip[data-v="<cat 或 slot>"]` | 部分核對 | 符合 1／共 2 段；未對到 0；略過 1（佔位、函式）；無法解析 0 |  |  |
| `equip.filter.class` | P1 |  | `#fEqClass .chip[data-v="guerrier"\\|"archer"\\|…]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#fEqClass`（:871） |  |  |
| `equip.filter.floor` | P1 |  | `#fEqFl .chip[data-v="here"\\|"only"\\|"all"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 1；只找到 `#fEqFl`（:872） |  |  |
| `equip.filter.rarity` | P1 |  | `#fEqRar .chip[data-v="c"\\|"b"\\|"a"\\|"s"\\|"splus"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 1；只找到 `#fEqRar`（:873） |  |  |
| `equip.filter.level` | P1 |  | `#fEqMin`、`#fEqMax` | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `equip.sort` | P1 |  | `#fEqSort`（lv／lvd／rar／name） | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `equip.filter.effect-input` | P1 |  | `#fEqEff` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `equip.filter.effect-popup` | P1 |  | `#effPop`；模式 `#effPop [data-effm="and"\\|"or"]`；選項 `#effPop .effo[data | 部分核對 | 符合 1／共 4 段；未對到 1；略過 1（佔位、函式）；無法解析 1 |  |  |
| `equip.search` | P1 |  | `#q` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `equip.list.container` | P1 |  | `#lEq` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#lEq`：靜態 1 個 |
| `equip.list.card` | P2 |  | `#lEq .card[data-key="e\\|<oid>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#lEq`（:880） |  |  |
| `equip.list.card.stat` | P2 |  | `#lEq .card .estat` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.equip.header` | P1 |  | `#pBody .phead` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.equip.stats` | P2 |  | `#pBody dl.stats` | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.equip.patch-note` | P2 |  | `#pBody .note.warn`（無專屬 hook） | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.equip.gst-note` | P2 |  | `#pBody .note`（以文字「🎮」開頭辨認） | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.equip.set` | P1 |  | `#pBody table.settbl`、成員 `#pBody button.linkbtn[data-go]` | 部分核對 | 符合 1／共 2 段；未對到 1；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.equip.obtain` | P1 |  | `#pBody ul.glist`、`#pBody ul.rows button[data-go]` | 部分核對 | 符合 1／共 2 段；未對到 1；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.equip.dungeon-chest` | P1 |  | `#pBody button.lrow[data-go^="s\\|"]`（在「地下城寶箱」下） | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.equip.gacha` | P2 |  | `#pBody ul.glist`（「轉蛋」下） | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.equip.how` | P0 |  | NPC 列 `#pBody ul.recipes button.lrow[data-go="n\\|n<f>_<i>"]`；查看配方 `#p | 初步找到識別 | 符合 0／共 2 段；未對到 0；略過 2（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.equip.sources` | P2 |  | `#pBody .srcn.srcend` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `props.view.container` | P0 |  | `#view-props` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | `props.view` | `section#view-props`：靜態 1 個 |
| `props.list.header` | P2 |  | `#cPr` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `props.filter.group` | P1 |  | `#fPrGroup .chip[data-v="all"\\|"消耗品"\\|"符文・強化"\\|"工具"\\|"鑰匙"\\|"活動"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 1；只找到 `#fPrGroup`（:886） |  |  |
| `props.filter.sub` | P1 |  | `#gPrSub`、`#fPrSub .chip[data-v="<中文細分名>"]` | 部分核對 | 符合 1／共 2 段；未對到 0；略過 1（佔位、函式）；無法解析 0 |  |  |
| `props.filter.sub2` | P1 |  | `#gPrSub2`、`#fPrSub2 .chip[data-v="tool_pick"\\|"tool_axe"\\|"tool_hoe | 部分核對 | 符合 1／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 1 |  |  |
| `props.filter.floor` | P1 |  | `#fPrFl .chip[data-v="here"\\|"only"\\|"all"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 1；只找到 `#fPrFl`（:889） |  |  |
| `props.filter.rarity` | P1 |  | `#fPrRar .chip[data-v="c"…"splus"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#fPrRar`（:890） |  |  |
| `props.sort` | P1 |  | `#fPrSort`（name／rar／lv） | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `props.search` | P1 |  | `#q` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `props.list.container` | P1 |  | `#lPr` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#lPr`：靜態 1 個 |
| `props.list.card` | P2 |  | `#lPr .card[data-key="p\\|<oid>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#lPr`（:895） |  |  |
| `panel.prop.header` | P1 |  | `#pBody .phead` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.prop.effects` | P2 |  | `#pBody ul.gieff` | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.prop.obtain` | P1 |  | `#pBody ul.rows button[data-go]` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.prop.dungeon-chest` | P1 |  | `#pBody button[data-go^="s\\|"]` | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.prop.gacha` | P2 |  | `#pBody ul.glist` | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.prop.how` | P0 |  | `#pBody ul.recipes button[data-go="n\\|…"]`、`#pBody .gobtns button[dat | 初步找到識別 | 符合 0／共 2 段；未對到 0；略過 2（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.prop.sources` | P2 |  | `#pBody .srcn.srcend` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `items.view.container` | P0 |  | `#view-items` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | `items.view` | `section#view-items`：靜態 1 個 |
| `items.list.header` | P2 |  | `#cItem` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `items.filter.group` | P1 |  | `#fItemGroup .chip[data-v="all"\\|"怪物掉落物"\\|"材料"\\|"作物"\\|"礦物"\\|"木材"\ | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 1；只找到 `#fItemGroup`（:831） |  |  |
| `items.filter.rarity` | P1 |  | `#fItemRar .chip[data-v="c"…"splus"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#fItemRar`（:832） |  |  |
| `items.filter.quest` | P1 |  | `#fItemQuest` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `items.filter.drop` | P1 |  | `#fItemDrop` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `items.filter.floor-only` | P1 |  | `#fItemAll` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `items.sort` | P1 |  | `#fItemSort`（name／rar／src／need） | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `items.note` | P2 |  | `#view-items .filters>.note` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `items.search` | P1 |  | `#q` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `items.list.container` | P1 |  | `#lItem` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#lItem`：靜態 1 個 |
| `items.list.card` | P2 |  | 本站：`#lItem .card[data-key="i\\|<ITEMS key>"]`；官網材料：`#lItem .card[data- | 初步找到識別 | 符合 0／共 2 段；未對到 0；略過 2（佔位、函式）；無法解析 0；只找到 `#lItem`（:841） |  |  |
| `items.list.monster-heading` | P2 |  | `#lItem .npcgh` | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#lItem`（:841） |  |  |
| `panel.item.header` | P1 |  | `#pBody .phead` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.item.stats` | P2 |  | `#pBody dl.stats`、`#pBody table.settbl` | 部分核對 | 符合 1／共 2 段；未對到 1；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.item.obtain` | P1 |  | 怪物 `#pBody button.lrow[data-go="m\\|<id>"]`；採集點 `#pBody button.lrow[da | 初步找到識別 | 符合 0／共 2 段；未對到 0；略過 2（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.item.obtain-map` | P1 |  | `#pBody .qmap`、`#pBody button[data-imap="<ITEMS key>"]` | 初步找到識別 | 符合 0／共 2 段；未對到 1；略過 1（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.item.uses` | P1 |  | `#pBody button.lrow[data-go="t\\|<town id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.item.crafts` | P0 |  | `#pBody ul.recipes button.lrow[data-go="e\\|…"\\|"p\\|…"\\|"r\\|<N>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.item.sources` | P2 |  | `#pBody .note.warn`（最後的配方提示） | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `npcs.view.container` | P0 |  | `#view-npcs` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | `npcs.view` | `section#view-npcs`：靜態 1 個 |
| `npcs.list.header` | P2 |  | `#cNpc` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `npcs.filter.group` | P1 |  | `#fNpcGrp .chip[data-v="all"\\|"potion"\\|"loot"\\|"key"\\|"acc"\\|"ge | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 1；只找到 `#fNpcGrp`（:846） |  |  |
| `npcs.filter.area` | P1 |  | `#fNpcArea`；值＝最近城鎮／地點的**英文名 `b.n`**、`~wild`、`~nopos` | 部分核對 | 符合 1／共 4 段；未對到 1；略過 0（佔位、函式）；無法解析 2 |  |  |
| `npcs.search` | P1 |  | `#q` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `npcs.list.container` | P1 |  | `#lNpc` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#lNpc`：靜態 1 個 |
| `npcs.list.area-heading` | P2 |  | `#lNpc .npcgh` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `npcs.list.card` | P2 |  | `#lNpc .card[data-key="n\\|n<f>_<i>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#lNpc`（:850） |  |  |
| `panel.npc.header` | P1 |  | `#pBody .phead` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.npc.map-link` | P1 |  | `#pBody button[data-rep="<f>\\|<x>\\|<z>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.npc.crafts` | P0 |  | `#pBody ul.recipes button.lrow[data-go="e\\|…"\\|"p\\|…"\\|"r\\|<N>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.npc.shop` | P1 |  | 同上 | 程式行為存在 | 找到函式 `buybackHTML` |  |  |
| `panel.npc.buyback` | P1 |  | `#pBody ul.bbl button.lrow[data-go]`（沒對到的是 `div.lrow`） | 部分核對 | 符合 1／共 2 段；未對到 1；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.npc.note` | P2 |  | `#pBody .note`；回收表 `#pBody ul.rows button.lrow[data-go]` | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.npc.sources` | P2 |  | `#pBody .srcn.srcend` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.view.section` | P0 |  | `#view-map` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | `map.view` | `section#view-map`：靜態 1 個 |
| `map.view.stage` | P0 |  | `#stage` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#stage`：靜態 1 個 |
| `map.view.world` | P0 |  | `#world` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#world`：靜態 1 個 |
| `map.base.image` | P1 |  | `#mapImg`、`#mapLo` | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#mapImg`：靜態 1 個 |
| `map.overlay.no-map` | P2 |  | `#noMap` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.base.tiles` | P1 |  | `#tiles`（`data-base`、`data-f`），子 img class `l0`/`l1`/`mid`/`hi` | 部分核對 | 符合 1／共 7 段；未對到 6；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.legend.base-button@f1-2` | P1 |  | `#baseBtn` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.legend.filter-button` | P1 |  | `#filterBtn`（`aria-controls=fpanel`） | 部分核對 | 符合 1／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 1 |  |  |
| `map.legend.dungeon-select@f1` | P2 |  | `#dgSel` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.legend.dungeon-back@f1` | P1 |  | `#dgBack` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.legend.layer-select@f1` | P1 |  | `#layerSel` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.filter.panel` | P1 |  | `#fpanel`、`#fpCats`、`#fpAll`、`#fpX` | 已核對存在 | 符合 4／共 4 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.filter.npc-groups` | P1 |  | `#fpNpcWrap`、`#fpNpcBody`、`#fpNpc [data-k="npc:<組>"]`、`#fpNpcAll`、`#fp | 部分核對 | 符合 4／共 5 段；未對到 0；略過 1（佔位、函式）；無法解析 0 |  |  |
| `map.filter.npc-flyout` | P2 |  | `#fpFly` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.overlay.note` | P2 |  | `#mapNote` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.overlay.credit` | P2 |  | `#jmCredit`（`.r`、`.r.f`、`.r.o`） | 部分核對 | 符合 1／共 4 段；未對到 3；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.overlay.search-hint` | P1 |  | `#srchHint`、`#srchTxt`、`#srchClr` | 已核對存在 | 符合 3／共 3 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.hud.coord` | P2 |  | `#coord` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.zoom.buttons` | P1 |  | `.zoombtns #zin`、`#zout`、`#zfit` | 已核對存在 | 符合 3／共 3 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.overlay.route-bar` | P2 |  | `#routeBar`、`#routeName`、`#routeX` | 已核對存在 | 符合 3／共 3 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.marker.town` | P2 |  | `#world .town[data-t="<town.id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#world`（:780） |  |  |
| `map.marker.spot` | P2 |  | `#world .town[data-s="<spot.id>"]`、`#world .zone[data-s="<spot.id>"]` | 初步找到識別 | 符合 0／共 2 段；未對到 0；略過 2（佔位、函式）；無法解析 0；只找到 `#world`（:780） |  |  |
| `map.marker.area-outline` | P2 |  | `.areas path[data-s="<spot.id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-s`（:1295） |  |  |
| `map.marker.monster-thumb` | P2 |  | `[data-id="<m.id>"][data-key="m\\|<m.id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-id`（:2634） |  |  |
| `map.marker.boss-spawn` | P2 |  | `#world .bsp[data-id][data-key="m\\|<m.id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#world`（:780） |  |  |
| `map.marker.npc` | P2 |  | `#world .npc[data-n="n<f>_<i>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#world`（:780） |  |  |
| `map.marker.rpin` | P2 |  | `#world .rpin` | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#world`（:780） |  |  |
| `map.marker.declutter` | P2 |  | `.tname`、`.zlabel` 加 `.moved` | 已核對存在 | 符合 3／共 3 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.side.list` | P1 |  | `#zlist` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.side.section` | P2 |  | `#zlist .zsec[data-k="<標題文字>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#zlist`（:805） |  |  |
| `map.side.row` | P2 |  | `#zlist .zrow[data-s]`（地點）、`.zrow[data-tp]`（城鎮／首領／NPC，值是**搜尋用文字**）、`.z | 已核對存在 | 符合 3／共 3 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.edit.calibration` | P2 |  | `#editToggle`、`#exportBtn`、`#resetBtn`、`#exportBox`、`#editbar`、`.zrow  | 部分核對 | 符合 5／共 6 段；未對到 1；略過 0（佔位、函式）；無法解析 0 |  |  |
| `map.dungeon-mode@f1` | P1 |  | `#stage.dgmode`；入口 `[data-dgmap="<dg id>"]` | 初步找到識別 | 符合 0／共 2 段；未對到 1；略過 1（佔位、函式）；無法解析 0；只找到 `#stage`（:779） |  |  |
| `map.panel.under-button@f1` | P2 |  | `[data-under="<顯示名稱>"][data-ux][data-uz]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-under`（:4130） |  |  |
| `map.base.tile-loader` | P2 |  | N/A | 程式行為存在 | 找到函式 `updateTiles`（:4139） |  |  |
| `quests.view.section` | P0 |  | `#view-quests` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | `quests.view` | `section#view-quests`：靜態 1 個 |
| `quests.filter.kind` | P1 |  | `#fQKind .chip[data-v="main"\\|"side"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 1；只找到 `#fQKind`（:856） |  |  |
| `quests.filter.town` | P1 |  | `#gQTown`、`#fQTown .chip[data-v="<town.id>"\\|"all"]` | 部分核對 | 符合 1／共 2 段；未對到 0；略過 1（佔位、函式）；無法解析 0 |  |  |
| `quests.filter.sort` | P1 |  | `#gQSort`、`#fQSort`（town/xp/col） | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `quests.filter.notes` | P2 |  | `#qNoteMain`、`#qNoteSide` | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `quests.list.container` | P1 |  | `#lQ`、`#hQ`、`#cQ` | 已核對存在 | 符合 3／共 3 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#lQ`：靜態 1 個 |
| `quests.list.main-card` | P2 |  | `#lQ [data-key="q\\|mq<f>_<i>"]`（同值 `data-go`） | 初步找到識別 | 符合 0／共 2 段；未對到 1；略過 1（佔位、函式）；無法解析 0；只找到 `#lQ`（:863） |  |  |
| `quests.list.side-card` | P2 |  | `#lQ [data-key="q\\|q<i>"]`（第 1 層）／`[data-key="q\\|f<f>q<i>"]`（第 2、3 層 | 初步找到識別 | 符合 0／共 2 段；未對到 0；略過 2（佔位、函式）；無法解析 0；只找到 `#lQ`（:863） |  |  |
| `quests.list.town-heading` | P2 |  | `#lQ .qtown h3 [data-go="t\\|<town.id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#lQ`（:863） |  |  |
| `panel.quest.body` | P1 |  | `#pBody`（`stack` 最上層 type `q`） | 部分核對 | 符合 1／共 3 段；未對到 2；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.quest.step-coord` | P2 |  | `#pBody .mqs [data-rep="<f>\\|<x>\\|<z>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.quest.route-mini` | P2 |  | `#pBody .qmap svg g[data-xz="x,z …"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `panel.quest.route-button` | P1 |  | `#pBody [data-route="<quest id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `floatmap.route-window` | P0 | `floatmap.window` | `#rwin`、`#rwHead`、`#rwTitle`、`#rwIn`、`#rwOut`、`#rwFit`、`#rwX`、`#rwBody | 已核對存在 | 符合 9／共 9 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.quest.town-link` | P2 |  | `[data-go="t\\|<qq.town>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-go`（:1271） |  |  |
| `panel.quest.images@f1` | P2 |  | `#pBody .stimg a[data-imgzoom]` | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#pBody`（:943） |  |  |
| `recipes.view.section` | P0 |  | `#view-recipes` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | `recipes.view` | `section#view-recipes`：靜態 1 個 |
| `recipes.filter.category` | P1 |  | `#fRcCat .chip[data-v="all\\|weapon\\|armor\\|acc\\|potion\\|key\\|oth | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#fRcCat`（:901） |  |  |
| `recipes.filter.subtype` | P1 |  | `#gRcSub`、`#fRcSub .chip[data-v="<eqSub>\\|?\\|all"]` | 部分核對 | 符合 1／共 2 段；未對到 0；略過 1（佔位、函式）；無法解析 0 |  |  |
| `recipes.filter.npc` | P1 |  | `#fRcNpc option[value="<NPC 名稱>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#fRcNpc`（:903） |  |  |
| `recipes.filter.sort` | P1 |  | `#fRcSort`（npc/lv/name） | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `recipes.list.container` | P1 |  | `#lRc`、`#cRc` | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#lRc`：靜態 1 個 |
| `recipes.list.card` | P2 |  | `#lRc [data-key="r\\|<ALLREC 索引>"]`（同值 `data-go`） | 初步找到識別 | 符合 0／共 2 段；未對到 1；略過 1（佔位、函式）；無法解析 0；只找到 `#lRc`（:908） |  |  |
| `panel.recipe.body` | P1 |  | `#pBody`（type `r`） | 部分核對 | 符合 1／共 2 段；未對到 1；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.recipe.npc-link` | P2 |  | `[data-go="n\\|n<f>_<i>"]`、`[data-rep="<f>\\|<x>\\|<z>"]` | 初步找到識別 | 符合 0／共 2 段；未對到 0；略過 2（佔位、函式）；無法解析 0；只找到 `data-go`（:1271） |  |  |
| `panel.recipe.material-row` | P2 |  | `[data-go="i\\|<ITEMS key>"\\|"e\\|<oid>"\\|"p\\|<oid>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-go`（:1271） |  |  |
| `panel.recipe.dungeon-use` | P2 |  | `[data-go="s\\|<spot.id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-go`（:1271） |  |  |
| `panel.recipe.goview` | P2 |  | `[data-goview="equip\\|e\\|<oid>"\\|"props\\|p\\|<oid>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-goview`（:1274） |  |  |
| `panel.item.recipe-goview` | P1 |  | `[data-goview="recipes\\|r\\|<ALLREC 索引>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-goview`（:1274） |  |  |
| `recipes.logic.is-shop` | P1 |  | N/A | 程式行為存在 | 找到 `const isShop`（:1822） |  |  |
| `recipes.logic.miss-of` | P2 |  | `.mats` 裡的「??? ×?」 | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `dungeons.view.section` | P0 |  | `#view-dungeons` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | `dungeons.view` | `section#view-dungeons`：靜態 1 個 |
| `dungeons.list.container` | P1 |  | `#lDg`、`#cDg` | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#lDg`：靜態 1 個 |
| `dungeons.list.card` | P2 |  | `#lDg [data-key="d\\|<event.id>"]`、`#lDg [data-key="s\\|<spot.id>"]` | 初步找到識別 | 符合 0／共 2 段；未對到 0；略過 2（佔位、函式）；無法解析 0；只找到 `#lDg`（:916） |  |  |
| `panel.inline.mode` | P0 |  | `body.cls-inline`、`body.cls-one`、CSS 變數 `--clsw/--clsl/--clst` | 部分核對 | 符合 1／共 3 段；未對到 1；略過 1（佔位、函式）；無法解析 0 |  |  |
| `panel.dungeon.body` | P1 |  | `#pBody .dgsplit` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.dungeon.entry-map-link` | P2 |  | `[data-spot="<spot.id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-spot`（:1295） |  |  |
| `panel.dungeon.map@f1` | P1 |  | `.dgmap [data-dgmap="<dg id>"]`（圖和文字連結各一個） | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-dgmap`（:1411） |  |  |
| `panel.dungeon.key-row` | P2 |  | `[data-go="r\\|<ALLREC 索引>"]` 或 `[data-go="p\\|<oid>"]` | 初步找到識別 | 符合 0／共 2 段；未對到 0；略過 2（佔位、函式）；無法解析 0；只找到 `data-go`（:1271） |  |  |
| `panel.dungeon.loot-row` | P2 |  | `.dgloot [data-go]` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.event-dungeon.body@f1` | P1 |  | `#pBody`（type `d`） | 部分核對 | 符合 1／共 2 段；未對到 1；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.item.dungeon-source` | P2 |  | `[data-go="s\\|<spot.id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-go`（:1271） |  |  |
| `classes.view.section` | P0 |  | `#view-classes` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | `classes.view` | `section#view-classes`：靜態 1 個 |
| `classes.list.container` | P1 |  | `#lCls`、`#cCls` | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#lCls`：靜態 1 個 |
| `classes.list.card` | P2 |  | `#lCls [data-key="c\\|<class.id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#lCls`（:925） |  |  |
| `panel.class.body` | P1 |  | `#pBody .cls2`、`details.clsfold`、`details.gskwiki`、`details.gskup` | 部分核對 | 符合 2／共 4 段；未對到 2；略過 0（佔位、函式）；無法解析 0 |  |  |
| `panel.class.equip-button` | P1 |  | `[data-eqcls="<class.id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-eqcls`（:1288） |  |  |
| `panel.class.builds-link` | P2 |  | `.clsbtns a[href*="saominecraft.com/builds"]` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `cwin.class-equipment.window` | P1 | `cwin.window` | `#cwin`、`#cwHead`、`#cwTitle`、`#cwX`、`#cwBody`、`[data-cwp="<cat>"]`、`[d | 部分核對 | 符合 5／共 8 段；未對到 1；略過 2（佔位、函式）；無法解析 0 |  |  |
| `bosses.view.section` | P0 |  | `#view-bosses`、`#bWrap` | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | `bosses.view` | `section#view-bosses`：靜態 1 個 |
| `bosses.view.card` | P2 |  | `#bWrap article.bcard` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `bosses.card.figure-toggle` | P2 |  | `.bfig img[data-v34][data-vf]`、`.bview [data-bv="34"\\|"f"]` | 部分核對 | 符合 1／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 1 |  |  |
| `bosses.card.schedule` | P2 |  | `#bWrap ul.sched` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `bosses.card.floor-boss-link` | P2 |  | `#bWrap .flboss [data-go="m\\|<m.id>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `#bWrap`（:929） |  |  |
| `report.view` | P0 |  | `#view-report`（內層 `#rWrap`） | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `section#view-report`：靜態 1 個 |
| `report.route` | P0 |  | `#report`、`#feedback`、`#f{N}-report`、`#f{N}-feedback` | 程式行為存在 | `show()` 把 `feedback` 轉成 `report`；只確認函式存在 |  |  |
| `report.head.collab-btn` | P0 | `global.collab-btn` | `#collabBtn`（`data-v="report"`） | 部分核對 | 符合 1／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 1 |  |  |
| `report.subtabs` | P0 |  | `.csub a[data-sub="data"]`、`.csub a[data-sub="feedback"]` | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `report.data.panel` | P0 |  | `#rData` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `report.feedback.panel` | P0 |  | `#rFeedW`（內層 `#rFeed`） | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `report.form.go-button` | P1 |  | `#formGo` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `report.form.howto` | P2 |  | `.rform .steps.big`、`details.rhow` | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `report.form.review-steps` | P2 |  | `.rc-form article.bcard:nth-of-type(2)`（沒有 id） | 部分核對 | 只代入一個實例 `.rc-form article.bcard:nth-of-type(2)` 核對：執行時符合；其他實例沒有逐一核對（符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0） |  |  |
| `report.queue.list` | P1 |  | `#qCard`（`#qC` 件數、`#qL` 清單） | 已核對存在 | 符合 3／共 3 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `report.done.list` | P1 |  | `#doneL`、件數 `#doneC` | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `report.done.card` | P2 |  | `#doneL li.replist[data-rid="<回報編號>"]`；連結 `.rgo [data-go]`、`.rgo [data | 部分核對 | 符合 1／共 3 段；未對到 1；略過 1（佔位、函式）；無法解析 0 |  |  |
| `global.report-ref.link` | P0（跨分頁跳轉入口） | `global.link.data-repgo` | `a.replink[data-repgo="<回報編號>"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 1（佔位、函式）；無法解析 0；只找到 `data-repgo`（:1335） |  |  |
| `report.legacy.github-form` | P2 |  | `#rf_form` 等 | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#rf_form`（:2681） |  |  |
| `report.feedback.idea-button` | P1 |  | `#ideaGo` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `report.feedback.bug-button` | P1 |  | `#rFeed a[href*="template=5-bug.yml"]`（沒有 id） | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `report.feedback.idea-queue` | P2 |  | `#ideaQ` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `report.feedback.ideas` | P2 |  | `#ideaL`、`#ideaC` | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `report.feedback.github-list` | P1 |  | `#fbL`、`#fbC` | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `report.jmpack.card` | P0 |  | `#jmPack` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `#jmPack`：動態（persist:report），觸發前後的數量見 rt_v3_tests_output（P2） |
| `report.jmpack.howto` | P2 |  | `#jmHow`（內含 `.jmscope`） | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `report.jmpack.folder-picker` | P1 |  | `#jmPick`（label）、`#jmDir`（`webkitdirectory`） | 部分核對 | 符合 2／共 3 段；未對到 1；略過 0（佔位、函式）；無法解析 0 |  |  |
| `report.jmpack.download` | P1 |  | `#jmDl`；按鈕 `[data-jmpart="<n>"]`（更新打包）、`[data-jmfull="<n>"]`（全地圖） | 部分核對 | 符合 1／共 3 段；未對到 0；略過 2（佔位、函式）；無法解析 0 |  |  |
| `report.jmpack.note` | P2 |  | `#jmDlNote` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `report.jmpack.output` | P1 |  | `#jmOut`（內層 `#jmHead`、`#jmOpts`、`#jmRows`） | 部分核對 | 符合 1／共 4 段；未對到 3；略過 0（佔位、函式）；無法解析 0 |  |  |
| `report.jmpack.mode` | P1 |  | `[data-jmmode="new"]`、`[data-jmmode="full"]` | 初步找到識別 | 符合 0／共 2 段；未對到 2；略過 0（佔位、函式）；無法解析 0；只找到 `data-jmmode`（:3001） |  |  |
| `report.jmpack.mode-switch` | P2 |  | `[data-jmsw="full"\\|"new"]` | 初步找到識別 | 符合 0／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 1；只找到 `data-jmsw`（:3004） |  |  |
| `report.jmpack.floor-box` | P1 |  | `#jmFloorIn`、`#jmFloorBtn`、`#jmFloorList [data-jmfl="<N>"]` | 初步找到識別 | 符合 0／共 3 段；未對到 2；略過 1（佔位、函式）；無法解析 0；只找到 `#jmFloorIn`（:3821） |  |  |
| `report.jmpack.selected-button` | P1 |  | `#jmNamesBtn`（內 `#jmRegSum`）、`#jmNames` | 初步找到識別 | 符合 0／共 3 段；未對到 3；略過 0（佔位、函式）；無法解析 0；只找到 `#jmNamesBtn`（:3823） |  |  |
| `report.jmpack.help` | P2 |  | `#jmHelpBtn`、`#jmHelp` | 初步找到識別 | 符合 0／共 2 段；未對到 2；略過 0（佔位、函式）；無法解析 0；只找到 `#jmHelpBtn`（:3770） |  |  |
| `report.jmpack.region-square` | P2 |  | `#jmOpts [data-jmreg="<rx,rz>"]`（第 1 層）或 `"<f>:<rx,rz>"`（其他層） | 初步找到識別 | 符合 0／共 2 段；未對到 0；略過 2（佔位、函式）；無法解析 0；只找到 `#jmOpts`（:3631） |  |  |
| `report.jmpack.region-all` | P2 |  | `#jmRegAll`、`#jmRegNone`、`#jmDgAll`、`#jmDgNone` | 初步找到識別 | 符合 0／共 4 段；未對到 4；略過 0（佔位、函式）；無法解析 0；只找到 `#jmRegAll`（:3779） |  |  |
| `report.jmpack.dungeon-tile` | P2 |  | `.jmdgt[data-jmdg="<資料夾名>"]`、縮圖 `[data-jmdgth="<同上>"]` | 初步找到識別 | 符合 0／共 2 段；未對到 0；略過 2（佔位、函式）；無法解析 0；只找到 `data-jmdg`（:3791） |  |  |
| `report.jmpack.newfloor` | P2 |  | `#jmNfOn` | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#jmNfOn`（:3824） |  |  |
| `report.jmpack.folders` | P2 |  | `#jmRows details.jmfold` | 初步找到識別 | 符合 0／共 1 段；未對到 1；略過 0（佔位、函式）；無法解析 0；只找到 `#jmRows`（:3631） |  |  |
| `report.jmpack.preview` | P1 |  | `#jmPop`（`#jmPopT`、`#jmPopB`、`#jmPopX`） | 初步找到識別 | 符合 0／共 4 段；未對到 4；略過 0（佔位、函式）；無法解析 0；只找到 `#jmPop`（:3646） |  |  |
| `report.jmpack.zoom` | P2 |  | 觸發 `[data-jmzoom]`；視窗 `.jmzoom`（`.jmzx` ✕） | 初步找到識別 | 符合 0／共 3 段；未對到 3；略過 0（佔位、函式）；無法解析 0；只找到 `data-jmzoom`（:3698） |  |  |
| `about.view` | P0 |  | `#view-about`（內層 `#aWrap`） | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `section#view-about`：靜態 1 個 |
| `about.menu` | P0 | `global.about.button`、`global.about.menu` | `#aboutBtn`、`#aboutMenu`、`#aboutInfo`、`#logBtn`、`#tourBtn` | 已核對存在 | 符合 5／共 5 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `about.site` | P2 |  | `#aboutSite`；內含 `<a href="#report">協作區</a>` | 部分核對 | 符合 1／共 2 段；未對到 0；略過 1（佔位、函式）；無法解析 0 |  |  |
| `about.legal` | P1（深層錨點） |  | `#legal` | 已核對存在 | 符合 1／共 1 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |
| `about.sources` | P2 |  | `#aboutSrc`（`ul.srcl` 9 列，來自 `ABOUT_SRC`） | 部分核對 | 符合 2／共 3 段；未對到 0；略過 1（佔位、函式）；無法解析 0 |  |  |
| `changelog.view` | P0 |  | `#view-changelog`（內層 `#clWrap`） | 已核對存在 | 符合 2／共 2 段；未對到 0；略過 0（佔位、函式）；無法解析 0 | 同左 | `section#view-changelog`：靜態 1 個 |
| `changelog.mode` | P1 |  | `.clmode [data-clm="sum"]`、`.clmode [data-clm="full"]`；另有卡片內 `.clwait  | 部分核對 | 符合 2／共 3 段；未對到 1；略過 0（佔位、函式）；無法解析 0 |  |  |
| `changelog.card` | P2 |  | `#clCard`；每天 `article.bcard.clday`；較早的 `details.clold` | 已核對存在 | 符合 3／共 3 段；未對到 0；略過 0（佔位、函式）；無法解析 0 |  |  |

## A2. R0.2 新增（R0.1 之後才出現的元件，35 列）

| R0.2 key（提案） | 選擇器 | 目前 main 行號 | 由來 | 第一批 |
|---|---|---|---|---|
| `global.jmfix-btn` | `#jmfixBtn` | :761 | 2026-12-04 頁首按鈕 | 第一批 |
| `jmfix.view` | `section#view-jmfix` | :933 | 2026-12-04 獨立頁面 | 第一批 |
| `jmfix.wrap` | `#jfWrap` | :933 | 頁面外框，內容由 `buildJmFix` 產生 | |
| `jmfix.root` | `#jmFix` | 由 `buildJmFix` 產生 | 整頁的包裝 | |
| `jmfix.layout.steps` | `#jfLeft` | 同上 | 左欄（步驟卡片） | |
| `jmfix.layout.side` | `#jfSide` | 同上 | 右欄（開始前先了解） | |
| `jmfix.step.card` | `[data-jfs]` | 同上 | 6 張步驟卡片（可重複） | |
| `jmfix.batch.card` | `.jfbatch[data-jfjob]` | 同上 | 已核對批次（可重複） | |
| `jmfix.batch.self-check` | `[data-jfself]` | 同上 | 自己勾選的驗收項目 | |
| `jmfix.restore` | `#jfRestore` | 同上 | 「開始前先了解」第 4 題 | |
| `jmfix.reset` | `#jfReset` | 同上 | 重新開始 | |
| `jmfix.kept` | `#jfKept` | 同上 | 待放入的批次 | |
| `jmfix.style.font-up` | `style#jfFontUp` | 同上 | 本頁字級 +2px 的樣式（不是可見元件，列出是為了避免被當成無用 id 刪掉） | |
| `jmfix.tool.dir` | `#jmFixDir` | 同上 | 選資料夾 | |
| `jmfix.tool.state` | `#jmFixState` | 同上 | 處理狀態文字 | |
| `jmfix.tool.out` | `#jmFixOut` | 同上 | 結果區（依狀態搬到第 2／4／5 步） | |
| `jmfix.tool.note` | `#jmFixNote` | 同上 | 說明文字 | |
| `jmfix.tool.list` | `#jmFixList` | 同上 | 檔案清單 | |
| `jmfix.tool.download` | `#jmFixDl`（按鈕 `[data-jmfix]`、`[data-jmaudit]`） | 同上 | 下載修復檔、來源追蹤 | |
| `jmfix.tool.download-msg` | `#jmFixDlMsg` | 同上 | 下載訊息 | |
| `jmfix.tool.cell-check` | `#jmFixOut [data-jmc]` | 同上 | 逐格核對按鈕（可重複） | |
| `jmfix.tool.ref-retry` | `#jmFixOut [data-jmrefretry]` | 同上 | 參考地圖重試 | |
| `report.jmpack.names` | `[data-jmnames]` | 打包工具 | 已選區塊的名稱項目（可重複） | |
| `global.link.data-cp` | `[data-cp]` | 共用 `cpPath()` | 路徑複製按鈕（截圖、打包、修復第 2 步） | |
| `panel.item.source-craft` | `[data-d6="craft"]` | D6（2026-12-13）:1846 | 物品面板「製作方式」段；保留 `data-d6`，不另加 `data-ui`（D3） | |
| `panel.item.source-sell` | `[data-d6="sell"]` | D6 :1847 | 物品面板「NPC 販售」段；同上 | |
| `panel.item.source-row` | `[data-ri]` | D6 | 來源列（可重複） | |
| `panel.recipe.floor-select` | `select.rcfl[data-rcfl]` | D6 | 配方視窗「製作樓層」下拉 | |
| `panel.recipe.where` | `[data-d6="where"]` | D6 :2097 | 配方視窗「在哪裡做／買」 | |
| `panel.recipe.src-same-floor` | `[data-d6="samefl"]` | D6 :1851（`recSrcHTML` 的 `sec("samefl",…)`） | 配方視窗（製作列）「同一層的其他製作來源」 | |
| `panel.recipe.src-also-buy` | `[data-d6="alsobuy"]` | D6 :1852 | 配方視窗（製作列）「也可以在這些地方購買」 | |
| `panel.recipe.src-other-buy` | `[data-d6="othbuy"]` | D6 :1853 | 配方視窗（販售列）「其他購買地點」 | |
| `panel.recipe.src-also-craft` | `[data-d6="alsocraft"]` | D6 :1854 | 配方視窗（販售列）「也可以製作」 | |
| `panel.npc.candidates` | `[data-d6="npccand"]` | D6 :2106 | 同名 NPC 候選 | |
| `panel.item.obtain-floor-map` | `[data-imap][data-imapf]` | 2026-12-11（W3 待辦 2） | 每一層的取得地點按鈕（可重複） | |

修復分流地圖的 `window.__*` 掛鉤（測試依賴，改名前要先改測試）：`__JMFIX`、`__JMFIXB`、`__JMFIXS`、`__JMWP`、`__jmFix`、`__jmFixCheck`、`__jmFixChecks`、`__jmFixState`、`__jmFixTap`、`__jmRefAll`。


## D6 屬性和清冊 key 的對照（v2 新增，GPT M02）

`data-d6` 共 8 個值，每個值是一種獨立的區塊，各給一個 key（不合併成「craft／sell 一組」：兩段可以只出現一段，測試和之後的重構都要能分開找）：

| `data-d6` 值 | key | 位置 |
|---|---|---|
| `craft` | `panel.item.source-craft` | :1846 |
| `sell` | `panel.item.source-sell` | :1847 |
| `where` | `panel.recipe.where` | :2097 |
| `samefl` | `panel.recipe.src-same-floor` | :1851 |
| `alsobuy` | `panel.recipe.src-also-buy` | :1852 |
| `othbuy` | `panel.recipe.src-other-buy` | :1853 |
| `alsocraft` | `panel.recipe.src-also-craft` | :1854 |
| `npccand` | `panel.npc.candidates` | :2106 |

- 後 4 個由 `recSrcHTML` 的 `sec(k,…)` 用樣板 `data-d6="${k}"` 產生，所以原始碼裡只看得到 `${k}`；值是呼叫時寫死的字面字串。
- 這 8 個都**不改**、不加 `data-ui`、不進第一批（D3）。

A2 列數：v1 30 列 → 拿掉合併的 `panel.item.source-sections` 1 列、改成 craft／sell 2 列，再加 recSrcHTML 的 4 列 → **35 列**。
