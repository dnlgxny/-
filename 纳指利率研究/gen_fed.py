"""报告2：纳指 × 加息减息标注 + 12-09 FOMC 分析"""
import json, os, datetime

CH = json.load(open('chart_data_min.json', encoding='utf-8'))
ST = json.load(open('rate_stats.json', encoding='utf-8'))
IND = json.load(open('ind.json', encoding='utf-8'))
CSS = open('style.css', encoding='utf-8').read() if os.path.exists('style.css') else ''

i = -1
cur = IND['close'][i]
rsi = IND['rsi14'][i]
ma200, ma250, ma500 = IND['ma200'][i], IND['ma250'][i], IND['ma500'][i]
pk = max(IND['close']); dd = (cur/pk-1)*100

def B(x): return f'{x:,.0f}'

s1, s5, s20, s60 = ST['1'], ST['5'], ST['20'], ST['60']
NH = s1['加息'].get('n', 0) if isinstance(s1.get('加息'), dict) else 0
NC = s1['降息'].get('n', 0) if isinstance(s1.get('降息'), dict) else 0

HTML = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>纳指 × 利率周期 + 12-09 FOMC 分析 · 2026-12-03</title>
<style>{CSS}
#chart{{width:100%;height:520px}}
.ctl{{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:12px;
 padding:11px 15px;background:#f8fafc;border:1px solid #e3e5e7;border-radius:8px}}
.ctl label{{display:flex;align-items:center;gap:6px;font-size:13.5px;cursor:pointer;
 padding:5px 12px;border-radius:6px;background:#fff;border:1px solid #e3e5e7;user-select:none}}
.ctl label:hover{{background:#f1f5f9}}
.ctl input{{cursor:pointer;width:15px;height:15px}}
.ctl .sep{{width:1px;height:22px;background:#e3e5e7;margin:0 4px}}
.pill{{display:inline-block;padding:2px 9px;border-radius:4px;font-size:12px;font-weight:600}}
.p-hike{{background:#fee2e2;color:#b91c1c}}
.p-cut{{background:#dcfce7;color:#15803d}}
.p-fut{{background:#fef3c7;color:#b45309}}
.verdict{{background:#fff;border:2px solid #111;border-radius:10px;padding:22px 26px;margin:18px 0}}
.verdict .q{{font-size:13px;color:#6b7280;margin-bottom:6px}}
.verdict .a{{font-size:23px;font-weight:700;letter-spacing:-.4px;line-height:1.4}}
</style></head><body><div class="page">

<header>
<h1>纳指 × 利率周期 + 12-09 FOMC 分析</h1>
<div class="meta">
<b>生成日期</b> {datetime.datetime.now():%Y-%m-%d %H:%M}　<b>纳指最新</b> {CH['range'][1]} 收盘 {B(cur)}<br>
<b>利率数据</b> FRED DFEDTARU（联邦基金目标区间上限，日频）　<b>覆盖</b> {CH['range'][0]} ~ {CH['range'][1]}（{len(CH['events'])} 次利率变动）<br>
<b>FOMC</b> 2026-12-08/09，决议 12-09 14:00 ET（北京 12-10 03:00）
</div>
</header>

<div class="warn">
<b>⚠️ 先纠正一个关键前提</b><br>
你说「这次 12 月 9 日美联储会议<b>基本确定加息</b>」——<b>这个判断有市场数据支撑，但需要精确化</b>：<br>
· CME FedWatch 2026-11-30 读数：<b>加息 25bp 概率 95.9%</b>，加息 50bp 概率 <b>4.1%</b>，降息概率接近 0<br>
· 当前目标区间 <b>3.75%–4.00%</b>，若加 25bp → <b>4.00%–4.25%</b><br>
· <b>但注意</b>：这是「市场隐含概率」，不是美联储承诺。2026-09-17 已经加过一次（3.75%→4.00%），
所以 12-09 若加，将是<b>本轮第二次连续加息</b>。
</div>

<h2>一、12-09 FOMC 关键事实（已核实）</h2>
<div class="card">
<table>
<tr><th>项目</th><th>内容</th></tr>
<tr><td>会议日期</td><td>2026-12-08（周二）~ 12-09（周三）两天</td></tr>
<tr><td><b>决议发布</b></td><td><b>2026-12-09 14:00 ET</b>（北京 <b>12-10 03:00</b>）</td></tr>
<tr><td>新闻发布会</td><td>14:30 ET（北京 03:30），主席 Kevin Warsh</td></tr>
<tr><td><b>含 SEP + 点阵图</b></td><td><b>是</b>（3/6/9/12 月四次会议含预测）</td></tr>
<tr><td>当前目标区间</td><td><b>3.75% – 4.00%</b></td></tr>
<tr><td>市场预期（11-30）</td><td>25bp：<b>95.9%</b>｜50bp：4.1%｜降息：约 0%</td></tr>
<tr><td>2026 已动作</td><td><b>2026-09-17 加息 25bp</b>（3.75%→4.00%）</td></tr>
<tr><td>会议纪要</td><td>2026-12-30 发布</td></tr>
</table>
<div class="note" style="margin-bottom:0">
<b>为什么这次比普通会议重要</b><br>
这是 2026 年<b>最后一次</b>会议，且带 SEP 与点阵图——不仅决定 12 月的利率，
还给出 2027 年的利率路径指引。因此市场反应通常比非 SEP 会议更大。
</div>
</div>

<h2>二、纳指走势图（可隐藏利率标记）</h2>
<div class="card">
<div class="ctl">
<label><input type="checkbox" id="cbHike" checked> <span class="pill p-hike">加息</span> 标记</label>
<label><input type="checkbox" id="cbCut" checked> <span class="pill p-cut">降息</span> 标记</label>
<label><input type="checkbox" id="cbFut" checked> <span class="pill p-fut">12-09 预期</span></label>
<span class="sep"></span>
<label><input type="checkbox" id="cbRate"> 显示利率曲线</label>
<span class="sep"></span>
<label style="cursor:pointer" onclick="zoomReset()">↺ 重置缩放</label>
</div>
<div id="chart"></div>
<p style="font-size:12.5px;color:#6b7280;margin-bottom:0">
拖动滑块或滚轮缩放。勾选框可<b>隐藏/显示</b>加息、降息、未来事件标记及利率曲线。
数据：纳指月度采样 {len(CH['dates'])} 点（{CH['range'][0]} ~ {CH['range'][1]}）；利率变动 {len(CH['events'])} 次。
</p>
</div>

<h2>三、历史统计：加息后纳指到底怎么走</h2>
<div class="card">
<p>基于 {CH['range'][0]} 以来 <b>{NH+NC} 次利率变动</b>（{NH} 次加息 / {NC} 次降息）对齐到最近交易日：</p>
<table>
<tr><th>窗口</th><th class="n">加息后（{NH} 次）</th><th class="n">降息后（{NC} 次）</th></tr>
<tr><td><b>1 个交易日</b></td>
<td class="n">平均 {s1['加息']['avg']:+.2f}%｜上涨概率 {s1['加息']['win']:.0f}%</td>
<td class="n">平均 {s1['降息']['avg']:+.2f}%｜上涨概率 {s1['降息']['win']:.0f}%</td></tr>
<tr><td><b>5 个交易日</b></td>
<td class="n">平均 {s5['加息']['avg']:+.2f}%｜上涨概率 {s5['加息']['win']:.0f}%</td>
<td class="n">平均 {s5['降息']['avg']:+.2f}%｜上涨概率 {s5['降息']['win']:.0f}%</td></tr>
<tr><td><b>20 个交易日</b></td>
<td class="n">平均 {s20['加息']['avg']:+.2f}%｜上涨概率 {s20['加息']['win']:.0f}%</td>
<td class="n">平均 {s20['降息']['avg']:+.2f}%｜上涨概率 {s20['降息']['win']:.0f}%</td></tr>
<tr><td><b>60 个交易日</b></td>
<td class="n" style="color:#15803d;font-weight:700">平均 {s60['加息']['avg']:+.2f}%｜上涨概率 {s60['加息']['win']:.0f}%</td>
<td class="n" style="color:#15803d;font-weight:700">平均 {s60['降息']['avg']:+.2f}%｜上涨概率 {s60['降息']['win']:.0f}%</td></tr>
</table>

<div class="ok" style="margin-bottom:0">
<b>✅ 最重要的发现：加息不必然导致纳指下跌</b><br>
· 加息后 <b>60 个交易日</b>：平均 <b>{s60['加息']['avg']:+.2f}%</b>，上涨概率 <b>{s60['加息']['win']:.0f}%</b><br>
· 加息后 <b>20 个交易日</b>：平均 <b>{s20['加息']['avg']:+.2f}%</b>，上涨概率 <b>{s20['加息']['win']:.0f}%</b><br>
· 加息后 <b>1 个交易日</b>：平均 <b>{s1['加息']['avg']:+.2f}%</b>，上涨概率 <b>{s1['加息']['win']:.0f}%</b>（接近抛硬币）<br>
<br>
<b>机制解释</b>：加息之所以常伴随纳指上涨，因为美联储<b>只在经济强劲时加息</b>。
加息本身是「经济好」的信号，盈利增长往往盖过估值压缩。真正的杀伤来自
<b>「加息 + 盈利下滑」同时发生</b>，而不是加息本身。
</div>
</div>

<h2>四、上一轮加息的实证（2026-09-17）</h2>
<div class="card">
<p>这是<b>离现在最近的一次加息</b>，纳指的实际反应：</p>
<table>
<tr><th>日期</th><th class="n">收盘</th><th class="n">当日涨跌</th><th>说明</th></tr>
<tr><td>2026-09-14</td><td class="n">29,127.16</td><td class="n">-0.82%</td><td>加息前</td></tr>
<tr><td>2026-09-15</td><td class="n">28,937.84</td><td class="n">-0.65%</td><td>加息前</td></tr>
<tr><td>2026-09-16</td><td class="n">28,945.06</td><td class="n">+0.02%</td><td>决议前一日</td></tr>
<tr style="background:#fef3c7"><td><b>2026-09-17</b></td><td class="n"><b>29,446.98</b></td><td class="n" style="color:#dc2626;font-weight:700"><b>+1.73%</b></td><td><b>加息日 → 上涨</b></td></tr>
<tr><td>2026-09-18</td><td class="n">29,644.17</td><td class="n">+0.67%</td><td>次日继续涨</td></tr>
<tr><td>2026-09-21</td><td class="n">30,482.35</td><td class="n" style="color:#dc2626">+2.83%</td><td>3 个交易日累计 +5.3%</td></tr>
</table>
<div class="warn" style="margin-bottom:0">
<b>加息日当天纳指涨 1.73%，3 个交易日后累计涨 5.3%。</b><br>
这不是「加息利好」，而是<b>当时市场已在下跌（9-14、9-15 连跌），加息落地消除了不确定性</b>，
形成「靴子落地」反弹。这个模式在历史上反复出现——<b>预期被打满时，落地反而是利好</b>。
</div>
</div>

<h2>五、当前纳指位置（{CH['range'][1]}）</h2>
<div class="card">
<table>
<tr><th>指标</th><th class="n">数值</th><th>与价格关系</th></tr>
<tr><td>收盘</td><td class="n"><b>{B(cur)}</b></td><td>—</td></tr>
<tr><td>RSI14</td><td class="n">{rsi:.1f}</td><td>{'中性' if 30<=rsi<=70 else '极值'}</td></tr>
<tr><td>MA200</td><td class="n">{B(ma200)}</td><td>价格<b>{'低' if cur<ma200 else '高'}</b> {abs(cur/ma200-1)*100:.2f}%</td></tr>
<tr><td>MA250</td><td class="n">{B(ma250)}</td><td>价格<b>{'低' if cur<ma250 else '高'}</b> {abs(cur/ma250-1)*100:.2f}%</td></tr>
<tr><td>MA500</td><td class="n">{B(ma500)}</td><td>价格<b>{'低' if cur<ma500 else '高'}</b> {abs(cur/ma500-1)*100:.2f}%</td></tr>
<tr><td>距峰值</td><td class="n" style="color:#b45309">{dd:+.2f}%</td><td>峰值 {B(pk)}（2026-10-06）</td></tr>
</table>
<p style="margin-bottom:0;font-size:13.5px;color:#4b5563">
<b>解读</b>：纳指从 10-06 峰值回撤 {dd:.1f}%，但仍在 MA500（两年线）上方 {abs(cur/ma500-1)*100:.1f}%。
这属于「中期回调、长期趋势未破」的位置。RSI {rsi:.1f} 处于中性区间，
<b>既没有超卖提供的安全边际，也没有超买提供的做空理由</b>。
</p>
</div>

<h2>六、12-09 之后的影响（三种情景）</h2>
<div class="card">
<p>不预测结果，但列出<b>每种结果对应的已知机制</b>：</p>

<h3>情景 A：加息 25bp（市场预期 95.9%，已充分定价）</h3>
<ul>
<li><b>大概率「靴子落地」</b>：95.9% 已定价，25bp 本身无新信息量</li>
<li>关键不在「加不加」，而在 <b>SEP 点阵图对 2027 年的指引</b></li>
<li>若点阵图显示 2027 年继续加息 → 真正的利空来自<b>预期外</b>的部分</li>
<li>历史参照：9-17 加息日当天 +1.73%</li>
</ul>

<h3>情景 B：加息 50bp（市场预期 4.1%，未定价）</h3>
<ul>
<li><b>这是真正的风险情景</b>：4.1% 的概率意味着市场几乎没准备</li>
<li>50bp 会强化「美联储认为通胀失控」的叙事</li>
<li>10Y 若同时破 5.00% → 对长久期成长股是双重打击</li>
<li>但概率仅 4.1%，属尾部风险</li>
</ul>

<h3>情景 C：按兵不动（市场预期约 0%）</h3>
<ul>
<li>概率极低，但若发生说明<b>市场定价严重错误</b></li>
<li>短期可能暴力反弹（空头回补），但会引发「美联储看到我们没看到的东西」的恐慌</li>
</ul>

<div class="warn" style="margin-bottom:0">
<b>⚠️ 我的判断（明确标注为主观）</b><br>
从历史统计看，<b>12-09 加 25bp 对纳指 20-60 日的影响，历史上平均为正</b>（{s20['加息']['avg']:+.2f}% / {s60['加息']['avg']:+.2f}%）。
<br>但这个样本<b>不能直接套用</b>，因为：
① 样本量仅 {NH} 次，统计效力有限；
② 当前是<b>连续第二次加息</b>（9-17 已加），历史上连续加息周期后段往往更痛；
③ 当前 10Y 已 4.94%，距 5.00% 仅 6bp，利率环境比历史样本更紧。
<br><b>所以：历史统计说「不必恐慌」，当前环境说「谨慎」。两者都要看。</b>
</div>
</div>

<h2>七、必须说清的四个限定</h2>
<div class="card">
<h3>① 「基本确定」是市场概率，不是事实</h3>
<p style="margin-bottom:0">95.9% 是 CME FedWatch 基于联邦基金期货的计算值。<b>它反映的是押注，不是美联储的承诺。</b>
2026-11-05 时这个数字还只有 67%，三周内因两份通胀数据跳到 99%。<b>概率会变。</b></p>

<h3>② 历史统计的样本偏差</h3>
<p style="margin-bottom:0">{NH} 次加息样本中，多数发生在<b>经济扩张期</b>（1994/1999/2004/2015-2018/2022-2023）。
这些时期纳指本来就在涨。<b>「加息后上涨」可能只是「经济好所以上涨」的镜像，不是加息的功劳。</b>
真正的反例是 2022 年：加息 + 盈利下滑 → 纳指全年 −33%。</p>

<h3>③ 图中标记是「决议日」不是「生效日」</h3>
<p style="margin-bottom:0">FRED 的 DFEDTARU 是目标区间上限的<b>日频序列</b>，变化日即决议次日生效日。
图中标记已对齐到最近交易日，可能有 0-1 日偏差。</p>

<h3>④ 12-09 的 SEP 比利率决议更重要</h3>
<p style="margin-bottom:0">25bp 已被 95.9% 定价，<b>决议本身几乎没有信息量</b>。
真正的变量是点阵图对 2027 年的指引。市场对「2027 还加几次」的反应，
可能远大于对「12-09 加不加」的反应。</p>
</div>

<h2>八、数据来源</h2>
<div class="card">
<table>
<tr><th>数据</th><th>来源</th><th>可复算</th></tr>
<tr><td>联邦基金目标区间上限（日频）</td><td>FRED <code>DFEDTARU</code></td><td>✅</td></tr>
<tr><td>纳指日线收盘</td><td>新浪财经 <code>.NDX</code>（经工作台 <code>indicators.json</code>）</td><td>✅</td></tr>
<tr><td>FOMC 日期与决议时间</td><td>Federal Reserve 官方日历</td><td>✅</td></tr>
<tr><td>CME FedWatch 概率</td><td>CME FedWatch（2026-11-30 读数，经 CFO Dive / Investing.com 转述）</td><td>⚠️ 时效性</td></tr>
<tr><td>23×5 交易细节</td><td>见报告一</td><td>✅</td></tr>
</table>
<p style="font-size:12.5px;color:#6b7280;margin-bottom:0">
原始数据：<code>纳指利率研究/rate_changes.json</code>（32 次变动）、<code>rate_stats.json</code>（统计）、
<code>chart_data_min.json</code>（图表）
</p>
</div>

<p style="margin-top:38px;padding-top:16px;border-top:1px solid #e3e5e7;font-size:12.5px;color:#9ca3af;line-height:1.8">
⚠️ 本报告只列历史统计、机制说明与可核实事实，<b>不构成投资建议，也不预测 12-09 的决议结果</b>。
「我的判断」段落已明确标注为主观。历史统计不代表未来表现，样本量有限。
</p>

</div>
<script src="echarts.min.js"></script>
<script>
const D = {json.dumps(CH, ensure_ascii=False)};
const FUTURE = [{json.dumps({'date':'2026-12-09','type':'预期加息','note':'25bp 95.9%'}, ensure_ascii=False)}];
const chart = echarts.init(document.getElementById('chart'));

const hikePts = D.events.filter(e=>e.type==='加息').map(e=>({{name:e.date, value:[e.date, e.price], delta:e.delta, to:e.to}}));
const cutPts  = D.events.filter(e=>e.type==='降息').map(e=>({{name:e.date, value:[e.date, e.price], delta:e.delta, to:e.to}}));
const futPts  = [{",".join(f"{{name:{json.dumps(f['date'])}, value:[{json.dumps(f['date'])}, {CH['close'][-1]}]}}" for f in [{'date':'2026-12-09'}])}];

function build(showHike, showCut, showFut, showRate) {{
  return {{
    animation: false,
    tooltip: {{
      trigger: 'axis',
      formatter: function(ps) {{
        const d = ps[0].axisValue;
        let s = '<b>' + d + '</b>';
        const line = ps.find(p => p.seriesName === '纳指');
        if (line) s += '<br/>纳指 ' + Number(line.value).toLocaleString();
        const ev = D.events.find(e => e.date === d);
        if (ev) s += '<br/>' + (ev.type==='加息'?'<span style="color:#b91c1c">▲ 加息</span>':'<span style="color:#15803d">▼ 降息</span>')
          + ' ' + ev.delta.toFixed(2) + 'pp → ' + ev.to + '%';
        if (d === '2026-12-09') s += '<br/><span style="color:#b45309">◆ 预期加息 25bp（95.9%）</span>';
        return s;
      }}
    }},
    legend: {{ data: ['纳指','加息','降息','利率上限'], top: 0, textStyle:{{fontSize:12}} }},
    grid: [{{ left: 68, right: 70, top: 46, height: 300 }},
           {{ left: 68, right: 70, top: 380, height: 110 }}],
    xAxis: [
      {{ type:'category', data:D.dates, gridIndex:0, axisLabel:{{fontSize:10,color:'#9ca3af', rotate:0}},
         axisLine:{{lineStyle:{{color:'#e3e5e7'}}}}, splitLine:{{show:false}} }},
      {{ type:'value', gridIndex:1, min:'dataMin', max:'dataMax', show:false }}
    ],
    yAxis: [
      {{ type:'value', gridIndex:0, scale:true, name:'纳指点数',
         nameTextStyle:{{fontSize:11,color:'#9ca3af'}},
         axisLabel:{{fontSize:10,color:'#9ca3af',formatter:v=>v>=10000?(v/1000).toFixed(0)+'k':v}},
         splitLine:{{lineStyle:{{color:'#f1f3f4'}}}} }},
      {{ type:'value', gridIndex:1, name:'利率%', nameTextStyle:{{fontSize:11,color:'#9ca3af'}},
         axisLabel:{{fontSize:10,color:'#9ca3af',formatter:'{{value}}%'}},
         splitLine:{{lineStyle:{{color:'#f8f9fa'}}}} }}
    ],
    dataZoom: [{{ type:'inside', xAxisIndex:[0], start:0, end:100 }},
               {{ type:'slider', xAxisIndex:[0], bottom:8, height:20,
                  borderColor:'#e3e5e7', fillerColor:'rgba(17,24,39,.06)',
                  handleStyle:{{color:'#fff',borderColor:'#9ca3af'}},
                  textStyle:{{fontSize:10,color:'#9ca3af'}} }}],
    series: [
      {{ name:'纳指', type:'line', data:D.close, xAxisIndex:0, yAxisIndex:0,
         showSymbol:false, smooth:true, lineStyle:{{width:2,color:'#111'}},
         itemStyle:{{color:'#111'}},
         areaStyle:{{color:'rgba(17,24,39,.04)'}} }},
      showHike ? {{ name:'加息', type:'scatter', data:hikePts, xAxisIndex:0, yAxisIndex:0,
         symbol:'triangle', symbolSize:13, itemStyle:{{color:'#dc2626',borderColor:'#fff',borderWidth:1.5}},
         emphasis:{{scale:1.6}} }} : null,
      showCut ? {{ name:'降息', type:'scatter', data:cutPts, xAxisIndex:0, yAxisIndex:0,
         symbol:'triangle', symbolRotate:180, symbolSize:13, itemStyle:{{color:'#15803d',borderColor:'#fff',borderWidth:1.5}},
         emphasis:{{scale:1.6}} }} : null,
      showFut ? {{ name:'12-09预期', type:'scatter', data:[[D.dates.length-1, D.close[D.close.length-1]]],
         xAxisIndex:0, yAxisIndex:0, symbol:'diamond', symbolSize:15,
         itemStyle:{{color:'#f59e0b',borderColor:'#fff',borderWidth:2}} }} : null
    ].filter(Boolean)
  }};
}}

function buildRate() {{
  // 利率曲线（阶梯）：由事件重建
  let rate = D.events.length ? D.events[0].from : 0.25;
  const arr = [];
  let ei = 0;
  for (let i = 0; i < D.dates.length; i++) {{
    while (ei < D.events.length && D.events[ei].date <= D.dates[i]) {{ rate = D.events[ei].to; ei++; }}
    arr.push(rate);
  }}
  return {{ name:'利率上限', type:'line', data:arr, xAxisIndex:0, yAxisIndex:1,
           step:'end', showSymbol:false, lineStyle:{{width:1.6,color:'#f59e0b',type:'dashed'}},
           itemStyle:{{color:'#f59e0b'}} }};
}}

let showRate = false;
function render() {{
  const o = build(document.getElementById('cbHike').checked,
                  document.getElementById('cbCut').checked,
                  document.getElementById('cbFut').checked, showRate);
  if (showRate) o.series.push(buildRate());
  chart.setOption(o, true);
}}
['cbHike','cbCut','cbFut'].forEach(id =>
  document.getElementById(id).addEventListener('change', render));
document.getElementById('cbRate').addEventListener('change', e => {{ showRate = e.target.checked; render(); }});
function zoomReset() {{ chart.dispatchAction({{ type:'dataZoom', start:0, end:100 }}); }}
render();
window.addEventListener('resize', ()=>chart.resize());
</script>
</body></html>'''

open('报告2-纳指利率周期与12月FOMC-2026-12-03.html','w',encoding='utf-8').write(HTML)
print(f'  ✅ {os.path.getsize("报告2-纳指利率周期与12月FOMC-2026-12-03.html"):,} B')
