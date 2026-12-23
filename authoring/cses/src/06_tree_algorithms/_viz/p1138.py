"""1138 Path Queries：一個值影響整棵子樹的答案，子樹加值變成區間加值，再以差分記錄。"""
from viz import C, Scene, rooted, tree_pos

EDGES = [(1, 2), (1, 3), (3, 4), (3, 5)]
VAL = [4, 2, 5, 2, 1]
QUERY = [(2, 4), (1, 3, 2), (2, 4)]
OUT = [11, 8]
SIDE = {1: 'right', 2: 'down', 3: 'right', 4: 'down', 5: 'down'}


def _number(kids):
    """與 AC 程式相同的 dfs，回傳 tin 與 tout。"""
    tin, tout, count = {}, {}, [0]

    def dfs(v):
        count[0] += 1
        tin[v] = count[0]
        for u in kids[v]:
            dfs(u)
        tout[v] = count[0]

    dfs(1)
    return tin, tout


def _sub(kids, v):
    return [v] + [w for u in kids[v] for w in _sub(kids, u)]


def _way(par, v):
    """根到 v 的路徑，由上往下。"""
    return ([] if par[v] == 0 else _way(par, par[v])) + [v]


def affect():
    kids, par = rooted(EDGES)
    v, x = QUERY[1][1:]
    val = [0] + VAL
    d = x - val[v]
    mine = _sub(kids, v)
    assert (v, val[v], x, d) == (3, 5, 2, -3) and sorted(mine) == [3, 4, 5]
    s = Scene('範例中每個節點的答案寫成根到該節點的值相加，節點 3 的值 5 只出現在節點 3、4、5 的答案，改成 2 之後三者都減 3')
    g = s.graph(tree_pos(kids, 1, 30, 48, 104, 78), EDGES)
    for u in g:
        g.tag(u, f'值 {val[u]}', SIDE[u], fs=15, color=C.O if u == v else C.INK3)
        g[u].style('tealfill' if u in mine else 'plain')
    for p, q in EDGES:
        g.edge(p, q).style('teal' if p in mine else 'idle')
    x0, w, step, h = 386, 40, 62, 32
    eq = x0 + 3 * step
    s.label(x0 - 30, 12, '節點', fs=14, fill=C.MUTED)
    s.label(x0 + step + w / 2, 12, '根到節點的值', fs=14, fill=C.MUTED)
    s.label(eq + 24, 12, '答案', fs=14, fill=C.MUTED)
    s.label(eq + 112, 12, f'{val[v]} 改成 {x}', fs=14, fill=C.O, fw=600)
    for k, u in enumerate(sorted(g)):
        y = 30 + 43 * k
        way = _way(par, u)
        hit = v in way
        assert hit == (u in mine)
        s.cell(x0 - 46, y, h, h, u, 'tealfill' if u in mine else 'plain', 16, 16)
        for i, t in enumerate(way):
            if i:
                s.mono(x0 + i * step - 11, y + h / 2, '+', fs=15, fill=C.MUTED)
            s.cell(x0 + i * step, y, w, h, val[t], 'warm' if t == v else 'idle', 17)
        old = sum(val[t] for t in way)
        s.mono(eq - 11, y + h / 2, '=', fs=15, fill=C.MUTED)
        s.cell(eq, y, 48, h, old, 'idle', 17)
        if hit:
            s.arrow(eq + 54, y + h / 2, eq + 84, y + h / 2, stroke=C.O)
            s.mono(eq + 68, y + 4, d, fs=13, fill=C.O, fw=700)
        s.cell(eq + 88, y, 48, h, old + (d if hit else 0), 'warm' if hit else 'dim', 17)
    return s


def run():
    kids, par = rooted(EDGES)
    tin, tout = _number(kids)
    n = len(tin)
    assert all(tin[v] == v for v in tin) and [tout[v] for v in sorted(tout)] == [5, 2, 5, 4, 5]
    val, d, now, out = [0] + VAL, [0] * (n + 2), [0] * (n + 1), []
    s = Scene('範例依序把五個節點的值加到子樹的區間，差分成為 4、2、3、2、-1；查詢節點 4 得到 11，節點 3 改成 2 之後得到 8')
    g = s.graph(tree_pos(kids, 1, 40, 34, 108, 86), EDGES)
    tags = {v: g.tag(v, f'值 {val[v]}', SIDE[v], fs=15, color=C.INK3) for v in g}
    x0 = 378
    s.label(x0 - 14, 18, '詢問', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 14, 60, '輸出', fs=14, fill=C.MUTED, anchor='end')
    ask, ans = [], []
    for k, q in enumerate(QUERY):
        ask.append(s.cell(x0 + 88 * k, 0, 78, 36, ' '.join(map(str, q)), 'plain', 17))
        ans.append(s.cell(x0 + 88 * k, 44, 78, 32, '', 'plain', 17))
    a = s.arr(x0, 122, now[1:], size=46, gap=6, fs=18, h=38, index=False)
    b = s.arr(x0, 172, d[1:n + 1], size=46, gap=6, fs=18, h=38, index=False)
    s.label(x0 - 14, 107, '位置', fs=13, fill=C.MUTED, anchor='end')
    s.label(x0 - 14, a[1].cy, '答案', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 14, b[1].cy, '差分', fs=14, fill=C.MUTED, anchor='end')
    for i in range(1, n + 1):
        s.mono(a.cx(i), 107, i, fs=13, fill=C.MUTED)
    over = a.cx(n) + 52
    s.mono(over, 107, n + 1, fs=13, fill=C.FAINT)
    s.cell(over - 23, 172, 46, 38, '', 'dim', 14)
    skip = s.label(over, b[1].cy, '略過', fs=14, fill=C.MUTED).hide()
    plus = s.mono(b.cx(1), 226, '', fs=15, fill=C.O, fw=700).hide()
    minus = s.mono(b.cx(1), 226, '', fs=15, fill=C.O, fw=700).hide()
    call = s.mono(x0, 254, '', fs=15, fill=C.INK3, anchor='start', fw=600)
    extra = []

    def begin(k=None):
        for q in extra:
            q.hide()
        extra.clear()
        for i, q in enumerate(ask):
            q.style('on' if i == k else 'plain')
        for v in g:
            g[v].style('plain')
            tags[v].set(fill=C.INK3)
        for p, q in EDGES:
            g.edge(p, q).style('idle')
        a.style(1, n, 'idle')
        b.style(1, n, 'idle')
        for q in (plus, minus, skip):
            q.hide()
        call.set(text='')

    def add(v, x):
        """rangeAdd(tin[v], tout[v], x)：子樹與區間同色，差分只改兩端。"""
        l, r = tin[v], tout[v]
        mine = _sub(kids, v)
        assert sorted(tin[u] for u in mine) == list(range(l, r + 1))
        for u in mine:
            g[u].style('tealfill')
        for p, q in EDGES:
            g.edge(p, q).style('teal' if p in mine else 'idle')
        a.style(l, r, 'tealfill')
        call.set(text=f'rangeAdd({l}, {r}, {x})')
        s.phase(800)
        d[l] += x
        b[l].text(d[l]).style('warm')
        plus.set(text=f'{x:+d}', x=b.cx(l)).show()
        if r + 1 <= n:
            d[r + 1] -= x
            b[r + 1].text(d[r + 1]).style('warm')
        else:
            skip.show()
        minus.set(text=f'{-x:+d}', x=b.cx(r + 1) if r < n else over, fill=C.O if r < n else C.MUTED).show()
        for i in range(1, n + 1):
            now[i] += x if l <= i <= r else 0
            a[i].text(now[i])
            assert now[i] == sum(d[1:i + 1])

    def query(k):
        v = QUERY[k][1]
        begin(k)
        way = _way(par, v)
        for u in way:
            g[u].style('on' if u == v else 'pale')
        for p, q in EDGES:
            g.edge(p, q).style('on' if p in way and q in way else 'idle')
        s.phase(700)
        b.style(1, tin[v], 'soft')
        res = sum(d[1:tin[v] + 1])
        assert res == now[tin[v]] == sum(val[u] for u in way)
        extra.append(b.brace(1, tin[v], f'query({tin[v]}) = {res}', color=C.V, fs=15, mono=True))
        a[tin[v]].style('ok')
        ans[k].text(res).style('ok')
        out.append(res)
        return res, ' + '.join(map(str, d[1:tin[v] + 1])), ' + '.join(str(val[u]) for u in way)

    s.step('範例的新編號與原編號相同，位置 `tin[v]` 放節點 v 的答案，一開始都是 0。差分的每一格是正上方的答案減去前一格的答案，程式只把差分存進 BIT，答案供對照。')
    caps = {1: '節點 1 的值 4 要加到它的子樹，也就是青色的位置 1 到 5。差分的位置 1 加 4；另一端是位置 6，超出 n = 5，直接略過。',
            2: '節點 2 的值 2 只加到位置 2。差分的位置 2 加 2，下一格的位置 3 減 2，兩者抵銷，所以位置 3 到 5 的答案維持 4。',
            3: '節點 3 的值 5 加到位置 3 到 5。差分的位置 3 變成 -2 + 5 = 3，另一端又是位置 6，略過。青色的三個答案都多了 5。',
            4: '節點 4 的值 2 只加到位置 4。差分的位置 4 加 2，下一格的位置 5 減 2，所以位置 5 的答案維持 9。',
            5: '節點 5 的值 1 只加到位置 5，差分的位置 5 變成 -2 + 1 = -1。五個值都加完，每一格答案就是根到該節點的總和。'}
    want = {1: [4, 4, 4, 4, 4], 2: [4, 6, 4, 4, 4], 3: [4, 6, 9, 9, 9], 4: [4, 6, 9, 11, 9], 5: [4, 6, 9, 11, 10]}
    for v in range(1, n + 1):
        begin()
        tags[v].set(fill=C.O)
        add(v, val[v])
        assert now[1:] == want[v]
        s.step(caps[v])
    assert d[1:n + 1] == [4, 2, 3, 2, -1]
    res, parts, path = query(0)
    s.step(f'詢問 `2 4`：差分的前 `tin[4]` = 4 格相加，{parts} = {res}，就是位置 4 的答案，輸出 {res}。沿著樹上的紫色路徑相加也是 {path} = {res}。')
    _, v, x = QUERY[1]
    begin(1)
    old, val[v] = val[v], x
    tags[v].set(text=f'值 {x}', fill=C.O)
    add(v, x - old)
    assert now[1:] == [4, 6, 6, 8, 7] and d[1:n + 1] == [4, 2, 0, 2, -1]
    s.step(f'詢問 `1 3 2`：節點 3 的值由 {old} 改成 {x}，差值是 {x} - {old} = {x - old}。子樹的位置 3 到 5 都加上 {x - old}，差分只有位置 3 改變，變成 3 - 3 = 0。')
    res, parts, path = query(2)
    assert out == OUT
    s.step(f'詢問 `2 4`：差分的前 4 格現在是 {parts} = {res}，輸出 {res}。路徑上的值也是 {path} = {res}。')
    return s
