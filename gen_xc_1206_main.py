# -*- coding: utf-8 -*-
"""香葱行情定时任务（376dffed）· 2026-12-06 第 48 次执行 · 数据日 2026-12-05（一手核验发布）

产出：
  1) data/sources/xiangcong_2026-12-06.json   统一 schema 全量报价 + 六档预测（供 03:00 日报汇总）
  2) outputs/香葱行情分析_2026-12-06.html   八章 / 8 图 单页报告

本期要点：
  - 数据日 12-05 一手核验：泸西红 3.3-3.7/均价 3.55 与 12-04 持平（企稳第七日）；
    ★黑 3.6-4.0/均价 3.86，较 12-04 的 3.56 跳涨 +8.4%（第三次跳涨）。
    通海红 3.3-3.7 持平、黑同步上移至 3.6-4.0；全省综合红 3.4-3.7、
    黑 3.6-4.0 同步上修（中值 3.55/3.80），口径连续第六日无分歧。
  - 需求侧回暖：昆明王旗营小葱 3.50→3.60（+2.9%，结束三连跌），报表
    「前一日交易量」40 吨对应 12-04 实际成交（上期 35 吨系 12-03 口径，
    按惯例不跨报表日直接算量环比）；销地-产地价差由 -0.05 转为 +0.05。
  - 华磷专报 12-05 未取得当日刷新 → 按缺失不插补、不沿用为成交；上一交易日
    12-04 数据仍保留在基准档案中。
  - 宏观：最近可得 12-04 的 28 种蔬菜均价 4.28（+1.4%），12-05 通报截至
    生成时未发布，显式标注不冒充当日值。
  - 隔年精确同日 2025-12-05：泸西红 5.00/黑 8.00、通海红 5.00/黑 8.05、
    王旗营小葱 5.00/25 吨/综合 7.23/2886 吨；本期红同比 -29.0%、
    黑 -51.8%（去年异常高位基数）、王旗营 -28.0%。
  - 全国小葱 roundup 本期未发布 → 多家实际命中销地/零售单点，不发布全国加权均价。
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
TODAY = "2026-12-06"
DATA_DATE = "2026-12-05"
GEN = _now.strftime("%Y-%m-%d %H:%M")
TASK_ID = "376dffed-c5e4-4904-a77a-29193947212a"

# ============================================================ 1. 基准报价
base = json.load(open(os.path.join(SRC, "xiangcong_2026-12-05.json"), encoding="utf-8"))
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
           note="12-05 一手核验 3.3-3.7/均价标签3.55，与12-04持平（企稳第七日）")
upsert_obs(DATA_DATE, "黑葱", 3.86,
           note="12-05 一手核验 3.6-4.0/均价标签3.86，较12-04的3.56跳涨+8.4%（第三次跳涨）；通海3.6-4.0、全省综合3.6-4.0同步上修")
upsert_obs(DATA_DATE, "小葱", 3.60, market="昆明王旗营",
           note="12-05 王旗营小葱 3.50→3.60（+2.9%，结束三连跌）；报表「前一日交易量」40吨为12-04实际成交（上期报表35吨系12-03口径，按惯例不跨报表日直接算量环比），未参与产地中枢")
json.dump(hist, open(hist_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] price_history 幂等 upsert 12-05 observed 点")

# ============================================================ 3. 六档预测（真实模型 + 12-05 鲜抓天气）
wx_path = os.path.join(DATA, "weather_2026-12-06.json")
if not os.path.exists(wx_path):
    wx_path = os.path.join(DATA, "weather_2026-12-05.json")
    print("[WARN] weather_2026-12-06.json 未落盘，回退 weather_2026-12-05.json")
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
WXURL1 = "https://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247596012&idx=1&sn=adfa673c00efc461d5a199018aadd2d6"
WXURL2 = "https://mp.weixin.qq.com/s?__biz=MzI0NzExNjUxMw==&mid=2653645997&idx=1&sn=4ff7acd84a9eed8d1e8270144228a6e9"
WXURL3 = "https://mp.weixin.qq.com/s?__biz=Mzg3Mzg1MTgwNw==&mid=2247490793&idx=1&sn=7fe3df028ba1b48320781b72d97c46b6"
fresh = [
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.3,"high":3.7,"mid":3.55,
  "source":"2026年12月5日呈贡/晋宁/嵩明/陆良/通海/元谋/泸西菜价（公众号 mid=2247596012，泸西序号1 均价标签3.55）",
  "source_url":WXURL1,
  "note":"★数据日一手核验：红香葱 3.3-3.7/均价标签3.55，与12-04完全持平（企稳第七日）；官方总评『大利油麦高位上涨、黄白上涨更加接近3元、油菜心连续下滑；小菜类平稳；松花微掉；甜豆小幅下滑；黑香葱小涨，红蒜苗微掉』"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.6,"high":4.0,"mid":3.86,
  "source":"2026年12月5日泸西菜价（公众号 mid=2247596012，序号2 均价标签3.86）","source_url":WXURL1,
  "note":"★数据日一手核验：黑香葱 3.6-4.0/均价3.86，较12-04的3.56跳涨+8.4%（11-29、12-02之后第三次跳涨）；与通海3.6-4.0、全省综合3.6-4.0同步，口径连续第六日无分歧"},
 {"date":DATA_DATE,"item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.3,"high":3.7,"mid":3.50,
  "source":"2026年12月5日通海菜价（公众号 mid=2247596012，序号15 红葱3.3-3.7）","source_url":WXURL1,
  "note":"通海红葱 3.3-3.7，与12-04持平；中值3.50作区间代表（估算值）"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.6,"high":4.0,"mid":3.80,
  "source":"2026年12月5日通海菜价（公众号 mid=2247596012，序号16 黑葱3.6-4.0）","source_url":WXURL1,
  "note":"通海黑葱 3.6-4.0，较12-04的3.3-3.7同步上移；中值3.80作区间代表（估算值）"},
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":3.4,"high":3.7,"mid":3.55,
  "source":"12月5日云南产地蔬菜综合交易价格（公众号 mid=2653645997，序号42）",
  "source_url":WXURL2,
  "note":"全省综合红香葱 3.4-3.7，与12-04持平；中值3.55（官方未给均价标签，取区间中值估算），与泸西3.55一致"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":3.6,"high":4.0,"mid":3.80,
  "source":"12月5日云南产地蔬菜综合交易价格（公众号 mid=2653645997，序号43）",
  "source_url":WXURL2,
  "note":"全省综合黑葱 3.6-4.0，较12-04的3.3-3.7上修（中值3.80估算）；与泸西3.86/通海3.80对齐，口径连续第六日无分歧"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香芹","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":2.5,"high":3.0,"mid":2.75,
  "source":"12月5日云南产地蔬菜综合交易价格（公众号 mid=2653645997，序号28）","source_url":WXURL2,
  "note":"全省综合小香芹 2.5-3.0，中值2.75（区间中值估算）；香葱近亲叶菜品类对照"},
 {"date":DATA_DATE,"item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":3.6,"high":3.6,"mid":3.6,
  "source":"12月5日云南菜价·昆明王旗营蔬菜批发市场价格表（公众号 mid=2653645997 / 地慧数农 mid=2247490793 同文转载；小葱3.6元/公斤、前一日交易量40吨）",
  "source_url":WXURL3,
  "note":"★需求侧回暖：王旗营小葱 3.50→3.60（+2.9%，结束三连跌）；报表『前一日交易量』40吨对应12-04实际成交，上期报表35吨系12-03口径、按惯例不跨报表日直接算量环比；销地-产地价差由-0.05转为+0.05；同文双号非独立双源；单点 low=high=mid"},
 {"date":"2026-12-04","item":"香葱","variety":"香葱(28种蔬菜均价)","market":"全国农产品批发市场（农业农村部监测）","province":"全国",
  "price_type":"销地批发价","unit":"元/公斤","low":4.28,"high":4.28,"mid":4.28,
  "source":"农业农村部 12月4日农产品批发价格200指数通报（12-05 冯站长财经公众号转引）：28种蔬菜均价4.28元/公斤（+1.4%）、200指数113.69/菜篮子113.70",
  "source_url":"https://mp.weixin.qq.com/s?__biz=MzIwMDI2OTUxMA==&mid=2247491918&idx=1&sn=a738ed2656885079af63d950f6598eca",
  "note":"宏观大盘参考，非香葱单品价格，不并入香葱横截面；★12-05 通报截至生成时未发布，显式沿用最近可得 12-04 值并保留原日期，不冒充数据日当日值；单点 low=high=mid 为通报单点值"},
]
n_fresh = sum(addq(q) for q in fresh)
print("[OK] 数据日一手核验 +%d 条" % n_fresh)






archive = [
 {"date":"2025-12-05","item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.7,"high":5.3,"mid":5.0,
  "source":"2025年12月5日呈贡/晋宁/嵩明/陆良/通海/元谋/泸西菜价（公众号 mid=2247593003，原文双栏核验，隔年精确同日）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247593003&idx=1&sn=05e063e4179269d92d13d6aa2ba44e2d",
  "note":"★隔年精确同日档案：泸西红香葱 4.7-5.3/原文标签5.00（抓取文本『均价5.05』系标签5.0与右栏序号串列伪读，按双栏核验校正）；本期3.55同比 -29.0%"},
 {"date":"2025-12-05","item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":7.3,"high":8.8,"mid":8.0,
  "source":"2025年12月5日泸西菜价（公众号 mid=2247593003，原文双栏核验，隔年精确同日）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247593003&idx=1&sn=05e063e4179269d92d13d6aa2ba44e2d",
  "note":"★隔年精确同日档案：泸西黑香葱 7.3-8.8/原文标签8.00；兄弟任务 grok 并列渲染口径8.05（区间中值估算），冲突只并列不平均；本期3.86同比 -51.8%（去年异常高位基数）"},
 {"date":"2025-12-05","item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.7,"high":5.3,"mid":5.0,
  "source":"2025年12月5日通海菜价（公众号 mid=2247593003，序号15）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247593003&idx=1&sn=05e063e4179269d92d13d6aa2ba44e2d",
  "note":"隔年精确同日档案：通海红葱 4.7-5.3，中值5.00（估算值）；本期3.50同比 -30.0%"},
 {"date":"2025-12-05","item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":7.3,"high":8.8,"mid":8.05,
  "source":"2025年12月5日通海菜价（公众号 mid=2247593003，序号16）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247593003&idx=1&sn=05e063e4179269d92d13d6aa2ba44e2d",
  "note":"隔年精确同日档案：通海黑葱 7.3-8.8，中值8.05（估算值）；本期3.80同比 -52.8%"},
 {"date":"2025-12-05","item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":5.0,"high":5.0,"mid":5.0,
  "source":"昆明市农业农村局·景臻-王旗营2025年12月5日蔬菜批发平均价格统计（nyncj.km.gov.cn/c/2025-12-05/5039964.shtml + 证券之星 IG2025120500016982 双源）",
  "source_url":"https://nyncj.km.gov.cn/c/2025-12-05/5039964.shtml",
  "note":"隔年精确同日官方锚：小葱5.00元/公斤、报表前一日25吨、综合均价7.23/总吨位2886；本期3.60同比 -28.0%（量跨交易日不直接算环比）"},
 {"date":"2025-12-05","item":"香葱","variety":"小葱","market":"温州市益优农产品市场","province":"浙江",
  "price_type":"销地批发价","unit":"元/公斤","low":7.0,"high":7.0,"mid":7.0,
  "source":"温州市区2025年12月蔬菜批发价格监测报告表（20251205 小葱3.50元/500克，温州市发改委官方）",
  "source_url":"https://wzfgw.wenzhou.gov.cn/col/col1216782/art/2026/art_018087b1c05844609365ccf0e5f71aa3.html",
  "note":"隔年同日销地参考：3.50元/500克×2=7.00元/公斤，换算值；不同市场口径不与云南产地直接横比"},
]
n_arch = sum(addq(q) for q in archive)
print("[OK] 隔年同日档案 +%d 条" % n_arch)



sp = [
 {"market":"昆明王旗营蔬菜批发市场","province":"云南","variety":"小葱","price_type":"销地批发价","low":3.60,"high":3.60,"mid":3.60,
  "source":"云南菜价公众号 mid=2653645997 / 地慧数农 mid=2247490793（王旗营小葱3.6、前一日量40吨）","url":WXURL3,
  "note":"★需求侧回暖单点：3.50→3.60（+2.9%），已在 fresh 段登记，本条按 (date,market,item,mid) 去重不重复入库"},
 {"market":"武汉白沙洲农副产品大市场","province":"湖北","variety":"小葱","price_type":"销地批发价","low":6.80,"high":6.80,"mid":6.80,
  "source":"证券之星 IG2026120500006567（小葱6.80，农业农村部信息中心）","url":"https://futures.stockstar.com/IG2026120500006567.shtml",
  "note":"12-05 销地单点，与12-04的6.80持平；单点 low=high=mid"},
 {"market":"武威昊天农产品交易市场","province":"甘肃","variety":"小葱","price_type":"销地批发价","low":5.70,"high":5.70,"mid":5.70,
  "source":"证券之星 IG2026120500006566（小葱5.70，农业农村部信息中心）","url":"https://futures.stockstar.com/IG2026120500006566.shtml",
  "note":"12-05 销地单点；单点 low=high=mid"},
 {"market":"安吉农副产品综合批发市场","province":"浙江","variety":"小葱","price_type":"销地批发价","low":6.0,"high":7.0,"mid":6.5,
  "source":"安吉农批市场今日菜价公示 2026-12-05（公众号 mid=2247512036，小葱3.0-3.5元/斤）","url":"https://mp.weixin.qq.com/s?__biz=MzA3ODU5MDAzNQ==&mid=2247512036&idx=1&sn=6eb860b9edb7a1b76dbc6f9afabe8324",
  "note":"元/斤×2换算为元/公斤：3.0-3.5→6.0-7.0，中值6.50（估算值）；市场公示为销售均价"},
 {"market":"邯郸南大堡蔬菜批发市场","province":"河北","variety":"香葱","price_type":"销地批发价","low":5.0,"high":6.4,"mid":5.7,
  "source":"邯郸南大堡批发市场2026-12-05蔬菜价格（公众号 mid=2247503389，香葱2.5-3.2元/斤，产地云南）","url":"https://mp.weixin.qq.com/s?__biz=MzI2MzI3MjAwMw==&mid=2247503389&idx=1&sn=e075a53e599e1e5751bb1297e46a8123",
  "note":"元/斤×2换算：2.5-3.2→5.0-6.4，中值5.70（估算值）；云南产香葱在华北销地报价"},
 {"market":"邯郸南大堡蔬菜批发市场","province":"河北","variety":"小葱(香/钢)","price_type":"销地批发价","low":3.0,"high":5.2,"mid":4.1,
  "source":"邯郸南大堡批发市场2026-12-05蔬菜价格（公众号 mid=2247503389，小葱1.5-2.6元/斤，本地）","url":"https://mp.weixin.qq.com/s?__biz=MzI2MzI3MjAwMw==&mid=2247503389&idx=1&sn=e075a53e599e1e5751bb1297e46a8123",
  "note":"元/斤×2换算：1.5-2.6→3.0-5.2，中值4.10（估算值）；本地小葱与云南香葱同市场分层并列，不混算"},
 {"market":"定州国际食品城","province":"河北","variety":"小葱","price_type":"销地批发价","low":5.0,"high":6.0,"mid":5.5,
  "source":"定州国际食品城12月5日蔬菜价格（公众号 mid=2247506516，小葱2.5-3.0元/斤）","url":"https://mp.weixin.qq.com/s?__biz=MzIzMTk1OTgwNQ==&mid=2247506516&idx=1&sn=f8496d07324cad0822b7a39157a2a56c",
  "note":"元/斤×2换算：2.5-3.0→5.0-6.0，中值5.50（估算值）"},
 {"market":"定州国际食品城","province":"河北","variety":"香葱","price_type":"销地批发价","low":8.0,"high":8.0,"mid":8.0,
  "source":"定州国际食品城12月5日蔬菜价格（公众号 mid=2247506516，香葱4元/斤）","url":"https://mp.weixin.qq.com/s?__biz=MzIzMTk1OTgwNQ==&mid=2247506516&idx=1&sn=f8496d07324cad0822b7a39157a2a56c",
  "note":"元/斤×2换算：4.0→8.00；市场报价为零售/批发混合口径，仅作销地单点参考"},
 {"market":"重庆吉之汇农产品批发市场","province":"重庆","variety":"小葱","price_type":"销地批发价","low":7.5,"high":7.5,"mid":7.5,
  "source":"重庆吉之汇今日蔬菜报价 2026-12-05（公众号 mid=2649471911，小葱7.5元/公斤）","url":"https://mp.weixin.qq.com/s?__biz=MzAxNjI3MjY4OQ==&mid=2649471911&idx=1&sn=67dbfd92390fe4cdb419bf853c47150c",
  "note":"市场今日均价报价；单点 low=high=mid"},
 {"market":"云南产地综合交易价","province":"云南","variety":"红香葱","price_type":"产地批发价","low":3.55,"high":3.55,"mid":3.55,
  "source":"云南菜价公众号 mid=2653645997（全省红香葱3.4-3.7，中值3.55估算，产地口径对照）","url":WXURL2,
  "note":"已在 fresh 段登记，本条去重不重复入库；产地口径对照"},
 {"market":"云南产地综合交易价","province":"云南","variety":"黑葱","price_type":"产地批发价","low":3.80,"high":3.80,"mid":3.80,
  "source":"云南菜价公众号 mid=2653645997（全省黑葱3.6-4.0，中值3.80估算，产地口径对照）","url":WXURL2,
  "note":"已在 fresh 段登记，本条去重不重复入库；产地口径对照"},
]
_gsp = "★全国小葱roundup本期未发布（多轮检索仅命中单市场表，无小葱全国全表）→ 按缺失只标注不插补：本条为 12-05 实际命中销地/单点（8 家新增，另 3 条已在 fresh 段登记去重），非全国样本，不发布全国加权均价；元/斤报价按×2换算为元/公斤，估算值已在 note 标注"
n_sp = 0
for r in sp:
    n_sp += addq({"date":DATA_DATE,"item":"香葱","market":r["market"],"province":r["province"],
                  "variety":r["variety"],"price_type":r["price_type"],"unit":"元/公斤",
                  "low":r["low"],"high":r["high"],"mid":r["mid"],
                  "source":"2026年12月5日单市场行情（农业农村部信息中心·证券之星 / 市场公众号，%s）" % r["source"],
                  "source_url":r["url"],"note":r["note"] + "；" + _gsp})
print("[OK] 全国销地单点 +%d 条（roundup 未发布，不虚构家数）" % n_sp)



# ============================================================ 7. B2B 挂牌（元/斤×2，非成交）
b2b = [
 {"date":DATA_DATE,"item":"香葱","variety":"水洗葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":3.4,"high":3.4,"mid":3.4,
  "source":"惠农网 供应页（泸西 1.70 元/斤 水洗葱/香葱地头价）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-4/",
  "note":"★B2B挂牌非成交价：1.70 元/斤×2=3.40 元/公斤；平台挂牌长期不刷新（12-05 采集快照），与菜价表3.55分层对照，不并入成交横截面"},
 {"date":DATA_DATE,"item":"香葱","variety":"云南香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":4.0,"high":4.0,"mid":4.0,
  "source":"惠农网 供应页（泸西 2.00 元/斤 云南香葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B挂牌非成交价：2.00 元/斤×2=4.00 元/公斤（12-05 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":3.2,"high":3.2,"mid":3.2,
  "source":"惠农网 供应页（田壮禾 泸西 1.60 元/斤 产地直发小香葱含黑/白/红葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B挂牌非成交价：1.60 元/斤×2=3.20 元/公斤（12-05 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品红葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":2.0,"high":2.0,"mid":2.0,
  "source":"一亩田 泸西产地货源（精品红葱 1.00 元/斤）","source_url":"https://m.ymt.com/shop/2925430",
  "note":"★B2B挂牌非成交价：1.00 元/斤×2=2.00 元/公斤；挂牌口径长期不刷新（12-05 采集快照），非12-05当日成交"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品黑白葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":1.6,"high":1.6,"mid":1.6,
  "source":"一亩田 泸西产地货源（精品黑白葱 0.80 元/斤）","source_url":"https://m.ymt.com/shop/2925430",
  "note":"★B2B挂牌非成交价：0.80 元/斤×2=1.60 元/公斤（12-05 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小红葱","market":"泸西县（一亩田挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":2.4,"high":2.4,"mid":2.4,
  "source":"一亩田 供应页（小红葱 1.20 元/斤 云南红河泸西县，40-45规格）","source_url":"https://www.ymt.com/supply/59212963",
  "note":"★B2B挂牌非成交价：1.20 元/斤×2=2.40 元/公斤（12-05 采集快照）"},
 {"date":DATA_DATE,"item":"香葱","variety":"精品小香葱","market":"泸西县（惠农网挂牌）","province":"云南",
  "price_type":"产地地头价","unit":"元/公斤","low":4.8,"high":5.6,"mid":5.2,
  "source":"惠农网 供应页（泸西 2.40-2.80 元/斤 精品小香葱）","source_url":"https://www.cnhnb.com/p/xiaocong-0-25-0-0-7/",
  "note":"★B2B精品挂牌非成交价：2.40-2.80 元/斤×2=4.80-5.60 元/公斤；规格溢价，非统货成交价（12-05 采集快照）"},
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
               "数据日 2026-12-05 一手核验红3.55持平、黑3.86跳涨+8.4%、王旗营小葱3.60回升+2.9%；"
               "隔年同日2025-12-05红5.00/黑8.00/王旗营5.00；合并兄弟任务12-05/12-06当日数据）")
summary = ("数据日2026年12月5日，泸西红香葱均价3.55元/公斤与12-04持平（企稳第七日）；★黑香葱3.6-4.0/均价3.86，较12-04的3.56跳涨+8.4%（第三次跳涨），通海红3.3-3.7持平、黑同步上移至3.6-4.0，全省综合红3.4-3.7/黑3.6-4.0（中值3.55/3.80）与泸西/通海对齐，口径连续第六日无分歧，官方总评『大利油麦高位上涨、黄白上涨更加接近3元、油菜心连续下滑、小菜类平稳、松花微掉、甜豆小幅下滑、黑香葱小涨、红蒜苗微掉』。★需求侧回暖：昆明王旗营小葱3.50→3.60（+2.9%，结束三连跌），报表『前一日交易量』40吨对应12-04实际成交（上期35吨系12-03口径，按惯例不跨报表日算量环比），销地-产地价差由-0.05转为+0.05；省级表双号同文转载非独立双源。华磷专报12-05未取得当日刷新，按缺失不插补、不沿用为成交。全国小葱roundup本期未发布，改用8家新增销地/单点（白沙洲6.80/武威5.70/安吉6.50/邯郸香葱5.70/邯郸小葱4.10/定州小葱5.50/定州香葱8.00/重庆吉之汇7.50），不发布全国加权均价；宏观12-05通报未发布，沿用最近可得12-04的28种蔬菜均价4.28并保留原日期。隔年精确同日2025-12-05泸西红5.00/黑8.00、通海红5.00/黑8.05、王旗营小葱5.00/25吨/综合均价7.23/总吨位2886：本期红同比-29.0%、黑-51.8%（去年异常高位基数）、王旗营-28.0%。供给端宾川5500亩冬早小葱集中上市延续，近端供应增量仍压制价格。六档中枢锚定3.55并用12-06鲜抓天气重算；产地仍低于5.0成本线29%，综合风险维持高。")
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
