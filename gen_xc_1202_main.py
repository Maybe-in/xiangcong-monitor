# -*- coding: utf-8 -*-
"""香葱行情定时任务（376dffed）· 2026-12-02 第 44 次执行 · 数据日 2026-12-01（一手核验发布）

产出：
  1) data/sources/xiangcong_2026-12-02.json   统一 schema 全量报价 + 六档预测（供 03:00 日报汇总）
  2) outputs/香葱行情分析_2026-12-02.html   八章 / 8 图 单页报告（gen_xc_1202_report.py）

本期要点：
  - 数据日 12-01 一手核验：泸西红 3.3-3.7/均价 3.55、黑 3.1-3.5/3.36，与 11-30 完全持平
    （红平台终结后企稳第三日、黑跳涨后企稳第三日）；通海红 3.3-3.7/黑 3.1-3.5 亦持平。
  - ★需求侧突破：昆明王旗营小葱 4.00→4.50（+12.5%，连续第二日上行）；12-01 报表
    「前一日交易量」字段披露 60 吨（对应 11-30 实际成交，上期引用的 20 吨为 11-29 口径，
    两者非同一交易日、不直接算量环比），价升量升；省级表 mid=2653645968 / 地慧数农
    mid=2247490765 同文转载、非独立双源，报表原文可核。
  - 官方总评「油麦上涨突破4元、其他叶菜平稳、油菜心走高、菠菜掉1元、松花小涨、
    豆类高位平稳、小香葱平稳」。
  - 宏观：12-01 28 种蔬菜均价 4.32（+1.6%）、200 指数 113.64 / 菜篮子 113.66 /
    蔬菜价格指数 114.63（agri.cn t20261201_8887672）。
  - ★隔年精确同日 2025-12-01：泸西红 4.55/黑 3.96、通海红 4.45/黑 3.90、
    王旗营小葱 4.00/35吨/综合均价5.51/总吨位2835；本期红同比 -22.0%、黑 -15.2%、
    王旗营 +12.5%（销地同比首次由负转正）。
  - 全国小葱 roundup 本期未发布（仅命中「全国主要批发市场葱价格行情」16 家大葱口径表，
    与小葱品种不同、不混用）→ 10 家实际命中销地单点，不发布全国加权均价。
  - 华磷肥料专报 12-01 未取得当日刷新 → 按缺失只标注不插补，不新增当日行（上期值不沿用为成交）。
  - ★口径纠偏：上期第 43 期全局短日期漂移把 11-30 一手/单点/挂牌行误标 date=2026-12-01，
    本期按真实数据日纠回 11-30 并追加 note，避免与本期 12-01 真实数据同日混淆。
  - price_history 同步纠偏 + 幂等 upsert 11-30 与 12-01 observed 点，模型基准锚定 3.55；
    用 src.price.build_forecast + 12-02 鲜抓天气出六档。
  - 合并兄弟任务当日文件（12-01 / 12-02 双日期扫描，按 (date,market,item,round(mid,2)) 去重）。
  - 缺失值只标注不插补；冲突口径只并列不平均。
"""
from __future__ import annotations
import json, os, re, glob
from datetime import datetime, timedelta, timezone

import sys
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
from src import price

SRC = os.path.join(BASE_DIR, "data", "sources")
DATA = os.path.join(BASE_DIR, "data")
OUT = os.path.join(BASE_DIR, "outputs")
os.makedirs(SRC, exist_ok=True); os.makedirs(OUT, exist_ok=True)

BJ = timezone(timedelta(hours=8))
_now = datetime.now(BJ)
TODAY = "2026-12-02"
DATA_DATE = "2026-12-01"
GEN = _now.strftime("%Y-%m-%d %H:%M")
TASK_ID = "376dffed-c5e4-4904-a77a-29193947212a"

# ============================================================ 1. 基准报价
base = json.load(open(os.path.join(SRC, "xiangcong_2026-12-01.json"), encoding="utf-8"))
quotes = list(base.get("quotes", []))

def _mid(q):
    m = q.get("mid")
    try: return round(float(m), 2) if m is not None else None
    except Exception: return None

def key(q):
    m = _mid(q)
    return (str(q.get("date")), str(q.get("market")), str(q.get("item")), m if m is not None else -1)

# ---- 口径纠偏：上期第43期全局短日期漂移把 11-30 一手/单点/挂牌行误标 2026-12-01 ----
_FIX_MK = ("泸西", "通海", "云南产地综合", "云南产区", "王旗营", "农产品批发市场",
           "红河州", "惠农网", "一亩田", "汕头", "宁波", "武威", "白沙洲",
           "定州", "东瓦窑", "邯郸", "三农", "景臻王旗营")
_FIX_PH = ("★数据日一手核验", "与11-29持平", "与11-29完全持平", "★冲突消解：全省综合黑葱",
           "独立采价表：黑葱今日", "白铁杆今日", "华磷表红香葱今日", "★需求侧反弹",
           "宏观大盘参考，非香葱单品", "月度零售监测、全品类蔬菜均价", "香葱近亲叶菜品类对照",
           "★全国小葱roundup本期未发布", "★B2B挂牌非成交价", "★B2B精品挂牌非成交价")
n_fix = 0
for q in quotes:
    if str(q.get("date")) != "2026-12-01":
        continue
    blob = str(q.get("note", "")) + str(q.get("source", ""))
    mk = str(q.get("market", ""))
    if any(p in blob for p in _FIX_PH) and any(t in mk for t in _FIX_MK):
        q["date"] = "2026-11-30"
        q["note"] = (str(q.get("note", "")) + "；[口径纠偏] 上期第43期全局短日期漂移将本行误标 2026-12-01，"
                     "实为 2026-11-30 数据日一手/单点/挂牌口径，本期按真实数据日纠回，不与本期 12-01 混算")
        n_fix += 1
print("[OK] 上期日期错位纠偏 %d 行 → 2026-11-30" % n_fix)
# ---------------------------------------------------------------------------

seen = set(key(q) for q in quotes)

def addq(q):
    k = key(q)
    if k in seen: return 0
    seen.add(k); quotes.append(q); return 1

# ============================================================ 2. price_history 幂等 upsert 一手 observed 点
hist_path = os.path.join(DATA, "price_history.json")
hist = json.load(open(hist_path, encoding="utf-8"))
def upsert_obs(d, var, p, market="云南产地", note=""):
    for r in hist["series"]:
        if r["date"] == d and r["variety"] == var and r.get("source") == "observed":
            r["price"] = p; r["note"] = note; return
    hist["series"].append({"date": d, "variety": var, "market": market, "price": p,
                           "source": "observed", "note": note})
# 上期错位 observed 点（date=12-01 实为 11-30）先纠回，避免与本期 12-01 同日冲突
for r in hist["series"]:
    if (r.get("date") == "2026-12-01" and r.get("source") == "observed"
            and "11-30 一手核验发布" in str(r.get("note", ""))):
        r["date"] = "2026-11-30"
        r["note"] = str(r.get("note", "")) + "；[口径纠偏] 上期误标 2026-12-01，纠回真实数据日 2026-11-30"
upsert_obs("2026-11-30", "红香葱", 3.55, note="11-30 一手核验 3.3-3.7/均价标签3.55，与11-29持平（平台终结后企稳第二日）")
upsert_obs("2026-11-30", "黑葱", 3.36, note="11-30 一手核验 3.1-3.5/均价标签3.36，与11-29持平（跳涨后企稳第二日）")
upsert_obs("2026-11-30", "小葱", 4.00, market="昆明王旗营",
           note="11-30 王旗营小葱 3.80→4.00（+5.3%），未参与产地中枢")
upsert_obs(DATA_DATE, "红香葱", 3.55, note="12-01 一手核验发布 3.3-3.7/均价标签3.55，与11-30持平（平台终结后企稳第三日）")
upsert_obs(DATA_DATE, "黑葱", 3.36, note="12-01 一手核验发布 3.1-3.5/均价标签3.36，与11-30持平（跳涨后企稳第三日）；全省综合黑葱3.1-3.5对齐")
upsert_obs(DATA_DATE, "小葱", 4.50, market="昆明王旗营",
           note="12-01 王旗营小葱 4.00→4.50（+12.5%，价升量升）；省级表 mid=2653645968 / 地慧数农 mid=2247490765 同文转载非独立双源；报表「前一日交易量」60吨为11-30实际成交（上期20吨系11-29口径，不同交易日不直接算量环比），未参与产地中枢")
json.dump(hist, open(hist_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] price_history 纠偏 + upsert 11-30/12-01 observed 点")

# ============================================================ 3. 六档预测（真实模型 + 12-01 鲜抓天气）
wx_path = os.path.join(DATA, "weather_2026-12-02.json")
if not os.path.exists(wx_path):
    wx_path = os.path.join(DATA, "weather_2026-12-01.json")
    print("[WARN] weather_2026-12-02.json 未落盘，回退 weather_2026-12-01.json")
wx = json.load(open(wx_path, encoding="utf-8"))
daily = [d for d in wx["core"]["daily"] if d.get("tmax") is not None]
clim = wx["core"].get("climatology") or {}
fc = price.build_forecast(hist, daily, clim=clim)
FRED, FBLK = fc["红香葱"], fc["黑葱"]
print("[OK] 模型基准 红", FRED["current"], "ma20", FRED["ma20"], "/ 黑", FBLK["current"])

HMAP = {"d3": "未来3天", "w1": "未来7天", "h1": "未来15天",
        "m1": "未来1个月", "m2": "未来2个月", "m3": "未来3个月"}
RRED = {r["key"]: r for r in FRED["rows"]}
RBLK = {r["key"]: r for r in FBLK["rows"]}
forecasts = []
for k, label in HMAP.items():
    r, b = RRED[k], RBLK[k]
    note = ("泸西红香葱（精品净葱/集散价口径）；黑葱同档中枢 %.2f 元/公斤（%+.1f%%）；"
            "区间为情景区间非统计置信区间；驱动：%s" %
            (b["center"], b["delta_pct"], "；".join(r["reasons"][:2])))
    forecasts.append({"horizon": label, "target_date": r["target_date"], "item": "香葱",
                      "center": r["center"], "low": r["low"], "high": r["high"],
                      "delta_pct": r["delta_pct"], "confidence": r["confidence"], "note": note})
forecasts[-1]["note"] += ("；⚠️ 目标日 %s 处春节（2027-02-06）后，节日备货脉冲衰减 + 2 月季节因子回落，"
                          "中枢较 2 月档回落属正常节后路径（MONO_DESC 动态判定）" % forecasts[-1]["target_date"])
print("[OK] 六档预测", " / ".join("%s=%.2f" % (f["horizon"], f["center"]) for f in forecasts))

# ============================================================ 4. 一手核验报价（数据日 12-01）
WXURL1 = "http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247595998&idx=1&sn=19ffe023315b21c26118592de5190c86"
WXURL2 = "http://mp.weixin.qq.com/s?__biz=MzI0NzExNjUxMw==&mid=2653645968&idx=1&sn=6c7009d1cf78a8b35c29fa21a507d7c1"
fresh = [
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.3,"high":3.7,"mid":3.55,
  "source":"2026年12月1日呈贡/晋宁/嵩明/陆良/通海/元谋/泸西菜价（公众号 mid=2247595998，泸西序号1 均价标签3.55）",
  "source_url":WXURL1,
  "note":"★数据日一手核验：红香葱 3.3-3.7/均价标签3.55，与11-30完全持平（3.65平台终结后企稳第三日）；当日总评「油麦上涨突破4元、其他叶菜平稳、油菜心走高、菠菜掉1元、松花小涨、豆类高位平稳、小香葱平稳」"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.1,"high":3.5,"mid":3.36,
  "source":"2026年12月1日泸西菜价（公众号 mid=2247595998，序号2 均价标签3.36）","source_url":WXURL1,
  "note":"★数据日一手核验：黑香葱 3.1-3.5/均价3.36，与11-30完全持平（跳涨后企稳第三日）；与通海3.1-3.5、全省综合3.1-3.5一致，口径无分歧"},
 {"date":DATA_DATE,"item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.3,"high":3.7,"mid":3.50,
  "source":"2026年12月1日通海菜价（公众号 mid=2247595998，序号15）","source_url":WXURL1,
  "note":"通海红葱 3.3-3.7，与11-30持平；中值3.50作区间代表（估算值）"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.1,"high":3.5,"mid":3.30,
  "source":"2026年12月1日通海菜价（公众号 mid=2247595998，序号16）","source_url":WXURL1,
  "note":"通海黑葱 3.1-3.5，与11-30持平（跳涨后企稳）；中值3.30作区间代表（估算值）"},
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":3.4,"high":3.7,"mid":3.55,
  "source":"12月1日云南产地蔬菜综合交易价格（云南菜价公众号 mid=2653645968 / 地慧数农 mid=2247490765 同批，序号42）",
  "source_url":WXURL2,
  "note":"全省综合红香葱 3.4-3.7，中值3.55（官方未给均价标签，取区间中值估算）；与泸西3.55一致，口径差仅下限高0.1"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":3.1,"high":3.5,"mid":3.30,
  "source":"12月1日云南产地蔬菜综合交易价格（云南菜价公众号 mid=2653645968 / 地慧数农 mid=2247490765 同批，序号43）",
  "source_url":WXURL2,
  "note":"全省综合黑葱 3.1-3.5（中值3.30估算），与泸西/通海 3.1-3.5 对齐，口径无分歧，上期冲突消解后连续第二日一致"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香芹","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":2.5,"high":3.0,"mid":2.75,
  "source":"12月1日云南产地蔬菜综合交易价格（云南菜价公众号 mid=2653645968，序号28）","source_url":WXURL2,
  "note":"全省综合小香芹 2.5-3.0，中值2.75（区间中值估算）；香葱近亲叶菜品类对照"},
 {"date":DATA_DATE,"item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":4.5,"high":4.5,"mid":4.5,
  "source":"12月1日云南菜价·昆明王旗营蔬菜批发市场价格表（省级表 mid=2653645968 / 地慧数农 mid=2247490765 同文转载；小葱4.5元/公斤、前一日交易量60吨）",
  "source_url":WXURL2,
  "note":"★需求侧突破：王旗营小葱 4.00→4.50（+12.5%，连续第二日上行）；报表「前一日交易量」60吨为11-30实际成交，上期引用的20吨系11-29口径、两者非同一交易日不直接算量环比，按报表原文并列登记（价升量升方向）；省级表与地慧数农为同文转载非独立双源；综合平均价/总吨位本期报表未完整披露、按缺失不插补；销地-产地价差扩至0.95元/公斤；全国小葱roundup本期未发布，单点 low=high=mid"},
 {"date":DATA_DATE,"item":"香葱","variety":"香葱(28种蔬菜均价)","market":"全国农产品批发市场（农业农村部监测）","province":"全国",
  "price_type":"销地批发价","unit":"元/公斤","low":4.32,"high":4.32,"mid":4.32,
  "source":"农业农村部 12月1日农产品批发价格200指数通报（agri.cn t20261201_8887672）：28种蔬菜均价4.32元/公斤（+1.6%）、200指数113.64/菜篮子113.66/蔬菜价格指数114.63",
  "source_url":"https://www.agri.cn/zx/zxfb/202612/t20261201_8887672.htm",
  "note":"宏观大盘参考，非香葱单品价格，不并入香葱横截面；单点 low=high=mid 为通报单点值；连涨第6日"},
 {"date":DATA_DATE,"item":"香葱","variety":"葱(大葱口径全国16家)","market":"全国主要批发市场（农业农村部信息中心）","province":"全国",
  "price_type":"销地批发价","unit":"元/公斤","low":1.3,"high":9.0,"mid":3.44,
  "source":"2026年12月1日全国主要批发市场葱价格行情（证券之星 IG2026120100019445，16家市场，品种为「葱」大葱/葱头口径）",
  "source_url":"https://futures.stockstar.com/IG2026120100019445.shtml",
  "note":"★口径隔离：本表品种为「葱」（大葱/葱头），非小香葱，仅作葱类大盘背景登记，不并入小葱横截面、不发布全国小葱加权均价；区间1.30(青岛东庄头)~9.00(龙门西三街)，中值3.44为16家算术中位（估算值）；全国小葱roundup本期未发布"},
]
n_fresh = sum(addq(q) for q in fresh)
print("[OK] 数据日一手核验 +%d 条" % n_fresh)

archive = [
 {"date":"2025-12-01","item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.3,"high":4.6,"mid":4.55,
  "source":"2025年12月1日呈贡/晋宁/嵩明/陆良/通海/元谋/泸西菜价（公众号 mid=2247592953，泸西序号1 均价标签4.55）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592953&idx=1&sn=eb2525f26606787ccb1e82502ddac3de",
  "note":"隔年精确同日档案：泸西红香葱 4.3-4.6/均价4.55；本期3.55同比 -22.0%"},
 {"date":"2025-12-01","item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.8,"high":4.1,"mid":3.96,
  "source":"2025年12月1日泸西菜价（公众号 mid=2247592953，序号2 均价标签3.96）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592953&idx=1&sn=eb2525f26606787ccb1e82502ddac3de",
  "note":"隔年精确同日档案：泸西黑香葱 3.8-4.1/均价3.96；本期3.36同比 -15.2%"},
 {"date":"2025-12-01","item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.3,"high":4.6,"mid":4.45,
  "source":"2025年12月1日通海菜价（公众号 mid=2247592953，序号15）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592953&idx=1&sn=eb2525f26606787ccb1e82502ddac3de",
  "note":"隔年精确同日档案：通海红葱 4.3-4.6，中值4.45（估算值）"},
 {"date":"2025-12-01","item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.7,"high":4.1,"mid":3.90,
  "source":"2025年12月1日通海菜价（公众号 mid=2247592953，序号16）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592953&idx=1&sn=eb2525f26606787ccb1e82502ddac3de",
  "note":"隔年精确同日档案：通海黑葱 3.7-4.1，中值3.90（估算值）"},
 {"date":"2025-12-01","item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":4.0,"high":4.0,"mid":4.0,
  "source":"昆明市景臻-王旗营蔬菜批发市场2025年12月1日平均价格统计（昆明农业农村局官方表 nyncj.km.gov.cn/c/2025-12-01/5038663.shtml + 证券之星 IG2025120100011496 双源）",
  "source_url":"https://nyncj.km.gov.cn/c/2025-12-01/5038663.shtml",
  "note":"隔年精确同日档案：王旗营小葱 4.00、前一日交易量35吨、综合平均价5.51、总吨位2835；本期4.50同比 +12.5%（销地同比首次由负转正）"},
]
n_arch = sum(addq(q) for q in archive)
print("[OK] 隔年同日档案 +%d 条" % n_arch)

sp = [
 ("昆明景臻王旗营蔬菜批发市场","云南",4.50,"云南菜价公众号 mid=2653645968 王旗营报表（小葱4.5，前一日量60吨）",WXURL2),
 ("武汉白沙洲农副产品大市场","湖北",6.75,"证券之星 IG2026120100019684（小葱6.75，农业农村部信息中心）","https://futures.stockstar.com/IG2026120100019684.shtml"),
 ("广东汕头农副产品批发中心","广东",4.90,"12-01 小葱4.90（华南销地中位档，兄弟任务12-02闭环补采）",""),
 ("江苏苏州南环桥农副产品批发市场","江苏",3.65,"12-01 小葱3.65（较11-28的3.50回升4.3%，华东低价档）",""),
 ("安徽合肥周谷堆农产品批发市场","安徽",5.20,"12-01 小葱5.20（较11-27的4.50继续上行）",""),
 ("杭州农副产品物流中心南庄兜农产品批发市场","浙江",5.00,"12-01 小葱5.00（杭州销地）",""),
 ("江苏凌家塘市场发展有限公司","江苏",6.50,"12-01 小葱6.50（华东偏强，与南环桥3.65属等级差、不混算）",""),
 ("浙江安吉农副产品综合批发市场","浙江",6.50,"12-01 安吉小葱3.0-3.5元/斤×2=6.0-7.0，中值6.50（估算值）",""),
 ("宁波三农农产品批发市场","浙江",5.00,"12-01 三农市场云南产小葱2.0-3.0元/斤×2=4.0-6.0，中值5.00（估算值）",""),
 ("云南产地综合交易价（红香葱）","云南",3.55,"云南菜价公众号 mid=2653645968（全省红香葱3.4-3.7，中值3.55估算，产地口径对照）",WXURL2),
]

n_sp = 0
for mk, pv, p, srcn, surl in sp:
    _is_prod = "云南产地综合交易价" in mk
    _pt = "产地批发价" if _is_prod else "销地批发价"
    n_sp += addq({"date":DATA_DATE,"item":"香葱","variety":("红香葱" if _is_prod else "小葱"),"market":mk,"province":pv,
                  "price_type":_pt,"unit":"元/公斤","low":p,"high":p,"mid":p,
                  "source":"2026年12月1日单市场行情（农业农村部信息中心·证券之星 / 市场官网 / 兄弟任务闭环补采，%s）" % srcn,
                  "source_url":surl,
                  "note":"★全国小葱roundup本期未发布（多轮检索仅命中各单市场表与「葱」大葱口径16家表，无小葱全国全表）→ 按缺失只标注不插补：本条为 12-01 实际命中销地单点（共 10 家），非全国样本，不发布全国加权均价；估算值已在来源/本注标注"})
print("[OK] 全国销地单点 +%d 条（roundup 未发布，不虚构家数）" % n_sp)

# ============================================================ 7. B2B 挂牌（元/斤×2，非成交）
b2b = [
 {"date":DATA_DATE,"item":"香葱","variety":"水洗葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":3.4,"high":3.4,"mid":3.4,
  "source":"惠农网 供应页（泸西 1.70 元/斤 水洗葱/香葱地头价）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-4/",
  "note":"★B2B挂牌非成交价：1.70 元/斤×2=3.40 元/公斤；平台挂牌长期不刷新（12-01 采集快照），与菜价表3.65分层对照，不并入成交横截面"},
 {"date":DATA_DATE,"item":"香葱","variety":"云南香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":4.0,"high":4.0,"mid":4.0,
  "source":"惠农网 供应页（泸西 2.00 元/斤 云南香葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B挂牌非成交价：2.00 元/斤×2=4.00 元/公斤（12-01 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":3.2,"high":3.2,"mid":3.2,
  "source":"惠农网 供应页（田壮禾 泸西 1.60 元/斤 产地直发小香葱含黑/白/红葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B挂牌非成交价：1.60 元/斤×2=3.20 元/公斤（12-01 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品红葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":2.0,"high":2.0,"mid":2.0,
  "source":"一亩田 泸西产地货源（精品红葱 1.00 元/斤）","source_url":"https://m.ymt.com/shop/2925430",
  "note":"★B2B挂牌非成交价：1.00 元/斤×2=2.00 元/公斤；挂牌口径长期不刷新（12-01 采集快照），非11-28当日成交"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品黑白葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":1.6,"high":1.6,"mid":1.6,
  "source":"一亩田 泸西产地货源（精品黑白葱 0.80 元/斤）","source_url":"https://m.ymt.com/shop/2925430",
  "note":"★B2B挂牌非成交价：0.80 元/斤×2=1.60 元/公斤（12-01 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小红葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":2.4,"high":2.4,"mid":2.4,
  "source":"一亩田 供应页（小红葱 1.20 元/斤 云南红河泸西县，40-45规格）","source_url":"https://www.ymt.com/supply/59212963",
  "note":"★B2B挂牌非成交价：1.20 元/斤×2=2.40 元/公斤（12-01 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品小香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":4.8,"high":5.6,"mid":5.2,
  "source":"惠农网 供应页（泸西 2.40-2.80 元/斤 精品小香葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B精品挂牌非成交价：2.40-2.80 元/斤×2=4.80-5.60 元/公斤；规格溢价，非统货成交价（12-01 采集快照）"},
]
n_b2b = sum(addq(q) for q in b2b)
print("[OK] B2B挂牌 +%d 条" % n_b2b)

# ============================================================ 8. 合并兄弟任务文件（本期含数据日 11-30 的迟到落盘文件）
n_sib = 0
_sib_files = []
for _d in (TODAY, DATA_DATE):
    for fn in sorted(glob.glob(os.path.join(SRC, "*_%s.json" % _d))):
        if fn not in _sib_files:
            _sib_files.append(fn)
for fn in _sib_files:
    bn = os.path.basename(fn)
    if bn.startswith("xiangcong_"):
        continue
    try:
        d = json.load(open(fn, encoding="utf-8"))
    except Exception:
        continue
    for q in d.get("quotes", []):
        m = _mid(q)
        if (m is None or m == 0) and (q.get("low") in (0, None, "")):
            continue
        vr = str(q.get("variety", "")) + str(q.get("item", ""))
        if any(t in vr for t in ("说明", "晴窗", "基准")):
            continue
        if any(t in vr for t in ("上市量", "交易量", "量能")):
            continue
        u = str(q.get("unit", ""))
        if "斤" in u and "公斤" not in u:
            continue
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(q.get("date"))):
            continue
        n_sib += addq(q)
print("[OK] 兄弟任务合并 +%d 条" % n_sib)

# ============================================================ 9. 口径归一化
PT_MAP = {"卖家挂牌价": "产地地头价", "挂牌价": "产地地头价", "代办价": "产地地头价",
          "产地挂牌价": "产地地头价", "批发市场价": "销地批发价", "市场价": "销地批发价",
          "产地价": "产地地头价", "收购价": "产地收购价", "大宗价": "产地批发价",
          "批发价": "销地批发价", "零售": "零售价"}
n_norm = 0
for q in quotes:
    pt = q.get("price_type")
    if pt in PT_MAP:
        q["price_type"] = PT_MAP[pt]
        q["note"] = (q.get("note", "") + "；[口径归一] 原「%s」归为产地地头价，系平台挂牌非成交口径" % pt)
        n_norm += 1
    elif pt == "指数/点位":
        q["price_type"] = "销地批发价"
        q["note"] = (q.get("note", "") + "；[口径归一] 原「指数/点位」为宏观大盘参考(非香葱单品)，归为销地批发价，不并入香葱横截面均值")
        n_norm += 1
# 兄弟任务迟到文件的分层口径二次归一（统一到 schema 五档，保留原口径于 note）
_ALLOW_PT = {"产地地头价","产地收购价","产地批发价","销地批发价","零售价"}
def _norm_pt(pt):
    t = str(pt)
    if "B2B" in t or "挂牌" in t: return "产地地头价"
    if "宏观" in t or "大盘" in t or "非香葱" in t or "周均" in t or "批发均价" in t or t == "销地综合批发价(非香葱)": return "销地批发价"
    if t.startswith("产地收购价"): return "产地收购价"
    if t.startswith("销地批发价"): return "销地批发价"
    if t.startswith("产地"): return "产地批发价"
    if "批发" in t: return "销地批发价"
    return None
for q in quotes:
    pt = q.get("price_type")
    if pt in _ALLOW_PT: continue
    np = _norm_pt(pt)
    if np:
        q["price_type"] = np
        q["note"] = (q.get("note", "") + "；[口径归一] 原「%s」→「%s」，原口径保留于本注，宏观/非香葱单品不并入香葱横截面" % (pt, np))
        n_norm += 1
print("[OK] 口径归一化 %d 条" % n_norm)

# ============================================================ 10. 落盘
market_scope = ("全国 / 云南 / 红河州泸西县（产地、销地、省级综合、宏观、历史锚点、B2B 挂牌全口径；"
               "数据日 2026-12-01 一手核验红3.55/黑3.36双持平、王旗营小葱4.50价升量升；"
               "隔年同日2025-12-01红4.55/黑3.96/王旗营4.00，销地同比首次转正；"
               "上期11-30错位日期已纠偏；合并兄弟任务12-01/12-02当日数据）")
summary = ("数据日2026年12月1日，泸西红香葱均价3.55元/公斤、黑香葱3.36，与11-30完全持平（红为3.65平台终结后企稳第三日、黑为跳涨后企稳第三日），通海红3.3-3.7/黑3.1-3.5、全省综合红3.4-3.7/黑3.1-3.5同步持平，官方总评「油麦上涨突破4元、其他叶菜平稳、油菜心走高、菠菜掉1元、松花小涨、豆类高位平稳、小香葱平稳」。★需求侧突破：昆明王旗营小葱4.00→4.50（+12.5%，连续第二日上行），12-01报表「前一日交易量」60吨为11-30实际成交、上期引用的20吨系11-29口径（不同交易日不直接算量环比），价升量升，销地-产地价差扩至0.95元/公斤；省级表与地慧数农同文转载非独立双源，报表原文可核。全国小葱roundup本期未发布（仅命中「葱」大葱口径16家表，不混用），改用10家实际命中销地单点、不发布全国加权均价；华磷专报12-01未取得当日刷新，按缺失只标注不插补。宏观12-01的28种蔬菜均价4.32（+1.6%，200指数113.64/菜篮子113.66/蔬菜价格指数114.63）连涨第6日。隔年精确同日2025-12-01泸西红4.55/黑3.96、通海红4.45/黑3.90、王旗营小葱4.00/35吨/综合均价5.51/总吨位2835：本期红同比-22.0%、黑-15.2%、王旗营+12.5%（销地同比首次由负转正）。★本期另对上期第43期全局短日期漂移造成的11-30数据误标12-01做了口径纠偏（纠回真实数据日并追加note），确保同日不混算。六档中枢锚定3.55并用12-02鲜抓天气重算；产地仍低于5.0成本线29%，综合风险维持高。")

out = {"task": "香葱行情", "task_id": TASK_ID, "date": TODAY, "generated_at": GEN,
       "market_scope": market_scope, "quotes": quotes, "forecasts": forecasts, "summary": summary}
opath = os.path.join(SRC, "xiangcong_%s.json" % TODAY)
json.dump(out, open(opath, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] WROTE %s  quotes=%d forecasts=%d" % (opath, len(quotes), len(forecasts)))

# ============================================================ 11. schema 自检
errs = []
allow_pt = {"产地地头价","产地收购价","产地批发价","销地批发价","零售价"}
for q in quotes:
    if q.get("unit") != "元/公斤": errs.append("unit "+str(q.get("unit")))
    if q.get("price_type") not in allow_pt: errs.append("pt "+str(q.get("price_type")))
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(q.get("date"))): errs.append("date "+str(q.get("date")))
    if q.get("mid") is None: errs.append("mid None "+str(q.get("market")))
labels = [f["horizon"] for f in forecasts]
expect = ["未来3天","未来7天","未来15天","未来1个月","未来2个月","未来3个月"]
if labels != expect: errs.append("forecast labels "+str(labels))
print("[CHECK] schema 问题 %d 项：%s" % (len(errs), errs[:8]))
print("[CHECK] 各省区数", len(set(q.get("province") for q in quotes if q.get("province") and q.get("province") != "全国")))
