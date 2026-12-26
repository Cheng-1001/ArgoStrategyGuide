W2-A 第三批｜正式整合驗收審查 v2
審查日期：2026-12-26
審查階段：stage=integration
審查依據：第三批規格 v2、附錄 B v1、基準例外與合併驗收決定 v6
PASS
正式整合驗收

必改項目0

G-M1～G-M66/6

G-M6 證據檔案27/27

附件完整性53/53

G-C1～G-C88/8

遠端 main未前進



同意本次整合結果 4fd83630db5a0894756791fdb66ac51487e2445f 通過正式整合審查，可以送站長進行獨立的發布授權。

本裁決不等於發布授權。
一、附件完整性檢查
先重新計算外層 ZIP 的 SHA-256，再依包內 SHA256SUMS 逐檔核對。
檢查項目	實際結果
ZIP SHA-256	PASS
ZIP 檔案總數	54
清單列出檔案數	53
雜湊相符	53
雜湊不符	0
未列入清單的其他檔案	0
整合審查送審 v2 文件雜湊	PASS
integration_record.json 雜湊	PASS
實際計算結果：
ZIP:
32d98bc786b20663221c887c269c8a468047a32043bca4ea46d19c8fa5a77135

整合審查送審 v2:
d897b15605d7b2228761dd0033b07e9dc565c7ebc85671f2652605a4b87e1431

integration_record.json:
d7ecf32890446b52845c6a09e23c256f2c3118033fb1a75463fd9b037b383943


全部符合申報值。

附帶說明：本次 ZIP 的中文檔名未設定 UTF-8 旗標。我使用原始檔名字元組重新解碼，確認 53 個檔名與清單一對一對應，並逐檔計算雜湊，未跳過任何檔案。
二、六項指定審查結果
編號	審查項目	結論
1	整合紀錄、欄位、工具及審查紀錄雜湊	PASS
2	compare_base 與 REVIEWED_MAIN_SHA 的一致性	PASS
3	MAIN_SHA 沒有新增提交	PASS
4	建置工具例外符合核准範圍	PASS
5	main → INT 的完整改動範圍	PASS
6	G-M6 的 27 個證據及 G-C1～G-C8	PASS
1. 整合紀錄與審查身分綁定 — PASS
1.1 整合紀錄欄位
直接讀取 3_整合紀錄/out/integration_record.json，並與已審發布腳本要求的欄位逐一比較。
- 20 個必要欄位全部存在。
- 欄位名稱、集合及順序均符合要求。
- kind 為 w2a-b3-integration。
- result 為 INTEGRATION PASSED。
- gm6_rc 為 0。
提交身分全部符合本次指定對象：
BASE_SHA=a3db45617085d62790624cf8586da12ebff7aeda
CANDIDATE_SHA=ada515032d6d3e5d4122989339bb41dec11dd209
MAIN_SHA=461d81cf0205129fdff4ef5033bcc1028b5d3477
MB=461d81cf0205129fdff4ef5033bcc1028b5d3477
INT=4fd83630db5a0894756791fdb66ac51487e2445f
INT_TREE=f99a837146d9199b284d159cd48e5760fa7eb5f0


1.2 文件與腳本
將本輪文件與腳本直接和上一輪審定 v6 的檔案比較。
檔案	SHA-256 核對	逐位元組比較
決定 v6	6efa859b…a7142	相同
integrate_b3_v5.py	237c330a…a198	相同
publish_b3_v5.sh	13730848…19f9	相同
確認未替換或修改已核准的腳本。
1.3 五個已審工具
我重新計算先前已審工具原件的 SHA-256，而不只是比較文件上記載的數字。
工具	SHA-256
run_gates_b3_v1.sh	34093bb6…8544
ui_insert_gate_b3_v1.py	b58d8682…d252
ga8_run_b2_v1.sh	6fd02cf2…75a3b
site_audit_full.js	3f1fa539…e58c
base_advance_check_b3_v1.py	8972b584…c4d6
五個完整雜湊均與整合紀錄、已審整合腳本的固定值相同。
1.4 實作審查及 main 差異審查紀錄
核對對象	結果
impl_run2.txt	SHA-256 相符，與正式實作審查包的原件逐位元組相同
impl_review.json	SHA-256 相符
實作審查 GPT 原文	SHA-256、確認行及對象相符
main_review.json	SHA-256 相符
main 差異審查 GPT 原文	SHA-256、確認行及對象相符
main raw/full diff 雜湊	與上一輪實際審過的兩個差異檔相符
GM6.txt	SHA-256 相符
GM6_MANIFEST.sha256	SHA-256 相符
實際重新計算的關鍵紀錄雜湊：
impl_gate_log_sha256:
89f1a06d2c62a158d3b9eb52d9465059dbc683d94104a5fe7bc78b8f9819e698

impl_review_record_sha256:
bc025d750efecc78f45a9ba50e58fe10e85f9b88d54e198c2531fb19dbfccbc8

main_review_record_sha256:
ee5384b3698c14efda74939a2348c4bf732d7c60c9ea82340f1f5cfb2937dfc2

gm6_log_sha256:
0a7aa05a828a1af6a7989606fe477736c8c11592667f0e66c921bd3d63053b09

gm6_manifest_sha256:
a2626a9d5e7522d900185e9d3261497b5f1c88222c05b18ee58b565e95fd7fd3


沒有使用作廢的整合審查包 v1 所屬的整合紀錄。
2. compare_base 與 REVIEWED_MAIN_SHA — PASS
按照指定要求，直接從兩個 JSON 檔案讀取實際欄位。
檔案	欄位	實際讀取值
integration_record.json	compare_base	461d81cf0205129fdff4ef5033bcc1028b5d3477
main_review.json	target.REVIEWED_MAIN_SHA	461d81cf0205129fdff4ef5033bcc1028b5d3477
integration_record.json	MAIN_SHA	461d81cf0205129fdff4ef5033bcc1028b5d3477
integration_record.json	MB	461d81cf0205129fdff4ef5033bcc1028b5d3477
四個值完全相同，也與我上一輪 main 差異 v4 的 PASS 對象相同。

決定 v5 審查時的 N01 人工核對要求已落實。
3. main 在審查之後是否前進 — PASS
除了檢查整合紀錄，我另外直接查詢了 GitHub 遠端 main 的提交 SHA。
GitHub main 實際回傳：
461d81cf0205129fdff4ef5033bcc1028b5d3477


另外確認：
- GM2_raw_routine.z：0 bytes。
- REVIEWED_MAIN_SHA == MAIN_SHA：成立。
- MAIN_SHA == 遠端 main：本次查詢成立。
- BASE_SHA..MAIN_SHA：仍為已審查的 21 個檔案。
截至本次查詢，main 沒有前進，不需要再做一輪 main 差異審查。
4. 建置工具例外 — PASS
integration_record.json 中的 build_dep_exceptions 實際內容只有：
{
  "tools/check_refs.py": "634cfaf8ede259d17e523523a3b369b29a30bee13317fd49bb86a958685e8fff"
}


我另外從 GitHub 的指定 MAIN_SHA 讀取 tools/check_refs.py 原始內容，重新計算 SHA-256：
634cfaf8ede259d17e523523a3b369b29a30bee13317fd49bb86a958685e8fff


與決定 v6 核准的唯一例外完全相同。

整合原始紀錄也顯示 MB、INT 在建置前、G-M6 執行前，共四次依賴核對均通過。

沒有新增、擴大或替換建置工具例外。
5. main → INT 完整差異 — PASS
本項未僅依賴 W2-A 的報告，而是獨立比較正式實作審查包的完整差異、raw 紀錄、此次整合差異及 G-M6 原始碼快照。
5.1 改動範圍
檔案類別	數量	實際核對結果
src/index.html	1	只增加核准的 32 個屬性
index.html	1	相同的 32 個屬性及建置識別值
tests/ui_keys.json	1	與已審候選相同
tests/ui_keys_test.js	1	與已審候選相同
CLAUDE.md	1	只修改已核准的一列
docs/uiinv/r0.2/b3/	10	與已審候選相同
合計	15	全部符合
實際差異：新增 4,808 行、刪除 58 行。

12 個檔案（兩個測試檔及十個文件）的完整 diff 區段、Git blob 編號及檔案模式，全部與先前已審候選相同。

十個新增文件亦逐一從 patch 重建內容並計算 Git blob SHA-1，全部符合 raw 紀錄。
5.2 獨立重建 32 個插入
取先前正式實作審查已通過的原始碼，取得原有的 24 行修改、32 個屬性插入，再套用到本次 MB。
原始碼：
獨立套用已審插入 → 與 INT 原始碼逐位元組相同

建置產物：
獨立套用已審插入 → 除 sao-build 外逐位元組相同


另外實際使用 git apply 重建本次 main_int.diff：
git apply return code = 0

src/index.html     與 GM6 候選快照相同
index.html         與 GM6 候選快照相同
tests/ui_keys.json 與 GM6 候選快照相同


既有 142 個宣告未改變，新增 32 個後為 174 個。

未發現 Esc 行為程式、資料 ID、固定連結、資料檔或 registry 夾帶修改。
5.3 CLAUDE.md
實際比較兩份 patch 的新增行與刪除行，確認本次修改與正式實作審查通過的改動完全相同。
- 只刪除一列、增加一列。
- 兩列均為 tests/ui_keys.json 對應說明。
- 站長先前在 main 新增的其他內容未被本次差異覆蓋。
決定 v4 文件存檔仍維持原候選內容；決定 v6 及新版執行腳本依核准程序另行保存，不必因此修改候選文件。
三、正式 G-M1～G-M6 驗收證據
實際執行時段換算為台灣時間：
事件	時間
暫停窗口開始	14:15:27
整合驗收開始	14:15:28
整合驗收結束	14:57:08
暫停窗口期限	17:15:27
整合驗收耗時 41 分 40 秒，完整執行落在站長核准的暫停窗口內。
Gate	原始證據與判定	結論
G-M1	實作驗收及 GPT 審查紀錄身分一致	PASS
G-M2	已審 main，新增例行差異 0 個	PASS
G-M3	唯一衝突為 index.html，由固定工具重新建置	PASS
G-M4	32 個核准插入完全相符	PASS
G-M5	建置一致性檢查通過	PASS
G-M6	完整子 Gate 執行，正式回傳 0	PASS
int5_run.txt 結尾具備 INTEGRATION PASSED、完整提交身分、整合紀錄雜湊及 rc=0。

本次不是 --skip-gm6 測試模式。
四、G-M6 的 27 個輸出及子 Gate
4.1 證據完整性
我將 GM6_MANIFEST.sha256 的檔名清單、實際資料夾檔案集合、已審發布腳本寫死的必要檔案清單三者交叉比對。
檢查項目	實測數字
發布腳本要求	27
MANIFEST 列出	27
GM6 實際檔案	27
重新計算雜湊相符	27
缺少檔案	0
多餘檔案	0
重複檔名	0
GM4、GM6 六個原始碼及清冊快照比對	6/6 相同
包含清單順序在內，均符合發布腳本的固定契約。
4.2 G-C1～G-C8 逐項驗收
Gate	實際證據	結論
G-C1	NUL 分隔清單、文字清單和 raw 差異路徑完全相同，15 個檔案	PASS
G-C2	前兩批宣告保留，附錄 B 核准清單相符	PASS
G-C3	原始碼及建置產物只增加核准項目	PASS
G-C3b	重新建置通過、工作樹乾淨	PASS
G-C4	靜態 174 個 key，base、cand 各 172 個檢查點	PASS
G-C5	Smoke 原始輸出 211 個 ok，結尾 ALL PASSED	PASS
G-C6	兩邊 G5 輸出逐位元組相同、固定連結 1,521	PASS
G-C7	兩邊引用檢查回傳 0，完整報告逐位元組相同	PASS
G-C8	兩邊全站稽核 JSON 逐位元組相同	PASS
4.3 G-C4：元件執行期檢查
項目	MB（base）	INT（cand）
原有宣告	142	142
第三批新增宣告	0	32
總宣告	142	174
執行期檢查點	172	172
頁面錯誤	0	0
執行結果	PASS	PASS
候選在 1280、390 兩個寬度的紀錄，均顯示 174／174 個 key 曾出現，重複 key 為 0。

此外，我直接從 GitHub 指定提交讀取四個 fixtures，重新計算雜湊，與 base、cand 實測紀錄完全相同。
Fixture	實際雜湊比對
reports.js	相符
pending.js	相符
jmmeta.js	相符
formcfg.js	相符
兩次執行的 index.html 雜湊亦分別符合 MB、INT 的實際快照，沒有使用錯誤來源的跡象。
4.4 G-C6～G-C8：行為及資料不變性
項目	MB	INT
G5 面板數	2,765	2,765
資源數	153	153
路線數	37	37
搜尋檢查數	13	13
固定連結	1,521	1,521
全站稽核程式錯誤	0	0
壞連結	0	0
壞圖片	0	0
頁面錯誤	0	0
既有資料提示	12	12
Emoji 佔位紀錄	58	58
G5 結果、引用檢查完整報告及全站稽核 JSON，均已實際進行逐位元組比較，全部相同。

既有的資料提示與 Emoji 佔位紀錄不代表本批新增問題，也未被誤記為全部歸零。
4.5 傳輸量紀錄
390 寬度、冷快取傳輸量MB 基準3,098,664
bytes
INT 候選3,099,633
bytes

增加量

969 bytes（約 0.0313%）

請求數

90 → 90

水平溢出

0 → 0


規格預期增加約 970 bytes，本次實測增加 969 bytes，符合預期。

依規格，傳輸量只記錄，不另作為阻擋 Gate。
五、必改項目（M）
無，共 0 項。

沒有發現需要修改規格、附錄、正式候選、決定 v6、腳本或本次整合結果的問題。
六、建議項目（N）
N01：後續 ZIP 應設定 UTF-8 檔名旗標
- 位置： 整合審查包 ZIP 打包程序。
- 問題： 中文檔名未設定 UTF-8 旗標，部分解壓縮工具會將其顯示為亂碼。
- 建議： 打包後確認中文檔名的 UTF-8 旗標，並以標準 ZIP 讀取工具重新核對檔名及 SHA256SUMS。
- 判定： 非阻擋。本輪已正確還原原始檔名並完成 53／53 雜湊核對，不需要重出審查包。
七、最終裁決與發布限制
正式整合審查結論：PASS。

確認本次 INT 符合決定 v6 的整合驗收要求。

本輪實際執行了附件雜湊核對、前後版本比較、已審工具雜湊重算、JSON 欄位驗證、差異重建、32 個屬性插入驗證、27 個證據檔案核對，以及 GitHub 遠端 main 和 fixtures 的讀取驗證。

由於 INT 尚未推送，我未直接從遠端重新取得 INT Git 物件，也未自行重跑完整的 41 分鐘瀏覽器與整合測試；其正式執行結果依本次提交的完整 Gate 原始紀錄、差異及可交叉驗證的快照判定。

後續仍須遵守：
1. 站長另外提供發布授權行。
2. 使用已審定的 publish_b3_v5.sh。
3. 不得直接沿用作廢的 affa120f 整合結果。
4. 不得在超出核准暫停窗口後自行延長暫停。
5. 若遠端 main 再度前進，必須依決定 v6 回到 G-M2，重新完成正式整合驗收及整合審查。
6. 發布 G-M7 及發布後確認尚未執行，本次不判定其通過。
下一步： W2-A 保存本次 GPT 審查原文及雜湊，建立 stage=integration 的審查紀錄，交由站長另行授權發布。

W2A-B3-VERDICT: PASS stage=integration INT=4fd83630db5a0894756791fdb66ac51487e2445f integration_record_sha256=d7ecf32890446b52845c6a09e23c256f2c3118033fb1a75463fd9b037b383943