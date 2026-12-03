"""加息日及后一周纳指表现明细报告"""
import json, os, datetime, statistics
from collections import defaultdict

R = json.load(open('hike_data.json', encoding='utf-8'))
CSS = open('style.css', encoding='utf-8').read() if os.path.exists('style.css') else ''

def col(v):
    return '#dc2626' if v > 0 else ('#15803d' if v < 0 else '#6b7280')

# 表格行
rows_html = ''
for r in R:
    rows_html += (
        f'<tr><td>{r["date"]}</td>'
        f'<td class="n">{r["frm"]}% → {r["to"]}%</td>'
        f'<td class="n" style="color:{col(r["d0"])};font-weight:600">{r["d0"]:+.2f}%</td>'
        f'<td class="n" style="color:{col(r["d1"])}">{r["d1"]:+.2f}%</td>'
        f'<td class="n" style="color:{col(r["d5"])};font-weight:700">{r["d5"]:+.2f}%</td>'
        f'<td class="n">{"✅" if r["d5"]>0 else "❌"}</td></tr>')

# 统计
d0s=[r['d0'] for r in R]; d1s=[r['d1'] for r in R]; d5s=[r['d5'] for r in R]
def stat(vs):
    up=sum(1 for v in vs if v>0)
    return dict(avg=statistics.mean(vs), med=statistics.median(vs),
                up=up, n=len(vs), mn=min(vs), mx=max(vs))

S0,S1,S5 = stat(d0s), stat(d1s), stat(d5s)

# 分组
groups=defaultdict(list)
for r in R:
    y=int(r['date'][:4])
    g='2015-2018 缓慢加息' if y<=2018 else ('2022 激进加息' if y==2022 else ('2023 尾声' if y==2023 else '2026 重新加息'))
    groups[g].append(r)
g_html=''
for g in ['2015-2018 缓慢加息','2022 激进加息','2023 尾声','2026 重新加息']:
    if g not in groups: continue
    rs=groups[g]
    a0=statistics.mean([r['d0'] for r in rs])
    a5=statistics.mean([r['d5'] for r in rs])
    up=sum(1 for r in rs if r['d5']>0)
    g_html += (f'<tr><td><b>{g}</b></td><td class="n">{len(rs)}</td>'
               f'<td class="n" style="color:{col(a0)}">{a0:+.2f}%</td>'
               f'<td class="n" style="color:{col(a5)};font-weight:600">{a5:+.2f}%</td>'
               f'<td class="n">{up}/{len(rs)}</td></tr>')

# 极端案例
worst=sorted(R,key=lambda r:r['d5'])[:3]
best=sorted(R,key=lambda r:r['d5'])[-3:][::-1]
def case_html(arr, cls):
    h=''
    for r in arr:
        h+=(f'<tr><td>{r["date"]}</td><td class="n">{r["frm"]}%→{r["to"]}%</td>'
            f'<td class="n" style="color:{col(r["d0"])}">{r["d0"]:+.2f}%</td>'
            f'<td class="n" style="color:{col(r["d5"])};font-weight:700">{r["d5"]:+.2f}%</td></tr>')
    return h

HTML = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>加息日及后一周纳指表现 · 2026-12-03</title>
<style>{CSS}
#bar{{width:100%;height:380px}}
.big{{display:flex;gap:14px;flex-wrap:wrap;margin:16px 0}}
.big div{{flex:1;min-width:150px;background:#fafbfc;border:1px solid #e3e5e7;border-radius:8px;padding:14px 16px}}
.big .l{{font-size:12px;color:#6b7280}}
.big .v{{font-size:24px;font-weight:700;margin-top:3px;font-variant-numeric:tabular-nums}}
td.n{{text-align:right;font-variant-numeric:tabular-nums}}
</style></head><body><div class="page">

<header>
<h1>加息日及后一周：纳指100 表现明细</h1>
<div class="meta">
<b>生成日期</b> {datetime.datetime.now():%Y-%m-%d %H:%M}　
<b>样本</b> 2015-12-16 ~ 2026-09-17 全部 <b>21 次加息</b><br>
<b>数据</b> 纳指日线收盘（新浪 .NDX）｜利率 FRED <code>DFEDTARU</code>（目标区间上限，日频）<br>
<b>口径</b> 「当日」= 决议日对齐交易日的涨跌（相对前一交易日）｜「后一周」= 该日起 5 个交易日累计
</div>
</header>

<div class="note">
<b>📌 直接答案</b><br>
21 次加息中：<br>
· <b>加息当日</b>：平均 <b style="color:#15803d">{S0['avg']:+.2f}%</b>，上涨仅 <b>{S0['up']}/{S0['n']}（{S0['up']/S0['n']*100:.0f}%）</b> —— <b>当日偏跌</b><br>
· <b>次日</b>：平均 <b style="color:#15803d">{S1['avg']:+.2f}%</b>，上涨 {S1['up']}/{S1['n']}（{S1['up']/S1['n']*100:.0f}%）<br>
· <b>后一周（5 个交易日）</b>：平均 <b style="color:#dc2626">{S5['avg']:+.2f}%</b>，上涨 <b>{S5['up']}/{S5['n']}（{S5['up']/S5['n']*100:.0f}%）</b> —— <b>一周维度转为偏涨</b>
</div>

<div class="big">
  <div><div class="l">加息当日 平均</div><div class="v" style="color:#15803d">{S0['avg']:+.2f}%</div></div>
  <div><div class="l">当日上涨概率</div><div class="v">{S0['up']/S0['n']*100:.0f}%</div></div>
  <div><div class="l">后一周 平均</div><div class="v" style="color:#dc2626">{S5['avg']:+.2f}%</div></div>
  <div><div class="l">后一周上涨概率</div><div class="v">{S5['up']/S5['n']*100:.0f}%</div></div>
</div>

<h2>一、逐次明细（21 次）</h2>
<div class="card">
<table>
<tr><th>加息日</th><th class="n">利率变化</th><th class="n">当日</th><th class="n">次日</th><th class="n">后一周</th><th class="n">周涨</th></tr>
{rows_html}
</table>
<p style="font-size:12.5px;color:#6b7280;margin-bottom:0">
按时间顺序排列。「当日」相对前一交易日收盘计算。
</p>
</div>

<h2>二、按加息周期分组（关键差异）</h2>
<div class="card">
<table>
<tr><th>周期</th><th class="n">次数</th><th class="n">当日平均</th><th class="n">后一周平均</th><th class="n">周上涨</th></tr>
{g_html}
</table>
<div class="warn">
<b>⚠️ 三个周期的表现完全相反</b><br>
· <b>2015-2018（缓慢）</b>：当日 {statistics.mean([r['d0'] for r in groups['2015-2018 缓慢加息']]):+.2f}%，
一周 {statistics.mean([r['d5'] for r in groups['2015-2018 缓慢加息']]):+.2f}% —— 温和下跌<br>
· <b>2022（激进）</b>：当日 <b>{statistics.mean([r['d0'] for r in groups['2022 激进加息']]):+.2f}%</b>（大跌），
但一周 <b>{statistics.mean([r['d5'] for r in groups['2022 激进加息']]):+.2f}%</b>（反弹）<br>
· <b>2023 尾声 + 2026</b>：当日转为上涨，一周也涨<br>
<br>
<b>机制</b>：激进加息期（2022）单次幅度大（多次 +75bp），当日冲击剧烈，
但市场往往在数日内消化并反弹；缓慢加息期（2015-2018）幅度仅 25bp，冲击小但趋势性压力持续。
</div>
</div>

<h2>三、可视化：每次加息的当日 vs 后一周</h2>
<div class="card"><div id="bar"></div></div>

<h2>四、极端案例</h2>
<div class="card">
<table style="margin-bottom:18px">
<tr><th colspan="4" style="background:#fef2f2">后一周 <b>最差</b> 3 次</th></tr>
<tr><th>加息日</th><th class="n">幅度</th><th class="n">当日</th><th class="n">后一周</th></tr>
{case_html(worst,'w')}
</table>
<table>
<tr><th colspan="4" style="background:#f0fdf4">后一周 <b>最好</b> 3 次</th></tr>
<tr><th>加息日</th><th class="n">幅度</th><th class="n">当日</th><th class="n">后一周</th></tr>
{case_html(best,'b')}
</table>
<div class="note" style="margin-bottom:0">
<b>值得注意</b>：后一周表现最好的两次（2022-06-16 <b>+8.79%</b>、2022-11-03 <b>+8.56%</b>），
当日都是<b>下跌</b>的（−4.02%、−1.98%）。这是典型的「<b>利空落地即反弹</b>」——
市场提前消化了加息预期，决议公布后反而买入。
</div>
</div>

<h2>五、最近一次：2026-09-17</h2>
<div class="card">
<table>
<tr><th>项</th><th class="n">数值</th></tr>
<tr><td>利率变化</td><td class="n">3.75% → 4.00%（+25bp）</td></tr>
<tr><td>当日涨跌</td><td class="n" style="color:#dc2626;font-weight:700">+1.73%</td></tr>
<tr><td>次日</td><td class="n" style="color:#dc2626">+0.67%</td></tr>
<tr><td>后一周</td><td class="n" style="color:#dc2626;font-weight:700">+3.50%</td></tr>
</table>
<p style="margin-bottom:0;font-size:13.5px;color:#4b5563">
这是历史上少见的「当日就涨」的加息（21 次中仅 8 次当日上涨）。
原因是当时纳指已连跌两日（9-14 −0.82%、9-15 −0.65%），<b>加息落地消除了不确定性</b>。
</p>
</div>

<h2>六、对 12-09 的参考（谨慎使用）</h2>
<div class="card">
<p>基于以上 21 次样本，<b>12-09 若加息 25bp 的历史参考</b>：</p>
<table>
<tr><th>维度</th><th class="n">历史平均</th><th>说明</th></tr>
<tr><td>当日</td><td class="n" style="color:#15803d">{S0['avg']:+.2f}%</td><td>偏跌，但仅 38% 概率上涨 → 接近抛硬币偏下</td></tr>
<tr><td>后一周</td><td class="n" style="color:#dc2626">{S5['avg']:+.2f}%</td><td>转正，52% 概率上涨 → 基本是抛硬币</td></tr>
</table>
<div class="warn" style="margin-bottom:0">
<b>三个必须说清的限定</b><br>
① <b>样本量小</b>：21 次不足以支撑强结论。后一周 52% 的上涨概率接近随机。<br>
② <b>周期差异极大</b>：2022 年（激进）与 2015-2018（缓慢）表现相反，直接平均会掩盖矛盾。<br>
③ <b>12-09 已被 95.9% 定价</b>：与历史上多数加息的「意外性」不同，
本次是「已知事件」。历史样本中「已充分定价」的案例很少，<b>参考价值有限</b>。
</div>
</div>

<h2>七、数据来源与复算</h2>
<div class="card">
<table>
<tr><th>数据</th><th>来源</th><th>可复算</th></tr>
<tr><td>加息日期与幅度</td><td>FRED <code>DFEDTARU</code>（目标区间上限日频序列，变化日即加息日）</td><td>✅</td></tr>
<tr><td>纳指日线收盘</td><td>新浪财经 <code>.NDX</code>（经工作台 indicators.json）</td><td>✅</td></tr>
</table>
<p style="font-size:12.5px;color:#6b7280;margin-bottom:0">
原始数据：<code>纳指利率研究/hike_data.json</code>（21 条明细）
</p>
</div>

<p style="margin-top:38px;padding-top:16px;border-top:1px solid #e3e5e7;font-size:12.5px;color:#9ca3af;line-height:1.8">
⚠️ 本报告只列历史统计事实，<b>不预测 12-09 结果，不构成投资建议</b>。
历史统计不代表未来表现。「当日」定义可能有 0-1 日偏差（决议日对齐交易日）。
</p>

</div>
<script src="echarts.min.js"></script>
<script>
const R = {json.dumps(R, ensure_ascii=False)};
const c = echarts.init(document.getElementById('bar'));
c.setOption({{
  animation:false,
  tooltip:{{ trigger:'axis', axisPointer:{{type:'shadow'}},
    formatter:function(ps){{
      const i=ps[0].dataIndex; const r=R[i];
      return '<b>'+r.date+'</b><br/>利率 '+r.frm+'% → '+r.to+'%<br/>'
        + '当日 <b style="color:'+(r.d0>=0?'#dc2626':'#15803d')+'">'+r.d0.toFixed(2)+'%</b><br/>'
        + '后一周 <b style="color:'+(r.d5>=0?'#dc2626':'#15803d')+'">'+r.d5.toFixed(2)+'%</b>';
    }} }},
  legend:{{ data:['当日','后一周'], top:0, textStyle:{{fontSize:12}} }},
  grid:{{ left:62, right:26, top:44, bottom:70 }},
  xAxis:{{ type:'category', data:R.map(r=>r.date.slice(2)),
    axisLabel:{{ fontSize:10, color:'#6b7280', rotate:45 }},
    axisLine:{{lineStyle:{{color:'#e3e5e7'}}}} }},
  yAxis:{{ type:'value', name:'涨跌 %', nameTextStyle:{{fontSize:11,color:'#9ca3af'}},
    axisLabel:{{ fontSize:10, color:'#6b7280', formatter:'{{value}}%' }},
    splitLine:{{ lineStyle:{{color:'#f1f3f4'}} }} }},
  series:[
    {{ name:'当日', type:'bar', data:R.map(r=>r.d0), barGap:'-10%',
       itemStyle:{{ color: p=>p.value>=0?'#fca5a5':'#86efac' }} }},
    {{ name:'后一周', type:'bar', data:R.map(r=>r.d5),
       itemStyle:{{ color: p=>p.value>=0?'#dc2626':'#15803d' }} }}
  ]
}});
window.addEventListener('resize', ()=>c.resize());
</script>
</body></html>'''

open('报告3-加息日纳指表现明细-2026-12-03.html','w',encoding='utf-8').write(HTML)
print(f'  ✅ {os.path.getsize("报告3-加息日纳指表现明细-2026-12-03.html"):,} B')
