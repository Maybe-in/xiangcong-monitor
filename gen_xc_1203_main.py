# -*- coding: utf-8 -*-
"""香葱行情定时任务（376dffed）· 2026-12-03 第 45 次执行 · 数据日 2026-12-02（一手核验发布）

产出：
  1) data/sources/xiangcong_2026-12-03.json   统一 schema 全量报价 + 六档预测（供 03:00 日报汇总）
  2) outputs/香葱行情分析_2026-12-03.html   八章 / 8 图 单页报告（gen_xc_1203_report.py）

本期要点：
  - 数据日 12-02 一手核验：泸西红 3.3-3.7/均价 3.55 与 12-01 持平（平台终结后企稳第四日）；
    ★黑 3.1-3.5/3.36 → 3.3-3.7/均价 3.56（+6.0%，二次跳涨），官方总评明确「黑香葱小涨」。
    通海红 3.3-3.7 持平、黑 3.1-3.5→3.3-3.7 同步上移；全省综合红 3.4-3.7 持平、
    黑 3.1-3.5→3.3-3.7（中值 3.30→3.50），口径与泸西/通海一致。
  - ★需求侧回落：昆明王旗营小葱 4.50→3.80（-15.6%，结束两连升）；12-02 报表
    「前一日交易量」35 吨对应 12-01 实际成交，与 previously 引用的 60 吨（11-30 口径）
    非同一交易日、不直接算量环比；省级表 mid=2653645978 / 地慧数农 mid=2247490770
    同文转载、非独立双源；销地-产地价差由 0.95 收窄至 0.25。
  - 华磷肥料专报 12-02 恢复刷新：黑葱 3.3-3.6（昨 3.5）、白铁杆 3.1-3.3（昨 3.3）、
    红香葱 3.7-4.0（昨 4.0，精品口径）；黑葱包地价 4500-5000 元/亩（昨 4700）继续高位。
  - 宏观：12-02 28 种蔬菜均价 4.26（日环比 -1.4%，结束六连涨）、200 指数 113.46 /
    菜篮子 113.45 / 蔬菜价格指数 -0.21（agri.cn t20261202_8887944）。
  - ★隔年精确同日 2025-12-02：泸西红 4.55/黑 5.56、通海红 4.45/黑 5.50、
    王旗营小葱 4.00/35吨/综合均价5.76/总吨位2672；本期红同比 -22.0%、黑 -36.0%、
    王旗营 -5.0%（同比跌幅显著收窄，仍为负）。
  - 全国小葱 roundup 本期未发布 → 多家实际命中销地单点，不发布全国加权均价。
  - 供给端定性：宾川县宾居镇 5500 亩冬早小葱 12 月集中上市，日发货 10 吨以上
    （成都/重庆/西安 + 昆明出口印尼越南），云南小葱供应增量对近端价格形成压制。
  - price_history 幂等 upsert 12-02 observed 点（红 3.55 / 黑 3.56 / 王旗营 3.80）；
    用 src.price.build_forecast + 12-03 鲜抓天气出六档。
  - 合并兄弟任务当日文件（12-02 / 12-03 双日期扫描，按 (date,market,item,round(mid,2)) 去重）。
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
TODAY = "2026-12-03"
DATA_DATE = "2026-12-02"
GEN = _now.strftime("%Y-%m-%d %H:%M")
TASK_ID = "376dffed-c5e4-4904-a77a-29193947212a"

# ============================================================ 1. 基准报价
base = json.load(open(os.path.join(SRC, "xiangcong_2026-12-02.json"), encoding="utf-8"))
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
upsert_obs(DATA_DATE, "红香葱", 3.55, note="12-02 一手核验 3.3-3.7/均价标签3.55，与12-01持平（平台终结后企稳第四日）")
upsert_obs(DATA_DATE, "黑葱", 3.56, note="12-02 一手核验 3.3-3.7/均价标签3.56，较12-01的3.36上涨5.95%（二次跳涨），官方总评『黑香葱小涨』；全省综合黑葱3.3-3.7同步上移")
upsert_obs(DATA_DATE, "小葱", 3.80, market="昆明王旗营",
           note="12-02 王旗营小葱 4.50→3.80（-15.6%，结束两连升）；省级表 mid=2653645978 / 地慧数农 mid=2247490770 同文转载非独立双源；报表「前一日交易量」35吨为12-01实际成交（上期60吨系11-30口径，不同交易日不直接算量环比），未参与产地中枢")
json.dump(hist, open(hist_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] price_history 幂等 upsert 12-02 observed 点")

# ============================================================ 3. 六档预测（真实模型 + 12-02 鲜抓天气）
wx_path = os.path.join(DATA, "weather_2026-12-03.json")
if not os.path.exists(wx_path):
    wx_path = os.path.join(DATA, "weather_2026-12-02.json")
    print("[WARN] weather_2026-12-03.json 未落盘，回退 weather_2026-12-02.json")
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
WXURL1 = "http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247596000&idx=1&sn=b0ede788dd4f42e33a8b88b0425510b0"
WXURL2 = "http://mp.weixin.qq.com/s?__biz=MzI0NzExNjUxMw==&mid=2653645978&idx=1&sn=8f4d08b3612139ef784c8e25796db775"
WXURL3 = "http://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247486586&idx=1&sn=451b1ccdc0387193c36db18b301fb4e9"
fresh = [
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.3,"high":3.7,"mid":3.55,
  "source":"2026年12月2日呈贡/晋宁/嵩明/陆良/通海/元谋/泸西菜价（公众号 mid=2247596000，泸西序号1 均价标签3.55）",
  "source_url":WXURL1,
  "note":"★数据日一手核验：红香葱 3.3-3.7/均价标签3.55，与12-01完全持平（3.65平台终结后企稳第四日）；当日总评「黄白奶白微掉、大利油麦平稳、油菜心下滑、香菜涨1元、花菜平稳、豆类高位微掉、黑香葱小涨」"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.3,"high":3.7,"mid":3.56,
  "source":"2026年12月2日泸西菜价（公众号 mid=2247596000，序号2 均价标签3.56）","source_url":WXURL1,
  "note":"★数据日头号变化：黑香葱 3.1-3.5/均价3.36 → 3.3-3.7/均价3.56（+6.0%，二次跳涨），官方总评『黑香葱小涨』印证；与通海3.3-3.7、全省综合3.3-3.7一致，口径无分歧"},
 {"date":DATA_DATE,"item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.3,"high":3.7,"mid":3.50,
  "source":"2026年12月2日通海菜价（公众号 mid=2247596000，序号15）","source_url":WXURL1,
  "note":"通海红葱 3.3-3.7，与12-01持平；中值3.50作区间代表（估算值）"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.3,"high":3.7,"mid":3.50,
  "source":"2026年12月2日通海菜价（公众号 mid=2247596000，序号16）","source_url":WXURL1,
  "note":"通海黑葱 3.1-3.5 → 3.3-3.7，与泸西黑葱二次跳涨同步上移；中值3.50作区间代表（估算值）"},
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":3.4,"high":3.7,"mid":3.55,
  "source":"12月2日云南产地蔬菜综合交易价格（云南菜价公众号 mid=2653645978 / 地慧数农 mid=2247490770 同批，序号42）",
  "source_url":WXURL2,
  "note":"全省综合红香葱 3.4-3.7，中值3.55（官方未给均价标签，取区间中值估算）；与12-01持平、与泸西3.55一致"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":3.3,"high":3.7,"mid":3.50,
  "source":"12月2日云南产地蔬菜综合交易价格（云南菜价公众号 mid=2653645978 / 地慧数农 mid=2247490770 同批，序号43）",
  "source_url":WXURL2,
  "note":"全省综合黑葱 3.1-3.5 → 3.3-3.7（中值3.30→3.50估算，+6.1%），与泸西/通海对齐，口径无分歧连续第三日"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香芹","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":2.5,"high":3.0,"mid":2.75,
  "source":"12月2日云南产地蔬菜综合交易价格（云南菜价公众号 mid=2653645978，序号28）","source_url":WXURL2,
  "note":"全省综合小香芹 2.5-3.0，中值2.75（区间中值估算）；香葱近亲叶菜品类对照"},
 {"date":DATA_DATE,"item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":3.8,"high":3.8,"mid":3.8,
  "source":"12月2日云南菜价·昆明王旗营蔬菜批发市场价格表（省级表 mid=2653645978 / 地慧数农 mid=2247490770 同文转载；小葱3.8元/公斤、前一日交易量35吨）",
  "source_url":WXURL2,
  "note":"★需求侧回落：王旗营小葱 4.50→3.80（-15.6%，结束两连升）；报表「前一日交易量」35吨为12-01实际成交，上期引用的60吨系11-30口径、两者非同一交易日不直接算量环比；省级表与地慧数农为同文转载非独立双源；综合平均价/总吨位本期报表未完整披露、按缺失不插补；销地-产地价差由0.95收窄至0.25；单点 low=high=mid"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南产区（华磷肥料菜价行情专报）","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.3,"high":3.6,"mid":3.45,
  "source":"华磷肥料菜价行情专报 2026-12-02（公众号 mid=2247486586，序号47 今日3.3-3.6/昨3.5）","source_url":WXURL3,
  "note":"★12-02 恢复刷新：黑葱今日3.3-3.6（昨3.5），区间中值3.45估算；精品口径略低于泸西均价3.56；另载黑葱包地价4500-5000元/亩（昨4700），元/亩非本schema口径不入 quotes，仅作领先信号登记"},
 {"date":DATA_DATE,"item":"香葱","variety":"白铁杆","market":"云南产区（华磷肥料菜价行情专报）","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.1,"high":3.3,"mid":3.2,
  "source":"华磷肥料菜价行情专报 2026-12-02（公众号 mid=2247486586，序号49 今日3.1-3.3/昨3.3）","source_url":WXURL3,
  "note":"白铁杆今日3.1-3.3（昨3.3），区间中值3.20估算；香葱近亲品类；另载白铁杆包地价2700-3000元/亩（元/亩非本schema口径，不入 quotes）"},
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南产区（华磷肥料菜价行情专报）","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.7,"high":4.0,"mid":3.85,
  "source":"华磷肥料菜价行情专报 2026-12-02（公众号 mid=2247486586，序号51 今日3.7-4.0/昨4.0）","source_url":WXURL3,
  "note":"华磷表红香葱今日3.7-4.0（昨4.0），区间中值3.85估算；精品口径高于泸西统货3.55，并列登记不混算"},
 {"date":DATA_DATE,"item":"香葱","variety":"香葱(28种蔬菜均价)","market":"全国农产品批发市场（农业农村部监测）","province":"全国",
  "price_type":"销地批发价","unit":"元/公斤","low":4.26,"high":4.26,"mid":4.26,
  "source":"农业农村部 12月2日农产品批发价格200指数通报（agri.cn t20261202_8887944）：28种蔬菜均价4.26元/公斤（-1.4%）、200指数113.46/菜篮子113.45/蔬菜价格指数-0.21",
  "source_url":"https://www.agri.cn/zx/zxfb/202612/t20261202_8887944.htm",
  "note":"宏观大盘参考，非香葱单品价格，不并入香葱横截面；单点 low=high=mid 为通报单点值；结束六连涨，日环比-1.4%"},
]
n_fresh = sum(addq(q) for q in fresh)
print("[OK] 数据日一手核验 +%d 条" % n_fresh)


archive = [
 {"date":"2025-12-02","item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.3,"high":4.6,"mid":4.55,
  "source":"2025年12月2日呈贡/晋宁/嵩明/陆良/通海/元谋/泸西菜价（公众号 mid=2247592963，泸西序号1 均价标签4.55）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592963&idx=1&sn=8ec2ac92772a6350f4dc387b5d9eca27",
  "note":"隔年精确同日档案：泸西红香葱 4.3-4.6/均价4.55；本期3.55同比 -22.0%"},
 {"date":"2025-12-02","item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":5.1,"high":5.9,"mid":5.56,
  "source":"2025年12月2日泸西菜价（公众号 mid=2247592963，序号2 均价标签5.56）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592963&idx=1&sn=8ec2ac92772a6350f4dc387b5d9eca27",
  "note":"隔年精确同日档案：泸西黑香葱 5.1-5.9/均价5.56（去年高位）；本期3.56同比 -36.0%，黑葱同比跌幅显著扩大"},
 {"date":"2025-12-02","item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.3,"high":4.6,"mid":4.45,
  "source":"2025年12月2日通海菜价（公众号 mid=2247592963，序号15）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592963&idx=1&sn=8ec2ac92772a6350f4dc387b5d9eca27",
  "note":"隔年精确同日档案：通海红葱 4.3-4.6，中值4.45（估算值）"},
 {"date":"2025-12-02","item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":5.1,"high":5.9,"mid":5.50,
  "source":"2025年12月2日通海菜价（公众号 mid=2247592963，序号16 5.1-5.9）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592963&idx=1&sn=8ec2ac92772a6350f4dc387b5d9eca27",
  "note":"隔年精确同日档案：通海黑葱 5.1-5.9，中值5.50（估算值）"},
 {"date":"2025-12-02","item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":4.0,"high":4.0,"mid":4.0,
  "source":"昆明市景臻-王旗营蔬菜批发市场2025年12月2日平均价格统计（昆明农业农村局官方表 nyncj.km.gov.cn/c/2025-12-02/5039070.shtml + 证券之星 IG2025120200016322 双源）",
  "source_url":"https://nyncj.km.gov.cn/c/2025-12-02/5039070.shtml",
  "note":"隔年精确同日档案：王旗营小葱 4.00、前一日交易量35吨、综合平均价5.76、总吨位2672；本期3.80同比 -5.0%（跌幅较上期+12.5%明显收窄但仍为负）"},
]
n_arch = sum(addq(q) for q in archive)
print("[OK] 隔年同日档案 +%d 条" % n_arch)


sp = [
 ("昆明景臻王旗营蔬菜批发市场","云南",3.80,"云南菜价公众号 mid=2653645978 王旗营报表（小葱3.8，前一日量35吨）",WXURL2),
 ("武汉白沙洲农副产品大市场","湖北",6.00,"证券之星 IG2026120200019689（小葱6.00，农业农村部信息中心）","https://futures.stockstar.com/IG2026120200019689.shtml"),
 ("江苏苏州南环桥农副产品批发市场","江苏",3.65,"证券之星 IG2026120200019696（小葱3.65，与12-01持平）","https://futures.stockstar.com/IG2026120200019696.shtml"),
 ("浙江安吉农副产品综合批发市场","浙江",6.50,"安吉农批 12-02 小葱3.0-3.5元/斤×2=6.0-7.0，中值6.50（估算值）","http://mp.weixin.qq.com/s?__biz=MzA3ODU5MDAzNQ==&mid=2247512030&idx=2"),
 ("北京新发地农产品批发市场","北京",4.50,"新发地 12-02 毛/净小葱2.0-2.5元/斤×2=4.0-5.0，中值4.50（估算值）；另列香葱3.5-4.0元/斤","http://mp.weixin.qq.com/s?__biz=Mzg5NjM0MDk5Ng==&mid=2247495607&idx=1"),
 ("北京新发地农产品批发市场（香葱）","北京",7.50,"新发地 12-02 香葱3.5-4.0元/斤×2=7.0-8.0，中值7.50（估算值，精品口径不并入小葱均值）","http://mp.weixin.qq.com/s?__biz=Mzg5NjM0MDk5Ng==&mid=2247495607&idx=1"),
 ("河北邯郸南大堡蔬菜批发市场","河北",4.60,"邯郸南大堡 12-02 香葱2.3-2.8元/斤×2=4.6-5.6（中值5.10估算）；小葱1.5-2.0元/斤×2=3.0-4.0（中值3.50），本条取香葱下沿4.60（估算值）","http://mp.weixin.qq.com/s?__biz=MzI2MzI3MjAwMw==&mid=2247503383&idx=1"),
 ("山西榆次汇隆农产品市场","山西",8.00,"榆次汇隆 12-02 小葱3.0-5.0元/斤、均价4.0元/斤×2=8.00（估算值）","http://mp.weixin.qq.com/s?__biz=MzA4ODU4ODAzOQ==&mid=2453872422&idx=1"),
 ("内蒙古赤峰雨润农产品市场","内蒙古",2.40,"赤峰雨润 12-02 小葱1.20元/斤×2=2.40（全国低位）","http://mp.weixin.qq.com/s?__biz=MzAwMjAzODAyOA==&mid=2653675611&idx=1"),
 ("云南产地综合交易价（红香葱）","云南",3.55,"云南菜价公众号 mid=2653645978（全省红香葱3.4-3.7，中值3.55估算，产地口径对照）",WXURL2),
]

n_sp = 0
for mk, pv, p, srcn, surl in sp:
    _is_prod = "云南产地综合交易价" in mk
    _pt = "产地批发价" if _is_prod else "销地批发价"
    n_sp += addq({"date":DATA_DATE,"item":"香葱","variety":("红香葱" if _is_prod else ("香葱" if "（香葱）" in mk else "小葱")),"market":mk,"province":pv,
                  "price_type":_pt,"unit":"元/公斤","low":p,"high":p,"mid":p,
                  "source":"2026年12月2日单市场行情（农业农村部信息中心·证券之星 / 市场官网 / 市场公众号，%s）" % srcn,
                  "source_url":surl,
                  "note":"★全国小葱roundup本期未发布（多轮检索仅命中各单市场表，无小葱全国全表）→ 按缺失只标注不插补：本条为 12-02 实际命中销地单点（共 10 家），非全国样本，不发布全国加权均价；元/斤报价按×2换算为元/公斤，估算值已在来源/本注标注"})
print("[OK] 全国销地单点 +%d 条（roundup 未发布，不虚构家数）" % n_sp)


# ============================================================ 7. B2B 挂牌（元/斤×2，非成交）
b2b = [
 {"date":DATA_DATE,"item":"香葱","variety":"水洗葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":3.4,"high":3.4,"mid":3.4,
  "source":"惠农网 供应页（泸西 1.70 元/斤 水洗葱/香葱地头价）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-4/",
  "note":"★B2B挂牌非成交价：1.70 元/斤×2=3.40 元/公斤；平台挂牌长期不刷新（12-02 采集快照），与菜价表3.55分层对照，不并入成交横截面"},
 {"date":DATA_DATE,"item":"香葱","variety":"云南香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":4.0,"high":4.0,"mid":4.0,
  "source":"惠农网 供应页（泸西 2.00 元/斤 云南香葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B挂牌非成交价：2.00 元/斤×2=4.00 元/公斤（12-02 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":3.2,"high":3.2,"mid":3.2,
  "source":"惠农网 供应页（田壮禾 泸西 1.60 元/斤 产地直发小香葱含黑/白/红葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B挂牌非成交价：1.60 元/斤×2=3.20 元/公斤（12-02 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品红葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":2.0,"high":2.0,"mid":2.0,
  "source":"一亩田 泸西产地货源（精品红葱 1.00 元/斤）","source_url":"https://m.ymt.com/shop/2925430",
  "note":"★B2B挂牌非成交价：1.00 元/斤×2=2.00 元/公斤；挂牌口径长期不刷新（12-02 采集快照），非12-02当日成交"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品黑白葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":1.6,"high":1.6,"mid":1.6,
  "source":"一亩田 泸西产地货源（精品黑白葱 0.80 元/斤）","source_url":"https://m.ymt.com/shop/2925430",
  "note":"★B2B挂牌非成交价：0.80 元/斤×2=1.60 元/公斤（12-02 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小红葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":2.4,"high":2.4,"mid":2.4,
  "source":"一亩田 供应页（小红葱 1.20 元/斤 云南红河泸西县，40-45规格）","source_url":"https://www.ymt.com/supply/59212963",
  "note":"★B2B挂牌非成交价：1.20 元/斤×2=2.40 元/公斤（12-02 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品小香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":4.8,"high":5.6,"mid":5.2,
  "source":"惠农网 供应页（泸西 2.40-2.80 元/斤 精品小香葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B精品挂牌非成交价：2.40-2.80 元/斤×2=4.80-5.60 元/公斤；规格溢价，非统货成交价（12-02 采集快照）"},
]
n_b2b = sum(addq(q) for q in b2b)
print("[OK] B2B挂牌 +%d 条" % n_b2b)

# ============================================================ 8. 合并兄弟任务文件（本期扫描 12-02 / 12-03 双日期）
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
               "数据日 2026-12-02 一手核验红3.55持平、黑3.56二次跳涨+6.0%、王旗营小葱3.80回落-15.6%；"
               "隔年同日2025-12-02红4.55/黑5.56/王旗营4.00；合并兄弟任务12-02/12-03当日数据）")
summary = ("数据日2026年12月2日，泸西红香葱均价3.55元/公斤与12-01持平（3.65平台终结后企稳第四日），★黑香葱由3.1-3.5/均价3.36跳涨至3.3-3.7/均价3.56（+6.0%，二次跳涨），官方总评明确『黑香葱小涨』；通海红3.3-3.7持平、黑3.3-3.7同步上移，全省综合红3.4-3.7/黑3.3-3.7（中值3.30→3.50）与泸西/通海口径一致。★需求侧回落：昆明王旗营小葱4.50→3.80（-15.6%，结束两连升），报表『前一日交易量』35吨为12-01实际成交（上期60吨系11-30口径，不同交易日不直接算量环比），销地-产地价差由0.95收窄至0.25，省级表与地慧数农同文转载非独立双源。华磷专报12-02恢复刷新：黑葱3.3-3.6、白铁杆3.1-3.3、红香葱3.7-4.0，黑葱包地价4500-5000元/亩高位（元/亩不入quotes）。全国小葱roundup本期未发布，改用10家实际命中销地单点、不发布全国加权均价；宏观12-02的28种蔬菜均价4.26（日环比-1.4%，结束六连涨；200指数113.46/菜篮子113.45）。隔年精确同日2025-12-02泸西红4.55/黑5.56、通海红4.45/黑5.50、王旗营小葱4.00/35吨/综合均价5.76/总吨位2672：本期红同比-22.0%、黑-36.0%（去年高基数）、王旗营-5.0%。供给端：宾川宾居镇5500亩冬早小葱12月集中上市、日发货10吨以上，近端供应增量压制价格。六档中枢锚定3.55并用12-03鲜抓天气重算；产地仍低于5.0成本线29%，综合风险维持高。")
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
