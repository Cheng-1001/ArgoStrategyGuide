"""Smoke test for the built site (repo root index.html).

Usage (from the repo root):  python3 src/build.py && python3 tests/smoke.py
Needs Python Playwright with Chromium (`pip install playwright && playwright install chromium`
if the environment does not already have it).

Checks: every tab on floors 1-3 loads without page errors, no horizontal scroll at phone width,
a monster detail opens, the codex hint and player-report data show, the base-map toggle works,
and the report tab links to the Google Form with the floor filled in.
Exits with status 1 on any failure.
"""
import http.server, os, sys, threading
class QServer(http.server.ThreadingHTTPServer): request_queue_size = 128   # default backlog 5 refuses page bursts on Windows (W4-M06)
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8790


class H(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      ".html": "text/html; charset=utf-8", ".js": "application/javascript; charset=utf-8"}

    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def log_message(self, *a):
        pass


fails = []


def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


srv = QServer(("127.0.0.1", PORT), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{PORT}/index.html"
with sync_playwright() as p:
    b = p.chromium.launch()
    errs = []
    for w, h in [(1280, 900), (390, 844)]:
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.route("https://fonts.googleapis.com/**", lambda r: r.abort())
        pg.route("https://fonts.gstatic.com/**", lambda r: r.abort())
        pg.on("pageerror", lambda e: errs.append(str(e)))
        for f in (1, 2, 3):
            for v in ("map", "monsters", "items", "props", "recipes", "quests", "equip", "classes", "bosses", "report"):
                pg.goto(f"{base}#f{f}-{v}")
                pg.wait_for_timeout(250)
                if w < 500:
                    over = pg.evaluate("document.documentElement.scrollWidth>innerWidth")
                    if over:
                        check(False, f"no horizontal scroll at {w}px: f{f}-{v}")
        pg.close()
    check(not errs, "no page errors on any tab" + ("" if not errs else ": " + errs[0]))

    pg = b.new_page(viewport={"width": 390, "height": 844})
    pg.goto(base + "#f1-quests"); pg.wait_for_timeout(500)
    pg.evaluate("__updCheck()"); pg.wait_for_timeout(400)
    no_bar = pg.locator("#updBar").count() == 0
    pg.route("**/index.html?_=*", lambda r: r.fulfill(status=200, content_type="text/html",
             body=open(os.path.join(ROOT, "index.html"), encoding="utf-8").read().replace('name="sao-build" content="', 'name="sao-build" content="ff', 1)))
    pg.evaluate("__updCheck()"); pg.wait_for_timeout(400)
    bar = pg.locator("#updBar").count() == 1 and "網站有更新" in pg.inner_text("#updBar")
    over = pg.evaluate("document.documentElement.scrollWidth>innerWidth")
    pg.click("#updBar .ub-go"); pg.wait_for_timeout(1200)
    check(no_bar and bar and not over and pg.url.endswith("/index.html#f1-quests") and pg.evaluate("!!document.querySelector('meta[name=sao-build]')"),
          "update check: no bar when the live page is the same build; a newer build shows the bar, which reloads (and drops ?u=)")
    pg.close()

    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(base + "#f1-map"); pg.wait_for_timeout(500)
    check(pg.eval_on_selector_all("#fpCats .fchip", "e=>e.filter(b=>!b.dataset.k.includes(':')&&b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.k).join(',')") == "tp,land,area,mobs"
          and pg.locator(".bsp").count() == 0 and pg.locator(".town.dungeon").count() == 0, "default map filter: teleports, landmarks, monster areas, regular monsters")
    pg.click('#fpCats .fchip[data-k="npc"]'); pg.wait_for_timeout(200)
    on = pg.eval_on_selector_all("#fpFly .fchip", "e=>e.filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.dataset.k).join(',')")
    check(on == "npc:potion,npc:loot,npc:key,npc:acc", f"default NPC sub-categories: the 4 chosen ones ({on})")
    pg.evaluate("localStorage.setItem('sao-map-filter-v5','{}')")   # the rest of the tests start with everything on
    pg.reload(); pg.wait_for_timeout(300)
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(base + "#monsters"); pg.wait_for_timeout(400)
    pg.fill("#q", "Albal"); pg.wait_for_timeout(300)
    pg.click("#lMon .card >> nth=0"); pg.wait_for_timeout(300)
    t = pg.inner_text("#pBody")
    check("A lone wolf" in t, "Albal shows codex description (reports.js)")
    check("Wolf Valley" in t, "Albal shows codex location hint (hints.js)")
    check("35%" in t, "Albal drop rates come from the report")

    pg.goto(base + "#monsters"); pg.wait_for_timeout(300)
    pg.fill("#q", "Forest Spider"); pg.wait_for_timeout(300)
    pg.click("#lMon .card >> nth=0"); pg.wait_for_timeout(300)
    check("X 1239 · Z 1374" in pg.inner_text("#pBody"), "Forest Spider sits in Arakh'Nol (reference map)")

    pg.goto(base + "#monsters"); pg.wait_for_timeout(300)
    pg.fill("#q", "Nasgul"); pg.wait_for_timeout(300)
    check(pg.locator("#lMon .card").count() >= 1 and "Cursed Nazgul Protector" in pg.inner_text("#lMon"),
          "old monster name (Nasgul) still finds the renamed monster")
    pg.fill("#q", ""); pg.wait_for_timeout(200)

    pg.goto(base + "#quests"); pg.wait_for_timeout(400)
    check(pg.locator(".qcard").count() >= 30, "quests tab lists the floor 1 main questline")
    seal = pg.locator(".qcard", has_text="The Truth About the Seal").first
    check(seal.locator(".mqn").inner_text() == "24" and pg.locator(".qcard", has_text="The Southern Marshes").locator(".mqn").inner_text() == "14",
          "main quests show the in-game numbers (Truth About the Seal = 24, as in report R0001; Southern Marshes = 14)")
    c24 = seal.locator(".mqt b").inner_text()
    pg.click("[data-go='q|mq1_33']"); pg.wait_for_timeout(400)
    t34 = pg.inner_text("#pBody")
    check(c24 == "封印的真相" and pg.inner_text("#pBody h2") == "水晶之下" and "Beneath the Crystal" in pg.inner_text("#pBody .sub")
          and "門開了。梅菲斯特在托爾巴納的水晶下等候" in t34 and "遊戲：前往水晶下方（Go down beneath the crystal）" in t34 and "💡 水晶下面是浮空島" in t34,
          "main quests use the official Chinese title and quest-log text (English as subtitle; objectives with the English line; our tip below)")
    pg.locator("#pBody .stimg a").first.click(); pg.wait_for_timeout(300)
    iz = pg.evaluate("(()=>{const z=document.querySelector('.imgzoom');return {open:!!z,img:z&&z.querySelector('img').complete,pages:pg_count=0}})()".replace("pg_count=0","1"))
    check(iz["open"] and len(pg.context.pages) == 1, "quest step picture opens in a viewer on the page, not a new tab")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
    check(pg.locator(".imgzoom").count() == 0 and pg.is_visible("#panel"), "Esc closes the picture viewer and keeps the quest panel")
    pg.fill("#q", "梅菲斯特"); pg.wait_for_timeout(300)
    check(pg.locator("#lQ .qcard", has_text="梅菲斯特").count() >= 3, "searching a Chinese quest NPC name finds the main quests")
    pg.fill("#q", ""); pg.wait_for_timeout(200)
    pg.click("[data-go='q|mq1_15']"); pg.wait_for_timeout(400)
    check(pg.locator("#pBody .qmap svg polyline").count() == 1 and pg.locator("#pBody .mqs li").count() >= 5,
          "clicking a main quest opens the panel with its steps and a route mini map")
    check(pg.evaluate("(()=>{const b=document.getElementById('pBody');const m=b.querySelector('.qmap');return [...b.children].slice([...b.children].indexOf(m)+1).every(e=>e.matches('[data-route],.srcend'))&&b.lastElementChild.matches('.srcend')})()"),
          "quest panel: the route map is the last block before the source note (only the enlarge button between; source note at the very bottom)")
    pg.click("#pBody [data-route]"); pg.wait_for_timeout(600)
    vb0 = pg.get_attribute("#rwSvg", "viewBox")
    check(pg.is_visible("#rwin") and pg.locator("#rwSvg polyline").count() == 1, "enlarge opens the floating route window")
    pg.click("#rwIn"); pg.wait_for_timeout(200)
    check(pg.get_attribute("#rwSvg", "viewBox") != vb0, "the route window zooms")
    pg.click("#rwX"); pg.wait_for_timeout(200)
    check(not pg.is_visible("#rwin"), "the route window closes")
    pg.goto(base + "#quests"); pg.wait_for_timeout(300)
    pg.click('#fQKind .chip[data-v="side"]'); pg.wait_for_timeout(300)
    bone = pg.locator(".qside", has_text="白骨與塵土").first
    check(bone.count() == 1 and "Bone and Dust" in bone.inner_text() and "檔案管理員歐林" in bone.inner_text(),
          "side quests from the quest log show the official Chinese title and NPC (English title kept)")
    pg.locator(".qside", has_text="Daiki").first.click(); pg.wait_for_timeout(400)
    t = pg.inner_text("#pBody")
    check("收集 野豬皮 ×5" in t and "掉落" in t and pg.locator("#pBody .qmap svg").count() == 1,
          "side quest panel spells out what to collect, where it drops, and shows the route")

    pg.goto(base + "#equip"); pg.wait_for_timeout(500)
    total = pg.locator("#lEq .card").count()
    pg.click("#fEqPart .chip[data-v=weapon]"); pg.wait_for_timeout(200)
    pg.locator("#lEq .card").first.click(); pg.wait_for_timeout(300)
    check(total > 100 and "官方圖鑑 #" in pg.inner_text("#pBody"), "equipment tab lists official items and opens a detail")

    pg.goto(base + "#map"); pg.wait_for_timeout(400)
    pg.click("#aboutBtn"); pg.wait_for_timeout(150)
    check(pg.is_visible("#aboutMenu") and pg.inner_text("#aboutMenu").split() == ["介紹及資訊", "更新紀錄", "網頁導覽"], "關於本站 opens a menu: 介紹及資訊, 更新紀錄, 網頁導覽")
    pg.click("#logBtn"); pg.wait_for_timeout(300)
    check(pg.is_hidden("#aboutMenu") and pg.url.endswith("#changelog") and pg.is_visible("#clCard") and pg.locator('#aboutBtn[aria-current="page"]').count() == 1, "更新紀錄 in the menu opens the changelog page")
    cl = lambda: pg.evaluate("[document.querySelectorAll('#clCard .clsum li').length, document.querySelector('[data-clm=\"sum\"]').getAttribute('aria-pressed'), document.querySelector('#clWrap .rhead').getBoundingClientRect().top >= 0]")
    cl1 = cl(); pg.click('[data-clm="full"]'); pg.wait_for_timeout(200); cl2 = cl(); pg.click('[data-clm="sum"]'); pg.wait_for_timeout(200); cl3 = cl()
    check(cl1[0] > 10 and cl1[1] == "true" and cl1[2] and cl2[0] == 0 and cl2[1] == "false" and cl3 == cl1, f"更新紀錄: 摘要 = hand-written highlights per day, 詳細 shows every entry, heading on screen ({cl1} {cl2} {cl3})")
    pg.click("#aboutBtn"); pg.wait_for_timeout(150); pg.mouse.click(400, 600); pg.wait_for_timeout(150)
    check(pg.is_hidden("#aboutMenu"), "the menu closes when clicking elsewhere")
    check(pg.locator("#tour").count() == 0, "the tour does not start by itself in automated browsers")
    pg.click("#aboutBtn"); pg.wait_for_timeout(150); pg.click("#tourBtn"); pg.wait_for_timeout(400)
    steps = pg.evaluate("saoTour.steps"); seen = []
    for k in range(steps):
        seen.append(pg.inner_text("#tour .tour-card h3"))
        if k == 4: mapok = pg.url.endswith("#map")
        pg.click("#tour .tour-card button.pri"); pg.wait_for_timeout(350)
    # 2026-12-04: on a computer the tour has one more step, 修復分流地圖 (its header button), before 協作區
    check(steps == 10 and seen[4] == "篩選器" and seen[5] == "地圖" and seen[6] == "修復分流地圖" and seen[7] == "協作區" and "兩種底圖" not in seen and mapok and pg.locator("#tour").count() == 0
          and pg.evaluate("localStorage.getItem('sao-tour-v1')") == "done", "網頁導覽: 10 steps on a computer (修復分流地圖 before 協作區), the filter step switches to the map, finishing closes it and remembers")
    pg.evaluate("localStorage.removeItem('sao-tour-v1')")
    pg.click("#aboutBtn"); pg.wait_for_timeout(150); pg.click("#tourBtn"); pg.wait_for_timeout(400)
    pg.click("#tour .tour-card button.skip"); pg.wait_for_timeout(400)
    last = pg.inner_text("#tour .tour-card h3") if pg.locator("#tour").count() else ""
    pg.click("#tour .tour-card button.pri"); pg.wait_for_timeout(300)
    check(last == "導覽結束" and pg.locator("#tour").count() == 0 and pg.evaluate("localStorage.getItem('sao-tour-v1')") == "done", "網頁導覽: 略過 jumps to the last step, which then closes the tour")
    pg.goto(base + "#quests"); pg.wait_for_timeout(400); pg.click('#fQKind .chip[data-v="main"]'); pg.fill("#q", "hanaka merchant"); pg.wait_for_timeout(300)
    hit_q = pg.inner_text("#cQ").startswith("1 /")
    pg.locator("#lQ [data-go]", has_text="The Geldorak Mine").first.click(); pg.wait_for_timeout(400)
    marks = pg.eval_on_selector_all(".qmap g[data-xz] text", "e=>e.map(x=>x.textContent)")
    check(hit_q and "遊戲原文：(Bonus) Hand the rare material" in pg.inner_text("#pBody") and marks == ["1–4", "5", "6"],
          "main quest steps keep the in-game English text (searchable); close route points merge into one marker 1–4")
    pg.click("#pClose"); pg.fill("#q", ""); pg.evaluate("localStorage.removeItem('sao-map-filter-v5')"); pg.goto(base + "#map"); pg.reload(); pg.wait_for_timeout(800)
    n0 = pg.locator("#view-map .npc").count(); pg.fill("#q", "hanaka"); pg.wait_for_timeout(500)
    check(n0 == 0 and pg.locator("#view-map .npc.hit").count() == 1 and pg.locator("#zlist", has_text="商店-哈娜卡").count() == 1,
          "map search shows matching NPCs even when the NPC filter is off")
    pg.fill("#q", ""); pg.wait_for_timeout(300); pg.click("#fpAll"); pg.wait_for_timeout(300)
    pg.goto(base + "#recipes"); pg.wait_for_timeout(400)
    tot = pg.locator("#lRc .rcard").count()
    pg.click('#fRcCat .chip[data-v="key"]'); pg.wait_for_timeout(200)
    kn = pg.locator("#lRc .rcard").count()
    check(80 <= tot < 100 and kn == 3 and "森林鑰匙" in pg.inner_text("#lRc"), f"recipes tab: only recipes with materials (no Col-only shop rows, user 2026-11-08), key filter shows the dungeon keys ({tot}, {kn})")
    check(pg.locator('nav.tabs a[data-v="recipes"][aria-current="page"]').count() == 1 and pg.is_hidden("#codexTabs")
          and pg.eval_on_selector_all("nav.tabs a", "e=>e.map(a=>a.dataset.v).join(',')") == "map,codex,quests,recipes,dungeons,classes,bosses" and pg.locator("#collabBtn").count() == 1,
          "top tabs: recipes after quests, then dungeons, classes, world bosses; collaboration is a button by the changelog")
    pg.click('nav.tabs a[data-v="dungeons"]'); pg.wait_for_timeout(300)
    dn = pg.eval_on_selector_all("#lDg .card b", "e=>e.map(x=>x.textContent)")
    check(len(dn) == 5 and "Sanctuary of Souls" not in dn and "狗頭人之塔" in dn and "墮落者迷宮區" in dn, f"dungeons tab: the ended Halloween dungeon is hidden (owner 2026-12-03), floor-1 dungeons including the boss tower listed ({dn})")
    evh = pg.evaluate("window.__detail('d','souls')")
    check("靈魂聖所鑰匙" in evh and evh.count('class="btbl') == 2 and "一般抽取" not in evh,
          "event dungeon panel: key recipe, fragment zones and forge tables; no gacha rate table (gacha is only a source)")
    dg = pg.evaluate("(()=>({cols:getComputedStyle(document.getElementById('lDg')).gridTemplateColumns.split(' ').length,keys:document.querySelectorAll('#lDg .th.dgk').length,inline:document.body.classList.contains('cls-inline'),close:!!document.getElementById('pClose').offsetParent,kn:[...document.querySelectorAll('#lDg .dgkn')].map(e=>e.textContent)}))()")
    pg.click('#lDg [data-go="s|xal"]'); pg.wait_for_timeout(250)
    check(pg.locator("#pBody .phead .th.dgk").count() == 1, "the dungeon shown on the page uses its key as the header icon")
    check(dg["cols"] == 1 and dg["keys"] == 4 and dg["inline"] and not dg["close"] and "鑰匙：森林鑰匙" in dg["kn"],
          f"dungeons: one column, each floor dungeon shows its own key icon, the dungeon is shown on the page next to the list (no window frame) ({dg})")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(150)
    check(not pg.is_hidden("#panel"), "Esc does not close the dungeon shown on the page")
    pg.goto(base + "#equip"); pg.wait_for_timeout(400)
    pg.click("#fEqEff"); pg.wait_for_timeout(200)
    nopt = pg.locator("#effPop .effo").count()
    pg.locator("#effPop .effo", has_text="爆擊率").first.click(); pg.wait_for_timeout(300)
    stay = pg.is_visible("#effPop") and pg.locator("#effPop .effo.on").count() == 1   # the list stays open for more picks
    pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
    ef = pg.evaluate("(()=>({n:document.querySelectorAll('#lEq .card').length,st:[...document.querySelectorAll('#lEq .card .estat')].slice(0,30).every(e=>e.textContent.includes('爆擊率')),inHead:!!document.querySelector('#view-equip .rhead #fEqEff'),chip:[...document.querySelectorAll('#view-equip .actf .af')].some(b=>b.textContent.includes('爆擊率')),val:document.getElementById('fEqEff').value,opts0:document.querySelectorAll('#dlEqEff option').length}))()")
    check(stay and ef["n"] > 10 and ef["st"] and ef["inHead"] and ef["chip"] and nopt > 15 and ef["val"] in ("爆擊率", "技能爆擊率"), f"equipment effect filter next to the list title (click opens the list of {nopt} effects): only items with the effect, card shows the value, active-filter chip ({ef})")
    # several effects: 且 needs all, 或 any one; set bonuses count (森靈護符's 額外治療 +0.5 from the 森靈套裝 tier)
    pg.evaluate("__effPick(['額外治療','HP 恢復'],'and')"); pg.wait_for_timeout(300); n_and = pg.locator("#lEq .card").count()
    pg.evaluate("__effPick(['額外治療','HP 恢復'],'or')"); pg.wait_for_timeout(300); n_or = pg.locator("#lEq .card").count()
    sylve = pg.evaluate("[...document.querySelectorAll('#lEq .card')].some(c=>/森靈護符/.test(c.textContent)&&/套裝/.test(c.textContent))")
    afs = pg.eval_on_selector_all("#view-equip .actf .af", "x=>x.map(y=>y.textContent)")
    grp = pg.eval_on_selector_all("#view-equip .actf .afgl", "x=>x.map(y=>y.textContent)")
    pg.evaluate("__effPick([['額外治療','and'],['HP 恢復','or'],['防禦','or']])"); pg.wait_for_timeout(300); n_mix = pg.locator("#lEq .card").count()
    grp2 = pg.eval_on_selector_all("#view-equip .actf .afgl", "x=>x.map(y=>y.textContent)")
    check(0 < n_and < n_or and 0 < n_mix <= pg.evaluate("1e9") and sylve and len(afs) == 2 and len(grp) == 1 and len(grp2) == 2,  f"effect filter: 且 / 或 over several effects (also both at once, shown as two groups), set bonuses included ({n_and} < {n_or}, mix {n_mix}, sylve {sylve}, {grp2})")
    pg.evaluate("__effPick([],'and')"); pg.fill("#q", "孱弱之狼"); pg.wait_for_timeout(300)
    wn = pg.inner_text("#lEq")
    check("阿爾巴爾項鍊" in wn and "狼戒指" in wn and "群狼手套" in wn, "searching a set name lists its members (Albal's Necklace via the Weakling Wolf Set)")
    pg.fill("#q", ""); pg.wait_for_timeout(200)
    pg.goto(base + "#props"); pg.wait_for_timeout(400); pg.fill("#q", "Bourse de 500Cols"); pg.wait_for_timeout(300)
    pg.locator("#view-props .card").first.click(); pg.wait_for_timeout(300)
    gt = pg.inner_text("#pBody")
    check("可以從商城的「Aincrad 轉蛋」抽到" in gt and "%" not in gt.split("轉蛋")[-1].split("轉蛋內容")[0], "gacha shows as an obtain source on the item, without rates (Pouch of 500 Cols)")
    pg.fill("#q", ""); pg.wait_for_timeout(200)
    pg.click("#legalBtn"); pg.wait_for_timeout(350)
    t = pg.inner_text("#legal")
    check("about" in pg.url and pg.is_visible("#view-about") and "非官方" in t and "Triggers SAO" in t and "GitHub Issues" in t and "中文玩家社群協力製作" in t,
          "floor-bar copyright link opens the notice on the about page")
    box_a = pg.locator("#aboutBtn").bounding_box(); box_q = pg.locator(".gsearch").bounding_box()
    t = pg.inner_text("#aWrap")
    check(pg.locator('#aboutBtn[aria-current="page"]').count() == 1 and box_a["x"] + box_a["width"] <= box_q["x"] and abs(box_a["y"] - box_q["y"]) < 20
          and "資料來源" in t and "SAO MC Interactive Map" in t and "Minecraft Wiki" in t
          and pg.locator('#aWrap a[href="https://discord.gg/HdHba5awgn"]').count() == 1 and pg.locator('#aWrap a[href="https://saominecraft.com/"]').count() == 1,
          "about button sits left of the search box; about page lists official links, data sources and the notice")
    pg.goto(base + "#recipes"); pg.wait_for_timeout(400)
    pg.click('#fRcCat .chip[data-v="potion"]'); pg.wait_for_timeout(200)
    pg.locator("#lRc .rcard", has_text="Quality Health Potion I").first.click(); pg.wait_for_timeout(300)
    t = pg.inner_text("#pBody")
    check(pg.locator("#lRc .rcard.sel").count() == 1 and "煉金術士" in t and "Sylve Sprout" in t and "× 8" in t,
          "clicking one potion recipe selects only that card and opens its recipe panel")
    check(pg.locator('#lRc .rcard', has_text="Quality Health Potion I").first.locator('img[src="icons/recipes/quality_health_potion_i.png"]').count() == 1,
          "Quality Health Potion I uses the game icon from recicons.js (game icons win over the official catalogue)")
    # W3 (owner 2026-12-09): a link in the side panel opens the other entry in the centre pop-up; the panel stays
    pg.locator("#pBody .lrow", has_text="Allium").first.click(); pg.wait_for_timeout(300)
    GVB = "#gvLayer .gvback:last-child .gvbody"
    check(pg.locator("#gvLayer .gvbox").count() == 1 and "Quality Health Potion I" in pg.inner_text("#pBody")
          and pg.locator(GVB + " .qmap svg").count() == 1 and pg.locator(GVB + " .rnum").count() >= 1 and pg.locator(GVB + " [data-imap]").count() == 1,
          "material (Allium) opens in a pop-up over the recipe panel and shows a numbered map of where to get it")
    icons = pg.eval_on_selector_all(GVB + " .recipes .lrow .eslot.empty", "e=>e.map(x=>x.textContent.trim())")
    check(icons and "💍" not in icons, f"potion recipes under 可以拿去製作 use the potion icon ({set(icons)})")
    pg.click(GVB + " [data-imap]"); pg.wait_for_timeout(400)
    check(pg.is_visible("#rwin") and pg.locator("#rwSvg polyline").count() == 0 and pg.locator("#gvLayer .gvbox").count() == 0,
          "enlarged item map opens without a route line (the pop-up closes)")
    pg.click("#rwX") if pg.locator("#rwX").count() else None; pg.wait_for_timeout(150)
    pg.click("#pClose"); pg.wait_for_timeout(150)
    pg.goto(base + "#items"); pg.wait_for_timeout(300); pg.fill("#q", "Magic Mycelium"); pg.wait_for_timeout(300)
    pg.locator("#lItem .card").first.click(); pg.wait_for_timeout(300)
    labels = pg.eval_on_selector_all("#pBody .qmap svg g:not(.refm) text", "e=>e.map(x=>x.textContent)")
    check(labels and set(labels) == {"1"}, f"one source with several spawn points (Guardian Colossal) is numbered 1 at every point ({labels})")
    pg.fill("#q", ""); pg.click("#pClose"); pg.wait_for_timeout(150)
    pg.goto(base + "#monsters"); pg.wait_for_timeout(400)
    pg.fill("#q", "Albal"); pg.wait_for_timeout(250)
    pg.locator("#lMon .card", has_text="Albal").first.click(); pg.wait_for_timeout(300)
    pg.locator("#pBody [data-rep]").first.click(); pg.wait_for_timeout(500)
    check(pg.is_visible("#rwin") and "#monsters" in pg.url and pg.locator("#rwSvg g:not(.refm)").count() == 3 and pg.locator("#rwSvg polyline").count() == 0,
          "codex: a spawn coordinate opens the floating map window (all 3 Albal spawns), the codex stays")
    pg.click("#rwX"); pg.wait_for_timeout(150)
    pg.locator("#pBody [data-rep]").nth(1).click(); pg.wait_for_timeout(500)
    sel = pg.eval_on_selector_all("#rwSvg g.rwsel text", "e=>e.map(x=>x.textContent)")
    check(sel == ["2"] and "第 2 點（共 3 點）" in pg.inner_text("#rwTitle")
          and pg.locator("#pBody .rnum").count() == 3, "the clicked spawn is highlighted and named in the title; the panel numbers match the map")
    pg.click("#rwX"); pg.click("#pClose"); pg.fill("#q", ""); pg.wait_for_timeout(150)
    pg.goto(base + "#quests"); pg.wait_for_timeout(400)
    pg.click('#fQKind .chip[data-v="main"]'); pg.wait_for_timeout(200)
    pg.locator("#view-quests .card", has_text="Show Me").first.click(); pg.wait_for_timeout(300)
    pg.locator("#pBody .mqs [data-rep]").nth(2).click(); pg.wait_for_timeout(600)
    vb = pg.evaluate("document.getElementById('rwSvg').getAttribute('viewBox').split(' ').map(Number)")
    check(pg.is_visible("#rwin") and "#quests" in pg.url and pg.locator("#rwSvg polyline").count() == 1 and vb[2] < 200,
          f"quest step coordinate opens the route window zoomed to that step ({[round(v) for v in vb]})")
    pg.click("#rwX"); pg.click("#pClose"); pg.wait_for_timeout(150)
    check("100 xp" in pg.locator("#view-quests .card", has_text="Show Me").first.inner_text(), "main quest reward in the same format as side quests")
    pg.click('#fQKind .chip[data-v="side"]'); pg.fill("#q", "Pinceau Magique"); pg.wait_for_timeout(300)
    check(pg.locator("#view-quests .card").count() == 1 and "Nacht" in pg.inner_text("#view-quests"), "quest search finds an item reward")
    pg.locator("#view-quests .card", has_text="Nacht").first.click(); pg.wait_for_timeout(300)
    check(pg.locator('#pBody .rwi [data-go="p|2165"]').count() == 1, "a reward item that is in the codex links to it (Pinceau Magique)")
    pg.click("#pClose"); pg.wait_for_timeout(150)
    pg.fill("#q", "Skeleton Warrior"); pg.wait_for_timeout(300)
    check("Bone and Dust" in pg.inner_text("#view-quests"), "quest search finds kill targets in the steps")
    pg.fill("#q", ""); pg.click('#fQKind .chip[data-v="main"]'); pg.wait_for_timeout(200)
    pg.goto(base + "#recipes"); pg.wait_for_timeout(400)
    pg.locator("#lRc .rcard", has_text="Quality Health Potion II").first.click(); pg.wait_for_timeout(300)
    pg.locator("#pBody [data-go^='n|']").first.click(); pg.wait_for_timeout(300)
    pg.locator("#gvLayer .gvback:last-child .gvbody [data-rep]").first.click(); pg.wait_for_timeout(500)
    check(pg.is_visible("#rwin") and "#recipes" in pg.url and pg.locator("#rwSvg g:not(.refm)").count() == 1 and any(k in pg.inner_text("#rwTitle") for k in ("Alchemist", "煉金")),
          "recipe -> Alchemist (pop-up, W3) -> 在地圖上查看 opens the floating map window with one point, the recipes tab stays")
    pg.click("#rwX"); pg.click("#pClose"); pg.wait_for_timeout(150)
    pg.goto(base + "#classes"); pg.wait_for_timeout(400)
    check(pg.locator("#lCls .card").count() == 6 and pg.is_hidden("#codexTabs"), "classes tab lists the 6 classes")
    pg.locator("#lCls .card", has_text="Guerrier").click(); pg.wait_for_timeout(300)
    t = pg.evaluate("document.getElementById('pBody').textContent")
    check("Combinaison Brutale" in t and "Paladin" in t and "起始屬性" in t and "Physical Might" in t and "佔位圖" not in t,
          "Guerrier panel: skills, specialisations, base stats and talents")
    fold = pg.evaluate("(()=>{const L=document.querySelector('#pBody .cls2>div:first-child');return {n:L.querySelectorAll('details.clsfold').length,open:L.querySelectorAll('details.clsfold[open]').length,t:[...L.querySelectorAll('details.clsfold>summary')].map(s=>s.textContent)}})()")
    check(fold["n"] == 3 and fold["open"] == 0 and "天賦樹" in fold["t"][2], f"ability stars, base stats and talent tree sit together in the left column, folded ({fold})")
    check(pg.locator("#pBody img").count() == 0, "no class or skill pictures")
    pg.evaluate("document.querySelector('#lCls [data-go=\"c|archer\"]').click()"); pg.wait_for_timeout(300)
    t = pg.inner_text("#pBody")
    check("技能（遊戲畫面）" in t and "迴避射擊" in t and "終極技能" in t and "等級上限 18" in t and "Embuscade" in t and "技能畫面裡都沒有出現" in t
          and "遊戲技能 20" in pg.inner_text("#lCls"), "Archer panel: in-game skills with slots and level caps; wiki list marked as not in the game")
    rows = pg.evaluate("[...document.querySelectorAll('#pBody .gsklist>li>.lrow b')].map(x=>x.textContent)"); pb = pg.inner_text("#pBody")
    check(pg.locator("#pBody img.gskic").count() == 20 and pg.locator("#pBody details.gskup").count() == 6 and pg.locator("#pBody details.gskup[open]").count() == 0
          and rows[:2] == ["迴避射擊", "疾風戰刃"] and rows[-2:] == ["箭矢齊射", "爆裂連擊"] and "目前沒有裝備" in pb and "升級 2 個：集中箭雨、天空彈幕" in pb and "Tir Évasif" in pb,
          f"Archer skills: one row per base skill (equipped ones in slot order, then 箭矢齊射, then the weapon skill), upgrades folded, every skill has an icon ({rows})")
    pg.evaluate("document.querySelector('#lCls [data-go=\"c|guerrier\"]').click()"); pg.wait_for_timeout(300)
    top = pg.evaluate("(()=>{const b=document.getElementById('pBody'),c=b.querySelector('.cls2');return {first:[...b.children].indexOf(c),lore:!!c.querySelector('.lore'),facts:!!c.querySelector('.facts'),btn:!!c.querySelector('.clsbtns'),title:b.querySelector('h2').textContent,clx:[...document.querySelectorAll('#lCls .clx')].filter(e=>e.offsetParent).length}})()")
    check(top["first"] == 1 and top["lore"] and top["facts"] and top["btn"] and top["title"] == "戰士" and top["clx"] == 12,
          f"class panel: intro, difficulty/weapons/specs and buttons sit in the left column (no empty top-right); official Chinese title; list cards keep weapons and specs ({top})")
    cols = pg.evaluate("getComputedStyle(document.getElementById('lCls')).gridTemplateColumns.split(' ').length")
    pw = pg.locator("#panel").bounding_box()["width"]
    two = pg.evaluate("getComputedStyle(document.querySelector('#pBody .cls2')).gridTemplateColumns.split(' ').length")
    lr = pg.evaluate("document.getElementById('lCls').getBoundingClientRect().right"); px = pg.locator("#panel").bounding_box()["x"]
    check(cols == 1 and px >= lr and pw > 900 and two == 2, f"classes: one compact column, the panel fills the space right of it ({px:.0f}>={lr:.0f}, {pw:.0f}px), two inner columns at 1280 ({two})")
    pg.set_viewport_size({"width": 2000, "height": 1000}); pg.wait_for_timeout(300)
    two2 = pg.evaluate("getComputedStyle(document.querySelector('#pBody .cls2')).gridTemplateColumns.split(' ').length"); pw2 = pg.locator("#panel").bounding_box()["width"]
    check(two2 == 2 and pw2 > 1200, f"classes at 2000px: wide panel ({pw2:.0f}px) split in two ({two2})")
    pg.set_viewport_size({"width": 1280, "height": 900}); pg.wait_for_timeout(300)
    pg.click("#pBody [data-eqcls]"); pg.wait_for_timeout(300)
    n = pg.locator("#cwBody .card").count()
    check(pg.is_visible("#cwin") and n > 50 and "#equip" not in pg.url, f"equipment window opens over the classes tab ({n} items)")
    pg.locator("#cwBody .card").first.click(); pg.wait_for_timeout(300)
    check("官方圖鑑 #" in pg.inner_text("#cwBody") and "戰士" in pg.inner_text("#pCrumb"), "item detail opens inside the window; the class panel stays")
    pg.click("#cwBack"); pg.wait_for_timeout(200)
    check(pg.locator("#cwBody .card").count() == n, "back to the equipment list")
    pg.click("#cwX"); pg.wait_for_timeout(150)
    check(not pg.locator("#pClose").is_visible() and pg.evaluate("document.body.classList.contains('cls-inline')"), "the class is shown on the page (no ✕ / window frame)")
    pg.locator("#lCls .card", has_text="Martial Artist").click(); pg.wait_for_timeout(300)
    check("可能還沒開放" in pg.inner_text("#pBody") and "佔位圖" in pg.inner_text("#pBody"), "Martial Artist flagged as possibly unreleased, skills unconfirmed")
    pg.goto(base + "#monsters"); pg.wait_for_timeout(400)
    vt = pg.evaluate("""(()=>{const F=document.querySelector('#view-monsters .filters');const n=F.firstElementChild;
      return {cls:n.className,cur:n.querySelector('a[aria-current=page]')?.dataset.v,links:n.querySelectorAll('a').length,}})()""")
    check(vt["cls"] == "vtabs" and vt["cur"] == "monsters" and vt["links"] == 5 and pg.is_hidden("#codexTabs"),
          f"desktop: codex sub-tabs sit at the top of the left filter column ({vt})")
    pg.click('#view-monsters .vtabs a[data-v="equip"]'); pg.wait_for_timeout(300)
    check(pg.evaluate("location.hash").endswith("equip") and pg.locator('#view-equip .vtabs a[aria-current="page"][data-v="equip"]').count() == 1,
          "left-column codex tab switches to the equipment list")
    pg.click('#fEqPart .chip[data-v="acc"]'); pg.wait_for_timeout(200)
    af = pg.locator("#view-equip .actf .af")
    check(af.count() == 1 and "飾品" in af.first.inner_text(), "active filter row lists the chosen part")
    af.first.click(); pg.wait_for_timeout(200)
    check(pg.locator("#view-equip .actf .af").count() == 0 and pg.locator('#fEqPart .chip[data-v="all"][aria-pressed="true"]').count() == 1,
          "removing an active filter resets it in the left column")
    check(pg.locator("#view-equip .topf #fEqPart").count() == 1 and pg.locator("#view-equip .filters #fEqPart").count() == 0,
          "desktop: equipment part / rarity chips sit above the list, not in the left column")
    pg.click('#fEqPart .chip[data-v="off"]'); pg.wait_for_timeout(200)
    subs = pg.evaluate("[...document.querySelectorAll('#fEqSub .chip')].map(c=>c.dataset.v)")
    check(subs == ["all", "shield", "catalyst", "quiver"] and "副手" in pg.inner_text("#view-equip .actf"), f"副手 = shields + catalysts + quivers (game-only), with a sub-part row ({subs})")
    pg.click('#fEqPart .chip[data-v="armor"]'); pg.wait_for_timeout(200)
    tot = pg.locator("#lEq .card").count()
    parts = pg.evaluate("[...document.querySelectorAll('#fEqSub .chip .cn')].map(c=>+c.textContent)")
    check(len(parts) == 4 and sum(parts) == tot, f"every armour piece has a slot: head/chest/legs/feet {parts} add up to {tot}")
    pg.goto(base + "#props"); pg.wait_for_timeout(400)
    pg.click('#fPrGroup .chip[data-v="活動"]'); pg.wait_for_timeout(200)
    ev = pg.evaluate("[...document.querySelectorAll('#fPrSub .chip')].map(c=>c.textContent.replace(/\\s*\\d+$/,''))")
    check(set(ev) >= {"全部", "萬聖節", "聖誕節（2025）", "情人節", "農曆新年"}, f"event items split by event ({ev})")
    # four-tab codex: 怪物／裝備／道具／素材 (an item lives in exactly one tab; links open the right panel)
    pg.goto(base + "#items"); pg.wait_for_timeout(400)
    tabs = pg.evaluate("[...document.querySelectorAll('#view-items .vtabs a')].map(a=>a.textContent.replace(/\\s*\\d+$/,'').trim())")
    names = pg.evaluate("[...document.querySelectorAll('#lItem .card')].map((c=>{const b=c.querySelector('.cname b').textContent,sp=(c.querySelector('.cname span')||{}).textContent||'';return /[\\u4e00-\\u9fff]/.test(b)?sp.split('・')[0]:b}))")
    check(tabs == ["怪物", "裝備", "道具", "素材", "NPC"] and "Allium Flower" in names and "Sylvan Bow" not in names and "Boar Meat" not in names,
          f"codex tabs 怪物／裝備／道具／素材; 素材 holds materials, not equipment or food ({tabs})")
    # 素材 has a 怪物掉落物 group (user 2026-11-07)
    pg.click("#fItemGroup .chip[data-v='怪物掉落物']"); pg.wait_for_timeout(200)
    check(pg.locator("#lItem .card").count() > 20 and "Wolf Fangs" in pg.inner_text("#lItem") or "狼牙" in pg.inner_text("#lItem"), "素材: the 怪物掉落物 group lists monster drops")
    pg.click("#fItemGroup .chip[data-v='all']"); pg.wait_for_timeout(100)
    # 圖鑑・NPC: grouped by area, area filter, loot buyers list what they buy back (user 2026-11-07)
    pg.goto(base + "#npcs"); pg.wait_for_timeout(500)
    hs = pg.eval_on_selector_all("#lNpc .npcgh", "h=>h.map(x=>x.textContent)")
    opts = pg.eval_on_selector_all("#fNpcArea option", "o=>o.map(x=>x.value)")
    check(len(hs) >= 5 and pg.locator("#lNpc .card").count() > 50 and len(opts) >= 6, f"NPC tab: cards grouped by area with an area filter ({hs[:3]}, {len(opts)} options)")
    pg.select_option("#fNpcArea", opts[1]); pg.wait_for_timeout(200)
    check(pg.locator("#lNpc .npcgh").count() == 1, "picking an area leaves only that area")
    pg.select_option("#fNpcArea", "all"); pg.wait_for_timeout(100)
    pg.locator("#lNpc .card", has_text="Hanaka - Loot Buyer").first.click(); pg.wait_for_timeout(300)
    bt = pg.inner_text("#pBody")
    check("回收物品" in bt and "收購價 15 珂爾" in bt and "先祖之根" in bt, "a loot buyer's panel lists what it buys back with the price")
    pg.click("#pClose"); pg.wait_for_timeout(100)
    # game-only equipment (not in the official catalogue): the Elite Treant set comes from the owner's tooltips + recipe windows (user 2026-11-06)
    pg.goto(base + "#equip"); pg.wait_for_timeout(400); pg.click('#fEqPart .chip[data-v="all"]'); pg.wait_for_timeout(200)
    pg.fill("#q", "Elite"); pg.wait_for_timeout(400)
    el = pg.evaluate("[...document.querySelectorAll('#lEq .card')].map((c=>{const b=c.querySelector('.cname b').textContent,sp=(c.querySelector('.cname span')||{}).textContent||'';return /[\\u4e00-\\u9fff]/.test(b)?sp.split('・')[0]:b})).filter(t=>/^Elite /.test(t)).sort()")
    check(el == ["Elite Amulet", "Elite Bracelet", "Elite Carapace", "Elite Gloves"], f"equipment tab lists the 4 Elite Treant accessories ({el})")
    pg.evaluate("[...document.querySelectorAll('#lEq .card')].find(c=>(c=>{const b=c.querySelector('.cname b').textContent,sp=(c.querySelector('.cname span')||{}).textContent||'';return /[\\u4e00-\\u9fff]/.test(b)?sp.split('・')[0]:b})(c)==='Elite Gloves').click()"); pg.wait_for_timeout(300)
    pb = pg.inner_text("#pBody")
    check("+1%" in pb and "0.25" in pb and "Elite Treant Accessories" in pb and "查看配方" in pb and pg.locator("#pBody .phead .eslot img[src*='elite_gloves']").count() == 1,
          f"Elite Gloves panel: game stats, recipe with 查看配方, icon cut from the auction screenshot ({['+1%' in pb, '0.25' in pb, 'Elite Treant Accessories' in pb, '查看配方' in pb, pg.locator('#pBody .phead img').count()]})")
    pg.fill("#q", "Rhitta"); pg.wait_for_timeout(400)
    pg.evaluate("[...document.querySelectorAll('#lEq .card')].find(c=>(c=>{const b=c.querySelector('.cname b').textContent,sp=(c.querySelector('.cname span')||{}).textContent||'';return /[\\u4e00-\\u9fff]/.test(b)?sp.split('・')[0]:b})(c)==='Rhitta').click()"); pg.wait_for_timeout(300)
    pb = pg.inner_text("#pBody")
    check("戰士" in pb and "冷卻" in pb and "22" in pb, "game-only weapons keep their class restriction (Rhitta = 戰士) and translated stats")
    pg.fill("#q", ""); pg.wait_for_timeout(200); pg.click("#pClose"); pg.wait_for_timeout(150)
    pg.goto(base + "#props"); pg.wait_for_timeout(300)
    check(pg.locator('#fPrGroup .chip[data-v="材料"]').count() == 0 and pg.locator('#fPrGroup .chip[data-v="採集"]').count() == 0, "道具 no longer lists materials / gathered things")
    pg.goto(base + "#monsters"); pg.wait_for_timeout(400)
    pg.evaluate("[...document.querySelectorAll('#lMon .card')].find(c=>c.querySelector('b').textContent==='菁英樹人').click()"); pg.wait_for_timeout(300)
    pg.evaluate("[...document.querySelectorAll('#pBody [data-go=\"i|Sylvan Bow\"]')][0].click()"); pg.wait_for_timeout(300)
    GVB = "#gvLayer .gvback:last-child .gvbody"   # W3: the dropped weapon opens in the pop-up; the monster panel stays
    pb = pg.inner_text(GVB)
    check(pg.inner_text(GVB + " h2") == "森林之弓" and "Sylvan Bow・Arc Sylvestre" in pg.inner_text(GVB + " .phead .sub") and "取得方式" in pb and "菁英樹人" in pb, "a dropped weapon opens its equipment panel (official Chinese name, English and French below) with drop rate and map")
    check("遊戲寫的取得方式" in pb and "怪物掉落：菁英樹人（0.5%）" in pb, "equipment panel shows the in-game Obtainable lines with a Chinese gloss")
    pg.evaluate("document.querySelectorAll('.gvx').forEach(x=>x.click())"); pg.wait_for_timeout(150)
    pg.fill("#q", "Narax's Ring"); pg.wait_for_timeout(400)
    check(pg.locator("#lMon .card, #lEq .card, #lIt .card").count() >= 1 or "Ring of Narax" in pg.inner_text("body"), "old wiki item names still find the renamed item")
    pg.fill("#q", ""); pg.wait_for_timeout(200)
    pg.click("#pClose"); pg.wait_for_timeout(150)
    pg.goto(base + "#monsters"); pg.wait_for_timeout(400)
    pg.select_option("#fMonZone", "@dg"); pg.wait_for_timeout(200)
    dz = pg.evaluate("[...document.querySelectorAll('#lMon .card')].length")
    check(0 < dz < 67 and pg.locator('#fMonZone optgroup[label="地下城"] option').count() >= 4, f"monster area filter groups dungeons ({dz} monsters in dungeons)")
    pg.select_option("#fMonZone", "all"); pg.wait_for_timeout(200)
    c0 = pg.evaluate("getComputedStyle(document.getElementById('lMon')).gridTemplateColumns.split(' ').length")
    pg.locator("#lMon .card").first.click(); pg.wait_for_timeout(300)
    c1 = pg.evaluate("getComputedStyle(document.getElementById('lMon')).gridTemplateColumns.split(' ').length")
    pg.click("#pClose"); pg.wait_for_timeout(300)
    c2 = pg.evaluate("getComputedStyle(document.getElementById('lMon')).gridTemplateColumns.split(' ').length")
    check(c0 == c1 == c2, f"monster grid keeps its column count when the side panel opens and closes ({c0}/{c1}/{c2})")

    pg.goto(base + "#f1-map"); pg.wait_for_timeout(500)
    zl = pg.inner_text("#zlist")
    check("傳送點－城鎮 7" in zl and "傳送點－地標 7" in zl and pg.locator(".town.tp").count() == 14 and pg.locator(".town.land").count() == 4,
          "14 teleports (7 towns, 7 landmarks; 2026-12-03 伊卡群島 added) share one marker style; landmarks (Vallhat, hidden well, Lac des Nénuphars, Valley of Petals) another")
    check(pg.locator(".areas path").count() >= 13 and pg.get_attribute(".areas path", "vector-effect") == "non-scaling-stroke",
          "monster areas are outlined with a zoom-independent line width")
    n = pg.locator(".zone.npc").count()
    pg.click('#fpCats .fchip[data-k="npc"]'); pg.wait_for_timeout(300)
    check(n >= 70 and pg.locator(".zone.npc").count() == 0 and "🧑 NPC" not in pg.inner_text("#zlist"),
          "NPCs on the map; the filter hides them on the map and in the list")
    pg.click('#fpCats .fchip[data-k="npc"]'); pg.wait_for_timeout(200)
    pg.click('#fpNpc .fchip[data-k="npc:loot"]'); pg.wait_for_timeout(300)
    check(pg.locator(".zone.npc").count() == n - 14, "NPC function filter: 收購商 hides the 14 loot buyers (2026-12-23 two weapon buyers that do not exist in the game hidden; 2026-11-08 two reference-map duplicates dropped) only")
    pg.click("#fpAll"); pg.wait_for_timeout(200)
    pg.click('#fpCats .fchip[data-k="area"]'); pg.click('#fpCats .fchip[data-k="mobs"]'); pg.wait_for_timeout(300)
    check(pg.locator('.zone[data-s="slimes"]').count() == 0 and pg.locator('.town.tp[data-s="wolf"]').count() == 1,
          "hiding monster areas keeps an area that is also a teleport (Wolf Valley)")
    check(pg.locator(".areas path").count() == 0, "hiding monster areas hides their outlines")
    pg.click("#fpAll"); pg.wait_for_timeout(200)
    for k in ("land", "area", "mobs", "gather", "dungeon", "wboss", "boss", "mini", "npc"):
        pg.click(f'#fpCats .fchip[data-k="{k}"]'); pg.wait_for_timeout(80)
    pg.wait_for_timeout(300)
    check(pg.locator('.zone[data-s="wolf"] .thumbs').count() == 0 and pg.locator('.town.tp[data-s="wolf"]').count() == 1
          and pg.locator('#zlist .zrow[data-s="wolf"] .thumbs').count() == 0,
          "teleports only: Wolf Valley shows without monsters on the map and in the list")
    pg.click("#fpAll"); pg.wait_for_timeout(200)
    if pg.is_visible("#pClose"):
        pg.click("#pClose"); pg.wait_for_timeout(200)
    pg.locator("#zlist .npcrow", has_text="Bandit Accessories").locator(".zn").click(); pg.wait_for_timeout(400)
    t = pg.inner_text("#pBody")
    check("可以製作\n5" in t and "Bandit Coin" in t and "Stolen Cloak" in t and "小錢袋 ×24" in t, "Bandit Accessories lists its 5 recipes (4 from screenshots, 1 from the reference map)")
    pg.click("#pClose"); pg.wait_for_timeout(200)
    pg.locator("#zlist .npcrow", has_text="Shark Accessories").locator(".zn").click(); pg.wait_for_timeout(400)
    t = pg.inner_text("#pBody")
    check("Shark Fang" in t and "狼牙 ×8" in t and "33 珂爾" in t, "Shark Accessories lists its recipes with cost")
    off = pg.evaluate("""(()=>{const b=document.querySelector('.town.gather[data-s="farm"] .pin').getBoundingClientRect();
      const w=document.getElementById('world').getBoundingClientRect();const k=w.width/1000;
      const x=w.left+(2351-70)/4980*1000*k, y=w.top+(3662-70)/4980*1000*k;return Math.hypot(b.left+b.width/2-x,b.top+b.height/2-y)})()""")
    check(off < 2, f"gathering-spot pin is centred on its coordinate (off by {off:.1f}px)")
    tp = pg.evaluate("""(()=>{const e=[...document.querySelectorAll('.town.tp')].find(x=>x.textContent.trim()==='哈娜卡');const b=e.querySelector('.pin').getBoundingClientRect(),n=e.querySelector('.tname').getBoundingClientRect();
      const w=document.getElementById('world').getBoundingClientRect();const k=w.width/1000;
      const x=w.left+(1531-70)/4980*1000*k, y=w.top+(3423-70)/4980*1000*k;return [Math.hypot(b.left+b.width/2-x,b.top+b.height/2-y),n.bottom<=b.top+1,getComputedStyle(e.querySelector('.tname')).backgroundColor]})()""")
    check(tp[0] < 2 and tp[1] and tp[2] == "rgb(255, 255, 255)", f"teleport point: dot on the coordinate (off {tp[0]:.1f}px), white name box above it")
    sz0 = pg.evaluate("document.querySelector('.town.tp .pin').getBoundingClientRect().width")
    w0 = pg.evaluate("getComputedStyle(document.querySelector('.areas path')).strokeWidth")
    for _ in range(4):
        pg.click("#zin"); pg.wait_for_timeout(120)
    sz1 = pg.evaluate("document.querySelector('.town.tp .pin').getBoundingClientRect().width")
    w1 = pg.evaluate("getComputedStyle(document.querySelector('.areas path')).strokeWidth")
    check(sz1 < sz0 and float(w1.rstrip("px")) < float(w0.rstrip("px")), f"zooming in shrinks markers ({sz0:.1f}->{sz1:.1f}px) and area lines ({w0}->{w1})")
    pg.click("#zfit"); pg.wait_for_timeout(200)
    check(pg.locator(".bsp").count() == 23 and pg.locator('.bsp[title*="Pumba"]').count() == 5 and pg.locator('.bsp[title^="澎巴"]').count() == 5, "23 boss spawn points drawn (Pumba has 5)")
    check(pg.is_visible("#fpanel") and pg.locator("#fpanel").bounding_box()["width"] <= 200, "filter panel stays open on the left and is narrow")
    pg.fill("#q", "Magic Mycelium"); pg.wait_for_timeout(300)
    check(pg.is_visible("#srchHint") and "Magic Mycelium" in pg.inner_text("#srchHint") and pg.locator(".zone.shide").count() > 0 and pg.locator(".town.shide").count() > 0
          and "只顯示符合" in pg.inner_text("#srchHint"), "searching on the map shows a hint and hides everything that does not match")
    pg.click("#srchClr"); pg.wait_for_timeout(300)
    check(pg.is_hidden("#srchHint") and pg.locator(".zone.dim").count() == 0 and pg.input_value("#q") == "", "清除搜尋 clears the search and the dimming")
    pg.eval_on_selector('.bsp[title*="Nazgul"]', 'e=>e.click()'); pg.wait_for_timeout(300)
    t = pg.inner_text("#pBody")
    check("8 遊戲截圖" in t and "大門之後" in t and "兩個階段" in t, "Cursed Nazgul Protector: LV 8 from a screenshot and its two phases")
    pg.click("#pClose"); pg.wait_for_timeout(150)
    check(pg.evaluate("document.querySelector('#fpCats .fchip[data-k=npc]').nextElementSibling.id") == "fpNpcWrap",
          "NPC sub-categories sit right under the NPC chip")
    fb, pb = pg.locator("#fpFly").bounding_box(), pg.locator("#fpanel").bounding_box()
    top4 = pg.eval_on_selector_all("#fpFly .fchip", "e=>e.slice(0,4).map(b=>b.dataset.k).join(',')")
    check(pg.is_visible("#fpFly") and fb["x"] >= pb["x"] + pb["width"] and pg.locator("#fpFly .fchip").count() == 10
          and top4 == "npc:potion,npc:loot,npc:key,npc:acc",
          f"desktop: NPC sub-categories shown on the right as soon as NPC is on, the 4 main ones first ({top4})")
    pg.click('#fpCats .fchip[data-k="npc"]'); pg.wait_for_timeout(200)
    check(pg.is_hidden("#fpFly"), "turning NPC off hides the sub-categories")
    pg.click('#fpCats .fchip[data-k="npc"]'); pg.wait_for_timeout(200)
    pg.wait_for_timeout(300)
    ov = pg.evaluate("""(()=>{const L=[...document.querySelectorAll('.town .tname,.zone.mobarea .zlabel')].filter(e=>e.offsetParent&&getComputedStyle(e).visibility!=='hidden').map(e=>[e.textContent.trim(),e.getBoundingClientRect(),!!e.closest('.town.tp')]);
      const P=[...document.querySelectorAll('.town .pin')].map(e=>e.getBoundingClientRect());const bad=[];
      for(const [n,r,tp] of L){if(tp)continue;for(const q of P){if(r.left<q.right-1&&r.right>q.left+1&&r.top<q.bottom-1&&r.bottom>q.top+1)bad.push(n)}}
      for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const a=L[i][1],b=L[j][1];if(a.left<b.right-1&&a.right>b.left+1&&a.top<b.bottom-1&&a.bottom>b.top+1)bad.push(L[i][0]+'/'+L[j][0])}return bad})()""")
    check(not ov, f"map names do not cover each other; only teleport names may sit over a pin ({ov[:4]})")
    names = pg.eval_on_selector_all(".zone.mobarea .zlabel", "e=>e.map(x=>x.textContent.trim())")
    check("腐臭沼澤" in names and "野豬區" in names and "Treants / Swamp" not in names, "monster areas use the official Chinese names (腐臭沼澤 Putrid Swamp, 野豬區 Boar Zone)")
    pg.locator("#zlist .zn", has_text="狼之谷").first.click(); pg.wait_for_timeout(400)
    check("Vallée des Loups" in pg.inner_text("#pBody .phead .sub"), "confirmed French in-game name shows in the place subtitle (Vallée des Loups)")
    pg.click("#pClose"); pg.wait_for_timeout(200)
    st = pg.evaluate("""(()=>{const d=document.querySelector('.town.dungeon[data-s="fallen"]');const z=document.querySelector('.zone.mobarea .zlabel');
      return [!!d&&!!d.querySelector('.pin'),z?getComputedStyle(z).backgroundColor:'none',[...document.querySelectorAll('.bsp')].every(b=>getComputedStyle(b).borderTopStyle==='solid')]})()""")
    check(st[0] and st[1] == "rgba(0, 0, 0, 0)" and st[2], "dungeons have a pin on the entrance, monster-area names have no box, boss rings are all solid")
    sz = pg.evaluate("""(()=>{const w=s=>{const e=document.querySelector(s);return e?e.getBoundingClientRect().width:0};return [w('.bsp.boss'),w('.bsp.mini'),w('.zone .mapth:not(.boss):not(.mini):not(.minion)')]})()""")
    check(sz[0] > sz[1] > sz[2] > 0, f"bosses drawn bigger than mini-bosses and monsters ({sz[0]:.0f} > {sz[1]:.0f} > {sz[2]:.0f}px)")
    labels = pg.eval_on_selector_all('#fpCats .fchip[data-k="boss"], #fpCats .fchip[data-k="mini"]', "e=>e.map(x=>x.textContent.replace(/\\d+/g,'').trim())")
    check(labels == ["👑 首領", "🎖️ 小首領"] and "區域首領" not in pg.inner_text("#fpanel"), f"map filters use the codex words 首領 / 小首領 ({labels})")
    nb, nm = pg.locator(".bsp.boss").count(), pg.locator(".bsp.mini").count()
    pg.click('#fpCats .fchip[data-k="boss"]'); pg.wait_for_timeout(200)
    check(pg.locator(".bsp.boss").count() == 0 and pg.locator(".bsp.mini").count() == nm > 0, f"首領 filter hides only boss spawns ({nb} bosses, {nm} mini-bosses)")
    pg.click('#fpCats .fchip[data-k="mini"]'); pg.wait_for_timeout(200)
    check(pg.locator(".bsp").count() == 0, "小首領 filter hides the mini-boss spawns")
    pg.click('#fpCats .fchip[data-k="boss"]'); pg.click('#fpCats .fchip[data-k="mini"]'); pg.wait_for_timeout(200)
    zl = pg.inner_text("#zlist")
    check("👑 首領" in zl and "🎖️ 小首領" in zl and "區域首領" not in zl, "side list splits 首領 and 小首領")
    check("⛏️ 採集點 4" in pg.inner_text("#zlist") and "🌾 Farm" in pg.inner_text("#zlist"), "gathering spots listed with their type")

    pg.goto(base + "#map"); pg.wait_for_timeout(500)
    check(pg.is_visible("#baseBtn"), "floor 1 shows the base-map button")
    pg.click("#baseBtn"); pg.wait_for_timeout(600)
    n0 = pg.evaluate("[...document.querySelectorAll('#tiles img')].filter(i=>i.complete&&i.naturalWidth===256).length")
    check(n0 >= 9 and pg.is_visible("#tiles"), "base-map button switches to the tiled explored map")
    for _ in range(4):
        pg.click("#zin"); pg.wait_for_timeout(150)
    pg.wait_for_timeout(900)
    hi = pg.evaluate("[...document.querySelectorAll('#tiles img.hi')].map(i=>i.src.split('/tiles/f1jm/')[1])")
    check(len(hi) > 0 and len(hi) < 60 and all(h and not h.startswith("0/") for h in hi),
          "zooming in loads only the visible higher-resolution tiles")
    pg.click("#baseBtn"); pg.wait_for_timeout(200)
    pg.goto(base + "#f2-map"); pg.wait_for_timeout(400)
    check(pg.is_hidden("#tiles") and pg.evaluate("document.getElementById('mapImg').style.visibility") != "hidden",
          "floor 2 still uses its single map image")

    pg.goto(base + "#feedback"); pg.wait_for_timeout(500)
    check(pg.locator('#collabBtn').inner_text().strip() == "協作區" and pg.locator('#collabBtn[aria-current="page"]').count() == 1
          and pg.is_visible("#rFeedW") and pg.is_hidden("#rData") and pg.locator('#rFeedW a[href*="template=5-bug.yml"]').count() == 1
          and pg.locator('#rFeedW a[href*="template=6-idea.yml"]').count() == 1, "協作區: #feedback opens 問題回報及建議 with the bug and idea buttons")
    pg.click('.csub a[data-sub="data"]'); pg.wait_for_timeout(300)
    check(pg.is_visible("#rData") and pg.is_hidden("#rFeedW") and "#report" in pg.url, "協作區: 攻略資料維護 shows the data form")
    # recipe panel <-> codex: 查看圖鑑 / 查看配方 open a pop-up in the middle (user 2026-11-05: 不要跳轉)
    pg.goto(base + "#recipes"); pg.wait_for_timeout(500)
    pg.fill("#q", ""); pg.click('#fRcCat .chip[data-v="all"]'); pg.wait_for_timeout(300)   # earlier steps left a category filter on
    pg.locator("#lRc .rcard", has_text="Belt of the Stags").first.click(); pg.wait_for_timeout(300)
    check("裝備資料" in pg.inner_text("#pBody") and pg.locator("#pBody dl.stats").count() == 0, "the recipe panel shows the crafted item's data without its stats (user 2026-11-13)")
    pg.click('#pBody [data-goview^="equip"]'); pg.wait_for_timeout(500)
    hh, gt = pg.evaluate("location.hash"), pg.inner_text(".gvback:last-child .gvbody") if pg.locator(".gvback").count() else ""
    check(hh.endswith("recipes") and "Ceinture des Cerfs" in gt and "Belt of the Stags" in pg.inner_text("#pBody"),
          f"查看圖鑑 opens the item in a pop-up, tab and panel unchanged ({hh})")
    # the top menu decides: another menu (配方, 地圖＝NPC) opens another pop-up, one already open lower down closes the ones above
    pg.click('.gvback:last-child .gvbody [data-goview^="recipes"]'); pg.wait_for_timeout(400)
    gv = pg.evaluate("window.__gv()")
    check(gv["count"] == 2 and gv["depth"] == 1 and "Belt of the Stags" in pg.inner_text(".gvback:last-child .gvbody"), f"查看配方 in a codex pop-up opens a recipe pop-up on top ({gv})")
    pg.click('.gvback:last-child .gvbody [data-goview^="equip"]'); pg.wait_for_timeout(300)
    check(pg.evaluate("window.__gv()")["count"] == 1, "查看圖鑑 back to the item already open below does not stack")
    pg.click('.gvback:last-child .gvbody [data-go^="n|"]'); pg.wait_for_timeout(300)
    gv2 = pg.evaluate("window.__gv()")
    check(gv2["count"] == 2 and "Belt of the Stags" in pg.inner_text("#pBody"), f"an NPC link opens a second pop-up on top ({gv2})")
    first = pg.locator('.gvback:last-child .gvbody [data-go^="r|"]')
    if first.count():
        first.first.click(); pg.wait_for_timeout(300)
        check(pg.evaluate("window.__gv()")["count"] == 3, "a recipe link from an NPC pop-up opens a third pop-up (another menu)")
        pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
    check(pg.evaluate("window.__gv()")["count"] == 1, "Esc closes only the top pop-up")
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200)
    check(pg.locator(".gvback").count() == 0 and pg.is_visible("#panel"), "Esc closes the pop-ups, not the side panel")
    ic = pg.evaluate("['Critical Strike Chance','Skill Critical Strike Chance','Critical Strike Power','Fall Damage Reduction'].map(k=>window.__effIc(k))")
    check(ic[:3] == ["crit_chance", "skill_crit_chance", "crit_damage"] and ic[3] != "damage_reduction", f"stat icons: crit chance is not the crit damage icon ({ic})")
    # official news pictures of the monsters (mobphotos.js): every floor, bosses facing right, the note names the source
    # 2026-11-11: rows = the 11/9 table (126 rows, every row kept), old = the 10/28 table (45 rows incl. Chef de la Tribu)
    ph = pg.evaluate("(()=>{const M=window.SAO_MOBPHOTO.by,sum=k=>Object.values(M).reduce((s,o)=>s+Object.values(o).reduce((t,e)=>t+(e[k]||[]).length,0),0);return [M['1']['Bandit Archer'].f, sum('rows'), sum('old'), M['3']['Cave Goblin'].old.length, JSON.stringify(M).includes('flip')]})()")
    check(ph[0] == "img/mobs/bandit-archer-palier-1.png" and ph[1] == 126 and ph[2] == 45 and ph[3] == 3 and not ph[4] and not pg.evaluate("'Orc Samurai Boss' in window.SAO_MOBPHOTO.by['3']"),
          f"mobphotos.js: 11/9 table 126 rows + 10/28 table 45 rows matched by name, nothing flipped ({ph})")
    pg.goto(base + "#f3-monsters"); pg.wait_for_timeout(600)
    fc = pg.evaluate("[...document.querySelectorAll('#lMon img.face')].map(i=>i.getAttribute('src')).filter(s=>s.startsWith('img/mobs/')).length")
    check(fc >= 30, f"floor 3 monster cards show the official pictures ({fc})")
    pg.goto(base + "#f1-monsters"); pg.wait_for_timeout(600)
    pg.click("#lMon [data-go='m|" + pg.evaluate("window.SAO.M.find(m=>m.name==='Kobold Warrior').id") + "']"); pg.wait_for_timeout(400)
    pt = pg.inner_text("#panel")
    check("官網公布的模樣和數值調整" in pt and "生命 220 → 250" in pt and "圖片和數值取自官網新聞" in pt and "Guerrier Kobold" in pt, "the monster panel shows the news' balance change and the picture source")
    pg.goto(base + "#f3-monsters"); pg.wait_for_timeout(600)
    pg.click("#lMon [data-go='m|" + pg.evaluate("window.SAO23.floors[3].M.find(m=>m.name==='Cave Goblin').id") + "']"); pg.wait_for_timeout(400)
    cg = [pg.locator("#panel .mphr img").count(), pg.locator("#panel details.mphold .mphr").count()]
    pg.click("#lMon [data-go='m|" + pg.evaluate("window.SAO23.floors[3].M.find(m=>m.name==='Jeune pousse').id") + "']"); pg.wait_for_timeout(400)
    jp = pg.inner_text("#panel")
    check(cg[0] >= 3 and cg[1] == 3 and "等級 1 → 19" in jp and "官網 11/9 公告" in jp and "Labyrinthe de la Tour" in jp and pg.locator("#lMon [data-go]").filter(has_text="Nerius the Evil Treant").count() == 1,
          f"Cave Goblin keeps the three 10/28 rows; Jeune pousse shows the 11/9 level and area; Nerius is on floor 3 ({cg})")
    ic2 = pg.evaluate("['Heal Bonus','HEAL BONUS','HEAL_BONUS','Magic Damage','Skill Damage'].map(k=>window.__effIc(k))")
    check(ic2 == ["healing", "healing", "healing", "magic_damage", "skill_damage"], f"stat icons: every spelling of Heal Bonus gets the healing icon ({ic2})")
    # calibration mode is for the owner only (?edit)
    pg.goto(base + "#map"); pg.wait_for_timeout(500)
    check(pg.is_hidden("#editToggle") and pg.is_hidden(".mapfoot"), "players do not see the calibration button")
    pg.goto(base + "?edit#map"); pg.wait_for_timeout(800)
    check(pg.is_visible("#editToggle"), "?edit shows the calibration button")
    pg.goto(base + "#report"); pg.wait_for_timeout(400)
    codes = pg.eval_on_selector_all(".rform code, #jmPack code", "e=>e.map(x=>x.textContent)")
    check(r"%APPDATA%\.Triggers Client\instances\Sword Art Online\screenshots" in codes
          and r"%APPDATA%\.Triggers Client\instances\Sword Art Online\journeymap\data" in codes,
          "report tab shows the F2 screenshot and JourneyMap folder paths with their backslashes")
    # 2026-12-04 user「路徑做成可按鈕複製」: the 3 paths (screenshots and packer on 協作區, repair step 2 on 修復分流地圖) each have
    # a copy button that copies the full path; when the browser refuses the clipboard the whole path is selected and the
    # button says 請按 Ctrl+C
    SHOT = r"%APPDATA%\.Triggers Client\instances\Sword Art Online\screenshots"
    DATA = r"%APPDATA%\.Triggers Client\instances\Sword Art Online\journeymap\data"
    PLACES = [("#report", ".rform", SHOT), ("#report", "#jmPack", DATA), ("#jmfix", "#jmFix", DATA)]

    def at(q, h, box):
        q.evaluate(f"location.hash='{h}'"); q.wait_for_timeout(300)
        q.evaluate("document.querySelectorAll('.rform details.rhow').forEach(d=>d.open=true)")
        q.evaluate("(()=>{const t=document.querySelector('#jfS2 .jftog');if(t&&t.getAttribute('aria-expanded')==='false')t.click()})()")   # #jmfix step 2 card
        return q.locator(box + " .cpbtn")

    cps = []
    for h, box, _ in PLACES:
        at(pg, h, box)
        cps.append(pg.eval_on_selector_all(box + " .cpbtn", "e=>e.map(x=>[x.dataset.cp,x.previousElementSibling.textContent,x.previousElementSibling.title])"))
    check([len(c) for c in cps] == [1, 1, 1] and [c[0][0] for c in cps] == [p for _, _, p in PLACES] and all(c[0][0] == c[0][1] == c[0][2] for c in cps),
          f"the 3 game paths each have a copy button for the full path ({cps})")
    ctx = b.new_context(viewport={"width": 1280, "height": 900})
    ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=base.rsplit("/", 1)[0])
    cp = ctx.new_page(); cp.goto(base + "#report"); cp.wait_for_timeout(500)
    got, man = [], []
    for h, box, _ in PLACES:
        btn = at(cp, h, box); btn.click(); cp.wait_for_timeout(150)
        got.append([cp.evaluate("navigator.clipboard.readText()"), btn.inner_text()])
        # selecting the path by hand (no button) must also give one line: the shortened head and the end are not flex items
        man.append(cp.evaluate(f"""(()=>{{const c=document.querySelector('{box} .cpv'),r=document.createRange();
          r.selectNodeContents(c);const s=getSelection();s.removeAllRanges();s.addRange(r);return s.toString()}})()"""))
    check(got == [[p, "已複製"] for _, _, p in PLACES], f"each copy button puts exactly the full path on the clipboard ({got})")
    check(man == [p for _, _, p in PLACES], f"selecting a path by hand gives the full path on one line ({man})")
    cp.wait_for_timeout(2300)
    check(cp.locator("#jmFix .cpbtn").inner_text() == "複製", "the copy button turns back after 2 seconds")
    ctx.close()
    ctx = b.new_context(viewport={"width": 1280, "height": 900})
    ctx.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:()=>Promise.reject(new Error('denied'))}})")
    cp = ctx.new_page(); cp.goto(base + "#report"); cp.wait_for_timeout(500)
    den = []
    for h, box, _ in PLACES:
        btn = at(cp, h, box); btn.click(); cp.wait_for_timeout(150)
        den.append([cp.evaluate("getSelection().toString()"), btn.inner_text()])
    check(den == [[p, "請按 Ctrl+C"] for _, _, p in PLACES], f"clipboard refused: the whole path is selected and the button asks for Ctrl+C ({den})")
    ctx.close()

    # 2026-12-04 user「頂端獨立按鈕」: 修復分流地圖 has its own page (#jmfix) opened from a header button left of 協作區; the
    # collab area keeps only the packer in its middle column; phones (820px and below) do not get the button
    pg.goto(base + "#map"); pg.wait_for_timeout(400)
    hb = pg.eval_on_selector_all(".hbtns > a, .hbtns > .amenu-w > button", "e=>e.map(x=>x.id)")
    lbl = {}
    for w in (1280, 1100):
        q = b.new_page(viewport={"width": w, "height": 700}); q.goto(base + "#map"); q.wait_for_timeout(400)
        lbl[w] = [q.locator("#jmfixBtn").inner_text().strip(), q.get_attribute("#jmfixBtn", "aria-label")]; q.close()
    check(hb[:2] == ["jmfixBtn", "collabBtn"] and pg.is_visible("#jmfixBtn") and lbl == {1280: ["🔧\n修復分流地圖", "修復分流地圖"], 1100: ["🔧\n修復地圖", "修復分流地圖"]},
          f"header: 修復分流地圖 sits left of 協作區; below 1200px it reads 修復地圖, its name stays 修復分流地圖 ({hb}, {lbl})")
    pg.click("#jmfixBtn"); pg.wait_for_timeout(400)
    nav = pg.evaluate("""[location.hash,!document.getElementById('view-jmfix').hidden,document.getElementById('view-report').hidden,
      !!document.querySelector('#view-jmfix #jmFix'),document.querySelectorAll('#jmFix').length,
      !!document.querySelector('#jmfixBtn[aria-current=page]'),!!document.querySelector('#collabBtn[aria-current=page]')]""")
    check(nav == ["#jmfix", True, True, True, 1, True, False], f"the header button opens #jmfix with the repair card, marked as the current page ({nav})")
    pg.goto(base + "#f2-jmfix"); pg.wait_for_timeout(400)
    f2 = pg.evaluate("[!document.getElementById('view-jmfix').hidden,document.getElementById('jmfixBtn').getAttribute('href'),document.getElementById('collabBtn').getAttribute('href')]")
    check(f2 == [True, "#f2-jmfix", "#f2-report"], f"#f2-jmfix opens the page on floor 2 and the header links keep the floor ({f2})")
    pg.click("#collabBtn"); pg.wait_for_timeout(400)
    mid = pg.evaluate("[...document.querySelectorAll('#rData .rc-jm > *')].map(e=>e.id)")
    check(mid == ["jmPack"] and pg.locator("#view-report #jmFix").count() == 0, f"collab area: the middle column keeps only the packer ({mid})")
    # #jmfix layout (plan v2 §2, §3, §6; cheng 2026-12-05 columns swapped and every text 2px larger): from 1200px the steps
    # (up to 44em) sit left of 「開始前先了解」 (18em), which sticks while it fits; below 1200px one column with the questions on top;
    # 4 questions, all collapsed; 開始前先了解 at 15/14/13px
    lay = {}
    for w in (1280, 1199):
        q = b.new_page(viewport={"width": w, "height": 900}); q.goto(base + "#jmfix"); q.wait_for_timeout(600)
        lay[w] = q.evaluate("""(()=>{const s=document.getElementById('jfSide'),m=document.querySelector('.jfmain'),S=s.getBoundingClientRect(),M=m.getBoundingClientRect();
          return {side:Math.round(S.width),main:Math.round(M.width),beside:M.right<=S.left,above:S.bottom<=M.top,pos:getComputedStyle(s).position,
            qs:[...s.querySelectorAll('details.jfq')].map(d=>[d.querySelector('summary').textContent,d.open]),
            fs:['.jfst','.jfq>summary','.jfa'].map(x=>getComputedStyle(s.querySelector(x)).fontSize),restore:!!s.querySelector('details.jfq .jmrestore'),
            side_border:getComputedStyle(s).borderTopWidth,warn:getComputedStyle(document.documentElement).getPropertyValue('--warn').trim(),
            cards:[...s.querySelectorAll('details.jfq')].map(d=>{const c=getComputedStyle(d),r=d.getBoundingClientRect();return [c.borderTopWidth,c.borderTopColor,c.borderRadius,Math.round(r.top),Math.round(r.bottom)]})}})()""")
        if w == 1280:
            q.click("#jfSide details.jfq:nth-of-type(1) > summary"); q.wait_for_timeout(150)
            one = q.evaluate("[...document.querySelectorAll('#jfSide details.jfq')].map(d=>d.open)")
            q.click("#jfSide details.jfq:nth-of-type(1) > summary"); q.wait_for_timeout(150)
            shut = q.evaluate("[...document.querySelectorAll('#jfSide details.jfq')].map(d=>d.open)")
            q.evaluate("document.querySelectorAll('#jfSide details.jfq').forEach(d=>d.open=true)"); q.wait_for_timeout(300)
            tall = q.evaluate("getComputedStyle(document.getElementById('jfSide')).position")
        q.close()
    Q4 = ["它會改我的哪些東西？", "哪些不會被改？", "什麼時候要再跑？", "修壞了怎麼回復？"]
    check(lay[1280]["side"] == 288 and lay[1280]["main"] == 704 and lay[1280]["beside"] and lay[1280]["pos"] == "sticky"
          and lay[1199]["above"] and not lay[1199]["beside"] and lay[1199]["pos"] == "static",
          f"#jmfix: two columns from 1200px, the steps (44em) left of the questions (18em); one column with the questions on top below ({lay[1280]['side']}, {lay[1280]['main']}, {lay[1199]['above']})")
    check(all(lay[w]["qs"] == [[t, False] for t in Q4] for w in lay) and lay[1280]["fs"] == ["15px", "14px", "13px"] and lay[1280]["restore"],
          f"#jmfix: 開始前先了解 has the 4 questions, all collapsed, at 15/14/13px; the restore text is the 4th ({lay[1280]['qs']}, {lay[1280]['fs']})")
    # every text on #jmfix is 2px larger than the same element would be without the page's size rules (cheng 2026-12-05); the title
    # and the header button carry the wrench (cheng 2026-12-05「拼圖換成扳手，上方的按鈕也要加」)
    q = b.new_page(viewport={"width": 1280, "height": 900}); q.goto(base + "#jmfix"); q.wait_for_timeout(600)
    up = q.evaluate("""(()=>{document.querySelectorAll('#view-jmfix details').forEach(d=>d.open=true);document.querySelectorAll('#view-jmfix [id^=jfB]').forEach(e=>e.hidden=false);
      const els=[...document.querySelectorAll('#view-jmfix .jfpage, #view-jmfix .jfpage *')].filter(e=>e.offsetParent&&[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()));
      const st=document.getElementById('jfFontUp'),on=els.map(e=>parseFloat(getComputedStyle(e).fontSize));st.disabled=true;
      const off=els.map(e=>parseFloat(getComputedStyle(e).fontSize));st.disabled=false;
      const bad=els.map((e,i)=>[e.className||e.tagName,off[i],on[i]]).filter(x=>Math.abs(x[2]-x[1]-2)>0.01);
      return {n:els.length,bad,title:document.querySelector('.jftitle').textContent.slice(0,2),btn:document.querySelector('#jmfixBtn .i').textContent}})()""")
    q.close()
    check(up["n"] >= 40 and not up["bad"] and up["title"] == "🔧" and up["btn"] == "🔧",
          f"#jmfix: every text is 2px larger than without the page's size rules ({up['n']} elements, off: {up['bad'][:5]}); the title and the header button have the wrench")
    # each question is its own card with a gap between, the 4th in the warning colour; no frame around the whole column (mockup, cheng 2026-12-04)
    cd = lay[1280]["cards"]
    probe = b.new_page(); wc = probe.evaluate("w=>{const e=document.createElement('i');e.style.color=w;document.body.append(e);return getComputedStyle(e).color}", lay[1280]["warn"]); probe.close()
    check(lay[1280]["side_border"] == "0px" and all(c[0] == "1px" and c[2] != "0px" for c in cd) and all(cd[i + 1][3] - cd[i][4] >= 6 for i in range(3))
          and cd[3][1] == wc and all(c[1] != wc for c in cd[:3]),
          f"#jmfix: each question is its own card, apart from the next; 修壞了怎麼回復？ has the warning frame ({cd}, {wc})")
    check(one == [True, False, False, False] and shut == [False] * 4 and tall == "static",
          f"#jmfix: a question opens and closes on click; with everything open the column scrolls with the page ({one}, {shut}, {tall})")
    ph = b.new_page(viewport={"width": 390, "height": 844}); ph.goto(base + "#jmfix"); ph.wait_for_timeout(500)
    mb = ph.evaluate("""[document.getElementById('jmfixBtn').offsetParent===null,!document.getElementById('view-jmfix').hidden,
      document.getElementById('jmFix').offsetParent===null,[...document.querySelectorAll('#jfWrap .mbonly')].filter(e=>e.offsetParent).map(e=>e.textContent)]""")
    check(mb[:3] == [True, True, True] and len(mb[3]) == 1 and "電腦" in mb[3][0], f"phone: no header button; #jmfix only says to use a computer ({mb})")
    ph.close()

    # ===== W3 small fixes (spec v10, owner 2026-12-09/10; IMPL v2 after GPT review): side-panel rules and the UI-INV fixes =====
    # Every check below opens its own page, so one failing check does not stop the next one.
    def wp(w, h, hsh, touch=False):
        ctx = b.new_context(viewport={"width": w, "height": h}, is_mobile=touch, has_touch=touch)
        q = ctx.new_page()
        q.route("https://fonts.googleapis.com/**", lambda r: r.abort()); q.route("https://fonts.gstatic.com/**", lambda r: r.abort())
        q.on("pageerror", lambda e: errs.append(str(e)))
        q.goto(base + hsh); q.wait_for_timeout(600); return q
    def done(q): q.context.close()
    def raf(q): q.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))"); q.wait_for_timeout(50)
    ST = """()=>({open:!document.getElementById('panel').hidden,title:(document.querySelector('#pBody h2')||{}).textContent||'',
      body:(document.getElementById('pBody')||{}).textContent||'',floor:document.getElementById('flNo').textContent,hash:location.hash,
      gv:document.querySelectorAll('#gvLayer .gvbox').length,gvTitle:[...document.querySelectorAll('.gvtitle')].map(x=>x.textContent).pop()||'',
      gvBody:[...document.querySelectorAll('.gvbody')].map(x=>x.textContent).pop()||'',
      rwin:!document.getElementById('rwin').hidden,rwTitle:document.getElementById('rwTitle').textContent,back:!!document.getElementById('pBack'),
      world:document.querySelector('.world').style.transform,inline:document.body.classList.contains('cls-inline'),view:document.body.dataset.view,
      img:((document.querySelector('#rwSvg image')||{getAttribute:()=>''}).getAttribute('href')||'').split('/').pop(),
      pin:[...document.querySelectorAll('.world .rpin b')].map(x=>x.textContent)})"""
    def st(q): return q.evaluate(ST)
    def card(q, key): q.evaluate("k=>{const c=document.querySelector(`.card[data-key=\"${k}\"]`);c.scrollIntoView();c.click()}", key); q.wait_for_timeout(350)
    # floating-map points: [label, tooltip, x, z] in the 0..1000 map units (the rect is centred on the point)
    RWPTS = """()=>[...document.querySelectorAll('#rwSvg g:not(.refm)')].filter(g=>g.querySelector('title')&&g.querySelector('rect')).map(g=>{const r=g.querySelector('rect');
      return [g.querySelector('text').textContent,g.querySelector('title').textContent,+r.getAttribute('x')+(+r.getAttribute('width'))/2,+r.getAttribute('y')+(+r.getAttribute('height'))/2]})"""
    # big-map points: the .rstep divs sit at toPxX/toPxZ, the same 0..1000 units
    BIGPTS = "()=>[...document.querySelectorAll('.world .rstep')].map(d=>[d.textContent,d.title,parseFloat(d.style.left),parseFloat(d.style.top)])"
    RWLINE = "()=>{const p=document.querySelector('#rwSvg polyline');return p?p.getAttribute('points'):null}"
    BIGLINE = "()=>{const p=document.querySelector('.world .route polyline');return p?p.getAttribute('points'):null}"
    SEL = """()=>{const g=document.querySelector('#rwSvg g.rwsel');if(!g)return null;const r=g.querySelector('rect');const x=+r.getAttribute('x')+(+r.getAttribute('width'))/2,y=+r.getAttribute('y')+(+r.getAttribute('height'))/2;
      const s=document.getElementById('rwSvg').getBoundingClientRect(),c=r.getBoundingClientRect();return {x,y,title:g.querySelector('title').textContent,dx:Math.abs((c.left+c.width/2)-(s.left+s.width/2))/s.width,dy:Math.abs((c.top+c.height/2)-(s.top+s.height/2))/s.height}}"""
    F1 = lambda x, z: ((x - 70) / 4980 * 1000, (z - 70) / 4980 * 1000)        # floor 1: size 4980, x0 = z0 = 70
    F2 = lambda x, z: ((x + 1062) / 2124 * 1000, (z + 1062) / 2124 * 1000)    # floor 2: size 2124, x0 = z0 = -1062
    near = lambda a, b, t=1.0: abs(a[0] - b[0]) <= t and abs(a[1] - b[1]) <= t
    def same_pts(a, b, t=1.0):   # same set of (label, tooltip, position) — each point checked as one tuple
        a = sorted(a); b = sorted(b)
        return len(a) == len(b) and all(x[0] == y[0] and x[1] == y[1] and near(x[2:], y[2:], t) for x, y in zip(a, b))
    # expected quest route, independent of the site's code: read the raw mainq.js file and evaluate it in an empty sandbox;
    # every step that has coordinates, in data order, converted with that floor's map constants (F1 / F2 below)
    RAWQ = """async ([f,i])=>{const t=await (await fetch('mainq.js',{cache:'no-store'})).text();const w={};new Function('window',t)(w);
      return w.SAO_MAINQ[f][i].s.filter(s=>s[1]!=null).map(s=>[s[1],s[2]])}"""
    def pl_pts(line): return [tuple(float(v) for v in p.split(",")) for p in line.split()] if line else []
    def route_ok(line, exp, conv): got = pl_pts(line); want = [conv(x, z) for x, z in exp]; return len(got) == len(want) and all(near(a, b, 0.11) for a, b in zip(got, want))
    STEP = """b=>{const li=b.closest('li');const k=[...li.parentNode.children].indexOf(li);return {k:k+1,text:li.childNodes[0].textContent.trim(),rep:b.dataset.rep}}"""

    # rule 1: changing floor closes the side panel, whatever it shows (desktop and phone): address, floor picker, browser back, NPC panel
    for w, h in [(1280, 900), (390, 844)]:
        q = wp(w, h, "#f1-equip"); card(q, "e|2475"); a = st(q)
        q.evaluate("location.hash='#f2-equip'"); q.wait_for_timeout(500); b1 = st(q)
        q.goto(base + "#f1-equip"); q.wait_for_timeout(500); card(q, "e|2475")
        q.evaluate("document.querySelector('.flcell[data-f=\"3\"]').click()"); q.wait_for_timeout(500); b2 = st(q)   # floor picker (under the full-screen panel on a phone, so clicked from script)
        q.goto(base + "#f1-monsters"); q.wait_for_timeout(500); q.locator("#lMon .card").first.click(); q.wait_for_timeout(300); m0 = st(q)
        q.evaluate("location.hash='#f2-monsters'"); q.wait_for_timeout(500); m1 = st(q)
        q.locator("#lMon .card").first.click(); q.wait_for_timeout(300); m2 = st(q)
        q.go_back(); q.wait_for_timeout(600); m3 = st(q)
        q.goto(base + "#f1-npcs"); q.wait_for_timeout(500); q.locator("#lNpc .card").first.click(); q.wait_for_timeout(300); n0 = st(q)
        q.evaluate("location.hash='#f3-npcs'"); q.wait_for_timeout(500); n1 = st(q)
        q.goto(base + "#f1-equip"); q.wait_for_timeout(500); card(q, "e|2475"); q.evaluate("location.hash='#f1-monsters'"); q.wait_for_timeout(500); s1 = st(q)
        check(a["open"] and not b1["open"] and b1["floor"] == "2F" and not b2["open"] and b2["floor"] == "3F" and m0["open"] and not m1["open"]
              and m2["open"] and m2["floor"] == "2F" and not m3["open"] and m3["floor"] == "1F" and n0["open"] and not n1["open"] and s1["open"] == (w > 820),
              f"W3 rule 1 ({w}px): changing floor closes the side panel (address, floor picker, browser back, equipment / monster / NPC); same-floor tab switch keeps it on desktop "
              f"({[a['open'], b1['open'], b2['open'], m1['open'], m3['open'], n1['open'], s1['open']]})")
        done(q)
    # rule 2: a link to other data opens the pop-up with that entry; the panel keeps its entry and content, no back button
    for w, h in [(1280, 900), (390, 844)]:
        q = wp(w, h, "#f1-equip"); card(q, "e|2475"); t0 = st(q)
        q.locator("#pBody [data-go='n|n1_52']").first.click(); q.wait_for_timeout(400); t1 = st(q)
        check(t1["gv"] == 1 and t1["title"] == t0["title"] and t1["body"] == t0["body"] and not t1["back"] and "Corrupted Boar Accessories" in t1["gvBody"],
              f"W3 rule 2 ({w}px): an NPC link in the equipment panel opens that NPC in a pop-up; the panel keeps its entry and content ({t1['gvTitle']} over {t1['title']})")
        done(q)
    # a coordinate outside the map tab: floating map of that floor with the point; the tab, the floor and the panel stay (phones too)
    for w, h in [(1280, 900), (390, 844)]:
        q = wp(w, h, "#f1-equip"); card(q, "e|1760"); c0 = st(q)
        q.locator("#pBody [data-rep='1|1787|4179']").first.click(); q.wait_for_timeout(600); c1 = st(q); pts = q.evaluate(RWPTS)
        check(c1["rwin"] and c1["open"] and c1["hash"] == "#f1-equip" and c1["body"] == c0["body"] and c1["img"] in ("floor1.jpg", "floor1_jm.jpg")
              and len(pts) == 1 and near(pts[0][2:], F1(1787, 4179)) and "X 1787 · Z 4179" in c1["rwTitle"],
              f"W3 rule 2 ({w}px): a coordinate on the equipment tab opens floor 1's floating map at that point; tab and panel stay ({c1['img']}, {pts})")
        done(q)
    # quest step outside the map tab: that quest's floating map (its whole route), the clicked step selected and centred; the quest panel stays
    for w, h in [(1280, 900), (390, 844)]:
        q = wp(w, h, "#f1-quests"); card(q, "q|mq1_2"); k0 = st(q)
        stp = q.locator("#pBody .mqs [data-rep]").first; info = stp.evaluate(STEP); stp.click(); q.wait_for_timeout(800)
        k1 = st(q); sel = q.evaluate(SEL); line = q.evaluate(RWLINE)
        exp = q.evaluate(RAWQ, [1, 2])   # mq1_2 = SAO_MAINQ[1][2] in the raw file
        line_ref = None
        if w > 820:   # desktop also: the same quest's 查看路線 window draws the same line (phones hide that button)
            q.goto(base + "#f1-quests"); q.wait_for_timeout(500); card(q, "q|mq1_2"); q.click("#pBody [data-route]"); q.wait_for_timeout(600); line_ref = q.evaluate(RWLINE)
        x, z = [int(v) for v in info["rep"].split("|")[1:]]
        check(k1["rwin"] and k1["open"] and k1["view"] == "quests" and k1["body"] == k0["body"] and k1["img"] in ("floor1.jpg", "floor1_jm.jpg") and k1["rwTitle"].startswith("主線 #1・")
              and sel and f"{info['k']}. {info['text']}" in sel["title"] and near((sel["x"], sel["y"]), F1(x, z)) and sel["dx"] < 0.2 and sel["dy"] < 0.2 and len(exp) >= 2 and route_ok(line, exp, F1) and (w < 821 or line_ref == line),
              f"W3 rule 2 ({w}px): a quest step opens that quest's floor-1 map with its whole route (= every step with coordinates in the raw mainq.js, in order) and step {info['k']} selected in the middle; the panel stays ({sel and sel['title'][:30]}; line {line}; data {exp})")
        done(q)
    # desktop map tab: same floor moves the big map to the point; another floor opens floor 2's floating map and nothing else moves
    q = wp(1280, 900, "#f1-equip"); card(q, "e|1760"); q.evaluate("location.hash='#f1-map'"); q.wait_for_timeout(900); s0 = st(q)
    q.locator("#pBody [data-rep='1|1787|4179']").first.click(); q.wait_for_timeout(700); sm = st(q)
    check(sm["open"] and not sm["rwin"] and sm["pin"] == ["X 1787 · Z 4179"] and sm["world"] != s0["world"] and sm["floor"] == "1F",
          f"W3 rule 2: on the map tab a same-floor coordinate moves the big map to that point, no floating map ({sm['pin']})")
    q.wait_for_timeout(500); m0 = st(q)
    q.locator("#pBody [data-rep='2|94|-425']").first.click(); q.wait_for_timeout(800); m1 = st(q); pts = q.evaluate(RWPTS)
    check(m1["rwin"] and m1["floor"] == "1F" and m1["hash"] == "#f1-map" and m1["title"] == m0["title"] and m1["body"] == m0["body"] and m1["world"] == m0["world"]
          and "X 94 · Z -425" in m1["rwTitle"] and m1["img"] in ("floor2.jpg", "floor2_jm.jpg") and len(pts) == 1 and near(pts[0][2:], F2(94, -425)),
          f"W3 rule 2: on the map tab another floor's coordinate opens floor 2's floating map at X 94 Z -425; floor, address, panel and big map unchanged ({m1['img']}, {pts})")
    done(q)
    # quest steps on the map tab: same floor moves the big map; another floor (controlled set-up: a floor-2 quest opened on floor 1) opens floor 2's quest map
    q = wp(1280, 900, "#f1-quests"); card(q, "q|mq1_2"); q.evaluate("location.hash='#f1-map'"); q.wait_for_timeout(900); q0 = st(q)
    stp = q.locator("#pBody .mqs [data-rep]").first; info = stp.evaluate(STEP); stp.click(); q.wait_for_timeout(700); qm = st(q)
    x, z = [int(v) for v in info["rep"].split("|")[1:]]
    check(not qm["rwin"] and qm["pin"] == [f"X {x} · Z {z}"] and qm["world"] != q0["world"] and qm["floor"] == "1F" and qm["body"] == q0["body"],
          f"W3 rule 2: on the map tab a same-floor quest step moves the big map to that step ({qm['pin']})")
    done(q)
    q = wp(1280, 900, "#f1-quests")
    q.evaluate("()=>{const c=document.querySelector('#lQ .card[data-go^=\"q|\"]');c.dataset.go='q|mq2_19';c.click()}"); q.wait_for_timeout(300)   # controlled set-up (not a player path)
    q.evaluate("location.hash='#f1-map'"); q.wait_for_timeout(900); k0 = st(q)
    stp = q.locator("#pBody .mqs [data-rep='2|-6|181']").first; info = stp.evaluate(STEP); stp.click(); q.wait_for_timeout(900)
    k1 = st(q); sel = q.evaluate(SEL); pts = q.evaluate(RWPTS); line = q.evaluate(RWLINE); exp = q.evaluate(RAWQ, [2, 19])
    check(exp == [[-6, 181]] and route_ok(line, exp, F2) and k0["open"] and k0["title"] == "凱順的燈籠" and k1["rwin"] and k1["floor"] == "1F" and k1["hash"] == "#f1-map" and k1["title"] == k0["title"] and k1["body"] == k0["body"]
          and k1["world"] == k0["world"] and k1["img"] in ("floor2.jpg", "floor2_jm.jpg") and sel and near((sel["x"], sel["y"]), F2(-6, 181))
          and f"{info['k']}. {info['text']}" in sel["title"] and len(pts) == 1,
          f"W3 rule 2 (controlled set-up): a floor-2 quest step on the floor-1 map opens floor 2's map of that quest with step {info['k']} selected and its route (= the raw mainq.js: one step with coordinates); nothing else moves ({k1['img']}, {sel}, line {line})")
    done(q)
    # quest route on the map tab: drawn on the big map with the same line and label as its floating map; ✕ clears it; changing floor clears it
    q = wp(1280, 900, "#f1-quests"); card(q, "q|mq1_2")
    q.click("#pBody [data-route]"); q.wait_for_timeout(600); win_label = st(q)["rwTitle"].split("・")[0]; win_line = q.evaluate(RWLINE); win_pts = q.evaluate(RWPTS); q.click("#rwX")
    q.evaluate("location.hash='#f1-map'"); q.wait_for_timeout(900); q.click("#pBody [data-route]"); q.wait_for_timeout(700)
    rt = q.evaluate("()=>({route:document.querySelectorAll('.world .route').length,bar:!document.getElementById('routeBar').hidden,name:document.getElementById('routeName').textContent,rwin:!document.getElementById('rwin').hidden})")
    big_line = q.evaluate(BIGLINE); big_pts = q.evaluate(BIGPTS)
    def pts_of(line): return [tuple(round(float(v), 1) for v in p.split(",")) for p in line.split()] if line else []
    exp = q.evaluate(RAWQ, [1, 2])
    q.click("#routeX"); q.wait_for_timeout(200)
    rx = q.evaluate("()=>document.querySelectorAll('.world .route,.world .rstep').length+(document.getElementById('routeBar').hidden?0:1)")
    q.click("#pBody [data-route]"); q.wait_for_timeout(500); q.evaluate("location.hash='#f2-map'"); q.wait_for_timeout(700)
    rf = q.evaluate("()=>document.querySelectorAll('.world .route,.world .rstep').length+(document.getElementById('routeBar').hidden?0:1)")
    check(route_ok(big_line, exp, F1) and route_ok(win_line, exp, F1) and rt["route"] == 1 and rt["bar"] and not rt["rwin"] and rt["name"].split("・")[0] == win_label and win_label.startswith("主線 #")
          and big_line and pts_of(big_line) == pts_of(win_line) and [p[0] for p in sorted(big_pts)] == [p[0] for p in sorted(win_pts)]
          and all(near(a[2:], b[2:]) for a, b in zip(sorted(big_pts), sorted(win_pts))) and rx == 0 and rf == 0,
          f"W3 rule 2: on the map tab the quest route is drawn on the big map with the same line, step numbers and label as its floating map ({rt['name']}); ✕ and changing floor clear it ({rx}, {rf})")
    done(q)
    # drop locations on the map tab: same points (number, name, position) as the floating map, no line; changing floor clears them
    q = wp(1280, 900, "#f1-items"); card(q, "i|Wolf Fur"); q.click("#pBody [data-imap]"); q.wait_for_timeout(700)
    win = q.evaluate(RWPTS); q.click("#rwX")
    q.evaluate("location.hash='#f1-map'"); q.wait_for_timeout(900); q.click("#pBody [data-imap]"); q.wait_for_timeout(700)
    big = q.evaluate(BIGPTS); bl = q.evaluate(BIGLINE); nm = q.evaluate("document.getElementById('routeName').textContent"); rw = q.evaluate("!document.getElementById('rwin').hidden")
    q.evaluate("location.hash='#f2-map'"); q.wait_for_timeout(700)
    gone = q.evaluate("()=>document.querySelectorAll('.world .route,.world .rstep').length+(document.getElementById('routeBar').hidden?0:1)")
    check(same_pts(big, win) and sorted(x[0] for x in big) == ["1", "1", "1", "2・3"] and bl is None and not rw and nm == "狼皮・取得地點" and gone == 0,
          f"W3 rule 2: wolf-fur drop locations on the map tab = the floating map point by point (number, name, position: Albal 1,1,1; wolves 2・3), no line; changing floor clears them ({big})")
    done(q)
    q = wp(1280, 900, "#f2-items"); card(q, "i|Fangs of Albal"); q.evaluate("location.hash='#f2-map'"); q.wait_for_timeout(900); f0 = st(q)
    q.click("#pBody [data-imap]"); q.wait_for_timeout(700); fa = st(q)
    check(fa["rwin"] and fa["floor"] == "2F" and fa["open"] and fa["body"] == f0["body"] and fa["img"] in ("floor1.jpg", "floor1_jm.jpg") and fa["world"] == f0["world"],
          f"W3 (lock-in): floor-1 drop locations clicked on the floor-2 map open floor 1's floating map; floor, panel and big map stay ({fa['img']})")
    done(q)
    # class / dungeon pages: desktop keeps its inline page (dungeon switches to the new floor's, class stays); phone closes them on floor change and opens links in a pop-up
    q = wp(1280, 900, "#f1-dungeons"); d1 = st(q); q.evaluate("location.hash='#f2-dungeons'"); q.wait_for_timeout(700); d2 = st(q)
    q.goto(base + "#f1-classes"); q.wait_for_timeout(600); c1 = st(q); q.evaluate("location.hash='#f2-classes'"); q.wait_for_timeout(700); c2 = st(q)
    check(d1["inline"] and d2["inline"] and d2["open"] and (d1["title"], d2["title"]) == ("狗頭人之塔", "Taurus Tower") and c1["inline"] and c2["inline"] and c1["title"] == c2["title"] == "戰士",
          f"W3: desktop class / dungeon pages stay inline; the dungeon page switches to the new floor's dungeon, the class stays ({d1['title']} -> {d2['title']}; {c2['title']})")
    done(q)
    q = wp(390, 844, "#f1-dungeons"); card(q, "s|kobold"); e1 = st(q)
    q.locator("#pBody [data-go^='m|']").first.click(); q.wait_for_timeout(400); e2 = st(q)
    q.evaluate("document.querySelectorAll('.gvx').forEach(x=>x.click())"); q.evaluate("location.hash='#f2-dungeons'"); q.wait_for_timeout(600); e3 = st(q)
    q.goto(base + "#f1-classes"); q.wait_for_timeout(500); card(q, "c|guerrier"); c1 = st(q); q.evaluate("location.hash='#f2-classes'"); q.wait_for_timeout(600); c2 = st(q)
    check(e1["open"] and not e1["inline"] and e2["gv"] == 1 and e2["title"] == e1["title"] == "狗頭人之塔" and e2["body"] == e1["body"] and not e2["back"] and "伊爾凡古" in e2["gvTitle"]
          and not e3["open"] and c1["open"] and not c1["inline"] and not c2["open"],
          f"W3 phone: a dungeon's boss opens in a pop-up and the dungeon stays; changing floor closes the dungeon and the class ({e2['gvTitle']}, {e3['open']}, {c2['open']})")
    done(q)
    # phone, map tab: from a town marker, same floor moves the map (panel closes); another floor (controlled) opens floor 2's floating map, nothing else moves
    q = wp(390, 844, "#f1-map"); q.evaluate("document.querySelector('.world .town[data-t=\"tob\"]').click()"); q.wait_for_timeout(400); p0 = st(q)
    q.click("#pBody [data-town]"); q.wait_for_timeout(700); p1 = st(q)
    check(p0["open"] and p0["title"] == "起始之鎮" and not p1["open"] and not p1["rwin"] and p1["floor"] == "1F" and p1["world"] != p0["world"],
          f"W3 phone: on the map tab 在地圖上查看 (same floor) closes the panel and moves the map, no floating map ({p1['open']}, {p1['rwin']})")
    q.evaluate("document.querySelector('.world .town[data-t=\"tob\"]').click()"); q.wait_for_timeout(500); p2 = st(q)
    q.evaluate("()=>{const b=document.querySelector('#pBody [data-town]');b.dataset.town='urbus';b.click()}"); q.wait_for_timeout(700); p3 = st(q); pts = q.evaluate(RWPTS)   # controlled set-up
    check(p3["rwin"] and p3["floor"] == "1F" and p3["open"] and p3["title"] == p2["title"] and p3["body"] == p2["body"] and p3["world"] == p2["world"]
          and p3["img"] in ("floor2.jpg", "floor2_jm.jpg") and len(pts) == 1,
          f"W3 phone (controlled set-up): another floor's town opens floor 2's floating map; floor, panel and big map stay ({p3['img']}, {pts})")
    done(q)
    # pop-up and 已收錄 coordinates follow the same rule (owner 2026-12-10, §10-8): phone opens the floating map, nothing switches
    q = wp(390, 844, "#f1-equip"); card(q, "e|1288"); q.click('#pBody [data-goview$="|r|139"]'); q.wait_for_timeout(400)
    q.locator("#gvLayer .gvback:last-child .gvbody [data-rep='1|1537|3525']").first.click(); q.wait_for_timeout(600); g1 = st(q); pts = q.evaluate(RWPTS)
    check(g1["rwin"] and g1["hash"] == "#f1-equip" and g1["gv"] == 0 and len(pts) == 1 and near(pts[0][2:], F1(1537, 3525)), f"W3 phone: a coordinate in a pop-up opens floor 1's floating map at that point; the equipment tab stays ({g1['hash']}, {pts})")
    done(q)
    q = wp(390, 844, "#report"); q.wait_for_timeout(800); f0 = st(q)
    has = q.evaluate("()=>{const a=document.querySelector('#doneL [data-rep]');if(!a)return null;a.click();return a.dataset.rep}"); q.wait_for_timeout(600); g2 = st(q)
    check(has and g2["rwin"] and g2["hash"] == f0["hash"] and g2["floor"] == f0["floor"] and g2["img"].startswith("floor" + has.split("|")[0]),
          f"W3 phone: a coordinate in 已收錄 opens that floor's floating map; the page and floor stay ({has}, {g2['img']})")
    done(q)
    # 4a: 在地圖上查看 in a town pop-up (森靈護符 → 查看配方 → 魔法木碎片 → 起始之鎮, a player path)
    def town3(q):
        q.goto(base + "#f1-equip"); q.wait_for_timeout(500); card(q, "e|1288"); q.click('#pBody [data-goview$="|r|139"]'); q.wait_for_timeout(400)
        q.evaluate("()=>{const ws=document.querySelectorAll('#gvLayer .gvback');[...ws[ws.length-1].querySelectorAll('[data-go]')].find(a=>a.dataset.go==='i|Magic Wood Shard').click()}"); q.wait_for_timeout(400)
        q.evaluate("()=>{const ws=document.querySelectorAll('#gvLayer .gvback');ws[ws.length-1].querySelector('[data-go=\"t|tob\"]').click()}"); q.wait_for_timeout(400)
        return st(q)["gv"]
    q = wp(1280, 900, "#f1-equip"); three = town3(q)
    q.evaluate("()=>{const ws=document.querySelectorAll('#gvLayer .gvback');ws[ws.length-1].querySelector('[data-town]').click()}"); q.wait_for_timeout(600); tw = st(q); pts = q.evaluate(RWPTS)
    check(three == 3 and tw["rwin"] and tw["gv"] == 0 and "X 1800 · Z 4297" in tw["rwTitle"] and tw["img"] in ("floor1.jpg", "floor1_jm.jpg") and len(pts) == 1 and near(pts[0][2:], F1(1800, 4297)),
          f"W3 4a: 在地圖上查看 in a town pop-up opens floor 1's floating map at the town ({tw['rwTitle']}, {pts})")
    done(q)
    # A-R5: the picture viewer over three pop-ups closes first; the next Esc closes one pop-up; the panel stays
    q = wp(1280, 900, "#f1-equip"); three = town3(q)
    q.evaluate("()=>{const ws=document.querySelectorAll('#gvLayer .gvback');ws[ws.length-1].querySelector('[data-under]').click()}"); q.wait_for_timeout(2500)
    q.evaluate("document.querySelector('#gvLayer .underfig a[data-imgzoom]').click()"); q.wait_for_timeout(400)
    z0 = q.evaluate("!!document.querySelector('.imgzoom')"); pt = st(q)["title"]
    q.keyboard.press("Escape"); q.wait_for_timeout(200); z1 = [q.evaluate("!!document.querySelector('.imgzoom')"), st(q)["gv"], st(q)["title"]]
    q.keyboard.press("Escape"); q.wait_for_timeout(200); z2 = [st(q)["gv"], st(q)["title"]]
    check(three == 3 and z0 and z1 == [False, 3, pt] and z2 == [2, pt], f"W3 Esc: the picture over 3 pop-ups closes first, the next Esc closes one pop-up; the panel stays ({three}, {z1}, {z2})")
    done(q)
    # 4b-4d desktop: class equipment window
    q = wp(1280, 900, "#f1-classes"); c0 = st(q); q.click("#pBody [data-eqcls]"); q.wait_for_timeout(400)
    q.click('#cwBody [data-cwe="2475"]'); q.wait_for_timeout(300)
    q.click("#cwBody [data-rep]"); q.wait_for_timeout(500); c4b = st(q); p4b = q.evaluate(RWPTS)
    q.click("#rwX"); q.click("#cwBody [data-go^='n|']"); q.wait_for_timeout(400); c4c = st(q)
    q.evaluate("document.querySelectorAll('.gvx').forEach(x=>x.click())"); q.click("#cwBack"); q.wait_for_timeout(200)
    q.click('#cwBody [data-cwe="2476"]'); q.wait_for_timeout(300)
    q.click("#cwBody [data-imap]"); q.wait_for_timeout(600); c4d = st(q); p4d = q.evaluate(RWPTS); q.click("#rwX")
    q.goto(base + "#f1-equip"); q.wait_for_timeout(500); card(q, "e|2476"); q.click("#pBody [data-imap]"); q.wait_for_timeout(600); p4d_ref = q.evaluate(RWPTS)
    check(c4b["rwin"] and c4b["rwTitle"].startswith("Ring of the Boar・") and "X 1778 · Z 3530" in c4b["rwTitle"] and c4b["img"] in ("floor1.jpg", "floor1_jm.jpg")
          and len(p4b) == 1 and near(p4b[0][2:], F1(1778, 3530)) and c4b["view"] == "classes" and c4b["title"] == c0["title"],
          f"W3 4b: a coordinate in the class equipment window opens floor 1's floating map at that point, titled with the item; the class page stays ({c4b['rwTitle']})")
    check(c4c["gv"] == 1 and "Corrupted Boar Accessories" in c4c["gvBody"] and c4c["inline"] and c4c["title"] == c0["title"] and c4c["body"] == c0["body"],
          f"W3 4c: an NPC link in the class equipment window opens that NPC in a pop-up; the class page keeps its content ({c4c['gvTitle']} / {c4c['title']})")
    check(c4d["rwin"] and c4d["rwTitle"].endswith("・取得地點") and p4d and same_pts(p4d, p4d_ref),
          f"W3 4d: 查看取得地點 in the class equipment window shows the same numbered points as on the equipment tab ({c4d['rwTitle']}, {len(p4d)} points)")
    done(q)
    # B-R2: recipe links and buttons pick the recipe of their own floor; same-name buttons on different floors say the floor
    q = wp(1280, 900, "#f3-npcs")
    RD = "r=>{const x=document.createElement('div');x.innerHTML=window.__detail('r',r);return x.textContent.replace(/\\s+/g,' ')}"
    rr = q.evaluate("""RD=>{const f=eval(RD);const d=document.createElement('div');d.innerHTML=window.__detail('n','n3_0');
      return [...d.querySelectorAll('[data-go^="r|"],[data-goview*="|r|"]')].map(a=>{const r=(a.dataset.go||a.dataset.goview).split('|').pop();const t=f(r);return [r,t.slice(0,2),t.includes('尊弗特')]})}""", RD)
    check(len(rr) == 8 and all(x[1] == "F3" and x[2] for x in rr), f"W3 B-R2: all 8 recipe links of the floor-3 Alchemist open floor-3 recipes made near 尊弗特 ({rr})")
    # D6 (replaces PR #5's 「（第 N 層）」 labels, spec v7 B8/B10b): one button per product; on floor 3 it opens the floor-3 row r|162;
    # the craft section lists every floor's row, current floor first, each with its floor
    q.goto(base + "#f3-props"); q.wait_for_timeout(500); card(q, "p|2464"); item = st(q)["title"]
    BT = "()=>[...document.querySelectorAll('#pBody [data-d6] [data-goview^=\"recipes|r|\"]')].map(b=>[b.textContent.trim(),b.dataset.goview.split('|')[2]])"
    bt = q.evaluate(BT)
    rows = q.evaluate("()=>[...document.querySelectorAll('#pBody [data-d6=\"craft\"] li[data-ri]')].map(li=>[li.dataset.ri,(li.querySelector('.fltag')||{}).textContent||''])")
    old = q.evaluate("()=>[...document.querySelectorAll('#pBody [data-goview^=\"recipes|r|\"]')].filter(b=>/（第 \\d+ 層）/.test(b.textContent)).length")
    check(item == "品質 生命藥水 II" and bt == [["查看配方", "162"]] and rows == [["162", "第 3 層"], ["1", "第 1 層"], ["318", "第 2 層"]] and old == 0,
          f"W3 D6 B8/B10b: {item} on floor 3: one 查看配方 button opens the floor-3 row r|162; the craft list is 162, 1, 318 with floor tags; no 「（第 N 層）」 labels ({bt}; {rows}; {old})")
    q.goto(base + "#f1-equip"); q.wait_for_timeout(500); card(q, "e|1627"); sm = q.evaluate(BT)
    check(sm == [["查看販售地點：Training Lantern", "127"], ["查看販售地點：Training Lantern (2)", "133"]],
          f"W3 D6 B8: e|1627 has two 查看販售地點 buttons told apart by the English name, opening r|127 and r|133 ({sm})")
    # p|2470 / p|2458 have no card on the floor-1 props list (floor filter), so read their panel rendering
    BTD = "k=>{const d=document.createElement('div');d.innerHTML=window.__detail(...k.split('|'));return [...d.querySelectorAll('[data-d6] [data-goview^=\"recipes|r|\"]')].map(b=>[b.textContent.trim(),b.dataset.goview.split('|')[2]])}"
    q.goto(base + "#f1-props"); q.wait_for_timeout(500); b2470 = q.evaluate(BTD, "p|2470"); b2458 = q.evaluate(BTD, "p|2458")
    check(b2470 == [["查看販售地點", "185"]] and len(b2458) == 1 and b2458[0][0] == "查看販售地點",
          f"W3 D6 B8: p|2470 has no 查看配方 and one 查看販售地點 → r|185; p|2458 has one 查看販售地點 ({b2470}; {b2458})")
    # B9: the floor drop-down in the pop-up switches rows in place (same window, same depth) and keeps focus
    card(q, "p|2464"); q.click('#pBody [data-d6] [data-goview="recipes|r|1"]'); q.wait_for_timeout(400)
    GV = """()=>{const ws=document.querySelectorAll('#gvLayer .gvback'),w=ws[ws.length-1],s=w&&w.querySelector('select.rcfl');
      return {n:ws.length,opts:s?[...s.options].map(o=>o.value):null,val:s?s.value:null,badge:(w.querySelector('.num')||{}).textContent||'',
        txt:w.textContent.replace(/\\s+/g,' '),focus:!!(document.activeElement&&document.activeElement.matches('select.rcfl'))}}"""
    g0 = q.evaluate(GV)
    q.locator('#gvLayer .gvback').last.locator('select.rcfl').select_option("3"); q.wait_for_timeout(300); g3 = q.evaluate(GV)
    q.locator('#gvLayer .gvback').last.locator('select.rcfl').select_option("2"); q.wait_for_timeout(300); g2 = q.evaluate(GV)
    q.locator('#gvLayer .gvback').last.locator('select.rcfl').select_option("1"); q.wait_for_timeout(300); g1 = q.evaluate(GV)
    check(g0["n"] == 1 and g0["opts"] == ["1", "2", "3"] and g0["val"] == "1" and g0["badge"].startswith("F1")
          and g3["n"] == 1 and g3["val"] == "3" and g3["badge"].startswith("F3") and "尊弗特" in g3["txt"] and g3["focus"]
          and g2["n"] == 1 and g2["val"] == "2" and g2["badge"].startswith("F2") and g1["n"] == 1 and g1["val"] == "1" and g1["badge"].startswith("F1") and g1["focus"],
          f"W3 D6 B9: r|1's floor drop-down (1, 2, 3; preset 1) switches the same pop-up to floor 3 / 2 / 1 and keeps focus ({[[g['n'], g['val'], g['badge'][:6]] for g in (g0, g3, g2, g1)]})")
    done(q)
    # B17-a: the two floor-3 Consumables Merchants are both listed, with one 位置未確認 line per block
    q = wp(1280, 900, "#f3-recipes")
    ca = q.evaluate("""()=>{const D=document.createElement('div');const blk=(t,i,k)=>{D.innerHTML=window.__detail(t,i);const s=D.querySelector('[data-d6="'+k+'"]');
        return s?{n:[...s.querySelectorAll('[data-go^="n|"]')].map(a=>a.dataset.go),notes:(s.textContent.match(/位置未確認/g)||[]).length,self:[...s.querySelectorAll('.npccand1')].filter(c=>c.querySelector('.selfp')).map(c=>c.querySelector('[data-go]').dataset.go)}:null};
      return {where:blk('r','185','where'),n25:blk('n','n3_25','npccand'),n26:blk('n','n3_26','npccand'),sell:blk('p','2470','sell')}}""")
    check(ca["where"] and ca["where"]["n"] == ["n|n3_25", "n|n3_26"] and ca["where"]["notes"] == 1
          and ca["n25"]["n"] == ["n|n3_25", "n|n3_26"] and ca["n25"]["notes"] == 1 and ca["n25"]["self"] == ["n|n3_25"]
          and ca["n26"]["self"] == ["n|n3_26"] and ca["n26"]["notes"] == 1 and ca["sell"]["notes"] == 1 and set(ca["sell"]["n"]) == {"n|n3_25", "n|n3_26"},
          f"W3 D6 B17-a: r|185's 在哪裡買, both Consumables Merchant panels and p|2470's sell list name both candidates with one 位置未確認 line; each NPC panel marks itself ({ca})")
    done(q)
    # C-R1: official Chinese names find exactly the matching list rows, and the same NPCs as the map markers (fresh search and after another search)
    def zl(q):
        return q.evaluate("""()=>({rows:[...document.querySelectorAll('#zlist .zrow')].filter(r=>!r.hidden&&r.offsetParent).map(r=>(r.dataset.tp||r.textContent).trim().split(' ')[0]).sort(),
          npcs:[...document.querySelectorAll('.world .npc')].filter(e=>!e.classList.contains('shide')&&e.offsetParent).map(e=>e.dataset.n).sort(),
          towns:[...document.querySelectorAll('.world .town[data-t]')].filter(e=>!e.classList.contains('shide')&&e.offsetParent).map(e=>e.dataset.t).sort()})""")
    # English search is outside C-R1 and must stay as on the base (2038edfa): the list shows 2 rows, the map also lights 結晶學家 (n1_1, its NPC type is alchemist)
    EN_BASE = {"rows": ["淨化煉金術士", "煉金術士"], "npcs": ["n1_0", "n1_1", "n1_38"], "towns": []}
    EXP = {"起始之鎮": {"rows": ["蓋爾多拉克地下城守衛-起始之鎮", "起始之鎮", "起始之鎮-工具"], "npcs": ["n1_30", "n1_45"], "towns": ["tob"]},
           "煉金術士": {"rows": ["淨化煉金術士", "煉金術士"], "npcs": ["n1_0", "n1_38"], "towns": []}}
    got = {}
    for term in EXP:
        q = wp(1280, 900, "#f1-map"); q.wait_for_timeout(1000)   # let the map finish loading first: the sequential-search bug (f949059a) only shows on a fully loaded map
        q.fill("#q", term); q.wait_for_timeout(900); got[term] = zl(q)
        if term == "起始之鎮":
            q.fill("#q", "阿爾巴爾"); q.wait_for_timeout(900); got["boss"] = q.evaluate("()=>[...document.querySelectorAll('#zlist .zrow')].filter(r=>!r.hidden&&r.offsetParent).map(r=>r.textContent.trim().slice(0,6))")
            q.fill("#q", "Alchemist"); q.wait_for_timeout(900); got["en"] = zl(q)
        done(q)
    # sequential search on a fresh, fully loaded map: 煉金術士 first (it does not draw 起始之鎮-工具), then 起始之鎮 (f949059a; before it the list and the map lost n1_30)
    q = wp(1280, 900, "#f1-map"); q.wait_for_timeout(1000); q.fill("#q", "煉金術士"); q.wait_for_timeout(900); q.fill("#q", "起始之鎮"); q.wait_for_timeout(900); got["seq"] = zl(q); done(q)
    check(got["起始之鎮"] == EXP["起始之鎮"] and got["seq"] == EXP["起始之鎮"] and got["煉金術士"] == EXP["煉金術士"]
          and got["boss"] == ["阿爾巴爾首領"] and got["en"] == EN_BASE,
          f"W3 C-R1: map list rows found by official Chinese names, the same as the map markers (起始之鎮: town + 2 NPCs, also after another search; 煉金術士 2 + markers n1_0 n1_38; boss 阿爾巴爾; English same as the base) ({got})")
    # A-R1: no duplicate ids; the five desktop codex tabs copy names, numbers, links and the current tab of #codexTabs (also after changing floor)
    for w, h in [(1280, 900), (390, 844)]:
        q = wp(w, h, "#f1-equip"); raf(q)
        dup = q.evaluate("()=>{const c={};document.querySelectorAll('[id]').forEach(e=>c[e.id]=(c[e.id]||0)+1);return Object.keys(c).filter(k=>c[k]>1)}")
        vt = []
        for hh in ("#f1-monsters", "#f1-equip", "#f1-items", "#f1-props", "#f1-npcs", "#f2-equip", "#f3-props"):
            q.evaluate(f"location.hash='{hh}'"); q.wait_for_timeout(400); raf(q)
            vt.append(q.evaluate("""()=>{const src=[...document.querySelectorAll('#codexTabs a')].map(a=>[a.textContent,a.getAttribute('href'),a.dataset.v]);
              const v=document.querySelector('.view:not([hidden]) .vtabs');if(!v)return 'no-vtabs';const cp=[...v.querySelectorAll('a')].map(a=>[a.textContent,a.getAttribute('href'),a.dataset.v]);
              const cur=v.querySelector('a[aria-current="page"]');return JSON.stringify(src)===JSON.stringify(cp)&&!!cur&&cur.dataset.v===document.body.dataset.view}"""))
        check(not dup and (w < 821 or all(x is True for x in vt)), f"W3 A-R1 ({w}px): no duplicate ids; the five desktop codex tabs copy #codexTabs, also on floors 2 and 3 ({dup}, {vt})")
        done(q)
    # A-R6: phone 更多篩選 counts against each filter's default
    q = wp(390, 844, "#f1-equip"); raf(q)
    fb = lambda: q.evaluate("document.querySelector('.view:not([hidden]) .fbar [data-t=\"fopen\"]').textContent")
    e0 = fb(); q.click('.view:not([hidden]) .fbar [data-t="fopen"]'); q.wait_for_timeout(200)
    q.click('#fEqFl .chip[data-v="all"]'); raf(q); e1 = fb(); q.click('#fEqFl .chip[data-v="here"]'); raf(q); e2 = fb()
    q.click('#fEqFl .chip[data-v="all"]'); raf(q); q.evaluate("location.hash='#f2-equip'"); q.wait_for_timeout(500); raf(q)
    e3 = [fb(), q.evaluate("document.querySelector('#fEqFl .chip[aria-pressed=\"true\"]').dataset.v")]
    q.goto(base + "#f1-props"); q.wait_for_timeout(500); raf(q); e4 = fb()
    q.goto(base + "#f1-quests"); q.wait_for_timeout(500); raf(q); q.evaluate("document.querySelector('#fQKind .chip[data-v=\"side\"]').click()"); raf(q); e5 = fb()
    check("已調整" not in e0 and "已調整 1 項" in e1 and "已調整" not in e2 and e3 == [e3[0], "all"] and "已調整 1 項" in e3[0] and "已調整" not in e4 and "已調整" not in e5,
          f"W3 A-R6 phone: 更多篩選 counts against each filter's default (here→all→here = 0→1→0; all is kept on floor 2 and still counts; props; quest kind) ({e0}|{e1}|{e2}|{e3}|{e4}|{e5})")
    done(q)
    # D-R5: 關於本站's 協作區 link keeps the floor (floor 1 keeps #report); the form is filled with that floor
    import re as _re
    out = {}
    for f in (1, 2):
        q = wp(1280, 900, f"#f{f}-about" if f > 1 else "#about")
        hrefv = q.evaluate("[...document.querySelectorAll('#view-about a')].find(x=>x.textContent==='協作區').getAttribute('href')")
        q.evaluate("[...document.querySelectorAll('#view-about a')].find(x=>x.textContent==='協作區').click()"); q.wait_for_timeout(600); ab = st(q)
        ent = _re.findall(r"entry\.\d+=(\d+)", q.evaluate("decodeURIComponent((document.getElementById('formGo')||{}).href||'')"))
        out[f] = (hrefv, ab["hash"], ab["floor"], ent); done(q)
    check(out[1] == ("#report", "#report", "1F", ["1"] * 4) and out[2] == ("#f2-report", "#f2-report", "2F", ["2"] * 4),
          f"W3 D-R5: 關於本站 → 協作區 keeps the floor and the form is filled with it ({out})")
    # touch (phone with a touch screen): the floating map opens from a tap, drags, zooms with its buttons, closes, and the panel / class window still work
    q = wp(390, 844, "#f1-equip", touch=True)
    q.tap('.card[data-key="e|1760"]'); q.wait_for_timeout(400); q.tap("#pBody [data-rep='1|1787|4179']"); q.wait_for_timeout(700)
    vb = lambda: [float(v) for v in q.evaluate("document.getElementById('rwSvg').getAttribute('viewBox')").split()]
    v0 = vb(); box = q.locator("#rwSvg").bounding_box(); cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    cdp = q.context.new_cdp_session(q)
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": cx, "y": cy}]})
    for i in range(1, 9): cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": cx - 12 * i, "y": cy - 8 * i}]})
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); q.wait_for_timeout(300); v1 = vb()
    q.tap("#rwIn"); q.wait_for_timeout(300); v2 = vb(); q.tap("#rwOut"); q.wait_for_timeout(300); v3 = vb()
    q.tap("#rwX"); q.wait_for_timeout(300); closed = q.evaluate("document.getElementById('rwin').hidden")
    q.tap("#pBody [data-go='n|n1_0']") if q.locator("#pBody [data-go='n|n1_0']").count() else q.tap("#pBody [data-go^='n|']"); q.wait_for_timeout(400); tp = st(q)
    check(v1[0] > v0[0] and v1[1] > v0[1] and abs(v1[2] - v0[2]) < 1e-6 and v2[2] < v1[2] and v3[2] > v2[2] and closed and tp["gv"] == 1 and tp["open"],
          f"W3 touch (390, touch screen): tap opens the floating map; a finger drag pans it, + / − zoom, ✕ closes; the panel then still opens a pop-up ({v0[:3]} -> {v1[:3]} -> {v2[2]:.0f} -> {v3[2]:.0f})")
    done(q)
    q = wp(390, 844, "#f1-classes", touch=True)
    q.tap('.card[data-key="c|guerrier"]'); q.wait_for_timeout(400); q.tap("#pBody [data-eqcls]"); q.wait_for_timeout(400)
    q.locator('#cwBody [data-cwe="2475"]').scroll_into_view_if_needed(); q.tap('#cwBody [data-cwe="2475"]'); q.wait_for_timeout(300)
    q.tap("#cwBody [data-rep]"); q.wait_for_timeout(600); t1 = st(q); p1 = q.evaluate(RWPTS)
    q.tap("#rwX"); q.wait_for_timeout(300); q.tap("#cwBack"); q.wait_for_timeout(300)
    back = q.evaluate("!document.getElementById('cwin').hidden&&document.querySelectorAll('#cwBody [data-cwe]').length>0")
    check(t1["rwin"] and t1["view"] == "classes" and "X 1778 · Z 3530" in t1["rwTitle"] and len(p1) == 1 and near(p1[0][2:], F1(1778, 3530)) and back,
          f"W3 4b touch (390): tapping the coordinate in the class equipment window opens the floating map at the point; after ✕ the window still works ({t1['rwTitle']}, {back})")
    done(q)
    # W3 §9: every tab loads on both widths (npcs, dungeons, about, changelog, feedback were not in the first loop): right view and floor, no horizontal scroll
    bad = []
    for w, h in [(1280, 900), (390, 844)]:
        q = wp(w, h, "#map")
        for f in (1, 2, 3):
            for v in ("npcs", "dungeons", "about", "changelog", "feedback"):
                q.goto(f"{base}#f{f}-{v}"); q.wait_for_timeout(250)
                r = q.evaluate("()=>[document.body.dataset.view,document.getElementById('flNo').textContent,document.documentElement.scrollWidth>innerWidth]")
                if r[0] != ("report" if v == "feedback" else v) or r[1] != f"{f}F" or (w < 500 and r[2]): bad.append((w, f, v, r))
        done(q)
    check(not bad, f"W3 §9: npcs, dungeons, about, changelog, feedback load on floors 1-3 at 1280 and 390 with the right tab and floor, no horizontal scroll ({bad})")
    # W3 待辦 2（站長 2026-12-10 選 A）：取得地點在兩層都有座標（小錢袋）時，面板每一層各一張小地圖和按鈕，按鈕開那一層的地圖
    F3 = lambda x, z: ((x + 253) / 1700 * 1000, (z + 79) / 1700 * 1000)    # floor 3: size 1700, x0 -253, z0 -79
    q = wp(1280, 900, "#f3-items"); card(q, "i|Small Purse")
    sp = q.evaluate("()=>({heads:[...document.querySelectorAll('#pBody .imaph')].map(x=>x.textContent),btns:[...document.querySelectorAll('#pBody [data-imap]')].map(b=>[b.textContent,b.dataset.imapf||null]),rnum:[...document.querySelectorAll('#pBody .rnum')].map(x=>x.textContent)})")
    sp_win = {}
    for f in ("1", "3"):
        q.click(f'#pBody [data-imapf="{f}"]'); q.wait_for_timeout(700); sp_win[f] = (st(q), q.evaluate(RWPTS)); q.click("#rwX"); q.wait_for_timeout(200)
    q.evaluate("location.hash='#f3-map'"); q.wait_for_timeout(900); b0 = st(q)
    q.click('#pBody [data-imapf="3"]'); q.wait_for_timeout(700); big3 = q.evaluate(BIGPTS); r3 = q.evaluate("!document.getElementById('rwin').hidden"); b1 = st(q)
    q.click('#pBody [data-imapf="1"]'); q.wait_for_timeout(700); w1 = st(q)   # the big map stays where the floor-3 drawing left it
    done(q)
    a1, p1 = sp_win["1"]; a3, p3 = sp_win["3"]
    check(sp["heads"] == ["F1 第 1 層", "F3 第 3 層"] and sp["btns"] == [["查看第 1 層取得地點", "1"], ["查看第 3 層取得地點", "3"]] and sp["rnum"] == ["1", "2", "3", "1", "2", "3", "4", "5"]
          and a1["rwin"] and a1["img"] in ("floor1.jpg", "floor1_jm.jpg") and a1["rwTitle"] == "小錢袋・取得地點（第 1 層）" and len(p1) == 1 and p1[0][0] == "1–3" and near(p1[0][2:], F1(4156, 3889))
          and a3["rwin"] and a3["img"] in ("floor3.jpg", "floor3_jm.jpg") and a3["rwTitle"] == "小錢袋・取得地點（第 3 層）" and len(p3) == 1 and p3[0][0] == "1–5" and near(p3[0][2:], F3(1138, 844))
          and a1["hash"] == a3["hash"] == "#f3-items" and a1["floor"] == "3F" and a1["body"] == a3["body"]
          and not r3 and len(big3) == 1 and big3[0][0] == "1・2・3・4・5" and near(big3[0][2:], F3(1138, 844))
          and w1["rwin"] and w1["img"] in ("floor1.jpg", "floor1_jm.jpg") and w1["floor"] == "3F" and b1["world"] != b0["world"] and w1["world"] == b1["world"],
          f"W3 item 2 (A): 小錢袋 has a map and a button per floor; each button opens that floor's map at its sources (F1 1–3 at 4156,3889; F3 1–5 at 1138,844); on the floor-3 map the floor-3 one is drawn on the big map, the floor-1 one opens a floating map ({sp}; {p1}; {p3}; {big3})")
    q = wp(1280, 900, "#f1-items"); card(q, "i|Wolf Fur")
    one = q.evaluate("()=>({heads:document.querySelectorAll('#pBody .imaph').length,btns:[...document.querySelectorAll('#pBody [data-imap]')].map(b=>[b.textContent,b.dataset.imapf||null])})"); done(q)
    check(one == {"heads": 0, "btns": [["查看取得地點", None]]}, f"W3 item 2 (A): an item whose sources are on one floor keeps a single map and button, unchanged ({one})")
    # GPT W3 待辦 2、3 審查的非阻擋建議 N01～N03（站長 2026-12-10「做」）
    # N01：右側頂端（待辦 3 之後）：沒有返回鍵、沒有 pdeep；路徑顯示目前這一筆，電腦看得到、手機隱藏；點右側的連結開彈出視窗，路徑不變
    top = {}
    for w, h in [(1280, 900), (390, 844)]:
        q = wp(w, h, "#f1-items"); card(q, "i|Wolf Fur")
        t0 = q.evaluate("()=>({back:!!document.getElementById('pBack'),deep:document.body.classList.contains('pdeep'),crumb:document.getElementById('pCrumb').textContent,vis:getComputedStyle(document.getElementById('pCrumb')).visibility})")
        seq = []
        for k in range(3):
            q.evaluate("k=>[...document.querySelectorAll('#pBody [data-go]')][k].click()", k); q.wait_for_timeout(300)
            seq.append(q.evaluate("()=>[document.querySelectorAll('#gvLayer .gvbox').length,document.getElementById('pCrumb').textContent,document.body.classList.contains('pdeep'),!!document.getElementById('pBack')]"))
            q.evaluate("document.querySelectorAll('.gvx').forEach(x=>x.click())"); q.wait_for_timeout(150)
        top[w] = (t0, seq); done(q)
    check(top[1280][0] == {"back": False, "deep": False, "crumb": "狼皮", "vis": "visible"} and top[390][0] == {"back": False, "deep": False, "crumb": "狼皮", "vis": "hidden"}
          and all(x == [1, "狼皮", False, False] for w in top for x in top[w][1]),
          f"W3 N01: the side panel's top has no back button and no pdeep; the path shows the current entry (visible at 1280, hidden at 390) and stays after opening links in pop-ups ({top})")
    # N02：小錢袋的兩張小地圖：各自的底圖、標記編號和位置（和按鈕開的浮動地圖同一套 0～1000 單位）
    MINI = """()=>[...document.querySelectorAll('#pBody .qmap svg')].map(v=>({img:(v.querySelector('image').getAttribute('href')||'').split('/').pop(),
      pts:[...v.querySelectorAll('g[data-xz]')].map(g=>{const r=g.querySelector('rect');return [g.querySelector('text').textContent,+r.getAttribute('x')+(+r.getAttribute('width'))/2,+r.getAttribute('y')+(+r.getAttribute('height'))/2]})}))"""
    mini = {}
    for w, h in [(1280, 900), (390, 844)]:
        q = wp(w, h, "#f3-items"); card(q, "i|Small Purse"); mini[w] = q.evaluate(MINI)
        mini[str(w) + "btn"] = q.evaluate("()=>[...document.querySelectorAll('#pBody [data-imap]')].map(b=>b.offsetParent!==null)"); done(q)
    def mini_ok(m):
        return (len(m) == 2 and m[0]["img"] in ("floor1.jpg", "floor1_jm.jpg") and m[1]["img"] in ("floor3.jpg", "floor3_jm.jpg")
                and [p[0] for p in m[0]["pts"]] == ["1–3"] and near(m[0]["pts"][0][1:], F1(4156, 3889))
                and [p[0] for p in m[1]["pts"]] == ["1–5"] and near(m[1]["pts"][0][1:], F3(1138, 844)))
    check(mini_ok(mini[1280]) and mini_ok(mini[390]) and mini["1280btn"] == [True, True] and mini["390btn"] == [False, False],
          f"W3 N02: 小錢袋's two small maps show floor 1 (1–3 at 4156,3889) and floor 3 (1–5 at 1138,844), at 1280 and 390; the buttons show on desktop and are hidden on phones ({mini})")
    # N03：彈出視窗裡的小錢袋（受控：把第 3 層煉金術士面板的一個連結改成 i|Small Purse 再點）兩顆按鈕各開那一層；職業可用裝備視窗也用受控案例（目前沒有跨層的裝備）
    q = wp(1280, 900, "#f3-npcs"); card(q, "n|n3_0")
    q.evaluate("()=>{const a=document.querySelector('#pBody [data-go]');a.dataset.go='i|Small Purse';a.click()}"); q.wait_for_timeout(500)   # controlled: open 小錢袋 in a pop-up
    gvb = q.evaluate("()=>[...document.querySelectorAll('#gvLayer .gvback:last-child .gvbody [data-imap]')].map(b=>[b.textContent,b.dataset.imapf||null])")
    p0 = st(q); pv = {}
    for f in ("1", "3"):
        if f == "3":
            q.evaluate("()=>{const a=document.querySelector('#pBody [data-go]');a.dataset.go='i|Small Purse';a.click()}"); q.wait_for_timeout(500)
        q.click(f'#gvLayer .gvback:last-child .gvbody [data-imapf="{f}"]'); q.wait_for_timeout(700); pv[f] = (st(q), q.evaluate(RWPTS)); q.click("#rwX"); q.wait_for_timeout(200)
    done(q)
    q = wp(1280, 900, "#f1-classes"); q.click("#pBody [data-eqcls]"); q.wait_for_timeout(400); q.click('#cwBody [data-cwe="2476"]'); q.wait_for_timeout(300)
    q.evaluate("()=>{const b=document.querySelector('#cwBody [data-imap]');b.dataset.imap='Small Purse';b.dataset.imapf='3';b.click()}"); q.wait_for_timeout(700)   # controlled: no equipment has sources on two floors
    cw = (st(q), q.evaluate(RWPTS), q.evaluate("!document.getElementById('cwin').hidden")); done(q)
    check(gvb == [["查看第 1 層取得地點", "1"], ["查看第 3 層取得地點", "3"]]
          and pv["1"][0]["rwin"] and pv["1"][0]["img"] in ("floor1.jpg", "floor1_jm.jpg") and pv["1"][0]["rwTitle"] == "小錢袋・取得地點（第 1 層）" and [x[0] for x in pv["1"][1]] == ["1–3"] and near(pv["1"][1][0][2:], F1(4156, 3889))
          and pv["3"][0]["rwin"] and pv["3"][0]["img"] in ("floor3.jpg", "floor3_jm.jpg") and pv["3"][0]["rwTitle"] == "小錢袋・取得地點（第 3 層）" and [x[0] for x in pv["3"][1]] == ["1–5"] and near(pv["3"][1][0][2:], F3(1138, 844))
          and all(pv[f][0]["gv"] == 0 and pv[f][0]["open"] and pv[f][0]["title"] == p0["title"] and pv[f][0]["body"] == p0["body"] and pv[f][0]["hash"] == "#f3-npcs" for f in ("1", "3"))   # GPT NB02: both floors
          and cw[0]["rwin"] and cw[0]["img"] in ("floor3.jpg", "floor3_jm.jpg") and cw[0]["rwTitle"] == "小錢袋・取得地點（第 3 層）" and [x[0] for x in cw[1]] == ["1–5"] and near(cw[1][0][2:], F3(1138, 844)) and cw[2] and cw[0]["view"] == "classes",
          f"W3 N03: in a pop-up 小錢袋's two buttons open floor 1 / floor 3 (for both floors: the pop-up closes, the side panel keeps its entry and content, the address stays); in the class equipment window (controlled) the floor-3 button opens floor 3 and the window stays ({gvb}; {pv['1'][1]}; {pv['3'][1]}; {cw[1]})")
    check(not errs, "W3: no page errors in the W3 checks" + ("" if not errs else ": " + errs[0]))

    pg.goto(base + "#f2-report"); pg.wait_for_timeout(400)
    # pause lifted 2026-11-11 (official permission): form and folder buttons usable again, no pause notice
    pz = pg.evaluate("(()=>({href:document.getElementById('formGo').getAttribute('href'),off:document.getElementById('formGo').classList.contains('off'),dir:document.getElementById('jmDir').disabled,note:document.querySelectorAll('.pausenote').length,bar:!!document.getElementById('pauseBar')}))()")
    check(bool(pz["href"]) and not pz["off"] and not pz["dir"] and pz["note"] == 0 and not pz["bar"], f"collab area open again, no pause notice ({pz})")
    b.close()
srv.shutdown()
# 2026-12-02 user「跨日就要有摘要」: every day in changelog.js (today included) must already have its summary
import subprocess
_cs = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "tools", "changelog_sum_check.py")], capture_output=True, text=True)
check(_cs.returncode == 0, "changelog summaries present for every day up to today (" + (_cs.stdout + _cs.stderr).strip() + ")")
# W2-A (spec v6 §5.5, T02=A): data-ui declarations must match tests/ui_keys.json
_ui_cmd = ["node", os.path.join(ROOT, "tests", "ui_keys_test.js"), "--static"]
try:
    _ui = subprocess.run(_ui_cmd, capture_output=True, text=True, cwd=ROOT)
    check(_ui.returncode == 0, "UI keys static check (" + (_ui.stdout + _ui.stderr).strip()[-300:] + ")")
except FileNotFoundError:
    check(False, "UI keys static check needs Node (node not found)")
print("\n" + ("ALL PASSED" if not fails else f"{len(fails)} FAILED"))
sys.exit(1 if fails else 0)
