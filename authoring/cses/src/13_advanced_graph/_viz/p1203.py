"""1203 Visiting Cities：把最短路線上的城市放到以 d1 為座標的數線上，找出不會被跨過、座標也不重複的城市。"""
import heapq

from viz import C, Scene

N = 5
FLIGHTS = [(1, 2, 3), (1, 3, 4), (2, 3, 1), (2, 4, 5), (3, 4, 1), (4, 5, 8)]
OUT = [1, 3, 4, 5]


def _dijkstra(n, edges, s):
    dist, pq = {v: 10 ** 18 for v in range(1, n + 1)}, [(0, s)]
    dist[s] = 0
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for a, b, c in edges:
            if a == u and d + c < dist[b]:
                dist[b] = d + c
                heapq.heappush(pq, (dist[b], b))
    return dist


def _solve(n, edges):
    """與 AC 程式相同，回傳 (d1, d2, 最短路徑邊, 每一步的 (城市, 處理前的 reach, 座標是否唯一, 處理後的 reach), 答案)。"""
    d1, d2 = _dijkstra(n, edges, 1), _dijkstra(n, [(b, a, c) for a, b, c in edges], n)
    D = d1[n]
    on = sorted([v for v in d1 if d1[v] + d2[v] == D], key=lambda v: d1[v])
    good = [(a, b, c) for a, b, c in edges if d1[a] + c + d2[b] == D]
    reach, log, ans = 0, [], []
    for v in on:
        alone, before = sum(d1[u] == d1[v] for u in on) == 1, reach
        if alone and reach <= d1[v]:
            ans.append(v)
        for a, b, _ in good:
            if a == v:
                reach = max(reach, d1[b])
        log.append((v, before, alone, reach))
    return d1, d2, good, log, sorted(ans)


def _brute(n, edges):
    """枚舉所有路線，取總價格最低的那些，再求交集。"""
    best, sets = None, []

    def go(u, cost, path):
        nonlocal best, sets
        if u == n:
            if best is None or cost < best:
                best, sets = cost, []
            if cost == best:
                sets.append(set(path))
            return
        for a, b, c in edges:
            if a == u and b not in path:
                go(b, cost + c, path + [b])
    go(1, 0, [1])
    return sorted(set.intersection(*sets)), len(sets)


D1, D2, GOOD, LOG, ANS = _solve(N, FLIGHTS)
assert ANS == OUT == _brute(N, FLIGHTS)[0] and D1[N] == 13 and _brute(N, FLIGHTS)[1] == 2


def dist():
    """範例的 d1、d2，以及每條航班能不能出現在最短路線上。"""
    s = Scene('範例的城市旁標出 d1 與 d2，兩者相加都是 13。六條航班中只有 2 到 4 的 d1 加價格加 d2 是 16，不在任何最短路線上，其餘都是 13')
    pos = {1: (40, 108), 2: (176, 46), 3: (176, 170), 4: (312, 108), 5: (424, 108)}
    g = s.graph(pos, FLIGHTS, directed=True, r=21, fs=18, wfs=16, edge='ink')
    g.edge(2, 4).style('bad')
    for v, (x, y) in pos.items():
        k = 1 if v == 3 else -1
        s.mono(x - 5, y + k * 36, D1[v], fs=17, fw=700, fill=C.V, anchor='end')
        s.mono(x + 5, y + k * 36, D2[v], fs=17, fw=700, fill=C.T, anchor='start')
    x = 488
    s.label(x, 8, '航班', fs=15, fill=C.MUTED, anchor='start')
    for t, dx, c in (('d1', 66, C.V), ('價格', 104, C.INK3), ('d2', 146, C.T)):
        s.label(x + dx, 8, t, fs=15, fill=c, mono=t.isascii(), fw=600)
    for k, (a, b, c) in enumerate(FLIGHTS):
        y, tot = 38 + k * 29, D1[a] + c + D2[b]
        ok = tot == D1[N]
        assert ok == ((a, b, c) in GOOD)
        s.mono(x, y, f'{a}→{b}', fs=16, anchor='start')
        for t, dx, col in ((D1[a], 66, C.V), ('+', 85, C.MUTED), (c, 104, C.INK), ('+', 123, C.MUTED), (D2[b], 146, C.T)):
            s.mono(x + dx, y, t, fs=16, fill=col, fw=600)
        s.mono(x + 164, y, f'= {tot}', fs=16, fw=700, fill=C.G if ok else C.R, anchor='start')
        s.mark(x + 224, y, ok, r=8)
    s.mono(20, 8, 'd1', fs=15, fw=700, fill=C.V, anchor='start')
    s.mono(44, 8, 'd2', fs=15, fw=700, fill=C.T, anchor='start')
    return s


def _line(s, d1, x0, k, y, last, ys):
    """數線與刻度，虛線往上連到最下方的城市，ys 是每座城市的高度。回傳座標換成 x 的函式。"""
    px = lambda d: x0 + d * k
    s.line(px(0) - 14, y, px(last) + 18, y, stroke=C.LINE2, sw=2)
    for d in sorted(set(d1.values())):
        s.line(px(d), y - 5, px(d), y + 5, stroke=C.INK3, sw=2)
        s.mono(px(d), y + 20, d, fs=16, fill=C.INK3, fw=600)
        s.line(px(d), max(ys[v] for v in d1 if d1[v] == d) + 24, px(d), y - 8, stroke=C.LINE2, sw=1.4, dash='3 4')
    s.mono(px(0) - 22, y + 20, 'd1', fs=16, fill=C.MUTED, anchor='end')
    return px


def line():
    """自訂的 7 座城市：座標相同或被跨過的城市，都有最短路線避開。"""
    n, edges = 7, [(1, 2, 2), (2, 3, 3), (2, 4, 3), (3, 5, 3), (4, 5, 3), (5, 6, 2), (5, 7, 5), (6, 7, 3)]
    d1, _, good, log, ans = _solve(n, edges)
    assert good == edges and ans == _brute(n, edges)[0] == [1, 2, 5, 7] and d1[3] == d1[4] == 5 and d1[6] == 10
    s = Scene('自訂的 7 座城市依 d1 放在數線上，座標是 0、2、5、5、8、10、13。城市 3 與 4 座標相同，城市 6 被航班 5 到 7 跨過，都不是一定會經過；1、2、5、7 一定會經過')
    y, ys = 216, {v: {3: 50, 4: 150}.get(v, 100) for v in d1}
    px = _line(s, d1, 62, 46, y, 13, ys)
    pos = {v: (px(d), ys[v]) for v, d in d1.items()}
    g = s.graph(pos, edges, directed=True, r=19, fs=17, wfs=15, edge='idle', bend={(5, 7): 52})
    s.step('自訂的例子。航班都在最短路線上，把城市放在數線的 `d1` 位置。每條航班都往右，跨過的距離恰好是它的價格。')

    def route(path, style='on', stop=None):
        for a, b, _ in edges:
            g.edge(a, b).style('dim')
        for v in pos:
            g[v].style('plain')
        for a, b in zip(path, path[1:]):
            g.edge(a, b).style(style)
        for v in path:
            g[v].style('soft')

    route([1, 2, 3, 5, 6, 7])
    s.step('一條最短路線就是由 0 一路往右走到 13，途中停在幾座城市上，例如 1、2、3、5、6、7。每個座標最多只會停一次。')
    route([1, 2, 4, 5, 6, 7])
    g[3].style('bad')
    s.step('看城市 3。城市 4 的座標也是 5，停在 4 的路線不可能再停在 3，所以 3 不是一定會經過。4 也是同樣的理由。')
    route([1, 2, 3, 5, 7])
    g[6].style('bad')
    g.edge(5, 7).style('warm')
    s.step('看城市 6。航班 5 → 7 從座標 8 直接到 13，跨過 6 的座標 10。使用它的路線不會停在 6，所以 6 不是一定會經過。')
    for a, b, _ in edges:
        g.edge(a, b).style('ink')
    for v in pos:
        g[v].style('plain')
    g[5].style('on')
    s.step('看城市 5。沒有航班跨過座標 8，路線一定會停在座標 8；這個座標只有城市 5，所以 5 一定會經過。')
    for v in pos:
        g[v].style('okfill' if v in ans else 'bad')
    s.step('七座城市都判斷完畢，一定會經過的是 1、2、5、7。')
    return s


def run():
    """範例：依 d1 由小到大掃描，reach 記錄航班最遠到哪個座標。"""
    s = Scene('範例的五座城市座標是 0、3、4、5、13。依序掃描時 reach 是 0、4、4、5、13，只有城市 2 的座標 3 小於 reach 4，被航班 1 到 3 跨過，答案是 1、3、4、5')
    y, ys = 206, {1: 90, 2: 140, 3: 34, 4: 140, 5: 90}
    px = _line(s, D1, 62, 46, y, 13, ys)
    pos = {v: (px(d), ys[v]) for v, d in D1.items()}
    g = s.graph(pos, GOOD, directed=True, r=18, fs=17, wfs=15, edge='idle')
    ptr = s.pointer(px(0), y + 38, 'reach', up=True, color=C.O, fs=16)
    now = s.label(px(6), 40, '', fs=17, fw=700, anchor='start')
    say = {
        1: '城市 1 的座標是 0，沒有大於它的 `reach`，一定會經過。從 1 出發的航班抵達座標 3 與 4，`reach` 更新為 4。',
        2: '城市 2 的座標是 3，小於 `reach` = 4，代表 1 → 3 跨過了它，不是一定會經過。從 2 只能抵達座標 4，`reach` 不變。',
        3: '城市 3 的座標是 4，等於 `reach`，前面的航班最遠只到這裡，沒有跨過它，一定會經過。`reach` 更新為 5。',
        4: '城市 4 的座標是 5，等於 `reach`，一定會經過。航班 4 → 5 抵達座標 13，`reach` 更新為 13。',
        5: '城市 5 是終點，座標 13 等於 `reach`，一定會經過。共有 4 座城市，由小到大輸出 1 3 4 5。',
    }
    s.step('範例的城市依 `d1` 放在數線上，2 → 4 不在任何最短路線上，沒有畫出。`reach` 是掃過的城市出發的航班，最遠抵達的座標。')
    state = {}
    for v, before, alone, after in LOG:
        ok = before <= D1[v]
        assert alone and ok == (v in OUT)
        for a, b, _ in GOOD:
            g.edge(a, b).style('idle')
        for u in pos:
            g[u].style(state.get(u, 'plain'))
        g[v].style('on')
        if not ok:
            g.edge(1, 3).style('bad')
        now.set(text=f'城市 {v}：座標 {D1[v]}，reach = {before}，' + ('沒有被跨過' if ok else '被跨過'), fill=C.G if ok else C.R)
        out = [(a, b) for a, b, _ in GOOD if a == v]
        s.phase(900)
        for e in out:
            g.edge(*e).style('warm')
        ptr.move(px(after), y + 38)
        state[v] = 'okfill' if ok else 'bad'
        g[v].style(state[v])
        s.step(say[v])
    return s
