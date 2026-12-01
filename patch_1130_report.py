# -*- coding: utf-8 -*-
"""从 gen_xc_1129_report.py 精确派生 gen_xc_1130_report.py（数据日 2026-11-29）。"""
import io, os

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "gen_xc_1129_report.py")
DST = os.path.join(BASE, "gen_xc_1130_report.py")
s = io.open(SRC, encoding="utf-8").read()


def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, "rep expected %d got %d for: %s" % (cnt, n, old[:100])
    s = s.replace(old, new)


def repl_line(prefix, newline, cnt=1):
    """替换以 prefix 开头的整行（忽略行首空白）。"""
    global s
    lines = s.split("\n")
    found = 0
    for i, l in enumerate(lines):
        if l.strip().startswith(prefix):
            lines[i] = newline
            found += 1
    assert found == cnt, "repl_line expected %d got %d for: %s" % (cnt, found, prefix[:90])
    s = "\n".join(lines)


def slice_rep(start, end, new):
    global s
    i = s.index(start)
    j = s.index(end, i) + len(end)
    s = s[:i] + new + s[j:]


# 1) 头部
rep('"""香葱行情分析 · 2026-11-29 报告生成（八章 / 8 SVG 图表），读取 xiangcong_2026-11-29.json。"""',
    '"""香葱行情分析 · 2026-11-30 报告生成（八章 / 8 SVG 图表），读取 xiangcong_2026-11-30.json。"""')
rep('"xiangcong_2026-11-29.json"', '"xiangcong_2026-11-30.json"')
rep('CUR_RED, CUR_BLK = 3.65, 2.76', 'CUR_RED, CUR_BLK = 3.55, 3.36')
rep('DATA_DATE = "2026-11-28"', 'DATA_DATE = "2026-11-29"')
rep('''struct = [
    ("泸西产地红香葱", CUR_RED), ("全国28种蔬菜(11-27)", 4.24),
    ("东瓦窑小葱(单点)", 7.60), ("九江琵琶湖小葱", 7.00),
    ("白沙洲小葱(单点)", 6.00), ("王旗营销地小葱", 4.00),
    ("苏州南环桥小葱", 3.50), ("全省综合红香葱", 3.55),
]''',
    '''struct = [
    ("泸西产地红香葱", CUR_RED), ("全国28种蔬菜(11-27)", 4.24),
    ("重庆吉之汇小葱", 7.60), ("东瓦窑小葱(单点)", 7.60),
    ("安吉农批小葱", 7.50), ("海口江楠小葱", 6.68),
    ("武威昊天小葱", 5.70), ("邯郸南大堡香葱", 4.80),
    ("新发地小葱(单点)", 4.00), ("王旗营销地小葱", 3.80),
    ("鞍山宁远小葱", 2.50), ("全省综合红香葱", 3.55),
]''')

# 2) 天气/灾害路径
rep('weather_2026-11-29.json', 'weather_2026-11-30.json')
rep('weather_2026-11-28.json', 'weather_2026-11-29.json')
rep('disaster_2026-11-29.json', 'disaster_2026-11-30.json')
rep('disaster_2026-11-28.json', 'disaster_2026-11-29.json')

# 3) 风险表四行
repl_line('"<tr><td style=\'padding:6px 8px;border:1px solid #e3e8ef\'>价格</td>',
    '    "<tr><td style=\'padding:6px 8px;border:1px solid #e3e8ef\'>价格</td><td style=\'padding:6px 8px;border:1px solid #e3e8ef;color:#e0533d;font-weight:700\'>高</td><td style=\'padding:6px 8px;border:1px solid #e3e8ef\'>红 3.55 低于 5.0 成本线 29%、黑 3.36 低约 33%；11-29 红较 3.65 回落 2.7%（平台终结）、黑跳涨 21.7%，仍处低位</td></tr>"')
repl_line('"<tr><td style=\'padding:6px 8px;border:1px solid #e3e8ef\'>需求侧</td>',
    '    "<tr><td style=\'padding:6px 8px;border:1px solid #e3e8ef\'>需求侧</td><td style=\'padding:6px 8px;border:1px solid #e3e8ef;color:#d98a00;font-weight:700\'>中-高</td><td style=\'padding:6px 8px;border:1px solid #e3e8ef\'>王旗营小葱 4.00→3.80（-5.0%，结束四连升；省级表两转载号同文，农业农村部信息中心单市场表独立互证），前一日量 20→25 吨（+25%）价减量升；销地价高于产地 0.25 元/公斤，roundup 未发布</td></tr>"')
repl_line('"<tr><td style=\'padding:6px 8px;border:1px solid #e3e8ef\'>低温霜冻</td>',
    '    "<tr><td style=\'padding:6px 8px;border:1px solid #e3e8ef\'>低温霜冻</td><td style=\'padding:6px 8px;border:1px solid #e3e8ef;color:#2e8b57;font-weight:700\'>低</td><td style=\'padding:6px 8px;border:1px solid #e3e8ef\'>全程最低 @@COLD_DATE@@ @@COLD_TMIN@@℃（>0℃ 无本地霜冻）；本轮 11-30 鲜抓灾害云南 0 条、红河州/泸西本县无独立生效预警，主产区相关 7 条均为广东森林火险</td></tr>"')
repl_line('"<tr style=\'background:#fff4f2\'><td',
    '    "<tr style=\'background:#fff4f2\'><td style=\'padding:6px 8px;border:1px solid #e3e8ef;font-weight:700\'>综合</td><td style=\'padding:6px 8px;border:1px solid #e3e8ef;color:#e0533d;font-weight:800;font-size:15px\'>高</td><td style=\'padding:6px 8px;border:1px solid #e3e8ef\'>价格单高 + 需求侧价减量升转弱（连续第 36 期）</td></tr>"')

# 4) HTML 正文段落
KPI_OLD = ''' <div><b>3.65</b><small>泸西 红香葱 元/公斤（均价，较 11-27 持平·平台第十五日）</small></div>
 <div><b>2.76</b><small>泸西 黑香葱 元/公斤（持平）</small></div>
 <div><b>4.24</b><small>全国28种蔬菜 元/公斤（11-27最近可得·日环比+0.7%）</small></div>
 <div><b>高</b><small>综合风险等级（价格单高·需求侧待复核）</small></div>'''
KPI_NEW = ''' <div><b>3.55</b><small>泸西 红香葱 元/公斤（均价，较 11-28 下跌 2.7%·平台终结）</small></div>
 <div><b>3.36</b><small>泸西 黑香葱 元/公斤（较 11-28 跳涨 21.7%）</small></div>
 <div><b>4.24</b><small>全国28种蔬菜 元/公斤（11-27最近可得·周报4.20）</small></div>
 <div><b>高</b><small>综合风险等级（价格单高·需求侧转弱）</small></div>'''
rep(KPI_OLD, KPI_NEW)

repl_line('<p>① <b>价格</b>：',
    '<p>① <b>价格</b>：数据日 11-29 泸西红香葱 3.3-3.7 / 均价 <span class="hl">3.55</span>，较 11-28 的 3.65 下跌 <span class="hl">2.7%</span>，结束连续十五日 3.65 平台（首次下行）；红仍低于 5.0 成本线 <span class="hl">29%</span>、黑 3.36 低约 33%。通海红 3.3-3.7 / 黑 3.1-3.5 同步上移，华磷黑葱 3.1-3.3（昨 3.3）、白铁杆 3.1-3.3、红香葱 3.4-3.7，黑葱包地价 OCR「360 0-4000」有歧义（昨 4000）。★全省综合表黑葱仍 2.5-2.9（中值 2.70），与泸西/通海/华磷 3.1-3.5 冲突，按只并列不平均处理，不虚构统一值。</p>')

repl_line('<p>② <b>需求侧</b>：',
    '<p>② <b>需求侧</b>：<span class="hl">王旗营小葱 4.00→3.80（-5.0%，结束连续第四日上行）</span>，省级菜价表 mid=2247490755 / 景臻 mid=2247514104 同文转载、非独立双源，但证券之星 IG2026112900002246（农业农村部信息中心）独立互证 3.80；前一日交易量 <span class="hl">20→25 吨（+25%）</span>，呈价减量升。销地价<span class="hl">高于产地 0.25 元/公斤</span>（价差较上期 0.35 收窄）。全国小葱 roundup 本期<span class="hl">未发布</span> → 不沿用上期家数/均值、不虚构全国加权均价，改用 9 家实际命中销地单点（鞍山 2.50 / 王旗营 3.80 / 新发地 4.00 / 邯郸 4.80 / 武威 5.70 / 海口 6.68 / 安吉 7.50 / 东瓦窑 7.60 / 重庆 7.60）。宏观 28 种蔬菜均价 11-29 未发布，最近可得 11-27 为 4.24（+0.7%，200 指数 113.14 / 菜篮子 113.00），周报口径本周 28 种周均 4.20；当日云南总评「大利黄白奶白小幅下滑、小菜类平稳、鸡窝菜红珊瑚持续上涨、夹豆甜豆走高、小香葱小涨」。</p>')

repl_line('<p>④ <b>预测</b>：',
    '<p>④ <b>预测</b>：六档中枢（红）__FCLINE__ 元/公斤，模型锚定 3.55、近端距平 __ANOM3__℃；产地红跌黑涨 + 销地价减量升，综合风险维持<span class="hl">高</span>（连续第 36 期）。</p>')

rep('<p><b>泸西（11-29 起 16 天）</b>', '<p><b>泸西（11-30 起 16 天）</b>')
rep('<p><b>定性补充（本期以 11-28 鲜抓快照为准）</b>', '<p><b>定性补充（本期以 11-30 鲜抓快照为准）</b>')

repl_line('<p><b>近 20 日</b>：',
    '<p><b>近 20 日</b>：泸西红香葱自 9 月末 7.0 高位，10 月下旬急跌至 3.8，10-31 起锁定 3.45 平台（连续 13 个报价日），11-14 上破至 3.65、11-15 至 11-28 连续持平确认（平台第十五日），11-29 回落至 3.55（平台终结）；黑香葱 2.5-2.9 长期横盘后 11-29 跳涨至 3.1-3.5 / 均价 3.36。</p>')

repl_line('<p><b>五年同期</b>：',
    '<p><b>五年同期</b>：2026 年 11 月中旬 3.65 曾为近五年（2022-2026）<span class="hl">绝对最低</span>，11-29 进一步回落至 3.55；对隔年精确同日 2025-11-29 泸西红 4.55 同比 <span class="hl">-22.0%</span>、黑 3.96 同比 -15.2%，王旗营小葱 4.60→3.80 同比 <span class="hl">-17.4%</span>（去年为高基数，跌幅不宜全归因本年度供给恶化；五年同期图沿用 11 月中旬 5.65 口径，与隔年精确同日不同口径不混用）。</p>')

repl_line('<div class="card"><p>本期采集的泸西产地红香葱 3.65',
    '<div class="card"><p>本期采集的泸西产地红香葱 3.55，低于全国 28 种蔬菜参考 4.24、销地单点重庆/东瓦窑 7.60 / 安吉 7.50 / 海口 6.68 / 武威 5.70 / 邯郸 4.80 / 新发地 4.00，高于鞍山 2.50；王旗营销地小葱 <span class="hl">3.80</span> 高于产地 0.25。全国小葱 roundup 本期未发布，9 家实际命中销地单点离散约 3.0 倍（7.60/2.50，单点非全国样本、不发布加权均价）；王旗营 3.80 结束四连升且量能 20→25 吨回补（+25%），销地价<span class="hl">高于产地 0.25 元/公斤</span>，印证「产地红跌黑涨 + 销地价减量升」，官方单市场表独立互证但需求转弱需下一交易日确认。</p>')

repl_line('<div class="card"><p><b>方法</b>：',
    '<div class="card"><p><b>方法</b>：P(h) = P₀ × 季节比 × (1+天气冲击×衰减) × (1+动量) × (1+节日脉冲)，P₀=3.55（11-29 一手核验锚定），天气冲击取 __DATE2__ 鲜抓 16 天逐日预报（近端距平 __ANOM3__℃、3 天降水 __P3__mm 驱动），超出预报期用气候态推演。红黑按比价折算。</p>')

repl_line('<div class="note">情景（红香葱）：',
    '<div class="note">情景（红香葱）：中性（产地回落 + 销地转弱延续）、偏强（低温霜冻超预期 + 南菜北运订单实质启动，中枢上修 0.2-0.4）、偏弱（集中上量踩踏 + 需求侧走弱延续，下修 0.2-0.3）。3 月档目标日 __M3DATE__ 处春节后，节日脉冲衰减 + 2 月季节因子回落，中枢较 2 月档回落属正常节后路径。成本线 5.0 在六档内均未触及，最早需待 2027 春节后。</div>')

repl_line('<p><b>本地结论</b>：',
    '<p><b>本地结论</b>：① 11-14 红香葱上破 3.45→3.65 后，11-15 至 11-28 连续持平确认（平台第十五日），11-29 回落至 <span class="hl">3.55（-2.7%，平台终结）</span>，官方总评「大利黄白奶白小幅下滑、小菜类平稳、鸡窝菜红珊瑚持续上涨、夹豆甜豆走高、小香葱小涨」，属试探性上调后首次回吐；② 黑葱由 2.5-2.9 跳涨至 3.1-3.5 / 均价 3.36（+21.7%），华磷 3.1-3.3 / 白铁杆 3.1-3.3 持平、包地价 OCR 有歧义，领先信号与现货方向趋同；③ 全省综合红 3.4-3.7 与泸西对齐，但综合黑葱 2.5-2.9 与泸西 3.1-3.5 冲突并列；④ <span class="hl">王旗营销地小葱 4.00→3.80（-5.0%，价减量升：20→25 吨，+25%）</span>，销地价高于产地 0.25，官方单市场表独立互证，但 roundup 缺失、需求转弱待复核；⑤ 本地近端距平 __ANOM3__℃、3 天降水 __P3__mm，最低温 __COLD_DATE__ __COLD_TMIN__℃（>0℃ 无本地霜冻）。</p>')

repl_line('<p><b>风险预警</b>：',
    '<p><b>风险预警</b>：综合风险等级 <span class="hl">高（第 36 期）</span>。价格单高（3.55 低于成本线 29%）、需求侧「中-高」（王旗营 3.80 价减量升，官方单市场表互证但同文转载需复核、roundup 未发布）；天气/生产「中-高」（近端距平 __ANOM3__℃、3 天无雨但大风 __GALE3__ 天、预报期累计 __GALE16__ 天，11-30 鲜抓灾害云南 0 条，主产区相关为广东森林火险）；流通传导「中-高」（挂牌-成交价差宽，roundup 未发布）。</p>')

repl_line('<p class="warn"><b>建议措施</b>：',
    '<p class="warn"><b>建议措施</b>：种植端按本报告 16 天预报安排采收与入库预冷（16 天累计 __RAIN16__mm、__RAIND16__ 雨日、无强降水，最冷 __COLD_DATE__ 仍 >0℃ 无本地霜冻，田间采收窗口良好；但预报期大风 __GALE16__ 天，需加固设施、减少失水与机械损伤）；流通端对王旗营 3.80 的价减量升按「需求转弱」跟踪，下一交易日省级表与农业农村部小葱 roundup 若确认跌破 3.50 则应下调销地预期，产地端红葱 3.55 已回吐、不宜追涨；黑葱 3.36 跳涨与全省综合 2.5-2.9 冲突，以泸西本地实盘为准、跨区套利需先核实口径。</p>')

# 5) 来源回退文案
rep('沿用 11-28 中央气象台/Open-Meteo 快照', '沿用 11-29 中央气象台/Open-Meteo 快照')
rep('"11-28 中央气象台快照（本轮 findAlarm 重试超时，未虚构条数）"', '"11-29 中央气象台快照（本轮 findAlarm 重试超时，未虚构条数）"')

# 6) WXQUAL 改为完全动态（禁止硬编码天气/灾种/省份）
slice_rep(' "__WXQUAL__": (',
          '                    "/".join(sorted(set(x.get("province", "") + x.get("hazard", "") for x in PROD_HITS))[:4]) or "无")),',
''' "__WXQUAL__": ("本期定性以 %s 鲜抓快照为准：未来 3 天%s、最高温距平 %+.1f℃、三日累计降水 %.1fmm、大风 %d 天（最大风速 %.1fkm/h）；"
                 "16 天累计 %.1fmm / %d 雨日、%s，最冷 %s 为 %s℃（%s）；"
                 "全国预警 %d 条中<span class='hl'>%s</span>主导（%s 居前），主产区相关 %d 条为%s，%s。"
                 % (TODAY, "/".join(d.get("weather", "") for d in core["daily"][:3]), ANOM3, P3,
                    w3["gale_days"], w3["wind_max"], RAIN16, RAIND16,
                    ("有 %d 天达强降水阈值" % HEAVY) if HEAVY else "无强降水过程",
                    COLD_DATE, COLD_TMIN,
                    "无本地霜冻" if (COLD_TMIN is not None and COLD_TMIN > 0) else "注意霜冻风险",
                    dz.get("total", 0), dz.get("hazard_stats", [["未知", 0]])[0][0],
                    "/".join("%s%d" % (p, n) for p, n in dz.get("province_stats", [])[:3]),
                    len(PROD_HITS),
                    "/".join(sorted(set(x.get("province", "") + x.get("hazard", "") for x in PROD_HITS))[:4]) or "无",
                    _yn_desc)),''')

# 7) 页脚文件名
rep('xiangcong_2026-11-29.json', 'xiangcong_2026-11-30.json')

io.open(DST, "w", encoding="utf-8").write(s)
print("[OK] wrote", DST, len(s), "chars")
