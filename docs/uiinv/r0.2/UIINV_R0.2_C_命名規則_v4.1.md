# UI-INV R0.2｜C. 命名規則 v4.1

- 版本：**v4.1**（2026-12-18，W2-A 規格 v3 的一部分；v4 保留）。v4.1 只改 §9（加生命週期）、§10（加一列）、§11（GPT 複審 N10），其餘和 v4 相同。以 R0.1 C v3 為底（SHA-256 `4c50ddff50d1742cab6aa56cdf5982bce879b568c2d5e93021ffb861141cd95a`）。**這份是全文**，C v3 不再另外沿用；每一段相對 C v3 的變化列在 §0。
- 基準：main `cf14906877bc7b3287ea1566c77317b4eb463fef`
- 性質：規格草案，等 GPT 複審、站長核准。
- 和其他工作線的關係：本規則只命名 UI 元件，不定義遊戲資料的身份。
  - 資料身份（永久 ID）由 **W1** 決定。
  - 資料連結的引用要怎麼搬到新身份，由 **W2-B** 處理。
  - 元件只「引用」資料身份，自己不發明。

## 0. 和 C v3 的對照（GPT 審查 M01）

| C v3 段落 | v4 怎麼處理 | 說明 |
|---|---|---|
| 標頭「提案，未核准、未實作」「和 R0.6 的關係」 | **替換** | 改成 W1／W2-B 的分工；第一批 49 個 key 會實作 |
| §1 格式、正規表示式 | **保留** | 一字不改 |
| §1 統計句（「清冊 293 個正式 key」「兩段 45 個…」） | **廢止** | 那是 R0.1 清冊的統計；R0.2 的統計見附錄 A、B |
| §1.1 三項驗證 | **保留＋替換** | 三項規則不變；scope 白名單改成 15 個 view；驗證案例加 4 個 |
| §2 scope 表 | **替換** | 加 `jmfix` 一列；view 名改成 15 個 |
| §2 規則（一個元素一個 key、`report.jmpack.preview` 例） | **保留** | |
| §2.x view 容器命名 | **新增** | `<view>.view`（§2.1） |
| §3 全站／樓層元件 | **保留** | 統計句「有樓層後綴的 key 共 11 個」改成「R0.1 清冊有 11 個；第一批 0 個」 |
| §4 桌面／手機共用 key | **保留＋新增** | 加一條：複製 DOM 時不能複製 `data-ui`；A-R1 已由 W3 修好 |
| §5 動態卡片 | **保留＋替換** | 規則不變；「值由 R0.6 定」改成「由 W1 定、引用搬移由 W2-B 處理」 |
| §5.1 `data-key`／`data-go`／`data-goview` 格式表、解析規則、`<id>` 合法字元 | **保留**（相容契約） | 行號拿掉，改寫函式名（R0.1 的行號已失效） |
| §5.1「R0.6 切換身份時要維持的相容」①～④ | **保留**，主體改成 W1／W2-B | 內容一字不改 |
| §5.1 最後一點「之後補屬性時用 `data-key` 或 `data-part`」 | **廢止 `data-part`** | 新元件一律用 `data-ui`（§9）；資料身份照舊用 `data-key` |
| §6 禁止當作主要定位方式 | **保留** | 例子拿掉行號 |
| §7 既有 ID 保留 | **替換** | 數字改成 254 個；拿掉 `#pBack`；加 jmfix、D6、`data-imapf`、`data-cp`、`data-ui` |
| §8 舊測試和舊路由相容 | **保留＋替換** | G5 基準規則不變；主體由 R0.6 改成 W1／W2-B |
| §9 `data-ui` 寫法 | **新增** | |
| §10 key 變更契約 | **新增**（GPT N01） | |
| §11 `data-d6` 並存 | **新增**（D3） | |

## 1. 格式

```
component_key = <scope> "." <name> { "." <name> } [ <floors> ]     （<name> 共 1～4 段，所以整個 key 是 2～5 段）
<scope>       = 第 2 節的 scope 之一
<name>        = [a-z0-9][a-z0-9-]*
<floors>      = "@" <fl> { "," <fl> }
<fl>          = "f" <N> [ "-" <M> ]        （N、M 是 1 起算的樓層數字，M > N）
```

```
^[a-z][a-z0-9-]*(\.[a-z0-9][a-z0-9-]*){1,4}(@f[1-9]\d*(-[1-9]\d*)?(,f[1-9]\d*(-[1-9]\d*)?)*)?$
```

- 全小寫，單字之間用 `-`，層級之間用 `.`。**只用 ASCII**；不能有 `/`、`／`、空白、中文。
- `<scope>.<name>` 兩段就夠用的元件，不要硬補中間一層（例：`global.search`、`panel.root`）。
- 一個 key 只代表一種元件；不能把兩種東西寫在同一個 key 裡。
- 不放顯示文字（中文名、英文名）、座標、序號（nth-child、陣列索引）。
- 合法的樓層後綴：`@f1`、`@f1-2`、`@f2,f3`、`@f1,f3-5`。不合法：`@1`、`@f2-1`、`@f1-1`、`@f0`、`@F1`、`@f1;f2`。

### 1.1 正式驗證要三項都通過

1. 符合上面的正規表示式。
2. scope 在第 2 節的白名單裡。
3. `@` 後面每一段 `fN-M` 都要 M > N。

驗證案例（`keyvalidate_v4.py`，原始輸出見 `keyvalidate_v4_output.txt`）：

| 測試值 | 預期 |
|---|---|
| `map.legend.base-button@f1-2` | 合法 |
| `map.legend.base-button@f2-1` | 不合法（範圍） |
| `map.legend.base-button@f1-1` | 不合法（範圍） |
| `map.legend.base-button@f2,f3` | 合法 |
| `jmfix.view` | 合法（v4 新增） |
| `jmfixx.view` | 不合法：scope 不在白名單（v4 新增） |
| `global.jmfix-btn` | 合法（v4 新增） |
| `Global.search` | 不合法：格式（v4 新增） |

## 2. scope（第一段）

| scope | 用在 | 例子 |
|---|---|---|
| `global` | 全站只有一份、和分頁無關的元件：頁首、樓層選擇、上方選單、全站搜尋、路由、連結種類、列表共用機制 | `global.floor.trigger`、`global.search` |
| `<view>` | 只屬於一個分頁。view 名照 `VIEWS`，共 15 個：`map`、`monsters`、`items`、`npcs`、`props`、`recipes`、`dungeons`、`quests`、`equip`、`classes`、`bosses`、`report`、`jmfix`、`about`、`changelog` | `equip.filter.effect`、`jmfix.view` |
| `panel` | 右側資料面板 `#panel` 和它裡面的區塊（第二段寫資料種類） | `panel.root`、`panel.item.source-craft` |
| `popup` | 中間的彈出視窗 `#gvLayer`（只有這個） | `popup.layer`、`popup.window` |
| `floatmap` | 浮動地圖／路線視窗 `#rwin` | `floatmap.window` |
| `cwin` | 職業可用裝備視窗 `#cwin` | `cwin.window` |
| `imgzoom` | 看圖視窗 `.imgzoom` | `imgzoom.viewer` |

規則：
- 一個元件只屬於一個 scope。**同一個實體元素只能有一個 key**；R0.1 有 15 列是不同分工替同一個元素取了不同的 key，正式 key 見附錄 A1 的「正式 key」欄。
- 只在某一個分頁用的浮動視窗不算共用元件，要放在那個分頁的 scope 下（例：打包工具的預覽 → `report.jmpack.preview`）。
- 面板區塊一律用 `panel.<資料種類>.<區塊>`，不論它顯示在 `#panel`、彈出視窗還是內嵌模式裡。容器不同，邏輯元件還是同一個。
- `VIEWS` 新增分頁時，要同時把它加進白名單，並更新驗證程式。

### 2.1 view 容器一律叫 `<view>.view`（v4 新增）

- 15 個 `section#view-<view>` 的 key 一律是 `<view>.view`。
- R0.1 有 11 個寫成 `.view.section` 或 `.view.container`，在網站還沒用到任何 key 之前改名，對照表在附錄 A1。
- view 下層的元件照常往下分，例如 `map.view.stage`、`map.view.world`。

## 3. 全站元件和樓層元件

- 預設**不分樓層**：大部分元件每層都一樣，只有內容會隨目前樓層改變。
- 只有在**某幾層才存在**、或各層行為不同的元件，才加樓層後綴 `@f<N>`（例：`map.legend.dungeon-back@f1`）。
- R0.1 清冊有 11 個 key 帶樓層後綴；第一批的 49 個都沒有。
- 後綴只描述「元件出現在哪幾層」，**不能用來區分資料**。

## 4. 桌面和手機共用同一個 key

- 同一個功能在桌面和手機上外觀或位置不同，**仍然是同一個 key**，差異寫在清冊裡。
  - 例：`#codexTabs`（手機）和左欄 `.vtabs`（桌面）目前是兩個實體元素，key 分成 `global.codextabs` 和 `global.codextabs.vtabs`。
- 只在一種裝置上存在的元件照常命名，清冊註明「桌面專用」或「手機專用」。
- **禁止**為了桌面和手機各複製一份帶 `id` 的節點。R0.1 指出的 `syncVTabs` 問題（A-R1）已經由 W3 修好：複本會拿掉 id。
- **（v4 新增）複製 DOM 時也不能複製 `data-ui`**。要複製的話，複本只能放清冊上另外一個 key，或者不放。

## 5. 動態卡片：靠資料身份定位，不靠位置

- 重複出現的卡片（清單卡片、面板裡的連結列、地圖標記）**component_key 只寫到類別這一層**，不替每張卡片編號：`equip.list.card`、`map.marker.npc`。
- 要找某一張卡片時，用「**容器的 `data-ui`＋資料身份屬性**」：`[data-ui="equip.list.container"] [data-key="e|1760"]`。
- 資料身份的值（`<type>|<id>`）由 **W1** 決定；引用要怎麼搬到新的值，由 **W2-B** 處理。
  - 目前有 7 種值是陣列順序產生的流水號（`m<i>`、`n<f>_<i>`、`mq<f>_<i>`、`q<i>`／`f<f>q<i>`、`r|<索引>`、`e|x<k>`、`p|g<k>`），資料順序一變就會指到別的東西（B-R1）。
- 三種連結屬性的格式見 5.1；三者的**實體身份部分**必須一致，不是整條字串相同。

### 5.1 `data-key`／`data-go`／`data-goview` 的格式（相容契約，內容不變）

| 屬性 | 段數 | 格式 | 現有例子 | 讀取的地方 |
|---|---|---|---|---|
| `data-key` | 2 | `<type>\|<id>` | `e\|1760`、`m\|m0`、`i\|Wolf Fur` | `markSel`、`goView` 用 `[data-key="${type}\|${CSS.escape(id)}"]` 找 |
| `data-go` | 2 | `<type>\|<id>` | `n\|n3_0`、`r\|4`、`s\|xal` | `bindGo`、`renderP`、`gvRender` 用 `split("\|")` 取前兩段 |
| `data-goview` | 3 | `<view>\|<type>\|<id>` | `recipes\|r\|171`、`equip\|e\|1760` | `bindGo`、`renderP`、`gvRender`；第一段 `<view>` 目前沒有被讀（B-R7），但位置要留著 |

- **實體身份**＝`<type>|<id>`。同一筆資料的 `data-key`、`data-go`、`data-goview` 的後兩段必須相同。
- `<type>` 目前用到 `m e p i r n q s t c d`。
- **解析規則**：讀取時用 `split("|")` 再取前 2 段或 3 段，所以 `<id>` 裡如果有 `|`，後面的部分會被丟掉，而且不會報錯。`data-goview` 不能改成兩段。
- `<id>` 的字元：不能有 `|` 和 `"`，避免換行和控制字元。產生屬性時用 `esc()`；找元素時一律用 `CSS.escape(id)`。
- **W1／W2-B 切換資料身份時要維持的相容**（原 C v3 的 R0.6 條文，內容不變）：
  1. 段數不變（兩段／三段）；
  2. `<type>` 字母不變，或同時改所有產生和讀取的地方；
  3. 新的 id 不含 `|` 和 `"`；
  4. `data-key` 和 `data-go` 同一批改。
- **（v4 替換 C v3 的 `data-part` 提案）** 目前還沒有身份屬性的動態元素（地圖 NPC 標記、右側清單的列、面板的區塊標題…）：
  - 要標「這是哪一種元件」，一律用 `data-ui`；
  - 要標「這是哪一筆資料」，用 `data-key`（值由 W1 決定）；
  - **不再新增 `data-part` 或任何其他自訂的標記屬性。**

## 6. 不能當作主要定位方式的東西

| 不能用 | 原因 | 目前的例子 |
|---|---|---|
| `nth-child`／`:nth-of-type`／清單序號 | 篩選、排序、新增資料都會改變順序 | `.actf .af[data-i]`、`baseline_capture.js` 用第一張卡 `m\|m0` |
| 顯示文字（中英文名稱、標題） | 官方中文化、改名、翻譯都會改變 | `.zrow[data-tp]`、`h3.sec` 的文字、`#fRcNpc` 的 option 值 |
| 座標 | 校正、截圖推算會改變 | `data-rep="<f>\|<x>\|<z>"` 只能當參數 |
| 陣列索引產生的資料 id | 見第 5 節 | `r\|N`、`n<f>_N` |

可以當輔助、但不能當唯一依據：class、ARIA 屬性（`aria-pressed`、`aria-current`）、元素種類。

## 7. 既有 ID 和識別要保留

- 現有的靜態 `id` **全部保留**（目前 main 有 254 個不重複的 `id="…"`；R0.1 基準是 238 個）。
- component_key **不取代** id；`data-ui` 是額外加上去的屬性，不改 id、不改 class。
- 重構或拆分 `src/index.html` 時**必須維持不變**的識別：
  - 路由：
    - `#view-<view>`（15 個，含 `#view-jmfix`）
    - hash `#f{N}-{view}`（第 1 層的正規形式沒有前綴）
    - `VIEWS` 的名稱
    - `feedback` 會轉成 `report`
  - 面板和視窗：`#panel`、`#pBody`、`#pClose`、`#pCrumb`；`#gvLayer`；`#rwin`、`#cwin`。（**v4：拿掉 `#pBack`**，它在 2026-12-10 已經刪除）
  - 頁首：`#jmfixBtn`、`#collabBtn`、`#aboutBtn`、`#aboutMenu`、`#aboutInfo`、`#logBtn`、`#tourBtn`。
  - 修復分流地圖：`#jfWrap`、`#jmFix` 和 `#jmFix*`、`#jf*` 系列的 id。
  - 連結屬性：`data-go`、`data-goview`、`data-key`、`data-repgo`、`data-rep`、`data-route`、`data-spot`、`data-town`、`data-imap`、**`data-imapf`**、`data-eqcls`、`data-imgzoom`、`data-dgmap`、`data-under`、**`data-cp`**。
  - D6（W3）的屬性：**`data-d6`、`data-ri`、`data-rcfl`**。
  - 測試和導覽依賴的東西：
    - smoke.py／site_audit.js／baseline_capture.js 用到的 id；
    - `window.__*` 掛鉤，包括修復分流地圖的 10 個（`__JMFIX`、`__JMFIXB`、`__JMFIXS`、`__JMWP`、`__jmFix`、`__jmFixCheck`、`__jmFixChecks`、`__jmFixState`、`__jmFixTap`、`__jmRefAll`）；
    - 導覽 `saoTour` 的 9 個選擇器。
  - **`data-ui`：第一批 49 個 key 和它們所在的元素**（變更方式見 §10）。

## 8. 和舊測試、舊路由的相容

- 舊網址只有 `#f{N}-{view}` 和 `#{view}` 兩種，**不含資料 id**，所以命名規則和資料身份的變更都不會讓玩家的網址失效。不改 hash 格式；如果之後要讓網址帶資料，另外立規格，而且舊格式仍然要能用。
- `tests/fixed_links.json` 共 1,521 筆：entity 933、goview 538、route 37、search 13。
- 資料身份變更時的基準處理（屬於 W2-B 的範圍，這裡只寫 UI 這一端的期待）：**不能先把 baseline 和 fixed_links 全部重產，再拿新版對新版證明一致**。預期中的身份遷移，要依照已審查的對照表核對舊結果和新結果，確認沒有非預期的差異後，才能更新基準。
- smoke.py 寫死的 `q|mq1_33`、`q|mq1_15`、baseline_capture.js 的 `m|m0` 都是流水號；這些測試改寫時屬於 W2-B 的範圍。
- 新測試定位元素的優先順序：
  1. 靜態、唯一的 `id`；
  2. `data-ui`；
  3. 容器的 `data-ui` 或 `id`，加上 `data-key`。
  
  不要用文字或序號定位。

## 9. `data-ui` 的寫法（v4 新增）

- 寫在 HTML 標籤上：`<aside id="panel" data-ui="panel.root" hidden …>`。
- 用樣板字串產生的元素：寫在樣板字串的標籤裡。
- 用 `createElement` 產生的元素：在建立它的那一句後面，接著寫 `<變數>.setAttribute("data-ui","<key>");`。
- 值只能是**字面字串**，不能用變數或 `${…}` 拼出來，這樣才能用靜態掃描檢查。
- **網站程式（`src/index.html`）裡，除了核准的宣告位置以外，不能出現任何 `data-ui` 字串，也不能用 `dataset.ui`。** 也就是說，CSS、`querySelector`、`querySelectorAll`、`closest`、`matches`、`getAttribute` 這些都不能讀它。`data-ui` 只給測試、文件和重構時找元件用。
- **生命週期（v4.1）**：清單（`tests/ui_keys.json`）每個 key 都要寫 `present`，表示它什麼時候該出現幾個：
  - `always`：載入後一直存在，任何時候剛好 1 個；
  - `persist:<觸發>`：第一次觸發前 0 個，觸發後一直是 1 個（例：`report.jmpack.card` 在第一次進協作區後建立）；
  - `transient:<觸發>`：觸發時出現、關閉時消失（例：更新提示、看圖視窗、彈出視窗）。
  
  另外用 `multi` 表示能不能同時有好幾個。
- 每個 key 在 `src/index.html` 裡只能有一個宣告位置。標「可重複」的 key（例如 `popup.window`），是指執行時可以同時出現好幾個元素，不是指原始碼裡可以有好幾個宣告。

## 10. key 的變更契約（v4 新增，GPT N01）

同步更新 `tests/ui_keys.json` 是**必要條件**，但不夠。不同的改動有不同的要求：

| 改動 | 要求 |
|---|---|
| 改元件的內部實作，key、元素、選擇器都不變 | 一般的程式修改 |
| 元素換了位置或寫法，但 key 不變；選擇器跟著變 | 同一個 commit 更新 `tests/ui_keys.json` 的 selector 和插入點，並在 commit 訊息說明 |
| **key 改名、刪除，或改由另一個元素承載** | 要先提出相容性評估（誰在用這個 key、改了會怎樣），經 GPT 審查、站長核准後才能改；清冊的對照表要記下舊 key → 新 key |
| 新增 key | 走新一批的規格流程（規格 → GPT 審查 → 站長核准） |
| 替既有的標記屬性（例如 `data-d6`）所在的元素加上 `data-ui` | 見 §11 的條件；原有屬性不能改 |

## 11. `data-ui` 和 `data-d6` 並存（v4 新增，D3）

- W3 的 `data-d6` 屬性和它的值**保持原樣**。
- 每個 `data-d6` 值各對應一個清冊 key，對照表在附錄 A2。共 8 個值，每個值都是一種獨立的區塊元件：
  - 物品面板：`craft`、`sell`；
  - 配方視窗：`where`、`samefl`、`alsobuy`、`othbuy`、`alsocraft`；
  - NPC 面板：`npccand`。
- 已經有 `data-d6` 的元素，第一批不另外加 `data-ui`。
- **（v4.1，GPT 複審 N10）之後要替這 8 個區塊加上 `data-ui`**，是「既有 D6 元件新增 UI 標記」，不是 §10 的「改由另一個元素承載」。條件如下：
  1. `data-d6` 屬性和它的 8 個值**照舊保留**，不改名、不拿掉、不改產生方式。W3 的測試和 D6 的驗收繼續用 `data-d6`。
  2. `data-ui` 加在**同一個元素**上，值用附錄 A 的 key。兩個屬性並存，不能用其中一個取代另一個。
  3. 走新一批的規格流程（§10「新增 key」），而且規格要附上 W3 的確認：D6 的 smoke 和驗收不受影響。
  4. `recSrcHTML` 的 4 個值是用樣板 `data-d6="${k}"` 產生的。要加 `data-ui` 時，同一個樣板只能寫字面字串（§9），所以要先設計怎麼讓 4 個 key 各自是字面字串，再提規格。
- 不符合上面條件、要拿掉或改名 `data-d6` 的，屬於 W3 的範圍，W2-A 不做。
