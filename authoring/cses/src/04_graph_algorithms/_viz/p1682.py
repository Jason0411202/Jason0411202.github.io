from collections import deque

from viz import *

N = 4
FLIGHTS = [(1, 2), (2, 3), (3, 1), (1, 4), (3, 4)]


def _bfs(adj):
    """與 AC 程式相同：從 1 出發，回傳走到的城市與每次走過的航線 [(從哪裡, 走到哪裡)]。"""
    vis, q, used = {1}, deque([1]), []
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in vis:
                vis.add(v)
                used.append((u, v))
                q.append(v)
    return vis, used


G = {v: [b for a, b in FLIGHTS if a == v] for v in range(1, N + 1)}
RG = {v: [a for a, b in FLIGHTS if b == v] for v in range(1, N + 1)}


def _reach(s, t):
    """原圖上能不能從 s 走到 t，用來核對答案。"""
    seen, todo = {s}, [s]
    while todo:
        for v in G[todo.pop()]:
            if v not in seen:
                seen.add(v)
                todo.append(v)
    return t in seen


V1, USED1 = _bfs(G)
V2, USED2 = _bfs(RG)
assert V1 == {1, 2, 3, 4} and USED1 == [(1, 2), (1, 4), (2, 3)]
assert V2 == {1, 2, 3} and USED2 == [(1, 3), (3, 2)]
assert all((v in V2) == _reach(v, 1) for v in G)          # 反向圖上從 1 走得到 v，等價於原圖上 v 走得到 1
assert not _reach(4, 1) and not _reach(4, 2)              # 程式的 4 1 與範例的 4 2 都合法


def _route(s, x1, x2, y, color):
    """代表一條路線的虛線箭頭，中間可能經過其他城市。"""
    d = 1 if x2 > x1 else -1
    s.line(x1, y, x2 - 4 * d, y, stroke=color, sw=3, dash='9 7')
    s.path(f'M{num(x2 - 11 * d)} {num(y - 7)} L{num(x2)} {num(y)} L{num(x2 - 11 * d)} {num(y + 7)}', stroke=color, sw=3, cap='round', join='round')


def _city(s, x, y, text, style):
    return s.cell(x - 22, y - 22, 44, 44, text, style, 20, 22)


def hub():
    """只檢查城市 1：兩個條件都成立時，任意兩座城市都能經過 1 互相抵達。"""
    s = Scene('以城市 1 為中心的兩個條件：每座城市都走得到 1，而且 1 走得到每座城市，就能從任意的 a 經過 1 走到任意的 b；任何一個條件不成立時，沒走到的城市 v 與 1 就是答案')
    s.label(170, 24, '條件二成立：a 走得到 1', fs=16, fill=C.G, fw=600)
    s.label(420, 24, '條件一成立：1 走得到 b', fs=16, fill=C.G, fw=600)
    _city(s, 45, 62, 'a', 'plain')
    _city(s, 295, 62, 1, 'on')
    _city(s, 545, 62, 'b', 'plain')
    _route(s, 74, 266, 62, C.G)
    _route(s, 324, 516, 62, C.G)
    s.pill(295, 114, 'YES', 'okfill', fs=17, h=34, w=76, mono=True)
    s.line(20, 150, 570, 150, stroke=C.LINE2, sw=1.4)
    for x, title, left, right, ans in ((45, '條件一不成立：1 走不到 v', 1, 'v', '1 v'), (345, '條件二不成立：v 走不到 1', 'v', 1, 'v 1')):
        s.label(x + 100, 178, title, fs=16, fill=C.R, fw=600)
        for px, v in ((x, left), (x + 200, right)):
            _city(s, px, 218, v, 'on' if v == 1 else 'bad')
        _route(s, x + 29, x + 171, 218, C.R)
        s.mark(x + 96, 218, False, r=13)
        s.pill(x + 62, 272, 'NO', 'badfill', fs=17, h=34, w=64, mono=True)
        s.pill(x + 138, 272, ans, 'badfill', fs=17, h=34, w=64, mono=True)
    return s


def flip():
    """同一條路線在原圖與反向圖上的方向相反。"""
    assert all(e in FLIGHTS for e in ((2, 3), (3, 1)))
    s = Scene('範例的航線 2 到 3 到 1，反轉之後變成 1 到 3 到 2：原圖上 2 走得到 1，等價於反向圖上 1 走得到 2')
    X = {2: 130, 3: 260, 1: 390}
    for y, name, seq in ((36, '原圖', (2, 3, 1)), (120, '反向圖', (1, 3, 2))):
        color = C.INK if y == 36 else C.T
        s.label(82, y, name, fs=17, fw=700, fill=color, anchor='end')
        for a, b in zip(seq, seq[1:]):
            d = 1 if X[b] > X[a] else -1
            s.arrow(X[a] + 24 * d, y, X[b] - 27 * d, y, stroke=C.V, sw=3.2, head=11)
        for v in seq:
            _city(s, X[v], y, v, 'on' if v == seq[0] else 'okfill' if v == seq[-1] else 'plain')
        s.label(434, y, f'{seq[0]} 走得到 {seq[-1]}', fs=17, fw=600, anchor='start')
    for v in X:
        s.line(X[v], 61, X[v], 95, stroke=C.LINE2, sw=1.6, dash='3 5')
    return s


def _aim(e, back, head=9):
    """把箭頭移到另一端。線段不動，箭頭沿著線滑過去。"""
    (x1, y1), (x2, y2) = e.p, e.q
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    k = 3 if back else 0                       # 箭頭尖端離圓圈 3，另一端貼著圓圈
    a, b = (x1 + ux * k, y1 + uy * k), (x2 + ux * k, y2 + uy * k)
    tip, ang = (a, math.atan2(-uy, -ux)) if back else (b, math.atan2(uy, ux))
    h = [(tip[0] - head * math.cos(ang + t), tip[1] - head * math.sin(ang + t)) for t in (0.45, -0.45)]
    pt = lambda p: f'{num(p[0])} {num(p[1])}'
    e.path.set(d=f'M{pt(a)} L{pt(b)} M{pt(h[0])} L{pt(tip)} L{pt(h[1])}')


def run():
    """範例推演：原圖 BFS、反轉所有航線、反向圖 BFS。"""
    s = Scene('範例的四座城市：原圖上從 1 出發走到 2、4、3，條件一成立；所有航線反轉後從 1 出發只走到 3 與 2，城市 4 沒有走到，條件二不成立，輸出 NO 與 4 1')
    pos = {1: (60, 82), 4: (214, 82), 2: (60, 216), 3: (214, 216)}
    title = s.pill(137, 22, '原圖', 'black', fs=16, h=32, w=88)
    g = s.graph(pos, FLIGHTS, directed=True, r=22, fs=19, edge='ink')
    cond = [s.pill(292, y, text, 'plain', fs=16, h=42, w=226, anchor='start')
            for y, text in ((72, '條件一：1 走得到每座城市'), (128, '條件二：每座城市走得到 1'))]
    status = [[s.mark(540, y, ok, r=13).hide() for ok in (True, False)] for y in (72, 128)]
    ans = [(s.label(292, y, text, fs=16, fill=C.INK3, anchor='start').hide(),
            s.cell(352, y - 19, 58, 38, 'NO', st, 17).hide(), s.cell(418, y - 19, 72, 38, pair, st, 17).hide())
           for y, text, pair, st in ((190, '程式', '4 1', 'okfill'), (238, '範例', '4 2', 'ok'))]

    def edge(a, b):
        """反向圖上的 a → b 是原圖的 b → a，畫面上是同一條線。"""
        return g.edge(a, b) if (a, b) in FLIGHTS else g.edge(b, a)

    def go(a, b):
        edge(a, b).style('on')
        s.phase(420)
        g[b].style('on')

    g[1].style('on')
    cond[0].style('soft')
    s.step('圓圈是城市，箭頭是單向航線，右側是要檢查的兩個條件。先檢查條件一：從城市 1 出發做 BFS，走到的城市標成紫色。')
    for e in USED1[:2]:
        go(*e)
    s.step('城市 1 的航線通往 2 與 4，兩座都是第一次走到，標成紫色。')
    go(*USED1[2])
    s.step('2 的航線通往 3，走到 3。4 沒有出發的航線，3 的航線通往 1 與 4，都已經走過，第一次 BFS 結束。')
    cond[0].style('ok')
    status[0][0].show()
    s.step('四座城市都是紫色，從 1 走得到每座城市，條件一成立。')
    cond[1].style('soft')
    for v in pos:
        g[v].style('plain')
    for e in FLIGHTS:
        g.edge(*e).style('ink')
    s.phase(500)
    for e in FLIGHTS:
        g.edge(*e).style('warm')
        _aim(g.edge(*e), True)
        s.phase(520)
        g.edge(*e).style('ink')
    title.text('反向圖').style('tealfill')
    s.step('接著檢查條件二。把每條航線反轉，得到反向圖，例如原圖的 3 → 1 變成 1 → 3。每座城市的位置都不變，只有箭頭換到另一端。')
    g[1].style('on')
    s.phase(420)
    go(*USED2[0])
    s.step('在反向圖上同樣從城市 1 出發做 BFS。1 的航線只通往 3，走到 3。')
    go(*USED2[1])
    s.step('3 的航線通往 2，走到 2。2 的航線只通往 1，已經走過，第二次 BFS 結束。')
    g[4].style('bad')
    cond[1].style('bad')
    status[1][1].show()
    s.step('4 沒有走到，因為反向圖上與 4 相連的航線都從 4 往外指。原圖上 4 走不到 1，條件二不成立。')
    for v in (1, 2, 3):
        g[v].style('plain')
    for e in FLIGHTS:
        g.edge(*e).style('ink')
        _aim(g.edge(*e), False)
    title.text('原圖').style('black')
    s.phase(900)
    for x in ans[0]:
        x.show()
    s.step('把航線轉回原圖核對：4 沒有任何出發的航線，確實走不到 1。程式輸出 NO 與 4 1。')
    for x in ans[1]:
        x.show()
    s.step('範例的答案是 4 2。4 哪裡都去不了，同樣走不到 2，所以兩組都合法，輸出任意一組即可。')
    return s
