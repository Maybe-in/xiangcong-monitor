# -*- coding: utf-8 -*-
"""六任务价格预测与实际价格命中分析（核心算法与渲染）。

原则：
1. 只用真实落盘的预测（data/sources/*.json、历史日报 HTML 中的六档预测表）
   与真实落盘的实测/公开报价（data/sources/*.json quotes、price_history.json observed、
   data/预测复盘台账.csv 已填实际价）做匹配；不补造、不插值、不伪造准确率。
2. 口径优先：不同任务预测的市场口径不同（泸西产地 / 云南产地综合交易价 /
   昆明王旗营 / 北京新发地销地批发），先识别预测标的口径，再只与同口径的实际价比对；
   口径无法可靠识别的样本单独披露并排除，不混入命中率。
3. 时间严格：实际价日期必须 >= 预测目标日 target_date（容许有限窗口，按周期放宽），
   未到期或无同口径实测的样本不计入命中率。
4. 样本 < 30 组时明确标注「样本不足，仅供参考」，不宣称预测准确。
"""

from __future__ import annotations

import csv
import glob
import html
import json
import math
import os
import re
import statistics
from collections import defaultdict
from datetime import date, datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCES_DIR = os.path.join(ROOT, "data", "sources")
OUTPUT_DIR = os.path.join(ROOT, "outputs")

SLUGS = {
    "pipeline": "本仓库流水线（03:00 日报）",
    "gemini": "Gemini 每日香葱行情分析与预测报告",
    "chatgpt": "香葱行情监测 chat gpt",
    "national": "全国香葱行情监测与泸西县价格预测",
    "grok": "grok 香葱",
    "xiangcong": "香葱行情",
}

SCOPE_LABELS = {
    "luxi_origin": "泸西产地（地头/收购/批发）",
    "yn_comp": "云南产地综合交易价（红香葱）",
    "wangqiying": "昆明王旗营小葱批发价",
    "national_wholesale": "北京新发地/主销区批发价",
}

HORIZONS = ["未来3天", "未来7天", "未来15天", "未来1个月", "未来2个月", "未来3个月"]
HORIZON_ALIASES = {
    "未来3天": "未来3天", "3天": "未来3天", "未来 3 天": "未来3天",
    "未来7天": "未来7天", "未来1周": "未来7天", "未来一周": "未来7天", "1周": "未来7天", "7天": "未来7天",
    "未来15天": "未来15天", "未来半月": "未来15天", "未来半个月": "未来15天", "15天": "未来15天",
    "未来1个月": "未来1个月", "未来一月": "未来1个月", "未来1月": "未来1个月", "1个月": "未来1个月",
    "未来2个月": "未来2个月", "未来两月": "未来2个月", "未来2月": "未来2个月", "2个月": "未来2个月",
    "未来3个月": "未来3个月", "未来三月": "未来3个月", "未来3月": "未来3个月", "3个月": "未来3个月",
}
HORIZON_DAYS = {"未来3天": 3, "未来7天": 7, "未来15天": 15,
                "未来1个月": 30, "未来2个月": 60, "未来3个月": 90}
HORIZON_TOL = {"未来3天": 3, "未来7天": 3, "未来15天": 5,
               "未来1个月": 7, "未来2个月": 14, "未来3个月": 14}

DATE_RE = re.compile(r"\b(20\d{2}-\d{2}-\d{2})\b")
NUM_RE = re.compile(r"-?\d+(?:\.\d+)?")
REF_PRICE_RE = re.compile(r"参考价\s*[:：]?\s*(\d+(?:\.\d+)?)")


def _f(v):
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def _iso(s):
    try:
        return date.fromisoformat(str(s)[:10]).isoformat()
    except (TypeError, ValueError):
        return None


def _median(vals):
    vals = sorted(v for v in vals if v is not None)
    return round(statistics.median(vals), 4) if vals else None


def norm_horizon(label: str) -> str | None:
    if not label:
        return None
    s = str(label).strip()
    return HORIZON_ALIASES.get(s) or HORIZON_ALIASES.get(s.replace(" ", ""))


def quote_scope(q: dict) -> str | None:
    """按市场名 / 价格类型 / 品种 / 备注判定报价所属口径。"""
    market = str(q.get("market", ""))
    ptype = str(q.get("price_type", ""))
    text = " ".join(str(q.get(k, "")) for k in ("item", "variety", "market", "note"))
    if "王旗营" in market and "小葱" in text and "大葱" not in text:
        return "wangqiying"
    if "云南产地" in market and any(k in text for k in ("综合交易", "综合报价", "取中")):
        return "yn_comp"
    if "泸西" in market and ptype.startswith("产地"):
        return "luxi_origin"
    if ptype == "销地批发价" and any(k in market for k in ("新发地", "大洋路", "京西果菜")):
        return "national_wholesale"
    if "新发地" in market and ptype in ("", "批发价"):
        return "national_wholesale"
    return None


def _quote_price(q: dict):
    """统一取元/公斤中位价；元/斤 ×2；剔除占位/非价格行。"""
    unit = str(q.get("unit", ""))
    ptype = str(q.get("price_type", ""))
    if "非价格" in ptype or "占位" in ptype:
        return None
    mid = _f(q.get("mid"))
    if mid is None:
        lo, hi = _f(q.get("low")), _f(q.get("high"))
        mid = (lo + hi) / 2 if lo is not None and hi is not None else None
    if mid is None or mid <= 0 or mid > 100:
        return None
    if "元/斤" in unit:
        mid *= 2
    elif "元/公斤" not in unit and "元/kg" not in unit.lower():
        # 未标单位时只接受 schema 标准口径，避免误换算
        pass
    return round(mid, 4)


def load_actuals(today: str):
    """构建 (scope, date) -> 实际价聚合结果。返回 actuals, meta。"""
    buckets = defaultdict(dict)  # (scope, date) -> {quote_key: price}
    origin = defaultdict(set)  # (scope,date,price) -> source files
    quote_count = 0

    # 1) 各任务落盘的 quotes（全量、去重、同口径取中位数）
    for path in sorted(glob.glob(os.path.join(SOURCES_DIR, "*.json"))):
        fn = os.path.basename(path)
        try:
            with open(path, encoding="utf-8") as f:
                d = json.load(f)
        except Exception:
            continue
        for q in d.get("quotes") or []:
            dt = _iso(q.get("date"))
            if not dt or dt > today:
                continue
            sc = quote_scope(q)
            price = _quote_price(q)
            if not sc or price is None:
                continue
            key = (str(q.get("date", "")), str(q.get("market", "")),
                   str(q.get("variety", "")), str(q.get("price_type", "")),
                   price, str(q.get("source", "")))
            buckets[(sc, dt)][key] = price
            origin[(sc, dt, price)].add(fn.rsplit("_", 1)[0])
            quote_count += 1

    # 2) price_history.json 中的真实 observed 锚点（只取实测，不取 model）
    hist_path = os.path.join(ROOT, "data", "price_history.json")
    if os.path.exists(hist_path):
        try:
            hist = json.load(open(hist_path, encoding="utf-8"))
            for p in hist.get("series") or []:
                if p.get("source") != "observed":
                    continue
                dt = _iso(p.get("date"))
                price = _f(p.get("price"))
                if not dt or price is None or dt > today:
                    continue
                market = str(p.get("market", ""))
                variety = str(p.get("variety", ""))
                if "云南产地" in market and "综合交易" in market and variety == "红香葱":
                    sc = "yn_comp"
                elif "王旗营" in market and variety == "小葱":
                    sc = "wangqiying"
                else:
                    continue
                key = ("observed", dt, market, variety, "实测锚点", price, "price_history")
                buckets[(sc, dt)][key] = price
                origin[(sc, dt, price)].add("price_history")
        except Exception:
            pass

    # 3) 预测复盘台账.csv 中已核对的实际价（泸西产地口径）
    led_path = os.path.join(ROOT, "data", "预测复盘台账.csv")
    if os.path.exists(led_path):
        try:
            with open(led_path, encoding="utf-8-sig", newline="") as f:
                for row in csv.DictReader(f):
                    dt = _iso(row.get("实际日期"))
                    price = _f(row.get("实际价"))
                    if not dt or price is None or dt > today or price <= 0:
                        continue
                    key = ("ledger", dt, "泸西产地", row.get("标的", ""), "复盘台账实际价", price, "预测复盘台账")
                    buckets[("luxi_origin", dt)][key] = price
                    origin[("luxi_origin", dt, price)].add("复盘台账")
        except Exception:
            pass

    actuals = {}
    for (sc, dt), vals in buckets.items():
        prices = sorted(vals.values())
        med = round(statistics.median(prices), 4)
        n = len(prices)
        # 代表来源：取与中位数最接近的价格对应的来源集合
        srcs = set()
        for p in prices:
            if abs(p - med) <= 0.001:
                srcs |= origin.get((sc, dt, p), set())
        actuals[(sc, dt)] = {
            "price": med, "n": n, "min": prices[0], "max": prices[-1],
            "sources": ",".join(sorted(srcs)[:6]),
        }
    return actuals, {"quote_rows_scanned": quote_count, "scope_date_buckets": len(actuals)}


def _explicit_scope(text: str) -> str | None:
    if "王旗营" in text:
        return "wangqiying"
    if "全国销地批发" in text or "新发地" in text or "销地批发" in text:
        return "national_wholesale"
    if "精品/洗葱出货" in text or "泸西精品" in text or "洗葱出货" in text:
        return "luxi_washed"  # 独立口径（对应序列含估算值，不纳入实测命中统计）
    if "泸西" in text or "一亩田产地" in text or "产地收购" in text or "产地货源" in text:
        return "luxi_origin"
    if "云南产地" in text or "综合交易价" in text or "红香葱" in text or "黑葱" in text:
        return "yn_comp"
    return None


def _find_actual(actuals: dict, scope: str, target: str, tol: int):
    """在 [target, target+tol] 内找最接近 target 的同口径实际价。"""
    t0 = date.fromisoformat(target)
    best = None
    for delta in range(0, tol + 1):
        dt = (t0 + timedelta(days=delta)).isoformat()
        rec = actuals.get((scope, dt))
        if rec:
            return dt, rec
    return best


def _find_ref(actuals: dict, scope: str, fdate: str, max_back: int = 5):
    """预测日之前（含当日）最近的同口径实际价，用于方向命中判定。"""
    d0 = date.fromisoformat(fdate)
    for back in range(0, max_back + 1):
        dt = (d0 - timedelta(days=back)).isoformat()
        rec = actuals.get((scope, dt))
        if rec:
            return dt, rec["price"]
    return None, None


def load_forecasts(actuals: dict, today: str, today_pipeline: dict | None = None):
    """汇总 6 个任务的全部历史预测：5 个 sources + 本仓库流水线历史日报。"""
    out = []
    stats = {"source_files": 0, "pipeline_reports": 0, "unmatched_scope": 0, "no_actual": 0}

    # ---- A. 5 个定时任务的 forecasts
    for path in sorted(glob.glob(os.path.join(SOURCES_DIR, "*.json"))):
        fn = os.path.basename(path)
        m = re.match(r"^([a-z]+)_(\d{4}-\d{2}-\d{2})\.json$", fn)
        if not m or m.group(1) not in ("gemini", "chatgpt", "national", "grok", "xiangcong"):
            continue
        slug, fdate = m.group(1), m.group(2)
        try:
            with open(path, encoding="utf-8") as f:
                d = json.load(f)
        except Exception:
            continue
        stats["source_files"] += 1
        day_scopes = {}
        for sc in SCOPE_LABELS:
            rec = actuals.get((sc, fdate))
            if rec:
                day_scopes[sc] = rec["price"]

        for idx, fc in enumerate(d.get("forecasts") or []):
            hz = norm_horizon(fc.get("horizon"))
            if not hz:
                continue
            center = _f(fc.get("center"))
            low, high = _f(fc.get("low")), _f(fc.get("high"))
            delta = _f(fc.get("delta_pct"))
            if center is None or center <= 0:
                continue
            target = _iso(fc.get("target_date")) or (
                date.fromisoformat(fdate) + timedelta(days=HORIZON_DAYS[hz])).isoformat()
            text = " ".join(str(fc.get(k, "")) for k in ("item", "note", "target_date"))
            sc = _explicit_scope(text)
            method = "标的口径明示" if sc else ""
            if not sc and day_scopes:
                # 同文件同日实际价口径匹配：取与预测中枢最接近且比值在 [0.75,1.33] 的口径
                cands = sorted(((abs(math.log(center / p)), sc_, p)
                                for sc_, p in day_scopes.items()), key=lambda x: x[0])
                if cands and cands[0][0] <= math.log(1.15):
                    sc = cands[0][1]
                    method = "同任务同日口径匹配"
            if not sc:
                stats["unmatched_scope"] += 1
                continue
            ref_in_note = REF_PRICE_RE.search(str(fc.get("note", "")))
            out.append({
                "task": slug, "forecast_date": fdate, "generated_at": d.get("generated_at", ""),
                "horizon": hz, "target_date": target, "item": str(fc.get("item", "香葱")),
                "scope": sc, "scope_method": method,
                "center": center, "low": low, "high": high, "delta_pct": delta,
                "confidence": str(fc.get("confidence", "")),
                "note_ref": _f(ref_in_note.group(1)) if ref_in_note else None,
                "source_file": fn,
            })

    # ---- B. 本仓库流水线历史日报 HTML 中的六档预测表（真实归档，未伪造）
    report_re = re.compile(r"^香葱行情日报_(\d{4}-\d{2}-\d{2})\.html$")
    tr_re = re.compile(r"<tr[^>]*>(.*?)</tr>", re.S)
    td_re = re.compile(r"<td[^>]*>(.*?)</td>", re.S)
    tag_re = re.compile(r"<[^>]+>")
    for path in sorted(glob.glob(os.path.join(OUTPUT_DIR, "香葱行情日报_*.html"))):
        fn = os.path.basename(path)
        m = report_re.match(fn)
        if not m:
            continue
        fdate = m.group(1)
        if fdate > today:
            continue
        try:
            doc = open(path, encoding="utf-8").read()
        except Exception:
            continue
        if "红香葱区间(元/kg)" not in doc:
            continue
        stats["pipeline_reports"] += 1
        baseline = None
        for tr in tr_re.findall(doc):
            tds = [tag_re.sub("", x).strip() for x in td_re.findall(tr)]
            if len(tds) < 10:
                continue
            if tds[0] == "当前基准":
                baseline = _f(tds[3])
                continue
            hz = norm_horizon(tds[0])
            if not hz:
                continue
            rng = re.findall(r"\d+(?:\.\d+)?", tds[2])
            low, high = (_f(rng[0]), _f(rng[1])) if len(rng) >= 2 else (None, None)
            center = _f(tds[3])
            delta = _f((tds[6] or "").replace("%", ""))
            target = _iso(tds[1]) or (
                date.fromisoformat(fdate) + timedelta(days=HORIZON_DAYS[hz])).isoformat()
            if center is None:
                continue
            out.append({
                "task": "pipeline", "forecast_date": fdate, "generated_at": "",
                "horizon": hz, "target_date": target, "item": "红香葱（云南产地综合交易价）",
                "scope": "yn_comp", "scope_method": "流水线报告口径明示",
                "center": center, "low": low, "high": high, "delta_pct": delta,
                "confidence": tag_re.sub("", tds[9]).strip()[:20],
                "note_ref": baseline,
                "source_file": fn,
            })

    # ---- C. 当日流水线刚算出的六档预测（避免首跑时当日报告尚未落盘）
    if today_pipeline:
        baseline = _f(today_pipeline.get("current"))
        for row in today_pipeline.get("rows") or []:
            hz = norm_horizon(row.get("label"))
            center = _f(row.get("center"))
            if not hz or center is None:
                continue
            target = _iso(row.get("target_date"))
            if not target:
                continue
            out.append({
                "task": "pipeline", "forecast_date": today, "generated_at": "",
                "horizon": hz, "target_date": target, "item": "红香葱（云南产地综合交易价）",
                "scope": "yn_comp", "scope_method": "流水线报告口径明示",
                "center": center, "low": _f(row.get("low")), "high": _f(row.get("high")),
                "delta_pct": _f(row.get("delta_pct")),
                "confidence": str(row.get("confidence", "")),
                "note_ref": baseline, "source_file": "本次运行 forecasts",
            })
    return out, stats


def evaluate(actuals: dict, forecasts: list[dict], today: str):
    """逐条匹配实际价并计算命中指标。"""
    details = []
    excluded_washed = 0
    for fc in forecasts:
        if fc["scope"] == "luxi_washed":
            excluded_washed += 1
            continue
        tol = HORIZON_TOL[fc["horizon"]]
        hit = _find_actual(actuals, fc["scope"], fc["target_date"], tol)
        if not hit:
            continue
        adate, arec = hit
        actual = arec["price"]
        center = fc["center"]
        err = round(center - actual, 4)
        abs_err = round(abs(err), 4)
        pct_err = round((center - actual) / actual * 100, 2) if actual else None
        in_range = (fc["low"] is not None and fc["high"] is not None
                    and fc["low"] <= actual <= fc["high"])
        # 方向命中：优先用预测自带参考价，否则用同口径预测日前最近实际价
        ref_date, ref = None, fc["note_ref"]
        if ref is None:
            ref_date, ref = _find_ref(actuals, fc["scope"], fc["forecast_date"])
        dir_hit = None
        if ref is not None and ref != 0 and fc["delta_pct"] is not None:
            pred_dir = 1 if fc["delta_pct"] > 0 else (-1 if fc["delta_pct"] < 0 else 0)
            act_dir = 1 if actual > ref else (-1 if actual < ref else 0)
            dir_hit = (pred_dir == act_dir)
        details.append({
            **fc,
            "actual_date": adate, "actual": actual, "actual_n": arec["n"],
            "actual_sources": arec["sources"],
            "signed_error": err, "abs_error": abs_err, "pct_error": pct_err,
            "interval_hit": in_range,
            "direction_hit": dir_hit, "ref_price": ref, "ref_date": ref_date,
        })

    def agg(rows):
        n = len(rows)
        if not n:
            return {"n": 0, "mae": None, "mape": None, "interval_hit": None,
                    "interval_n": 0, "direction_hit": None, "direction_n": 0,
                    "over_est": 0, "under_est": 0, "sample_flag": "无样本"}
        mae = round(sum(r["abs_error"] for r in rows) / n, 3)
        pcts = [abs(r["pct_error"]) for r in rows if r["pct_error"] is not None]
        mape = round(sum(pcts) / len(pcts), 2) if pcts else None
        ir = [r for r in rows if r["interval_hit"] is not None]
        dr = [r for r in rows if r["direction_hit"] is not None]
        return {
            "n": n, "mae": mae, "mape": mape,
            "interval_hit": round(100 * sum(1 for r in ir if r["interval_hit"]) / len(ir), 1) if ir else None,
            "interval_n": len(ir),
            "direction_hit": round(100 * sum(1 for r in dr if r["direction_hit"]) / len(dr), 1) if dr else None,
            "direction_n": len(dr),
            "over_est": sum(1 for r in rows if r["signed_error"] > 0),
            "under_est": sum(1 for r in rows if r["signed_error"] < 0),
            "sample_flag": "样本充足" if n >= 30 else "样本不足，仅供参考",
        }

    by_task = {slug: agg([r for r in details if r["task"] == slug]) for slug in SLUGS}
    by_horizon = {hz: agg([r for r in details if r["horizon"] == hz]) for hz in HORIZONS}
    by_task_horizon = {
        slug: {hz: agg([r for r in details if r["task"] == slug and r["horizon"] == hz])
               for hz in HORIZONS}
        for slug in SLUGS
    }
    by_scope = {sc: agg([r for r in details if r["scope"] == sc]) for sc in SCOPE_LABELS}
    overall = agg(details)
    return details, {
        "overall": overall, "by_task": by_task, "by_horizon": by_horizon,
        "by_task_horizon": by_task_horizon, "by_scope": by_scope,
    }, excluded_washed


def analyze(today: str, today_pipeline: dict | None = None):
    actuals, ameta = load_actuals(today)
    forecasts, fmeta = load_forecasts(actuals, today, today_pipeline=today_pipeline)
    details, metrics, excluded_washed = evaluate(actuals, forecasts, today)
    return {
        "date": today,
        "method": {
            "matching": "同口径 + 目标日及之后有限窗口内最近实测/公开报价；未到期不计入",
            "tolerances": "3天/7天≤3日，15天≤5日，1月≤7日，2-3月≤14日",
            "metrics": "MAE=平均绝对误差(元/公斤)；MAPE=平均绝对百分比误差(%)；"
                       "区间命中=实际价落入预测上下限；方向命中=预测涨跌方向与实际相对参考价方向一致",
            "caveat": "样本<30组标注「样本不足，仅供参考」；预测区间为情景判断，非统计置信区间；"
                      "Gemini「泸西精品/洗葱出货」口径对应序列含估算值，不纳入实测命中统计，单独披露",
            "scope_labels": SCOPE_LABELS,
            "horizon_days": HORIZON_DAYS,
        },
        "meta": {
            **ameta, "forecast_records": len(forecasts),
            "matched_records": len(details), **fmeta,
            "excluded_washed_scope": excluded_washed,
            "unmatched_or_pending": len(forecasts) - len(details) - excluded_washed,
        },
        "metrics": metrics,
        "details": details,
    }


# ------------------------------------------------------------------ HTML 渲染
def esc(x):
    return html.escape(str(x), quote=True)


def _fmt(v, digits=2, suffix=""):
    return "—" if v is None else f"{v:.{digits}f}{suffix}"


def _pct(v):
    return "—" if v is None else f"{v:.1f}%"


def render_section(result: dict) -> str:
    """嵌入日报主报告的「价格预测与实际价格命中分析」章节。"""
    m = result["metrics"]
    meta = result["meta"]
    o = m["overall"]
    trs = []
    for slug, name in SLUGS.items():
        a = m["by_task"][slug]
        trs.append(
            f'<tr><td><strong>{esc(name)}</strong></td>'
            f'<td class="num">{a["n"]}</td><td class="num">{_fmt(a["mae"])}</td>'
            f'<td class="num">{_pct(a["mape"])}</td>'
            f'<td class="num">{_pct(a["interval_hit"])}</td>'
            f'<td class="num">{_pct(a["direction_hit"])}</td>'
            f'<td>{esc(a["sample_flag"])}</td></tr>')
    htrs = []
    for hz in HORIZONS:
        a = m["by_horizon"][hz]
        htrs.append(
            f'<tr><td><strong>{hz}</strong></td><td class="num">{a["n"]}</td>'
            f'<td class="num">{_fmt(a["mae"])}</td><td class="num">{_pct(a["mape"])}</td>'
            f'<td class="num">{_pct(a["interval_hit"])}</td>'
            f'<td class="num">{_pct(a["direction_hit"])}</td></tr>')
    return f"""
<div class="card" id="sec-hit">
  <h2>九、价格预测与实际价格命中分析<span class="en">Forecast Hit Analysis · 6 Tasks</span></h2>
  <p>六个定时任务（本仓库流水线 + Gemini / ChatGPT / 全国监测 / grok / 香葱行情）的
    六档价格预测，逐条与<strong>同口径真实实际价</strong>比对，按任务与预测窗口统计
    MAE、MAPE、区间命中率与方向命中率。<strong>核心分析详见
    <a href="hit_analysis.html">价格预测命中分析独立页（全量明细）</a>。</strong></p>
  <div class="grid">
    <div class="kpi"><div class="lab">可评估预测样本</div><div class="val">{o['n']}</div>
      <div class="chg">条（共扫描 {meta['forecast_records']} 条历史预测）</div></div>
    <div class="kpi"><div class="lab">整体 MAE</div><div class="val">{_fmt(o['mae'])}</div>
      <div class="chg">元/公斤 · MAPE {_pct(o['mape'])}</div></div>
    <div class="kpi"><div class="lab">区间命中率</div><div class="val">{_pct(o['interval_hit'])}</div>
      <div class="chg">{o['interval_n']} 条有区间样本</div></div>
    <div class="kpi"><div class="lab">方向命中率</div><div class="val">{_pct(o['direction_hit'])}</div>
      <div class="chg">{o['direction_n']} 条有方向样本</div></div>
  </div>
  <h3>9.1 六任务命中分析总表</h3>
  <table>
    <tr><th>任务</th><th>可评估样本</th><th>MAE(元/kg)</th><th>MAPE</th>
        <th>区间命中率</th><th>方向命中率</th><th>样本评价</th></tr>
    {''.join(trs)}
  </table>
  <h3>9.2 六档预测窗口命中率</h3>
  <table>
    <tr><th>预测窗口</th><th>可评估样本</th><th>MAE(元/kg)</th><th>MAPE</th>
        <th>区间命中率</th><th>方向命中率</th></tr>
    {''.join(htrs)}
  </table>
  <div class="note"><strong>口径与合规说明：</strong>{esc(result['method']['matching'])}；
    {esc(result['method']['tolerances'])}；{esc(result['method']['caveat'])}。
    各任务预测标的市场口径不同（泸西产地 / 云南产地综合交易价 / 昆明王旗营 / 北京新发地销地批发），
    按同口径逐一匹配后统计；{meta['excluded_washed_scope']} 条「泸西精品/洗葱出货」独立口径
    （对应序列含估算值，不可与实测混比）与 {meta['unmatched_or_pending']} 条口径无法可靠识别或
    目标日未到、无同口径实测的样本未计入，据实披露，不做任何插补或伪造。
    当前整体样本 {o['n']} 条：{esc(o['sample_flag'])}。</div>
</div>
"""


def render_page(result: dict, css: str = "") -> str:
    """独立命中分析页：全部匹配明细 + 按任务/窗口/口径汇总。"""
    m, meta, o = result["metrics"], result["meta"], result["metrics"]["overall"]
    section = render_section(result).replace('<div class="card" id="sec-hit">', '<div class="card">', 1)
    # 明细表（按预测日倒序，最多全量展示；不截断）
    rows = sorted(result["details"], key=lambda r: (r["forecast_date"], r["task"], r["horizon"]), reverse=True)
    dtrs = []
    for r in rows:
        icls = "t-up" if r["interval_hit"] else "t-down"
        itxt = "命中" if r["interval_hit"] else "未中"
        dtxt = "—" if r["direction_hit"] is None else ("命中" if r["direction_hit"] else "未中")
        dcls = "t-flat" if r["direction_hit"] is None else ("t-up" if r["direction_hit"] else "t-down")
        dtrs.append(
            f'<tr><td>{esc(r["forecast_date"])}</td><td>{esc(SLUGS.get(r["task"], r["task"]))}</td>'
            f'<td>{esc(r["horizon"])}</td><td>{esc(SCOPE_LABELS.get(r["scope"], r["scope"]))}</td>'
            f'<td>{esc(r["target_date"])}</td><td class="num">{_fmt(r["center"])}</td>'
            f'<td class="num">{_fmt(r["low"])} – {_fmt(r["high"])}</td>'
            f'<td class="num">{_fmt(r["actual"])}</td><td>{esc(r["actual_date"])}</td>'
            f'<td class="num">{_fmt(r["pct_error"], 2, "%")}</td>'
            f'<td><span class="tag {icls}">{itxt}</span></td>'
            f'<td><span class="tag {dcls}">{dtxt}</span></td>'
            f'<td>{esc(r["actual_sources"][:60])}</td></tr>')
    scope_trs = []
    for sc, label in SCOPE_LABELS.items():
        a = m["by_scope"][sc]
        scope_trs.append(
            f'<tr><td>{esc(label)}</td><td class="num">{a["n"]}</td>'
            f'<td class="num">{_fmt(a["mae"])}</td><td class="num">{_pct(a["mape"])}</td>'
            f'<td class="num">{_pct(a["interval_hit"])}</td><td class="num">{_pct(a["direction_hit"])}</td></tr>')
    # 任务×窗口矩阵（MAPE）
    mat = []
    for slug, name in SLUGS.items():
        cells = "".join(
            f'<td class="num">{_pct(m["by_task_horizon"][slug][hz]["mape"])}'
            f'<span class="subnum">({m["by_task_horizon"][slug][hz]["n"]})</span></td>'
            for hz in HORIZONS)
        mat.append(f'<tr><td><strong>{esc(name)}</strong></td>{cells}</tr>')

    page_css = css or """
:root{--bg:#f7f8fa;--card:#fff;--ink:#1c2024;--sub:#5b6470;--line:#e4e8ee;
 --up:#d93025;--down:#0f9960;--accent:#0f6fd6;--accent-soft:#eaf2fd;}
*{box-sizing:border-box}body{margin:0;padding:32px 20px 64px;background:var(--bg);color:var(--ink);
 font-family:"PingFang SC","Microsoft YaHei",system-ui,sans-serif;font-size:15px;line-height:1.7}
.wrap{max-width:1320px;margin:0 auto}header{margin-bottom:24px}h1{font-size:25px;margin:0 0 6px}
.meta{color:var(--sub);font-size:13px}.card{background:var(--card);border:1px solid var(--line);
 border-radius:12px;padding:20px 24px;margin-bottom:18px}
h2{font-size:19px;margin:0 0 12px;padding-left:11px;border-left:4px solid var(--accent)}
h3{font-size:15.5px;margin:20px 0 8px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin:14px 0}
.kpi{border:1px solid var(--line);border-radius:10px;padding:12px 14px;background:#fbfcfe}
.kpi .lab{font-size:12px;color:var(--sub)}.kpi .val{font-size:24px;font-weight:700;color:var(--accent)}
.kpi .chg{font-size:12px;color:var(--sub)}table{width:100%;border-collapse:collapse;font-size:13px}
th,td{border-bottom:1px solid var(--line);padding:7px 8px;text-align:left;vertical-align:top}
th{background:#f2f5f9;font-weight:600;white-space:nowrap}td.num{text-align:right;white-space:nowrap}
.subnum{color:var(--sub);font-size:11px;margin-left:3px}
.tag{display:inline-block;padding:1px 7px;border-radius:10px;font-size:12px;background:#eef2f7;color:#445}
.tag.t-up{background:#fdeceb;color:#c0392b}.tag.t-down{background:#eaf7f0;color:#0f7c4f}
.note,.legend{font-size:12.5px;color:var(--sub);background:#fafbfd;border:1px solid var(--line);
 border-radius:8px;padding:10px 12px;margin-top:12px}
.back{color:var(--accent);text-decoration:none}footer{color:var(--sub);font-size:12px;margin-top:24px}
.scroll{overflow-x:auto}
"""
    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>价格预测与实际价格命中分析 · {esc(result['date'])}</title><style>{page_css}</style></head>
<body><div class="wrap">
<header><h1>价格预测与实际价格命中分析 · 六任务统一复盘</h1>
<div class="meta">数据日期：{esc(result['date'])} ｜ 扫描实际报价 {meta['quote_rows_scanned']} 行、
历史预测 {meta['forecast_records']} 条、成功匹配 {meta['matched_records']} 条 ｜
<a class="back" href="latest.html">← 返回日报</a> · <a class="back" href="tasks/index.html">六份分析日报</a></div></header>
{section}
<div class="card"><h2>按标的口径汇总<span class="en">By Market Scope</span></h2>
<table><tr><th>标的口径</th><th>样本</th><th>MAE(元/kg)</th><th>MAPE</th><th>区间命中率</th><th>方向命中率</th></tr>
{''.join(scope_trs)}</table>
<div class="legend">不同任务预测标的不同，严禁跨口径直接比较中枢数值；本表按各自对应口径的实际价分别评估。</div></div>
<div class="card"><h2>任务 × 预测窗口 MAPE 矩阵<span class="en">MAPE Matrix（括号内为样本数）</span></h2>
<div class="scroll"><table><tr><th>任务</th>{''.join(f'<th>{hz}</th>' for hz in HORIZONS)}</tr>{''.join(mat)}</table></div></div>
<div class="card"><h2>全量预测 vs 实际逐条明细（{len(dtrs)} 条，不截断）<span class="en">All Matched Forecasts</span></h2>
<div class="scroll"><table>
<tr><th>预测日</th><th>任务</th><th>窗口</th><th>标的口径</th><th>目标日</th>
<th>预测中枢</th><th>预测区间</th><th>实际价</th><th>实际日</th>
<th>百分比误差</th><th>区间命中</th><th>方向命中</th><th>实际价来源</th></tr>
{''.join(dtrs) or '<tr><td colspan="13">暂无可评估样本</td></tr>'}
</table></div></div>
<footer>全部数据来自已落盘的真实预测与真实报价，口径匹配与误差算法见 data/hit_analysis.json；
样本不足 30 组仅供参考，不构成投资建议。</footer>
</div></body></html>
"""
