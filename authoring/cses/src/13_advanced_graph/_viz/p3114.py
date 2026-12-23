"""3114 Tree Coin Collecting I：繞出去的位置是路徑上離金幣最近的節點，路徑的最小值拆成重鏈上的幾段區間最小值。"""
from collections import deque

from viz import C, Scene

N = 5
COINS = [1, 4]
EDGES = [(2, 4), (2, 3), (1, 3), (3, 5)]
ASK = [(1, 5), (3, 2), (4, 4), (5, 5)]
OUT = [2, 3, 0, 4]


class _Tree:
    """與 AC 程式相同：多源 BFS 求 coinDist，以節點 1 為根做 BFS，倒著累加子樹大小，分配位置，建稀疏表。"""

    def __init__(self, n, edges, coins):
        self.n, self.edges, self.coins = n, edges, sorted(coins)
        adj = self.adj = {v: [] for v in range(1, n + 1)}
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        self.near, q, self.log = dict.fromkeys(adj, -1), deque(self.coins), []
        for v in self.coins:
            self.near[v] = 0
        while q:
            v = q.popleft()
            new = [u for u in adj[v] if self.near[u] == -1]
            for u in new:
                self.near[u] = self.near[v] + 1
                q.append(u)
            self.log.append((v, new, list(q)))
        self.par, self.dep, self.order = {1: 0}, {1: 0}, [1]
        for v in self.order:
            for u in adj[v]:
                if u != self.par[v]:
                    self.par[u], self.dep[u] = v, self.dep[v] + 1
                    self.order.append(u)
        self.sz, self.heavy = dict.fromkeys(adj, 1), dict.fromkeys(adj, 0)
        for v in reversed(self.order[1:]):
            p = self.par[v]
            self.sz[p] += self.sz[v]
            if self.heavy[p] == 0 or self.sz[v] > self.sz[self.heavy[p]]:
                self.heavy[p] = v
        self.head, self.pos, self.at = {}, {}, []
        for v in self.order:
            if v != 1 and self.heavy[self.par[v]] == v:
                continue
            u = v
            while u:
                self.head[u], self.pos[u] = v, len(self.at)
                self.at.append(u)
                u = self.heavy[u]
        self.sp = [[self.near[v] for v in self.at]]
        while 1 << len(self.sp) <= n:
            k, last = len(self.sp), self.sp[-1]
            self.sp.append([min(last[i], last[i + (1 << k - 1)]) for i in range(n - (1 << k) + 1)])

    def low(self, l, r):
        k = (r - l + 1).bit_length() - 1
        return min(self.sp[k][l], self.sp[k][r - (1 << k) + 1])

    def query(self, a, b):
        """回傳 (每一段的 (移動的點, 另一點, l, r, 這一段的最小值, 移到哪裡), 距離, Min)，最後一段不移動，移到哪裡是 0。"""
        dist, seg = self.dep[a] + self.dep[b], []
        while self.head[a] != self.head[b]:
            if self.dep[self.head[a]] < self.dep[self.head[b]]:
                a, b = b, a
            h = self.head[a]
            seg.append((a, b, self.pos[h], self.pos[a], self.low(self.pos[h], self.pos[a]), self.par[h]))
            a = self.par[h]
        if self.dep[a] > self.dep[b]:
            a, b = b, a
        seg.append((a, b, self.pos[a], self.pos[b], self.low(self.pos[a], self.pos[b]), 0))
        return seg, dist - 2 * self.dep[a], min(x[4] for x in seg)

    def path(self, a, b):
        """a 到 b 的路徑，由 a 開始依序列出節點。"""
        up, down = [a], [b]
        while up[-1] != down[-1]:
            if self.dep[up[-1]] >= self.dep[down[-1]]:
                up.append(self.par[up[-1]])
            else:
                down.append(self.par[down[-1]])
        return up + down[-2::-1]

    def walk(self, a, b):
        """一條最短的走法：在路徑上第一個離金幣最近的節點繞出去，拿到金幣後原路返回。"""
        p = self.path(a, b)
        i = min(range(len(p)), key=lambda k: self.near[p[k]])
        out = [p[i]]
        while self.near[out[-1]]:
            out.append(next(u for u in self.adj[out[-1]] if self.near[u] == self.near[out[-1]] - 1))
        return p[:i] + out + out[-2::-1] + p[i + 1:]


def _brute(t, a, b):
    """在「節點、是否已經過金幣」的狀態上做 BFS，回傳最少的邊數。"""
    start = (a, a in t.coins)
    dist, q = {start: 0}, deque([start])
    while q:
        v, got = q.popleft()
        for u in t.adj[v]:
            x = (u, got or u in t.coins)
            if x not in dist:
                dist[x] = dist[v, got] + 1
                q.append(x)
    return dist[b, True]


def _check(t):
    for a in t.adj:
        for b in t.adj:
            seg, dist, low = t.query(a, b)
            got = [v for _, _, l, r, _, _ in seg for v in t.at[l:r + 1]]
            assert sorted(got) == sorted(t.path(a, b)) and dist == len(got) - 1
            w = t.walk(a, b)
            assert dist + 2 * low == _brute(t, a, b) == len(w) - 1 and set(w) & set(t.coins)
            assert all(y in t.adj[x] for x, y in zip(w, w[1:]))


S = _Tree(N, EDGES, COINS)
_check(S)
assert [d + 2 * m for _, d, m in (S.query(*q) for q in ASK)] == OUT

# 自訂的例子一：a 到 b 的路徑橫放，兩個金幣掛在下方。1 到 6 是 a、p、v、q、w、b，7 是 s，8 與 9 是金幣
ROAD = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (3, 7), (7, 8), (5, 9)]
ONE, TWO = _Tree(9, ROAD, [8]), _Tree(9, ROAD, [8, 9])
# 自訂的例子二：9 個節點、4 條重鏈，只有節點 7 有金幣
T = _Tree(9, [(1, 2), (2, 3), (2, 6), (3, 4), (6, 7), (6, 8), (4, 9), (4, 5)], [7])
for _t in (ONE, TWO, T):
    _check(_t)
assert [[v for v in T.at if T.head[v] == h] for h in (1, 6, 7, 9)] == [[1, 2, 3, 4, 5], [6, 8], [7], [9]]


def detour():
    """一個金幣時從哪裡繞出去，兩個金幣時為什麼只看最近的。"""
    s = Scene('自訂的樹：a 到 b 的路徑有 5 條邊，金幣節點 c 的分支接在節點 v，距離 2，全長 5 加 2 乘 2 等於 9；再加入距離路徑 1 的金幣節點 d，全長變成 7')
    x0, dx, y0, dy = 60, 104, 92, 78
    pos = {v: (x0 + dx * (v - 1), y0) for v in range(1, 7)}
    pos |= {7: (pos[3][0], y0 + dy), 8: (pos[3][0], y0 + 2 * dy), 9: (pos[5][0], y0 + dy)}
    c1, c2 = 'c', 'd'
    g = s.graph(pos, ROAD, r=20, fs=18, names=dict.fromkeys(range(2, 8), '') | {1: 'a', 6: 'b', 8: c1, 9: c2}, edge='idle')
    road = range(1, 7)
    for v in range(1, 6):
        g.edge(v, v + 1).path.set(stroke=C.VM, sw=6)
    for v in road:
        g[v].style('soft')
    g[8].style('tealfill')
    g[9].hide()
    g.edge(5, 9).hide()
    head = s.label(x0 - 20, 14, f'到 {c1} 的邊數', fs=15, fill=C.MUTED, anchor='start').hide()
    num = {v: s.mono(pos[v][0], y0 - 40, '', fs=18, fw=700, fill=C.INK3) for v in road}
    # 下方把走過的邊依序排成一列
    u, by, bx = 50, y0 + 2 * dy + 66, x0 - 20
    walked = s.label(bx, by - 18, '走過的邊', fs=15, fill=C.MUTED, anchor='start').hide()
    total = [s.label(bx + k * u + 14, by + 15, f'共 {k} 條邊', fs=17, fw=700, anchor='start').hide() for k in (9, 7)]

    def arcs(w):
        return [g.link(a, b, 15, 'on' if a in road and b in road else 'warm', dash=None, head=8).hide() for a, b in zip(w, w[1:])]

    def unit(k, on):
        return s.cell(bx + k * u, by, u - 4, 30, '', 'soft' if on else 'warm').hide()

    def span(i, j, text, color):
        """第 i 到第 j - 1 條邊下方的括號。"""
        return s.brace(bx + i * u, bx + j * u - 4, by + 36, text, color=color, fs=15, fw=600)

    s.step(f'自訂的樹。紫色是 a 到 b 的路徑，共 5 條邊；青色的 {c1} 有金幣。要從 a 走到 b，途中經過 {c1}，走過的邊越少越好。')
    for v in road:
        num[v].set(text=ONE.near[v])
    head.show()
    assert [ONE.near[v] for v in road] == [4, 3, 2, 3, 4, 5]
    s.phase(700)
    g[3].style('on').text('v')
    num[3].set(fill=C.V)
    s.step(f'上方的數字是每個節點到 {c1} 的邊數。{c1} 的分支只從一個節點接上紫色的路徑，這個節點的數字最小，記為 v；往兩旁每遠一步就多 1。')
    w1 = ONE.walk(1, 6)
    assert w1 == [1, 2, 3, 7, 8, 7, 3, 4, 5, 6]
    arc = arcs(w1)
    bar = [unit(k, a in road and b in road) for k, (a, b) in enumerate(zip(w1, w1[1:]))]
    walked.show()

    def go(i, j):
        for k in range(i, j):
            arc[k].show()
            bar[k].show()
            s.phase(260)

    go(0, 4)
    seg = [span(0, 2, 'a 到 v', C.V), span(2, 4, f'v 到 {c1}', C.O)]
    s.step(f'樹上兩點之間只有一條路徑。a 到 {c1} 的路徑先沿著紫色走到 v，再轉進分支，共 2 + 2 = 4 條邊。')
    go(4, 9)
    seg += [span(4, 6, f'{c1} 到 v', C.O), span(6, 9, 'v 到 b', C.V)]
    s.step(f'{c1} 到 b 的路徑也必須先退回 v，再沿著紫色走到 b，共 2 + 3 = 5 條邊。')
    for x in seg:
        x.hide()
    for i, k in enumerate(sorted(range(9), key=lambda k: bar[k].st != 'soft')):
        bar[k].move(bx + i * u)
    seg = [span(0, 5, 'a 到 b 的路徑：5', C.V), span(5, 9, '離開與返回：2 × 2', C.O)]
    total[0].show()
    assert len(w1) - 1 == 5 + 2 * ONE.near[3] == 9
    s.step(f'把同色的邊排在一起。紫色的 5 條邊恰好是 a 到 b 的路徑，橙色是 v 到 {c1} 的 2 條邊來回各走一次，全長是 5 + 2 × 2 = 9。')
    # 第二個金幣
    for x in [*seg, *arc, *bar, total[0], walked]:
        x.hide()
    g[9].show().style('tealfill')
    g.edge(5, 9).show()
    for v in road:
        num[v].set(text=TWO.near[v], fill=C.INK3 if TWO.near[v] == ONE.near[v] else C.O)
    assert [TWO.near[v] for v in road] == [4, 3, 2, 2, 1, 2]
    head.set(text='到最近金幣的邊數')
    s.step(f'再加入第二個金幣 {c2}。數字改成每個節點到最近金幣的邊數，也就是 `coinDist`。橙色是變小的三個數字，因為 {c2} 比 {c1} 近。')
    w2 = TWO.walk(1, 6)
    assert w2 == [1, 2, 3, 4, 5, 9, 5, 6]
    for v in road:
        num[v].set(fill=C.V if v == 5 else C.INK3)
    g[3].style('soft').text('')
    g[5].style('on').text('v')
    for x in arcs(w2) + [unit(k, k < 5) for k in range(7)] + [walked, total[1]]:
        x.show()
    span(0, 5, 'a 到 b 的路徑：5', C.V)
    span(5, 7, '2 × 1', C.O)
    total[1].set(fill=C.G)
    assert len(w2) - 1 == 5 + 2 * TWO.near[5] == 7
    s.step(f'現在最小的數字是右側的 1，v 換成這個節點。從這裡離開，到 {c2} 再返回，全長是 5 + 2 × 1 = 7。')
    return s


def _draw(s, t, pos, r=19, fs=17):
    """畫出樹：重邊是粗線，輕邊是細虛線。"""
    g = s.graph(pos, t.edges, r=r, fs=fs)
    for a, b in t.edges:
        thick = t.heavy[a] == b or t.heavy[b] == a
        g.edge(a, b).path.set(stroke=C.INK3 if thick else C.LINE2, sw=5 if thick else 1.8, dash='1 0' if thick else '5 4')
    return g


def _coins(s, t, pos, r=19):
    """金幣節點左上角的青色小圓，最後才畫，不會被外圈蓋住。"""
    for v in t.coins:
        s.circle(pos[v][0] - r * 0.78, pos[v][1] - r * 0.78, r * 0.36, fill=C.T, stroke=C.WHITE, sw=1.6)


def _ring(parent, x, y, r=19):
    """圍在節點外的紫色外圈，表示目前的兩點，用 move() 移動。"""
    ring = parent.g(x, y)
    ring.circle(0, 0, r + 5, fill='none', stroke=C.V, sw=3.2)
    return ring


def _row(s, t, x, y, w=54, gap=6):
    """依 pos 排列的陣列：格子裡是 coinDist，上方是節點編號。回傳 (陣列, 節點編號的文字)。"""
    arr = s.arr(x, y, [t.near[v] for v in t.at], first=0, size=w, h=40, gap=gap, fs=18, style='plain')
    names = [s.mono(arr.cx(i), y - 14, v, fs=14, fill=C.INK3, fw=600) for i, v in enumerate(t.at)]
    s.label(x - 12, y - 14, '節點', fs=13, fill=C.MUTED, anchor='end')
    s.mono(x - 12, y + 20, 'coinDist', fs=13, fill=C.MUTED, anchor='end')
    s.mono(x - 12, y + 52, 'pos', fs=13, fill=C.MUTED, anchor='end')
    return arr, names


def _paint(g, arr, t, route, done=(), seg=(), jump=None):
    """淺紫是路徑上還沒處理的節點，橙色是正在處理的一段與接著要走的邊，綠色是處理過的節點。"""
    for v in g:
        st = 'warm' if v in seg else 'ok' if v in done else 'pale' if v in route else 'plain'
        g[v].style(st)
        arr[t.pos[v]].style(st)
    road = set(zip(route, route[1:])) | set(zip(route[1:], route))
    for a, b in t.edges:
        thick = t.heavy[a] == b or t.heavy[b] == a
        low = b if t.par[b] == a else a  # 這條邊較深的一端：它處理過，這條邊就走過了
        on = a in seg and b in seg or jump in ((a, b), (b, a))
        fin = (a, b) in road and low in done and (not thick or a in done and b in done)
        g.edge(a, b).path.set(stroke=C.O if on else C.G if fin else C.INK3 if thick else C.LINE2, sw=5 if thick else 2.6 if on or fin else 1.8)


class _Two:
    """目前的兩點：樹上的紫色外圈，以及鏈頭與鏈頭深度的小表，(x, y) 是小表的左上角。"""

    def __init__(self, s, t, pos, a, b, x, y):
        self.t, self.pos, self.now = t, pos, [a, b]
        self.g = s.g(0, 0, op=1)
        for k, h in enumerate(('目前的點', '鏈頭', '鏈頭深度')):
            self.g.label(x + 25 + 64 * k, y - 15, h, fs=13, fill=C.MUTED)
        self.tab = [[self.g.cell(x + 64 * k, y + 46 * i, 50, 38, '', 'plain', 18) for k in range(3)] for i in (0, 1)]
        self.rings = [_ring(self.g, *pos[v]) for v in self.now]
        self.fill()

    def fill(self):
        for row, v in zip(self.tab, self.now):
            for c, x in zip(row, (v, self.t.head[v], self.t.dep[self.t.head[v]])):
                c.text(x).style('plain')
            row[0].style('soft')

    def jump(self, a, v):
        i = self.now.index(a)
        self.now[i] = v
        self.rings[i].move(*self.pos[v])
        self.fill()

    def judge(self, a, up):
        """標出這一步的依據：要移動時標較深的鏈頭深度，鏈頭相同時標兩個鏈頭。"""
        if up:
            self.tab[self.now.index(a)][2].style('warm')
        else:
            for row in self.tab:
                row[1].style('ok')


TY, TX = [34 + 58 * d for d in range(5)], {1: 220, 2: 220, 3: 220, 4: 220, 5: 220, 6: 312, 8: 312, 7: 392, 9: 140}
TPOS = {v: (TX[v], TY[T.dep[v]]) for v in TX}
A0, B0 = 8, 9
ROUTE = T.path(A0, B0)
assert ROUTE == [8, 6, 2, 3, 4, 9]
CHAINS = {h: [v for v in T.at if T.head[v] == h] for h in (1, 6, 7, 9)}


def hld():
    """路徑最小值拆成重鏈上的幾段：樹上的重鏈、位置 pos、陣列的區間對在一起。"""
    s = Scene('自訂的 9 個節點的樹有 4 條重鏈，在陣列中各占連續的一段；節點 8 到 9 的路徑拆成位置 [8, 8]、[5, 6]、[1, 3]，三段的最小值是 5、1、2，整條路徑的最小值是 1')
    g = _draw(s, T, TPOS)
    for d, y in enumerate(TY):
        s.label(20, y, f'深度 {d}', fs=13, fill=C.MUTED, anchor='start')
    for v, d, far in ((1, 'right', 14), (6, 'up', 13), (7, 'right', 14), (9, 'left', 14)):
        x, y = TPOS[v]
        s.label(x + (32 if d == 'right' else -32 if d == 'left' else 0), y - (32 if d == 'up' else 0), '鏈頭', fs=13, fill=C.INK3, fw=600,
                anchor={'right': 'start', 'left': 'end', 'up': 'middle'}[d])
    arr, names = _row(s, T, 96, 356)
    lab = {h: arr.brace(T.pos[c[0]], T.pos[c[-1]], f'鏈頭 {h}', color=C.INK3, fs=13, sw=1.6) for h, c in CHAINS.items()}
    two = _Two(s, T, TPOS, A0, B0, 470, 76)
    _coins(s, T, TPOS)
    low = s.var(470, 180, 'Min', '', w=50, h=38, namew=64, style='plain')
    for i in range(T.n):
        arr[i].text('')
        names[i].set(text='')
    for x in [*lab.values(), two.g, low.g]:
        x.hide()
    s.step('自訂的樹，節點 7 左上角的青色小圓是金幣。粗線是重邊，連成 4 條重鏈；虛線是輕邊。每條重鏈最上方的節點是鏈頭。')
    for h in sorted(CHAINS, key=lambda h: T.pos[h]):
        for k, c in CHAINS.items():
            for v in c:
                g[v].style('on' if k == h else 'plain')
                arr[T.pos[v]].style('on' if k == h else 'plain')
                if k == h:
                    arr[T.pos[v]].text(T.near[v])
                    names[T.pos[v]].set(text=v)
        lab[h].show()
        s.phase(800)
    for v in g:
        g[v].style('plain')
        arr[T.pos[v]].style('plain')
    s.step('每條重鏈由鏈頭往下，依序放進陣列中連續的位置 `pos`。格子上方是節點，格子裡是它的 `coinDist`，也就是到節點 7 的邊數。')
    _paint(g, arr, T, ROUTE)
    two.g.show()
    low.g.show()
    s.step('要求節點 8 到 9 這條路徑的最小值。淺紫色是路徑上的 6 個節點，在陣列裡並不相鄰。紫色外圈是目前的兩點，右側是它們的鏈頭與鏈頭的深度。')
    caps = ['兩個鏈頭是 6 與 9，深度 2 與 4，移動鏈頭較深的節點 9。節點 9 本身就是鏈頭，這一段只有位置 8，最小值 5 存進 `Min`。之後沿著橙色虛線移到父節點 4。',
            '現在的兩點是 8 與 4，鏈頭深度是 2 與 0，移動節點 8。鏈頭 6 到節點 8 是位置 5 到 6，最小值 1，`Min` 變成 1。之後移到鏈頭 6 的父節點 2。',
            '現在的兩點是 2 與 4，鏈頭都是 1，在同一條重鏈上，不必再移動。兩點之間是位置 1 到 3，最小值 2，`Min` 維持 1。']
    seg, dist, best = T.query(A0, B0)
    assert [x[2:5] for x in seg] == [(8, 8, 5), (5, 6, 1), (1, 3, 2)] and best == 1
    assert [T.low(l, r) for _, _, l, r, _, _ in seg] == [min(T.near[v] for v in T.at[l:r + 1]) for _, _, l, r, _, _ in seg]
    done, now = [], None
    for k, (a, b, l, r, m, up) in enumerate(seg):
        part = T.at[l:r + 1]
        assert set(two.now) == {a, b}
        two.judge(a, up)
        s.phase(700)
        _paint(g, arr, T, ROUTE, done, part, (up, T.head[a]) if up else None)
        new = m if now is None else min(now, m)
        low.set(new, 'plain' if new == now else 'warm')
        now = new
        s.step(caps[k])
        low.set(style='plain')
        done += part
        if up:
            two.jump(a, up)
        _paint(g, arr, T, ROUTE, done)
    two.g.hide()
    for h in lab:
        lab[h].hide()
    for l, r, m in sorted(x[2:5] for x in seg):
        arr.brace(l, r, f'最小值 {m}', color=C.G, fs=14, fw=600, sw=2)
    low.set(now, 'ok')
    s.step('路徑上的 6 個節點恰好拆成 [8, 8]、[5, 6]、[1, 3] 三段連續的位置，沒有遺漏也沒有重複。三段的最小值再取最小，得到 1。')
    return s


def deeper():
    """同一時刻的兩種選擇：移動鏈頭較淺的一端，會把 LCA 上方的節點併進來。"""
    s = Scene('目前的兩點是 8 與 4，LCA 是節點 2。左圖移動鏈頭較淺的節點 4，由鏈頭 1 到 4 的一段包含不在路徑上的節點 1；右圖移動鏈頭較深的節點 8，由鏈頭 6 到 8 的一段全部在路徑上')
    lca, (a, b) = 2, T.query(A0, B0)[0][1][:2]
    route = T.path(a, b)
    assert (a, b, route) == (8, 4, [8, 6, 2, 3, 4]) and T.dep[T.head[a]] > T.dep[T.head[b]]
    k = {1: 150, 2: 150, 3: 150, 4: 150, 5: 150, 6: 242, 8: 242, 7: 312, 9: 76}
    for v, x in ((b, 0), (a, 376)):
        h = T.head[v]
        part = T.at[T.pos[h]:T.pos[v] + 1]
        out = [u for u in part if u not in route]
        assert out == ([] if v == a else [1]) and (lca in part) == (v == b)
        pos = {u: (x + k[u], 84 + 56 * T.dep[u]) for u in k}
        y = pos[lca][1]
        s.mark(x + 40, 14, not out, r=11)
        s.label(x + 60, 14, f'移動節點 {v}：鏈頭 {h}，深度 {T.dep[h]}', fs=17, fw=700, anchor='start')
        s.line(x + 24, y, x + 332, y, stroke=C.G, sw=2, dash='7 5')
        g = _draw(s, T, pos, r=18, fs=16)
        s.label(x + 332, y - 14, 'LCA 的深度', fs=15, fill=C.G, fw=600, anchor='end')
        for u in g:
            g[u].style('bad' if u in out else 'warm' if u in part else 'pale' if u in route else 'plain')
        for i, j in T.edges:
            if i in part and j in part:
                g.edge(i, j).path.set(stroke=C.R if i in out or j in out else C.O)
        for u in (a, b):
            _ring(s, *pos[u], 18)
    s.legend(150, 352, [('pale', '路徑上的節點'), ('warm', '要併入的一段'), ('bad', '不在路徑上，不能併入')], fs=15, gap=30)
    return s


def sparse():
    """稀疏表：兩段長度 2 的區間蓋住位置 1 到 3。"""
    l, r = 1, 3
    k = (r - l + 1).bit_length() - 1
    p, q = T.sp[k][l], T.sp[k][r - (1 << k) + 1]
    assert k == 1 and (p, q) == (2, 3) and min(p, q) == T.low(l, r) == 2
    s = Scene('查詢位置 1 到 3 的最小值：長度 2 的兩段 [1, 2] 與 [2, 3] 重疊在位置 2，最小值分別是 2 與 3，取較小的 2')
    arr = s.arr(96, 40, [T.near[v] for v in T.at], first=0, size=54, h=42, gap=6, fs=18, style='plain')
    s.mono(84, 61, 'sp[0]', fs=14, fill=C.MUTED, anchor='end')
    s.mono(84, 94, 'pos', fs=13, fill=C.MUTED, anchor='end')
    for i in range(l, r + 1):
        arr[i].style('soft')
    arr[2].style('warm')
    arr.brace(l, r, 'rangeMin(1, 3)', down=False, color=C.INK3, fs=15, mono=True, fw=600)
    for i, y, m, st in ((l, 116, p, 'on'), (r - 1, 158, q, 'tealfill')):
        a, b = arr[i].x, arr[i + 1].x + 54
        s.cell(a, y, b - a, 32, m, st, 17)
        s.mono(b + 14 if i == l else b + 14, y + 16, f'sp[1][{i}] = min({_val(i)}, {_val(i + 1)})', fs=15, anchor='start', fw=600, fill=C.V if st == 'on' else C.T)
    s.mono(arr[1].x, 214, f'min({p}, {q}) = {min(p, q)}', fs=17, anchor='start', fw=700, fill=C.G)
    return s


def _val(i):
    return T.near[T.at[i]]


SPOS = {1: (110, 34), 3: (110, 98), 2: (110, 162), 4: (110, 226), 5: (196, 162)}
assert all(SPOS[v][1] == 34 + 64 * S.dep[v] for v in SPOS)


def bfs():
    """範例的多源 BFS：兩個金幣節點同時當起點。"""
    s = Scene('範例的樹以節點 1、4 同時當起點做 BFS，節點 1 到 5 的 coinDist 依序是 0、1、1、0、2')
    g = _draw(s, S, SPOS)
    _coins(s, S, SPOS)
    for e in S.edges:
        g.edge(*e).path.set(stroke=C.LINE2, sw=2, dash='1 0')
    num = {v: g.tag(v, '', 'right' if v == 5 else 'left', fs=19, color=C.INK3) for v in g}
    q = s.queue(360, 96, 3, w=52, h=42, gap=8, title='佇列，由左側取出', fs=18)
    s.label(348, 124, '節點', fs=14, fill=C.MUTED, anchor='end')
    s.mono(348, 170, 'coinDist', fs=14, fill=C.MUTED, anchor='end')

    def push(v):
        num[v].set(text=S.near[v], fill=C.O)
        g[v].style('pale')
        q.push(v).g.mono(26, 67, S.near[v], fs=16, fill=C.INK3, fw=700)

    for v in S.coins:
        push(v)
    s.step('範例的樹，左上角有青色小圓的節點 1、4 有金幣，`coinDist` 是 0，一開始就一起放進佇列。節點旁的數字是 `coinDist`，沒有數字代表還沒走到。')
    caps = ['取出節點 1，把節點 1 標成紫色。鄰居 3 還沒有數字，設為 0 + 1 = 1，放進佇列。橙色是剛寫上的數字，綠色是處理完的節點。',
            '取出節點 4。鄰居 2 還沒有數字，設為 0 + 1 = 1，放進佇列。',
            '取出節點 3。鄰居 2、1 已經有數字，不再更動；鄰居 5 還沒有數字，設為 1 + 1 = 2，放進佇列。',
            '依序取出節點 2 與 5，鄰居都已經有數字。佇列清空，每個節點的 `coinDist` 都求出來了。']
    assert [(v, new) for v, new, _ in S.log] == [(1, [3]), (4, [2]), (3, [5]), (2, []), (5, [])]
    last = None
    for k, (v, new, rest) in enumerate(S.log):
        for u in g:
            num[u].set(fill=C.INK3)
        for e in S.edges:
            g.edge(*e).path.set(stroke=C.LINE2, sw=2)
        if last:
            g[last].style('ok')
        assert q.pop() == v
        g[v].style('on')
        s.phase(500)
        for u in new:
            g.edge(v, u).path.set(stroke=C.O, sw=3.2)
            push(u)
        assert q.values() == rest and [S.near[u] for u in rest] == sorted(S.near[u] for u in rest)
        last = v
        if k == 3:
            s.phase(700)
        elif k < 3:
            s.step(caps[k])
    g[last].style('ok')
    for u in g:
        num[u].set(fill=C.G)
    s.step(caps[3])
    return s


def run():
    """範例的四筆詢問：拆成區間、取最小值，再把實際的走法畫出來。"""
    s = Scene('範例的四筆詢問：1 5 的答案是 2 + 2 × 0 = 2，3 2 是 1 + 2 × 1 = 3，4 4 是 0 + 2 × 0 = 0，5 5 是 0 + 2 × 2 = 4')
    g = _draw(s, S, SPOS)
    for d in range(4):
        s.label(12, 34 + 64 * d, f'深度 {d}', fs=13, fill=C.MUTED, anchor='start')
    arr, _ = _row(s, S, 306, 52, w=48)
    for h in (1, 5):
        c = [v for v in S.at if S.head[v] == h]
        arr.brace(S.pos[c[0]], S.pos[c[-1]], f'鏈頭 {h}', color=C.INK3, fs=13, sw=1.6)
    ops = s.ops(612, 52, [f'{a} {b}' for a, b in ASK], w=52, h=32, gap=10, heads=('詢問', '答案'))
    dist = s.var(306, 176, 'dist', '', w=50, h=38, namew=0, style='plain')
    low = s.var(424, 176, 'Min', '', w=50, h=38, namew=0, style='plain')
    text = s.mono(306, 246, '', fs=18, fw=700, anchor='start', fill=C.G)
    rings = [_ring(s, *SPOS[1]).hide() for _ in range(2)]
    _coins(s, S, SPOS)
    s.step('範例的樹有兩條重鏈，鏈頭是 1 與 5。陣列依位置 `pos` 排列，格子裡是前一個動畫求出的 `coinDist`。右側是四筆詢問。')
    caps = [['詢問 1 5。鏈頭是 1 與 5，深度是 0 與 2，移動鏈頭較深的節點 5。這一段只有位置 4，`Min` 是 2，之後沿著橙色虛線移到父節點 3。',
             '節點 1 與 3 在同一條重鏈上，併入位置 0 到 1，最小值是 0，`Min` 變成 0。較淺的節點 1 是 LCA，`dist` 是 0 + 2 − 2 × 0 = 2。',
             '答案是 2 + 2 × 0 = 2。起點 1 本身有金幣，沿著路徑走 1 → 3 → 5 即可，不必離開路徑。'],
            ['詢問 3 2。兩點在同一條重鏈上，併入位置 1 到 2，兩格都是 1，`Min` 是 1。較淺的節點 3 是 LCA，`dist` 是 1 + 2 − 2 × 1 = 1。',
             '答案是 1 + 2 × 1 = 3。走法是 3 → 1 → 3 → 2：先到節點 1 拿金幣再返回，橙色的邊去程與回程各走一次，最後走紫色的邊到節點 2。'],
            ['詢問 4 4。起點與終點相同，路徑只有節點 4，位置 3 的值是 0，`dist` 是 3 + 3 − 2 × 3 = 0。節點 4 本身有金幣，答案是 0 + 2 × 0 = 0。'],
            ['詢問 5 5。起點與終點也相同，路徑只有節點 5。位置 4 的值是 2，代表最近的金幣在 2 條邊之外。`dist` 是 2 + 2 − 2 × 2 = 0。',
             '答案是 0 + 2 × 2 = 4。走法是 5 → 3 → 1 → 3 → 5，兩條邊都是去程與回程各走一次。四筆答案依序是 2、3、0、4。']]
    for k, (a, b) in enumerate(ASK):
        seg, far, best = S.query(a, b)
        route, say = S.path(a, b), iter(caps[k])
        ops.now(k)
        dist.set('', 'plain')
        low.set('', 'plain')
        text.set(text='')
        for ring, v in zip(rings, (a, b)):
            ring.move(*SPOS[v]).show()
        _paint(g, arr, S, route)
        s.phase(700)
        done, now, two = [], None, [a, b]
        for x, _, l, r, m, up in seg:
            part = S.at[l:r + 1]
            _paint(g, arr, S, route, done, part, (up, S.head[x]) if up else None)
            new = m if now is None else min(now, m)
            low.set(new, 'plain' if new == now else 'warm')
            now = new
            if not up:
                dist.set(far, 'warm')
                break
            s.step(next(say))
            done += part
            rings[two.index(x)].move(*SPOS[up])
            two[two.index(x)] = up
            low.set(style='plain')
            _paint(g, arr, S, route, done)
            s.phase(600)
        assert now == best and far + 2 * best == OUT[k]
        result = f'dist + 2 × Min = {far} + 2 × {best} = {OUT[k]}'
        if len(caps[k]) > len(seg):
            s.step(next(say))
        else:
            s.phase(900)
        dist.set(style='plain')
        low.set(style='plain')
        for ring in rings:
            ring.hide()
        _paint(g, arr, S, route)
        walk = S.walk(a, b)
        leave = next(v for v in route if S.near[v] == best)
        for cell in (g[leave], arr[S.pos[leave]]):
            cell.style('ok')
        arrows = []
        for u, v in zip(walk, walk[1:]):
            on = u in route and v in route
            arrows.append(g.link(u, v, 30, 'on' if on else 'warm', dash=None, head=9))
            s.phase(350)
        assert len(arrows) == OUT[k]
        text.set(text=result)
        ops.out(k, OUT[k])
        s.step(next(say))
        assert next(say, None) is None
        for x in arrows:
            x.hide()
    return s
