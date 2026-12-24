"""1131 Tree Diameter：最遠點是直徑的端點，兩次 DFS 求出直徑。"""
from viz import C, Scene, rooted, tree_pos

EDGES = [(1, 2), (1, 3), (3, 4), (3, 5)]
OUT = 3


def _dfs(edges, s):
    """與 AC 程式相同的 DFS，鄰居依輸入順序走訪，回傳 (距離, 拜訪順序, 父節點)。"""
    adj = {}
    for a, b in edges:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    dist, par, order = {s: 0}, {s: None}, []

    def go(u, p):
        order.append(u)
        for v in adj[u]:
            if v == p:
                continue
            dist[v], par[v] = dist[u] + 1, u
            go(v, u)

    go(s, None)
    return dist, order, par


def _path(edges, a, b):
    """a 到 b 依序經過的節點。"""
    par, out = _dfs(edges, b)[2], [a]
    while out[-1] != b:
        out.append(par[out[-1]])
    return out


def swap():
    """自訂的樹：把直徑上 w 到 b 的一段換成 w 到 x。"""
    line = ['a', 'p1', 'c', 'p3', 'w', 'p5', 'b']
    edges = list(zip(line, line[1:])) + [('c', 's'), ('w', 'q'), ('q', 'x')]
    dist = _dfs(edges, 's')[0]
    D = max(max(_dfs(edges, v)[0].values()) for v in line + ['s', 'q', 'x'])
    assert len(_path(edges, 'a', 'b')) - 1 == D == 6
    assert dist['x'] == dist['b'] == max(dist.values()) == 5
    s = Scene('自訂的樹，a 到 b 是長度 6 的直徑，x 是離 s 最遠的節點；把直徑上 w 到 b 的一段換成 w 到 x，得到的 a 到 x 長度也是 6')
    dx, y0 = 92, 146
    pos = {v: (56 + dx * k, y0) for k, v in enumerate(line)}
    pos.update(s=(pos['c'][0], y0 + 72), q=(pos['w'][0], y0 - 66), x=(pos['w'][0], y0 - 132))
    g = s.graph(pos, edges, r=18, names={v: v if len(v) == 1 and v != 'q' else '' for v in pos})
    side = {'c': 'up', 's': 'right', 'q': 'right', 'x': 'right'}
    tags = {v: g.tag(v, dist[v], side.get(v, 'down'), fs=16, color=C.MUTED) for v in pos}
    names = {k: s.label(x, y, t, fs=15, fill=c, anchor=a, fw=600).hide() for k, x, y, t, c, a in (
        ('wx', pos['w'][0] - 30, y0 - 66, 'w 到 x', C.V, 'end'), ('wb', (pos['w'][0] + pos['b'][0]) / 2, y0 - 32, 'w 到 b', C.O, 'middle'))}
    rows = [[s.label(330, y0 + y, '', fs=16, anchor='start')]
            + [s.mono(330 + x, y0 + y, '', fs=17, fw=700, fill=c) for x, c in ((74, C.T), (94, C.INK), (114, C.V), (134, C.INK), (156, C.INK))]
            for y in (62, 92)]

    def put(row, name='', a='', b='', color=C.V):
        """一列算式：青色的共用部分加上另一段，等於總長。"""
        texts = [name, a, '+', b, '=', a + b] if name else [''] * 6
        for t, v in zip(row, texts):
            t.set(text=v)
        row[3].set(fill=color)

    def paint(*parts):
        """parts 是 (節點清單, 樣式)，依序塗上每一段路徑。"""
        for a, b in edges:
            g.edge(a, b).style('idle')
        for v in g:
            g[v].style('plain')
        for vs, st in parts:
            for a, b in zip(vs, vs[1:]):
                g.edge(a, b).style(st)

    P = lambda a, b: _path(edges, a, b)
    paint((P('a', 'b'), 'ink'))
    g['s'].style('on')
    g['x'].style('soft')
    for v in ('x', 'b'):
        tags[v].set(fill=C.O)
    s.step('自訂例子：橫線 a 到 b 是一條直徑，長度 6，空白的圓圈是其他節點。旁邊的數字是與 s 的距離，x 與 b 的 5 最大，DFS 取其中的 x 當作最遠點。')
    sw, wx, wb = (len(P(*e)) - 1 for e in (('s', 'w'), ('w', 'x'), ('w', 'b')))
    assert (sw, wx, wb) == (3, 2, 2)
    paint((P('s', 'w'), 'teal'), (P('w', 'x'), 'on'), (P('w', 'b'), 'warm'))
    g['s'].style('on')
    g['x'].style('soft')
    for k in names:
        names[k].show()
    put(rows[0], 's 到 x', sw, wx)
    put(rows[1], 's 到 b', sw, wb, C.O)
    s.step('從 s 走到 x 與走到 b，都先經過青色的 3 條邊到達 w。x 是最遠點，所以紫色不會比橙色短，否則 b 會比 x 更遠。')
    aw = len(P('a', 'w')) - 1
    for v in tags:
        tags[v].set(text='')
    paint((P('a', 'w'), 'teal'), (P('w', 'b'), 'warm'))
    names['wx'].hide()
    put(rows[0], 'a 到 b', aw, wb, C.O)
    put(rows[1])
    s.step('改看直徑 a 到 b：青色的 a 到 w 有 4 條邊，橙色的 w 到 b 有 2 條邊，合計是直徑的長度 6。')
    paint((P('a', 'w'), 'teal'), (P('w', 'x'), 'on'), (P('w', 'b'), 'dim'))
    names['wx'].show()
    names['wb'].set(fill=C.FAINT)
    put(rows[1], 'a 到 x', aw, wx)
    s.step('把 w 到 b 換成紫色的 w 到 x，得到 a 到 x。第 2 步已經知道紫色不會比橙色短，所以 a 到 x 的長度不會少於 6。')
    paint((P('a', 'x'), 'ok'), (P('w', 'b'), 'dim'))
    for v in ('a', 'x'):
        g[v].style('okfill')
    names['wx'].hide()
    names['wb'].hide()
    assert aw + wx == D
    s.step('直徑是最長的距離，a 到 x 也不會超過 6，所以恰好等於 6。a 到 x 也是一條直徑，x 是這條直徑的端點。')
    return s


def run():
    n = len(EDGES) + 1
    kids, _ = rooted(EDGES)
    s = Scene('範例的兩次 DFS：從節點 1 出發，最遠的是距離 2 的節點 4 與 5；再從節點 4 出發，最遠的是距離 3 的節點 2，直徑是 3')
    g = s.graph(tree_pos(kids, 1, 60, 40, 92, 84), EDGES)
    side = {1: 'right', 2: 'left', 3: 'right', 4: 'left', 5: 'right'}
    tags = {v: g.tag(v, '', side[v], fs=17) for v in g}
    mark = s.mono(g.pos[4][0], g.pos[4][1] + 34, 'x', fs=17, fill=C.G, fw=700).hide()
    rows = [s.arr(372, y, [''] * n, name=name, size=48) for y, name in ((34, '第1次'), (140, '第2次'))]
    heads = [s.label(372, y - 16, t, fs=14, fill=C.MUTED, anchor='start') for y, t in ((34, '從節點 1 出發的 dist'), (140, '從節點 x 出發的 dist'))]
    note = s.mono(372, 232, '', fs=16, anchor='start', fw=600)

    def dfs_anim(start, row, groups):
        """依 DFS 順序分組推進，groups 是 [(節點清單, 說明)]。"""
        dist, order, par = _dfs(EDGES, start)
        assert [v for grp, _ in groups for v in grp] == order
        seen = set()
        for v in g:
            tags[v].set(text='')
            row[v].text(0).style('dim')
        for grp, cap in groups:
            for idx, cur in enumerate(grp):
                seen.add(cur)
                for v in g:
                    g[v].style('on' if v == cur else 'soft' if v in seen else 'plain')
                    tags[v].set(fill=C.O if v == cur else C.MUTED)
                for a, b in EDGES:
                    e_new = (par[a] == b and a == cur) or (par[b] == a and b == cur)
                    e_seen = (par[a] == b and a in seen) or (par[b] == a and b in seen)
                    g.edge(a, b).style('on' if e_new else 'ink' if e_seen else 'idle')
                for v in g:
                    if v == cur:
                        row[v].text(dist[v]).style('warm')
                    elif v in seen:
                        row[v].text(dist[v]).style('plain')
                    else:
                        row[v].text(0).style('dim')
                tags[cur].set(text=dist[cur])
                if idx + 1 < len(grp):
                    s.phase(520)
            s.step(cap)
        return [dist[v] for v in range(1, n + 1)]

    d1 = dfs_anim(1, rows[0], [
        ([1], '第一次 DFS 從節點 1 出發，把 `dist` 清成 0，節點 1 與自己的距離是 0。節點旁的數字與右側陣列同步顯示距離。'),
        ([2], '沿第一個鄰居走進節點 2，距離是 0 + 1 = 1。節點 2 只有父節點 1，跳過不回頭，退回節點 1。'),
        ([3, 4, 5], '從節點 1 走進節點 3（距離 1），再依序深入節點 4 與 5（距離都是 2）。所有節點都走過，第一次 DFS 結束。'),
    ])
    far = max(d1)
    x = d1.index(far) + 1
    assert (far, x) == (2, 4) and [i for i, v in enumerate(d1, 1) if v == far] == [4, 5]
    for v in g:
        g[v].style('okfill' if v == x else 'plain')
        tags[v].set(fill=C.G if v == x else C.MUTED)
        rows[0][v].style('okfill' if v == x else 'ok' if v == 5 else 'plain')
    for a, b in EDGES:
        g.edge(a, b).style('idle')
    mark.show()
    note.set(text='x = 4')
    s.step('`dist` 的最大值是 2，節點 4 與 5 都一樣遠。`max_element` 回傳最前面的一個，所以 x = 4，也就是某一條直徑的端點。')
    for c in rows[0]:
        c.style('dim')
    d2 = dfs_anim(x, rows[1], [
        ([4], '第二次 DFS 改從 x = 4 出發，`dist` 清成 0，節點 4 與自己的距離是 0。'),
        ([3, 1, 2], '從節點 4 走進節點 3（距離 1），跳過父節點 4 後沿著 3 → 1 → 2 一路深入，距離依序是 2 與 3。'),
        ([5], '節點 2 與 1 都沒有其他鄰居，退回節點 3 再走進節點 5，距離是 1 + 1 = 2。第二次 DFS 結束。'),
    ])
    ans = max(d2)
    y = d2.index(ans) + 1
    path = _path(EDGES, x, y)
    assert ans == OUT == len(path) - 1 and path == [4, 3, 1, 2] and d1 == [0, 1, 1, 2, 2] and d2 == [2, 3, 1, 0, 2]
    for v in g:
        g[v].style('okfill' if v in (x, y) else 'ok' if v in path else 'plain')
        tags[v].set(fill=C.G if v == y else C.MUTED)
        rows[1][v].style('okfill' if v == y else 'plain')
    for a, b in EDGES:
        g.edge(a, b).style('ok' if a in path and b in path else 'idle')
    note.set(text=f'直徑 = {ans}')
    s.step('`dist` 的最大值是節點 2 的 3，就是直徑，與範例相同。綠色是對應的路徑 4–3–1–2，共 3 條邊。')
    return s
