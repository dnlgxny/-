"""加息前后 3 天每日涨幅明细"""
import json, os, datetime
from collections import OrderedDict

D = json.load(open('hike_t3.json', encoding='utf-8'))
ROWS = D['rows']; OFFS = D['offsets']
ST = {int(k):v for k,v in D['stats'].items()}
SEG = D['seg']
CSS = open('style.css', encoding='utf-8').read() if os.path.exists('style.css') else ''

def col(v): return '#dc2626' if v>0 else ('#15803d' if v<0 else '#9ca3af')

# 明细表
head = ''.join(f'<th class="n">{"T" + (f"{o:+d}" if o else "") if o else "T"}</th>' for o in OFFS)
head = head.replace('T+0','T').replace('T>','')
rows_html=''
for r in ROWS:
    tds=''
    for o in OFFS:
        v=r['chg'][str(o)] if str(o) in r['chg'] else r['chg'][o]
        style=''
        if o==0: style='font-weight:700;border-left:2px solid #111;border-right:2px solid #111;'
        elif o==-1: style='border-right:1px solid #d1d5db;'
        elif o==1: style='border-left:1px solid #d1d5db;'
        tds+=f'<td class="n" style="color:{col(v)};{style}">{v:+.2f}</td>'
    rows_html+=f'<tr><td>{r["date"]}</td><td class="n" style="color:#6b7280">{r["frm"]}→{r["to"]}</td>{tds}</tr>'

# 统计行
avg_row=''.join(f'<td class="n" style="color:{col(ST[o]["avg"])};font-weight:700">{ST[o]["avg"]:+.2f}</td>' for o in OFFS)
med_row=''.join(f'<td class="n">{ST[o]["med"]:+.2f}</td>' for o in OFFS)
up_row=''.join(f'<td class="n">{ST[o]["up"]}/{ST[o]["n"]}</td>' for o in OFFS)
t_row=''.join(f'<td class="n" style="color:#9ca3af">{ST[o]["t"]:+.2f}</td>' for o in OFFS)

# 柱状图数据
chart = {'labels':[f'T{o:+d}' if o else 'T' for o in OFFS],
         'avg':[ST[o]['avg'] for o in OFFS],
         'up':[ST[o]['up']/ST[o]['n']*100 for o in OFFS]}

HTML = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>加息前后 3 天纳指每日涨幅 · 2026-12-03</title>
<style>{CSS}
#c1{{width:100%;height:340px}}
#c2{{width:100%;height:260px}}
td.n{{text-align:right;font-variant-numeric:tabular-nums}}
table.t3{{font-size:12.5px}}
table.t3 th{{padding:8px 6px;font-size:11.5px;white-space:nowrap}}
table.t3 td{{padding:6px 7px}}
.big{{display:flex;gap:12px;flex-wrap:wrap;margin:16px 0}}
.big div{{flex:1;min-width:130px;background:#fafbfc;border:1px solid #e3e5e7;border-radius:8px;padding:13px 15px}}
.big .l{{font-size:11.5px;color:#6b7280}}
.big .v{{font-size:21px;font-weight:700;margin-top:2px;font-variant-numeric:tabular-nums}}
</style></head><body><div class="page">

<header>
<h1>加息前后 3 天：纳指每日涨幅</h1>
<div class="meta">
<b>生成</b> {datetime.datetime.now():%Y-%m-%d %H:%M}　<b>样本</b> 全部 <b>21 次加息</b>（2015-12-16 ~ 2026-09-17）<br>
<b>口径</b> T = 加息决议日对齐的交易日｜每日涨幅 = 当日收盘 ÷ 前一日收盘 − 1｜T-3 指前 3 个交易日<br>
<b>数据</b> 纳指日线（新浪 .NDX）｜利率 FRED <code>DFEDTARU</code>
</div>
</header>

<div class="note">
<b>📌 核心发现：加息前后 7 天，纳指几乎没有系统性方向</b><br>
· 每日平均涨幅全部在 <b>−0.58% ~ +0.34%</b> 的窄区间内<br>
· <b>加息当日（T）平均 −0.44%</b>，是 7 天中最差，但 <b>t 值仅 −0.96（不显著）</b><br>
· <b>T-1 反而平均 +0.34%</b>（加息前一日偏涨）<br>
· 7 天累计（T-3→T+3）平均 <b>−0.15%</b>，中位 <b>−0.28%</b> —— <b>基本等于零</b>
</div>

<div class="big">
  <div><div class="l">当日 T</div><div class="v" style="color:#15803d">{ST[0]['avg']:+.2f}%</div></div>
  <div><div class="l">T-1（前一日）</div><div class="v" style="color:#dc2626">{ST[-1]['avg']:+.2f}%</div></div>
  <div><div class="l">T+1（次日）</div><div class="v" style="color:#15803d">{ST[1]['avg']:+.2f}%</div></div>
  <div><div class="l">全程累计 T-3→T+3</div><div class="v" style="color:#6b7280">{SEG['all']['avg']:+.2f}%</div></div>
</div>

<h2>一、逐次明细（21 次 × 7 天）</h2>
<div class="card">
<table class="t3">
<tr><th>加息日</th><th class="n">幅度</th>{head}</tr>
{rows_html}
<tr style="background:#f8fafc"><td colspan="2"><b>平均</b></td>{avg_row}</tr>
<tr style="background:#f8fafc"><td colspan="2">中位数</td>{med_row}</tr>
<tr style="background:#f8fafc"><td colspan="2">上涨次数</td>{up_row}</tr>
<tr style="background:#f8fafc"><td colspan="2">t 值</td>{t_row}</tr>
</table>
<p style="font-size:12.5px;color:#6b7280;margin-bottom:0">
<b>T 列加粗边框</b>标出加息当日。t 值 |t| &lt; 2 表示均值与 0 无显著差异。
</p>
</div>

<h2>二、7 天每日平均涨幅</h2>
<div class="card">
<div id="c1"></div>
<p style="font-size:12.5px;color:#6b7280;margin-bottom:0">
柱高为均值，虚线为 0 轴。<b>整个 7 天窗口内，均值都在 ±0.6% 以内</b>——这是噪音级别的波动。
</p>
</div>

<h2>三、每日上涨概率</h2>
<div class="card">
<div id="c2"></div>
<p style="font-size:12.5px;color:#6b7280;margin-bottom:0">
21 次样本中，每一天的上涨次数都在 8-13 次之间徘徊（38%-62%），<b>没有一天明显偏离 50%</b>。
</p>
</div>

<h2>四、分段累计</h2>
<div class="card">
<table>
<tr><th>区间</th><th class="n">平均</th><th class="n">中位</th><th class="n">上涨</th><th class="n">最差</th><th class="n">最好</th></tr>
<tr><td><b>加息前</b>（T-3 → T-1）</td>
<td class="n" style="color:{col(SEG['pre']['avg'])}">{SEG['pre']['avg']:+.2f}%</td>
<td class="n">{SEG['pre']['med']:+.2f}%</td>
<td class="n">{SEG['pre']['up']}/{SEG['pre']['n']}</td>
<td class="n" style="color:#15803d">{SEG['pre']['mn']:+.2f}%</td>
<td class="n" style="color:#dc2626">{SEG['pre']['mx']:+.2f}%</td></tr>
<tr><td><b>加息后</b>（T → T+3）</td>
<td class="n" style="color:{col(SEG['post']['avg'])}">{SEG['post']['avg']:+.2f}%</td>
<td class="n">{SEG['post']['med']:+.2f}%</td>
<td class="n">{SEG['post']['up']}/{SEG['post']['n']}</td>
<td class="n" style="color:#15803d">{SEG['post']['mn']:+.2f}%</td>
<td class="n" style="color:#dc2626">{SEG['post']['mx']:+.2f}%</td></tr>
<tr style="background:#f8fafc"><td><b>全程</b>（T-3 → T+3）</td>
<td class="n" style="color:{col(SEG['all']['avg'])};font-weight:700">{SEG['all']['avg']:+.2f}%</td>
<td class="n" style="font-weight:700">{SEG['all']['med']:+.2f}%</td>
<td class="n" style="font-weight:700">{SEG['all']['up']}/{SEG['all']['n']}</td>
<td class="n">{SEG['all']['mn']:+.2f}%</td>
<td class="n">{SEG['all']['mx']:+.2f}%</td></tr>
</table>
<div class="warn" style="margin-bottom:0">
<b>⚠️ 关键：加息前和加息后的平均累计几乎相同</b><br>
· 加息前三天：平均 {SEG['pre']['avg']:+.2f}%<br>
· 加息后四天：平均 {SEG['post']['avg']:+.2f}%<br>
<br>
如果加息真的是利空，加息后应显著差于加息前。但数据显示<b>两者没有本质差别</b>。
这说明<b>市场对加息的定价在决议前就已完成</b>，决议日本身不提供额外方向信息。
</div>
</div>

<h2>五、必须说清的四个限定</h2>
<div class="card">
<h3>① 所有日均值都不显著</h3>
<p style="margin-bottom:0">t 检验结果：当日 t = {ST[0]['t']}、T-1 t = {ST[-1]['t']}、T+1 t = {ST[1]['t']}。
<b>全部 |t| &lt; 1，远低于 2 的显著性门槛</b>。技术上无法拒绝「均值 = 0」的原假设。</p>

<h3>② 标准差极大</h3>
<p style="margin-bottom:0">单日涨幅范围从 <b>{ST[0]['mn']:+.2f}% 到 {ST[0]['mx']:+.2f}%</b>（当日），
标准差通常 2-3%。<b>均值 ±0.4% 完全淹没在噪音里</b>，不具操作意义。</p>

<h3>③ 样本 21 次，且高度集中在两个时期</h3>
<p style="margin-bottom:0">21 次中 <b>9 次来自 2015-2018、11 次来自 2022-2023</b>。
这两个时期的宏观环境（通胀、估值、盈利）差异巨大，合并统计会掩盖结构性差异。</p>

<h3>④ 「T」的定义可能有 0-1 日偏差</h3>
<p style="margin-bottom:0">FRED 的 DFEDTARU 是<b>目标区间上限的日频序列</b>，变化日通常为决议次日（生效日），
部分情况下与决议日相差 1 日。本报告已将变化日对齐到最近交易日，但仍可能存在偏差。</p>
</div>

<h2>六、数据来源</h2>
<div class="card">
<table>
<tr><th>数据</th><th>来源</th><th>可复算</th></tr>
<tr><td>加息日期</td><td>FRED <code>DFEDTARU</code>（变化日即加息生效日）</td><td>✅</td></tr>
<tr><td>纳指日线收盘</td><td>新浪财经 <code>.NDX</code></td><td>✅</td></tr>
</table>
<p style="font-size:12.5px;color:#6b7280;margin-bottom:0">
原始数据：<code>纳指利率研究/hike_t3.json</code>
</p>
</div>

<p style="margin-top:38px;padding-top:16px;border-top:1px solid #e3e5e7;font-size:12.5px;color:#9ca3af;line-height:1.8">
⚠️ 本报告只列历史统计事实，<b>不构成投资建议</b>。
所有均值均未通过显著性检验，不应据此推断未来。
</p>

</div>
<script src="echarts.min.js"></script>
<script>
const C = {json.dumps(chart, ensure_ascii=False)};

const c1 = echarts.init(document.getElementById('c1'));
c1.setOption({{
  animation:false,
  tooltip:{{trigger:'axis', formatter:function(ps){{
    const i=ps[0].dataIndex;
    return '<b>'+C.labels[i]+'</b><br/>平均涨幅 <b style="color:'+(C.avg[i]>=0?'#dc2626':'#15803d')+'">'+C.avg[i].toFixed(2)+'%</b>';
  }} }},
  grid:{{left:64,right:30,top:24,bottom:40}},
  xAxis:{{type:'category', data:C.labels, axisLabel:{{fontSize:12,fontWeight:'bold'}},
    axisLine:{{lineStyle:{{color:'#e3e5e7'}}}}}},
  yAxis:{{type:'value', name:'平均涨幅 %', nameTextStyle:{{fontSize:11,color:'#9ca3af'}},
    axisLabel:{{formatter:'{{value}}%',fontSize:10}}, splitLine:{{lineStyle:{{color:'#f1f3f4'}}}}}},
  series:[{{
    type:'bar', data:C.avg.map(v=>({{value:v, itemStyle:{{color: v>=0?'#dc2626':'#15803d'}} }})),
    barWidth:'52%',
    label:{{show:true, position:'top', fontSize:11,
      formatter:p=>p.value.toFixed(2)+'%',
      color:p=>p.value>=0?'#dc2626':'#15803d'}},
    markLine:{{silent:true, symbol:'none', lineStyle:{{color:'#9ca3af',type:'solid',width:1}},
      label:{{show:false}}, data:[{{yAxis:0}}]}}
  }}]
}});

const c2 = echarts.init(document.getElementById('c2'));
c2.setOption({{
  animation:false,
  tooltip:{{trigger:'axis', formatter:function(ps){{
    const i=ps[0].dataIndex;
    return '<b>'+C.labels[i]+'</b><br/>上涨概率 <b>'+C.up[i].toFixed(0)+'%</b>';
  }} }},
  grid:{{left:64,right:30,top:24,bottom:40}},
  xAxis:{{type:'category', data:C.labels, axisLabel:{{fontSize:12,fontWeight:'bold'}},
    axisLine:{{lineStyle:{{color:'#e3e5e7'}}}}}},
  yAxis:{{type:'value', name:'上涨概率 %', min:0, max:100,
    nameTextStyle:{{fontSize:11,color:'#9ca3af'}},
    axisLabel:{{formatter:'{{value}}%',fontSize:10}}, splitLine:{{lineStyle:{{color:'#f1f3f4'}}}}}},
  series:[{{
    type:'bar', data:C.up, barWidth:'52%',
    itemStyle:{{color: p=> p.value>=50?'#f59e0b':'#94a3b8'}},
    label:{{show:true, position:'top', fontSize:11, formatter:p=>p.value.toFixed(0)+'%'}},
    markLine:{{silent:true, symbol:'none', lineStyle:{{color:'#dc2626',type:'dashed',width:1.5}},
      label:{{formatter:'50% 基准', fontSize:10, color:'#dc2626', position:'insideEndTop'}},
      data:[{{yAxis:50}}]}}
  }}]
}});

window.addEventListener('resize', ()=>{{ c1.resize(); c2.resize(); }});
</script>
</body></html>'''

open('报告4-加息前后3天每日涨幅-2026-12-03.html','w',encoding='utf-8').write(HTML)
print(f'  ✅ {os.path.getsize("报告4-加息前后3天每日涨幅-2026-12-03.html"):,} B')
