"""3158 Bus Companies：每家公司加上一個虛擬點，票價只放在上車的邊，再做一次 Dijkstra。"""
import heapq
import math
import random
from itertools import combinations

from viz import C, Scene

N, COST, STOPS = 5, [4, 3, 2], [[1, 4, 3], [5, 1], [2, 3, 4, 5]]
OUT = [0, 5, 4, 4, 3]
INF = float('inf')


def _solve(n, cost, stops):
    """與 AC 程式相同：點 n + i 是公司 i 的虛擬點。log 是 (d, u, [(v, w, 舊的 dist, 是否更新), …])，過期的資料第三項是 None。"""
    adj = {v: [] for v in range(1, n + len(cost) + 1)}
    for i, (c, cities) in enumerate(zip(cost, stops), 1):
        for a in cities:
            adj[a].append((n + i, c))
            adj[n + i].append((a, 0))
    dist = dict.fromkeys(adj, INF)
    dist[1] = 0
    pq, log = [(0, 1)], []
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            log.append((d, u, None))
            continue
        acts = []
        for v, w in adj[u]:
            acts.append((v, w, dist[v], d + w < dist[v]))
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(pq, (dist[v], v))
        log.append((d, u, acts))
    return dist, log


def _brute(n, cost, stops):
    """暴力：同一家公司的城市兩兩建邊，再用 Floyd-Warshall。"""
    d = {(a, b): 0 if a == b else INF for a in range(1, n + 1) for b in range(1, n + 1)}
    for c, cities in zip(cost, stops):
        for a in cities:
            for b in cities:
                if a != b:
                    d[a, b] = min(d[a, b], c)
    for k in range(1, n + 1):
        for a in range(1, n + 1):
            for b in range(1, n + 1):
                d[a, b] = min(d[a, b], d[a, k] + d[k, b])
    return [d[1, v] for v in range(1, n + 1)]


DIST, LOG = _solve(N, COST, STOPS)
assert [DIST[v] for v in range(1, N + 1)] == OUT == _brute(N, COST, STOPS)
_rng = random.Random(3158)
for _ in range(300):
    _n, _m = _rng.randint(2, 7), _rng.randint(1, 5)
    _case = _n, [_rng.randint(1, 9) for _ in range(_m)], [_rng.sample(range(1, _n + 1), _rng.randint(2, _n)) for _ in range(_m)]
    _d, _log = _solve(*_case)
    # 虛擬點建圖與兩兩建邊的結果相同，而且每個點只會更新一次，不會出現過期的資料
    assert [_d[v] for v in range(1, _n + 1)] == _brute(*_case) and all(acts is not None for *_, acts in _log)


def _lane(s, p, q, off, color, r1, r2, dash=None):
    """由 p 走到 q 的箭頭，往行進方向的右側偏移 off，上車與下車的箭頭才不會疊在一起。"""
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    dx, dy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    f = lambda t: (p[0] + dx * t - dy * off, p[1] + dy * t + dx * off)
    s.path('M{:.1f} {:.1f} L{:.1f} {:.1f}'.format(*f(r1), *f(L - r2)), stroke=color, sw=2.2, dash=dash)
    s.arrow(*f(L - r2 - 1), *f(L - r2), stroke=color, sw=2.2, head=7)


def node():
    """兩兩建邊與虛擬點的邊數。"""
    k, R, cy = 8, 86, 146
    pairs = list(combinations(range(1, k + 1), 2))
    assert len(pairs) == k * (k - 1) // 2 == 28
    s = Scene('一家公司營運 8 座城市。左圖兩兩建邊需要 28 條；右圖在中間加上虛擬點 P，8 條實線箭頭從城市通往 P，8 條虛線箭頭從 P 通往城市，共 16 條')
    ring = lambda cx: {v: (cx + R * math.sin(math.tau * (v - 0.5) / k), cy - R * math.cos(math.tau * (v - 0.5) / k)) for v in range(1, k + 1)}
    left, right = ring(112), ring(372)
    s.label(112, 16, '兩兩建邊', fs=17, fw=700, fill=C.R)
    s.graph(left, pairs, r=15, fs=14, names=dict.fromkeys(left, ''))
    s.label(112, 278, '8 × 7 ÷ 2 = 28 條', fs=16, fw=600, fill=C.R)
    s.label(372, 16, '加上虛擬點 P', fs=17, fw=700, fill=C.G)
    for v, p in right.items():
        _lane(s, p, (372, cy), 5, C.V, 18, 26)
        _lane(s, (372, cy), p, 5, C.T, 24, 20, '5 4')
    h = s.graph({**right, 'P': (372, cy)}, [], r=15, fs=14, names={**dict.fromkeys(right, ''), 'P': ''})
    h['P'].hide()
    s.circle(372, cy, 22, fill=C.T, stroke=C.T, sw=1.6)
    s.mono(372, cy, 'P', fs=19, fw=700, fill=C.WHITE)
    s.label(372, 278, '8 + 8 = 16 條', fs=16, fw=600, fill=C.G)
    x = 506
    for y, color, dash, a, b in ((112, C.V, None, '上車', '邊權是票價'), (180, C.T, '5 4', '下車', '邊權是 0')):
        s.line(x, y, x + 40, y, stroke=color, sw=2.2, dash=dash)
        s.arrow(x + 39, y, x + 42, y, stroke=color, sw=2.2, head=8)
        s.label(x + 56, y - 11, a, fs=16, fw=700, fill=color, anchor='start')
        s.label(x + 56, y + 12, b, fs=15, fill=C.INK3, anchor='start')
    return s


def fare():
    """票價只放在上車的邊，每次搭乘才會恰好付一次。"""
    s = Scene('從城市 1 搭公司 2 到城市 5，再搭公司 3 到城市 2。原題花費 3 + 2 = 5；票價只放在上車的邊時是 3 + 0 + 2 + 0 = 5；下車也放票價時是 3 + 3 + 2 + 2 = 10，每次搭乘都多付一次')
    xs, r = (36, 156, 276, 396, 516), 20
    names = ('1', 'P2', '5', 'P3', '2')
    c2, c3 = COST[1], COST[2]
    rows = [('原題的搭乘方式', None, f'{c2} + {c3} = {c2 + c3}', C.INK),
            ('票價只放在上車的邊', (c2, 0, c3, 0), f'{c2} + 0 + {c3} + 0 = {c2 + c3}', C.G),
            ('下車的邊也放票價', (c2, c2, c3, c3), f'{c2} + {c2} + {c3} + {c3} = {2 * (c2 + c3)}', C.R)]
    assert c2 + c3 == OUT[1] == 5
    for k, (title, ws, total, color) in enumerate(rows):
        y = 58 + k * 104
        s.label(16, y - 40, title, fs=16, fw=700, fill=color, anchor='start')
        if ws is None:
            pos = {0: (xs[0], y), 2: (xs[2], y), 4: (xs[4], y)}
            g = s.graph(pos, [(0, 2, f'公司 2，票價 {c2}'), (2, 4, f'公司 3，票價 {c3}')], directed=True, r=r, fs=18, names=dict(enumerate(names)), edge='ink', wfs=15)
            for e in ((0, 2), (2, 4)):
                g.edge(*e).t.set(fill=C.INK3)
        else:
            pos = {i: (x, y) for i, x in enumerate(xs)}
            g = s.graph(pos, [(i, i + 1, w) for i, w in enumerate(ws)], directed=True, r=r, fs=17, names=dict(enumerate(names)), wfs=18)
            for i, w in enumerate(ws):
                g.edge(i, i + 1).style('on' if i % 2 == 0 else 'bad' if w else 'teal')
            for i in (1, 3):
                g[i].style('tealfill')
        s.mono(556, y - (10 if ws and ws[1] else 0), total, fs=16, fw=700, fill=color, anchor='start')
        if ws and ws[1]:
            s.label(556, y + 14, '每次搭乘多付一次', fs=15, fill=C.R, anchor='start')
    return s


POS = {1: (34, 138), 6: (140, 62), 7: (140, 214), 4: (258, 34), 3: (258, 126), 5: (258, 214), 8: (376, 138), 2: (478, 138)}
SIDE = {1: 'up', 6: 'up', 7: 'down', 4: 'up', 3: 'up', 5: 'down', 8: 'up', 2: 'up'}


def run():
    """範例的 Dijkstra。"""
    s = Scene('在五座城市與三個虛擬點的圖上執行 Dijkstra，依序取出城市 1、P2、城市 5、P1、城市 3、城市 4、P3、城市 2，城市 1 到 5 的距離是 0、5、4、4、3')
    name = lambda v: v if v <= N else f'P{v - N}'
    g = s.graph(POS, [(a, N + i) for i, cities in enumerate(STOPS, 1) for a in cities], r=21, fs=18, names={v: name(v) for v in POS})
    for i, c in enumerate(COST, 1):
        x, y = POS[N + i]
        g[N + i].style('teal')
        s.label(x, y + (-36 if i == 2 else 36), f'票價 {c}', fs=15, fill=C.T, fw=600)
    tag = {v: g.tag(v, '∞', SIDE[v], fs=18, color=C.MUTED, d=15) for v in POS}
    link = {}
    for i, c in enumerate(COST, 1):
        for a in STOPS[i - 1]:
            link[a, N + i] = g.link(a, N + i, 0, 'warm', dash=None, text=c).hide()
            link[N + i, a] = g.link(N + i, a, 0, 'warm', dash=None, text=0).hide()
    s.label(130, 288, 'priority_queue', fs=15, anchor='end', fw=600)
    s.label(130, 309, '距離, 點', fs=14, anchor='end', fill=C.MUTED)
    pq = s.queue(142, 276, 3, w=72, h=34, fs=17, key=lambda v: v)
    s.label(466, 300, '輸出', fs=15, fill=C.MUTED, anchor='end')
    out = s.arr(478, 281, [''] * N, size=38, gap=5, h=36, style='plain', fs=18)
    xr = 536
    head = s.label(xr, 40, '', fs=16, fw=700, fill=C.V, anchor='start')
    who = [s.mono(xr, 72 + k * 30, '', fs=16, fw=700, fill=C.INK3, anchor='start') for k in range(4)]
    calc = [s.mono(xr + 34, 72 + k * 30, '', fs=16, fw=600, fill=C.INK3, anchor='start') for k in range(4)]
    dist, done = {v: INF for v in POS}, set()

    def push(d, v):
        pq.push((d, v), f'{d}, {name(v)}')

    def rest():
        """還原成沒有正在處理的點。"""
        for v in POS:
            g[v].style('ok' if v in done else 'pale' if dist[v] < INF else 'teal' if v > N else 'plain')
            tag[v].set(fill=C.G if v in done else C.V if dist[v] < INF else C.MUTED)
        for e in link.values():
            e.hide()
        for a, p in list(link):
            if a <= N:
                g.edge(a, p).style('idle')
        for v in done:
            if v <= N:
                out[v].style('ok')
        head.set(text='')
        for t in who + calc:
            t.set(text='')

    def take(k):
        """取出第 k 筆，並更新相鄰的點。"""
        d, u, acts = LOG[k]
        assert pq.values()[0] == (d, u) and dist[u] == d
        pq[0].style('on')
        s.phase(500)
        pq.pop()
        rest()
        done.add(u)
        g[u].style('on')
        tag[u].set(fill=C.V)
        if u <= N:
            out[u].text(d).style('okfill')
        head.set(text=f'從 {name(u)} 出發，距離 {d}')
        s.phase(500)
        for i, (v, w, old, better) in enumerate(acts):
            e = (u, v) if u <= N else (v, u)
            g.edge(*e).style('dim')
            link[u, v].style('warm' if better else 'idle').show()
            who[i].set(text=name(v), fill=C.O if better else C.MUTED)
            calc[i].set(text=f'{d} + {w} = {d + w}' + ('' if better else f' ≥ {old}'), fill=C.O if better else C.MUTED)
            if better:
                assert old == INF
                dist[v] = d + w
                g[v].style('warm')
                tag[v].set(text=d + w, fill=C.O)
                push(d + w, v)
        return u

    dist[1] = 0
    tag[1].set(text=0, fill=C.V)
    g[1].style('pale')
    push(0, 1)
    s.step('圓圈是城市，青色的 P1、P2、P3 是三家公司的虛擬點。點旁的數字是 `dist`，城市 1 是 0，其他點還沒有路線。目標是求出每座城市的 `dist`。')
    say = {
        0: '取出城市 1，距離 0。上車的邊權是票價：P1 得到 0 + 4 = 4，P2 得到 0 + 3 = 3，兩個虛擬點放入 `priority_queue`。',
        1: '取出 P2，距離 3。下車的邊權是 0：城市 5 得到 3 + 0 = 3；城市 1 已經是 0，不更新。',
        2: '取出城市 5，距離 3。改搭公司 3，P3 得到 3 + 2 = 5；P2 已經是 3，再付一次票價變成 6，不更新。',
        3: '取出 P1，距離 4。下車後，城市 3 與 4 都得到 4 + 0 = 4；城市 1 已經是 0，不更新。',
        5: '依序取出城市 3 與 4，距離都是 4。改搭公司 3 到 P3 要 4 + 2 = 6，沒有比目前的 5 小，不更新。',
        6: '取出 P3，距離 5。下車後，城市 2 得到 5 + 0 = 5；城市 3、4、5 的距離都更小，不更新。',
        7: '取出城市 2，距離 5。P3 已經是 5，不更新。`priority_queue` 空了，每個點的距離都已經確定。',
    }
    order = []
    for k in range(len(LOG)):
        order.append(take(k))
        if k in say:
            s.step(say[k])
        else:
            s.phase(1100)
    assert order == [1, 7, 5, 6, 3, 4, 8, 2] and dist == DIST and not len(pq)
    rest()
    path, v = [2], 2
    while v != 1:
        v = next(u for d, u, acts in LOG for x, _, _, better in acts if x == v and better)
        path.append(v)
    path.reverse()
    assert path == [1, 7, 5, 8, 2]
    for a, b in zip(path, path[1:]):
        g.edge(a, b).style('dim')
        link[a, b].style('ok').show()
    for v in POS:
        g[v].style('okfill' if v in path else 'pale')
        tag[v].set(fill=C.G if v in path else C.V)
    for i, v in enumerate(range(1, N + 1)):
        assert out[v].t.text == str(OUT[i]) or out[v].t.text == OUT[i]
        out[v].style('okfill')
    head.set(text='城市 2 的路線', fill=C.G)
    who[0].set(text='1→P2→5→P3→2', fill=C.G)
    who[1].set(text='3 + 0 + 2 + 0 = 5', fill=C.G)
    s.step('輸出城市 1 到 5 的距離 0 5 4 4 3，虛擬點不輸出。例如城市 2 的路線是搭公司 2 到城市 5，再搭公司 3 到城市 2，花費 5。')
    return s
