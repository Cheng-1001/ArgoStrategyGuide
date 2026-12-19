# W2-A 第二批 附錄 A：93 個元件的對照表（v2）

- 版本：v2（2026-12-19）。和 v1 的差異只有 3 列：`#dgSel`、`#dgBack`、`#layerSel` 保留 R0.1 的 `@f1`（規格 v2 §2.3，GPT 審查 v1 的 M01）；統計表跟著改
- 基準：main `1cb2a47f8ca9b28d7a07a7bd372e7eeac8ebbf93`（第一批合併後）
- 範圍：站長 2026-12-18 決定 D-B1＝A：寫死在 HTML、各只有 1 個、玩家會操作的控制項和容器，共 93 個。
- 產生方式：`tools/b2map.py`（從附錄 A v3 找每個 id 的 R0.1 列）＋`tools/build_b2.py`（產生附錄 B）。表格由附錄 B 產生，不是手寫；v2 的 3 列是在 v1 表格上改的，改完用程式逐列核對 93 列的元素和 key 都和附錄 B v2 相同（0 列不同）。
- 「R0.1 證據等級」是附錄 A v3 對 R0.1 原始描述的評等。第二批實際標記的元素都是靜態 HTML 裡剛好 1 個（每個 `id="…"` 在 `src/index.html` 只出現 1 次，`build_b2.py` 有檢查），而且在 3 層×15 個分頁和 12 組操作後都還是同一個節點（規格 §4）。

## 1. key 的由來統計

| 由來 | 數量 | 規則 |
|---|---|---|
| 和 R0.1 相同 | 45 | —（含 3 個樓層限定功能，保留 `@f1`，規格 v2 §2.3） |
| R0.1 一列寫了好幾個元素，每個元素各給一個 key | 31 | R1 |
| R0.1 一列兩個元素（外框＋控制項），外框加 `.group` | 6 | R2 |
| 拿掉樓層後綴 | 1 | R3（只有 `#baseBtn`） |
| 內容外框用 `<view>.view.wrap` | 5 | R4（含 `#jfWrap`，附錄 A2 原本提案 `jmfix.wrap`） |
| 排序統一用 `<view>.sort` | 2 | R5 |
| 新 key（R0.1、A2 都沒有） | 3 | `#floorPick`、`#fpNpcNone`、`#rwSvg` |

規則 R1～R5 的說明在規格 §2。

## 2. 依 scope 的數量

| scope | 數量 | scope | 數量 |
|---|---|---|---|
| map | 28 | floatmap | 7 |
| equip | 11 | items | 6 |
| global | 8 | recipes | 5 |
| props | 8 | monsters、cwin | 各 3 |
| quests | 7 | npcs | 2 |
| bosses、report、jmfix、about、changelog | 各 1 | 合計 | 93 |

## 3. 沒有收進第二批的 29 個（G1 的其他元件）

| 類別 | 元素 | 原因 |
|---|---|---|
| 只是一段文字（24） | `#flNo` `#flNm` `#nQuest` `#nRec` `#nMon` `#nEquip` `#nProp` `#nItem` `#nNpc` `#cMon` `#cItem` `#cNpc` `#cQ` `#cEq` `#cPr` `#cRc` `#cDg` `#cCls` `#srchTxt` `#coord` `#routeName` `#cwTitle` `#rwTitle` `#hQ` | 站長 D-B1＝A：只收控制項和容器 |
| 只有 `?edit` 模式用（5） | `#editbar` `#editToggle` `#exportBtn` `#resetBtn` `#exportBox` | 同上 |

## 4. 93 個元件

| # | 元素 | 第二批 key | R0.1 key | R0.1 優先度 | R0.1 證據等級 | key 的由來 | 基準行號 | 說明 |
|---|---|---|---|---|---|---|---|---|
| 1 | `#floorPick` | `global.floor.picker` | — | — | — | 新 key（R0.1 沒有這個元素） | :743 | 樓層選擇的外框（包住 #flTrig、#flPop） |
| 2 | `#flForm` | `global.floor.jump-form` | `global.floor.jump-form` | P1 | 已核對存在 | 同 R0.1 | :746 | 樓層跳轉表單 |
| 3 | `#flJump` | `global.floor.jump-form.input` | `global.floor.jump-form` | P1 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :746 | 跳轉樓層的輸入框 |
| 4 | `#flMsg` | `global.floor.jump-form.message` | `global.floor.jump-form` | P1 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :747 | 跳轉的提示文字 |
| 5 | `#flGrid` | `global.floor.grid` | `global.floor.cell` | P1 | 初步找到識別 | R0.1 的 key 指裡面的格子；第二批標容器，格子不標（R1） | :748 | 樓層格子的容器（格子本身是 R0.1 global.floor.cell，不標） |
| 6 | `#aboutInfo` | `global.about.menu.info` | `global.about.menu` | P1 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :762 | 關於本站選單：介紹及資訊 |
| 7 | `#logBtn` | `global.about.menu.changelog` | `global.about.menu` | P1 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :762 | 關於本站選單：更新紀錄 |
| 8 | `#tourBtn` | `global.about.menu.tour` | `global.about.menu` | P1 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :762 | 關於本站選單：網頁導覽 |
| 9 | `#mapLo` | `map.base.preview` | `map.base.image` | P1 | 已核對存在 | R0.1 一列兩個元素；`#mapImg` 第一批已用 `map.base.image`（R1） | :780 | 512px 預覽底圖（#mapImg 是第一批 map.base.image） |
| 10 | `#tiles` | `map.base.tiles` | `map.base.tiles` | P1 | 部分核對 | 同 R0.1 | :780 | 探索地圖切片容器 |
| 11 | `#noMap` | `map.overlay.no-map` | `map.overlay.no-map` | P2 | 已核對存在 | 同 R0.1 | :781 | 沒有地圖時的說明 |
| 12 | `#mapNote` | `map.overlay.note` | `map.overlay.note` | P2 | 已核對存在 | 同 R0.1 | :782 | 地圖說明框 |
| 13 | `#jmCredit` | `map.overlay.credit` | `map.overlay.credit` | P2 | 部分核對 | 同 R0.1 | :783 | 探索比例和貢獻名單 |
| 14 | `#srchHint` | `map.overlay.search-hint` | `map.overlay.search-hint` | P1 | 已核對存在 | 同 R0.1 | :784 | 地圖搜尋提示條 |
| 15 | `#srchClr` | `map.overlay.search-hint.clear` | `map.overlay.search-hint` | P1 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :784 | 提示條的「清除搜尋」 |
| 16 | `#filterBtn` | `map.legend.filter-button` | `map.legend.filter-button` | P1 | 部分核對 | 同 R0.1 | :786 | 手機的「篩選 ▾」按鈕 |
| 17 | `#baseBtn` | `map.legend.base-button` | `map.legend.base-button@f1-2` | P1 | 已核對存在 | 拿掉樓層後綴（規格 v2 §2.3 規則 R3：各層同一個功能，只依資料有沒有探索地圖決定顯示） | :787 | wiki／探索地圖切換 |
| 18 | `#dgSel` | `map.legend.dungeon-select@f1` | `map.legend.dungeon-select@f1` | P2 | 已核對存在 | 同 R0.1（樓層限定功能，保留 `@f1`，規格 v2 §2.3） | :788 | 地下城地圖選單（目前一律隱藏；只在第 1 層的地下城模式有作用） |
| 19 | `#dgBack` | `map.legend.dungeon-back@f1` | `map.legend.dungeon-back@f1` | P1 | 已核對存在 | 同 R0.1（樓層限定功能，保留 `@f1`，規格 v2 §2.3） | :788 | 地下城模式的「回到第 1 層」（地下城地圖只有第 1 層） |
| 20 | `#layerSel` | `map.legend.layer-select@f1` | `map.legend.layer-select@f1` | P1 | 已核對存在 | 同 R0.1（樓層限定功能，保留 `@f1`，規格 v2 §2.3） | :789 | 地下城模式的高度選單（只在第 1 層的地下城模式顯示） |
| 21 | `#fpanel` | `map.filter.panel` | `map.filter.panel` | P1 | 已核對存在 | 同 R0.1 | :791 | 地圖篩選面板 |
| 22 | `#fpAll` | `map.filter.panel.all` | `map.filter.panel` | P1 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :792 | 篩選「全部顯示」 |
| 23 | `#fpX` | `map.filter.panel.close` | `map.filter.panel` | P1 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :792 | 篩選面板的關閉鈕（手機） |
| 24 | `#fpCats` | `map.filter.panel.categories` | `map.filter.panel` | P1 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :793 | 篩選分類按鈕的容器 |
| 25 | `#fpNpcWrap` | `map.filter.npc-groups` | `map.filter.npc-groups` | P1 | 部分核對 | 同 R0.1 | :794 | NPC 分組篩選的外框 |
| 26 | `#fpNpcBody` | `map.filter.npc-groups.body` | `map.filter.npc-groups` | P1 | 部分核對 | R0.1 一列多個元素：每個元素各一個 key（R1） | :794 | NPC 分組的內容（電腦版會被搬到 #fpFly） |
| 27 | `#fpNpcAll` | `map.filter.npc-groups.all` | `map.filter.npc-groups` | P1 | 部分核對 | R0.1 一列多個元素：每個元素各一個 key（R1） | :794 | NPC 分組「全選」 |
| 28 | `#fpNpcNone` | `map.filter.npc-groups.none` | — | — | — | 新 key（R0.1 沒有這個元素） | :794 | NPC 分組「全不選」 |
| 29 | `#fpNpc` | `map.filter.npc-groups.list` | `map.filter.npc-groups` | P1 | 部分核對 | R0.1 一列多個元素：每個元素各一個 key（R1） | :794 | NPC 分組按鈕的容器 |
| 30 | `#fpFly` | `map.filter.npc-flyout` | `map.filter.npc-flyout` | P2 | 已核對存在 | 同 R0.1 | :798 | 電腦版 NPC 分組的側邊框 |
| 31 | `#routeBar` | `map.overlay.route-bar` | `map.overlay.route-bar` | P2 | 已核對存在 | 同 R0.1 | :801 | 大地圖上路線的名稱條 |
| 32 | `#routeX` | `map.overlay.route-bar.close` | `map.overlay.route-bar` | P2 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :801 | 路線名稱條的關閉鈕 |
| 33 | `#zin` | `map.zoom.in` | `map.zoom.buttons` | P1 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :802 | 放大 |
| 34 | `#zout` | `map.zoom.out` | `map.zoom.buttons` | P1 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :802 | 縮小 |
| 35 | `#zfit` | `map.zoom.fit` | `map.zoom.buttons` | P1 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :802 | 整張地圖 |
| 36 | `#zlist` | `map.side.list` | `map.side.list` | P1 | 已核對存在 | 同 R0.1 | :805 | 地圖下方／右側的地點清單 |
| 37 | `#fMonType` | `monsters.filter.type` | `monsters.filter.type` | P1 | 初步找到識別 | 同 R0.1 | :820 | 怪物類型膠囊 |
| 38 | `#fMonZone` | `monsters.filter.zone` | `monsters.filter.zone` | P1 | 部分核對 | 同 R0.1 | :821 | 怪物區域下拉 |
| 39 | `#fMonSort` | `monsters.sort` | `monsters.sort` | P1 | 已核對存在 | 同 R0.1 | :822 | 怪物排序 |
| 40 | `#fItemGroup` | `items.filter.group` | `items.filter.group` | P1 | 初步找到識別 | 同 R0.1 | :831 | 素材分類膠囊 |
| 41 | `#fItemRar` | `items.filter.rarity` | `items.filter.rarity` | P1 | 初步找到識別 | 同 R0.1 | :832 | 素材稀有度膠囊 |
| 42 | `#fItemQuest` | `items.filter.quest` | `items.filter.quest` | P1 | 已核對存在 | 同 R0.1 | :834 | 只看任務需要的 |
| 43 | `#fItemDrop` | `items.filter.drop` | `items.filter.drop` | P1 | 已核對存在 | 同 R0.1 | :835 | 只看怪物掉落的 |
| 44 | `#fItemAll` | `items.filter.floor-only` | `items.filter.floor-only` | P1 | 已核對存在 | 同 R0.1 | :836 | 只看這一層有取得資料的 |
| 45 | `#fItemSort` | `items.sort` | `items.sort` | P1 | 已核對存在 | 同 R0.1 | :837 | 素材排序 |
| 46 | `#fNpcGrp` | `npcs.filter.group` | `npcs.filter.group` | P1 | 初步找到識別 | 同 R0.1 | :846 | NPC 類型膠囊 |
| 47 | `#fNpcArea` | `npcs.filter.area` | `npcs.filter.area` | P1 | 部分核對 | 同 R0.1 | :847 | NPC 區域下拉 |
| 48 | `#fQKind` | `quests.filter.kind` | `quests.filter.kind` | P1 | 初步找到識別 | 同 R0.1 | :856 | 主線／支線 |
| 49 | `#gQTown` | `quests.filter.town.group` | `quests.filter.town` | P1 | 部分核對 | R0.1 一列兩個元素：外框加 `.group`（R2） | :857 | 城鎮篩選的外框（主線時隱藏） |
| 50 | `#fQTown` | `quests.filter.town` | `quests.filter.town` | P1 | 部分核對 | 同 R0.1 | :857 | 城鎮膠囊 |
| 51 | `#gQSort` | `quests.sort.group` | `quests.filter.sort` | P1 | 已核對存在 | R0.1 一列兩個元素：外框加 `.group`（R2） | :858 | 排序的外框 |
| 52 | `#fQSort` | `quests.sort` | `quests.filter.sort` | P1 | 已核對存在 | 排序統一用 `<view>.sort`（R5） | :858 | 任務排序 |
| 53 | `#qNoteMain` | `quests.filter.notes.main` | `quests.filter.notes` | P2 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :860 | 主線的說明 |
| 54 | `#qNoteSide` | `quests.filter.notes.side` | `quests.filter.notes` | P2 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :861 | 支線的說明 |
| 55 | `#fEqPart` | `equip.filter.part` | `equip.filter.part` | P1 | 初步找到識別 | 同 R0.1 | :869 | 裝備部位膠囊 |
| 56 | `#gEqSub` | `equip.filter.sub.group` | `equip.filter.sub` | P1 | 部分核對 | R0.1 一列兩個元素：外框加 `.group`（R2） | :870 | 細分的外框 |
| 57 | `#fEqSub` | `equip.filter.sub` | `equip.filter.sub` | P1 | 部分核對 | 同 R0.1 | :870 | 細分膠囊 |
| 58 | `#fEqClass` | `equip.filter.class` | `equip.filter.class` | P1 | 初步找到識別 | 同 R0.1 | :871 | 職業膠囊 |
| 59 | `#fEqFl` | `equip.filter.floor` | `equip.filter.floor` | P1 | 初步找到識別 | 同 R0.1 | :872 | 取得樓層膠囊 |
| 60 | `#fEqRar` | `equip.filter.rarity` | `equip.filter.rarity` | P1 | 初步找到識別 | 同 R0.1 | :873 | 稀有度膠囊 |
| 61 | `#fEqMin` | `equip.filter.level.min` | `equip.filter.level` | P1 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :874 | 等級下限 |
| 62 | `#fEqMax` | `equip.filter.level.max` | `equip.filter.level` | P1 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :874 | 等級上限 |
| 63 | `#fEqSort` | `equip.sort` | `equip.sort` | P1 | 已核對存在 | 同 R0.1 | :875 | 裝備排序 |
| 64 | `#fEqEff` | `equip.filter.effect-input` | `equip.filter.effect-input` | P1 | 已核對存在 | 同 R0.1 | :877 | 效果篩選輸入框 |
| 65 | `#effPop` | `equip.filter.effect-popup` | `equip.filter.effect-popup` | P1 | 部分核對 | 同 R0.1 | :877 | 效果清單 |
| 66 | `#fPrGroup` | `props.filter.group` | `props.filter.group` | P1 | 初步找到識別 | 同 R0.1 | :886 | 道具分類膠囊 |
| 67 | `#gPrSub` | `props.filter.sub.group` | `props.filter.sub` | P1 | 部分核對 | R0.1 一列兩個元素：外框加 `.group`（R2） | :887 | 細分的外框 |
| 68 | `#fPrSub` | `props.filter.sub` | `props.filter.sub` | P1 | 部分核對 | 同 R0.1 | :887 | 細分膠囊 |
| 69 | `#gPrSub2` | `props.filter.sub2.group` | `props.filter.sub2` | P1 | 部分核對 | R0.1 一列兩個元素：外框加 `.group`（R2） | :888 | 種類的外框 |
| 70 | `#fPrSub2` | `props.filter.sub2` | `props.filter.sub2` | P1 | 部分核對 | 同 R0.1 | :888 | 種類膠囊（鎬子／斧頭／鋤頭） |
| 71 | `#fPrFl` | `props.filter.floor` | `props.filter.floor` | P1 | 初步找到識別 | 同 R0.1 | :889 | 取得樓層膠囊 |
| 72 | `#fPrRar` | `props.filter.rarity` | `props.filter.rarity` | P1 | 初步找到識別 | 同 R0.1 | :890 | 稀有度膠囊 |
| 73 | `#fPrSort` | `props.sort` | `props.sort` | P1 | 已核對存在 | 同 R0.1 | :891 | 道具排序 |
| 74 | `#fRcCat` | `recipes.filter.category` | `recipes.filter.category` | P1 | 初步找到識別 | 同 R0.1 | :901 | 配方分類膠囊 |
| 75 | `#gRcSub` | `recipes.filter.subtype.group` | `recipes.filter.subtype` | P1 | 部分核對 | R0.1 一列兩個元素：外框加 `.group`（R2） | :902 | 細分的外框 |
| 76 | `#fRcSub` | `recipes.filter.subtype` | `recipes.filter.subtype` | P1 | 部分核對 | 同 R0.1 | :902 | 細分膠囊 |
| 77 | `#fRcNpc` | `recipes.filter.npc` | `recipes.filter.npc` | P1 | 初步找到識別 | 同 R0.1 | :903 | 在哪裡做（NPC 下拉） |
| 78 | `#fRcSort` | `recipes.sort` | `recipes.filter.sort` | P1 | 已核對存在 | 排序統一用 `<view>.sort`（R5） | :904 | 配方排序 |
| 79 | `#bWrap` | `bosses.view.wrap` | `bosses.view.section` | P0 | 已核對存在 | R0.1 把外框寫在 view 那一列：內容外框用 `<view>.view.wrap`（R4） | :929 | 世界王頁內容外框 |
| 80 | `#rWrap` | `report.view.wrap` | `report.view` | P0 | 已核對存在 | R0.1 把外框寫在 view 那一列：內容外框用 `<view>.view.wrap`（R4） | :932 | 協作區內容外框 |
| 81 | `#jfWrap` | `jmfix.view.wrap` | — | — | — | 附錄 A2 提案 `jmfix.wrap`，改成和其他分頁一致（R4） | :933 | 修復分流地圖內容外框（附錄 A2 提案 jmfix.wrap） |
| 82 | `#aWrap` | `about.view.wrap` | `about.view` | P0 | 已核對存在 | R0.1 把外框寫在 view 那一列：內容外框用 `<view>.view.wrap`（R4） | :934 | 關於本站內容外框 |
| 83 | `#clWrap` | `changelog.view.wrap` | `changelog.view` | P0 | 已核對存在 | R0.1 把外框寫在 view 那一列：內容外框用 `<view>.view.wrap`（R4） | :935 | 更新紀錄內容外框 |
| 84 | `#cwHead` | `cwin.head` | `cwin.window` | P1 | 部分核對 | R0.1 一列多個元素：每個元素各一個 key（R1） | :939 | 職業裝備視窗標題列 |
| 85 | `#cwX` | `cwin.close` | `cwin.window` | P1 | 部分核對 | R0.1 一列多個元素：每個元素各一個 key（R1） | :939 | 職業裝備視窗關閉 |
| 86 | `#cwBody` | `cwin.body` | `cwin.window` | P1 | 部分核對 | R0.1 一列多個元素：每個元素各一個 key（R1） | :939 | 職業裝備視窗內容 |
| 87 | `#rwHead` | `floatmap.head` | `floatmap.window` | P0 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :940 | 浮動地圖標題列 |
| 88 | `#rwIn` | `floatmap.zoom-in` | `floatmap.window` | P0 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :940 | 浮動地圖放大 |
| 89 | `#rwOut` | `floatmap.zoom-out` | `floatmap.window` | P0 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :940 | 浮動地圖縮小 |
| 90 | `#rwFit` | `floatmap.zoom-fit` | `floatmap.window` | P0 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :940 | 浮動地圖整張 |
| 91 | `#rwX` | `floatmap.close` | `floatmap.window` | P0 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :940 | 浮動地圖關閉 |
| 92 | `#rwBody` | `floatmap.body` | `floatmap.window` | P0 | 已核對存在 | R0.1 一列多個元素：每個元素各一個 key（R1） | :940 | 浮動地圖內容 |
| 93 | `#rwSvg` | `floatmap.svg` | — | — | — | 新 key（R0.1 沒有這個元素） | :940 | 浮動地圖的 SVG 畫布 |
