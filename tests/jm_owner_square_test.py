"""tools/jm_owner_square.py on a temporary copy of the floor-2 map (the real tiles are not touched).

Usage: python3 tests/jm_owner_square_test.py   (prints ALL PASSED, exits 1 on failure)
GPT review of v1 (M2): every argument is checked before anything is written. A missing --what (and the other bad calls below)
exits 2 with every target file byte-identical; a good call removes exactly the planted copy and changes nothing else.
Inputs are site cuts only (the repo's own floor-2 tiles), never player data.
"""
import hashlib, io, json, os, shutil, subprocess, sys, tempfile
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []


def check(c, msg):
    print(("ok   " if c else "FAIL ") + msg)
    if not c:
        fails.append(msg)


tmp = tempfile.mkdtemp()
try:
    os.makedirs(os.path.join(tmp, "tools"))
    for f in ("jm_merge.py", "jm_owner_square.py"):
        shutil.copy(os.path.join(ROOT, "tools", f), os.path.join(tmp, "tools"))
    shutil.copytree(os.path.join(ROOT, "tiles", "f2jm"), os.path.join(tmp, "tiles", "f2jm"))
    for f in ("floor2.jpg", "jmmeta.js"):
        shutil.copy(os.path.join(ROOT, f), tmp)
    X0 = Z0 = -1062
    c = Image.new("RGB", (2304, 2304))
    for n in os.listdir(os.path.join(tmp, "tiles", "f2jm", "3")):
        a, b = map(int, n[:-4].split("_"))
        c.paste(Image.open(os.path.join(tmp, "tiles", "f2jm", "3", n)), (a * 256, b * 256))
    mask = Image.open(os.path.join(tmp, "tiles", "f2jm", "explored.png")).convert("L")
    ex = lambda cx, cz: mask.getpixel((cx + 67, cz + 67)) > 0
    # src: the site's own 0,-1, drawn only in the chunks the site has explored (so a good run keeps the mask as it is) ...
    src = c.crop((0 - X0, -512 - Z0, 512 - X0, -Z0)).convert("RGBA")
    al = Image.new("L", (512, 512), 0)
    for cz in range(-32, 0):
        for cx in range(32):
            if ex(cx, cz):
                al.paste(255, (cx * 16, (cz + 32) * 16, cx * 16 + 16, (cz + 32) * 16 + 16))
    src.putalpha(al)
    # ... and a ref holding an exact copy of a 64 x 64 block of it (16 explored chunks): only that block may go
    blk = next((x, y) for y in range(0, 448, 16) for x in range(0, 448, 16)
               if all(ex(x // 16 + i, y // 16 - 32 + j) for i in range(4) for j in range(4)))
    ref = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    ref.paste(src.crop((blk[0], blk[1], blk[0] + 64, blk[1] + 64)), blk)
    ref2 = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    ref2.paste((1, 2, 3, 255), (0, 0, 512, 512))                       # matches nothing
    paths = {}
    for k, im in (("src", src), ("ref", ref), ("ref2", ref2)):
        paths[k] = os.path.join(tmp, k + ".png"); im.save(paths[k])
    paths["bad"] = os.path.join(tmp, "bad.png"); open(paths["bad"], "wb").write(b"not a png")
    paths["small"] = os.path.join(tmp, "small.png"); Image.new("RGBA", (256, 256)).save(paths["small"])

    def state():
        h = hashlib.sha256()
        for dp, _, fs in sorted(os.walk(os.path.join(tmp, "tiles"))):
            for n in sorted(fs):
                h.update(n.encode()); h.update(open(os.path.join(dp, n), "rb").read())
        h.update(open(os.path.join(tmp, "jmmeta.js"), "rb").read())
        return h.hexdigest()

    def run(*args):
        r = subprocess.run([sys.executable, "-I", os.path.join(tmp, "tools", "jm_owner_square.py"), *args], capture_output=True, text=True, cwd=tmp)
        try:
            return r.returncode, json.loads(r.stdout.strip().splitlines()[-1])
        except Exception:
            return r.returncode, {"stdout": r.stdout[-300:], "stderr": r.stderr[-300:]}

    good = ["--floor", "2", "--square", "0,-1", "--src", paths["src"], "--ref", paths["ref"], "--ref", paths["ref2"], "--what", "test", "--date", "2026-12-02"]
    s0 = state()
    bad_calls = {
        "missing --what": [a for i, a in enumerate(good) if a != "--what" and (i == 0 or good[i - 1] != "--what")],
        "empty --what": [a if not (i and good[i - 1] == "--what") else "  " for i, a in enumerate(good)],
        "--what without a value (last argument)": good[:-4] + ["--date", "2026-12-02", "--what"],
        "missing --src": [a for i, a in enumerate(good) if a != "--src" and (i == 0 or good[i - 1] != "--src")],
        "no --ref": [a for i, a in enumerate(good) if a != "--ref" and (i == 0 or good[i - 1] != "--ref")],
        "a square that is not protected": [a if not (i and good[i - 1] == "--square") else "1,1" for i, a in enumerate(good)],
        "floor 1": [a if not (i and good[i - 1] == "--floor") else "1" for i, a in enumerate(good)],
        "a bad --date": [a if not (i and good[i - 1] == "--date") else "2026-13-40" for i, a in enumerate(good)],
        "an unreadable --src": [a if not (i and good[i - 1] == "--src") else paths["bad"] for i, a in enumerate(good)],
        "a --ref that is not 512 x 512": good + ["--ref", paths["small"]],
        "an unknown argument": good + ["--force"],
    }
    for name, args in bad_calls.items():
        code, res = run(*args)
        check(code == 2 and res.get("ok") is False and state() == s0, f"{name}: exit 2 before any write, every target file unchanged ({code} {res})")
    code, res = run(*good, "--dry-run")
    check(code == 0 and state() == s0 and res["pixels"]["dropped_as_ref_copy"] == 4096, f"--dry-run counts but writes nothing ({code} {res.get('pixels')})")
    m0 = Image.open(os.path.join(tmp, "tiles", "f2jm", "explored.png")).convert("L").tobytes()
    meta0 = open(os.path.join(tmp, "jmmeta.js"), encoding="utf-8").read()
    code, res = run(*good)
    ch = res.get("chunks", {})
    check(code == 0 and res["pixels"]["dropped_as_ref_copy"] == 4096 and ch.get("with_dropped_pixels") == 16 and ch.get("wholly_dropped") == 16
          and ch.get("explored_to_unexplored") == 16 and ch.get("unexplored_to_explored") == 0,
          f"a good run drops exactly the planted 64 x 64 copy: 4,096 px, 16 chunks ({code} {res.get('pixels')} {ch})")
    m1 = Image.open(os.path.join(tmp, "tiles", "f2jm", "explored.png")).convert("L")
    diff = [(i % m1.width - 67, i // m1.width - 67) for i, (a, b) in enumerate(zip(m0, m1.tobytes())) if a != b]
    want = {(blk[0] // 16 + i, blk[1] // 16 - 32 + j) for i in range(4) for j in range(4)}
    check(set(diff) == want, f"only the planted block's 16 chunks of the mask change ({len(diff)})")
    t = open(os.path.join(tmp, "jmmeta.js"), encoding="utf-8").read()
    meta = json.loads(t[t.index("window.SAO_JM =") + 15:].strip().rstrip(";"))
    check(meta["2"]["fix"][-1] == {"date": "2026-12-02", "what": "test"} and meta["2"]["chunks"] == res.get("explored") and b"\r\n" not in open(os.path.join(tmp, "jmmeta.js"), "rb").read(),
          "jmmeta.js: the fix entry, the new chunk count, LF line ends")
    check(t != meta0, "jmmeta.js was written")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print("\n" + ("ALL PASSED" if not fails else f"{len(fails)} FAILED"))
sys.exit(1 if fails else 0)
