# -*- coding: utf-8 -*-
"""从 gen_xc_1130_main.py 精确派生 gen_xc_1201_main.py（数据日 2026-11-30）。"""
import io, os
BASE = os.path.dirname(os.path.abspath(__file__))
s = io.open(os.path.join(BASE, "gen_xc_1130_main.py"), encoding="utf-8").read()

# 1) 日期全局漂移：先长后短（旧 TODAY=11-30→12-01，旧 DATA_DATE=11-29→11-30，再挪短标签）
s = s.replace("2026-11-30", "2026-12-01").replace("2026-11-29", "2026-11-30")
s = s.replace("11-30", "12-01").replace("11-29", "11-30")
# 基准文件应为上一日（数据日）文件，短标签漂移会误改成当日文件，单独纠回
s = s.replace('"xiangcong_2026-12-01.json"', '"xiangcong_2026-11-30.json"', 1)
# 天气回退路径应保留为上一日（11-30），短标签漂移会误改成 12-01
_i = s.find('wx_path = os.path.join(DATA, "weather_2026-12-01.json")')
_j = s.find('"weather_2026-12-01.json"', _i + 10)
if _j >= 0:
    s = s[:_j] + '"weather_2026-11-30.json"' + s[_j + len('"weather_2026-12-01.json"'):]

def slice_rep(start, end, new, cnt=1):
    global s
    n = s.count(start)
    assert n == cnt, "start expected %d got %d: %s" % (cnt, n, start[:80])
    i = s.index(start); j = s.index(end, i) + len(end)
    s = s[:i] + new + s[j:]

# 2) 文件头
NEW_DOC = '''# -*- coding: utf-8 -*-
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
'''
i = s.index("from __future__ import annotations")
s = NEW_DOC + s[i:]

# 3) upsert
NEW_UPS = '''upsert_obs("2026-11-29", "红香葱", 3.55, note="11-30 复核：11-29 红香葱 3.55 持平确认（3.65 平台终结后首日）")
upsert_obs("2026-11-29", "黑葱", 3.36, note="11-29 黑葱 3.36 持平确认（跳涨后首日）")
upsert_obs("2026-11-29", "小葱", 3.80, market="昆明王旗营",
           note="11-29 王旗营小葱 4.00→3.80（-5.0%，价减量升 20→25 吨），未参与产地中枢")
upsert_obs(DATA_DATE, "红香葱", 3.55, note="11-30 一手核验发布 3.3-3.7/均价标签3.55，与11-29持平（平台终结后企稳第二日）")
upsert_obs(DATA_DATE, "黑葱", 3.36, note="11-30 一手核验发布 3.1-3.5/均价标签3.36，与11-29持平（跳涨后企稳第二日）；全省综合黑葱已由2.5-2.9上修至3.1-3.5，冲突消解")
upsert_obs(DATA_DATE, "小葱", 4.00, market="昆明王旗营",
           note="11-30 王旗营小葱 3.80→4.00（+5.3%；省级表 mid=2247490760 / 云南菜价 mid=2653645959 同文转载非独立双源，证券之星 IG2026113000013621 农业农村部信息中心独立互证）；前一日量 25→20 吨 -20%，价升量减，未参与产地中枢")
json.dump(hist, open(hist_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("[OK] price_history upsert 11-29/11-30 observed 点")'''
slice_rep('upsert_obs("2026-11-28", "红香葱", 3.65,', 'print("[OK] price_history upsert 11-28/11-30 observed 点")', NEW_UPS)

# 4) fresh
NEW_FRESH = '''# ============================================================ 4. 一手核验报价（数据日 11-30）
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
print("[OK] 数据日一手核验 +%d 条" % n_fresh)'''
slice_rep("# ============================================================ 4. 一手核验报价", "n_fresh = sum(addq(q) for q in fresh)\nprint(\"[OK] 数据日一手核验 +%d 条\" % n_fresh)", NEW_FRESH)

# 5) archive（隔年精确同日 2025-11-30）
NEW_ARCH = '''archive = [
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
n_arch = sum(addq(q) for q in archive)'''
slice_rep("archive = [", "n_arch = sum(addq(q) for q in archive)", NEW_ARCH)

# 6) 全国销地单点
NEW_SP = '''sp = [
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

n_sp = 0'''
slice_rep("sp = [", "n_sp = 0", NEW_SP)

# 7) 口径归一注释（销地单点循环里的旧日期描述）
s = s.replace("2026年11月30日单市场行情", "2026年11月30日单市场行情")

# 8) market_scope / summary
NEW_TAIL = '''market_scope = ("全国 / 云南 / 红河州泸西县（产地、销地、省级综合、宏观、历史锚点、B2B 挂牌全口径；"
               "数据日 2026-11-30 一手核验红3.55/黑3.36双持平、王旗营小葱4.00价升量减；"
               "全省综合黑葱由2.5-2.9上修至3.1-3.5、口径冲突消解；合并兄弟任务当日数据）")
summary = ("数据日2026年11月30日，泸西红香葱均价3.55元/公斤、黑香葱3.36，与11-29完全持平（红为3.65平台终结后企稳第二日、黑为跳涨后企稳），通海红3.3-3.7/黑3.1-3.5、华磷黑3.1-3.3/白铁杆3.1-3.3/红香葱3.4-3.7均持平；★全省综合黑葱由11-29的2.5-2.9上修至3.1-3.5（中值3.30），与泸西/通海/华磷对齐，上一期口径冲突自然消解，官方总评「包芥团生菜上扬、其他叶菜平稳、菠菜微掉、油菜心上涨、红珊瑚攀高、鸡窝菜苦菊持续上涨、小香葱平稳」。需求侧反弹：昆明王旗营小葱3.80→4.00（+5.3%），前一日量25→20吨（-20%）价升量减，省级表与云南菜价同文转载、农业农村部信息中心单市场表独立互证，销地-产地价差扩至0.45。全国小葱roundup本期未发布，改用9家实际命中销地单点、不发布全国加权均价；宏观11-30的28种蔬菜均价4.25（较上周五+0.2%，200指数113.57/菜篮子113.54），红河州11月蔬菜零售均价6.01（环比-2.09%）。六档中枢锚定3.55并用12-01鲜抓天气重算（近端距平+0.8℃、3天无雨）；同比2025-11-30泸西红4.55下跌22.0%、黑3.96下跌15.2%、王旗营5.00→4.00下跌20.0%，红仍处近五年同期低位。")

out = {"task":'''
slice_rep("market_scope = (", "out = {\"task\":", NEW_TAIL)

io.open(os.path.join(BASE, "gen_xc_1201_main.py"), "w", encoding="utf-8").write(s)
print("[OK] wrote gen_xc_1201_main.py", len(s), "chars")
