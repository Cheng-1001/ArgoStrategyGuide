"""Owner-only update of one protected square of a floor's explored map (tools/jm_merge.py PROTECTED; never run by Actions).

Usage (repo root):
  python3 -I tools/jm_owner_square.py --floor 2 --square 0,-1 --src <the owner's day/0,-1.png> --ref <png> [--ref <png> ...]
         --what "<text for jmmeta.js fix log>" [--date YYYY-MM-DD] [--dry-run]
  python3 -I tools/jm_owner_square.py --floor 2 --square 0,-1 --src <a clean copy of the owner's day/0,-1.png> --restore-source
         --what "..." [--date YYYY-MM-DD] [--dry-run]
Exactly one mode: clean (one or more --ref) or restore (--restore-source, no --ref). Neither, or both, exits 2.

2026-12-02 (GPT ruling (b)): jm_merge.py never merges square 0,-1, because JourneyMap draws the login lobby's island there
in every server folder. This is the explicit owner route for that square:
- the square is rebuilt from --src only (the owner's own map of this floor). A --src pixel is dropped when it is opaque
  (alpha >= 250) and its RGBA is exactly the same as an opaque pixel at the same place in any --ref image (the lobby island
  copies from the owner's other server folders). This removes known copies only; it does not recover the terrain under them.
- every other pixel of the square is the floor's darkened base (what an unexplored chunk shows, as jm_merge.py --seed)
- explored mask, same contract as jm_merge.py: a chunk of the square is explored when a kept --src pixel in it has alpha > 0
- the level-3 tiles that hold the square are rewritten and levels 0-2 regenerated (jm_merge.py's pyramid); jmmeta.js gets the
  new chunk count / share, the owner's first log entry absorbs the change (as write_meta does) and a "fix" entry
2026-12-02 (GPT ruling on the 11/23 source): --restore-source writes the whole square from --src as it is (no pixel is
removed; every opaque --src pixel becomes the canvas RGB before JPEG encoding), for a copy known to be clean.
Prints one JSON line with the counts and the SHA-256 of every input. Every argument is checked before anything is written
(a missing --what, --src, --ref, a bad --floor / --square / --date or an unreadable image exits 2 with no file changed).
"""
import hashlib, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jm_merge as jm
from PIL import Image


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def parse(argv):
    """every argument and value is checked here, before anything is read for writing or written (GPT v1 review M2):
    a missing or bad argument exits with status 2 and no file changes"""
    VALUED, opt, refs, i = ("--floor", "--square", "--src", "--ref", "--what", "--date"), {}, [], 0
    while i < len(argv):
        a = argv[i]
        if a in ("--dry-run", "--restore-source"):
            if a in opt:
                fail(f"{a} given twice")
            opt[a] = True; i += 1; continue
        if a not in VALUED:
            fail(f"unknown argument {a}")
        if i + 1 >= len(argv) or argv[i + 1].startswith("--"):
            fail(f"{a} needs a value")
        if a == "--ref":
            refs.append(argv[i + 1])
        elif a in opt:
            fail(f"{a} given twice")
        else:
            opt[a] = argv[i + 1]
        i += 2
    for a in ("--floor", "--square", "--src", "--what"):
        if not str(opt.get(a, "")).strip():
            fail(f"{a} is required")
    if opt.get("--restore-source") and refs:
        fail("--restore-source and --ref cannot be used together (restore writes --src as it is; clean removes --ref copies)")
    if not opt.get("--restore-source") and not refs:
        fail("choose a mode: at least one --ref (clean: the copies whose pixels are removed) or --restore-source (restore --src as it is)")
    if not re.fullmatch(r"[23]", opt["--floor"]):
        fail("--floor: floors 2 and 3 only")
    m = re.fullmatch(r"(-?\d+),(-?\d+)", opt["--square"])
    if not m or (int(m[1]), int(m[2])) not in jm.PROTECTED:
        fail(f"--square {opt['--square']} is not a protected square ({sorted(jm.PROTECTED)}); use jm_merge.py")
    if "--date" in opt:
        try:
            jm.datetime.date.fromisoformat(opt["--date"])
        except ValueError:
            fail("--date must be YYYY-MM-DD")
    imgs = {}
    for p in [opt["--src"]] + refs:
        try:
            im = Image.open(p); im.load()
        except Exception:
            fail(f"cannot read {p} as an image")
        if im.size != (512, 512):
            fail(f"{p} must be 512 x 512")
        imgs[p] = im.convert("RGBA")
    return opt, refs, imgs


def fail(msg):
    print(json.dumps({"ok": False, "error": msg}, ensure_ascii=False))
    sys.exit(2)


def main(argv):
    opt, refs, imgs = parse(argv)
    f, (rx, rz) = int(opt["--floor"]), tuple(map(int, opt["--square"].split(",")))
    jm.use_floor(f)
    if not os.path.exists(jm.MASK):
        fail(f"floor {f} has no explored map yet")
    src, R = imgs[opt["--src"]], [imgs[p] for p in refs]
    sp, rp = src.load(), [r.load() for r in R]
    keep = Image.new("RGBA", (512, 512), (0, 0, 0, 0)); kp = keep.load()
    n_keep = n_drop = n_empty = 0
    dropped = set()
    for y in range(512):
        for x in range(512):
            p = sp[x, y]
            if p[3] == 0:
                n_empty += 1
                continue
            if p[3] >= 250 and any(q[x, y][3] >= 250 and q[x, y] == p for q in rp):
                n_drop += 1
                dropped.add(((rx * 512 + x) // jm.CH, (rz * 512 + y) // jm.CH))
                continue
            kp[x, y] = p; n_keep += 1
    cv, mask = jm.load_canvas(), Image.open(jm.MASK).convert("L")
    ox, oz = rx * 512 - jm.X0, rz * 512 - jm.Z0
    if ox < 0 or oz < 0 or ox + 512 > jm.SIZE or oz + 512 > jm.SIZE:
        fail("the square must lie wholly inside the floor's frame")
    base = jm.dark_base().crop((ox, oz, ox + 512, oz + 512))
    sq = base.copy(); sq.paste(keep.convert("RGB"), (0, 0), keep.getchannel("A"))
    alpha = keep.getchannel("A")
    before, after = {}, {}
    for lz in range(0, 512, jm.CH):
        for lx in range(0, 512, jm.CH):
            cx, cz = (rx * 512 + lx) // jm.CH, (rz * 512 + lz) // jm.CH
            before[(cx, cz)] = bool(jm.mget(mask, cx, cz))
            after[(cx, cz)] = alpha.crop((lx, lz, lx + jm.CH, lz + jm.CH)).getextrema()[1] > 0
    res = {"mode": "restore" if opt.get("--restore-source") else "clean", "floor": f, "square": f"{rx},{rz}", "pixels": {"kept": n_keep, "dropped_as_ref_copy": n_drop, "src_clear": n_empty},
           "chunks": {"square": len(after), "with_dropped_pixels": len(dropped),
                      "wholly_dropped": sum(1 for c in dropped if not after[c]),
                      "explored_before": sum(before.values()), "explored_after": sum(after.values()),
                      "explored_to_unexplored": sum(1 for c in after if before[c] and not after[c]),
                      "unexplored_to_explored": sum(1 for c in after if after[c] and not before[c])},
           "sha256": {"src": sha(opt["--src"]), "refs": [sha(p) for p in refs]}}
    if not opt.get("--dry-run"):
        cv.paste(sq, (ox, oz))
        for c, v in after.items():
            mask.putpixel((c[0] - jm.MX0, c[1] - jm.MZ0), 255 if v else 0)
        mask.save(jm.MASK, optimize=True)
        for ty in range(oz // jm.T, (oz + 511) // jm.T + 1):
            for tx in range(ox // jm.T, (ox + 511) // jm.T + 1):
                jm.save_tile(cv.crop((tx * jm.T, ty * jm.T, tx * jm.T + jm.T, ty * jm.T + jm.T)), os.path.join(jm.TILES, "3", f"{tx}_{ty}.jpg"))
        jm.pyramid(cv, jm.TILES)
        explored = sum(1 for cz in range(jm.CZ0, jm.CZ1 + 1) for cx in range(jm.CX0, jm.CX1 + 1) if jm.mget(mask, cx, cz))
        meta = jm.load_meta(); e = meta[str(f)]
        e["chunks"] = explored
        e["pct"] = round(100 * explored / ((jm.CX1 - jm.CX0 + 1) * (jm.CZ1 - jm.CZ0 + 1)), 1)
        if e.get("log") and e["log"][0].get("report") is None:
            e["log"][0]["newChunks"] = explored - sum(x.get("newChunks", 0) for x in e["log"][1:])
        e.setdefault("fix", []).append({"date": opt.get("--date") or jm.datetime.date.today().isoformat(), "what": opt["--what"]})
        jm.save_meta(meta)
        raw = open(jm.META, "rb").read()             # the owner runs this on Windows: keep jmmeta.js LF like the Actions job
        open(jm.META, "wb").write(raw.replace(b"\r\n", b"\n"))
        res.update(explored=explored, pct=e["pct"])
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
