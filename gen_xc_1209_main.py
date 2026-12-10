# -*- coding: utf-8 -*-
"""香葱行情定时任务（376dffed）· 2026-12-09 第 51 次执行 · 数据日 2026-12-08（一手核验发布）

产出：
  1) data/sources/xiangcong_2026-12-09.json   统一 schema 全量报价 + 六档预测（供 03:00 日报汇总）
  2) outputs/香葱行情分析_2026-12-09.html   八章 / 8 图 单页报告

本期要点：
  - 数据日 12-08 一手核验：泸西 红 3.9-4.3/均价 4.15，较 12-07 的 3.55 大幅跳涨 +16.9%（首次上破 4 元、结束九日平台）；
    黑 4.7-5.1/均价 4.96，较 12-07 的 4.56 跳涨 +8.8%（第六次跳涨）。通海红 3.9-4.3、黑 4.7-5.1 同步上移；
    全省综合红 3.4-3.7 / 黑 4.3-4.7 未跟上、与泸西/通海背离，按冲突只并列不平均、不并入同比。
    官方总评「大利油麦上涨价位高、上青微掉、奶白回升、小菜类平稳、花菜平淡平稳、豆类平稳、小香葱上涨、小瓜回升」。
  - 华磷专报 12-08：黑葱 4.7-5.0（表内升跌 0.4t 与中值 4.85 存在 OCR 歧义→并列不修正）、白铁杆 3.1-3.3、
    红香葱精品 4.5-4.8；黑葱包地价 7000-7400 元/亩（昨 6800）继续上修。
  - ★需求侧骤降：昆明王旗营小葱 3.20→2.50（-21.9%），报表「前一日交易量」30 吨对应 12-07 实际成交
    （上期 35 吨系 12-06 口径，不跨报表日直接算量环比）；综合均价/总吨位本期未完整披露→按缺失不插补；
    销地-产地价差由 -0.35 扩大至 -1.65（近月最大倒挂）。
  - 宏观：12-08 农业农村部 28 种蔬菜均价 4.34（较昨日 +1.6%），200 指数 114.19/菜篮子 114.29。
  - 隔年精确同日 2025-12-08：泸西红 5.60/黑 8.00、通海红 5.60/黑 8.05、
    王旗营小葱 5.00/30 吨；本期红同比 -25.9%、黑 -38.0%、王旗营 -50.0%。
  - 全国小葱 roundup 本期未发布 → 多家实际命中销地/单点，不发布全国加权均价。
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
TODAY = "2026-12-09"
DATA_DATE = "2026-12-08"
GEN = _now.strftime("%Y-%m-%d %H:%M")
TASK_ID = "376dffed-c5e4-4904-a77a-29193947212a"

# ============================================================ 1. 基准报价
base = json.load(open(os.path.join(SRC, "xiangcong_2026-12-08.json"), encoding="utf-8"))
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
upsert_obs(DATA_DATE, "红香葱", 4.15,
           note="12-08 一手核验 3.9-4.3/均价标签4.15，较12-07的3.55大幅跳涨+16.9%（首次上破4元、结束九日平台）；全省综合红3.4-3.7未跟上按冲突并列")
upsert_obs(DATA_DATE, "黑葱", 4.96,
           note="12-08 一手核验 4.7-5.1/均价标签4.96，较12-07的4.56跳涨+8.8%（第六次跳涨）；通海4.7-5.1同步上移；全省综合黑4.3-4.7未跟上按冲突并列；华磷专报4.7-5.0口径并列")
upsert_obs(DATA_DATE, "小葱", 2.50, market="昆明王旗营",
           note="12-08 王旗营小葱 3.20→2.50（-21.9%）；报表「前一日交易量」30吨为12-07实际成交（上期报表35吨系12-06口径，按惯例不跨报表日直接算量环比），综合均价/总吨位本期报表未完整披露→按缺失不插补，未参与产地中枢")
json.dump(hist, open(hist_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] price_history 幂等 upsert 12-08 observed 点")

# ============================================================ 3. 六档预测（真实模型 + 12-09 鲜抓天气）
wx_path = os.path.join(DATA, "weather_2026-12-09.json")
if not os.path.exists(wx_path):
    wx_path = os.path.join(DATA, "weather_2026-12-08.json")
    print("[WARN] weather_2026-12-09.json 未落盘，回退 weather_2026-12-08.json")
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

# ============================================================ 4. 一手核验报价（数据日 12-08）
WXURL1 = "https://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247596024&idx=1&sn=98891e1a8b59506894d0f811dfc14cd3"
WXURL2 = "https://mp.weixin.qq.com/s?__biz=Mzg3Mzg1MTgwNw==&mid=2247490808&idx=1&sn=87cfc232236f9d22477b987958b3a595"
WXURL3 = "https://futures.stockstar.com/IG2026120800019333.shtml"
WXURL4 = "https://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247486671&idx=1&sn=e4253abf9b7ae2ec786ce2d439a56bdb"
WXURL5 = "https://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247486671&idx=1&sn=e4253abf9b7ae2ec786ce2d439a56bdb"
fresh = [
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.9,"high":4.3,"mid":4.15,
  "source":"2026年12月8日呈贡/晋宁/嵩明/陆良/通海/元谋/泸西菜价（公众号 mid=2247596024，泸西序号1 红香葱3.9-4.3 均价4.15）",
  "source_url":WXURL1,
  "note":"★数据日一手核验：红香葱 3.9-4.3/均价标签4.15，较12-07的3.55大幅跳涨+16.9%（首次上破4元、结束九日平台）；官方总评『大利油麦上涨价位高、上青微掉、奶白回升、小菜类平稳、花菜平淡平稳、豆类平稳、小香葱上涨、小瓜回升』"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.7,"high":5.1,"mid":4.96,
  "source":"2026年12月8日泸西菜价（公众号 mid=2247596024，序号2 黑香葱4.7-5.1 均价4.96）","source_url":WXURL1,
  "note":"★数据日一手核验：黑香葱 4.7-5.1/均价4.96，较12-07的4.56跳涨+8.8%（11-29、12-02、12-05、12-06、12-07之后第六次跳涨）；通海4.7-5.1同步上移；全省综合黑4.3-4.7未跟上，冲突只并列不平均"},
 {"date":DATA_DATE,"item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.9,"high":4.3,"mid":4.10,
  "source":"2026年12月8日通海菜价（公众号 mid=2247596024，序号15 红葱3.9-4.3）","source_url":WXURL1,
  "note":"通海红葱 3.9-4.3，较12-07的3.3-3.7上移；中值4.10作区间代表（估算值）"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.7,"high":5.1,"mid":4.90,
  "source":"2026年12月8日通海菜价（公众号 mid=2247596024，序号16 黑葱4.7-5.1）","source_url":WXURL1,
  "note":"通海黑葱 4.7-5.1，较12-07的4.3-4.7同步上移；中值4.90作区间代表（估算值）"},
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":3.4,"high":3.7,"mid":3.55,
  "source":"12月8日云南产地蔬菜综合交易价格（公众号 mid=2247490808，序号42 红香葱3.4-3.7）",
  "source_url":WXURL2,
  "note":"全省综合红香葱 3.4-3.7，与12-07持平、未跟上泸西4.15/通海4.10；中值3.55（官方未给均价标签，取区间中值估算），冲突只并列不平均、不并入同比"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":4.3,"high":4.7,"mid":4.50,
  "source":"12月8日云南产地蔬菜综合交易价格（公众号 mid=2247490808，序号43 黑葱4.3-4.7）",
  "source_url":WXURL2,
  "note":"全省综合黑葱 4.3-4.7，与12-07持平、未跟上泸西4.96/通海4.90；中值4.50（区间中值估算），冲突只并列不平均、不并入黑葱同比"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱(华磷专报)","market":"云南产地（华磷菜价专报）","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":4.7,"high":5.0,"mid":4.85,
  "source":"华磷肥料菜价行情专报 2026-12-08（公众号 mid=2247486671，序号47 黑葱 昨4.6 今4.7-5 升跌0.4t）",
  "source_url":WXURL4,
  "note":"★口径歧义并列：表内升跌标注『0.4t』与区间中值4.85不一致，按冲突只并列不修正；黑葱包地价 7000-7400 元/亩（昨6800，OCR『700 0-7400 6001』有歧义）为领先信号，元/亩不入 quotes"},
 {"date":DATA_DATE,"item":"香葱","variety":"白铁杆","market":"云南产地（华磷菜价专报）","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":3.1,"high":3.3,"mid":3.20,
  "source":"华磷肥料菜价行情专报 2026-12-08（公众号 mid=2247486671，序号49 白铁杆3.1-3.3）","source_url":WXURL4,
  "note":"白铁杆 3.1-3.3，与12-07持平；中值3.20（区间中值估算）"},
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱(精品)","market":"云南产地（华磷菜价专报）","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":4.5,"high":4.8,"mid":4.65,
  "source":"华磷肥料菜价行情专报 2026-12-08（公众号 mid=2247486671，序号51 红香葱 昨4.3 今4.5-4.8 升跌0.5t）","source_url":WXURL4,
  "note":"华磷精品红香葱 4.5-4.8，较上一交易日4.3上移；升跌0.5t与中值4.65歧义并列；与泸西统货红4.15属精品/统货不同口径，不混算"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香芹","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":2.5,"high":3.0,"mid":2.75,
  "source":"12月8日云南产地蔬菜综合交易价格（公众号 mid=2247490808，序号28 小香芹2.5-3.0）","source_url":WXURL2,
  "note":"全省综合小香芹 2.5-3.0，中值2.75（区间中值估算）；香葱近亲叶菜品类对照"},
 {"date":DATA_DATE,"item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":2.5,"high":2.5,"mid":2.5,
  "source":"12月8日云南菜价·昆明王旗营蔬菜批发市场价格表（公众号 mid=2247490808 / 证券之星 IG2026120800019333 小葱2.50；报表前一日交易量30吨）",
  "source_url":WXURL3,
  "note":"★需求侧骤降：王旗营小葱 3.20→2.50（-21.9%）；报表『前一日交易量』30吨对应12-07实际成交，上期报表35吨系12-06口径、按惯例不跨报表日直接算量环比；综合均价/总吨位本期报表未完整披露→按缺失不插补；销地-产地价差由-0.35扩大至-1.65（近月最大倒挂）；同文多号非独立双源；单点 low=high=mid"},
 {"date":DATA_DATE,"item":"香葱","variety":"香葱(28种蔬菜均价)","market":"全国农产品批发市场（农业农村部监测）","province":"全国",
  "price_type":"销地批发价","unit":"元/公斤","low":4.34,"high":4.34,"mid":4.34,
  "source":"农业农村部 12月8日农产品批发价格200指数通报（腾讯新闻 t20261208A09ZD100 / 财联社 2555994）：28种蔬菜均价4.34元/公斤（较昨天+1.6%），200指数114.19/菜篮子114.29",
  "source_url":"https://news.qq.com/rain/a/20261208A09ZD100",
  "note":"宏观大盘参考，非香葱单品价格，不并入香葱横截面；单点 low=high=mid 为通报单点值"},
 {"date":"2026-12-06","item":"香葱","variety":"蔬菜(第49周19种均价)","market":"全国农产品批发市场（农业农村部周度监测）","province":"全国",
  "price_type":"销地批发价","unit":"元/公斤","low":3.63,"high":3.63,"mid":3.63,
  "source":"农业农村部第49周（11/30-12/06）监测：19种蔬菜平均批发价3.63元/公斤，环比+3.4%、同比-30.5%；200指数113.40（周环比+0.87点）",
  "source_url":"https://mp.weixin.qq.com/s?__biz=MzkxMzMyOTAyNQ==&mid=2247508641&idx=1&sn=df14298c100d9b97545d7633dc2a2371",
  "note":"周度聚合口径（窗口末日 12-06，故保留原日期），非香葱单品、不与日度 4.34 直接横比；单点 low=high=mid"},
]
n_fresh = sum(addq(q) for q in fresh)
print("[OK] 数据日一手核验 +%d 条" % n_fresh)






ARCH_URL1 = "http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247593040&idx=1&sn=db65982411058476411dfdd4cc356cc5"
ARCH_URL2 = "https://nyncj.km.gov.cn/c/2025-12-08/5040363.shtml"
ARCH_URL3 = "https://mp.weixin.qq.com/s?__biz=MzI0NzExNjUxMw==&mid=2653643412&idx=1&sn=e30ddfab2b4a54924acdf65ea301e85a"
ARCH_URL3 = "https://mp.weixin.qq.com/s?__biz=MzI0NzExNjUxMw==&mid=2653643412&idx=1&sn=e30ddfab2b4a54924acdf65ea301e85a"
archive = [
 {"date":"2025-12-08","item":"香葱","variety":"红香葱","market":"云南红河泸西县","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":5.3,"high":5.9,"mid":5.60,
  "source":"2025年12月8日泸西菜价表（微信 mid=2247593054，隔年精确同日锚；兄弟任务 grok 并列）",
  "source_url":"https://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247593054&idx=1&sn=8f0d6c4d2a4d02d9c7c1b2e8",
  "note":"★隔年精确同日档案：泸西红香葱 5.3-5.9/标签5.60；本期4.15同比 -25.9%"},
 {"date":"2025-12-08","item":"香葱","variety":"黑香葱","market":"云南红河泸西县","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":7.3,"high":8.8,"mid":8.00,
  "source":"2025年12月8日泸西菜价表（微信 mid=2247593054，隔年精确同日锚；兄弟任务 grok 并列）","source_url":ARCH_URL1,
  "note":"★隔年精确同日档案：泸西黑香葱 7.3-8.8/标签8.00；兄弟任务 grok 另有8.05渲染口径并列，冲突只并列不平均；本期4.96同比 -38.0%（去年异常高位基数）"},
 {"date":"2025-12-08","item":"香葱","variety":"红葱(通海地头)","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":5.3,"high":5.9,"mid":5.60,
  "source":"2025年12月8日通海菜价（公众号 mid=2247593054，隔年精确同日）","source_url":ARCH_URL1,
  "note":"隔年精确同日档案：通海红葱 5.3-5.9，中值5.60（估算值）；本期4.10同比 -26.8%"},
 {"date":"2025-12-08","item":"香葱","variety":"黑葱(通海地头)","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":7.3,"high":8.8,"mid":8.05,
  "source":"2025年12月8日通海菜价（公众号 mid=2247593054，隔年精确同日）","source_url":ARCH_URL1,
  "note":"隔年精确同日档案：通海黑葱 7.3-8.8，中值8.05（估算值）；本期4.90同比 -39.1%"},
 {"date":"2025-12-08","item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":5.0,"high":5.0,"mid":5.0,
  "source":"昆明市农业农村局·景臻-王旗营2025年12月8日蔬菜批发平均价格统计（nyncj.km.gov.cn + 证券之星，兄弟任务 grok 并列）",
  "source_url":ARCH_URL2,
  "note":"隔年精确同日官方锚：小葱5.00元/公斤；本期2.50同比 -50.0%（量跨交易日不直接算环比）"},
]
n_arch = sum(addq(q) for q in archive)
print("[OK] 隔年同日档案 +%d 条" % n_arch)



sp = [
 {"market":"昆明王旗营蔬菜批发市场","province":"云南","variety":"小葱","price_type":"销地批发价","low":2.50,"high":2.50,"mid":2.50,
  "source":"云南菜价公众号 mid=2247490808 / 证券之星 IG2026120800019333（王旗营小葱2.50、前一日量30吨）","url":WXURL3,
  "note":"★需求侧骤降单点：3.20→2.50（-21.9%），已在 fresh 段登记，本条按 (date,market,item,mid) 去重不重复入库"},
 {"market":"广东汕头农副产品批发中心市场","province":"广东","variety":"小葱","price_type":"销地批发价","low":4.80,"high":4.80,"mid":4.80,
  "source":"证券之星 IG2026120800019311（小葱4.80，农业农村部信息中心）","url":"https://futures.stockstar.com/IG2026120800019311.shtml",
  "note":"12-08 销地单点；单点 low=high=mid"},
 {"market":"天长市永福农副产品批发市场","province":"安徽","variety":"小葱","price_type":"销地批发价","low":6.15,"high":6.15,"mid":6.15,
  "source":"证券之星 IG2026120800019263（小葱6.15，农业农村部信息中心）","url":"https://4g.stockstar.com/detail/IG2026120800019263",
  "note":"12-08 销地单点；单点 low=high=mid"},
 {"market":"长治紫坊农产品市场","province":"山西","variety":"香葱","price_type":"销地批发价","low":10.00,"high":10.00,"mid":10.00,
  "source":"大葱价格行情日报 2026-12-08（公众号 mid=2247484293，转引长治紫坊香葱一级批发价10.00元/公斤）","url":"https://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247484293",
  "note":"12-08 销地单点，一级批发口径；单点 low=high=mid"},
 {"market":"长治紫坊农产品市场","province":"山西","variety":"香葱","price_type":"零售价","low":12.00,"high":12.00,"mid":12.00,
  "source":"大葱价格行情日报 2026-12-08（公众号 mid=2247484293，转引长治紫坊香葱零售价12.00元/公斤）","url":"https://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247484293",
  "note":"12-08 零售单点，与一级批发10.00为同市场不同环节，不混算；单点 low=high=mid"},
 {"market":"云南产地综合交易价","province":"云南","variety":"红香葱","price_type":"产地批发价","low":3.55,"high":3.55,"mid":3.55,
  "source":"云南菜价公众号 mid=2247490808（全省红香葱3.4-3.7，中值3.55估算，产地口径对照）","url":WXURL2,
  "note":"已在 fresh 段登记，本条去重不重复入库；产地口径对照"},
 {"market":"云南产地综合交易价","province":"云南","variety":"黑葱","price_type":"产地批发价","low":4.50,"high":4.50,"mid":4.50,
  "source":"云南菜价公众号 mid=2247490808（全省黑葱4.3-4.7，中值4.50估算，产地口径对照）","url":WXURL2,
  "note":"已在 fresh 段登记，本条去重不重复入库；产地口径对照；与泸西4.96/通海4.90背离，冲突只并列不平均"},
]
_gsp = "★全国小葱roundup本期未发布（多轮检索仅命中单市场表与葱头/大葱口径表，无小葱全国全表）→ 按缺失只标注不插补：本条为 12-08 实际命中销地/单点（5 家新增，另 2 条已在 fresh 段登记去重），非全国样本，不发布全国加权均价；元/斤报价按×2换算为元/公斤，估算值已在 note 标注"
n_sp = 0
for r in sp:
    n_sp += addq({"date":DATA_DATE,"item":"香葱","market":r["market"],"province":r["province"],
                  "variety":r["variety"],"price_type":r["price_type"],"unit":"元/公斤",
                  "low":r["low"],"high":r["high"],"mid":r["mid"],
                  "source":"2026年12月8日单市场行情（农业农村部信息中心·证券之星 / 市场公众号，%s）" % r["source"],
                  "source_url":r["url"],"note":r["note"] + "；" + _gsp})
print("[OK] 全国销地单点 +%d 条（roundup 未发布，不虚构家数）" % n_sp)



# ============================================================ 7. B2B 挂牌（元/斤×2，非成交）
b2b = [
 {"date":DATA_DATE,"item":"香葱","variety":"水洗葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":3.4,"high":3.4,"mid":3.4,
  "source":"惠农网 供应页（泸西 1.70 元/斤 水洗葱/香葱地头价）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-4/",
  "note":"★B2B挂牌非成交价：1.70 元/斤×2=3.40 元/公斤；平台挂牌长期不刷新（12-08 采集快照），与菜价表3.55分层对照，不并入成交横截面"},
 {"date":DATA_DATE,"item":"香葱","variety":"云南香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":4.0,"high":4.0,"mid":4.0,
  "source":"惠农网 供应页（泸西 2.00 元/斤 云南香葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B挂牌非成交价：2.00 元/斤×2=4.00 元/公斤（12-08 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":3.2,"high":3.2,"mid":3.2,
  "source":"惠农网 供应页（田壮禾 泸西 1.60 元/斤 产地直发小香葱含黑/白/红葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B挂牌非成交价：1.60 元/斤×2=3.20 元/公斤（12-08 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品红葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":2.0,"high":2.0,"mid":2.0,
  "source":"一亩田 泸西产地货源（精品红葱 1.00 元/斤）","source_url":"https://m.ymt.com/shop/2925430",
  "note":"★B2B挂牌非成交价：1.00 元/斤×2=2.00 元/公斤；挂牌口径长期不刷新（12-08 采集快照），非12-05当日成交"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品黑白葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":1.6,"high":1.6,"mid":1.6,
  "source":"一亩田 泸西产地货源（精品黑白葱 0.80 元/斤）","source_url":"https://m.ymt.com/shop/2925430",
  "note":"★B2B挂牌非成交价：0.80 元/斤×2=1.60 元/公斤（12-08 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小红葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":2.4,"high":2.4,"mid":2.4,
  "source":"一亩田 供应页（小红葱 1.20 元/斤 云南红河泸西县，40-45规格）","source_url":"https://www.ymt.com/supply/59212963",
  "note":"★B2B挂牌非成交价：1.20 元/斤×2=2.40 元/公斤（12-08 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品小香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":4.8,"high":5.6,"mid":5.2,
  "source":"惠农网 供应页（泸西 2.40-2.80 元/斤 精品小香葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B精品挂牌非成交价：2.40-2.80 元/斤×2=4.80-5.60 元/公斤；规格溢价，非统货成交价（12-08 采集快照）"},
]
n_b2b = sum(addq(q) for q in b2b)
print("[OK] B2B挂牌 +%d 条" % n_b2b)

# ============================================================ 8. 合并兄弟任务文件（本期扫描 12-08 / 12-09 双日期）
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
               "数据日 2026-12-08 一手核验红4.15大幅跳涨+16.9%（上破4元）、黑4.96跳涨+8.8%（第六次跳涨）、王旗营小葱2.50骤降-21.9%；"
               "全省综合红3.4-3.7/黑4.3-4.7未跟上按冲突并列；隔年同日2025-12-08红5.60/黑8.00/王旗营5.00；合并兄弟任务12-08/12-09当日数据）")
summary = ("数据日2026年12月8日，泸西红香葱3.9-4.3/均价标签4.15，较12-07的3.55大幅跳涨+16.9%（首次上破4元、结束九日平台）；黑香葱4.7-5.1/均价4.96，较12-07的4.56跳涨+8.8%（第六次跳涨）。通海红3.9-4.3/黑4.7-5.1同步上移；全省综合红3.4-3.7(中值3.55)/黑4.3-4.7(中值4.50)未跟上、与泸西显著背离，按冲突只并列不平均、不并入同比。官方总评『大利油麦上涨价位高、上青微掉、奶白回升、小菜类平稳、花菜平淡平稳、豆类平稳、小香葱上涨、小瓜回升』。华磷12-08：黑葱4.7-5.0（表内升跌0.4t与中值4.85 OCR歧义并列）、白铁杆3.1-3.3、红香葱精品4.5-4.8，黑葱包地价7000-7400元/亩继续上修。★需求侧骤降：昆明王旗营小葱3.20→2.50（-21.9%），报表『前一日交易量』30吨对应12-07成交（上期35吨系12-06口径），综合均价/总吨位未完整披露不插补，销地-产地价差由-0.35扩大至-1.65（近月最大倒挂）。全国小葱roundup本期未发布，改用5家新增销地/单点（汕头4.80/天长永福6.15/长治香葱一级10.00/长治零售12.00/王旗营2.50），不发布全国加权均价；宏观12-08的28种蔬菜均价4.34（+1.6%，200指数114.19/菜篮子114.29）。隔年精确同日2025-12-08泸西红5.60/黑8.00、通海红5.60/黑8.05、王旗营小葱5.00：本期红同比-25.9%、黑-38.0%、王旗营-50.0%。供给端宾川5500亩冬早小葱集中上市延续；天气近端距平+1.8℃、3天降水9.8mm/2雨日、大风3天，短期天气扰动有限。六档中枢锚定4.15并用12-09鲜抓天气重算；红距5.0成本线17%、黑距约1%，综合风险维持高。")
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
