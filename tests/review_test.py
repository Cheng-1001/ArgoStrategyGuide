"""Local test for the review web app UI (google/review.html) with a fake google.script.run.

Usage: python3 tests/review_test.py [screenshot-dir]
Checks: priority order (monsters and items before places, oldest first), type/floor filters and counts,
approve moves to the next card and the item into "done", reject asks for a reason, screenshot loads,
coordinates mark the floor map, no horizontal scroll at 390px, and the "已有同名資料" box
(same-name reports in the sheet, same-name site data loaded in a sandboxed iframe, places/NPCs near
reported coordinates, HTML in site data stays text, a site that can't be read is explained). Exits 1 on failure.
"""
import base64, json, os, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else None
html = open(os.path.join(ROOT, "google", "review.html"), encoding="utf-8").read()
img = "data:image/jpeg;base64," + base64.b64encode(open(os.path.join(ROOT, "reports", "R0001.jpg"), "rb").read()).decode()

def it(row, id_, t, fl, name, fields, status="待審核", result="", time="2026/11/01 10:%02d" ):
    return {"row": row, "id": id_, "time": time % row, "type": t, "floor": str(fl), "name": name, "fields": fields,
            "shots": ["f" + id_, "g" + id_] if row % 2 else ["f" + id_], "status": status, "note": "", "result": result}
ITEMS = [
    it(2, "R0001", "怪物", 1, "Young Spider", [["怪物・等級", "3"]], "核准", "已上線 2026-11-01 00:25"),
    it(3, "R0002", "地點", 1, "Hidden Well", [["地點・種類", "其他"], ["地點・座標 x, z", "4309, 3697"]]),
    it(4, "R0003", "怪物", 1, "Albal", [["怪物・等級", "8"], ["怪物・座標 x, z", "2513, 3722"]]),
    it(5, "R0004", "物品", 2, "Wolf Fangs", [["物品・怎麼拿到的", "怪物掉落"], ["物品・來源", "White Dire Wolf"]]),
    it(6, "R0005", "地點", 2, "Urbus Shop", [["地點・種類", "NPC"], ["地點・座標 x, z", "10, -20"]]),
    it(7, "R0006", "怪物", 2, "Bull", [["怪物・等級", "12"]]),
    it(8, "R0007", "怪物", 1, "AL BAL", [["怪物・等級", "8"]]),
    it(9, "R0008", "地點", 1, "Tolbana Board", [["地點・種類", "其他"], ["地點・座標 x, z", "3304, 1645"]]),
]
FAKE_DIR = os.path.join(os.environ.get("TMPDIR", "/tmp"), "review_fake_site")
os.makedirs(FAKE_DIR, exist_ok=True)
# fake site data with HTML in names, and an attempt to reach the review page from inside the iframe
EVIL = """var leak;try{leak=String(parent.document.title);parent.__leak=1}catch(e){leak="blocked"}
try{parent.google.script.run.apiDecide(1,"R0001","核准","");leak+="+gsr"}catch(e){}
window.SAO={M:[{name:"Evil<img src=x onerror=\\"parent.__xss=1\\">"},{name:"Leak "+leak}],TOWNS:[],SPOTS:[],ITEMS:{}};"""
for f in ["data.js", "data23.js", "npcs.js", "zhnames.js", "equip.js", "props.js", "mainq.js", "recipes.js"]:
    open(os.path.join(FAKE_DIR, f), "w", encoding="utf-8").write(EVIL if f == "data.js" else "")
EVIL_ITEMS = [it(2, "R0101", "怪物", 1, "Evil", []), it(3, "R0102", "怪物", 1, "Leak", [])]
MOCK = """<script>
window.__calls=[];window.__items=%s;window.__ifr=[];
new MutationObserver(function(ms){ms.forEach(function(m){[].forEach.call(m.addedNodes,function(n){if(n.tagName==="IFRAME")__ifr.push({sb:n.getAttribute("sandbox"),src:n.srcdoc})})})}).observe(document.documentElement,{childList:true,subtree:true});
window.google={script:{get run(){var ok=function(){},no=function(){};var o={
 withSuccessHandler:function(f){ok=f;return o},withFailureHandler:function(f){no=f;return o},
 apiList:function(){__calls.push(["apiList"]);setTimeout(function(){ok({me:"reviewer@example.test",items:JSON.parse(JSON.stringify(__items))})},30)},
 apiShot:function(id){__calls.push(["apiShot",id]);setTimeout(function(){ok(id==="fR0003"?{src:%s,via:"原檔",why:"測試原因",ms:1234}:%s)},30)},
 apiDecide:function(row,id,d,note){__calls.push(["apiDecide",row,id,d,note]);var x=__items.find(function(i){return i.id===id});x.status=d;
   setTimeout(function(){ok({ok:true,note:"審核：reviewer"+(note?"｜"+note:""),msg:id+(d==="核准"?" 已核准，約 1 分鐘內自動上線":" 已退回")})},30)}};return o}}};
</script>"""
def page_html(items, pre=""):
    return ("<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>review</title></head><body>"
            + pre + MOCK % (json.dumps(items, ensure_ascii=False), json.dumps(img), json.dumps(img)) + html + "</body></html>")

def serve(root):
    def h(r):
        name = r.request.url.split("?", 1)[0].rsplit("/", 1)[1]
        path = os.path.join(root, name)
        r.fulfill(path=path) if os.path.isfile(path) else r.fulfill(status=404, body="not found")
    return h

def dup_text(pg, ms=15000):
    pg.wait_for_function("()=>{var d=document.getElementById('dup');return d&&!/載入中/.test(d.textContent)}", timeout=ms)
    return pg.inner_text("#dup")

fails = []
def check(c, m):
    print(("ok   " if c else "FAIL ") + m)
    if not c: fails.append(m)

with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h, tag in [(1280, 900, "desk"), (390, 844, "phone")]:
        pg = b.new_page(viewport={"width": w, "height": h})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("https://cheng-1001.github.io/**", serve(ROOT))
        pg.set_content(page_html(ITEMS)); pg.wait_for_timeout(400)
        order = pg.eval_on_selector_all(".qi .nm", "e=>e.map(x=>x.textContent)")
        if tag == "desk":
            check(order == ["Albal", "Wolf Fangs", "Bull", "AL BAL", "Hidden Well", "Urbus Shop", "Tolbana Board"], f"pending queue: monsters/items first, oldest first ({order})")
            check("待審核 7" in pg.inner_text("#fView") and "已處理 1" in pg.inner_text("#fView"), "view chips show pending/done counts")
            check("怪物 3" in pg.inner_text("#fType") and "地點 3" in pg.inner_text("#fType") and "配方 0" in pg.inner_text("#fType") and "技能 0" in pg.inner_text("#fType"), "type chips show counts, new types included")
            pg.wait_for_timeout(200)
            check(pg.locator("#shot img").count() == 1, "screenshot loads into the card")
            check("讀取方式：原檔（1.2 秒）" in pg.inner_text("#shotVia") and "測試原因" in pg.inner_text("#shotVia"), "a screenshot read from the original file says so, with the reason (" + pg.inner_text("#shotVia") + ")")
            check(pg.locator(".map i").count() == 1, "coordinates are marked on the floor map")
            pg.wait_for_timeout(300)
            shots = pg.evaluate("__calls.filter(c=>c[0]==='apiShot').map(c=>c[1])")
            first = pg.evaluate("__items.find(i=>i.name==='Albal').shots"); nxt = pg.evaluate("__items.find(i=>i.name==='Wolf Fangs').shots[0]")
            check(all(i in shots for i in first) and nxt in shots and len(shots) == len(set(shots)), f"screenshots: this report's others and the next report's first load in the background, once each ({shots})")
            # ---- 已有同名資料
            ifr = pg.evaluate("__ifr")
            check(len(ifr) == 1 and ifr[0]["sb"] == "allow-scripts", f"site data loads in one iframe sandboxed with allow-scripts only ({[i['sb'] for i in ifr]})")
            check("cheng-1001.github.io/ArgoStrategyGuide/data.js?_=" in (ifr[0]["src"] if ifr else ""), "the iframe loads the site's data files (cache-busted)")
            t = dup_text(pg)
            check("R0007 AL BAL" in t and "同名" in t, "same-name report in the sheet is listed, ignoring case and spaces (" + t.replace("\n", " / ")[:160] + ")")
            check("R0001" not in t, "a report of the same type but another name is not listed")
            check("Albal" in t and "網站目前的資料" in t and "讀不到" not in t, "the site's own Albal is listed as existing site data")
            check(pg.locator("#siteIdx").count() == 0, "the iframe is removed once the site data has been read")
            if OUT: pg.screenshot(path=os.path.join(OUT, "review_desk.png"))
            pg.click('#dup [data-jump="R0007"]'); pg.wait_for_timeout(150)
            check(pg.inner_text(".card h2") == "AL BAL", "clicking a same-name report opens that report")
            check("R0003 Albal" in dup_text(pg), "the other report links back")
            pg.click('#dup [data-jump="R0003"]'); pg.wait_for_timeout(150)
            check(pg.inner_text(".card h2") == "Albal", "and back again")
            pg.click('#fType .chip[data-v="地點"]'); pg.wait_for_timeout(100)
            check(pg.eval_on_selector_all(".qi .nm", "e=>e.map(x=>x.textContent)") == ["Hidden Well", "Urbus Shop", "Tolbana Board"], "type filter: places only")
            pg.click('.qi:has-text("Tolbana Board")'); pg.wait_for_timeout(150)
            t = dup_text(pg)
            check("30 格內" in t and "Equipment Merchant" in t and "約 0 格" in t, "a place report lists site NPCs within 30 blocks of its coordinates (" + t.replace("\n", " / ")[-200:] + ")")
            if OUT: pg.screenshot(path=os.path.join(OUT, "review_place.png"))
            pg.click('#fType .chip[data-v="all"]'); pg.select_option("#fFloor", "2"); pg.wait_for_timeout(100)
            check(pg.eval_on_selector_all(".qi .nm", "e=>e.map(x=>x.textContent)") == ["Wolf Fangs", "Bull", "Urbus Shop"], "floor filter: floor 2 only")
            pg.select_option("#fFloor", "all"); pg.wait_for_timeout(100)
            pg.fill("#note", "截圖清楚"); pg.click("#bOk"); pg.wait_for_timeout(300)
            calls = pg.evaluate("__calls.filter(c=>c[0]==='apiDecide')")
            check(calls == [["apiDecide", 4, "R0003", "核准", "截圖清楚"]], f"approve sends row, id, decision, note ({calls})")
            check(pg.inner_text(".card h2") == "Wolf Fangs", "after approving, the next card opens")
            check("待審核 6" in pg.inner_text("#fView") and "已處理 2" in pg.inner_text("#fView"), "counts update after approving")
            pg.on("dialog", lambda d: d.dismiss())
            pg.click("#bNo"); pg.wait_for_timeout(200)
            check(len(pg.evaluate("__calls.filter(c=>c[0]==='apiDecide')")) == 1, "reject without a reason asks first (cancel keeps it pending)")
            pg.keyboard.press("j"); pg.wait_for_timeout(100)
            check(pg.inner_text(".card h2") == "Bull", "J goes to the next report")
            pg.click('#fView .chip[data-v="done"]'); pg.wait_for_timeout(200)
            check(pg.locator(".result").count() == 1 and pg.locator("#bOk").count() == 0, "done view shows the result and no buttons")
            if OUT: pg.screenshot(path=os.path.join(OUT, "review_done.png"))
        else:
            dup_text(pg)
            check(not pg.evaluate("document.documentElement.scrollWidth>innerWidth"), "no horizontal scroll at 390px")
            pg.click('.qi:has-text("Tolbana Board")'); pg.wait_for_timeout(150); dup_text(pg)
            check(not pg.evaluate("document.documentElement.scrollWidth>innerWidth"), "no horizontal scroll at 390px with the nearby-places list")
            if OUT: pg.screenshot(path=os.path.join(OUT, "review_phone.png"), full_page=True)
        check(not errs, f"no page errors ({tag})" + ("" if not errs else ": " + errs[0]))
        pg.close()
    # site data with HTML in it: shown as text, never run; the iframe cannot reach the review page
    pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("https://fake-site.test/**", serve(FAKE_DIR))
    pg.set_content(page_html(EVIL_ITEMS, "<script>window.__SITE='https://fake-site.test/'</script>")); pg.wait_for_timeout(300)
    t = dup_text(pg)
    check("Evil<img" in t and pg.locator("#dup img").count() == 0, "HTML in site data is shown as text, not as markup")
    pg.wait_for_timeout(300)
    check(pg.evaluate("window.__xss") is None and pg.evaluate("window.__leak") is None, "nothing in the site data ran in the review page")
    pg.click('.qi:has-text("Leak")'); pg.wait_for_timeout(150)
    t = dup_text(pg)
    check("Leak blocked" in t and "gsr" not in t, "the sandboxed iframe can't read the review page or call google.script.run (" + t.replace("\n", " / ")[:160] + ")")
    check(pg.evaluate("__calls.filter(c=>c[0]==='apiDecide').length") == 0 and pg.title() == "review", "no decision was sent and the page was not changed")
    check(not errs, "no page errors (fake site)" + ("" if not errs else ": " + errs[0]))
    pg.close()
    # coordinates the spreadsheet turned into one number ("505,1408" -> 5051408): split by the floor's map frame
    OLD = [it(2, "R0201", "地點", 1, "Glued", [["地點・座標 x, z", "5051408"]]), it(3, "R0202", "地點", 1, "Two ways", [["地點・座標 x, z", "1234567"]]),
           it(4, "R0203", "怪物", 3, "Treant", [["怪物・座標 x, z", "374281"]]), it(5, "R0204", "怪物", 2, "Neg", [["怪物・座標 x, z", "-521196"]]),
           it(6, "R0205", "地點", 1, "Normal", [["地點・座標 x, z", "505, 1408"]]),
           # GPT review 2026-12-12: a thousands-separated display value must not be read as "the first two numbers"
           it(7, "R0206", "地點", 1, "Thou", [["地點・座標 x, z", "5,051,408"]]), it(8, "R0207", "地點", 1, "ThouTwo", [["地點・座標 x, z", "1,234,567"]]),
           it(9, "R0208", "地點", 1, "Flagged", [["地點・座標 x, z", "5051408", 1]]), it(10, "R0209", "地點", 1, "OneComma", [["地點・座標 x, z", "505,140"]]),
           it(11, "R0210", "地點", 1, "ThreeNums", [["地點・座標 x, z", "505, 64, 1408"]]), it(12, "R0211", "地點", 1, "Words", [["地點・座標 x, z", "X 505 Z 1408"]]),
           it(13, "R0212", "地點", 1, "NoSplit", [["地點・座標 x, z", "9,999,999"]])]
    pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("https://cheng-1001.github.io/**", serve(ROOT))
    pg.set_content(page_html(OLD)); pg.wait_for_timeout(300)
    def card(nm):
        pg.click('.qi:has-text("%s")' % nm); pg.wait_for_timeout(150)
        return (pg.inner_text(".cnote") if pg.locator(".cnote").count() else ""), pg.locator(".map i").count()
    t, n = card("Glued")
    left = pg.evaluate("parseFloat(document.querySelector('.map i').style.left)") if n else None
    check("5051408" in t and "X 505・Z 1408" in t and "推測" in t and n == 1 and abs(left - (505 - 70) / 4980 * 100) < 0.01,
          f"5051408 on floor 1 is read as X 505, Z 1408 (marked as a guess) and put on the map ({t} / left {left})")
    if OUT: pg.screenshot(path=os.path.join(OUT, "review_oldcoord.png"))
    t, n = card("Two ways")
    check("X 123・Z 4567" in t and "X 1234・Z 567" in t and n == 0, f"a number that splits two ways lists both and is not put on the map ({t})")
    t, n = card("Treant")
    check("X 374・Z 281" in t, f"floor 3 uses its own frame ({t})")
    t, n = card("Neg")
    check("X -521・Z 196" in t, f"a negative X is kept ({t})")
    t, n = card("Normal")
    check(t == "" and n == 1, "an ordinary 'X, Z' answer shows no note")
    def lab():
        return pg.inner_text(".map span") if pg.locator(".map span").count() else ""
    t, n = card("Thou")
    check("X 505・Z 1408" in t and "推測" in t and n == 1 and "X 505 · Z 1408" in lab(), f"5,051,408 is split like 5051408, not read as X 5, Z 51 ({t} / {lab()})")
    t, n = card("ThouTwo")
    check("X 123・Z 4567" in t and "X 1234・Z 567" in t and n == 0, f"1,234,567 lists both splits and is not put on the map ({t})")
    t, n = card("Flagged")
    check("X 505・Z 1408" in t and n == 1, f"a coordinate the server marks as a number is split ({t})")
    t, n = card("OneComma")
    check(t == "" and n == 1 and "X 505 · Z 140" in lab(), f"'505,140' typed as text stays X 505, Z 140 ({lab()})")
    t, n = card("ThreeNums")
    check(t == "" and n == 0, "three numbers (X, Y, Z) are not guessed and not put on the map")
    t, n = card("Words")
    check(t == "" and n == 1 and "X 505 · Z 1408" in lab(), f"'X 505 Z 1408' is read as X 505, Z 1408 ({lab()})")
    t, n = card("NoSplit")
    check("找不到合理的拆法" in t and n == 0, f"a number with no sensible split says so and is not put on the map ({t})")
    check(not errs, "no page errors (old coordinates)" + ("" if not errs else ": " + errs[0]))
    pg.close()
    # the site can't be read: only the sheet is compared, and the card says why
    pg = b.new_page(viewport={"width": 1280, "height": 900}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.route("https://cheng-1001.github.io/**", lambda r: r.abort() if "data" in r.request.url else serve(ROOT)(r))
    pg.set_content(page_html(ITEMS)); pg.wait_for_timeout(300)
    t = dup_text(pg)
    check("讀不到網站資料，只比對了試算表" in t and "data.js" in t and "R0007 AL BAL" in t, "an unreadable site is explained and the sheet is still compared (" + t.replace("\n", " / ")[:200] + ")")
    check(not errs, "no page errors (site unreachable)" + ("" if not errs else ": " + errs[0]))
    if OUT: pg.screenshot(path=os.path.join(OUT, "review_nosite.png"))
    pg.close()
    b.close()
print("\n" + ("ALL PASSED" if not fails else f"{len(fails)} FAILED"))
sys.exit(1 if fails else 0)
