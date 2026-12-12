# -*- coding: utf-8 -*-
"""在 git 通道不通时，用 GitHub Git Data API 推送本地提交。

用法（在仓库目录下）：
    GH_TOKEN=xxx python _push_via_api.py                         # 本地 HEAD 与远端 diff
    GH_TOKEN=xxx python _push_via_api.py --base <共同祖先SHA>     # 分叉时保留本地改动

--base 模式：当本地与远端分叉（git fetch 不通、本地无远端对象）时，
以「共同祖先 -> 本地 HEAD」的改动为准，叠加到远端 main 的 tree 上，
等价于 git merge -X ours（保留本地新生成结果），再快进 refs/heads/main。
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
TOKEN = os.environ.get("GH_TOKEN", "").strip()

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE


def git(*args: str) -> str:
    """取 git 输出（文本）；强制关闭路径转义，避免中文文件名被转成八进制。"""
    return subprocess.run(
        ["git", "-c", "core.quotepath=false", *args],
        check=True, capture_output=True).stdout.decode().strip()


def git_bytes(*args: str) -> bytes:
    """取 git 原始字节（不做 strip，保留文件末尾换行）。"""
    return subprocess.run(
        ["git", "-c", "core.quotepath=false", *args],
        check=True, capture_output=True).stdout


def call(method: str, path: str, payload: dict | None = None) -> dict:
    url = API + path
    data = json.dumps(payload).encode() if payload is not None else None
    last_exc = None
    # 网络波动时连接可能超时；每个请求重试，指数退避后重试
    for attempt in range(12):
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Authorization", "Bearer " + TOKEN)
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        if data:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=25, context=CTX) as r:
                body = r.read().decode()
                return json.loads(body) if body else {}
        except Exception as exc:  # noqa: BLE001
            last_exc = exc
            if attempt < 11:
                time.sleep(min(2 ** attempt, 8))
    raise last_exc


def _mode(path: str, head: str) -> str:
    """取文件 mode（如 100644 / 100755），取不到按普通文件。"""
    try:
        out = git("ls-tree", head, "--", path)
        return out.split()[0] if out else "100644"
    except Exception:  # noqa: BLE001
        return "100644"


def main() -> int:
    if not TOKEN:
        print("缺少 GH_TOKEN")
        return 1

    base_arg = ""
    if "--base" in sys.argv:
        i = sys.argv.index("--base")
        if i + 1 >= len(sys.argv):
            print("--base 需要一个 SHA 参数")
            return 1
        base_arg = sys.argv[i + 1]

    head = git("rev-parse", "HEAD")
    message = git("log", "-1", "--pretty=%B", head)

    remote = call("GET", f"/repos/{OWNER}/{REPO}/git/ref/heads/main")["object"]["sha"]
    if remote == head:
        print("远端已是最新，无需推送")
        return 0

    print(f"本地 HEAD  {head[:7]}")
    print(f"远端 main  {remote[:7]}")

    base_tree = call("GET", f"/repos/{OWNER}/{REPO}/git/commits/{remote}")["tree"]["sha"]

    if base_arg:
        # 分叉：用「共同祖先 -> HEAD」的改动，叠加到远端 tree（保留本地，等价 merge -X ours）
        diff_base = base_arg
        print(f"分叉模式：以 {diff_base[:7]} -> HEAD 的改动叠加到远端 tree（-X ours）")
        status_lines = git("diff", "--name-status", "--no-renames", diff_base, head).splitlines()
        changes = []  # (status, path)
        for line in status_lines:
            if not line.strip():
                continue
            parts = line.split("\t")
            st = parts[0]
            path = parts[-1]
            # 处理 R100\told\tnew 之类：--no-renames 下不会出现，保险取最后一段
            changes.append((st[0], path))
    else:
        changed = git("diff", "--name-only", remote, head).splitlines()
        changes = [("M", p) for p in changed if p]

    print(f"待推送变更 {len(changes)} 个:")
    for st, p in changes:
        print(f"    [{st}] {p}")

    entries = []
    for st, path in changes:
        if st == "D":
            entries.append({"path": path, "mode": "100644", "type": "blob", "sha": None})
            print(f"    DELETE  {path}")
            continue
        try:
            raw = git_bytes("show", f"{head}:{path}")
        except Exception:  # noqa: BLE001
            print(f"    跳过（HEAD 无此文件）  {path}")
            continue
        sha = call("POST", f"/repos/{OWNER}/{REPO}/git/blobs",
                   {"content": base64.b64encode(raw).decode(), "encoding": "base64"})["sha"]
        entries.append({"path": path, "mode": _mode(path, head), "type": "blob", "sha": sha})
        print(f"    blob {sha[:10]}  {path}  {len(raw):,} B")

    tree = call("POST", f"/repos/{OWNER}/{REPO}/git/trees",
                {"base_tree": base_tree, "tree": entries})["sha"]
    commit = call("POST", f"/repos/{OWNER}/{REPO}/git/commits",
                  {"message": message, "tree": tree, "parents": [remote]})["sha"]
    print(f"新提交 {commit[:7]}")

    call("PATCH", f"/repos/{OWNER}/{REPO}/git/refs/heads/main", {"sha": commit, "force": False})
    print("refs/heads/main 已快进 ✓")
    print("本地需执行： git fetch origin && git reset --hard origin/main")
    return 0


if __name__ == "__main__":
    sys.exit(main())
