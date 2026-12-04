"""v15.1.1 adaptation (GPT 2026-12-03): the same cases on v15.1.0's own flow. The page's job id (window.__jmFix.job) replaces
the old batch field; every wait ends on the page's own terminal phase (window.__jmFixState.phase: ready / ask / idle /
error), and a second pick of the same mp in one browser meets the job record: the test records the view and the prompt and
presses the button that fits the fixture (「開始新的修復」 for an unplaced batch that the case means to analyse again).
Added: the checklist's waypoint line (built with the page's own jmFixChecklist), the restore view inside the check, the
stale note's analysis time, and that 「每個分流都會加上」 is gone.
v15.1.1 r3 (GPT M1): case W runs real WaypointData.dat files through the page (pick, analyse, download): one folder gets a
map and waypoints, two get waypoints only; the checklist's folders, floors and file paths equal the zip, and each
「補 N 個」 equals the points actually added (read back here, death and temp points never shared, old points unchanged).

Original scope: the 「修復分流地圖」 tool's operation flow (GPT W4 flow review of c84652f, item 4): selecting again while a run is
not finished, runs finishing out of order, quick reselection, unexpected failures in each stage, and reselecting while a
download is being zipped. Everything goes through the page's own folder input and download buttons.

Usage (repo root): python3 tests/jm_fix_flow_test.py   (prints ALL PASSED, exits 1 on failure)
Delays and faults are injected by the test only (an init script that wraps createImageBitmap, getImageData, toBlob and
Blob.arrayBuffer, and a network route); the page has no test switches for them.
Two fake "mp" folders, both floor 3 cut from the site's floor-3 explored map: batch A (folders Triggers_aaaa…) and batch B
(folders Triggers_bbbb…), so every result, button and zip entry tells which batch it came from.
Success, whichever policy the page uses (refuse the second selection, or let the newest one replace the old run):
- the final result text, the download buttons, window.__jmFix and the downloaded zip all belong to one batch, and that
  batch is the running one if the second selection never started, or the newest one if it did
- an unexpected failure ends the "正在…" state, leaves no download button, lets the folder be chosen again, and the next
  run succeeds
- a download started for an old result never lands after a newer result is shown, unless its file name tells the batch
"""
import functools, http.server, io, os, re, shutil, sys, tempfile, threading, time, zipfile
from PIL import Image
from playwright.sync_api import sync_playwright, Error as PWError

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []


def check(c, msg):
    print(("ok   " if c else "FAIL ") + msg)
    if not c:
        fails.append(msg)


def fl3():
    full, x0, z0 = 1792, -253, -79
    c = Image.new("RGB", (full, full))
    d = os.path.join(ROOT, "tiles", "f3jm", "3")
    for n in os.listdir(d):
        a, b = map(int, n[:-4].split("_"))
        c.paste(Image.open(os.path.join(d, n)), (a * 256, b * 256))
    m = Image.open(os.path.join(ROOT, "tiles", "f3jm", "explored.png")).convert("L")
    mx0, mz0 = x0 // 16, z0 // 16

    def expl(rx, rz):
        return sum(1 for cz in range(rz * 32, rz * 32 + 32) for cx in range(rx * 32, rx * 32 + 32)
                   if 0 <= cx - mx0 < m.width and 0 <= cz - mz0 < m.height and m.getpixel((cx - mx0, cz - mz0)))

    def cut(rx, rz, box=None):
        im = c.crop((rx * 512 - x0, rz * 512 - z0, rx * 512 - x0 + 512, rz * 512 - z0 + 512)).convert("RGBA")
        if box:
            keep = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
            keep.paste(im.crop(box), box[:2])
            im = keep
        return im
    return cut, expl


INIT = r"""
(()=>{
  const W=window; W.__hold={}; W.__gate={}; W.__inj={}; W.__rej=[]; W.__outLog=[]; W.__dlLog=[];
  W.__gateWait=k=>W.__gate[k]||(W.__gate[k]=new Promise(r=>{W.__gate[k+"_go"]=r}));
  W.__release=k=>{W.__hold[k]=false;W.__gateWait(k);W.__gate[k+"_go"]()};
  W.addEventListener("unhandledrejection",e=>W.__rej.push(String(e.reason&&e.reason.message||e.reason)));
  const cib=W.createImageBitmap.bind(W);
  W.createImageBitmap=async function(src,...a){const p=src&&src.webkitRelativePath||"";
    for(const k of ["A","B"])if(W.__hold[k]&&p.startsWith("mp"+k+"/"))await W.__gateWait(k);
    return cib(src,...a)};
  const gid=CanvasRenderingContext2D.prototype.getImageData;
  CanvasRenderingContext2D.prototype.getImageData=function(x,y,w,h,...a){
    if(W.__inj.detect&&w===130&&h===130){W.__inj.detect=false;throw new Error("injected: detect")}
    return gid.call(this,x,y,w,h,...a)};
  const tb=HTMLCanvasElement.prototype.toBlob;
  HTMLCanvasElement.prototype.toBlob=function(...a){
    if(W.__inj.output&&this.width===512){W.__inj.output=false;throw new Error("injected: output")}
    return tb.apply(this,a)};
  const ab=Blob.prototype.arrayBuffer;
  Blob.prototype.arrayBuffer=async function(){
    W.__abCalls=(W.__abCalls||0)+1;
    if(W.__hold.Z)await W.__gateWait("Z");
    if(W.__inj.zipFail){W.__inj.zipFail=false;throw new Error("injected: zip")}
    return ab.call(this)};
  const watch=()=>{const o=document.getElementById("jmFixOut");if(!o){setTimeout(watch,50);return}
    new MutationObserver(()=>W.__outLog.push(o.innerText)).observe(o,{childList:true,subtree:true,characterData:true})};
  W.addEventListener("DOMContentLoaded",watch);
})();
"""


# JourneyMap 6 WaypointData.dat (uncompressed NBT), written and read here independently of the page (same as jm_fix_test.py)
import struct


def nstr(t):
    b = t.encode("utf-8") if isinstance(t, str) else t
    return struct.pack(">H", len(b)) + b


def ntag(t, name, payload):
    return bytes([t]) + nstr(name) + payload


def ncomp(*kids):
    return b"".join(kids) + b"\0"


def wp_point(guid, name, xyz, group, color=-12884949):
    pos = ncomp(ntag(3, "x", struct.pack(">i", xyz[0])), ntag(3, "y", struct.pack(">i", xyz[1])), ntag(3, "z", struct.pack(">i", xyz[2])),
                ntag(8, "dimension", nstr("minecraft:overworld")))
    return ntag(10, guid, ncomp(ntag(10, "settings", ncomp(ntag(1, "enable", b"\1"))), ntag(3, "color", struct.pack(">i", color)),
                                ntag(10, "pos", pos), ntag(8, "groupId", nstr(group)), ntag(8, "name", nstr(name)), ntag(8, "guid", nstr(guid)),
                                ntag(9, "dimensions", b"\x08" + struct.pack(">i", 1) + nstr("minecraft:overworld"))))


def wp_group(guid, name):
    return ntag(10, guid, ncomp(ntag(8, "name", nstr(name)), ntag(8, "guid", nstr(guid)), ntag(8, "modId", nstr("journeymap"))))


BUILTIN = [wp_group(g, n) for g, n in (("journeymap_all", "全部"), ("journeymap_death", "死亡"), ("journeymap_temp", "暫存"), ("journeymap_default", "預設"))]


def wp_file(points):
    kids = [ntag(10, "groups", ncomp(*BUILTIN))]
    if points:
        kids.append(ntag(10, "waypoints", ncomp(*points)))
    return b"\x0a" + nstr("") + ncomp(*kids)


def nkids(b, p):
    out = []
    while True:
        t = b[p]
        if t == 0:
            return out, p + 1
        a = p
        n = struct.unpack(">H", b[p + 1:p + 3])[0]
        name = b[p + 3:p + 3 + n]
        p = nskip(b, t, p + 3 + n)
        out.append((name, t, a, p))


def nskip(b, t, p):
    if t in (1, 2, 3, 4, 5, 6):
        return p + {1: 1, 2: 2, 3: 4, 4: 8, 5: 4, 6: 8}[t]
    if t == 8:
        return p + 2 + struct.unpack(">H", b[p:p + 2])[0]
    if t == 9:
        et, n = b[p], struct.unpack(">i", b[p + 1:p + 5])[0]
        p += 5
        for _ in range(n):
            p = nskip(b, et, p)
        return p
    if t == 10:
        return nkids(b, p)[1]
    raise ValueError(t)


def wp_read(b):
    assert b[:3] == b"\x0a\0\0"
    top, end = nkids(b, 3)
    assert end == len(b)
    return {name.decode(): {k: b[x:y] for k, _, x, y in nkids(b, a + 3 + len(name))[0]} for name, t, a, e in top}


def batch_of(labels):
    s = {("A" if "aaaa" in l else "B" if "bbbb" in l else "?") for l in labels}
    return s.pop() if len(s) == 1 else ("none" if not s else "mixed")


tmp = tempfile.mkdtemp()
try:
    cut, expl = fl3()
    regs = [tuple(r) for _, *r in sorted(((expl(rx, rz), rx, rz) for rx in range(-1, 3) for rz in range(-1, 4) if (rx, rz) != (0, -1)), reverse=True)[:3]]
    R1, R2, R3 = regs
    T = 1_790_000_000

    def put(root, folder, rel, im, t):
        p = os.path.join(root, folder, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        im.save(p)
        os.utime(p, (t, t))

    D = "overworld/day/%d,%d.png"
    mpA, mpB = os.path.join(tmp, "mpA"), os.path.join(tmp, "mpB")
    A1, A2 = "Triggers_aaaa0001~a1", "Triggers_aaaa0002~a2"
    A3 = "Triggers_aaaa0003~a3"   # already has everything the others have: gets nothing, must not be on the checklist
    B1, B2, B3, B4 = "Triggers_bbbb0001~b1", "Triggers_bbbb0002~b2", "Triggers_bbbb0003~b3", "Triggers_bbbb0004~b4"
    put(mpA, A1, D % R1, cut(*R1), T)
    put(mpA, A1, D % R2, cut(*R2, (0, 0, 256, 512)), T)
    put(mpA, A2, D % R2, cut(*R2), T + 100)
    put(mpA, A2, "overworld/night/%d,%d.png" % R2, cut(*R2), T + 100)
    put(mpA, A3, D % R1, cut(*R1), T + 50)
    put(mpA, A3, D % R2, cut(*R2), T + 150)
    put(mpA, A3, "overworld/night/%d,%d.png" % R2, cut(*R2), T + 150)
    put(mpB, B1, D % R3, cut(*R3), T)
    put(mpB, B2, D % R3, cut(*R3, (0, 0, 512, 256)), T + 100)
    put(mpB, B3, D % R1, cut(*R1), T + 200)
    put(mpB, B3, D % R3, cut(*R3, (0, 0, 200, 200)), T + 200)
    put(mpB, B4, D % R2, cut(*R2), T + 300)

    # case W: W1 has every map and points p1 + death + temp; W2 lacks half of R2 and has q1; W3 has every map and no point.
    # Expected: W2 gets R2 (map) and p1; W1 gets q1 only; W3 gets p1 and q1 only. Death and temp points are never shared.
    mpW = os.path.join(tmp, "mpW")
    W1, W2, W3 = "Triggers_wwww0001~w1", "Triggers_wwww0002~w2", "Triggers_wwww0003~w3"
    gp1, gpd, gpt, gq1 = ("44444444-0000-0000-0000-000000000001", "44444444-0000-0000-0000-00000000000d",
                          "44444444-0000-0000-0000-00000000000e", "55555555-0000-0000-0000-000000000001")
    WP = {"p1": wp_point(gp1, "W1 的點", (100, 70, 200), "journeymap_default"),
          "pd": wp_point(gpd, "死亡 00:05:24 12-03-2026", (5, 6, 7), "journeymap_death"),
          "pt": wp_point(gpt, "暫存", (8, 9, 10), "journeymap_temp"),
          "q1": wp_point(gq1, "W2 的點", (300, 71, 400), "journeymap_default")}
    WFW = {W1: wp_file([WP["p1"], WP["pd"], WP["pt"]]), W2: wp_file([WP["q1"]]), W3: wp_file([])}
    put(mpW, W1, D % R1, cut(*R1), T); put(mpW, W1, D % R2, cut(*R2), T)
    put(mpW, W2, D % R1, cut(*R1), T + 100); put(mpW, W2, D % R2, cut(*R2, (0, 0, 256, 512)), T + 100)
    put(mpW, W3, D % R1, cut(*R1), T + 200); put(mpW, W3, D % R2, cut(*R2), T + 200)
    for f, data in WFW.items():
        q = os.path.join(mpW, f, "waypoints", "WaypointData.dat")
        os.makedirs(os.path.dirname(q), exist_ok=True)
        open(q, "wb").write(data)
        os.utime(q, (T + 10, T + 10))
    WANT_ADD = {W1: [gq1], W2: [gp1], W3: [gp1, gq1]}

    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    URL = f"http://127.0.0.1:{srv.server_address[1]}/index.html#jmfix"
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("JMFIX_CHROMIUM") or None)

        def page():
            pg = b.new_page(viewport={"width": 1280, "height": 1400}, accept_downloads=True)
            pg.add_init_script(INIT)
            pg.errs = []
            pg.on("pageerror", lambda e: pg.errs.append(str(e)))
            pg.dls = []
            pg.on("download", lambda d: pg.dls.append(d))
            pg.goto(URL)
            pg.wait_for_selector("#jmFixDir", state="attached")
            pg.wait_for_timeout(300)
            return pg

        def select(pg, path):
            """choose a folder through the page's input; returns how it went (a disabled input refuses)"""
            try:
                pg.set_input_files("#jmFixDir", path, timeout=3000)
                return "selected"
            except PWError as e:
                return "refused: " + str(e).splitlines()[0][:120]

        def settle(pg, quiet=1500, limit=90000):
            """wait until the result area stops changing and shows no "正在" / "找到 … 正在" text"""
            t0, last, since = time.time(), None, time.time()
            while time.time() - t0 < limit / 1000:
                s = pg.evaluate("[document.getElementById('jmFixOut').innerText,document.getElementById('jmFixNote').innerText,document.getElementById('jmFixDl').innerHTML,JSON.stringify(window.__jmFix&&window.__jmFix.names),window.__jmFixState.phase]")
                if s != last:
                    last, since = s, time.time()
                elif time.time() - since > quiet / 1000 and "正在" not in s[0] + s[1] and s[4] not in ("work", "zip"):
                    return True
                pg.wait_for_timeout(200)
            return False

        def state(pg):
            st = pg.evaluate("""()=>{const o=document.getElementById('jmFixOut'),d=document.getElementById('jmFixDl'),i=document.getElementById('jmFixDir');
              return {out:o.innerText,note:document.getElementById('jmFixNote').innerText,btns:d.querySelectorAll('[data-jmfix]').length,   // v15.1.0 also has the audit button
                names:(window.__jmFix&&window.__jmFix.names)||null,parts:(window.__jmFix&&window.__jmFix.parts)||null,job:(window.__jmFix&&window.__jmFix.job)||null,phase:window.__jmFixState.phase,refused:window.__jmFixState.refused,
                view:(window.__jmFixCheck&&window.__jmFixCheck.view)||null,ck:window.__jmFixCheck||null,how:(window.__jmFix&&window.__jmFix.how)||null,inputDisabled:i.disabled,log:window.__outLog.slice(),rej:window.__rej.slice()}}""")
            st["outBatch"] = batch_of(re.findall(r"Triggers_(?:aaaa|bbbb)\d{4}~\w\d", st["out"]))
            st["nameBatch"] = batch_of([n.split("/")[0] for n in st["names"]]) if st["names"] else "none"
            st["bStarted"] = any("找到 4 個" in t or "bbbb" in t for t in st["log"])   # batch A has 3 folders, B has 4
            return st

        def download(pg, i=0, wait=True):
            n = len(pg.dls)
            pg.locator("#jmFixDl button").nth(i).click()
            if wait:
                t0 = time.time()
                while len(pg.dls) == n and time.time() - t0 < 30:
                    pg.wait_for_timeout(100)
            return pg.dls[n] if len(pg.dls) > n else None

        def zip_batch(d):
            path = d.path()
            names = zipfile.ZipFile(path).namelist()
            return batch_of([x.split("/")[0] for x in names]), d.suggested_filename, names

        asks = []

        def press(pg, key):
            pg.click(f"#jmFixOut [data-jmc='{key}']")
            return settle(pg)

        def pick(pg, path, expect=None):
            """select; when the browser holds a job for these folders (expect = its id) the page must ask about exactly that
            job, with a view that fits its fingerprint and pack states (notyet: fp same and no pack placed; diff: fp few or
            diff), and 「開始新的修復」 must start a new job from it (how = {from: expect, why: new}). expect None: no ask."""
            how = select(pg, path); settle(pg)
            st = state(pg)
            if expect is None:
                check(st["phase"] != "ask", f"pick: no job record for these folders in this browser, so no ask: {st['phase']} {st['view']}")
                return how
            ck = st["ck"] or {}
            asks.append((st["view"], st["out"][:200], ck.get("fp")))
            print(f"  [ask] view={st['view']} fp={ck.get('fp')} job={ck.get('job')} prompt: " + st["out"].replace("\n", " | ")[:200])
            fits = (st["view"] == "notyet" and ck.get("fp") == "same" and all(x["state"] == "not" for x in ck.get("packs") or [{"state": "?"}])) or \
                   (st["view"] == "diff" and ck.get("fp") in ("few", "diff"))
            check(st["phase"] == "ask" and ck.get("job") == expect and expect in st["out"] and fits,
                  f"pick: the page asks about the last job {expect} with a view that fits fp and packs: {st['phase']} {st['view']} fp {ck.get('fp')} job {ck.get('job')}")
            if st["phase"] == "ask" and pg.locator("#jmFixOut [data-jmc='new']").count():
                press(pg, "new")
                st2 = state(pg)
                check(st2["phase"] == "ready" and st2["job"] and st2["job"] != expect and (st2["how"] or {}).get("from") == expect and (st2["how"] or {}).get("why") == "new",
                      f"pick: 開始新的修復 starts a new job from {expect}: {st2['phase']} job {st2['job']} how {st2['how']}")
            return how

        def report(tag, st, extra=""):
            print(f"  [{tag}] phase={st['phase']} view={st['view']} job={st['job']} refused={st['refused']} input={'disabled' if st['inputDisabled'] else 'enabled'} outBatch={st['outBatch']} nameBatch={st['nameBatch']} "
                  f"btns={st['btns']} bStarted={st['bStarted']} rej={st['rej']} {extra}")
            print(f"  [{tag}] out: " + st["out"].replace("\n", " | ")[:300])
            print(f"  [{tag}] note: " + st["note"].replace("\n", " | ")[:300])

        def consistent(st, policy_batch):
            return st["outBatch"] == st["nameBatch"] == policy_batch and st["btns"] == len(st["parts"] or [])

        # ---- baseline: each batch alone
        pg = page()
        select(pg, mpA); settle(pg); sA = state(pg)
        select(pg, mpB); settle(pg); sB = state(pg)
        report("baseline A", sA); report("baseline B", sB)
        check(sA["nameBatch"] == "A" and sA["names"] and sB["nameBatch"] == "B" and sB["names"], f"baseline: each batch alone gives its own output (A {len(sA['names'] or [])}, B {len(sB['names'] or [])})")
        check(not any(n.startswith(A3 + "/") for n in sA["names"] or []), "baseline: a folder that already has everything gets nothing")
        # item 2: every result has its own job id, shown in the note and in the zip's name, unique even within one second
        # (continued flow: mpA's job is recorded in this browser, so picking mpA again asks first; 開始新的修復 analyses again)
        pick(pg, mpA, expect=sA["job"]); sA2 = state(pg)
        ids = [sA["job"], sB["job"], sA2["job"]]
        check(all(ids) and len(set(ids)) == 3, f"item 2: every analysis gets its own batch id: {ids}")
        check(bool(sA2["job"]) and sA2["job"] in sA2["note"], f"item 2: the note shows the batch id: {sA2['note'][:120]!r}")
        check("開始分析的結果" in sA2["note"] and re.search(r"\d\d:\d\d:\d\d", sA2["note"]) is not None, f"item 2: the note says when the batch was analysed: {sA2['note'][:200]!r}")
        check("整張取代" in sA2["note"] and "重新" in sA2["note"], f"item 2: the note says the zip replaces whole images and to analyse again when stale: {sA2['note'][:200]!r}")
        d = download(pg); zb = zip_batch(d) if d else (None, None, [])
        check(bool(sA2["job"]) and sA2["job"] in (zb[1] or ""), f"item 2: the zip's file name carries the batch id: {zb[1]} / {sA2['job']}")
        # item 3: the verification list is exactly what the zip holds, by folder, square and layer
        lst = pg.evaluate("""()=>{const d=document.querySelector('#jmFix details.jmcheck');if(!d)return null;
            return {names:[...d.querySelectorAll('[data-jmnames]')].flatMap(e=>e.dataset.jmnames.split('|')),text:d.textContent}}   // the list is folded: innerText would give only its summary""")
        check(lst is not None and sorted(lst["names"]) == sorted(zb[2]), f"item 3: the verification list matches the zip entry for entry: {None if lst is None else len(lst['names'])} vs {len(zb[2])}")
        check(lst is not None and A3 not in lst["text"] and A1 in lst["text"] and A2 in lst["text"], "item 3: the list names each receiving folder in full, and not a folder that got nothing")
        def rng(rx, rz):
            return f"x {rx * 512}～{rx * 512 + 511}、z {rz * 512}～{rz * 512 + 511}"
        check(lst is not None and rng(*R2) in lst["text"] and rng(*R1) in lst["text"], f"item 3: the list gives each square's world range ({rng(*R2)})")
        check(lst is not None and f"第 3 層・{A1}" in lst["text"] and f"第 3 層・{A2}" in lst["text"], "item 3 (v15.1.1): each folder on the real list carries its floor (第 3 層)")
        check(lst is not None and "地面" in lst["text"] and "夜晚" in lst["text"] and "不代表" in lst["text"], "item 3: the list names the modes and says folders not on it got nothing (not 'already complete')")
        pg.close()

        # item 2, same second: the page clock is frozen, A is analysed twice; the two batches must still differ (note, zip name)
        pg = page()
        pg.clock.set_fixed_time("2026-12-02T14:30:05")
        two = []
        last = None
        for _ in range(2):
            pick(pg, mpA, expect=last); s1 = state(pg); last = s1["job"]
            d = download(pg); two.append((s1["job"], s1["note"], d.suggested_filename if d else None))
        print(f"  [same second] {[(b, f) for b, _, f in two]}")
        check(all(b for b, _, _ in two) and two[0][0] != two[1][0] and all(b in n and b in (f or "") for b, n, f in two)
              and two[0][2] != two[1][2], f"item 2: two analyses in the same second get different batch ids, notes and zip names: {[(b, f) for b, _, f in two]}")
        pg.close()

        # ---- case A3: A not finished, the input forced enabled by the test, then B chosen: the handler itself must refuse
        pg = page()
        pg.evaluate("window.__hold.A=true")
        select(pg, mpA); pg.wait_for_timeout(1500)
        pg.evaluate("document.getElementById('jmFixDir').disabled=false")
        how = select(pg, mpB); pg.wait_for_timeout(3000)
        pg.evaluate("window.__release('A')"); settle(pg)
        st = state(pg); report("A3 end", st, how)
        want = "B" if st["bStarted"] else "A"
        check(st["refused"] >= 1 and not st["bStarted"], f"A3: v15.1.0's own mutex refuses B while A runs (refused {st['refused']}, B started {st['bStarted']})")
        check(how == "selected" and consistent(st, want), f"A3 (input forced enabled, B chosen while A runs): one batch = {want} (B chosen: {how}; B started: {st['bStarted']}; out {st['outBatch']}, names {st['nameBatch']})")
        check(not st["rej"] and not pg.errs, f"A3: no unhandled rejection or page error: {st['rej']} {pg.errs}")
        pg.close()

        # ---- case A1: A not finished, B chosen (A held), B (if it starts) finishes first, then A is released
        pg = page()
        pg.evaluate("window.__hold.A=true")
        select(pg, mpA); pg.wait_for_timeout(1500)
        how = select(pg, mpB)
        pg.wait_for_timeout(4000)
        mid = state(pg)
        pg.evaluate("window.__release('A')"); settle(pg)
        st = state(pg)
        report("A1 mid", mid, how); report("A1 end", st)
        want = "B" if st["bStarted"] else "A"
        check(consistent(st, want), f"A1 (A unfinished, B chosen, B done first): final result/buttons/names are one batch = {want} "
              f"(how B was chosen: {how}; B started: {st['bStarted']}; out {st['outBatch']}, names {st['nameBatch']}, buttons {st['btns']})")
        if st["btns"]:
            d = download(pg); zb = zip_batch(d) if d else (None, None, [])
            check(zb[0] == want, f"A1: the downloaded zip is batch {want}: {zb[0]} {zb[1]}")
        check(not st["rej"] and not pg.errs, f"A1: no unhandled rejection or page error: {st['rej']} {pg.errs}")
        pg.close()

        # ---- case A2: both held, A released first, then B
        pg = page()
        pg.evaluate("window.__hold.A=true;window.__hold.B=true")
        select(pg, mpA); pg.wait_for_timeout(1500)
        how = select(pg, mpB); pg.wait_for_timeout(1500)
        pg.evaluate("window.__release('A')"); settle(pg, limit=20000)
        mid = state(pg)
        pg.evaluate("window.__release('B')"); settle(pg)
        st = state(pg)
        report("A2 mid", mid, how); report("A2 end", st)
        want = "B" if st["bStarted"] else "A"
        check(consistent(st, want), f"A2 (A done first, then B): final result/buttons/names are one batch = {want} (B chosen: {how}; out {st['outBatch']}, names {st['nameBatch']}, buttons {st['btns']})")
        if st["btns"]:
            d = download(pg); zb = zip_batch(d) if d else (None, None, [])
            check(zb[0] == want, f"A2: the downloaded zip is batch {want}: {zb[0]} {zb[1]}")
        check(not st["rej"] and not pg.errs, f"A2: no unhandled rejection or page error: {st['rej']} {pg.errs}")
        pg.close()

        # ---- case B: quick reselection, same data and different data, nothing held
        # v15.1.1 note: the second half (A, then B) meets mpA's job record in this browser, so A stops at its check (ask)
        # and B simply starts after it; that half shows the final result is one batch, not a race. The mutex is A3/A1/A2
        # and the first half.
        pg = page()
        h1 = select(pg, mpA); h2 = select(pg, mpA); settle(pg)
        st = state(pg); report("B same", st, f"{h1} / {h2}")
        check(consistent(st, "A") and st["btns"] == len(sA["parts"] or []), f"B: choosing the same folder twice quickly gives one result, {st['btns']} button(s), no duplicates")
        h1 = select(pg, mpA); h2 = select(pg, mpB); settle(pg)
        st = state(pg); report("B diff", st, f"{h1} / {h2}")
        want = "B" if h2 == "selected" and st["bStarted"] else "A"
        check(consistent(st, want), f"B: choosing A then B quickly ends as one batch = {want} (out {st['outBatch']}, names {st['nameBatch']}, buttons {st['btns']})")
        check(not st["rej"] and not pg.errs, f"B: no unhandled rejection or page error: {st['rej']} {pg.errs}")
        pg.close()

        # ---- case C: unexpected failures in each stage, then a normal run
        def fault(tag, arm, route=None):
            pg = page()
            if route:
                pg.route(route, lambda r: r.abort())
            pg.evaluate(arm)
            select(pg, mpA); ok = settle(pg, limit=30000)
            st = state(pg); report("C " + tag, st, f"settled={ok}")
            check(ok and "正在" not in st["out"] + st["note"], f"C {tag}: the page leaves the 「正在…」 state: {st['out'][:80]!r} / {st['note'][:80]!r}")
            check(st["btns"] == 0, f"C {tag}: no download button is left after the failure: {st['btns']}")
            check(not st["inputDisabled"], f"C {tag}: the folder can be chosen again")
            check(not st["rej"] and not pg.errs, f"C {tag}: the failure is handled, not an unhandled rejection: {st['rej']} {pg.errs}")
            if route:
                pg.unroute(route)
            select(pg, mpA); settle(pg)
            st2 = state(pg); report("C " + tag + " retry", st2)
            check(consistent(st2, "A") and st2["btns"] >= 1, f"C {tag}: the next normal run succeeds ({st2['nameBatch']}, {st2['btns']} button(s))")
            pg.close()

        fault("reference map", "0", route="**/tiles/f*jm/explored.png*")
        fault("detect", "window.__inj.detect=true")
        fault("output", "window.__inj.output=true")

        # ---- case D: choosing another folder while a download is being zipped; and a zip failure
        pg = page()
        select(pg, mpA); settle(pg); before_sel = state(pg)
        pg.evaluate("window.__hold.Z=true")
        n0 = len(pg.dls)
        download(pg, wait=False); pg.wait_for_timeout(800)
        how = select(pg, mpB); settle(pg)
        before = state(pg)
        pg.evaluate("window.__release('Z')"); pg.wait_for_timeout(2500)
        st = state(pg)
        report("D before release", before, how); report("D after release", st)
        late = pg.dls[n0:]
        lateinfo = [(zip_batch(d)[0], d.suggested_filename) for d in late]
        idA, idNow = before_sel["job"], st["job"]
        names_tell = bool(idA and idNow and idA != idNow and all(idA in fn and idNow not in fn for _, fn in lateinfo) and idNow in st["note"])
        check(st["outBatch"] == st["nameBatch"] and st["note"] == before["note"] and st["btns"] == before["btns"],
              f"D: the old zip finishing does not change the newer result's text or buttons (note {before['note'][:60]!r} -> {st['note'][:60]!r})")
        check(not late or (st["outBatch"] == "A") or names_tell,
              f"D: a zip of the old result does not land after the newer result is shown, unless its name tells the batch: {lateinfo} (now showing {st['outBatch']})")
        check(not st["rej"] and not pg.errs, f"D: no unhandled rejection or page error: {st['rej']} {pg.errs}")
        pg.close()

        # D2: the old zip fails after another folder was chosen: the newer result's note must not change
        pg = page()
        select(pg, mpA); settle(pg)
        pg.evaluate("window.__hold.Z=true;window.__inj.zipFail=true")
        download(pg, wait=False); pg.wait_for_timeout(800)
        how = select(pg, mpB); settle(pg)
        before = state(pg)
        pg.evaluate("window.__release('Z')"); pg.wait_for_timeout(2000)
        st = state(pg)
        report("D2 before release", before, how); report("D2 after release", st)
        check((not st["bStarted"] and "失敗" in st["note"]) or (st["bStarted"] and st["note"] == before["note"]),
              f"D2: an old zip failing does not write over the newer result (B started: {st['bStarted']}; note {before['note'][:50]!r} -> {st['note'][:50]!r})")
        check(not st["rej"] and not pg.errs, f"D2: no unhandled rejection or page error: {st['rej']} {pg.errs}")
        pg.close()

        pg = page()
        select(pg, mpA); settle(pg)
        pg.evaluate("window.__inj.zipFail=true")
        d = download(pg, wait=False); pg.wait_for_timeout(1500)
        st = state(pg); report("D zip fail", st)
        en = pg.evaluate("[...document.querySelectorAll('#jmFixDl button')].every(b=>!b.disabled)")
        check("失敗" in st["note"] and en and len(pg.dls) == 0, f"D: a zip failure is shown and the button works again: {st['note'][:80]!r}")
        check("整張取代" in st["note"] and (st["job"] or "~") in st["note"], f"D: the failure keeps the batch's note (batch id, stale warning): {st['note'][:160]!r}")
        d = download(pg); zb = zip_batch(d) if d else (None, None, [])
        check(zb[0] == "A", f"D: downloading again after the failure succeeds: {zb[0]} {zb[1]}")
        nt = pg.inner_text("#jmFixNote")
        check("失敗" not in nt and "整張取代" in nt, f"D: after a successful retry the note is the batch's note again, without the failure: {nt[:160]!r}")
        pg.close()

        # ---- case W (GPT M1): waypoints end to end: pick, analyse, download, then the list against the zip and the files
        pg = page()
        select(pg, mpW); settle(pg); st = state(pg); report("W", st)
        zipsW = {}
        for i in range(pg.locator("#jmFixDl [data-jmfix]").count()):
            d = download(pg, i)
            if d:
                z = zipfile.ZipFile(d.path())
                zipsW.update({n: z.read(n) for n in z.namelist()})
        WK = lambda f: f + "/waypoints/WaypointData.dat"
        want_names = sorted([W2 + "/overworld/day/%d,%d.png" % R2] + [WK(f) for f in (W1, W2, W3)])
        check(sorted(zipsW) == want_names, f"W: the zip holds W2's map and the three waypoint files, nothing else: {sorted(zipsW)}")
        lstW = pg.evaluate("""()=>{const d=document.querySelector('#jmFix details.jmcheck');if(!d)return null;
            return {names:[...d.querySelectorAll('[data-jmnames]')].flatMap(e=>e.dataset.jmnames.split('|')),
              folders:[...d.querySelectorAll('.jmckf')].map(f=>({head:f.querySelector('b').textContent,items:[...f.querySelectorAll('li')].map(l=>({t:l.textContent,n:l.dataset.jmnames}))})),
              summary:d.querySelector('summary').textContent}}""")
        print("  [W list]", lstW)
        check(lstW is not None and sorted(lstW["names"]) == sorted(zipsW), f"W: the list's file paths equal the zip entry for entry: {lstW and sorted(lstW['names'])}")
        heads = {f["head"]: f["items"] for f in (lstW or {}).get("folders", [])}
        check(set(heads) == {f"第 3 層・{f}" for f in (W1, W2, W3)}, f"W: the list's folders and floors are the receiving ones, floor 3: {sorted(heads)}")
        check(lstW is not None and "3 個資料夾" in lstW["summary"] and "1 格地圖" in lstW["summary"] and "3 個資料夾的路標" in lstW["summary"],
              f"W: the summary counts 3 folders, 1 map square, 3 folders with waypoints: {lstW and lstW['summary']}")
        wpok, detail = True, {}
        for f in (W1, W2, W3):
            items = heads.get(f"第 3 層・{f}", [])
            wl = [x for x in items if x["n"] == WK(f)]
            maps = [x for x in items if x["n"] != WK(f)]
            try:
                old, new = wp_read(WFW[f]), wp_read(zipsW[WK(f)])
            except Exception as e:
                check(False, f"W: {f}'s waypoint file reads back ({e!r})")
                wpok = False
                continue
            ow, nw = old.get("waypoints", {}), new.get("waypoints", {})
            added = [k.decode() for k in nw if k not in ow]
            detail[f] = (added, [x["t"] for x in items])
            n_in_list = int(wl[0]["t"].split("補 ")[1].split(" 個")[0]) if len(wl) == 1 and "補 " in wl[0]["t"] else None
            check(len(wl) == 1 and n_in_list == len(added) and sorted(added) == sorted(WANT_ADD[f]),
                  f"W: {f[-2:]}: 「補 N 個」 ({n_in_list}) equals the points actually added {added} (expected {WANT_ADD[f]})")
            check(all(nw.get(k) == v for k, v in ow.items()) and not ({gpd, gpt} & set(added)),
                  f"W: {f[-2:]}: every old point unchanged; death and temp points are not shared")
            check((f == W2 and len(maps) == 1 and "地面" in maps[0]["t"] and maps[0]["n"] == W2 + "/overworld/day/%d,%d.png" % R2) or (f != W2 and not maps),
                  f"W: {f[-2:]}: {'a map square and a waypoint item' if f == W2 else 'waypoints only, no map item'}: {[x['t'] for x in items]}")
        print("  [W added]", detail)
        check(not pg.errs and not pg.evaluate("window.__rej"), f"W: no page error: {pg.errs}")
        pg.close()

        # ---- case Z (v15.1.1): several packs; pack 1 fails, pack 2 succeeds, pack 1 is retried
        pg = page()
        pg.evaluate("window.__JMFIX.PART=1000000")
        select(pg, mpA); settle(pg); st = state(pg)
        nz = len(st["parts"] or [])
        base_note = st["note"]
        pg.evaluate("window.__inj.zipFail=true")
        download(pg, 0, wait=False); pg.wait_for_timeout(1500)
        z1 = pg.inner_text("#jmFixNote")
        d2 = download(pg, 1); z2 = pg.inner_text("#jmFixNote")
        d1 = download(pg, 0); z3 = pg.inner_text("#jmFixNote")
        print(f"  [Z] packs {nz}; after fail 1: {z1[-120:]!r}; after 2 ok: {z2[-120:]!r}; after 1 retried: {z3[-80:]!r}")
        check(nz >= 2 and "壓縮檔產生失敗" in z1 and f"第 1／{nz} 個" in z1 and z1.startswith(base_note.split(chr(10))[0]) and "整張取代" in z1,
              "Z: pack 1's failure is added under the batch's note (which pack, stale warning kept)")
        check(d2 is not None and "_2of" in d2.suggested_filename and f"第 1／{nz} 個" in z2 and "壓縮檔產生失敗" in z2,
              "Z: pack 2 succeeding does not clear pack 1's failure")
        check(d1 is not None and "_1of" in d1.suggested_filename and "失敗" not in z3 and z3 == base_note,
              f"Z: retrying pack 1 successfully clears its failure, the note is the batch's note again: {z3[:80]!r}")
        check(not pg.errs and not pg.evaluate("window.__rej"), f"Z: no page error: {pg.errs}")
        pg.close()

        # ---- case E (GPT M2): several parts; while part 1 is zipping, part 2 must not start (normal click, then forced enable)
        pg = page()
        pg.evaluate("window.__JMFIX.PART=1000000")
        select(pg, mpA); settle(pg); st = state(pg)
        np_ = len(st["parts"] or [])
        check(np_ >= 2 and st["btns"] == np_, f"E: a small part size gives several parts: {np_} parts, {st['btns']} buttons")
        pg.evaluate("window.__hold.Z=true;window.__abCalls=0")
        n0 = len(pg.dls)
        pg.locator("#jmFixDl button").nth(0).click(); pg.wait_for_timeout(800)
        dis = pg.evaluate("[...document.querySelectorAll('#jmFixDl button')].map(b=>b.disabled)")
        try:
            pg.locator("#jmFixDl button").nth(1).click(timeout=1500); how2 = "clicked"
        except PWError:
            how2 = "refused (disabled)"
        pg.wait_for_timeout(500)
        pg.evaluate("document.querySelectorAll('#jmFixDl button').forEach(b=>b.disabled=false);document.querySelectorAll('#jmFixDl button')[1].click()")
        pg.wait_for_timeout(800)
        calls = pg.evaluate("window.__abCalls")
        print(f"  [E] buttons disabled while part 1 zips: {dis}; normal click on part 2: {how2}; zip reads while held: {calls}")
        check(all(dis), f"E: every part button is disabled while one part is zipping: {dis}")
        check(calls == 1, f"E: only one zip runs, also after the test forces the buttons enabled and clicks part 2 (file reads started: {calls})")
        pg.evaluate("window.__release('Z')")
        t0 = time.time()
        while len(pg.dls) == n0 and time.time() - t0 < 30:
            pg.wait_for_timeout(100)
        pg.wait_for_timeout(1500)
        got = [d.suggested_filename for d in pg.dls[n0:]]
        en = pg.evaluate("[...document.querySelectorAll('#jmFixDl button')].every(b=>!b.disabled)")
        check(len(got) == 1 and "_1of" in got[0] and en, f"E: exactly part 1 is downloaded, then every button works again: {got}, enabled {en}")
        d = download(pg, 1); zb = zip_batch(d) if d else (None, None, [])
        check(bool(d) and "_2of" in d.suggested_filename and zb[0] == "A", f"E: part 2 downloads after part 1 is done: {d and d.suggested_filename}")
        check(not pg.errs and not pg.evaluate("window.__rej"), f"E: no page error: {pg.errs}")
        # the restore view inside the check (jmFixPick): only part 1 placed -> the check offers 還原備份
        part1 = pg.dls[n0]
        mpAp = os.path.join(tmp, "mpA_part1")
        shutil.copytree(mpA, mpAp)
        with zipfile.ZipFile(part1.path()) as z:   # entries start with the folder name
            z.extractall(mpAp)
        select(pg, mpAp); settle(pg); st = state(pg)
        print(f"  [restore] first view={st['view']} prompt: " + st["out"].replace("\n", " | ")[:200])
        if st["view"] == "diff":
            press(pg, "inspect"); st = state(pg)
        check(st["view"] in ("missing", "changed") and "還原備份" in st["out"], f"restore: with part 1 only, the check offers 還原備份: view {st['view']}")
        if pg.locator("#jmFixOut [data-jmc='restore']").count():
            press(pg, "restore"); st = state(pg)
            check(st["view"] == "restore" and "JM_修復前_" in st["out"] and "不是還原" in st["out"] and "沒有修復前備份" in st["out"],
                  f"restore: the check's restore text uses the JM_修復前_ backup, says moving is not restoring and no backup means no restore: {st['out'][:160]!r}")
        # GPT M1: the backup goes into a new, uniquely named folder first; restore copies that mp back
        pg.evaluate("document.querySelector('#jmFix .jmhow').open=true")
        # 2026-12-04: the steps are cards, each collapsed with its 「為什麼要這樣做」; open them all, then read what is shown (GPT G1)
        pg.evaluate("document.querySelectorAll('#jmFix .jftog[aria-expanded=false]').forEach(t=>t.click());document.querySelectorAll('#jmFix details.jfwhy').forEach(d=>d.open=true)")
        steps = pg.inner_text("#jmFix .jmhow")
        check("JM_修復前_" in steps and "新的空資料夾" in steps and "不要放進已經有的資料夾" in steps,
              "M1: step 3 makes a new uniquely named folder first and copies mp into it")
        # 2026-12-04: the restore text is the left column's 修壞了怎麼回復？, collapsed by default; open it, then read what is shown (GPT G1)
        pg.evaluate("(()=>{const d=document.querySelector('#jmFix .jmrestore');const q=d&&d.closest('details');if(q)q.open=true})()")
        rest = pg.inner_text("#jmFix .jmrestore") if pg.locator("#jmFix .jmrestore").count() else ""
        check("JM_修復前_" in rest and "不是還原" in rest and "沒有修復前備份" in rest, f"M1: the restore copies the mp inside JM_修復前_… back: {rest[:80]!r}")
        check("每個分流都會加上" not in pg.inner_text("#jmFix"), "step 6: the overgeneralised 「每個分流都會加上」 is gone")
        check("驗收清單" in steps, "step 6: points to the verification list")
        # the list's waypoint line, from the page's own jmFixChecklist on a given output (this fixture has no waypoint file)
        ck = pg.evaluate("""()=>{const d=document.createElement('div');d.innerHTML=window.__JMFIXS.checklist([
            {name:'Triggers_w1~a/overworld/day/1,2.png',e:{floor:3}},{name:'Triggers_w1~a/overworld/2/1,2.png',e:{floor:3}},
            {name:'Triggers_w1~a/waypoints/WaypointData.dat',wp:4,e:{floor:3}},{name:'Triggers_w2~b/waypoints/WaypointData.dat',wp:1,e:{floor:3}}]);
            return {text:d.textContent,names:[...d.querySelectorAll('[data-jmnames]')].map(e=>e.dataset.jmnames)}}""")
        print("  [checklist unit]", ck)
        check("路標：補 4 個" in ck["text"] and "路標：補 1 個" in ck["text"] and "2 個資料夾的路標" in ck["text"]
              and "Triggers_w1~a/waypoints/WaypointData.dat" in ck["names"] and "Triggers_w1~a/overworld/day/1,2.png|Triggers_w1~a/overworld/2/1,2.png" in ck["names"]
              and "室內・洞穴（2）" in ck["text"] and "x 512～1023、z 1024～1535" in ck["text"],
              "checklist: waypoints are their own items (also for a folder with no map), maps by square with world range and modes")
        pg.close()

        # ---- page switch (2026-12-04 修復分流地圖 on its own page #jmfix): built and bound once; leaving during an analysis
        # and coming back keeps the same card, phase and output, and one pick is still one run
        pg = page()
        pg.evaluate("window.__card=document.getElementById('jmFix');window.__onch=document.getElementById('jmFixDir').onchange;window.__hold.A=true")
        select(pg, mpA); pg.wait_for_timeout(1500)
        before = pg.evaluate("[window.__jmFixState.phase,document.getElementById('jmFixOut').innerHTML,document.getElementById('jmFixNote').innerText]")
        pg.evaluate("location.hash='#report'"); pg.wait_for_timeout(500)
        away = pg.evaluate("[document.getElementById('view-jmfix').hidden,!!document.querySelector('#view-report #jmFix'),document.querySelectorAll('#jmFix').length]")
        pg.evaluate("location.hash='#jmfix'"); pg.wait_for_timeout(500)
        back = pg.evaluate("""[document.getElementById('jmFix')===window.__card,document.getElementById('jmFixDir').onchange===window.__onch,
          window.__jmFixState.phase,document.getElementById('jmFixOut').innerHTML,document.getElementById('jmFixNote').innerText]""")
        check(before[0] == "work" and away == [True, False, 1] and back[0] and back[1] and back[2:] == before,
              f"page switch during an analysis: the same card, picker handler, phase and output after coming back (before {before[0]}, away {away}, back {back[:3]})")
        pg.evaluate("window.__release('A')"); settle(pg); st = state(pg)
        check(st["nameBatch"] == "A" and st["job"] and st["refused"] == 0 and sum("找到 3 個" in t for t in st["log"]) >= 1 and not st["bStarted"],
              f"page switch: the held analysis finishes as one run of A (job {st['job']}, refused {st['refused']})")
        check(not pg.errs and not st["rej"], f"page switch: no page errors ({pg.errs}, {st['rej']})")
        pg.close()

        # ---- step cards (impl plan v3 C4): the card states follow what the tool actually did, row by row of the C4 table.
        # A card's state: ok (site-checked), self (ticked by you), sent (handed to the browser), part, bad, cur, todo, off;
        # "now" marks the step to do now.
        def cards(q):
            return q.evaluate("""[...document.querySelectorAll('#jmFix .jfstep')].map(s=>{const c=[...s.classList].filter(x=>x!=='jfstep');
              return {st:c.filter(x=>x!=='now')[0],now:c.includes('now'),t:s.querySelector('.jfstat').textContent,open:!s.querySelector('.jfbody').hidden}})""")

        def row(q, tag):
            c = cards(q)
            print(f"  [{tag}] " + " ".join(f"{i+1}:{x['st']}{'*' if x['now'] else ''}" for i, x in enumerate(c)) + " | " + " | ".join(x["t"] for x in c if x["t"]))
            return c

        def place(q, i, mp):
            d = download(q, i)
            with zipfile.ZipFile(d.path()) as z:
                z.extractall(mp)
            return d

        def recheck(q, mp):
            """pick the mp again after putting packs in; a fingerprint the page cannot match asks first: 這是上次那份，檢查各包"""
            select(q, mp); settle(q)
            if q.evaluate("window.__jmFixCheck&&window.__jmFixCheck.view") == "diff":
                press(q, "inspect")

        def per_folder(q, mp):
            select(q, mp); settle(q)
            sizes = {}
            for i in range(q.locator("#jmFixDl [data-jmfix]").count()):
                with zipfile.ZipFile(download(q, i).path()) as z:
                    for zi in z.infolist():
                        k = zi.filename.split("/")[0]
                        sizes[k] = sizes.get(k, 0) + zi.file_size + 30 + 46 + 2 * len(zi.filename.encode("utf-8"))
            return sizes

        # rows 1, 2, 8, 9, 13 and the self ticks
        pg = page()
        c = row(pg, "start")
        check(c[0]["now"] and c[0]["open"] and [x["st"] for x in c] == ["todo", "todo", "todo", "off", "off", "off"],
              f"steps: at the start step 1 is the one to do and opened; 4-6 are not active ({[x['st'] for x in c]})")
        pg.click("#jfS1 [data-jfself]"); pg.click("#jfS3 [data-jfself]"); c = row(pg, "ticked")
        check(c[0]["st"] == c[2]["st"] == "self" and c[1]["now"] and "你已勾選" in c[0]["t"],
              "steps: 遊戲已關閉 / 我已完成備份 are ticked by you (their own look), then step 2 is the one to do")
        pg.evaluate("window.__hold.A=true"); select(pg, mpA); pg.wait_for_timeout(1200); c = row(pg, "row 1")
        check(c[1]["st"] == "cur" and c[1]["now"] and c[3]["st"] == "off", f"row 1: while the mp is analysed, step 2 is in progress ({c[1]})")
        pg.evaluate("window.__release('A')"); settle(pg); c = row(pg, "row 8")
        check(c[1]["st"] == "ok" and c[3]["now"] and c[3]["open"] and "已交給瀏覽器下載 0／1 包" in c[3]["t"] and pg.is_visible("#jmFixDl [data-jmfix]"),
              f"row 8: with zips step 2 is done (site), step 4 is the one to do, its download button is shown ({c[3]})")
        pg.evaluate("window.__hold.Z=true"); pg.locator("#jmFixDl [data-jmfix]").first.click(); pg.wait_for_timeout(600); c = row(pg, "row 2")
        check(pg.evaluate("window.__jmFixState.phase") == "zip" and c[1]["st"] == "ok" and c[3]["now"], f"row 2: while a zip is made step 2 stays done, step 4 is the one ({c[1]['st']}, {c[3]})")
        # page switch while zipping: same card, phase kept, one download
        pg.evaluate("window.__card2=document.getElementById('jmFix');location.hash='#report'"); pg.wait_for_timeout(400)
        pg.evaluate("location.hash='#jmfix'"); pg.wait_for_timeout(400)
        same = pg.evaluate("[document.getElementById('jmFix')===window.__card2,window.__jmFixState.phase]")
        n0 = len(pg.dls); pg.evaluate("window.__release('Z')"); settle(pg); pg.wait_for_timeout(800)
        check(same == [True, "zip"] and len(pg.dls) == n0 + 1, f"page switch while zipping: the same card and phase, one download ({same}, {len(pg.dls) - n0})")
        c = row(pg, "row 9")
        check(c[3]["st"] == "sent" and "已交給瀏覽器下載 1／1 包" in c[3]["t"] and c[4]["now"],
              f"row 9: 已交給瀏覽器下載 1／1 包 in step 4's own look (not the site's tick), then step 5 ({c[3]})")
        pg.close()

        # rows 9 (duplicate clicks), 5 (one pack fails), 3, 7, 6 with two packs
        pg = page(); pg.evaluate("window.__JMFIX.PART=1000000")
        select(pg, mpA); settle(pg)
        y = pg.locator("#jmFixDl [data-jmfix]").count()
        download(pg, 0); download(pg, 0); c = row(pg, "row 9 dup")
        check(y >= 2 and f"已交給瀏覽器下載 1／{y} 包" in c[3]["t"] and c[3]["now"], f"row 9: the same pack twice counts once ({c[3]['t']})")
        pg.evaluate("window.__inj.zipFail=true"); download(pg, 1, wait=False); settle(pg); c = row(pg, "row 5")
        check(c[3]["st"] == "bad" and "第 2 包產生失敗" in c[3]["t"] and c[1]["st"] == "ok", f"row 5: the failed pack turns step 4 red, step 2 unchanged ({c[3]['t']})")
        download(pg, 1); c = row(pg, "row 5 retry")
        check(c[3]["st"] == "sent" and f"已交給瀏覽器下載 2／{y} 包" in c[3]["t"] and "失敗" not in c[3]["t"], f"row 5: pressing it again clears the red ({c[3]['t']})")
        pg.evaluate("window.__hold.Z=true"); select(pg, mpA); pg.wait_for_timeout(1200); c = row(pg, "row 3")   # the check reads the files (Blob.arrayBuffer)
        check(c[4]["st"] == "cur" and c[4]["now"] and "正在檢查" in c[4]["t"] and c[1]["st"] == "ok", f"row 3: picking again checks the packs in step 5 ({c[4]})")
        pg.evaluate("window.__release('Z')"); settle(pg); c = row(pg, "row 7")
        print("  [row 7] view", pg.evaluate("window.__jmFixCheck&&window.__jmFixCheck.view"), pg.evaluate("[...document.querySelectorAll('#jmFixOut [data-jmc]')].map(b=>[b.dataset.jmc,b.disabled,b.offsetParent!==null])"))
        check(pg.evaluate("window.__jmFixState.phase") == "ask" and c[4]["now"] and c[4]["open"] and pg.is_visible("#jfS5 #jmFixOut [data-jmc]"),
              f"row 7: the page waits for a choice in step 5, with its buttons in that card ({c[4]})")
        pg.evaluate("window.__inj.zipFail=true"); select(pg, mpA); settle(pg); c = row(pg, "row 6")   # the check's file read fails
        print("  [row 6] phase", pg.evaluate("window.__jmFixState.phase"), pg.evaluate("window.__jmFixState.error"))
        check(pg.evaluate("window.__jmFixState.phase") == "error" and c[4]["st"] == "bad" and c[1]["st"] == "ok",
              f"row 6: an error while checking turns step 5 red, step 2 stays done ({c[1]['st']}, {c[4]})")
        pg.close()

        # rows 4 and 13
        pg = page(); pg.evaluate("window.__inj.detect=true"); select(pg, mpA); settle(pg); c = row(pg, "row 4")
        check(pg.evaluate("window.__jmFixState.phase") == "error" and c[1]["st"] == "bad" and c[1]["now"] and c[1]["open"] and [x["st"] for x in c[3:]] == ["off"] * 3,
              f"row 4: an analysis error turns step 2 red; 4-6 not active ({[x['st'] for x in c]})")
        pg.close()

        # rows 10, 11 (two batches, then complete), the kept lists, reload, another mp
        pg = page()
        sizes = per_folder(pg, mpA)
        lim = max(sizes.values())
        check(len(sizes) == 2 and sum(sizes.values()) > lim, f"C4 fixture: two folders get images, together over one batch: {sizes}")
        pg.close()
        mpM = os.path.join(tmp, "mpA_steps"); shutil.copytree(mpA, mpM)
        pg = page(); pg.evaluate(f"window.__JMFIX.TOTAL={lim}")
        select(pg, mpM); settle(pg); j1 = state(pg)["job"]; l1 = pg.evaluate("document.getElementById('jmFixList').textContent")
        place(pg, 0, mpM); recheck(pg, mpM); c = row(pg, "row 10")
        j2 = state(pg)["job"]
        check(j2 and j2 != j1 and c[3]["now"] and "已交給瀏覽器下載 0／" in c[3]["t"] and c[4]["st"] == "todo" and "前 1 批已放好" in c[4]["t"] and c[5]["st"] == "off",
              f"row 10: batch 1 checked, batch 2 is made: back to step 4; step 5 says batch 1 is in and is not reached again ({c[3]['t']} / {c[4]})")
        place(pg, 0, mpM); recheck(pg, mpM); c = row(pg, "row 11")
        kept = pg.evaluate("[document.getElementById('jmFixList').textContent,[...document.querySelectorAll('#jfKept .jfbatch')].map(b=>b.textContent)]")
        check(state(pg)["phase"] == "idle" and c[4]["st"] == "ok" and c[5]["now"] and c[5]["open"] and kept[0] == "" and len(kept[1]) == 2
              and j1 in kept[1][0] and j2 in kept[1][1] and "驗收清單" in kept[1][0] and pg.is_hidden("#jfLeft"),
              f"row 11: both batches checked, complete: step 5 done, step 6 lists both batches' items although the last run cleared the list ({c[4]}, {len(kept[1])})")
        # GPT review of v2: ticks in the checklist survive a redraw of the steps; the 異常 line points to the left-column question
        LI = "#jfKept .jfbatch .jmcheck li[data-jmnames]"
        n_li = pg.evaluate(f"document.querySelectorAll('{LI}').length")
        pg.evaluate("document.querySelectorAll('#jfKept .jmcheck').forEach(d=>d.open=true)")
        pg.evaluate(f"(()=>{{const b=[...document.querySelectorAll('#jfKept .jfbatch')];for(const d of b)d.querySelector('.jmcheck li[data-jmnames]').click()}})()")
        ticked = pg.evaluate(f"[...document.querySelectorAll('{LI}')].map(li=>li.classList.contains('jfok'))")
        for n in (1, 3, 1, 3):
            pg.evaluate(f"document.querySelector('[data-jfself=\"{n}\"]').click()"); pg.wait_for_timeout(80)
        after = pg.evaluate(f"[...document.querySelectorAll('{LI}')].map(li=>li.classList.contains('jfok'))")
        how = pg.evaluate("[...document.querySelectorAll('#jfKept .jmckhow')].map(x=>x.textContent)")
        check(n_li >= 2 and sum(ticked) == 2 and after == ticked,
              f"checklist ticks: one item ticked in each batch, then the step 1 and step 3 self buttons redraw the steps; the ticks stay ({sum(ticked)}/{n_li}, {after == ticked})")
        check(how and all("看「開始前先了解」中的「修壞了怎麼回復？」。" in x and "照上面「還原」的做法" not in x for x in how),
              f"checklist 異常 line points to 開始前先了解 → 修壞了怎麼回復？ ({len(how)} lists)")
        jobs = pg.evaluate("localStorage.getItem('jmFixJobs')")
        pg.reload(); pg.wait_for_selector("#jmFixDir", state="attached"); pg.wait_for_timeout(400); c = row(pg, "reload")
        check(pg.evaluate("localStorage.getItem('jmFixJobs')") == jobs and pg.is_visible("#jfReset") and "本頁步驟已重設，請重新選取 mp 核對目前狀態。" in pg.inner_text("#jfReset")
              and c[0]["now"] and [x["st"] for x in c[3:]] == ["off"] * 3 and pg.evaluate("document.getElementById('jfKept').textContent") == "",
              "reload: the steps start again with the notice; the check records in this browser stay the same")
        check(pg.evaluate("document.querySelectorAll('li.jfok').length") == 0, "reload: no checklist ticks remain")
        pg.close()
        # row 13: a fresh browser and an mp with nothing to add
        pg = page(); select(pg, mpM); settle(pg); c = row(pg, "row 13")
        check(state(pg)["phase"] == "idle" and c[1]["st"] == "ok" and "分析完成" in c[1]["t"] and c[1]["open"] and pg.is_visible("#jfS2 #jmFixNote")
              and [x["st"] for x in c[3:]] == ["off"] * 3, f"row 13: no repair needed at the first analysis: step 2 says so, step 5 is not marked, 4-6 not active ({[x['st'] for x in c]})")
        pg.close()

        # row 12: the bigger folder cannot be repaired; the other one's batch is checked, then big
        mpL = os.path.join(tmp, "mpA_big"); shutil.copytree(mpA, mpL)
        pg = page(); pg.evaluate(f"window.__JMFIX.TOTAL={min(sizes.values())}")
        select(pg, mpL); settle(pg); place(pg, 0, mpL); recheck(pg, mpL); c = row(pg, "row 12")
        res = pg.evaluate("window.__jmFix&&window.__jmFix.result")
        check(res in ("big", "done_left") and c[4]["st"] == "part" and "本批修復包已放好；仍有未處理項目，見分析結果。" in c[4]["t"] and c[5]["now"]
              and pg.is_visible("#jfLeft") and len(pg.evaluate("[...document.querySelectorAll('#jfKept .jfbatch')]")) == 1,
              f"row 12: the batch is in, left-over items remain ({res}): step 5 says so and is not complete; step 6 keeps the warning and the list ({c[4]})")
        # another mp: the page record starts again
        pg.evaluate("window.__JMFIX.TOTAL=256*1048576"); select(pg, mpB); settle(pg); c = row(pg, "another mp")
        check(pg.evaluate("document.getElementById('jfKept').textContent") == "" and c[3]["now"],
              f"another mp: the kept lists are dropped and the new mp starts at step 4 ({c[3]})")
        check(not pg.errs and not pg.evaluate("window.__rej"), f"steps: no page errors ({pg.errs})")
        pg.close()
        b.close()
    srv.shutdown()
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("ALL PASSED" if not fails else f"{len(fails)} FAILED")
sys.exit(1 if fails else 0)
