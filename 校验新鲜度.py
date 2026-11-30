"""数据新鲜度校验（2026-11-30 新增）

存在理由：
  多次出现「脚本报 9/9 成功，但页面打开还是旧数据」。
  根因：数据源抓到的是旧数据（上游未更新 / 时区差 / 反爬返回缓存），
  但脚本只判断「有没有取到」，不判断「够不够新」。

规则：
  1. 纳指按交易日历算——最近 N 个自然日内应有数据（感恩节/圣诞等假日容忍）
  2. 中国基金净值 T+1，容忍 2 个自然日
  3. 任何源落后超过阈值 → 退出码 1，并在日志中明确告警
"""
import json, os, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '_data')

# 美国市场假日（会休市，不计入滞后）
US_HOLIDAYS = {
    '2026-01-01', '2026-01-19', '2026-02-16', '2026-04-03', '2026-05-25',
    '2026-06-19', '2026-07-03', '2026-09-07', '2026-11-26', '2026-12-25',
}

def trading_days_back(n, today=None):
    """从今天往前数 n 个美股交易日（跳过周末与美国假日）"""
    d = today or datetime.date.today()
    cnt = 0
    while cnt < n:
        d -= datetime.timedelta(days=1)
        if d.weekday() < 5 and d.isoformat() not in US_HOLIDAYS:
            cnt += 1
    return d

def end_of(fn):
    p = os.path.join(DATA, fn + '.json')
    if not os.path.exists(p):
        return None
    d = json.load(open(p, encoding='utf-8'))
    if 'end' in d:
        return d['end']
    if 'dates' in d and d['dates']:
        return d['dates'][-1]
    if 'rows' in d and d['rows']:
        return d['rows'][-1][0]
    if 'items' in d:
        return max((x.get('end', '') for x in d['items']), default=None)
    return None

def cn_trading_days_back(n, today=None):
    """从今天往前数 n 个 A 股交易日（跳过周末；不含中国节假日完整表）"""
    d = today or datetime.date.today()
    cnt = 0
    while cnt < n:
        d -= datetime.timedelta(days=1)
        if d.weekday() < 5:
            cnt += 1
    return d

def main():
    today = datetime.date.today()
    # 允许的最新日期：往前 1 个交易日（当天数据通常还没出）
    allow_us = trading_days_back(1, today).isoformat()
    # 中国基金同样按交易日算（周末不披露净值），T+1 再放宽 1 日
    allow_cn = cn_trading_days_back(2, today).isoformat()

    checks = [
        ('ndx',        allow_us, '美股指数',    '交易日'),
        ('vxn',        allow_us, 'VXN 波动率',  '交易日'),
        ('vix',        allow_us, 'VIX 波动率',  '交易日'),
        ('cnn',        allow_us, 'CNN 恐慌指数','交易日'),
        ('holds',      allow_cn, '红利低波基金','T+1'),
        ('indicators', allow_us, '指标计算',    '交易日'),
    ]

    print(f'=== 数据新鲜度校验（今天 {today}）===')
    print(f'  美股类允许最新 ≥ {allow_us}　中国基金 ≥ {allow_cn}')
    print()

    bad = []
    for fn, allow, label, kind in checks:
        e = end_of(fn)
        if e is None:
            print(f'  ❌ {label:<14} 文件缺失')
            bad.append((label, '缺失', allow))
            continue
        ok = e >= allow
        mark = '✅' if ok else '❌'
        print(f'  {mark} {label:<14} {e}  (需 ≥{allow}, {kind})')
        if not ok:
            bad.append((label, e, allow))

    print()
    if bad:
        print(f'⚠️ {len(bad)} 个数据源未更新到应有日期：')
        for label, got, allow in bad:
            print(f'   · {label}: 实际 {got}，应 ≥{allow}')
        return 1
    print('✅ 全部数据源新鲜度合格')
    return 0

if __name__ == '__main__':
    sys.exit(main())
