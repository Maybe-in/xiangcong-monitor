# -*- coding: utf-8 -*-
import json, os, re
from collections import Counter

p = "data/sources/xiangcong_2026-12-13.json"
d = json.load(open(p, encoding="utf-8"))
print("=== schema 顶键 ===", list(d.keys()))
print("task", d["task"], "| task_id", d["task_id"], "| date", d["date"], "| generated_at", d["generated_at"])
q = d["quotes"]
print("quotes", len(q), "forecasts", len(d["forecasts"]))
allow = {"产地地头价","产地收购价","产地批发价","销地批发价","零售价"}
errs = []
dates = set(); provs = set(); pt = Counter(); unit = Counter(); missing_note = 0; missing_src = 0
for x in q:
    if x.get("unit") != "元/公斤": errs.append("unit:"+str(x.get("unit")))
    if x.get("price_type") not in allow: errs.append("pt:"+str(x.get("price_type")))
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(x.get("date"))): errs.append("date:"+str(x.get("date")))
    if x.get("mid") is None: errs.append("midNone:"+str(x.get("market")))
    dates.add(str(x.get("date"))); provs.add(str(x.get("province")))
    pt[x.get("price_type")] += 1; unit[x.get("unit")] += 1
    if not x.get("note"): missing_note += 1
    if not x.get("source"): missing_src += 1
print("校验错误", len(errs), errs[:8])
print("省区数", len(provs), "日期数", len(dates), "日期范围", min(dates), "~", max(dates))
print("price_type分布", dict(pt))
print("note缺失", missing_note, "source缺失", missing_src, "summary字数", len(d["summary"]))
print("--- forecasts ---")
for f in d["forecasts"]:
    print(f["horizon"], f["target_date"], "center", f["center"], "low", f["low"], "high", f["high"], "delta", f["delta_pct"], "conf", f["confidence"], "| note字数", len(f["note"]))
print("--- 数据日关键报价 ---")
for x in q:
    if x.get("date") == "2026-12-13" and x.get("market") in ("云南红河州泸西县","云南玉溪通海县","云南产地综合交易价","昆明王旗营蔬菜批发市场") and any(k in str(x.get("variety","")) for k in ("红香葱","黑香葱","红葱","黑葱","小葱")):
        print(" ", x["market"], "|", x["variety"], "|", x["price_type"], x["low"], x["high"], x["mid"])

# sources.load_sources 汇总可读性
import sys
sys.path.insert(0, ".")
try:
    from src import sources
    s = sources.load_sources()
    if isinstance(s, tuple):
        print("load_sources ok=", s[0], "tasks=", s[1] if len(s)>1 else "?", "quotes=", s[2] if len(s)>2 else "?")
    else:
        print("load_sources type", type(s).__name__, "len", len(s) if hasattr(s,'__len__') else "?")
except Exception as e:
    print("load_sources ERR", repr(e)[:200])

# HTML 检查
hp = "outputs/香葱行情分析_2026-12-13.html"
h = open(hp, encoding="utf-8").read()
print("=== HTML ===", "size", os.path.getsize(hp), "svg", h.count("<svg"), "table", h.count("<table"),
      "div", h.count("<div"), h.count("</div>"), "残留占位符", len(re.findall(r"__[A-Z0-9_]+__", h)))
for tok in ["5.05","5.70","3.00","4.37","6.0","8.0","连续第 49 期","2026-12-13"]:
    print("  token", tok, "->", h.count(tok))
