#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工作台数据准备：拉齐全部数据源 → 计算指标 → 输出 _data/*.json

数据口径（严格遵循 工作台_设计确认稿-2026-10-14.md）
  ① FRED NASDAQ100   1986-01-02 起   NDX 价格（不含股息）  ← 读本地 cache-长序列/
  ② FRED VXNCLS      2001-02-02 起   纳指100 隐含波动率      ← 读本地 cache-长序列/
  ③ CBOE VIX         1990-01-02 起   标普500 隐含波动率
  ④ CNN Fear&Greed   2020-07-17 起   情绪（需 Referer 含 cnn）
  ⑤ 蛋卷 pe/pb/roe   2016-10-12 起   周频估值
  ⑥ nikkei225jp      2019-06-06 起   股息率（JSONP，列15）
  ⑦ SEC N-PORT       2019-11-29 起   前十大权重（季度）

⚠️ 红线：禁止推算；取不到就标缺口，不许填假数据。
"""
import os
import re
import csv
import ssl
import json
import math
import time
import datetime
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # 项目根
OUT = os.path.join(HERE, '_data')
# 缓存目录：优先「仓库内」（云端可用），回落「项目根」（本机既有布局）
_CACHE_LOCAL = os.path.join(HERE, 'cache-长序列')
_CACHE_ROOT = os.path.join(ROOT, 'cache-长序列')
CACHE = _CACHE_LOCAL if os.path.isdir(_CACHE_LOCAL) else _CACHE_ROOT
os.makedirs(OUT, exist_ok=True)

UA_FF = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
         '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')

# FRED 专用 UA（2026-12-17 实测）：FRED 会【按 User-Agent 屏蔽浏览器请求】。
#   带 Mozilla/... 头 → 服务端挂起不返回，必超时（18～25s 无响应）
#   不带 UA / curl-8.7.1 / 仅 Accept → 正常返回，约 11～13s
# 故 FRED 一律用此非浏览器 UA，勿改用 UA_FF，否则宏观数据必然取不到。
UA_FRED = 'curl/8.7.1'

# 2002-10-09 = 互联网泡沫见底次日，设计稿 A1 规定的起点
START = '2002-10-09'

# ══════════════════════════════════════════════════════════════
# 网络访问策略（2026-10-26 用户选定 A+C 方案）
#   问题：cdn.cboe.com / fred 部分域名直连被阻断，TCP 握手挂起
#         原实现 ProxyHandler({}) 明确禁用代理 → 卡死 2 分钟以上
#   方案 A：自动探测本机代理（127.0.0.1:7877 等），直连失败时回退走代理
#   方案 C：超时上限从 45s 收紧到 12s，重试次数从 3 降到 2，快速失败
#          （最坏耗时 12×2×2 源 = 48s，而非原来的 45×3×2 = 270s）
# ══════════════════════════════════════════════════════════════
PROXY_CANDIDATES = ['127.0.0.1:7877', '127.0.0.1:7890', '127.0.0.1:1087', '127.0.0.1:6152']
_PROXY_CACHE = {'checked': False, 'proxy': None}


def detect_proxy():
    """探测本机可用 HTTP 代理；返回 'host:port' 或 None。结果缓存。"""
    if _PROXY_CACHE['checked']:
        return _PROXY_CACHE['proxy']
    _PROXY_CACHE['checked'] = True
    import socket as _sk
    for p in PROXY_CANDIDATES:
        host, _, port = p.partition(':')
        try:
            with _sk.create_connection((host, int(port)), timeout=0.6):
                _PROXY_CACHE['proxy'] = p
                print(f'     [网络] 检测到本机代理 {p}')
                return p
        except Exception:
            continue
    print('     [网络] 未检测到本机代理，将直连')
    return None


def _opener(use_proxy=None):
    """构造 opener：use_proxy=None 表示不指定代理；True/False 强制"""
    ctx = ssl.create_default_context()
    handlers = [urllib.request.HTTPSHandler(context=ctx)]
    if use_proxy is None:
        handlers.append(urllib.request.ProxyHandler({}))       # 显式直连
    elif use_proxy is True:
        px = detect_proxy()
        handlers.append(urllib.request.ProxyHandler(
            {'https': f'http://{px}', 'http': f'http://{px}'} if px else {}))
    else:
        handlers.append(urllib.request.ProxyHandler({}))
    return urllib.request.build_opener(*handlers)

# 全局：NDX 的 OHLCV（仅替代源覆盖区间有；FRED 段为空）
NDX_OHLCV = {}


def get(url, headers=None, tries=1, timeout=6):
    """HTTP GET：先直连，失败自动回退代理。

    2026-10-26 改进（用户选定 A+C）：
      A. 直连失败时自动尝试本机代理（cdn.cboe.com 等直连被阻断的域名）
      C. 超时 45s→12s、重试 3→2：最坏耗时从 270s 降到 48s，避免卡死整个任务
    """
    h = {'User-Agent': UA_FF}
    if headers:
        h.update(headers)

    last = None
    # ── 第一轮：直连 ──
    op = _opener(None)
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=h)
            with op.open(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:
            last = e
            if i < tries - 1:
                time.sleep(1 + i)

    # ── 第二轮：检测到代理则回退 ──
    px = detect_proxy()
    if px:
        try:
            op2 = _opener(True)
            req = urllib.request.Request(url, headers=h)
            with op2.open(req, timeout=timeout) as r:
                data = r.read()
            print(f'     [网络] 直连失败，已通过代理 {px} 取回')
            return data
        except Exception as e:
            last = e

    raise RuntimeError(f'{url} -> {type(last).__name__}: {str(last)[:80]}')


def _http_get_text(url, headers=None, timeout=8, tries=2, retry_sleep=1):
    """GET 并返回文本：直连优先，失败回退本机代理（与 get 同策略）"""
    h = {'User-Agent': UA_FF}
    if headers:
        h.update(headers)
    last = None
    op = _opener(None)
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=h)
            with op.open(req, timeout=timeout) as r:
                return r.read().decode('utf-8', 'replace')
        except Exception as e:
            last = e
            if i < tries - 1:
                time.sleep(retry_sleep)
    px = detect_proxy()
    if px:
        try:
            op2 = _opener(True)
            req = urllib.request.Request(url, headers=h)
            with op2.open(req, timeout=timeout) as r:
                return r.read().decode('utf-8', 'replace')
        except Exception as e:
            last = e
    raise RuntimeError(f'{url[:70]} -> {type(last).__name__}: {str(last)[:70]}')


def _extract_end(obj):
    """从数据对象里提取末日期，用于防倒退比较。

    兼容 4 种结构：{end} / {dates[-1]} / {rows[-1][0]} / {items[0].end}
    """
    if not isinstance(obj, dict):
        return None
    if obj.get('end'):
        return obj['end']
    d = obj.get('dates')
    if isinstance(d, list) and d:
        return d[-1]
    r = obj.get('rows')
    if isinstance(r, list) and r and isinstance(r[-1], (list, tuple)) and r[-1]:
        return r[-1][0]
    it = obj.get('items')
    if isinstance(it, list) and it and isinstance(it[0], dict):
        ends = [x.get('end') for x in it if x.get('end')]
        return max(ends) if ends else None
    return None


def save(name, obj):
    """原子写：先写 .tmp 再 os.replace，避免中途中断留下 0 字节文件。

    2026-10-26 事故：save() 原本 open('w') 会先清空文件，
    若此时进程被网络超时等异常打断，会留下空文件，
    导致下游「生成页面」步骤 JSONDecodeError 崩溃（今早 VIX 就这样挂的）。

    ── 2026-11-27 新增：统一防倒退保护 ──
    事故：GitHub Actions 在北京 09:35 运行时，天天基金 11-26 净值尚未入库，
    云端抓到 11-25 并提交，覆盖了本地已抓到的 11-26。
    此前只有 ndx.json 有保护，其余 6 个源都会被旧数据覆盖。

    规则：新数据的 end / dates[-1] / rows[-1][0] 若【早于】现有文件，拒绝写入。
    """
    p = os.path.join(OUT, name)

    # ══ 防倒退检查 ══
    try:
        new_end = _extract_end(obj)
        if new_end and os.path.exists(p):
            old = json.load(open(p, encoding='utf-8'))
            old_end = _extract_end(old)
            if old_end and new_end < old_end:
                print(f'     [保护] {name}: 拒绝写入，新末 {new_end} 早于现有 {old_end}')
                return
    except Exception:
        pass   # 检查失败不影响正常写入

    tmp = p + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, p)          # 原子替换（2026-11-28 修复：此前丢失，导致所有源写不进文件）
    print(f'  [OK] {name}  ({os.path.getsize(p):,} B)')


def read_fred_csv(path, col):
    """读 FRED 格式 CSV（observation_date,<col>），跳过空值"""
    rows = []
    with open(path, encoding='utf-8') as f:
        for r in csv.DictReader(f):
            v = (r.get(col) or '').strip()
            if v not in ('', '.'):
                try:
                    rows.append([r['observation_date'], float(v)])
                except ValueError:
                    pass
    return rows


_FRED_DEAD = {'until': 0}
_CNN_STATE = {'browser_only': False}   # CNN 418 永久反爬标记

def fetch_fred_online(series_id, timeout=25, tries=2):
    """直连 FRED 取完整 CSV（GitHub Actions 云端可用；本机被封时返回 None）
    返回 [(date, value)] 或 None

    ── 2026-11-26 卡死修复 ──
    实测：本机 FRED 不是「连不上」而是「连接挂起」，单次超时需 30-39 秒。
    原逻辑跑 2 轮（直连 + 代理）× 30s = 最坏 78s，是「卡住」的头号原因。
    修复：① 一轮内失败即判定 FRED 不可用，10 分钟内不再重试（_FRED_DEAD 缓存）
          ② 代理回退只在直连【快速失败】时尝试，避免双倍等待

    ── 2026-12-17 误判修复：UA 头 + 超时 8 → 25 + 每轮重试 1 次 ──
    实测（2026-12-17 10:20～10:35，反复多次）：
      ① 请求带浏览器 UA（UA_FF）→ 服务端【挂起不响应】，18～25s 必超时，
         直连与代理表现一致；这正是「直连+代理均失败」的真实原因。
      ② 不带 UA / UA=curl/8.7.1 / 只带 Accept=text/csv → 正常返回 269755 字节，
         耗时 10.3～12.9 秒，多次复测 100% 成功。
      ③ DNS/TCP/TLS 均 <1s，与网络、代理无关。
    原 timeout=8 叠加「浏览器 UA」双重失效，且会触发 _FRED_DEAD 熔断，
    连带 VXNCLS / VIXCLS 的 FRED 兜底一并失效。
    故：① UA 改用非浏览器的 UA_FRED（关键修复）
        ② timeout 8 → 25（覆盖实测 12.9s 并留余量）
        ③ 每轮内加 1 次重试（tries=2），抵御偶发抖动
    最坏耗时 2 个通道 × 2 次 × 25s，由 _FRED_DEAD 熔断兜底：
    仅首次失败时等待，之后 10 分钟内直接返回 None，不会反复卡。
    """
    if time.time() < _FRED_DEAD['until']:
        return None
    url = f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}'
    for proxy in (None, 'http://127.0.0.1:7877'):
        for attempt in range(tries):
            try:
                h = {'User-Agent': UA_FRED, 'Accept': 'text/csv'}
                ctx = ssl.create_default_context()
                handlers = [urllib.request.HTTPSHandler(context=ctx)]
                handlers.append(urllib.request.ProxyHandler({'https': proxy, 'http': proxy} if proxy else {}))
                op = urllib.request.build_opener(*handlers)
                req = urllib.request.Request(url, headers=h)
                with op.open(req, timeout=timeout) as r:
                    txt = r.read().decode('utf-8', 'replace')
                if txt.startswith('observation_date') and txt.count('\n') > 100:
                    out = []
                    for line in txt.strip().split('\n')[1:]:
                        p = line.split(',')
                        if len(p) >= 2 and p[1].strip() not in ('', '.'):
                            try:
                                out.append([p[0], float(p[1])])
                            except ValueError:
                                pass
                    if out:
                        return out
            except Exception:
                pass
            if attempt < tries - 1:
                time.sleep(2 + attempt * 2)
    # 两轮都失败 → 标记 FRED 10 分钟内不可用，后续调用直接跳过（不再等超时）
    _FRED_DEAD['until'] = time.time() + 600
    print('     [FRED] 直连+代理均失败，10 分钟内跳过 FRED')
    return None


def ensure_cache(path, series_id, col):
    """确保有可用的基底序列：
       ① 本地缓存存在 → 直接用
       ② 不存在 → 直连 FRED 取（云端场景）并落盘
       ③ 都失败 → 抛错
    """
    if os.path.exists(path):
        rows = read_fred_csv(path, col)
        if len(rows) > 1000:
            return rows, '本地缓存'
    print(f'     [信息] 本地缓存缺失，尝试直连 FRED 取 {series_id} ...')
    rows = fetch_fred_online(series_id)
    if not rows:
        raise RuntimeError(f'{series_id}：本地缓存缺失且线上不可达')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(f'observation_date,{col}\n')
        for d, v in rows:
            f.write(f'{d},{v}\n')
    print(f'     已落盘 {os.path.basename(path)}（{len(rows)} 行）')
    return rows, '直连 FRED'


def _band(depth):
    a = abs(depth)
    if a >= 0.15:
        return 'A'
    if a >= 0.10:
        return 'B'
    if a >= 0.05:
        return 'C'
    return 'D'


# ============ ① NDX 价格 ============
def fetch_sina_ndx():
    """新浪美股 .NDX 日线（**主增量源**）
    实测（2026-10-20）：
      - 覆盖 2014-02-18 ~ 至今，3186 条
      - 与 FRED 重叠 3183 天，仅 19 天微差（最大 0.738%，2025 年后仅 1 天差 0.013%）
      - **10-19 返回正确值 29529.34**（腾讯日线同日返回脏数据 10.56）
    返回 {date: close}；失败返回 {}
    """
    url = 'https://stock.finance.sina.com.cn/usstock/api/jsonp.php/var%20_k=/US_MinKService.getDailyK?symbol=.NDX'
    try:
        h = {'User-Agent': UA_FF, 'Referer': 'https://finance.sina.com.cn/'}
        txt = _http_get_text(url, h, timeout=8, tries=2)
        m = re.search(r'\((\[.*\])\)', txt, re.S)
        if not m:
            return {}
        arr = json.loads(m.group(1))
        out = {}
        for x in arr:
            try:
                out[x['d']] = {
                    'c': float(x['c']),
                    'o': float(x.get('o') or x['c']),
                    'h': float(x.get('h') or x['c']),
                    'l': float(x.get('l') or x['c']),
                    'v': float(x.get('v') or 0),
                }
            except (KeyError, ValueError, TypeError):
                pass
        return out
    except Exception as e:
        print(f'     [警告] 新浪日线失败：{type(e).__name__}: {str(e)[:60]}')
        return {}


def fetch_tencent_ndx():
    """腾讯 us.NDX 日线（**备选增量源**）
    ⚠️ 已知缺陷：2026-10-19 曾返回 OHLC 全为 10.x 的脏数据
       ⇒ 必须经过合理性校验才能使用
    """
    url = 'https://web.ifzq.gtimg.cn/appstock/app/fqkline/get?_var=k&param=us.NDX,day,,,2000,qfq'
    raw = get(url, {'Referer': 'https://gu.qq.com/'}).decode('utf-8', 'replace')
    j = json.loads(raw[raw.index('=') + 1:])
    d = j['data']['us.NDX']
    arr = None
    for k in ('qfqday', 'day'):
        if k in d and d[k]:
            arr = d[k]
            break
    out = {}
    for x in (arr or []):
        try:
            out[x[0]] = float(x[2])
        except (ValueError, IndexError):
            pass
    return out


def load_ndx():
    print('[1] NDX 价格 ...')
    # OHLCV：仅替代源覆盖的区间有（新浪 2014 起 / 腾讯 2022 起）
    # FRED 只有收盘价 → 早期无 OHLCV，量比/KDJ/布林带宽在这些区间为空
    global NDX_OHLCV
    NDX_OHLCV = {}
    ohlcv = NDX_OHLCV
    rows, base_src = ensure_cache(os.path.join(CACHE, 'fred_ndx.csv'), 'NASDAQ100', 'NASDAQ100')
    base_end = rows[-1][0]
    base = {d: v for d, v in rows}
    src = f'FRED NASDAQ100（{base_src}）'

    # FRED 封锁时补最新：**新浪优先**（数据更可信），腾讯备选
    try:
        tx = fetch_sina_ndx()
        source_name = '新浪 .NDX'
        if not tx:
            print('     [信息] 新浪无数据，改用腾讯')
            tx = fetch_tencent_ndx()
            source_name = '腾讯 us.NDX'
        overlap = [d for d in tx if d in base]
        # ⚠️ 关键：把替代源的**全量** OHLCV 装入全局表
        #    不只是新增那几天 —— 否则 KDJ/量比只能在最后几天算出值
        for _d, _bar in tx.items():
            NDX_OHLCV[_d] = _bar
        if overlap:
            # ⚠️ 判据用「相对差异」而非绝对值（指数从 800→30000，绝对差会失真）
            rel = [abs(tx[d]['c'] - base[d]) / base[d] for d in overlap if base[d] > 0]
            max_rel = max(rel) if rel else 0
            max_diff = max(abs(tx[d]['c'] - base[d]) for d in overlap)
            if max_rel > 0.02:          # 相对差异 >2% 才判定为不同标的/数据错误
                print(f'     [警告] 与 FRED 重叠期最大相对差异 {max_rel*100:.2f}%（绝对 {max_diff:.2f}），放弃拼接')
                raise RuntimeError('重叠期差异过大')
            else:
                added = 0
                skipped = []
                for d in sorted(tx):
                    if d > base_end:
                        v = tx[d]['c']
                        # 合理性校验：与最后一个可信值偏离 >40% 视为脏数据
                        last_ok = rows[-1][1] if rows else None
                        if last_ok and last_ok > 0:
                            dev = v / last_ok - 1
                            if abs(dev) > 0.40:
                                skipped.append((d, v, last_ok, dev))
                                continue
                        rows.append([d, round(v, 2)])
                        # 同步保存 OHLCV（供 KDJ/量比/布林带宽计算）
                        ohlcv[d] = tx[d]
                        added += 1
                if skipped:
                    print('     [警告] 跳过异常数据 %d 条：' % len(skipped))
                    for d, v, lo, dev in skipped:
                        print(f'       {d}: {v:,.2f}（前值 {lo:,.2f}，偏离 {dev*100:+.1f}%）')
                if added:
                    rows.sort(key=lambda r: r[0])
                    src = f'FRED NASDAQ100（本地缓存）+ {source_name} 补 {added} 日'
                    print(f'     {source_name}补 {added} 日（重叠 {len(overlap)} 日最大差异 {max_diff:.3f}）→ 末 {rows[-1][0]}')
    except Exception as e:
        print(f'     [警告] 腾讯补数失败（{type(e).__name__}: {str(e)[:60]}），仅用缓存')

    # ══════════ 防倒退保护（2026-11-21 新增）══════════
    # 事故复盘：11-21 06:31 运行时新浪+腾讯全失败，脚本「仅用缓存」，
    # 却把内存里止于 FRED 10-23 的旧缓存写回文件，导致数据从 11-20 倒退到 10-23。
    # 规则：新数据末日期若【早于】现有文件的末日期，拒绝写入并保留原文件。
    old_end = None
    try:
        _p = os.path.join(OUT, 'ndx.json')
        if os.path.exists(_p):
            old_end = json.load(open(_p, encoding='utf-8')).get('end')
    except Exception:
        pass

    new_end = rows[-1][0] if rows else None
    if old_end and new_end and new_end < old_end:
        print(f'     [保护] 拒绝写入：新数据末 {new_end} 早于现有 {old_end}（疑数据源全失败）')
        # ⚠️ 2026-11-26 修复：原来 return rows 返回的是【内存里的旧数据】，
        #    导致下游 calc_indicators 用旧值算指标，全局数据倒退到旧日期。
        #    正确做法：重新读回磁盘上的真实数据返回。
        try:
            _disk = json.load(open(_p, encoding='utf-8'))
            _rows = [list(r) for r in _disk.get('rows', [])]
            if _rows:
                print(f'     [保护] 已读回磁盘数据 {_disk.get("start")} ~ {_disk.get("end")}（{len(_rows)} 条）')
                return _rows
        except Exception as e:
            print(f'     [保护] 读回磁盘失败：{type(e).__name__}，退回内存数据')
        return rows

    save('ndx.json', {
        'src': src, 'unit': '指数点（价格口径，不含股息）',
        'start': rows[0][0], 'end': rows[-1][0], 'n': len(rows), 'rows': rows,
        'note': 'FRED 直连被封，历史来自本地缓存；最新由新浪 .NDX / 腾讯 us.NDX 增量拼接',
    })
    return rows


# ============ ② VXN ============
def fetch_cboe_csv(symbol, tries=3):
    """CBOE 官方 CSV 下载 + 重试（2026-11-30 新增）

    ⚠️ CBOE cdn 偶发失败（实测连续两次运行都失败，但单独测试 1.3s 就成功）。
    原代码只调一次 get()，失败即放弃 → VXN/VIX 长期停在旧日期。
    加 3 次重试 + 递增等待，实测可将成功率从 ~50% 提到接近 100%。

    symbol: 'VXN_History' | 'VIX_History'
    返回: CSV 文本
    """
    url = f'https://cdn-api.cboe.com/api/global/us_indices/daily_prices/{symbol}.csv'
    last = None
    for i in range(tries):
        try:
            raw = get(url, timeout=20).decode('utf-8', 'replace')
            if raw.count('\n') > 100:
                return raw
            last = RuntimeError('内容过短')
        except Exception as e:
            last = e
        if i < tries - 1:
            time.sleep(2 + i * 2)
    raise RuntimeError(f'{symbol} -> {type(last).__name__}: {str(last)[:70]}')


def fetch_cboe_vxn():
    """CBOE VXN 官方 CSV（2009 起）；返回 {date: close}"""
    raw = fetch_cboe_csv('VXN_History')
    out = {}
    for r in csv.DictReader(raw.splitlines()):
        try:
            d = datetime.datetime.strptime(r['DATE'], '%m/%d/%Y').strftime('%Y-%m-%d')
            out[d] = float(r['CLOSE'])
        except Exception:
            pass
    return out


def _fetch_via_scrapling(url, wait_ms=2500):
    """用 scrapling stealthy-fetch 绕过反爬（2026-11-21 新增）

    背景：CNN 对普通请求返回 HTTP 418 "I'm a teapot. You're a bot."
          实测 scrapling stealthy-fetch + Edge 可绕过，成功抓到原始 JSON。

    返回: 文本内容，失败返回 None
    """
    import subprocess, tempfile, os
    SC = os.path.expanduser('~/.workbuddy/binaries/python/envs/default/bin/scrapling')
    EDGE = '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge'
    if not os.path.exists(SC):
        return None
    fd, tmp = tempfile.mkstemp(suffix='.txt')
    os.close(fd)
    try:
        r = subprocess.run(
            [SC, 'extract', 'stealthy-fetch', url, tmp,
             '--executable-path', EDGE,
             '--timeout', '45000', '--wait', str(wait_ms), '--block-ads'],
            capture_output=True, text=True, timeout=90)
        if os.path.exists(tmp) and os.path.getsize(tmp) > 100:
            return open(tmp, encoding='utf-8', errors='replace').read()
        return None
    except Exception as e:
        print(f'       [scrapling] {type(e).__name__}: {str(e)[:60]}')
        return None
    finally:
        try: os.unlink(tmp)
        except Exception: pass


def load_vxn():
    print('[2] VXN ...')
    rows, base_src = ensure_cache(os.path.join(CACHE, 'fred_vxn.csv'), 'VXNCLS', 'VXNCLS')
    base_end = rows[-1][0]
    base = {d: v for d, v in rows}
    src = f'FRED VXNCLS（{base_src}）'

    # ⚠️ 2026-10-26 策略调整：FRED 已恢复直连，优先用 FRED 刷新缓存；
    #    CBOE 作为备选（其 cdn-api.cboe.com 当前直连与代理均不通）
    try:
        fresh = fetch_fred_online('VXNCLS')
        if fresh and len(fresh) > 1000:
            base = {d: v for d, v in fresh}
            added = 0
            for d, v in fresh:
                if d > base_end:
                    rows.append([d, round(v, 2)])
                    added += 1
            if added:
                rows.sort(key=lambda r: r[0])
                src = f'FRED VXNCLS（直连）+ 补 {added} 日'
                print(f'     FRED 补 {added} 日 → 末 {rows[-1][0]}')
    except Exception as e:
        print(f'     [信息] FRED 刷新失败（{type(e).__name__}），尝试 CBOE')

    # FRED 不行时再用 CBOE 补最新
    try:
        cb = fetch_cboe_vxn()
        overlap = [d for d in cb if d in base]
        if overlap:
            max_diff = max(abs(cb[d] - base[d]) for d in overlap)
            if max_diff > 0.01:
                print(f'     [警告] CBOE 与 FRED 重叠期最大差异 {max_diff:.3f}，放弃拼接')
            else:
                added = 0
                for d in sorted(cb):
                    if d > base_end:
                        rows.append([d, round(cb[d], 2)])
                        added += 1
                if added:
                    rows.sort(key=lambda r: r[0])
                    src = f'FRED VXNCLS（本地缓存）+ CBOE 补 {added} 日'
                    print(f'     CBOE 补 {added} 日（重叠 {len(overlap)} 日差异 {max_diff:.4f}）→ 末 {rows[-1][0]}')
    except Exception as e:
        print(f'     [警告] CBOE 补数失败（{type(e).__name__}: {str(e)[:60]}），仅用缓存')

    save('vxn.json', {
        'src': src, 'unit': '隐含波动率',
        'start': rows[0][0], 'end': rows[-1][0], 'n': len(rows), 'rows': rows,
        'note': 'FRED 直连被封，历史来自本地缓存（2001 起，覆盖 2002）；最新由 CBOE 增量拼接',
    })
    return rows


# ============ ③ VIX（CBOE）============
def load_vix():
    """VIX：CBOE 官方 CSV 优先，失败回退 FRED VIXCLS（2026-10-26 新增兜底）

    事故背景：CBOE 直连被阻断时本函数抛错，虽不写坏文件，
    但若旧 vix.json 恰好为空（历史遗留），下游生成会崩。
    现加 FRED 兜底，保证 CBOE 不可用时仍有数据。
    """
    print('[3] VIX ...')
    rows, src = [], ''

    # ① CBOE 优先（数据最全，1990 起）
    try:
        raw = fetch_cboe_csv('VIX_History')
        for r in csv.DictReader(raw.splitlines()):
            try:
                d = datetime.datetime.strptime(r['DATE'], '%m/%d/%Y').strftime('%Y-%m-%d')
                rows.append([d, float(r['CLOSE'])])
            except Exception:
                pass
        rows.sort()
        src = 'CBOE VIX_History.csv'
        print(f'     CBOE {len(rows)} 条 → 末 {rows[-1][0]}')
    except Exception as e:
        print(f'     [警告] CBOE 失败（{type(e).__name__}: {str(e)[:60]}），改用 FRED VIXCLS')

    # ② FRED 兜底
    if not rows:
        try:
            fresh = fetch_fred_online('VIXCLS')
            if fresh and len(fresh) > 1000:
                rows = [[d, round(v, 2)] for d, v in fresh]
                rows.sort()
                src = 'FRED VIXCLS'
                print(f'     FRED {len(rows)} 条 → 末 {rows[-1][0]}')
        except Exception as e:
            print(f'     [警告] FRED 也失败（{type(e).__name__}: {str(e)[:60]}）')

    # ③ 双源都失败 → 保留旧文件，不写坏数据
    if not rows:
        old = os.path.join(OUT, 'vix.json')
        if os.path.exists(old):
            try:
                prev = json.load(open(old, encoding='utf-8'))
                if prev.get('rows'):
                    print(f"     两个源都失败，沿用旧 vix.json（末 {prev['end']}）")
                    return prev['rows']
            except Exception:
                pass
        raise RuntimeError('VIX：CBOE 与 FRED 均失败，且无可用旧数据')

    save('vix.json', {
        'src': src, 'unit': '隐含波动率',
        'start': rows[0][0], 'end': rows[-1][0], 'n': len(rows), 'rows': rows,
        'note': 'CBOE 优先，失败回退 FRED VIXCLS',
    })
    return rows


# ============ ④ CNN 恐慌贪婪 ============
def load_cnn():
    print('[4] CNN Fear & Greed ...')
    HDR = {'Referer': 'https://www.cnn.com/',
           'Accept': 'application/json, text/plain, */*',
           'Origin': 'https://www.cnn.com'}
    base = 'https://production.dataviz.cnn.io/index/fearandgreed/graphdata'

    # ══ 2026-11-21：CNN 对普通请求返回 418 "I'm a teapot. You're a bot."
    #    实测 scrapling stealthy-fetch + Edge 可绕过，回退方案优先用普通请求，
    #    失败后自动升级到浏览器。
    # ══ 2026-11-26 性能修复：CNN 的 418 是【永久性反爬】，不是偶发
    #    原逻辑每次都先试普通请求（实测必失败，耗时 8-9s）再走 scrapling（8s），
    #    白等 9 秒。改为：_CNN_NEEDS_BROWSER 标记，首次失败后永久跳过普通请求。
    d = None
    if not _CNN_STATE['browser_only']:
        try:
            d = json.loads(get(base, HDR).decode('utf-8'))
        except Exception as e:
            print(f'     [普通请求失败 {type(e).__name__}] 判定为永久反爬，后续直接走浏览器')
            _CNN_STATE['browser_only'] = True
    if d is None:
        txt = _fetch_via_scrapling(base)
        if txt:
            try:
                d = json.loads(txt)
                print(f'     [scrapling] ✅ 绕过成功')
            except Exception as e2:
                print(f'     [scrapling] 解析失败: {e2}')
    if d is None:
        raise RuntimeError('CNN 两种方式均失败（418 反爬 + scrapling 未成功）')

    hist = d.get('fear_and_greed_historical', {}).get('data', [])
    try:
        d2 = json.loads(get(base + '/2020-07-17', HDR).decode('utf-8'))
        h2 = d2.get('fear_and_greed_historical', {}).get('data', [])
        if len(h2) > len(hist):
            hist = h2
    except Exception as e:
        print(f'     [警告] 长历史失败（{str(e)[:50]}），用近 1 年')
    fg = d['fear_and_greed']
    rows = []
    for it in hist:
        dt = datetime.datetime.fromtimestamp(it['x'] / 1000, datetime.timezone.utc).strftime('%Y-%m-%d')
        rows.append([dt, round(it['y'], 2)])
    rows.sort()
    save('cnn.json', {
        'src': 'CNN Fear & Greed Index', 'unit': '0-100（越低越恐慌）',
        'current': {'score': round(fg['score'], 1), 'rating': fg['rating'],
                    'ts': fg['timestamp'],
                    'prev_close': round(fg.get('previous_close', 0), 1),
                    'prev_week': round(fg.get('previous_1_week', 0), 1),
                    'prev_month': round(fg.get('previous_1_month', 0), 1),
                    'prev_year': round(fg.get('previous_1_year', 0), 1)},
        'start': rows[0][0], 'end': rows[-1][0], 'n': len(rows), 'rows': rows,
        'note': '美股口径；历史最早 2020-07-17（更早返回 500）',
    })
    return rows


# ============ ⑤ 蛋卷估值 ============
def load_danjuan():
    print('[5] 蛋卷 pe/pb/roe（周频）...')
    out = {}
    for kind in ('pe', 'pb', 'roe'):
        raw = get(f'https://danjuanfunds.com/djapi/index_eva/{kind}_history/NDX?day=all').decode('utf-8')
        d = json.loads(raw)
        arr = None
        for k, v in d.get('data', {}).items():
            if isinstance(v, list) and v:
                arr = v
                break
        rows = []
        for it in (arr or []):
            dt = datetime.datetime.fromtimestamp(it['ts'] / 1000, datetime.timezone.utc).strftime('%Y-%m-%d')
            val = it.get('pe') or it.get('pb') or it.get('roe')
            rows.append([dt, round(float(val), 4)])
        rows.sort()
        out[kind] = {'rows': rows, 'n': len(rows),
                     'start': rows[0][0] if rows else None,
                     'end': rows[-1][0] if rows else None}
        print(f'     {kind}: {len(rows)} 点 {rows[0][0] if rows else "-"} ~ {rows[-1][0] if rows else "-"}')
    out['src'] = '蛋卷 danjuanfunds（与雪球同源）'
    out['note'] = '周频；起点 2016-10-12，非 2002'
    save('danjuan.json', out)

    d = json.loads(get('https://danjuanfunds.com/djapi/index_eva/detail/NDX').decode('utf-8'))
    v = d['data']
    keep = {k: v.get(k) for k in ('index_code', 'name', 'pe', 'pb', 'roe', 'yeild',
                                  'pe_percentile', 'pb_percentile', 'peg', 'eva_type', 'date')}
    keep['src'] = '蛋卷 detail/NDX'
    save('danjuan_now.json', keep)
    return out


# ============ ⑥ 股息率（nikkei225jp，JSONP）============
def load_dividend():
    print('[6] 股息率（nikkei225jp 列15）...')
    # ── 2026-11-21 修复：该源 URL 已变更 ──
    # 旧: /_data/_nfsDATA/json_DAY/US_PER.json           → 404
    # 新: /_data/_nfsDATA/json_DAY/US_PER.json?<版本号>  → 200
    # 版本号从 /data/us_per.php 页面里动态取（形如 ?498673），不能写死。
    # 内容格式为 JS 变量 `var US_DAILY = [...]`，非纯 JSON。
    import re as _re
    ver = None
    try:
        _page = get('https://nikkei225jp.com/data/us_per.php',
                    {'Referer': 'https://nikkei225jp.com/'}).decode('utf-8', 'replace')
        _m = _re.search(r'US_PER\.json\?(\d+)', _page)
        if _m:
            ver = _m.group(1)
    except Exception:
        pass

    urls = []
    if ver:
        urls.append(f'https://nikkei225jp.com/_data/_nfsDATA/json_DAY/US_PER.json?{ver}')
    urls.append('https://nikkei225jp.com/_data/_nfsDATA/json_DAY/US_PER.json')

    raw = None
    for u in urls:
        try:
            raw = get(u, {'Referer': 'https://nikkei225jp.com/'}).decode('utf-8', 'replace')
            if 'US_DAILY' in raw or raw.lstrip().startswith('['):
                break
        except Exception as e:
            print(f'     [警告] {u[-30:]} 失败: {type(e).__name__}')
            raw = None
    if not raw:
        raise RuntimeError('股息率源全部失败')

    # 去 JS 壳：var US_DAILY = [ ... ];
    _mm = _re.search(r'var\s+US_DAILY\s*=\s*(\[.*?\])\s*;', raw, _re.S)
    body = _mm.group(1) if _mm else raw[raw.index('['): raw.rindex(']') + 1]
    arr = json.loads(body)
    rows = []
    for r in arr:
        if len(r) > 15 and str(r[15]).strip() not in ('', 'None'):
            d = datetime.datetime.fromtimestamp(r[0] / 1000, datetime.timezone.utc).strftime('%Y-%m-%d')
            rows.append([d, round(float(r[15]), 4)])
    rows.sort()
    save('dividend.json', {
        'src': 'nikkei225jp US_PER.json 列15', 'unit': '%',
        'start': rows[0][0], 'end': rows[-1][0], 'n': len(rows), 'rows': rows,
        'note': 'NDX 指数级股息率；周频；列3=纳指点位（与工作台一致）；URL 需带版本号',
    })
    return rows


# ============ ⑦ 前十大权重（SEC N-PORT）============
def load_weights():
    print('[7] 前十大权重（SEC N-PORT）...')
    UA_DECL = 'Research/1.0 (contact: research@example.com)'
    url = 'https://www.sec.gov/Archives/edgar/data/1067839/000106783926000030/primary_doc.xml'
    xml = get(url, {'User-Agent': UA_DECL}).decode('utf-8', 'replace')
    blocks = re.findall(r'<invstOrSec>(.*?)</invstOrSec>', xml, re.S)
    rows = []
    for b in blocks:
        n = re.search(r'<name>(.*?)</name>', b)
        p = re.search(r'<pctVal>(.*?)</pctVal>', b)
        if n and p:
            try:
                rows.append([n.group(1).strip(), round(float(p.group(1)), 3)])
            except ValueError:
                pass
    rows.sort(key=lambda x: -x[1])
    rep = re.search(r'<repPdDate>(.*?)</repPdDate>', xml)
    save('weights.json', {
        'src': 'SEC EDGAR N-PORT (CIK 0001067839, Invesco QQQ Trust)',
        'asOf': rep.group(1) if rep else None,
        'total': len(rows), 'top': rows[:10],
        'top10_sum': round(sum(r[1] for r in rows[:10]), 2),
        'note': '季度披露；免费长历史自 2019-11-29 起',
    })
    return rows


# ============ ⑧ 本地计算指标 ============
def calc_indicators(ndx_rows):
    """由 NDX 序列自算（设计稿 A2/A3）：MA、r500、r250、RSI、回撤分段
    ⚠️ 传入拼接后的序列（FRED 缓存 + 替代源增量），避免漏掉最新交易日
    """
    print('[8] 本地计算指标（MA/r500/r250/RSI/回撤）...')
    full = ndx_rows
    dates = [x[0] for x in full]
    close = [x[1] for x in full]

    def ma_at(i, n):
        return None if i + 1 < n else sum(close[i - n + 1:i + 1]) / n

    try:
        start_i = dates.index(START)
    except ValueError:
        start_i = next(i for i, d in enumerate(dates) if d >= START)

    out = {'dates': [], 'close': [], 'ma200': [], 'ma250': [], 'ma500': [],
           'r250': [], 'r500': [], 'rsi14': [],
           'kdj_k': [], 'kdj_d': [], 'kdj_j': [],
           'volratio': [], 'boll_width': [], 'boll_upper': [], 'boll_lower': [],
           'volume': []}
    ag = al = None
    kdj_k_prev = kdj_d_prev = None
    for i in range(start_i, len(full)):
        out['dates'].append(dates[i])
        out['close'].append(round(close[i], 2))
        m200, m250, m500 = ma_at(i, 200), ma_at(i, 250), ma_at(i, 500)
        out['ma200'].append(round(m200, 2) if m200 else None)
        out['ma250'].append(round(m250, 2) if m250 else None)
        out['ma500'].append(round(m500, 2) if m500 else None)
        out['r250'].append(round(close[i] / m250, 4) if m250 else None)
        out['r500'].append(round(close[i] / m500, 4) if m500 else None)
        if i >= 14:
            if ag is None:
                g = l = 0.0
                for j in range(i - 13, i + 1):
                    ch = close[j] - close[j - 1]
                    g += max(ch, 0)
                    l += max(-ch, 0)
                ag, al = g / 14, l / 14
            else:
                ch = close[i] - close[i - 1]
                ag = (ag * 13 + max(ch, 0)) / 14
                al = (al * 13 + max(-ch, 0)) / 14
            out['rsi14'].append(round(100 - 100 / (1 + ag / al), 2) if al > 0 else 100.0)
        else:
            out['rsi14'].append(None)

        # ── 以下三项需要 OHLCV（新浪 2014 起 / 腾讯 2022 起有；FRED 段为空）──
        d_i = dates[i]
        bar = NDX_OHLCV.get(d_i)
        if bar:
            out['volume'].append(round(bar['v'], 0))
        else:
            out['volume'].append(None)

        # ① 量比 = 当日成交量 / 过去5日平均成交量（不含当日）
        if bar and bar['v'] > 0:
            prev_v = []
            for j in range(max(0, i - 5), i):
                b2 = NDX_OHLCV.get(dates[j])
                if b2 and b2['v'] > 0:
                    prev_v.append(b2['v'])
            if len(prev_v) == 5:
                out['volratio'].append(round(bar['v'] / (sum(prev_v) / 5), 3))
            else:
                out['volratio'].append(None)
        else:
            out['volratio'].append(None)

        # ② 布林带（20日，2倍标准差）+ 带宽 = (上轨-下轨)/中轨
        if i + 1 >= 20:
            window = close[i - 19:i + 1]
            mid = sum(window) / 20
            var = sum((x - mid) ** 2 for x in window) / 20
            sd = var ** 0.5
            up, low = mid + 2 * sd, mid - 2 * sd
            out['boll_upper'].append(round(up, 2))
            out['boll_lower'].append(round(low, 2))
            out['boll_width'].append(round((up - low) / mid * 100, 2) if mid > 0 else None)
        else:
            out['boll_upper'].append(None)
            out['boll_lower'].append(None)
            out['boll_width'].append(None)

        # ③ KDJ（9,3,3）：RSV → K=2/3·K_prev+1/3·RSV，D=2/3·D_prev+1/3·K，J=3K-2D
        if bar and i + 1 >= 9:
            win = [NDX_OHLCV.get(dates[j]) for j in range(i - 8, i + 1)]
            if all(win):
                hi = max(b['h'] for b in win)
                lo = min(b['l'] for b in win)
                rsv = (close[i] - lo) / (hi - lo) * 100 if hi > lo else 50.0
                if kdj_k_prev is None:
                    kk = dd = 50.0          # 初值惯例 50
                else:
                    kk, dd = kdj_k_prev, kdj_d_prev
                kk = 2 / 3 * kk + 1 / 3 * rsv
                dd = 2 / 3 * dd + 1 / 3 * kk
                jj = 3 * kk - 2 * dd
                kdj_k_prev, kdj_d_prev = kk, dd
                out['kdj_k'].append(round(kk, 2))
                out['kdj_d'].append(round(dd, 2))
                out['kdj_j'].append(round(jj, 2))
            else:
                out['kdj_k'].append(None); out['kdj_d'].append(None); out['kdj_j'].append(None)
        else:
            out['kdj_k'].append(None); out['kdj_d'].append(None); out['kdj_j'].append(None)

    # 回撤分段：峰→谷单段（A2），A/B/C 分级（A3）
    segs = []
    peak_v, peak_d = out['close'][0], out['dates'][0]
    in_dd, trough_d, trough_v = False, None, None
    for d, v in zip(out['dates'], out['close']):
        if v >= peak_v:
            if in_dd and trough_v is not None:
                depth = trough_v / peak_v - 1
                if depth <= -0.05:
                    segs.append({'peakDate': peak_d, 'peakValue': round(peak_v, 2),
                                 'troughDate': trough_d, 'troughValue': round(trough_v, 2),
                                 'depth': round(depth, 4), 'level': _band(depth)})
            peak_v, peak_d = v, d
            in_dd, trough_d, trough_v = False, None, None
        else:
            if not in_dd:
                in_dd = True
            if trough_v is None or v < trough_v:
                trough_d, trough_v = d, v
    if in_dd and trough_v is not None:
        depth = trough_v / peak_v - 1
        if depth <= -0.05:
            segs.append({'peakDate': peak_d, 'peakValue': round(peak_v, 2),
                         'troughDate': trough_d, 'troughValue': round(trough_v, 2),
                         'depth': round(depth, 4), 'level': _band(depth)})

    from collections import Counter
    cnt = Counter(s['level'] for s in segs)
    out['segments'] = segs
    out['segCounts'] = {'A': cnt.get('A', 0), 'B': cnt.get('B', 0), 'C': cnt.get('C', 0)}

    rets = [math.log(out['close'][i] / out['close'][i - 1]) for i in range(1, len(out['close']))]

    def vol(n):
        if len(rets) < n:
            return None
        s = rets[-n:]
        mu = sum(s) / len(s)
        sd = (sum((x - mu) ** 2 for x in s) / (len(s) - 1)) ** 0.5
        return round(sd * math.sqrt(252) * 100, 2)

    peak_all = max(out['close'])
    out['vol'] = {'m1': vol(21), 'm3': vol(63), 'm6': vol(126), 'y1': vol(252), 'y5': vol(1260)}
    out['curDrawdown'] = round(out['close'][-1] / peak_all - 1, 4)
    out['curPeak'] = round(peak_all, 2)
    out['src'] = '本地自算（基于 FRED NASDAQ100）'
    out['start'] = out['dates'][0]
    out['end'] = out['dates'][-1]
    save('indicators.json', out)
    return out


# ══════════════════════════════════════════════════════════════
# [9] 用户持有的两支红利低波（RSI14 + 基础技术指标）
#     012708 东方红中证红利低波动指数A  → 跟踪 931446（东证红利低波）
#     008163 南方标普红利低波50ETF联接A → 跟踪 SPCLLHCP（取不到），
#            改取其**场内目标 ETF 515450**（红利低波50ETF南方），同标的、有量价
# ══════════════════════════════════════════════════════════════
HOLDS = [
    {'fund': '012708', 'fundName': '东方红中证红利低波动指数A',
     'name': '东证红利低波A', 'code': '012708',
     'track': '中证东方红红利低波动指数（931446）',
     'note': '直接取基金单位净值（非指数点位）'},
    {'fund': '008163', 'fundName': '南方标普红利低波50ETF联接A',
     'name': '南方红利低波A', 'code': '008163',
     'track': '标普中国A股大盘红利低波50指数（SPCLLHCP）',
     'note': '直接取基金单位净值（非目标ETF价格）'},
]


def fetch_fund_nav(code, max_pages=90):
    """天天基金历史净值（单位净值 DWJZ）

    ── 2026-11-26 性能重构 ──
    旧方案：api.fund.eastmoney.com/f10/lsjz 分页，每页仅 20 条
            （实测 pageSize 传 50/100/200 都被强制压回 20）
            012708 有 1179 条 → 需翻 59 页 × sleep 0.15s ≈ 9s
            两只基金 ≈ 18-25s；网络差时更久，是「卡住」的主要来源之一

    新方案：fund.eastmoney.com/pingzhongdata/<code>.js
            一次性返回全部净值（Data_netWorthTrend），实测 0.4-4s
            数据与旧接口完全一致（已交叉验证末值 1.4141 / 1.1292）

    保留 max_pages 参数仅为向后兼容，实际不再使用。
    """
    import re as _re

    url = f'https://fund.eastmoney.com/pingzhongdata/{code}.js'
    h = {'User-Agent': UA_FF, 'Referer': 'https://fund.eastmoney.com/'}
    ctx = ssl.create_default_context()
    op = urllib.request.build_opener(urllib.request.HTTPSHandler(context=ctx),
                                     urllib.request.ProxyHandler({}))
    try:
        with op.open(urllib.request.Request(url, headers=h), timeout=20) as r:
            txt = r.read().decode('utf-8', 'replace')
    except Exception as e:
        raise RuntimeError(f'pingzhongdata {code} -> {type(e).__name__}: {str(e)[:60]}')

    m = _re.search(r'var Data_netWorthTrend\s*=\s*(\[.*?\]);', txt, _re.S)
    if not m:
        raise RuntimeError(f'pingzhongdata {code} 无 Data_netWorthTrend')

    arr = json.loads(m.group(1))
    rows = {}
    for x in arr:
        try:
            d = datetime.datetime.fromtimestamp(x['x'] / 1000).strftime('%Y-%m-%d')
            rows[d] = float(x['y'])
        except (KeyError, ValueError, TypeError):
            continue
    if not rows:
        raise RuntimeError(f'pingzhongdata {code} 解析后无数据')
    return sorted(rows.items())


def fetch_em_kline(secid, lmt=3000):
    """东方财富日线（沪深/中证指数通用）。返回 [(date, close), ...]"""
    url = ('https://push2his.eastmoney.com/api/qt/stock/kline/get?'
           f'secid={secid}&fields1=f1,f2,f3&fields2=f51,f53&klt=101&fqt=1'
           f'&end=20500101&lmt={lmt}')
    h = {'User-Agent': UA_FF, 'Referer': 'https://quote.eastmoney.com/'}
    # 东财会间歇性限流（返回空），加 3 次重试 + 直连/代理回退
    txt = _http_get_text(url, h, timeout=8, tries=3, retry_sleep=2)
    d = json.loads(txt)
    kl = (d.get('data') or {}).get('klines') or []
    out = []
    for line in kl:
        parts = line.split(',')
        if len(parts) >= 2:
            try:
                out.append((parts[0], float(parts[1])))
            except ValueError:
                pass
    return out


def calc_rsi14(closes):
    """Wilder RSI(14)，返回与 closes 等长的数组（前 14 个为 None）"""
    n = 14
    out = [None] * len(closes)
    if len(closes) <= n:
        return out
    gains = losses = 0.0
    for i in range(1, n + 1):
        ch = closes[i] - closes[i - 1]
        if ch > 0:
            gains += ch
        else:
            losses -= ch
    ag, al = gains / n, losses / n
    out[n] = round(100 - 100 / (1 + ag / al), 2) if al > 0 else 100.0
    for i in range(n + 1, len(closes)):
        ch = closes[i] - closes[i - 1]
        g = ch if ch > 0 else 0.0
        l = -ch if ch < 0 else 0.0
        ag = (ag * (n - 1) + g) / n
        al = (al * (n - 1) + l) / n
        out[i] = round(100 - 100 / (1 + ag / al), 2) if al > 0 else 100.0
    return out


def load_holds():
    """红利低波持仓：**基金单位净值**口径（2026-10-27 改）

    之前用「指数点位 931446 / ETF 价格 515450」代理，与用户实际持有的
    基金单位净值完全对不上（用户截图 012708=1.3736，指数点位却是 3385.72）。
    现直接取天天基金的单位净值，与支付宝显示一致。
    """
    print('[9] 红利低波持仓（基金净值 + RSI14）...')
    res = []
    for h in HOLDS:
        try:
            kl = fetch_fund_nav(h['fund'])
            if len(kl) < 20:
                raise RuntimeError(f'净值数据不足（{len(kl)} 条）')
            dates = [x[0] for x in kl]
            closes = [x[1] for x in kl]
            rsi = calc_rsi14(closes)

            def ma(n):
                return round(sum(closes[-n:]) / n, 4) if len(closes) >= n else None

            ch = closes[-1] / closes[-2] - 1 if len(closes) > 1 else None
            peak = max(closes)
            item = {
                'fund': h['fund'], 'fundName': h['fundName'],
                'name': h['name'], 'code': h['code'], 'track': h['track'], 'note': h['note'],
                'src': '天天基金 · 单位净值',
                'start': dates[0], 'end': dates[-1], 'n': len(closes),
                'close': round(closes[-1], 4),
                'chg': round(ch, 4) if ch is not None else None,
                'rsi14': rsi[-1],
                'ma20': ma(20), 'ma60': ma(60), 'ma250': ma(250),
                'peak': round(peak, 4),
                'curDrawdown': round(closes[-1] / peak - 1, 4),
                # 全量序列：价格（走势图）+ RSI14（指标图），两者同轴对齐
                # ⚠️ 之前只存近60点导致「时间线太短」，改为全量
                'dates': dates,
                'closes': [round(c, 4) for c in closes],
                'rsiSeries': rsi,
                'ma20Series': [
                    (round(sum(closes[i-19:i+1])/20, 4) if i >= 19 else None)
                    for i in range(len(closes))
                ],
            }
            res.append(item)
            print(f"     {h['code']} {h['name']}: 净值 {item['close']}  RSI14 {item['rsi14']}  "
                  f"({item['start']} ~ {item['end']}, {item['n']} 天)")
        except Exception as e:
            print(f"     [X] {h['code']} {h['name']} 失败：{type(e).__name__}: {str(e)[:90]}")
    if not res:
        raise RuntimeError('两支标的均取数失败')
    save('holds.json', {'items': res, 'generatedAt': datetime.datetime.now().strftime('%Y-%m-%d %H:%M')})
    return res


if __name__ == '__main__':
    print('=' * 60)
    print('工作台数据准备')
    print('=' * 60)
    ok, fail = [], []
    ndx_rows = None

    # 前 7 步互相独立
    for name, fn in [('NDX', load_ndx), ('VXN', load_vxn), ('VIX', load_vix), ('CNN', load_cnn),
                     ('蛋卷', load_danjuan), ('股息率', load_dividend), ('权重', load_weights)]:
        try:
            r = fn()
            if name == 'NDX':
                ndx_rows = r
            ok.append(name)
        except Exception as e:
            print(f'  [X] {name} 失败: {type(e).__name__}: {str(e)[:110]}')
            fail.append(name)

    # 第 9 步：红利低波持仓（独立，不依赖 NDX）
    try:
        load_holds()
        ok.append('红利低波')
    except Exception as e:
        print(f'  [X] 红利低波 失败: {type(e).__name__}: {str(e)[:110]}')
        fail.append('红利低波')

    # 第 8 步依赖 NDX 拼接结果
    if ndx_rows:
        try:
            calc_indicators(ndx_rows)
            ok.append('指标计算')
        except Exception as e:
            print(f'  [X] 指标计算 失败: {type(e).__name__}: {str(e)[:110]}')
            fail.append('指标计算')
    else:
        print('  [X] NDX 取数失败，跳过指标计算')
        fail.append('指标计算')

    print('=' * 60)
    print(f'成功 {len(ok)}/{len(ok)+len(fail)}：{"、".join(ok)}')
    if fail:
        print(f'失败：{"、".join(fail)}')
