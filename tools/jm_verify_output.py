#!/usr/bin/env python3
"""W4 v15.0.6: independent, read-only audit of a repair batch.

Uses the exact pre-run mp snapshot, the engine's declared floor/eligibility evidence,
and actual ZIP bytes. It does not import or execute the website's JS. It proves
content/selection under that evidence, not the correctness of the floor classifier,
connected-component eligibility, omitted repair targets, or the game's current data.
Requires Pillow and NumPy. No archive extraction, no input writes.
"""
import argparse
import base64
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys
import zipfile
import zlib

import numpy as np
from PIL import Image

PIXELS = 512 * 512
MAX_BATCH = 256 * 1024 * 1024
MAX_ZIP = 40 * 1024 * 1024
MAX_NBT = 4 * 1024 * 1024
MAX_PNG = 8 * 1024 * 1024
FOLDER = re.compile(r"Triggers_.+", re.I)
KEY = re.compile(r"(?:day|night|topo|biome|-?\d+)/-?\d+,-?\d+")
SQ = re.compile(r"-?\d+,-?\d+")
JOB = re.compile(r"\d{8}_\d{4}_[a-z2-9]{4}")
WP = "waypoints/WaypointData.dat"
SKIP = {b"journeymap_death", b"journeymap_temp"}


class AuditError(ValueError):
    pass


def need(ok, message):
    if not ok:
        raise AuditError(message)


def obj(v, label):
    need(isinstance(v, dict), f"{label}: expected object")
    return v


def arr(v, label):
    need(isinstance(v, list), f"{label}: expected array")
    return v


def integer(v, label, minimum=0, maximum=None):
    need(type(v) is int and v >= minimum and (maximum is None or v <= maximum), f"{label}: invalid integer")
    return v


def string(v, label):
    need(isinstance(v, str) and bool(v), f"{label}: invalid string")
    return v


def no_duplicates(items, key, label):
    out = {}
    for x in items:
        k = key(x)
        need(k not in out, f"{label}: duplicate {k}")
        out[k] = x
    return out


def reject_json_duplicates(pairs):
    no_duplicates(pairs, lambda x: x[0], "JSON key")
    return dict(pairs)


def digest(data):
    return base64.b64encode(hashlib.sha256(data).digest()).decode("ascii")


def hash_text(v, label):
    try:
        need(isinstance(v, str) and len(v) == 44 and len(base64.b64decode(v, validate=True)) == 32, f"{label}: invalid SHA-256")
    except (ValueError, TypeError) as e:
        raise AuditError(f"{label}: invalid SHA-256") from e
    return v


def safe_rel(p):
    need(isinstance(p, str) and p and not p.startswith("/") and "\\" not in p and ":" not in p and "\x00" not in p,
         f"unsafe path: {p!r}")
    need(all(x not in ("", ".", "..") for x in p.split("/")), f"unsafe path: {p!r}")
    return p


def folder_name(p):
    safe_rel(p)
    need("/" not in p and FOLDER.fullmatch(p), f"invalid folder: {p}")
    return p


def scan(root):
    """Exact relative paths. Reject symlinks/case aliases; no path traversal."""
    root = Path(root)
    need(root.is_dir() and not root.is_symlink(), f"not a real directory: {root}")
    files = {}
    folded = set()
    for base, dirs, names in os.walk(root, followlinks=False):
        for d in dirs:
            need(not (Path(base) / d).is_symlink(), f"symlink directory: {Path(base)/d}")
        for n in names:
            p = Path(base) / n
            need(p.is_file() and not p.is_symlink(), f"not a regular file: {p}")
            rel = safe_rel(p.relative_to(root).as_posix())
            need(rel.casefold() not in folded, f"case-colliding path: {rel}")
            folded.add(rel.casefold()); files[rel] = p
    return files


def recognized(files):
    folders = set()
    for rel in files:
        p = rel.split("/")
        if len(p) == 4 and FOLDER.fullmatch(p[0]) and p[1].lower() == "overworld" and p[3].lower().endswith(".png"):
            k = p[2].lower() + "/" + p[3][:-4]
            if KEY.fullmatch(k):
                a, b = k.split("/")[1].split(",")
                canonical = f"{p[0]}/overworld/{p[2].lower()}/{int(a)},{int(b)}.png"
                need(rel == canonical, f"noncanonical tile path; cannot safely audit: {rel}")
                folders.add(p[0])
        elif any(FOLDER.fullmatch(x) for x in p[1:]) and len(p) >= 5:
            # The website accepts a nested Triggers path. This verifier deliberately requires the exact mp root.
            need(False, f"nested Triggers folder; select exact mp root: {rel}")
    return folders


def read_checked(p, expected, limit, label, mtime=None, *, skip_oversize=False):
    need(p is not None, f"missing snapshot file: {label}")
    before = p.stat()
    oversized = before.st_size > limit
    need(not oversized or skip_oversize, f"oversize snapshot file: {label}")
    if oversized:
        # The engine rejects this NBT as a donor. Bind the excluded source to the
        # snapshot without loading or parsing bytes above MAX_NBT.
        with p.open("rb") as f:
            actual_hash = base64.b64encode(hashlib.file_digest(f, "sha256").digest()).decode("ascii")
        data = None
    else:
        data = p.read_bytes()
        actual_hash = digest(data)
    after = p.stat()
    need((before.st_size, before.st_mtime_ns) == (after.st_size, after.st_mtime_ns), f"snapshot changed during read: {label}")
    need(actual_hash == hash_text(expected, label), f"snapshot SHA-256 mismatch: {label}")
    if mtime is not None:
        need(before.st_mtime_ns // 1_000_000 == integer(mtime, label + " mtime"), f"snapshot mtime mismatch: {label}")
    return data


def png(data, label):
    try:
        with Image.open(io.BytesIO(data)) as im:
            need(im.format == "PNG" and im.size == (512, 512) and getattr(im, "n_frames", 1) == 1, f"invalid PNG dimensions/type: {label}")
            im.verify()
        with Image.open(io.BytesIO(data)) as im:
            return np.array(im.convert("RGBA"), dtype=np.uint8).reshape(PIXELS, 4)
    except (OSError, SyntaxError) as e:
        raise AuditError(f"unreadable PNG: {label}") from e


def mask(v, compressed=True):
    need(isinstance(v, str), "eligibility mask: expected string")
    packed = v.startswith("z:")
    need(not packed or compressed, "eligibility mask: compressed mask in legacy schema")
    encoded = v[2:] if packed else v
    need(0 < len(encoded) <= 43692 and (packed or len(encoded) == 43692), "eligibility mask: invalid encoded length")
    try:
        b = base64.b64decode(encoded, validate=True)
        need(base64.b64encode(b).decode("ascii") == encoded, "eligibility mask: noncanonical Base64")
        if packed:
            dec = zlib.decompressobj()
            b = dec.decompress(b, PIXELS // 8 + 1)
            need(dec.eof and not dec.unused_data and not dec.unconsumed_tail, "eligibility mask: invalid compressed stream")
    except (ValueError, zlib.error) as e:
        raise AuditError("invalid eligibility mask") from e
    need(len(b) == PIXELS // 8, "eligibility mask: invalid size")
    out = np.unpackbits(np.frombuffer(b, dtype=np.uint8), bitorder="little").astype(bool)
    need(bool(out.any()), "empty declared eligible mask")
    return out


@dataclass
class Tag:
    typ: int
    name: bytes
    val: object
    raw: bytes


class NBT:
    """Independent big-endian NBT reader; names/strings kept as original bytes."""
    def __init__(self, data):
        need(0 < len(data) <= MAX_NBT, "NBT size invalid")
        self.data = data; self.pos = 0; self.nodes = 0

    def take(self, n):
        need(type(n) is int and 0 <= n <= len(self.data) - self.pos, "truncated NBT")
        a = self.pos; self.pos += n
        return self.data[a:self.pos]

    def num(self, fmt):
        return struct.unpack(fmt, self.take(struct.calcsize(fmt)))[0]

    def string(self):
        return self.take(self.num(">H"))

    def payload(self, typ, depth):
        self.nodes += 1
        need(depth <= 128 and self.nodes <= 1_000_000, "NBT complexity limit")
        if typ in (1, 2, 3, 4, 5, 6):
            return self.num({1:">b", 2:">h", 3:">i", 4:">q", 5:">f", 6:">d"}[typ])
        if typ == 8:
            return self.string()
        if typ in (7, 11, 12):
            n = self.num(">i"); return self.take(n * {7:1, 11:4, 12:8}[typ])
        if typ == 9:
            t, n = self.num(">B"), self.num(">i")
            need(0 <= n <= 1_000_000 and (not n or 1 <= t <= 12), "invalid NBT list")
            for _ in range(n): self.payload(t, depth + 1)
            return None
        if typ == 10:
            kids = []
            while True:
                a = self.pos; t = self.num(">B")
                if t == 0: break
                name = self.string(); val = self.payload(t, depth + 1)
                kids.append(Tag(t, name, val, self.data[a:self.pos]))
            no_duplicates(kids, lambda t: t.name, "NBT compound")
            return kids
        raise AuditError(f"invalid NBT type {typ}")

    def root(self):
        need(self.num(">B") == 10 and self.string() == b"", "invalid NBT root")
        kids = self.payload(10, 0)
        need(self.pos == len(self.data), "trailing NBT bytes")
        return kids


def field(fields, name, typ, optional=False):
    f = fields.get(name)
    if optional and (f is None or f.typ != typ): return None
    need(f is not None and f.typ == typ, f"invalid NBT field {name!r}")
    return f.val


def parse_wp(data):
    root = NBT(data).root(); d = {t.name:t for t in root}
    need(set(d) <= {b"groups", b"waypoints"}, "unexpected NBT root tag")
    groups = field(d, b"groups", 10); points = field(d, b"waypoints", 10) if b"waypoints" in d else []
    need(all(t.typ == 10 for t in groups + points), "non-compound group/point")
    result = []
    for p in points:
        f = {t.name:t for t in p.val}; guid = field(f, b"guid", 8); group = field(f, b"groupId", 8)
        need(guid == p.name, "point GUID mismatch")
        pos = {t.name:t for t in field(f, b"pos", 10)}
        xyz = tuple(field(pos, k, 3) for k in (b"x", b"y", b"z")); dim = field(pos, b"dimension", 8)
        name = field(f, b"name", 8, optional=True) or b""
        ck = (name, xyz, dim)
        result.append((guid, group, ck, p.raw))
    return root, {t.name:t.raw for t in groups}, result


def expected_wp(target, sources):
    root, groups, points = target
    have, same, group_have = {p[0] for p in points}, {p[2] for p in points}, set(groups)
    add_g, add_p = [], []
    for _, (_, sg, sp) in sources:
        for guid, group, ck, raw in sp:
            if group in SKIP or guid in have or ck in same: continue
            if group not in group_have:
                if group not in sg: continue
                add_g.append(sg[group]); group_have.add(group)
            add_p.append(raw); have.add(guid); same.add(ck)
    body = []
    for t in root:
        extra = add_g if t.name == b"groups" else add_p
        body.append(t.raw[:-1] + b"".join(extra) + b"\0")
    if not any(t.name == b"waypoints" for t in root):
        body.append(b"\x0a\x00\x09waypoints" + b"".join(add_p) + b"\0")
    return b"\x0a\0\0" + b"".join(body) + b"\0", len(add_p)


def verify(report_path, snapshot, zips, applied=None, pixel=None):
    rp = Path(report_path)
    with rp.open(encoding="utf-8") as f:
        report = obj(json.load(f, object_pairs_hook=reject_json_duplicates), "report")
    need((report.get("schema"), report.get("producer")) in {("jm-fix-audit/1", "v15.0.5"), ("jm-fix-audit/2", "v15.0.6"), ("jm-fix-audit/2", "v15.0.8"), ("jm-fix-audit/2", "v15.1.0"), ("jm-fix-audit/2", "v15.1.1")} and report.get("qualification") == "engine-declared", "unsupported report schema/producer")
    compressed = report["schema"] == "jm-fix-audit/2"
    job = string(report["job"], "job"); need(JOB.fullmatch(job), "invalid job ID")
    files = scan(snapshot); present = recognized(files)
    floors = no_duplicates(arr(report["folders"], "folders"), lambda o: integer(o["floor"], "floor", 1), "floor")
    ordered = {}; all_names = set()
    for floor, x in floors.items():
        names = [folder_name(n) for n in arr(x["names"], "folder names")]
        need(names and len(set(names)) == len(names) and not all_names.intersection(names), "duplicate or empty floor folders")
        ordered[floor] = names; all_names.update(names)
    unknown = [folder_name(n) for n in arr(report["unknown"], "unknown")]
    need(len(set(unknown)) == len(unknown) and not all_names.intersection(unknown) and all_names.union(unknown) == present, "declared folder coverage differs from snapshot")
    unresolved = no_duplicates(arr(report["unresolved"], "unresolved"), lambda s: s["floor"], "unresolved floor")
    need(set(unresolved) == set(ordered), "unresolved floor set mismatch")
    for fl, s in unresolved.items():
        need(s["folders"] == ordered[fl], "folder order mismatch")
        for k in ("next", "big"):
            need(set(arr(s[k], k)) <= set(ordered[fl]), f"unknown {k} folder")
        need(not set(s["next"]).intersection(s["big"]), "overlapping deferred/big folders")
    # v15.1.0: squares that do not match the site's map (excl, main v15.0.36) are declared per floor as folder + square;
    # every layer of such a square is left alone, so this set, not the source rows of one image, decides
    v151 = report["producer"] in ("v15.1.0", "v15.1.1"); excl_sq = set()   # v15.1.1: same report, same (strictest) rules
    if v151:
        for fl, s in unresolved.items():
            for r in arr(s.get("excl"), "excl"):
                r = obj(r, "excl entry"); folder = string(r.get("folder"), "excl folder"); coord = string(r.get("coord"), "excl square")
                need(folder in ordered[fl], f"unknown excl folder: {folder}")
                need(SQ.fullmatch(coord) is not None, f"invalid excl square: {coord}")
                need((fl, folder, coord) not in excl_sq, f"duplicate excl entry: {folder} {coord}")
                excl_sq.add((fl, folder, coord))
    tiles = no_duplicates(arr(report["tiles"], "tiles"), lambda t: t["id"], "tile")
    wps = no_duplicates(arr(report["waypoints"], "waypoints"), lambda w: w["floor"], "waypoint floor")
    outputs = no_duplicates(arr(report["outputs"], "outputs"), lambda o: safe_rel(o["path"]), "output")
    need(outputs and len({p.casefold() for p in outputs}) == len(outputs), "empty/case-colliding outputs")
    expected_zip = defaultdict(set)
    used_tiles, used_wp = set(), set()
    totals = defaultdict(Counter)
    for p, o in outputs.items():
        fl = integer(o["floor"], "output floor", 1); name = p.split("/", 1)[0]
        need(fl in ordered and name in ordered[fl] and name not in unresolved[fl]["next"] + unresolved[fl]["big"], f"output in ineligible/deferred folder: {p}")
        z = string(o["zip"], "zip"); safe_rel(z); need("/" not in z, "invalid ZIP name")
        expected_zip[z].add(p); hash_text(o["sha256"], p)
        if o["before"] is not None: hash_text(o["before"], p)
        integer(o["added"], p + " added", 1)
        if o["kind"] == "png":
            tid = o["tile"]; need(tid in tiles, f"missing tile evidence: {p}")
            t = tiles[tid]; key = t["key"]
            need(isinstance(key, str) and KEY.fullmatch(key) and tid == f"{fl}:{key}" and t["floor"] == fl and p == f"{name}/overworld/{key}.png", f"tile/path/floor mismatch: {p}")
            need((fl, name, key.split("/", 1)[1]) not in excl_sq, f"output into a square that does not match the site's map (excl): {p}")
            used_tiles.add(tid); totals[fl]["n"] += 1; totals[fl]["conflict"] += integer(o["conflict"], p + " conflict", 0, PIXELS)
            need(o["added"] <= PIXELS, f"invalid added count: {p}")
        else:
            need(o["kind"] == "waypoint" and p == f"{name}/{WP}" and fl in wps, f"invalid waypoint output: {p}")
            used_wp.add(fl); totals[fl]["wp"] += o["added"]; totals[fl]["wpf"] += 1
    need(used_tiles == set(tiles) and used_wp == set(wps), "unused/missing source evidence")
    for fl, s in unresolved.items():
        for k in ("n", "wp", "wpf", "conflict"):
            need(integer(s[k], k) == totals[fl][k], f"floor {fl} {k} total mismatch")
    n = len(expected_zip)
    need(set(expected_zip) == {f"jm_fix_{job}_{i}of{n}.zip" for i in range(1,n+1)}, "ZIP sequence mismatch")
    zp = no_duplicates([Path(p) for p in zips], lambda p:p.name, "ZIP")
    need(set(zp) == set(expected_zip), "missing or extra ZIP files")
    need(sum(p.stat().st_size for p in zp.values()) <= MAX_BATCH + 22*n, "batch over size limit")
    # Only one decoded source tile-set is retained at a time. ZIP files are read, never extracted.
    entries = {}
    from contextlib import ExitStack
    result = []; inspected = None
    with ExitStack() as stack:
        for z, path in zp.items():
            need(path.stat().st_size <= MAX_ZIP, f"ZIP over size limit: {z}")
            zi = stack.enter_context(zipfile.ZipFile(path)); items = zi.infolist()
            need(len(items) <= 1500, f"ZIP file-count over limit: {z}")
            seen = set(); need(sum(i.file_size for i in items) <= MAX_ZIP, f"ZIP expanded size over limit: {z}")
            for i in items:
                p = safe_rel(i.filename)
                need(not i.is_dir() and not stat.S_ISLNK(i.external_attr >> 16) and p not in seen and p in expected_zip[z], f"unexpected/duplicate ZIP entry: {p}")
                need(0 < i.file_size <= (MAX_NBT if outputs[p]["kind"] == "waypoint" else MAX_PNG), f"output size invalid: {p}")
                seen.add(p); entries[p] = (zi, i)
            need(seen == expected_zip[z], f"ZIP membership mismatch: {z}")
        applied_files = scan(applied) if applied is not None else None
        if applied_files is not None:
            need(set(applied_files) == set(files).union(outputs), "applied copy has extra/missing files")
            for p in set(files)-set(outputs):
                # Stream hash rather than retaining the full input tree.
                with files[p].open("rb") as a, applied_files[p].open("rb") as b:
                    need(hashlib.file_digest(a,"sha256").digest() == hashlib.file_digest(b,"sha256").digest(), f"unplanned file changed: {p}")
        def actual(p):
            zi, info = entries[p]; data = zi.read(info)  # zipfile checks CRC
            o = outputs[p]; limit = MAX_NBT if o["kind"] == "waypoint" else MAX_PNG; need(digest(data) == o["sha256"], f"output SHA-256 mismatch: {p}")
            if applied_files is not None:
                need(read_checked(applied_files[p], o["sha256"], limit, p) == data, f"applied output mismatch: {p}")
            if o["before"] is None:
                need(p not in files, f"target marked new but existed: {p}"); old = None
            else:
                old = read_checked(files.get(p), o["before"], limit, p)
            return data, old
        by_tile = defaultdict(list); by_wp = defaultdict(list)
        for p,o in outputs.items(): (by_tile[o["tile"]] if o["kind"] == "png" else by_wp[o["floor"]]).append(p)
        for tid, paths in by_tile.items():
            t = tiles[tid]; fl = t["floor"]; key = t["key"]; names = ordered[fl]
            source_rows = arr(t["sources"], "sources")
            expected = [f for f in names if f"{f}/overworld/{key}.png" in files]
            need([s["folder"] for s in source_rows] == expected, f"source coverage/order mismatch: {tid}")
            eligible = []
            for s in source_rows:
                label = s["folder"]; p = f"{label}/overworld/{key}.png"
                # Excluded unreadable files are still bound to this snapshot; they must not become donors.
                data = read_checked(files[p], s["sha256"], MAX_PNG, p, s["mtime"])
                mode = s["mode"]; need(mode in ("full", "mask", "excluded"), f"invalid source mode: {p}")
                need(all(type(s[k]) is bool for k in ("shown","site","held","given")), f"invalid qualification flags: {p}")
                need(not s["site"] or s["shown"], f"inconsistent site/shown flags: {p}")
                need(not (s["shown"] and s["given"]), f"inconsistent shown/given flags: {p}")
                # v15.1.0: a square that does not match the site's map (excl, main v15.0.36) is never a source
                excl = s.get("excl") if v151 else s.get("excl", False)
                need(type(excl) is bool, f"invalid excl flag: {p}")
                need(not v151 or excl == ((fl, label, key.split("/", 1)[1]) in excl_sq), f"excl flag differs from the declared squares: {p}")
                need(not (excl and (s["shown"] or s["site"] or s["given"])), f"inconsistent excl flags: {p}")
                full = s["shown"] if key.startswith("day/") else s["site"]
                declared = "excluded" if s["held"] or excl else "full" if full else "mask" if s["given"] else "excluded"
                need(mode == declared, f"source mode/qualification flags mismatch: {p}")
                need(("mask" in s) == (mode == "mask"), f"unexpected/missing mask: {p}")
                if mode != "excluded":
                    rgba = png(data,p); valid = rgba[:,3] != 0
                    if mode == "mask":
                        m = mask(s["mask"], compressed); need(not (m & ~valid).any(), f"eligibility mask marks transparent pixel: {p}"); valid &= m
                    eligible.append((s["mtime"], names.index(label), label, rgba, valid))
            # Independent ordering: descending time and original folder index, never JS's picked source.
            eligible.sort(key=lambda x:(x[0],x[1]), reverse=True)
            for p in paths:
                o = outputs[p]; label = p.split("/",1)[0]; raw, old = actual(p)
                got = png(raw,p); before = png(old,p) if old is not None else np.zeros((PIXELS,4),np.uint8)
                want = before.copy(); missing = before[:,3] == 0; remaining = missing.copy(); chosen = {}; donors = []
                for mt, ordinal, src, rgba, valid in eligible:
                    if src == label: continue
                    hit = remaining & valid
                    count = int(hit.sum())
                    if count: want[hit] = rgba[hit]; remaining[hit] = False; chosen[src] = count
                    donors.append((mt,ordinal,src,rgba,valid))
                filled = missing & ~remaining
                conflict = np.zeros(PIXELS, bool)
                for _,_,_,rgba,valid in donors: conflict |= filled & valid & np.any(rgba != want,axis=1)
                changed = (got[:,3] != want[:,3]) | ((want[:,3]!=0) & np.any(got!=want,axis=1))
                if changed.any():
                    i=int(np.flatnonzero(changed)[0]); raise AuditError(f"pixel mismatch {p} x={i%512} y={i//512} expected={want[i].tolist()} got={got[i].tolist()}")
                need(int(filled.sum()) == o["added"] and int(conflict.sum()) == o["conflict"], f"pixel counts mismatch: {p}")
                pairs=arr(o["chosen"],"chosen"); by_name=no_duplicates(pairs,lambda x:x[0],"chosen source")
                need({k:integer(v[1],"chosen count",1,PIXELS) for k,v in by_name.items()} == chosen, f"source counts mismatch: {p}")
                result.append({"path":p,"kind":"png","added":int(filled.sum()),"conflict":int(conflict.sum()),"chosen":chosen})
                if pixel and pixel[0] == p:
                    x,y = map(int,pixel[1:]); need(0<=x<512 and 0<=y<512,"pixel outside tile"); i=y*512+x
                    d=[{"folder":s,"mtime":m,"ordinal":j,"rgba":a[i].tolist()} for m,j,s,a,v in donors if v[i]]
                    inspected={"path":p,"x":x,"y":y,"before":before[i].tolist(),"output":got[i].tolist(),"conflict":bool(conflict[i]),"chosen":d[0]["folder"] if filled[i] and d else None,"eligible_newest_first":d}
        for fl, paths in by_wp.items():
            names = ordered[fl]; source_rows = arr(wps[fl]["sources"], "waypoint sources")
            expected = [f for f in names if f"{f}/{WP}" in files]
            need([s["folder"] for s in source_rows] == expected, f"waypoint source coverage/order mismatch: {fl}")
            src = []
            for s in source_rows:
                label=s["folder"]; p=f"{label}/{WP}"; data=read_checked(files[p],s["sha256"],MAX_NBT,p,s["mtime"],skip_oversize=True)
                if data is None: continue
                try: parsed=parse_wp(data)
                except AuditError: continue  # source rejected; never used for expected output
                src.append((s["mtime"],names.index(label),label,parsed))
            src.sort(key=lambda x:(-x[0],x[1]))
            for p in paths:
                label=p.split("/",1)[0]; raw, old=actual(p); need(old is not None,f"new waypoint file not allowed: {p}")
                target=parse_wp(old); want,nadd=expected_wp(target,[(s,d) for _,_,s,d in src if s!=label]); parse_wp(raw)
                need(raw==want and nadd==outputs[p]["added"] and nadd>0,f"waypoint output mismatch: {p}")
                result.append({"path":p,"kind":"waypoint","added":nadd})
    need(pixel is None or inspected is not None,"requested pixel output not found")
    return {"status":"CONTENT_PASS", "job":job,"files":len(result),"png":sum(r["kind"]=="png" for r in result),"waypoint":sum(r["kind"]=="waypoint" for r in result),
        "applied_copy_checked":applied is not None,"qualification":"engine-declared; floor/mask eligibility and completeness not independently proved", "product_pass":False,"results":result,"pixel":inspected}


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--report",required=True); p.add_argument("--before",required=True); p.add_argument("--applied"); p.add_argument("--pixel",nargs=3,metavar=("PATH","X","Y")); p.add_argument("zips",nargs="+")
    a=p.parse_args()
    try: print(json.dumps(verify(a.report,a.before,a.zips,a.applied,a.pixel),ensure_ascii=False,indent=2))
    except (AuditError, OSError, KeyError, TypeError, ValueError, IndexError, zipfile.BadZipFile, RuntimeError) as e:
        print(json.dumps({"status":"FAIL","error":str(e)},ensure_ascii=False),file=sys.stderr); return 1
    return 0


if __name__ == "__main__": sys.exit(main())
