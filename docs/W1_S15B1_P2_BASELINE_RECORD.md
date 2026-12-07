# W1 S15-B1｜P2 基準更新紀錄

依 S15-B1 V0.1.0.1 §3 B1-05、R0.6 正式版 §7、R0.5 G5／G8。規格不授權重抓；本批不修改正式基準或 fixed_links。

## 每次更新的紀錄契約

使用 `registry/schema/baseline_update.schema.json`（JSON Schema Draft 2020-12）。`record_type=update` 是正式紀錄；`historical_example` 僅供歷史盤點，不得作為核准。JSON Schema 驗證只能檢查結構，不能證明站長核准、檔案真的存在或差異分類正確；這些仍須人工核對。

| 欄位 | 要求 |
| --- | --- |
| old_commit / new_commit | 舊、新完整 40 碼 commit SHA，對應實際快照；不得用浮動 main |
| baseline_files | 舊、新 `tests/baseline/` 遞迴檔案聯集逐檔記 SHA-256（原始 bytes）；新增／刪除一側用 null，兩側不能同時 null；不能把未知雜湊當成不存在 |
| difference_counts | 更新前以舊基準對新候選執行 `node tests/baseline_compare.js --transfer`，逐一計 PANEL、RESOURCE、ROUTE、SEARCH、E5；正式紀錄每項皆為非負整數，未知僅限歷史例；不得以更新後的零差異覆蓋更新前證據 |
| classifications | 逐項或可回溯分組分類：核准的修正、資料變動、非預期回歸，附描述及核准出處；須能回溯原始差異，不將未確認的修正當核准 |
| approval_ref | 站長核准的原始出處，含適用範圍、日期及版本；未知寫「未能確認核准」 |
| raw_test_outputs | 原始 stdout、stderr、exit、重抓前後的完整比較、其他相關測試及檔案清冊位置；`PAGEERROR`、`LOADFAIL`、transfer 等結果也須保留 |
| allow_recapture / decision_reason | 是否允許重抓及理由；無核准、非預期回歸、證據不完整或測試未完成不得允許 |

操作：先固定舊／新 SHA，保留兩份快照及外部 fixture；完整列出兩側 `git ls-tree -r --name-only <SHA> -- tests/baseline/`，按聯集取 `git show <SHA>:<path>` 原始 bytes 計 SHA-256。另保存 `tests/fixed_links.json` 的差異與雜湊（它在基準目錄之外，但 G5 E5 會讀取）。保留重抓前差異、依證據分類；由站長核准後才另案重抓，再驗證 G5 與其他必要 Gate。任何未預期差異、頁面錯誤、載入失敗、超出核准範圍或缺失證據均停止發布。不准用重抓掩蓋回歸。G8 回復保留新進來的回報與地圖資料。

驗證工具依賴：`jsonschema==4.26.0`（本批實測版本），Python／Node 環境仍按開工報告及既有 CI 設定；本批不變更既有 CI 或 requirements。

## 歷史範例：438ade23（不是正式核准紀錄）

唯讀來源：[438ade23](https://github.com/Cheng-1001/ArgoStrategyGuide/commit/438ade23b895e1e831021bf856ae8906a2d04709)。GitHub API 返回 parent `373cb4a32769e9bea8427b4b66e32ed848fe9a2e`。commit 訊息描述 in28 pile 1 的 345 項差異來自新名稱、新商店／配方／NPC／地下城資料及稀有度修正；重抓後回報 IDENTICAL、0 load failures。沒有原始差異分項、測試輸出或核准出處可供本批確認，不能據此宣告已核准或把分項猜成 0。已以 GitHub Contents API 分別列出新舊 SHA 的 `tests/baseline/` 與 `fixtures/`：兩側皆為八檔且沒有其他子目錄。以下八檔以兩個完整 SHA 的 GitHub 檔案 API base64 解碼 bytes 計 SHA-256；SHA 演算法以 `abc` 已知向量自測。已查得 commit 另改 `tests/fixed_links.json`，不在八檔清冊範圍。

```json
{
  "record_type": "historical_example",
  "old_commit": "373cb4a32769e9bea8427b4b66e32ed848fe9a2e",
  "new_commit": "438ade23b895e1e831021bf856ae8906a2d04709",
  "baseline_files": {
    "tests/baseline/fixtures/formcfg.js": {
      "old_sha256": "b7599f9663e052a632ac3f51039f61edcd0595d386aaeb135654de6f12b7943b",
      "new_sha256": "b7599f9663e052a632ac3f51039f61edcd0595d386aaeb135654de6f12b7943b"
    },
    "tests/baseline/fixtures/jmmeta.js": {
      "old_sha256": "13e181bcd411e9174f476853cf986e6d11b2010bcb279b1e942b65bd8b235722",
      "new_sha256": "13e181bcd411e9174f476853cf986e6d11b2010bcb279b1e942b65bd8b235722"
    },
    "tests/baseline/fixtures/pending.js": {
      "old_sha256": "9e1e7862be0bf81ad5cb4c9979460a1a850b78ae5ac4868fe6784fbf1c34eeaa",
      "new_sha256": "7a09ad9e88bef7055a86679b68de2818629825596f734f026be3a76475fb5d28"
    },
    "tests/baseline/fixtures/reports.js": {
      "old_sha256": "e75728facf369056d55e7612ab703077b54fe7bb6bc96d9e4545abc04c48db89",
      "new_sha256": "e75728facf369056d55e7612ab703077b54fe7bb6bc96d9e4545abc04c48db89"
    },
    "tests/baseline/operations.json": {
      "old_sha256": "447e1f2fede999c9cc728ed30a63c862f74636f5d537648c0c04c945b7495bf5",
      "new_sha256": "447e1f2fede999c9cc728ed30a63c862f74636f5d537648c0c04c945b7495bf5"
    },
    "tests/baseline/panels.json": {
      "old_sha256": "979cdd2f223cd56e04781034508c8ac2cfa9ca4d12d70ff993af79e40cb583e0",
      "new_sha256": "fb2a7ccc260bbe77cc272a1fe5d853d08661c11ed2164066acd084fef1c2f3ca"
    },
    "tests/baseline/resources.json": {
      "old_sha256": "5c3e1204f8523287a5bdd17a17c01d77c78270ff56ed5111d34be18bd2f184ae",
      "new_sha256": "5c3e1204f8523287a5bdd17a17c01d77c78270ff56ed5111d34be18bd2f184ae"
    },
    "tests/baseline/transfer.json": {
      "old_sha256": "538d6310c443b2d82c1b8219d9cd16eacf6221e9b7305a67d85e89f049c81035",
      "new_sha256": "01c7b12f7c3989031947f3d2d0fc9a5cb18a259110c28b47c9bfe8c740579100"
    }
  },
  "difference_counts": {
    "PANEL": null,
    "RESOURCE": null,
    "ROUTE": null,
    "SEARCH": null,
    "E5": null
  },
  "classifications": [
    {
      "category": "資料變動",
      "description": "commit 訊息：新名稱、新商店／配方／NPC／地下城資料。個別差異尚未核對。",
      "approval_ref": "未能確認核准"
    },
    {
      "category": "資料變動",
      "description": "commit 訊息稱 rarity fixes（稀有度修正）；暫列資料變動，未確認屬核准修正，也未獨立排除回歸。",
      "approval_ref": "未能確認核准"
    }
  ],
  "approval_ref": "未能確認核准",
  "raw_test_outputs": [],
  "allow_recapture": false,
  "decision_reason": "歷史紀錄，不是重新擷取授權；缺少原始逐項差異與測試輸出及站長核准。",
  "reported_total_differences": 345,
  "notes": "commit 訊息記載重抓後 IDENTICAL、0 load failures；未取得原始執行輸出。另有 tests/fixed_links.json 變更（在 baseline 目錄之外）。"
}
```
