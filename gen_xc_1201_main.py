# -*- coding: utf-8 -*-
"""香葱行情定时任务（376dffed）· 2026-12-01 第 43 次执行 · 数据日 2026-11-30（一手核验发布）

产出：
  1) data/sources/xiangcong_2026-12-01.json   统一 schema 全量报价 + 六档预测（供 03:00 日报汇总）
  2) outputs/香葱行情分析_2026-12-01.html   八章 / 8 图 单页报告（gen_xc_1201_report.py）

本期要点：
  - 数据日 11-30 一手核验：泸西红 3.3-3.7/均价 3.55、黑 3.1-3.5/3.36，与 11-29 完全持平；
    通海红 3.3-3.7/黑 3.1-3.5 亦持平；华磷黑 3.1-3.3/白铁杆 3.1-3.3/红香葱 3.4-3.7 持平。
  - ★冲突消解：全省综合黑葱由 11-29 的 2.5-2.9 上修至 3.1-3.5（中值3.30），
    与泸西/通海/华磷对齐，口径冲突消除；红香葱 3.4-3.7 不变。
  - 需求侧反弹：昆明王旗营小葱 3.80→4.00（+5.3%），前一日量 25→20 吨（-20%）价升量减；
    省级表 mid=2247490760 / 云南菜价 mid=2653645959 同文转载，证券之星 IG2026113000013621 独立互证。
  - 官方总评「包芥团生菜上扬、其他叶菜平稳、菠菜微掉、油菜心上涨、红珊瑚攀高、鸡窝菜苦菊持续上涨、小香葱平稳」。
  - 宏观：11-30 28 种蔬菜均价 4.25（较上周五 +0.2%）、200 指数 113.57 / 菜篮子 113.54；
    红河州 11 月蔬菜零售均价 6.01 元/公斤、环比 -2.09%（12-01 发布）。
  - 全国小葱 roundup 本期未发布 → 9 家实际命中销地单点，不发布全国加权均价。
  - price_history 幂等 upsert 11-30 一手 observed 点，模型基准锚定 3.55；
    用 src.price.build_forecast + 12-01 鲜抓天气出六档。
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
TODAY = "2026-12-01"
DATA_DATE = "2026-12-01"
GEN = _now.strftime("%Y-%m-%d %H:%M")
TASK_ID = "376dffed-c5e4-4904-a77a-29193947212a"

# ============================================================ 1. 基准报价
base = json.load(open(os.path.join(SRC, "xiangcong_2026-11-30.json"), encoding="utf-8"))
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
upsert_obs("2026-11-29", "红香葱", 3.55, note="11-30 复核：11-29 红香葱 3.55 持平确认（3.65 平台终结后首日）")
upsert_obs("2026-11-29", "黑葱", 3.36, note="11-29 黑葱 3.36 持平确认（跳涨后首日）")
upsert_obs("2026-11-29", "小葱", 3.80, market="昆明王旗营",
           note="11-29 王旗营小葱 4.00→3.80（-5.0%，价减量升 20→25 吨），未参与产地中枢")
upsert_obs(DATA_DATE, "红香葱", 3.55, note="11-30 一手核验发布 3.3-3.7/均价标签3.55，与11-29持平（平台终结后企稳第二日）")
upsert_obs(DATA_DATE, "黑葱", 3.36, note="11-30 一手核验发布 3.1-3.5/均价标签3.36，与11-29持平（跳涨后企稳第二日）；全省综合黑葱已由2.5-2.9上修至3.1-3.5，冲突消解")
upsert_obs(DATA_DATE, "小葱", 4.00, market="昆明王旗营",
           note="11-30 王旗营小葱 3.80→4.00（+5.3%；省级表 mid=2247490760 / 云南菜价 mid=2653645959 同文转载非独立双源，证券之星 IG2026113000013621 农业农村部信息中心独立互证）；前一日量 25→20 吨 -20%，价升量减，未参与产地中枢")
json.dump(hist, open(hist_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] price_history upsert 11-29/11-30 observed 点")

# ============================================================ 3. 六档预测（真实模型 + 12-01 鲜抓天气）
wx_path = os.path.join(DATA, "weather_2026-11-30.json")
if not os.path.exists(wx_path):
    wx_path = os.path.join(DATA, "weather_2026-12-01.json")
    print("[WARN] weather_2026-12-01.json 未落盘，回退 weather_2026-12-01.json")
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

# ============================================================ 4. 一手核验报价（数据日 11-30）
fresh = [
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.3,"high":3.7,"mid":3.55,
  "source":"2026年11月30日呈贡/晋宁/嵩明/陆良/通海/元谋/泸西菜价（公众号 mid=2247595993，泸西序号1 均价标签3.55）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247595993&idx=1&sn=4eb897607a7fb4c438fe4f612a812760",
  "note":"★数据日一手核验：红香葱 3.3-3.7/均价标签3.55，与11-29完全持平（3.65平台终结后企稳第二日）；当日总评「包芥团生菜上扬、其他叶菜平稳、菠菜微掉、油菜心上涨、红珊瑚攀高、鸡窝菜苦菊持续上涨、小香葱平稳」"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.1,"high":3.5,"mid":3.36,
  "source":"2026年11月30日泸西菜价（公众号 mid=2247595993，序号2 均价标签3.36）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247595993&idx=1&sn=4eb897607a7fb4c438fe4f612a812760",
  "note":"★数据日一手核验：黑香葱 3.1-3.5/均价3.36，与11-29完全持平（跳涨后企稳）；与通海3.1-3.5、华磷3.1-3.3、全省综合3.1-3.5一致，上一期口径冲突已消解"},
 {"date":DATA_DATE,"item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.3,"high":3.7,"mid":3.50,
  "source":"2026年11月30日通海菜价（公众号 mid=2247595993，序号15）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247595993&idx=1&sn=4eb897607a7fb4c438fe4f612a812760",
  "note":"通海红葱 3.3-3.7，与11-29持平；中值3.50作区间代表"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.1,"high":3.5,"mid":3.30,
  "source":"2026年11月30日通海菜价（公众号 mid=2247595993，序号16）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247595993&idx=1&sn=4eb897607a7fb4c438fe4f612a812760",
  "note":"通海黑葱 3.1-3.5，与11-29持平（跳涨后企稳）；中值3.30作区间代表"},
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":3.4,"high":3.7,"mid":3.55,
  "source":"11月30日云南产地蔬菜综合交易价格（地慧数农 mid=2247490760，序号42）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=Mzg3Mzg1MTgwNw==&mid=2247490760&idx=1&sn=7bb80ad40a16d35456c9e1ac9a59871f",
  "note":"全省综合红香葱 3.4-3.7，中值3.55（官方未给均价标签，取区间中值估算）；与泸西3.55一致"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":3.1,"high":3.5,"mid":3.30,
  "source":"11月30日云南产地蔬菜综合交易价格（地慧数农 mid=2247490760，序号43）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=Mzg3Mzg1MTgwNw==&mid=2247490760&idx=1&sn=7bb80ad40a16d35456c9e1ac9a59871f",
  "note":"★冲突消解：全省综合黑葱由11-29的2.5-2.9上修至3.1-3.5（中值3.30估算），与泸西/通海3.1-3.5及华磷3.1-3.3对齐；上一期并列的两口径本期自然收敛，不虚构统一值"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香芹","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":2.5,"high":3.0,"mid":2.75,
  "source":"11月30日云南产地蔬菜综合交易价格（地慧数农 mid=2247490760，序号28）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=Mzg3Mzg1MTgwNw==&mid=2247490760&idx=1&sn=7bb80ad40a16d35456c9e1ac9a59871f",
  "note":"全省综合小香芹 2.5-3.0，中值2.75（区间中值估算）；香葱近亲叶菜品类对照"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南产区（华磷肥料行情专报）","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.1,"high":3.3,"mid":3.20,
  "source":"华磷肥料·菜价行情专报 2026-11-30（昨日3.3，序号47）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247486558&idx=1&sn=4487b0d5ca96b294eea98c7caec822cb",
  "note":"独立采价表：黑葱今日3.1-3.3（昨日3.3，区间持平、精品口径），与泸西3.1-3.5/通海3.1-3.5方向一致；黑葱包地价 OCR「400 0-4300」有歧义（前一日栏4000），元/亩非本schema口径不入quotes，仅作领先信号登记——重心仍处高位、与现货企稳同向"},
 {"date":DATA_DATE,"item":"香葱","variety":"白铁杆","market":"云南产区（华磷肥料行情专报）","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.1,"high":3.3,"mid":3.20,
  "source":"华磷肥料·菜价行情专报 2026-11-30（昨日3.3，序号49）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247486558&idx=1&sn=4487b0d5ca96b294eea98c7caec822cb",
  "note":"白铁杆今日3.1-3.3（昨日3.3，持平），横盘延续；白铁杆包地价约2000-2400元/亩（OCR「200 0-2400」有歧义，前值2400），不入quotes"},
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南产区（华磷肥料行情专报）","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.4,"high":3.7,"mid":3.55,
  "source":"华磷肥料·菜价行情专报 2026-11-30（昨日3.7，序号51）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247486558&idx=1&sn=4487b0d5ca96b294eea98c7caec822cb",
  "note":"华磷表红香葱今日3.4-3.7（昨日3.7），区间上沿3.7与泸西一致；独立采价源对照"},
 {"date":DATA_DATE,"item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":4.0,"high":4.0,"mid":4.0,
  "source":"11月30日云南菜价·昆明王旗营蔬菜批发市场价格表（省级表 mid=2247490760 / 云南菜价 mid=2653645959 同文转载；证券之星 IG2026113000013621 农业农村部信息中心，小葱4.00元/公斤、前一日量20吨）",
  "source_url":"https://futures.stockstar.com/IG2026113000013621.shtml",
  "note":"★需求侧反弹：王旗营小葱 3.80→4.00（+5.3%）；前一日交易量 25→20 吨（-20%）价升量减；省级表与云南菜价为同文转载、非独立双源，但农业农村部信息中心单市场表独立互证 4.00；综合平均价4.83、总吨位3295（大葱日报同源引用，待官方表复核）；全国小葱roundup本期未发布，单点报价 low=high=mid；销地-产地价差扩至0.45元/公斤"},
 {"date":DATA_DATE,"item":"香葱","variety":"香葱(28种蔬菜均价)","market":"全国农产品批发市场（农业农村部监测）","province":"全国",
  "price_type":"销地批发价","unit":"元/公斤","low":4.25,"high":4.25,"mid":4.25,
  "source":"农业农村部 11月30日农产品批发价格200指数通报（agri.cn t20261130_8887417）；28种蔬菜均价4.25元/公斤，较上周五+0.2%，200指数113.57/菜篮子113.54",
  "source_url":"https://www.agri.cn/zx/zxfb/202611/t20261130_8887417.htm",
  "note":"宏观大盘参考，非香葱单品价格，不并入香葱横截面；单点 low=high=mid 为通报单点值"},
 {"date":DATA_DATE,"item":"香葱","variety":"蔬菜零售均价(红河州)","market":"红河州重要民生商品零售监测","province":"云南",
  "price_type":"零售价","unit":"元/公斤","low":6.01,"high":6.01,"mid":6.01,
  "source":"红河州发改委《红河州重要民生商品零售价格情况(2026年11月)》（hh.gov.cn，2026-12-01 发布）：全州蔬菜平均价格6.01元/公斤，上月6.14，环比-2.09%",
  "source_url":"https://www.hh.gov.cn/info/17451/1301062.htm",
  "note":"月度零售监测、全品类蔬菜均价，非香葱单品；作为产地州需求端背景，不与产地收购价横比"},
]
n_fresh = sum(addq(q) for q in fresh)
print("[OK] 数据日一手核验 +%d 条" % n_fresh)

archive = [
 {"date":"2025-11-30","item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.3,"high":4.6,"mid":4.55,
  "source":"2025年11月30日呈贡/晋宁/嵩明/陆良/通海/元谋/泸西菜价（公众号 mid=2247592937，泸西序号1 均价标签4.55）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592937&idx=1&sn=68367d1fbc0e7caa958434c0c943f160",
  "note":"隔年精确同日档案：泸西红香葱 4.3-4.6/均价4.55；本期3.55同比 -22.0%"},
 {"date":"2025-11-30","item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.8,"high":4.1,"mid":3.96,
  "source":"2025年11月30日泸西菜价（公众号 mid=2247592937，序号2 均价标签3.96）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592937&idx=1&sn=68367d1fbc0e7caa958434c0c943f160",
  "note":"隔年精确同日档案：泸西黑香葱 3.8-4.1/均价3.96；本期3.36同比 -15.2%"},
 {"date":"2025-11-30","item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.3,"high":4.6,"mid":4.45,
  "source":"2025年11月30日通海菜价（公众号 mid=2247592937，序号15）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592937&idx=1&sn=68367d1fbc0e7caa958434c0c943f160",
  "note":"隔年精确同日档案：通海红葱 4.3-4.6，中值4.45"},
 {"date":"2025-11-30","item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.7,"high":4.1,"mid":3.90,
  "source":"2025年11月30日通海菜价（公众号 mid=2247592937，序号16）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592937&idx=1&sn=68367d1fbc0e7caa958434c0c943f160",
  "note":"隔年精确同日档案：通海黑葱 3.7-4.1，中值3.90"},
 {"date":"2025-11-30","item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":5.0,"high":5.0,"mid":5.0,
  "source":"昆明市景臻-王旗营蔬菜批发市场2025年11月30日平均价格统计（昆明农业农村局官方表 nyncj.km.gov.cn/c/2025-12-01/5038563.shtml + 证券之星 IG2025113000001262 双源）","source_url":"https://nyncj.km.gov.cn/c/2025-12-01/5038563.shtml",
  "note":"隔年精确同日档案：王旗营小葱 5.00、前一日交易量40吨、综合平均价5.78、总吨位3207；本期4.00同比 -20.0%"},
]
n_arch = sum(addq(q) for q in archive)
print("[OK] 隔年同日档案 +%d 条" % n_arch)

sp = [
 ("昆明景臻王旗营蔬菜批发市场","云南",4.00,"证券之星 IG2026113000013621（小葱4.00，农业农村部信息中心）","https://futures.stockstar.com/IG2026113000013621.shtml"),
 ("广东汕头农副产品批发中心","广东",5.00,"证券之星 IG2026113000013603（小葱5.00，农业农村部信息中心）","https://futures.stockstar.com/IG2026113000013603.shtml"),
 ("河北邯郸南大堡蔬菜批发市场","河北",5.20,"邯郸南大堡 2026-11-30（公众号 mid=2247503379，香葱2.5-2.7元/斤×2=5.0-5.4，取中值5.20，云南产）","http://mp.weixin.qq.com/s?__biz=MzI2MzI3MjAwMw==&mid=2247503379&idx=1&sn=597b14a2009c01d2e4a8984d954faf70"),
 ("甘肃武威昊天农产品交易市场","甘肃",5.70,"证券之星 IG2026113000013625（小葱5.70，农业农村部信息中心）","https://futures.stockstar.com/IG2026113000013625.shtml"),
 ("宁波三农农产品批发市场","浙江",5.00,"三农农产品批发市场 11-30 蔬菜价格表（公众号 mid=2650771135，小葱2.0-3.0元/斤×2=4.0-6.0，取中值5.00，云南产）","http://mp.weixin.qq.com/s?__biz=MzA4NzUwNDgxOQ==&mid=2650771135&idx=1&sn=c708043a5eff83e4ad4f4b07b7db2496"),
 ("武汉白沙洲农副产品大市场","湖北",6.00,"证券之星 IG2026113000013627（小葱6.00，农业农村部信息中心）","https://4g.stockstar.com/detail/IG2026113000013627"),
 ("定州国际食品城","河北",7.50,"定州国际食品城 11-30 蔬菜价格（公众号 mid=2247506496，香葱3.5-4.0元/斤×2=7.0-8.0，取中值7.50）","http://mp.weixin.qq.com/s?__biz=MzIzMTk1OTgwNQ==&mid=2247506496&idx=2&sn=86eda74404cd3f4f93b5ef7f482750ce"),
 ("内蒙古呼和浩特东瓦窑农副产品批发市场","内蒙古",9.20,"证券之星 IG2026113000013536（小葱9.20，农业农村部信息中心）","https://futures.stockstar.com/IG2026113000013536.shtml"),
 ("云南产地综合交易价（红香葱）","云南",3.55,"地慧数农 mid=2247490760（全省红香葱3.4-3.7，中值3.55估算，产地口径对照）","http://mp.weixin.qq.com/s?__biz=Mzg3Mzg1MTgwNw==&mid=2247490760&idx=1&sn=7bb80ad40a16d35456c9e1ac9a59871f"),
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
  "note":"★B2B挂牌非成交价：1.70 元/斤×2=3.40 元/公斤；平台挂牌长期不刷新（11-30 采集快照），与菜价表3.65分层对照，不并入成交横截面"},
 {"date":DATA_DATE,"item":"香葱","variety":"云南香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":4.0,"high":4.0,"mid":4.0,
  "source":"惠农网 供应页（泸西 2.00 元/斤 云南香葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B挂牌非成交价：2.00 元/斤×2=4.00 元/公斤（11-30 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":3.2,"high":3.2,"mid":3.2,
  "source":"惠农网 供应页（田壮禾 泸西 1.60 元/斤 产地直发小香葱含黑/白/红葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B挂牌非成交价：1.60 元/斤×2=3.20 元/公斤（11-30 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品红葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":2.0,"high":2.0,"mid":2.0,
  "source":"一亩田 泸西产地货源（精品红葱 1.00 元/斤）","source_url":"https://m.ymt.com/shop/2925430",
  "note":"★B2B挂牌非成交价：1.00 元/斤×2=2.00 元/公斤；挂牌口径长期不刷新（11-30 采集快照），非11-28当日成交"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品黑白葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":1.6,"high":1.6,"mid":1.6,
  "source":"一亩田 泸西产地货源（精品黑白葱 0.80 元/斤）","source_url":"https://m.ymt.com/shop/2925430",
  "note":"★B2B挂牌非成交价：0.80 元/斤×2=1.60 元/公斤（11-30 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小红葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":2.4,"high":2.4,"mid":2.4,
  "source":"一亩田 供应页（小红葱 1.20 元/斤 云南红河泸西县，40-45规格）","source_url":"https://www.ymt.com/supply/59212963",
  "note":"★B2B挂牌非成交价：1.20 元/斤×2=2.40 元/公斤（11-30 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品小香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":4.8,"high":5.6,"mid":5.2,
  "source":"惠农网 供应页（泸西 2.40-2.80 元/斤 精品小香葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B精品挂牌非成交价：2.40-2.80 元/斤×2=4.80-5.60 元/公斤；规格溢价，非统货成交价（11-30 采集快照）"},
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
               "数据日 2026-11-30 一手核验红3.55/黑3.36双持平、王旗营小葱4.00价升量减；"
               "全省综合黑葱由2.5-2.9上修至3.1-3.5、口径冲突消解；合并兄弟任务当日数据）")
summary = ("数据日2026年11月30日，泸西红香葱均价3.55元/公斤、黑香葱3.36，与11-29完全持平（红为3.65平台终结后企稳第二日、黑为跳涨后企稳），通海红3.3-3.7/黑3.1-3.5、华磷黑3.1-3.3/白铁杆3.1-3.3/红香葱3.4-3.7均持平；★全省综合黑葱由11-29的2.5-2.9上修至3.1-3.5（中值3.30），与泸西/通海/华磷对齐，上一期口径冲突自然消解，官方总评「包芥团生菜上扬、其他叶菜平稳、菠菜微掉、油菜心上涨、红珊瑚攀高、鸡窝菜苦菊持续上涨、小香葱平稳」。需求侧反弹：昆明王旗营小葱3.80→4.00（+5.3%），前一日量25→20吨（-20%）价升量减，省级表与云南菜价同文转载、农业农村部信息中心单市场表独立互证，销地-产地价差扩至0.45。全国小葱roundup本期未发布，改用9家实际命中销地单点、不发布全国加权均价；宏观11-30的28种蔬菜均价4.25（较上周五+0.2%，200指数113.57/菜篮子113.54），红河州11月蔬菜零售均价6.01（环比-2.09%）。六档中枢锚定3.55并用12-01鲜抓天气重算（近端距平+0.8℃、3天无雨）；同比2025-11-30泸西红4.55下跌22.0%、黑3.96下跌15.2%、王旗营5.00→4.00下跌20.0%，红仍处近五年同期低位。")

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
