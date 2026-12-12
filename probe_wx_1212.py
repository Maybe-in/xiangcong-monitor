# -*- coding: utf-8 -*-
import json
w = json.load(open("data/weather_2026-12-12.json", encoding="utf-8"))
c = w["core"]
d = c["daily"]
valid = [x for x in d if x.get("tmax") is not None]
print("generated_at", w.get("generated_at"), "n_days", len(valid))
w3 = c["windows"]["d3"]
clim = c["climatology"]["tmax_mean"]
print("d3 tmax_avg", w3["tmax_avg"], "clim", clim, "ANOM3", round(w3["tmax_avg"] - clim, 1))
print("clim window", c["climatology"].get("window"))
print("P3", round(sum((x.get("precip") or 0) for x in d[:3]), 1))
print("RAIN16", round(sum((x.get("precip") or 0) for x in d), 1),
      "RAIND16", sum(1 for x in d if (x.get("precip") or 0) >= 1))
cold = min(d, key=lambda x: x.get("tmin") if x.get("tmin") is not None else 99)
pk = max(d, key=lambda x: (x.get("precip") or 0))
print("COLD", cold["date"], cold.get("tmin"), "| PEAK", pk["date"], pk.get("precip"))
print("HEAVY>=10mm", sum(1 for x in d if (x.get("precip") or 0) >= 10))
print("windows keys", list(c.get("windows", {}).keys()))
print("---daily head---")
for x in d[:6]:
    print(x["date"], x.get("weather"), x.get("tmax"), x.get("tmin"), x.get("precip"))
print("---daily tail---")
for x in d[-6:]:
    print(x["date"], x.get("weather"), x.get("tmax"), x.get("tmin"), x.get("precip"))
print()
dz = json.load(open("data/disaster_2026-12-12.json", encoding="utf-8"))
print("=== disaster total", dz.get("total"), "generated_at", dz.get("generated_at"))
print("hazard_stats", dz.get("hazard_stats"))
print("province_stats top", dz.get("province_stats", [])[:8])
yn = [x for x in dz.get("production_area", []) if x.get("province") == "云南"]
print("云南 production_area", len(yn))
for x in yn[:5]:
    print("  ", x)
hh = [x for x in dz.get("production_area", []) if any(k in str(x) for k in ["红河", "泸西"])]
print("红河/泸西 hits", hh)
