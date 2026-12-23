"""2079 Finding a Centroid：往超過一半的子節點移動，走不動的節點就是重心。"""
from viz import C, Scene, rooted, tree_pos

EDGES = [(1, 2), (2, 3), (3, 4), (3, 5)]
OUT = 3
BIG = [(1, 2), (1, 3), (2, 4), (3, 5), (3, 6), (5, 7), (6, 8)]


def _sizes(edges, root=1):
    """回傳 (kids, par, sz)，sz 的算法與 AC 程式的 dfs 相同。"""
    kids, par = rooted(edges, root)
    sz = {}

    def dfs(u):
        sz[u] = 1
        for v in kids[u]:
            dfs(v)
            sz[u] += sz[v]

    dfs(root)
    return kids, par, sz


def _sub(kids, v):
    """v 的子樹內的節點，依 DFS 順序。"""
    out = [v]
    for u in kids[v]:
        out += _sub(kids, u)
    return out


def _walk(edges):
    """AC 程式的移動過程，回傳依序經過的節點。"""
    kids, _, sz = _sizes(edges)
    n, path = len(edges) + 1, [1]
    while True:
        nxt = [v for v in kids[path[-1]] if sz[v] > n // 2]
        assert len(nxt) <= 1
        if not nxt:
            return path
        path.append(nxt[0])


def _centroids(edges):
    """依定義逐一檢查：以 u 為根時每棵子樹都不超過 n // 2。"""
    n = len(edges) + 1
    out = []
    for u in range(1, n + 1):
        kids, _, sz = _sizes(edges, u)
        if all(sz[v] <= n // 2 for v in kids[u]):
            out.append(u)
    return out


def pieces():
    """同一棵樹以 1 為根、以 3 為根，相同的顏色是同一塊。"""
    kids, _, sz = _sizes(BIG)
    n, u = len(BIG) + 1, 3
    up = [v for v in kids if v not in _sub(kids, u)]
    groups = {**{v: 'warm' for v in up}, **{v: 'teal' for v in _sub(kids, 5)}, **{v: 'soft' for v in _sub(kids, 6)}, u: 'on'}
    kids2, _, sz2 = _sizes(BIG, u)
    assert kids2[u] == [1, 5, 6] and sz2[1] == n - sz[u] == len(up) == 3 and (sz2[5], sz2[6]) == (sz[5], sz[6]) == (2, 2)
    s = Scene('8 個節點的樹，左邊以節點 1 為根，右邊改以節點 3 為根：節點 3 往下的兩棵子樹不變，上方的 1、2、4 合成一棵 3 個節點的子樹')
    colors = {'warm': C.O, 'teal': C.T, 'soft': C.V, 'on': C.V}

    def tree(k, root, x, title, notes):
        pos = tree_pos(k, root, x, 78, 84, 62)
        g = s.graph(pos, BIG)
        for v in g:
            g[v].style(groups[v])
        for a, b in BIG:
            if groups[a] == groups[b]:
                g.edge(a, b).style({'warm': 'warm', 'teal': 'teal', 'soft': 'on'}[groups[a]])
        s.label(x + 84, 22, title, fs=17, fw=600)
        for v, side, text in notes:
            dx, dy, anchor = {'down': (0, 38, 'middle'), 'right': (28, 0, 'start')}[side]
            s.label(pos[v][0] + dx, pos[v][1] + dy, text, fs=16, fill=colors[groups[v]], anchor=anchor, fw=600, mono=text.isascii())
        return pos

    pos = tree(kids, 1, 96, '以 1 為根', [(7, 'down', f'sz[5]={sz[5]}'), (8, 'down', f'sz[6]={sz[6]}'), (3, 'right', f'sz[3]={sz[3]}')])
    s.label(pos[2][0] - 34, pos[2][1] - 11, '3 的上方', fs=15, fill=C.O, anchor='end', fw=600)
    s.mono(pos[2][0] - 34, pos[2][1] + 11, f'{n} − {sz[u]} = {n - sz[u]}', fs=16, fill=C.O, anchor='end', fw=600)
    s.line(338, 14, 338, 306, stroke=C.LINE2, dash='5 5')
    tree(kids2, u, 412, '改以 3 為根', [(4, 'down', f'{sz2[1]} 個'), (7, 'down', f'{sz2[5]} 個'), (8, 'down', f'{sz2[6]} 個')])
    return s


def half():
    """上圖的 8 個節點排成一列：3 的子樹超過一半，其餘就不到一半。"""
    kids, _, sz = _sizes(BIG)
    n, v = len(BIG) + 1, 3
    inside = _sub(kids, v)
    rest = [u for u in kids if u not in inside]
    assert v in kids[1] and len(inside) == sz[v] == 5 > n // 2 and len(rest) == n - sz[v] == 3 and set(rest) == {1, 2, 4}
    s = Scene('8 個節點排成一列，節點 3 的子樹占 5 個，超過正中間的虛線；其餘的節點 1、2、4 只剩 3 個，不到一半')
    a = s.arr(60, 52, inside + rest, size=52, gap=8, index=False)
    a.style(1, len(inside), 'soft')
    a.style(len(inside) + 1, n, 'warm')
    mid = (a.cx(n // 2) + a.cx(n // 2 + 1)) / 2
    s.line(mid, 34, mid, 122, stroke=C.R, sw=2, dash='6 5')
    s.label(mid, 20, '正中間，左右各 4 個', fs=15, fill=C.R)
    a.brace(1, len(inside), f'3 的子樹：{len(inside)} 個，超過一半', dy=16, color=C.V, fs=16)
    a.brace(len(inside) + 1, n, f'其餘：{len(rest)} 個，不到一半', dy=16, color=C.O, fs=16)
    return s


def two():
    """鏈 1–2–3–4 有兩個重心，程式停在較靠近根的 2。"""
    edges = [(1, 2), (2, 3), (3, 4)]
    kids, _, sz = _sizes(edges)
    assert _centroids(edges) == [2, 3] and _walk(edges) == [1, 2] and sz[3] == 2 == (len(edges) + 1) // 2
    s = Scene('1–2–3–4 這條鏈的重心是節點 2 與節點 3，中間的邊把 4 個節點分成各 2 個的兩半，程式停在節點 2')
    pos = {v: (90 + 130 * (v - 1), 74) for v in range(1, 5)}
    g = s.graph(pos, edges, r=21)
    g[2].style('okfill')
    g[3].style('ok')
    s.label(pos[1][0], 30, '根', fs=15, fill=C.MUTED)
    s.label(pos[2][0], 30, '重心，程式停在這裡', fs=15, fill=C.G, fw=600)
    s.label(pos[3][0], 30, '重心', fs=15, fill=C.G, fw=600)
    mid = (pos[2][0] + pos[3][0]) / 2
    s.line(mid, 50, mid, 186, stroke=C.R, sw=2, dash='6 5')
    for v in pos:
        s.mono(pos[v][0], 118, f'sz={sz[v]}', fs=16, fill=C.INK if v == 3 else C.MUTED, fw=600)
    for a, b in ((1, 2), (3, 4)):
        s.brace(pos[a][0] - 30, pos[b][0] + 30, 144, '2 個節點', fs=16)
    return s


def run():
    kids, par, sz = _sizes(EDGES)
    n = len(EDGES) + 1
    limit = n // 2
    assert [sz[v] for v in range(1, n + 1)] == [5, 4, 3, 1, 1] and limit == 2
    s = Scene('範例的樹從節點 1 出發，依序移動到節點 2 與節點 3；以節點 3 為根時三棵子樹是 2、1、1 個節點，都不超過 2')
    g = s.graph(tree_pos(kids, 1, 74, 36, 104, 76), EDGES)
    side = {1: 'right', 2: 'right', 3: 'right', 4: 'left', 5: 'right'}
    tags = {v: g.tag(v, f'sz={sz[v]}', side[v], fs=16, color=C.INK) for v in g}
    x0, w, h, gap, ys = 400, 42, 38, 6, (74, 130, 186)
    xm = x0 + limit * (w + gap) - gap / 2
    s.line(xm, 52, xm, 230, stroke=C.R, sw=2, dash='6 5')
    s.label(xm, 34, f'上限 ⌊{n}/2⌋ = {limit}', fs=16, fill=C.R, fw=600)
    heads = [s.label(x0 - 14, y + h / 2, '', fs=16, anchor='end') for y in ys]
    vu, vn = s.var(366, 250, 'u', '', w=44, style='idle'), s.var(500, 250, 'next', '', w=44, style='idle')
    empty = s.label(x0, ys[0] + h / 2, '', fs=15, fill=C.MUTED, anchor='start')
    cells = {v: s.cell(x0, ys[1], w, h, v, 'plain', fs=18).hide() for v in g}

    def lay(u):
        """列出改以 u 為根時的每棵子樹：第一列是上方，接著是各個子節點，一格是一個節點。"""
        down = _sub(kids, u)
        rows = [('上方', [v for v in range(1, n + 1) if v not in down])] + [(f'子節點 {v}', _sub(kids, v)) for v in kids[u]]
        for i, head in enumerate(heads):
            head.set(text=rows[i][0] if i < len(rows) else '')
        for i, (_, vs) in enumerate(rows):
            for k, v in enumerate(vs):
                cells[v].move(x0 + k * (w + gap), ys[i]).style('bad' if k >= limit else 'warm' if i == 0 else 'soft').show()
        empty.set(text='' if rows[0][1] else '沒有節點')
        cells[u].hide()
        return rows

    def at(u):
        for v in g:
            g[v].style('on' if v == u else 'warm' if v not in _sub(kids, u) else 'plain')
            tags[v].set(fill=C.R if v in kids[u] and sz[v] > limit else C.MUTED)
        nxt = max([v for v in kids[u] if sz[v] > limit], default=0)
        vu.set(u, 'on')
        vn.set(nxt, 'bad' if nxt else 'dim')
        return lay(u)

    s.step('範例的樹以節點 1 為根，節點旁是子樹大小 `sz`。n = 5，每棵子樹最多只能有 ⌊5/2⌋ = 2 個節點，也就是右邊的虛線。')
    path = _walk(EDGES)
    assert path == [1, 2, 3] and _centroids(EDGES) == [3] and path[-1] == OUT
    caps = {1: '從節點 1 出發，右邊是以節點 1 為根時的子樹，一格是一個節點。子節點 2 的 `sz[2]` = 4 超過 2，`next` 記為 2，下一步往節點 2 移動。',
            2: '移動到節點 2，上方是 5 − 4 = 1 個節點。子節點 3 的 `sz[3]` = 3 仍然超過 2，`next` 記為 3，下一步往節點 3 移動。',
            3: '移動到節點 3，上方是 5 − 3 = 2 個節點。子節點的 `sz[4]` = 1、`sz[5]` = 1 都沒有超過 2，`next` 仍是 0，停在這裡。'}
    for i, u in enumerate(path):
        if i:
            g.edge(path[i - 1], u).style('on')
            g[path[i - 1]].style('soft')
            g[u].style('on')
            s.phase(700)
            g.edge(path[i - 1], u).style('idle')
        rows = at(u)
        assert len(rows[0][1]) == n - sz[u] and [len(vs) for _, vs in rows[1:]] == [sz[v] for v in kids[u]]
        s.step(caps[u])
    assert [sorted(vs) for _, vs in rows] == [[1, 2], [4], [5]]
    for v in g:
        g[v].style('okfill' if v == OUT else 'ok')
        cells[v].style('ok')
    vu.set(style='okfill')
    for a, b in EDGES:
        if OUT not in (a, b):
            g.edge(a, b).style('ok')
    s.step('以節點 3 為根時，三棵子樹是 {1, 2}、{4}、{5}，大小 2、1、1 都不超過 2，所以節點 3 是重心，輸出 3，與範例相同。')
    return s
