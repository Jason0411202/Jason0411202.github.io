from collections import deque

from viz import *

MOD = 10 ** 9 + 7
N, E = 4, [(1, 2), (2, 4), (1, 3), (3, 4), (1, 4)]


def _solve(n, edges):
    """與 AC 程式相同。回傳（dp, 取出的順序）。"""
    adj, indeg = {v: [] for v in range(1, n + 1)}, dict.fromkeys(range(1, n + 1), 0)
    for a, b in edges:
        adj[a].append(b)
        indeg[b] += 1
    dp, q, order = dict.fromkeys(adj, 0), deque(v for v in adj if indeg[v] == 0), []
    dp[1] = 1
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj[u]:
            dp[v] = (dp[v] + dp[u]) % MOD
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return dp, order


def _routes(edges, t):
    """從 1 走到 t 的所有路線，用來驗證方法數。"""
    out = []

    def walk(p):
        if p[-1] == t:
            return out.append(p)
        for a, b in edges:
            if a == p[-1]:
                walk(p + [b])

    walk([1])
    return out


assert _solve(N, E) == ({1: 1, 2: 1, 3: 1, 4: 3}, [1, 2, 3, 4]) and len(_routes(E, N)) == 3


def last():
    """把走到關卡 6 的路線依最後一步分成兩組。"""
    edges = [(1, 2), (1, 3), (2, 4), (3, 4), (1, 5), (4, 5), (4, 6), (5, 6)]
    dp, _ = _solve(6, edges)
    routes = _routes(edges, 6)
    assert (dp[4], dp[5], dp[6]) == (2, 3, 5) and len(routes) == 5
    s = Scene('走到關卡 6 的 5 條路線依最後一步分成兩組：最後一步是 4 → 6 的有 2 條，與走到 4 的路線數相同；最後一步是 5 → 6 的有 3 條，與走到 5 的路線數相同')
    pos = {1: (24, 128), 2: (116, 40), 3: (116, 128), 4: (214, 84), 5: (214, 228), 6: (312, 156)}
    g = s.graph(pos, edges, directed=True, r=20, fs=18, edge='ink')
    g.edge(4, 6).style('on')
    g.edge(5, 6).style('teal')
    g[4].style('soft')
    g[5].style('teal')
    g[6].style('ok')
    g.tag(4, f'dp = {dp[4]}', 'up', fs=16, color=C.V)
    g.tag(5, f'dp = {dp[5]}', 'down', fs=16, color=C.T)
    x0, y = 384, 0
    for u, st, color in ((4, 'soft', C.V), (5, 'teal', C.T)):
        group = [p for p in routes if p[-2] == u]
        assert len(group) == dp[u]
        s.label(x0, y + 8, f'最後一步 {u} → 6：{len(group)} 條', fs=16, fw=700, fill=color, anchor='start')
        for k, p in enumerate(group):
            yy = y + 28 + k * 38
            for j, v in enumerate(p):
                s.cell(x0 + j * 40, yy, 32, 30, v, 'ok' if j == len(p) - 1 else st, fs=16)
        y += 28 + len(group) * 38 + 18
    s.label(x0, y + 6, f'dp[6] = {dp[4]} + {dp[5]} = {dp[6]}', fs=18, fw=700, mono=True, anchor='start', fill=C.G)
    return s


def run():
    """範例推演：每取出一個關卡，把它的方法數送到指向的關卡。"""
    s = Scene('在範例的四個關卡上計算方法數：取出關卡 1 之後 dp 變成 1 1 1 1，取出 2 與 3 之後關卡 4 依序變成 2、3，最後得到 3 種方法')
    pos = {1: (70, 130), 2: (280, 50), 3: (280, 210), 4: (490, 130)}
    g = s.graph(pos, E, directed=True, r=22, fs=19, edge='ink')
    adj, indeg, dp = {v: [] for v in pos}, dict.fromkeys(pos, 0), dict.fromkeys(pos, 0)
    for a, b in E:
        adj[a].append(b)
        indeg[b] += 1
    dp[1] = 1
    box = {v: s.cell(pos[v][0] - 24, pos[v][1] - 66, 48, 34, dp[v], 'soft' if v == 1 else 'idle', fs=19) for v in pos}
    t = {v: g.tag(v, f'入度 {indeg[v]}', 'down', fs=15, color=C.MUTED, mono=False, d=14) for v in pos}
    s.mono(98, 303, 'queue', fs=15, fill=C.MUTED, anchor='end')
    q = s.queue(112, 278, 3, w=44, h=36)
    eq = s.label(300, 303, '', fs=18, fw=700, mono=True, anchor='start')
    q.push(1)
    s.label(20, 81, 'dp', fs=16, fill=C.MUTED, mono=True)
    s.step('圓圈是關卡，箭頭是傳送門，要算出從 1 走到 4 有幾種方法。上方的方格是 `dp`，記錄目前找到幾種方法走到這裡，起點算 1 種。下方的入度是還有幾個指向這裡的傳送門沒有處理。')
    order = []

    def take(cap, final=False):
        eq.set(text='')
        for v in pos:
            t[v].set(fill=C.MUTED)
            box[v].style('okfill' if v in order else 'soft' if dp[v] else 'idle')
        for v in order:
            g[v].style('ok')
            for u in adj[v]:
                g.edge(v, u).style('dim')
        u = q.pop()
        order.append(u)
        g[u].style('on')
        box[u].style('okfill')
        s.phase(620)
        coins = []
        for v in adj[u]:
            g.edge(u, v).style('on')
            c = s.g(*pos[u])
            c.circle(0, 0, 14, fill=C.O, stroke=C.WHITE, sw=2)
            c.mono(0, 0, dp[u], fs=16, fill=C.WHITE, fw=700)
            coins.append((c, v))
        if coins:
            s.phase(160)
            for c, v in coins:
                (x1, y1), (x2, y2) = pos[u], pos[v]
                k = 1 - 44 / math.hypot(x2 - x1, y2 - y1)
                c.move(x1 + (x2 - x1) * k, y1 + (y2 - y1) * k)
            s.phase(900)
            for c, v in coins:
                c.hide()
                old, dp[v] = dp[v], (dp[v] + dp[u]) % MOD
                indeg[v] -= 1
                box[v].text(dp[v]).style('warm')
                t[v].set(text=f'入度 {indeg[v]}', fill=C.O)
                if old:
                    eq.set(text=f'dp[{v}] = {old} + {dp[u]} = {dp[v]}', fill=C.O)
            s.phase(620)
            for c, v in coins:
                if indeg[v] == 0:
                    q.push(v)
        s.step(cap)

    take('取出關卡 1，把它的 1 種方法沿著三個傳送門各送一份，2、3、4 的 `dp` 都變成 1，入度都減 1。2 與 3 的入度變成 0，放入 `queue`；4 的入度還有 2，繼續等待。')
    assert dp == {1: 1, 2: 1, 3: 1, 4: 1} and q.values() == [2, 3] and indeg[4] == 2
    take('取出關卡 2，走到 2 的 1 種方法都能再走一步到 4，`dp[4]` 變成 1 + 1 = 2。4 的入度變成 1，還不能放入 `queue`。')
    take('取出關卡 3，同樣把 1 種方法送到 4，`dp[4]` 變成 2 + 1 = 3。4 的入度變成 0，三個指向 4 的傳送門都已處理，3 就是最終的值。')
    assert indeg[4] == 0 and q.values() == [4]
    take('取出關卡 4，沒有從 4 出發的傳送門，計算結束。`dp[4]` = 3 就是答案。')
    assert order == _solve(N, E)[1] and dp == _solve(N, E)[0]
    routes = _routes(E, N)
    assert sorted(routes) == [[1, 2, 4], [1, 3, 4], [1, 4]]
    for v in pos:
        g[v].style('ok')
        box[v].style('ok' if v < 4 else 'okfill')
        t[v].hide()
    for p, st in (([1, 2, 4], 'on'), ([1, 4], 'warm'), ([1, 3, 4], 'teal')):
        for a, b in zip(p, p[1:]):
            g.edge(a, b).style(st)
    s.step('在圖上核對：紫色 1 → 2 → 4、橙色 1 → 4、青色 1 → 3 → 4，共 3 條路線，與範例的輸出 3 相同。')
    return s
