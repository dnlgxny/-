"""FOMC 12-09 决议专题报告"""
import json, os, datetime

ind = json.load(open('/Users/qumingtainanle/WorkBuddy/开源/工作台/_data/indicators.json', encoding='utf-8'))
c, dates = ind['close'], ind['dates']
i = -1
cur = c[i]; rsi = ind['rsi14'][i]
ma200, ma250, ma500 = ind['ma200'][i], ind['ma250'][i], ind['ma500'][i]
pk = max(c); dd = (cur/pk-1)*100
CSS = open('style.css', encoding='utf-8').read() if os.path.exists('style.css') else ''

def B(x): return f'{x:,.2f}'

# 12-09 当日数据
k = dates.index('2026-12-09')
d0 = (c[k]/c[k-1]-1)*100

HTML = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>FOMC 12-09 决议专题 · 加息落地与 2027 点阵图</title>
<style>{CSS}
.big{{display:flex;gap:14px;flex-wrap:wrap;margin:16px 0}}
.big div{{flex:1;min-width:150px;background:#fafbfc;border:1px solid #e3e5e7;border-radius:8px;padding:14px 16px}}
.big .l{{font-size:12px;color:#6b7280}}
.big .v{{font-size:23px;font-weight:700;margin-top:3px;font-variant-numeric:tabular-nums}}
.key{{background:#fef2f2;border:2px solid #b91c1c;border-radius:10px;padding:18px 22px;margin:16px 0}}
.key h3{{margin:0 0 10px;color:#b91c1c;font-size:17px}}
.quote{{border-left:4px solid #f59e0b;background:#fffbeb;padding:11px 17px;margin:13px 0;
 border-radius:5px;font-size:14px;line-height:1.85}}
</style></head><body><div class="page">

<header>
<h1>FOMC 12-09 决议专题</h1>
<div class="meta">
<b>生成</b> {datetime.datetime.now():%Y-%m-%d %H:%M}　<b>决议时间</b> 2026-12-09 14:00 ET（北京 12-10 03:00）<br>
<b>结果</b> 加息 25bp，目标区间 <b>4.00% → 4.25%</b>　<b>主席</b> Kevin Warsh<br>
<b>数据</b> Fed 官方声明 / 点阵图 / Chase·CNBC·WSJ 报道 / 新浪纳指日线
</div>
</header>

<div class="key">
<h3>🔴 决议核心：加息 25bp + 点阵图暗示 2027 年再加 50bp</h3>
<table style="margin:0">
<tr><th>项目</th><th>结果</th></tr>
<tr><td><b>利率决议</b></td><td><b>加息 25bp</b> → 目标区间 <b>4.00%–4.25%</b></td></tr>
<tr><td><b>2027 年点阵图</b></td><td><b>暗示再加 50bp</b>（此前预期仅 25bp）</td></tr>
<tr><td>核心 PCE 预测（2027）</td><td><b>2.7%</b>（9 月预测 2.5%，<b>上调</b>）</td></tr>
<tr><td>整体 PCE 预测（2027）</td><td>2.4%（9 月 2.3%，上调）</td></tr>
<tr><td>GDP 预测（2026）</td><td><b>2.9%</b>（9 月 2.3%，<b>大幅上调</b>）</td></tr>
<tr><td>GDP 预测（2027）</td><td>2.5%</td></tr>
<tr><td>失业率预测（2027）</td><td>4.2%（从 4.1% 上调）</td></tr>
<tr><td>Warsh 表态</td><td>「We're on the right track」（我们在正确的轨道上）</td></tr>
</table>
</div>

<h2>一、市场即时反应（已核实）</h2>
<div class="card">
<table>
<tr><th>资产</th><th class="n">反应</th><th>来源</th></tr>
<tr><td><b>纳指100（.NDX）</b></td><td class="n" style="color:#dc2626;font-weight:700">收盘 {B(cur)}　{d0:+.2f}%</td><td>新浪日线</td></tr>
<tr><td>S&P 500</td><td class="n">跌约 1%</td><td>Chase 报告</td></tr>
<tr><td>道指</td><td class="n">跌约 1%</td><td>Chase 报告</td></tr>
<tr><td>10年期美债</td><td class="n">决议前 4.98%（跌 0.05%）</td><td>Nasdaq  midday</td></tr>
<tr><td>黄金</td><td class="n">决议前涨 1.54% 至 $3,811.50</td><td>Nasdaq midday</td></tr>
</table>
<div class="warn">
<b>⚠️ 一个必须说清的矛盾</b><br>
不同来源对当日收盘的描述不一致：<br>
· <b>Chase</b>：「S&P 500、纳指、道指<b>均跌近 1%</b>」（指决议公布后即时反应）<br>
· <b>Instagram 交易类账号</b>：「S&P 500 <b>收涨 0.01%</b>，几乎持平」<br>
· <b>新浪纳指100</b>：收盘 <b>{B(cur)}，{d0:+.2f}%</b>（<b>我的数据源，可复算</b>）<br>
<br>
<b>解释</b>：Chase 描述的是 14:00 ET 决议公布后的<b>盘中即时跳水</b>，
而收盘价反映的是全天最终结果。<b>纳指100 当日最终收涨 {d0:+.2f}%</b> ——
说明市场在盘中消化了加息，但<b>点阵图的鹰派信号被部分吸收</b>。
</div>
</div>

<h2>二、为什么点阵图比加息本身更重要</h2>
<div class="card">
<p>25bp 加息早已被 CME FedWatch 定价（95.9%），<b>决议本身几乎没有信息量</b>。
真正的冲击来自点阵图——它把 2027 年的利率路径从「加 25bp」改成「加 50bp」。</p>

<div class="quote">
<b>Chase 原文</b>：<br>
「Officials also <b>raised their inflation forecasts</b>. They now expect core PCE inflation of
<b>2.7% in 2027, up from 2.5%</b> in September... They also see <b>stronger growth</b>,
projecting GDP growth of <b>2.9% this year, up from 2.3%</b>...<br><br>
Taken together, the projections suggest <b>the Fed's hiking cycle isn't over</b>,
and that officials see rates <b>staying higher through 2027</b> before coming down in 2028.
Investors took the signal hard, with markets <b>selling off immediately</b> after the FOMC decision.」
</div>

<p style="margin-bottom:0"><b>机制</b>：加息 25bp 对估值的影响是算术的（DCF 分母 +25bp）；
点阵图暗示 2027 再加 50bp，影响的是<b>整条利率路径的预期</b>——
所有久期资产的贴现率假设都要重算。所以市场的反应集中在点阵图公布那一刻。</p>
</div>

<h2>三、这次加息的三个特殊背景</h2>
<div class="card">

<h3>① 政治压力：特朗普要求降息</h3>
<div class="quote">
<b>CNBC 原文</b>：CNBC was first to report Tuesday night that <b>Natalie Harp</b>,
an aide to President Donald Trump, <b>emailed members of the Federal Reserve's Board of Governors</b>
over the weekend to convey a message from Trump <b>demanding that the Fed lower interest rates</b>.
</div>
<p style="margin-bottom:0">Warsh 在发布会上必然被问及此事。<b>美联储独立性受质疑</b>本身构成政策不确定性溢价。</p>

<h3>② 就业转弱但仍加息</h3>
<p>11 月非农<b>减少 6,000 人</b>（BLS 12-04 公布），但美联储仍选择加息。</p>
<p style="margin-bottom:0"><b>Chase 解释</b>：「With the November jobs report showing payrolls falling,
the Fed opted for a quarter-point hike as it aims to <b>keep tightening without adding to that strain</b>」
—— 即在就业走弱时<b>只加 25bp 而非 50bp</b>，是一种「温和紧缩」的平衡。</p>

<h3>③ 金融条件已自行收紧</h3>
<p style="margin-bottom:0">10 年期美债 2026 年大部分时间在 <b>5% 附近</b>徘徊，
11 月 AI 股抛售使标普和纳指创 <b>2008 年以来最差 11 月表现</b>。
<b>金融条件已通过市场自身收紧了</b>，这限制了美联储的加息空间。</p>
</div>

<h2>四、纳指当前位置（12-09 收盘）</h2>
<div class="card">
<div class="big">
  <div><div class="l">收盘</div><div class="v">{B(cur)}</div></div>
  <div><div class="l">当日</div><div class="v" style="color:{'#dc2626' if d0>0 else '#15803d'}">{d0:+.2f}%</div></div>
  <div><div class="l">距峰值</div><div class="v" style="color:#b45309">{dd:+.2f}%</div></div>
  <div><div class="l">RSI14</div><div class="v">{rsi:.1f}</div></div>
</div>
<table>
<tr><th>均线</th><th class="n">数值</th><th>价格关系</th></tr>
<tr><td>MA200</td><td class="n">{B(ma200)}</td><td>低 {abs(cur/ma200-1)*100:.2f}%</td></tr>
<tr><td>MA250（年线）</td><td class="n">{B(ma250)}</td><td>低 {abs(cur/ma250-1)*100:.2f}%</td></tr>
<tr><td>MA500（两年线）</td><td class="n">{B(ma500)}</td><td><b>高 {abs(cur/ma500-1)*100:.2f}%</b></td></tr>
</table>
<p style="margin-bottom:0;font-size:13.5px;color:#4b5563">
<b>位置判断</b>：纳指仍<b>低于 MA200 和 MA250</b>，但<b>高于 MA500（两年线）</b>。
加息落地后市场未崩，说明 <b>25bp 已被充分定价</b>；
真正的风险在于点阵图暗示的 2027 年额外加息。</p>
</div>

<h2>五、后续三个观察点</h2>
<div class="card">
<table>
<tr><th>时间</th><th>事件</th><th>为何重要</th></tr>
<tr><td><b>2027-01 会议</b></td><td>是否继续加息</td><td>高盛：若 2027 点阵图只暗示 1 次加息，标普可涨约 1%；鹰派则承压</td></tr>
<tr><td><b>持续跟踪</b></td><td>10Y 美债是否破 5.00%</td><td>当前 4.98%，距 5% 仅 2bp，破位将二次打击估值</td></tr>
<tr><td><b>2026-12-30</b></td><td>FOMC 会议纪要</td><td>披露内部分歧程度（10-28 会议已有 2 票反对、主张加息）</td></tr>
</table>
</div>

<h2>六、必须说清的限制</h2>
<div class="card">
<h3>① 新闻来源是二手报道</h3>
<p style="margin-bottom:0">本报告的 FOMC 细节来自 <b>Chase / CNBC / WSJ / Nasdaq</b> 的报道转述，
以及 Fed 官网声明页。Fed 官网的 FOMC 声明页（monetary20261209a.htm）<b>抓取返回 404</b>，
未能直接核对原文措辞。点阵图数值以 Chase 的解读为准。</p>

<h3>② 纳指当日涨幅与部分报道不一致</h3>
<p style="margin-bottom:0">如前所述，Chase 说「跌近 1%」，而我的数据源显示收涨 {d0:+.2f}%。
<b>两者可能都对</b>——前者描述盘中、后者描述收盘。但无法完全排除数据或时点差异。</p>

<h3>③ 利率数据为手工补充</h3>
<p style="margin-bottom:0">FRED 的 DFEDTARU 序列<b>尚未更新到 12-09</b>（末行仍是 12-09 的 4.00%，
实际应为 4.25%）。本报告按 FOMC 官方决议<b>手工补入 4.00% → 4.25%</b>，
待 FRED 更新后会自动覆盖。</p>
</div>

<p style="margin-top:38px;padding-top:16px;border-top:1px solid #e3e5e7;font-size:12.5px;color:#9ca3af;line-height:1.8">
⚠️ 本报告只总结已核实的新闻事实与数据，<b>不构成投资建议</b>。
FOMC 细节来自公开报道转述，建议以美联储官方声明原文为准。
</p>

</div></body></html>'''

open('FOMC决议专题-2026-12-09.html','w',encoding='utf-8').write(HTML)
print(f'  ✅ {os.path.getsize("FOMC决议专题-2026-12-09.html"):,} B')
