# W2-A 第三批規格：協作區和修復分流地圖的 32 個元件加上穩定識別 `data-ui`（v2）

- 版本：v2（2026-12-19）
- 狀態：**草案，等 GPT 差異複審、站長核准**。核准前不開分支、不 commit、不改 repo 裡的正式檔案。
- **v2 和 v1 的差異**（v1 SHA-256 `a69d9b69c1536c94251a01676a095d8da70d897412e8f6906f9b1e53a3cdb62e`）：
  - 只修 GPT v1 審查的必改項 **M01**（C5 的生效判定）：§4.2 最後一點、§5.3 第 4 點、§5.4 C5、§5.6 反例表（加 N9～N12）、§10、§11、§12 的相關列。
  - 把站長已經做的 **D-C3＝A** 寫成定案：本段、§0.3、§1.2、§8、§9（原本寫「待確認」）。
  - 其他章節、附錄 A v1、附錄 B v1、Gate 腳本（`run_gates_b3_v1.sh` 等）都沒有改；GPT 已經判 PASS 的部分不重審。
  - GPT 的 4 項非阻擋建議 N01～N04 這一版**沒有處理**（GPT 建議 v2 只處理 M01），列在 §13。
- 範圍依據：站長 2026-12-19 決定 D-C1＝A（「選 A 開始寫規格」），大綱 `W2A_第三批_起點盤點與規格大綱_v1.md`（SHA-256 `819531c3…5ad5`）。大綱暫定 36 個；站長 2026-12-19 決定 D-C3＝A（「件數欄位不收，照建議 32 個」，決定紀錄 `W2A_第三批_站長決定_DC3_v1.md`，SHA-256 `4dd0199b5724f6b898d0e1a281f38ea8670e2f779aa3a96c7d0fe956633bed37`），定案 **32 個**（§1.2）。
- 基準：**BASE_SHA＝main `a3db45617085d62790624cf8586da12ebff7aeda`**（第二批 PR #9 合併後；網站有 142 個 `data-ui`）。
- 沿用、不改的規則：
  - 命名規則 v4.1（`docs/uiinv/r0.2/UIINV_R0.2_C_命名規則_v4.1.md`）：**這一批不改命名規則**。`persist:jmfix` 是 §9 既有的 `persist:<觸發>` 寫法，只是新的觸發名稱。
  - 第二批規格 v2 的做法：錨點＋插入字串、只用屬性形式、不能用 `dataset.ui`、G5 fixtures、樓層和分頁的實際狀態、操作的生效檢查、「同一個節點」、Gate 一律條件判斷、Git 輸出先存變數（N03）。
- 附件（審查包 `2_附錄/`）：

| 檔案 | 內容 | SHA-256 |
|---|---|---|
| `W2A_第三批_附錄A_對照表_v1.md` | 32 個元件的 key、依據、由來，和沒有收的元件 | `7f9f06995cec4670440c0431dd348ff7d14088816893033f7a19002d846566b3` |
| `W2A_第三批_附錄B_完整清單_v1.json` | **核准對象**：第二批核准版 142 筆（逐字不變）＋第三批 32 筆＝174 筆。實作時存成 `tests/ui_keys.json`，必須逐位元組相同 | `07a1faa0fe22693b3406717d6002346d1e40c942bf258502b744162470582d90` |

## 0. 範圍

### 0.1 這一批要做的事

1. 在 32 個元素加上 `data-ui="<key>"`（附錄 A §4）。這 32 個都寫在樣板字串裡（`buildFormReport`、`collabHead`、`feedbackHTML`、`buildJmFix`、`JF_STEPS`）。
2. `tests/ui_keys.json` 換成 174 筆的完整清單。
3. `tests/ui_keys_test.js` 改成第三批的版本（§5）。
4. CLAUDE.md 的 `data-ui` 那一列更新數字和第三批規格的位置。

### 0.2 不做的事

| 不做 | 歸屬 |
|---|---|
| 資料的永久 ID、`data-go`、`data-goview`、`data-key`、`data-d6`、`tests/fixed_links.json` | W1、W2-B、W3 |
| 資料檔、`registry/`、`tools/check_refs.py` | W1 |
| 畫面、文字、版面、行為 | 不在 W2-A 的範圍 |
| 重拍 G5 基準、改 `tests/site_audit.js`、改 `tests/smoke.py`、改 `tests/baseline_capture.js` | 不做 |
| 大綱的 G3～G5、步驟卡片、打包工具的動態元件、4 個件數 | 第四批以後或不收（§9、附錄 A §3） |
| 第一、二批的 142 個宣告 | **原封不動**（G-C2 檢查） |

實作時如果發現非得動到上表任何一項，就停下來回報站長。

### 0.3 站長的決定

| # | 決定 | 時間 |
|---|---|---|
| D-C1 | A：G2「只建一次的區塊」（協作區、修復分流地圖） | 2026-12-19 |
| D-C3 | A：4 個件數不收，第三批 32 個（§1.2） | 2026-12-19 |

大綱的 D-C2 只有選 C 時才需要，站長選 A，所以不用決定。

## 1. 第三批的 32 個元件

### 1.1 選法

- 大綱 §2.3 的 36 個候選（協作區 24、修復分流地圖 12），扣掉 4 個件數（§1.2），剩 **32 個**：協作區 20、修復分流地圖 12。
- 標籤種類（從基準原始碼的插入點往前找標籤名）：`div` 17、`a` 5（2 個子分頁、`#formGo`、`#ideaGo`、回報網站問題）、`article` 2（`#qCard`、`#ideaQ`）、`details` 2（`#jmHow`、`#jfRestore`）、`input` 2（`#jmDir`、`#jmFixDir`）、`span` 2（`#jmDl`、`#jmFixDl`）、`label` 1（`#jmPick`）、`aside` 1（`#jfSide`）。完整清單見附錄 A §4。
- 有 3 個沒有 id：2 個子分頁 `.csub a[data-sub="data"|"feedback"]`、「🐞 回報網站問題」`#rFeed a[href*="template=5-bug.yml"]`。選擇器用屬性，不用文字或順序（命名規則 §6）。
- 每個錨點在 `src/index.html` 剛好出現 1 次，插入點後面還沒有 `data-ui`（`build_b3.py` 有檢查）。

### 1.2 大綱的 36 個為什麼變 32 個（D-C3，站長已決定 A）

| 不收 | 原因 |
|---|---|
| `#qC`（處理中的回報件數）、`#doneC`（已收錄件數）、`#ideaC`（玩家建議件數）、`#fbC`（GitHub 問題件數） | ① 都是只有一段數字的 `<span>`。第二批時站長 D-B1 決定「只收控制項和容器」，同樣是件數的 `#cMon`、`#cEq` 等 9 個當時沒收；第三批照同一個原則。② `#doneC` 所在的那一行 `<span class="c" id="doneC"></span></h4><div id="doneL">` 和舊流程 `buildReport` 逐字相同。`#doneL` 只能靠前文（`14 天。</div></article>`）找到唯一錨點，而前文會經過 `#doneC` 的標籤；如果 `#doneC` 也插入 `data-ui`，`#doneL` 的錨點在實作後就對不上了。 |

站長 2026-12-19 18:16 選 A（「件數欄位不收，照建議 32 個」）。當時提給站長的其他選項：B＝收 3 個、`#doneC` 不收（35 個，和第二批原則不一致）；C＝4 個都收（要改錨點機制或 `buildReport`，超出 W2-A 範圍）。這份規格、附錄 B、模擬實作和所有實測都是照 A（32 個）做的。

### 1.3 只涵蓋「表單流程」

- 協作區只有在 `formcfg.js` 有表單網址（`FORM_PREFILL`）時才走 `buildFormReport`；G5 fixtures 和正式網站都有。沒有網址時走舊的 GitHub 流程 `buildReport`，那條路有另一組元素（`#rf_*`，以及它自己的 `#doneL`、`#doneC`），**第三批不標**。
- 所以，如果之後 `formcfg.js` 被清空，協作區的 20 個 key 在網站上會是 0 個。這不會讓 smoke 失敗（smoke 只跑靜態檢查）；`tests/ui_keys_test.js` 用 G5 fixtures，不受正式 `formcfg.js` 影響。

## 2. 命名（不改命名規則 v4.1）

### 2.1 取名方式

沒有新的取名規則，只用第二批規格 §2.1 的 R1（R0.1 一列寫了好幾個元素：每個元素各一個 key，往下多一段說明它是什麼）。由來統計見附錄 A §1：和 R0.1 相同 15、R1 5、和附錄 A2 提案相同 11、新 key 1。

R1 的 5 個：

| 元素 | key | R0.1 那一列 |
|---|---|---|
| `.csub a[data-sub="data"]` | `report.subtabs.data` | `report.subtabs`（兩個子分頁） |
| `.csub a[data-sub="feedback"]` | `report.subtabs.feedback` | 同上 |
| `#rFeed` | `report.feedback.panel.body` | `report.feedback.panel`（`#rFeedW`，內層 `#rFeed`） |
| `#qL` | `report.queue.list.items` | `report.queue.list`（`#qCard`、`#qC`、`#qL`） |
| `#jmDir` | `report.jmpack.folder-picker.input` | `report.jmpack.folder-picker`（`#jmPick`、`#jmDir`） |

R0.1 一列裡的主元素（`#rFeedW`、`#qCard`、`#jmPick`）用 R0.1 的 key。

### 2.2 附錄 A2 的錯誤

第一批附錄 A2（`docs/uiinv/r0.2/W2A_附錄A_R0.2清冊對照_v3.md`）替修復分流地圖補了提案。對照原始碼後，有 3 列的說明不對：

| 元素 | A2 寫的 | 實際（基準 `a3db4561`） | 處理 |
|---|---|---|---|
| `#jfLeft` | `jmfix.layout.steps`「左欄（步驟卡片）」 | 第 6 步「進遊戲確認」裡的提示框，`jfRender` 在「還有未處理項目」時顯示（`:3979`；顯示和文字在 `:4023`）。步驟卡片的外框是 `.jmhow.jfsteps`，沒有 id | 改用新 key **`jmfix.left-note`**；`jmfix.layout.steps` 不用 |
| `#jfKept` | 「待放入的批次」 | 已經放好、網站核對過的批次和驗收清單（`jfRender` 寫入 `.jfbatch`，`:4019～4022`） | key 照 A2 `jmfix.kept`，說明改正 |
| `#jfReset` | 「重新開始」 | 「本頁步驟已重設，請重新選取 mp…」的提示（`:4067`；`jfWire` 在這個瀏覽器有核對紀錄時顯示，`:4030`） | key 照 A2 `jmfix.reset`，說明改正 |

A2 是第一批的審查附件，這一批不改它；正確說明寫在附錄 A §4 和附錄 B 的 `note`。

### 2.3 樓層後綴

32 個都不加。依第二批規格 §2.3 的判斷表：協作區和修復分流地圖每一層用同一份元件、同一套程式（切樓層時只是 `#formGo` 的網址換成那一層），不是「程式限定某幾層」。測試在第 1、2、3 層都檢查。

### 2.4 生命週期

| 生命週期 | 數量 | 觸發 | 證據 |
|---|---|---|---|
| `persist:report` | 20 | 第一次進協作區（`#report` 或 `#feedback`，網站的 view 都是 `report`） | `renderReport` → `if(!rBuilt)buildFormReport()`（`:4088`），`buildFormReport` 結尾 `rBuilt=true`（`:3942`） |
| `persist:jmfix` | 12 | 第一次進修復分流地圖（`#jmfix`） | `renderJmFix` → `if(!jfBuilt){jfFontUp();buildJmFix()}`（`:4086`），`buildJmFix` 結尾 `jfBuilt=true`（`:4074`） |

- 觸發前 0 個，觸發後一直是 1 個，和第一批 `report.jmpack.card` 相同。
- 手機（390 寬）也一樣：修復分流地圖整頁 `.pconly`、打包卡片也是 `.pconly`，看不到但元素在 DOM 裡（實測 §12）。
- 不可重複（`multi: false`），不會碰到 N13。

## 3. 寫法

- 錨點＋插入字串，插在錨點後面。29 個錨點是 `id="<id>"`；3 個沒有 id 的：
  - `data-sub="data"`、`data-sub="feedback"`（`collabHead`，`:2730`）；
  - `href="${GH_ISSUES}/new?template=5-bug.yml"`（`feedbackHTML`，`:2737`；錨點是原始碼的樣板字串原文）。
- `#doneL`：表單流程（`:3939`）和舊流程（`:2707`）的 `<span class="c" id="doneC"></span></h4><div id="doneL">` 逐字相同，所以錨點帶前文：

  ```
  14 天。</div></article>⏎  <article class="bcard"><h4 class="sec">已收錄 <span class="c" id="doneC"></span></h4><div id="doneL"
  ```

  （⏎＝一個換行字元 LF，後面兩個空白）。舊流程那一行前面是 `在 GitHub 看全部待審核回報 ↗</a></article>`，不會對到。
- 32 個都是屬性形式，沒有新的 `setAttribute`。完整清單 174 筆＝屬性 172、`setAttribute` 2（都是第一批的）。
- 32 個插入字串合計 **970 bytes**（未壓縮）。
- 修復分流地圖的 7 個元素寫在 `JF_STEPS` 傳給 `jfStep` 的 `btns`、`after` 字串裡（`#jmFixDir`、`#jmFixDl`、`#jmFixNote`、`#jmFixOut`、`#jfLeft`、`#jmFixList`、`#jfKept`）。這些是字面字串，不是用 `${n}` 拼的，符合命名規則 §9；`jfStep` 本身產生的 `#jfS${n}` 等不標（附錄 A §3）。

## 4. 這些元素不會被程式重建（原始碼證據＋實測）

### 4.1 原始碼（基準 `a3db4561`）

| 檢查 | 結果 |
|---|---|
| 整個檔案的 `cloneNode`、`importNode`、`replaceWith` | 0 次 |
| `outerHTML` | 只有 `:4223`（地下圖片的佔位），不在這兩頁 |
| `replaceChildren` | 只有 `:3709`，對象是打包工具預覽視窗裡的 `box`（選了資料夾才出現），不是這 32 個也不是它們的上層 |
| `insertAdjacentHTML` | 只有 `:3940`：暫停收件（`COLLAB_PAUSE`）時，在 `#jmPick` 的上層 `.jmtools` **前面**加一段提示（`beforebegin`），不換掉任何元素 |
| 整段重建 | 協作區的外框 `#rWrap` 只在 `buildFormReport`（`:3893`）寫一次 `innerHTML`，之後有 `rBuilt` 擋住；修復分流地圖的 `#jfWrap` 只在 `buildJmFix`（`:4036`）寫一次，之後有 `jfBuilt` 擋住 |
| 直接改寫內容的（32 個和它們有 id 的上層） | 只改**元素自己的內容**：`#doneL`(`:4091`)、`#ideaL`(`:3875`)、`#jmDl`、`#jmDlNote`、`#jmOut`（打包工具各狀態）、`#jmFixOut`(`:3332`)、`#jmFixNote`(`:3333`)、`#jmFixDl`（`:3333` 等）、`#jmFixList`(`:3376`)、`#jfKept`（`jfRender` 的 `K.innerHTML`）、`#qL`(`:2761`)、`#fbL`(`:3876`)、`#jmFixState`（`textContent`）。`data-ui` 在元素自己身上，不受影響 |
| 會**搬動**元素的程式 | `jfRender`（`:4015`）：`#jmFixNote`、`#jmFixOut` 依狀態用 `appendChild` 搬到第 2／4／5 步的 `#jfSlot<n>`。搬的是同一個節點，`data-ui` 跟著走 |

### 4.2 實測

- 第三批的測試把「同一個節點」的檢查**擴大到 persist 的元素**（§5.3）：觸發後第一次出現時記下節點，之後每個檢查點都要是那一個。這在 cand、base 兩種模式都做，所以基準網站也照樣檢查 32 個元素沒有被換掉。
- 大綱的探測（`probe.js`）已經確認 36 個在 13 次進出頁面、換寬度後都是同一個節點。
- 搬動那條路，大綱原本以為跑不到（G5 沒有玩家的 JourneyMap）；實際上選一個**圖檔壞掉的資料夾**，`jfRender` 就把結果區從第 4 步搬到第 2 步。正式測試用暫存資料夾做這一步（§5.4 C5），也確認搬完還是同一個節點。
- **v2 更正**（GPT M01）：v1 寫「分析會失敗」不正確。實測（`probe_c5.js`，輸出 `probe_c5_output.txt`）：
  - 選完資料夾的當下（分析中），`jfRender` **就已經**把兩個元素搬到第 2 步，`#jmFixOut` 是「找到 1 個世界資料夾，正在確認各是第幾層…」，`#jmFixDir` 是 disabled，狀態 `work`。所以只看「搬到第 2 步、內容不是空的」分不出分析有沒有結束。
  - 約 0.5 秒後分析結束：狀態 `idle`、`#jmFixDir` 可以再按、`window.__jmFix.result` 是 `done_left`（有未處理的項目），第 2 步的狀態文字 `#jfT2` 是「分析完成：有未處理的項目」，`#jmFixOut` 列出 `Triggers_uitest`「認不出是哪一層」「不處理」。之後 6 秒內不再變。
  - 這是網站本來的行為（壞掉的圖檔讓那個資料夾認不出樓層），不是錯誤；兩個元素仍在第 2 步。

## 5. 檢查測試 `tests/ui_keys_test.js`

### 5.1 `tests/ui_keys.json`

- 換成附錄 B（174 筆），**必須和核准版逐位元組相同**（G-C2）。
- 前 142 筆和第二批核准版完全相同；檔案本身是第二批檔案的延伸（第二批的文字是新檔案的前段，只把結尾的 `]` 換成後面 32 筆）。

### 5.2 靜態檢查（`--static`）

- 寫死的數字改成 **174／172／2**（總數／屬性／`setAttribute`）。
- 新增一項：每筆的 `present` 要是 `always`、`persist:<觸發>` 或 `transient:<觸發>`（觸發名稱照 key 的寫法：小寫英數和 `-`）。第一、二批的 142 筆都符合。
- smoke 已經在跑 `--static`，`tests/smoke.py` **不用改**。

### 5.3 執行時檢查（不加參數）

和第二批相同的部分：G5 的 `serve()`、fixtures、時鐘語系時區、來源確認（5 個雜湊）、雙向比對、`.vtabs` 不能有 `data-ui`、MutationObserver、always 元素「同一個節點」、樓層和分頁的實際狀態、`must(…)` 生效檢查、base 模式（基準清單要是受測清單的前段；這次印「基準已標記 142 個，未標記 32 個」）。

**改的部分**

1. **persist 的觸發改成通用寫法**：第二批寫死「進 `report` 時 `report.jmpack.card` 變 1」；第三批改成「進分頁 `v` 時，所有 `present` 是 `persist:v` 的 key 變 1」，所以 `persist:report` 的 21 個（第一批 1＋第三批 20）和 `persist:jmfix` 的 12 個都照這個規則。
2. **persist 的「同一個節點」**（新增）：狀態表是 1、而且選擇器剛好找到 1 個時，第一次記下節點，之後要一直是它，否則算「元素被換成另一個節點」。這也套到第一批的 `report.jmpack.card`。
3. **檢查點**：每種寬度 86 個、兩種寬度共 **172 個**（寫死；第二批 156）：

| 檢查點 | 數量 |
|---|---|
| 第二批原有的 78 個 | 78 |
| 第三批的操作 C1～C5（§5.4） | 8 |

4. **暫存資料夾**：C2、C5 需要「選資料夾」，測試在系統暫存區建兩個資料夾（沒有地圖的 `mp`、圖檔壞掉的 `mp`：`Triggers_uitest/overworld/day/0,0.png` 內容是文字），跑完刪掉；**不在 repo 裡放任何測試檔**，也不用玩家的資料。

### 5.4 第三批的操作

放在第二批的 B12（地下城地圖）之後、B13（改變視窗寬度）之前，所以 B13 換寬度時，修復分流地圖已經是「結果區搬過」的狀態。每一組都有生效檢查，不成立就算不符合。

| # | 操作 | 生效檢查 | 檢查點 |
|---|---|---|---|
| C1 | 協作區：按子分頁「💬 問題回報及建議」，再按「📝 攻略資料維護」 | 第一次：`#rFeedW` 顯示、`#rData` 隱藏，網站狀態是協作區（`here(1,'feedback')`）；第二次相反 | 2 |
| C2 | 打包卡片：`#jmDir` 選一個沒有地圖的資料夾 | `#jmOut` 出現「找不到…地圖」的說明、`#jmDlNote` 改成「找不到地圖檔案。」（打包工具改寫這兩個元素自己的內容） | 1 |
| C3 | 修復分流地圖：按「修壞了怎麼回復？」打開，再按一次收起 | `#jfRestore.open` 先 `true` 再 `false` | 2 |
| C4 | 修復分流地圖：展開第 2 步、按第 1 步「遊戲已關閉」 | `#jfB2` 顯示、`aria-expanded="true"`；`[data-jfself="1"]` 的 `aria-pressed="true"`、`#jfS1` 有 `self`（`jfRender` 重畫了狀態） | 1 |
| C5 | 修復分流地圖：`#jmFixDir` 選一個圖檔壞掉的資料夾；再到地圖、回修復分流地圖 | 見下面 C5 的步驟（v2 改寫，GPT M01） | 2 |

**C5 的步驟和生效檢查**（v2；每一項不成立就記「操作沒有生效」，括號是記錄裡的標籤）：

1. 前置：`#jmFixOut`、`#jmFixNote` 都在 `#jfSlot4`（`結果區原本在第 4 步`）。
2. 選資料夾，然後**等分析結束**，最多 15 秒。分析結束＝三個條件同時成立：`window.__jmFixState.phase === 'idle'`、`#jmFixDir` 不是 disabled、`window.__jmFix.result === 'done_left'`。等不到就記不符合（`C5 分析結束`）。
3. 結果正確（`C5 結果區、說明搬到第 2 步並顯示分析結果`）：兩個元素都在 `#jfSlot2`；`#jfT2` 正好是「分析完成：有未處理的項目」；`#jmFixOut` 的文字有 `Triggers_uitest` 和「認不出是哪一層」（這份測試資料的最終結果，不是只看「不是空的」）；`#jmFixNote` 不是空的。
4. 記下兩個元素的**節點、`#jmFixOut` 的 `innerHTML`、`#jmFixNote` 的文字**，然後跑檢查點「結果區搬到第 2 步」。
5. 離開：網址改成 `#f1-map`，`here(1,'map')`，另外確認 `body` 的 `data-view` 是 `map`、`#view-jmfix` 隱藏（`C5 離開修復分流地圖`）。
6. 回來：網址改成 `#f1-jmfix`，`here(1,'jmfix')`。
7. 兩個元素還是第 4 步記下的節點、都在 `#jfSlot2`（`C5 回來後兩個元素還是同一個節點、都在第 2 步`）。
8. `#jmFixOut` 的 `innerHTML`、`#jmFixNote` 的文字和第 4 步記下的完全相同（`C5 回來後兩個元素的內容和離開前相同`），然後跑檢查點「離開再回來」。

C5 的兩個檢查點也照 §5.3 確認 12 個修復分流地圖元素（包括被搬動的兩個）還是第一次出現時的節點。**檢查點數量不變**（每種寬度 86、共 172）。

### 5.5 對 smoke 的影響

smoke 照舊呼叫 `--static`，不用改。

### 5.6 實測（模擬實作）

模擬實作的做法：在乾淨的 worktree（`a3db4561`）套上附錄 B 的 32 個插入、換上清單和測試、`python3 src/build.py`。

**執行時檢查的正反例**（v2：`rt_b3_negtests_v2.py`，反例網站由 `mk_rtneg_b3_v2.py` 產生，17 案）。N1～N12、X1b、X2 回傳 1 還不夠，記錄裡要有那一案的原因字串（`WHY`）才算符合預期。

| 案 | 網站 | 模式 | 要回傳 | 原因字串 |
|---|---|---|---|---|
| P1 | 基準 | base（外部複本） | 0 | — |
| P2 | 模擬實作 | cand | 0 | — |
| N1 修復分流地圖每次進頁都重建（`renderJmFix` 拿掉 `jfBuilt` 判斷；`data-ui` 還在、節點換了） | 變體 | cand | 1 | `jmfix.root: 元素被換成另一個節點` |
| N2 協作區每次進頁都重建（`renderReport` 拿掉 `rBuilt` 判斷） | 變體 | cand | 1 | `report.data.panel: 元素被換成另一個節點` |
| N3 第三批的 `data-ui` 放到別的元素（`jmfix.tool.note` 移到 `#jfLeft`） | 變體 | cand | 1 | `jmfix.tool.note: 選擇器找到的元素沒有正確的 data-ui` |
| N4 結果區搬動時用複製品取代原本的節點（`cloneNode`，`data-ui` 和 id 都還在） | 變體 | cand | 1 | `jmfix.tool.out: 元素被換成另一個節點` |
| N5 協作區子分頁按了沒反應（`document` 捕獲階段攔下 `.csub a` 的點擊） | 變體 | cand | 1 | `子分頁 問題回報及建議 操作沒有生效 NG` |
| N6 「修壞了怎麼回復？」按了沒反應（攔下 `#jfRestore>summary` 的點擊） | 變體 | cand | 1 | `打開「修壞了怎麼回復？」 操作沒有生效 NG` |
| N7 修復分流地圖在載入時就建立（觸發前就出現） | 變體 | cand | 1 | `jmfix.root: 選擇器 1 個，狀態表要 0` |
| N8 結果區不會搬動（拿掉 `jfRender` 的搬動） | 變體 | cand | 1 | `結果區原本在第 4 步 操作沒有生效 NG` |
| **N9** 分析一直停留在處理中（`jmFixRun` 在讀參考地圖前停住；兩個元素已經搬到第 2 步、內容不是空的）（v2） | 變體 | cand | 1 | `C5 分析結束 操作沒有生效 NG` |
| **N10** 回來後只有說明搬錯位置（`renderJmFix` 在第二次以後進頁時，把在第 2 步的 `#jmFixNote` 搬回第 4 步）（v2） | 變體 | cand | 1 | `C5 回來後兩個元素還是同一個節點、都在第 2 步 操作沒有生效 NG` |
| **N11** 回來後結果被換成其他非空內容（`renderJmFix` 把在第 2 步的 `#jmFixOut` 內容換成「其他內容」，同一個節點）（v2） | 變體 | cand | 1 | `C5 回來後兩個元素的內容和離開前相同 操作沒有生效 NG` |
| **N12** 離開修復分流地圖的操作沒有生效（結果區在第 2 步時，攔下從 `jmfix` 換到別頁的 `hashchange`、網址改回來）（v2） | 變體 | cand | 1 | `C5 離開修復分流地圖 操作沒有生效 NG` |
| X1a 模擬實作用 base 模式（基準清單＝完整清單，不是前段） | 模擬實作 | base | 2 | — |
| X1b 有第三批 `data-ui` 的網站、配第二批清單跑 base 模式 | 變體 | base | 1 | `還沒標記的 key 不該有 data-ui` |
| X2 基準用 cand 模式 | 基準 | cand | 1 | `data-ui 0 個，狀態表要 1` |

**插入檢查的正反例**（`gate_b3_negtests.py`，14 案）：正確的候選 0；少一個第三批插入、上一批的 key 被改名、多一個清單外的值（`#qC` 加上 `data-ui`）、第三批 `data-ui` 放錯元素、核准版雜湊不符、候選清單和核准版不同、完整清單的上一批部分被改（即使換了新雜湊）、**第三批有一筆生命週期寫成 `always`（即使換了新雜湊，新增）**、核准版放在候選 worktree 裡、基準清單不是第二批核准版、出現 `dataset.ui`、基準已經有第三批、候選另外改了別的程式碼，都回傳 1。

## 6. 實作程序和 Gate

所有 Bash 都用 `set -euo pipefail`；每一項 Gate 都是條件判斷，不符就 `exit 1`，不能事後追認。Git 指令的寫法照第二批 N03（輸出先存變數、檢查回傳值；`rev-parse --verify 'HEAD^{commit}'`；G-C1 用 `git diff --name-only -z`）。

### 6.1 開始前

1. 讀取 `NEW_BASE=$(git rev-parse origin/main)`（存變數、檢查回傳值）。
2. 和 `a3db4561…` 相同就直接開始。
3. 不同就跑 `python3 -I base_advance_check_b3_v1.py <repo> a3db4561… "$NEW_BASE" <核准版附錄 B v1>`。
   - 由第二批的 `base_advance_check_b2_v1.py` 修改，**Git 輸出的取得、驗證、分類一字不改**；只改清單數量（174、前 142 筆）、訊息文字、定位提示的字詞（差異 `bac_b2_to_b3_diff.txt`，33 行）。
   - 新基準上前 142 個宣告各剛好 1 個、`data-ui` 總共剛好 142 個；第三批 32 個錨點各剛好 1 個、還沒有第三批的 `data-ui`。不符就回傳 1（要審查）。
   - 實測 16 案全部符合預期（`bac_b3_tests_output.txt`）：只改文件、只改 `changelog.js` → 0；改 `src/index.html`、拿掉上一批一個 `data-ui`、第三批錨點變成 2 個、第三批 `data-ui` 已經在新基準上、改資料檔、改 `docs/uiinv/`、**改 `tests/baseline_capture.js` 和 `tests/fixed_links.json`（新增 T9，模擬 W1 分支合併）** → 1；清單 173 筆、缺 `insert`、key 重複 → 2；Git 輸出異常（假 git）→ 2；格式正確的白名單修改（假 git）→ 0。
4. 建兩個乾淨、獨立的 worktree：
   - 實作用：`git worktree add ../w2a-b3-impl -b w2a/uiinv-r02-batch3 "$BASE_SHA"`
   - 基準用：`git worktree add --detach ../w2a-b3-base "$BASE_SHA"`
   - 兩個都要先存 `git status --porcelain` 的輸出、檢查回傳值，再判斷是空的。
5. 兩份核准清單從 repo 外面讀，先確認 SHA-256：
   - 第三批完整清單 `07a1faa0…2d90`（附錄 B v1）；
   - 第二批 `4a276ba5…b19c`（基準的 `tests/ui_keys.json` 必須和它逐位元組相同）。

### 6.2 可以改的檔案

- `src/index.html`、`index.html`
- `tests/ui_keys.json`、`tests/ui_keys_test.js`
- `docs/uiinv/r0.2/b3/`（這份規格、附錄 A、附錄 B，以及 Gate 腳本的 `.txt` 存檔：`ui_insert_gate_b3_v1.py`、`run_gates_b3_v1.sh`、`base_advance_check_b3_v1.py`）
- `CLAUDE.md`（只改 `tests/ui_keys.json` 那一列：142 → 174、檢查點 156 → 172、第三批規格的位置）

G-C8 沿用第二批的 `ga8_run_b2_v1.sh` 和 `site_audit_full.js`，**不改**，已經存在 `docs/uiinv/r0.2/b2/`，不再複製一份。

### 6.3 完成後

1. 記下 `CANDIDATE_SHA`（存變數、檢查格式）；
2. `git merge-base --is-ancestor "$BASE_SHA" "$CANDIDATE_SHA"`；
3. 兩個 worktree 都乾淨；
4. 之後的 Gate 一律用這兩個固定的 SHA。

### 6.4 Gate

由 `run_gates_b3_v1.sh <基準 worktree> <候選 worktree> <BASE_SHA> <輸出資料夾>` 依序執行，任何一項不符就停止。這支由第二批 `run_gates_b2_v2.sh` 改：核准清單、上一批、數字、允許的資料夾、標籤 G-B → G-C；檢查的種類和 Git 指令的寫法不變（差異 `run_gates_b2v2_to_b3v1.diff`）。

| # | 檢查 | 通過條件 |
|---|---|---|
| G-C1 | 只改了允許的檔案 | `git diff --name-only -z --no-renames` 的每一個檔名都在 §6.2 的清單裡，而且至少讀到 1 個 |
| G-C2 | 原始碼只多了第三批核准的宣告，第一、二批原封不動 | `ui_insert_gate_b3_v1.py` 回傳 0。檢查：<br>① 兩份核准清單的 SHA-256；<br>② 兩份都不在候選 worktree 裡；<br>③ 基準的 `tests/ui_keys.json`＝第二批核准版；候選的＝第三批核准版（逐位元組）；<br>④ 完整清單的前 142 筆＝第二批核准版；第三批 32 筆全是屬性形式、不可重複、`persist:report` 20 筆和 `persist:jmfix` 12 筆；<br>⑤ 基準檔的 `data-ui` 是 142／140／2，上一批每個宣告剛好 1 個；<br>⑥ 基準＋第三批插入＝候選（逐位元組）；候選拿掉第三批插入＝基準；<br>⑦ 候選的 `data-ui` 是 174／172／2，每個宣告剛好 1 個，不能有 `dataset.ui`<br>（數字都寫死在程式裡） |
| G-C3 | `index.html` | 同一支程式加上兩個 `index.html`，`sao-build` 換成同一個佔位值後做 ⑤～⑦ |
| G-C3b | 建置結果一致 | 在實作 worktree 重新 `python3 src/build.py`，之後仍然乾淨 |
| G-C4 | 新測試 | ① `--static` 回傳 0，有「174 個 key」；<br>② 實作 worktree `--mode cand` 回傳 0、`UI KEYS ALL PASSED`、檢查點 172；<br>③ 把測試和清單複製到 repo 外，以基準 worktree 為 root 跑 `--mode base`，回傳 0、檢查點 172、印出「基準已標記 142 個，未標記 32 個」；<br>④ ②③ 的 4 個資料雜湊相同而且等於 fixtures；`index.html` 雜湊分別等於兩個 worktree 的檔案而且不同 |
| G-C5 | smoke | 回傳 0、最後一行 `ALL PASSED`、有跑到 `UI keys static check` |
| G-C6 | G5 | 兩邊回傳 0、`fixed links checked 1521`、數量和基準相同、`IDENTICAL`；不重拍 |
| G-C7 | 引用檢查 | 兩邊回傳 0、沒有 Traceback、`build/registry_report.md` 逐位元組相同 |
| G-C8 | 全站檢查完整結果 | `ga8_run_b2_v1.sh` 回傳 0：兩邊各自起伺服器、確認送出的 `index.html` 是自己的、完整 JSON 逐位元組相同（它印的是「G-B8 PASS」，腳本沒改） |

另外：傳輸量只記錄、不當 Gate。預期未壓縮增加 970 bytes。

**N03 的反例**（`run_gates_n03_b3_output.txt`，5 案）：基準或候選不是 Git repo、`BASE_SHA` 格式不對、全站檢查腳本拿到不是 repo 的路徑，都在第一步停下；候選多一個檔名是「`src/index.html`＋換行＋`index.html`」的檔案，G-C1 把整個檔名讀進來、判定不允許而停下。

## 7. 對既有測試和其他工作線的影響

- G5、引用檢查、全站檢查的結果要和基準逐位元組相同（G-C6～G-C8），W1、W2-B、W3 看到的行為和資料不變。
- `tests/ui_keys_test.js` 執行時間：檢查點 156 → 172，實測一次約 5 分鐘（只在 Gate 和需要時跑）。
- **和 W1 分支 `claude/w1-baseline-qcd` 的先後**（主工作階段 12/19 08:50 UTC 查證：比 main 多 2 個 commit、沒有 PR；會改 `tests/baseline_capture.js`、`tests/fixed_links.json`）：
  - `tests/ui_keys_test.js` 用 `tests/baseline_capture.js` 的 `serve()`、時鐘和 fixtures；G-C6 用 `tests/fixed_links.json` 和 `fixed links checked 1521`。
  - 這條分支在第三批實作前合併到 main 的話，§6.1 的判定會回傳 1（T9 實測），要先送 GPT 審查受影響的部分，G-C6 的數字（1521）也要依新的 `fixed_links.json` 重定，**不能直接沿用這份規格的數字**。
  - 第三批先合併的話，對 W1 分支的影響：只多了 `tests/ui_keys.json`、`tests/ui_keys_test.js`、`src/index.html` 的 32 個屬性；這條分支要和新的 main 合併，但它改的檔案第三批都沒碰。
- 之後任何人改到這 32 個元素（包括改 id、拿掉元素、把屬性改成用 `${…}` 拼出來、讓頁面每次重建），smoke 的靜態檢查或 `tests/ui_keys_test.js` 會擋下；改的人要照命名規則 v4.1 §10 處理。

## 8. 交付流程

和第二批相同：規格審查和核准 → 照 §6 實作、跑完全部 Gate → 實作報告 → GPT 審查 → 站長授權推送和合併。

**核准規格的同時，也核准附錄 B v1 的 SHA-256（`07a1faa0fe22693b3406717d6002346d1e40c942bf258502b744162470582d90`）**（D-C3 站長已決定 A，附錄 B 就是照 A 的 32 個）。之後要改附錄 B，要走新一版的規格。

## 9. 第四批以後

| 內容 | 前置條件 |
|---|---|
| 大綱 G3：每次重畫的頁面（關於本站、更新紀錄、世界王） | 命名規則要加「任何時候 1 個，但每次換新節點」的生命週期（v4.2） |
| 大綱 G4：面板裡的區塊，包括 D6 的 8 個 | N13；D6 還要命名規則 v4.1 §11 的 4 個條件和 W3 確認 |
| 大綱 G5：清單卡片 | 可以檢查的條件（主工作階段 12/19 建議）：① W1 查找介面所屬的 RC 項已驗收並合併到 main；② `claude/w1-baseline-qcd` 已合併或確定不合併；③ W2-B 有負責人並定好 `data-key` 的遷移方式 |
| 修復分流地圖的 6 張步驟卡片 | N13（可重複的 key），或改寫 `jfStep` 的呼叫方式 |
| 打包工具選了資料夾後才出現的元件 | 要定「依操作狀態建立、重建」的生命週期 |
| 4 個件數（D-C3 決定不收）、其他文字欄和 `?edit` 元件 | 需要時另提 |

## 10. 請 GPT 審查的重點

1. 範圍：站長選的 A，36 → 32 的理由（§1.2）是否成立；D-C3 的選項和後果是否寫清楚。
2. 命名：R1 的 5 個、A2 的 3 處更正（§2.2）、`jmfix.left-note`、不加樓層後綴（§2.3）是否和命名規則 v4.1 一致。
3. 生命週期：`persist:report`、`persist:jmfix` 的觸發和證據（§2.4）；`#doneL` 帶前文的錨點（§3）。
4. 「不會被重建」的證據（§4）和 persist「同一個節點」檢查（§5.3）是否足夠；C5 用壞掉的資料夾觸發搬動是否可靠。
5. 測試：C1～C5 的生效檢查、N1～N8 反例是否涵蓋「頁面被重建」「節點被換掉」「搬動沒發生」「操作沒反應」「觸發前就出現」。
7. **v2 差異複審**：§5.4 C5 的 8 個步驟是否解決 M01-1～M01-3；N9～N12 是否對應 GPT 列的 4 個反例；檢查點仍是 172。
6. Gate 和 W1 分支的先後（§6.1 的 T9、§7）。

## 11. 和第二批規格 v2 的差異

| 項目 | 第二批 v2 | 第三批 v1 |
|---|---|---|
| 清單 | 142 筆（前 49 筆不變） | 174 筆（前 142 筆不變） |
| 新增的 key | 93 個 `always`、靜態 HTML | 32 個 `persist:report`／`persist:jmfix`、寫在樣板字串裡 |
| 寫死的數字 | 142／140／2；檢查點 156 | 174／172／2；檢查點 172 |
| 靜態檢查 | — | 加 `present` 的寫法檢查 |
| 「同一個節點」 | 只有 `always` | 加 persist（觸發後第一次出現時記下） |
| persist 的觸發 | 寫死 `report.jmpack.card` | 依 `persist:<分頁>` 通用處理 |
| 操作 | B1～B13 | 加 C1～C5（暫存資料夾，不放進 repo）；C5 等分析結束、離開再回來逐項比對（v2） |
| 插入檢查 | 上一批＝第一批 49 筆；第二批全 `always` | 上一批＝第二批 142 筆；第三批 20／12 筆 persist；反例加 N13 |
| 開始前的判定 | `base_advance_check_b2_v1.py` | `base_advance_check_b3_v1.py`（只改數量、訊息、定位提示字詞）；測試加 T9（W1 分支的檔案） |
| Gate 腳本 | `run_gates_b2_v2.sh` | `run_gates_b3_v1.sh`（G-C1～G-C8）；G-C8 沿用 `ga8_run_b2_v1.sh` 不改 |
| 文件位置 | `docs/uiinv/r0.2/b2/` | `docs/uiinv/r0.2/b3/` |

## 12. 實測結果（審查包 `4_證據/`）

全部在 scratchpad 的拋棄式複本和 worktree 上跑；正式 repo 沒有改動、沒有開分支、沒有 commit。下表的 G-C1～G-C8 各列是 v1（`sim_out1/`）的數字；v2 的 `sim_out3/` 相同（G-C6、G-C8、G-C4 的檢查點和雜湊逐項核對過）。

| 項目 | 結果 | 檔案 |
|---|---|---|
| 完整 Gate v2（模擬實作 commit `dec9813d26f562981ed9d1f4bd55f3790e330558`＝`52c31b6d…` 加上 v2 的 `tests/ui_keys_test.js`，基準 `a3db4561…`） | **G-C1～G-C8 全部 PASS，`ALL GATES PASSED`，回傳 0**（第 3 次執行 `sim_run3.txt`；結果和 v1 的 `sim_run1.txt` 相同：G-C4 172 個檢查點、`index.html` 雜湊相同、G-C8 `ca76f15e…0a33`） | `sim_run3.txt`、`sim_out3/` |
| 　第 2 次執行（沒有完成，不算） | `sim_run2.txt`：G-C1～G-C8 都印了 PASS，但跑到最後只記錄的傳輸量量測時，背景工作撞到 30 分鐘的時間上限被停掉，沒有 `ALL GATES PASSED`、也沒有回傳值。**這次不算通過**；放寬時間上限後從頭整套重跑＝第 3 次 | `sim_run2.txt` |
| 　v1 的完整 Gate | 模擬實作 commit `52c31b6d…`（v1 的測試），`sim_run1.txt` 全部 PASS；留著當紀錄 | v1 審查包 |
| 　G-C1 | 4 個檔案（`index.html`、`src/index.html`、`tests/ui_keys.json`、`tests/ui_keys_test.js`），用 `-z` 讀 | `GC1_files.txt` |
| 　G-C2、G-C3 | `GATE PASS` | `GC2_GC3.txt` |
| 　G-C4 | 靜態 174／172／2；cand 172 個檢查點、頁面錯誤 0、MutationObserver 唯一 key 超過 1 個的 0、出現過的 key 174／174；base 172 個檢查點、頁面錯誤 0、「基準已標記 142 個，未標記 32 個」；資料雜湊相同；`index.html` cand `2205cd79…0441`、base `08685f99…2ff3` | `GC4_*.txt` |
| 　G-C5 | smoke `ALL PASSED`，有跑到 `UI keys static check` | `GC5_smoke.txt` |
| 　G-C6 | panels 2761、resources 153、routes 37、searches 13、fixed links 1521，`IDENTICAL` | `GC6_*.txt` |
| 　G-C7 | 兩邊回傳 0，`registry_report.md` 逐位元組相同 | `GC7_*` |
| 　G-C8 | 完整結果逐位元組相同（兩邊 SHA-256 都是 `ca76f15e…0a33`，和第二批合併後的結果相同）；errors 0、badgo 0、badimgs 0、pageerrs 0 | `GC8.txt`、`gc8/` |
| 　傳輸量（只記錄） | v2：基準 3,081,143 bytes、候選 3,082,114 bytes，差 971 bytes（v1 是 3,082,116，差 973）；預期未壓縮增加 970 bytes，量測本身有幾個 bytes 的浮動 | `transfer_*.txt` |
| 執行時檢查的正反例（v2，模擬實作的測試換成 v2 的 C5） | **17 案全部符合預期**：P1、P2＝0（各 172 個檢查點）；N1～N12、X1b、X2＝1 而且記錄裡有各自的原因字串；X1a＝2。有跑到檢查點的各案用的 4 個資料雜湊相同 | `rt_b3v2_negtests_output.txt`、`rtneg_logs/rtneg_log_*.txt` |
| 　N9 分析停在處理中 | 兩種寬度都出現「C5 分析結束 操作沒有生效 NG」，接著「C5 結果區、說明搬到第 2 步並顯示分析結果」也不成立（處理中的文字不是最終結果）：證明 v1 的條件會放過的情況，v2 會擋下 | `rtneg_log_N9.txt` |
| 　N10 只有說明搬錯 | 兩種寬度都只有「C5 回來後兩個元素還是同一個節點、都在第 2 步」不成立；節點本身沒換，所以 §5.3 的「同一個節點」抓不到，要靠 C5 的位置比對 | `rtneg_log_N10.txt` |
| 　N11 內容被換 | 兩種寬度都只有「C5 回來後兩個元素的內容和離開前相同」不成立 | `rtneg_log_N11.txt` |
| 　N12 離開沒生效 | 「第 1 層 map 狀態」「C5 離開修復分流地圖」不成立。這個變體在結果區留在第 2 步時，所有離開修復分流地圖的換頁都會被攔下，所以後面 B13 換寬度時的換頁也記了不符合（共 8 筆），不影響判定 | `rtneg_log_N12.txt` |
| 　v1 的 13 案 | v1 審查包 `rt_b3_negtests_output.txt` 是舊測試的結果，留著當紀錄；v2 的 17 案包含 v1 的全部 13 案，都用新測試重跑 | — |
| C5 的實測（v2 新增） | 分析中已經搬到第 2 步、約 0.5 秒後結束（`idle`、`done_left`、「分析完成：有未處理的項目」）；見 §4.2 | `probe_c5.js`、`probe_c5_output.txt` |
| 　N4 結果區被複製品取代 | 前面的檢查點都通過，**從 C5（結果區搬到第 2 步）開始**才出現 `jmfix.tool.out: 元素被換成另一個節點`：證明 C5 真的讓搬動發生、而且「同一個節點」檢查抓得到 | `rtneg_log_N4.txt` |
| 　N8 結果區不會搬動 | 「結果區原本在第 4 步 操作沒有生效 NG」 | `rtneg_log_N8.txt` |
| 　P1 基準（base 模式） | C1～C5 的生效檢查在基準網站上也全部成立：這些檢查看的是網站行為，和有沒有第三批 `data-ui` 無關 | `rtneg_log_P1.txt` |
| 測試第一次試跑（36 個的版本） | 失敗：`#doneL` 的錨點原本用後文 `id="doneL"></div></article></div>`，插入點落在 `</div>` 後面（標籤外面），`report.done.list` 對不到元素。這是 §1.2 ② 的由來；改成 32 個、`#doneL` 用前文錨點後重跑 | `rt_cand_第一次試跑_失敗紀錄.txt` |
| 測試第二次（32 個） | 通過：172 個檢查點、頁面錯誤 0 | `rt_cand_第二次.txt` |
| 插入檢查的正反例 | 14 案全部符合預期 | `gate_b3_negtests_output.txt` |
| 開始前的判定 | 16 案全部符合預期（含 T9：W1 分支會改的兩個測試檔 → 回傳 1） | `bac_b3_tests_output.txt`、`bactest_commits.txt` |
| N03 反例 | 5 案都回傳 1 | `run_gates_n03_b3_output.txt` |
| 大綱的探測 | 36 個在 13 次進出頁面、換寬度後都是同一個節點；搬動的探測（`probe_move.js`）：壞掉的資料夾讓 `#jmFixNote`、`#jmFixOut` 從 `jfSlot4` 搬到 `jfSlot2`，還是同一個節點；沒有地圖的資料夾讓打包卡片改寫 `#jmOut`、`#jmDlNote` 的內容，5 個元素都還是同一個節點 | `probe_output.txt`、`probe_noid_output.txt` |

## 13. GPT v1 審查的非阻擋建議（這一版沒有處理）

GPT 建議 v2 只處理 M01，所以下面 4 項沒有改。實作時也不做，除非站長另外決定。

| # | 內容 | 不處理的影響 |
|---|---|---|
| N01 | 測試都是先進 `report` 再進 `feedback`；沒有驗證新頁面直接開 `#feedback` | 原始碼已確認 `feedback` 會轉成 `report`；直接開 `#feedback` 這條路沒有實測 |
| N02 | 搬動只實測第 4 步 → 第 2 步，第 5 步沒有實測 | 原始碼證據是同一段 `appendChild`；第 5 步的搬動沒有回歸測試 |
| N03 | 瀏覽器啟動失敗或執行中發生例外時，暫存資料夾可能留在系統暫存區 | 只影響跑測試的那台機器的暫存區，不影響網站和 repo |
| N04 | `bac_b2_to_b3_diff.txt` 第 5、6、15 行還是大綱階段的 178 筆、36 個錨點 | 只是證據文件過時；實際的 `base_advance_check_b3_v1.py` 第 33 行是 174／142，測試也是用正確數量 |
