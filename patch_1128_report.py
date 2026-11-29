# -*- coding: utf-8 -*-
"""从 gen_xc_1127_report.py 精确派生 gen_xc_1128_report.py（数据日 2026-11-27）。"""
import io, os

BASE = os.path.dirname(os.path.abspath(__file__))
s = io.open(os.path.join(BASE, "gen_xc_1127_report.py"), encoding="utf-8").read()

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

# ---- 头部与路径 ----
rep('"""香葱行情分析 · 2026-11-27 报告生成（八章 / 8 SVG 图表），读取 xiangcong_2026-11-27.json。"""',
    '"""香葱行情分析 · 2026-11-28 报告生成（八章 / 8 SVG 图表），读取 xiangcong_2026-11-28.json。"""')
rep('xiangcong_2026-11-27.json', 'xiangcong_2026-11-28.json', 2)
rep('DATA_DATE = "2026-11-26"', 'DATA_DATE = "2026-11-27"')

# ---- 结构对比 ----
slice_rep('struct = [\n', '\n# D. 六档预测', '''struct = [
    ("泸西产地红香葱", CUR_RED), ("全国28种蔬菜(11-27)", 4.24),
    ("保全庄小葱(单点)", 6.00), ("周谷堆小葱(单点)", 4.50),
    ("王旗营销地小葱", 3.80), ("全省综合红香葱", 3.55),
    ("天长永福小葱(历史)", 5.50),
]
''')

# ---- 天气 / 灾害路径 ----
rep('''_wxp = os.path.join(DATA, "weather_2026-11-27.json")
WX_FRESH = os.path.exists(_wxp)
if not WX_FRESH:
    _wxp = os.path.join(DATA, "weather_2026-11-26.json")''',
    '''_wxp = os.path.join(DATA, "weather_2026-11-28.json")
WX_FRESH = os.path.exists(_wxp)
if not WX_FRESH:
    _wxp = os.path.join(DATA, "weather_2026-11-27.json")''')
rep('''_dzp = os.path.join(DATA, "disaster_2026-11-27.json")
DZ_FRESH = os.path.exists(_dzp)
if not DZ_FRESH:
    _dzp = os.path.join(DATA, "disaster_2026-11-26.json")''',
    '''_dzp = os.path.join(DATA, "disaster_2026-11-28.json")
DZ_FRESH = os.path.exists(_dzp)
if not DZ_FRESH:
    _dzp = os.path.join(DATA, "disaster_2026-11-27.json")''')

# ---- 风险表 ----
slice_rep('risk_html = ("<table', '\nrisk_html = (risk_html.replace', '''risk_html = ("<table style='border-collapse:collapse;width:100%;font-size:13px'>"
    "<tr style='background:#f3f6fb'><th style='padding:6px 8px;border:1px solid #e3e8ef'>分项</th><th style='padding:6px 8px;border:1px solid #e3e8ef'>等级</th><th style='padding:6px 8px;border:1px solid #e3e8ef'>说明</th></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>价格</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#e0533d;font-weight:700'>高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>红 3.65 低于 5.0 成本线 27%、黑 2.76 低约 45%；自 11-14 上破后 11-15 至 11-27 连续持平（平台第十四日），仍处低位</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>需求侧</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#d98a00;font-weight:700'>中-高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>王旗营小葱 3.50→3.80（+8.6%，连续第三日上行；省级表两转载号同文，农业农村部信息中心单市场表独立互证），前一日量 55→50 吨（-9.1%）价升量减；销地价高于产地 0.15 元/公斤，roundup 未发布仍需复核</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>天气/生产</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#d98a00;font-weight:700'>中-高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>近端距平 @@ANOM3@@℃ 偏低 + 3 天降水 @@P3@@mm（无雨），首日有雾、后段风力增至 3 天大风，采收基本正常；16 天累计 @@RAIN16@@mm、峰值 @@PEAK_MM@@mm，无强降水过程</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>低温霜冻</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#2e8b57;font-weight:700'>低</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>全程最低 @@COLD_DATE@@ @@COLD_TMIN@@℃（>0℃ 无本地霜冻）；本轮 11-28 鲜抓灾害云南 0 条，但数据日 11-27 泸西县曾发大雾黄色预警（8 个乡镇浓雾），短时运输扰动、非生产端冲击</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>流通传导</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#d98a00;font-weight:700'>中-高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>国资云农地头大宗价断更，挂牌-成交价差宽，产销传导不畅；全国小葱 roundup 本期未发布（仅葱头全表 IG2026112700018774），仅 3 家实际命中销地单点，不发布全国加权均价</td></tr>"
    "<tr style='background:#fff4f2'><td style='padding:6px 8px;border:1px solid #e3e8ef;font-weight:700'>综合</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#e0533d;font-weight:800;font-size:15px'>高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>价格单高 + 需求侧价升量减待复核（连续第 34 期）</td></tr>"
    "</table>")
''')

# ---- HTML 正文逐项 ----
rep('较 11-25 持平·平台第十三日', '较 11-26 持平·平台第十四日')
rep('<div><b>4.21</b><small>全国28种蔬菜 元/公斤（11-26·农业农村部·日环比+0.2%）</small></div>',
    '<div><b>4.24</b><small>全国28种蔬菜 元/公斤（11-27·农业农村部·日环比+0.7%）</small></div>')

slice_rep('<p>① <b>价格</b>：', '\n<p>② <b>需求侧</b>', '''<p>① <b>价格</b>：数据日 11-27 泸西红香葱 3.4-3.7 / 均价 <span class="hl">3.65</span>，与 11-26 完全持平，为 3.65 平台<span class="hl">连续第十四日确认</span>；红仍低于 5.0 成本线 <span class="hl">27%</span>、黑 2.76 低约 <span class="hl">45%</span>。全省综合红 3.4-3.7（中值 3.55）双源同文、与泸西对齐；华磷表黑葱 3.1-3.3（昨 3.3）、白铁杆 <span class="hl">3.1-3.3（昨 3.0，↑约0.3）</span>、红香葱 3.4-3.7、黑葱包地价 <span class="hl">约3700-4000 元/亩</span>（OCR 有歧义），领先信号与现货横盘背离延续。</p>
''')
slice_rep('<p>② <b>需求侧</b>：', '\n<p>③ <b>天气/灾害</b>', '''<p>② <b>需求侧</b>：<span class="hl">王旗营小葱 3.50→3.80（+8.6%，连续第三日上行）</span>，省级菜价表 mid=2247490746 / 云南菜价 mid=2653645939 同文转载、非独立双源，但证券之星 IG2026112700019135（农业农村部信息中心）独立互证 3.80；前一日交易量 <span class="hl">55→50 吨（-9.1%）</span>，呈价升量减。产地横盘而销地再上台阶，销地价仍<span class="hl">高于产地 0.15 元/公斤</span>。全国小葱 roundup 本期<span class="hl">未发布</span>（仅命中葱头全表 IG2026112700018774 与单市场表）→ 按 data-analysis 缺失只标注不插补：不沿用上期家数/均值、不虚构双源互证，改用 3 家实际命中销地单点（保全庄 6.00 / 周谷堆 4.50 / 王旗营 3.80），不发布全国加权均价。宏观 28 种蔬菜均价 4.24（日环比 +0.7%，200 指数 113.14 / 菜篮子 113.00）；当日云南总评「叶菜持平、红珊瑚下滑、鸡窝菜茴香松花小涨、小香葱蒜苗平稳」，品种特异性弱势延续。</p>
''')
rep('综合风险维持<span class="hl">高</span>（连续第 33 期）', '综合风险维持<span class="hl">高</span>（连续第 34 期）')
rep('<b>泸西（11-27 起 16 天）</b>', '<b>泸西（11-28 起 16 天）</b>')
rep('<b>定性补充（本期以 11-27 鲜抓快照为准）</b>', '<b>定性补充（本期以 11-28 鲜抓快照为准）</b>')

slice_rep('<p><b>近 20 日</b>：', '\n<p><b>五年同期</b>', '''<p><b>近 20 日</b>：泸西红香葱自 9 月末 7.0 高位，10 月下旬急跌至 3.8，10-31 起锁定 3.45 平台（连续 13 个报价日），11-14 上破至 3.65、11-15 至 11-27 连续持平确认（平台第十四日）；黑香葱 2.5-2.9 区间持平。</p>
''')
slice_rep('<p><b>五年同期</b>：', '\n<p><b>长周期（模型重建）</b>', '''<p><b>五年同期</b>：2026 年 11 月中旬 3.65 为近五年（2022-2026）<span class="hl">绝对最低</span>；对隔年精确同日 2025-11-27 泸西红 5.05 同比 <span class="hl">-27.7%</span>、黑 3.76 同比 -26.6%，王旗营小葱 4.50→3.80 同比 <span class="hl">-15.6%</span>（去年为高基数，跌幅不宜全归因本年度供给恶化；五年同期图沿用 11 月中旬 5.65 口径，与隔年精确同日不同口径不混用）。</p>
''')

slice_rep('<div class="card"><p>本期采集的泸西产地红香葱', '</div>\n__CHARTC__', '''<div class="card"><p>本期采集的泸西产地红香葱 3.65，低于全国 28 种蔬菜参考 4.24、销地单点呼市保全庄 6.00 与天长永福 5.50（历史单点），高于合肥周谷堆 4.50、王旗营销地小葱 <span class="hl">3.80</span> 与全省综合红香葱 3.55。全国小葱 roundup 本期未发布，3 家实际命中销地单点离散约 1.6 倍（6.00/3.80，单点非全国样本、不发布加权均价）；王旗营 3.80 连续第三日上行且量能 55→50 吨回落（-9.1%），销地价仍<span class="hl">高于产地 0.15 元/公斤</span>，印证「产地横盘 + 销地价升量减」，官方单市场表独立互证但需求改善强度仍需下一交易日确认。</p>
''')
rep('P₀=3.65（11-26 一手核验锚定）', 'P₀=3.65（11-27 一手核验锚定）')

slice_rep('<p><b>本地结论</b>：', '\n<p><b>产业底盘</b>', '''<p><b>本地结论</b>：① 11-14 红香葱上破 3.45→3.65 后，11-15 至 11-27 连续持平确认（平台第十四日），官方总评「叶菜平稳、小菜类平稳、松花上扬、小香葱蒜苗平稳」，属试探性上调后低位企稳；② 黑葱 2.5-2.9 持平，华磷表黑葱 3.1-3.3、白铁杆 3.1-3.3（较昨 3.0 上行约 0.3）、包地价约 3700-4000 元/亩（OCR 有歧义），领先信号与现货背离延续；③ 全省综合红 3.4-3.7 双源同文与泸西对齐；④ <span class="hl">王旗营销地小葱 3.50→3.80（+8.6%，价升量减：55→50 吨，-9.1%）</span>，销地价高于产地 0.15 元/公斤，官方单市场表独立互证，但 roundup 缺失、需求强度待复核；⑤ 本地近端距平 __ANOM3__℃、3 天降水 __P3__mm，最低温 __COLD_DATE__ __COLD_TMIN__℃（>0℃ 无本地霜冻）。</p>
''')
slice_rep('<p><b>风险预警</b>：', '\n__RISK__', '''<p><b>风险预警</b>：综合风险等级 <span class="hl">高（第 34 期）</span>。价格单高（3.65 低于成本线 27%）、需求侧「中-高」（王旗营 3.80 价升量减，官方单市场表互证但同文转载需复核、roundup 未发布）；天气/生产「中-高」（近端距平 -1.3℃、3 天无雨而大风渐强，11-28 鲜抓灾害云南 0 条，但数据日 11-27 泸西曾发大雾黄警）；流通传导「中-高」（挂牌-成交价差宽，roundup 未发布）。</p>
''')
slice_rep('<p class="warn"><b>建议措施</b>：', '\n</div>', '''<p class="warn"><b>建议措施</b>：种植端按本报告 16 天预报安排采收与入库预冷（16 天累计 __RAIN16__mm、无强降水，最冷 __COLD_DATE__ 仍 >0℃ 无本地霜冻，田间作业窗口良好；首日雾天短时影响装车，后段风力增强注意设施加固）；流通端对王旗营 3.80 的价升量减先按「待复核」处理，跟踪下一交易日省级表与农业农村部小葱 roundup 是否确认（若回落至 3.50 以下则判为短时脉冲、不追涨），产地端继续按 3.65 平台出货；3.65 平台已连续十四日确认，关注能否延续（持续则六档中枢上修，回吐 3.45 则判为假突破）。</p>
''')

# ---- 动态定性补充与回退文案 ----
slice_rep(' "__WXQUAL__": (', '\n}\nimport re as _re', ''' "__WXQUAL__": ("本期定性以 11-28 鲜抓快照为准：未来 3 天雾转晴间多云、最高温距平 %+.1f℃、三日无降水（雾/晴/晴间多云）但风力由 8.4 增至 17.3km/h，"
                 "16 天累计 %.1fmm / %d 雨日、无强降水过程，最冷 %s 为 %s℃（>0℃ 无本地霜冻），田间采收窗口良好；"
                 "全国预警 100 条中森林火险 35 条（广东为主）+ 大风 33 条 + 大雾 21 条主导，广东 35 / 辽宁 16 / 贵州 13 居前，"
                 "主产区相关 10 条为广东森林火险 8 + 四川大雾 2，云南本轮 0 条；但数据日 11-27 泸西县气象台曾发大雾黄色预警（8 个乡镇浓雾 12 小时），"
                 "属短时物流扰动而非生产端冲击，北方道路结冰利多南菜北运。" % (ANOM3, RAIN16, RAIND16, COLD_DATE, COLD_TMIN)),
''')
rep('沿用 11-26 中央气象台/Open-Meteo 快照', '沿用 11-27 中央气象台/Open-Meteo 快照')
rep('DZ_SRC = ("中央气象台 findAlarm 鲜抓（generated_at %s）" % dz.get("generated_at", "")) if DZ_FRESH else "11-26 中央气象台快照（本轮 findAlarm 重试超时，未虚构条数）"',
    'DZ_SRC = ("中央气象台 findAlarm 鲜抓（generated_at %s）" % dz.get("generated_at", "")) if DZ_FRESH else "11-27 中央气象台快照（本轮 findAlarm 重试超时，未虚构条数）"')

io.open(os.path.join(BASE, "gen_xc_1128_report.py"), "w", encoding="utf-8").write(s)
print("[OK] wrote gen_xc_1128_report.py")
