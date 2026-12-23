"""2080 Fixed-Length Paths I：經過重心的路徑長度是兩段距離相加，以 counter 一次配對一批節點，刪除重心後各塊重複。"""
from viz import C, Scene, num, rooted, tree_pos

EDGES, K, OUT = [(1, 2), (2, 3), (3, 4), (3, 5)], 2, 4  # 範例
TREE = [(1, 2), (1, 3), (2, 4), (3, 5), (4, 6), (4, 7), (5, 8), (5, 9), (9, 10)]  # 自訂的樹，10 個節點


class _Tree:
    """與 AC 程式相同的函式，cur 與 counter 另外記下是哪些節點。"""

    def __init__(self, edges):
        self.edges = edges
        self.adj = {v: [] for v in range(1, len(edges) + 2)}
        for a, b in edges:
            self.adj[a].append(b)
            self.adj[b].append(a)
        self.gone, self.sz = set(), {}

    def size(self, u, p=0):
        self.sz[u] = 1 + sum(self.size(v, u) for v in self.adj[u] if v != p and v not in self.gone)
        return self.sz[u]

    def centroid(self, u):
        total, p = self.size(u), 0
        while True:
            nxt = [v for v in self.adj[u] if v != p and v not in self.gone and self.sz[v] > total // 2]
            if not nxt:
                return u
            p, u = u, nxt[0]

    def block(self, u):
        out = [u]
        for v in out:
            out += [w for w in self.adj[v] if w not in self.gone and w not in out]
        return sorted(out)

    def collect(self, v, c, limit):
        """回傳 at，at[d] 是子樹中與 c 距離為 d 的節點，走到距離 limit 為止。"""
        at = [[]]

        def dfs(u, p, d):
            if len(at) == d:
                at.append([])
            at[d].append(u)
            if d < limit:
                for w in self.adj[u]:
                    if w != p and w not in self.gone:
                        dfs(w, u, d + 1)

        dfs(v, c, 1)
        return at

    def way(self, a, b):
        """a 到 b 的路徑，依序列出節點。"""
        stack = [[a]]
        while stack:
            p = stack.pop()
            if p[-1] == b:
                return p
            stack += [p + [w] for w in self.adj[p[-1]] if w not in p]

    def count(self, lo, hi, only=None):
        """暴力計算 lo 到 hi 條邊的路徑數；only 不是 None 時只算經過該節點的路徑。"""
        vs = sorted(self.adj)
        ways = [self.way(a, b) for a in vs for b in vs if a < b]
        return sum(1 for w in ways if lo <= len(w) - 1 <= hi and (only is None or only in w))


def _add(counter, at):
    """把 at 加進 counter，兩者都是「每個距離有哪些節點」。"""
    while len(counter) < len(at):
        counter.append([])
    for d in range(1, len(at)):
        counter[d] = counter[d] + at[d]


class _Levels:
    """以重心為根的樹，同一列的節點與重心的距離相同。"""

    def __init__(self, s, tree, c, x, y, dx, dy, right=None):
        self.tree, self.c = tree, c
        kids, _ = rooted(tree.edges, c)
        self.pos = tree_pos(kids, c, x, y, dx, dy)
        xs = [p[0] for p in self.pos.values()]
        deep = round((max(p[1] for p in self.pos.values()) - y) / dy)
        end = (right or max(xs) + 34)
        for d in range(deep + 1):
            s.line(min(xs) - 30, y + d * dy, end, y + d * dy, stroke=C.LINE, sw=1.2, dash='3 5')
            s.label(end + 6, y + d * dy, f'距離 {d}', fs=13, fill=C.MUTED, anchor='start')
        self.g = s.graph(self.pos, tree.edges)
        self.end = end + 52

    def paint(self, now=(), old=(), off=(), ends=(), ways=()):
        """now 是目前子樹的節點，old 是已在 counter 中的節點，off 是不走訪或已刪除的節點，
        ends 是 (目前子樹的端點, 先前的端點)，ways 是要標出的路徑。"""
        new_end, old_end = ends or ((), ())
        for v in self.g:
            self.g[v].style('warmfill' if v in new_end else 'tealfill' if v in old_end and v != self.c else 'on' if v == self.c else
                            'dim' if v in off else 'warm' if v in now else 'teal' if v in old else 'plain')
        hot = {frozenset(e) for w in ways for e in zip(w, w[1:])}
        for a, b in self.tree.edges:
            self.g.edge(a, b).style('on' if frozenset((a, b)) in hot else 'dim' if a in off or b in off else 'idle')


class _Board:
    """counter 與 cur 兩列，索引是與重心的距離；link 連接要配對的兩格。"""
    W, GAP, H = 48, 8, 42

    def __init__(self, s, x, y, n, m=None, dy=112):
        self.s, self.x, self.n = s, x, n
        self.y1, self.y2 = y, y + dy
        self.link = s.path(self._d(0, 0), stroke=C.V, sw=3.4, cap='round')
        self.link.hide()
        self.counter = [s.cell(self.cx(i) - self.W / 2, self.y1, self.W, self.H, '', 'ghost', 18) for i in range(n)]
        self.cur = [s.cell(self.cx(i) - self.W / 2, self.y2, self.W, self.H, '', 'ghost', 18) for i in range(m or n)]
        for i in range(n):
            s.mono(self.cx(i), self.y1 - 13, i, fs=13, fill=C.MUTED)
        for i in range(m or n):
            s.mono(self.cx(i), self.y2 + self.H + 13, i, fs=13, fill=C.MUTED)
        s.mono(x - 12, self.y1 + self.H / 2, 'counter', fs=15, fill=C.T, anchor='end', fw=700)
        s.mono(x - 12, self.y2 + self.H / 2, 'cur', fs=15, fill=C.O, anchor='end', fw=700)

    def cx(self, i):
        return self.x + i * (self.W + self.GAP) + self.W / 2

    def _d(self, d, e):
        return f'M{num(self.cx(d))} {num(self.y2 - 2)} L{num(self.cx(e))} {num(self.y1 + self.H + 2)}'

    def show(self, counter, at, changed=()):
        """重新填入兩列；counter 沒有的格子畫成虛框，changed 是剛改變的格子。"""
        self.link.hide()
        for i, c in enumerate(self.counter):
            if i < len(counter):
                n = len(counter[i])
                c.text(n).style('warm' if i in changed else 'teal' if n else 'plain')
        for i, c in enumerate(self.cur):
            if at is None or i >= len(at):
                c.text('').style('ghost')
            elif i == 0:
                c.text(0).style('dim')
            else:
                c.text(len(at[i])).style('warm' if at[i] else 'plain')

    def pair(self, d, e):
        """連接 cur[d] 與 counter[e]。"""
        self.link.set(d=self._d(d, e))
        self.link.show()
        self.cur[d].style('warmfill')
        self.counter[e].style('tealfill')


def legs():
    t, c, k = _Tree(TREE), 1, 3
    s = Scene('以節點 1 為 c：節點 2 與 5 在不同子樹，距離 1 加 2 就是路徑長 3；節點 3 與 5 在同一棵子樹，路徑只有 1 條邊，不經過節點 1')
    for q, (a, b) in enumerate(((2, 5), (3, 5))):
        x = 54 + 380 * q
        lv = _Levels(s, t, c, x, 78, 66, 56)
        m = x + 100
        s.label(m, 14, ('兩端在不同的子樹', '兩端在同一棵子樹')[q], fs=16, fw=700)
        s.label(m, 38, f'節點 {a} 與節點 {b}', fs=14, fill=C.INK3)
        g, way = lv.g, t.way(a, b)
        da, db = len(t.way(c, a)) - 1, len(t.way(c, b)) - 1
        assert (da + db == len(way) - 1) == (q == 0) and (c in way) == (q == 0)
        g[c].style('on')
        color = 'ok' if q == 0 else 'bad'
        for v in (a, b):
            g[v].style('okfill' if q == 0 else 'badfill')
        for u, v in zip(way, way[1:]):
            g.edge(u, v).style(color)
        if q:
            u, v = lv.pos[c], lv.pos[a]
            g.edge(c, a).path.set(stroke=C.O, sw=4, dash='6 5')
        s.mark(m - 104, 336, q == 0)
        s.label(m - 88, 336, f'{da} + {db} = {da + db}，路徑也是 {len(way) - 1} 條邊' if q == 0 else f'{da} + {db} = {da + db}，路徑只有 {len(way) - 1} 條邊',
                fs=15, fw=600, fill=C.G if q == 0 else C.R, anchor='start')
    s.line(368, 0, 368, 346, stroke=C.LINE, dash='4 5')
    return s


def pair():
    t, c, k = _Tree(TREE), 1, 3
    assert t.centroid(1) == c
    s = Scene('自訂的樹以節點 1 為重心、k = 3：依序處理節點 2 與節點 3 的子樹，每個距離 d 配對 counter 的第 3 - d 格，共找到 6 條路徑')
    lv = _Levels(s, t, c, 48, 34, 74, 62)
    bd = _Board(s, 472, 44, k + 1)
    mid = (bd.cx(0) + bd.cx(k)) / 2
    calc = s.mono(mid, 250, '', fs=16, fw=700, fill=C.V)
    av = s.var(mid - 66, 270, '答案', 0, w=54, h=36, namew=78, style='plain')
    counter, total, old, gains = [[c]], 0, [], []
    lv.paint()
    bd.show(counter, None)
    s.step('自訂的樹，紫色的節點 1 是重心 c，要數出經過 c 而且恰好 k = 3 條邊的路徑。同一列的節點與 c 的距離相同，`counter` 一開始只有 c 自己，距離是 0。')
    caps = {(2, 'cur'): '走訪節點 2 的子樹，依距離統計橙色的節點，存入 `cur`：距離 1 與距離 2 各有 1 個，距離 3 有 2 個。`cur[0]` 不使用。',
            (2, 3): '距離 1 與 2 要配對 `counter` 的第 2 格與第 1 格，兩格都還不存在，略過。距離 3 的 6 與 7 要配對距離 k - 3 = 0 的節點，也就是 c 自己，得到 2 × 1 = 2 條路徑。',
            (2, 'add'): '查詢結束之後，才把 `cur` 逐格加進 `counter`。青色是已經在 `counter` 中的節點。',
            (3, 'cur'): '走訪節點 3 的子樹，得到新的 `cur`。走到距離 3 就返回，節點 10 的距離是 4，已經超過 k，不必走訪。',
            (3, 1): '距離 1 的節點 3，要配對距離 k - 1 = 2 的節點 4，得到 1 × 1 = 1 條路徑，也就是 3–1–2–4。',
            (3, 2): '距離 2 的節點 5，要配對距離 k - 2 = 1 的節點 2，得到 1 × 1 = 1 條路徑，也就是 5–3–1–2。',
            (3, 3): '距離 3 的節點 8 與 9，要配對距離 0 的 c 自己，得到 2 × 1 = 2 條路徑。'}
    for v in t.adj[c]:
        at = t.collect(v, c, k)
        now = [w for r in at for w in r]
        off = [w for w in t.block(v) if w not in now and w != c and len(t.way(c, w)) - 1 > k and v in t.way(c, w)]
        lv.paint(now, old, off)
        bd.show(counter, at)
        s.step(caps[v, 'cur'])
        for d in range(1, len(at)):
            e = k - d
            if e >= len(counter):
                continue
            ways = [t.way(a, b) for a in at[d] for b in counter[e]]
            assert all(len(w) - 1 == k and c in w for w in ways) and len(ways) == len(at[d]) * len(counter[e])
            bd.show(counter, at)
            lv.paint(now, old, off, (at[d], counter[e]), ways)
            bd.pair(d, e)
            total += len(ways)
            gains.append(len(ways))
            calc.set(text=f'cur[{d}] × counter[{e}] = {len(at[d])} × {len(counter[e])} = {len(ways)}')
            av.set(total, 'warm')
            s.step(caps[v, d])
            av.set(style='plain')
        calc.set(text='')
        lv.paint(now, old, off)
        bd.show(counter, at)
        s.phase(300)
        _add(counter, at)
        bd.show(counter, at, [d for d in range(1, len(at)) if at[d]])
        old += now
        lv.paint([], old, off)
        if (v, 'add') in caps:
            s.step(caps[v, 'add'])
    assert total == t.count(k, k, c) == 6 and gains == [2, 1, 1, 2]
    av.set(style='ok')
    s.step('最後把這棵子樹也加進 `counter`。經過節點 1、恰好 3 條邊的路徑共有 2 + 1 + 1 + 2 = 6 條。')
    return s


def _box(s, pos, nodes, r=27):
    """框住一個連通塊。"""
    xs, ys = [pos[v][0] for v in nodes], [pos[v][1] for v in nodes]
    return s.rect(min(xs) - r, min(ys) - r, max(xs) - min(xs) + 2 * r, max(ys) - min(ys) + 2 * r, fill=C.PAPER2, stroke=C.LINE2, sw=1.6, rx=20, dash='6 5')


def split():
    k = 3
    t = _Tree(TREE)
    s = Scene('重心剖分的過程：橙色路徑 2–1–3–5 在刪除節點 1 之前計算，青色路徑 8–5–9–10 留在右側的連通塊，在刪除節點 5 之前計算')
    kids, _ = rooted(TREE)
    pos = tree_pos(kids, 1, 60, 40, 88, 66)
    one, two = [2, 1, 3, 5], [8, 5, 9, 10]
    assert t.way(2, 5) == one and t.way(8, 10) == two and len(one) - 1 == len(two) - 1 == k
    boxes = {}
    first = [_box(s, pos, [2, 4, 6, 7]), _box(s, pos, [3, 5, 8, 9, 10])]
    second = [_box(s, pos, b) for b in ([2], [6], [7], [3], [8], [9, 10])]
    for b in first + second:
        b.set(op=0)
    g = s.graph(pos, TREE)
    x0 = 420
    rows = []
    for i, (name, way, col) in enumerate((('橙色路徑', one, C.O), ('青色路徑', two, C.T))):
        y = 40 + 96 * i
        s.line(x0, y, x0 + 26, y, stroke=col, sw=5)
        s.label(x0 + 36, y, name, fs=15, anchor='start', fw=600)
        s.mono(x0 + 104, y, '–'.join(map(str, way)), fs=16, anchor='start', fw=600)
        rows.append(s.label(x0 + 36, y + 28, '尚未計算', fs=15, anchor='start', fill=C.MUTED, fw=600))

    def paint(gone=(), now=(), cut=()):
        for v in g:
            g[v].style('dim' if v in gone else 'on' if v in now else 'plain')
        for a, b in TREE:
            e = g.edge(a, b)
            in1 = (a, b) in zip(one, one[1:]) or (b, a) in zip(one, one[1:])
            in2 = (a, b) in zip(two, two[1:]) or (b, a) in zip(two, two[1:])
            if a in gone or b in gone:
                e.style('dim')
            elif in1 and 1 not in cut:
                e.path.set(stroke=C.O, sw=5)
            elif in2 and 2 not in cut:
                e.path.set(stroke=C.T, sw=5)
            else:
                e.style('idle')

    paint()
    s.step('自訂的樹，k = 3。追蹤兩條恰好 3 條邊的路徑：橙色是 2–1–3–5，青色是 8–5–9–10，觀察各在哪一步被計算。')
    c = t.centroid(1)
    assert c == 1
    paint(now=[c])
    s.step('整棵樹的重心是節點 1：刪除它之後，剩下的兩塊有 4 個與 5 個節點，都不超過 10 的一半。')
    assert c in one and c not in two
    rows[0].set(text='在節點 1 計算', fill=C.G)
    s.step('數出經過節點 1 的路徑。橙色路徑經過節點 1，在這裡被計算；青色路徑不經過節點 1，還沒有被計算。')
    t.gone.add(c)
    got = [t.block(v) for v in t.adj[c]]
    assert got == [[2, 4, 6, 7], [3, 5, 8, 9, 10]]
    s.phase(300)
    paint(gone=[1], cut=[1])
    for b in first:
        b.set(op=1)
    s.step('刪除節點 1，剩下左右兩塊。橙色路徑被切斷，之後不會再被計算；青色路徑的節點都在右側這一塊，仍然完整。')
    cs = [t.centroid(v) for v in t.adj[c]]
    assert cs == [4, 5]
    paint(gone=[1], now=cs, cut=[1])
    s.step('兩塊各自找出重心，左側是節點 4，右側是節點 5，再分別數出經過重心的路徑。')
    assert 5 in two
    rows[1].set(text='在節點 5 計算', fill=C.G)
    s.phase(400)
    s.step('青色路徑經過節點 5，在這裡被計算。左側這一塊只有 4 個節點，經過節點 4 的路徑最長是 2 條邊，沒有 3 條邊的路徑。')
    here = [t.count(k, k, 1)]
    u = _Tree(TREE)
    u.gone = {1}
    for b, q in zip(got, cs):
        ways = [t.way(a, d) for a in b for d in b if a < d]
        here.append(sum(1 for w in ways if len(w) - 1 == k and q in w))
    assert here == [6, 0, 2] and sum(here) == t.count(k, k) == 8
    t.gone |= set(cs)
    rest = [t.block(v) for q in cs for v in t.adj[q] if v not in t.gone]
    assert sorted(rest) == sorted([[2], [6], [7], [3], [8], [9, 10]]) and all(len(b) <= k for b in rest)
    s.phase(300)
    paint(gone=[1, 4, 5], cut=[1, 2])
    for b in first:
        b.set(op=0)
    for b in second:
        b.set(op=1)
    s.step('刪除 4 與 5，青色路徑也被切斷。剩下的每一塊最多 2 個節點，不可能有 3 條邊的路徑，到此結束。兩條路徑都恰好被計算一次。')
    return s


def layers():
    n = 8
    t = _Tree([(i, i + 1) for i in range(1, n)])
    good, blocks = [], [1]
    while blocks:
        row, nxt = [], []
        for v in blocks:
            row.append((t.block(v), t.centroid(v)))
        for _, c in row:
            t.gone.add(c)
        for _, c in row:
            nxt += [w for w in t.adj[c] if w not in t.gone]
        good.append(row)
        blocks = nxt
    bad = [[(list(range(i, n + 1)), i)] for i in range(1, n + 1)]
    cost = [sum(len(b) for row in side for b, _ in row) for side in (bad, good)]
    assert (len(bad), len(good), cost) == (8, 4, [36, 21])
    s = Scene('8 個節點的鏈：每次刪除最左端的節點要 8 層，共走訪 36 個節點；每次刪除重心只要 4 層，共走訪 21 個節點')
    u, dy = 27, 34
    for q, side in enumerate((bad, good)):
        x = 60 + 360 * q
        s.label(x + 4 * u, 12, ('每次刪除最左端的節點', '每次刪除重心')[q], fs=16, fw=700)
        for i, row in enumerate(side):
            y = 34 + dy * i
            s.label(x - 12, y + 13, f'第 {i + 1} 層', fs=13, fill=C.MUTED, anchor='end')
            live = {v: c for b, c in row for v in b}
            for v in range(1, n + 1):
                s.cell(x + (v - 1) * u + 1, y, u - 2, 26, v, 'on' if live.get(v) == v else 'pale' if v in live else 'dim', 14, rx=4)
            s.label(x + n * u + 10, y + 13, f'{len(live)} 個', fs=14, fill=C.INK3, anchor='start')
        y = 34 + dy * len(side) + 12
        s.label(x + 4 * u, y, f'{len(side)} 層，共走訪 {cost[q]} 個節點', fs=15, fw=600, fill=C.G if q else C.R)
    s.line(332, 0, 332, 34 + dy * 8 + 24, stroke=C.LINE, dash='4 5')
    return s


def run():
    t, k = _Tree(EDGES), K
    c = t.centroid(1)
    assert c == 3
    s = Scene('範例的樹以節點 3 為重心、k = 2：依序處理節點 2、4、5 的子樹，新增 1、1、2 條路徑，答案是 4')
    lv = _Levels(s, t, c, 56, 40, 84, 72)
    bd = _Board(s, 440, 44, k + 1)
    mid = (bd.cx(0) + bd.cx(k)) / 2
    calc = s.mono(mid, 250, '', fs=16, fw=700, fill=C.V)
    av = s.var(mid - 66, 270, '答案', 0, w=54, h=36, namew=78, style='plain')
    counter, total, old, gains = [[c]], 0, [], []
    lv.paint()
    bd.show(counter, None)
    s.step('範例的 5 個節點中，重心 c 是節點 3，把它畫在最上方。k = 2，`counter` 一開始只有 c 自己。')
    caps = {(2, 2): '走訪節點 2 的子樹：2 的距離是 1，1 的距離是 2。距離 2 的節點 1 配對距離 k - 2 = 0 的 c 自己，得到 1 條路徑 1–2–3。',
            (2, 'add'): '把 `cur` 加進 `counter`，現在距離 0、1、2 各有 1 個節點。',
            (4, 1): '節點 4 的子樹只有它自己，距離是 1，配對距離 k - 1 = 1 的節點 2，得到 1 條路徑 2–3–4。',
            (4, 'add'): '把節點 4 加進 `counter`，距離 1 的節點變成 2 與 4，共 2 個。',
            (5, 1): '節點 5 的距離也是 1，配對距離 1 的節點 2 與 4，一次得到 1 × 2 = 2 條路徑：2–3–5 與 4–3–5。'}
    found = []
    for v in t.adj[c]:
        at = t.collect(v, c, k)
        now = [w for r in at for w in r]
        lv.paint(now, old)
        bd.show(counter, at)
        s.phase(700)
        for d in range(1, len(at)):
            e = k - d
            if e >= len(counter):
                continue
            ways = [t.way(a, b) for a in at[d] for b in counter[e]]
            assert all(len(w) - 1 == k and c in w for w in ways)
            found += [tuple(w) for w in ways]
            bd.show(counter, at)
            lv.paint(now, old, (), (at[d], counter[e]), ways)
            bd.pair(d, e)
            total += len(ways)
            gains.append(len(ways))
            calc.set(text=f'cur[{d}] × counter[{e}] = {len(at[d])} × {len(counter[e])} = {len(ways)}')
            av.set(total, 'warm')
            s.step(caps[v, d])
            av.set(style='plain')
        _add(counter, at)
        calc.set(text='')
        old += now
        lv.paint([], old)
        bd.show(counter, at, [d for d in range(1, len(at)) if at[d]])
        if (v, 'add') in caps:
            s.step(caps[v, 'add'])
    assert total == OUT == t.count(k, k) and gains == [1, 1, 2]
    t.gone.add(c)
    rest = [t.block(v) for v in t.adj[c]]
    assert rest == [[1, 2], [4], [5]] and all(len(b) <= k for b in rest)
    s.phase(500)
    lv.c = 0
    lv.paint([], [], [c])
    bd.show(counter, None)
    av.set(style='ok')
    s.step('把節點 5 也加進 `counter`，再刪除節點 3，剩下 {1, 2}、{4}、{5} 三塊。每塊的節點數都不超過 k = 2，沒有 2 條邊的路徑，直接結束。答案是 1 + 1 + 2 = 4。')
    return s
