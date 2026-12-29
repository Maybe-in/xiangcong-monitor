# -*- coding: utf-8 -*-
"""从 data/sources/*.json 中按统一口径回补 price_history.json 的 observed 观测点。

仅取「云南产地综合交易价」红香葱 / 黑葱报价（元/公斤原生口径），
不生成任何新报价：每个回补点都对应源文件中已落盘的真实报价，并在 note 注明来源。
"""
from __future__ import annotations
import collections
import datetime as _dt
import glob
import json
import os

HIST = "data/price_history.json"
START = "2026-12-13"  # 12-12 及之前已有 observed 点
# 默认回补至昨日（避免当日尚未定稿的快照）；可用 OBS_END 覆盖
END = os.environ.get("OBS_END") or (_dt.date.today() - _dt.timedelta(days=1)).isoformat()

hist = json.load(open(HIST, encoding="utf-8"))
series = hist.setdefault("series", [])

# (date, variety) -> {(low, high, mid): set(源文件名)}
cand = collections.defaultdict(lambda: collections.defaultdict(set))
for path in sorted(glob.glob("data/sources/*.json")):
    fn = os.path.basename(path)
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception:
        continue
    for q in d.get("quotes", []):
        dt = q.get("date", "")
        if dt < START or dt > END:
            continue
        market = str(q.get("market", ""))
        note = str(q.get("note", ""))
        if "云南产地" not in market or not any(
            k in (market + note) for k in ("综合交易", "综合报价", "取中")
        ):
            continue
        # 品种可能在 variety 字段，也可能写在 market/note 中（如「综合交易价(红香葱)」）
        text = str(q.get("variety", "")) + " " + market + " " + note
        hits = [v for v in ("红香葱", "黑葱") if v in text]
        if len(hits) != 1:
            continue
        var = hits[0]
        low, high, mid = q.get("low"), q.get("high"), q.get("mid")
        if not all(isinstance(x, (int, float)) for x in (low, high, mid)) or low < 4.0:
            continue
        cand[(dt, var)][(low, high, mid)].add(fn)

new_pts = []
for (dt, var), band_map in sorted(cand.items()):
    # 取跨源文件出现频次最高的报价区间（同价多源交叉印证）
    (low, high, mid), files = max(
        band_map.items(), key=lambda kv: (len(kv[1]), kv[0][2])
    )
    fn = sorted(files)[0]
    srcs = ",".join(sorted({f.rsplit("_", 1)[0] for f in files}))
    note = ("回补自 data/sources/{0}（{1}）：云南产地综合交易价 {2:.1f}-{3:.1f} "
            "元/公斤取中 {4:.2f}；商品/精品葱产地交易口径，非泸西通货地头价；"
            "交叉印证任务 {5}").format(fn, dt, low, high, mid, srcs)
    new_pts.append({
        "date": dt,
        "variety": var,
        "market": "云南产地（综合交易价）",
        "price": mid,
        "source": "observed",
        "note": note,
    })

# 昆明王旗营小葱：多源交叉印证的真实报价，补齐长期停留在 12-12 的 observed 序列
WQY_START = "2026-12-26"
wqy_cand = collections.defaultdict(lambda: collections.defaultdict(set))
for path in sorted(glob.glob("data/sources/*.json")):
    fn = os.path.basename(path)
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception:
        continue
    for q in d.get("quotes", []):
        dt = q.get("date", "")
        if dt < WQY_START or dt > END:
            continue
        m = str(q.get("market", ""))
        if "王旗营" not in m:
            continue
        text = str(q.get("variety", "")) + " " + m + " " + str(q.get("note", ""))
        if "小葱" not in text or "大葱" in text:
            continue
        low, high, mid = q.get("low"), q.get("high"), q.get("mid")
        if not all(isinstance(x, (int, float)) for x in (low, high, mid)):
            continue
        wqy_cand[dt][(low, high, mid)].add(fn)

for dt, band_map in sorted(wqy_cand.items()):
    (low, high, mid), files = max(
        band_map.items(), key=lambda kv: (len(kv[1]), kv[0][2])
    )
    if len(files) < 2:
        continue  # 至少两源交叉印证，避免单源口径误入
    fn = sorted(files)[0]
    srcs = ",".join(sorted({f.rsplit("_", 1)[0] for f in files}))
    new_pts.append({
        "date": dt,
        "variety": "小葱",
        "market": "昆明王旗营",
        "price": mid,
        "source": "observed",
        "note": ("回补自 data/sources/{0}（{1}）：昆明景臻-王旗营小葱批发价 {2:.2f} 元/公斤"
                 "（前一日交易量见源报价说明）；交叉印证任务 {3}").format(fn, dt, mid, srcs),
    })

# 幂等：先移除同 (date, variety) 的 observed 点，再插入
keys = {(p["date"], p["variety"]) for p in new_pts}
series = [p for p in series
          if not (p.get("source") == "observed" and (p.get("date"), p.get("variety")) in keys)]
series.extend(new_pts)
series.sort(key=lambda p: (p.get("date", ""), p.get("variety", ""), p.get("source", "")))
hist["series"] = series

with open(HIST, "w", encoding="utf-8") as f:
    json.dump(hist, f, ensure_ascii=False, indent=2)

print("回补 王旗营小葱 observed 点数:",
      sum(1 for p in new_pts if p["variety"] == "小葱"))

print("回补 observed 点数:", len(new_pts))
for p in new_pts:
    print(" ", p["date"], p["variety"], p["price"], "|", p["note"][:95])
