"""v15.0.37 (GPT spec after TRACE4): the identification matrix for cross-floor common squares.

Numeric cases run the detector's source with isolated jmQuick/jmFixTile/JMIDS (as jm_fix_f1_cases.py does); every case
also runs with the floors in reverse order and must give the same result. Image cases run the real detector (aligned
jmFixTile, the site's maps) on site cuts only, never player data. The multi-round copy-back checks live in jm_fix_test.py.
"""
import base64
import io

from PIL import Image


def run_common_cases(pg, check, fl_canvas, cut, cut2, reg2):
    def detect(metrics, hits=(1,), known=None):
        def one(reverse):
            return pg.evaluate("""async ({metrics,hits,known,reverse})=>{
              const checks=window.__jmFixChecks;
              const quick=async(g,r)=>{g.state=hits.includes(r.f)?'f1':'few'};
              const tile=async(it,r)=>(metrics.find(v=>v.x===it.rx&&v.z===it.rz).scores[r.f])||[0,null];
              const a=reverse?metrics.slice().reverse():metrics;
              const F={label:'Triggers_numeric',tiles:new Map(a.map(v=>['day/'+v.x+','+v.z,new File([],'test.png')]))};
              const refs=(reverse?[3,2,1]:[1,2,3]).map(f=>({f}));
              const call=new Function('JMFIX','JMFIX_SKIP','JMIDS','jmQuick','jmFixTile',
                'jmFixWeightedMedian','jmFixOverLimit','jmFixOwnOk','F','refs','cv',
                'return ('+checks.detect.toString()+')(F,refs,cv)');
              await call(window.__JMFIX,'0,-1',()=>(known==null?{}:{Triggers_numeric:known}),quick,tile,checks.weightedMedian,
                checks.overLimit,checks.ownOk,F,refs,document.createElement('canvas'));
              return {floor:F.floor,why:F.why,shown:[...F.shown].sort(),site:[...F.site].sort(),excl:[...F.excl].sort(),common:[...F.common].sort()};
            }""", {"metrics": metrics, "hits": list(hits), "known": known, "reverse": reverse})
        a, b = one(False), one(True)
        a["stable"] = a == b
        a["rev"] = b
        return a

    def row(x, own=None, **other):   # own = [n, med, bad] on floor 1; other floors as f2=[n, med, bad], f3=[n, med, bad] (v15.1.0: bad always explicit)
        s = {}
        if own:
            s["1"] = own
        for k, v in other.items():
            s[k[1:]] = v
        return {"x": x, "z": 1, "scores": s}

    U = row(1, [500, 2, 0])                                         # floor 1 only: the distinguishing square
    r = detect([U])
    check(r["floor"] == 1 and r["common"] == [] and r["shown"] == ["1,1"] and r["stable"],
          f"v37 matrix numeric (own only): accepted, nothing common: {r}")
    r = detect([U, row(2, [300, 3, 0], f3=[300, 5, 0])])
    check(r["floor"] == 1 and r["common"] == ["2,1"] and r["shown"] == ["1,1", "2,1"] and r["site"] == ["1,1", "2,1"] and r["stable"],
          f"v37 matrix numeric (common): own <= OWN and another floor <= OTHER marks the square common, the folder stays: {r}")
    r = detect([U, row(2, [300, 25, 0], f2=[300, 20, 0], f3=[300, 20, 0])])
    check(r["floor"] == 1 and r["common"] == ["2,1"] and r["stable"],
          f"v37 matrix numeric (common at both bounds, two other floors): OWN 25 and OTHER 20 are inclusive: {r}")
    r = detect([U, row(2, [300, 25.01, 300], f3=[300, 5, 0])])
    check(r["floor"] is None and r["why"] == "2,1 這一格像第 3 層" and r["common"] == [] and r["stable"],
          f"v37 matrix numeric (true other floor): own above OWN by 0.01 and another floor matching refuses the folder: {r}")
    r = detect([U, row(2, [300, 3, 0], f3=[300, 20.01, 300])])
    check(r["floor"] == 1 and r["common"] == [] and r["stable"],
          f"v37 matrix numeric (other floor 0.01 above OTHER): not common, own square accepted: {r}")
    r = detect([U, row(2, [29, 0, 0], f3=[300, 5, 0])])
    check(r["floor"] is None and r["why"] == "2,1 這一格像第 3 層" and r["stable"],
          f"v37 matrix numeric (own evidence short, NMIN-1 chunks): another-floor match still refuses, never 'common': {r}")
    r = detect([U, row(2, None, f3=[300, 5, 0])])
    check(r["floor"] is None and r["why"] == "2,1 這一格像第 3 層" and r["stable"],
          f"v37 matrix numeric (own floor not comparable there): another-floor match refuses: {r}")
    r = detect([U, row(2, [30, 3, 0], f3=[30, 5, 0])])
    check(r["floor"] == 1 and r["common"] == ["2,1"] and r["stable"],
          f"v37 matrix numeric (exactly NMIN chunks on both): common: {r}")
    r = detect([row(1, [300, 3, 0], f3=[300, 5, 0]), row(2, [300, 4, 0], f2=[300, 6, 0])])
    check(r["floor"] is None and r["why"] == "能比對的格都和其他層相同，分不出是第 1 層" and r["stable"],
          f"v37 matrix numeric (only common squares): the floor cannot be told, refused: {r}")
    r = detect([row(1, [400, 3, 0], f3=[400, 5, 0]), row(2, [100, 30, 100])])   # 100/500 = 20%: the ratio passes, then the floor rule
    check(r["floor"] is None and r["why"] == "能比對的格都和其他層相同，分不出是第 1 層" and r["excl"] == ["2,1"] and r["stable"],
          f"v37 matrix numeric (common plus an excluded square only): an excluded square is no evidence of the floor: {r}")
    r = detect([row(1, [100, 2, 0]), row(2, [300, 3, 0], f3=[300, 5, 0]), row(3, [100, 30, 100])])
    check(r["floor"] == 1 and r["excl"] == ["3,1"] and r["common"] == ["2,1"] and r["stable"],
          f"v37 matrix numeric (quality): common chunks count in the 20% ratio (100/500 accepted): {r}")
    r = detect([row(1, [100, 2, 0]), row(2, [300, 3, 0], f3=[300, 5, 0]), row(3, [101, 30, 101])])
    check(r["floor"] is None and "超過 20%" in r["why"] and r["stable"],
          f"v37 matrix numeric (quality): one more bad chunk is still refused with a common square present: {r}")
    r = detect([row(1, [100, 2, 0]), row(2, [300, 24, 0], f3=[300, 1, 0]), row(3, [300, 24, 0], f3=[300, 1, 0])])
    check(r["floor"] == 1 and r["common"] == ["2,1", "3,1"] and r["stable"],
          f"v37 matrix numeric (quality): common squares in the weighted median (24, within OWN): {r}")
    r = detect([U, row(2, [300, 3, 0], f3=[300, 5, 0])], hits=(1, 3))
    rv = r["rev"]   # the order of the floors in the text follows refs (unchanged since v15.0.36); the rest must not
    hit = lambda w: sorted(w[len("同時像第 "):-len(" 層")].split("、")) if w.startswith("同時像第 ") and w.endswith(" 層") else None
    check(r["floor"] is None and r["why"] == "同時像第 1、3 層" and r["shown"] == [] and r["site"] == []
          and rv["floor"] is None and hit(rv["why"]) == hit(r["why"]) == ["1", "3"] and rv["shown"] == [] and rv["site"] == [],
          f"v37 matrix numeric (folder matches two floors): refused before any square in both orders, the same floors, nothing shown: {r}")
    r = detect([U, row(2, [300, 3, 0], f3=[300, 5, 0])], known=3)
    check(r["floor"] is None and r["why"] == "資料夾是第 3 層，內容卻像第 1 層" and r["stable"],
          f"v37 matrix numeric (known id disagrees): still refused: {r}")

    # v15.1.0 (GPT 2026-12-02, f1half): a square matches its own floor only with at most 20% of its chunks above OWN.
    r = detect([U, row(2, [100, 3, 20])])
    check(r["floor"] == 1 and r["excl"] == [] and r["shown"] == ["1,1", "2,1"] and r["stable"],
          f"v151 ratio numeric (exactly 20/100 bad chunks): the square is accepted: {r}")
    r = detect([U, row(2, [100, 3, 21])])
    check(r["floor"] == 1 and r["excl"] == ["2,1"] and r["shown"] == ["1,1"] and r["site"] == ["1,1"] and r["common"] == []
          and r["stable"],
          f"v151 ratio numeric (21/100 bad, median passes, no other floor): excluded, never shown or site: {r}")
    r = detect([U, row(2, [300, 3, 61], f3=[300, 5, 0])])
    check(r["floor"] is None and r["why"] == "2,1 這一格像第 3 層" and r["common"] == [] and r["stable"],
          f"v151 ratio numeric (over 20% bad and another floor matches): not common, the folder is refused: {r}")
    r = detect([U, row(2, [100, 3])])   # 100/600 chunks: the folder ratio stays under 20%, only the square is tested
    check(r["floor"] == 1 and r["excl"] == ["2,1"] and "2,1" not in r["shown"] and r["stable"],
          f"v151 ratio numeric (bad count missing): never treated as 0, the square does not pass: {r}")
    tv = pg.evaluate("""async ()=>{
      const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d');g.fillStyle='rgb(100,100,100)';g.fillRect(0,0,512,512);
      const f=new File([await new Promise(r=>c.toBlob(r,'image/png'))],'0,0.png',{type:'image/png'});
      const N=130,mk=split=>{const px=new Uint8ClampedArray(N*N*4);for(let z=0;z<N;z++)for(let x=0;x<N;x++){const i=(z*N+x)*4,v=x<split?125:126;px[i]=px[i+1]=px[i+2]=v;px[i+3]=255}
        return {J:{x0:0,z0:0},N,px,mask:()=>true}};
      const x=document.createElement('canvas').getContext('2d',{willReadFrequently:true}),t=window.__jmFixChecks.tile;
      return {half:await t({f,rx:0,rz:0},mk(64),x),all25:await t({f,rx:0,rz:0},mk(N),x),
              b25:window.__jmFixChecks.badChunk(25),b25p:window.__jmFixChecks.badChunk(25.000001)}}""")
    check(tv["half"] == [1024, 26, 512] and tv["all25"] == [1024, 25, 0] and tv["b25"] is False and tv["b25p"] is True,
          f"v151 ratio tile (synthetic image): a chunk exactly 25 apart is not bad, 26 apart is; median and n unchanged: {tv}")

    # Image cases: the real detector on site cuts.
    cut1, _ = fl_canvas(1, 5120, 70, 70)

    def png(im):
        b = io.BytesIO()
        im.save(b, "PNG")
        return base64.b64encode(b.getvalue()).decode()

    def real(label, tiles):
        return pg.evaluate("""async ({label,tiles})=>{
          const refs=await Promise.all([1,2,3].map(f=>window.__jmRef(f)));
          const F={label,tiles:new Map(tiles.map(([k,b])=>[k,new File([Uint8Array.from(atob(b),c=>c.charCodeAt(0))],k.split('/')[1],{type:'image/png'})]))};
          await window.__jmFixChecks.detect(F,refs,document.createElement('canvas'));
          return {floor:F.floor,why:F.why,shown:[...F.shown].sort(),excl:[...F.excl].sort(),common:[...F.common].sort()};
        }""", {"label": label, "tiles": [[k, png(v)] for k, v in tiles]})

    half00 = cut(0, 0, (0, 0, 512, 256))     # floor 3, square 0,0, top half: shared with floor 1 (TRACE4: f1 [204, 15.19])
    r = real("Triggers_fix00031~uniq", [("day/1,1", cut(1, 1))])
    check(r["floor"] == 3 and r["common"] == [] and r["shown"] == ["1,1"], f"v37 matrix image (own only): {r}")
    r = real("Triggers_fix00032~common", [("day/1,1", cut(1, 1)), ("day/0,0", half00)])
    check(r["floor"] == 3 and r["common"] == ["0,0"] and r["shown"] == ["0,0", "1,1"],
          f"v37 matrix image (common): floor 3's 0,0 top half is common with floor 1, the folder is floor 3 and 0,0 is shown: {r}")
    r = real("Triggers_fix00033~onlycommon", [("day/0,0", half00)])
    check(r["floor"] is None and (r["why"].startswith("同時像") or r["why"] == "能比對的格都和其他層相同，分不出是第 3 層"),
          f"v37 matrix image (only the common square): refused, the floor cannot be told: {r}")
    r = real("Triggers_fix00034~other", [("day/1,1", cut(1, 1)), ("day/%d,%d" % reg2, cut2(*reg2, (0, 0, 192, 192)))])
    check(r["floor"] is None and r["why"] == "%d,%d 這一格像第 2 層" % reg2, f"v37 matrix image (true other floor): {r}")
    f1x = cut(0, 0)                          # floor 1's own map pasted over floor 3's 0,0 bottom half: unlike floor 3 there
    f1x.paste(cut1(0, 0).crop((0, 256, 512, 512)), (0, 256))
    r = real("Triggers_fix00035~f1half", [("day/1,1", cut(1, 1)), ("day/0,0", f1x)])
    check(not (r["floor"] == 3 and "0,0" in r["shown"]),
          f"v37 matrix image (floor 1 content where floor 3 differs): 0,0 is never shown as floor 3: {r}")
    check(r["floor"] is None and r["why"] == "0,0 這一格像第 1 層",
          f"v151 ratio image (f1half): 0,0 has over 20% chunks unlike floor 3, still matches floor 1, the folder is refused: {r}")
    r = real("Triggers_ba411067~7be9~4787~a9dc~da5c74995cb4", [("day/1,1", cut(1, 1)), ("day/0,0", half00)])
    check(r["floor"] is None and "第 2 層" in r["why"] and "第 3 層" in r["why"], f"v37 matrix image (known id disagrees): {r}")
    return pg
