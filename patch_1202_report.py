# -*- coding: utf-8 -*-
"""从 gen_xc_1201_report.py 精确派生 gen_xc_1202_report.py（第 44 期 · 数据日 2026-12-01）。

只做逐块精确替换，不做全局日期漂移；保留全部 __KEY__ 占位符与 SVG 辅助函数。
"""
import io, os
BASE = os.path.dirname(os.path.abspath(__file__))
s = io.open(os.path.join(BASE, "gen_xc_1201_report.py"), encoding="utf-8").read()

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, "rep expected %d got %d: %s" % (cnt, n, old[:100])
    s = s.replace(old, new, cnt)

def slice_rep(start, end, new, cnt=1):
    global s
    n = s.count(start)
    assert n == cnt, "start expected %d got %d: %s" % (cnt, n, start[:80])
    i = s.index(start); j = s.index(end, i) + len(end)
    s = s[:i] + new + s[j:]

def para(start, new):
    """替换单个 <p>...</p> 段落（含闭合标签），start 为该段开头唯一标记。"""
    global s
    n = s.count(start)
    assert n == 1, "para expected 1 got %d: %s" % (n, start[:80])
    i = s.index(start); j = s.index("</p>", i) + len("</p>")
    s = s[:i] + new + s[j:]

# ---------------------------------------------------------------- 1) 头 / 数据源 / 路径
rep('"""香葱行情分析 · 2026-12-01 报告生成（八章 / 8 SVG 图表），读取 xiangcong_2026-12-01.json（数据日 11-30）。"""',
    '"""香葱行情分析 · 2026-12-02 报告生成（八章 / 8 SVG 图表），读取 xiangcong_2026-12-02.json（数据日 12-01）。"""')
rep("xiangcong_2026-12-01.json", "xiangcong_2026-12-02.json", cnt=2)  # D= 与页脚
# DATA_DATE 保持 "2026-12-01"：本期数据日恰为 12-01
rep('''_wxp = os.path.join(DATA, "weather_2026-12-01.json")
WX_FRESH = os.path.exists(_wxp)
if not WX_FRESH:
    _wxp = os.path.join(DATA, "weather_2026-11-30.json")''',
    '''_wxp = os.path.join(DATA, "weather_2026-12-02.json")
WX_FRESH = os.path.exists(_wxp)
if not WX_FRESH:
    _wxp = os.path.join(DATA, "weather_2026-12-01.json")''')
rep('''_dzp = os.path.join(DATA, "disaster_2026-12-01.json")
DZ_FRESH = os.path.exists(_dzp)
if not DZ_FRESH:
    _dzp = os.path.join(DATA, "disaster_2026-11-30.json")''',
    '''_dzp = os.path.join(DATA, "disaster_2026-12-02.json")
DZ_FRESH = os.path.exists(_dzp)
if not DZ_FRESH:
    _dzp = os.path.join(DATA, "disaster_2026-12-01.json")''')
rep('else "天气接口本轮重试超时，沿用 11-30 中央气象台/Open-Meteo 快照',
    'else "天气接口本轮重试超时，沿用 12-01 中央气象台/Open-Meteo 快照')
rep('else "11-30 中央气象台快照（本轮 findAlarm 重试超时，未虚构条数）"',
    'else "12-01 中央气象台快照（本轮 findAlarm 重试超时，未虚构条数）"')
# 修掉上期 HTML 标题重复尾巴
rep('<h2>二、全国与泸西天气 / 灾害概况</h2> / 灾害概况</h2>',
    '<h2>二、全国与泸西天气 / 灾害概况</h2>')
rep('<h2>五、未来行情预测（3天 / 7天 / 半月 / 1月 / 2月 / 3月）</h2>（3天 / 7天 / 半月 / 1月 / 2月 / 3月）</h2>',
    '<h2>五、未来行情预测（3天 / 7天 / 半月 / 1月 / 2月 / 3月）</h2>')

# ---------------------------------------------------------------- 2) 价格结构对比样本
NEW_STRUCT = '''struct = [
    ("泸西产地红香葱", CUR_RED), ("全国28种蔬菜(12-01)", 4.32),
    ("白沙洲小葱(单点)", 6.75), ("凌家塘/安吉小葱", 6.50),
    ("合肥周谷堆小葱", 5.20), ("汕头批发中心小葱", 4.90),
    ("南庄兜/三农小葱", 5.00), ("王旗营销地小葱", 4.50),
    ("南环桥小葱", 3.65), ("全省综合红香葱", 3.55), ("全省综合黑葱", 3.30),
]

# D. 六档预测'''
slice_rep("struct = [", "]\n\n# D. 六档预测", NEW_STRUCT)

# ---------------------------------------------------------------- 3) KPI 卡片
NEW_KPI = '''<div class="kpi">
 <div><b>3.55</b><small>泸西 红香葱 元/公斤（较 11-30 持平·平台终结后企稳第三日）</small></div>
 <div><b>3.36</b><small>泸西 黑香葱 元/公斤（较 11-30 持平·跳涨后企稳第三日）</small></div>
 <div><b>4.32</b><small>全国28种蔬菜 元/公斤（12-01·+1.6%·连涨第6日）</small></div>
 <div><b>高</b><small>综合风险等级（价格单高·需求侧价升量升）</small></div>
</div>
<div class="card">'''
slice_rep('<div class="kpi">', '</div>\n<div class="card">', NEW_KPI)

# ---------------------------------------------------------------- 4) 章节一 四段摘要
para('<p>① <b>价格</b>：',
'''<p>① <b>价格</b>：数据日 12-01 泸西红香葱 3.3-3.7 / 均价 <span class="hl">3.55</span>，与 11-30 完全持平（3.65 平台终结后企稳第三日）；黑 3.1-3.5 / 均价 <span class="hl">3.36</span> 亦持平（跳涨后企稳第三日）。红仍低于 5.0 成本线 <span class="hl">29%</span>、黑低约 33%。通海红 3.3-3.7 / 黑 3.1-3.5、全省综合红 3.4-3.7 / 黑 3.1-3.5 同步持平，口径无分歧（上一期全省黑葱口径冲突消解后连续第二日一致）。华磷肥料专报 12-01 未取得当日刷新，按缺失只标注不插补、不沿用为上期成交价。</p>''')

para('<p>② <b>需求侧</b>：',
'''<p>② <b>需求侧</b>：<span class="hl">王旗营小葱 4.00→4.50（+12.5%，连续第二日上行）</span>，12-01 报表「前一日交易量」字段披露 <span class="hl">60 吨</span>（对应 11-30 实际成交；上期引用的 20 吨为 11-29 口径，两者非同一交易日，不直接计算量环比），呈价升量升；省级表 mid=2653645968 与地慧数农 mid=2247490765 为同文转载、非独立双源，报表原文可核。销地价<span class="hl">高于产地 0.95 元/公斤</span>（价差较上期 0.45 再扩）。全国小葱 roundup 本期<span class="hl">未发布</span> → 不沿用上期家数/均值、不虚构全国加权均价，改用 10 家实际命中单点（王旗营 4.50 / 白沙洲 6.75 / 凌家塘·安吉 6.50 / 周谷堆 5.20 / 汕头 4.90 / 南庄兜·三农 5.00 / 南环桥 3.65 / 全省红 3.55）；另命中「全国主要批发市场葱价格行情」16 家表，但品种为「葱」（大葱/葱头）口径，与小香葱不同、按口径隔离不混用。宏观 12-01 二十八种蔬菜均价 <span class="hl">4.32</span>（+1.6%，200 指数 113.64 / 菜篮子 113.66 / 蔬菜价格指数 114.63）连涨第 6 日。当日云南总评「油麦上涨突破4元、其他叶菜平稳、油菜心走高、菠菜掉1元、松花小涨、豆类高位平稳、小香葱平稳」。</p>''')

para('<p>④ <b>预测</b>：',
'''<p>④ <b>预测</b>：六档中枢（红）__FCLINE__ 元/公斤，模型锚定 3.55、近端距平 __ANOM3__℃；产地红黑双持平 + 销地价升量升（同比首次转正），综合风险维持<span class="hl">高</span>（连续第 38 期），需求侧风险由「中-高」下调至「中」待独立复核。</p>''')

# ---------------------------------------------------------------- 5) 章节二 天气正文
para('<p><b>泸西（12-01 起 16 天）</b>：',
'''<p><b>泸西（12-02 起 16 天）</b>：__WXTEXT__；16 天累计 __RAIN16__mm / __RAIND16__ 雨日，峰值 __PEAK_MM__mm（__PEAK_DATE__），__HEAVYDESC__。距平基准取近 30 日实测最高温均值 __CLIM__℃（本轮 climatology 子接口超时，沿用 12-01 快照的 31 天实测窗口，已在天气来源注明、非价格插补）。</p>''')

# ---------------------------------------------------------------- 6) 章节三 近20日 / 五年同期
para('<p><b>近 20 日</b>：',
'''<p><b>近 20 日</b>：泸西红香葱自 9 月末 7.0 高位，10 月下旬急跌至 3.8，10-31 起锁定 3.45 平台，11-14 上破至 3.65、11-15 至 11-28 连续持平确认（平台十五日），11-29 回落至 3.55，11-30 与 12-01 连续两日持平企稳（平台终结后第三日）；黑香葱 2.5-2.9 长期横盘后 11-29 跳涨至 3.1-3.5 / 均价 3.36，11-30 与 12-01 持平确认（企稳第三日）。</p>''')

para('<p><b>五年同期</b>：',
'''<p><b>五年同期</b>：2026 年 11 月中旬 3.65 曾为近五年（2022-2026）<span class="hl">绝对最低</span>，11-29 起进一步回落至 3.55 并延续至 12-01；对隔年精确同日 2025-12-01 泸西红 4.55 同比 <span class="hl">-22.0%</span>、黑 3.96 同比 -15.2%，王旗营小葱 4.00→4.50 同比 <span class="hl">+12.5%（销地同比首次由负转正）</span>（去年为高基数，产地跌幅不宜全归因本年度供给恶化；五年同期图沿用 11 月中旬 5.65 口径，与隔年精确同日 12-01 的 4.55 属不同口径，不混用）。</p>''')

# ---------------------------------------------------------------- 7) 章节四 价格结构
para('<div class="card"><p>本期采集的泸西产地红香葱',
'''<div class="card"><p>本期采集的泸西产地红香葱 3.55，低于全国 28 种蔬菜参考 4.32、销地单点白沙洲 6.75 / 凌家塘·安吉 6.50 / 周谷堆 5.20 / 汕头 4.90 / 南庄兜·三农 5.00 / 王旗营 4.50 / 南环桥 3.65，与全省综合红 3.55 一致、黑葱综合 3.30 略低。全国小葱 roundup 本期未发布，10 家实际命中单点离散约 2.1 倍（6.75/3.65，单点非全国样本、不发布加权均价）；王旗营 4.50 连续第二日上行且价升量升，销地价<span class="hl">高于产地 0.95 元/公斤</span>，印证「产地双持平 + 销地转强」，但省级表与地慧数农属同文转载、缺独立双源，反弹持续性需下一交易日省级表与小葱 roundup 确认。</p>''')

# ---------------------------------------------------------------- 8) 章节五 方法
para('<div class="card"><p><b>方法</b>：',
'''<div class="card"><p><b>方法</b>：P(h) = P₀ × 季节比 × (1+天气冲击×衰减) × (1+动量) × (1+节日脉冲)，P₀=3.55（12-01 一手核验锚定），天气冲击取 __DATE2__ 鲜抓 16 天逐日预报（近端距平 __ANOM3__℃、3 天降水 __P3__mm 驱动），超出预报期用气候态推演。红黑按比价折算。</p>''')

# ---------------------------------------------------------------- 9) 章节八 结论 / 风险 / 建议
para('<p><b>本地结论</b>：',
'''<p><b>本地结论</b>：① 11-14 红香葱上破 3.45→3.65 后，11-15 至 11-28 连续持平（平台十五日），11-29 回落至 3.55，11-30 与 12-01 连续两日持平 <span class="hl">（平台终结后企稳第三日）</span>，官方总评「小香葱平稳」；② 黑葱 11-29 跳涨至 3.1-3.5 / 均价 3.36，11-30 与 12-01 持平确认，全省综合黑葱 3.1-3.5 与泸西/通海对齐、口径无分歧；③ <span class="hl">王旗营销地小葱 4.00→4.50（+12.5%，价升量升）</span>，报表前一日量 60 吨为 11-30 实际成交（上期 20 吨系 11-29 口径、不同交易日不混算），销地价高于产地 0.95，同文转载待独立复核；④ 隔年精确同日 2025-12-01 泸西红 4.55 / 黑 3.96 / 王旗营 4.00，本期红同比 -22.0%、黑 -15.2%、王旗营 <span class="hl">+12.5%（首次转正）</span>；⑤ 本地近端距平 __ANOM3__℃、3 天降水 __P3__mm，最低温 __COLD_DATE__ __COLD_TMIN__℃（>0℃ 无本地霜冻）。⑥ 上期第 43 期全局短日期漂移造成的 11-30 数据误标 12-01，本期已按真实数据日纠偏 27 行并追加 note，确保同日不混算。</p>''')

para('<p><b>风险预警</b>：',
'''<p><b>风险预警</b>：综合风险等级 <span class="hl">高（第 38 期）</span>。价格单高（3.55 低于成本线 29%）、需求侧「中」（王旗营 4.50 价升量升、同比首次转正，由中-高下调；但同文转载缺独立双源、roundup 未发布）；天气/生产「中-高」（近端距平 __ANOM3__℃ 偏暖、3 天无雨但大风 __GALE3__ 天、预报期累计 __GALE16__ 天）；流通传导「中-高」（挂牌-成交价差宽，roundup 未发布）。</p>''')

para('<p class="warn"><b>建议措施</b>：',
'''<p class="warn"><b>建议措施</b>：种植端按本报告 16 天预报安排采收与入库预冷（16 天累计 __RAIN16__mm、__RAIND16__ 雨日、无强降水，最冷 __COLD_DATE__ 仍 >0℃ 无本地霜冻，田间采收窗口良好；但预报期大风 __GALE16__ 天且近端偏暖 __ANOM3__℃，需加固设施、减少失水与机械损伤）；流通端对王旗营 4.50 的价升量升按「反弹待独立复核」跟踪，下一交易日省级表与农业农村部小葱 roundup 若确认跌破 4.00 则应下调销地预期，产地端红葱 3.55 已连续三日企稳、不宜追涨；黑葱 3.36 跳涨后企稳第三日、全省综合口径已对齐，跨区套利仍需按实盘核验。</p>''')

# ---------------------------------------------------------------- 10) 风险表（整块替换，保留 @@ 占位符）
NEW_RISK = '''risk_html = ("<table style='border-collapse:collapse;width:100%;font-size:13px'>"
    "<tr style='background:#f3f6fb'><th style='padding:6px 8px;border:1px solid #e3e8ef'>分项</th><th style='padding:6px 8px;border:1px solid #e3e8ef'>等级</th><th style='padding:6px 8px;border:1px solid #e3e8ef'>说明</th></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>价格</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#e0533d;font-weight:700'>高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>红 3.55 低于 5.0 成本线 29%、黑 3.36 低约 33%；12-01 红黑双持平，平台终结后企稳第三日</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>需求侧</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#2e8b57;font-weight:700'>中</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>王旗营小葱 4.00→4.50（+12.5%；省级表与地慧数农同文转载非独立双源，报表原文可核），报表前一日量 60 吨为 11-30 实际成交、价升量升；销地价高于产地 0.95 元/公斤，同比首次转正，风险由中-高下调至中待独立复核，roundup 未发布</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>天气/生产</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#d98a00;font-weight:700'>中-高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>近端距平 @@ANOM3@@℃ 偏暖 + 3 天降水 @@P3@@mm（无雨），预报期累计大风 @@GALE16@@ 天，蒸腾加剧需防失水；16 天累计 @@RAIN16@@mm、无强降水过程</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>低温霜冻</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#2e8b57;font-weight:700'>低</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>全程最低 @@COLD_DATE@@ @@COLD_TMIN@@℃（>0℃ 无本地霜冻）；12-02 鲜抓灾害云南 0 条、红河州/泸西本县无独立生效预警，主产区相关 10 条为江苏/安徽/贵州大雾与道路结冰</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>流通传导</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#d98a00;font-weight:700'>中-高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>挂牌-成交价差宽，产销传导不畅；全国小葱 roundup 本期未发布（仅命中「葱」大葱口径 16 家表，按口径隔离不混用），仅 10 家实际命中单点，不发布全国加权均价</td></tr>"
    "<tr style='background:#fff4f2'><td style='padding:6px 8px;border:1px solid #e3e8ef;font-weight:700'>综合</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#e0533d;font-weight:800;font-size:15px'>高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>价格单高 + 需求侧转强待独立复核（连续第 38 期）</td></tr>"
    "</table>")'''
slice_rep('risk_html = ("<table', '"</table>")', NEW_RISK)

# ---------------------------------------------------------------- 11) 页脚
rep('<div class="foot">本报告由 WorkBuddy 自动化任务（376dffed）生成，仅供参考，不构成投资建议。口径、估算与风险等级详见正文与 xiangcong_2026-12-02.json。预测含置信度说明，需滚动修正。</div>',
    '<div class="foot">本报告由 WorkBuddy 自动化任务（376dffed）生成，仅供参考，不构成投资建议。口径、估算与风险等级详见正文与 xiangcong_2026-12-02.json。<b>本次假设回执</b>：①数据日取 2026-12-01 一手核验（非 12-02 当日，当日价表 00:00 未发布）；②近 30 日气候态基准沿用 12-01 快照（本轮子接口超时）；③上期 11-30 错位日期已纠偏、不插补缺失价；④同文转载不作独立双源、roundup 缺失不发布全国加权均价。预测含置信度说明，需滚动修正。</div>')

io.open(os.path.join(BASE, "gen_xc_1202_report.py"), "w", encoding="utf-8").write(s)
print("[OK] wrote gen_xc_1202_report.py", len(s), "chars")
