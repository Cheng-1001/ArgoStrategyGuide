# W1 S15-B2 V0.3｜來源覆蓋與報告契約

開工 BASE：`f4927bfd2b1517eec49cc4ce72b2c256797873a3`；分支 `w1/s15-b2`。
V0.3.1 固定增量基準：`ff5c1274e1ae63d15582c05525c5cf500a88db8d`／tree `c9afb4a696ca10815560ac9766af108223dfe754`。
V0.3.2 固定增量基準：`4a59cc328b4bc77a796a5a5d88e3103a53a4de3c`／tree `a0017d4474b8a1a77ae6b5b6eed868c5ca754b10`。
依據為 R0.5 定稿（SHA-256 `00ff695d8102b4d36e6417bd0f9d29ad557ceb7cec074980d10baec006487388`）、R0.6 正式版（`44ac1fc01af4d921984f573cb1302a644a1fe7d732f86b44a366ab8ef02a58cb`）、S15-B1 §7，以及本工作單位兩次來源鍵核准與 NPC 預先核准。

## 覆蓋清冊

| 種類／用途 | 輸入 | 分類與去處 |
| --- | --- | --- |
| 物品 | SAO.ITEMS、SAO23_ITEMS、equip、props、sets.potions | 實體來源紀錄，盤點；沒有正式 ID 仍保留來源鍵 |
| 物品觀察 | gameinfo.items、gamestats.items、zhnames.items、pins | 屬性觀察，盤點；舊 oid／fr／ids 對照只提 candidate |
| 怪物 | SAO.M、SAO23 各層 M；zhnames.mobs／mobsByName | 實體來源／名稱觀察，盤點；依 mo 類型比對 |
| NPC | npcs 各層；zhnames.npcs／npcEn | 實體來源／名稱觀察，盤點；同名不合併 |
| 任務 NPC | 任務 npc 欄位 | 引用；沿用既有參照掃描的解析結果；quest-only／其他非唯一解析列未解析引用，不新建身份 |
| 地點 | TOWNS、SPOTS、ZONES，以及 data23 各層 towns／spots／zones；zhnames.places | 實體來源／名稱觀察，盤點 |
| 任務 | mainq、QUESTS、data23 各層 quests；zhnames.quests | 實體來源／名稱觀察，盤點 |
| 套裝 | sets.sets、zhnames.sets | 實體來源／名稱觀察，盤點 |
| 配方 | recipes 成品 OID／名稱、材料、NPC | 引用；解析失敗保留在未解析引用，不把配方名稱變成新實體 |
| 圖示 | gameicons、recicons | 圖示對照來源紀錄；引用另經參照掃描，不據此建立永久 ID |
| EQX | src/index.html:1071–1073 的 ITEMS 合併、2154–2156 的 EQX_CATS 與實際篩選條件 | 依合併後有效 fr、cat 標記原 ITEMS:／SAO23_ITEMS:，不新增獨立來源／實體；SAO.ITEMS 46 筆、SAO23_ITEMS 19 筆，共 65 筆 |
| 其他已知欄位 | 既有 check_refs 的精確 COVERAGE／SKIP 宣告 | 每個欄位值逐筆列盤點或明確排除及理由；未登記欄位為 E9 |
| 動態資料 | reports／jmmeta／formcfg 等既有外部來源 | 明列排除理由；不將持續更新的回報／地圖資料混入身份索引 |

四種分類為 `entity_source`、`attribute_observation`、`icon_mapping`、`reference`。三個去處為盤點、未解析引用、明確排除。排除欄位代表不作引用掃描，並非刪除原始資料。
盤點器另以獨立的輸入集合筆數核對各 adapter 的輸出數量；遺漏整筆來源、未知欄位、loader 錯誤及重複來源鍵均阻擋工具。
全部逐筆排除理由、原始欄位位置與數量寫入 `build/registry_source_coverage.json`；摘要在同名 `.md`。

V0.3.2 修正：EQX_CATS 是現有前端分類集合，不是名為 EQX 的獨立資料檔。前端先複製 S1.ITEMS，再逐筆以 SAO23_ITEMS 的八欄建立物品並套用 S23.extra，最後以 S23.unknown 覆寫。兩個原始物品集合都依最終有效值判斷 `!it.fr && EQX_CATS.has(it.cat)`；保留各自來源鍵，不合併來源、不新增實體。65 筆包含 Occult Ring、Occult Amulet (2)。整合測試執行前端原文的三段合併及篩選，比較完整名稱集合與來源鍵集合；另測 extra 的 fr／cat 覆寫、跨集合同鍵與 unknown 最後覆寫。

擷取規則及格式依賴：EQX_CATS 必須是單行 `const EQX_CATS=new Set(<JSON 字串陣列>)`；陣列必須非空且每項為非空字串。核對篩選條件及三段合併語句連續、順序一致（忽略空白），其餘 JavaScript 不由盤點器執行。檔案讀取失敗、分類無法擷取／JSON 不合法、欄位映射／extra 展開／合併順序／篩選格式改變時一律 E9，須人工審查 adapter；不靜默使用預設分類。直接呼叫 inventory 未指定測試分類時，同樣讀取前端契約。

ITEMS 的圖示來源為前端 `.slot` 預設的 `items.png`，格子沿用 `ic`，不是 `props.png`。
任務 NPC 引用數以 check_refs 的 `kind=npc` 以及 `npc_quest`／`npc_mainq` 掃描規則計算，不依引用鍵是否含 npc 字串。

## 來源鍵與候選身份

來源紀錄鍵、`type`、建議本站 ID 是不同欄位。`it/mo/np/pl/qu/st` 是種類，不代表正式身份已建立。
`registry/ids.json`、`aliases.json`、決策、釘選、例外、正式遊戲資料、前端與 G5 基準均不由此工具修改。

- gameinfo 有 oid 時用排序後的外部編號；無 oid 有 site 時用 site。
- gameinfo 無 oid、無 site 時，站長核准用 `gameinfo:name:` 加 en 原始全文；不正規化、不加入 desc／lvl／obt。標為 `name_provisional`。
- zhnames.items 有 ids 時，站長核准用「排序後 ids、src（區分未填）、en_state」的 JSON 組合作來源鍵。`en_state` 分 absent／null／text；鍵不加入 en／zh／fr 的名稱值。ids 本身的既有引用字串（例如 g|Kobold Key）原樣保留。
- zhnames 無 ids 的同類紀錄沿用已核准的原名暫用規則；其他名稱對照 map 使用 map 原始鍵，亦明列為暫用來源鍵。數字圖鑑編號不作名稱暫用鍵。
- NPC 依核准使用「樓層、原始名稱、X、Z」；缺座標用「樓層、原始名稱、nopos」。職業不入鍵；同名、不同座標仍是不同來源紀錄。
- 撞鍵直接報錯，不補流水號、不合併輸入。決策引用 `name_provisional` 來源鍵為 E4，且不產生已確認關聯。
- `build/registry_source_key_migrations.json` 完整保留本 BASE 的 gameinfo／zhnames.items 舊位置鍵到新來源鍵。這不是舊前端鍵到永久身份的 key_map。

### 鍵變更限制

有 ids 的 zhnames 名稱文字或 ids 順序改變不改鍵；**en_state、src、ids 值改變可能改鍵**。暫用鍵的名稱全文改變也會改鍵，當次舊鍵→新鍵對照會反映變更。
位置舊鍵只對應該次輸入快照，不能把不同重排快照的同一陣列位置當成永久來源身份。
既有人工決策若引用需要更換的來源鍵，仍須先交站長決定，不自動改寫。

## 計數與審查清單

`source_only` 是沒有任何來源紀錄關聯的來源紀錄數；關聯 candidate／confirmed／rejected 以無向配對計數，分種類列出，不能把兩者相加當實體總數。
名稱候選只在同種類產生，不作連通元件或傳遞合併。

- W5：同種類的實體來源名稱相近（SequenceMatcher ≥ 0.88），或同層 NPC 的平面距離 ≤ 5。結論先為 pending；這些是報告啟發式，並非身份判定。
- W7：逐筆檢查沒有非拒絕官網關聯的本站來源。名稱相近（≥ 0.82），或有至少兩個相等屬性／完整多項數值相等時，列出可能官網配對。官網紀錄被其他來源使用不排除；已拒絕配對不再提出。結論 pending。
- 已有 candidate 配對由 W12 追蹤，不重複進 W7。W12 按舊引用證據、僅名稱、其他候選證據排序；分數只供審閱，不自動 confirmed。
- zhnames 的 8 組、16 筆同 ids 觀察另列「zhnames 重複登記」，結論 pending；本批不清理 zhnames.js。
- 未解析／非唯一引用逐次保留。此數量不同於舊 E1/E2 報告的去重問題數，並不表示新增正式資料或改變既有例外。

新編號建議僅寫 `build/registry_id_candidates.json/.md`，**只接受明確標記為 entity_source 的紀錄**；attribute_observation、icon_mapping、reference 及未分類輸入均排除。優先使用已知遊戲英文，再用官網法文、wiki；只有官網名稱的物品 slug 為 null，原因「待第 14 題」。
V0.3.2：slug 本體必須含英文字母；數字、底線、it:／np: 等種類前綴及事後數字區別字均不能使無效名稱變有效。含 CJK 且沒有可用英文／法文／wiki 名稱者，suggested_slug=null、name_basis=game_zh、原因「缺少遊戲英文／官網法文／wiki 名稱」。純中文、中文 (2)、第 2 層 - 中文及純數字均不提出編號；有可用英文名稱仍正常產生候選。第 14 題未決限制不變。
混合中文的 wiki 標籤（如「考古學家 de l'Antre」「P3 - Craft 靴子 強盜」）不能只靠擷取殘留拉丁片段產生 slug；另有完整可用 preferred_name 時才使用該名稱。已知遊戲英文任務名稱的中文附註（例如 What No One Will Touch（續））保留英文名稱依據。
撞名先選來源已記錄的地點／情境／職業／部位、原名稱明載的星級或地點種類等有意義區別字；同組不足以區分時，按來源鍵排序選最小未佔用正整數，跳過既有 ID 與其他自然名稱候選。星級用 stars_2 等保留原名稱的意義，不算無意義數字補號。數字不來自雜湊，也不依輸入排列決定。這些只是候選，新增來源可能改變暫時編號；建議永遠不寫入正式 ids.json。

## 驗證與 CI

本機使用隔離 Python 3.12.10、jsonschema 4.26.0、Playwright 1.65.2／Chromium 159.0.8154.6。Windows `python3` 為 Store 佔位程式，因此以隔離環境 python.exe 的絕對路徑搭配 `-I` 執行。
`check_refs.py --out <repo 外證據目錄>` 只調整報告目的地，避免覆寫既有追蹤報告，未改例外或加 --draft。

`registry_identity_test.py` 保留既有期望，另載入 `registry_b2_test.py`，驗證重排／名稱改動、三種 en_state、撞鍵、完整映射、NPC 鍵、類型隔離、W7/W12 互斥、官網重用、拒絕配對、slug 碰撞與 CI 邊界。
同名不同身份的隔離 fixture 從原始同名官網兩筆輸入開始，先經 inventory、build_report，再對照獨立的圖示／引用釘選。圖示或引用在處理前對調的子程序必須實際 exit 1，正常 fixture exit 0。引用驗收仍限 fixture 的明確來源鍵，不宣稱覆蓋全站前端互動或像素視覺驗收；**fixture 不取代後續全站引用和圖示驗收。**

CI 只追加相同三個命令與新報告 artifact，既有檢查、觸發條件與部署行為不變。schema／E4／E8／重複鍵／E9／工具錯誤阻擋；unresolved、candidate、source_only、pending、空 ids、未核准政策與第 14 題未決不阻擋。完整正反例與原始退出碼在交付證據中。

本批不宣告階段 1.5 G2 通過；不實作 confirmed 的獨立證據依據、T14 採用值、merged 別名自動轉、key_map 或 legacy_links。
回復時在整合端撤回本 feature commit；未整合時直接保留／切回 BASE main 即可。正式資料不需還原。
V0.3.1 的增量回復只撤回本次修正 commit，回到固定基準 ff5c1274，保留 V0.3；不要連同原工作單位一起撤回。
V0.3.2 的增量回復只撤回本次修正 commit，回到固定基準 4a59cc32，保留已通過部分；忽略的 build JSON 可由該版本工具重新產生。

## S15-B4 人工指紋、候選分組與控制（2026-12-09）

決策者 cheng，核准日期 2026-12-08；實作依 W1_S15B4_SPEC_v2 §3–5、§8。
D4-C／D4b 僅接受原 held 27 組的 gameinfo:name 內容指紋例外。指紋是完整原始 JSON 值的 SHA-256：UTF-8、ensure_ascii=false、sort_keys=true、separators=(',',':')，不附換行、不正規化名稱、不含位置或時間。失效時 E4，不刷新決策、不沿 confirmed 解析；R083 same 與 N025 暫緩同時存在。人工證據另列，method=name 不改稱 external。

D2 主候選清單只含未解析的 entity_source；完整直連 confirmed 群才共用一個建議，缺任一直接邊整組待審。observation、已解析來源及 candidate 均不能作未解析群組的橋接。已有 active 來源另外展示，target/method 保留；同 active target 的展示不新增任何配對。不建立正式 ID。完整來源去處索引與分組統計見 registry_id_candidates.json，Markdown 嵌入相同內容。碰撞在過濾與分組後計算，正式 ID（含 inactive）保留不可重用。

D1 正式入口顯式讀取 registry/review_controls.json，缺檔或 schema／來源鍵／指紋失效即 E4。placeholder 3 筆、deferred 6 筆，均保留來源紀錄與原引用。排除只依明確 source_key，不用名稱黑名單。placeholder 不參與 ID 候選、same 配對、W5 或 W7；任務引用附 identity_destination 原鍵去處，原文、數量、reference/status 不刪改。直接候選同群任一成員 deferred，整組 held。

控制來源指紋 canonical JSON 結構固定為 `{"source_key":原鍵,"raw_value":完整原始JSON值}`。原鍵與完整原始值都納入；null、缺欄位與陣列順序的差異保留，物件欄位順序不影響。27 個 b 與 9 個控制的完整 canonical UTF-8 內容及 SHA-256 隨 repo 外證據包交付；固定預期值寫入測試，測試不讀 repo 外輸入。

catalog_absence schema 僅支援明確 equip／props collections 的 all_records 範圍，checked_source_keys 必須完整相等；catalog_snapshot_hash 對排序後的 `[{"source_key":鍵,"source_fingerprint":完整原值指紋},…]` 使用同一 canonical JSON 算法。來源、官網集合或內容變動即失效；有效 no_match_in_snapshot 與既有正向 candidate／confirmed 同時成立 E4。本批正式資料沒有任何 catalog_absence；僅隔離 fixture 測試，不將其作結案依據。

### R0.5 補充決策：W7 定義與獨立帳務（2026-12-09 記錄）

決策者 cheng，核准日期 2026-12-08；依 W1_S15B4_SPEC_v2 §6.2–6.4、§8。

- D3-A：以未四捨五入 score≥0.82，或整組完全相等且至少兩項有效數值、至少一非零的 stats 成立。排除 null、布林、空／全零／單項，欄名及原始單位必須一致，不猜測跨語系欄名；只有 level＋rarity 不成立。
- D3-B（由下列 2026-12-09 方案 B 補充）：現行合格低辨識力配對列於 W7_suppressed，原歷史配對另以 E 列帳，附原／新門檻、pair、score、matching_attributes、low_discrimination 原因、not_reviewed 結論、來源清冊及固定排序。它們不是 rejected，不寫入 decisions。
- D3-C：只對新定義下有效 W7（目前兩組及未來新增者）逐 pair 要求 confirmed 或 rejected。兩組仍 pending，W7 未結案；suppressed 獨立未審，不得算作已結案。G2 維持 not_evaluated，不宣稱通過。
- D3-D：catalog_absence 是受明確來源指紋、官網集合及完整內容快照約束的機制，失效重開 W7，正向關聯矛盾 E4；不由 note 啟用、不新增 rejected、不隱藏 W12。本批正式控制檔沒有此類資料，隔離測試不代表站長逐筆核准。

測試使用相同來源／relations 單獨切換降噪，核對舊 W7 與新 W7／suppressed 的逐 pair 聯集、空交集、來源覆蓋和固定 SHA-256；不是只用減法推算。build 產物只供審查，本站資料與 resolver 不變。

### W7 帳務方案 B（2026-12-09，cheng 核准）

依《W1 S15-B4｜W7 帳務補充規格及續作指令 v1》，歷史與現行候選分兩層列帳，原停止 FAIL 不追認或覆寫。

- V：現行有效 W7，2 組；仍為 pending，不宣告結案。
- S：現行資格下只符合舊門檻的 W7_suppressed，1470 組、27 個來源，low_discrimination／not_reviewed。
- E：新增 W7_excluded_placeholder，383 組、2 個有歷史配對的來源，excluded_placeholder／not_reviewed。Pickaxe 346、Ika Armour Set 37；Unknown Logs 控制仍在覆蓋表列出，歷史配對為 0。

固定 BASE 的歷史 H=1855、L=1853；H=V∪S∪E，L=S∪E，三類兩兩無交集。同一來源／控制／關聯狀態下，只切換 D3 門檻：現行舊 W7 1472=V2+S1470；E 的完整集合及內容不受開關影響。H／L 舊固定雜湊保留，E 的固定雜湊由 BASE W7 與原已核准三筆控制名單獨立取得，測試不讀 repo 外檔案。

E 僅為稽核分類，並非現行候選。共用 w7_pair_evidence 的相似度、matching_attributes、舊門檻與前置條件；有效排除來源符合舊門檻即直接進 E，不進新門檻分流。W5、W12、正式 relations 與 ID 候選維持排除；不建立任何佔位身份配對、ID 或 verdict，也不計 G2 已審或已結案。

為傳遞 E 的有效控制出處，registry_inventory 在既有 schema／鍵／完整來源指紋驗證通過後，僅附加 placeholder_control 報告 metadata；每次驗證先清除舊 metadata。此為本次報告的直接資料相依，不變更 D1 控制或前三個 commit。普通來源及 deferred 不具有此資格；失效仍 E4／fail-closed。

完整 V／S／E 逐 pair、控制來源鍵／日期／決策者／origin／evidence 與來源統計同時輸出於 registry_identity.json 及 registry_identity.md；registry_source_coverage.json／md 加列全部三筆 placeholder 的歷史配對數，包含零值。383 僅是本 BASE 驗收值，production 依實際來源、有效控制與共用舊條件重新計算，不讀歷史證據、不硬編383個 pair。
