"""连涨 3/5 天后的后两日表现"""
import json, os, datetime
D = json.load(open('runup_stats.json', encoding='utf-8'))
CSS = open('style.css', encoding='utf-8').read() if os.path.exists('style.css') else ''

def col(v): return '#dc2626' if v>0 else ('#15803d' if v<0 else '#9ca3af')

G = {k:D[k] for k in ['3_exact','3_atleast','5_exact','5_atleast','base','after_down']}
RL = D['runlen']

def row(lbl, key, hl=False):
    d=G[key]
    bg='background:#f8fafc;' if hl else ''
    w='font-weight:700;' if hl else ''
    return (f'<tr style="{bg}"><td style="{w}">{lbl}</td>'
            f'<td class="n">{d["n"]}</td>'
            f'<td class="n" style="color:{col(d["d1"]["avg"])}">{d["d1"]["avg"]:+.2f}%</td>'
            f'<td class="n">{d["d1"]["up"]/d["d1"]["n"]*100:.1f}%</td>'
            f'<td class="n" style="color:{col(d["d2s"]["avg"])}">{d["d2s"]["avg"]:+.2f}%</td>'
            f'<td class="n" style="color:{col(d["d2"]["avg"])};{w}">{d["d2"]["avg"]:+.2f}%</td>'
            f'<td class="n">{d["d2"]["up"]/d["d2"]["n"]*100:.1f}%</td>'
            f'<td class="n" style="color:#9ca3af">{d["d2"]["t"]:+.2f}</td></tr>')

# 连涨分布表
run_rows=''
for k in sorted(RL, key=lambda x:int(x)):
    if int(k)>10: continue
    v=RL[k]
    bar='█'*min(v//20,30)
    run_rows+=f'<tr><td class="n">{k} 天</td><td class="n">{v}</td><td style="color:#c026d3;font-size:11px;letter-spacing:-1px">{bar}</td></tr>'

# 对比差值
b=G['base']; 
d3=G['3_atleast']; d5=G['5_atleast']; dd=G['after_down']

HTML = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>连涨 3/5 天后的后两日表现 · 2026-12-03</title>
<style>{CSS}
#c1{{width:100%;height:320px}}
td.n{{text-align:right;font-variant-numeric:tabular-nums}}
.big{{display:flex;gap:12px;flex-wrap:wrap;margin:16px 0}}
.big div{{flex:1;min-width:140px;background:#fafbfc;border:1px solid #e3e5e7;border-radius:8px;padding:13px 15px}}
.big .l{{font-size:11.5px;color:#6b7280}}
.big .v{{font-size:21px;font-weight:700;margin-top:2px;font-variant-numeric:tabular-nums}}
</style></head><body><div class="page">

<header>
<h1>连涨 3 天 / 5 天后的后两日表现</h1>
<div class="meta">
<b>生成</b> {datetime.datetime.now():%Y-%m-%d %H:%M}　<b>样本</b> 纳指100 全部 {D['total_days']} 个交易日（{D['range'][0]} ~ {D['range'][1]}）<br>
<b>口径</b> 连涨 = 收盘价连续高于前一日｜「后两日」= 连涨终点起 2 个交易日的累计涨跌（终点收盘 → T+2 收盘）<br>
<b>数据</b> 新浪财经 <code>.NDX</code> 日线
</div>
</header>

<div class="warn">
<b>⚠️ 先说结论：连涨之后没有「继续涨」的优势，反而略弱于平均</b><br>
· 连涨 ≥3 天后两日：平均 <b>{d3['d2']['avg']:+.2f}%</b>，上涨 <b>{d3['d2']['up']/d3['d2']['n']*100:.1f}%</b><br>
· 连涨 ≥5 天后两日：平均 <b>{d5['d2']['avg']:+.2f}%</b>，上涨 <b>{d5['d2']['up']/d5['d2']['n']*100:.1f}%</b><br>
· <b>全样本基准</b>（任意一天后两日）：平均 <b>{b['d2']['avg']:+.2f}%</b>，上涨 <b>{b['d2']['up']/b['d2']['n']*100:.1f}%</b><br>
<br>
<b>连涨后的均值比基准更低</b>（{d3['d2']['avg']-b['d2']['avg']:+.3f}pp / {d5['d2']['avg']-b['d2']['avg']:+.3f}pp）。
「涨多了要跌」在这份数据里<b>没有统计支撑</b>。
</div>

<div class="big">
  <div><div class="l">连涨≥3天 后两日</div><div class="v" style="color:{col(d3['d2']['avg'])}">{d3['d2']['avg']:+.2f}%</div></div>
  <div><div class="l">连涨≥5天 后两日</div><div class="v" style="color:{col(d5['d2']['avg'])}">{d5['d2']['avg']:+.2f}%</div></div>
  <div><div class="l">全样本基准</div><div class="v" style="color:{col(b['d2']['avg'])}">{b['d2']['avg']:+.2f}%</div></div>
  <div><div class="l">下跌后 后两日</div><div class="v" style="color:#dc2626">{dd['d2']['avg']:+.2f}%</div></div>
</div>

<h2>一、核心对比表</h2>
<div class="card">
<table>
<tr><th>情形</th><th class="n">样本</th><th class="n">次日</th><th class="n">次日上涨</th>
<th class="n">第2日</th><th class="n">后两日累计</th><th class="n">累计上涨</th><th class="n">t 值</th></tr>
{row('连涨恰好 3 天','3_exact')}
{row('连涨 ≥3 天','3_atleast',True)}
{row('连涨恰好 5 天','5_exact')}
{row('连涨 ≥5 天','5_atleast',True)}
{row('全样本基准（任意日）','base',True)}
{row('下跌后（单日跌）','after_down')}
</table>
<p style="font-size:12.5px;color:#6b7280;margin-bottom:0">
<b>「恰好」与「≥」两个口径</b>：「恰好连涨 N 天」= 第 N 天涨、第 N+1 天不涨；
「连涨 ≥N 天」= 只要达到 N 天就计入（会产生重叠样本）。两者结论一致。
</p>
</div>

<h2>二、关键发现：三个反直觉事实</h2>
<div class="card">

<h3>① 连涨后的表现不如基准</h3>
<p>连涨 ≥3 天后两日平均 <b>{d3['d2']['avg']:+.2f}%</b>，而基准是 <b>{b['d2']['avg']:+.2f}%</b>。
连涨 ≥5 天是 <b>{d5['d2']['avg']:+.2f}%</b>，也低于基准。</p>
<p style="margin-bottom:0">虽然差异仅 0.03-0.07 个百分点（几乎可忽略），但方向明确：
<b>连涨之后并没有更高的上涨概率</b>。</p>

<h3>② 上涨概率反而略高，但均值更低</h3>
<p>连涨 ≥3 天后两日上涨概率 <b>{d3['d2']['up']/d3['d2']['n']*100:.1f}%</b>，高于基准 {b['d2']['up']/b['d2']['n']*100:.1f}%。</p>
<p style="margin-bottom:0">但平均涨幅却更低，说明<b>连涨后的上涨幅度小、下跌幅度大</b>（赢面略高但赢得少）。
这是典型的「小赢大输」结构。</p>

<h3>③ 下跌后反而更好</h3>
<p style="margin-bottom:0">下跌后两日平均 <b style="color:#dc2626">{dd['d2']['avg']:+.2f}%</b>，<b>是全部情形中最高的</b>，
且 t 值 {dd['d2']['t']:+.2f}（显著）。这与「连涨要跌」形成鲜明对比——
<b>在这份数据里，「跌了买」比「涨了追」更有统计支撑</b>。
但这很可能是纳指长期上涨的副产品（下跌后回归的概率天然更高）。</p>
</div>

<h2>三、连涨段长度分布</h2>
<div class="card">
<table>
<tr><th class="n">连涨天数</th><th class="n">出现次数</th><th>分布</th></tr>
{run_rows}
</table>
<p style="font-size:12.5px;color:#6b7280;margin-bottom:0">
全样本 {D['total_days']} 个交易日中，上涨日占 <b>55.0%</b>。
连涨 3 天出现 <b>{RL.get('3','0')}</b> 次，连涨 5 天 <b>{RL.get('5','0')}</b> 次，最长连涨 <b>14 天</b>。
</p>
</div>

<h2>四、可视化：三种情形的后两日表现</h2>
<div class="card"><div id="c1"></div></div>

<h2>五、必须说清的四个限定</h2>
<div class="card">
<h3>① 差异极小，接近噪音</h3>
<p style="margin-bottom:0">连涨与基准的均值差仅 <b>0.03-0.07 个百分点</b>，
而单日标准差约 <b>1.5%</b>。这个差异<b>不具统计意义，也不具操作价值</b>。</p>

<h3>② 只有「基准」和「下跌后」显著</h3>
<p style="margin-bottom:0">t 值：基准 <b>{b['d2']['t']:+.2f}</b>、下跌后 <b>{dd['d2']['t']:+.2f}</b>（均显著），
而连涨 3/5 天的 t 值仅 <b>{d3['d2']['t']:+.2f} / {d5['d2']['t']:+.2f}</b>（不显著）。
<b>样本量虽大（961/298 次），但效果太弱，无法拒绝「无差异」</b>。</p>

<h3>③ 重叠样本问题</h3>
<p style="margin-bottom:0">「连涨 ≥3 天」口径中，连涨 6 天的段会被计入 4 次（第 3、4、5、6 天）。
这会让样本不完全独立。但「恰好 N 天」口径（不重叠）结论一致，说明不是重叠造成的假象。</p>

<h3>④ 这是「纳指」不是「个股」</h3>
<p style="margin-bottom:0">指数由 100 只股票构成，<b>短期动量效应被分散化削弱</b>。
个股层面的「连涨惯性」可能更强，但指数层面几乎观察不到。</p>
</div>

<h2>六、数据来源</h2>
<div class="card">
<table>
<tr><th>数据</th><th>来源</th><th>可复算</th></tr>
<tr><td>纳指日线收盘</td><td>新浪财经 <code>.NDX</code>（经工作台 indicators.json）</td><td>✅</td></tr>
</table>
<p style="font-size:12.5px;color:#6b7280;margin-bottom:0">
原始数据：<code>纳指利率研究/runup_stats.json</code>
</p>
</div>

<p style="margin-top:38px;padding-top:16px;border-top:1px solid #e3e5e7;font-size:12.5px;color:#9ca3af;line-height:1.8">
⚠️ 本报告只列历史统计事实，<b>不构成投资建议</b>。
连涨效应在统计上不显著，不应作为交易依据。
</p>

</div>
<script src="echarts.min.js"></script>
<script>
const C = {{
  labels: ['连涨恰好3天','连涨≥3天','连涨恰好5天','连涨≥5天','全样本基准','下跌后'],
  vals: [{G['3_exact']['d2']['avg']}, {G['3_atleast']['d2']['avg']}, {G['5_exact']['d2']['avg']},
         {G['5_atleast']['d2']['avg']}, {G['base']['d2']['avg']}, {G['after_down']['d2']['avg']}],
  ups:  [{G['3_exact']['d2']['up']/G['3_exact']['d2']['n']*100}, {G['3_atleast']['d2']['up']/G['3_atleast']['d2']['n']*100},
         {G['5_exact']['d2']['up']/G['5_exact']['d2']['n']*100}, {G['5_atleast']['d2']['up']/G['5_atleast']['d2']['n']*100},
         {G['base']['d2']['up']/G['base']['d2']['n']*100}, {G['after_down']['d2']['up']/G['after_down']['d2']['n']*100}]
}};
const c1 = echarts.init(document.getElementById('c1'));
c1.setOption({{
  animation:false,
  tooltip:{{trigger:'axis', formatter:function(ps){{
    const i=ps[0].dataIndex;
    return '<b>'+C.labels[i]+'</b><br/>后两日平均 <b>'+C.vals[i].toFixed(2)+'%</b><br/>上涨概率 <b>'+C.ups[i].toFixed(1)+'%</b>';
  }} }},
  legend:{{data:['后两日平均涨幅','上涨概率'], top:0, textStyle:{{fontSize:12}}}},
  grid:{{left:66,right:66,top:44,bottom:60}},
  xAxis:{{type:'category', data:C.labels, axisLabel:{{fontSize:11, rotate:20}},
    axisLine:{{lineStyle:{{color:'#e3e5e7'}}}}}},
  yAxis:[
    {{type:'value', name:'平均涨幅 %', position:'left', scale:true,
      nameTextStyle:{{fontSize:11,color:'#9ca3af'}},
      axisLabel:{{formatter:v=>v.toFixed(2)+'%',fontSize:10}},
      splitLine:{{lineStyle:{{color:'#f1f3f4'}}}}}},
    {{type:'value', name:'上涨概率 %', position:'right', min:50, max:65,
      nameTextStyle:{{fontSize:11,color:'#9ca3af'}},
      axisLabel:{{formatter:'{{value}}%',fontSize:10}},
      splitLine:{{show:false}}}}
  ],
  series:[
    {{ name:'后两日平均涨幅', type:'bar', yAxisIndex:0, data:C.vals.map(v=>({{value:v,
       itemStyle:{{color: v>0.1?'#dc2626':(v>0?'#fca5a5':'#15803d')}} }})), barWidth:'46%',
       label:{{show:true,position:'top',fontSize:11,formatter:p=>p.value.toFixed(2)+'%'}},
       markLine:{{silent:true, symbol:'none', lineStyle:{{color:'#9ca3af',type:'dashed',width:1}},
         label:{{formatter:'0',fontSize:10}}, data:[{{yAxis:0}}]}}
    }},
    {{ name:'上涨概率', type:'line', yAxisIndex:1, data:C.ups,
       symbol:'circle', symbolSize:9, lineStyle:{{width:2,color:'#f59e0b'}},
       itemStyle:{{color:'#f59e0b'}},
       label:{{show:true,position:'top',fontSize:10,formatter:p=>p.value.toFixed(1)+'%',color:'#b45309'}} }}
  ]
}});
window.addEventListener('resize', ()=>c1.resize());
</script>
</body></html>'''

open('报告5-连涨3天5天后的表现-2026-12-03.html','w',encoding='utf-8').write(HTML)
print(f'  ✅ {os.path.getsize("报告5-连涨3天5天后的表现-2026-12-03.html"):,} B')
