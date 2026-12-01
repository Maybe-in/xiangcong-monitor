# -*- coding: utf-8 -*-
"""从 gen_xc_1130_report.py 精确派生 gen_xc_1201_report.py（数据日 2026-11-30）。"""
import io, os
BASE = os.path.dirname(os.path.abspath(__file__))
s = io.open(os.path.join(BASE, "gen_xc_1130_report.py"), encoding="utf-8").read()
s = s.replace("2026-11-30", "2026-12-01").replace("2026-11-29", "2026-11-30")
s = s.replace("11-30", "12-01").replace("11-29", "11-30")
# 报告读取当日数据文件；天气/灾害回退路径应为上一日（11-30），短标签漂移需纠回第二处
def _fix_fallback(prefix, old, new):
    global s
    i = s.find(prefix)
    j = s.find(old, i + len(prefix))
    if j >= 0:
        s = s[:j] + new + s[j + len(old):]
_fix_fallback('_wxp = os.path.join(DATA, "weather_2026-12-01.json")', '"weather_2026-12-01.json"', '"weather_2026-11-30.json"')
_fix_fallback('_dzp = os.path.join(DATA, "disaster_2026-12-01.json")', '"disaster_2026-12-01.json"', '"disaster_2026-11-30.json"')

def slice_rep(start, end, new, cnt=1):
    global s
    n = s.count(start)
    assert n == cnt, "start expected %d got %d: %s" % (cnt, n, start[:80])
    i = s.index(start); j = s.index(end, i) + len(end)
    s = s[:i] + new + s[j:]

# 1) 文档头
s = s.replace('"""香葱行情分析 · 2026-12-01 报告生成（八章 / 8 SVG 图表），读取 xiangcong_2026-12-01.json。"""',
              '"""香葱行情分析 · 2026-12-01 报告生成（八章 / 8 SVG 图表），读取 xiangcong_2026-12-01.json（数据日 11-30）。"""', 1)

# 2) 价格结构样本
NEW_STRUCT = '''struct = [
    ("泸西产地红香葱", CUR_RED), ("全国28种蔬菜(11-30)", 4.25),
    ("东瓦窑小葱(单点)", 9.20), ("定州国际食品城香葱", 7.50),
    ("武汉白沙洲小葱", 6.00), ("武威昊天小葱", 5.70),
    ("邯郸南大堡香葱", 5.20), ("汕头批发中心小葱", 5.00),
    ("宁波三农小葱", 5.00), ("王旗营销地小葱", 4.00),
    ("全省综合红香葱", 3.55), ("全省综合黑葱", 3.30),
]

'''
slice_rep("struct = [", "# D. 六档预测", NEW_STRUCT + "# D. 六档预测")

# 3) 第一章
NEW_SEC1 = '''<h2>一、今日核心摘要</h2>
<div class="kpi">
 <div><b>3.55</b><small>泸西 红香葱 元/公斤（较 11-29 持平·平台终结后企稳第二日）</small></div>
 <div><b>3.36</b><small>泸西 黑香葱 元/公斤（较 11-29 持平·跳涨后企稳）</small></div>
 <div><b>4.25</b><small>全国28种蔬菜 元/公斤（11-30·较上周五+0.2%）</small></div>
 <div><b>高</b><small>综合风险等级（价格单高·需求侧反弹）</small></div>
</div>
<div class="card">
<p>① <b>价格</b>：数据日 11-30 泸西红香葱 3.3-3.7 / 均价 <span class="hl">3.55</span>，与 11-29 完全持平；黑 3.1-3.5 / 均价 <span class="hl">3.36</span> 亦持平。红仍低于 5.0 成本线 <span class="hl">29%</span>、黑低约 33%。通海红 3.3-3.7 / 黑 3.1-3.5、华磷黑 3.1-3.3 / 白铁杆 3.1-3.3 / 红香葱 3.4-3.7 全部持平。★上一期冲突已消解：<span class="hl">全省综合黑葱由 2.5-2.9 上修至 3.1-3.5</span>（中值 3.30），与泸西/通海/华磷对齐；黑葱包地价 OCR「400 0-4300」有歧义（昨 4000），仅供领先信号参考。</p>

<p>② <b>需求侧</b>：<span class="hl">王旗营小葱 3.80→4.00（+5.3%，重回 4.00）</span>，省级表 mid=2247490760 / 云南菜价 mid=2653645959 同文转载、非独立双源，但证券之星 IG2026113000013621（农业农村部信息中心）独立互证 4.00；前一日交易量 <span class="hl">25→20 吨（-20%）</span>，呈价升量减。销地价<span class="hl">高于产地 0.45 元/公斤</span>（价差较上期 0.25 再扩）。全国小葱 roundup 本期<span class="hl">未发布</span> → 不沿用上期家数/均值、不虚构全国加权均价，改用 9 家实际命中单点（王旗营 4.00 / 汕头 5.00 / 宁波三农 5.00 / 邯郸 5.20 / 武威 5.70 / 白沙洲 6.00 / 定州 7.50 / 东瓦窑 9.20 / 全省红 3.55）。宏观 11-30 二十八种蔬菜均价 <span class="hl">4.25</span>（较上周五 +0.2%，200 指数 113.57 / 菜篮子 113.54）；红河州 11 月蔬菜零售均价 6.01 元/公斤、环比 -2.09%。当日云南总评「包芥团生菜上扬、其他叶菜平稳、菠菜微掉、油菜心上涨、红珊瑚攀高、鸡窝菜苦菊持续上涨、小香葱平稳」。</p>

<p>③ <b>天气/灾害</b>：__WXTEXT__。__DZTEXT__</p>
<p>④ <b>预测</b>：六档中枢（红）__FCLINE__ 元/公斤，模型锚定 3.55、近端距平 __ANOM3__℃；产地红黑双持平 + 销地价升量减，综合风险维持<span class="hl">高</span>（连续第 37 期）。</p>
</div>

<h2>二、全国与泸西天气 / 灾害概况</h2>'''
slice_rep("<h2>一、今日核心摘要</h2>", "<h2>二、全国与泸西天气", NEW_SEC1)

# 4) 第三章
NEW_SEC3 = '''<h2>三、历史价格走势（12/24/36 月 → 10 年）</h2>
<div class="card">
<p><b>近 20 日</b>：泸西红香葱自 9 月末 7.0 高位，10 月下旬急跌至 3.8，10-31 起锁定 3.45 平台，11-14 上破至 3.65、11-15 至 11-28 连续持平确认（平台十五日），11-29 回落至 3.55、11-30 持平企稳（平台终结后第二日）；黑香葱 2.5-2.9 长期横盘后 11-29 跳涨至 3.1-3.5 / 均价 3.36，11-30 持平确认。</p>

<p><b>五年同期</b>：2026 年 11 月中旬 3.65 曾为近五年（2022-2026）<span class="hl">绝对最低</span>，11-29 起进一步回落至 3.55；对隔年精确同日 2025-11-30 泸西红 4.55 同比 <span class="hl">-22.0%</span>、黑 3.96 同比 -15.2%，王旗营小葱 5.00→4.00 同比 <span class="hl">-20.0%</span>（去年为高基数，跌幅不宜全归因本年度供给恶化；五年同期图沿用 11 月中旬 5.65 口径，与隔年精确同日不同口径不混用）。</p>

<p><b>长周期（模型重建）</b>：香葱无官方长期月度序列，下图为通货毛葱口径（×1.66 = 精品净葱），与预测中枢不可横比；近十年呈震荡下行，2024-08 峰值后回落，2026 年处历史低位。</p>
</div>
__CHARTA__
__CHARTB__
__CHARTF__
<table style="border-collapse:collapse;width:100%;font-size:13px;margin-top:8px">
<tr style="background:#f3f6fb"><th style="padding:5px 8px;border:1px solid #e3e8ef">窗口</th><th style="padding:5px 8px;border:1px solid #e3e8ef">区间涨跌</th><th style="padding:5px 8px;border:1px solid #e3e8ef">年化(CAGR)</th><th style="padding:5px 8px;border:1px solid #e3e8ef">均值</th><th style="padding:5px 8px;border:1px solid #e3e8ef">高低</th><th style="padding:5px 8px;border:1px solid #e3e8ef">振幅</th></tr>
__WINROWS__
</table>
<div class="note">长周期主序列用通货毛葱（元/kg）；预测与「当前中枢」用精品净葱/集散价，两者相差约 1.66 倍，报告中禁止横向混用比较。</div>

<h2>四、价格结构对比</h2>'''
slice_rep("<h2>三、历史价格走势", "<h2>四、价格结构对比", NEW_SEC3)

# 5) 第四章
NEW_SEC4 = '''<h2>四、价格结构对比</h2>
<div class="card"><p>本期采集的泸西产地红香葱 3.55，低于全国 28 种蔬菜参考 4.25、销地单点东瓦窑 9.20 / 定州 7.50 / 白沙洲 6.00 / 武威 5.70 / 邯郸 5.20 / 汕头与宁波 5.00 / 王旗营 4.00，与全省综合红 3.55 一致。全国小葱 roundup 本期未发布，9 家实际命中单点离散约 2.6 倍（9.20/3.55，单点非全国样本、不发布加权均价）；王旗营 4.00 结束上期回落并重回 4.00，量能 25→20 吨（-20%）价升量减，销地价<span class="hl">高于产地 0.45 元/公斤</span>，印证「产地双持平 + 销地反弹但量能收缩」，官方单市场表独立互证但持续性需下一交易日确认。</p>
</div>
__CHARTC__

<h2>五、未来行情预测（3天 / 7天 / 半月 / 1月 / 2月 / 3月）</h2>'''
slice_rep("<h2>四、价格结构对比", "<h2>五、未来行情预测", NEW_SEC4)

# 6) 第五章方法口径
s = s.replace("P₀=3.55（11-30 一手核验锚定）", "P₀=3.55（11-30 一手核验锚定）")

# 7) 第八章
NEW_SEC8 = '''<h2>八、泸西县专项结论与风险提示</h2>
<div class="card">
<p><b>本地结论</b>：① 11-14 红香葱上破 3.45→3.65 后，11-15 至 11-28 连续持平（平台十五日），11-29 回落至 3.55、11-30 持平 <span class="hl">（平台终结后企稳第二日）</span>，官方总评「包芥团生菜上扬、小香葱平稳」，属试探性上调后回吐企稳；② 黑葱 11-29 跳涨至 3.1-3.5 / 均价 3.36，11-30 持平确认，华磷 3.1-3.3 / 白铁杆 3.1-3.3 持平、包地价 OCR 有歧义，领先信号高位但现货未续涨；③ ★全省综合黑葱由 2.5-2.9 上修至 3.1-3.5，与泸西/通海/华磷对齐，上一期口径冲突消解；④ <span class="hl">王旗营销地小葱 3.80→4.00（+5.3%，价升量减：25→20 吨，-20%）</span>，销地价高于产地 0.45，官方单市场表独立互证，但 roundup 缺失、反弹持续性待复核；⑤ 本地近端距平 __ANOM3__℃、3 天降水 __P3__mm，最低温 __COLD_DATE__ __COLD_TMIN__℃（>0℃ 无本地霜冻）。</p>

<p><b>产业底盘</b>：泸西 46.8 万亩次、118.5 万吨、产值 36 亿元、5 万余人就业、日加工转运数千吨，为全国最大小香葱单品基地。</p>
<p><b>风险预警</b>：综合风险等级 <span class="hl">高（第 37 期）</span>。价格单高（3.55 低于成本线 29%）、需求侧「中-高」（王旗营 4.00 价升量减，官方单市场表互证但同文转载需复核、roundup 未发布）；天气/生产「中-高」（近端距平 __ANOM3__℃、3 天无雨但大风 __GALE3__ 天、预报期累计 __GALE16__ 天）；流通传导「中-高」（挂牌-成交价差宽，roundup 未发布）。</p>

__RISK__
<p class="warn"><b>建议措施</b>：种植端按本报告 16 天预报安排采收与入库预冷（16 天累计 __RAIN16__mm、__RAIND16__ 雨日、无强降水，最冷 __COLD_DATE__ 仍 >0℃ 无本地霜冻，田间采收窗口良好；但预报期大风 __GALE16__ 天，需加固设施、减少失水与机械损伤）；流通端对王旗营 4.00 的价升量减按「反弹待确认」跟踪，下一交易日省级表与农业农村部小葱 roundup 若确认跌破 3.50 则应下调销地预期，产地端红葱 3.55 已回吐企稳、不宜追涨；黑葱 3.36 跳涨后企稳，全省综合黑葱已上修至 3.1-3.5 与之对齐，口径冲突消解，跨区套利仍需按实盘核验。</p>

</div>

<div class="foot">'''
slice_rep("<h2>八、泸西县专项结论与风险提示", "<div class=\"foot\">", NEW_SEC8)

# 8) 风险表
NEW_RISK = '''risk_html = ("<table style='border-collapse:collapse;width:100%;font-size:13px'>"
    "<tr style='background:#f3f6fb'><th style='padding:6px 8px;border:1px solid #e3e8ef'>分项</th><th style='padding:6px 8px;border:1px solid #e3e8ef'>等级</th><th style='padding:6px 8px;border:1px solid #e3e8ef'>说明</th></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>价格</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#e0533d;font-weight:700'>高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>红 3.55 低于 5.0 成本线 29%、黑 3.36 低约 33%；11-30 红黑双持平，平台终结后企稳</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>需求侧</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#d98a00;font-weight:700'>中-高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>王旗营小葱 3.80→4.00（+5.3%；省级表两转载号同文，农业农村部信息中心单市场表独立互证），前一日量 25→20 吨（-20%）价升量减；销地价高于产地 0.45 元/公斤，roundup 未发布</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>天气/生产</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#d98a00;font-weight:700'>中-高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>近端距平 @@ANOM3@@℃ 偏高 + 3 天降水 @@P3@@mm（无雨），预报期累计大风 @@GALE16@@ 天，蒸腾加剧需防失水；16 天累计 @@RAIN16@@mm、无强降水过程</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>低温霜冻</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#2e8b57;font-weight:700'>低</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>全程最低 @@COLD_DATE@@ @@COLD_TMIN@@℃（>0℃ 无本地霜冻）；12-01 鲜抓灾害云南 0 条、红河州/泸西本县无独立生效预警，主产区相关 5 条为山东大风与苏川大雾</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>流通传导</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#d98a00;font-weight:700'>中-高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>国资云农地头大宗价断更，挂牌-成交价差宽，产销传导不畅；全国小葱 roundup 本期未发布（多轮检索仅命中各单市场表），仅 9 家实际命中单点，不发布全国加权均价</td></tr>"
    "<tr style='background:#fff4f2'><td style='padding:6px 8px;border:1px solid #e3e8ef;font-weight:700'>综合</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#e0533d;font-weight:800;font-size:15px'>高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>价格单高 + 需求侧价升量减待确认（连续第 37 期）</td></tr>"
    "</table>")

risk_html = (risk_html.replace("@@ANOM3@@", "%+.1f" % ANOM3)
'''
slice_rep('risk_html = ("<table', 'risk_html = (risk_html.replace("@@ANOM3@@", "%+.1f" % ANOM3)', NEW_RISK)

# 9) 建议段与页脚
s = s.replace("对王旗营 3.80 的价减量升按「需求转弱」跟踪", "对王旗营 4.00 的价升量减按「反弹待确认」跟踪")
s = s.replace("若确认跌跌破 3.50", "若确认跌破 3.50")
s = s.replace("产地端红葱 3.55 已回吐、不宜追涨；黑葱 3.36 跳涨与全省综合 2.5-2.9 冲突，以泸西本地实盘为准、跨区套利需先核实口径。",
              "产地端红葱 3.55 已回吐企稳、不宜追涨；黑葱 3.36 跳涨后企稳，全省综合黑葱已上修至 3.1-3.5 与之对齐，口径冲突消解，跨区套利仍需按实盘核验。")
s = s.replace("口径、估算与风险等级详见正文与 xiangcong_2026-12-01.json。", "口径、估算与风险等级详见正文与 xiangcong_2026-12-01.json。")

io.open(os.path.join(BASE, "gen_xc_1201_report.py"), "w", encoding="utf-8").write(s)
print("[OK] wrote gen_xc_1201_report.py", len(s), "chars")
