# -*- coding: utf-8 -*-
"""从 gen_xc_1127_main.py 精确派生 gen_xc_1128_main.py（数据日 2026-11-27）。"""
import io, os

BASE = os.path.dirname(os.path.abspath(__file__))
s = io.open(os.path.join(BASE, "gen_xc_1127_main.py"), encoding="utf-8").read()

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, "replace count mismatch %d (expect %d): %s" % (n, cnt, old[:110])
    s = s.replace(old, new)

def slice_rep(start, end, new):
    global s
    a = s.find(start); b = s.find(end, a + len(start))
    assert a >= 0 and b > a, "marker not found: %s / %s" % (start[:60], end[:60])
    s = s[:a] + new + s[b:]

# ---- 头部说明 ----
slice_rep('"""香葱行情定时任务', 'from __future__ import annotations', '''"""香葱行情定时任务（376dffed）· 2026-11-28 第 40 次执行 · 数据日 2026-11-27（一手核验发布）

产出：
  1) data/sources/xiangcong_2026-11-28.json   统一 schema 全量报价 + 六档预测（供 03:00 日报汇总）
  2) outputs/香葱行情分析_2026-11-28.html   八章 / 8 图 单页报告（gen_xc_1128_report.py）

本期要点：
  - 数据日 11-27 一手核验：泸西红 3.4-3.7/均价 3.65（平台第十四日）、黑 2.5-2.9/2.76 持平；
    通海红 3.1-3.5/黑 2.5-2.9；全省综合双源同文红 3.4-3.7/黑 2.5-2.9。官方总评「小香葱蒜苗平稳」。
  - ★需求侧再上台阶：昆明王旗营小葱 3.50→3.80（+8.6%），省级表 mid=2247490746 / 云南菜价
    mid=2653645939 同文转载，农业农村部信息中心证券之星 IG2026112700019135 独立互证；
    前一日量 55→50 吨（-9.1%），价升量减，销地价仍高于产地 0.15。
  - 华磷：黑葱 3.1-3.3（昨 3.3）、白铁杆 3.1-3.3（昨 3.0，↑0.3）、红香葱 3.4-3.7；
    黑葱包地价约 3700-4000 元/亩（OCR 有歧义），领先信号与现货横盘背离延续。
  - 全国小葱 roundup 本期未发布（仅命中葱头全表 IG2026112700018774）→ data-analysis 缺失只标注不插补：
    不沿用上期家数/均值，改用 3 家实际命中销地单点，不发布全国加权均价。
  - 宏观：11-27 28 种蔬菜均价 4.24（+0.7%），200 指数 113.14 / 菜篮子 113.00（农业农村部官网 agri.cn）。
  - price_history 幂等 upsert 11-26/11-27 一手 observed 点，模型基准锚定 3.65；
    用 src.price.build_forecast + 11-28 鲜抓天气出六档。
  - 合并兄弟任务当日文件（若已落盘，按 (date,market,item,round(mid,2)) 去重）。
  - 缺失值只标注不插补；冲突口径只并列不平均。
"""
''')

rep('TODAY = "2026-11-27"', 'TODAY = "2026-11-28"')
rep('DATA_DATE = "2026-11-26"', 'DATA_DATE = "2026-11-27"')
rep('xiangcong_2026-11-26.json', 'xiangcong_2026-11-27.json')

# ---- price_history upsert ----
slice_rep('upsert_obs("2026-11-25", "红香葱"', '# ============================================================ 3. 六档预测', '''upsert_obs("2026-11-26", "红香葱", 3.65, note="11-27 复核：11-26 红香葱 3.65 持平确认（平台第十三日）")
upsert_obs("2026-11-26", "黑葱", 2.76, note="11-26 黑香葱 2.76 持平")
upsert_obs("2026-11-26", "小葱", 3.50, market="昆明王旗营",
           note="11-26 王旗营小葱 3.50 企稳第二日（省级表 mid=2247490741 / 云南菜价 mid=2653645930 同文非独立双源），前一日量 50→55 吨 +10%")
upsert_obs(DATA_DATE, "红香葱", 3.65, note="11-27 一手核验发布 3.4-3.7/均价3.65，较11-26持平（3.65平台第十四日）")
upsert_obs(DATA_DATE, "黑葱", 2.76, note="11-27 一手核验发布 2.5-2.9/均价2.76，持平")
upsert_obs(DATA_DATE, "小葱", 3.80, market="昆明王旗营",
           note="11-27 王旗营小葱 3.50→3.80（+8.6%），省级表 mid=2247490746 / 云南菜价 mid=2653645939 同文转载，证券之星 IG2026112700019135（农业农村部信息中心）独立互证；前一日量 55→50 吨 -9.1%，价升量减，未参与产地中枢")
json.dump(hist, open(hist_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] price_history upsert 11-26/11-27 observed 点")

''')
# ---- 天气路径 ----
rep('wx_path = os.path.join(DATA, "weather_2026-11-27.json")\nif not os.path.exists(wx_path):\n    wx_path = os.path.join(DATA, "weather_2026-11-26.json")\n    print("[WARN] weather_2026-11-27.json 未落盘，回退 weather_2026-11-26.json")',
    'wx_path = os.path.join(DATA, "weather_2026-11-28.json")\nif not os.path.exists(wx_path):\n    wx_path = os.path.join(DATA, "weather_2026-11-27.json")\n    print("[WARN] weather_2026-11-28.json 未落盘，回退 weather_2026-11-27.json")')

# ---- 一手核验报价 ----
new_fresh = '''fresh = [
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.4,"high":3.7,"mid":3.65,
  "source":"2026年11月27日呈贡/晋宁/嵩明/陆良/通海/元谋/泸西菜价（公众号 mid=2247595983）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247595983&idx=1&sn=05f7bca31865320e6510e5642946a5d0",
  "note":"★数据日一手核验：红香葱 3.4-3.7/均价标签3.65，与11-26完全持平（3.65平台连续第十四日）；当日总评「行情少数波动、叶菜平稳、小菜类平稳、松花上扬、夹豆荷兰豆微掉、小香葱蒜苗平稳」"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":2.5,"high":2.9,"mid":2.76,
  "source":"2026年11月27日泸西菜价（公众号 mid=2247595983）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247595983&idx=1&sn=05f7bca31865320e6510e5642946a5d0",
  "note":"★数据日一手核验：黑香葱 2.5-2.9/均价2.76，与11-26完全持平"},
 {"date":DATA_DATE,"item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.1,"high":3.5,"mid":3.30,
  "source":"2026年11月27日通海菜价（公众号 mid=2247595983，序号15）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247595983&idx=1&sn=05f7bca31865320e6510e5642946a5d0",
  "note":"通海红葱 3.1-3.5，与11-26持平；中值3.30作区间代表"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":2.5,"high":2.9,"mid":2.70,
  "source":"2026年11月27日通海菜价（公众号 mid=2247595983，序号15）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247595983&idx=1&sn=05f7bca31865320e6510e5642946a5d0",
  "note":"通海黑葱 2.5-2.9，与11-26持平；中值2.70作区间代表"},
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":3.4,"high":3.7,"mid":3.55,
  "source":"11月27日云南产地蔬菜综合交易价格（云南菜价公众号 mid=2653645939 / 地慧数农 mid=2247490746 双源同文，序号42）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzI0NzExNjUxMw==&mid=2653645939&idx=1&sn=e5671336da7dc927f432aab4602d2f6e",
  "note":"全省综合红香葱 3.4-3.7，中值3.55（官方未给均价标签，取区间中值估算）；与泸西3.65对齐"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":2.5,"high":2.9,"mid":2.70,
  "source":"11月27日云南产地蔬菜综合交易价格（云南菜价/地慧数农双源同文，序号43）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzI0NzExNjUxMw==&mid=2653645939&idx=1&sn=e5671336da7dc927f432aab4602d2f6e",
  "note":"全省综合黑葱 2.5-2.9，中值2.70（区间中值估算）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香芹","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":2.5,"high":3.0,"mid":2.75,
  "source":"11月27日云南产地蔬菜综合交易价格（云南菜价公众号 mid=2653645939，序号28）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzI0NzExNjUxMw==&mid=2653645939&idx=1&sn=e5671336da7dc927f432aab4602d2f6e",
  "note":"全省综合小香芹 2.5-3.0，中值2.75（区间中值估算）；香葱近亲叶菜品类对照"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南产区（华磷肥料行情专报）","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.1,"high":3.3,"mid":3.20,
  "source":"华磷肥料·菜价行情专报 2026-11-27（昨日3.3，序号47）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247486511&idx=1&sn=0a2f8774c2b0479ceea3a362f72d013f",
  "note":"独立采价表：黑葱今日3.1-3.3（昨日3.3，区间上沿持平、下沿下移0.2，精品口径），较地慧数农2.5-2.9偏高；黑葱包地价今日约3700-4000元/亩（OCR读数「370 0-4000」有歧义、前值3800-4000），元/亩非本schema口径不入quotes，仅作领先信号登记——与产地现货横盘背离延续"},
 {"date":DATA_DATE,"item":"香葱","variety":"白铁杆","market":"云南产区（华磷肥料行情专报）","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.1,"high":3.3,"mid":3.20,
  "source":"华磷肥料·菜价行情专报 2026-11-27（昨日3.0，序号49，升跌栏OCR「0.31」）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247486511&idx=1&sn=0a2f8774c2b0479ceea3a362f72d013f",
  "note":"白铁杆今日3.1-3.3（昨日3.0，↑约0.3，本期独立采价源中唯一明显上行品种），白葱铁杆为香葱近亲品类"},
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南产区（华磷肥料行情专报）","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.4,"high":3.7,"mid":3.55,
  "source":"华磷肥料·菜价行情专报 2026-11-27（昨日3.7，序号51）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247486511&idx=1&sn=0a2f8774c2b0479ceea3a362f72d013f",
  "note":"华磷表红香葱今日3.4-3.7（昨日3.7），区间上沿3.7与泸西一致；独立采价源对照"},
 {"date":DATA_DATE,"item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":3.8,"high":3.8,"mid":3.8,
  "source":"11月27日云南菜价·昆明王旗营蔬菜批发市场价格表（省级表 mid=2247490746 / 云南菜价 mid=2653645939 同文转载；证券之星 IG2026112700019135 农业农村部信息中心，小葱3.80元/公斤、前一日量50吨）",
  "source_url":"https://futures.stockstar.com/IG2026112700019135.shtml",
  "note":"★需求侧再上台阶：王旗营小葱 3.50→3.80（+8.6%，连续第三日上行）；前一日交易量 55→50 吨（-9.1%）价升量减；省级表与云南菜价为同文转载、非独立双源，但农业农村部信息中心单市场表独立互证 3.80；全国小葱roundup本期未发布，单点报价 low=high=mid"},
 {"date":DATA_DATE,"item":"香葱","variety":"香葱（宏观大盘参考）","market":"全国28种蔬菜均价","province":"全国",
  "price_type":"销地批发价","unit":"元/公斤","low":4.24,"high":4.24,"mid":4.24,
  "source":"农业农村部市场与信息化司 2026-11-27（28种蔬菜全国批发均价4.24、日环比+0.7%；200指数113.14、菜篮子113.00）",
  "source_url":"https://www.agri.cn/zx/zxfb/202611/t20261127_8887010.htm",
  "note":"★宏观大盘参考：11-27 的 28 种蔬菜均价 4.24 元/公斤（日环比 +0.7%，较 11-26 的 4.21 继续上行）；200指数113.14（+0.18点）、菜篮子113.00（+0.21点）；非香葱单品，不并入香葱横截面均值"},
]
'''
slice_rep('fresh = [\n', '\nn_fresh = sum(addq(q) for q in fresh)', new_fresh)

# ---- 隔年精确同日档案 ----
new_arch = '''archive = [
 {"date":"2025-11-27","item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":5.0,"high":5.4,"mid":5.05,
  "source":"2025年11月27日呈贡/通海/泸西菜价（公众号 mid=2247592889，泸西序号1 均价标签5.05）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592889&idx=1&sn=c2f634c8a3029655c04effede8524391",
  "note":"隔年精确同日档案：泸西红香葱 5.0-5.4/均价5.05；本期3.65同比 -27.7%"},
 {"date":"2025-11-27","item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.6,"high":3.9,"mid":3.76,
  "source":"2025年11月27日泸西菜价（公众号 mid=2247592889，序号2 均价标签3.76）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592889&idx=1&sn=c2f634c8a3029655c04effede8524391",
  "note":"隔年精确同日档案：泸西黑香葱 3.6-3.9/均价3.76；本期2.76同比 -26.6%"},
 {"date":"2025-11-27","item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":5.0,"high":5.4,"mid":5.20,
  "source":"2025年11月27日通海菜价（公众号 mid=2247592889，序号15）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592889&idx=1&sn=c2f634c8a3029655c04effede8524391",
  "note":"隔年精确同日档案：通海红葱 5.0-5.4，中值5.20"},
 {"date":"2025-11-27","item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.6,"high":3.9,"mid":3.75,
  "source":"2025年11月27日通海菜价（公众号 mid=2247592889，序号16）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592889&idx=1&sn=c2f634c8a3029655c04effede8524391",
  "note":"隔年精确同日档案：通海黑葱 3.6-3.9，中值3.75"},
 {"date":"2025-11-27","item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":4.5,"high":4.5,"mid":4.5,
  "source":"昆明市景臻-王旗营蔬菜批发市场2025年11月27日平均价格统计（昆明农业农村局官方表 nyncj.km.gov.cn/c/2025-11-27/5037763 + 证券之星 IG2025112700016177 双源）","source_url":"https://nyncj.km.gov.cn/c/2025-11-27/5037763.shtml",
  "note":"隔年精确同日档案：王旗营小葱 4.50、前一日交易量40吨、综合平均价5.56、总吨位3548；本期3.80同比 -15.6%"},
]
'''
slice_rep('archive = [\n', '\nn_arch = sum(addq(q) for q in archive)', new_arch)

# ---- 全国销地单点 ----
new_sp = '''sp = [
 ("昆明景臻王旗营蔬菜批发市场","云南",3.80,"证券之星 IG2026112700019135（小葱3.80，农业农村部信息中心）","https://futures.stockstar.com/IG2026112700019135.shtml"),
 ("安徽合肥周谷堆农产品批发市场","安徽",4.50,"证券之星 IG2026112700018962（小葱4.50，农业农村部信息中心）","https://futures.stockstar.com/IG2026112700018962.shtml"),
 ("内蒙古呼和浩特保全庄农副产品批发市场","内蒙古",6.00,"证券之星 IG2026112700018908（小葱6.00，农业农村部信息中心）","https://futures.stockstar.com/IG2026112700018908.shtml"),
]
'''
slice_rep('sp = [\n', '\nn_sp = 0', new_sp)
rep('按缺失只标注不插补：本条为实际命中销地单点，非全国样本，不发布全国加权均价',
    '按缺失只标注不插补：本条为 11-27 实际命中销地单点（共 3 家），非全国样本，不发布全国加权均价')

# ---- B2B 快照日期 ----
rep('（11-26 采集快照）', '（11-27 采集快照）', 7)

# ---- 落盘叙述 ----
slice_rep('market_scope = (', '\nout = {"task":', '''market_scope = ("全国 / 云南 / 红河州泸西县（产地、销地、省级综合、宏观、历史锚点、B2B 挂牌全口径；"
               "数据日 2026-11-27 一手核验 3.65/2.76 连续第十四日锁定、王旗营小葱 3.80 价升量减；合并兄弟任务当日数据）")
summary = ("数据日2026年11月27日，泸西红香葱均价3.65元/公斤、黑香葱2.76与11-26完全持平（3.65平台连续第十四日），全省综合双源同文红3.4-3.7、黑2.5-2.9与泸西对齐，官方总评「叶菜平稳、小菜类平稳、松花上扬、小香葱蒜苗平稳」。需求侧再上台阶：昆明王旗营小葱3.50→3.80（+8.6%，省级表与云南菜价同文转载、农业农村部信息中心独立互证），前一日交易量55→50吨（-9.1%）价升量减，销地价高于产地0.15元/公斤；华磷白铁杆3.1-3.3较昨3.0上行约0.3、黑葱包地价约3700-4000元/亩（OCR有歧义）与现货背离延续。宏观28种蔬菜均价4.24较11-26上行0.7%（200指数113.14/菜篮子113.00）；11-28鲜抓天气16天累计降水0.6mm、无强降水，最冷11/29为3.7℃（>0℃无本地霜冻），本轮灾害云南0条，但数据日11-27泸西县曾发大雾黄色预警。六档中枢锚定3.65并用11-28鲜抓天气重算，综合风险维持高；同比2025-11-27泸西红5.05下跌27.7%、王旗营4.50→3.80下跌15.6%，红仍为近五年同期绝对最低。")
''')

io.open(os.path.join(BASE, "gen_xc_1128_main.py"), "w", encoding="utf-8").write(s)
print("[OK] wrote gen_xc_1128_main.py")
