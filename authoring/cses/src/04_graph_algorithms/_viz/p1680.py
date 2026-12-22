from collections import deque

from viz import *

N, E = 5, [(1, 2), (2, 5), (1, 3), (3, 4), (4, 5)]


def _adj(n, edges):
    adj = {v: [] for v in range(1, n + 1)}
    for a, b in edges:
        adj[a].append(b)
    return adj


def _kahn(n, edges):
    """與 AC 程式相同的拓撲順序。"""
    adj, indeg = _adj(n, edges), dict.fromkeys(range(1, n + 1), 0)
    for _, b in edges:
        indeg[b] += 1
    q, order = deque(v for v in indeg if indeg[v] == 0), []
    while q:
        v = q.popleft()
        order.append(v)
        for u in adj[v]:
            indeg[u] -= 1
            if indeg[u] == 0:
                q.append(u)
    return order


def _solve(n, edges, order, skip=True):
    """依照 order 的順序計算。回傳 (dp, parent, 每次更新 (v, u, 新的值))。skip=False 時不略過 dp 為 0 的城市。"""
    adj = _adj(n, edges)
    dp, parent, log = dict.fromkeys(range(1, n + 1), 0), dict.fromkeys(range(1, n + 1), 0), []
    dp[1] = 1
    for v in order:
        if dp[v] == 0 and skip:
            continue
        for u in adj[v]:
            if dp[v] + 1 > dp[u]:
                dp[u] = dp[v] + 1
                parent[u] = v
                log.append((v, u, dp[u]))
    return dp, parent, log


ORDER = _kahn(N, E)
assert ORDER == [1, 2, 3, 4, 5]


def _d(p, q, r, bend):
    """點 p 到點 q 的箭頭路徑，bend 不是 0 時一律是曲線，座標改變之後可以補間。"""
    return Edge(Scene('暫存'), p, q, r, True, bend, '', 'ink', 15, 9).path.a['d']


def run():
    """範例推演：先依拓撲順序排成一列，再由左到右計算。"""
    s = Scene('把範例的五座城市依拓撲順序 1 2 3 4 5 排成一列，由左到右計算經過最多幾座城市，依序得到 1 2 2 3 4，再從城市 5 沿著記錄退回城市 1')
    R, y, y2 = 22, 96, 210
    flat = {v: (60 + k * 124, y) for k, v in enumerate(ORDER)}
    pos = {1: (60, 96), 2: (308, 24), 3: (204, 168), 4: (392, 168), 5: (556, 96)}
    bend = {(1, 3): 84, (2, 5): -124}
    g = s.graph(pos, E, directed=True, r=R, fs=19, edge='ink', bend={e: 0.01 for e in E})
    a0 = s.label(pos[1][0], pos[1][1] + 38, '起點', fs=14, fill=C.MUTED)
    a1 = s.label(pos[5][0], pos[5][1] + 38, '終點', fs=14, fill=C.MUTED)
    s.step('圓圈是城市，箭頭是航班。目標是從城市 1 飛到城市 5，讓經過的城市最多。圖中沒有環，沿著箭頭走不會回到走過的城市。')
    for v in pos:
        g[v].move(flat[v][0] - R, flat[v][1] - R)
    for e in E:
        g.edge(*e).path.set(d=_d(flat[e[0]], flat[e[1]], R, bend.get(e, 0.01)))
    a0.hide()
    a1.hide()
    s.step('把城市依拓撲順序排成一列，這個範例恰好是 1 2 3 4 5。航班不變，但每個箭頭都由左往右，處理某座城市時，飛進它的航班都來自左邊。')
    assert all(ORDER.index(a) < ORDER.index(b) for a, b in E)
    cell = {v: s.cell(flat[v][0] - 27, y2, 54, 42, 0, 'idle', fs=20) for v in ORDER}
    s.mono(flat[1][0] - 40, y2 + 21, 'dp', fs=17, fill=C.MUTED, anchor='end')
    eq = s.label(flat[3][0], y2 + 72, '', fs=17, fw=700, mono=True)
    cell[1].text(1).style('soft')
    s.step('每座城市下方的 `dp` 是從城市 1 飛到這裡最多經過幾座城市。城市 1 自己算 1 座；其他城市填 0，代表還沒有找到路線。')
    adj, dp, parent = _adj(N, E), dict.fromkeys(ORDER, 0), dict.fromkeys(ORDER, 0)
    dp[1] = 1

    def visit(v, cap):
        for u in ORDER:
            cell[u].style('soft' if dp[u] else 'idle')
            if g[u].st == 'on':
                g[u].style('ok')
        for e in E:
            g.edge(*e).style('teal' if parent[e[1]] == e[0] else 'ink' if not (dp[e[1]] and ORDER.index(e[0]) < ORDER.index(v)) else 'dim')
        eq.set(text='')
        g[v].style('on')
        cell[v].style('on')
        s.phase(520)
        got = []
        for u in adj[v]:
            old = dp[u]
            g.edge(v, u).style('on')
            assert dp[v] + 1 > dp[u]  # 這個範例的每一次比較都會更新
            if parent[u]:
                eq.set(text=f'dp[{v}] + 1 = {dp[v]} + 1 = {dp[v] + 1} > {old}', fill=C.O)
                s.phase(900)
                g.edge(parent[u], u).style('dim')
            dp[u], parent[u] = dp[v] + 1, v
            cell[u].text(dp[u]).style('warm')
            s.phase(520)
            got.append(u)
        s.step(cap)

    visit(1, '處理城市 1。從它可以飛到 2 與 3，各多經過一座城市，`dp[2]` 與 `dp[3]` 都是 1 + 1 = 2。')
    visit(2, '處理城市 2。`dp[5]` = 2 + 1 = 3，對應的路線是 1 → 2 → 5。青色箭頭記錄目前最好的路線從哪座城市飛來，也就是 `parent`。')
    visit(3, '處理城市 3。`dp[4]` = 2 + 1 = 3，對應的路線是 1 → 3 → 4。')
    visit(4, '處理城市 4。從 4 飛到 5 會經過 3 + 1 = 4 座城市，比原本的 3 多，`dp[5]` 改成 4，`parent[5]` 由 2 改成 4。')
    assert (dp, parent) == _solve(N, E, ORDER)[:2]
    for u in ORDER:
        cell[u].style('soft')
    for e in E:
        g.edge(*e).style('teal' if parent[e[1]] == e[0] else 'dim')
    g[4].style('ok')
    g[5].style('on')
    cell[5].style('okfill')
    eq.set(text='dp[5] = max(2, 3) + 1 = 4', fill=C.G)
    s.step('城市 5 沒有出發的航班，計算結束。飛進 5 的航班來自 `dp` 是 2 的城市 2 與 `dp` 是 3 的城市 4，取較大的 3 再加 1，最多經過 4 座城市。')
    for v in ORDER:
        g[v].style('plain')
        cell[v].style('idle')
    route, v = [], N
    while v:
        g[v].style('okfill')
        cell[v].style('ok')
        route.append(v)
        eq.set(text='倒著收集：' + ' '.join(map(str, route)))
        s.phase(420)
        if parent[v]:
            g.edge(parent[v], v).style('ok')
        v = parent[v]
    for e in E:
        if parent[e[1]] != e[0] or not {e[0], e[1]} <= set(route):
            g.edge(*e).style('dim')
    assert route == [5, 4, 3, 1]
    s.step('還原路線：從 5 開始沿著 `parent` 往回走，依序是 4、3、1。`parent[1]` 是 0，走到這裡停止。')
    eq.set(text='反轉之後：' + ' '.join(map(str, route[::-1])))
    assert route[::-1] == [1, 3, 4, 5] and dp[N] == 4
    s.step('反轉之後就是造訪順序 1 3 4 5，共 4 座城市，與範例相同。')
    return s


def _dp_cell(s, x, y, v, style):
    """方格裡是 dp，圓圈裡是城市編號。"""
    return s.cell(x - 22, y, 44, 34, v, style, fs=18)


def order():
    """順序不對時，會用還沒算完的 dp 去更新別人。"""
    edges = [(1, 2), (2, 3), (1, 3), (3, 4)]
    good, bad = _kahn(4, edges), [1, 3, 2, 4]
    assert good == [1, 2, 3, 4]
    s = Scene('四座城市依 1、3、2、4 的順序處理時，輪到城市 3 時它的 dp 還是 2，城市 4 只得到 3；依拓撲順序 1、2、3、4 處理時，輪到城市 3 時它的 dp 已經是 3，城市 4 得到正確的 4')
    for q, (seq, ok) in enumerate(((bad, False), (good, True))):
        x0 = 30 + q * 376
        final, _, log = _solve(4, edges, seq)
        # 輪到某座城市時，它的 dp 是由排在它前面的城市更新出來的
        now = {v: max([d for a, b, d in log if b == v and seq.index(a) < seq.index(v)], default=1) for v in seq}
        assert (now == final) == ok and now[3] == (3 if ok else 2) and final[3] == 3 and final[4] == (4 if ok else 3)
        s.label(x0 + 138, 10, f'依拓撲順序 {" ".join(map(str, seq))}' if ok else f'依 {" ".join(map(str, seq))} 的順序', fs=17, fw=700, fill=C.G if ok else C.R)
        pos = {v: (x0 + k * 92, 100) for k, v in enumerate(seq)}
        g = s.graph(pos, edges, directed=True, r=20, fs=18, edge='ink', bend={(1, 3): 84} if ok else {(1, 2): 84, (3, 4): -84})
        if not ok:
            g.edge(2, 3).style('bad')
            s.label(pos[3][0], 224, '之後才變成 3', fs=15, fw=600, fill=C.R)
        for v in seq:
            _dp_cell(s, pos[v][0], 172, now[v], 'okfill' if ok and v == 4 else 'ok' if ok else 'badfill' if v == 4 else 'bad' if v == 3 else 'idle')
        s.label(x0 + 138, 256, 'dp[4] = 3 + 1 = 4，正確' if ok else 'dp[4] = 2 + 1 = 3，錯誤', fs=17, fw=700, fill=C.G if ok else C.R)
    s.line(356, 0, 356, 266, stroke=C.LINE, dash='4 5')
    return s


def skip():
    """城市 1 到不了的城市不能拿來更新。"""
    edges = [(1, 5), (2, 3), (3, 4), (4, 5)]
    seq = _kahn(5, edges)
    s = Scene('只有航班 1 → 5 是從城市 1 出發的路線，另有 2 → 3 → 4 → 5。沒有略過 dp 為 0 的城市 2 時，城市 5 會得到錯誤的 3；略過時得到正確的 2')
    for q, ok in enumerate((False, True)):
        x0 = 30 + q * 376
        dp, _, _ = _solve(5, edges, seq, ok)
        assert dp[5] == (2 if ok else 3)
        s.label(x0 + 138, 10, '略過 dp 是 0 的城市' if ok else '沒有略過 dp 是 0 的城市', fs=17, fw=700, fill=C.G if ok else C.R)
        pos = {1: (x0 + 184, 62), 2: (x0, 138), 3: (x0 + 92, 138), 4: (x0 + 184, 138), 5: (x0 + 276, 138)}
        g = s.graph(pos, edges, directed=True, r=20, fs=18, edge='ink')
        for v in pos:
            st = 'ok' if v == 1 else ('ok' if v == 5 else 'dim') if ok else ('idle' if v == 2 else 'bad')
            g[v].style('plain' if st == 'idle' else st)
            _dp_cell(s, pos[v][0] - (50 if v == 1 else 0), 45 if v == 1 else 168, dp[v], st)
        for e in edges[1:]:
            g.edge(*e).style('dim' if ok else 'bad')
        if ok:
            g.edge(1, 5).style('ok')
        s.label(x0 + 138, 228, '路線 1 → 5，經過 2 座城市' if ok else '紅色路線不是從城市 1 出發', fs=16, fw=600, fill=C.G if ok else C.R)
    s.line(356, 0, 356, 238, stroke=C.LINE, dash='4 5')
    return s
