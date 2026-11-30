# -*- coding: utf-8 -*-
"""从 gen_xc_1128_main.py 精确派生 gen_xc_1129_main.py（按行号切片，自底向上替换）。"""
import io, os
BASE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(BASE, "gen_xc_1129_main.py")
lines = io.open(P, encoding="utf-8").read().split("\n")

def rep_lines(a, b, new):
    """1-based inclusive 行区间整体替换。"""
    assert 1 <= a <= b <= len(lines), (a, b, len(lines))
    lines[a-1:b] = new.split("\n")

DOC = '''"""香葱行情定时任务（376dffed）· 2026-11-29 第 41 次执行 · 数据日 2026-11-28（一手核验发布）

产出：
  1) data/sources/xiangcong_2026-11-29.json   统一 schema 全量报价 + 六档预测（供 03:00 日报汇总）
  2) outputs/香葱行情分析_2026-11-29.html   八章 / 8 图 单页报告（gen_xc_1129_report.py）

本期要点：
  - 数据日 11-28 一手核验：泸西红 3.4-3.7/均价 3.65（平台第十五日）、黑 2.5-2.9/2.76 持平；
    通海红 3.1-3.5/黑 2.5-2.9；全省综合红 3.4-3.7/黑 2.5-2.9。官方总评「叶菜持平、红珊瑚苦菊罗纹鸡窝菜上涨、小瓜下滑」。
  - ★需求侧连续第四日上行：昆明王旗营小葱 3.80→4.00（+5.3%），省级表 mid=2247490751 /
    云南菜价 mid=2653645947 同文转载，证券之星 IG2026112800007833（农业农村部信息中心）独立互证；
    前一日量 50→20 吨（-60%）价升量骤减，销地-产地价差扩至 0.35。
  - 华磷：黑葱 3.1-3.3（昨 3.3）、白铁杆 3.1-3.3（昨 3.3）、红香葱 3.4-3.7；
    黑葱包地价约 3600-4000 元/亩（OCR「360/0-4000」有歧义，昨 4000），较上期重心略回落但与现货背离延续。
  - 全国小葱 roundup 本期未发布（多轮检索仅命中各单市场表）→ data-analysis 缺失只标注不插补：
    不沿用上期家数/均值，改用 9 家实际命中销地单点，不发布全国加权均价。
  - 宏观：11-28 未发布，最近可得 11-27 28 种蔬菜均价 4.24（+0.7%），200 指数 113.14 / 菜篮子 113.00。
  - price_history 幂等 upsert 11-27/11-28 一手 observed 点，模型基准锚定 3.65；
    用 src.price.build_forecast + 11-29 鲜抓天气出六档。
  - 合并兄弟任务当日文件（若已落盘，按 (date,market,item,round(mid,2)) 去重）。
  - 缺失值只标注不插补；冲突口径只并列不平均。
"""'''

UPSERT = '''upsert_obs("2026-11-27", "红香葱", 3.65, note="11-28 复核：11-27 红香葱 3.65 持平确认（平台第十四日）")
upsert_obs("2026-11-27", "黑葱", 2.76, note="11-27 黑香葱 2.76 持平")
upsert_obs("2026-11-27", "小葱", 3.80, market="昆明王旗营",
           note="11-27 王旗营小葱 3.50→3.80（+8.6%，省级表 mid=2247490746 / 云南菜价 mid=2653645939 同文非独立双源），前一日量 55→50 吨 -9.1%，证券之星 IG2026112700019135 独立互证，未参与产地中枢")
upsert_obs(DATA_DATE, "红香葱", 3.65, note="11-28 一手核验发布 3.4-3.7/均价3.65，较11-27持平（3.65平台第十五日）")
upsert_obs(DATA_DATE, "黑葱", 2.76, note="11-28 一手核验发布 2.5-2.9/均价2.76，持平")
upsert_obs(DATA_DATE, "小葱", 4.00, market="昆明王旗营",
           note="11-28 王旗营小葱 3.80→4.00（+5.3%，连续第四日上行；省级表 mid=2247490751 / 云南菜价 mid=2653645947 同文转载，证券之星 IG2026112800007833 农业农村部信息中心独立互证）；前一日量 50→20 吨 -60%，价升量骤减，未参与产地中枢")'''

FRESH = '''fresh = [
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.4,"high":3.7,"mid":3.65,
  "source":"2026年11月28日呈贡/晋宁/嵩明/陆良/通海/元谋/泸西菜价（公众号 mid=2247595987，泸西序号1 均价标签3.65）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247595987&idx=1&sn=e9f8fdeecfd8a5c1822c20dc02e6e674",
  "note":"★数据日一手核验：红香葱 3.4-3.7/均价标签3.65，与11-27完全持平（3.65平台连续第十五日）；当日总评「叶菜持平、红珊瑚苦菊罗纹鸡窝菜上涨、松花微掉、小瓜下滑」"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":2.5,"high":2.9,"mid":2.76,
  "source":"2026年11月28日泸西菜价（公众号 mid=2247595987，序号2 均价标签2.76）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247595987&idx=1&sn=e9f8fdeecfd8a5c1822c20dc02e6e674",
  "note":"★数据日一手核验：黑香葱 2.5-2.9/均价2.76，与11-27完全持平"},
 {"date":DATA_DATE,"item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.1,"high":3.5,"mid":3.30,
  "source":"2026年11月28日通海菜价（公众号 mid=2247595987，序号15）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247595987&idx=1&sn=e9f8fdeecfd8a5c1822c20dc02e6e674",
  "note":"通海红葱 3.1-3.5，与11-27持平；中值3.30作区间代表"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":2.5,"high":2.9,"mid":2.70,
  "source":"2026年11月28日通海菜价（公众号 mid=2247595987，序号16）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247595987&idx=1&sn=e9f8fdeecfd8a5c1822c20dc02e6e674",
  "note":"通海黑葱 2.5-2.9，与11-27持平；中值2.70作区间代表"},
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":3.4,"high":3.7,"mid":3.55,
  "source":"11月28日云南产地蔬菜综合交易价格（云南菜价 mid=2653645947 / 地慧数农 mid=2247490751 双源同文，序号42）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzI0NzExNjUxMw==&mid=2653645947&idx=1&sn=250a6028b07560f77d3df87a874f9ba9",
  "note":"全省综合红香葱 3.4-3.7，中值3.55（官方未给均价标签，取区间中值估算）；与泸西3.65对齐"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":2.5,"high":2.9,"mid":2.70,
  "source":"11月28日云南产地蔬菜综合交易价格（云南菜价/地慧数农双源同文，序号43）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzI0NzExNjUxMw==&mid=2653645947&idx=1&sn=250a6028b07560f77d3df87a874f9ba9",
  "note":"全省综合黑葱 2.5-2.9，中值2.70（区间中值估算）"},
 {"date":DATA_DATE,"item":"香葱","variety":"小香芹","market":"云南产地综合交易价","province":"云南",
  "price_type":"产地批发价","unit":"元/公斤","low":2.5,"high":3.0,"mid":2.75,
  "source":"11月28日云南产地蔬菜综合交易价格（云南菜价公众号 mid=2653645947，序号28）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzI0NzExNjUxMw==&mid=2653645947&idx=1&sn=250a6028b07560f77d3df87a874f9ba9",
  "note":"全省综合小香芹 2.5-3.0，中值2.75（区间中值估算）；香葱近亲叶菜品类对照"},
 {"date":DATA_DATE,"item":"香葱","variety":"黑葱","market":"云南产区（华磷肥料行情专报）","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.1,"high":3.3,"mid":3.20,
  "source":"华磷肥料·菜价行情专报 2026-11-28（昨日3.3，序号47）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247486525&idx=1&sn=9aa477a37d536f710e32965791eccc4c",
  "note":"独立采价表：黑葱今日3.1-3.3（昨日3.3，区间持平、精品口径），较地慧数农2.5-2.9偏高；黑葱包地价约3600-4000元/亩（OCR读数「360/0-4000」有歧义、前一日栏4000，较上期3700-4000重心略回落），元/亩非本schema口径不入quotes，仅作领先信号登记——与产地现货横盘背离延续"},
 {"date":DATA_DATE,"item":"香葱","variety":"白铁杆","market":"云南产区（华磷肥料行情专报）","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.1,"high":3.3,"mid":3.20,
  "source":"华磷肥料·菜价行情专报 2026-11-28（昨日3.3，序号49）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247486525&idx=1&sn=9aa477a37d536f710e32965791eccc4c",
  "note":"白铁杆今日3.1-3.3（昨日3.3，持平），上期3.0→3.3上行后本轮横盘；白葱铁杆为香葱近亲品类；白铁杆包地价约2000-2400元/亩（OCR「200/0-2400」有歧义），不入quotes"},
 {"date":DATA_DATE,"item":"香葱","variety":"红香葱","market":"云南产区（华磷肥料行情专报）","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.4,"high":3.7,"mid":3.55,
  "source":"华磷肥料·菜价行情专报 2026-11-28（昨日3.7，序号51）",
  "source_url":"http://mp.weixin.qq.com/s?__biz=MzcwNTMxOTA1Mg==&mid=2247486525&idx=1&sn=9aa477a37d536f710e32965791eccc4c",
  "note":"华磷表红香葱今日3.4-3.7（昨日3.7），区间上沿3.7与泸西一致；独立采价源对照"},
 {"date":DATA_DATE,"item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":4.0,"high":4.0,"mid":4.0,
  "source":"11月28日云南菜价·昆明王旗营蔬菜批发市场价格表（省级表 mid=2247490751 / 云南菜价 mid=2653645947 同文转载；证券之星 IG2026112800007833 农业农村部信息中心，小葱4.00元/公斤、前一日量20吨）",
  "source_url":"https://futures.stockstar.com/IG2026112800007833.shtml",
  "note":"★需求侧连续第四日上行：王旗营小葱 3.80→4.00（+5.3%）；前一日交易量 50→20 吨（-60%）价升量骤减；省级表与云南菜价为同文转载、非独立双源，但农业农村部信息中心单市场表独立互证 4.00；全国小葱roundup本期未发布，单点报价 low=high=mid；销地-产地价差扩至0.35元/公斤"},
]'''

ARCHIVE = '''archive = [
 {"date":"2025-11-28","item":"香葱","variety":"红香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.6,"high":5.1,"mid":4.85,
  "source":"2025年11月28日呈贡/通海/泸西菜价（公众号 mid=2247592907，泸西序号1 均价标签4.85）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592907&idx=1&sn=7371cbc9179f3094ec820d1701f19f37",
  "note":"隔年精确同日档案：泸西红香葱 4.6-5.1/均价4.85；本期3.65同比 -24.7%"},
 {"date":"2025-11-28","item":"香葱","variety":"黑香葱","market":"云南红河州泸西县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.8,"high":4.1,"mid":3.96,
  "source":"2025年11月28日泸西菜价（公众号 mid=2247592907，序号2 均价标签3.96）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592907&idx=1&sn=7371cbc9179f3094ec820d1701f19f37",
  "note":"隔年精确同日档案：泸西黑香葱 3.8-4.1/均价3.96；本期2.76同比 -30.3%"},
 {"date":"2025-11-28","item":"香葱","variety":"红葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":4.6,"high":5.1,"mid":4.85,
  "source":"2025年11月28日通海菜价（公众号 mid=2247592907，序号15）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592907&idx=1&sn=7371cbc9179f3094ec820d1701f19f37",
  "note":"隔年精确同日档案：通海红葱 4.6-5.1，中值4.85"},
 {"date":"2025-11-28","item":"香葱","variety":"黑葱","market":"云南玉溪通海县","province":"云南",
  "price_type":"产地收购价","unit":"元/公斤","low":3.7,"high":4.1,"mid":3.90,
  "source":"2025年11月28日通海菜价（公众号 mid=2247592907，序号16）","source_url":"http://mp.weixin.qq.com/s?__biz=MzU5MTc0MTM0MA==&mid=2247592907&idx=1&sn=7371cbc9179f3094ec820d1701f19f37",
  "note":"隔年精确同日档案：通海黑葱 3.7-4.1，中值3.90"},
 {"date":"2025-11-28","item":"香葱","variety":"小葱","market":"昆明王旗营蔬菜批发市场","province":"云南",
  "price_type":"销地批发价","unit":"元/公斤","low":4.6,"high":4.6,"mid":4.6,
  "source":"昆明市景臻-王旗营蔬菜批发市场2025年11月28日平均价格统计（昆明农业农村局官方表 nyncj.km.gov.cn/c/2025-11-28/5038063 + 证券之星 IG2025112800015756 双源）","source_url":"https://nyncj.km.gov.cn/c/2025-11-28/5038063.shtml",
  "note":"隔年精确同日档案：王旗营小葱 4.60、前一日交易量40吨、综合平均价5.53、总吨位3289；本期4.00同比 -13.0%"},
]'''

SP = '''sp = [
 ("昆明景臻王旗营蔬菜批发市场","云南",4.00,"证券之星 IG2026112800007833（小葱4.00，农业农村部信息中心）","https://futures.stockstar.com/IG2026112800007833.shtml"),
 ("安徽合肥周谷堆农产品批发市场","安徽",4.50,"证券之星 IG2026112800007800（小葱4.50，农业农村部信息中心）","https://futures.stockstar.com/IG2026112800007800.shtml"),
 ("杭州农副产品物流中心南庄兜农产品批发市场","浙江",4.80,"证券之星 IG2026112800007835（小葱4.80，农业农村部信息中心）","https://futures.stockstar.com/IG2026112800007835.shtml"),
 ("广东汕头农副产品批发中心市场","广东",5.00,"证券之星 IG2026112800007821（小葱5.00，农业农村部信息中心）","https://futures.stockstar.com/IG2026112800007821.shtml"),
 ("江苏苏州南环桥农副产品批发市场","江苏",3.50,"证券之星 IG2026112800007843（小葱3.50，农业农村部信息中心）","https://futures.stockstar.com/IG2026112800007843.shtml"),
 ("武汉白沙洲农副产品大市场","湖北",6.00,"证券之星 IG2026112800007838（小葱6.00，农业农村部信息中心）","https://futures.stockstar.com/IG2026112800007838.shtml"),
 ("江西九江琵琶湖农产品物流有限公司","江西",7.00,"证券之星 IG2026112800007845（小葱7.00，农业农村部信息中心）","https://futures.stockstar.com/IG2026112800007845.shtml"),
 ("内蒙古呼和浩特市东瓦窑农副产品批发市场","内蒙古",7.60,"证券之星 IG2026112800007768（小葱7.60，农业农村部信息中心）","https://futures.stockstar.com/IG2026112800007768.shtml"),
 ("北京京西果菜批发市场","北京",6.00,"京西果菜批发市场官网价格行情（小葱6.00，2026/11/28）","http://www.jxgcsc.cn/Default/Price?Type=1"),
]

n_sp = 0
for mk, pv, p, srcn, surl in sp:
    n_sp += addq({"date":DATA_DATE,"item":"香葱","variety":"小葱","market":mk,"province":pv,
                  "price_type":"销地批发价","unit":"元/公斤","low":p,"high":p,"mid":p,
                  "source":"2026年11月28日单市场行情（农业农村部信息中心·证券之星 / 市场官网，%s）" % srcn,
                  "source_url":surl,
                  "note":"★全国小葱roundup本期未发布（多轮检索仅命中各单市场表，无全国全表）→ 按缺失只标注不插补：本条为 11-28 实际命中销地单点（共 9 家），非全国样本，不发布全国加权均价"})
print("[OK] 全国销地单点 +%d 条（roundup 未发布，不虚构家数）" % n_sp)'''

SCOPE = '''market_scope = ("全国 / 云南 / 红河州泸西县（产地、销地、省级综合、宏观、历史锚点、B2B 挂牌全口径；"
               "数据日 2026-11-28 一手核验 3.65/2.76 连续第十五日锁定、王旗营小葱 4.00 价升量骤减；合并兄弟任务当日数据）")
summary = ("数据日2026年11月28日，泸西红香葱均价3.65元/公斤、黑香葱2.76与11-27完全持平（3.65平台连续第十五日），全省综合红3.4-3.7、黑2.5-2.9与泸西对齐，官方总评「叶菜持平、红珊瑚苦菊罗纹鸡窝菜上涨、松花微掉、小瓜下滑」。需求侧连续第四日上行：昆明王旗营小葱3.80→4.00（+5.3%，省级表与云南菜价同文转载、农业农村部信息中心单市场表独立互证），前一日交易量50→20吨（-60%）价升量骤减，销地-产地价差扩至0.35元/公斤；华磷黑葱3.1-3.3、白铁杆3.1-3.3持平，黑葱包地价约3600-4000元/亩（OCR有歧义）与现货背离延续。全国小葱roundup本期未发布，改用9家实际命中销地单点、不发布全国加权均价；宏观最近可得11-28未发布、沿用11-27的28种蔬菜均价4.24（200指数113.14/菜篮子113.00）。11-29鲜抓天气16天累计降水0mm、无雨日、近端距平-1.2℃且大风2天，最冷11/29为3.9℃（>0℃无本地霜冻），本轮灾害大风80条主导、云南0条、红河州/泸西0条。六档中枢锚定3.65并用11-29鲜抓天气重算，综合风险维持高；同比2025-11-28泸西红4.85下跌24.7%、王旗营4.60→4.00下跌13.0%，红仍为近五年同期绝对最低。")'''

# 自底向上替换，避免行号漂移
rep_lines(324, 326, SCOPE)
rep_lines(227, 251, "\n".join(lines[226:251]).replace("11-27 采集快照", "11-28 采集快照").replace("非11-25当日成交", "非11-28当日成交"))
rep_lines(205, 220, SP)
rep_lines(178, 200, ARCHIVE)
rep_lines(114, 114, "# ============================================================ 4. 一手核验报价（数据日 11-28）")
rep_lines(115, 173, FRESH)
rep_lines(85, 88, '''# ============================================================ 3. 六档预测（真实模型 + 11-29 鲜抓天气）
wx_path = os.path.join(DATA, "weather_2026-11-29.json")
if not os.path.exists(wx_path):
    wx_path = os.path.join(DATA, "weather_2026-11-28.json")
    print("[WARN] weather_2026-11-29.json 未落盘，回退 weather_2026-11-28.json")''')
rep_lines(83, 83, 'print("[OK] price_history upsert 11-27/11-28 observed 点")')
rep_lines(74, 81, UPSERT)
rep_lines(46, 46, 'base = json.load(open(os.path.join(SRC, "xiangcong_2026-11-28.json"), encoding="utf-8"))')
rep_lines(40, 41, 'TODAY = "2026-11-29"\nDATA_DATE = "2026-11-28"')
rep_lines(2, 23, DOC)

_txt = "\n".join(lines)
_old = '        if any(t in vr for t in ("说明", "晴窗", "基准")):\n            continue'
_new = _old + '\n        if any(t in vr for t in ("上市量", "交易量", "量能")):\n            continue'
assert _txt.count(_old) == 1
_txt = _txt.replace(_old, _new)
io.open(P, "w", encoding="utf-8").write(_txt)
print("[OK] patched", P, "lines", len(lines))
