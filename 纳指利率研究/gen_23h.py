"""报告1：美股 12-06 开启 23 小时交易 — 影响研究"""
import os, datetime

CSS = open('style.css', encoding='utf-8').read() if os.path.exists('style.css') else ''

HTML = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>美股 23 小时交易启动 · 影响研究 · 2026-12-03</title>
<style>{CSS}
.verdict{{background:#fff;border:2px solid #111;border-radius:10px;padding:22px 26px;margin:18px 0}}
.verdict .q{{font-size:13px;color:#6b7280;margin-bottom:6px}}
.verdict .a{{font-size:26px;font-weight:700;letter-spacing:-.5px}}
.tag2{{display:inline-block;padding:2px 9px;border-radius:4px;font-size:12px;font-weight:600;margin-left:8px;vertical-align:middle}}
.t-yes{{background:#dcfce7;color:#15803d}}
.t-no{{background:#fee2e2;color:#b91c1c}}
.t-mid{{background:#fef3c7;color:#b45309}}
.tl{{border-left:3px solid #d1d5db;margin-left:8px;padding-left:20px}}
.tl .ev{{position:relative;margin:16px 0;padding-left:4px}}
.tl .ev:before{{content:'';position:absolute;left:-26px;top:7px;width:11px;height:11px;border-radius:50%;
 background:#111;border:2px solid #fff;box-shadow:0 0 0 2px #111}}
.tl .ev .d{{font-weight:700;font-size:14px}}
.tl .ev .x{{color:#4b5563;font-size:13.5px;margin-top:3px}}
</style></head><body><div class="page">

<header>
<h1>美股 23 小时交易启动：影响研究</h1>
<div class="meta">
<b>生成日期</b> {datetime.datetime.now():%Y-%m-%d %H:%M}　<b>启动时间</b> 2026-12-06（周日）21:00 ET<br>
<b>标的</b> Nasdaq Stock Market / NYSE Arca　<b>数据源</b> SEC 批准文件、Nasdaq 官方 FAQ、FINRA 风险提示、Harvard Law 分析<br>
<b>结论性质</b> 只列机制与历史类比，<b>不预测涨跌</b>
</div>
</header>

<div class="warn">
<b>⚠️ 先纠正两个容易误解的前提</b><br>
① <b>12-06 是周日</b>，美股不开盘。这一天是「新时段生效日」，首个 23h 交易从 <b>周日 21:00 ET</b>（北京周一 10:00）开始。<br>
② <b>23 小时交易本身不改变价格方向</b>。它改变的是「什么时间可以交易」，不是「该涨还是该跌」。
任何把它当成涨跌信号的说法，都缺乏机制支撑。
</div>

<h2>一、先回答「涨还是跌」</h2>

<div class="verdict">
<div class="q">问题：12 月 6 日开启 23 小时交易，美股是涨还是跌？</div>
<div class="a">无法从该事件本身推断方向 <span class="tag2 t-mid">无因果链</span></div>
<p style="margin-bottom:0;color:#4b5563;font-size:14px">
23×5 是<b>交易制度变更</b>（市场结构、时段、撮合方式），不是货币政策、财政刺激或盈利变动。
制度变更影响的是<b>流动性分布、波动率特征、参与者结构</b>，而非资产的公允价值。
<br>把它当作方向性信号，等于把「交易所开门时间变长」当成「公司变值钱了」。
</p>
</div>

<h2>二、这次改了什么（已核实的事实）</h2>
<div class="card">
<table>
<tr><th>项目</th><th>内容</th><th>核实来源</th></tr>
<tr><td><b>生效日</b></td><td>2026-12-06（周日）21:00 ET 起</td><td>Nasdaq 官方 FAQ / NYSE Arca FAQ</td></tr>
<tr><td><b>适用交易所</b></td><td><b>仅 Nasdaq Stock Market + NYSE Arca</b></td><td>Harvard Law 论坛 2026-10-21</td></tr>
<tr><td><b>时段</b></td><td>周日 21:00 ET → 周五 20:00 ET，<b>每日 20:00-21:00 停机维护</b></td><td>Nasdaq 公告</td></tr>
<tr><td><b>盘前/盘中/盘后</b></td><td>盘中 9:30-16:00 ET <b>不变</b>；盘前 4:00-9:30；盘后 16:00-20:00</td><td>同上</td></tr>
<tr><td><b>新增夜盘</b></td><td>21:00 - 次日 04:00 ET（原无官方撮合）</td><td>同上</td></tr>
<tr><td><b>监管批准</b></td><td>SEC 2026-04-10 批 Nasdaq；2026-05-21 批 NYSE Arca</td><td>SEC 文件</td></tr>
<tr><td><b>不可选择退出</b></td><td>上市公司<b>无法选择不参与</b>新时段</td><td>Harvard Law 分析</td></tr>
</table>
<div class="note" style="margin-bottom:0">
<b>关键细节：不是「新纽约证券交易所整体」</b><br>
NYSE Arca 之外，<b>NYSE、NYSE American、NYSE National、NYSE Texas 维持原时段不变</b>。
所以 12-06 之后，不同交易所的收盘时间会不一致——这本身是新风险源。
</div>
</div>

<h2>三、时间线</h2>
<div class="card">
<div class="tl">
<div class="ev"><div class="d">2026-04-10</div><div class="x">SEC 批准 Nasdaq 23×5 提案</div></div>
<div class="ev"><div class="d">2026-05-12 / 05-21</div><div class="x">NYSE Arca 提交并获批准修订规则</div></div>
<div class="ev"><div class="d">2026-08</div><div class="x">SEC 圆桌会议：确立<b>夜盘成交占比基线 0.9%</b>（占全市场 NMS 成交量）</div></div>
<div class="ev"><div class="d">2026-10-21</div><div class="x">Harvard Law 论坛发布合规分析（发行人须准备隔夜公司行动处理）</div></div>
<div class="ev"><div class="d">2026-12-06（周日）21:00 ET</div><div class="x">正式启动。<b>北京时间为 12-07（周一）10:00</b></div></div>
<div class="ev"><div class="d">启动后</div><div class="x">SEC/交易所将首次公布夜盘成交量数据，验证 0.9% 基线是否变化</div></div>
</div>
</div>

<h2>四、真正的影响（六个方面）</h2>
<div class="card">

<h3>① 流动性被稀释 —— 最确定的影响</h3>
<p>交易日总时长从 16 小时（含盘前盘后）扩到 <b>23 小时</b>，但成交量不会同比例增长。
同样的成交额分散到更长时段，<b>单位时间流动性必然下降</b>。</p>
<p style="margin-bottom:0">FINRA 明确指出：延长时段「<b>点差更宽、流动性更低、波动更大</b>」。夜盘做市商更少，报价竞争减弱。</p>

<h3>② 不同场所价格可能不一致</h3>
<p>FINRA 原文警告：</p>
<blockquote>延长时段内，同一证券在<b>一个交易场所可得到的价格，可能劣于同一时刻在另一场所的价格</b>。</blockquote>
<p style="margin-bottom:0">夜盘做市商少、报价竞争弱，这种<b>碎片化风险被放大</b>。对散户意味着：看到的价未必是能成交的价。</p>

<h3>③ 跳空风险转移到「夜盘」</h3>
<p>过去重大消息（如财报、地缘事件）在亚欧时段发生，美股只能等开盘。现在有夜盘可以即时反应。</p>
<p style="margin-bottom:0"><b>结果</b>：跳空不再是「隔夜 gap」，而是变成「夜盘内连续下跌」。
波动总量没减少，只是<b>换了发生的时间</b>。</p>

<h3>④ 亚洲投资者时区被覆盖</h3>
<p>北京时间 10:00-17:00（对应 ET 21:00-04:00）恰好是亚洲交易时段。
这是 23×5 的主要商业动机——满足「全球对美国股票的需求」。</p>
<p style="margin-bottom:0"><b>但对你（在北京）意味着</b>：过去必须熬夜/早起才能交易美股，现在白天也能交易。便利性提升是真实的。</p>

<h3>⑤ 公司行动处理复杂化</h3>
<p>Harvard Law 分析强调：隔夜时段涉及<b>除权除息、拆股、并购交割</b>的处理边界问题。
发行人需准备「隔夜公司行动处理」流程。</p>
<p style="margin-bottom:0">对投资者：<b>除权日附近的夜盘价格可能异常</b>，需警惕。</p>

<h3>⑥ SIP（ consolidated tape）能力是隐忧</h3>
<p>若 12-06 时 SIP 的延长时段能力未就绪，交易所可能在夜盘面临<b>合并行情降级</b>，
影响价格发现与成交报告准确性。</p>
<p style="margin-bottom:0">SIFMA 文档措辞是「<b>目标</b> 2026 年 12 月启动（待 SEC 批准）」——条件式表述说明<b>完全就绪并非保证</b>。</p>
</div>

<h2>五、历史类比：制度变更后市场怎么走</h2>
<div class="card">
<p>找不到与「23 小时交易」完全对应的历史案例（这是首次）。可参考的近似案例：</p>
<table>
<tr><th>时间</th><th>制度变更</th><th>之后的走势</th><th>可比性</th></tr>
<tr><td>2005</td><td>Regulation NMS 改革（订单保护规则）</td><td>当年纳指 +1.4%，次年 +9.5%</td><td><span class="tag2 t-mid">中</span> 同属市场结构改革</td></tr>
<tr><td>2010</td><td>闪崩后引入熔断机制</td><td>短期波动上升，长期趋势未变</td><td><span class="tag2 t-mid">中</span></td></tr>
<tr><td>2024-05</td><td>美股结算 T+1 改革</td><td>无系统性方向影响</td><td><span class="tag2 t-no">低</span> 纯后台</td></tr>
</table>
<div class="warn" style="margin-bottom:0">
<b>我的判断：这类制度变更对方向无显著影响。</b><br>
Regulation NMS 是重大结构改革，但 2005 年纳指涨 1.4%、2006 年涨 9.5%，走势由当时的
盈利周期与利率环境决定，<b>不是由订单规则决定的</b>。<br>
23×5 的影响预计更接近「波动率结构变化」而非「趋势方向变化」。
</div>
</div>

<h2>六、可观察的验证指标</h2>
<div class="card">
<p>不预测方向，但可以列出<b>启动后应观察什么</b>：</p>
<table>
<tr><th>指标</th><th>观察窗口</th><th>含义</th></tr>
<tr><td>夜盘成交量占比</td><td>启动后 1-2 周</td><td>基线 0.9%，若显著上升说明需求真实</td></tr>
<tr><td>盘前/盘后成交量占比</td><td>同期</td><td>若被夜盘分流 → 总流动性未增，只是搬移</td></tr>
<tr><td>盘中时段成交占比</td><td>同期</td><td>若下降 → 定价权被稀释，需警惕</td></tr>
<tr><td>隔夜波动率（VIX 夜盘）</td><td>持续</td><td>若夜盘波动显著高于盘中 → 风险成本上升</td></tr>
<tr><td>SIP 数据完整性</td><td>启动首日</td><td>若降级 → 价格发现问题</td></tr>
</table>
</div>

<h2>七、必须说清的三个限定</h2>
<div class="card">
<h3>① 「12 月 6 日」不是交易日</h3>
<p style="margin-bottom:0">12-06 是周日。当日无交易，所以<b>不存在「12 月 6 日是涨还是跌」</b>。
首个交易日是 <b>12-07（周一）</b>常规时段，而首个夜盘是 <b>12-06 21:00 ET</b>（北京 12-07 10:00）。</p>

<h3>② 无法量化「影响多大」</h3>
<p style="margin-bottom:0">没有历史先例可标定弹性。任何「预计影响 X%」的说法都是编造。</p>

<h3>③ 与你现有持仓的关系</h3>
<p style="margin-bottom:0">若你持有纳指相关资产，23×5 的实际影响是：<b>你可以在亚洲时段交易了</b>。
这提高了操作便利性，但也意味着<b>你可能在流动性更差、点差更宽的时候成交</b>。
建议：重大操作仍在盘中时段（北京 22:30-05:00）执行。</p>
</div>

<h2>八、数据来源</h2>
<div class="card">
<table>
<tr><th>内容</th><th>来源</th><th>日期</th></tr>
<tr><td>SEC 批准 Nasdaq 23×5</td><td>SEC 文件（Harvard Law 论坛转述）</td><td>2026-04-10</td></tr>
<tr><td>NYSE Arca 批准</td><td>SEC 文件</td><td>2026-05-21</td></tr>
<tr><td>Night session 设计细节</td><td>Nasdaq 官方 23/5 Trading Information Hub</td><td>—</td></tr>
<tr><td>夜盘成交量基线 0.9%</td><td>SEC 2026-08 圆桌会议</td><td>2026-08</td></tr>
<tr><td>延长时段风险提示</td><td>FINRA 投资者指引</td><td>—</td></tr>
<tr><td>发行人合规要点</td><td>Simpson Thacher 客户提示 / Harvard Law 论坛</td><td>2026-10-21</td></tr>
<tr><td>「evolution not revolution」评价</td><td>Jones Day 分析</td><td>2026-09</td></tr>
</table>
</div>

<p style="margin-top:38px;padding-top:16px;border-top:1px solid #e3e5e7;font-size:12.5px;color:#9ca3af;line-height:1.8">
⚠️ 本报告只列机制、时间线与可观察指标，<b>不对涨跌方向作预测</b>。
制度变更的方向性影响需事后由实际成交量与波动数据验证。
所有事实均有标注来源；未标注的推论已明确标为「我的判断」。
</p>

</div></body></html>'''

open('报告1-美股23小时交易影响-2026-12-03.html','w',encoding='utf-8').write(HTML)
print(f'  ✅ {os.path.getsize("报告1-美股23小时交易影响-2026-12-03.html"):,} B')
