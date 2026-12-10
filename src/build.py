"""Build index.html (repo root, served by GitHub Pages) from src/index.html.

src/index.html is the editable page. It has no <!doctype>/<head> because it started as a
Claude artifact (the artifact host adds the skeleton). This script adds the skeleton and moves
everything up to the first </style> into <head>.

Usage (from the repo root):  python3 src/build.py [--draft]
Before writing index.html it runs the reference checker (tools/check_refs.py, R0.5 stage 1; needs Node).
If the checker finds an error that is not an approved exception, the build stops with exit 1 and
index.html is not written. --draft is for development only (unapproved exceptions are reported, not fatal).
Data files (data.js, data23.js, bosses.js, reports.js, hints.js) and images live in the repo
root and are edited there directly; this script does not touch them.
"""
import os, sys, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_args = [a for a in sys.argv[1:] if a in ("--draft",)]
_chk = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "tools", "check_refs.py"), "--root", ROOT, "--quiet"] + _args)
if _chk.returncode != 0:
    print("build stopped: reference check failed (see build/registry_report.md, or registry_report.draft.md with --draft)", file=sys.stderr)
    sys.exit(1)
body = open(os.path.join(ROOT, "src", "index.html"), encoding="utf-8").read()
head = '''<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="阿爾戈的攻略本：SAO Minecraft 艾恩葛朗特（Aincrad）攻略，地圖、怪物、裝備、配方、任務、地下城、職業技能、世界王。">
<meta property="og:type" content="website">
<meta property="og:site_name" content="阿爾戈的攻略本">
<meta property="og:title" content="阿爾戈的攻略本｜SAO Minecraft 艾恩葛朗特攻略">
<meta property="og:description" content="SAO Minecraft 艾恩葛朗特（Aincrad）攻略，地圖、怪物、裝備、配方、任務、地下城、職業技能、世界王。">
<meta property="og:url" content="https://cheng-1001.github.io/ArgoStrategyGuide/">
<meta property="og:image" content="https://cheng-1001.github.io/ArgoStrategyGuide/img/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="棕色皮革封面的 Guide Book 攻略本">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://cheng-1001.github.io/ArgoStrategyGuide/img/og.png">
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="img/favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="img/favicon-192.png">
<link rel="apple-touch-icon" href="img/apple-touch-icon.png">
<style>:root{color-scheme:light;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0;font:14px system-ui,-apple-system,"Segoe UI",sans-serif}img{max-width:100%}[hidden]{display:none!important}</style>
'''
i = body.index("</style>") + len("</style>")
page = head + body[:i] + "\n</head>\n<body>\n" + body[i:] + "\n</body>\n</html>\n"
# cache busting: each local script gets ?v=<content hash>, so a phone that still has an old copy of a data file
# (GitHub Pages lets browsers keep files 10 minutes) loads the new one as soon as it gets the new page
import re, hashlib
def _ver(m):
    f = os.path.join(ROOT, m.group(1))
    if not os.path.isfile(f): return m.group(0)
    return '<script src="%s?v=%s"' % (m.group(1), hashlib.md5(open(f, "rb").read()).hexdigest()[:8])
page = re.sub(r'<script src="([\w.-]+\.js)"', _ver, page)
# build id: the page checks it against the live copy (fetched without cache) and offers a reload when they differ
build = hashlib.md5(page.encode("utf-8")).hexdigest()[:10]
page = page.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="sao-build" content="%s">' % build, 1)
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(page)
open(os.path.join(ROOT, ".nojekyll"), "w").close()
print("built index.html")
