#!/usr/bin/env python3
"""M07 read-only map publication gate. Run before publishing any changed reference map.

Uses the browser's actual FLOOR/JMV/jmFrame/JMFLS definitions, not a second hard-coded
map geometry. Current product contract: all three known surface references exist;
every level-1 cell in ceil(full/1024)^2 exists and is a decodable 256x256 JPEG;
explored.png is a decodable mw x mw PNG. No writes. Requires Node and Pillow.
--previous-ref checks that a changed reference set has a changed JMV token, before
publishing. It does not prove the CDN serves an atomic version of the files.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
from PIL import Image, ImageFile

ImageFile.LOAD_TRUNCATED_IMAGES = False
NODE = r"""
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),cp=require('node:child_process');
const root=process.argv[1],ref=process.argv[2]||'';
const read=p=>ref?cp.execFileSync('git',['-C',root,'show',`${ref}:${p}`],{encoding:'utf8',maxBuffer:32*1024*1024}):fs.readFileSync(path.join(root,p),'utf8');
const html=read('src/index.html'),ctx={window:{}};ctx.window.window=ctx.window;vm.createContext(ctx);
for(const f of ['data.js','data23.js','jmmeta.js'])vm.runInContext(read(f),ctx,{filename:f,timeout:10000});
function part(a,b){const i=html.indexOf(a),j=html.indexOf(b,i);if(i<0||j<=i)throw Error('reference source marker missing: '+a);return html.slice(i,j)}
function line(a){const i=html.indexOf(a),j=html.indexOf('\n',i);if(i<0||j<=i)throw Error('reference source marker missing: '+a);return html.slice(i,j)}
const code='const S1=window.SAO,S23=window.SAO23;\n'+part('const FLOORS={','Object.entries(FLOORS).forEach')+part('const jmFrame=f=>','// floors with no wiki map')+'\n'+line('const JMV=(f=FL)')+'\n'+line('const JMFLS=()=>')+'\nJMFLS().map(f=>({...jmFrame(f),version:JMV(f)}))';
const rows=vm.runInContext(code,ctx,{timeout:10000});process.stdout.write(JSON.stringify(rows));
"""


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def frames(root, ref=None):
    raw = subprocess.run(["node", "-e", NODE, str(root), ref or ""], check=True, capture_output=True, encoding="utf-8", timeout=60)
    rows = json.loads(raw.stdout)
    require([r["f"] for r in rows] == [1, 2, 3], "expected known reference floors 1,2,3 (intentional map-set change requires coordinated spec update)")
    for row in rows:
        require(row["tiles"] == f'tiles/f{row["f"]}jm', f'floor {row["f"]}: unexpected reference path')
        require(type(row["full"]) is int and row["full"] > 0 and row["full"] % 4 == 0, "invalid reference full size")
        require(type(row["mw"]) is int and row["mw"] > 0 and isinstance(row["version"], str), "invalid reference mask/version")
    return rows


def expected(row):
    n = (row["full"] + 1023) // 1024
    d = row["tiles"]
    return [(f"{d}/explored.png", "PNG", (row["mw"], row["mw"]))] + [
        (f"{d}/1/{c}_{r}.jpg", "JPEG", (256, 256)) for r in range(n) for c in range(n)
    ]


def git_bytes(root, ref, path):
    return subprocess.check_output(["git", "-C", str(root), "show", f"{ref}:{path}"], stderr=subprocess.PIPE, timeout=30)


def check(root, previous_ref=None):
    root = Path(root).resolve()
    old = {}
    if previous_ref:
        previous_ref = subprocess.check_output(["git", "-C", str(root), "rev-parse", "--verify", previous_ref + "^{commit}"], text=True, timeout=30).strip()
        old = {r["f"]: r for r in frames(root, previous_ref)}
    result = []
    for row in frames(root):
        assets = expected(row)
        expected_names = {Path(p).name for p, fmt, _ in assets if fmt == "JPEG"}
        directory = root / row["tiles"] / "1"
        actual = {p.name for p in directory.glob("*.jpg") if p.is_file()}
        require(actual == expected_names, f"floor {row['f']}: missing {sorted(expected_names-actual)}, extra {sorted(actual-expected_names)}")
        hashes = {}
        for rel, fmt, size in assets:
            p = root / rel
            require(p.is_file(), f"missing {rel}")
            raw = p.read_bytes()
            with Image.open(io.BytesIO(raw)) as im:
                require(im.format == fmt and im.size == size, f"invalid reference format/size {rel}: {im.format} {im.size}, expected {fmt} {size}")
                im.verify()
            # verify() alone is not a complete JPEG decode; force decoding too.
            with Image.open(io.BytesIO(raw)) as im:
                im.load()
            hashes[rel] = hashlib.sha256(raw).hexdigest()
        prev = old.get(row["f"])
        if prev and prev["version"] == row["version"]:
            require(row == prev, f"floor {row['f']}: frame changed without JMV change")
            for rel in hashes:
                try:
                    before = hashlib.sha256(git_bytes(root, previous_ref, rel)).hexdigest()
                except subprocess.CalledProcessError as e:
                    raise ValueError(f"new reference asset without JMV change: {rel}") from e
                require(before == hashes[rel], f"reference bytes changed without JMV change: {rel}")
        result.append({"floor": row["f"], "version": row["version"], "tiles": len(assets)-1, "mask": row["mw"], "asset_sha256": hashes})
    return {"status": "REFERENCE_ASSETS_PASS", "previous_ref": previous_ref, "assets": sum(len(x["asset_sha256"]) for x in result), "floors": result}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    p.add_argument("--previous-ref", help="pre-update commit; mandatory for map publisher version-transition check")
    a = p.parse_args()
    try:
        print(json.dumps(check(a.root, a.previous_ref), ensure_ascii=False))
        return 0
    except (ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError) as e:
        print(json.dumps({"status": "FAIL", "error": str(e)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
