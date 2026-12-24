# 基本網站更新紀錄（架構修正期間）

交接：HANDOFF_BASIC_UPDATES_V2（2026-11-23）。這條工作線只改資料檔和文字，不碰 `src/index.html` 的程式、`registry/`、`tools/check_refs*`、`tests/fixed_links.json`、`tests/baseline_capture.js`／`baseline_compare.js`、JourneyMap 相關檔案和身份類資料。

## 上線紀錄

推 main 之前的固定檢查（2026-12-02 起）：當天的更新紀錄摘要要和詳細項目一起寫（站長「跨日就要有摘要」）；`tests/smoke.py` 會跑 `tools/changelog_sum_check.py`，連今天也檢查。

每次 cheng 說「上線」、合併到 main 後加一行。

| 日期 | 上線後的 main commit | 改了哪些檔案 | baseline_compare 改變的面板數 | 有沒有碰到第 3 節的範圍 | 7 個檔案和 bd073255 | recipes.js 列數 | NPC 數（第 1／2／3 層） |
|---|---|---|---|---|---|---|---|
| 2026-11-24（台灣） | `4d3e09745e3db7287e9fe453eea35ea207ca5248`（bd07325 快轉；34b86f4＋4d3e097）；交接紀錄 `f2fd057ae39ed2a680f4a163c5d57e4582a6d46c` | tools/build_recipes.py→recipes.js、tools/build_npcs.py→npcs.js、zhnames.js、gameinfo.js、sets.js、data23.js、changelog.js、CLAUDE.md、docs/BASIC_UPDATES_LOG.md、index.html、build/registry_report.md、tests/baseline/panels.json、transfer.json | 164（新 53）；剩 3 筆 E5（見下） | 沒有 | 相同（2026-11-24 對 f2fd057 補查） | 315→354 | 82／44／66 → 82／53／66 |
| 2026-11-24（台灣）17:20 | `02a34a15775cfde97eed7ea28a5dff4e22045d12`（f2fd057 快轉；afce191＋d28ef03＋02a34a1） | tools/build_recipes.py→recipes.js、data23.js、zhnames.js、gameinfo.js、changelog.js、CLAUDE.md、docs/BASIC_UPDATES_LOG.md、index.html、build/registry_report.md、registry/exceptions.json、tests/baseline/panels.json、transfer.json | 38＋新 6；E5 5 筆 | registry/exceptions.json（cheng 11-24 ④A：刪 `recipe:3\|Refaiter/out:金合歡細繩`，112→111） | 相同（合併後的 02a34a1 實際檢查） | 354→356 | 82／53／66 → 82／53／66 |
| 2026-12-01（台灣）02:15 | `051cab5307a955d21033a420e4c4c2889ada38e4`（94d2c15 快轉；bcb351d＋14d7316＋051cab5） | zhnames.js、events.js、gamestats.js、data.js、data23.js、tools/build_npcs.py→npcs.js、changelog.js、CLAUDE.md、docs/BASIC_UPDATES_LOG.md、index.html、build/registry_report.md、tests/baseline/panels.json、transfer.json | 108；E5 5 筆（同一筆資料換成中文標題） | 沒有 | 7 個檔案對 94d2c15 相同（src/index.html 和 bd073255 的差異是架構工作線在 234d1d2 之後的修改，不是這批） | 356→356 | 82／53／66 → 82／53／66 |
| 2026-12-02（台灣）23:20 | `d91565d91acce6108186cf3062622f9c92baa30d`（main 6015d2b 和工作分支 9577654 的合併提交；main 這段時間有 25 個提交：玩家回報、修復分流地圖 v15、探索地圖還原） | data23.js、sets.js、gamestats.js、events.js、zhnames.js、tools/build_npcs.py→npcs.js、tools/build_recipes.py→recipes.js、changelog.js（衝突：12-01 用 main 的版本、12-02 兩邊合在一起）、CLAUDE.md、docs/BASIC_UPDATES_LOG.md、index.html（重建）、build/registry_report.md、tests/baseline/panels.json、transfer.json | 合併結果對工作分支的基準 IDENTICAL（0 個面板差異）；E5 0 筆（main 9ded530 已更新固定連結） | 沒有 | 7 個檔案合併前後相同（src/index.html 的差異是架構工作線的） | 356→359 | 82／53／66 → 82／53／68 |
| 2026-12-03（台灣）00:30 | `ae8c666`（main 27aaa31 和工作分支 732f8cb 的合併提交；main 這段時間有修復分流地圖 v15.1.0、玩家回報） | tools/changelog_sum_check.py、tests/smoke.py、src/index.html（站長 12/03 特准的 `changelogCard` 一處）、changelog.js（11/27、12/01、12/02 摘要）、CLAUDE.md、docs/BASIC_UPDATES_LOG.md、index.html（衝突：重建） | 合併結果對基準 IDENTICAL；E5 0 筆 | 沒有 | src/index.html 只多 `twToday` 一處（合併後 `git diff origin/main` 確認）；其他 6 個凍結檔案對 main 相同 | 359→359 | 82／53／68 → 82／53／68 |
| 2026-12-04（台灣） | `a6f3ceb`（main f1cbeac 和工作分支 ddecbdc 的合併提交） | data.js、data23.js、zhnames.js、src/index.html（站長 12/03 特准的 `EV_HIDE` 一處）、tests/smoke.py、changelog.js（衝突：12-04 放在 main 的 12-03 上面，兩天的摘要都留）、CLAUDE.md、docs/BASIC_UPDATES_LOG.md、index.html（衝突：重建）、tests/baseline/panels.json、transfer.json | 合併結果 43 筆 E5，和工作分支相同（固定連結存的是舊座標文字，等架構線更新 fixed_links.json）；引用檢查 E1 82／E2 28／E3 1／E9 0；smoke ALL PASSED | 沒有 | src/index.html 只多 `EV_HIDE` 一處（合併後 `git diff origin/main` 確認）；其他 6 個凍結檔案對 main 相同 | 359→359 | 82／53／68 → 82／53／68 |
| 2026-12-21（台灣）02:45 | `3b87116971dabd27151678a689e828318aecf8f1`（dd3b781 快轉；2e034da 合併 main＋3b87116） | events.js、gamestats.js、zhnames.js、data23.js、changelog.js、index.html、build/registry_report.md、本檔 | 22（9 件平衡調整、凶猛手套配方 r|213、6 把武器的 e|／i| 新面板 12） | 否（src/index.html、registry、fixed_links 沒動） | — | 不變 | 不變 |

## in30 A 批（2026-11-23 做、2026-11-24 上線）

- 起點：main `bd07325`
- 改的檔案：`tools/build_recipes.py`→`recipes.js`、`tools/build_npcs.py`→`npcs.js`、`zhnames.js`、`gameinfo.js`、`sets.js`、`data23.js`、`changelog.js`、`CLAUDE.md`、`index.html`（build）、`build/registry_report.md`、`tests/baseline/panels.json`、`tests/baseline/transfer.json`
- `recipes.js`：只加在最後（舊 315 列是新 354 列的前綴，`r|0`～`r|314` 不變）；新的 `r|315`～`r|353`
- `npcs.js`：第 2 層 NPC 從 44 位變 53 位（加在第 2 層陣列最後），新的 `n|n2_44`～`n|n2_52`
- 新支線 `q|f2q7`～`q|f2q9`；新的官網沒有的藥水 `p|g32`、`p|g33`（加在 sets.js potions 最後，`p|g1`～`p|g31` 不變）
- 引用檢查：E1 83、E2 28、E3 1、E9 0（和起點相同），沒有新例外、沒有 stale
- baseline_compare：164 個面板改變（新面板 53），逐一看過；重拍 `panels.json`、`transfer.json`；剩 3 筆 E5：`p|2408`、`p|2410`、`p|2416` 的說明換成遊戲中文（同一筆資料，`fixed_links.json` 存的是舊法文說明，沒有改）
- 碰到第 3 節的範圍：沒有（`baseline_capture.js` 執行時也改寫了 `tests/fixed_links.json` 和 `tests/baseline/fixtures/`，都已還原、沒有提交）

## in30 A 批待決五項（2026-11-24 站長「①A ②A' ③A ④A ⑤B」，2026-11-24 上線，main 02a34a1）

- 起點：main `f2fd057`
- 改的檔案：`tools/build_recipes.py`→`recipes.js`、`data23.js`（SAO23_ITEMS 最後兩件劣質法杖、EXTRA note）、`zhnames.js`、`gameinfo.js`、`changelog.js`、`CLAUDE.md`、`registry/exceptions.json`（只刪 1 筆 stale：`recipe:3|Refaiter/out:金合歡細繩`，站長同意）、`index.html`、`build/registry_report.md`、`tests/baseline/panels.json`、`transfer.json`
- `recipes.js`：`r|309`（廢鐵護符）同一列加材料「廢鐵細繩 ×1」、拿掉 MISS；新增 `r|354`、`r|355`（裝備商人最後）；其他列不變
- 新的遊戲才有裝備 `e|x62`、`e|x63`（SAO23_ITEMS 最後，舊的 x 編號不變）
- 引用檢查：E1 82（少的就是刪掉的那筆例外）、E2 28、E3 1、E9 0；例外 112→111
- baseline_compare：38 個面板改變＋6 個新面板，逐一看過後重拍；E5 5 筆＝原本的 3 種錠＋Bull Horn、Reinforced Skeleton Bone（同一筆資料，標題換成中文）
- 碰到第 3 節的範圍：`registry/exceptions.json`（站長 2026-11-24 同意刪那一筆；沒有新增、沒有核准任何例外）
- 7 個檔案和 bd073255：相同（afce191 實際檢查）
- recipes.js 列數 354→356；NPC 數 82／53／66（不變）
- registry 改動：`registry/exceptions.json` 刪除 `recipe:3|Refaiter/out:金合歡細繩`（E1），例外 112→111；依據：cheng 2026-11-24 ④A（交接 V4 第 0 節確認照常上線）
- E5：5 筆（p|2408、p|2410、p|2416 三種錠的說明，加上 i|Bull Horn、i|Reinforced Skeleton Bone 改成中文標題），fixed_links.json 不改

## 官網／wiki 新內容（2026-11-30 站長「收、D-1 A、D-2 A、D-5 A、D-6 加、D-7 加」，2026-12-01 上線）

- 起點：main `94d2c15`（架構工作線在 234d1d2 之後改了 `src/index.html`、`tests/fixed_links.json` 等 8 個檔，這批沒碰）
- 來源：官網新聞 11/13、11/16、11/29（英／法／繁中版），官網物品圖鑑 115 頁重抓（1,382 件，數值沒變），wiki 11/18～11/30 的 6 筆改動；比對紀錄在 scratchpad `upd1130/`
- 改的檔案：`zhnames.js`（16 個官方中文名＋蛛網護符 1548，`src:"news1129"`）、`events.js`（eqPatch 來源改成 11/29 公告：41 件新的＋11/4 的 3 件保留並在 note 註明）、`gamestats.js`（拿掉 1512 開拓者之靴的截圖數值，值寫進 eqPatch note）、`data.js`（菁英手環、蜘蛛之足的數值和 note；狗頭人之塔 note）、`data23.js`（第 1、2 層神祕護身符數值和 note；牛頭人之塔、死靈法師之墓 note）、`tools/build_npcs.py`→`npcs.js`（第 3 層兩位神祕商人的 note）、`changelog.js`、`CLAUDE.md`、`index.html`、`build/registry_report.md`
- D-6（骷髏之劍）沒有改：網站本來就用 11/4 遊戲截圖的等級 8、傷害 11，wiki 11/21 的改動只是和遊戲一致。11/30 報告寫「沒有遊戲截圖」是我查錯（gamestats 的鍵是小寫英文名），已向站長更正
- 沒有套用：D-3 的 14 件（調整前數值和官網圖鑑對不上）、D-4、網站沒有的 5 件、有遊戲截圖數值的 9 件（等新截圖）、攻擊傷害的調整（eqPatch 只能改數值欄，寫在 note）
- recipes.js 列數 356（不變）；NPC 數 82／53／66（不變）；registry 沒有改
- 引用檢查：E1 82、E2 28、E3 1、E9 0，沒有新例外、沒有 stale
- baseline_compare（對 main 94d2c15 的基準）：108 個面板改變，全部看過，都是這次改的物品、同套裝成員、用到它們的配方／NPC、三個地下城和它們的怪物頁；5 筆 E5（e|1292、i|Asterios's Bracelet、i|Black Shield、goview e|1292、goview r|20）都是同一筆資料換成中文標題，`fixed_links.json` 沒改；已重拍 `panels.json`、`transfer.json`（擷取工具改寫的 fixtures、fixed_links.json 已還原）

## 第 2 版微腐化手環（2026-12-02 站長截圖，2026-12-02 上線）

- 起點：main `6b5e9ef`
- 依據：站長 2026-12-02 22:08 的 4 張截圖（F3 玩家 943.7 / -50 / 490.1 面向東、準星方塊 945, -51, 489；視窗「P3 - 鐵匠 手環 腐化」；提示框 神話 等級 18、技能加速 +5%、防禦 +10、HP -40、耐力恢復 +0.6/秒、微弱腐化套裝；屬性視窗「製作地點：P3 - Forgeron Bracelet Corrompu」）。站長這則訊息只有截圖，是接在「D-4 兩個的座標」後面，照 D-4 的第 2 版微腐化手環處理
- 改的檔案：`data23.js`（SAO23_ITEMS 最後加「微腐化手環 (2)」＝`e|x64`，EXTRA note）、`sets.js`（微弱腐化套裝成員）、`tools/build_npcs.py`→`npcs.js`（NEW23 最後加「P3 - Forgeron Bracelet Corrompu (2)」945,489＝`n3_66`）、`tools/build_recipes.py`→`recipes.js`（新區塊接在最後＝`r|356`，舊的 356 列是前綴）、`events.js`（unmatched 文字）、`changelog.js`、`index.html`、`build/registry_report.md`
- 身份判斷：和官網 1625 說明（「追獵者」vs「桀驁不馴」）和數值不同，照站長 11/18「圖片、數值不一樣就不覆蓋」當成遊戲才有的另一件；1625 不動
- 引用檢查：E1 82、E2 28、E3 1、E9 0，沒有新例外；registry 沒改
- baseline_compare：12 個面板改變（新的 e|x64、i|微腐化手環 (2)、r|356、n|n3_66；套裝成員多一件的 1484／1625／2076／1565；可以拿去製作多一列的三種腐化碎片和 p|2380），E5 仍是 5 筆（11/29 那批的中文標題）；已重拍 panels.json、transfer.json（fixed_links、fixtures 已還原）

## 盜賊系列（2026-12-02 站長截圖，2026-12-02 上線）

- 依據：站長 12/2 22:29～22:35 截圖。希爾諾瓦手環鐵匠（X 561 Z 1364 Y 84，網站 561,1363 差 1 格不改）的盜賊手環＝官網 1624，網站資料本來就對；強盜飾品工坊（「P3 - 製作飾品 強盜」，F3 玩家 1191.0 / 63 / 748.1 面向南，網站 1191,750 不改）的盜賊手環、盜賊戒指、盜賊護符、盜賊手套、竊賊頭套提示框（都是 11/29 公告調整後的值）
- 改的檔案：`data23.js`（SAO23_ITEMS 最後加「盜賊手環 (2)」＝`e|x65`，EXTRA note 寫配方）、`sets.js`（盜賊套裝成員）、`gamestats.js`（2519、1331、2075、1553 改成遊戲數值；2075 的攻擊傷害 2.5 補上）、`events.js`（eqPatch 拿掉 2519、1331、2075：遊戲數值會蓋過公告；44→41 筆）、`changelog.js`
- 同日 22.36 強盜靴子工坊（視窗「P3 - Craft 靴子 強盜」，F3 玩家 1210.0 / 63 / 759.3 面向東、準星方塊 1211, 61, 758）：網站原本沒有這位 → `NEW23` 最後加（1210,759，`n3_67`）、`SHOTS23` 新區塊在最後（`r|357` 強盜之靴＝官網 1528、`r|358` 竊賊之靴＝1529，舊的 357 列是前綴）；gamestats 1528、1529 改用遊戲數值（1529 從 eqPatch 拿掉，41→40 筆）；zhnames 強盜之靴（`src:"shot1202"`）；盜賊套裝加竊賊之靴。recipes.js 357→359，第 3 層 NPC 67→68
- baseline_compare（盜賊系列＋強盜靴子工坊合起來）：19 個面板改變（盜賊系列 7 件、套裝成員多一件的 1554、新配方用到的中型錢袋／強盜金幣 4 頁、強盜飾品工坊 r|225～227、新的 e|x65、i|盜賊手環 (2)、r|357、r|358、n|n3_67），E5 仍是 5 筆；已重拍 panels.json、transfer.json（fixed_links、fixtures 已還原）
- 盜賊手環 (2) 的配方（RARE 5 分鐘 55 珂爾：中型錢袋 8、小錢袋 64、強盜金幣 32）沒有收進配方清單：強盜飾品工坊不是最後一個區塊，插入會移動編號，等架構
- 引用檢查：E1 82、E2 28、E3 1、E9 0，沒有新例外

## 更新紀錄摘要：當天寫、跨日才顯示（2026-12-02～12-03，2026-12-03 上線）

- 站長 2026-12-02「跨日就要有摘要，不是跨日才開始寫」→ `tools/changelog_sum_check.py` 連今天也檢查，`tests/smoke.py` 會跑它（沒寫當天摘要的推送 smoke 會失敗）。
- 站長 2026-12-03「為什麼還沒跨日就顯示摘要」→ **選 A，但後面交給架構線調整**：特准這條工作線改 `src/index.html` 一處（`changelogCard` 的 `twToday`：摘要只在台灣時間那一天結束後顯示，當天顯示「隔日更新摘要」）。這是 7 個凍結檔案之一，**唯一的改動就是這一處**，其他程式沒動。
- 上線：2026-12-03 00:30 main `ae8c666`（合併 worktree 裡 smoke ALL PASSED、基準 IDENTICAL、檢查器 exit 0）；之後檢查器的成功訊息改成分「今天的摘要也已經寫好／今天還沒有詳細項目」（原本沒有當天項目時也寫「今天也已經有摘要」，會誤導）。
- 驗證：Playwright 模擬時鐘 12/2 23:50 顯示「隔日更新摘要」、12/3 00:10 顯示 12/2 摘要；smoke ALL PASSED。

## 傳送點實測座標、隱藏萬聖節地下城（2026-12-04 台灣，2026-12-04 上線）

- 站長 2026-12-03 傳了在網站地圖上實測的傳送點座標表（第 1 層 14、第 2 層 3、第 3 層 7 個），「請直接更新網站傳送點資訊」「3F 起始之鎮名稱改顯示為 起始之鎮(霧之避難所)」。
  - `data.js`：7 個城鎮、7 個地點改座標；伊卡群島 `ika` 加 `tp:"伊卡群島"`（原本不是傳送點）。
  - `data23.js`：第 2 層烏爾巴斯、凱洛爾（城鎮）、凱順聖所 `f2khesun`（加 `tp`）；第 3 層霧之避難所 `f3mistrefuge`（`tp:"起始之鎮"`）、希琳嘉 `f3sylinga`、特里亞格 `f3triyag`（加 `tp`）、阿爾達里亞之樹、尊弗特、懷斯倫、莉薩特。改過的點 `src` 改 `player`，note 寫「傳送點座標：站長 2026-12-03 在網站地圖上實測。原本 X… Z…」，拿掉「位置取自參考互動地圖…」那句。
  - `zhnames.js` places 加 Ika Archipelago＝伊卡群島、Mist Refuge＝起始之鎮（霧之避難所）、Sylinga＝希琳嘉。
  - **烏爾巴斯、凱洛爾沒有標成傳送點**：第 2 層城鎮從來沒有 `tp` 欄位，加了引用檢查報 E9（`SAO23.floors{}.towns[].tp` 沒登記），要改 `tools/check_refs.py`，這條工作線不能動 → 座標已改，note 寫明遊戲傳送選單有它，待架構線登記欄位後再加 `tp`。
  - 連帶影響：NPC／配方面板的「附近」地名依最近的地點算，尊弗特一帶約 25 個面板從「尊弗特 附近」變成「艾勒薩礦坑 附近」（尊弗特的點往南移約 100 格）；廢鐵飾品工坊改成「凱順聖所 附近」。
- 站長 2026-12-03「移除萬聖節地下城」→「地下城可以先用隱藏的嗎」：**特准改 `src/index.html` 一處**：`renderDungeons` 前加 `EV_HIDE=new Set(["souls"])`，地下城分頁不列。資料留在 `events.js`（直接刪會讓例外清單 3 筆 events.js 的 E1 變 stale、`tests/check_refs_test.py` 也讀 `dungeons[0]`）；物品面板的連結照樣打得開。要恢復＝從 `EV_HIDE` 拿掉。
- `tests/smoke.py`：傳送點 13→14（地標 6→7）、哈娜卡座標、地下城 6→5 並改用 `__detail('d','souls')` 檢查活動面板內容。
- 驗證：smoke ALL PASSED；G5 288 筆差異逐類對過（座標 16、伊卡群島中文名、「附近」地名約 25 個）後重拍 panels.json／transfer.json（s|f2tarancave 那次擷取不穩，改回舊值）；剩 43 筆 E5＝`tests/fixed_links.json` 存的舊座標和舊「附近」地名，這條工作線不能改，等架構線更新；引用檢查 E1 82／E2 28／E3 1／E9 0。

## main 維護：a6f3ceb 的三項 Gate 失敗（2026-12-04，GPT 裁定、站長交接，分支 `claude/main-fix-a6f3ceb`）

- 上線：站長 2026-12-04「上線」，main 從 a6f3ceb 快轉到 `9f1b9f6`（分支 CI run 47375162188 全部 success；合併前檢查快轉、乾淨 worktree、7 個凍結檔案未變、main 未變動）。
- 證據：JMFIX_PAGE_IMPL_v4.zip（sha256 5eb07462…390aa）；main CI run 47299621834 G5 43、jm_fix_test 11 FAILED、jm_fix_v15 7 FAILED，本機 G5 46。
- jm_fix 二分（只跑這兩支）：c616be7 PASS／bf7d9c3 PASS／d77d789（7ac4df1 的上一個）PASS／**7ac4df1 FAIL（11、7）**。7ac4df1＝探索地圖合併 R0040，只改 `tiles/` 2617 個檔、`floor1_jm.jpg`、`jmmeta.js`。
- 第一個受影響的案例 v13（mp6）：shown／site 兩邊都是 0,0 0,2 1,-1 1,2；common 兩邊都空；excl 從 [] 變成 [donor 0,3 n 53 med 46.92 bad 35]。網站第 3 層地圖各格已探索區塊 d77d789→7ac4df1：0,3 17→53、1,3 22→48、0,0 864→928、0,2 792→961、-1,1 6→159、-1,2 1→32（第 3 層總數 6613→7425）。原因：測試的前提「0,3、1,3 不到 NMIN 30」被新地圖推翻，頁面照規格判斷 0,3 並排除。修復程式（src/index.html）沒改。
- 修法（修素材）：兩支測試改讀 d77d789 的固定快照 `tests/jm_fix_snapshot/`（見 CLAUDE.md 檔案表），預期值、參考模型、頁面程式都沒改。結果：jm_fix_test ALL PASSED、jm_fix_v15 ALL PASSED。
- G5：43 筆 E5 逐筆對照 12-04 已核准的傳送點改動，只改 `tests/fixed_links.json` 這 43 筆的 `expect`（其他欄位、其他 1478 筆不動，程式檢查過）：座標／名稱 16 筆（11 個城鎮和地點座標、伊卡群島名稱、凱順聖所和懷斯倫的座標來源）；第 3 層「尊弗特 附近」→「艾勒薩礦坑 附近」22 筆（尊弗特從 932,609 移到 912,706，這些 NPC 離新點 101～108 格、離艾勒薩礦坑 93～101 格）；第 2 層廢鐵飾品「X 238…」→「凱順聖所 附近」5 筆（凱順聖所加了 tp 才成為候選，距離 274 格 ≤ 400）。改完 G5 IDENTICAL。
- CI 43 vs 本機 46：用 ID 取差集，本機多 `PANEL s|wolf`、`s|nenuphars`、`s|guild`，其他 43 筆相同。把 `tiles/f1jm_under/content.png` 暫時移開跑 G5，得到的 3 個雜湊和本機 log 逐字相同（390d3795／329c4d37／7b5c7b93）：`underNear` 在 content.png 還沒載入或讀取失敗時一律回傳 true，這三個本來沒有「查看地下／室內」按鈕的地點就多出按鈕。所以本機是 content.png 沒載入到（檔案缺少、讀取失敗或時序），不是資料差異；c616be7 時本機已經有這 3 筆。沒有改程式或基準。
- jm_fix_test v13「images with pieces left out」那一項：CI 明細（ci_main/failed.log 第 991 行）也有 joins、login，只是排在最後（CI own03、donor、login、joins；本機 joins、own03、login、donor）；排序後兩邊完全相同（donor 6 張、joins、login 各 day/0,-1、own03 day/0,3），差別只是印出的順序。

## 官網／wiki 新內容：12/12 平衡調整、聖誕武器（2026-12-20 站長「整理兩批草案」，2026-12-21 上線，main 3b87116）

唯讀查（2026-12-20）：官網圖鑑 125 頁 1,382 件和 11/30 逐筆相同；wiki 11/30 以後只有 Rules 頁和 Geldorack 隱藏按鈕截圖（不是遊戲資料）；新聞 8 篇（12/09～12/17）。

- **第一批：12/12 公告〈The Christmas event has arrived in Aincrad〉的「12 月 4 日以來的平衡調整」**（10 件第 3 層物品＋1 個技能）：9 件調整前數值和官網圖鑑一致，寫進 `events.js` eqPatch（2074、1527、1544、2522、1326、1564、1469、2068、2514），每件 note 寫明來源是 12/12 那篇；攻擊傷害（凶猛手套 10→5、哥布林護符 8→5、狼牙小刀 10→5）只能寫 note。站長 2026-12-20 選「照公告改」：`gamestats.js` 拿掉 2074、1527（截圖是調整前的數值）。1544、2522、2074、1527 在 11/29 公告也調過：12/12 寫的調整前數值是官網圖鑑的值，12/12 有提到的數值照 12/12，只有 11/29 改的數值維持 11/29（note 寫明）。古林催化器（官網圖鑑沒有）、薩滿技能天罰寫在 `unmatched`。`zhnames.js` 新收哥布林護符 1326、哥布林手套 2068、哥布林戒指 2514（`src:"news1212"`，繁中公告的名稱）。
- **第二批：聖誕武器**（站長 2026-12-20「建立裝備條目」）：6 把職業武器放在 `SAO23_ITEMS` 最後（e|x66～x71），標題用英文（繁中公告也沒翻），說明用繁中公告的句子，稀有度公告沒寫（留空）。攻擊傷害用 12/15、12/16 公告的武器本身數值（12/14 的值寫在 EXTRA note）。霰彈槍 Corrupted Frost 放「弩」（站長選）。禮物發射器（所有職業）沒有適合的分類，不建條目（站長選），寫在 6 把武器的 note。
- **這次不放**（站長 2026-12-20）：沉沒地城、聖誕團隊副本、3 個冰雪魔物區、鑰匙兌換（活動地下城頁的程式照萬聖節寫死，交給架構線）；13 件聖誕消耗品（道具分頁的自動分類會把寒霜藥水、兩種糖果分錯）。

## 第 1 層 NPC 實測座標（2026-12-22 站長實測，2026-12-23 GPT v2 複審條件式 PASS）

- 站長在 G2-B 第一批身分裁決時實測，確認座標是 NPC 站的位置。新來源 `player`（`tools/build_npcs.py` 的 `PLAYER`）：森靈飾品 1538,3525→1537,3525；礦坑考古學家 4280,3891→4280,3887；收購商 Local Lumberjack 2467,4320（座標本來就相同，只改來源）。
- v1 把樵夫的實測套到測試版的 `Lumberjack`，GPT 判 FAIL；站長裁決是 `Local Lumberjack`，測試版那筆不動。
- 站長特准改 `src/index.html` 一行（NPC 面板的資料來源加 `player`，後面接 `SAO_NPC_CALC` 的補充說明）。日期 2026-12-22 寫死在程式裡，`PLAYER` 有 assert 擋其他日期。
- 站長核准 `tests/fixed_links.json` 只改 `entity:n|n1_63` 一筆；`tests/baseline/panels.json` 只更新 9 個鍵；`tests/smoke.py` 寫死的森靈飾品座標跟著改。

## 待架構處理

- **第 2 層城鎮的傳送點欄位（站長 2026-12-04「傳送點交給架構線」）**：烏爾巴斯（`urbus`）、凱洛爾（`f2west`）在遊戲傳送選單上，但 `SAO23.floors{}.towns[].tp` 沒有登記在 `tools/check_refs.py` 的 COVERAGE（加了報 E9）。座標已改成站長 2026-12-03 實測值，note 寫明。架構線登記欄位後，基本更新線補 `tp:"烏爾巴斯"`／`tp:"凱洛爾"`，並把 note 裡「地圖上還沒標成傳送點」那句拿掉。

- **更新紀錄摘要的顯示規則（站長 2026-12-03「後面交給架構線調整」）**：這條工作線先在 `src/index.html` 的 `changelogCard` 加了 `twToday`（`new Date(Date.now()+8*3600e3)` 算台灣日期；`sm=CLM==="sum"&&d<twToday&&SUM[d]`，`wait=CLM==="sum"&&!sm&&k===0`）。架構線接手時可以改成自己的做法（例如把台灣日期判斷抽成共用函式、加進 smoke 的時鐘測試），條件是：當天寫好的摘要要到台灣 0 點才顯示，跨日那一刻就要顯示。

- **第 3 層同名的 NPC（D6 B14／C8 類）**：兩位「P3 - Forgeron Bracelet Corrompu」（紫水晶礦坑 890,397 做 1625；艾勒薩礦坑地下 945,489 做微腐化手環 (2)），網站內部名稱用「 (2)」區分、畫面顯示同名。兩件物品的遊戲取得途徑都寫同一個名字，沒有加 gameinfo，免得連錯工坊。

- eqPatch 只有一個公告來源、只能改數值欄（不能改攻擊傷害），而且遊戲截圖數值（gamestats）會蓋過它：11/29 公告的 9 件截圖物品、5 件攻擊傷害調整只寫在 note。要支援多篇公告或公告蓋過截圖，要改程式。

- **同一層有同名的 NPC（D6 B14／C8 類）**：第 2 層「第 2 層 - 烏爾巴斯鐵匠」和「第 2 層 - 烏爾巴斯鐵匠 (2)」（in30 A 批，已在 main 4d3e097）。遊戲裡兩位的視窗標題相同（一位做鋁土礦錠、不純黑瑪瑙錠，約 X 76 Z -427；另一位只做純淨黑瑪瑙錠，約 X 109 Z -412），網站內部名稱用「 (2)」區分，畫面顯示同名；物品取得途徑「製作地點：第2層-烏爾巴斯鐵匠」只能連到第一位，純淨黑瑪瑙錠的製作地點寫在 note。沒有合併也沒有指定。原本第 3 層的 Equipment Merchant ×2、Consumables Merchant ×2、符文工匠 ×2 不變。

- 第 2、3 層支線沒有 NPC／座標欄位（`SAO23.floors{}.quests[]` 只登記 title、d、en、steps、xp、money、src、date）：in30 三個支線的接任務 NPC 先寫在 `data23.js` 註解（歐利克斯 約 X 90 Z -389、德雷爾 約 X 69 Z -343、暮風 沒有座標）。
- 收購清單只支援第 1 層：當地樵夫（相思木板 13、金合歡粉末 28）、當地礦工（鋁土礦錠 21、不純黑瑪瑙錠 70、純淨黑瑪瑙錠 250）、瑪羅姆收購商（骨髓粉末 7）、凱洛爾收購商（泥土羽毛 7）寫在 gameinfo note。
- `tests/fixed_links.json` 的 3 筆 E5（見上）要不要更新。
- **D6 V0.14 要對齊的數字（金合歡細繩的例外刪除、加中文名之後；交接 V4 第 5 節）**。以下是這批 baseline_compare 和面板文字比對的實際結果（工作分支 afce191 對 main f2fd057）：
  - §3.9 例外表和 B20：`recipe:3|Refaiter/out:金合歡細繩` 已經不在 exceptions.json（111 筆；B20 追蹤的例外少一筆）。引用檢查把 `r|221` 的產出算成「解析得到」（經 zhnames 的中文名對到 2374），E1 83→82。
  - §2.4「沒有掛在任何道具面板的 16 列」：**網站畫面上 `r|221` 仍然沒有掛到 2374**。`r|221` 的配方面板文字和上線前完全相同（沒有「道具資料」「查看圖鑑」），2374 的道具面板「製作方式」也只列第 2 層材料重塑師（`r|337`），沒有第 3 層 Refaiter。原因：那一列的官網 id 欄位仍是 null，網站的配方↔道具連結看 id，不看中文名；引用檢查則會用中文名解析。所以「16 列→15 列」只在引用檢查成立，畫面上仍是 16 列，要不要補 id 是架構（D6／R0.6）的判斷。
  - B3／B5 的預期面板：2374 的道具面板只有標題從「Ficelle d'Acacia」改成「金合歡細繩」（法文名移到副標），沒有多出「查看配方」或取得方式；`r|337` 的配方面板同樣只改標題。基準比對裡這兩個面板屬於這批 38 個改變的面板。
- 配方列要插在已上線的 NPC 區塊中間的（2026-12-02 補）：第 3 層強盜飾品工坊（Accessories Bandit Blacksmith）的「盜賊手環 (2)」（e|x65）：RARE 5 分鐘 55 珂爾，中型錢袋 8、小錢袋 64、強盜金幣 32。第 3 層希爾諾瓦手環鐵匠（P3 - Craft Bracelets de Sylnovar，X 561 Z 1363～1364 Y 84，站長 12/2 22:29 截圖再確認位置）的第 8 種「盜賊手環」＝官網 1624（提示框 等級 15、防禦 +3、HP +10、耐力恢復 +0.15/秒、說明「堅韌的手環…」、紫水晶套裝，和網站現有資料相同）：RARE 5 分鐘 30 珂爾，紫色蜘蛛屍骸 64、紫水晶碎片 8、鐵錠 16（前兩個材料網站還沒有物品，in28 第 2 堆的直譯材料名）。
- 配方列要插在已上線的 NPC 區塊中間的：材料重塑師的廢鐵細繩（COMMON 1 分鐘 15 珂爾：鐵礦 2、廢鐵碎片 4、蛛絲 4）、鍊金術師助手的品質凶猛強化劑 II（RARE 1 分鐘 15 珂爾：強化骷髏骨 12、阿爾巴爾之牙 2、公牛角 4、琥珀萼片 8）。`r|N` 依陣列順序，插入會移動後面的編號，等架構的配方編號方案。

- **聖誕活動（站長 2026-12-20「交給架構線，這次不放」）**：`evDgDetail` 的標題寫死成萬聖節（「三個惡魔區」「免費抽轉蛋的流程」「Halloween Forge」），`d.loop`、`d.forge`、`d.soon` 少一個就會出錯。要放的資料：沉沒地城（簡單＝第 1 層等級、沒有戰利品；入門 ×2、困難 ×3）、聖誕團隊副本（背教者 Nicolas，4 人、30 分鐘，簡單→中等→困難依序解鎖）、鑰匙（第 1 層聖誕老人的鍛造坊，熊人之牙＋雪怪毛皮＋冰封樹皮／雪原公羊羊毛＋冰凍奇比碎片＋冰封指揮官徽章）、3 個冰雪魔物區（2984 29 4334 熊人／雪原公羊／Krampus；2649 38 2074 雪怪／冰凍奇比／霜之巨像·弗里瑪；392 29 2243 冰封樹人／掠奪者指揮官／納努克）、聖誕哥布林和黃金哥布林、小弗里瑪卷軸。來源：12/10、12/12、12/13 官方新聞。活動 12/31 結束。
- **13 件聖誕消耗品（站長 2026-12-20「這次不放消耗品」）**：PR 假條目的分類依英文名判斷（`/potion/`→藥水、`/candy/`→萬聖節），寒霜藥水會變耐力藥水、活力拐杖糖和電流糖果會變萬聖節。名稱和效果在 12/10 新聞〈Christmas in Aincrad: the complete guide〉（中文版有官方中文名）。
- **沒有適合分類的武器**：霰彈槍（先放「弩」）、所有職業可用的活動火箭筒「聖誕老人的禮物發射器」（沒有建條目）。
- **礦坑考古學家和礦坑收購商是同一位（站長 2026-12-23）**：`Mine Archaeologist`（n1_78，其他 NPC）和 `Geldorak Mine Dungeon - Loot Buyer`（n1_6，收購商，回收磨損皮革 5）座標都是 4280,3887，地圖標記完全重疊；只有考古學家的面板註明是同一位。整併會讓 NPC ID 位移，所以這次沒有做。
- **第 1 層收購商 Local Lumberjack 的中文名「當地樵夫」（站長 2026-12-23 這次先不加）**：引用檢查不分大小寫，會和第 3 層的 `Local lumberjack` 混在一起（新的 E2）。現在搜尋「樵夫」在第 1 層找不到他。
- **`player` 來源的日期寫死 2026-12-22**：之後有其他日期的實測座標，要改 `src/index.html` 才能顯示正確日期。
