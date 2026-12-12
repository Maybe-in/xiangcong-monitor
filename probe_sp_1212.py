# -*- coding: utf-8 -*-
import json
for fn in ["grok_2026-12-12.json", "gemini_2026-12-12.json", "national_2026-12-12.json"]:
    d = json.load(open("data/sources/" + fn, encoding="utf-8"))
    print("===", fn)
    seen = set()
    for q in d.get("quotes", []):
        if str(q.get("date")) != "2026-12-11":
            continue
        m = q.get("mid")
        if not m or m == 0:
            continue
        mk = str(q.get("market", ""))
        vr = str(q.get("variety", "")) + str(q.get("item", ""))
        pt = str(q.get("price_type", ""))
        pv = str(q.get("province", ""))
        # 外省销地/零售单点；排除云南本地与宏观
        if pv in ("云南", "") or "全国" in mk or "宏观" in pt:
            continue
        key = (mk, vr, m)
        if key in seen:
            continue
        seen.add(key)
        if any(t in vr for t in ("葱",)) or "葱" in mk:
            print("  ", pv, "|", mk, "|", vr, "|", pt, "|", q.get("low"), q.get("high"), m)
