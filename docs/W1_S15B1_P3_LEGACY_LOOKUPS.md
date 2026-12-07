# W1 S15-B1｜P3 舊查找清冊

基準：`a4f6749c6a45599ec762e6394eff81e4512bb307`。依 S15-B1 V0.1.0.1 §3 B1-06、R0.5 階段 2～4、R0.6 §5／§7。

唯讀盤點；本批未移除、改寫或接管任何舊查找。每列以 `git grep -n -w -e <名稱> a4f6749c6a45599ec762e6394eff81e4512bb307 -- src/index.html "tools/*.py"` 取得字面引用行，定義行及整行註解排除後列前五處。計數是候選引用行數（同一行多次使用只計一次），不是執行次數或已驗證的完整呼叫圖；可能包含資料屬性、字串、行內註解、索引填入，真正移除前仍須語意查核。交付證據 `evidence/p3_git_grep.stdout` 附原始 grep，可追查其餘引用。替代方式是規劃，不代表目前工具已有永久 ID 或採用值。

R0.6 階段 2 僅規定物品引用逐批遷移，沒有核准細分批次編號，故皆標「待定」；R0.5 明列後續 NPC／地點或怪物／任務移除者，按原階段保留，不提前刪除。

| 查找 | 定義（BASE 行號） | 呼叫／使用候選（前 5 處） | 用途 | Registry 替代方向 | 預計移除批次 | 移除 Gate |
| --- | --- | --- | --- | --- | --- | --- |
| `ikey` | `src/index.html:1076` | 9 處；`src/index.html:978`, `src/index.html:1078`, `src/index.html:1620`, `src/index.html:1725`, `src/index.html:1735` | 舊物品鍵改為現有 ITEMS 鍵 | it:；範圍別名、舊鍵映射 | 階段 2：待定 | G3／G5／G6／G8 |
| `ITEM_OLD` | `src/index.html:1075` | 3 處；`src/index.html:978`, `src/index.html:1076`, `src/index.html:1077` | 舊物品名稱對照及補 aka | it:；審定 aliases 與 legacy_links | 階段 2：待定 | G3／G5／G6／G8 |
| `offOf` | `src/index.html:1571` | 6 處；`src/index.html:1355`, `src/index.html:1380`, `src/index.html:1568`, `src/index.html:1577`, `src/index.html:2147` | ITEMS.fr 對官網裝備／道具 | it:；外部編號及已確認來源關聯 | 階段 2：待定 | G3／G5／G6／G8 |
| `matRef` | `src/index.html:1751` | 7 處；`src/index.html:1411`, `src/index.html:1416`, `src/index.html:1424`, `src/index.html:1755`, `src/index.html:1767` | 材料名稱到連結、圖示、顯示名 | it:；範圍解析後按 ID 取採用值與圖示 | 階段 2：待定 | G3／G5／G6／G8 |
| `en2go` | `src/index.html:1745` | 1 處；`src/index.html:1751` | 中文／英文到舊物品連結的首選索引 | it:；範圍別名及 legacy_links | 階段 2：待定 | G3／G5／G6／G8 |
| `enGo` | `src/index.html:2459` | 3 處；`src/index.html:1620`, `src/index.html:1751`, `src/index.html:2465` | 名稱逐集合查找，含配方備援 | it:；名稱解析，配方路由另由 key_map 處理 | 階段 2：待定 | G3／G5／G6／G8 |
| `OID` | `tools/build_recipes.py:253` | 3 處；`tools/build_recipes.py:295`, `tools/build_recipes.py:304`, `tools/build_recipes.py:605` | 配方成品名稱對官網編號 | it:；核准外部編號，舊對照只作候選 | 階段 2：待定 | G3／G5／G6／G8 |
| `MAT` | `tools/build_recipes.py:249` | 2 處；`tools/build_recipes.py:291`, `tools/build_recipes.py:304` | 配方材料舊稱轉遊戲名稱 | it:；材料來源範圍別名 | 階段 2：待定 | G3／G5／G6／G8 |
| `SAME` | `tools/build_recipes.py:247` | 1 處；`tools/build_recipes.py:293` | 參考地圖名稱轉遊戲名稱 | it:；來源範圍別名 | 階段 2：待定 | G3／G5／G6／G8 |
| `REP_MAT` | `src/index.html:978` | 1 處；`src/index.html:1006` | 回報配方材料舊稱轉本站名稱 | it:；回報來源範圍別名 | 階段 2：待定 | G3／G5／G6／G8 |
| `zhE` | `src/index.html:2146` | 21 處；`src/index.html:1423`, `src/index.html:1425`, `src/index.html:1591`, `src/index.html:1603`, `src/index.html:1621` | 官網／遊戲物品中文名多重備援 | it:；已確認身份＋中文名稱來源；D2 未核准維持原路徑 | 階段 2（D2 核准後）：待定 | G3／G5／G6／G8 |
| `zhI` | `src/index.html:2147` | 15 處；`src/index.html:1226`, `src/index.html:1245`, `src/index.html:1285`, `src/index.html:1300`, `src/index.html:1367` | 本站物品中文名多重備援 | it:；已確認身份＋中文名稱來源；D2 未核准維持原路徑 | 階段 2（D2 核准後）：待定 | G3／G5／G6／G8 |
| `dn` | `src/index.html:2148` | 12 處；`src/index.html:1245`, `src/index.html:1603`, `src/index.html:1764`, `src/index.html:1846`, `src/index.html:1947` | 物品標題中／英／法順序 | it:；身份後按核准 policy 產生名稱 | 階段 2（D2 核准後）：待定 | G3／G5／G6／G8 |
| `dnSub` | `src/index.html:2150` | 5 處；`src/index.html:1603`, `src/index.html:2318`, `src/index.html:2329`, `src/index.html:2398`, `src/index.html:2472` | 副標英文、法文與名稱去重 | it:；身份後讀名稱觀察；顯示規則另核准 | 階段 2（D2 核准後）：待定 | G3／G5／G6／G8 |
| `mN` | `src/index.html:1150` | 17 處；`src/index.html:1227`, `src/index.html:1245`, `src/index.html:1302`, `src/index.html:1351`, `src/index.html:1406` | 怪物編號／名稱對中文 | mo:；樓層與來源範圍別名，保留出現紀錄 | 階段 2 引用接入／階段 4 移除評估：待定 | G3／G5／G6／G8 |
| `pN` | `src/index.html:1151` | 37 處；`src/index.html:1163`, `src/index.html:1227`, `src/index.html:1245`, `src/index.html:1305`, `src/index.html:1315` | 地點名稱對中文 | pl:；來源範圍別名，地點資料後續遷移 | 階段 2 引用接入／階段 3 移除評估：待定 | G3／G5／G6／G8 |
| `npcN` | `src/index.html:1156` | 15 處；`src/index.html:1144`, `src/index.html:1161`, `src/index.html:1245`, `src/index.html:1424`, `src/index.html:1627` | NPC 中文名或遊戲名 | np:；範圍別名及名稱來源 | 階段 2 引用接入／階段 3 移除評估：待定 | G3／G5／G6／G8 |
| `npcEn` | `src/index.html:1155` | 21 處；`src/index.html:1144`, `src/index.html:1154`, `src/index.html:1156`, `src/index.html:1627`, `src/index.html:1636` | NPC 遊戲名稱備援及內部 (2) 去除 | np:；範圍別名與顯示名稱分離 | 階段 2 引用接入／階段 3 移除評估：待定 | G3／G5／G6／G8 |
| `redirI` | `src/index.html:1568` | 5 處；`src/index.html:1215`, `src/index.html:1233`, `src/index.html:1489`, `src/index.html:1536`, `src/index.html:1583` | 本站物品轉裝備／道具舊連結 | it:；key_map／legacy_links，路由獨立 | 階段 2：待定 | G3／G5／G6／G8 |
| `redirP` | `src/index.html:1569` | 3 處；`src/index.html:1233`, `src/index.html:1489`, `src/index.html:1536` | 官網材料轉本站物品 | it:；外部編號及 legacy_links | 階段 2：待定 | G3／G5／G6／G8 |
| `bbGo` | `src/index.html:1620` | 2 處；`src/index.html:1625`, `src/index.html:1627` | 收購名稱到物品連結 | it:；收購來源範圍解析 | 階段 2：待定 | G3／G5／G6／G8 |
| `rewardGo` | `src/index.html:1466` | 1 處；`src/index.html:1471` | 任務獎勵文字解析到物品連結 | it:；任務獎勵範圍解析，數量與名稱分開 | 階段 2：待定 | G3／G5／G6／G8 |
| `recZh` | `src/index.html:1839` | 6 處；`src/index.html:1245`, `src/index.html:1764`, `src/index.html:1840`, `src/index.html:1846`, `src/index.html:1866` | 配方成品中文名備援 | it:；成品身份後查名稱 | 階段 2（D2 核准後）：待定 | G3／G5／G6／G8 |
| `findMon` | `src/index.html:1046` | 3 處；`src/index.html:1026`, `src/index.html:1051`, `src/index.html:1053` | 回報等按怪物名稱／aka 查找 | mo:；名稱及樓層範圍解析 | 階段 2 引用接入／階段 4 移除評估：待定 | G3／G5／G6／G8 |
| `EQX_BY` | `src/index.html:2154` | 4 處；`src/index.html:1568`, `src/index.html:1816`, `src/index.html:2035`, `src/index.html:2156` | 遊戲獨有裝備名稱對流水號 xN | it:；永久 ID 與舊鍵映射 | 階段 2：待定 | G3／G5／G6／G8 |
| `RECIPE_BY_EQ` | `src/index.html:1736` | 9 處；`src/index.html:1737`, `src/index.html:2027`, `src/index.html:2158`, `src/index.html:2195`, `src/index.html:2335` | 成品官網編號反查配方 | it:；依成品身份索引配方關係 | 階段 2：待定 | G3／G5／G6／G8 |
| `RECIPE_BY_MAT` | `src/index.html:1736` | 3 處；`src/index.html:1361`, `src/index.html:1364`, `src/index.html:1737` | 材料名稱反查配方 | it:；依材料身份索引配方關係 | 階段 2：待定 | G3／G5／G6／G8 |
| `OID_RECIC` | `src/index.html:1836` | 4 處；`src/index.html:2112`, `src/index.html:2113`, `src/index.html:2362`, `src/index.html:2374` | 配方成品官網編號對圖示 | it:；身份與圖示釘選 | 階段 2：待定 | G3／G5／G6／G8 |
| `FR2ID` | `src/index.html:2162` | 17 處；`src/index.html:1569`, `src/index.html:1584`, `src/index.html:2025`, `src/index.html:2146`, `src/index.html:2150` | 官網法文名轉本站物品鍵 | it:；法文來源範圍別名，拒絕碰撞 | 階段 2：待定 | G3／G5／G6／G8 |
| `ZH_ID` | `src/index.html:2143` | 3 處；`src/index.html:2144`, `src/index.html:2146`, `src/index.html:2147` | 中文名按舊 ID 查找 | it:；已確認來源關聯與舊鍵映射 | 階段 2（D2 核准後）：待定 | G3／G5／G6／G8 |
| `ZH_EN` | `src/index.html:2143` | 4 處；`src/index.html:1839`, `src/index.html:2144`, `src/index.html:2146`, `src/index.html:2147` | 中文名按英文查找 | it:；名稱範圍解析 | 階段 2（D2 核准後）：待定 | G3／G5／G6／G8 |
| `ZH_FR` | `src/index.html:2143` | 3 處；`src/index.html:2144`, `src/index.html:2146`, `src/index.html:2147` | 中文名按法文查找 | it:；名稱範圍解析 | 階段 2（D2 核准後）：待定 | G3／G5／G6／G8 |
| `GI_OID` | `src/index.html:2105` | 13 處；`src/index.html:1355`, `src/index.html:1425`, `src/index.html:2109`, `src/index.html:2112`, `src/index.html:2151` | 官網編號對遊戲觀察 | it:；觀察來源關聯，不覆蓋歷史 | 階段 2：待定 | G3／G5／G6／G8 |
| `GI_SITE` | `src/index.html:2105` | 3 處；`src/index.html:1355`, `src/index.html:2109`, `src/index.html:2291` | 本站物品名稱對遊戲觀察 | it:；來源關聯後依 ID 讀觀察 | 階段 2：待定 | G3／G5／G6／G8 |
| `GI_EN` | `src/index.html:2105` | 7 處；`src/index.html:2041`, `src/index.html:2109`, `src/index.html:2151`, `src/index.html:2196`, `src/index.html:2286` | 英文名稱對遊戲觀察 | it:；名稱範圍解析與觀察來源 | 階段 2：待定 | G3／G5／G6／G8 |
| `OID23` | `tools/build_recipes.py:548` | 1 處；`tools/build_recipes.py:605` | 第 2／3 層配方成品對官網編號 | it:；樓層及配方來源範圍關聯 | 階段 2：待定 | G3／G5／G6／G8 |
| `DG_ITEM` | `src/index.html:1392` | 2 處；`src/index.html:1411`, `src/index.html:1416` | 地下城掉落名稱映射 | it:；地下城來源範圍別名 | 階段 2：待定 | G3／G5／G6／G8 |
| `npcByName` | `src/index.html:1738` | 5 處；`src/index.html:1389`, `src/index.html:1760`, `src/index.html:1795`, `src/index.html:1838`, `src/index.html:2036` | 按樓層與名稱查 NPC | np:；樓層／來源／情境別名，避免選首筆 | 階段 2 引用接入／階段 3 移除評估：待定 | G3／G5／G6／G8 |
| `dgMonByName` | `src/index.html:1401` | 1 處；`src/index.html:1416` | 地下城怪物名稱及 aka 查找 | mo:；樓層與情境別名 | 階段 2 引用接入／階段 4 移除評估：待定 | G3／G5／G6／G8 |
| `recGo` | `src/index.html:1838` | 2 處；`src/index.html:1845`, `src/index.html:2036` | 配方成品／NPC 連結 | it:/np:；已核准身份，route 與 entity 分開 | 階段 2：待定 | G3／G5／G6／G8 |
| `zhGo` | `src/index.html:2458` | 1 處；`src/index.html:2465` | 舊物品連結轉中文名 | it:；legacy_links 與名稱來源 | 階段 2（D2 核准後）：待定 | G3／G5／G6／G8 |
| `eqById` | `src/index.html:2159` | 18 處；`src/index.html:1245`, `src/index.html:1621`, `src/index.html:1623`, `src/index.html:1748`, `src/index.html:1753` | 裝備官網／臨時編號查物品 | it:；外部 ID 及舊鍵映射 | 階段 2：待定 | G3／G5／G6／G8 |
| `prById` | `src/index.html:2341` | 23 處；`src/index.html:1245`, `src/index.html:1388`, `src/index.html:1423`, `src/index.html:1489`, `src/index.html:1536` | 道具官網／臨時編號查物品 | it:；外部 ID 及舊鍵映射 | 階段 2：待定 | G3／G5／G6／G8 |
| `SET_BY` | `src/index.html:2455` | 4 處；`src/index.html:2214`, `src/index.html:2253`, `src/index.html:2456`, `src/index.html:2462` | 物品名稱對套裝成員關係 | it:/st:；成員用物品身份 | 階段 2：待定 | G3／G5／G6／G8 |
| `POT_BY` | `src/index.html:2455` | 4 處；`src/index.html:2026`, `src/index.html:2456`, `src/index.html:2462`, `src/index.html:2470` | 物品名稱對藥水效果 | it:；身份後讀來源觀察 | 階段 2：待定 | G3／G5／G6／G8 |
| `ZMOB` | `src/index.html:1149` | 1 處；`src/index.html:1150` | 怪物圖鑑編號對中文名 | mo:；外部圖鑑編號與中文名來源 | 階段 2 引用接入／階段 4 移除評估：待定 | G3／G5／G6／G8 |
| `ZMOBN` | `src/index.html:1149` | 1 處；`src/index.html:1150` | 怪物名稱對中文名 | mo:；範圍別名與中文名來源 | 階段 2 引用接入／階段 4 移除評估：待定 | G3／G5／G6／G8 |
| `ZPL` | `src/index.html:1149` | 4 處；`src/index.html:1151`, `src/index.html:1431`, `src/index.html:2264`, `src/index.html:2282` | 地點名稱對中文名 | pl:；範圍別名與中文名來源 | 階段 2 引用接入／階段 3 移除評估：待定 | G3／G5／G6／G8 |
| `ZNPC` | `src/index.html:1149` | 5 處；`src/index.html:1156`, `src/index.html:2266`, `src/index.html:2282`, `src/index.html:2294`, `src/index.html:2298` | NPC 名稱對中文名 | np:；範圍別名與中文名來源 | 階段 2 引用接入／階段 3 移除評估：待定 | G3／G5／G6／G8 |
| `ZNPCEN` | `src/index.html:1154` | 1 處；`src/index.html:1155` | NPC 舊名稱對遊戲名稱 | np:；來源範圍別名 | 階段 2 引用接入／階段 3 移除評估：待定 | G3／G5／G6／G8 |

## 每列適用的移除前驗收

- G3：經審定的 key_map 逐物件比對身份、資料、引用與採用值；核對釘選，僅允許已核准差異。
- G5：以固定基準驗證搜尋、面板、配方／圖鑑跳轉、回報解析及操作；不得重抓掩蓋差異。
- G6：分頁 route 與 entity 連結分開驗證，舊名稱、回報格式及舊連結仍可用。
- G8：預覽環境實際預演回退；保留期間新進回報、探索地圖等正式資料。

所有後續搬遷批次仍須通過 R0.6 指定的 G1～G8。本清冊不構成任何移除或切換授權。
