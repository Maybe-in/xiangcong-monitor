# -*- coding: utf-8 -*-
"""只推送指定变更文件到 GitHub main（REST API，免 SSH / 免 git 443）。
用法：python push_changed_api.py "提交说明" 相对路径1 相对路径2 ...
相比 push_all_api.py 的全量 blob 上传，本脚本仅上传列出的文件，快且稳。
"""
from __future__ import annotations
import base64, json, os, ssl, subprocess, sys, time, urllib.request

OWNER, REPO, API = "Maybe-in", "xiangcong-monitor", "https://api.github.com"
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE

def get_token():
    tok = os.environ.get("GH_TOKEN", "").strip()
    if tok: return tok
    try:
        out = subprocess.run(["git","credential","fill"], input=b"protocol=https\nhost=github.com\n\n",
                             capture_output=True, check=True).stdout.decode()
        for ln in out.splitlines():
            if ln.startswith("password="): return ln.split("=",1)[1].strip()
    except Exception: pass
    return ""

TOKEN = get_token()

def call(method, path, payload=None):
    url = API + path
    data = json.dumps(payload).encode() if payload is not None else None
    last = None
    for a in range(8):
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Authorization","Bearer "+TOKEN)
        req.add_header("Accept","application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version","2022-11-28")
        req.add_header("User-Agent","xiangcong-push-changed")
        if data: req.add_header("Content-Type","application/json")
        try:
            with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
                b = r.read().decode()
                return json.loads(b) if b else {}
        except Exception as e:
            last = e
            if a < 7: time.sleep(min(2**a, 6))
    raise last

def main():
    if not TOKEN:
        print("缺少 token"); return 1
    args = sys.argv[1:]
    msg = args[0] if args else "chore: 同步配置快照"
    paths = args[1:]
    if not paths:
        print("未指定文件"); return 1
    ref = call("GET", f"/repos/{OWNER}/{REPO}/git/ref/heads/main")["object"]["sha"]
    base_tree = call("GET", f"/repos/{OWNER}/{REPO}/git/commits/{ref}")["tree"]["sha"]
    print(f"remote main {ref[:7]} base_tree {base_tree[:7]}", flush=True)
    entries = []
    for p in paths:
        raw = open(p,"rb").read()
        sha = call("POST", f"/repos/{OWNER}/{REPO}/git/blobs",
                   {"content":base64.b64encode(raw).decode(),"encoding":"base64"})["sha"]
        entries.append({"path":p.replace("\\","/"),"mode":"100644","type":"blob","sha":sha})
        print(f"  blob ok {p} ({len(raw)}B)", flush=True)
    tree = call("POST", f"/repos/{OWNER}/{REPO}/git/trees",
                {"base_tree":base_tree,"tree":entries})["sha"]
    nc = call("POST", f"/repos/{OWNER}/{REPO}/git/commits",
              {"message":msg,"tree":tree,"parents":[ref]})["sha"]
    call("PATCH", f"/repos/{OWNER}/{REPO}/git/refs/heads/main", {"sha":nc,"force":False})
    print(f"推送成功：{ref[:7]} -> {nc[:7]}  ({msg})", flush=True)
    return 0

if __name__ == "__main__":
    sys.exit(main())
