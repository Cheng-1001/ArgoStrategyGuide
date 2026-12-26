# W2-A 第三批 附錄 A：32 個元件的對照表（v1）

- 版本：v1（2026-12-19）
- 基準：main `a3db45617085d62790624cf8586da12ebff7aeda`（第二批 PR #9 合併後）
- 範圍：站長 2026-12-19 決定 D-C1＝A（G2「只建一次的區塊」：協作區、修復分流地圖）。大綱暫定 36 個，完整規格定案 32 個：4 個「件數」欄位不收（規格 §1.2，要站長確認 D-C3）。
- 產生方式：`tools/build_b3.py` 產生附錄 B；§4 的表格由 `tools/mk_appA.py` 從附錄 B 產生，不是手寫。
- 「行（基準）」是插入點所在的行（基準 `a3db4561` 的 `src/index.html`）。

## 1. key 的由來統計

| 由來 | 數量 | 說明 |
|---|---|---|
| 和 R0.1 相同 | 15 | 協作區 |
| R1：R0.1 一列寫了好幾個元素，每個元素各給一個 key | 5 | `report.subtabs.data`／`.feedback`、`report.feedback.panel.body`、`report.queue.list.items`、`report.jmpack.folder-picker.input` |
| 和附錄 A2 提案相同 | 11 | 修復分流地圖（R0.1 沒有這一頁，第一批附錄 A2 補提案） |
| 新 key | 1 | `#jfLeft`：附錄 A2 提案 `jmfix.layout.steps`「左欄（步驟卡片）」不對，實際是第 6 步的「仍有未處理項目」提示，改用 `jmfix.left-note`（規格 §2.2） |

R1 是第二批規格 §2.1 的取名方式，第三批沒有新增取名規則。

## 2. 依 scope 和生命週期的數量

| scope | 生命週期 | 數量 |
|---|---|---|
| report | `persist:report` | 20 |
| jmfix | `persist:jmfix` | 12 |
| 合計 |  | 32 |

全部是屬性形式、不可重複（`multi: false`）、`made: js`（寫在樣板字串裡）。沒有樓層後綴（規格 §2.3）。

## 3. 這一批沒有收的（G2 範圍裡的其他元件）

| 類別 | 元素 | 原因 |
|---|---|---|
| 件數（4） | `#qC` `#doneC` `#ideaC` `#fbC` | 只是一段數字文字，照站長 D-B1 的原則（只收控制項和容器；第二批同類的 `#cMon` 等也沒收）。另外 `#doneC` 和舊流程的寫法逐字相同，收了會讓 `#doneL` 找不到唯一的錨點（規格 §1.2）。要站長確認 D-C3 |
| 步驟卡片（6 張，各有 4 個 id） | `#jfS1～6`、`#jfT*`、`#jfB*`、`#jfSlot*` | 由同一個 `jfStep(n,…)` 用 `${n}` 產生；命名規則 §9 要字面字串。要嘛改程式結構，要嘛用可重複的 key（N13 還沒定）。大綱選項 B，站長沒選 |
| 打包工具選了資料夾才出現的元件 | `#jmHead` `#jmOpts` `#jmRows` `#jmPop` `#jmFloorIn` `#jmNamesBtn` `#jmHelpBtn` `#jmRegAll` … | 依操作狀態建立和重建，不是 persist；要另外定生命週期 |
| 下載時才出現 | `#jmFixDlMsg` | 同上 |
| 不是看得到的元件 | `style#jfFontUp` | 附錄 A2 列出只是避免被當成無用 id 刪掉 |
| 沒有 id、只能用位置或樣式找 | `.rform .steps.big`、`details.rhow`（R0.1 `report.form.howto`）、`.rc-form article.bcard:nth-of-type(2)`（`report.form.review-steps`） | 前者是說明文字的折疊；後者只能靠順序定位，命名規則 §6 不能當主要定位方式 |
| 舊的 GitHub 回報流程 | `buildReport` 的 `#rf_*`、`#pendC`、`#pendL`，和它自己的 `#doneC`、`#doneL` | 只有 `formcfg.js` 沒有表單網址時才會走到；表單上線後不會用到（規格 §1.3） |
| 清單裡的卡片、按鈕 | `#doneL li[data-rid]`、`.rgo [data-go]`、`[data-jmfix]`、`.jfbatch[data-jfjob]` … | 動態卡片，屬於大綱 G5／可重複元件，要等 W1、W2-B 或 N13 |

## 4. 32 個元件

| # | 元素（選擇器） | key | 依據 | 由來 | present | 行（基準） | 說明 |
|---|---|---|---|---|---|---|---|
| 143 | `.csub a[data-sub="data"]` | `report.subtabs.data` | R0.1 `report.subtabs` | R1：R0.1 一列寫了好幾個元素 | `persist:report` | :2730 | 子分頁「📝 攻略資料維護」（collabHead，沒有 id） |
| 144 | `.csub a[data-sub="feedback"]` | `report.subtabs.feedback` | R0.1 `report.subtabs` | R1：R0.1 一列寫了好幾個元素 | `persist:report` | :2730 | 子分頁「💬 問題回報及建議」（collabHead，沒有 id） |
| 145 | `#rData` | `report.data.panel` | R0.1 `report.data.panel` | 和 R0.1 相同 | `persist:report` | :3894 | 攻略資料維護的內容 |
| 146 | `#rFeedW` | `report.feedback.panel` | R0.1 `report.feedback.panel` | 和 R0.1 相同 | `persist:report` | :3893 | 問題回報及建議的外框（切換子分頁時顯示或隱藏） |
| 147 | `#rFeed` | `report.feedback.panel.body` | R0.1 `report.feedback.panel` | R1：R0.1 一列寫了好幾個元素 | `persist:report` | :2731 | 問題回報及建議的內容（協作區「問題回報及建議」由 feedbackHTML 產生，buildFormReport 呼叫一次） |
| 148 | `#formGo` | `report.form.go-button` | R0.1 `report.form.go-button` | 和 R0.1 相同 | `persist:report` | :3897 | 「填寫回報表單」 |
| 149 | `#qCard` | `report.queue.list` | R0.1 `report.queue.list` | 和 R0.1 相同 | `persist:report` | :3937 | 處理中的回報（卡片） |
| 150 | `#qL` | `report.queue.list.items` | R0.1 `report.queue.list` | R1：R0.1 一列寫了好幾個元素 | `persist:report` | :3937 | 處理中的回報：清單 |
| 151 | `#doneL` | `report.done.list` | R0.1 `report.done.list` | 和 R0.1 相同 | `persist:report` | :3939 | 已收錄清單（舊的 GitHub 流程 buildReport 也有一樣的 #doneL，不標；錨點帶前文才唯一） |
| 152 | `#ideaGo` | `report.feedback.idea-button` | R0.1 `report.feedback.idea-button` | 和 R0.1 相同 | `persist:report` | :2737 | 「💡 提出建議」（協作區「問題回報及建議」由 feedbackHTML 產生，buildFormReport 呼叫一次） |
| 153 | `#rFeed a[href*="template=5-bug.yml"]` | `report.feedback.bug-button` | R0.1 `report.feedback.bug-button` | 和 R0.1 相同 | `persist:report` | :2737 | 「🐞 回報網站問題」（沒有 id；協作區「問題回報及建議」由 feedbackHTML 產生，buildFormReport 呼叫一次） |
| 154 | `#ideaQ` | `report.feedback.idea-queue` | R0.1 `report.feedback.idea-queue` | 和 R0.1 相同 | `persist:report` | :2747 | 審核中的建議（協作區「問題回報及建議」由 feedbackHTML 產生，buildFormReport 呼叫一次） |
| 155 | `#ideaL` | `report.feedback.ideas` | R0.1 `report.feedback.ideas` | 和 R0.1 相同 | `persist:report` | :2748 | 玩家建議清單（協作區「問題回報及建議」由 feedbackHTML 產生，buildFormReport 呼叫一次） |
| 156 | `#fbL` | `report.feedback.github-list` | R0.1 `report.feedback.github-list` | 和 R0.1 相同 | `persist:report` | :2749 | 處理中的問題與建議（GitHub）清單（協作區「問題回報及建議」由 feedbackHTML 產生，buildFormReport 呼叫一次） |
| 157 | `#jmHow` | `report.jmpack.howto` | R0.1 `report.jmpack.howto` | 和 R0.1 相同 | `persist:report` | :3924 | 打包卡片「怎麼用（4 步）」 |
| 158 | `#jmPick` | `report.jmpack.folder-picker` | R0.1 `report.jmpack.folder-picker` | 和 R0.1 相同 | `persist:report` | :3932 | 打包卡片「📂 選擇 JourneyMap 的 mp 資料夾」（label） |
| 159 | `#jmDir` | `report.jmpack.folder-picker.input` | R0.1 `report.jmpack.folder-picker` | R1：R0.1 一列寫了好幾個元素 | `persist:report` | :3932 | 選資料夾的 input（webkitdirectory，隱藏） |
| 160 | `#jmDl` | `report.jmpack.download` | R0.1 `report.jmpack.download` | 和 R0.1 相同 | `persist:report` | :3932 | 下載按鈕的容器（按鈕本身每次重畫，不標） |
| 161 | `#jmDlNote` | `report.jmpack.note` | R0.1 `report.jmpack.note` | 和 R0.1 相同 | `persist:report` | :3933 | 下載按鈕旁的一行說明 |
| 162 | `#jmOut` | `report.jmpack.output` | R0.1 `report.jmpack.output` | 和 R0.1 相同 | `persist:report` | :3934 | 打包結果區（裡面選了資料夾才出現的元件不標） |
| 163 | `#jmFix` | `jmfix.root` | 附錄 A2 `jmfix.root` | 和附錄 A2 提案相同 | `persist:jmfix` | :4037 | 整頁的包裝（附錄 A2 提案）；修復分流地圖由 buildJmFix 產生（只建一次），屬性寫在樣板字串裡 |
| 164 | `#jfSide` | `jmfix.layout.side` | 附錄 A2 `jmfix.layout.side` | 和附錄 A2 提案相同 | `persist:jmfix` | :4038 | 「開始前先了解」欄（附錄 A2 提案） |
| 165 | `#jfRestore` | `jmfix.restore` | 附錄 A2 `jmfix.restore` | 和附錄 A2 提案相同 | `persist:jmfix` | :4055 | 「修壞了怎麼回復？」（附錄 A2 提案） |
| 166 | `#jfReset` | `jmfix.reset` | 附錄 A2 `jmfix.reset` | 和附錄 A2 提案相同 | `persist:jmfix` | :4067 | 「本頁步驟已重設」提示（附錄 A2 提案；A2 寫「重新開始」） |
| 167 | `#jfKept` | `jmfix.kept` | 附錄 A2 `jmfix.kept` | 和附錄 A2 提案相同 | `persist:jmfix` | :3979 | 第 6 步：已放好、網站已核對的批次和驗收清單（附錄 A2 提案；A2 寫「待放入的批次」，不對）；修復分流地圖步驟卡片的字面樣板（JF_STEPS 傳給 jfStep 的 btns／after），只建一次 |
| 168 | `#jmFixDir` | `jmfix.tool.dir` | 附錄 A2 `jmfix.tool.dir` | 和附錄 A2 提案相同 | `persist:jmfix` | :3958 | 第 2 步選資料夾的 input（附錄 A2 提案）；修復分流地圖步驟卡片的字面樣板（JF_STEPS 傳給 jfStep 的 btns／after），只建一次 |
| 169 | `#jmFixState` | `jmfix.tool.state` | 附錄 A2 `jmfix.tool.state` | 和附錄 A2 提案相同 | `persist:jmfix` | :4066 | 處理狀態文字（附錄 A2 提案） |
| 170 | `#jmFixOut` | `jmfix.tool.out` | 附錄 A2 `jmfix.tool.out` | 和附錄 A2 提案相同 | `persist:jmfix` | :3971 | 結果區，jfRender 依狀態搬到第 2／4／5 步（同一個節點；附錄 A2 提案）；修復分流地圖步驟卡片的字面樣板（JF_STEPS 傳給 jfStep 的 btns／after），只建一次 |
| 171 | `#jmFixNote` | `jmfix.tool.note` | 附錄 A2 `jmfix.tool.note` | 和附錄 A2 提案相同 | `persist:jmfix` | :3971 | 批次說明，和 #jmFixOut 一起搬（附錄 A2 提案）；修復分流地圖步驟卡片的字面樣板（JF_STEPS 傳給 jfStep 的 btns／after），只建一次 |
| 172 | `#jmFixList` | `jmfix.tool.list` | 附錄 A2 `jmfix.tool.list` | 和附錄 A2 提案相同 | `persist:jmfix` | :3979 | 第 6 步的清單容器（附錄 A2 提案）；修復分流地圖步驟卡片的字面樣板（JF_STEPS 傳給 jfStep 的 btns／after），只建一次 |
| 173 | `#jmFixDl` | `jmfix.tool.download` | 附錄 A2 `jmfix.tool.download` | 和附錄 A2 提案相同 | `persist:jmfix` | :3968 | 第 4 步下載按鈕的容器（按鈕本身每次重畫，不標；附錄 A2 提案）；修復分流地圖步驟卡片的字面樣板（JF_STEPS 傳給 jfStep 的 btns／after），只建一次 |
| 174 | `#jfLeft` | `jmfix.left-note` | 附錄 A2 `jmfix.layout.steps` | 新 key（附錄 A2 的提案不對，見規格 §2.2） | `persist:jmfix` | :3979 | 第 6 步「仍有未處理項目」提示（附錄 A2 寫成 jmfix.layout.steps「左欄（步驟卡片）」，不對，改用新 key）；修復分流地圖步驟卡片的字面樣板（JF_STEPS 傳給 jfStep 的 btns／after），只建一次 |

說明欄的 R0.1／附錄 A2 註記是附錄 B 的 `note` 原文。`#doneL` 的錨點帶了前文（含一個換行），因為舊流程 `buildReport` 有一模一樣的 `<div id="doneL">`（規格 §3）。
