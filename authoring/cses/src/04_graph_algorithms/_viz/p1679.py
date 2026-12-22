from collections import deque

from viz import *

N, E = 5, [(1, 2), (3, 1), (4, 5)]


def _kahn(n, edges):
    """與 AC 程式相同。回傳（排入的順序, 結束時每門課程的入度）。"""
    adj, indeg = {v: [] for v in range(1, n + 1)}, dict.fromkeys(range(1, n + 1), 0)
    for a, b in edges:
        adj[a].append(b)
        indeg[b] += 1
    q, order = deque(v for v in indeg if indeg[v] == 0), []
    while q:
        v = q.popleft()
        order.append(v)
        for u in adj[v]:
            indeg[u] -= 1
            if indeg[u] == 0:
                q.append(u)
    return order, indeg


assert _kahn(N, E)[0] == [3, 4, 1, 5, 2]


def run():
    """範例推演：每次取出一門入度 0 的課程，拿掉它的箭頭。"""
    s = Scene('在五門課程、三項要求的範例上執行 Kahn 演算法：依序取出 3、4、1、5、2，每取出一門就拿掉從它出發的箭頭，箭頭指向的課程入度減 1')
    pos = {3: (120, 60), 1: (280, 60), 2: (440, 60), 4: (120, 156), 5: (280, 156)}
    g = s.graph(pos, E, directed=True, r=22, fs=19, edge='ink')
    indeg = dict.fromkeys(pos, 0)
    adj = {v: [] for v in pos}
    for a, b in E:
        indeg[b] += 1
        adj[a].append(b)
    t = {v: g.tag(v, f'入度 {indeg[v]}', 'up', fs=15, color=C.MUTED, mono=False) for v in pos}
    s.mono(84, 233, 'queue', fs=15, fill=C.MUTED, anchor='end')
    q = s.queue(98, 208, 3, w=44, h=36)
    s.mono(84, 335, 'order', fs=15, fill=C.MUTED, anchor='end')
    out = s.tray(98, 310, 5, w=44, h=36)
    note = s.label(270, 233, '入度 0 的課程在這裡等待', fs=14, fill=C.MUTED, anchor='start')
    s.label(370, 335, '排好的順序', fs=14, fill=C.MUTED, anchor='start')
    order, row = [], []
    s.step('圓圈是課程，箭頭 a → b 代表 a 必須在 b 之前修完，要把 5 門課程依序排進 `order`。入度是指向這門課程的箭頭數，也就是還沒排入的先修課程有幾門。')
    for v in sorted(pos):
        if indeg[v] == 0:
            q.push(v)
            g[v].style('soft')
            t[v].set(fill=C.V)
    assert q.values() == [3, 4]
    s.step('3 與 4 的入度是 0，沒有先修課程，現在就可以修。依編號由小到大放入 `queue`。')

    def take(cap):
        note.hide()
        for v in pos:
            t[v].set(fill=C.V if v in q.values() else C.MUTED)
        v = q.values()[0]
        q[0].style('on')
        g[v].style('on')
        s.phase(650)
        x, y = q.tray.slot(0)
        q.pop()
        c = s.cell(x, y, 44, 36, v, 'on', fs=16)
        s.phase(60)
        c.move(*out.slot(len(order)))
        order.append(v)
        row.append(c)
        s.phase(560)
        c.style('ok')
        g[v].style('ok')
        t[v].set(fill=C.G)
        for u in adj[v]:
            g.edge(v, u).style('warm')
            s.phase(480)
            g.edge(v, u).style('dim')
            indeg[u] -= 1
            t[u].set(text=f'入度 {indeg[u]}', fill=C.O)
            s.phase(480)
            if indeg[u] == 0:
                g[u].style('soft')
                q.push(u)
        s.step(cap)

    take('取出 `queue` 最左邊的 3，排進 `order`。3 已經修完，拿掉箭頭 3 → 1，課程 1 的入度由 1 變成 0，放入 `queue`。')
    take('取出 4，排進 `order`。拿掉箭頭 4 → 5，課程 5 的入度變成 0，放入 `queue`。')
    take('取出 1，排進 `order`。拿掉箭頭 1 → 2，課程 2 的入度變成 0，放入 `queue`。')
    take('取出 5，排進 `order`。沒有從 5 出發的箭頭，其他課程的入度都不變。')
    take('取出 2，排進 `order`。`queue` 空了，5 門課程都已排入。')
    assert order == [3, 4, 1, 5, 2] and not len(q)
    for a, b in E:
        g.edge(a, b).style('ok')
        i, j = order.index(a), order.index(b)
        assert i < j
        up = (a, b) != (4, 5)
        y = out.y - 4 if up else out.y + out.height + 4
        s.arrow(row[i].cx + (5 if up else 0), y, row[j].cx - (5 if up else 0), y, stroke=C.G, sw=2.2, bend=34 if up else -34)
    for c in row:
        c.style('okfill')
    s.step('把三項要求的箭頭畫到 `order` 上，三個箭頭都由左往右，每門課程都排在自己的先修課程後面。答案是 3 4 1 5 2，與範例相同。')
    return s


def stuck():
    """有環時入度減不到 0。"""
    edges = [(1, 2), (2, 3), (3, 4), (4, 2)]
    order, indeg = _kahn(4, edges)
    assert order == [1] and [indeg[v] for v in (2, 3, 4)] == [1, 1, 1]
    s = Scene('四門課程中 2、3、4 互相要求先修，形成環。1 排入之後，2、3、4 的入度都還是 1，沒有課程可以放入 queue，順序中只有 1 門')
    pos = {1: (30, 110), 2: (160, 110), 3: (290, 44), 4: (290, 176)}
    g = s.graph(pos, edges, directed=True, r=22, fs=19, edge='bad')
    g.edge(1, 2).style('dim')
    g[1].style('ok')
    for v in (2, 3, 4):
        g[v].style('bad')
    s.label(30, 148, '已排入', fs=15, fill=C.G, fw=600)
    for v, side in ((2, 'up'), (3, 'right'), (4, 'right')):
        g.tag(v, f'入度 {indeg[v]}', side, fs=16, color=C.R, mono=False)
    tray = s.tray(440, 66, 4, w=44, h=38, title='')
    s.mono(440, 48, 'order', fs=16, fill=C.MUTED, anchor='start')
    s.cell(*tray.slot(0), 44, 38, 1, 'ok', fs=17)
    s.label(440, 144, '只有 1 門，少於 4 門', fs=16, fill=C.R, fw=600, anchor='start')
    s.label(440, 174, '輸出 IMPOSSIBLE', fs=16, fill=C.R, fw=600, anchor='start')
    return s


def back():
    """每門課程的入度都至少是 1 時，一直往先修課程退，一定形成環。"""
    names = 'ABCD'
    s = Scene('剩下 A、B、C、D 四門課程，每一門都還有先修課程。從 A 退到 B、C、D 之後，第四次只能退到走過的課程，圖中是 B，於是 B、D、C 形成環')
    pos = {c: (40 + k * 150, 150) for k, c in enumerate(names)}
    g = s.graph(pos, [('B', 'A'), ('C', 'B'), ('D', 'C'), ('B', 'D')], directed=True, r=22, fs=19, edge='ink', bend={('B', 'D'): 110})
    for e in (('C', 'B'), ('D', 'C'), ('B', 'D')):
        g.edge(*e).style('bad')
    for c in 'BCD':
        g[c].style('bad')
    g['A'].style('soft')
    for k, c in enumerate(names):
        s.label(pos[c][0], 190, '起點' if k == 0 else f'退第 {k} 次', fs=15, fill=C.V if k == 0 else C.INK3, fw=600)
    s.label((pos['B'][0] + pos['D'][0]) / 2, 74, 'B 是 D 的先修課程，退第 4 次由 D 回到 B', fs=16, fill=C.R, fw=700)
    s.arrow(40, 222, 490, 222, stroke=C.O, sw=2)
    s.label(265, 242, '每次退到其中一門先修課程，方向與箭頭相反', fs=15, fill=C.O, fw=600)
    return s
