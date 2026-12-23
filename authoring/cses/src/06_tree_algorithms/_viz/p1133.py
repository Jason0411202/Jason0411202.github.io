"""1133 Tree Distances II：根移到子節點時，兩側的距離各改變 1。"""
from viz import C, Scene, rooted, tree_pos

EDGES = [(1, 2), (1, 3), (3, 4), (3, 5)]
OUT = [6, 9, 5, 8, 8]
BIG = [(1, 2), (1, 3), (2, 4), (2, 5), (2, 6), (3, 7), (6, 8)]


def _dist(edges, s):
    kids, _ = rooted(edges, s)
    d, order = {s: 0}, [s]
    for v in order:
        for u in kids[v]:
            d[u] = d[v] + 1
            order.append(u)
    return d


def _sizes(edges):
    kids, par = rooted(edges)
    sub = {}

    def dfs(u):
        for v in kids[u]:
            dfs(v)
        sub[u] = 1 + sum(sub[v] for v in kids[u])

    dfs(1)
    return kids, par, sub


def move():
    kids, par, sub = _sizes(BIG)
    n = len(BIG) + 1
    a, b = _dist(BIG, 1), _dist(BIG, 2)
    s = Scene('8 個節點的樹，根從節點 1 移到子節點 2：節點 2 的子樹 5 個節點各近 1，其餘 3 個節點各遠 1，總和由 13 變成 11')
    pos = tree_pos(kids, 1, 70, 40, 92, 82)
    g = s.graph(pos, BIG)
    side = {1: 'right', 2: 'left', 3: 'right', 4: 'left', 5: 'left', 6: 'right', 7: 'right', 8: 'right'}
    tags = {v: g.tag(v, '', side[v], fs=16) for v in g}
    note = s.label(436, 60, '', fs=16, anchor='start')
    calc = s.mono(436, 92, '', fs=17, anchor='start')
    left = s.label(436, 146, '', fs=15, anchor='start', fill=C.G)
    right = s.label(436, 174, '', fs=15, anchor='start', fill=C.O)
    for v in g:
        tags[v].set(text=a[v], fill=C.MUTED)
        g[v].style('plain')
    g[1].style('on')
    note.set(text='節點 1 的距離總和')
    calc.set(text=f'ans[1] = {sum(a.values())}')
    s.step('自訂例子，n = 8。節點旁的數字是它到節點 1 的距離，也就是深度，全部加起來是 0 + 1 + 1 + 2 + 2 + 2 + 2 + 3 = 13。')
    inside = [v for v in g if v == 2 or par[v] == 2 or par.get(par[v]) == 2]
    assert len(inside) == sub[2] == 5
    for v in g:
        up = v in inside
        assert b[v] - a[v] == (-1 if up else 1)
        g[v].style('ok' if up else 'warm')
        tags[v].set(text=f'{a[v]}→{b[v]}', fill=C.G if up else C.O)
    for p, q in BIG:
        g.edge(p, q).style('ok' if p in inside and q in inside else 'warm' if q not in inside else 'on')
    note.set(text='根由 1 移到 2')
    calc.set(text='')
    left.set(text=f'綠：節點 2 的子樹，{sub[2]} 個各近 1')
    right.set(text=f'橙：其餘節點，{n - sub[2]} 個各遠 1')
    s.step('改問節點 2 的答案，節點旁是距離的變化。綠色在節點 2 的子樹內，到節點 1 時要經過 1–2 這條邊，到節點 2 不必，因此各少 1；橙色在子樹外，到節點 2 時要多走這條邊，因此各多 1。')
    for v in g:
        g[v].style('plain')
        tags[v].set(text=b[v], fill=C.MUTED)
    for p, q in BIG:
        g.edge(p, q).style('idle')
    g[2].style('on')
    ans2 = sum(a.values()) + n - 2 * sub[2]
    assert ans2 == sum(b.values()) == 11
    note.set(text='節點 2 的距離總和')
    calc.set(text=f'ans[2] = {ans2}')
    left.set(text=f'13 − {sub[2]} + {n - sub[2]} = {ans2}', fill=C.INK)
    right.set(text='')
    s.step('節點旁換成到節點 2 的距離，總和也是 1 + 0 + 2 + 1 + 1 + 1 + 3 + 2 = 11，與 13 − 5 + 3 相同。因此只要 `ans[1]` 與 `sub[2]` 就能算出 `ans[2]`。')
    assert [b[v] for v in range(1, 9)] == [1, 0, 2, 1, 1, 1, 3, 2]
    return s


def run():
    kids, par, sub = _sizes(EDGES)
    n = len(EDGES) + 1
    dep = _dist(EDGES, 1)
    s = Scene('範例的樹：第一次 DFS 求出子樹大小與節點 1 的答案 6，第二次 DFS 由上往下推出其他節點的答案 9、5、8、8')
    g = s.graph(tree_pos(kids, 1, 60, 36, 92, 84), EDGES)
    side = {1: 'right', 2: 'left', 3: 'right', 4: 'left', 5: 'right'}
    subt = {v: g.tag(v, '', side[v], fs=14, color=C.MUTED) for v in g}
    out = s.arr(372, 78, [''] * n, name='ans', size=50)
    form = s.mono(372, 186, '', fs=16, anchor='start')
    for v in g:
        subt[v].set(text=f'深度 {dep[v]}')
    s.step('範例的樹以節點 1 為根，n = 5。第一次 DFS 由節點 1 往下走，沿路記下每個節點的深度。')
    for v in g:
        subt[v].set(text=f'sub={sub[v]}')
    ans = {1: sum(dep.values())}
    out[1].text(ans[1]).style('warm')
    g[1].style('warm')
    form.set(text='0 + 1 + 1 + 2 + 2 = 6')
    s.step('同一次 DFS 得到兩項結果：深度總和 6 就是 `ans[1]`，以及每個節點的子樹大小 `sub`。')
    order = []

    def dfs(u):
        for v in kids[u]:
            order.append(v)
            dfs(v)

    dfs(1)
    for v in order:
        u = par[v]
        ans[v] = ans[u] + n - 2 * sub[v]
        for w in g:
            g[w].style('warm' if w == v else 'on' if w == u else 'ok' if w in ans else 'plain')
            subt[w].set(fill=C.O if w == v else C.MUTED)
        for p, q in EDGES:
            g.edge(p, q).style('on' if q == v else 'idle')
        for w in ans:
            out[w].text(ans[w]).style('warm' if w == v else 'soft' if w == u else 'ok')
        form.set(text=f'{ans[u]} + {n} − 2×{sub[v]} = {ans[v]}')
        near = f'{sub[v]} 個節點近 1，{n - sub[v]} 個節點遠 1'
        s.step(f'根由 {u} 移到 {v}：{near}，`ans[{v}] = ans[{u}] + n - 2 * sub[{v}]` = {ans[u]} + {n} − 2 × {sub[v]} = {ans[v]}。')
    assert [ans[v] for v in range(1, n + 1)] == OUT
    assert all(ans[v] == sum(_dist(EDGES, v).values()) for v in g)
    for w in g:
        g[w].style('ok')
        out[w].style('ok')
        subt[w].set(fill=C.MUTED)
    for p, q in EDGES:
        g.edge(p, q).style('idle')
    form.set(text='')
    s.step('每個節點的答案都只由父節點的答案推出，輸出 6 9 5 8 8。')
    return s
