"""1699 Flight Route Requests：每個連通塊沒有環就串成鏈（s - 1 條），有環就接成大環（s 條）。"""
from itertools import combinations, product

from viz import C, Dsu, Scene

N = 4
REQ = [(1, 2), (2, 3), (2, 4), (3, 1), (3, 4)]
OUT = 4
# 自訂的城市 5 到 9：5、6、7、8 沒有環，9 沒有任何請求
MORE = [(5, 6), (5, 7), (6, 7), (7, 8)]


def _solve(n, req):
    """與 AC 程式相同，回傳 (答案, 連通塊, 移除的順序, 沒被移除的點)。"""
    d, indeg = Dsu(range(1, n + 1)), {v: 0 for v in range(1, n + 1)}
    for a, b in req:
        indeg[b] += 1
        d.unite(a, b)
    q = [v for v in indeg if indeg[v] == 0]
    for u in q:
        for a, b in req:
            if a == u:
                indeg[b] -= 1
                if indeg[b] == 0:
                    q.append(b)
    left = [v for v in indeg if v not in q]
    cyclic = {d.find(v) for v in left}
    groups = d.groups()
    return n - len(groups) + len(cyclic), groups, q, left


def _ok(n, routes, req):
    """routes 能不能滿足每一項請求。"""
    def reach(a):
        seen, todo = {a}, [a]
        for u in todo:
            for x, y in routes:
                if x == u and y not in seen:
                    seen.add(y)
                    todo.append(y)
        return seen
    far = {a: reach(a) for a in range(1, n + 1)}
    return all(b in far[a] for a, b in req)


def _fewest(n, req):
    """由少到多枚舉航線，找出最少的條數。"""
    every = [(a, b) for a, b in product(range(1, n + 1), repeat=2) if a != b]
    for k in range(n + 1):
        if any(_ok(n, pick, req) for pick in combinations(every, k)):
            return k


ANS, _, ORDER, LEFT = _solve(N, REQ)
assert ANS == OUT == _fewest(N, REQ) and ORDER == [] and LEFT == [1, 2, 3, 4]


def _dashed(g, edges):
    for a, b in edges:
        g.edge(a, b).path.set(dash='6 5')


def least():
    """範例的四座城市：2 條連不起來，3 條沒有環，4 條才能滿足全部請求。"""
    s = Scene('範例的四座城市。2 條航線時城市 4 沒有連上；3 條航線時沒有環，從 3 回不到 1；4 條航線 1 到 2、2 到 3、2 到 4、3 到 1 滿足全部五項請求')
    rows = [
        ('2 條航線', [(1, 2), (2, 3)], '城市 4 沒有連上', [4], False),
        ('3 條航線', [(1, 2), (2, 3), (2, 4)], '沒有環，從 3 回不到 1', [], False),
        ('4 條航線', [(1, 2), (2, 3), (2, 4), (3, 1)], '五項請求都能通行', [], True),
    ]
    for k, (title, routes, note, lone, good) in enumerate(rows):
        x = 40 + k * 240
        assert _ok(N, routes, REQ) == good
        s.label(x + 74, 10, title, fs=17, fw=700)
        pos = {1: (x, 66), 2: (x + 148, 66), 3: (x, 186), 4: (x + 148, 186)}
        g = s.graph(pos, routes, directed=True, r=20, fs=18, edge='on')
        for v in lone:
            g[v].style('bad')
        if k == 1:
            g.link(3, 1, style='bad', dash='6 5')
            s.mark(x, 126, False, r=10)
        s.label(x + 74, 236, note, fs=15, fw=600, fill=C.G if good else C.R)
    return s


def two():
    """兩種連通塊的做法：沒有環時依拓撲順序串成鏈，有環時接成一個大環。"""
    chain, req = [2, 1, 4, 3], [(2, 1), (2, 4), (1, 3), (4, 3)]
    ring = [1, 2, 3, 4]
    links = list(zip(chain, chain[1:]))
    loop = list(zip(ring, ring[1:] + ring[:1]))
    assert _solve(4, req)[0] == len(links) == _fewest(4, req) and _ok(4, links, req)
    assert all(chain.index(a) < chain.index(b) for a, b in req) and _ok(4, loop, REQ) and len(loop) == OUT
    s = Scene('左邊沒有環，依拓撲順序 2、1、4、3 串成一條鏈，用 3 條航線；右邊是範例，請求中有環，把 1、2、3、4 接成一個大環，用 4 條航線')
    s.label(180, 12, '沒有環：依拓撲順序串成一條鏈', fs=16, fw=700)
    s.label(560, 12, '有環：接成一個大環', fs=16, fw=700)
    pos = {v: (48 + k * 88, 150) for k, v in enumerate(chain)}
    g = s.graph(pos, [], directed=True, r=20, fs=18)
    for a, b in req:
        g.link(a, b, bend=46 if chain.index(b) - chain.index(a) == 1 else 84, style='idle')
    for a, b in links:
        g.link(a, b, style='on', dash=None)
    s.label(180, 214, '4 座城市，3 條航線', fs=16, fw=600, fill=C.G)
    pos = {1: (486, 70), 2: (634, 70), 3: (634, 186), 4: (486, 186)}
    g = s.graph(pos, [], directed=True, r=20, fs=18)
    for a, b in REQ:
        g.link(a, b, style='idle')
    for a, b in loop:
        g.link(a, b, bend=34, style='on', dash=None)
    s.label(560, 240, '4 座城市，4 條航線', fs=16, fw=600, fill=C.G)
    x = 40
    s.line(x, 262, x + 34, 262, stroke=C.LINE2, sw=2, dash='6 5')
    s.label(x + 42, 262, '請求', fs=14, fill=C.INK3, anchor='start')
    s.line(x + 96, 262, x + 130, 262, stroke=C.V, sw=2.6)
    s.label(x + 138, 262, '建立的航線', fs=14, fill=C.INK3, anchor='start')
    return s


def join():
    """兩個連通塊各自處理用 5 條航線，連在一起之後 6 座城市至少要 6 條。"""
    a, b = [(1, 2), (2, 3)], [(4, 5), (5, 6), (6, 4)]
    big = [(1, 2), (2, 3), (3, 6), (6, 5), (5, 4), (4, 1)]
    assert _solve(6, a + b)[0] == len(a + b) == 5 and _ok(6, big, a + b)
    s = Scene('左邊兩個連通塊分開處理：城市 1、2、3 沒有環用 2 條，城市 4、5、6 有環用 3 條，共 5 條。右邊把六座城市連在一起，其中有環，至少要 6 條')
    for k, title in enumerate(('分開處理', '兩個連通塊連在一起')):
        x = 60 + k * 400
        s.label(x + 110, 10, title, fs=17, fw=700)
        pos = {1: (x, 80), 2: (x + 110, 80), 3: (x + 220, 80), 4: (x, 206), 5: (x + 110, 164), 6: (x + 220, 206)}
        if k == 0:
            s.zone([pos[v] for v in (1, 2, 3)], 34)
            s.zone([pos[v] for v in (4, 5, 6)], 34, fill=C.OL, stroke=C.OM)
            s.graph(pos, a + b, directed=True, r=19, fs=17, edge='on')
            s.label(x + 110, 268, '2 + 3 = 5 條', fs=17, fw=700, fill=C.G)
        else:
            s.zone(list(pos.values()), 34, fill=C.VL, stroke=C.VM)
            s.graph(pos, big, directed=True, r=19, fs=17, edge='on')
            s.label(x + 110, 268, '6 座城市而且有環，至少 6 條', fs=17, fw=700, fill=C.R)
    return s


def back():
    """範例沒有任何城市被移除：從 4 沿著入邊往回走，一定會重複遇到某座城市。"""
    walk, pre = [4], {}
    for a, b in REQ:
        pre[b] = a
    while walk[-1] not in walk[:-1]:
        walk.append(pre[walk[-1]])
    assert walk == [4, 3, 2, 1, 3] and all((q, p) in REQ for p, q in zip(walk, walk[1:]))
    s = Scene('範例從城市 4 沿著入邊往回走，依序是 4、3、2、1、3，重複遇到 3，中間這一段就是環 3 到 1 到 2 再到 3')
    pos = {1: (40, 40), 2: (200, 40), 3: (40, 180), 4: (200, 180)}
    g = s.graph(pos, REQ, directed=True, r=20, fs=18, edge='idle')
    for k, (p, q) in enumerate(zip(walk, walk[1:])):
        g.edge(q, p).style('warm')
    x0, y, w = 300, 92, 46
    s.label(x0, 40, '從 4 開始，每次沿著一條入邊往回走', fs=15, fill=C.INK3, anchor='start')
    cells = s.cells(x0, y - w / 2, walk, size=w, gap=38, style='plain', fs=19)
    for c, d in zip(cells, cells[1:]):
        s.arrow(d.x - 5, y, c.x + w + 5, y, stroke=C.O, sw=2.2)
    for k in (1, 4):
        cells[k].style('warmfill')
    s.brace(cells[1].x, cells[4].x + w, y + w / 2 + 10, '重複遇到 3，中間這一段就是環', fs=15, fw=600, color=C.O)
    return s


def run():
    """範例與自訂的城市 5 到 9 一起執行：合併連通塊、移除入度為 0 的城市、統計每一塊要幾條。"""
    n, req = 9, REQ + MORE
    ans, groups, order, left = _solve(n, req)
    assert groups == [(1, 2, 3, 4), (5, 6, 7, 8), (9,)] and order == [5, 9, 6, 7, 8] and left == [1, 2, 3, 4] and ans == 7
    ring, chain = [(1, 2), (2, 4), (4, 3), (3, 1)], [(5, 6), (6, 7), (7, 8)]
    assert _ok(n, ring + chain, req) and len(ring + chain) == ans
    s = Scene('左邊是範例的四座城市，右邊是自訂的 5 到 9。合併後有三個連通塊，移除入度為 0 的城市後剩下 1、2、3、4，所以只有左邊有環，三塊各需要 4、3、0 條，共 7 條')
    pos = {1: (66, 74), 2: (206, 74), 3: (66, 204), 4: (206, 204), 5: (346, 74), 6: (486, 74), 7: (346, 204), 8: (486, 204), 9: (636, 139)}
    zone = {grp: s.zone([pos[v] for v in grp], 50, op=0) for grp in groups}
    g = s.graph(pos, req, directed=True, r=20, fs=18, edge='ink')
    extra = {e: g.link(*e, style='on', dash=None) for e in ring + chain}
    for e in extra.values():
        e.hide()
    indeg = {v: sum(b == v for _, b in req) for v in pos}
    side = {v: 'up' if v in (1, 2, 5, 6, 9) else 'down' for v in pos}
    tag = {v: g.tag(v, '', side=side[v], fs=15, d=11, color=C.INK3) for v in pos}
    note = {grp: s.label(sum(pos[v][0] for v in grp) / len(grp), 284, '', fs=16, fw=700) for grp in groups}
    q = s.queue(150, 340, 5, w=44, h=36, title='佇列 q')
    total = s.mono(560, 358, '', fs=19, fw=700, anchor='middle')
    s.step('箭頭是請求。左邊的 1 到 4 是範例，右邊的 5 到 9 是自訂的城市，9 沒有出現在任何請求中。')
    for z in zone.values():
        z.show()
    s.step('忽略箭頭的方向，用並查集把每項請求的兩座城市合併，得到三個連通塊，大小是 4、4、1。')

    def show_in(vs):
        for v in vs:
            tag[v].set(text=f'入度 {indeg[v]}', fill=C.O if indeg[v] == 0 else C.INK3)

    show_in(pos)
    for v in (5, 9):
        q.push(v)
        g[v].style('warm')
    s.step('計算每座城市的入度，也就是指向它的請求數。5 與 9 的入度是 0，先放進佇列。')
    say = {
        5: '取出 5 並移除，它指向的 6 與 7 入度各減一。6 的入度變成 0，放進佇列。',
        9: '取出 9 並移除。它沒有指向任何城市，其他入度不變。',
        6: '取出 6 並移除，7 的入度減到 0，放進佇列。',
        7: '取出 7 並移除，8 的入度減到 0，放進佇列。',
        8: '取出 8 並移除，佇列變成空的，結束。1、2、3、4 的入度始終大於 0，沒有被移除。',
    }
    for u in order:
        q.pop()
        g[u].style('dim')
        tag[u].set(text='')
        for a, b in req:
            if a == u:
                g.edge(a, b).style('dim')
                indeg[b] -= 1
                show_in([b])
                if indeg[b] == 0:
                    q.push(b)
                    g[b].style('warm')
        s.step(say[u])
    assert [v for v in pos if indeg[v] > 0] == left
    for v in left:
        g[v].style('bad')
    note[groups[0]].set(text='有環', fill=C.R)
    note[groups[1]].set(text='沒有環', fill=C.G)
    note[groups[2]].set(text='沒有環', fill=C.G)
    s.step('左邊有城市沒被移除，代表這個連通塊有環。城市 4 不在環上，但它的入邊來自環上的城市，所以同樣移除不了。')
    for a, b in req:
        g.edge(a, b).hide()
    for v in pos:
        tag[v].set(text='')
        g[v].style('plain')
    for e in extra.values():
        e.show()
    note[groups[0]].set(text='有環：4 條', fill=C.R)
    note[groups[1]].set(text='沒有環：3 條', fill=C.G)
    note[groups[2]].set(text='0 條', fill=C.G)
    s.step('改畫建立的航線。左邊接成一個大環，中間依移除的順序 5、6、7、8 串成一條鏈，9 不需要航線。')
    total.set(text='9 - 3 + 1 = 7', fill=C.G)
    s.step('合計是城市數 9，減去連通塊數 3，加上有環的連通塊數 1，等於 7。只看範例是 4 - 1 + 1 = 4，與範例輸出相同。')
    return s
