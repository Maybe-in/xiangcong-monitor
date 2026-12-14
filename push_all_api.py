# -*- coding: utf-8 -*-
"""可靠的 GitHub 推送：完全走 REST API，不依赖 SSH key / git 443 通道。

背景：本机 SSH 私钥 /c/ssh-keys/github_id_ed25519 已缺失，git over 443 常超时/重置，
但 api.github.com 与 Windows 凭据管理器（git:https://github.com -> Maybe-in）可用。
本脚本把「需要入库的路径」全量上传为 blob，基于远端 main 的 tree 构造新提交并快进 ref，
因此不需要 git fetch、不要求本地 HEAD 与远端 SHA 一致，天然幂等。

用法（仓库根目录）：
    python push_all_api.py "提交说明"
GH_TOKEN 优先级：环境变量 > git credential manager。
"""
from __future__ import annotations

import base64
import json
import os
import ssl
import subprocess
import sys
import time
import urllib.request

OWNER = "Maybe-in"
REPO = "xiangcong-monitor"
API = "https://api.github.com"
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

# 需要推送入库的路径（目录递归）。报告、数据、流水线源码与任务配置快照都在此。
PUSH_DIRS = ["data", "outputs", "automations", "src"]
PUSH_FILES = [
    "run.py", "requirements.txt", "README.md", ".gitignore",
    ".github/workflows/daily-report.yml",
]


def get_token() -> str:
    tok = os.environ.get("GH_TOKEN", "").strip()
    if tok:
        return tok
    try:
        out = subprocess.run(
            ["git", "credential", "fill"],
            input=b"protocol=https\nhost=github.com\n\n",
            capture_output=True, check=True,
        ).stdout.decode()
        for line in out.splitlines():
            if line.startswith("password="):
                return line.split("=", 1)[1].strip()
    except Exception:  # noqa: BLE001
        pass
    return ""


TOKEN = get_token()


def call(method: str, path: str, payload: dict | None = None):
    url = API + path
    data = json.dumps(payload).encode() if payload is not None else None
    last = None
    for attempt in range(10):
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Authorization", "Bearer " + TOKEN)
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        req.add_header("User-Agent", "xiangcong-daily-push")
        if data:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
                body = r.read().decode()
                return json.loads(body) if body else {}
        except Exception as exc:  # noqa: BLE001
            last = exc
            if attempt < 9:
                time.sleep(min(2 ** attempt, 8))
    raise last


def collect_files() -> list[str]:
    paths: list[str] = []
    for d in PUSH_DIRS:
        if not os.path.isdir(d):
            continue
        for root, _dirs, files in os.walk(d):
            for fn in files:
                p = os.path.join(root, fn).replace("\\", "/")
                paths.append(p)
    for f in PUSH_FILES:
        if os.path.isfile(f):
            paths.append(f)
    return sorted(set(paths))


def main() -> int:
    if not TOKEN:
        print("缺少 GH_TOKEN（环境变量与 git credential manager 均无）")
        return 1
    msg = sys.argv[1] if len(sys.argv) > 1 else "chore: 香葱行情日报自动推送"

    ref = call("GET", f"/repos/{OWNER}/{REPO}/git/ref/heads/main")["object"]["sha"]
    commit = call("GET", f"/repos/{OWNER}/{REPO}/git/commits/{ref}")
    base_tree = commit["tree"]["sha"]
    print(f"远端 main {ref[:7]}  base_tree {base_tree[:7]}")

    paths = collect_files()
    print(f"待同步文件 {len(paths)} 个")
    entries = []
    for i, p in enumerate(paths, 1):
        raw = open(p, "rb").read()
        sha = call("POST", f"/repos/{OWNER}/{REPO}/git/blobs",
                   {"content": base64.b64encode(raw).decode(), "encoding": "base64"})["sha"]
        entries.append({"path": p, "mode": "100644", "type": "blob", "sha": sha})
        if i % 10 == 0 or i == len(paths):
            print(f"  blobs {i}/{len(paths)}")

    tree = call("POST", f"/repos/{OWNER}/{REPO}/git/trees",
                {"base_tree": base_tree, "tree": entries})["sha"]
    new_commit = call("POST", f"/repos/{OWNER}/{REPO}/git/commits",
                      {"message": msg, "tree": tree, "parents": [ref]})["sha"]
    call("PATCH", f"/repos/{OWNER}/{REPO}/git/refs/heads/main",
         {"sha": new_commit, "force": False})
    print(f"推送成功：{ref[:7]} -> {new_commit[:7]}  ({msg})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
