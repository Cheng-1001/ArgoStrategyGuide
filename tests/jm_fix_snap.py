"""Frozen reference map for tests/jm_fix_test.py and tests/jm_fix_v15_test.py (main maintenance 2026-12-04).

Why: both tests cut their fake JourneyMap folders out of the site's explored map and the page compares them with that same
map, and the expected results were written for the map as it was. Player uploads are merged straight into main by
.github/workflows/jm_merge.yml, so the live map keeps changing: report R0040 (commit 7ac4df1) raised floor 3 square 0,3 from
17 to 53 explored chunks (NMIN is 30), the page then judged the fixture's piece there (n 53, median 46.92, bad 35) and 11 + 7
checks failed although the repair code had not changed.

What: tests/jm_fix_snapshot/ holds the reference files the repair tool reads (jmmeta.js; tiles/f{1,2,3}jm/explored.png and
level-1 tiles) and the level-3 tiles these tests cut from (all three floors: tests/jm_fix_f1_cases.py picks its squares
from the whole of floor 1),
copied unchanged from commit d77d789 (the parent of 7ac4df1, the last commit where both tests passed). MANIFEST.sha256
lists them. Pages served from ROOT get these files instead of the live ones; any other file under tiles/f1jm, tiles/f2jm,
tiles/f3jm is answered 404, so a live map file can never leak into the test.
"""
import functools, hashlib, http.server, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP = os.path.join(ROOT, "tests", "jm_fix_snapshot")
SOURCE = "d77d789"
_FROZEN = re.compile(r"^(jmmeta\.js|tiles/f[123]jm/.*)$")


def verify():
    """every snapshot file matches MANIFEST.sha256 and nothing is missing or extra; raises otherwise"""
    want = {}
    for line in open(os.path.join(SNAP, "MANIFEST.sha256"), encoding="utf-8"):
        h, p = line.split(None, 1)
        want[os.path.normpath(p.strip())] = h
    have = set()
    for d, _, fs in os.walk(SNAP):
        for f in fs:
            p = os.path.relpath(os.path.join(d, f), SNAP)
            if p != "MANIFEST.sha256":
                have.add(os.path.normpath(p))
    if have != set(want):
        raise SystemExit(f"jm_fix_snapshot does not match its manifest: missing {sorted(set(want) - have)} extra {sorted(have - set(want))}")
    for p, h in want.items():
        if hashlib.sha256(open(os.path.join(SNAP, p), "rb").read()).hexdigest() != h:
            raise SystemExit(f"jm_fix_snapshot/{p} changed (sha256 differs from MANIFEST.sha256)")


def tiles_dir(f, level):
    return os.path.join(SNAP, "tiles", f"f{f}jm", str(level))


def explored(f):
    return os.path.join(SNAP, "tiles", f"f{f}jm", "explored.png")


def handler(base):
    """a SimpleHTTPRequestHandler subclass (base) serving ROOT, with the frozen files taken from the snapshot"""
    class H(base):
        def translate_path(self, path):
            rel = path.split("?", 1)[0].split("#", 1)[0].lstrip("/")
            if _FROZEN.match(rel):
                return os.path.join(SNAP, *rel.split("/"))   # missing in the snapshot -> 404, never the live file
            return super().translate_path(path)
    return functools.partial(H, directory=ROOT)
