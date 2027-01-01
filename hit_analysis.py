# -*- coding: utf-8 -*-
"""六任务价格预测与实际价格命中分析（入口脚本）。

用法：python hit_analysis.py
产出：
  data/hit_analysis.json          结构化全量结果（含逐条明细）
  data/hit_analysis_detail.csv    逐条匹配明细（便于复查）
  outputs/hit_analysis.html       独立命中分析页（GitHub Pages 展示）
"""
from __future__ import annotations

import csv
import json
import os
import sys
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from src import hit_analysis as ha


def main():
    today = (datetime.now(timezone(timedelta(hours=8))).date()).isoformat()
    result = ha.analyze(today)
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "outputs"), exist_ok=True)

    jpath = os.path.join(ROOT, "data", "hit_analysis.json")
    with open(jpath, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    cpath = os.path.join(ROOT, "data", "hit_analysis_detail.csv")
    cols = ["forecast_date", "task", "horizon", "target_date", "scope", "scope_method",
            "item", "center", "low", "high", "delta_pct", "confidence",
            "actual", "actual_date", "actual_n", "actual_sources",
            "signed_error", "abs_error", "pct_error", "interval_hit",
            "direction_hit", "ref_price", "ref_date", "source_file"]
    with open(cpath, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in result["details"]:
            w.writerow(r)

    hpath = os.path.join(ROOT, "outputs", "hit_analysis.html")
    with open(hpath, "w", encoding="utf-8") as f:
        f.write(ha.render_page(result))

    o = result["metrics"]["overall"]
    print(f"命中分析完成：{today}｜扫描预测 {result['meta']['forecast_records']} 条，"
          f"匹配 {o['n']} 条｜MAE {ha._fmt(o['mae'])} 元/公斤，"
          f"MAPE {ha._pct(o['mape'])}，区间命中 {ha._pct(o['interval_hit'])}，"
          f"方向命中 {ha._pct(o['direction_hit'])}（{o['sample_flag']}）")
    for slug, name in ha.SLUGS.items():
        a = result["metrics"]["by_task"][slug]
        print(f"  {name}: n={a['n']} MAE={ha._fmt(a['mae'])} "
              f"MAPE={ha._pct(a['mape'])} 区间={ha._pct(a['interval_hit'])} "
              f"方向={ha._pct(a['direction_hit'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
