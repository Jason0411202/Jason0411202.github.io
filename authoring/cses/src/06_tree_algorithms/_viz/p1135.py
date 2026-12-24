"""1135 Distance Queries：兩個深度相加，扣掉重複算到的「根到 LCA」。"""
from viz import C, Scene, rooted, tree_pos

EDGES = [(1, 2), (1, 3), (3, 4), (3, 5)]
QUERY = [(1, 3), (2, 5), (1, 4)]
OUT = [1, 3, 2]
LOG = 3


def _dfs(edges, log=LOG):
    """與 AC 程式相同：DFS 求父節點與深度，再建倍增表。order 是進入節點的順序。"""
    n = len(edges) + 1
    adj = {v: [] for v in range(1, n + 1)}
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    up, dep, order = [[0] * (n + 1) for _ in range(log)], [0] * (n + 1), []

    def go(v, p):
        up[0][v] = p
        order.append(v)
        for u in adj[v]:
            if u != p:
                dep[u] = dep[v] + 1
                go(u, v)

    go(1, 0)
    for j in range(1, log):
        for v in range(1, n + 1):
            up[j][v] = up[j - 1][up[j - 1][v]]
    return up, dep, order


def _lca(up, dep, a, b):
    """回傳 (LCA, 較深的點調整到同一層之後的位置)。"""
    if dep[a] < dep[b]:
        a, b = b, a
    for j in range(len(up)):
        if dep[a] - dep[b] >> j & 1:
            a = up[j][a]
            return (a, a) if a == b else _both(up, a, b)
    return (a, a) if a == b else _both(up, a, b)


def _both(up, a, b):
    x = a
    for j in reversed(range(len(up))):
        if up[j][a] != up[j][b]:
            a, b = up[j][a], up[j][b]
    return up[0][a], x


def overlap():
    """自訂的樹橫著畫，深度就是與左端的距離，兩個深度各畫成一條橫條。"""
    edges = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (3, 7), (7, 8)]
    up, dep, _ = _dfs(edges)
    a, b, c = 6, 8, 3
    s = Scene('自訂的樹橫著畫：節點 a 的深度 5 與節點 b 的深度 4 都包含根到 LCA 的 2 條邊，各扣掉一次之後剩下 3 加 2 條邊，就是兩點的距離 5')
    x0, gap, ya, yb = 40, 98, 74, 162
    X = lambda d: x0 + gap * d
    pos = {v: (X(dep[v]), (ya + yb) / 2 if v <= c else ya if v <= a else yb) for v in range(1, 9)}
    g = s.graph(pos, edges)
    g[a].style('on')
    g[b].style('on')
    g[c].style('okfill')
    for p, q in edges:
        g.edge(p, q).style('bad' if q <= c else 'ok')
    s.mono(pos[a][0] + 34, ya, 'a', fs=17, fill=C.V, fw=700)
    s.mono(pos[b][0] + 34, yb, 'b', fs=17, fill=C.V, fw=700)
    s.label(pos[c][0] - 4, pos[c][1] + 34, 'c 是 LCA', fs=14, fill=C.G, fw=600)
    s.label(pos[1][0], pos[1][1] - 34, '根', fs=14, fill=C.MUTED)
    h = 28
    for v, name, y in ((a, 'a', 4), (b, 'b', 204)):
        own = dep[v] - dep[c]
        s.cell(X(0), y, gap * dep[c], h, f'{dep[c]} 條邊', 'bad', 15, 4)
        s.cell(X(dep[c]), y, gap * own, h, f'{own} 條邊', 'ok', 15, 4)
        s.mono(X(dep[v]) + 14, y + h / 2, f'depth[{name}] = {dep[v]}', fs=16, fw=600, anchor='start')
    dist = dep[a] + dep[b] - 2 * dep[c]
    assert dep[a] == 5 and dep[b] == 4 and dep[c] == 2 and dist == 5 == sum(1 for p, q in edges if q > c)
    s.mono(X(0), 262, f'depth[a] + depth[b] - 2 * depth[c] = {dep[a]} + {dep[b]} - 2 * {dep[c]} = {dist}', fs=16, fw=600, anchor='start')
    return s


def run():
    up, dep, order = _dfs(EDGES)
    kids, par = rooted(EDGES)
    assert order == [1, 2, 3, 4, 5]
    s = Scene('範例的樹以節點 1 為根做 DFS 求出深度，三筆詢問的 LCA 都是節點 1，距離依序是 1、3、2')
    g = s.graph(tree_pos(kids, 1, 40, 34, 100, 84), EDGES)
    side = {1: 'right', 2: 'down', 3: 'right', 4: 'down', 5: 'down'}
    tags = {v: g.tag(v, '', side[v], color=C.MUTED) for v in g}
    x0 = 336
    for x, name in ((x0 + 33, '詢問'), (x0 + 109, 'LCA'), (x0 + 252, '距離')):
        s.label(x, 26, name, fs=14, fill=C.MUTED)
    rows = []
    for k, (a, b) in enumerate(QUERY):
        y = 44 + 50 * k
        rows.append((s.cell(x0, y, 66, 38, f'{a} {b}', 'plain', 17), s.cell(x0 + 86, y, 46, 38, '', 'plain', 17),
                     s.mono(x0 + 272, y + 19, '', fs=15, anchor='end'), s.cell(x0 + 284, y, 46, 38, '', 'plain', 17)))

    def paint(k=None, hot=(), start=None, lca=None, path=(), color='idle'):
        for v in g:
            g[v].style('okfill' if v == lca else 'on' if v in hot else 'pale' if v == start else 'plain')
        for p, q in EDGES:
            g.edge(p, q).style(color if (p, q) in path else 'idle')
        for i, r in enumerate(rows):
            r[0].style('on' if i == k else 'plain')

    def climb(v, top):
        """由 v 往上走到 top 所經過的邊。"""
        out = []
        while v != top:
            out.append((par[v], v))
            v = par[v]
        return out

    g[1].style('on')
    tags[1].set(text='深度 0')
    s.step('範例的樹沒有指定根，取節點 1 當根，深度是 0。右側是三筆詢問，依序求出 LCA 與距離。')

    def visit(v):
        """遞迴處理節點 v，把還沒拜訪的子節點標成橙色。"""
        for u in g:
            g[u].style('on' if u == v else 'warm' if par[u] == v else 'plain')
            if par[u] == v:
                assert dep[u] == dep[v] + 1
                tags[u].set(text=f'深度 {dep[u]}')

    visit(1)
    s.step('從節點 1 做 DFS。橙色的節點 2、3 與它相鄰，父節點 `up[0]` 記為 1，深度是 0 + 1 = 1。')
    visit(2)
    s.phase(800)
    visit(3)
    assert not kids[2] and not kids[4] and not kids[5]
    s.step('先深入節點 2，相鄰的只有父節點 1，跳過並退回。再深入節點 3，跳過父節點 1，橙色的節點 4、5 的父節點是 3，深度是 1 + 1 = 2。')

    for k, (a, b) in enumerate(QUERY):
        c, x = _lca(up, dep, a, b)
        low, high = (a, b) if dep[a] > dep[b] else (b, a)
        hop = dep[low] - dep[high]
        paint(k, hot=(a, b))
        s.phase(520)
        if x == high:
            assert c == high
            paint(k, start=low, lca=c, path=climb(low, c), color='on')
            why = f'詢問 {a}、{b}：深度是 {dep[a]} 與 {dep[b]}，節點 {low} 往上 {hop} 層到節點 {x}，與另一點相等，所以 LCA 就是節點 {c}。'
        else:
            assert (x, high, hop) == (3, 2, 1) and all(up[j][x] == up[j][high] for j in range(LOG)) and up[0][x] == c
            paint(k, hot=(x, high), start=low, lca=c, path=climb(low, x), color='on')
            why = f'詢問 {a}、{b}：深度是 {dep[a]} 與 {dep[b]}，節點 {low} 先往上 {hop} 層到節點 {x}。節點 {high} 與 {x} 不同，但往上任何層數都會相同，所以不再跳，LCA 是 `up[0][{x}]` = {c}。'
        rows[k][1].text(c).style('ok')
        s.step(why)
        dist = dep[a] + dep[b] - 2 * dep[c]
        path = climb(a, c) + climb(b, c)
        assert dist == OUT[k] == len(path)
        paint(k, hot=(a, b), lca=c, path=path, color='ok')
        rows[k][2].set(text=f'{dep[a]} + {dep[b]} - 2×{dep[c]} =')
        rows[k][3].text(dist).style('ok')
        last = '三筆答案依序是 1、3、2。' if k == len(QUERY) - 1 else ''
        s.step(f'代入公式，距離是 {dep[a]} + {dep[b]} - 2 × {dep[c]} = {dist}，與綠色路徑上的 {len(path)} 條邊相符。{last}')
    assert OUT == [1, 3, 2]
    return s
