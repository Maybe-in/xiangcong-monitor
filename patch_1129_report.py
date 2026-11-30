# -*- coding: utf-8 -*-
"""从 gen_xc_1128_report.py 精确派生 gen_xc_1129_report.py（按行号切片，自底向上替换）。"""
import io, os
BASE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(BASE, "gen_xc_1129_report.py")
lines = io.open(P, encoding="utf-8").read().split("\n")

def rep_lines(a, b, new):
    assert 1 <= a <= b <= len(lines), (a, b, len(lines))
    lines[a-1:b] = new.split("\n")

WXQUAL = ''' "__WXQUAL__": ("本期定性以 11-29 鲜抓快照为准：未来 3 天晴/阴/阴、最高温距平 %+.1f℃、三日累计降水 %.1fmm（无雨）但大风 %d 天（12-01 起风力增至 %.1fkm/h）；"
                 "16 天累计 %.1fmm / %d 雨日、无强降水过程，最冷 %s 为 %s℃（>0℃ 无本地霜冻），田间采收窗口良好但需防大风失水与设施损伤；"
                 "全国预警 %d 条中<span class='hl'>%s</span>绝对主导（%s 居前），主产区相关 %d 条为%s，云南本轮 0 条；"
                 "前一日 11-27 泸西县曾发大雾黄色预警（8 个乡镇浓雾 12 小时），属短时物流扰动而非生产端冲击，北方大风利多南菜北运。"
                 % (ANOM3, P3, w3["gale_days"], w3["wind_max"], RAIN16, RAIND16, COLD_DATE, COLD_TMIN,
                    dz.get("total", 0), dz.get("hazard_stats", [["未知", 0]])[0][0],
                    "/".join("%s%d" % (p, n) for p, n in dz.get("province_stats", [])[:3]),
                    len(PROD_HITS),
                    "/".join(sorted(set(x.get("province", "") + x.get("hazard", "") for x in PROD_HITS))[:4]) or "无")),'''

MAP = '''MAP = {
 "__TODAY__": TODAY, "__DATA_DATE__": DATA_DATE, "__GEN__": GEN, "__DATE2__": TODAY,
 "__WXSRC__": WX_SRC, "__DZSRC__": DZ_SRC,
 "__CHARTA__": chartA, "__CHARTB__": chartB, "__CHARTC__": chartC, "__CHARTD__": chartD,
 "__CHARTE__": chartE, "__CHARTF__": chartF, "__CHARTG__": chartG, "__CHARTH__": chartH,
 "__WINROWS__": win_rows, "__FCROWS__": fc_rows, "__VARROWS__": var_rows, "__PROVROWS__": prov_rows,
 "__PROVCNT__": str(len(prov_counter)), "__RISK__": risk_html, "__DZROWS__": dz_rows or "<tr><td colspan='3' style='padding:4px 8px;border:1px solid #e3e8ef'>无</td></tr>",
 "__WXTEXT__": WXTEXT, "__DZTEXT__": DZ_DESC, "__HEAVY__": str(HEAVY), "__CLIM__": "%.1f" % clim,
 "__HEAVYDESC__": HEAVYDESC, "__HAZTEXT__": HAZTEXT,
 "__P3__": "%.1f" % P3, "__RAIN16__": "%.1f" % RAIN16, "__RAIND16__": str(RAIND16),
 "__ANOM3__": "%+.1f" % ANOM3, "__COLD_DATE__": COLD_DATE, "__COLD_TMIN__": str(COLD_TMIN),
 "__PEAK_DATE__": PEAK_DATE, "__PEAK_MM__": "%.1f" % PEAK_MM, "__FCLINE__": FCLINE,
 "__GALE3__": str(w3["gale_days"]), "__GALE16__": str(core["windows"]["m1"]["gale_days"]),
 "__M3DATE__": fc[-1]["target_date"],
 "__FROSTNOTE__": "无本地霜冻" if (COLD_TMIN is not None and COLD_TMIN > 0) else "注意霜冻风险",
''' + WXQUAL + '''
}'''

YN_HAZ = '''_yn_desc = (("云南本轮 %d 条（%s），泸西本县无独立生效预警，本地供给端无直接冲击但需关注省内高风险区" % (YN_TOTAL, YN_NOTE))
            if YN_TOTAL > 0 else "云南本轮 0 条，红河州/泸西本县无独立生效预警，本地供给端无直接冲击")'''

RISK_ROWS = '''    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>价格</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#e0533d;font-weight:700'>高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>红 3.65 低于 5.0 成本线 27%、黑 2.76 低约 45%；自 11-14 上破后 11-15 至 11-28 连续持平（平台第十五日），仍处低位</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>需求侧</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#d98a00;font-weight:700'>中-高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>王旗营小葱 3.80→4.00（+5.3%，连续第四日上行；省级表两转载号同文，农业农村部信息中心单市场表独立互证），前一日量 50→20 吨（-60%）价升量骤减；销地价高于产地 0.35 元/公斤，roundup 未发布仍需复核</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>天气/生产</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#d98a00;font-weight:700'>中-高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>近端距平 @@ANOM3@@℃ 偏低 + 3 天降水 @@P3@@mm（无雨），但近端大风 @@GALE3@@ 天、预报期累计 @@GALE16@@ 天，蒸腾加剧需防失水；16 天累计 @@RAIN16@@mm、无强降水过程</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>低温霜冻</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#2e8b57;font-weight:700'>低</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>全程最低 @@COLD_DATE@@ @@COLD_TMIN@@℃（>0℃ 无本地霜冻）；本轮 11-29 鲜抓灾害云南 0 条，前一日 11-27 泸西县曾发大雾黄色预警（8 个乡镇浓雾），短时运输扰动、非生产端冲击</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>流通传导</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#d98a00;font-weight:700'>中-高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>国资云农地头大宗价断更，挂牌-成交价差宽，产销传导不畅；全国小葱 roundup 本期未发布（多轮检索仅命中各单市场表），仅 9 家实际命中销地单点，不发布全国加权均价</td></tr>"
    "<tr style='background:#fff4f2'><td style='padding:6px 8px;border:1px solid #e3e8ef;font-weight:700'>综合</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#e0533d;font-weight:800;font-size:15px'>高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>价格单高 + 需求侧价升量骤减待复核（连续第 35 期）</td></tr>"'''

RISK_REPLACE = '''risk_html = (risk_html.replace("@@ANOM3@@", "%+.1f" % ANOM3)
             .replace("@@P3@@", "%.1f" % P3)
             .replace("@@RAIN16@@", "%.1f" % RAIN16)
             .replace("@@PEAK_MM@@", "%.1f" % PEAK_MM)
             .replace("@@COLD_DATE@@", COLD_DATE)
             .replace("@@GALE3@@", str(w3["gale_days"]))
             .replace("@@GALE16@@", str(core["windows"]["m1"]["gale_days"]))
             .replace("@@COLD_TMIN@@", str(COLD_TMIN)))'''

KPI = ''' <div><b>3.65</b><small>泸西 红香葱 元/公斤（均价，较 11-27 持平·平台第十五日）</small></div>
 <div><b>2.76</b><small>泸西 黑香葱 元/公斤（持平）</small></div>
 <div><b>4.24</b><small>全国28种蔬菜 元/公斤（11-27最近可得·日环比+0.7%）</small></div>
 <div><b>高</b><small>综合风险等级（价格单高·需求侧待复核）</small></div>'''

P1 = '''<p>① <b>价格</b>：数据日 11-28 泸西红香葱 3.4-3.7 / 均价 <span class="hl">3.65</span>，与 11-27 完全持平，为 3.65 平台<span class="hl">连续第十五日确认</span>；红仍低于 5.0 成本线 <span class="hl">27%</span>、黑 2.76 低约 <span class="hl">45%</span>。全省综合红 3.4-3.7（中值 3.55）双源同文、与泸西对齐；华磷表黑葱 3.1-3.3（昨 3.3）、白铁杆 3.1-3.3（昨 3.3，持平）、红香葱 3.4-3.7、黑葱包地价 <span class="hl">约3600-4000 元/亩</span>（OCR「360/0-4000」有歧义、昨 4000），领先信号与现货横盘背离延续。</p>'''

P2 = '''<p>② <b>需求侧</b>：<span class="hl">王旗营小葱 3.80→4.00（+5.3%，连续第四日上行）</span>，省级菜价表 mid=2247490751 / 云南菜价 mid=2653645947 同文转载、非独立双源，但证券之星 IG2026112800007833（农业农村部信息中心）独立互证 4.00；前一日交易量 <span class="hl">50→20 吨（-60%）</span>，呈价升量骤减。产地横盘而销地再上台阶，销地价<span class="hl">高于产地 0.35 元/公斤</span>（价差较上期 0.15 扩大）。全国小葱 roundup 本期<span class="hl">未发布</span>（多轮检索仅命中各单市场表）→ 按 data-analysis 缺失只标注不插补：不沿用上期家数/均值、不虚构全国加权均价，改用 9 家实际命中销地单点（苏州 3.50 / 王旗营 4.00 / 周谷堆 4.50 / 南庄兜 4.80 / 汕头 5.00 / 白沙洲 6.00 / 京西 6.00 / 九江 7.00 / 东瓦窑 7.60）。宏观 28 种蔬菜均价 11-28 未发布，最近可得 11-27 为 4.24（日环比 +0.7%，200 指数 113.14 / 菜篮子 113.00）；当日云南总评「叶菜持平、红珊瑚苦菊罗纹鸡窝菜上涨、松花微掉、小瓜下滑」，品种特异性弱势延续。</p>'''

P4 = '''<p>④ <b>预测</b>：六档中枢（红）__FCLINE__ 元/公斤，模型锚定 3.65、近端距平 __ANOM3__℃；产地横盘 + 销地价升量骤减，综合风险维持<span class="hl">高</span>（连续第 35 期）。</p>'''

NEAR = '''<p><b>近 20 日</b>：泸西红香葱自 9 月末 7.0 高位，10 月下旬急跌至 3.8，10-31 起锁定 3.45 平台（连续 13 个报价日），11-14 上破至 3.65、11-15 至 11-28 连续持平确认（平台第十五日）；黑香葱 2.5-2.9 区间持平。</p>'''

YOY = '''<p><b>五年同期</b>：2026 年 11 月中旬 3.65 为近五年（2022-2026）<span class="hl">绝对最低</span>；对隔年精确同日 2025-11-28 泸西红 4.85 同比 <span class="hl">-24.7%</span>、黑 3.96 同比 -30.3%，王旗营小葱 4.60→4.00 同比 <span class="hl">-13.0%</span>（去年为高基数，跌幅不宜全归因本年度供给恶化；五年同期图沿用 11 月中旬 5.65 口径，与隔年精确同日不同口径不混用）。</p>'''

STRUCT_P = '''<div class="card"><p>本期采集的泸西产地红香葱 3.65，低于全国 28 种蔬菜参考 4.24、销地单点东瓦窑 7.60 / 九江 7.00 / 白沙洲 6.00 / 京西 6.00 / 汕头 5.00 / 南庄兜 4.80 / 周谷堆 4.50，高于苏州南环桥 3.50 与全省综合红香葱 3.55；王旗营销地小葱 <span class="hl">4.00</span> 接近产地+0.35。全国小葱 roundup 本期未发布，9 家实际命中销地单点离散约 2.2 倍（7.60/3.50，单点非全国样本、不发布加权均价）；王旗营 4.00 连续第四日上行且量能 50→20 吨骤减（-60%），销地价<span class="hl">高于产地 0.35 元/公斤</span>，印证「产地横盘 + 销地价升量骤减」，官方单市场表独立互证但需求改善强度仍需下一交易日确认。</p>'''

METHOD = '''<div class="card"><p><b>方法</b>：P(h) = P₀ × 季节比 × (1+天气冲击×衰减) × (1+动量) × (1+节日脉冲)，P₀=3.65（11-28 一手核验锚定），天气冲击取 __DATE2__ 鲜抓 16 天逐日预报（近端距平 __ANOM3__℃、3 天降水 __P3__mm 驱动），超出预报期用气候态推演。红黑按比价折算。</p>'''

LOCAL = '''<p><b>本地结论</b>：① 11-14 红香葱上破 3.45→3.65 后，11-15 至 11-28 连续持平确认（平台第十五日），官方总评「叶菜持平、红珊瑚苦菊罗纹鸡窝菜上涨、松花微掉、小瓜下滑」，属试探性上调后低位企稳；② 黑葱 2.5-2.9 持平，华磷表黑葱 3.1-3.3、白铁杆 3.1-3.3（均较昨持平）、包地价约 3600-4000 元/亩（OCR 有歧义），领先信号与现货背离延续；③ 全省综合红 3.4-3.7 双源同文与泸西对齐；④ <span class="hl">王旗营销地小葱 3.80→4.00（+5.3%，价升量骤减：50→20 吨，-60%）</span>，销地价高于产地 0.35 元/公斤，官方单市场表独立互证，但 roundup 缺失、需求强度待复核；⑤ 本地近端距平 __ANOM3__℃、3 天降水 __P3__mm，最低温 __COLD_DATE__ __COLD_TMIN__℃（>0℃ 无本地霜冻）。</p>'''

WARN = '''<p><b>风险预警</b>：综合风险等级 <span class="hl">高（第 35 期）</span>。价格单高（3.65 低于成本线 27%）、需求侧「中-高」（王旗营 4.00 价升量骤减，官方单市场表互证但同文转载需复核、roundup 未发布）；天气/生产「中-高」（近端距平 -1.2℃、3 天无雨但大风 2 天、预报期累计 13 天，11-29 鲜抓灾害云南 0 条，前一日 11-27 泸西曾发大雾黄警）；流通传导「中-高」（挂牌-成交价差宽，roundup 未发布）。</p>'''

ADVICE = '''<p class="warn"><b>建议措施</b>：种植端按本报告 16 天预报安排采收与入库预冷（16 天累计 __RAIN16__mm、无雨日、无强降水，最冷 __COLD_DATE__ 仍 >0℃ 无本地霜冻，田间采收窗口良好；但预报期大风 __GALE16__ 天，需加固设施、减少失水与机械损伤）；流通端对王旗营 4.00 的价升量骤减先按「待复核」处理，跟踪下一交易日省级表与农业农村部小葱 roundup 是否确认（若回落至 3.50 以下则判为短时脉冲、不追涨），产地端继续按 3.65 平台出货；3.65 平台已连续十五日确认，关注能否延续（持续则六档中枢上修，回吐 3.45 则判为假突破）。</p>'''

# 自底向上替换
rep_lines(397, 417, MAP)
rep_lines(394, 396, '''WX_SRC = (("%s 中央气象台/Open-Meteo 鲜抓快照（generated_at %s）" % (TODAY, wx.get("generated_at", ""))) if WX_FRESH
          else "天气接口本轮重试超时，沿用 11-28 中央气象台/Open-Meteo 快照（generated_at %s），未虚构新数据" % wx.get("generated_at", ""))
DZ_SRC = ("中央气象台 findAlarm 鲜抓（generated_at %s）" % dz.get("generated_at", "")) if DZ_FRESH else "11-28 中央气象台快照（本轮 findAlarm 重试超时，未虚构条数）"''')
rep_lines(385, 387, YN_HAZ)
rep_lines(374, 374, '<div class="foot">本报告由 WorkBuddy 自动化任务（376dffed）生成，仅供参考，不构成投资建议。口径、估算与风险等级详见正文与 xiangcong_2026-11-29.json。预测含置信度说明，需滚动修正。</div>')
rep_lines(370, 370, ADVICE)
rep_lines(367, 367, WARN)
rep_lines(364, 364, LOCAL)
rep_lines(342, 342, METHOD)
rep_lines(337, 337, STRUCT_P)
rep_lines(323, 323, YOY)
rep_lines(321, 321, NEAR)
rep_lines(308, 308, '<p><b>泸西（11-29 起 16 天）</b>：__WXTEXT__；16 天累计 __RAIN16__mm / __RAIND16__ 雨日，峰值 __PEAK_MM__mm（__PEAK_DATE__），__HEAVYDESC__。距平基准取近 30 日实测最高温均值 __CLIM__℃。</p>')
rep_lines(303, 303, P4)
rep_lines(298, 300, P1 + "\n" + "\n" + P2)
rep_lines(292, 295, KPI)
rep_lines(260, 265, RISK_REPLACE)
rep_lines(252, 257, RISK_ROWS)
rep_lines(73, 76, '''_dzp = os.path.join(DATA, "disaster_2026-11-29.json")
DZ_FRESH = os.path.exists(_dzp)
if not DZ_FRESH:
    _dzp = os.path.join(DATA, "disaster_2026-11-28.json")''')
rep_lines(48, 51, '''_wxp = os.path.join(DATA, "weather_2026-11-29.json")
WX_FRESH = os.path.exists(_wxp)
if not WX_FRESH:
    _wxp = os.path.join(DATA, "weather_2026-11-28.json")''')
rep_lines(36, 41, '''struct = [
    ("泸西产地红香葱", CUR_RED), ("全国28种蔬菜(11-27)", 4.24),
    ("东瓦窑小葱(单点)", 7.60), ("九江琵琶湖小葱", 7.00),
    ("白沙洲小葱(单点)", 6.00), ("王旗营销地小葱", 4.00),
    ("苏州南环桥小葱", 3.50), ("全省综合红香葱", 3.55),
]''')
rep_lines(15, 15, 'DATA_DATE = "2026-11-28"')
rep_lines(11, 11, 'D = json.load(open(os.path.join(SRC, "xiangcong_2026-11-29.json"), encoding="utf-8"))')
rep_lines(2, 2, '"""香葱行情分析 · 2026-11-29 报告生成（八章 / 8 SVG 图表），读取 xiangcong_2026-11-29.json。"""')

io.open(P, "w", encoding="utf-8").write("\n".join(lines))
print("[OK] patched", P, "lines", len(lines))
