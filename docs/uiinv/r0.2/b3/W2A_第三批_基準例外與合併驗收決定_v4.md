# W2-A 第三批：基準例外與合併驗收決定（v4）

- 版本：v4（2026-12-20），取代 v3（SHA-256 `8fe6a367c0020add1c91517800c24dca39ab09303b9fb6ca1a6e4d8a9dc55c97`，GPT 限定差異複審 FAIL：只剩發布層的 M04-1a、M04-1b、M04-2a、M05-1）。
- 狀態：**草案，等 GPT 限定差異複審、站長核准**。核准前不開實作分支、不 commit、不推送。
- 站長決定：2026-12-20 M01 選 B（原話「選 B」）。
- 寫的人：W2-A（Claude）。§4、§5 的條件已寫成兩支腳本並在模擬資料上測過（§8），**v4 的修改還沒經過 GPT 審查**。
- **適用範圍：只有 W2-A 第三批。** 其他批次、其他工作線都不適用。
- 和 v3 的差異：見 §9（只修 GPT 指定的 M04-1a、M04-1b、M04-2a、M05-1，另外做了建議 N05、N08）。GPT 已判定通過的 G-M2～G-M6 條件不變；整合驗收腳本只改 G-M1 讀審查紀錄的部分和例外回傳值（§9 附逐行差異）。

## 1. 正式執行依據

| 文件 | SHA-256 |
|---|---|
| 第三批規格 v2 | `3e121bad2d851c0ea63d13cf9a1418f5a14560e9de2ef1bdc4a6e5897e53dea2` |
| 第三批附錄 B v1（核准清單） | `07a1faa0fe22693b3406717d6002346d1e40c942bf258502b744162470582d90` |
| 整合驗收腳本 `integrate_b3_v3.py` | `650e1bfa010433fd1feceac0fea922450eb067a0dc5e0b7eec0a46a534f7fe60` |
| 發布腳本 `publish_b3_v3.sh` | `30a3f06f5602c7fea5e1ecef252caaa46071e090208c9f58c5f3d0cf8517b792` |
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

全部由 `integrate_b3_v3.py` 執行。回傳值：**0**＝整合驗收通過（只有這時才寫正式的 `integration_record.json`）；**1**＝停止（條件不符或要送審）；**2**＝參數、環境、輸入檔、JSON、編碼、Git 輸出異常（N05：這些例外都會被接住回傳 2）；**3**＝測試用 `--skip-gm6`（只寫 `TEST_ONLY_skip_gm6.json`，不寫正式紀錄，不能當驗收通過）。

```bash
python3 -I integrate_b3_v3.py --repo <repo> --cand <CANDIDATE_SHA> --main <MAIN_SHA> \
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

- **建置前**（M03-1）：工作目錄的建置工具（`src/build.py`、`tools/check_refs.py`、`tools/check_refs_load.js`、`tools/check_refs_vocab.json`、`registry/`）要和 `BASE_SHA` 相同、沒有多出未追蹤的檔案，否則不執行建置。MB、INT 建置前各查一次。
- **整合比較基準 `MB`**：從 `MAIN_SHA` 開始，跑 `python3 src/build.py`。改動只能是 `index.html`，有改動就 commit（訊息「重新建置：外部資料檔的快取網址」），沒有改動就 `MB=MAIN_SHA`。`MB` 和 `MAIN_SHA` 的差異只能是 `index.html` 的內容（`M 100644→100644`）。
- **整合候選 `INT`**：從 `MB` 開始，`git merge --no-ff CANDIDATE_SHA`：
  - **沒有衝突**：跑 `python3 src/build.py`，改動只能是 `index.html`，有改動就另外 commit。
  - **有衝突**（實測一定會有，`sao-build` 那一行兩邊不同）。只有在下面全部成立時才處理，否則停止送審：
    1. 未合併的路徑**剛好只有** `index.html`（§8.2 c_conflict：`CLAUDE.md` 也衝突就停止）。
    2. 衝突只來自建置產物：`MB` 的 `index.html` 除了 `sao-build` 和 `?v=` 以外和 `BASE_SHA` 相同；候選的 `index.html` 已在實作驗收的 G-C3b 證明和自己的原始碼一致。
    3. 用 repo 裡原來的 `python3 src/build.py` 從合併後的原始碼**整份重新產生** `index.html`（不手改、不用整份 ours／theirs），結果不能有整行的衝突標記，然後 commit。
  - 實測：`MB` 的 `sao-build` 是 `4cf1f575ff`，候選是 `526cac484b`，重新產生後是 `8323209e36`，和 GPT 算的相同。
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

全部由 `publish_b3_v3.sh` 執行。回傳值依「推送 main 走到哪一步」分三段（M04-2a）：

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
   - **整合紀錄**：SHA-256 等於參數；欄位和順序固定；`result` 是 `INTEGRATION PASSED`、`gm6_rc` 是 0；`BASE_SHA`、核准清單、工具雜湊是固定值；**`integrate_script_sha256` 必須等於已審的 `integrate_b3_v3.py`（`650e1bfa…`，寫在發布腳本裡）**（M04-1a）。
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
| 1. 推整合分支 | `CONFIRM_INT=<INT> publish_b3_v3.sh branch …` | §5.1；遠端 main 等於 `MAIN_SHA`；整合分支 `w2a/uiinv-r02-batch3-int<N>` 在遠端還不存在（每次整合用新編號）；推完讀回等於 `INT`。失敗都是 1（main 沒動） |
| 2. 開 PR | `gh api repos/Cheng-1001/ArgoStrategyGuide/pulls -f head=<整合分支> -f base=main …` | 記下 PR 編號，PR 說明附整合報告 |
| 3. 推 main | `CONFIRM_INT=<INT> PR=<編號> publish_b3_v3.sh main …` | §5.1；遠端整合分支等於 `INT`；**PR 開著、head 是 `INT`、head 分支是整合分支、base 是 main、同一個 repo**；推送前遠端 main 等於 `MAIN_SHA`；輸出檔寫得進去；`git push <remote> <INT 完整 SHA>:refs/heads/main`，不加 `--force`；推送的回傳值先存檔，再依下表判斷 |
| 4. 確認 PR | `PR=<編號> publish_b3_v3.sh prcheck …` | PR 是 `closed`、`merged: true`、head 是 `INT`、head 分支是整合分支、base 是 main；不成立回傳 5 |
| 5. 事後確認 | `publish_b3_v3.sh postcheck …` | 之後 Apps Script 再推收件時，遠端 main 仍包含 `INT`；不成立回傳 5 |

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
| GPT 限定差異複審（本文件 v4） | 待審 |
| 站長核准（本文件） | 待核准 |

## 8. 模擬測試結果

測試在 scratchpad 的獨立 clone 和本機 bare remote 上做，沒有碰正式 repo、沒有推送。
- 候選用模擬實作 `dec9813d26f562981ed9d1f4bd55f3790e330558`，main 用目前的 `dd3b781721f738439449e8dabc711933c9329c2c`。
- 反例 commit 由 `mk_neg.py`、`mk_neg2.py`、`mk_neg3.py` 造（SHA 在 `neg_shas.txt`）。
- 所有審查紀錄和候選類反例的實作驗收紀錄，都是**測試用的偽造輸入**，檔案裡寫明，只用來讓流程走到要測的那一項。

### 8.1 完整正例（含 G-M6）

用定稿的 `integrate_b3_v3.py`（`650e1bfa…`，執行前記下雜湊 `v3_script_sha_at_run.txt`）跑 `dec9813` ＋ `dd3b7817`，回傳 0：

```text
== G-M1 PASS
== G-M2 PASS（例行 2 個路徑；BASE..MAIN 共 2 個）
  G-M3：合併衝突只有 index.html（建置產物），已用 src/build.py 重新產生
== G-M3 PASS（MB b8b1b74cfb453ac0eb6b86d1db866bd1842f989e；INT c6ad1907bac9678ff193321603855f5846e3b8fd）
== G-M4 PASS
== G-M5 PASS
== G-M6 PASS
INTEGRATION PASSED  BASE_SHA=a3db4561…  CANDIDATE_SHA=dec9813d…  MAIN_SHA=dd3b7817…  MB=b8b1b74c…  INT=c6ad1907…  INT_TREE=7893536fd7813f485b2a2676c48353932c64d40b
integration_record.json SHA-256=18619847fa0d2fbd0ed2a9fd248138af5aff4abfe54f64ba49aa90a064a5cd7c
```

- G-M6：§6.3、G-C1（4 個檔案）～G-C8 全部 PASS，檢查點 172，`fixed links checked 1521`、`IDENTICAL`，`GM6_MANIFEST.sha256` 列了 27 個子 Gate 輸出檔，剛好是 §5.1 的必要輸出檔（審查包 `4_證據/pos3_full/` 全部附上）。
- `INT_TREE` 和 v2、v3 那兩次完整正例相同（`7893536f…`）：MB、INT 的 commit SHA 每次跑都不同（本地 commit 帶執行時間），整合結果的內容每次都一樣。

**端到端發布測試**（`pub_e2e3.sh`）：用上面那份真正的整合紀錄（`integrate_script_sha256`＝`650e1bfa…`），加上測試用的整合審查紀錄（原文含確認行）和發布授權紀錄（站長原文含授權行，都寫明是測試用的），推到一個本機 bare remote（main＝`dd3b7817`；`gh` 是假的回應）。
- repo 的遠端網址設成真正的 `https://github.com/Cheng-1001/ArgoStrategyGuide`，所以發布腳本的網址檢查和正式時一樣；外部的 `git` 包裝只在 `push`、`ls-remote`、`fetch` 時用 `insteadOf` 改到本機 bare remote，並設 `GIT_ALLOW_PROTOCOL=file`（只能連本機檔案，測試不可能連到 GitHub）。
- 依序跑了：`branch`：`BRANCH PUSHED`；`main`：`state=published`，遠端 main 讀回＝`c6ad1907…`；`prcheck`：`PRCHECK PASSED`；`postcheck`：`POSTCHECK PASSED`。每一步都回傳 0，三個 gh 回應和兩個網址都存檔了（`out_main/`）。
- 測試的 clone 是淺層的，bare remote 設了 `receive.shallowUpdate` 才收得下；推整合分支時 git 印了一行淺層 clone 的協商警告（`push negotiation failed; proceeding anyway`），推送本身成功、讀回正確。這兩點只發生在測試環境。

### 8.2 整合驗收正反例（`neg_run3.sh`，用 `integrate_b3_v3.py`，31/31 符合預期）

| 案例 | 內容 | 預期 | 結果 |
|---|---|---|---|
| p_ok | main 加一筆有截圖的新回報、pending.js 加一般和退回各一項 | 通過 G-M1～G-M5（rc=3） | 符合 |
| p_claude | 候選照規格 v2 §6.2 改 `CLAUDE.md` 的那一列、加一份 b3 文件 | 通過 G-M1～G-M5；INT 的 `CLAUDE.md` 和 main 版只差那一列 | 符合 |
| n_fixed／n_jmmeta | main 改 `tests/fixed_links.json`／`jmmeta.js` | G-M2 停止送審 | 符合 |
| n_mode | main 把 `reports.js` 改成 755 | G-M2 停止 | 符合 |
| n_del／n_replace | main 刪掉舊回報／改寫舊回報的審核備註 | G-M2 停止 | 符合 |
| n_pend | pending.js 一項多了 `name` | G-M2 停止 | 符合 |
| n_claude | main 的 `CLAUDE.md` 和已審查版不同 | G-M2 停止 | 符合 |
| n_img | main 加了沒有紀錄引用的截圖 | G-M2 停止 | 符合 |
| n_notdesc | MAIN_SHA 不是 BASE_SHA 的後代 | G-M2 停止 | 符合 |
| c_data／c_reports | 候選多改 `data.js`／`reports.js` | G-M1 的模式契約停止（不允許的路徑） | 符合 |
| c_claude | 候選改 `CLAUDE.md` 的另一列 | G-M3 停止 | 符合 |
| c_conflict | 候選改 main 插入位置旁邊的那一列，合併時 `CLAUDE.md` 也衝突 | G-M3 停止（衝突不只 index.html） | 符合 |
| c_src | 候選多一個沒核准的 `data-ui` | G-M4 停止 | 符合 |
| c_mode | 候選把 `src/index.html` 改成 755 | G-M1 停止（模式契約） | 符合 |
| g_log／g_logcand | 實作驗收紀錄沒通過／是別的候選 | G-M1 停止 | 符合 |
| g_revfail／g_revcp | 實作審查紀錄的結論是 FAIL／CONDITIONAL PASS | G-M1 停止 | 符合 |
| g_revother／g_revlog | 實作審查紀錄的對象是別的候選／別的驗收紀錄 | G-M1 停止 | 符合 |
| g_noline／g_wrongline（v4 新增，M05-1） | 實作審查紀錄是 PASS、原文雜湊相符，但原文沒有確認行／確認行的對象是別的候選 | G-M1 停止 | 符合 |
| g_outreuse | 輸出資料夾已經存在 | 回傳 2 | 符合 |
| m_reviewed | main 改寫舊回報，附 main 差異審查紀錄 | 通過 G-M1～G-M5 | 符合 |
| m_rev_then_ok | 同上，之後 main 又加一筆正常回報 | 通過（只對新的一段做例行檢查） | 符合 |
| m_rev_then_bad | 同上，之後 main 又改 `jmmeta.js` | G-M2 停止 | 符合 |
| m_rev_badhash | main 差異審查紀錄的差異雜湊不符 | 停止 | 符合 |
| skip_no_record | 所有 `--skip-gm6` 的輸出都沒有 `integration_record.json` | 符合 | 符合 |

### 8.3 單元測試（`integrate_v3_unit_test.py`，52/52）

| 項目 | 案例 |
|---|---|
| M02-1 舊紀錄 | 正例（只新增）；floor 1→true（GPT 重現的那一案）；整數→小數；欄位順序改變；內容改寫；同編號取代；新紀錄欄位順序不對；新紀錄 floor 是 true；探索地圖帶截圖；寫法不是 `JSON.stringify(…,null,1)` |
| M02-2 截圖 | PNG 改副檔名；截斷（沒有結束標記）；不是圖片但有 JPEG 標記；最長邊 2000；超過 2 MB |
| M02-2 pending.js | 正例（`dd3b7817` 的實際檔案）；兩筆同編號不同狀態（GPT 重現的那一案）；日期不存在；送出時間晚於 updated；退回日期早於送出；退回但沒有退回日期；樓層是 false |
| M02-3 raw 解析 | 正例；缺最後的 NUL（GPT 重現的那一案）；欄位數奇數；A 的舊編號不是 0；M 的新編號是 0；D 的新模式不是 0；模式不存在；出現 R；編號長度不一；M 帶分數；絕對路徑 |
| M05 審查紀錄 | 結論 FAIL（原文寫到 PASS，GPT 重現的那一案）；CONDITIONAL PASS；小寫 pass；沒寫；對象是別的候選；階段不對；原文雜湊不符；正例 |
| M05-1 確認行（v4 新增） | 原文沒有確認行；確認行的對象不同；原文寫成 `W2A-B3-VERDICT: CONDITIONAL PASS …` |
| M05 實作驗收紀錄 | 正例；最後是 rc=1；成功行後面又有失敗；別的基準 |
| N02 script 清單 | 正確；缺一個；重複一個；版本不對 |

### 8.4 發布腳本（`pub_test3.sh`，59/59）

測試環境：
- 合成的小 repo 和本機 bare remote；repo 的遠端網址設成真正的 `https://github.com/Cheng-1001/ArgoStrategyGuide`。
- 假的 `gh`：依 API 路徑回傳檔案。
- 外部的 `git` 包裝：`push`、`ls-remote`、`fetch` 時用 `insteadOf` 改到本機 bare remote（`git remote get-url` 不改，所以網址檢查看到的是真正的設定）；設 `GIT_ALLOW_PROTOCOL=file`。另外可以在推 main 之前或之後執行指定的動作（模擬競爭、讓輸出檔寫不進去）、讓推送回傳指定的值、或不推送只回傳 0。正式腳本不含這些入口（最後一案檢查）。

| 案例 | 預期 | 結果 |
|---|---|---|
| S1 正常：推整合分支 → 推 main | 回傳 0，`state=published`，遠端 main＝INT，三個 gh 回應和 PR 回應都存檔 | 符合 |
| S1 PR 已合併／PR 沒有標成合併 | 0／**5**（已發布後失敗） | 符合 |
| S1 事後確認／之後又收一筆／遠端被改寫 | 0／0／**5** | 符合 |
| S2 推整合分支前遠端已前進 | 1 | 符合 |
| S3 檢查之後、推 main 之前遠端前進 | 推送被拒絕、確認不包含 INT，回傳 1，遠端 main 沒變成 INT | 符合 |
| S4 推送成功後立刻又有新提交 | `state=published_then_advanced`，回傳 0 | 符合 |
| S5 推送後讀不到遠端 | 4（實際上已推上去，所以不能回傳 1） | 符合 |
| S21 推送回傳非 0，但遠端 main 已是 INT（M04-2a） | 4 | 符合 |
| S22 推送回傳非 0，遠端 main 已前進且包含 INT（M04-2a） | 4 | 符合 |
| S23 推送回傳 0，但遠端沒有 INT（M04-2a） | 4 | 符合 |
| S24 推送成功、確認發布，但最後的 `published.txt` 寫不進去（M04-2a） | **5**，遠端 main＝INT | 符合 |
| S25 推送前輸出檔寫不進去 | 1，遠端 main 沒動 | 符合 |
| S6 CONFIRM_INT 不同 | 1 | 符合 |
| S7 整合紀錄雜湊不符 | 1 | 符合 |
| S8 整合審查是 CONDITIONAL PASS | 1 | 符合 |
| S9 授權的 INT 不符 | 1 | 符合 |
| S10 授權的網址不是目標 repo（M04-1b） | 1 | 符合 |
| S11 G-M6 紀錄／子 Gate 輸出檔被改 | 1 | 符合 |
| S12 INT 的 tree 和紀錄不同 | 1 | 符合 |
| S30 整合腳本雜湊不是已審版本（M04-1a） | 1 | 符合 |
| S31 少一個必要的 Gate 輸出檔（M04-1a） | 1 | 符合 |
| S32 `GM6/` 多一個清單沒列的檔（M04-1a） | 1 | 符合 |
| S33 清單漏列一個檔（清單和整合紀錄的雜湊都重算，只剩集合不對）（M04-1a） | 1 | 符合 |
| S34 清單重複列一個檔（同上）（M04-1a） | 1 | 符合 |
| S35 沒有 G-M6 輸出清單（M04-1a） | 1 | 符合 |
| S40 讀取網址正確、推送網址不同（M04-1b） | 1，遠端沒有整合分支（任何推送之前停止） | 符合 |
| S41 有兩個推送網址（M04-1b） | 1 | 符合 |
| S42 有兩個讀取網址（M04-1b） | 1 | 符合 |
| S43 讀取網址不同（M04-1b） | 1 | 符合 |
| S44 推 main 時推送網址不同（M04-1b） | 1，遠端 main 沒動 | 符合 |
| S50 整合審查原文沒有確認行（M05-1） | 1 | 符合 |
| S51 確認行的 INT 不同（M05-1） | 1 | 符合 |
| S52 站長原文沒有授權行（M05-1） | 1 | 符合 |
| S53 授權行的分支不同（M05-1） | 1 | 符合 |
| S54 站長原文被改過（M05-1） | 1 | 符合 |
| S55 GPT 原文被改過（M05-1） | 1 | 符合 |
| S14 規則多了一條要求 PR | 1 | 符合 |
| S15 沒有推送權限 | 1 | 符合 |
| S16 推 main 前 PR 的 head 不是 INT | 1 | 符合 |
| S17 沒推整合分支就推 main | 1 | 符合 |
| S18 整合分支已存在 | 1 | 符合 |
| S19 分支名稱不符規則 | 1 | 符合 |
| S20 推 main 沒給 PR 編號 | 1 | 符合 |
| S26 推 main 前 gh 查詢失敗 | 1，遠端 main 沒動 | 符合 |
| 正式腳本沒有測試掛鉤（N04） | 符合 | 符合 |

（表裡是 45 列；59 項檢查另外包括「遠端 main 是否等於 INT」「是否存檔」等附帶確認，完整輸出在 `pub3_out.txt`。）

### 8.5 正式 repo 的規則（唯讀查詢）

2026-12-20 11:11 UTC：
- `rules/branches/main` 是 ruleset `main-protect`（id 29700428）的 `deletion`、`non_fast_forward` 兩條，來源都是這個 repo。
- 舊式分支保護 `enabled: false`、沒有必要的狀態檢查。
- repo 權限 `push: true`。
- 這些都符合 §5.1 第 3 點。發布時腳本會重查，結果不同就停止。

## 9. 和 v3 的差異

只改 GPT 指定的四項（和兩項建議）。GPT 已判定通過的 G-M2～G-M6 條件**一字不改**。

| GPT 項目 | v3 | v4 |
|---|---|---|
| M04-1a | 發布只核對 G-M6 紀錄和清單裡列出的檔案；整合腳本雜湊沒有固定 | 發布腳本寫死已審的 `integrate_b3_v3.py` 雜湊，整合紀錄的 `integrate_script_sha256` 不同就停止；G-M6 清單必須剛好是 27 個必要輸出檔（沒有漏列、重複、多列），`GM6/` 實際的檔案也剛好是這 27 個、都是一般檔案、雜湊相符（§5.1 第 1 點；§8.4 S30～S35） |
| M04-1b | 只查 `git remote get-url`（讀取網址） | 讀取網址和推送網址（`get-url --all`、`get-url --push --all`）各自剛好一個、都等於授權網址；授權網址必須是寫死的目標 repo 的 GitHub 網址，GitHub API 也查同一個 repo（§5.1 第 3 點；§8.4 S10、S40～S44） |
| M04-2a | 推送 main 之後，紀錄或 PR、事後確認失敗也可能回傳 1（「沒有發布」） | 依推送走到哪一步分三段：還沒推送／確認被拒絕＝1；推送之後無法確認＝4；已確認發布之後的失敗＝5（保留已發布的事實）；用 `ERR` 陷阱，沒預料到的失敗也照這個規則；推送前先確認輸出檔寫得進去（§5；§8.4 S1、S21～S25） |
| M05-1 | 轉寫的審查紀錄只核對 GPT 原文的雜湊；發布授權紀錄只有一段 `quote` | GPT 在 PASS 時於審查結尾逐字寫出確認行，腳本要求原文裡有這一行（G-M1、G-M2 續行、發布都查）；站長在授權訊息裡逐字回覆授權行，原文存檔、雜湊綁定，腳本要求原文裡有這一行；授權紀錄綁定整合審查紀錄的雜湊（§3、§3.1、§5.1；§8.2 g_noline、g_wrongline；§8.3；§8.4 S50～S55） |
| N05（延續） | 審查紀錄的 JSON 不是物件時丟 `AttributeError` | 整合腳本接住 `AttributeError` 回傳 2；main 差異審查紀錄不是物件時也不會丟例外 |
| N07 | — | **沒做**：截圖檢查在 G-M2 裡，G-M2 已經通過並凍結，依 GPT 指示不改 |
| N08 | 發布時只檢查 gh 的回應 | 三個 gh API 和 PR 的完整回應都存檔（§5.1 第 4 點） |

整合驗收腳本 `integrate_b3_v2.py` → `integrate_b3_v3.py` 的完整差異（審查包 `4_證據/integrate_v2_v3.diff`）：
- 開頭註解改成引用決定 v4。
- 新增 `verdict_line(stage, target)`，`load_review` 多一個條件：GPT 原文裡要有一整行等於確認行。
- main 差異審查紀錄的 JSON 不是物件時，當成沒有對象（之後照原本的條件停止），不丟例外。
- 例外回傳 2 的清單加上 `AttributeError`。
- 其他行一字不改。
