#!/usr/bin/env python3
"""Fail when a past day in changelog.js has detailed items but no summary (SAO_CHANGELOG_SUM).

Rule (user 2026-12-02「跨日就要有摘要」, replacing the 11-07「摘要隔天寫」): every push of player-visible changes
updates that day's summary too, so the summary already exists when the day ends. This also checks TODAY, and
tests/smoke.py runs it, so every session's pre-push smoke fails until the summary is written. Days before
2026-11-01 predate the summary feature and are not checked. Usage: python3 -I tools/changelog_sum_check.py  (exit 1 = missing summaries)."""
import datetime, json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
js = "global.window={};require(%s);console.log(JSON.stringify({d:window.SAO_CHANGELOG.map(x=>x[0]),s:Object.keys(window.SAO_CHANGELOG_SUM||{})}))" % json.dumps(os.path.join(ROOT, "changelog.js"))
out = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8)).date().isoformat()
miss = [d for d in out["d"] if "2026-11-01" <= d <= today and d not in out["s"]]
if miss:
    print("缺摘要（台灣今天 %s；推送玩家看得到的改動時，當天的摘要要一起寫）：%s" % (today, "、".join(miss)), file=sys.stderr); sys.exit(1)
print("摘要齊全（台灣今天 %s，%s）" % (today, "今天的摘要也已經寫好" if today in out["d"] else "今天還沒有詳細項目"))
