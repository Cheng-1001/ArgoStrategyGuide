# W2-A 第三批：基準例外與合併驗收決定（v6）

- 版本：v6（2026-12-25），取代 v5（SHA-256 `e9347eaa9e860a58592428390a1749aaa34641f7fb0da62f2fbe29a3b51600f1`，GPT 審查 FAIL：只有 M01-R1 一項必改；站長沒有核准過 v5）。
- 狀態：**等 GPT 限定差異複審、站長核准**。核准前不能用新版腳本做正式整合或發布。
- 依據：站長 2026-12-24「核准並現在開始」核准的《main 再推進處理決定》，和 GPT 對決定 v5 的審查。
- **適用範圍：只有 W2-A 第三批。**
- 和 v5 的差異只有 §9.1（M01-R1、註解），和 v4 的差異見 §9.1、§9.2；其他條件一字不改。規格 v2、附錄 B v1、`BASE_SHA`、候選 `ada515032d6d3e5d4122989339bb41dec11dd209`、`run_gates_b3_v1.sh` 都不變。
- **存檔**：候選裡 `docs/uiinv/r0.2/b3/` 的 v4 文件和腳本維持原樣，不夾帶 v6。v6 文件和新腳本另外保存、固定雜湊；要存進 repo 時另走文件存檔程序。

## 1. 正式執行依據

| 文件 | SHA-256 |
|---|---|
| 第三批規格 v2 | `3e121bad2d851c0ea63d13cf9a1418f5a14560e9de2ef1bdc4a6e5897e53dea2` |
| 第三批附錄 B v1（核准清單） | `07a1faa0fe22693b3406717d6002346d1e40c942bf258502b744162470582d90` |
| 整合驗收腳本 `integrate_b3_v5.py` | `237c330a62536707780edcaf755b1b372fe56f60ce5696509722ce5af179a198` |
| 發布腳本 `publish_b3_v5.sh` | `137308485a0d765b40a1137d6820f2fbe300a85f27de430a0ffe11d5050919f9` |
| 本文件（核准後的版本） | 核准時另記 |

兩支腳本固定使用的已審工具（腳本開始時、跑 G-M6 前各核對一次，不符就停止）：

| 工具 | 用途 | SHA-256 |
|---|---|---|
| `run_gates_b3_v1.sh` | G-M6（G-C1～G-C8） | `34093bb62077b99b98fe2bb521551ba51df82b9b23d71cfe3615b77645708544` |
| `ui_insert_gate_b3_v1.py` | G-M4、G-C2、G-C3 | `b58d86820d41e686936beeb58227390351393416378a441be36fb89b34bad252` |
| `ga8_run_b2_v1.sh` | G-C8 | `6fd02cf29ae6bb64dcb757de08c2914a74c972c1020a6209578d592b13475a3b` |
| `site_audit_full.js` | G-C8 | `3f1fa5399aa0353f4caa7632d9a61582942b95e7779c32e6922686b62602e58c` |
| `base_advance_check_b3_v1.py` | G-M2 的 Git raw 解析（沿用它的 `check_raw`、`RAW_RE`） | `8972b584178de2a85df12ccacfd3d823ac468a45f90ceade2fadcf926a22c4d6` |

規格 v2、附錄 B v1、G-C1～G-C8 **一字不改**。兩份文件不同的地方以本文件為準，但只限 §2 列出的步驟。

**§4、§5 的 G-M1～G-M7 是規格 v2 §6（實作流程）、§7（和其他工作線的先後）、§8（驗收）之外的有限補充**：只補「固定基準之後，怎麼把驗過的候選和最新的 main 合在一起、怎麼發布」。規格 v2 的 Gate 一項都不放寬、不取代。

## 2. 這份例外改了什麼

### 2.1 固定的實作基準

```text
BASE_SHA=a3db45617085d62790624cf8586da12ebff7aeda
```

這是規格 v2 審定、模擬實作和完整 Gate（`sim_run3.txt`）用的基準。整合驗收腳本把它寫成常數，不從參數讀。

### 2.2 取代規格 v2 §6.1 的哪些步驟

| 規格 v2 §6.1 | 本文件 |
|---|---|
| 第 1 步：讀 `origin/main` 當作新基準 | **取代**：不使用 `origin/main` 重新選擇 `BASE_SHA`，固定 §2.1 的值（`git fetch` 仍要做，用在下面的祖先檢查） |
| 第 2 步：和 `a3db4561` 相同就直接開始 | **取代**：一律用 `a3db4561` 開始 |
| 第 3 步：不同就跑 `base_advance_check_b3_v1.py`，回傳 1 要審查 | **移到合併前並改寫**：改成 §4 的 G-M2（分級例行檢查），實作開始前不跑 |
| 第 4 步：建兩個乾淨、獨立的 worktree，先檢查是空的 | **保留**（`../w2a-b3-impl` 分支 `w2a/uiinv-r02-batch3`、`../w2a-b3-base` detached，都從 `BASE_SHA` 建） |
| 第 5 步：兩份核准清單從 repo 外面讀，先確認 SHA-256 | **保留** |

開始前另外加一個檢查（條件判斷，不符就停止）：

```bash
set -euo pipefail
B=a3db45617085d62790624cf8586da12ebff7aeda
git fetch origin main || { echo "停止：git fetch 失敗" >&2; exit 1; }
M=$(git rev-parse --verify 'FETCH_HEAD^{commit}') || { echo "停止：讀不到 FETCH_HEAD" >&2; exit 1; }
[ "$(git rev-parse --verify "$B^{commit}")" = "$B" ] || { echo "停止：本機沒有 BASE_SHA" >&2; exit 1; }
git merge-base --is-ancestor "$B" "$M" || { echo "停止：BASE_SHA 不在 main 的歷史上" >&2; exit 1; }
```

### 2.3 不變的部分

- 規格 v2 §6.2（可以改的檔案）、§6.3（完成後）、§6.4（G-C1～G-C8）**全部不變**，不放寬任何條件。
- **規格 v2 §7 和 W1 的先後仍然適用**：W1 分支（例如 `claude/w1-baseline-qcd`，會改 `tests/baseline_capture.js`、`tests/fixed_links.json`）在第三批發布前合併到 main 的話，原本在實作前做的重定（送 GPT 審查受影響的部分、G-C6 的 `fixed links checked 1521` 依新的 `fixed_links.json` 重定）**延到整合前做**：這兩個檔案不在 G-M2 的例行範圍，G-M2 會停止送審（§8 的 n_fixed），審查通過、數字重定之前不繼續。
- **G-M2 不取代任何資料工作線的核准**：例行放行只表示「這些改動不影響第三批的整合驗收」，不代表 W2-A 認可資料內容。回報收件的核准（審核員、JM-RECEIPT-STOP-01、PD 的推送前掃描、W1／JM 對資料的決定）照各自的程序，和本 Gate 無關；W2-A 也不因為 G-M2 放行就去改、收或刪這些資料。
- 本文件和兩支腳本放進 `docs/uiinv/r0.2/b3/`（§6.2 已經允許這個資料夾）。

## 3. 流程

| 步驟 | 內容 | 不通過時 |
|---|---|---|
| 1. 實作 | 照規格 v2 §6.1 第 4～5 步、§6.2～§6.4，在 `BASE_SHA` 上實作，記下 `CANDIDATE_SHA`，跑 G-C1～G-C8（`ALL GATES PASSED`、rc=0）。實作分支不推送 | 停止，回報站長 |
| 2. 實作審查 | 實作報告送 GPT 審查；結論寫成審查紀錄（§3.1） | 依審查修正 |
| 3. 整合驗收 | GPT 實作審查 PASS、站長同意進入合併階段後，跑 §4 的 G-M1～G-M6 | 停止，依 §6 處理 |
| 4. 整合審查 | 整合驗收結果送 GPT 審查；結論寫成審查紀錄 | 依審查修正 |
| 5. 發布 | 站長另外授權推送：W2-A 把「授權行」（§5.1）交給站長，站長在授權訊息裡逐字回覆這一行；W2-A 把站長的訊息原文存檔，寫成發布授權紀錄，照 §5 發布（G-M7） | 停止，依 §6 處理 |

每一步不通過就停止，回報站長，不能事後追認。

**轉寫要逐步對照原文**（M05-1）：W2-A 寫的審查紀錄和發布授權紀錄只是原文的轉寫。每一步開始前（G-M1、G-M2 續行、發布的每個模式），腳本都重新讀原文、核對雜湊，並要求原文裡有逐字相符的確認行或授權行；轉寫的結論、階段、對象、授權範圍和原文對不上，就停止，不採用轉寫的內容（§8.2 g_noline、g_wrongline，§8.4 S50～S55）。

### 3.1 審查紀錄（GPT M05、M05-1）

GPT 的審查原文存成檔案，W2-A 另外寫一份 JSON 紀錄，腳本只認這份紀錄，**而且紀錄要能用原文自己的文字證明**：

- 送審時，W2-A 在給 GPT 的指示裡附上「確認行」，請 GPT 在**結論是 PASS 時**於審查結尾逐字寫出這一行；結論不是 PASS 就不要寫：

  ```text
  W2A-B3-VERDICT: PASS stage=<階段> <target 欄位依名稱排序，每一欄寫成 名稱=值，用一個空白分隔>
  ```

  例如整合審查：`W2A-B3-VERDICT: PASS stage=integration INT=<完整 SHA> integration_record_sha256=<64 碼>`。
- 腳本由紀錄的 `stage` 和 `target` 算出這一行，要求 GPT 原文裡有一整行（去掉前後空白後）逐字相等；沒有這一行、對象不同、寫成 CONDITIONAL PASS 都停止（§8.3）。所以轉寫的 `verdict`、`stage`、`target` 一定是 GPT 自己寫過的。
- 紀錄格式：

```json
{"kind": "w2a-b3-review", "stage": "impl | main-diff | integration", "verdict": "PASS",
 "target": {…依階段，見下表…}, "gpt_text": "<同資料夾的 GPT 原文檔名>", "gpt_text_sha256": "<原文的 SHA-256>"}
```

- `verdict` 必須**剛好是字串 `PASS`**；FAIL、CONDITIONAL PASS、小寫、沒寫（待審）都不算（§8.2 g_revfail、g_revcp，§8.3）。
- `target` 的欄位要剛好是下表那幾個，每一欄都要等於實際值；GPT 原文的 SHA-256 要相符。
- 紀錄是 W2-A 依 GPT 原文轉寫的，原文和雜湊一起保存，可以對照；GPT 的結論不是 PASS 就不寫成 PASS。
- 原文檔案：GPT 回覆的全文，原樣存成 UTF-8 文字檔（由站長轉貼的內容），和紀錄放在同一個資料夾；之後不能改（雜湊固定在紀錄裡，發布授權紀錄再綁定整合審查紀錄的雜湊）。

| 階段 | `target` |
|---|---|
| `impl`（實作審查） | `BASE_SHA`、`CANDIDATE_SHA`、`impl_gate_log_sha256`（實作驗收紀錄的 SHA-256） |
| `main-diff`（非例行 main 差異的審查，§4 G-M2） | `BASE_SHA`、`REVIEWED_MAIN_SHA`、`raw_diff_sha256`、`full_diff_sha256` |
| `integration`（整合審查） | `INT`、`integration_record_sha256` |

## 4. 合併前的整合 Gate（G-M1～G-M6）

全部由 `integrate_b3_v5.py` 執行。回傳值：**0**＝整合驗收通過（只有這時才寫正式的 `integration_record.json`）；**1**＝停止（條件不符或要送審）；**2**＝參數、環境、輸入檔、JSON、編碼、Git 輸出異常（N05：這些例外都會被接住回傳 2）；**3**＝測試用 `--skip-gm6`（只寫 `TEST_ONLY_skip_gm6.json`，不寫正式紀錄，不能當驗收通過）。

```bash
python3 -I integrate_b3_v5.py --repo <repo> --cand <CANDIDATE_SHA> --main <MAIN_SHA> \
  --impl-gate-log <實作驗收紀錄> --impl-review <實作審查紀錄> [--main-review <main 差異審查紀錄>] \
  --work <新資料夾> --out <新資料夾>
```

- `BASE_SHA`、兩份核准清單（路徑和雜湊）、工具（路徑和雜湊）都是腳本裡的常數，不能從參數換掉。
- `--work`、`--out` 必須是**還不存在**的資料夾（每次驗收都用新的，不混用舊結果；§8.2 g_outreuse）。
- `MAIN_SHA` 由 §2.2 的方式讀 `FETCH_HEAD` 取得，之後整合一律用這個值，不中途換。

### G-M1：實作驗收已完成

1. 實作驗收紀錄裡有 `BASE_SHA=<§2.1>`、`CANDIDATE_SHA=<參數>` 兩行，**最後兩個非空行**剛好是 `ALL GATES PASSED  BASE_SHA=…  CANDIDATE_SHA=…` 和 `rc=0`。
2. 實作審查紀錄（`stage=impl`）是 PASS，`target` 的 `CANDIDATE_SHA`、實作驗收紀錄的 SHA-256 和實際相符；GPT 原文裡有逐字相符的確認行（§3.1，v4 新增；G-M2 續行用的 `main-diff` 紀錄也一樣）。
3. `CANDIDATE_SHA` 是 `BASE_SHA` 的後代；`BASE_SHA..CANDIDATE_SHA` 符合 G-M3 的模式契約（只改規格 v2 §6.2 的路徑、五個既有檔案只能 `M 100644→100644`）。

### G-M2：main 的改動分級檢查

1. `MAIN_SHA` 是 `BASE_SHA` 的後代。
2. Git raw 解析**直接沿用**已審的 `base_advance_check_b3_v1.py`：用它的 `check_raw`、`RAW_RE`，解析迴圈照抄（非空輸出要以 NUL 結尾、每筆是「標頭 NUL 路徑 NUL」、狀態和新舊模式及物件編號一致、`--no-renames` 下出現 R／C 就停止、模式只能是已知的值…）。格式異常回傳 2（§8.3 的 11 案，含 GPT 重現的「缺最後的 NUL」）。
3. 每一筆都要是 `A`（`000000`→`100644`）或 `M`（`100644`→`100644`）；刪除、類型或模式改變、符號連結、子模組一律停止送審。
4. 只有下面四種可以例行放行，**其他任何路徑都停止送審**（包括 `jmmeta.js`、`formcfg.js`、`tiles/`、`src/`、`tests/`、資料檔、`registry/`、工具）：

| 路徑 | 例行放行的條件（全部要成立，任何一項不成立就停止送審） |
|---|---|
| `reports.js`（M） | ① 新舊兩版整份逐字等於 Apps Script 的寫法（`buildReports_` 的 `JSON.stringify(list, null, 1)`）；② 開頭說明不變；③ **原有紀錄逐筆用保留型別和欄位順序的序列化比較**，完全相同、順序不變，新紀錄只加在最後（M02-1：數字變布林、整數變小數、欄位順序改變、內容改寫、同編號取代，都停止；§8.3）；④ 新紀錄的欄位和順序剛好是 `publishRow_` 的 `id type floor name date img imgs raw source`（`review` 選填、在最後）、編號 `R` 加 4 碼不重複、種類是表單的 8 種之一、`source` 是 `form`、樓層是整數（不是布林）或 null、日期是真實存在的 `YYYY-MM-DD`、`raw` 是字串對字串；⑤ `imgs` 剛好是 `reports/<編號>.jpg`、`reports/<編號>-2.jpg`…，`img` 是第一張或 null；探索地圖回報不能有截圖（JM-RECEIPT-STOP-01 只收件） |
| `reports/R####(-n).jpg`（A） | 被這次的新紀錄引用，新紀錄引用的也都要在這次新增（不多不少）；**內容**：開頭是 JPEG 標記、結尾是 JPEG 結束標記、Pillow 讀得出來而且格式是 JPEG、最長邊不超過 1600（Apps Script `imageBlob_` 縮圖的大小）、檔案不超過 2 MB（既有 34 張：最長邊 1600、最大 366 KB）。限制：截斷後又補上結束標記、仍然解得開的檔案，從格式判斷不出來 |
| `pending.js`（M） | 逐字等於 Apps Script 的寫法（`syncPending_`）；開頭說明不變；欄位剛好是 `updated`、`list`；每一項的欄位和順序剛好是 `pendingList_` 的 `id type floor date status`（退回的是 `id type floor date rdate status`）；**編號不重複**；`updated`、`date` 是真實存在的 `YYYY-MM-DD HH:mm`，`date` 不晚於 `updated`；狀態是 pending／approved／error／rejected；退回日期是真實日期、不早於送出日；樓層是整數或 null；種類是 8 種或 `other` |
| `CLAUDE.md`（M） | `MAIN_SHA` 的 `CLAUDE.md` 和已審查的 `821d805d8f186526da1f9b6330a21478c998b6f2` 那一版逐位元組相同（blob `74847aac6ed73f4c276c02d437f919b2def86b99`）；之後再有改動就停止送審 |

5. **停止送審之後怎麼繼續**（M02-2）：
   1. 把 `BASE_SHA..REVIEWED_MAIN_SHA`（`REVIEWED_MAIN_SHA` 是停止時的 `MAIN_SHA`）的完整差異送 GPT 審查。
   2. GPT 審查 PASS 後，寫成審查紀錄（`stage=main-diff`），綁定 `REVIEWED_MAIN_SHA`、raw 差異（`git diff --raw -z --no-abbrev --no-renames --no-ext-diff --no-textconv`）的 SHA-256、完整差異（`git diff --binary --full-index --no-renames --no-ext-diff --no-textconv`）的 SHA-256。
   3. 重跑整合驗收時加 `--main-review <紀錄>`：腳本重新計算兩個差異雜湊，必須和紀錄相同；`REVIEWED_MAIN_SHA` 要在 `BASE_SHA` 和新的 `MAIN_SHA` 之間。
   4. 之後只對 `REVIEWED_MAIN_SHA..MAIN_SHA` 做上面的例行檢查。這一段裡任何非例行的改動（包括再改到已審查過的檔案）都照樣停止，再送審時整段 `BASE_SHA..新的 MAIN_SHA` 重新綁定一份紀錄。
   5. 沒有略過 G-M2 的參數。
   6. 實測：§8.2 m_reviewed、m_rev_then_ok、m_rev_then_bad、m_rev_badhash。

`dd3b7817` 相對 `BASE_SHA` 的改動（`reports.js` 加 R0053、`CLAUDE.md` 加已審查的一行）照這個表可以例行放行（§8.1）。

### G-M3：建整合候選，逐類核對內容和模式

建兩個本地 commit（**都不推送**），各放在新的、乾淨、獨立的 worktree：

- **比較基準 `start`**（v5，M01）：只由 G-M2 設定，不能從參數指定。沒有 main 差異審查紀錄時是 `BASE_SHA`；有審查紀錄、而且原文確認行、兩種差異雜湊、祖先關係都通過時，是 `REVIEWED_MAIN_SHA`。不和未審的 `MAIN_SHA` 比。
- **建置前**（M03-1、v5 M01、M02）：MB、INT 建置前和 G-M6 前各查一次。
  - `src/build.py`、`tools/check_refs_load.js`、`tools/check_refs_vocab.json`、`registry/` 要和 `BASE_SHA` 相同。
  - **唯一的例外是 `tools/check_refs.py`**：`start` 的內容和 `BASE_SHA` 不同時，SHA-256 必須剛好是這次審查的 `634cfaf8ede259d17e523523a3b369b29a30bee13317fd49bb86a958685e8fff`、模式 `100644`，工作目錄才改和 `start` 比。之後這個檔再改、或其他建置工具改動，就算 main 差異審查 PASS 也停止，要另出決定。
  - 暫存區對基準、工作目錄對基準、工作目錄對暫存區**分開檢查**，三項都要相同。
  - **直接核對工作目錄的實際檔案**（v6，M01-R1）：不經過 Git 的暫存區和設定，所以 `assume-unchanged`、`skip-worktree`、`core.filemode=false` 都不能讓改動漏掉。
    - 用 `git ls-tree -r` 從核准的 commit 取得每個固定依賴的路徑、模式、blob，`registry/` 遞迴。
    - 實際檔案集合要完全相同，缺檔、多檔都停止。
    - 路徑上任何一層是符號連結、或不是一般檔案，就停止。
    - 實際執行權限要和核准模式相同；實際位元組算出的 Git blob 雜湊要相同。
    - 讀檔或 Git 指令失敗時回傳 2，不會當成相同。
    - `src/`、`tools/` 的實際檔案集合也要等於該 worktree 的 `HEAD`（W2-A 加的：已加進暫存區的同名模組，原本的未追蹤檢查列不出來）。
  - 上述範圍，加上 `src/`、`tools/` 兩個資料夾（執行時會先從自己的資料夾找模組），不能有未追蹤的檔案，**被 `.gitignore` 排除的也算**。
  - 間接依賴：`build.py`、`check_refs.py` 只匯入 Python 標準函式庫，`check_refs_load.js` 只用 Node 內建模組。`tools/registry_inventory.py` 不在建置、引用檢查或 G-C1～G-C8 的執行路徑裡（只有 `registry_*` 工具和測試用到），所以不列入固定雜湊；它的改動仍在 main 差異審查範圍。
- **整合比較基準 `MB`**：從 `MAIN_SHA` 開始，跑 `python3 src/build.py`。改動只能是 `index.html`，有改動就 commit（訊息「重新建置：外部資料檔的快取網址」），沒有改動就 `MB=MAIN_SHA`。`MB` 和 `MAIN_SHA` 的差異只能是 `index.html` 的內容（`M 100644→100644`）。
- **整合候選 `INT`**：從 `MB` 開始，`git merge --no-ff CANDIDATE_SHA`：
  - **沒有衝突**：跑 `python3 src/build.py`，改動只能是 `index.html`，有改動就另外 commit。
  - **有衝突**（實測一定會有，`sao-build` 那一行兩邊不同）。只有在下面全部成立時才處理，否則停止送審：
    1. 未合併的路徑**剛好只有** `index.html`（§8.2 c_conflict：`CLAUDE.md` 也衝突就停止）。
    2. 衝突只來自建置產物：`MB` 的 `index.html` 除了 `sao-build` 和 `?v=` 以外和 **`start`** 相同（v5；不管有沒有衝突都檢查）；候選的 `index.html` 已在實作驗收的 G-C3b 證明和自己的原始碼一致。
    3. 用 repo 裡原來的 `python3 src/build.py` 從合併後的原始碼**整份重新產生** `index.html`（不手改、不用整份 ours／theirs），結果不能有整行的衝突標記，然後 commit。
  - 實測：`MB` 的 `sao-build` 是 `4cf1f575ff`，候選是 `526cac484b`，重新產生後是 `8323209e36`，和 GPT 算的相同。
- 整合紀錄多兩欄（v5）：`compare_base`（實際的 `start`）、`build_dep_exceptions`（實際用到的例外路徑和雜湊）；輸出也印出 MB、INT 的執行路徑。
- `INT` 要同時是 `MB`、`CANDIDATE_SHA`、`MAIN_SHA` 的後代。

逐類契約（用 `git diff --raw` 比內容、模式和是否存在）：

| 類別 | 條件 |
|---|---|
| 第三批不能改的路徑（規格 v2 §6.2 五個檔案和 `docs/uiinv/r0.2/b3/` 以外） | `INT` 和 `MAIN_SHA` 完全相同 |
| `tests/ui_keys.json`、`tests/ui_keys_test.js`、`docs/uiinv/r0.2/b3/` | `INT` 和受審的 `CANDIDATE_SHA` 完全相同（內容和模式） |
| 模式契約（`BASE_SHA→CANDIDATE_SHA`、`MB→INT` 兩段都查） | 只能動上面兩列的路徑；`src/index.html`、`index.html`、`tests/ui_keys.json`、`tests/ui_keys_test.js`、`CLAUDE.md` 只能 `M 100644→100644`，`INT` 裡五個都是一般檔案（`100644 blob`）；`docs/uiinv/r0.2/b3/` 只能新增或修改一般檔案（§8.2 c_mode） |
| `src/index.html` | 由 G-M4 檢查：相對 `MB` 只多了 32 個核准的插入 |
| `index.html` | 由 G-M4、G-M5 檢查 |
| `CLAUDE.md` | 候選相對 `BASE_SHA` 的修改只能是含 `tests/ui_keys.json` 的那一列；`INT` 要逐字等於「`MAIN_SHA` 的內容，把那一列換成候選的新內容」 |

G-M4～G-M6 只在上面全部成立之後才跑。

### G-M4：插入契約照舊

用固定的 `ui_insert_gate_b3_v1.py`，基準是 `MB` 的 `src/index.html`、`index.html`、`tests/ui_keys.json`，候選是 `INT` 的同三個檔案。條件和 G-C2、G-C3 完全相同。

### G-M5：建置一致性

1. `MB`、`INT` 各自再跑一次 `python3 src/build.py`，之後 `git status --porcelain` 都是空的。
2. 兩邊的 `index.html`：本地 script 清單和 `src/index.html` 完全相同（不缺、不多、不重複、同順序），每一個 `v` 都等於檔案 MD5 的前 8 碼。
3. `MB` 相對 `MAIN_SHA`：正規化 `sao-build` 和 `?v=` 之後逐字相同；每一個改到的 `?v=`，檔案都要在 `BASE_SHA..MAIN_SHA` 的改動裡。

### G-M6：整合後重跑 G-C1～G-C8

跑 G-M6 前再核對一次工具雜湊。`bash run_gates_b3_v1.sh <MB 的 worktree> <INT 的 worktree> <MB> <輸出資料夾>`：回傳 0，而且**最後一個非空行**是 `ALL GATES PASSED  BASE_SHA=<MB>  CANDIDATE_SHA=<INT>`。

- 這組紀錄是**整合驗收**，和 §3 第 1 步的實作驗收分開存放，不能互相代替。
- G-C6 的 1521 只在 G-M2 沒有停止（`tests/fixed_links.json` 沒改）時適用（§2.3）。

### 整合紀錄（G-M6 通過才寫）

G-M6 通過後，才寫 `integration_record.json`（欄位順序固定），並印出它的 SHA-256：

| 欄位 | 內容 |
|---|---|
| `kind`、`result` | `w2a-b3-integration`、`INTEGRATION PASSED` |
| `BASE_SHA`、`CANDIDATE_SHA`、`MAIN_SHA`、`MB`、`INT`、`INT_TREE` | 這次整合的身分 |
| `approved_sha256`、`batch2_sha256`、`tools_sha256`、`integrate_script_sha256` | 核准清單、工具、整合腳本本身的雜湊 |
| `impl_gate_log_sha256`、`impl_review_record_sha256`、`main_review_record_sha256` | 實作驗收紀錄、實作審查紀錄、main 差異審查紀錄（沒有就是 null） |
| `gm6_rc`、`gm6_log_sha256`、`gm6_manifest_sha256` | G-M6 的回傳值（0）、完整輸出 `GM6.txt` 的雜湊、G-M6 所有子 Gate 輸出檔的清單 `GM6_MANIFEST.sha256` 的雜湊 |

## 5. 發布（G-M7，要站長另外授權推送）

全部由 `publish_b3_v5.sh` 執行。回傳值依「推送 main 走到哪一步」分三段（M04-2a）：

| 回傳 | 意思 | 之後 |
|---|---|---|
| **0** | 完成 | 繼續下一個模式 |
| **1** | 停止，**main 沒有被推送**：還沒執行推送 main，或推送被拒絕而且已確認遠端 main 不包含 `INT` | 依 §6 處理 |
| **4** | 已經執行推送 main，但**無法確認發布狀態**，或推送回報失敗但 `INT` 已在遠端 main | 停止回報站長；不重推、不重做 |
| **5** | **已經確認發布**（遠端 main 包含 `INT`），但之後的紀錄、PR 確認或事後確認失敗 | 停止回報站長；保留「已發布」的事實，不當成沒有發布，不重推 |

- `branch`、`main` 兩個模式在推送 main 之前的任何失敗都是 1；`main` 模式在推送 main 的指令開始之後，失敗只會是 4 或 5（腳本用 `set -E` 和 `ERR` 陷阱，依 `PHASE`＝`before_push`／`pushed`／`confirmed` 決定回傳值；沒預料到的指令失敗也照這個規則）。
- `prcheck`、`postcheck` 只在 main 已經發布之後執行，所以任何失敗都是 5。
- 推送 main 之前先確認輸出檔寫得進去（`push_main.txt`、`published.txt`），寫不進去就回傳 1、不推送（§8.4 S25）。

### 5.1 發布前

1. **三份紀錄互相綁定**（M04-1、M04-1a、M05-1），每個模式開始時都重新核對：
   - **整合紀錄**：SHA-256 等於參數；欄位和順序固定（v5 多了 `compare_base`、`build_dep_exceptions`；例外只能是空的或 §4 G-M3 那一個，沒有 main 差異審查時比較基準必須是 `BASE_SHA`、不能有例外）；`result` 是 `INTEGRATION PASSED`、`gm6_rc` 是 0；`BASE_SHA`、核准清單、工具雜湊是固定值；**`integrate_script_sha256` 必須等於已審的 `integrate_b3_v5.py`（`f4e74ca4…`，寫在發布腳本裡）**（M04-1a）。
   - **G-M6 輸出**（M04-1a）：同資料夾的 `GM6.txt` 雜湊相符、最後兩個非空行是這個 `MB`／`INT` 的 `ALL GATES PASSED` 和 `rc=0`；`GM6_MANIFEST.sha256` 雜湊相符，而且**列的檔案剛好是下面 27 個必要輸出檔**（依名稱排序，沒有漏列、重複或多列）；`GM6/` 資料夾裡實際的檔案也剛好是這 27 個（沒有缺檔、沒有多的檔），每一個都是一般檔案、內容和清單的雜湊相同。

     ```text
     GC1_files.txt GC1_files.z GC2_GC3.txt GC3b_build.txt GC4_base.txt GC4_cand.txt GC4_data_base.txt GC4_data_cand.txt
     GC4_static.txt GC5_smoke.txt GC6_base.txt GC6_cand.txt GC7_base.txt GC7_cand.txt GC7_report_base.md GC7_report_cand.md
     GC8.txt base_index_html base_src_index_html base_tests_ui_keys_json cand_index_html cand_src_index_html cand_tests_ui_keys_json
     gc8/audit_base.json gc8/audit_cand.json transfer_base.txt transfer_cand.txt
     ```

   - **整合審查紀錄**（`stage=integration`）：PASS，對象剛好是這個 `INT` 和整合紀錄的 SHA-256；GPT 原文雜湊相符，**而且原文裡有逐字相符的確認行**（§3.1）。
   - **發布授權紀錄**（M05-1）：由站長的授權訊息原文轉寫。W2-A 在請站長授權時提供下面這一行，站長在授權訊息裡逐字回覆：

     ```text
     W2A-B3-PUBLISH-AUTH: INT=<完整 SHA> branch=w2a/uiinv-r02-batch3-int<N> repo=Cheng-1001/ArgoStrategyGuide remote=https://github.com/Cheng-1001/ArgoStrategyGuide integration_record=<整合紀錄 SHA-256> integration_review=<整合審查紀錄 SHA-256>
     ```

     站長的訊息原文存成 `auth_text` 檔（UTF-8，和紀錄同資料夾）。紀錄格式如下，欄位和順序固定，每一欄都要和實際相符；`auth_text` 的雜湊要相符；腳本由紀錄的值算出授權行，**站長原文裡要有一整行逐字相等**。所以授權的 INT、分支、repo、網址、綁定的整合紀錄和整合審查紀錄都是站長自己寫過的；整合審查紀錄的雜湊又綁定了 GPT 原文。`CONFIRM_INT` 環境變數保留，用來防止操作錯誤，但不取代這份紀錄。

     ```json
     {"kind": "w2a-b3-publish-auth", "INT": "<完整 SHA>",
      "target_repo": "Cheng-1001/ArgoStrategyGuide", "target_remote_url": "https://github.com/Cheng-1001/ArgoStrategyGuide",
      "branch": "w2a/uiinv-r02-batch3-int<N>", "integration_record_sha256": "…", "integration_review_record_sha256": "…",
      "auth_text": "<同資料夾的站長原文檔名>", "auth_text_sha256": "…", "authorized_at": "…"}
     ```

     `target_repo` 必須是 `Cheng-1001/ArgoStrategyGuide`（寫在發布腳本裡）；`target_remote_url` 必須是這個 repo 的 GitHub 網址（`https://github.com/Cheng-1001/ArgoStrategyGuide`，可以帶 `.git`）。
2. **Git**：`INT` 是 commit，`INT^{tree}` 等於紀錄的 `INT_TREE`；`INT` 是 `MAIN_SHA`、`MB` 的後代。
3. **遠端網址**（M04-1b）：`git remote get-url --all <remote>`（讀取網址）和 `git remote get-url --push --all <remote>`（推送網址）**各自剛好一行**，而且都等於授權的 `target_remote_url`；兩個指令都套用 git 的網址改寫設定（`insteadOf`／`pushInsteadOf`），所以比的是 git 實際會連的網址。只要有第二個網址、或推送網址指到別的地方，就在任何推送之前停止（§8.4 S40～S44）。發布時查 GitHub API 用的 repo 也是同一個 `target_repo`。兩個網址存成 `<模式>_remote_urls.txt`。
4. **main 的規則和權限**（M04-2，推整合分支和推 main 前各查一次，不符就停止）：
   - `gh api repos/<repo>`：`full_name` 是授權的 repo、`default_branch` 是 main、`permissions.push` 是 true。
   - `gh api repos/<repo>/rules/branches/main`：這是**所有適用於 main 的有效規則**（不只單一 ruleset），剛好兩條：`deletion`、`non_fast_forward`，來源都是這個 repo，不帶參數。
   - `gh api repos/<repo>/branches/main`：舊式分支保護 `enabled` 是 false、沒有必要的狀態檢查。
   - 三個回應都**完整存檔**（`<模式>_repo.json`、`<模式>_rules.json`、`<模式>_branch.json`；PR 的回應存成 `main_pr_pre.json`、`pr_<編號>.json`）（N08）。
   - 2026-12-20 11:11 UTC 查到的實際值符合上面全部條件（`ruleset_main.json`、§8.5）。

### 5.2 步驟

| 步驟 | 指令 | 條件 |
|---|---|---|
| 1. 推整合分支 | `CONFIRM_INT=<INT> publish_b3_v5.sh branch …` | §5.1；遠端 main 等於 `MAIN_SHA`；整合分支 `w2a/uiinv-r02-batch3-int<N>` 在遠端還不存在（每次整合用新編號）；推完讀回等於 `INT`。失敗都是 1（main 沒動） |
| 2. 開 PR | `gh api repos/Cheng-1001/ArgoStrategyGuide/pulls -f head=<整合分支> -f base=main …` | 記下 PR 編號，PR 說明附整合報告 |
| 3. 推 main | `CONFIRM_INT=<INT> PR=<編號> publish_b3_v5.sh main …` | §5.1；遠端整合分支等於 `INT`；**PR 開著、head 是 `INT`、head 分支是整合分支、base 是 main、同一個 repo**；推送前遠端 main 等於 `MAIN_SHA`；輸出檔寫得進去；`git push <remote> <INT 完整 SHA>:refs/heads/main`，不加 `--force`；推送的回傳值先存檔，再依下表判斷 |
| 4. 確認 PR | `PR=<編號> publish_b3_v5.sh prcheck …` | PR 是 `closed`、`merged: true`、head 是 `INT`、head 分支是整合分支、base 是 main；不成立回傳 5 |
| 5. 事後確認 | `publish_b3_v5.sh postcheck …` | 之後 Apps Script 再推收件時，遠端 main 仍包含 `INT`；不成立回傳 5 |

推送 main 之後（M04-2、M04-2a）：

| 推送回傳值 | 遠端 main | 處理 | 回傳 |
|---|---|---|---|
| 0 | 等於 `INT` | 發布完成（`state=published`），寫 `published.txt` | 0 |
| 0 | 已前進，但包含 `INT` | 發布完成，記下後續推進（`state=published_then_advanced`），寫 `published.txt` | 0 |
| 0 | 不包含 `INT`，或讀不到、fetch 失敗 | 無法確認：停止回報，不重推 | 4 |
| 非 0 | 等於 `INT` 或包含 `INT` | 推送回報失敗但已在 main：停止回報，不重推 | 4 |
| 非 0 | 確認不包含 `INT` | 沒有發布：停止，回到 G-M2 用新的 `MAIN_SHA` 重做 | 1 |
| 非 0 | 讀不到、fetch 失敗 | 無法確認：停止回報，不重推 | 4 |
| — | 已確認發布（上面前兩列），之後寫 `published.txt` 或其他紀錄失敗 | 保留已發布的事實：停止回報，不重推 | 5 |

- **快轉的語意**（GPT 更正）：發布前要求遠端 main 等於 `MAIN_SHA`；非強制推送會阻止覆蓋不在 `INT` 歷史裡的獨立新提交（ruleset 也禁止非快轉）。遠端 main 在檢查後被推進到不在 `INT` 歷史裡的提交，推送就會被拒絕。
- 被拒絕後重做出來的 `INT2` 要用**新的整合分支**（`-int<N+1>`）、新的整合紀錄、審查紀錄和授權紀錄。舊的 PR 關掉並註明原因：舊分支不能快轉到 `INT2`，也不能強制推送。
- 不用 GitHub 的「Merge」按鈕：它會在當時的 main 上另外產生合併 commit，結果就不是驗過的 `INT`。
- 發布腳本沒有任何執行測試命令的入口（N04）；競爭、推送回傳值、遠端位置都由測試環境在外部模擬（§8.4）。

## 6. main 再次推進時

| 時機 | 處理 |
|---|---|
| 實作期間（§3 第 1～2 步） | 不理會，基準固定 `BASE_SHA` |
| 整合驗收期間（第 3～4 步） | 用的是鎖定的 `MAIN_SHA`，不中途換 |
| 整合驗收後、發布前（§5.2 第 1、3 步讀到遠端 main 不是 `MAIN_SHA`，或推送被拒絕、回傳 1） | 停止，回到 G-M2 用新的 `MAIN_SHA` 重做，新的 `INT` 用新的整合分支 |
| 新的改動不在 G-M2 的例行範圍 | 停止，送 GPT 審查，審查通過後照 §4 G-M2 第 5 點繼續 |
| 發布腳本回傳 4 | 停止，回報站長，不重推、不重做 |
| 發布腳本回傳 5 | main 已發布：停止回報站長，保留已發布的事實，不重推；查明 PR 或紀錄的問題後由站長決定怎麼補 |
| 發布之後 | 用 §5.2 第 5 步確認 `INT` 仍在 main 的歷史上 |

## 7. 審查和核准紀錄

| 項目 | 內容 |
|---|---|
| GPT 審查（A／B 比較） | 2026-12-20，A＝PASS，B＝CONDITIONAL PASS，建議 B＋整合驗收 |
| 站長決定 | 2026-12-20「選 B」 |
| GPT 審查（v1） | 2026-12-20 FAIL：必改 M01～M04，建議 N01～N03 |
| GPT 差異複審（v2） | 2026-12-20 FAIL：M01、N01～N03、§6 意見已解決；必改 M02-1、M02-2、M02-3、M03-1、M04-1、M04-2、M05，建議 N04～N06 |
| GPT 限定差異複審（v3） | 2026-12-20 FAIL：G-M2 例行檢查、G-M2 續行、G-M3～G-M6、JPEG 已知限制、六種發布狀態通過；必改 M04-1a、M04-1b、M04-2a、M05-1，建議 N05（延續）、N07、N08 |
| GPT 限定差異複審（v4） | 2026-12-20 PASS |
| 站長核准（v4） | 2026-12-20「核准決定 v4」 |
| GPT 選項審查（main 再推進，v2＋補充 v1） | 2026-12-23 CONDITIONAL PASS，M01～M03 |
| 站長核准處理決定 | 2026-12-24「核准並現在開始」 |
| GPT 審查（決定 v5） | 2026-12-25 FAIL：必改 M01-R1，建議 N01、N02；其他核心修改、測試、證據可接受 |
| GPT 審查（main 差異，`3d770171`） | 2026-12-25 PASS；main 之後又前進，見《main 差異審查 v3》 |
| GPT 限定差異複審（本文件 v6） | 待審 |
| 站長核准（本文件 v6） | 待核准 |

## 8. 測試結果（v6）

v4 的測試紀錄見 v4 §8；**§1～§7 引用的 §8.1～§8.5 都是指 v4 的那幾節**，本文件的是 §8.A～§8.C。審查紀錄都是**測試用的偽造輸入**，測試在另外的 repo 做，沒有推送。

### 8.A 完整正例（P04，含 G-M6）

`BASE_SHA`＋候選 `ada51503`＋最新 main `c34b5ed0`，用 `integrate_b3_v5.py` 重跑：

```text
2026-12-24T18:23:43Z
== G-M1 PASS
== G-M2 PASS（例行 0 個路徑；BASE..MAIN 共 20 個）
== G-M3 PASS（MB c34b5ed02247f95774b16a58548774fa8f4645c3；INT be72baca9ba6c2f89e1045a9c8722c2e2919648a）
== G-M4 PASS
== G-M5 PASS
== G-M6 PASS
INTEGRATION PASSED  BASE_SHA=a3db45617085d62790624cf8586da12ebff7aeda  CANDIDATE_SHA=ada515032d6d3e5d4122989339bb41dec11dd209  MAIN_SHA=c34b5ed02247f95774b16a58548774fa8f4645c3  MB=c34b5ed02247f95774b16a58548774fa8f4645c3  INT=be72baca9ba6c2f89e1045a9c8722c2e2919648a  INT_TREE=9e53e4b10f7718ec9f13d5240db2370a22965d84
integration_record.json SHA-256=a3127e334091efa918c01441928edce493c346a3675342b135a3d1d2ea69a4ac
rc=0
2026-12-24T19:06:34Z
（完整輸出 P04/run.txt；發布端到端測試 pub_e2e5.txt：四個模式都 rc 0，測試遠端 main＝INT）
```

### 8.B N15（M01-R1）

| 編號 | 案例 | 預期 | 舊腳本（v4） | 新腳本（v5） |
|---|---|---|---|---|
| N15a | `assume-unchanged` 後改 `src/build.py`／改 `registry/` 裡的檔 | 停止 | **漏判**／**漏判** | 停止 |
| N15a2 | `assume-unchanged` 後改 `check_refs.py`（核准例外） | 停止 | 停止 | 停止 |
| N15b | `skip-worktree` 後改 `src/build.py`／刪 `registry/` 裡的檔 | 停止 | **漏判**／**漏判** | 停止 |
| N15c | `core.filemode=false` 後把 `src/build.py`／`registry/` 裡的檔改成 755 | 停止 | **漏判**／**漏判** | 停止 |
| N15d | `src/build.py` 換成內容相同的符號連結／具名管道 | 停止 | **漏判**／**漏判** | 停止 |
| N15d2 | `registry/` 整個換成符號連結 | 停止 | 停止 | 停止 |
| N15f | `tools/json.py` 已加進暫存區（W2-A 加的） | 停止 | **漏判** | 停止 |
| N15e | 已審 main 原樣（含例外）／BASE 原樣 | 放行 | 放行 | 放行 |

輸出：`unit6.txt`（新腳本 28/28，含 N08、N12）、`unit6_舊腳本.txt`（舊腳本 19/28，差的 9 項就是上表的漏判）。

### 8.B2 回歸

| 測試 | 結果 | 輸出 |
|---|---|---|
| v4 既有整合正反例 | 31/31 | `neg_run5.txt` |
| 發布測試 | 67/67 | `pub_test5.txt` |
| 整合案例 P01～P04（不含 G-M6）、N01～N07、N10、N11、N13、N14 | 19/19 | `case6.txt`、`case_N07.txt` |
| 單元測試 | 52/52 | `unit52.txt` |

兩份測試第一次跑沒過，都是測試檔的問題，腳本沒有因此改；兩次輸出都附上：
- `pub_test5` 65/67：X2、X3 的預期文字還寫「決定 v5」，腳本的訊息已改成「決定 v6」。
- `neg_run5` 1/31：呼叫用的 `run5.sh` 沒有執行權限，整合腳本根本沒有被呼叫。

### 8.C 固定前提盤點（GPT N03）

整合腳本裡直接和 `BASE_SHA` 比的地方全部列過：

| 位置 | v6（和 v5 相同） |
|---|---|
| G-M1 候選的祖先和模式契約 | 維持 `BASE_SHA`（候選本來就從它開始） |
| G-M2 祖先、差異雜湊 | 維持 |
| G-M3 建置工具 | 改，見 §4 |
| G-M3 `index.html` | 改和 `start` 比 |
| G-M3 `CLAUDE.md`（取出候選改的那一列） | 維持；main 的 `CLAUDE.md` 仍是已審的 `821d805d` 版 |
| G-M5 快取版本（改動要在 `BASE..MAIN` 裡） | 維持 |

## 9. 差異

### 9.1 v5 → v6

| GPT 項目 | 處理 |
|---|---|
| M01-R1 | `build_deps_ok()` 保留原本三組 Git 比對和未追蹤檢查，再加實際檔案核對（§4 G-M3、§8.B）。新增 `tree_files`、`disk_files`、`real_files_ok` 三個函式 |
| N01 | 不改腳本；整合審查包要列出 `compare_base` 和 main 審查紀錄的 `REVIEWED_MAIN_SHA`，請 GPT 核對相同 |
| N02 | 兩支腳本的註解和訊息改引用決定 v6 |

G-M1、G-M2、G-M4～G-M7 和整合紀錄的欄位都沒有改。發布腳本只改固定的整合腳本雜湊、註解和訊息文字。逐行差異：`integrate_v4_v5.diff`、`publish_v4_v5.diff`。

### 9.2 v4 → v5（GPT 已審，除 M01-R1 外可接受）

| 項目 | v4 | v5 |
|---|---|---|
| `index.html` 的比較對象 | `BASE_SHA` | G-M2 驗證過的 `start` |
| `tools/check_refs.py` | 要和 `BASE_SHA` 相同 | 可以是這次審過的那一個內容（固定雜湊） |
| 建置工具檢查 | 工作目錄對基準；未追蹤（不含被忽略的） | 暫存區、工作目錄分開查；含被忽略的；加 `src/`、`tools/`；G-M6 前再查一次 |
| 整合紀錄 | 18 欄 | 20 欄（多 `compare_base`、`build_dep_exceptions`） |
| 發布腳本 | 固定 `integrate_b3_v3.py` 的雜湊 | 固定 `integrate_b3_v4.py` 的雜湊，多查兩個新欄位 |

逐行差異在上一個審查包（`ee5dcd21…`）。
