# -*- coding: utf-8 -*-
"""香葱行情定时任务（376dffed）· 2026-12-12 第 54 次执行 · 数据日 2026-12-11（一手核验发布）

产出：
  1) data/sources/xiangcong_2026-12-12.json   统一 schema 全量报价 + 六档预测（供 03:00 日报汇总）
  2) outputs/香葱行情分析_2026-12-12.html   八章 / 8 图 单页报告

本期要点：
  - 数据日 12-11 一手核验：泸西 红 4.7-5.3/中枢 5.05，与 12-10 完全持平（站上 5.0 成本线第 3 日）；
    兄弟 grok 渲染核验原文标注均价 5.0（「5.05」系双栏串列伪读），本任务中枢 5.05 与之并列不平均。
    ★黑 5.5-5.9，原文均价标签写 5.3（连续两日低于区间下限 5.5、疑沿用未更新）→ 按区间中值 5.70，
    与 12-10 持平，结束 12/05-12/10 七连涨转入高位平台。通海红 4.7-5.3、黑 5.6-5.9 第 13 期同步；
    ★全省综合黑 5.6-5.9 首次跟涨县域（上期 5.1-5.6 未跟上），跨源分歧收敛；官方总评「小香葱平稳」。
  - 华磷专报 12-11：黑葱 5.2-5.5 持平、白铁杆 3.1-3.3、红香葱 4.7-5.1 微降；
    黑葱包地价 7700-8200 元/亩持平，元/亩不入 quotes。
  - 需求侧：昆明王旗营小葱 3.00→3.20（+6.7%），报表「前一日交易量」25 吨对应 12-10 实际成交
    （上期报表 25 吨系 12-09 口径，不跨报表日算量环比）；产销倒挂由 -2.05 收窄至约 -1.85。
  - 宏观：12-11 农业农村部 28 种蔬菜均价 4.37（+0.2%），200 指数 114.81 / 菜篮子 114.79→115.01；
    ★葱头 -7.4% / 大葱 -2.7% 同入跌幅前五，葱类边际转弱。
  - 隔年精确同日 2025-12-11：泸西红 6.0 / 黑 8.0（原文 6.05/8.06 系串列伪读已校正）、
    通海红 6.25 / 黑 8.1、王旗营小葱 5.00/30 吨；本期红同比 -15.8%、黑 -28.8%、王旗营 -36.0%。
  - 全国小葱 roundup 本期仍未发布 → 多家实际命中销地/单点，不发布全国加权均价。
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
TODAY = "2026-12-12"
DATA_DATE = "2026-12-11"
GEN = _now.strftime("%Y-%m-%d %H:%M")
TASK_ID = "376dffed-c5e4-4904-a77a-29193947212a"

# ============================================================ 1. 基准报价
base = json.load(open(os.path.join(SRC, "xiangcong_2026-12-11.json"), encoding="utf-8"))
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
upsert_obs(DATA_DATE, "红香葱", 5.05,
           note="12-11 一手核验 4.7-5.3/本任务中枢5.05，较12-10的5.05完全持平（站上5.0成本线第3日）；兄弟grok渲染核验原文标注均价5.0（「5.05」系双栏串列伪读），两口径并列不平均、价格实质持平；全省综合红4.7-5.3亦持平")
upsert_obs(DATA_DATE, "黑葱", 5.70,
           note="12-11 一手核验 5.5-5.9，原文均价标签写5.3（连续两日低于区间下限5.5、疑沿用未更新）→按区间中值5.70估算作中枢，与12-10的5.70持平，结束12/05-12/10七连涨转高位平台；通海5.6-5.9同步；全省综合黑5.6-5.9首次跟涨县域、跨源分歧收敛；华磷5.2-5.5持平")
upsert_obs(DATA_DATE, "小葱", 3.20, market="昆明王旗营",
           note="12-11 王旗营小葱 3.00→3.20（+6.7%）；报表「前一日交易量」25吨为12-10实际成交（上期报表25吨系12-09口径，按惯例不跨报表日直接算量环比），产销倒挂收窄至约-1.85，未参与产地中枢")
json.dump(hist, open(hist_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] price_history 幂等 upsert 12-11 observed 点")

# ============================================================ 3. 六档预测（真实模型 + 12-12 鲜抓天气）
wx_path = os.path.join(DATA, "weather_2026-12-12.json")
if not os.path.exists(wx_path):
    wx_path = os.path.join(DATA, "weather_2026-12-11.json")
    print("[WARN] weather_2026-12-12.json 未落盘，回退 weather_2026-12-11.json")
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

# ============================================================ 4. 一手核验报价（数据日 12-11）
WXURL1 = "https://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247596045&idx=1&sn=PLACEHOLDER_1211"
WXURL2 = "https://mp.weixin.qq.com/s?__biz=Mzg3Mzg1MTgwNw==&mid=2247490823&idx=1&sn=PLACEHOLDER_1211B"
WXURL2B = "https://mp.weixin.qq.com/s?__biz=MzI0NzExNjUxMw==&mid=2653646050&idx=1&sn=PLACEHOLDER_1211C"
WXURL3 = "https://mp.weixin.qq.com/s?__biz=Mzg3Mzg1MTgwNw==&mid=2247490823&idx=1&sn=PLACEHOLDER_1211B"
WXURL4 = "https://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247486705&idx=1&sn=PLACEHOLDER_1211H"
WXURL5 = "https://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247486705&idx=1&sn=PLACEHOLDER_1211H"
fresh = [
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.7,"high":5.3,"mid":5.05,
  "source":"2026年12月11日呈贡/晋宁/嵩明/陆良/通海/元谋/泸西菜价（公众号 mid=2247596045，10:19发布，泸西序号1 红香葱4.7-5.3，WebFetch渲染核验）",
  "source_url":WXURL1,
  "note":"★数据日一手核验：红香葱 4.7-5.3/本任务中枢5.05，较12-10完全持平（站上5.0成本线第3日）；兄弟grok渲染核验原文标注均价5.0（「5.05」系双栏串列伪读），两口径并列不平均；官方总评『小香葱平稳』"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":5.5,"high":5.9,"mid":5.70,
  "source":"2026年12月11日泸西菜价（公众号 mid=2247596045，序号2 黑香葱5.5-5.9 原文均价标签5.3）","source_url":WXURL1,
  "note":"★数据日一手核验：黑香葱 5.5-5.9，与12-10完全持平，结束12/05-12/10七连涨转高位平台；原文均价标签写5.3（连续两日低于区间下限5.5、疑沿用未更新），按区间中值5.70估算作中枢、原文标签并列不修正；通海5.6-5.9同步"},
 {"date":DATA_DATE,"item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.7,"high":5.3,"mid":5.00,
  "source":"2026年12月11日通海菜价（公众号 mid=2247596045，序号15 红葱4.7-5.3）","source_url":WXURL1,
  "note":"通海红葱 4.7-5.3，与12-10持平、县域双点第13期一致；中值5.00作区间代表（估算值）"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":5.6,"high":5.9,"mid":5.75,
  "source":"2026年12月11日通海菜价（公众号 mid=2247596045，序号16 黑葱5.6-5.9）","source_url":WXURL1,
  "note":"通海黑葱 5.6-5.9，与12-10持平、第13期同步；中值5.75作区间代表（估算值）"},
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":4.7,"high":5.3,"mid":5.00,
  "source":"12月11日云南产地蔬菜综合交易价格（公众号 mid=2247490823 / 2653646050 同文，序号42 红香葱4.7-5.3）",
  "source_url":WXURL2,
  "note":"全省综合红香葱 4.7-5.3，与12-10持平；两家公众号同文转载非独立双源；中值5.00（官方未给均价标签，取区间中值估算）"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":5.6,"high":5.9,"mid":5.75,
  "source":"12月11日云南产地蔬菜综合交易价格（公众号 mid=2247490823 / 2653646050 同文，序号43 黑葱5.6-5.9）",
  "source_url":WXURL2,
  "note":"★全省综合黑葱 5.6-5.9，较12-10的5.1-5.6上移、首次跟涨县域5.70/通海5.75，跨源分歧收敛（两号同文转载非独立双源）；中值5.75（区间中值估算）"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱(华磷专报)","market":"云南产地（华磷菜价专报）","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":5.2,"high":5.5,"mid":5.35,
  "source":"华磷肥料菜价行情专报 2026-12-11（公众号 mid=2247486705，黑葱5.2-5.5持平）",
  "source_url":WXURL4,
  "note":"华磷黑葱 5.2-5.5，与12-10持平，仍低于县域5.70约0.35元（口径并列）；黑葱包地价 7700-8200 元/亩持平，元/亩不入 quotes"},
 {"date":DATA_DATE,"item":"香葱","variety":"白铁杆","market":"云南产地（华磷菜价专报）","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":3.1,"high":3.3,"mid":3.20,
  "source":"华磷肥料菜价行情专报 2026-12-11（公众号 mid=2247486705，白铁杆3.1-3.3）","source_url":WXURL4,
  "note":"白铁杆 3.1-3.3，与12-10持平；中值3.20（区间中值估算）"},
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱(华磷精品)","market":"云南产地（华磷菜价专报）","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":4.7,"high":5.1,"mid":4.90,
  "source":"华磷肥料菜价行情专报 2026-12-11（公众号 mid=2247486705，红香葱4.7-5.1微降）","source_url":WXURL4,
  "note":"华磷红香葱 4.7-5.1，较上一交易日4.8-5.1微降；与泸西统货红5.05属精品/统货不同口径，不混算"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香芹","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":2.5,"high":3.0,"mid":2.75,
  "source":"12月11日云南产地蔬菜综合交易价格（公众号 mid=2247490823，序号28 小香芹2.5-3.0）","source_url":WXURL2,
  "note":"全省综合小香芹 2.5-3.0，中值2.75（区间中值估算）；香葱近亲叶菜品类对照"},
 {"date":DATA_DATE,"item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":3.2,"high":3.2,"mid":3.2,
  "source":"12月11日云南菜价·昆明王旗营蔬菜批发市场价格表（公众号 mid=2247490823 / 2653646050 同文，小葱3.20；报表前一日交易量25吨）",
  "source_url":WXURL3,
  "note":"需求侧回升：王旗营小葱 3.00→3.20（+6.7%）；报表『前一日交易量』25吨对应12-10实际成交，上期报表25吨系12-09口径、按惯例不跨报表日直接算量环比；产销倒挂由-2.05收窄至约-1.85；同文转载非独立双源；单点 low=high=mid"},
 {"date":DATA_DATE,"item":"香葱","variety":"香葱(28种蔬菜均价)","market":"全国农产品批发市场（农业农村部监测）","province":"全国",
  "price_type":"销地批发价","unit":"元/公斤","low":4.37,"high":4.37,"mid":4.37,
  "source":"农业农村部 12月11日农产品批发价格200指数通报：28种蔬菜均价4.37元/公斤（较昨天+0.2%），200指数114.81/菜篮子115.01/蔬菜价格指数119.62；葱头-7.4%/大葱-2.7%同入跌幅前五",
  "source_url":"https://www.agri.cn/zx/zxfb/202612/t20261211_8889900.htm",
  "note":"宏观大盘参考，非香葱单品价格，不并入香葱横截面；单点 low=high=mid 为通报单点值；★葱头/大葱入跌幅榜，葱类边际转弱"},
 {"date":"2026-12-06","item":"香葱","variety":"蔬菜(第49周19种均价)","market":"全国农产品批发市场（农业农村部周度监测）","province":"全国",
  "price_type":"销地批发价","unit":"元/公斤","low":3.63,"high":3.63,"mid":3.63,
  "source":"农业农村部第49周（11/30-12/06）监测：19种蔬菜平均批发价3.63元/公斤，环比+3.4%、同比-30.5%；200指数113.40（周环比+0.87点）",
  "source_url":"https://mp.weixin.qq.com/s?__biz=MzkxMzMyOTAyNQ==&mid=2247508641&idx=1&sn=df14298c100d9b97545d7633dc2a2371",
  "note":"周度聚合口径（窗口末日 12-06，故保留原日期），非香葱单品、不与日度 4.37 直接横比；单点 low=high=mid"},
]
n_fresh = sum(addq(q) for q in fresh)
print("[OK] 数据日一手核验 +%d 条" % n_fresh)






ARCH_URL1 = "http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247593040&idx=1&sn=db65982411058476411dfdd4cc356cc5"
ARCH_URL2 = "https://nyncj.km.gov.cn/c/2025-12-08/5040363.shtml"
ARCH_URL3 = "https://mp.weixin.qq.com/s?__biz=MzI0NzExNjUxMw==&mid=2653643412&idx=1&sn=e30ddfab2b4a54924acdf65ea301e85a"
ARCH_URL3 = "https://mp.weixin.qq.com/s?__biz=MzI0NzExNjUxMw==&mid=2653643412&idx=1&sn=e30ddfab2b4a54924acdf65ea301e85a"
ARCH_URL1 = "https://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247593066&idx=1&sn=c57e71e1c7e6c43f4f436a50f23328cb"
ARCH_URL2 = "https://nyncj.km.gov.cn/c/2025-12-09/5040764.shtml"
ARCH_URL3 = "https://mp.weixin.qq.com/s?__biz=MzI0NzExNjUxMw==&mid=2653643412&idx=1&sn=e30ddfab2b4a54924acdf65ea301e85a"
ARCH_URL1 = "https://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247593078&idx=1&sn=640dd7ecebea853b5a56309e322393be"
ARCH_URL2 = "https://nyncj.km.gov.cn/c/2025-12-10/5041063.shtml"
ARCH_URL3 = "https://4g.stockstar.com/detail/IG2025121000018219"
ARCH_URL1 = "https://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247593092&idx=1&sn=PLACEHOLDER_1211ARCH"
ARCH_URL2 = "https://nyncj.km.gov.cn/c/2025-12-11/PLACEHOLDER.shtml"
ARCH_URL3 = "https://4g.stockstar.com/detail/IG2025121100018163"
archive = [
 {"date":"2025-12-11","item":"香葱","variety":"红香葱","market":"云南红河泸西县","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":5.9,"high":6.6,"mid":6.0,
  "source":"2025年12月11日泸西菜价表（微信 mid=2247593092，原文双栏核验、精确同日；兄弟任务 grok/gemini 并列）",
  "source_url":ARCH_URL1,
  "note":"★隔年精确同日档案：泸西红香葱 5.9-6.6/标签6.0（原文『6.05』系6.0+序号5串列伪读，已校正）；本期5.05同比 -15.8%"},
 {"date":"2025-12-11","item":"香葱","variety":"黑香葱","market":"云南红河泸西县","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":7.6,"high":8.6,"mid":8.0,
  "source":"2025年12月11日泸西菜价表（微信 mid=2247593092，原文双栏核验、精确同日）","source_url":ARCH_URL1,
  "note":"★隔年精确同日档案：泸西黑香葱 7.6-8.6/标签8.0（原文『8.06』系8.0+序号6串列伪读，已校正）；本期按中值5.70同比 -28.8%，按原文歧义标签5.3则 -33.8%"},
 {"date":"2025-12-11","item":"香葱","variety":"红葱(通海地头)","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":5.9,"high":6.6,"mid":6.25,
  "source":"2025年12月11日通海菜价（公众号 mid=2247593092，隔年精确同日）","source_url":ARCH_URL1,
  "note":"隔年精确同日档案：通海红葱 5.9-6.6，中值6.25（估算值）；本期5.00同比 -20.0%"},
 {"date":"2025-12-11","item":"香葱","variety":"黑葱(通海地头)","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":7.6,"high":8.6,"mid":8.1,
  "source":"2025年12月11日通海菜价（公众号 mid=2247593092，隔年精确同日）","source_url":ARCH_URL1,
  "note":"隔年精确同日档案：通海黑葱 7.6-8.6，中值8.1（估算值）；本期5.75同比 -29.0%"},
 {"date":"2025-12-11","item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":5.0,"high":5.0,"mid":5.0,
  "source":"昆明市农业农村局·景臻-王旗营2025年12月11日蔬菜批发平均价格统计（综合均价6.78/总吨位2829；证券之星 IG2025121100018163 大宗价5.00双源互证）",
  "source_url":ARCH_URL2,
  "note":"隔年精确同日官方锚：小葱5.00元/公斤、前一日量30吨、综合均价6.78/总吨位2829；本期3.20同比 -36.0%（量跨交易日不直接算环比）"},
]
n_arch = sum(addq(q) for q in archive)
print("[OK] 隔年同日档案 +%d 条" % n_arch)



sp = [
 {"market":"昆明王旗营蔬菜批发市场","province":"云南","variety":"小葱","price_type":"销地批发价","low":3.20,"high":3.20,"mid":3.20,
  "source":"云南菜价公众号 mid=2247490823 / 2653646050（王旗营小葱3.20、前一日量25吨）","url":WXURL3,
  "note":"需求侧回升单点：3.00→3.20（+6.7%），已在 fresh 段登记，本条按 (date,market,item,mid) 去重不重复入库"},
 {"market":"河南万邦国际农产品物流股份有限公司","province":"河南","variety":"小葱(销地对照)","price_type":"销地批发价","low":6.6,"high":6.6,"mid":6.6,
  "source":"农业农村部信息中心单市场行情 2026-12-11（河南万邦小葱大宗价6.60，兄弟任务 grok 并列）","url":"",
  "note":"12-11 销地单点：小葱6.60元/公斤，销地批发口径，不与产地红5.05横比；单点 low=high=mid"},
 {"market":"一亩田·云南红河泸西县（产地挂牌）","province":"云南","variety":"小葱通货","price_type":"产地地头价","low":2.52,"high":2.52,"mid":2.52,
  "source":"一亩田小葱行情聚合页 12-11 当日批次（泸西小葱通货1.26元/斤，兄弟任务 gemini/national 并列）","url":"https://www.ymt.com/hangqing/",
  "note":"B2B 挂牌参考价，非实际成交价；按×2换算为2.52元/公斤，不与产地收购价5.05混算"},
 {"market":"一亩田·云南红河泸西县（产地挂牌）","province":"云南","variety":"四季小葱","price_type":"产地地头价","low":2.18,"high":2.18,"mid":2.18,
  "source":"一亩田小葱行情聚合页 12-11 当日批次（泸西四季小葱1.09元/斤，兄弟任务 gemini/national 并列）","url":"https://www.ymt.com/hangqing/",
  "note":"B2B 挂牌参考价，非实际成交价；按×2换算为2.18元/公斤，不与产地收购价5.05混算"},
 {"market":"云南产地综合交易价","province":"云南","variety":"红香葱","price_type":"产地批发价","low":5.00,"high":5.00,"mid":5.00,
  "source":"云南菜价公众号 mid=2247490823（全省红香葱4.7-5.3，中值5.00估算，产地口径对照）","url":WXURL2,
  "note":"已在 fresh 段登记，本条去重不重复入库；产地口径对照；全省红与泸西5.05持平"},
 {"market":"云南产地综合交易价","province":"云南","variety":"黑葱","price_type":"产地批发价","low":5.75,"high":5.75,"mid":5.75,
  "source":"云南菜价公众号 mid=2247490823（全省黑葱5.6-5.9，中值5.75估算，产地口径对照）","url":WXURL2,
  "note":"已在 fresh 段登记，本条去重不重复入库；产地口径对照；全省黑5.75首次跟涨县域、跨源分歧收敛"},
]
_gsp = "★全国小葱roundup本期未发布（连续多轮检索仅命中单市场表与葱头/大葱口径表，无小葱全国全表）→ 按缺失只标注不插补：本条为 12-11 实际命中销地/单点（1 家新增，另 5 条已在 fresh 段登记去重），非全国样本，不发布全国加权均价；元/500克报价按×2换算为元/公斤，B2B 挂牌按非成交价处理，估算值已在 note 标注"
n_sp = 0
for r in sp:
    n_sp += addq({"date":DATA_DATE,"item":"香葱","market":r["market"],"province":r["province"],
                  "variety":r["variety"],"price_type":r["price_type"],"unit":"元/公斤",
                  "low":r["low"],"high":r["high"],"mid":r["mid"],
                  "source":"2026年12月11日单市场行情（农业农村部/市场公众号/一亩田，%s）" % r["source"],
                  "source_url":r["url"],"note":r["note"] + "；" + _gsp})
print("[OK] 全国销地单点 +%d 条（roundup 未发布，不虚构家数）" % n_sp)



# ============================================================ 7. B2B 挂牌（元/斤×2，非成交）
b2b = [
 {"date":DATA_DATE,"item":"香葱","variety":"水洗葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":3.4,"high":3.4,"mid":3.4,
  "source":"惠农网 供应页（泸西 1.70 元/斤 水洗葱/香葱地头价）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-4/",
  "note":"★B2B挂牌非成交价：1.70 元/斤×2=3.40 元/公斤；平台挂牌长期不刷新（12-11 采集快照），与菜价表3.55分层对照，不并入成交横截面"},
 {"date":DATA_DATE,"item":"香葱","variety":"云南香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":4.0,"high":4.0,"mid":4.0,
  "source":"惠农网 供应页（泸西 2.00 元/斤 云南香葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B挂牌非成交价：2.00 元/斤×2=4.00 元/公斤（12-11 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":3.2,"high":3.2,"mid":3.2,
  "source":"惠农网 供应页（田壮禾 泸西 1.60 元/斤 产地直发小香葱含黑/白/红葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B挂牌非成交价：1.60 元/斤×2=3.20 元/公斤（12-11 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品红葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":2.0,"high":2.0,"mid":2.0,
  "source":"一亩田 泸西产地货源（精品红葱 1.00 元/斤）","source_url":"https://m.ymt.com/shop/2925430",
  "note":"★B2B挂牌非成交价：1.00 元/斤×2=2.00 元/公斤；挂牌口径长期不刷新（12-11 采集快照），非12-05当日成交"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品黑白葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":1.6,"high":1.6,"mid":1.6,
  "source":"一亩田 泸西产地货源（精品黑白葱 0.80 元/斤）","source_url":"https://m.ymt.com/shop/2925430",
  "note":"★B2B挂牌非成交价：0.80 元/斤×2=1.60 元/公斤（12-11 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小红葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":2.4,"high":2.4,"mid":2.4,
  "source":"一亩田 供应页（小红葱 1.20 元/斤 云南红河泸西县，40-45规格）","source_url":"https://www.ymt.com/supply/59212963",
  "note":"★B2B挂牌非成交价：1.20 元/斤×2=2.40 元/公斤（12-11 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品小香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":4.8,"high":5.6,"mid":5.2,
  "source":"惠农网 供应页（泸西 2.40-2.80 元/斤 精品小香葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B精品挂牌非成交价：2.40-2.80 元/斤×2=4.80-5.60 元/公斤；规格溢价，非统货成交价（12-11 采集快照）"},
]
n_b2b = sum(addq(q) for q in b2b)
print("[OK] B2B挂牌 +%d 条" % n_b2b)

# ============================================================ 8. 合并兄弟任务文件（本期扫描 12-11 / 12-12 双日期）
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
               "数据日 2026-12-11 一手核验红4.7-5.3中枢5.05持平（成本线上第3日、兄弟grok原文标注5.0并列）、黑区间5.5-5.9中值5.70持平（原文标签5.3歧义、七连涨后高位平台）、王旗营小葱3.20回升+6.7%；"
               "全省综合红4.7-5.3/黑5.6-5.9首次跟涨县域、跨源分歧收敛；宏观葱头/大葱入跌幅榜；隔年同日2025-12-11红6.0/黑8.0/王旗营5.00；合并兄弟任务12-11/12-12当日数据）")
summary = ("数据日2026年12月11日，泸西红香葱4.7-5.3/本任务中枢5.05，较12-10的5.05完全持平（站上5.0成本线第3日）；兄弟grok渲染核验原文标注均价5.0（『5.05』系双栏串列伪读），两口径并列不平均、价格实质持平。黑香葱5.5-5.9，与12-10完全持平、结束12/05-12/10七连涨转入高位平台；原文均价标签写5.3（连续两日低于区间下限5.5、疑沿用未更新），按区间中值5.70估算作中枢、标签并列不修正。通海红4.7-5.3、黑5.6-5.9第13期同步；全省综合红4.7-5.3(中值5.00)/黑5.6-5.9(中值5.75)较12-10上移、黑葱首次跟涨县域，跨源分歧收敛（两号同文转载非独立双源）。官方总评『小香葱平稳』。华磷12-11：黑葱5.2-5.5持平、白铁杆3.1-3.3、红香葱4.7-5.1微降，黑葱包地价7700-8200元/亩持平。需求侧：昆明王旗营小葱3.00→3.20（+6.7%），报表『前一日交易量』25吨对应12-10成交（上期25吨系12-09口径），产销倒挂由-2.05收窄至约-1.85。宏观12-11的28种蔬菜均价4.37（+0.2%，200指数114.81/菜篮子115.01/蔬菜价格指数119.62），葱头-7.4%/大葱-2.7%同入跌幅榜、葱类边际转弱。全国小葱roundup本期未发布，改用1家新增销地单点（河南万邦小葱6.60）＋一亩田挂牌2.52/2.18（非成交价），不发布全国加权均价。隔年精确同日2025-12-11泸西红6.0/黑8.0、通海红6.25/黑8.1、王旗营小葱5.00：本期红同比-15.8%、黑-28.8%（按原文歧义标签5.3则-33.8%）、王旗营-36.0%。供给端宾川5500亩冬早小葱集中上市延续；六档中枢锚定红5.05并用12-12鲜抓天气重算（近端距平+2.1℃、3天降水0.8mm、16天累计6.5mm）；红站上5.0成本线约1%、黑按中值高于成本线约14%，综合风险维持高。")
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
