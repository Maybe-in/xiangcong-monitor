# -*- coding: utf-8 -*-
"""香葱行情定时任务（376dffed）· 2026-11-30 第 42 次执行 · 数据日 2026-11-29（一手核验发布）

产出：
  1) data/sources/xiangcong_2026-11-30.json   统一 schema 全量报价 + 六档预测（供 03:00 日报汇总）
  2) outputs/香葱行情分析_2026-11-30.html   八章 / 8 图 单页报告（gen_xc_1130_report.py）

本期要点：
  - 数据日 11-29 一手核验：泸西红 3.3-3.7/均价 3.55（-2.7%，结束 3.65 连续十五日平台）、
    黑 3.1-3.5/3.36（+21.7%，跳涨）；通海红 3.3-3.7/黑 3.1-3.5 同步上行。
    ★口径冲突：全省综合表黑葱仍 2.5-2.9（中值 2.70），与泸西/通海/华磷 3.1-3.5 背离，
    按 data-analysis 冲突口径只并列不平均，不虚构统一值。
  - 官方总评「大利黄白奶白小幅下滑、小菜类平稳、鸡窝菜红珊瑚持续上涨、夹豆甜豆走高、小香葱小涨」。
  - 需求侧转弱：昆明王旗营小葱 4.00→3.80（-5.0%，结束连续四日上行），
    前一日量 20→25 吨（+25%）价减量升；省级表 mid=2247490755 / 景臻 mid=2247514104 同文转载，
    证券之星 IG2026112900002246（农业农村部信息中心）独立互证。
  - 华磷：黑葱 3.1-3.3（昨 3.3）、白铁杆 3.1-3.3（昨 3.3）、红香葱 3.4-3.7（昨 3.7）；
    黑葱包地价 OCR「360 0-4000」有歧义（前值 4000），元/亩不入 quotes。
  - 全国小葱 roundup 本期未发布 → 不沿用上期家数/均值，改用 9 家实际命中销地单点，不发布全国加权均价。
  - 宏观：11-27 最近可得 28 种蔬菜均价 4.24（+0.7%）；周报口径本周 28 种周均 4.20。
  - price_history 幂等 upsert 11-29 一手 observed 点，模型基准锚定 3.55；
    用 src.price.build_forecast + 11-30 鲜抓天气出六档。
  - 合并兄弟任务当日文件（若已落盘，按 (date,market,item,round(mid,2)) 去重）。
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
TODAY = "2026-11-30"
DATA_DATE = "2026-11-29"
GEN = _now.strftime("%Y-%m-%d %H:%M")
TASK_ID = "376dffed-c5e4-4904-a77a-29193947212a"

# ============================================================ 1. 基准报价
base = json.load(open(os.path.join(SRC, "xiangcong_2026-11-29.json"), encoding="utf-8"))
quotes = list(base.get("quotes", []))

def _mid(q):
    m = q.get("mid")
    try: return round(float(m), 2) if m is not None else None
    except Exception: return None

def key(q):
    m = _mid(q)
    return (str(q.get("date")), str(q.get("market")), str(q.get("item")), m if m is not None else -1)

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
upsert_obs("2026-11-28", "红香葱", 3.65, note="11-29 复核：11-28 红香葱 3.65 持平确认（3.65 平台第十五日，末日）")
upsert_obs("2026-11-28", "黑葱", 2.76, note="11-28 黑香葱 2.76 持平（末日）")
upsert_obs("2026-11-28", "小葱", 4.00, market="昆明王旗营",
           note="11-28 王旗营小葱 3.80→4.00（+5.3%，连续第四日上行；省级表 mid=2247490751 / 云南菜价 mid=2653645947 同文转载，证券之星 IG2026112800007833 独立互证）；前一日量 50→20 吨 -60%，未参与产地中枢")
upsert_obs(DATA_DATE, "红香葱", 3.55, note="11-29 一手核验发布 3.3-3.7/均价标签3.55，较11-28的3.65下跌 -2.7%，结束 3.65 连续十五日平台（首次下行）")
upsert_obs(DATA_DATE, "黑葱", 3.36, note="11-29 一手核验发布 3.1-3.5/均价标签3.36，较11-28的2.76跳涨 +21.7%（泸西/通海/华磷三源 3.1-3.5 一致，但全省综合表仍 2.5-2.9，口径冲突并列不平均）")
upsert_obs(DATA_DATE, "小葱", 3.80, market="昆明王旗营",
           note="11-29 王旗营小葱 4.00→3.80（-5.0%，结束连续四日上行；省级表 mid=2247490755 / 景臻 mid=2247514104 同文转载非独立双源，证券之星 IG2026112900002246 农业农村部信息中心独立互证）；前一日量 20→25 吨 +25%，价减量升，未参与产地中枢")
json.dump(hist, open(hist_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] price_history upsert 11-28/11-29 observed 点")

# ============================================================ 3. 六档预测（真实模型 + 11-30 鲜抓天气）
wx_path = os.path.join(DATA, "weather_2026-11-30.json")
if not os.path.exists(wx_path):
    wx_path = os.path.join(DATA, "weather_2026-11-29.json")
    print("[WARN] weather_2026-11-30.json 未落盘，回退 weather_2026-11-29.json")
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

# ============================================================ 4. 一手核验报价（数据日 11-29）
fresh = [
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.3,"high":3.7,"mid":3.55,
  "source":"2026年11月29日呈贡/晋宁/嵩明/陆良/通海/元谋/泸西菜价（公众号 mid=2247595989，泸西序号1 均价标签3.55）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247595989&idx=1&sn=3e581c7c260a09f2dd140752c8d19e31",
  "note":"★数据日一手核验：红香葱 3.3-3.7/均价标签3.55，较11-28的3.65下跌2.7%，结束 3.65 平台连续第十五日（首次下行）；当日总评「大利黄白奶白小幅下滑、小菜类平稳、鸡窝菜红珊瑚持续上涨、花菜平稳、夹豆甜豆走高、小香葱小涨」"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.1,"high":3.5,"mid":3.36,
  "source":"2026年11月29日泸西菜价（公众号 mid=2247595989，序号2 均价标签3.36）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247595989&idx=1&sn=3e581c7c260a09f2dd140752c8d19e31",
  "note":"★数据日一手核验：黑香葱 3.1-3.5/均价3.36，较11-28的2.76跳涨21.7%；与通海3.1-3.5、华磷3.1-3.3口径一致，但全省综合表仍2.5-2.9（见下行），冲突口径并列不平均"},
 {"date":DATA_DATE,"item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.3,"high":3.7,"mid":3.50,
  "source":"2026年11月29日通海菜价（公众号 mid=2247595989，序号15）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247595989&idx=1&sn=3e581c7c260a09f2dd140752c8d19e31",
  "note":"通海红葱 3.3-3.7（昨3.1-3.5），区间整体上移0.2；中值3.50作区间代表"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.1,"high":3.5,"mid":3.30,
  "source":"2026年11月29日通海菜价（公众号 mid=2247595989，序号16）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247595989&idx=1&sn=3e581c7c260a09f2dd140752c8d19e31",
  "note":"通海黑葱 3.1-3.5（昨2.5-2.9），跳涨0.6；中值3.30作区间代表"},
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":3.4,"high":3.7,"mid":3.55,
  "source":"11月29日云南产地蔬菜综合交易价格（地慧数农 mid=2247490755，序号42）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=Mzg3Mzg1MTgwNw==&mid=2247490755&idx=1&sn=101d0c4f5f75fd0e129b3e55d6b425ee",
  "note":"全省综合红香葱 3.4-3.7，中值3.55（官方未给均价标签，取区间中值估算）；与泸西3.55一致"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":2.5,"high":2.9,"mid":2.70,
  "source":"11月29日云南产地蔬菜综合交易价格（地慧数农 mid=2247490755，序号43）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=Mzg3Mzg1MTgwNw==&mid=2247490755&idx=1&sn=101d0c4f5f75fd0e129b3e55d6b425ee",
  "note":"★冲突口径并列：全省综合黑葱 2.5-2.9（中值2.70估算）与同日泸西/通海/华磷 3.1-3.5 明显背离；按缺失只标注不插补、冲突只并列不平均，不虚构统一值，不并入泸西黑葱同比"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香芹","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":2.5,"high":3.0,"mid":2.75,
  "source":"11月29日云南产地蔬菜综合交易价格（地慧数农 mid=2247490755，序号28）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=Mzg3Mzg1MTgwNw==&mid=2247490755&idx=1&sn=101d0c4f5f75fd0e129b3e55d6b425ee",
  "note":"全省综合小香芹 2.5-3.0，中值2.75（区间中值估算）；香葱近亲叶菜品类对照"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南产区（华磷肥料行情专报）","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.1,"high":3.3,"mid":3.20,
  "source":"华磷肥料·菜价行情专报 2026-11-29（昨日3.3，序号47）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247486545&idx=1&sn=b79bb92d6e2c05f408a91c5f6d70ad37",
  "note":"独立采价表：黑葱今日3.1-3.3（昨日3.3，区间持平、精品口径），与泸西3.1-3.5/通海3.1-3.5方向一致；黑葱包地价 OCR「360 0-4000」有歧义（前一日栏4000），元/亩非本schema口径不入quotes，仅作领先信号登记——与产地现货跳涨方向趋同"},
 {"date":DATA_DATE,"item":"香葱","variety":"白铁杆","market":"云南产区（华磷肥料行情专报）","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.1,"high":3.3,"mid":3.20,
  "source":"华磷肥料·菜价行情专报 2026-11-29（昨日3.3，序号49）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247486545&idx=1&sn=b79bb92d6e2c05f408a91c5f6d70ad37",
  "note":"白铁杆今日3.1-3.3（昨日3.3，持平），横盘延续；白铁杆包地价约2000-2400元/亩（OCR「200 0-2400」有歧义，前值2400），不入quotes"},
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南产区（华磷肥料行情专报）","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.4,"high":3.7,"mid":3.55,
  "source":"华磷肥料·菜价行情专报 2026-11-29（昨日3.7，序号51）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247486545&idx=1&sn=b79bb92d6e2c05f408a91c5f6d70ad37",
  "note":"华磷表红香葱今日3.4-3.7（昨日3.7），区间上沿3.7与泸西一致；独立采价源对照"},
 {"date":DATA_DATE,"item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":3.8,"high":3.8,"mid":3.8,
  "source":"11月29日云南菜价·昆明王旗营蔬菜批发市场价格表（省级表 mid=2247490755 / 景臻 mid=2247514104 同文转载；证券之星 IG2026112900002246 农业农村部信息中心，小葱3.80元/公斤、前一日量25吨）",
  "source_url":"https://futures.stockstar.com/IG2026112900002246.shtml",
  "note":"★需求侧转弱：王旗营小葱 4.00→3.80（-5.0%，结束连续第四日上行）；前一日交易量 20→25 吨（+25%）价减量升；省级表与景臻为同文转载、非独立双源，但农业农村部信息中心单市场表独立互证 3.80；综合平均价4.89、总吨位3433；全国小葱roundup本期未发布，单点报价 low=high=mid；销地-产地价差收窄至0.25元/公斤"},
]
n_fresh = sum(addq(q) for q in fresh)
print("[OK] 数据日一手核验 +%d 条" % n_fresh)

archive = [
 {"date":"2025-11-29","item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.3,"high":4.6,"mid":4.55,
  "source":"2025年11月29日呈贡/通海/泸西菜价（公众号 mid=2247592921，泸西序号1 均价标签4.55）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592921&idx=1&sn=7282419425cfbfadee7651dbb3f2c2d7",
  "note":"隔年精确同日档案：泸西红香葱 4.3-4.6/均价4.55（当日总评「红香葱下滑」）；本期3.55同比 -22.0%"},
 {"date":"2025-11-29","item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.8,"high":4.1,"mid":3.96,
  "source":"2025年11月29日泸西菜价（公众号 mid=2247592921，序号2 均价标签3.96）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592921&idx=1&sn=7282419425cfbfadee7651dbb3f2c2d7",
  "note":"隔年精确同日档案：泸西黑香葱 3.8-4.1/均价3.96；本期3.36同比 -15.2%"},
 {"date":"2025-11-29","item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.3,"high":4.6,"mid":4.45,
  "source":"2025年11月29日通海菜价（公众号 mid=2247592921，序号15）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592921&idx=1&sn=7282419425cfbfadee7651dbb3f2c2d7",
  "note":"隔年精确同日档案：通海红葱 4.3-4.6，中值4.45"},
 {"date":"2025-11-29","item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.7,"high":4.1,"mid":3.90,
  "source":"2025年11月29日通海菜价（公众号 mid=2247592921，序号16）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592921&idx=1&sn=7282419425cfbfadee7651dbb3f2c2d7",
  "note":"隔年精确同日档案：通海黑葱 3.7-4.1，中值3.90"},
 {"date":"2025-11-29","item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":4.6,"high":4.6,"mid":4.6,
  "source":"昆明市景臻-王旗营蔬菜批发市场2025年11月29日平均价格统计（昆明农业农村局官方表 nyncj.km.gov.cn/c/2025-12-01/5038464 + 证券之星 IG2025112900007240 双源）","source_url":"https://nyncj.km.gov.cn/c/2025-12-01/5038464.shtml",
  "note":"隔年精确同日档案：王旗营小葱 4.60、前一日交易量40吨、综合平均价5.54、总吨位3264；本期3.80同比 -17.4%"},
]
n_arch = sum(addq(q) for q in archive)
print("[OK] 隔年同日档案 +%d 条" % n_arch)

sp = [
 ("昆明景臻王旗营蔬菜批发市场","云南",3.80,"证券之星 IG2026112900002246（小葱3.80，农业农村部信息中心）","https://futures.stockstar.com/IG2026112900002246.shtml"),
 ("北京新发地农副产品批发市场","北京",4.00,"证券之星 IG2026112900002186（小葱4.00，农业农村部信息中心）","https://futures.stockstar.com/IG2026112900002186.shtml"),
 ("辽宁鞍山宁远农产品批发市场","辽宁",2.50,"证券之星 IG2026112900002298（小葱2.50，农业农村部信息中心）","https://futures.stockstar.com/IG2026112900002298.shtml"),
 ("内蒙古呼和浩特东瓦窑农副产品批发市场","内蒙古",7.60,"证券之星 IG2026112900002184（小葱7.60，农业农村部信息中心）","https://futures.stockstar.com/IG2026112900002184.shtml"),
 ("甘肃武威昊天农产品交易市场","甘肃",5.70,"证券之星 IG2026112900002249（小葱5.70，农业农村部信息中心）","https://futures.stockstar.com/IG2026112900002249.shtml"),
 ("海口市菜篮子江楠农产品批发市场","海南",6.68,"证券之星 IG2026112900002273（小葱6.68，农业农村部信息中心）","https://futures.stockstar.com/IG2026112900002273.shtml"),
 ("重庆吉之汇农产品批发市场","重庆",7.60,"重庆吉之汇今日蔬菜报价 2026-11-29（公众号 mid=2649471839，小葱7.60元/公斤）","http://mp.weixin.qq.com/s?__biz=MzAxNjI3MjY4OQ==&mid=2649471839&idx=1&sn=37e8175ed2c016bedb5fd20ed50002e7"),
 ("浙江安吉农副产品综合批发市场","浙江",7.50,"安吉农批市场 2026-11-29（公众号 mid=2247512016，小葱3.5-4.0元/斤×2=7.0-8.0，取中值7.50）","http://mp.weixin.qq.com/s?__biz=MzA3ODU5MDAzNQ==&mid=2247512016&idx=1&sn=f21753fae493e3ed7106654bc1ed091a"),
 ("河北邯郸南大堡蔬菜批发市场","河北",4.80,"邯郸南大堡 2026-11-29（公众号 mid=2247503375，香葱2.3-2.5元/斤×2=4.6-5.0，取中值4.80，云南产）","http://mp.weixin.qq.com/s?__biz=MzI2MzI3MjAwMw==&mid=2247503375&idx=1&sn=782a5170377fb7b29652a27543ce1201"),
]

n_sp = 0
for mk, pv, p, srcn, surl in sp:
    n_sp += addq({"date":DATA_DATE,"item":"香葱","variety":"小葱","market":mk,"province":pv,
                  "price_type":"销地批发价","unit":"元/公斤","low":p,"high":p,"mid":p,
                  "source":"2026年11月28日单市场行情（农业农村部信息中心·证券之星 / 市场官网，%s）" % srcn,
                  "source_url":surl,
                  "note":"★全国小葱roundup本期未发布（多轮检索仅命中各单市场表，无全国全表）→ 按缺失只标注不插补：本条为 11-28 实际命中销地单点（共 9 家），非全国样本，不发布全国加权均价"})
print("[OK] 全国销地单点 +%d 条（roundup 未发布，不虚构家数）" % n_sp)

# ============================================================ 7. B2B 挂牌（元/斤×2，非成交）
b2b = [
 {"date":DATA_DATE,"item":"香葱","variety":"水洗葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":3.4,"high":3.4,"mid":3.4,
  "source":"惠农网 供应页（泸西 1.70 元/斤 水洗葱/香葱地头价）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-4/",
  "note":"★B2B挂牌非成交价：1.70 元/斤×2=3.40 元/公斤；平台挂牌长期不刷新（11-29 采集快照），与菜价表3.65分层对照，不并入成交横截面"},
 {"date":DATA_DATE,"item":"香葱","variety":"云南香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":4.0,"high":4.0,"mid":4.0,
  "source":"惠农网 供应页（泸西 2.00 元/斤 云南香葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B挂牌非成交价：2.00 元/斤×2=4.00 元/公斤（11-29 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":3.2,"high":3.2,"mid":3.2,
  "source":"惠农网 供应页（田壮禾 泸西 1.60 元/斤 产地直发小香葱含黑/白/红葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B挂牌非成交价：1.60 元/斤×2=3.20 元/公斤（11-29 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品红葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":2.0,"high":2.0,"mid":2.0,
  "source":"一亩田 泸西产地货源（精品红葱 1.00 元/斤）","source_url":"https://m.ymt.com/shop/2925430",
  "note":"★B2B挂牌非成交价：1.00 元/斤×2=2.00 元/公斤；挂牌口径长期不刷新（11-29 采集快照），非11-28当日成交"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品黑白葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":1.6,"high":1.6,"mid":1.6,
  "source":"一亩田 泸西产地货源（精品黑白葱 0.80 元/斤）","source_url":"https://m.ymt.com/shop/2925430",
  "note":"★B2B挂牌非成交价：0.80 元/斤×2=1.60 元/公斤（11-29 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小红葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":2.4,"high":2.4,"mid":2.4,
  "source":"一亩田 供应页（小红葱 1.20 元/斤 云南红河泸西县，40-45规格）","source_url":"https://www.ymt.com/supply/59212963",
  "note":"★B2B挂牌非成交价：1.20 元/斤×2=2.40 元/公斤（11-29 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品小香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":4.8,"high":5.6,"mid":5.2,
  "source":"惠农网 供应页（泸西 2.40-2.80 元/斤 精品小香葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B精品挂牌非成交价：2.40-2.80 元/斤×2=4.80-5.60 元/公斤；规格溢价，非统货成交价（11-29 采集快照）"},
]
n_b2b = sum(addq(q) for q in b2b)
print("[OK] B2B挂牌 +%d 条" % n_b2b)

# ============================================================ 8. 合并兄弟任务文件（本期含数据日 11-29 的迟到落盘文件）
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
               "数据日 2026-11-29 一手核验红3.55（-2.7%，15日平台终结）/黑3.36（+21.7%，跳涨）、王旗营小葱3.80价减量升；"
               "全省综合黑葱2.5-2.9与泸西3.1-3.5冲突并列不平均；合并兄弟任务当日数据）")
summary = ("数据日2026年11月29日，泸西红香葱均价3.65→3.55元/公斤（-2.7%，结束连续十五日3.65平台首次下行），黑香葱2.76→3.36（+21.7%跳涨），通海红3.3-3.7/黑3.1-3.5同步上移，华磷黑葱3.1-3.3/红香葱3.4-3.7；★全省综合表黑葱仍2.5-2.9与泸西/通海3.1-3.5明显冲突，按只并列不平均处理，不虚构统一值，官方总评「大利黄白奶白小幅下滑、小菜类平稳、鸡窝菜红珊瑚持续上涨、夹豆甜豆走高、小香葱小涨」。需求侧转弱：昆明王旗营小葱4.00→3.80（-5.0%，结束四连升），前一日量20→25吨（+25%）价减量升，省级表与景臻同文转载、农业农村部信息中心单市场表独立互证，销地-产地价差收窄至0.25。全国小葱roundup未发布，改用9家实际命中销地单点、不发布全国加权均价；宏观最近可得11-27的28种蔬菜均价4.24（周报口径本周4.20）。六档中枢锚定3.55并用11-30鲜抓天气重算；同比2025-11-29泸西红4.55下跌22.0%、黑3.96下跌15.2%、王旗营4.60→3.80下跌17.4%，红仍处近五年同期低位。")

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
