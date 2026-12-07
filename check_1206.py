# -*- coding: utf-8 -*-
import json, collections, sys
sys.path.insert(0, ".")
d = json.load(open("data/sources/xiangcong_2026-12-06.json", encoding="utf-8"))
q = d["quotes"]
print("date", d["date"], "gen", d["generated_at"], "quotes", len(q), "forecasts", len(d["forecasts"]))
print("keys", sorted(d.keys()))
print("missing mid", sum(1 for x in q if x.get("mid") is None),
      "missing note", sum(1 for x in q if not x.get("note")),
      "bad unit", sum(1 for x in q if x.get("unit") != "元/公斤"))
print("pt", collections.Counter(x.get("price_type") for x in q))
print("dates", len(set(x.get("date") for x in q)),
      "provinces", len(set(x.get("province") for x in q if x.get("province") and x.get("province") != "全国")))
for f in d["forecasts"]:
    print("  ", f["horizon"], f["target_date"], f["center"], f["low"], f["high"], f["delta_pct"], f["confidence"])
print("summary len", len(d["summary"]))
w = json.load(open("data/weather_2026-12-06.json", encoding="utf-8"))
print("weather gen", w["generated_at"], "clim", w["core"]["climatology"]["window"])
print("d3", w["core"]["windows"]["d3"])
print("rain16", round(sum(x.get("precip") or 0 for x in w["core"]["daily"]), 1),
      "gale16", w["core"]["windows"]["m1"]["gale_days"])
z = json.load(open("data/disaster_2026-12-06.json", encoding="utf-8"))
print("dz total", z["total"], "top", z.get("hazard_stats", [])[:6],
      "YN", sum(n for p, n in z.get("province_stats", []) if p == "云南"))
h = open("outputs/香葱行情分析_2026-12-06.html", encoding="utf-8").read()
for t in ["第 41 期", "3.50（-2.8%", "连续五日", "销地首次倒挂",
          "xiangcong_2026-12-05.json", "12-05 起 16 天", "3.86", "3.60"]:
    print("stale/check", repr(t), h.count(t))
from src import sources
s = sources.load_sources(7)
print("sources", s.get("task_count"), s.get("total_quotes"), s.get("total_forecasts"))
