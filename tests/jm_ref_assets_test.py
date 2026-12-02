"""Synthetic publisher gate tests; no project repo, website data or production files are modified."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("gate", ROOT / "tools/jm_check_reference_tiles.py")
gate = importlib.util.module_from_spec(spec); spec.loader.exec_module(gate)


def write_img(p, fmt, size, color=10):
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB" if fmt == "JPEG" else "L", size, color if fmt == "PNG" else (color, color, color)).save(p, fmt)


def fixture(root):
    (root / "src").mkdir()
    (root / "data.js").write_text('window.SAO={MAP:4980};', encoding="utf-8")
    (root / "data23.js").write_text('window.SAO23={floors:{2:{map:{x0:-1062,z0:-1062,size:2124}},3:{map:{x0:-253,z0:-79,size:1700}}}};', encoding="utf-8")
    meta = {str(f): {"date": "2026-11-29", "pct": 1, "chunks": 10} for f in (1, 2, 3)}
    (root / "jmmeta.js").write_text('window.SAO_JM='+json.dumps(meta)+';', encoding="utf-8")
    # Use production geometry helpers; the surrounding data object is a synthetic fixture.
    page = (ROOT / "src/index.html").read_text(encoding="utf-8")
    def line(a):
        i=page.index(a); return page[i:page.index('\n',i)]
    i=page.index('const jmFrame=f=>'); end=page.index(';\n',page.index('mw:Math.max',i))+2
    frame=page[i:end]
    block='''const FLOORS={1:{map:{size:S1.MAP,x0:70,z0:70,tiles:"tiles/f1jm",tileFull:5120}},2:S23.floors[2],3:S23.floors[3]};
[2,3].forEach(f=>{const m=FLOORS[f].map,j=window.SAO_JM[String(f)];if(j)Object.assign(m,{tiles:`tiles/f${f}jm`,tileFull:f===2?2304:1792})});
Object.entries(FLOORS).forEach
'''
    (root/"src/index.html").write_text(block+frame+'// floors with no wiki map\n'+line('const JMV=(f=FL)')+'\n'+line('const JMFLS=()=>')+'\n',encoding="utf-8")
    for r in gate.frames(root):
        for rel,fmt,size in gate.expected(r): write_img(root/rel,fmt,size)
    return meta


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.STDOUT, text=True).strip()


with tempfile.TemporaryDirectory(prefix="jmref-publisher-test-") as td:
    root=Path(td); meta=fixture(root)
    # All git writes are to a disposable synthetic fixture, never the user's repository.
    git(root,"init","-q");git(root,"add",".");git(root,"-c","user.name=Fixture","-c","user.email=fixture@example.invalid","commit","-qm","synthetic fixture");base=git(root,"rev-parse","HEAD")
    r=gate.check(root,base);assert r["assets"]==41; print("ok publisher complete 41 assets; geometry 25/9/4")
    target=root/"tiles/f1jm/1/4_4.jpg"; original=target.read_bytes()
    def rejected(name, fn, expected):
        try: fn()
        except Exception as e:
            assert expected in str(e),(name,str(e));print("ok",name,"::",str(e));return
        raise AssertionError(name+" accepted")
    target.unlink();rejected("missing required tile",lambda:gate.check(root),"missing");target.write_bytes(original)
    write_img(target,"JPEG",(255,256));rejected("wrong tile dimensions",lambda:gate.check(root),"invalid reference format/size");target.write_bytes(original)
    target.write_bytes(b"not an image");rejected("corrupt JPEG",lambda:gate.check(root),"cannot identify image");target.write_bytes(original)
    mask=root/"tiles/f2jm/explored.png"; oldmask=mask.read_bytes();write_img(mask,"PNG",(134,133));rejected("wrong explored dimensions",lambda:gate.check(root),"invalid reference format/size");mask.write_bytes(oldmask)
    extra=root/"tiles/f3jm/1/2_2.jpg";write_img(extra,"JPEG",(256,256));rejected("unexpected tile",lambda:gate.check(root),"extra");extra.unlink()
    write_img(target,"JPEG",(256,256),color=90);rejected("changed tile without JMV bump",lambda:gate.check(root,base),"changed without JMV change")
    meta['1']['chunks']+=1;(root/'jmmeta.js').write_text('window.SAO_JM='+json.dumps(meta)+';',encoding='utf-8');assert gate.check(root,base)['assets']==41;print("ok changed tile with JMV bump")
    del meta['2'];(root/'jmmeta.js').write_text('window.SAO_JM='+json.dumps(meta)+';',encoding='utf-8');rejected("missing known floor metadata",lambda:gate.check(root),"expected known reference floors")
print("TOTAL 9/9 PASS; 0 FAIL")
