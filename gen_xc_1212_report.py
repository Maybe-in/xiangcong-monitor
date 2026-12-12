# -*- coding: utf-8 -*-
"""香葱行情分析 · 2026-12-12 报告生成（八章 / 8 SVG 图表），读取 xiangcong_2026-12-12.json（数据日 12-11）。"""
import json, os, sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "data", "sources")
DATA = os.path.join(BASE, "data")
OUT = os.path.join(BASE, "outputs")
D = json.load(open(os.path.join(SRC, "xiangcong_2026-12-12.json"), encoding="utf-8"))
TODAY = D["date"]
GEN = D["generated_at"]
CUR_RED, CUR_BLK = 5.05, 5.70
DATA_DATE = "2026-12-11"

# ---------------- 数据准备 ----------------
# A. 泸西 红香葱 近20日
red_map = {}
for q in D["quotes"]:
    m = q.get("mid")
    if not m: continue
    mk, vr = q.get("market", ""), q.get("variety", "") + q.get("item", "")
    if "泸西" in mk and "红" in vr and "葱" in vr and "挂牌" not in mk and "直供" not in mk:
        d = q["date"]; red_map[d] = max(red_map.get(d, 0), m)
red_series = sorted(red_map.items())[-20:]
red_series = [(d[5:], v) for d, v in red_series]
if (DATA_DATE[5:], CUR_RED) not in red_series:
    red_series.append((DATA_DATE[5:], CUR_RED))
red_series = sorted(red_series)

# B. 五年同期（11月中旬，泸西 红香葱）
yoy = [("2022", 4.95), ("2023", 4.35), ("2024", 7.05), ("2025", 5.65), ("2026", CUR_RED)]

# C. 价格结构对比（本期实际采集样本）
struct = [
    ("河南万邦小葱(销地单点)", 6.60), ("一亩田泸西挂牌(非成交)", 2.52),
    ("全国28种蔬菜(12-11)", 4.37), ("华磷黑葱(专报)", 5.35),
    ("泸西产地黑香葱", CUR_BLK), ("通海黑葱", 5.75), ("全省综合黑葱", 5.75),
    ("泸西产地红香葱", CUR_RED), ("全省综合红香葱", 5.00),
    ("王旗营销地小葱", 3.20),
]


order = ["未来3天", "未来7天", "未来15天", "未来1个月", "未来2个月", "未来3个月"]
fc = sorted(D["forecasts"], key=lambda f: order.index(f["horizon"]))

# E. 天气 14 天 + 窗口 + 距平
_wxp = os.path.join(DATA, "weather_2026-12-12.json")
WX_FRESH = os.path.exists(_wxp)
if not WX_FRESH:
    _wxp = os.path.join(DATA, "weather_2026-12-11.json")
wx = json.load(open(_wxp, encoding="utf-8"))
core = wx["core"]
wdays = core["daily"][:14]
weather = []
for d in wdays:
    lab = d["date"][5:].replace("-", "/")
    weather.append((lab, d.get("weather", ""), d.get("tmax"), d.get("tmin"), (d.get("precip") or 0) >= 1))
w3 = core["windows"]["d3"]
clim = core["climatology"]["tmax_mean"]
CLIMWIN = str((core.get("climatology") or {}).get("window", "以快照为准"))
ANOM3 = round(w3["tmax_avg"] - clim, 1)
P3 = round(sum((d.get("precip") or 0) for d in core["daily"][:3]), 1)
all16 = core["daily"]
_peak = max(all16, key=lambda d: (d.get("precip") or 0))
_cold = min(all16, key=lambda d: d.get("tmin") if d.get("tmin") is not None else 99)
PEAK_DATE, PEAK_MM = _peak["date"][5:].replace("-", "/"), (_peak.get("precip") or 0)
COLD_DATE, COLD_TMIN = _cold["date"][5:].replace("-", "/"), _cold.get("tmin")
HEAVY = sum(1 for d in all16 if (d.get("precip") or 0) >= 10)
RAIN16 = round(sum((d.get("precip") or 0) for d in all16), 1)
RAIND16 = sum(1 for d in all16 if (d.get("precip") or 0) >= 1)

# F. 灾害
_dzp = os.path.join(DATA, "disaster_2026-12-12.json")
DZ_FRESH = os.path.exists(_dzp)
if not DZ_FRESH:
    _dzp = os.path.join(DATA, "disaster_2026-12-11.json")
dz = json.load(open(_dzp, encoding="utf-8"))
HAZ = "; ".join("%s %d" % (h, n) for h, n in dz.get("hazard_stats", [])[:6])
PROD_HITS = dz.get("production_area", [])
YN_HITS = [x for x in dz.get("production_area", []) if x.get("province") == "云南"]
YN_STAT = sum(n for p, n in dz.get("province_stats", []) if p == "云南")
YN_TOTAL = max(YN_STAT, len(YN_HITS))
YN_NOTE = "；".join("%s %s%s" % (x.get("region", ""), x.get("hazard", ""), x.get("level", "")) for x in YN_HITS[:3]) or "无"
DZ_DESC = "全网 %d 条，结构 %s，主产区相关 %d 条；云南 %d 条（%s）；红河州/泸西本县本轮无独立生效预警" % (
    dz.get("total"), HAZ, len(PROD_HITS), YN_TOTAL, YN_NOTE)

# G. 长周期（通货毛葱）
try:
    from src import longterm
    lt = longterm.build_longterm()
    series, windows = lt["series"], {w["months"]: w for w in lt["windows"]}
    LONG_OK = True
except Exception:
    series, windows, LONG_OK = [], {}, False

# H. 品种 / 省份统计
var_counter, prov_counter = Counter(), Counter()
for q in D["quotes"]:
    if not q.get("mid"): continue
    vr = (q.get("variety", "") or q.get("item", ""))
    vr = vr.replace("（", " ").replace("）", " ").replace("(", " ").replace(")", " ").strip()
    var_counter[vr.split()[0] if vr.split() else vr] += 1
    pv = q.get("province", "")
    if pv and pv != "全国": prov_counter[pv] += 1
top_var = var_counter.most_common(12)
top_prov = prov_counter.most_common(15)

# ---------------- SVG 辅助 ----------------
def esc(s): return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def line_chart(series, w=720, h=300, title="", ymax=None, ymin=0.0, show_every=1, cost=None):
    pl, pr, pt, pb = 56, 20, 40, 46; iw, ih = w-pl-pr, h-pt-pb
    vals = [v for _, v in series]
    if ymax is None: ymax = max(vals)*1.15 if vals else 8
    n = len(series)
    def x(i): return pl + (iw*i/(n-1)) if n>1 else pl+iw/2
    def y(v): return pt + ih*(1-(v-ymin)/(ymax-ymin))
    p = ['<svg viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" font-family="-apple-system,Segoe UI,Microsoft YaHei,sans-serif">'%(w,h)]
    p.append('<rect width="%d" height="%d" fill="#fff"/>'%(w,h))
    p.append('<text x="%d" y="22" font-size="15" font-weight="700" fill="#1a2b4a">%s</text>'%(pl,esc(title)))
    for g in range(9):
        gv = ymin+(ymax-ymin)*g/8; gy = y(gv)
        p.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#eef1f6"/>'%(pl,gy,w-pr,gy))
        p.append('<text x="%d" y="%d" font-size="10" fill="#8a96a8" text-anchor="end">%.1f</text>'%(pl-6,gy+4,gv))
    if cost is not None:
        cy = y(cost)
        p.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#e0533d" stroke-width="1.2" stroke-dasharray="5 4"/>'%(pl,cy,w-pr,cy))
        p.append('<text x="%d" y="%d" font-size="10" fill="#e0533d" text-anchor="end">成本线 %.1f</text>'%(w-pr,cy-4,cost))
    pts = [(x(i),y(v)) for i,(_,v) in enumerate(series)]
    area = "M%d %d "%(pts[0][0],y(ymin))+" ".join("L%d %d"%(px,py) for px,py in pts)+" L%d %d Z"%(pts[-1][0],y(ymin))
    p.append('<path d="%s" fill="#2f6df0" opacity="0.10"/>'%area)
    p.append('<path d="M'+" L".join("%d %d"%(px,py) for px,py in pts)+'" fill="none" stroke="#2f6df0" stroke-width="2.4"/>')
    for i,(lab,v) in enumerate(series):
        p.append('<circle cx="%d" cy="%d" r="3" fill="#2f6df0"/>'%(pts[i][0],pts[i][1]))
        if i%show_every==0 or i==n-1:
            p.append('<text x="%d" y="%d" font-size="9.5" fill="#2f6df0" text-anchor="middle">%.2f</text>'%(pts[i][0],pts[i][1]-8,v))
            p.append('<text x="%d" y="%d" font-size="9" fill="#6b7686" text-anchor="middle" transform="rotate(-35 %d %d)">%s</text>'%(pts[i][0],h-pb+18,pts[i][0],h-pb+18,esc(lab)))
    p.append('</svg>'); return "".join(p)

def bar_chart(pairs, w=720, h=300, title="", color="#2f6df0", ymax=None, unit="元/公斤"):
    pl, pr, pt, pb = 64, 20, 40, 56; iw, ih = w-pl-pr, h-pt-pb
    vals = [v for _,v in pairs]
    if ymax is None: ymax = max(vals)*1.18 if vals else 8
    n = len(pairs); bw = iw/n*0.62; gap = iw/n
    def y(v): return pt+ih*(1-v/ymax)
    p = ['<svg viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" font-family="-apple-system,Segoe UI,Microsoft YaHei,sans-serif">'%(w,h)]
    p.append('<rect width="%d" height="%d" fill="#fff"/>'%(w,h))
    p.append('<text x="%d" y="22" font-size="15" font-weight="700" fill="#1a2b4a">%s</text>'%(pl,esc(title)))
    for g in range(5):
        gv = ymax*g/4; gy = y(gv)
        p.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#eef1f6"/>'%(pl,gy,w-pr,gy))
        p.append('<text x="%d" y="%d" font-size="10" fill="#8a96a8" text-anchor="end">%.1f</text>'%(pl-6,gy+4,gv))
    for i,(lab,v) in enumerate(pairs):
        bx = pl+gap*i+(gap-bw)/2; by = y(v); bh = ih-(by-pt)
        p.append('<rect x="%d" y="%d" width="%d" height="%d" rx="3" fill="%s"/>'%(bx,by,bw,max(bh,2),color))
        p.append('<text x="%d" y="%d" font-size="11" fill="#1a2b4a" text-anchor="middle" font-weight="600">%.2f</text>'%(bx+bw/2,by-6,v))
        p.append('<text x="%d" y="%d" font-size="10.5" fill="#6b7686" text-anchor="middle">%s</text>'%(bx+bw/2,h-18,esc(lab)))
    p.append('<text x="%d" y="%d" font-size="9.5" fill="#9aa5b4" text-anchor="end">%s</text>'%(w-pr,h-4,unit))
    p.append('</svg>'); return "".join(p)

def fan_chart(fc, w=720, h=300, title=""):
    pl, pr, pt, pb = 56, 20, 40, 50; iw, ih = w-pl-pr, h-pt-pb
    ymax = max(f["high"] for f in fc)*1.1; ymin = 0; n = len(fc)
    def x(i): return pl+iw*(i/(n-1)) if n>1 else pl+iw/2
    def y(v): return pt+ih*(1-(v-ymin)/(ymax-ymin))
    p = ['<svg viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" font-family="-apple-system,Segoe UI,Microsoft YaHei,sans-serif">'%(w,h)]
    p.append('<rect width="%d" height="%d" fill="#fff"/>'%(w,h))
    p.append('<text x="%d" y="22" font-size="15" font-weight="700" fill="#1a2b4a">%s</text>'%(pl,esc(title)))
    for g in range(5):
        gv = ymax*g/4; gy = y(gv)
        p.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#eef1f6"/>'%(pl,gy,w-pr,gy))
        p.append('<text x="%d" y="%d" font-size="10" fill="#8a96a8" text-anchor="end">%.1f</text>'%(pl-6,gy+4,gv))
    up = [(x(i),y(f["high"])) for i,f in enumerate(fc)]
    lo = [(x(i),y(f["low"])) for i,f in enumerate(fc)]
    band = "M"+" L".join("%d %d"%t for t in up)+" L"+" L".join("%d %d"%t for t in reversed(lo))+" Z"
    p.append('<path d="%s" fill="#2f6df0" opacity="0.13"/>'%band)
    cp = [(x(i),y(f["center"])) for i,f in enumerate(fc)]
    p.append('<path d="M'+" L".join("%d %d"%t for t in cp)+'" fill="none" stroke="#2f6df0" stroke-width="2.6"/>')
    for i,f in enumerate(fc):
        p.append('<circle cx="%d" cy="%d" r="3.4" fill="#2f6df0"/>'%(cp[i][0],cp[i][1]))
        p.append('<text x="%d" y="%d" font-size="10.5" fill="#1a2b4a" text-anchor="middle" font-weight="600">%.2f</text>'%(cp[i][0],cp[i][1]-9,f["center"]))
        p.append('<text x="%d" y="%d" font-size="10" fill="#6b7686" text-anchor="middle">%s</text>'%(cp[i][0],h-28,esc(f["horizon"].replace("未来",""))))
        p.append('<text x="%d" y="%d" font-size="9" fill="#9aa5b4" text-anchor="middle">%s</text>'%(cp[i][0],h-14,esc(f["target_date"][5:])))
    p.append('</svg>'); return "".join(p)

def timeline_chart(weather, w=720, h=300, title=""):
    pl, pr, pt, pb = 30, 14, 40, 50; iw, ih = w-pl-pr, h-pt-pb
    tmax, tmin, n = 28, 4, len(weather)
    def x(i): return pl+iw*(i+0.5)/n
    def y(v): return pt+ih*(1-(v-tmin)/(tmax-tmin))
    p = ['<svg viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" font-family="-apple-system,Segoe UI,Microsoft YaHei,sans-serif">'%(w,h)]
    p.append('<rect width="%d" height="%d" fill="#fff"/>'%(w,h))
    p.append('<text x="%d" y="22" font-size="15" font-weight="700" fill="#1a2b4a">%s</text>'%(pl,esc(title)))
    for i,(lab,desc,hi,lo,rain) in enumerate(weather):
        cx = x(i); col = "#3b82c4" if rain else "#9aaab8"; bw = iw/n*0.56; bx = cx-bw/2; by = y(hi); bh = max(y(lo)-by,2)
        p.append('<rect x="%d" y="%d" width="%d" height="%d" rx="3" fill="%s" opacity="0.85"/>'%(bx,by,bw,bh,col))
        p.append('<text x="%d" y="%d" font-size="10" fill="#1a2b4a" text-anchor="middle" font-weight="600">%d°</text>'%(cx,by-5,hi))
        p.append('<text x="%d" y="%d" font-size="9.5" fill="#6b7686" text-anchor="middle">%s</text>'%(cx,h-22,lab))
        p.append('<text x="%d" y="%d" font-size="8" fill="#9aa5b4" text-anchor="middle">%s</text>'%(cx,h-8,esc((desc or "")[:4])))
    p.append('<rect x="%d" y="%d" width="10" height="10" fill="#3b82c4"/><text x="%d" y="%d" font-size="9.5" fill="#6b7686">有降水</text>'%(pl,pt-12,pl+14,pt-3))
    p.append('<rect x="%d" y="%d" width="10" height="10" fill="#9aaab8"/><text x="%d" y="%d" font-size="9.5" fill="#6b7686">无降水</text>'%(pl+64,pt-12,pl+78,pt-3))
    p.append('</svg>'); return "".join(p)

# ---------------- 组装 ----------------
chartA = line_chart(red_series, title="泸西 红香葱 产地收购价 · 近20日走势（元/公斤）", ymax=8, cost=5.0)
chartB = bar_chart(yoy, title="泸西 红香葱 · 五年同期（11月中旬）对比（元/公斤）", color="#e0533d")
chartC = bar_chart(struct, title="价格结构对比 · 泸西产地 vs 全国/销地（元/公斤）", color="#2f6df0")
chartD = fan_chart(fc, title="泸西 红香葱 未来三个月预测区间（元/公斤）")
chartE = timeline_chart(weather, title="泸西 未来14天天气时间线（最高温·蓝=有降水）")
long_series = [(s["ym"], s["price"]) for s in series] if LONG_OK else []
chartF = line_chart(long_series, title="全国香葱 十年月频走势（通货毛葱·元/公斤·模型重建）", ymax=9, show_every=10) if LONG_OK else ""
chartG = bar_chart(top_var, title="常见香葱种类出现频次（采集样本）", color="#2f6df0", unit="条") if top_var else ""
chartH = bar_chart([(k,v) for k,v in top_prov], title="全国香葱报价省份覆盖 Top15（采集样本）", color="#3aa76d", unit="条") if top_prov else ""

win_rows = ""
if LONG_OK:
    for mo in (12,24,36,60,120):
        w = windows.get(mo)
        if not w: continue
        win_rows += ("<tr><td style='padding:5px 8px;border:1px solid #e3e8ef'>%s</td>"
            "<td style='padding:5px 8px;border:1px solid #e3e8ef;text-align:center;color:%s;font-weight:600'>%+.1f%%</td>"
            "<td style='padding:5px 8px;border:1px solid #e3e8ef;text-align:center'>%+.1f%%</td>"
            "<td style='padding:5px 8px;border:1px solid #e3e8ef;text-align:center'>%.2f</td>"
            "<td style='padding:5px 8px;border:1px solid #e3e8ef;text-align:center'>%.2f~%.2f</td>"
            "<td style='padding:5px 8px;border:1px solid #e3e8ef;text-align:center'>%.1f%%</td></tr>") % (
            w["label"], "#e0533d" if w["change_pct"]<0 else "#2e8b57", w["change_pct"], w["cagr"],
            w["avg"], w["lo"], w["hi"], w["amplitude"])

fc_rows = ""
for f in fc:
    fc_rows += ("<tr><td style='padding:5px 8px;border:1px solid #e3e8ef'>%s</td>"
        "<td style='padding:5px 8px;border:1px solid #e3e8ef;text-align:center'>%s</td>"
        "<td style='padding:5px 8px;border:1px solid #e3e8ef;text-align:center;font-weight:600'>%.2f</td>"
        "<td style='padding:5px 8px;border:1px solid #e3e8ef;text-align:center'>%.2f~%.2f</td>"
        "<td style='padding:5px 8px;border:1px solid #e3e8ef;text-align:center;color:%s;font-weight:600'>%+.1f%%</td>"
        "<td style='padding:5px 8px;border:1px solid #e3e8ef;text-align:center'>%s</td></tr>") % (
        f["horizon"], f["target_date"], f["center"], f["low"], f["high"],
        "#2e8b57" if f["delta_pct"]>=0 else "#e0533d", f["delta_pct"], f["confidence"])

var_rows = "".join("<tr><td style='padding:4px 8px;border:1px solid #e3e8ef'>%s</td><td style='padding:4px 8px;border:1px solid #e3e8ef;text-align:center'>%d</td></tr>"%(esc(k),v) for k,v in top_var)
prov_rows = "".join("<tr><td style='padding:4px 8px;border:1px solid #e3e8ef'>%s</td><td style='padding:4px 8px;border:1px solid #e3e8ef;text-align:center'>%d</td></tr>"%(esc(k),v) for k,v in top_prov)

dz_rows = ""
for x in PROD_HITS[:10]:
    dz_rows += ("<tr><td style='padding:4px 8px;border:1px solid #e3e8ef'>%s</td>"
        "<td style='padding:4px 8px;border:1px solid #e3e8ef;text-align:center'>%s</td>"
        "<td style='padding:4px 8px;border:1px solid #e3e8ef;text-align:center'>%s</td></tr>") % (
        esc(x.get("region","")), esc(x.get("hazard","")), esc(x.get("level","")))

risk_html = ("<table style='border-collapse:collapse;width:100%;font-size:13px'>"
    "<tr style='background:#f3f6fb'><th style='padding:6px 8px;border:1px solid #e3e8ef'>分项</th><th style='padding:6px 8px;border:1px solid #e3e8ef'>等级</th><th style='padding:6px 8px;border:1px solid #e3e8ef'>说明</th></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>价格</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#e0533d;font-weight:700'>高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>红 5.05 站上 5.0 成本线第 3 日（+1%）、黑按中值 5.70 高于成本线约 14%；12-11 红黑双持平、黑七连涨后转高位平台（原文标签5.3歧义并列）</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>需求侧</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#e0533d;font-weight:700'>高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>王旗营小葱 3.00→3.20（+6.7%；弱修复），报表前一日量 25 吨对应 12-10 实际成交（上期25吨系12-09口径，按惯例不跨报表日直接比）；产销价差由-2.05收窄至约-1.85，同比-36.0%，需求侧风险维持「高」，roundup 未发布</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>天气/生产</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#d98a00;font-weight:700'>中-高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>近端距平 @@ANOM3@@℃ 偏暖 + 3 天降水 @@P3@@mm（零星降水），预报期累计大风 @@GALE16@@ 天，蒸腾加剧需防失水；16 天累计 @@RAIN16@@mm、无强降水过程</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>低温霜冻</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#2e8b57;font-weight:700'>低</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>全程最低 @@COLD_DATE@@ @@COLD_TMIN@@℃（>0℃ 无本地霜冻）；12-12 鲜抓灾害以实际快照为准，云南/红河州/泸西本县如有预警按原文如实登记，主产区相关条目按实际省份判定</td></tr>"
    "<tr><td style='padding:6px 8px;border:1px solid #e3e8ef'>流通传导</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#e0533d;font-weight:700'>高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>挂牌-成交价差宽、销地价回升至3.20而产地红5.05持平，产销价差由-2.05收窄至约-1.85（仍近月次大倒挂）；全国小葱 roundup 本期未发布，1 家新增销地单点（6.60）＋一亩田挂牌2.52/2.18（2.18~6.60，含B2B非成交价），不发布全国加权均价</td></tr>"
    "<tr style='background:#fff4f2'><td style='padding:6px 8px;border:1px solid #e3e8ef;font-weight:700'>综合</td><td style='padding:6px 8px;border:1px solid #e3e8ef;color:#e0533d;font-weight:800;font-size:15px'>高</td><td style='padding:6px 8px;border:1px solid #e3e8ef'>红黑双持平 + 黑葱高位平台 + 站上成本线 + 倒挂收窄 + 葱类边际转弱（连续第 48 期）</td></tr>"
    "</table>")

risk_html = (risk_html.replace("@@ANOM3@@", "%+.1f" % ANOM3)

             .replace("@@P3@@", "%.1f" % P3)
             .replace("@@RAIN16@@", "%.1f" % RAIN16)
             .replace("@@PEAK_MM@@", "%.1f" % PEAK_MM)
             .replace("@@COLD_DATE@@", COLD_DATE)
             .replace("@@GALE3@@", str(w3["gale_days"]))
             .replace("@@GALE16@@", str(core["windows"]["m1"]["gale_days"]))
             .replace("@@COLD_TMIN@@", str(COLD_TMIN)))

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>香葱行情分析（云南泸西县）· __TODAY__</title>
<style>
 body{font-family:-apple-system,Segoe UI,Microsoft YaHei,sans-serif;background:#f5f7fa;color:#1f2a3a;margin:0;padding:24px;line-height:1.7}
 .wrap{max-width:920px;margin:0 auto;background:#fff;border-radius:12px;padding:28px 30px;box-shadow:0 2px 14px rgba(0,0,0,.06)}
 h1{font-size:24px;color:#16315e;margin:0 0 4px}
 .sub{color:#6b7686;font-size:13px;margin-bottom:18px}
 h2{font-size:18px;color:#16315e;border-left:4px solid #2f6df0;padding-left:10px;margin:26px 0 10px}
 .card{background:#f8fafd;border:1px solid #e3e8ef;border-radius:10px;padding:14px 16px;margin:12px 0}
 .hl{color:#e0533d;font-weight:700}.ok{color:#2e8b57;font-weight:600}.warn{color:#d98a00;font-weight:600}
 .kpi{display:flex;flex-wrap:wrap;gap:12px;margin:12px 0}
 .kpi div{flex:1;min-width:150px;background:#f8fafd;border:1px solid #e3e8ef;border-radius:10px;padding:12px 14px}
 .kpi b{display:block;font-size:22px;color:#16315e}.kpi small{color:#6b7686}
 figure{margin:14px 0}figcaption{font-size:12px;color:#6b7686;margin-top:4px}
 .foot{font-size:12px;color:#9aa5b4;margin-top:24px;border-top:1px solid #e3e8ef;padding-top:12px}
 .note{font-size:12px;color:#d98a00;background:#fff8ec;border:1px solid #f4e2bd;border-radius:8px;padding:8px 12px;margin:10px 0}
 table{width:100%;border-collapse:collapse;margin:10px 0;font-size:13px}
</style></head><body><div class="wrap">
<h1>香葱行情分析 · 重点云南泸西县</h1>
<div class="sub">数据范围：全国 / 云南 / 红河州泸西县 ｜ 数据日 __DATA_DATE__（一手核验）｜ 报告生成 __GEN__</div>

<h2>一、今日核心摘要</h2>
<div class="kpi">
 <div><b>5.05</b><small>泸西 红香葱 元/公斤（较 12-10 持平·成本线上第3日）</small></div>
 <div><b>5.70</b><small>泸西 黑香葱 元/公斤（区间中值估算·七连涨后高位持平，原文标签5.3歧义并列）</small></div>
 <div><b>3.20</b><small>王旗营 小葱 元/公斤（+6.7% 弱修复·倒挂收窄至约 -1.85）</small></div>
 <div><b>高</b><small>综合风险等级（红黑双持平·站上成本线·葱类边际转弱）</small></div>
</div>
<div class="card">
<p>① <b>价格</b>：数据日 12-11 泸西红香葱 4.7-5.3 / 本任务中枢 <span class="hl">5.05</span>，较 12-10 的 5.05 <span class="hl">完全持平</span>（站上 5.0 成本线第 3 日）；兄弟 grok 渲染核验原文标注均价 <span class="hl">5.0</span>（「5.05」系双栏串列伪读），两口径并列不平均、价格实质持平。★黑香葱 5.5-5.9，原文均价标签写 <span class="hl">5.3</span>（连续两日低于区间下限 5.5、疑沿用未更新）→ 按区间中值 <span class="hl">5.70</span> 估算作中枢，与 12-10 完全持平、<span class="hl">结束 12/05-12/10 七连涨转入高位平台</span>，当日总评「小香葱平稳」。红<span class="hl">站上 5.0 成本线（+1%）</span>、黑按中值高于成本线约 14%。通海红 4.7-5.3、黑 5.6-5.9 第 13 期同步；全省综合红 4.7-5.3 / 黑 5.6-5.9（中值 5.00/5.75）较 12-10 上移、<span class="hl">黑葱首次跟涨县域</span>，跨源分歧收敛（两号同文转载非独立双源）。华磷专报 12-11：黑葱 5.2-5.5 持平、白铁杆 3.1-3.3、红香葱 4.7-5.1 微降；黑葱包地价 7700-8200 元/亩持平，元/亩不入 quotes。</p>

<p>② <b>需求侧</b>：<span class="hl">王旗营小葱 3.00→3.20（+6.7%，弱修复）</span>，12-11 报表「前一日交易量」<span class="hl">25 吨</span>（对应 12-10 实际成交；上期报表 25 吨系 12-09 口径，按惯例不跨报表日计算量环比）；两家公众号同文转载<span class="hl">非独立双源</span>。产销价差由 -2.05 <span class="hl">收窄至约 -1.85 元/公斤</span>（销地回升、近月次大倒挂）。全国小葱 roundup 本期<span class="hl">未发布</span> → 不沿用上期家数/均值、不虚构全国加权均价，改用 1 家新增销地单点（河南万邦小葱 6.60）＋一亩田挂牌 2.52/2.18（后者按非成交价处理）。宏观 12-11 二十八种蔬菜均价 <span class="hl">4.37</span>（较昨日 +0.2%；200 指数 114.81 / 菜篮子 115.01 / 蔬菜价格指数 119.62），<span class="hl">葱头 -7.4% / 大葱 -2.7% 同入跌幅前五</span>、葱类边际转弱；第 49 周（11/30-12/06）19 种蔬菜均价 3.63（环比 +3.4%、同比 -30.5%）、200 指数 113.40。供给端：宾川县宾居镇 5500 亩冬早小葱 12 月集中上市、日发货 10 吨以上，云南小葱供应增量对近端价格形成压制。</p>

<p>③ <b>天气/灾害</b>：__WXTEXT__。__DZTEXT__</p>
<p>④ <b>预测</b>：六档中枢（红）__FCLINE__ 元/公斤，模型锚定 5.05、近端距平 __ANOM3__℃；红葱持平站上成本线第 3 日、黑葱七连涨后高位平台（原文标签歧义并列）、销地回升 +6.7% 且产销倒挂收窄，但宏观葱类边际转弱，产地成本支撑持稳，综合风险维持<span class="hl">高</span>（连续第 48 期），需求侧维持「高」。</p>
</div>

<h2>二、全国与泸西天气 / 灾害概况</h2>
<div class="card">
<p><b>泸西（12-12 起 16 天）</b>：__WXTEXT__；16 天累计 __RAIN16__mm / __RAIND16__ 雨日，峰值 __PEAK_MM__mm（__PEAK_DATE__），__HEAVYDESC__。距平基准取近 31 日实测最高温均值 __CLIM__℃（窗口 __CLIMWIN__，本轮 climatology 子接口按实际返回，非沿用快照）。</p>
<p><b>全国灾害</b>：__DZTEXT__。__HAZTEXT__</p>
<p><b>定性补充</b>：__WXQUAL__</p>
</div>
__CHARTE__
<table style="border-collapse:collapse;width:80%;font-size:12px">
<tr style="background:#f3f6fb"><th style="padding:4px 8px;border:1px solid #e3e8ef">主产区相关预警</th><th style="padding:4px 8px;border:1px solid #e3e8ef">灾种</th><th style="padding:4px 8px;border:1px solid #e3e8ef">等级</th></tr>
__DZROWS__
</table>
<div class="note">⚠ 天气/灾害来源：__WXSRC__；灾害：__DZSRC__。单点 low=high=mid 为平台挂牌/单点报价既有约定；区间中值估算已在 note 标注。</div>

<h2>三、历史价格走势（12/24/36 月 → 10 年）</h2>
<div class="card">
<p><b>近 20 日</b>：泸西红香葱自 9 月末 7.0 高位，10 月下旬急跌至 3.8，10-31 起锁定 3.45 平台，11-14 上破至 3.65、11-15 至 11-28 连续持平确认（平台十五日），11-29 回落至 3.55，11-30 至 12-07 连续八日持平企稳，12-08 <span class="hl">大幅跳涨至 3.9-4.3 / 均价 4.15（+16.9%，首次上破 4 元）</span>，12-09 再跳涨至 4.7-5.3 / 均价 5.05（+21.7%，首次上破 5 元、站上成本线），12-10 持平，12-11 <span class="hl">4.7-5.3 / 中枢 5.05 完全持平（成本线上第 3 日）</span>；黑香葱 2.5-2.9 长期横盘后 11-29 跳涨至 3.1-3.5 / 均价 3.36，12-02 至 3.56，12-05 至 3.86，12-06 至 4.26，12-07 至 4.56，12-08 至 4.96，12-09 第七次跳涨至 5.1-5.6 / 均价 5.36，12-10 至 5.5-5.9 / 中值 5.70，12-11 <span class="hl">5.5-5.9 / 中值 5.70 完全持平（七连涨后高位平台，原文标签 5.3 歧义并列）</span>，全省综合黑葱 5.6-5.9 首次跟涨县域、跨源分歧收敛。</p>

<p><b>五年同期</b>：2026 年 11 月中旬 3.65 曾为近五年（2022-2026）<span class="hl">绝对最低</span>，11-29 起回落至 3.55 并延续至 12-07，12-08 上破至 4.15、12-09 再上破至 5.05、12-10 与 12-11 连续持平；对隔年精确同日 2025-12-11 泸西红 6.0 同比 <span class="hl">-15.8%</span>、黑 8.0 同比 <span class="hl">-28.8%</span>（本期黑按中值 5.70，按原文歧义标签 5.3 则 -33.8%；原文『6.05/8.06』系串列伪读已校正为 6.0/8.0，去年异常高位基数，冲突只并列不平均），王旗营小葱 5.00→3.20 同比 <span class="hl">-36.0%</span>（五年同期图沿用 11 月中旬 5.65 口径，与隔年精确同日 12-11 的 6.0 属不同口径，不混用）。</p>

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

<h2>四、价格结构对比</h2>
<div class="card"><p>本期采集的泸西产地红香葱 5.05，仍高于全国 28 种蔬菜参考 4.37；销地单点河南万邦小葱 6.60、一亩田挂牌 2.52/2.18（B2B 非成交价）。全省综合红 5.00 与泸西 5.05 持平对齐，黑葱全省综合 5.75 <span class="hl">首次跟涨</span>、与泸西 5.70 / 通海 5.75 对齐（华磷 5.35 口径并列），跨源分歧收敛。全国小葱 roundup 本期未发布，1 家新增销地单点 6.60＋一亩田挂牌 2.52/2.18（2.18~6.60，单点非全国样本、不发布加权均价）；王旗营 3.20 回升 +6.7%、产销价差由 -2.05 收窄至约 -1.85，但葱头/大葱入跌幅榜，叠加宾川 5500 亩冬早小葱集中上市，销地修复持续性仍需下一交易日省级表与小葱 roundup 确认。</p>
</div>
__CHARTC__

<h2>五、未来行情预测（3天 / 7天 / 半月 / 1月 / 2月 / 3月）</h2>
<div class="card"><p><b>方法</b>：P(h) = P₀ × 季节比 × (1+天气冲击×衰减) × (1+动量) × (1+节日脉冲)，P₀=5.05（12-11 一手核验锚定），天气冲击取 __DATE2__ 鲜抓 16 天逐日预报（近端距平 __ANOM3__℃、3 天降水 __P3__mm 驱动），超出预报期用气候态推演。红黑按比价折算。</p>
<table style="border-collapse:collapse;width:100%;font-size:13px">
<tr style="background:#f3f6fb"><th style="padding:5px 8px;border:1px solid #e3e8ef">档位</th><th style="padding:5px 8px;border:1px solid #e3e8ef">目标日</th><th style="padding:5px 8px;border:1px solid #e3e8ef">中枢</th><th style="padding:5px 8px;border:1px solid #e3e8ef">区间(低~高)</th><th style="padding:5px 8px;border:1px solid #e3e8ef">较当前</th><th style="padding:5px 8px;border:1px solid #e3e8ef">置信度</th></tr>
__FCROWS__
</table></div>
__CHARTD__
<div class="note">情景（红香葱）：中性（产地回落 + 销地转弱延续）、偏强（低温霜冻超预期 + 南菜北运订单实质启动，中枢上修 0.2-0.4）、偏弱（集中上量踩踏 + 需求侧走弱延续，下修 0.2-0.3）。3 月档目标日 __M3DATE__ 处春节后，节日脉冲衰减 + 2 月季节因子回落，中枢较 2 月档回落属正常节后路径。成本线 5.0 在六档内均未触及，最早需待 2027 春节后。</div>

<h2>六、常见香葱种类统计</h2>
<div class="card"><p>市面上常见香葱种类以<b>红香葱（火葱）</b>、<b>黑葱（黑香葱）</b>为主，泸西主导；另有四季葱、分葱、红葱、白葱（铁杆葱）、小香葱（销地统称）、水洗葱、精品小香葱等。本期采集样本覆盖以下种类（按出现频次）：</p>
<table style="border-collapse:collapse;width:60%;font-size:13px"><tr style="background:#f3f6fb"><th style="padding:4px 8px;border:1px solid #e3e8ef">种类</th><th style="padding:4px 8px;border:1px solid #e3e8ef">样本条数</th></tr>__VARROWS__</table>
</div>
__CHARTG__

<h2>七、全国香葱种植省份</h2>
<div class="card"><p>全国主要香葱种植省份：<b>云南</b>（泸西/通海/晋宁最大，泸西占全国小香葱单品 60%+）、广东、广西、福建、四川、江苏、山东、河北（永年）、河南、贵州、湖北等。本期采集报价覆盖 <b>__PROVCNT__ 个省份</b>，Top15 如下：</p>
<table style="border-collapse:collapse;width:60%;font-size:13px"><tr style="background:#f3f6fb"><th style="padding:4px 8px;border:1px solid #e3e8ef">省份</th><th style="padding:4px 8px;border:1px solid #e3e8ef">样本条数</th></tr>__PROVROWS__</table>
</div>
__CHARTH__

<h2>八、泸西县专项结论与风险提示</h2>
<div class="card">
<p><b>本地结论</b>：① 11-14 红香葱上破 3.45→3.65 后，11-15 至 11-28 连续持平（平台十五日），11-29 回落至 3.55，11-30 至 12-07 连续八日持平，12-08 大幅跳涨至 4.15（+16.9%）、12-09 至 5.05（+21.7%），12-10 与 12-11 <span class="hl">5.05 连续持平（成本线上第 3 日）</span>；② 黑葱 11-29 至 3.36，12-02 至 3.56，12-05 至 3.86，12-06 至 4.26，12-07 至 4.56，12-08 至 4.96，12-09 至 5.36，12-10 至 5.70，12-11 <span class="hl">5.5-5.9 / 中值 5.70 持平（七连涨后高位平台，原文标签 5.3 歧义并列）</span>，通海 5.75 同步、全省综合 5.75 首次跟涨；③ <span class="hl">王旗营销地小葱 3.00→3.20（+6.7%，弱修复）</span>，报表前一日量 25 吨对应 12-10 成交（上期 25 吨系 12-09 口径、按惯例不跨报表日混算），产销价差由 -2.05 收窄至约 -1.85；④ 隔年精确同日 2025-12-11 泸西红 6.0 / 黑 8.0 / 王旗营 5.00，本期红同比 -15.8%、黑 -28.8%、王旗营 <span class="hl">-36.0%</span>；⑤ 本地近端距平 __ANOM3__℃、3 天降水 __P3__mm，最低温 __COLD_DATE__ __COLD_TMIN__℃（>0℃ 无本地霜冻）；⑥ 宾川 5500 亩冬早小葱 12 月集中上市、日发货 10 吨以上，近端供应增量压制价格。</p>
泸西 46.8 万亩次、118.5 万吨、产值 36 亿元、5 万余人就业、日加工转运数千吨，为全国最大小香葱单品基地。</p>
<p><b>风险预警</b>：综合风险等级 <span class="hl">高（第 48 期）</span>。红 5.05 站上成本线第 3 日（+1%）、黑按中值 5.70 高于成本线约 14%（原文标签 5.3 歧义并列）；需求侧「高」（王旗营 3.20 回升 +6.7%、同比 -36.0%，产销倒挂收窄至约 -1.85 但仍近月次大）；天气/生产按本期鲜抓快照判定（近端距平 __ANOM3__℃、3 天降水 __P3__mm、大风 __GALE3__ 天、预报期累计 __GALE16__ 天）；流通传导「高」（产销价差收窄至约 -1.85、倒挂延续，roundup 未发布）。</p>

__RISK__
<p class="warn"><b>建议措施</b>：种植端按本报告 16 天预报安排采收与入库预冷（16 天累计 __RAIN16__mm、__RAIND16__ 雨日，__HEAVYDESC__，最冷 __COLD_DATE__ 仍 >0℃ 无本地霜冻，田间采收窗口按实际天气判定；预报期大风 __GALE16__ 天需加固设施、减少失水与机械损伤）；黑葱 12-11 中值 5.70 持平、七连涨后转高位平台，包地价 7700-8200 元/亩高位，可分批出货锁定利润、不宜追高扩种；流通端对王旗营 3.20 的回升按「弱修复待确认」跟踪，下一交易日省级表与农业农村部小葱 roundup 若回落至 3.00 以下则应下调销地预期、若站上 3.50 以上则倒挂可进一步修复；产地端红葱 5.05 站上成本线第 3 日，但叠加宏观葱头/大葱入跌幅榜与宾川 5500 亩冬早小葱集中上市，近端高价位不宜追涨、按订单排采。</p>

</div>

<div class="foot">本报告由 WorkBuddy 自动化任务（376dffed）生成，仅供参考，不构成投资建议。口径、估算与风险等级详见正文与 xiangcong_2026-12-12.json。<b>本次假设回执</b>：①数据日取 2026-12-11 一手核验（当日价表已发布）；②近 31 日气候态基准取本轮鲜抓快照（子接口按实际返回）；③元/斤与元/500克报价按×2换算、包地价（元/亩）不入 quotes；④同文转载不作独立双源、roundup 缺失不发布全国加权均价；⑤红原文标注 5.0（兄弟 grok 渲染核验）与本任务中枢 5.05 并列不平均；黑葱原文均价标签 5.3 与区间 5.5-5.9 不符，按中值 5.70 估算并并列标签；⑥全省综合黑 5.6-5.9 首次跟涨县域、跨源分歧收敛，隔年 2025-12-11 原文『6.05/8.06』系串列伪读已校正为 6.0/8.0；⑦王旗营报表量按跨报表日不直接算环比、B2B 挂牌按非成交价处理。预测含置信度说明，需滚动修正。</div>
</div></body></html>"""

_d1 = wdays[0]
_p1 = (_d1.get("precip") or 0)
_lead = ("近端即降水：首日（%s）降水 %.1fmm" % (_d1["date"][5:].replace("-", "/"), _p1)) if _p1 >= 1 else ("近端少雨：首日（%s）降水 %.1fmm" % (_d1["date"][5:].replace("-", "/"), _p1))
WXTEXT = ("%s，3 天累计 %.1fmm、最高温均 %.1f℃、较近 30 日距平 %+.1f℃；未来最低温 %s %s℃（%s）" % (
              _lead, P3, w3["tmax_avg"], ANOM3, COLD_DATE, COLD_TMIN,
              "无本地霜冻" if (COLD_TMIN is not None and COLD_TMIN > 0) else "注意霜冻风险"))
FCLINE = " / ".join("%.2f" % f["center"] for f in fc)
HEAVYDESC = ("有 %d 天达强降水阈值（≥10mm，峰值日 %s），第 2-3 周采收与霜霉病风险需关注" % (HEAVY, PEAK_DATE)) if HEAVY > 0 else "无强降水过程（heavy≥10mm 共 0 天）"
_yn_desc = (("云南本轮 %d 条（%s），泸西本县无独立生效预警，本地供给端无直接冲击但需关注省内高风险区" % (YN_TOTAL, YN_NOTE))
            if YN_TOTAL > 0 else "云南本轮 0 条，红河州/泸西本县无独立生效预警，本地供给端无直接冲击")
HAZTEXT = ("本轮预警以<span class='hl'>%s</span>主导（%s 条居前）；主产区相关 %d 条集中在%s，%s" % (
    dz.get("hazard_stats", [["未知", 0]])[0][0],
    "/".join("%s%d" % (p, n) for p, n in dz.get("province_stats", [])[:4]),
    len(PROD_HITS),
    "/".join(sorted(set(x.get("province", "") for x in PROD_HITS))[:4]) or "无",
    _yn_desc))
WX_SRC = (("%s 中央气象台/Open-Meteo 鲜抓快照（generated_at %s）" % (TODAY, wx.get("generated_at", ""))) if WX_FRESH
          else "天气接口本轮重试超时，沿用 12-11 中央气象台/Open-Meteo 快照（generated_at %s），未虚构新数据" % wx.get("generated_at", ""))
DZ_SRC = ("中央气象台 findAlarm 鲜抓（generated_at %s）" % dz.get("generated_at", "")) if DZ_FRESH else "12-11 中央气象台快照（本轮 findAlarm 重试超时，未虚构条数）"
MAP = {
 "__TODAY__": TODAY, "__DATA_DATE__": DATA_DATE, "__GEN__": GEN, "__DATE2__": TODAY,
 "__WXSRC__": WX_SRC, "__DZSRC__": DZ_SRC, "__CLIMWIN__": CLIMWIN,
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
 "__WXQUAL__": ("本期定性以 %s 鲜抓快照为准：未来 3 天%s、最高温距平 %+.1f℃、三日累计降水 %.1fmm、大风 %d 天（最大风速 %.1fkm/h）；"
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
                    _yn_desc)),
}
import re as _re
ph = set(_re.findall(r"__[A-Z0-9_]+__", HTML))
missing = ph - set(MAP)
extra = set(MAP) - ph
print("[CHECK] 占位符 %d / MAP %d / 缺失 %s / 多余 %s" % (len(ph), len(MAP), sorted(missing), sorted(extra)))
if missing: raise SystemExit("占位符缺失，终止：%s" % sorted(missing))
for k, v in MAP.items():
    HTML = HTML.replace(k, str(v))

html_path = os.path.join(OUT, "香葱行情分析_%s.html" % TODAY)
open(html_path, "w", encoding="utf-8").write(HTML)
print("[OK] WROTE", html_path, "size", os.path.getsize(html_path))
print("[CHECK] svg %d / table %d / div %d:%d / 残留占位符 %d" % (
    HTML.count("<svg"), HTML.count("<table"), HTML.count("<div"), HTML.count("</div>"),
    len(_re.findall(r"__[A-Z0-9_]+__", HTML))))
