#!/usr/bin/env python3
"""Fail when a past day in changelog.js has detailed items but no summary (SAO_CHANGELOG_SUM).

Rule (user 2026-11-07): the summary of a day is written the next day. Nothing used to check it, so days were
missed (11/27, 12/1; user 2026-12-02「為什麼這個狀況一直發生，為什麼要我一直去檢查」). Run this before every push
to main (and after midnight Taiwan time it also catches yesterday). Days before 2026-11-01 predate the summary
feature and are not checked. Usage: python3 -I tools/changelog_sum_check.py  (exit 1 = missing summaries)."""
import datetime, json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
js = "global.window={};require(%s);console.log(JSON.stringify({d:window.SAO_CHANGELOG.map(x=>x[0]),s:Object.keys(window.SAO_CHANGELOG_SUM||{})}))" % json.dumps(os.path.join(ROOT, "changelog.js"))
out = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8)).date().isoformat()
miss = [d for d in out["d"] if "2026-11-01" <= d < today and d not in out["s"]]
if miss:
    print("缺摘要（台灣今天 %s）：%s" % (today, "、".join(miss)), file=sys.stderr); sys.exit(1)
print("摘要齊全（台灣今天 %s，今天的摘要明天寫）" % today)
