"""v15.1.1 adaptation (GPT 2026-12-03): v15.1.0 keeps a job record per browser, so a later pick of the same folders asks
first (window.__jmFixState.phase "ask", window.__jmFixCheck.view). run() now waits for the page's own terminal phase
(ready / ask / idle / error), records phase, view and prompt text of every stop, and presses the button the fixture calls
for (D: every pack copied back, so 「這是上次那份，檢查各包」 -> all placed -> the page's own done run). An unexpected
stop is a FAIL, never a timeout. Rounds 2 and 4 also run in a fresh browser (no job record) and must decide the same.
B2 clears the job record before each run (it tests the square rule, not the flow).

GPT 2026-12-02 (f1half): a square counts as its own floor only with at most 20% of its chunks above OWN.

Usage (repo root, after src/build.py): python3 tests/jm_fix_cell_test.py   (prints ALL PASSED, exits 1 on failure)
Optional: JMFIX_CELL_OUT=<file.json> writes the measured numbers and the inventory (section E) for the report.
All images are cut from the site's own explored maps (tiles/f{1,2,3}jm); no player data.

A  The per-square gate on its own: jmQuick replaced so the candidate is one floor, the REAL jmFixTile and reference maps.
   Also the same fixtures through the real jmQuick (both gates), so a refusal by jmQuick is never mistaken for the square rule.
B  The full tool (jmFixRun) on an mp folder: a ratio-excluded square gives no layer to any folder, takes none, and is never
   shown, site or sim; a half-floor-1 square refuses its folder; pure common content is still accepted.
B2 With the small-piece threshold lowered in the test (window.__JMFIX.AGREE, as tests lower PART), a small piece of the
   same kind does enter via sim (control) while the excluded square still does not.
C  Boundaries on the detector's own source with given [n, med, bad]: 20% and one chunk over, OWN 25 / 25.01, NMIN, the
   median passing with a large mismatch, a ratio-excluded square in the folder-level 20%.
D  Copy the output back and run again, add a new folder, run again, copy back again: nothing new, same decisions, every
   output's decoded RGBA equal to a PIL reference built from the squares the fixture makes eligible.
E  Inventory (report only, no assertion): negatives the real jmQuick refuses, run per candidate floor through the square rule.
"""
import base64, functools, hashlib, http.server, io, json, os, shutil, sys, tempfile, threading, zipfile
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails, rec = [], {}


def check(c, msg):
    print(("ok   " if c else "FAIL ") + msg, flush=True)
    if not c:
        fails.append(msg)


def fl_canvas(f, full, x0, z0):
    c = Image.new("RGB", (full, full))
    d = os.path.join(ROOT, "tiles", f"f{f}jm", "3")
    for n in os.listdir(d):
        a, b = map(int, n[:-4].split("_"))
        c.paste(Image.open(os.path.join(d, n)), (a * 256, b * 256))

    def cut(rx, rz, box=None):
        im = c.crop((rx * 512 - x0, rz * 512 - z0, rx * 512 - x0 + 512, rz * 512 - z0 + 512)).convert("RGBA")
        if box:
            k = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
            k.paste(im.crop(box), box[:2])
            im = k
        return im
    return cut


cut = fl_canvas(3, 1792, -253, -79)
cut2 = fl_canvas(2, 2304, -1062, -1062)
cut1 = fl_canvas(1, 5120, 70, 70)


def png(im):
    b = io.BytesIO()
    im.save(b, "PNG")
    return base64.b64encode(b.getvalue()).decode()


def rgba(im):
    return hashlib.sha256(im.convert("RGBA").tobytes()).hexdigest()


f1x = cut(0, 0)                                    # floor 3's 0,0, bottom half = floor 1's own map there (the f1half case)
f1x.paste(cut1(0, 0).crop((0, 256, 512, 512)), (0, 256))
x3 = cut(0, 0)                                     # floor 3's 0,0, bottom half = floor 3's map of square 2,1 (wrong place)
x3.paste(cut(2, 1).crop((0, 256, 512, 512)), (0, 256))
half00 = cut(0, 0, (0, 0, 512, 256))               # pure common content (TRACE4): floor 3's 0,0 top half

QUICK = r"""
const call=(F,refs,quick,tile)=>{const c=window.__jmFixChecks;
  return new Function('JMFIX','JMFIX_SKIP','JMIDS','jmQuick','jmFixTile','jmFixWeightedMedian','jmFixOverLimit','jmFixOwnOk','F','refs','cv',
    'return ('+c.detect.toString()+')(F,refs,cv)')(window.__JMFIX,'0,-1',()=>({}),quick,tile,c.weightedMedian,c.overLimit,c.ownOk,F,refs,document.createElement('canvas'))};
const mkF=(label,tiles)=>({label,tiles:new Map(tiles.map(([k,b])=>[k,new File([Uint8Array.from(atob(b),c=>c.charCodeAt(0))],k.split('/')[1],{type:'image/png'})]))});
const out=F=>({floor:F.floor,why:F.why,shown:[...F.shown].sort(),site:[...F.site].sort(),excl:[...F.excl].sort(),common:[...F.common].sort()});
"""


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
tmp = tempfile.mkdtemp()
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path=os.environ.get("JMFIX_CHROMIUM") or None)
        URL = f"http://127.0.0.1:{srv.server_address[1]}/index.html#report"
        errs = []

        def newpage():   # br.new_page() is a new browser context: empty localStorage, no job record
            q = br.new_page(viewport={"width": 1280, "height": 900}, accept_downloads=True)
            q.on("pageerror", lambda e: errs.append(str(e)))
            q.goto(URL)
            q.wait_for_timeout(800)
            return q
        pg = newpage()
        rec["version"] = pg.evaluate("window.__JMFIX.VERSION")
        rec["SAO_JM_1"] = pg.evaluate("JSON.stringify(Object.fromEntries(Object.entries((window.SAO_JM||{})['1']||{}).filter(([k])=>k!=='ids')))")
        print("tool", rec["version"], "floor-1 meta", rec["SAO_JM_1"][:160])

        def metrics(items):   # [label, rx, rz, image] -> per floor [n, med, bad] from the page's own jmFixTile
            return pg.evaluate("""async ({items})=>{const refs=await Promise.all([1,2,3].map(f=>window.__jmRef(f)));const t=window.__jmFixChecks.tile;
              const c=document.createElement('canvas');c.width=c.height=130;const x=c.getContext('2d',{willReadFrequently:true});const o={};
              for(const [k,rx,rz,b] of items){const f=new File([Uint8Array.from(atob(b),c=>c.charCodeAt(0))],rx+','+rz+'.png',{type:'image/png'});o[k]={};
                for(const r of refs){const v=await t({f,rx,rz,dir:'day'},r,x);o[k][r.f]=[v[0],v[1],v.length>2?v[2]:null]}}return o}""", {"items": [[k, a, b, png(im)] for k, a, b, im in items]})

        def detect(label, tiles, forced=None):   # forced: candidate floors (jmQuick replaced); None = the real jmQuick
            return pg.evaluate("""async ({label,tiles,forced})=>{""" + QUICK + """
              const refs=await Promise.all([1,2,3].map(f=>window.__jmRef(f)));const F=mkF(label,tiles);
              if(forced)await call(F,refs,async(g,r)=>{g.state=forced.includes(r.f)?'f1':'few'},window.__jmFixChecks.tile);
              else await window.__jmFixChecks.detect(F,refs,document.createElement('canvas'));
              return out(F)}""", {"label": label, "tiles": [[k, png(v)] for k, v in tiles], "forced": forced})

        # ---------------- A: the square rule alone, real sampling and references ----------------
        m = metrics([["f1x", 0, 0, f1x], ["x3", 0, 0, x3], ["f3_00", 0, 0, cut(0, 0)], ["f3_11", 1, 1, cut(1, 1)], ["half00", 0, 0, half00]])
        rec["metrics"] = m
        for k, v in m.items():
            print("   metrics", k, {f: [a, None if b is None else round(b, 2), c] for f, (a, b, c) in v.items()})
        over = lambda n, bad: bad is not None and 5 * bad > n   # a tool without the bad count (before this patch) gives None
        n3, med3, bad3 = m["f1x"]["3"]
        check(n3 >= 30 and med3 <= 25 and over(n3, bad3) and m["f1x"]["1"][1] <= 20,
              f"A fixture f1x: against floor 3 the median passes ({med3:.2f}) but {bad3}/{n3} chunks are above OWN; floor 1 <= OTHER")
        n3, med3, bad3 = m["x3"]["3"]
        check(n3 >= 30 and med3 <= 25 and over(n3, bad3) and all(v[1] is None or v[1] > 20 for f, v in m["x3"].items() if f != "3"),
              f"A fixture x3: median passes ({med3:.2f}), {bad3}/{n3} chunks above OWN, no other floor within OTHER")
        check(m["half00"]["3"][2] is not None and not over(*m["half00"]["3"][::2]) and m["half00"]["1"][1] <= 20,
              f"A fixture half00 (pure common): within 20% on floor 3 ({m['half00']['3']}) and like floor 1 ({m['half00']['1']})")
        # the folder-level 20% (chunks of excluded squares / all) is a separate, unchanged rule: give the folder enough
        # accepted squares that only the square rule is tested (x3 864 of 5597 chunks; f1half refuses before that)
        anchor = [("day/%d,%d" % q, cut(*q)) for q in ((1, 1), (1, 0), (1, 2), (0, 1), (0, 2))]
        OK5 = sorted(k[4:] for k, _ in anchor)
        A = {}
        for name, im in (("f1half", f1x), ("ratio", x3), ("common", half00)):
            A[name] = {"forced3": detect("Triggers_cell~" + name, anchor + [("day/0,0", im)], [3]),
                       "real": detect("Triggers_cell~" + name, anchor + [("day/0,0", im)])}
            print("   A", name, json.dumps(A[name], ensure_ascii=False))
        rec["A"] = A
        r = A["f1half"]["forced3"]
        check(r["floor"] is None and r["why"] == "0,0 這一格像第 1 層" and r["shown"] == [] and r["common"] == [],
              f"A f1half, candidate fixed to floor 3: 0,0 fails its own floor and matches floor 1, the folder is refused: {r}")
        r = A["f1half"]["real"]
        check(not (r["floor"] == 3 and "0,0" in r["shown"]) and r["floor"] is None,
              f"A f1half, real jmQuick: refused (by jmQuick on the old floor-1 map, by the square on the new one): {r}")
        r = A["ratio"]["forced3"]
        check(r["floor"] == 3 and r["excl"] == ["0,0"] and r["shown"] == OK5 and r["site"] == OK5 and r["common"] == [],
              f"A ratio, candidate fixed to floor 3: 0,0 excluded (median passes, over 20% unlike), never shown or site: {r}")
        r = A["ratio"]["real"]
        check(r["floor"] == 3 and r["excl"] == ["0,0"] and "0,0" not in r["shown"] and "0,0" not in r["site"],
              f"A ratio, real jmQuick: the same: {r}")
        r = A["common"]["forced3"]
        check(r["floor"] == 3 and r["common"] == ["0,0"] and r["shown"] == sorted(OK5 + ["0,0"]) and r["excl"] == [],
              f"A pure common content, candidate fixed to floor 3: still common and shown: {r}")
        r = A["common"]["real"]
        check(r["floor"] == 3 and r["common"] == ["0,0"] and r["shown"] == sorted(OK5 + ["0,0"]),
              f"A pure common content, real jmQuick: still accepted: {r}")

        # real image, exact per-square boundary: invert whole chunks of floor 3's 1,1 (1024 chunks, every other chunk so
        # neighbours stay apart) and measure with the page's jmFixTile until exactly 204 and 205 are above OWN
        base11 = cut(1, 1)
        spots = [(cx, cz) for cz in range(1, 31, 2) for cx in range(1, 31, 2)]

        def inverted(k):
            im = base11.copy()
            px = im.load()
            for cx, cz in spots[:k]:
                for y in range(cz * 16, cz * 16 + 16):
                    for x in range(cx * 16, cx * 16 + 16):
                        r_, g_, b_, a_ = px[x, y]
                        px[x, y] = (255 - r_, 255 - g_, 255 - b_, a_)
            return im
        got, k, hit = {}, 195, {}
        while k <= 215 and not (204 in hit and 205 in hit):
            v = metrics([["k", 1, 1, inverted(k)]])["k"]["3"]
            got[k] = v
            if v[0] == 1024 and v[2] in (204, 205) and v[2] not in hit:
                hit[v[2]] = k
            k += 1
        rec["boundary_scan"] = got
        check(204 in hit and 205 in hit, f"A real boundary fixture: 204 and 205 of 1024 chunks above OWN reached ({hit}; scan {got})")
        if 204 in hit and 205 in hit:
            anc = [("day/%d,%d" % q, cut(*q)) for q in ((0, 0), (1, 0), (1, 2), (0, 1), (0, 2))]   # 1024 of 5597 chunks
            r204 = detect("Triggers_cell~b204", anc + [("day/1,1", inverted(hit[204]))], [3])
            r205 = detect("Triggers_cell~b205", anc + [("day/1,1", inverted(hit[205]))], [3])
            rec["A_boundary"] = {"204": r204, "205": r205, "k": hit, "m204": got[hit[204]], "m205": got[hit[205]]}
            check(got[hit[204]][1] <= 25 and got[hit[205]][1] <= 25, f"A real boundary: both medians pass ({got[hit[204]]}, {got[hit[205]]})")
            check(r204["floor"] == 3 and "1,1" in r204["shown"] and r204["excl"] == [],
                  f"A real boundary: 204/1024 above OWN (5 x 204 = 1020 <= 1024) is accepted: {r204}")
            check(r205["floor"] == 3 and r205["excl"] == ["1,1"] and "1,1" not in r205["shown"],
                  f"A real boundary: 205/1024 (1025 > 1024) is excluded: {r205}")

        # ---------------- C: numeric boundaries on the detector's own source ----------------
        def ndetect(rows, hits=(1,)):
            def one(rev):
                return pg.evaluate("""async ({rows,hits,rev})=>{""" + QUICK + """
                  const a=rev?rows.slice().reverse():rows;
                  const F={label:'Triggers_numeric',tiles:new Map(a.map(v=>['day/'+v.x+',1',new File([],'t.png')]))};
                  await call(F,(rev?[3,2,1]:[1,2,3]).map(f=>({f})),async(g,r)=>{g.state=hits.includes(r.f)?'f1':'few'},
                    async(it,r)=>(rows.find(v=>v.x===it.rx).s[r.f])||[0,null,null]);
                  return out(F)}""", {"rows": rows, "hits": list(hits), "rev": rev})
            a, b = one(False), one(True)
            a["stable"] = a == b
            return a
        U = {"x": 1, "s": {"1": [500, 2, 0]}}
        row = lambda x, own=None, **o: {"x": x, "s": dict(([("1", own)] if own else []) + [(k[1:], v) for k, v in o.items()])}
        C = {}
        C["nmin_6"] = r = ndetect([U, row(2, [30, 3, 6])])
        check(r["floor"] == 1 and "2,1" in r["shown"] and r["excl"] == [] and r["stable"], f"C NMIN 30 chunks, 6 above OWN (20%): accepted: {r}")
        C["nmin_7"] = r = ndetect([U, row(2, [30, 3, 7])])
        check(r["floor"] == 1 and r["excl"] == ["2,1"] and "2,1" not in r["shown"] and r["stable"], f"C NMIN 30 chunks, 7 above OWN: excluded: {r}")
        C["nmin_29"] = r = ndetect([U, row(2, [29, 3, 0])])
        check(r["floor"] == 1 and "2,1" not in r["shown"] and r["excl"] == [] and r["stable"],
              f"C 29 chunks (NMIN - 1): no evidence either way, neither shown nor excluded (unchanged): {r}")
        C["common_60"] = r = ndetect([U, row(2, [300, 3, 60], f3=[300, 5, 0])])
        check(r["floor"] == 1 and r["common"] == ["2,1"] and r["stable"], f"C 60/300 above OWN with another floor alike: common: {r}")
        C["common_61"] = r = ndetect([U, row(2, [300, 3, 61], f3=[300, 5, 0])])
        check(r["floor"] is None and r["why"] == "2,1 這一格像第 3 層" and r["common"] == [] and r["stable"],
              f"C 61/300 above OWN with another floor alike: the true other floor refuses the folder: {r}")
        C["med_25"] = r = ndetect([U, row(2, [300, 25, 0])])
        check(r["floor"] == 1 and "2,1" in r["shown"] and r["stable"], f"C median exactly 25: accepted: {r}")
        C["med_2501"] = r = ndetect([{"x": 1, "s": {"1": [2000, 2, 0]}}, row(2, [300, 25.01, 0])])
        check(r["floor"] == 1 and r["excl"] == ["2,1"] and r["stable"], f"C median 25.01, no chunk counted above OWN: excluded by the median: {r}")
        C["big_mismatch"] = r = ndetect([{"x": 1, "s": {"1": [5000, 2, 0]}}, row(2, [1000, 24.9, 499])])
        check(r["floor"] == 1 and r["excl"] == ["2,1"] and "2,1" not in r["site"] and r["stable"],
              f"C median 24.9 with 499/1000 above OWN: excluded: {r}")
        C["folder_125"] = r = ndetect([U, row(2, [125, 3, 26])])
        check(r["floor"] == 1 and r["excl"] == ["2,1"] and r["stable"],
              f"C a ratio-excluded square counts whole in the folder 20% (125/625 = 20%): the folder stays: {r}")
        C["folder_126"] = r = ndetect([U, row(2, [126, 3, 26])])
        check(r["floor"] is None and "超過 20%" in r["why"] and r["stable"], f"C 126/626: the folder is refused: {r}")
        tv = pg.evaluate("(()=>{try{const c=window.__jmFixChecks;return [c.badChunk(25),c.badChunk(25.01),c.ownOk({n:30,med:25,bad:6}),c.ownOk({n:30,med:25,bad:7}),c.ownOk({n:30,med:25})]}catch(e){return String(e)}})()")
        C["fn"] = tv
        check(tv == [False, True, True, False, False], f"C a chunk exactly 25 is not above OWN, 25.01 is; ownOk 6/30 yes, 7/30 no, bad missing no: {tv}")
        rec["C"] = C

        # ---------------- B / D: the full tool on an mp folder ----------------
        mp = os.path.join(tmp, "mp")
        T = 1_790_000_000
        D = "overworld/%s/%d,%d.png"
        P, K, X, HF, N, M = ("Triggers_cell0001~p", "Triggers_cell0002~k", "Triggers_cell0003~x", "Triggers_cell0004~f1half",
                             "Triggers_cell0005~n", "Triggers_cell0006~m")
        MT = {P: T, K: T + 100, X: T + 200, HF: T + 300, N: T + 400, M: T + 500}

        def put(root, folder, rel, im):
            q = os.path.join(root, folder, *rel.split("/"))
            os.makedirs(os.path.dirname(q), exist_ok=True)
            im.save(q)
            os.utime(q, (MT[folder], MT[folder]))
        put(mp, P, D % ("day", 0, 0), cut(0, 0))
        put(mp, P, D % ("day", 1, 1), cut(1, 1))
        put(mp, K, D % ("day", 1, 1), cut(1, 1))
        put(mp, K, D % ("night", 1, 1), cut(1, 1, (0, 0, 256, 512)))
        for sq in ((1, 1), (1, 0), (1, 2), (0, 1), (0, 2)):   # enough accepted chunks that the folder's 20% stays within
            put(mp, X, D % ("day", *sq), cut(*sq))
        put(mp, X, D % ("day", 0, 0), x3)
        for layer in ("night", "topo", "biome", "3"):       # other layers of the excluded square
            put(mp, X, D % (layer, 0, 0), Image.new("RGBA", (512, 512), (255, 0, 255, 255)))
        put(mp, X, D % ("night", 1, 0), cut(1, 0, (0, 0, 512, 300)))   # an accepted square's night image still flows
        put(mp, HF, D % ("day", 1, 1), cut(1, 1))
        put(mp, HF, D % ("day", 0, 0), f1x)
        put(mp, HF, D % ("night", 0, 0), Image.new("RGBA", (512, 512), (0, 255, 255, 255)))
        SAFE = [P, K, X]
        SHOWN = {P: {"0,0", "1,1"}, K: {"1,1"}, X: {"1,1", "1,0", "1,2", "0,1", "0,2"}}   # written from the fixture

        def tree(root, f):
            o = {}
            for d, _, fs in os.walk(os.path.join(root, f)):
                for x in fs:
                    q = os.path.join(d, x)
                    o[os.path.relpath(q, os.path.join(root, f)).replace("\\", "/")] = hashlib.sha256(open(q, "rb").read()).hexdigest()
            return o

        def expect(root, folders, shown):
            """PIL reference (as tests/jm_fix_test.py): a folder takes part in a square only where the fixture says that
            square is shown; other layers only from folders whose surface image is shown there; own pixels on top"""
            files = {f: tree(root, f) for f in folders}
            sq = lambda k: k.split("/")[-1][:-4]
            has = {f: {sq(k) for k in files[f]} for f in folders}
            out = {}
            for k in sorted(set().union(*files.values())):
                s = sq(k)
                have = [f for f in folders if s in shown[f] and k in files[f]]
                if not have:
                    continue
                for f in [f for f in folders if s in shown[f] or s not in has[f]]:
                    base = None
                    for g in sorted(have, key=MT.get):
                        if g != f:
                            im = Image.open(os.path.join(root, g, *k.split("/"))).convert("RGBA")
                            base = im if base is None else Image.alpha_composite(base, im)
                    if base is None:
                        continue
                    own = Image.open(os.path.join(root, f, *k.split("/"))).convert("RGBA") if k in files[f] else None
                    res = base if own is None else Image.alpha_composite(base, own)
                    if (own is None or res.tobytes() != own.tobytes()) and res.getchannel("A").getbbox():
                        out[f + "/" + k] = res
            return out

        STOP = "()=>{const s=window.__jmFixState;return s&&!['work','zip'].includes(s.phase)}"
        SNAP = """()=>({phase:window.__jmFixState.phase,error:window.__jmFixState.error,view:(window.__jmFixCheck||{}).view||null,
            check:window.__jmFixCheck||null,prompt:document.getElementById('jmFixOut').innerText.slice(0,400),
            note:document.getElementById('jmFixNote').innerText.slice(0,300),job:(window.__jmFix||{}).job||null,
            buttons:[...document.querySelectorAll('#jmFixOut [data-jmc]')].map(b=>b.dataset.jmc)})"""
        steps_log = []

        def run(path, press=None, page=None, tag=""):
            """press: {view: button key} for the asks this round expects; any other ask, an error or no result is a FAIL"""
            q = page or pg
            q.evaluate("window.__jmFix=null")
            t0 = q.evaluate("window.__jmFixState.tok")
            q.set_input_files("#jmFixDir", path)
            q.wait_for_function("t=>window.__jmFixState.tok>t", arg=t0, timeout=30000)
            q.wait_for_function(STOP, timeout=300000)
            steps = []
            while True:
                st = q.evaluate(SNAP)
                steps.append(st)
                if st["phase"] != "ask":
                    break
                k = (press or {}).get(st["view"])
                if not k or k not in st["buttons"]:
                    break
                q.click(f"#jmFixOut [data-jmc='{k}']")
                q.wait_for_function(STOP, timeout=300000)
            steps_log.append({"tag": tag, "steps": steps})
            print(f"   {tag} stops:", json.dumps([{k: v for k, v in x.items() if k in ("phase", "view", "job", "error", "buttons")} for x in steps], ensure_ascii=False)[:600])
            end = steps[-1]
            r = q.evaluate("window.__jmFix")
            ok = end["phase"] in ("ready", "idle") and r is not None
            check(ok, f"{tag}: the run ends with a result (phase {end['phase']}, view {end['view']}, error {end['error']}): {end['prompt'][:160]!r}")
            if not ok:
                r = {"names": ["<no result>"], "floors": [], "unknown": [], "why": {}, "excl": {}, "_zips": [], "_rgba": {}}
                return r
            r["_steps"] = steps
            got = {}
            for i in range(q.locator("#jmFixDl [data-jmfix]").count()):
                with q.expect_download(timeout=120000) as dl:
                    q.click(f"#jmFixDl [data-jmfix='{i}']")
                zp = os.path.join(tmp, f"dl{len(os.listdir(tmp))}.zip")
                dl.value.save_as(zp)
                with zipfile.ZipFile(zp) as z:
                    for n in z.namelist():
                        got[n] = (z.read(n), zp)
            r["_zips"] = sorted({v[1] for v in got.values()})
            r["_rgba"] = {n: Image.open(io.BytesIO(b)).convert("RGBA") for n, (b, _) in got.items()}
            return r

        def quals(x):
            f = {s["floor"]: s for s in x["floors"]}
            return {"folders": {k: sorted(v["folders"]) for k, v in f.items()}, "unknown": sorted(x["unknown"]), "why": x["why"],
                    "excl": x["excl"], "shown": x.get("shown"), "site": x.get("site"), "sim": x.get("sim")}

        def rgba_ok(r, want, tag):
            names = sorted(r["names"])
            check(names == sorted(want), f"{tag}: the zip holds exactly the images the fixture makes eligible: extra {sorted(set(names) - set(want))} missing {sorted(set(want) - set(names))}")
            badpx = [n for n in want if n in r["_rgba"] and r["_rgba"][n].tobytes() != want[n].tobytes()]
            check(not badpx and set(r["_rgba"]) == set(names), f"{tag}: every output decodes to the PIL reference RGBA: differing {badpx}")

        def nothing_at_00(r, tag, extra=()):
            bad = [n for n in r["names"] if n.startswith(X + "/") and n.endswith("/0,0.png")]
            bad += [n for n in r["names"] if n.startswith(HF + "/")]
            bad += [n for n in r["names"] if n.endswith("/0,0.png") and "/day/" not in n]   # no folder has another layer of 0,0 that may flow
            check(not bad, f"{tag}: the excluded square and the refused folder give and take nothing, in no layer: {bad}")
            k0 = [n for n in r["names"] if n.endswith("/day/0,0.png")]
            pure = rgba(cut(0, 0))
            check(all(rgba(r["_rgba"][n]) == pure for n in k0), f"{tag}: every surface image written at 0,0 is P's pure floor-3 copy, nothing of x3 or f1x: {k0}")

        x_before, hf_before = tree(mp, X), tree(mp, HF)
        r1 = run(mp, tag="B round 1 (fresh browser)")
        check(r1["_steps"][0]["phase"] != "ask" and len(r1["_steps"]) == 1, "B round 1: a fresh browser has no job record, the pick runs straight away")
        rec["B_round1"] = {k: v for k, v in r1.items() if not k.startswith("_")}
        print("   B round 1:", json.dumps(quals(r1), ensure_ascii=False)[:1500])
        print("   B round 1 names:", sorted(r1["names"]))
        check(not errs, f"B no page errors: {errs}")
        fl3 = {s["floor"]: s for s in r1["floors"]}.get(3, {})
        check(sorted(fl3.get("folders", [])) == sorted(SAFE), f"B real jmQuick: P, K, X are floor 3: {fl3.get('folders')}")
        check(HF in r1["unknown"] and r1["why"].get(HF, "") in ("0,0 這一格像第 1 層", "同時像第 1、3 層", "同時像第 3、1 層"),
              f"B the half-floor-1 folder is refused: {r1['why'].get(HF)}")
        check(r1["excl"].get(X) == ["0,0"], f"B X's 0,0 is excluded: {r1['excl'].get(X)}")
        check("0,0" not in (r1.get("shown") or {}).get(X, []) and "0,0" not in (r1.get("site") or {}).get(X, []) and "0,0" not in (r1.get("sim") or {}).get(X, []),
              f"B X's 0,0 is not shown, site or sim: shown {(r1.get('shown') or {}).get(X)} sim {(r1.get('sim') or {}).get(X)}")
        check({f: set((r1.get("shown") or {}).get(f, [])) for f in SAFE} == SHOWN, f"B shown squares as written from the fixture: {r1.get('shown')}")
        nothing_at_00(r1, "B round 1")
        check(K + "/overworld/night/1,0.png" in r1["names"], "B control: X's accepted square 1,0 still gives its night image to K")
        rgba_ok(r1, expect(mp, SAFE, SHOWN), "B round 1")
        check(tree(mp, X) == x_before and tree(mp, HF) == hf_before, "B the excluded and refused folders' files are unchanged on disk")
        # D: copy back, run again
        mp2 = os.path.join(tmp, "mp2")
        shutil.copytree(mp, mp2)
        for zp in r1["_zips"]:
            with zipfile.ZipFile(zp) as z:
                z.extractall(mp2)
        SHOWN3 = dict(SHOWN, **{N: {"1,1"}})
        SHOWN3[K] = SHOWN[K] | {"0,0", "1,0", "1,2", "0,1", "0,2"}   # what K received in round 1: P's / X's accepted copies
        SHOWN3[P] = SHOWN[P] | {"1,0", "1,2", "0,1", "0,2"}
        DONE = {"diff": "inspect"}   # every pack was copied back: 「這是上次那份，檢查各包」 -> all placed -> the page's done run
        r2 = run(mp2, DONE, tag="D round 2 (continued, job kept)")
        check(len(r2["_steps"]) == 2 and r2["_steps"][0]["view"] == "diff" and all(x["state"] == "placed" for x in (r2["_steps"][0]["check"] or {}).get("packs", [{"state": "?"}]))
              and r2["_steps"][0]["check"]["job"] == r1.get("job") and (r2.get("how") or {}).get("done") == len(r1["_zips"]),
              f"D round 2 (continued): the check finds round 1's job ({r1.get('job')}) with every pack placed and runs once more: {[(x['phase'], x['view']) for x in r2['_steps']]} how {r2.get('how')}")
        pf = newpage()
        r2f = run(mp2, page=pf, tag="D round 2 (fresh browser)")
        check(len(r2f["_steps"]) == 1 and r2f["names"] == [] and (r2f.get("how") or {}).get("nojob") == "none",
              f"D round 2 (fresh browser): no job record, runs straight away, nothing to do: {r2f['names']} how {r2f.get('how')}")
        qf = {k: v for k, v in quals(r2f).items()}
        q2a = {k: v for k, v in quals(r2).items()}
        check(qf == q2a, f"D round 2: the fresh browser decides as the continued flow: {json.dumps({k: (q2a[k], qf[k]) for k in q2a if q2a[k] != qf[k]}, ensure_ascii=False)[:600]}")
        rec["D_round2"] = {k: v for k, v in r2.items() if not k.startswith("_")}
        check(r2["names"] == [], f"D round 2 (output copied back): nothing more to do: {r2['names']}")
        q1, q2 = ({k: v for k, v in quals(x).items() if k not in ("shown", "site", "sim")} for x in (r1, r2))
        check(q2 == q1, f"D round 2 decides as round 1 (floors, refusals, exclusions): {json.dumps({k: (q1[k], q2[k]) for k in q1 if q1[k] != q2[k]}, ensure_ascii=False)[:800]}")
        check({f: set((r2.get("shown") or {}).get(f, [])) for f in SAFE} == {f: v for f, v in SHOWN3.items() if f in SAFE},
              f"D round 2 shown squares: what round 1 wrote is accepted by its own rules, X's 0,0 still not: {r2.get('shown')}")
        put(mp2, N, D % ("day", 1, 1), cut(1, 1))     # a new floor-3 folder
        r3 = run(mp2, DONE, tag="D round 3 (continued, new folder)")
        c3 = r3["_steps"][-1]["check"] or {}
        check(c3.get("job") == r1.get("job") and c3.get("view") == "done" and all(x["state"] == "placed" for x in c3.get("packs") or [{"state": "?"}]),
              f"D round 3 (continued): the check finds round 1's job, every pack placed, the page's done run: {[(x['phase'], x['view']) for x in r3['_steps']]}")
        rec["D_round3"] = {k: v for k, v in r3.items() if not k.startswith("_")}
        print("   D round 3 names:", sorted(r3["names"]))
        check(all(n.startswith(N + "/") for n in r3["names"]) and r3["names"], f"D round 3 (new folder): only the new folder takes anything: {sorted(r3['names'])}")
        check(r3["excl"].get(X) == ["0,0"] and HF in r3["unknown"], f"D round 3: X's 0,0 still excluded, the half-floor-1 folder still refused: {r3['excl'].get(X)}")
        check({f: set((r3.get("shown") or {}).get(f, [])) for f in SAFE + [N]} == SHOWN3, f"D round 3 shown squares (round-1 output is accepted by its own rules): {r3.get('shown')}")
        nothing_at_00(r3, "D round 3")
        rgba_ok(r3, expect(mp2, SAFE + [N], SHOWN3), "D round 3")
        for zp in r3["_zips"]:
            with zipfile.ZipFile(zp) as z:
                z.extractall(mp2)
        r4 = run(mp2, DONE, tag="D round 4 (continued, copied back again)")
        c4 = r4["_steps"][-1]["check"] or {}
        check(c4.get("job") == r3.get("job") and c4.get("view") == "done" and all(x["state"] == "placed" for x in c4.get("packs") or [{"state": "?"}]),
              f"D round 4: the check finds round 3's job ({r3.get('job')}), every pack placed, the page's done run (fp same goes there without asking; few/diff after 檢查各包): {c4}")
        r4f = run(mp2, page=pf, tag="D round 4 (fresh browser)")
        check(r4f["names"] == [] and r4f["excl"].get(X) == ["0,0"], f"D round 4 (fresh browser): nothing more, X's 0,0 still excluded: {r4f['names']}")
        pf.close()
        check(r4["names"] == [] and r4["excl"].get(X) == ["0,0"], f"D round 4 (copied back again): nothing more, X's 0,0 still excluded: {r4['names']}")
        x00 = lambda t: {k: v for k, v in t.items() if k.endswith("/0,0.png")}
        check(x00(tree(mp2, X)) == x00(x_before) and tree(mp2, HF) == hf_before,
              "D after every round X's 0,0 (every layer) and the refused folder are unchanged (X takes other squares, as K's night 1,1)")

        # ---------------- B2: sim cannot bring the excluded square back ----------------
        mps = os.path.join(tmp, "mps")
        for f in (P, K, X):
            shutil.copytree(os.path.join(mp, f), os.path.join(mps, f))
        # a small piece across x3's seam (half P's picture, half not) where the shared half has the most colours
        p00 = cut(0, 0)
        same = lambda b: sum(a == c for a, c in zip(x3.crop(b).tobytes(), p00.crop(b).tobytes())) / (4 * (b[2] - b[0]) * (b[3] - b[1]))
        box = max(((x, 232, x + 48, 280) for x in range(0, 465, 8)), key=lambda b: len(set(x3.crop((b[0], 232, b[2], 256)).tobytes()[i:i + 4] for i in range(0, 48 * 24 * 4, 4))))
        rec["B2_box"] = [box, same(box), len(set(x3.crop((box[0], 232, box[2], 256)).tobytes()[i:i + 4] for i in range(0, 48 * 24 * 4, 4)))]
        print("   B2 piece", rec["B2_box"])
        put(mps, M, D % ("day", 1, 1), cut(1, 1))
        piece = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        piece.paste(x3.crop(box), box[:2])
        put(mps, M, D % ("day", 0, 0), piece)
        sim = {}
        for agree in (0.9, 0.4):
            pg.evaluate(f"window.__JMFIX.AGREE={agree}")
            pg.evaluate("localStorage.removeItem('jmFixJobs')")
            rs = run(mps, tag=f"B2 AGREE {agree}")
            sim[agree] = {"sim": rs.get("sim"), "shown": rs.get("shown"), "excl": rs["excl"], "names": sorted(rs["names"])}
            xs = [n for n in rs["names"] if n.startswith(X + "/") and n.endswith("/0,0.png")] + [n for n in rs["names"] if n.endswith("/0,0.png") and "/day/" not in n]
            check("0,0" not in (rs.get("sim") or {}).get(X, []) and "0,0" not in (rs.get("shown") or {}).get(X, []) and rs["excl"].get(X) == ["0,0"] and not xs,
                  f"B2 AGREE {agree}: X's excluded 0,0 never enters via sim and gives nothing: sim {rs.get('sim')} {xs}")
            if agree == 0.4:
                kd = rs["_rgba"].get(K + "/overworld/day/0,0.png")
                below = kd is not None and kd.crop((0, 280, 512, 512)).tobytes() == p00.crop((0, 280, 512, 512)).tobytes()
                check(below, "B2 AGREE 0.4: K's 0,0 outside the small piece is P's picture, nothing of X's other half")
        pg.evaluate("window.__JMFIX.AGREE=0.9")
        rec["B2"] = sim
        check("0,0" not in (sim[0.9]["sim"] or {}).get(M, []) and "0,0" in (sim[0.4]["sim"] or {}).get(M, []),
              f"B2 control: the same kind of small piece (not excluded) enters via sim only once the test lowers AGREE: {sim[0.9]['sim'].get(M)} / {sim[0.4]['sim'].get(M)}")

        # ---------------- E: inventory, report only ----------------
        inv = []
        cases = [("f1half 0,0 (f3 top / f1 bottom)", [("day/1,1", cut(1, 1)), ("day/0,0", f1x)]),
                 ("onlycommon (f3 0,0 top half only)", [("day/0,0", half00)])]
        for (sx, sz) in ((0, 0), (1, 1), (1, 0), (1, 2), (0, 1)):
            for f, cf in ((1, cut1), (2, cut2)):
                for side, keep in (("bottom", (0, 256, 512, 512)), ("right", (256, 0, 512, 512))):
                    im = cut(sx, sz)
                    im.paste(cf(sx, sz).crop(keep), keep[:2])
                    anc = (1, 1) if (sx, sz) != (1, 1) else (1, 2)
                    cases.append((f"f3 {sx},{sz} {side} half from floor {f}", [("day/%d,%d" % anc, cut(*anc)), ("day/%d,%d" % (sx, sz), im)]))
        for name, tiles in cases:
            row_ = {"case": name, "real": detect("Triggers_inv", tiles)}
            for fl in (1, 2, 3):
                row_[f"forced{fl}"] = detect("Triggers_inv", tiles, [fl])
            row_["metrics"] = metrics([[k, *map(int, k[4:].split(",")), im] for k, im in tiles])
            inv.append(row_)
            print("   E", name, "| real:", row_["real"]["floor"], row_["real"]["why"], "|",
                  " ".join(f"f{fl}:{row_[f'forced{fl}']['floor']}/{row_[f'forced{fl}']['why'] or 'shown ' + ','.join(row_[f'forced{fl}']['shown'])}" for fl in (1, 2, 3)))
        rec["E"] = inv
        rec["stops"] = steps_log
        br.close()
finally:
    srv.shutdown()
    shutil.rmtree(tmp, ignore_errors=True)
    if os.environ.get("JMFIX_CELL_OUT"):
        json.dump(rec, open(os.environ["JMFIX_CELL_OUT"], "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)

if fails:
    print(f"{len(fails)} FAILED")
    sys.exit(1)
print("ALL PASSED")
