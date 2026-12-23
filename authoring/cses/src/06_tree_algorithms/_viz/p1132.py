"""1132 Tree Distances I：每個節點的最遠距離等於到直徑兩端的較大值。"""
from viz import C, Scene, rooted, tree_pos

EDGES = [(1, 2), (1, 3), (3, 4), (3, 5)]
OUT = [2, 3, 2, 3, 3]


def _bfs(edges, s):
    """與 AC 程式相同的 BFS，鄰居依輸入順序走訪，回傳 (距離, 依距離分組的節點, 父節點)。"""
    adj = {}
    for a, b in edges:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    dist, par, q = {s: 0}, {s: None}, [s]
    for u in q:
        for v in adj[u]:
            if v not in dist:
                dist[v], par[v] = dist[u] + 1, u
                q.append(v)
    layers = [[v for v in q if dist[v] == d] for d in range(max(dist.values()) + 1)]
    return dist, layers, par


def _path(edges, a, b):
    """a 到 b 依序經過的節點。"""
    par, out = _bfs(edges, b)[2], [a]
    while out[-1] != b:
        out.append(par[out[-1]])
    return out


def ends():
    """自訂的樹：v 不會比直徑的端點離 u 更遠。w、v 在右側，w2、v2 是左側的情況。"""
    line = ['a', 'w2', 'p2', 'c', 'p4', 'w', 'p6', 'p7', 'b']
    edges = list(zip(line, line[1:])) + [('c', 'u1'), ('u1', 'u'), ('w', 'v1'), ('v1', 'v'), ('w2', 'v2')]
    P = lambda a, b: _path(edges, a, b)
    L = lambda a, b: len(P(a, b)) - 1
    far = {v: max(_bfs(edges, v)[0].values()) for e in edges for v in e}
    assert L('a', 'b') == max(far.values()) == 8
    s = Scene('自訂的樹，a 到 b 是長度 8 的直徑：u 到任意節點 v 的距離，不超過 u 到 a 的 5 與 u 到 b 的 7 兩者的較大值')
    dx, dy, x0, y0 = 60, 50, 92, 126
    pos = {v: (x0 + dx * k, y0) for k, v in enumerate(line)}
    for top, base, k in (('u1', 'c', 1), ('u', 'c', 2), ('v1', 'w', 1), ('v', 'w', 2), ('v2', 'w2', 1)):
        pos[top] = (pos[base][0], y0 - dy * k)
    g = s.graph(pos, edges, r=17, names={v: v if len(v) == 1 else '' for v in pos})
    tags = {v: g.tag(v, '', 'down' if v in line else 'right', fs=16, color=C.MUTED) for v in pos}
    names = {k: s.label(x, y, t, fs=15, fill=c, anchor=a, fw=600).hide() for k, x, y, t, c, a in (
        ('wv', pos['w'][0] + 28, y0 - 50, 'w 到 v', C.V, 'start'), ('wb', (pos['w'][0] + pos['b'][0]) / 2, y0 + 32, 'w 到 b', C.O, 'middle'),
        ('wv2', pos['w2'][0] + 28, y0 - 32, 'w 到 v', C.V, 'start'), ('wa', pos['a'][0] + 26, y0 + 32, 'w 到 a', C.O, 'middle'))}
    rows = []
    for y in (y0 + 62, y0 + 106):
        rows.append((s.label(x0 - 12, y + 16, '', fs=16, anchor='end'), s.cell(x0, y, dx, 32, '', 'teal', fs=17, rx=4),
                     s.cell(x0 + dx, y, dx, 32, '', 'warm', fs=17, rx=4), s.mono(x0 + dx * 2 + 12, y + 16, '', fs=17, anchor='start', fw=700)))
        for c in rows[-1][1:3]:
            c.hide()

    def put(row, name, first, second=None):
        """把一條路徑拉直成橫條：first、second 是 (邊數, 樣式)，長度與上圖的邊相同。"""
        head, a, b, total = row
        head.set(text=name)
        a.resize(w=dx * first[0]).text(first[0]).style(first[1]).show()
        if second:
            b.move(x=x0 + dx * first[0]).resize(w=dx * second[0]).text(second[0]).style(second[1]).show()
        else:
            b.hide()
        size = first[0] + (second[0] if second else 0)
        total.set(text=f'= {size}' if second else '', x=x0 + dx * size + 12)

    def paint(*parts):
        for a, b in edges:
            g.edge(a, b).style('idle')
        for v in g:
            g[v].style('plain')
        for vs, st in parts:
            for a, b in zip(vs, vs[1:]):
                g.edge(a, b).style(st)

    def only(*keys):
        for k in names:
            names[k].show() if k in keys else names[k].hide()

    paint((P('a', 'b'), 'ink'))
    g['u'].style('on')
    g['v'].style('soft')
    s.step('自訂例子：橫線 a 到 b 是一條直徑，長度 8。u 從節點 c 接上直徑。任取另一個節點 v，v 從節點 w 接上直徑。目標是說明 u 到 v 不會比 u 到 b 長。')
    aw, wb, wv = L('a', 'w'), L('w', 'b'), L('w', 'v')
    assert (aw, wb, wv) == (5, 3, 2)
    paint((P('a', 'w'), 'teal'), (P('w', 'b'), 'warm'), (P('w', 'v'), 'on'))
    g['v'].style('soft')
    only('wv', 'wb')
    put(rows[0], 'a 到 b', (aw, 'teal'), (wb, 'warm'))
    put(rows[1], 'a 到 v', (aw, 'teal'), (wv, 'soft'))
    s.step('先從 a 出發：到 b 與到 v 都先走青色的 5 條邊到達 w，下方的橫條是拉直的路徑。a 到 v 不會比直徑 a 到 b 長，扣掉共用的青色，紫色就不會比橙色長。')
    uw = L('u', 'w')
    assert (uw, L('u', 'b'), L('u', 'v')) == (4, 7, 6)
    paint((P('u', 'w'), 'teal'), (P('w', 'b'), 'warm'), (P('w', 'v'), 'on'))
    g['u'].style('on')
    g['v'].style('soft')
    put(rows[0], 'u 到 b', (uw, 'teal'), (wb, 'warm'))
    put(rows[1], 'u 到 v', (uw, 'teal'), (wv, 'soft'))
    s.step('改從 u 出發：到 b 與到 v 都先走青色的 4 條邊到達 w，剩下的仍然是橙色與紫色。紫色不會比橙色長，所以 u 到 v 不會比 u 到 b 長。')
    uw2, wa, wv2 = L('u', 'w2'), L('w2', 'a'), L('w2', 'v2')
    assert (uw2, wa, wv2) == (4, 1, 1) and L('u', 'a') == L('u', 'v2') == 5
    for v, t in (('w', ''), ('v', ''), ('w2', 'w'), ('v2', 'v')):
        g[v].text(t)
    paint((P('u', 'w2'), 'teal'), (P('w2', 'a'), 'warm'), (P('w2', 'v2'), 'on'))
    g['u'].style('on')
    g['v2'].style('soft')
    only('wv2', 'wa')
    put(rows[0], 'u 到 a', (uw2, 'teal'), (wa, 'warm'))
    put(rows[1], 'u 到 v', (uw2, 'teal'), (wv2, 'soft'))
    s.step('改取左側的節點當作 v，w 也跟著換到左側。左右對調後理由相同：紫色不會比橙色的 w 到 a 長，所以 u 到 v 不會比 u 到 a 長，這裡兩者都是 5。')
    du = _bfs(edges, 'u')[0]
    assert (du['a'], du['b']) == (5, 7) and max(du.values()) == 7
    for v in ('w2', 'v2', 'c'):
        g[v].text('')
    only()
    paint((P('u', 'b'), 'ok'))
    g['u'].style('on')
    g['b'].style('okfill')
    g['a'].style('soft')
    for v in tags:
        tags[v].set(text=du[v] if v != 'u' else '', fill=C.G if v == 'b' else C.V if v == 'a' else C.MUTED)
    put(rows[0], 'u 到 a', (du['a'], 'soft'))
    put(rows[1], 'u 到 b', (du['b'], 'okfill'))
    s.step('節點旁的數字是與 u 的距離。不論 v 是哪個節點，都不會超過 u 到 a 的 5 與 u 到 b 的 7 之中較大的一個，所以 u 的最遠距離是 7。')
    return s


def run():
    n = len(EDGES) + 1
    kids, _ = rooted(EDGES)
    s = Scene('範例的三次 BFS：第一次找出 a = 4，第二次找出 b = 2，第三次之後每個節點取到 a 與到 b 的較大值，得到 2 3 2 3 3')
    g = s.graph(tree_pos(kids, 1, 60, 40, 92, 84), EDGES)
    side = {1: 'right', 2: 'left', 3: 'right', 4: 'left', 5: 'right'}
    tags = {v: g.tag(v, '', side[v], fs=17, color=C.MUTED) for v in g}
    t = s.table(330, 26, [[''] * n for _ in range(4)], w=46, h=40, gap=6, rows=['d1', 'da', 'db', '答案'], cols=range(1, n + 1),
                corner='節點', fs=18, headfs=15)
    D1, DA, DB, ANS = 1, 2, 3, 4

    def bfs(start, row, animate=True):
        """一次 BFS，結果填入表格的第 row 列；逐層擴散的過程放在中間畫面。"""
        dist, layers, par = _bfs(EDGES, start)
        for v in g:
            tags[v].set(text='', fill=C.MUTED)
        for a, b in EDGES:
            g.edge(a, b).style('idle')
        for d, layer in enumerate(layers):
            for v in g:
                g[v].style('on' if v in layer else 'soft' if dist[v] < d else 'plain')
            for v in layer:
                tags[v].set(text=d, fill=C.O)
                t[row, v].text(d).style('warm')
                if par[v]:
                    g.edge(par[v], v).style('on')
            if animate and d < len(layers) - 1:
                s.phase(650)
        for v in g:
            g[v].style('on' if v == start else 'soft')
        return [dist[v] for v in range(1, n + 1)]

    def clear():
        for v in g:
            g[v].style('plain')
        for a, b in EDGES:
            g.edge(a, b).style('idle')

    def mark(v, text):
        return s.mono(g.pos[v][0], g.pos[v][1] + 34, text, fs=17, fill=C.G, fw=700)

    ma, mb = mark(4, 'a').hide(), mark(2, 'b').hide()
    d1 = bfs(1, D1, animate=False)
    s.step('第一次 BFS 從節點 1 出發，求出每個節點與節點 1 的距離。節點旁的數字就是距離，同時填入右邊的 `d1`。')
    a = d1.index(max(d1)) + 1
    assert a == 4 and [i for i, v in enumerate(d1, 1) if v == max(d1)] == [4, 5]
    clear()
    ma.show()
    g[a].style('okfill')
    for v in g:
        t[D1, v].style('okfill' if v == a else 'ok' if d1[v - 1] == max(d1) else 'plain')
        tags[v].set(fill=C.G if d1[v - 1] == max(d1) else C.MUTED)
    s.step('`d1` 的最大值是 2，節點 4 與 5 一樣遠，取編號較小的 4 當作 a。a 是某一條直徑的端點。')
    for v in g:
        t[D1, v].style('dim')
    da = bfs(a, DA)
    s.step('第二次 BFS 從 a = 4 出發，求出每個節點到 a 的距離，填入 `da`。')
    b = da.index(max(da)) + 1
    path = _path(EDGES, a, b)
    assert b == 2 and path == [4, 3, 1, 2] and max(da) == len(path) - 1 == 3
    clear()
    mb.show()
    for v in g:
        g[v].style('okfill' if v in (a, b) else 'ok' if v in path else 'plain')
        t[DA, v].style('okfill' if v == b else 'plain')
        tags[v].set(fill=C.G if v == b else C.MUTED)
    for p, q in zip(path, path[1:]):
        g.edge(p, q).style('ok')
    s.step('`da` 的最大值是節點 2 的 3，所以 b = 2。綠色的路徑 4–3–1–2 就是一條直徑，長度是 3。')
    for v in g:
        t[DA, v].style('plain')
    db = bfs(b, DB)
    s.step('第三次 BFS 從 b = 2 出發，求出每個節點到 b 的距離，填入 `db`。')
    caps = ['節點 1 到 a 的距離是 2，到 b 的距離是 1，取較大值，答案是 2。圖上的 a、b 旁邊是這兩個距離。',
            '節點 2 就是 b，到 b 的距離是 0；到 a 的距離是 3，所以答案是 3。',
            '節點 3 到 a 的距離是 1，到 b 的距離是 2，取較大值，答案是 2。',
            '節點 4 就是 a，到 a 的距離是 0；到 b 的距離是 3，所以答案是 3。',
            '節點 5 到 a 的距離是 2，到 b 的距離是 3，取較大值，答案是 3。輸出 2 3 2 3 3，與範例相同。']
    ans = []
    for v in range(1, n + 1):
        x, y = da[v - 1], db[v - 1]
        best = max(x, y)
        ans.append(best)
        assert x != y and best == max(_bfs(EDGES, v)[0].values())
        clear()
        end, other = (a, b) if x > y else (b, a)
        route = _path(EDGES, v, end)
        for p, q in zip(route, route[1:]):
            g.edge(p, q).style('ok')
        g[end].style('okfill')
        g[v].style('on')
        for u in g:
            tags[u].set(text='')
        tags[a].set(text=x, fill=C.G if x > y else C.MUTED)
        tags[b].set(text=y, fill=C.G if y > x else C.MUTED)
        for u in range(1, n + 1):
            for r in (DA, DB):
                t[r, u].style('plain')
            if u < v:
                t[ANS, u].style('ok')
        t[DA, v].style('ok' if x > y else 'soft')
        t[DB, v].style('ok' if y > x else 'soft')
        t[ANS, v].text(best).style('okfill')
        s.step(caps[v - 1])
    assert ans == OUT and da == [2, 3, 1, 0, 2] and db == [1, 0, 2, 3, 3]
    return s
