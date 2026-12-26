W2-A 第三批｜main 差異審查 v4
審查日期：2026-12-26
審查階段：stage=main-diff
PASS
G-M2 差異審查

必改項目0

建議項目1

GitHub CISUCCESS



同意將 461d81cf0205129fdff4ef5033bcc1028b5d3477 綁定為新的 REVIEWED_MAIN_SHA，依已核准的決定 v6 繼續整合驗收。

第三批規格 v2、附錄 B v1、候選提交及決定 v6 均不需要修改。
一、附件完整性核對
核對對象	實際結果
ZIP SHA-256	PASS
SHA256SUMS 清單	18／18 相符
ZIP 檔案總數	19，含雜湊清單本身
未列入清單的其他檔案	0
main 差異審查 v4 文件雜湊	PASS
main_raw.z 雜湊	PASS
main_full.diff 雜湊	PASS
決定 v6 文件雜湊	與上一輪審定版本相同
實際重新計算的 SHA-256：
ZIP:
f2696a7bf4732b649282b382ee0dcfd91e6300ee863f7c31cbcca9620dc42584

審查文件:
bdd45e366390ed436786e9e9c26301e3de69343a8725372c1460e321c191ac72

main_raw.z:
916deb467ecd990fed788a15e93848da21c33d4f89f1c0ce6ce7f2fb1951c445

main_full.diff:
e4d2eef9eb9535503dfffd72e822085fe1ef31889b37a5f33fa75ba7898cdb60


全部符合申報值，附件完整性檢查通過。
二、逐項審查結果
項目	結論
1. 21 個檔案及其中 17 個不變	PASS
2. Esc 修改與第三批相容性	PASS
3. 最終提交 b6278544	PASS
4. 建置工具和決定 v6 例外	PASS
5. GitHub CI 最終結果	PASS
1. 完整差異與上一輪的比較 — PASS
我直接取用上一輪已審查的 v3 審查包，對兩版的 main_raw.z 和 main_full.diff 逐檔比較，而非僅採信 v4 報告。
比較項目	實際結果
上一輪完整差異檔案	20
本輪完整差異檔案	21
原始 raw 紀錄及完整 diff 區段均相同	17
原有差異內容改變	3
新增差異檔案	1
另外核對了 21 個檔案的 raw 物件編號與完整 diff 的 index 紀錄，全部相符。

直接查詢 GitHub 的 c34b5ed0..461d81cf 比較結果：
檔案	新增行	刪除行
src/index.html	21	9
index.html	23	11
changelog.js	2	0
pending.js	1	9
合計	47	29
GitHub 顯示前進 7 個提交、落後 0 個提交，檔案清單及行數與審查包一致。

其中 pending.js 是更新時間及移除已拒絕的 R0052 回報紀錄，沒有修改其餘紀錄或執行邏輯，不影響第三批的元件識別。

確認 §2 的差異範圍正確。
2. Esc 改動與第三批 32 個元件的相容性 — PASS
2.1 獨立重建及插入驗證
本輪除了檢閱 W2-A 的測試證據，我另行使用之前已審查的原始碼及正式候選原始碼，在暫存環境實際執行差異套用。

執行結果：
上一輪 main 的 src/index.html Git blob:
9be0977708e9b894a6b584d6ac2a5f7d5572a864

套用本輪 Esc 差異：
git apply return code = 0

重建後的 Git blob:
2a690201d72c50222363ad12f875d7af588b32aa

與本輪 main_raw.z 記載相同：True

第三批正式候選修改行數：24
新增 data-ui 屬性數：32
不同的新增 key 數：32

既有 HTML data-ui 屬性：140
既有屬性內容及順序不變：True
既有 setAttribute 宣告：2

32 個新增屬性全部成功插入
24 行插入位置各自唯一
插入後 HTML data-ui 屬性：172
不同的 HTML data-ui 屬性值：172


因此可以獨立確認：
- Esc 修改沒有破壞第三批的插入位置。
- 既有 142 個宣告沒有遭到本輪變更。
- 第三批新增的 32 個屬性仍可原樣套用。
- 不需要修改附錄 B v1 或重新製作第三批候選提交。
2.2 執行期及固定連結證據
檢查項目	審查包實測結果
既有宣告	142
第三批新增宣告	32
整合後總宣告	174
執行期檢查點	172
1280、390 寬度檢查	通過
MutationObserver 重複 key	0
頁面錯誤	0
執行期 UI keys 測試	UI KEYS ALL PASSED，rc=0
G5 面板	2,765
固定連結	1,521
G5 比對	IDENTICAL，rc=0
Esc 的新增邏輯集中於關閉順序、浮窗層級、焦點及鍵盤事件分派。沒有修改第三批協作區、修復分流地圖的節點建立方式或對應的 data-ui 屬性。

未發現 W3 與 W2-A 第三批之間的衝突。
3. 最終提交 b6278544 是否可以接受 — PASS
已直接從 GitHub 查詢該提交：
b6278544f05cfb04e3f4cc6983fbccf443ff3bfb


確認它相對已審查的 50a5166f 只有一個新增提交，改動如下：
檔案	實際修改
changelog.js	詳細更新紀錄日期由 12/25 改為 12/26
changelog.js	更新摘要日期由 12/25 改為 12/26
index.html	sao-build 由 313bc54d20 改為 d5a0cead9c
index.html	changelog.js 快取版本由 877eeb9f 改為 8217450b
沒有修改 src/index.html，亦沒有修改 Esc 執行邏輯。

可接受沿用 50a5166f 的 Esc 專用驗收結論，理由為：
1. 已直接核實兩個提交之間沒有 Esc 程式差異。
2. 最終提交只涉及日期及對應建置產物。
3. 最新 main 重新建置結果為逐位元組相同。
4. 最新 main 的 GitHub CI 已全部通過。
本輪接受該提交的增量差異，不屬於未經審查的放行。 但不將先前的 58 案、155 步誤記為在 b6278544 上重新執行的結果。
4. 建置工具及決定 v6 的例外條件 — PASS
依實際檔案比較，確認下列範圍相對上一輪 c34b5ed0 均未改變：
- tools/
- registry/
- src/build.py
- tests/
決定 v6 唯一核准的建置工具例外仍為：
tools/check_refs.py
模式：100644
SHA-256：
634cfaf8ede259d17e523523a3b369b29a30bee13317fd49bb86a958685e8fff


tools/check_refs.py 的完整 raw 紀錄和完整差異與上一輪相同。

本次試整合紀錄亦顯示：
- MB、INT 均通過建置工具核對。
- 比較基準使用 461d81cf。
- 唯一合併衝突是建置產物 index.html。
- 使用既定的 src/build.py 重新產生。
- G-M3、G-M4、G-M5 均通過。
不需要新增建置工具例外，也不需要出決定 v7。
5. GitHub CI 最終結果 — PASS
已實際透過 GitHub 查詢指定 SHA 的 push workflow，以及該 workflow 的個別工作結果。
欄位	實際查詢結果
Commit	461d81cf0205129fdff4ef5033bcc1028b5d3477
Workflow	check_refs
Run number	245
Run ID	51834184516
Job	check
Job ID	160249716275
Status	completed
Conclusion	success
查看 GitHub CI 完整結果

已另外查詢各步驟的結論，以下全部為 success：
- 引用檢查
- index.html 逐位元組建置比對
- Regression cases
- G5 行為基準
- Smoke test
- JourneyMap 修復測試及獨立稽核
- Registry identity fixtures
- Registry identity report
因此，審查包打包當時尚未完成的 CI，現在已有正式成功結果，沒有待確認項目。
三、必改項目（M）
無，共 0 項。
四、建議項目（N）
N01：建議明確標示反向 diff 的比較方向
- 位置： 4_證據/main/b6278544_vs_50a5166f.diff、審查文件 §3。
- 問題： 附件差異採用由新版對舊版的反向比較，因此顯示 12/26 改回 12/25。
- 建議： 後續審查包標明比較方向，或統一採用舊版至新版的正向 diff，避免判讀錯誤。
- 判定： 非阻擋。我已透過 GitHub 正向差異確認實際修改，不需要為此重出審查包。
五、裁決範圍與下一步
本次 main-diff 審查正式判定 PASS。

以下事項維持原判定及原核准內容：
項目	處理方式
第三批規格 v2	不修改
附錄 B v1	不修改
已審候選 ada51503	不修改
基準例外與合併驗收決定 v6	不修改
兩支已審腳本	不修改、不重審
舊整合結果 affa120f	維持作廢
新的正式整合驗收	尚未完成
發布授權	本次未授權
本次獨立執行了雜湊核對、前後差異比較、原始碼重建、32 個元件插入測試及 GitHub CI 查詢；沒有重跑完整瀏覽器測試或正式 G-M1～G-M6。試整合的 rc=3、略過 G-M6 且未產生正式整合紀錄的結果，不得追認為正式整合驗收通過。

下一步： W2-A 將本次審查確認行及原文雜湊寫入 main-diff 審查紀錄，請站長核准新的限時暫停窗口，重新讀取遠端 main 後，使用決定 v6 的已審腳本從 G-M1 開始執行正式整合驗收。

W2A-B3-VERDICT: PASS stage=main-diff BASE_SHA=a3db45617085d62790624cf8586da12ebff7aeda REVIEWED_MAIN_SHA=461d81cf0205129fdff4ef5033bcc1028b5d3477 full_diff_sha256=e4d2eef9eb9535503dfffd72e822085fe1ef31889b37a5f33fa75ba7898cdb60 raw_diff_sha256=916deb467ecd990fed788a15e93848da21c33d4f89f1c0ce6ce7f2fb1951c445