from viz import *

N = 5
SAMPLE = [(1, 2), (1, 3), (4, 5)]
OUT = [(4, 2), (3, 3), (2, 3)]


class _Dsu:
    """與 AC 程式相同：路徑壓縮與按大小合併。"""

    def __init__(self, n):
        self.parent, self.sz = list(range(n + 1)), [1] * (n + 1)
        self.components, self.Max = n, 1

    def path(self, x):
        """從 x 沿著 parent 走到樹根經過的點，不做壓縮。"""
        p = [x]
        while self.parent[p[-1]] != p[-1]:
            p.append(self.parent[p[-1]])
        return p

    def find(self, x):
        p = self.path(x)
        for v in p:
            self.parent[v] = p[-1]
        return p[-1]

    def add(self, a, b):
        """新建道路 a-b，回傳（是否合併, 新集合的大小）。"""
        a, b = self.find(a), self.find(b)
        if a == b:
            return False, self.sz[a]
        if self.sz[a] < self.sz[b]:
            a, b = b, a
        self.parent[b] = a
        self.sz[a] += self.sz[b]
        self.components -= 1
        self.Max = max(self.Max, self.sz[a])
        return True, self.sz[a]

    def sets(self):
        out = {}
        for v in range(1, len(self.parent)):
            out.setdefault(self.path(v)[-1], []).append(v)
        return {tuple(x) for x in out.values()}


def _hull(points, d):
    """把一群點包在一起的圓角外框，每個點到外框的距離是 d。圓弧經過正上、正下、正左、正右時都放一個端點，畫布才量得到範圍。"""
    ps, q = sorted(set(points)), math.pi / 2

    def half(seq):
        h = []
        for p in seq:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) <= (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]):
                h.pop()
            h.append(p)
        return h[:-1]

    h = half(ps) + half(ps[::-1]) or ps
    out = [math.atan2(y2 - y1, x2 - x1) - q for (x1, y1), (x2, y2) in zip(h, h[1:] + h[:1])]   # 每條邊朝外的方向
    at = lambda v, a: f'{num(v[0] + d * math.cos(a))} {num(v[1] + d * math.sin(a))}'
    path = 'M' + at(h[0], out[-1])
    for k, v in enumerate(h):
        a = out[k - 1]
        b = a + ((out[k] - a) % math.tau or math.tau)
        stops = [j * q for j in range(math.floor(a / q + 1e-9) + 1, math.ceil(b / q - 1e-9))] + [b]
        path += ''.join(f' A{num(d)} {num(d)} 0 0 1 {at(v, t)}' for t in stops)
        path += f' L{at(h[(k + 1) % len(h)], b)}'
    return path + ' Z'


def run():
    """範例推演：每天新建一條道路，更新連通塊數量與最大的大小。最後加一天自訂的道路，兩端已在同一塊。"""
    s = Scene('五座城市每天新建一條道路：1-2、1-3、4-5 各讓連通塊少一個，輸出 4 2、3 3、2 3；自訂的第四天新建 2-3，兩端已在同一塊，數值不變，仍輸出 2 3')
    pos = {1: (130, 48), 2: (56, 152), 3: (204, 152), 4: (352, 48), 5: (352, 152)}
    days = SAMPLE + [(2, 3)]
    d, hist = _Dsu(N), []
    for a, b in days:
        merged, size = d.add(a, b)
        hist.append((merged, size, d.components, d.Max, d.sets()))
    assert [h[2:4] for h in hist] == OUT + [(2, 3)] and [h[0] for h in hist] == [True, True, True, False]
    groups = {(v,) for v in pos} | {g for h in hist for g in h[4]}
    blob = {g: s.path(_hull([pos[v] for v in g], 34), fill=C.TL, stroke=C.TM, sw=1.8, join='round', op=1 if len(g) == 1 else 0)
            for g in sorted(groups, key=len, reverse=True)}
    size = {g: s.label(sum(pos[v][0] for v in g if pos[v][1] > 100) / sum(pos[v][1] > 100 for v in g), 202, f'{len(g)} 座', fs=16, fill=C.T, fw=700, op=0)
            for g in groups if len(g) > 1}
    g = s.graph(pos, days, r=22, fs=19)
    for e in days:
        g.edge(*e).hide()
    comp = s.var(452, 48, 'components', N, w=60, h=38, fs=16, namew=112)
    Max = s.var(452, 104, 'Max', 1, w=60, h=38, fs=16, namew=112)
    X = lambda k: 116 + k * 116
    s.label(62, 266, '新道路', fs=15, fill=C.MUTED)
    s.label(62, 312, '輸出', fs=15, fill=C.MUTED)
    road = [s.cell(X(k), 247, 100, 38, f'{a}-{b}', 'plain', fs=18) for k, (a, b) in enumerate(days)]
    out = [s.cell(X(k), 293, 100, 38, '', 'ghost', fs=18) for k in range(len(days))]
    for k in range(len(days)):
        s.label(X(k) + 50, 234, f'第 {k + 1} 天' + ('（自訂）' if k == 3 else ''), fs=14, fill=C.MUTED)
    s.step('圓圈是城市，青框圈出同一個連通塊。一開始沒有道路，5 座城市各自一塊，所以連通塊數量 `components` 是 5，最大的大小 `Max` 是 1。')
    caps = ['第 1 天新建 1-2。兩端在不同的框，合併成一塊，大小是 1 + 1 = 2。`components` 減 1 變成 4，`Max` 變成 2，輸出 4 2。',
            '第 2 天新建 1-3。兩端在不同的框，合併後的大小是 2 + 1 = 3。`components` 變成 3，`Max` 變成 3，輸出 3 3。',
            '第 3 天新建 4-5。合併後的大小是 1 + 1 = 2，沒有比 `Max` 大，所以 `Max` 維持 3。`components` 變成 2，輸出 2 3，範例到此結束。',
            '自訂的第 4 天新建 2-3。兩端已經在同一個框，沒有合併，兩個數值都不變，但是當天仍然要輸出一行，內容是 2 3。']
    shown = {(v,) for v in pos}
    for k, ((a, b), (merged, _, c, m, now)) in enumerate(zip(days, hist)):
        if k:
            road[k - 1].style('dim')
            out[k - 1].style('ok')
            comp.set(style='soft')
            Max.set(style='soft')
            g.edge(*days[k - 1]).style('ink')
        road[k].style('on')
        g.edge(a, b).show().style('on')
        g[a].style('on')
        g[b].style('on')
        s.phase(900)
        g[a].style('plain')
        g[b].style('plain')
        for x in shown - now:
            blob[x].hide()
            if x in size:
                size[x].hide()
        for x in now - shown:
            blob[x].show()
            size[x].show()
        s.phase(700) if merged else None
        shown = now
        before = hist[k - 1][2:4] if k else (N, 1)
        comp.set(c, 'warm' if c != before[0] else 'soft')
        Max.set(m, 'warm' if m != before[1] else 'soft')
        out[k].text(f'{c} {m}').style('okfill')
        s.step(caps[k])
    return s


class _Forest:
    """並查集的樹：箭頭從城市指向 parent，深色是樹根，旁邊寫 sz。"""

    def __init__(self, s, d, pos):
        self.s, self.d, self.pos, self.r = s, d, dict(pos), 22
        self.arrow = {v: s.arrow(0, 0, 1, 1, stroke=C.INK3, sw=2.2, head=9, op=0) for v in pos}
        self.node = {v: s.cell(x - 22, y - 22, 44, 44, v, 'teal', 19, 22) for v, (x, y) in pos.items()}
        self.sz = {v: s.mono(0, 0, '', fs=17, fill=C.T, anchor='start', fw=700) for v in pos}
        self.draw()

    def draw(self, show=True):
        """依目前的 parent 重畫箭頭與樹根。"""
        for v, (x, y) in self.pos.items():
            p = self.d.parent[v]
            self.node[v].move(x - 22, y - 22)
            self.node[v].style('tealfill' if p == v else 'teal')
            self.sz[v].set(text=f'sz[{v}] = {self.d.sz[v]}' if p == v else '', x=x + 32, y=y)
            if p == v:
                self.arrow[v].to(x, y, x + 1, y).hide()      # 先藏在城市底下，成為別人的子節點時從這裡伸出去
                continue
            px, py = self.pos[p]
            L = math.hypot(px - x, py - y)
            ux, uy = (px - x) / L, (py - y) / L
            self.arrow[v].to(x + ux * 23, y + uy * 23, px - ux * 26, py - uy * 26).set(stroke=C.INK3, sw=2.2).show()

    def mark(self, path, color, style):
        for v in path:
            self.node[v].style(style)
        for v in path[:-1]:
            self.arrow[v].set(stroke=color, sw=3.4)


def tree():
    """並查集內部：小的集合接到大的底下，find 之後壓縮路徑。"""
    d = _Dsu(N)
    for a, b in SAMPLE:
        d.add(a, b)
    assert d.parent[1:] == [1, 1, 1, 4, 4] and (d.sz[1], d.sz[4]) == (3, 2)
    s = Scene('並查集的樹：範例結束時 2、3 指向樹根 1，5 指向樹根 4。新建 5-2 時把較小的樹根 4 接到 1 底下；新建 5-3 時 find(5) 經過 4 走到 1，之後 5 直接指向 1')
    f = _Forest(s, d, {1: (170, 44), 2: (60, 156), 3: (170, 156), 4: (400, 44), 5: (400, 156)})
    t1 = s.label(40, 318, '', fs=17, fw=700, mono=True, anchor='start', fill=C.V)
    t2 = s.label(330, 318, '', fs=17, fw=700, mono=True, anchor='start', fill=C.O)
    s.step('範例結束時的並查集，有兩棵樹。箭頭是 `parent`，深色是樹根，代表整個連通塊；`sz` 是連通塊的大小，記在樹根。')
    pa, pb = d.path(5), d.path(2)
    assert pa == [5, 4] and pb == [2, 1]
    f.mark(pa, C.V, 'on')
    t1.set(text='find(5)：5 → 4')
    s.phase(800)
    f.mark(pb, C.O, 'warmfill')
    t2.set(text='find(2)：2 → 1')
    s.step('自訂的新道路 5-2。從 5 沿著箭頭走到樹根 4，從 2 走到樹根 1。樹根不同，所以兩端在不同的連通塊，需要合併。')
    assert d.sz[4] < d.sz[1]
    f.draw()
    t1.set(text='sz[4] < sz[1]')
    t2.set(text='')
    for v in (4, 1):
        f.node[v].style('on')
    s.phase(900)
    d.add(5, 2)
    assert d.parent[1:] == [1, 1, 1, 1, 4] and d.sz[1] == 5 and d.components == 1
    f.pos.update({4: (280, 156), 5: (280, 262)})
    f.draw()
    f.arrow[4].set(stroke=C.V, sw=3.4)
    t1.set(text='parent[4] = 1')
    s.step('4 的那一塊有 2 座，1 的那一塊有 3 座，把小的接到大的底下。只要讓樹根 4 指向 1，整棵樹就一起併過去，`sz[1]` 變成 3 + 2 = 5。')
    f.draw()
    pa, pb = d.path(5), d.path(3)
    assert pa == [5, 4, 1] and pb == [3, 1]
    t1.set(text='find(5)：5 → 4 → 1')
    f.mark(pa, C.V, 'on')
    s.phase(800)
    f.arrow[3].set(stroke=C.O, sw=3.4)
    f.node[3].style('warmfill')
    t2.set(text='find(3)：3 → 1')
    s.step('自訂的新道路 5-3。從 5 要走兩步，先到 4，再到樹根 1；從 3 走一步也到 1。樹根相同，兩端已在同一塊，不必合併。')
    merged, _ = d.add(5, 3)
    assert not merged and d.parent[1:] == [1, 1, 1, 1, 1]
    f.pos[5] = (390, 156)
    f.draw()
    f.arrow[5].set(stroke=C.V, sw=3.4)
    t1.set(text='parent[5] = 1')
    t2.set(text='')
    s.step('`find(5)` 走到樹根之後，回傳之前還會把路過的城市都改成直接指向樹根。5 原本指向 4，現在指向 1，這稱為路徑壓縮。')
    f.draw()
    f.mark(d.path(5), C.V, 'on')
    t1.set(text='find(5)：5 → 1')
    s.step('下一次再查詢 5，只要走一步就到樹根。樹越矮，`find` 走的步數越少。')
    return s
