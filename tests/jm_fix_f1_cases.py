"""F1 A/C v15.0.36, plan v3: numeric contracts plus real PNG/browser cases.

Exact numeric boundaries run the detector's source with isolated jmQuick/jmFixTile
dependencies; the live page's functions are never replaced.
The image cases use the real detector, sim, merger and downloadable ZIPs. Reference
pixels are changed in browser memory only; no website tile or player file is edited.
"""
import base64
import hashlib
import io
import os
import zipfile
from PIL import Image


def run_cases(pg, run, check, put, tmp, fl_canvas, cut2, reg2, stamp):
    # Numeric orchestration: keep n/med exact instead of depending on JPEG rounding.
    def detect(metrics, reverse=False):
        return pg.evaluate("""async ({metrics,reverse})=>{
          const checks=window.__jmFixChecks;
          const quick=async(g,r)=>{g.state=r.f===1?'f1':'few'};
          const tile=async(it,r)=>metrics.find(v=>v.x===it.rx&&v.z===it.rz).scores[r.f]||[0,null];
            const a=reverse?metrics.slice().reverse():metrics;
            const F={label:'Triggers_numeric',tiles:new Map(a.map(v=>['day/'+v.x+','+v.z,new File([],'test.png')]))};
            const refs=(reverse?[3,2,1]:[1,2,3]).map(f=>({f}));
            const call=new Function('JMFIX','JMFIX_SKIP','JMIDS','jmQuick','jmFixTile',
              'jmFixWeightedMedian','jmFixOverLimit','jmFixOwnOk','F','refs','cv',
              'return ('+checks.detect.toString()+')(F,refs,cv)');
            await call(window.__JMFIX,'0,-1',()=>({}),quick,tile,checks.weightedMedian,
              checks.overLimit,checks.ownOk,F,refs,document.createElement('canvas'));
            return {floor:F.floor,why:F.why,shown:[...F.shown],site:[...F.site],excl:[...F.excl]};
          }""", {"metrics": metrics, "reverse": reverse})

    def row(x, n, med, bad, other=None):   # v15.1.0: bad (chunks above OWN) is always given explicitly; other = [n, med, bad]
        scores = {"1": [n, med, bad]}
        if other:
            scores["3"] = other
        return {"x": x, "z": 1, "scores": scores}

    boundary = [row(i, 1000, 1 if i <= 8 else 30, 0 if i <= 8 else 1000) for i in range(1, 11)]
    exact = detect(boundary)
    check(exact["floor"] == 1 and exact["excl"] == ["9,1", "10,1"]
          and exact["shown"] == [f"{i},1" for i in range(1, 9)],
          "F1 #1/#9c numeric: 2000/10000 is accepted; the bad square stays excluded")
    over = detect(boundary[:-1] + [row(10, 1001, 30, 1001)])
    check(over["floor"] is None and "超過 20%" in over["why"],
          "F1 #2 numeric: one more bad chunk beyond the exact 20% boundary is refused")
    low = detect([row(1, 900, 1, 0), row(2, 30, 30, 30), row(3, 30, 30, 30)])
    high = detect([row(i, 30, 1, 0) for i in range(1, 5)] + [row(5, 100, 30, 100)])
    check(low["floor"] == 1 and high["floor"] is None,
          "F1 #3 numeric: chunk weights, not the count of good/bad squares, decide")
    empty = detect([row(1, 29, 0, 0)])
    check(empty["floor"] is None and empty["why"] == "沒有可比對的地面圖",
          "F1 #8 numeric: empty Q is not accepted as zero percent")
    mixed_rows = [row(9, 990, 0, 0), row(2, 30, 30, 30, [30, 10, 0]), row(-1, 30, 0, 0, [30, 8, 0])]
    mixed = detect(mixed_rows)
    check(mixed["floor"] is None and mixed["why"] == "2,1 這一格像第 3 層"
          and detect(mixed_rows, True) == mixed,
          "F1 #7 numeric: a common square does not refuse; a true other-floor square still does, the reason ordered by that square's coordinate and floor")
    majority = detect([row(1, 49, 0, 0), row(2, 51, 30, 51)])
    check(majority["floor"] is None and "部分佔 51.00%" in majority["why"],
          "F1 #9b numeric: a bad majority is refused by the ratio first")
    values = pg.evaluate("""()=>[
      window.__jmFixChecks.weightedMedian([{n:2,med:8},{n:2,med:30}]),
      window.__jmFixChecks.weightedMedian([{n:1,med:8},{n:2,med:30}]),
      window.__jmFixChecks.weightedMedian([{n:37,med:19}]),
      window.__jmFixChecks.weightedMedian([{n:1,med:30},{n:1,med:2},{n:1,med:9}]),
      window.__jmFixChecks.overLimit(2001,10000),window.__jmFixChecks.overLimit(2000,10000)]""")
    check(values == [8, 30, 19, 9, True, False],
          "F1 #9a/#9c numeric: weighted median half/crossing/single/tied weights; integer ratio boundary")

    # Real first-floor PNGs. Use site cuts with different coverage, never player data.
    cut, expl = fl_canvas(1, 5120, 70, 70)
    regions = sorted(((expl(x, z), x, z) for x in range(10) for z in range(10)), reverse=True)
    anchor, square = regions[0][1:], regions[1][1:]
    sx, sz = square
    import jm_fix_snap   # the frozen site map (tests/jm_fix_snap.py), the same one fl_canvas and the page use
    mask = Image.open(jm_fix_snap.explored(1)).convert("L")
    def overlap(x, y):
        return sum(bool(mask.getpixel((sx*32+cx-4, sz*32+cz-4)))
                   for cx in range(x//16, x//16+8) for cz in range(y//16, y//16+8))
    _, px, pz = max((overlap(x, y), x, y) for x in range(16, 369, 16) for y in range(16, 369, 16))
    box = (px, pz, px+128, pz+128)
    root = os.path.join(tmp, "f1_exclusion")
    h, e, fresh = "Triggers_f1_site", "Triggers_f1_excluded", "Triggers_f1_empty"
    day = "overworld/day/%d,%d.png"
    full, piece = cut(*square), cut(*square, box)
    for folder in (h, e, fresh):
        put(folder, day % anchor, cut(*anchor), stamp, root)
    put(h, day % square, full, stamp, root)
    put(e, day % square, piece, stamp+1, root)
    for layer in ("night", "topo", "biome", "4"):
        put(e, f"overworld/{layer}/{sx},{sz}.png", Image.new("RGBA", (512, 512), (255, 0, 255, 255)), stamp+9, root)
        if layer != "4":
            put(h, f"overworld/{layer}/{sx},{sz}.png", cut(*square, (0, 0, 256, 512)), stamp, root)
    put(e, "overworld/day/0,-1.png", cut(0, -1), stamp, root)
    put(e, "overworld/night/9,9.png", b"not a png", stamp, root)
    def hashes(path):
        return {os.path.relpath(os.path.join(d, f), path): hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest()
                for d, _, fs in os.walk(path) for f in fs}
    before = hashes(root)
    # Make the chosen patch unlike the reference while retaining a large site anchor.
    pg.evaluate("""async ([rx,rz,x,z])=>{const ref=await window.__jmRef(1);window.__f1SavedRef=ref.px.slice();
      for(let y=0;y<ref.N;y++)for(let p=0;p<ref.N;p++){
        const bx=ref.J.x0+p*4+2,bz=ref.J.z0+y*4+2;
        if(bx>=rx*512+x&&bx<rx*512+x+128&&bz>=rz*512+z&&bz<rz*512+z+128){
          const i=(y*ref.N+p)*4;for(let k=0;k<3;k++)ref.px[i+k]=ref.px[i+k]<128?255:0}}}""", [sx, sz, px, pz])
    try:
        # Real-PNG boundary as well as the exact numeric contracts above: 64 bad
        # chunks / (256 good + 64 bad), then add precisely one bad chunk.
        edge_root = os.path.join(tmp, "f1_boundary")
        edge_folder = "Triggers_f1_boundary"
        good_edge = cut(*anchor, (32, 32, 288, 288))
        one_more = piece.copy()
        extra_box = (px+128, pz, px+144, pz+16)
        one_more.paste(full.crop(extra_box), extra_box[:2])
        png_items = []
        for im, pos in ((good_edge, anchor), (piece, square), (one_more, square)):
            stream = io.BytesIO(); im.save(stream, format="PNG")
            png_items.append([base64.b64encode(stream.getvalue()).decode(), *pos])
        edge_metrics = pg.evaluate("""async items=>{
          const ref=await window.__jmRef(1),cv=document.createElement('canvas');cv.width=cv.height=128;
          const x=cv.getContext('2d'),rows=[];
          for(const [data,rx,rz] of items){const f=new File([Uint8Array.from(atob(data),c=>c.charCodeAt(0))],'test.png');
            rows.push(await window.__jmFixChecks.tile({f,rx,rz},ref,x))}return rows}""", png_items)
        check([r[0] for r in edge_metrics] == [256, 64, 65] and edge_metrics[0][1] <= 25
              and all(r[1] > 25 for r in edge_metrics[1:]),
              f"F1 #1/#2 PNG prerequisites: actual tile measurements {edge_metrics}")
        put(edge_folder, day % anchor, good_edge, stamp, edge_root)
        put(edge_folder, day % square, piece, stamp, edge_root)
        edge = run(edge_root)
        check(edge["floors"] and edge["floors"][0]["floor"] == 1
              and f"{sx},{sz}" in edge["excl"].get(edge_folder, []),
              "F1 #1 PNG: exactly 64/320=20% is accepted and the bad square excluded")
        put(edge_folder, day % square, one_more, stamp, edge_root)
        edge = run(edge_root)
        check(edge_folder in edge["unknown"] and "超過 20%" in edge["why"].get(edge_folder, ""),
              "F1 #2 PNG: adding one actual chunk (65/321) refuses the folder")
        result = run(root)
        # onchange intentionally clears the input; reconstruct the same two PNGs
        # rather than reading the now-empty FileList or changing that UI behavior.
        pngs = [base64.b64encode(open(os.path.join(root, folder, *(day % square).split("/")), "rb").read()).decode()
                for folder in (h, e)]
        metrics = pg.evaluate("""async ([h,e,rx,rz])=>{
          const ref=await window.__jmRef(1),cv=document.createElement('canvas');cv.width=cv.height=128;
          const x=cv.getContext('2d');
          const get=data=>new File([Uint8Array.from(atob(data),c=>c.charCodeAt(0))],'test.png');
          return {h:await window.__jmFixChecks.tile({f:get(h),rx,rz},ref,x),e:await window.__jmFixChecks.tile({f:get(e),rx,rz},ref,x)}}""", [*pngs, sx, sz])
        coord = f"{sx},{sz}"
        drawn = [(a, b) for a, b in zip(piece.getdata(), full.getdata()) if a[3]]
        colors = len({a for a, b in drawn if a == b})
        check(metrics["h"][0] >= 30 and metrics["h"][1] <= 25 and coord in result["site"].get(h, [])
              and metrics["e"][0] >= 30 and metrics["e"][1] > 25
              and len(drawn) >= 1024 and all(b[3] for a, b in drawn)
              and sum(a == b for a, b in drawn) >= .9*len(drawn) and colors >= 32,
              f"F1 #4 PNG prerequisites: site={metrics['h']}, excluded={metrics['e']}, drawn={len(drawn)}, colors={colors}")
        check(coord in result["excl"].get(e, []) and coord not in result["shown"].get(e, [])
              and coord not in result["sim"].get(e, []) and coord not in result["site"].get(e, []),
              "F1 #4 PNG: the excluded piece cannot re-enter shown/site/sim despite matching a site copy")
        forbidden = e+"/overworld/"
        check(not any(n.startswith(forbidden) and n.endswith(f"/{coord}.png") for n in result["names"])
              and not any(n.endswith(f"/4/{coord}.png") for n in result["names"]),
              "F1 #5 PNG: excluded day/night/topo/biome/cave copies neither receive nor supply")
        zips = {}
        for i in range(pg.locator("#jmFixDl [data-jmfix]").count()):
            with pg.expect_download(timeout=120000) as download:
                pg.click(f"#jmFixDl [data-jmfix='{i}']")
            with zipfile.ZipFile(download.value.path()) as archive:
                zips.update({n: archive.read(n) for n in archive.namelist()})
        want = fresh+f"/overworld/day/{coord}.png"
        check(want in zips and Image.open(io.BytesIO(zips[want])).convert("RGBA").tobytes() == full.tobytes(),
              "F1 #5 PNG: a new target receives the site copy pixel-for-pixel")
        for layer in ("night", "topo", "biome"):
            name = fresh+f"/overworld/{layer}/{coord}.png"
            check(name in zips and Image.open(io.BytesIO(zips[name])).convert("RGBA").tobytes()
                  == cut(*square, (0, 0, 256, 512)).tobytes(),
                  f"F1 #5 PNG: {layer} comes only from the site copy, never excluded magenta pixels")
        check(hashes(root) == before, "F1 PNG: browser analysis/download does not modify input files")
        for name, data in zips.items():
            path = os.path.join(root, *name.split("/")); os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, "wb").write(data)
        again = run(root)
        check(not again["names"] and "已經完整" not in pg.inner_text("#jmFixOut"),
              "F1 PNG: applying the repair then rerunning produces no patch and still reports exclusions")
        lone = os.path.join(tmp, "f1_lone")
        for rel in (day % anchor, day % square, "overworld/day/0,-1.png", "overworld/night/9,9.png"):
            put(e, rel, open(os.path.join(root, e, *rel.split("/")), "rb").read(), stamp, lone)
        single = run(lone);text = pg.inner_text("#jmFixOut")
        check(not single["names"] and "只有 1 個資料夾" in text and "不用修復" in text
              and "和網站地圖不一致" in text and "0,-1" in text and "讀不到" in text,
              "F1 #6 PNG: a lone folder lists excluded, login and unreadable images")
    finally:
        pg.evaluate("""async()=>{(await window.__jmRef(1)).px.set(window.__f1SavedRef);delete window.__f1SavedRef}""")

    # Actual directory selection for C; zero timestamps are represented by os.utime(0).
    croot = os.path.join(tmp, "f1_recent")
    a, b = "Triggers_new_a", "Triggers_new_b"
    for folder in (a, b):
        put(folder, "overworld/day/0,-1.png", cut(0, -1), stamp, croot)
    put(a, "overworld/day/0,-1.png", cut(0, -1), stamp+1, croot)
    recent = run(croot)
    check(recent["recent"] == [a] and "若這是你剛連到的分流" in pg.inner_text("#jmFixOut")
          and set(recent["unknown"]) == {a, b}, "F1 #10 PNG: latest login-only folder prompts; older unknown is still listed")
    put(b, "overworld/day/0,-1.png", cut(0, -1), stamp+1, croot)
    check(run(croot)["recent"] == [a, b], "F1 #10 PNG: all equally recent unknown folders are listed")
    for folder in (a, b):
        put(folder, "overworld/day/0,-1.png", cut(0, -1), 0, croot)
    unknown = run(croot)
    check(unknown["recent"] == [] and "最近" not in pg.inner_text("#jmFixOut")
          and set(unknown["unknown"]) == {a, b}, "F1 #10 PNG: missing valid times never claim recency; reasons remain")
    timestamps = pg.evaluate("""()=>window.__jmFixChecks.folders([NaN,Infinity,-1,0,123].map((t,i)=>({name:'0,-1.png',
      webkitRelativePath:'mp/Triggers_time/overworld/day/'+i+',0.png',lastModified:t})))[0].latest""")
    check(timestamps == 123, "F1 time contract: NaN/infinity/nonpositive metadata cannot poison recency")
    check("每次連到新的分流，都要再跑一次" in pg.locator("#jmFix").text_content()
          and "只重新分析不會修改遊戲裡的地圖" in pg.locator("#jmFix").text_content(),
          "F1 C instructions explain new instances and applying downloaded files")
