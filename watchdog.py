# -*- coding: utf-8 -*-
"""Сторож: если бот не запущен — запускает его через workflow_dispatch."""
import json
import os
import urllib.request

token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
repo = os.environ.get("GITHUB_REPOSITORY")
if not token or not repo:
    raise SystemExit("нет GITHUB_TOKEN / GITHUB_REPOSITORY")

hdr = {
    "Authorization": "Bearer " + token,
    "Accept": "application/vnd.github+json",
    "User-Agent": "schedule-bot-watchdog",
    "Content-Type": "application/json",
}
base = "https://api.github.com/repos/%s/actions/workflows" % repo

req = urllib.request.Request(base + "/schedule.yml/runs?per_page=20", headers=hdr)
with urllib.request.urlopen(req, timeout=30) as r:
    runs = json.loads(r.read().decode("utf-8")).get("workflow_runs", [])

active = [x for x in runs if x.get("status") in ("in_progress", "queued", "waiting", "pending")]
if active:
    print("бот уже работает:", [(x["run_number"], x["status"]) for x in active])
else:
    body = json.dumps({"ref": os.environ.get("GITHUB_REF_NAME", "main")}).encode("utf-8")
    req = urllib.request.Request(base + "/schedule.yml/dispatches", data=body, headers=hdr, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        print("бот не запущен — отправлен новый запуск, HTTP", r.status)
