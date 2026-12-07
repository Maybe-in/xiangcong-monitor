# -*- coding: utf-8 -*-
"""香葱行情定时任务（376dffed）· 2026-12-07 第 49 次执行 · 数据日 2026-12-06（一手核验发布）

产出：
  1) data/sources/xiangcong_2026-12-07.json   统一 schema 全量报价 + 六档预测（供 03:00 日报汇总）
  2) outputs/香葱行情分析_2026-12-07.html   八章 / 8 图 单页报告

本期要点：
  - 数据日 12-06 一手核验：泸西红 3.3-3.7/均价 3.55 持平（企稳第八日）；
    ★黑 4.0-4.4/均价 4.26，较 12-05 的 3.86 跳涨 +10.4%（第四次跳涨）。
    通海红 3.3-3.7 持平、黑 4.0-4.4；全省综合红 3.4-3.7、黑 4.0-4.4
    （另一公众号口径 3.6-4.0 冲突只并列不平均），官方总评「黑香葱连续小涨」。
  - ★需求侧骤降：昆明王旗营小葱 3.60→3.00（-16.7%），报表「前一日交易量」
    30 吨对应 12-05 实际成交（上期 40 吨系 12-04 口径，不跨报表日直接算量环比）；
    销地-产地价差由 +0.05 转为 -0.55（倒挂大幅扩大）。
  - 华磷专报 12-06 未取得当日刷新 → 按缺失不插补、不沿用为成交。
  - 宏观：12-06 通报未发布，沿用 12-04 的 28 种蔬菜均价 4.28 并保留原日期；
    第 49 周（11/30-12/06）200 指数 113.40、19 种蔬菜均价 3.63（环比+3.4%、同比-30.5%）。
  - 隔年精确同日 2025-12-06：泸西红 5.00/黑 8.00、通海红 5.00/黑 8.00、
    王旗营小葱 5.00/25 吨/综合 7.13/2888 吨；本期红同比 -29.0%、
    黑 -46.8%、王旗营 -40.0%。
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
TODAY = "2026-12-07"
DATA_DATE = "2026-12-06"
GEN = _now.strftime("%Y-%m-%d %H:%M")
TASK_ID = "376dffed-c5e4-4904-a77a-29193947212a"

# ============================================================ 1. 基准报价
base = json.load(open(os.path.join(SRC, "xiangcong_2026-12-06.json"), encoding="utf-8"))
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
upsert_obs(DATA_DATE, "红香葱", 3.55,
           note="12-06 一手核验 3.3-3.7/均价标签3.55，与12-05持平（企稳第八日）")
upsert_obs(DATA_DATE, "黑葱", 4.26,
           note="12-06 一手核验 4.0-4.4/均价标签4.26，较12-05的3.86跳涨+10.4%（第四次跳涨）；通海4.0-4.4、全省综合4.0-4.4同步上修，另一公众号3.6-4.0口径并列")
upsert_obs(DATA_DATE, "小葱", 3.00, market="昆明王旗营",
           note="12-06 王旗营小葱 3.60→3.00（-16.7%）；报表「前一日交易量」30吨为12-05实际成交（上期报表40吨系12-04口径，按惯例不跨报表日直接算量环比），未参与产地中枢")
json.dump(hist, open(hist_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] price_history 幂等 upsert 12-06 observed 点")

# ============================================================ 3. 六档预测（真实模型 + 12-05 鲜抓天气）
wx_path = os.path.join(DATA, "weather_2026-12-07.json")
if not os.path.exists(wx_path):
    wx_path = os.path.join(DATA, "weather_2026-12-06.json")
    print("[WARN] weather_2026-12-07.json 未落盘，回退 weather_2026-12-06.json")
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

# ============================================================ 4. 一手核验报价（数据日 12-05）
WXURL1 = "https://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247596016&idx=1&sn=836b4c2b9c8322e50a5891e36fbc8659"
WXURL2 = "https://mp.weixin.qq.com/s?__biz=MzI0NzExNjUxMw==&mid=2653646008&idx=1&sn=2e11933208c194dc15b39284fc9a415e"
WXURL3 = "https://mp.weixin.qq.com/s?__biz=MzY4ODEyNjkxMQ==&mid=2247492409&idx=1&sn=3f9298702025b6787f520bbde589f93a"
WXURL4 = "https://mp.weixin.qq.com/s?__biz=Mzg3Mzg1MTgwNw==&mid=2247490798&idx=1&sn=c746be1f8179f4505e4cefc9011ae3a6"
fresh = [
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.3,"high":3.7,"mid":3.55,
  "source":"2026年12月6日呈贡/晋宁/嵩明/陆良/通海/元谋/泸西菜价（公众号 mid=2247596016，泸西序号1 均价标签3.55）",
  "source_url":WXURL1,
  "note":"★数据日一手核验：红香葱 3.3-3.7/均价标签3.55，与12-05完全持平（企稳第八日）；官方总评『叶菜平稳、大利油麦高位持平、金丝白微掉、香菜涨1元、花菜平稳、夹豆小涨、黑香葱连续小涨』"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.0,"high":4.4,"mid":4.26,
  "source":"2026年12月6日泸西菜价（公众号 mid=2247596016，序号2 均价标签4.26）","source_url":WXURL1,
  "note":"★数据日一手核验：黑香葱 4.0-4.4/均价4.26，较12-05的3.86跳涨+10.4%（11-29、12-02、12-05之后第四次跳涨）；与通海4.0-4.4、全省综合4.0-4.4同步上修"},
 {"date":DATA_DATE,"item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.3,"high":3.7,"mid":3.50,
  "source":"2026年12月6日通海菜价（公众号 mid=2247596016，序号15 红葱3.3-3.7）","source_url":WXURL1,
  "note":"通海红葱 3.3-3.7，与12-05持平；中值3.50作区间代表（估算值）"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.0,"high":4.4,"mid":4.20,
  "source":"2026年12月6日通海菜价（公众号 mid=2247596016，序号16 黑葱4.0-4.4）","source_url":WXURL1,
  "note":"通海黑葱 4.0-4.4，较12-05的3.6-4.0同步上移；中值4.20作区间代表（估算值）"},
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":3.4,"high":3.7,"mid":3.55,
  "source":"12月6日云南产地蔬菜综合交易价格（公众号 mid=2653646008，序号42）",
  "source_url":WXURL2,
  "note":"全省综合红香葱 3.4-3.7，与12-05持平；中值3.55（官方未给均价标签，取区间中值估算），与泸西3.55一致"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":4.0,"high":4.4,"mid":4.20,
  "source":"12月6日云南产地蔬菜综合交易价格（公众号 mid=2653646008，序号43，另有 mid=2247492409 同口径互证）",
  "source_url":WXURL2,
  "note":"全省综合黑葱 4.0-4.4，较12-05的3.6-4.0上修（中值4.20估算）；与泸西4.26/通海4.20对齐。另一公众号 mid=2247490798 同表记 3.6-4.0，冲突只并列不平均、不虚构统一值"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱(第二口径)","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":3.6,"high":4.0,"mid":3.80,
  "source":"12月6日云南蔬菜综合报价（公众号 mid=2247490798，序号43 黑葱3.6-4.0）","source_url":WXURL4,
  "note":"★冲突口径并列：该公众号同日表黑葱仍记 3.6-4.0（中值3.80估算），与 mid=2653646008 / 2247492409 的 4.0-4.4 不一致；按 data-analysis 冲突只并列不平均，本行不并入黑葱同比"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香芹","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":2.5,"high":3.0,"mid":2.75,
  "source":"12月6日云南产地蔬菜综合交易价格（公众号 mid=2653646008，序号28）","source_url":WXURL2,
  "note":"全省综合小香芹 2.5-3.0，中值2.75（区间中值估算）；香葱近亲叶菜品类对照"},
 {"date":DATA_DATE,"item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":3.0,"high":3.0,"mid":3.0,
  "source":"12月6日云南菜价·昆明王旗营蔬菜批发市场价格表（公众号 mid=2247492409 / 2653646008 同文转载；小葱3.00元/公斤、前一日交易量30吨、综合平均价5.19/总吨位3026）",
  "source_url":WXURL3,
  "note":"★需求侧骤降：王旗营小葱 3.60→3.00（-16.7%）；报表『前一日交易量』30吨对应12-05实际成交，上期报表40吨系12-04口径、按惯例不跨报表日直接算量环比；销地-产地价差由+0.05转为-0.55（倒挂扩大）；同文双号非独立双源；单点 low=high=mid"},
 {"date":"2026-12-04","item":"香葱","variety":"香葱(28种蔬菜均价)","market":"全国农产品批发市场（农业农村部监测）","province":"全国",
  "price_type":"销地批发价","unit":"元/公斤","low":4.28,"high":4.28,"mid":4.28,
  "source":"农业农村部 12月4日农产品批发价格200指数通报（央视网 12-07 转引）：28种蔬菜均价4.28元/公斤（较11-27 +0.94%、同比-27.82%），200指数113.69/菜篮子113.70",
  "source_url":"https://ysxw.cctv.cn/article.html?toc_style_id=feeds_default&item_id=6237343263759755723&channelId=1119",
  "note":"宏观大盘参考，非香葱单品价格，不并入香葱横截面；★12-06 通报截至生成时未发布，显式沿用最近可得 12-04 值并保留原日期，不冒充数据日当日值；单点 low=high=mid 为通报单点值"},
 {"date":DATA_DATE,"item":"香葱","variety":"蔬菜(第49周19种均价)","market":"全国农产品批发市场（农业农村部周度监测）","province":"全国",
  "price_type":"销地批发价","unit":"元/公斤","low":3.63,"high":3.63,"mid":3.63,
  "source":"农业农村部第49周（11/30-12/06）监测：19种蔬菜平均批发价3.63元/公斤，环比+3.4%、同比-30.5%；200指数113.40（周环比+0.87点）",
  "source_url":"https://mp.weixin.qq.com/s?__biz=MzkxMzMyOTAyNQ==&mid=2247508641&idx=1&sn=df14298c100d9b97545d7633dc2a2371",
  "note":"周度聚合口径（窗口末日 12-06），非香葱单品、不与日度 4.28 直接横比；单点 low=high=mid"},
]
n_fresh = sum(addq(q) for q in fresh)
print("[OK] 数据日一手核验 +%d 条" % n_fresh)






archive = [
 {"date":"2025-12-06","item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.7,"high":5.3,"mid":5.0,
  "source":"2025年12月6日呈贡/晋宁/嵩明/陆良/通海/元谋/泸西菜价（公众号 mid=2247593026，原文双栏核验，隔年精确同日）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247593026&idx=1&sn=5277c097da76c7ec0582179cd0f06dba",
  "note":"★隔年精确同日档案：泸西红香葱 4.7-5.3/原文标签5.00（抓取文本『均价5.05』系标签5.0与右栏序号串列伪读，按双栏核验校正）；本期3.55同比 -29.0%"},
 {"date":"2025-12-06","item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":7.3,"high":8.8,"mid":8.0,
  "source":"2025年12月6日泸西菜价（公众号 mid=2247593026，原文双栏核验，隔年精确同日）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247593026&idx=1&sn=5277c097da76c7ec0582179cd0f06dba",
  "note":"★隔年精确同日档案：泸西黑香葱 7.3-8.8/原文标签8.00（抓取文本『均价8.06』系标签8.0与右栏序号串列伪读）；兄弟任务 grok 并列渲染口径8.05（区间中值估算），冲突只并列不平均；本期4.26同比 -46.8%（去年异常高位基数）"},
 {"date":"2025-12-06","item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.7,"high":5.3,"mid":5.0,
  "source":"2025年12月6日通海菜价（公众号 mid=2247593026，序号15）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247593026&idx=1&sn=5277c097da76c7ec0582179cd0f06dba",
  "note":"隔年精确同日档案：通海红葱 4.7-5.3，中值5.00（估算值）；本期3.50同比 -30.0%"},
 {"date":"2025-12-06","item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":7.3,"high":8.8,"mid":8.0,
  "source":"2025年12月6日通海菜价（公众号 mid=2247593026，序号16）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247593026&idx=1&sn=5277c097da76c7ec0582179cd0f06dba",
  "note":"隔年精确同日档案：通海黑葱 7.3-8.8，中值8.00（估算值；另有8.05渲染口径并列）；本期4.20同比 -47.5%"},
 {"date":"2025-12-06","item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":5.0,"high":5.0,"mid":5.0,
  "source":"昆明市农业农村局·景臻-王旗营2025年12月6日蔬菜批发平均价格统计（nyncj.km.gov.cn/c/2025-12-08/5040263.shtml + 证券之星 IG2025120600007270 双源）",
  "source_url":"https://nyncj.km.gov.cn/c/2025-12-08/5040263.shtml",
  "note":"隔年精确同日官方锚：小葱5.00元/公斤、报表前一日25吨、综合均价7.13/总吨位2888；本期3.00同比 -40.0%（量跨交易日不直接算环比）"},
 {"date":"2025-12-06","item":"香葱","variety":"香葱(异口径)","market":"云南红河泸西县（中国报告大厅监测）","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.88,"high":3.88,"mid":3.88,
  "source":"中国报告大厅 2025年12月6日全国小葱报价分析（泸西香葱1.94元/斤）",
  "source_url":"https://m.chinabgao.com/jiage/82278066.html",
  "note":"隔年异口径旁证：1.94元/斤×2=3.88元/公斤，第三方监测显著低于当日菜价表红5.00/黑8.00标签，不并入同比、不与产地精品口径横比"},
]
n_arch = sum(addq(q) for q in archive)
print("[OK] 隔年同日档案 +%d 条" % n_arch)



sp = [
 {"market":"昆明王旗营蔬菜批发市场","province":"云南","variety":"小葱","price_type":"销地批发价","low":3.00,"high":3.00,"mid":3.00,
  "source":"云南菜价公众号 mid=2247492409 / 2653646008（王旗营小葱3.00、前一日量30吨）","url":WXURL3,
  "note":"★需求侧骤降单点：3.60→3.00（-16.7%），已在 fresh 段登记，本条按 (date,market,item,mid) 去重不重复入库"},
 {"market":"武汉白沙洲农副产品大市场","province":"湖北","variety":"小葱","price_type":"销地批发价","low":6.85,"high":6.85,"mid":6.85,
  "source":"证券之星 IG2026120600001652（小葱6.85，农业农村部信息中心）","url":"https://futures.stockstar.com/IG2026120600001652.shtml",
  "note":"12-06 销地单点，较12-05的6.80微升；单点 low=high=mid"},
 {"market":"武威昊天农产品交易市场","province":"甘肃","variety":"小葱","price_type":"销地批发价","low":5.70,"high":5.70,"mid":5.70,
  "source":"证券之星 IG2026120600001651（小葱5.70，农业农村部信息中心）","url":"https://futures.stockstar.com/IG2026120600001651.shtml",
  "note":"12-06 销地单点，与12-05持平；单点 low=high=mid"},
 {"market":"北京新发地农副产品批发市场","province":"北京","variety":"小葱","price_type":"销地批发价","low":5.30,"high":5.30,"mid":5.30,
  "source":"证券之星 IG2026120600001586（小葱5.30，农业农村部信息中心）","url":"https://futures.stockstar.com/IG2026120600001586.shtml",
  "note":"12-06 销地单点；同日市场蔬菜上市2.13万吨、加权均价2.62元/公斤（降雪日保供平稳），单点 low=high=mid"},
 {"market":"晋宁产地市场（小蜂菜价通）","province":"云南","variety":"红香葱","price_type":"产地批发价","low":3.5,"high":3.5,"mid":3.5,
  "source":"小蜂菜价通 2026-12-06 晋宁其他菜价（公众号 mid=2247504354，红香葱3.50元/公斤）","url":"https://mp.weixin.qq.com/s?__biz=Mzg5NDcwNzI5MQ==&mid=2247504354&idx=1&sn=1d7ba41d122e43bee3071402b7548e45",
  "note":"12-06 晋宁单点市场均价；与泸西产地3.55接近；单点 low=high=mid"},
 {"market":"晋宁产地市场（小蜂菜价通）","province":"云南","variety":"黑葱","price_type":"产地批发价","low":3.8,"high":3.8,"mid":3.8,
  "source":"小蜂菜价通 2026-12-06 晋宁其他菜价（公众号 mid=2247504354，黑葱3.80元/公斤）","url":"https://mp.weixin.qq.com/s?__biz=Mzg5NDcwNzI5MQ==&mid=2247504354&idx=1&sn=1d7ba41d122e43bee3071402b7548e45",
  "note":"12-06 晋宁单点市场均价，显著低于泸西4.26/通海4.20，按口径与区域差异并列不平均；单点 low=high=mid"},
 {"market":"成都濛阳/龙泉聚和（川内行情）","province":"四川","variety":"小香葱","price_type":"销地批发价","low":4.5,"high":5.5,"mid":5.0,
  "source":"四川大宗商品全品类行情日报 2026-12-07 发布（公众号 mid=2247484654，12-06 川内小香葱批发4.5-5.5元/公斤）","url":"https://mp.weixin.qq.com/s?__biz=MzcwNDQzNjYwOQ==&mid=2247484654&idx=1&sn=9e0390aa3f203d241e39939458ea76a5",
  "note":"12-06 川内销地报价，单位原为元/公斤无需换算，中值5.00（估算值）"},
 {"market":"川内产地（四川行情日报）","province":"四川","variety":"小香葱","price_type":"产地地头价","low":3.0,"high":4.0,"mid":3.5,
  "source":"四川大宗商品全品类行情日报 2026-12-07 发布（公众号 mid=2247484654，12-06 川内产地收购3.0-4.0元/公斤）","url":"https://mp.weixin.qq.com/s?__biz=MzcwNDQzNjYwOQ==&mid=2247484654&idx=1&sn=9e0390aa3f203d241e39939458ea76a5",
  "note":"12-06 川内产地收购价，中值3.50（估算值）；与销地4.5-5.5为不同环节，不混算"},
 {"market":"云南产地综合交易价","province":"云南","variety":"红香葱","price_type":"产地批发价","low":3.55,"high":3.55,"mid":3.55,
  "source":"云南菜价公众号 mid=2653646008（全省红香葱3.4-3.7，中值3.55估算，产地口径对照）","url":WXURL2,
  "note":"已在 fresh 段登记，本条去重不重复入库；产地口径对照"},
 {"market":"云南产地综合交易价","province":"云南","variety":"黑葱","price_type":"产地批发价","low":4.20,"high":4.20,"mid":4.20,
  "source":"云南菜价公众号 mid=2653646008（全省黑葱4.0-4.4，中值4.20估算，产地口径对照）","url":WXURL2,
  "note":"已在 fresh 段登记，本条去重不重复入库；产地口径对照"},
]
_gsp = "★全国小葱roundup本期未发布（多轮检索仅命中单市场表，无小葱全国全表）→ 按缺失只标注不插补：本条为 12-06 实际命中销地/单点（8 家新增，另 2 条已在 fresh 段登记去重），非全国样本，不发布全国加权均价；元/斤报价按×2换算为元/公斤，估算值已在 note 标注"
n_sp = 0
for r in sp:
    n_sp += addq({"date":DATA_DATE,"item":"香葱","market":r["market"],"province":r["province"],
                  "variety":r["variety"],"price_type":r["price_type"],"unit":"元/公斤",
                  "low":r["low"],"high":r["high"],"mid":r["mid"],
                  "source":"2026年12月6日单市场行情（农业农村部信息中心·证券之星 / 市场公众号，%s）" % r["source"],
                  "source_url":r["url"],"note":r["note"] + "；" + _gsp})
print("[OK] 全国销地单点 +%d 条（roundup 未发布，不虚构家数）" % n_sp)



# ============================================================ 7. B2B 挂牌（元/斤×2，非成交）
b2b = [
 {"date":DATA_DATE,"item":"香葱","variety":"水洗葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":3.4,"high":3.4,"mid":3.4,
  "source":"惠农网 供应页（泸西 1.70 元/斤 水洗葱/香葱地头价）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-4/",
  "note":"★B2B挂牌非成交价：1.70 元/斤×2=3.40 元/公斤；平台挂牌长期不刷新（12-06 采集快照），与菜价表3.55分层对照，不并入成交横截面"},
 {"date":DATA_DATE,"item":"香葱","variety":"云南香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":4.0,"high":4.0,"mid":4.0,
  "source":"惠农网 供应页（泸西 2.00 元/斤 云南香葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B挂牌非成交价：2.00 元/斤×2=4.00 元/公斤（12-06 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":3.2,"high":3.2,"mid":3.2,
  "source":"惠农网 供应页（田壮禾 泸西 1.60 元/斤 产地直发小香葱含黑/白/红葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B挂牌非成交价：1.60 元/斤×2=3.20 元/公斤（12-06 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品红葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":2.0,"high":2.0,"mid":2.0,
  "source":"一亩田 泸西产地货源（精品红葱 1.00 元/斤）","source_url":"https://m.ymt.com/shop/2925430",
  "note":"★B2B挂牌非成交价：1.00 元/斤×2=2.00 元/公斤；挂牌口径长期不刷新（12-06 采集快照），非12-05当日成交"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品黑白葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":1.6,"high":1.6,"mid":1.6,
  "source":"一亩田 泸西产地货源（精品黑白葱 0.80 元/斤）","source_url":"https://m.ymt.com/shop/2925430",
  "note":"★B2B挂牌非成交价：0.80 元/斤×2=1.60 元/公斤（12-06 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小红葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":2.4,"high":2.4,"mid":2.4,
  "source":"一亩田 供应页（小红葱 1.20 元/斤 云南红河泸西县，40-45规格）","source_url":"https://www.ymt.com/supply/59212963",
  "note":"★B2B挂牌非成交价：1.20 元/斤×2=2.40 元/公斤（12-06 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品小香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":4.8,"high":5.6,"mid":5.2,
  "source":"惠农网 供应页（泸西 2.40-2.80 元/斤 精品小香葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B精品挂牌非成交价：2.40-2.80 元/斤×2=4.80-5.60 元/公斤；规格溢价，非统货成交价（12-06 采集快照）"},
]
n_b2b = sum(addq(q) for q in b2b)
print("[OK] B2B挂牌 +%d 条" % n_b2b)

# ============================================================ 8. 合并兄弟任务文件（本期扫描 12-05 / 12-06 双日期）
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
               "数据日 2026-12-06 一手核验红3.55持平（企稳第八日）、黑4.26跳涨+10.4%（第四次跳涨）、王旗营小葱3.00骤降-16.7%；"
               "隔年同日2025-12-06红5.00/黑8.00/王旗营5.00；合并兄弟任务12-06/12-07当日数据）")
summary = ("数据日2026年12月6日，泸西红香葱均价3.55元/公斤与12-05持平（企稳第八日）；★黑香葱4.0-4.4/均价4.26，较12-05的3.86跳涨+10.4%（第四次跳涨），通海红3.3-3.7持平、黑4.0-4.4，全省综合红3.4-3.7/黑4.0-4.4（中值3.55/4.20）与泸西/通海对齐，另一公众号同日表黑葱仍记3.6-4.0，冲突只并列不平均；官方总评『叶菜平稳、大利油麦高位持平、金丝白微掉、香菜涨1元、花菜平稳、夹豆小涨、黑香葱连续小涨』。★需求侧骤降：昆明王旗营小葱3.60→3.00（-16.7%），报表『前一日交易量』30吨对应12-05实际成交（上期40吨系12-04口径，按惯例不跨报表日算量环比），销地-产地价差由+0.05转为-0.55（倒挂扩大）；省级表与云南菜价同文转载非独立双源。华磷专报12-06未取得当日刷新，按缺失不插补、不沿用为成交。全国小葱roundup本期未发布，改用8家新增销地/单点（白沙洲6.85/武威5.70/新发地5.30/川内批发5.00/川内产地3.50/晋宁红3.50/晋宁黑3.80/王旗营3.00），不发布全国加权均价；宏观12-06通报未发布，沿用最近可得12-04的28种蔬菜均价4.28并保留原日期，第49周19种蔬菜均价3.63（环比+3.4%、同比-30.5%）。隔年精确同日2025-12-06泸西红5.00/黑8.00、通海红5.00/黑8.00、王旗营小葱5.00/25吨/综合均价7.13/总吨位2888：本期红同比-29.0%、黑-46.8%（去年异常高位基数）、王旗营-40.0%。供给端宾川5500亩冬早小葱集中上市延续，近端供应增量仍压制价格；近端距平+3.2℃偏暖且16天累计17.2mm，短期天气对生产扰动有限。六档中枢锚定3.55并用12-07鲜抓天气重算；产地仍低于5.0成本线29%，综合风险维持高。")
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
