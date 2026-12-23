"""3149 Tree Coin Collecting II：連接 a、b 與所有金幣的最小子樹 T，a 到 b 的路徑走一次，其他邊走兩次。"""
from collections import deque

from viz import C, Scene

N = 5
COINS = [1, 4]
EDGES = [(2, 4), (2, 3), (1, 3), (3, 5)]
ASK = [(1, 5), (3, 2), (4, 4), (5, 5)]
OUT = [6, 5, 6, 8]


class _Tree:
    """與 AC 程式相同：以編號最大的金幣節點為根做 BFS，倒著掃描得到 S，正著掃描得到鏈頭與 g，再以重鏈求 LCA。"""

    def __init__(self, n, edges, coins):
        self.n, self.edges, self.coins, self.root = n, edges, sorted(coins), max(coins)
        adj = self.adj = {v: [] for v in range(1, n + 1)}
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        self.par, self.dep, self.order = {self.root: 0}, {self.root: 0}, [self.root]
        for v in self.order:
            for u in adj[v]:
                if u != self.par[v]:
                    self.par[u], self.dep[u] = v, self.dep[v] + 1
                    self.order.append(u)
        self.sz, heavy = dict.fromkeys(adj, 1), dict.fromkeys(adj, 0)
        self.inS, self.cnt, self.log = {v: int(v in coins) for v in adj}, 0, []
        for v in reversed(self.order[1:]):
            p = self.par[v]
            self.sz[p] += self.sz[v]
            if heavy[p] == 0 or self.sz[v] > self.sz[heavy[p]]:
                heavy[p] = v
            if self.inS[v]:
                self.inS[p] = 1
                self.cnt += 1
            self.log.append((v, p, self.inS[v], dict(self.inS), self.cnt))
        self.head, self.g = {}, dict.fromkeys(adj, 0)
        for v in self.order:
            p = self.par[v]
            self.head[v] = self.head[p] if p and heavy[p] == v else v
            if not self.inS[v]:
                self.g[v] = self.g[p] + 1

    def lca(self, a, b):
        while self.head[a] != self.head[b]:
            if self.dep[self.head[a]] < self.dep[self.head[b]]:
                a, b = b, a
            a = self.par[self.head[a]]
        return a if self.dep[a] < self.dep[b] else b

    def query(self, a, b):
        """回傳 (l, dist, |T|, 答案)。"""
        l = self.lca(a, b)
        dist, total = self.dep[a] + self.dep[b] - 2 * self.dep[l], self.cnt + self.g[a] + self.g[b] - self.g[l]
        return l, dist, total, 2 * total - dist

    def climb(self, v):
        """由 v 往上走到第一個屬於 S 的節點，依序列出經過的節點。"""
        out = [v]
        while not self.inS[out[-1]]:
            out.append(self.par[out[-1]])
        return out

    def path(self, a, b):
        up, down = [a], [b]
        while up[-1] != down[-1]:
            if self.dep[up[-1]] >= self.dep[down[-1]]:
                up.append(self.par[up[-1]])
            else:
                down.append(self.par[down[-1]])
        return up + down[-2::-1]

    def span(self, need):
        """連接 need 的最小子樹的邊：反覆拿掉不在 need 裡的葉節點。"""
        left = {v: set(self.adj[v]) for v in self.adj}
        while True:
            leaf = next((v for v in left if len(left[v]) <= 1 and v not in need), None)
            if leaf is None:
                return {frozenset((a, b)) for a in left for b in left[a]}
            for u in left.pop(leaf):
                left[u].discard(leaf)

    def walk(self, a, b):
        """沿著 a 到 b 的路徑前進，每到一個節點，先走完屬於 T 的旁支並返回。"""
        t, p = self.span({a, b, *self.coins}), self.path(a, b)

        def side(v, come):
            out = []
            for u in sorted(self.adj[v]):
                if u != come and u not in p and frozenset((u, v)) in t:
                    out += [u, *side(u, v), v]
            return out

        return [x for v in p for x in [v, *side(v, 0)]]


def _brute(t, a, b):
    """在「節點、經過哪些金幣」的狀態上做 BFS，回傳最少的邊數。"""
    bit = {c: 1 << i for i, c in enumerate(t.coins)}
    full, start = (1 << len(bit)) - 1, (a, bit.get(a, 0))
    dist, q = {start: 0}, deque([start])
    while q:
        v, mask = q.popleft()
        for u in t.adj[v]:
            x = (u, mask | bit.get(u, 0))
            if x not in dist:
                dist[x] = dist[v, mask] + 1
                q.append(x)
    return dist[b, full]


def _check(t):
    assert t.cnt == len(t.span(set(t.coins)))
    for a in t.adj:
        for b in t.adj:
            l, dist, total, ans = t.query(a, b)
            w, p, tree = t.walk(a, b), t.path(a, b), t.span({a, b, *t.coins})
            assert dist == len(p) - 1 and total == len(tree) and ans == _brute(t, a, b) == len(w) - 1 and set(t.coins) <= set(w)
            used = [frozenset(e) for e in zip(w, w[1:])]
            road = {frozenset(e) for e in zip(p, p[1:])}
            assert set(used) == tree and all(used.count(e) == (1 if e in road else 2) for e in tree)
            both = set(map(frozenset, zip(t.climb(a), t.climb(a)[1:]))) & set(map(frozenset, zip(t.climb(b), t.climb(b)[1:])))
            up = t.climb(l)
            assert both == set(map(frozenset, zip(up, up[1:]))) and len(both) == t.g[l]


S = _Tree(N, EDGES, COINS)
_check(S)
assert [S.query(*q)[3] for q in ASK] == OUT and S.order == [4, 2, 3, 1, 5] and S.cnt == 3

# 自訂的例子一：1 到 5 是 a 到 b 的路徑，6、8、9 是金幣，10、11 不屬於 T
R = _Tree(11, [(1, 2), (2, 3), (3, 4), (4, 5), (2, 6), (4, 7), (7, 8), (7, 9), (3, 10), (6, 11)], [6, 8, 9])
_check(R)
RT = R.span({1, 5, 6, 8, 9})
assert R.path(1, 5) == [1, 2, 3, 4, 5] and len(RT) == 8 and R.query(1, 5)[1:] == (4, 8, 12)
NAMES = dict.fromkeys(range(1, 12), '') | {1: 'a', 5: 'b', 6: 'c', 8: 'd', 9: 'e'}


def _road(t, a, b):
    """a 到 b 路徑上的邊。"""
    p = t.path(a, b)
    return {frozenset(e) for e in zip(p, p[1:])}


def _half(s, x, lines, color):
    """兩格圖下方的兩行說明。"""
    s.label(x, 316, lines[0], fs=16, fill=C.INK3)
    s.label(x, 342, lines[1], fs=17, fw=700, fill=color)


def cut():
    """拿掉 T 的一條邊，分成兩半：路徑上的邊至少走一次，旁支的邊至少走兩次。"""
    s = Scene('T 拿掉一條邊之後分成兩半。左圖拿掉 a 到 b 路徑上的邊，a 與 b 在不同的一半，至少走 1 次；右圖拿掉路徑以外的邊，a 與 b 在同一半，另一半有金幣，至少走 2 次')
    for k, (e, title, lines) in enumerate((((3, 4), '拿掉路徑上的邊', ('a 與 b 在不同的一半', '至少走 1 次')),
                                           ((4, 7), '拿掉路徑以外的邊', ('a 與 b 在同一半，另一半有金幣', '過去之後還要回來，至少走 2 次')))):
        x = 366 * k + 30
        pos = {v: (x + 68 * (v - 1), 78) for v in range(1, 6)} | {6: (x + 68, 168), 7: (x + 204, 168), 8: (x + 168, 254), 9: (x + 240, 254)}
        near, todo = {1}, [1]
        for v in todo:
            for u in R.adj[v]:
                if u in pos and u not in near and {u, v} != set(e):
                    near.add(u)
                    todo.append(u)
        far = set(pos) - near
        assert (5 in far) == (k == 0) == (frozenset(e) in _road(R, 1, 5)) and far & set(R.coins)
        s.zone([pos[v] for v in near], 23, fill=C.VL, stroke=C.VM)
        s.zone([pos[v] for v in far], 23, fill=C.OL, stroke=C.OM)
        s.label(x + 136, 14, title, fs=17, fw=700)
        g = s.graph(pos, [tuple(sorted(t)) for t in RT], r=16, fs=17, names=NAMES, edge='ink')
        for v in pos:
            g[v].style('on' if v in (1, 5) else 'tealfill' if v in R.coins else 'plain')
        g.edge(*e).path.set(stroke=C.R, sw=2.6, dash='5 5')
        for a, b in ((e, e[::-1]) if k else (e,)):
            g.link(a, b, 26, 'warm' if k else 'on', dash=None, head=9)
        _half(s, x + 136, lines, C.O if k else C.V)
    s.line(351, 0, 351, 352, stroke=C.LINE, sw=1.2)
    return s


# 自訂的例子二：以金幣節點 7 為根，1 與 3 也有金幣，4 的子樹內沒有金幣
K = _Tree(7, [(7, 2), (7, 1), (2, 3), (2, 4), (4, 5), (4, 6)], [1, 3, 7])
_check(K)
assert K.span(set(K.coins)) == {frozenset(e) for e in ((7, 2), (7, 1), (2, 3))}


def keep():
    """v 與父節點之間的邊是否屬於 S：看 v 的子樹內有沒有金幣。"""
    s = Scene('以金幣節點 r 為根，紫底是 v 的子樹。左圖的子樹內有金幣，v 與父節點之間的邊在 r 到金幣的路上，屬於 S；右圖的子樹內沒有金幣，拿掉之後金幣仍然相連，這條邊不屬於 S')
    for k, (v, title, lines) in enumerate(((2, 'v 的子樹內有金幣', ('這條邊在 r 到金幣的路上', '必須保留，屬於 S')),
                                           (4, 'v 的子樹內沒有金幣', ('拿掉紫底，金幣仍然相連', '不必保留，不屬於 S')))):
        x = 340 * k + 10
        pos = {7: (x + 150, 62), 2: (x + 84, 130), 1: (x + 216, 130), 3: (x + 34, 198), 4: (x + 134, 198), 5: (x + 98, 266), 6: (x + 170, 266)}
        below = [u for u in pos if v in K.path(u, 7)]
        assert bool(set(below) & set(K.coins)) == (k == 0) == bool(K.inS[v])
        s.zone([pos[u] for u in below], 24, fill=C.VL, stroke=C.VM)
        s.mark(x + 40, 14, not k, r=11)
        s.label(x + 60, 14, title, fs=17, fw=700, anchor='start')
        g = s.graph(pos, K.edges, r=16, fs=17, names=dict.fromkeys(pos, '') | {7: 'r', v: 'v'}, edge='ink')
        for u in pos:
            g[u].style('tealfill' if u in K.coins else 'on' if u == v else 'plain')
        p = K.par[v]
        if k:
            g.edge(p, v).path.set(stroke=C.R, sw=2.6, dash='5 5')
            for a, b in ((7, 2), (7, 1), (2, 3)):
                g.edge(a, b).path.set(stroke=C.T, sw=4)
        else:
            g.edge(p, v).path.set(stroke=C.G, sw=4)
            for a, b in ((7, 2), (2, 3)):
                g.link(a, b, -26, 'ok', dash=None, head=9)
        _half(s, x + 125, lines, C.R if k else C.G)
    s.line(301, 0, 301, 352, stroke=C.LINE, sw=1.2)
    return s


def _ring(s, x, y, r=19):
    """紫色外圈，用 move() 移動。"""
    ring = s.g(x, y, op=1)
    ring.circle(0, 0, r + 6, fill='none', stroke=C.V, sw=3.2)
    return ring


def walk():
    """依照實際的走法走一遍，每條邊旁累計走過的次數。"""
    s = Scene('自訂的樹：T 有 8 條邊，a 到 b 的路徑有 4 條。沿著路徑前進並走完每條旁支，路徑的邊各走 1 次，其他邊各走 2 次，合計 12')
    pos = {v: (60 + 128 * (v - 1), 60) for v in range(1, 6)}
    pos |= {6: (188, 150), 11: (188, 240), 10: (316, 150), 7: (444, 150), 8: (372, 240), 9: (516, 240)}
    g = s.graph(pos, R.edges, r=19, fs=18, names=NAMES, edge='ink')
    for v in pos:
        g[v].style('on' if v in (1, 5) else 'tealfill' if v in R.coins else 'dim' if v in (10, 11) else 'plain')
    for e in R.edges:
        g.edge(*e).path.set(**(dict(stroke=C.INK3, sw=2.6, dash='1 0') if frozenset(e) in RT else dict(stroke=C.LINE2, sw=1.8, dash='5 5')))
    road = _road(R, 1, 5)
    at = {(1, 2): (0, -30), (2, 3): (0, -30), (3, 4): (0, -30), (4, 5): (0, -30), (2, 6): (32, 0), (4, 7): (32, 0), (7, 8): (-30, -12), (7, 9): (30, -12)}
    num = {}
    for (a, b), (dx, dy) in at.items():
        mx, my = (pos[a][0] + pos[b][0]) / 2, (pos[a][1] + pos[b][1]) / 2
        num[frozenset((a, b))] = s.mono(mx + dx, my + dy, '', fs=18, fw=700, fill=C.V if frozenset((a, b)) in road else C.O)
    ring = _ring(s, *pos[1])
    steps = s.var(24, 294, '走過的邊數', 0, w=54, h=38, fs=16, style='plain', namew=96)
    text = [s.mono(210, 313, '', fs=17, fw=700, anchor='start', fill=c) for c in (C.INK3, C.G)]
    w = R.walk(1, 5)
    assert w == [1, 2, 6, 2, 3, 4, 7, 8, 7, 9, 7, 4, 5]
    count = dict.fromkeys(num, 0)

    def go(i, j):
        for k in range(i, j):
            a, b = w[k], w[k + 1]
            e = frozenset((a, b))
            count[e] += 1
            ring.move(*pos[b])
            g.link(a, b, 26, 'on' if e in road else 'warm', dash=None, head=9)
            num[e].set(text=count[e])
            steps.set(k + 1)
            s.phase(420)

    s.step('自訂的樹，c、d、e 有金幣。粗線是 T 的 8 條邊，連接 a、b 與三個金幣節點。灰色虛線不屬於 T，不必經過。紫色外圈是目前的位置。')
    go(0, 1)
    s.step('由 a 沿著路徑前進一步。紫色箭頭是在 a 到 b 的路徑上走過的邊，旁邊的數字是這條邊走過的次數。')
    go(1, 3)
    s.step('這個節點下方有一條旁支，先走到 c 拿金幣，再返回路徑。橙色箭頭是旁支的邊，去程與回程各走一次，共 2 次。')
    go(3, 5)
    s.step('沿著路徑再前進兩步。中途經過的節點，下方是灰色虛線，那裡沒有金幣，不必走下去。')
    go(5, 11)
    s.step('這個節點的旁支有 3 條邊，依序走到 d、e，再返回路徑。每條邊都是去程與回程各走一次。')
    go(11, 12)
    once, twice = [e for e in RT if e in road], [e for e in RT if e not in road]
    assert all(count[e] == 1 for e in once) and all(count[e] == 2 for e in twice) and len(once) == len(twice) == 4 and len(w) - 1 == 12 == 2 * 8 - 4
    steps.set(style='ok')
    text[0].set(text='= 4 × 1 + 4 × 2')
    text[1].set(text='= 2 × |T| − dist(a, b)', x=392)
    s.step('最後一步走到 b。路徑的 4 條邊各走 1 次，T 的其他 4 條邊各走 2 次，共 4 + 8 = 12 條，與 2 × 8 − 4 相同。')
    return s


# 自訂的例子三：以金幣節點 12 為根，S 有 5 條邊，a（1）與 b（2）進入 S 之前先在 3 會合
Q = _Tree(12, [(12, 7), (12, 10), (7, 8), (7, 6), (6, 9), (6, 5), (5, 3), (3, 4), (3, 2), (4, 1), (10, 11)], [8, 9, 10, 12])
_check(Q)
assert Q.query(1, 2)[::2] == (3, 10) and Q.query(11, 2)[::2] == (12, 9) and Q.cnt == 5
assert [Q.g[v] for v in (1, 2, 3, 11, 12)] == [4, 3, 2, 1, 0]


def gate():
    """a、b 走進 S 之前先會合時，共用的邊只能算一次。"""
    s = Scene('以金幣節點 r 為根的自訂樹，S 有 5 條邊。a 走 4 條邊、b 走 3 條邊進入 S，其中 2 條共用，T 有 5 + 4 + 3 − 2 = 10 條邊；起點換成 a′ 時沒有共用的邊，T 有 5 + 1 + 3 − 0 = 9 條')
    y = lambda k: 28 + 60 * k
    pos = {12: (190, y(0)), 7: (126, y(1)), 10: (276, y(1)), 8: (62, y(2)), 6: (190, y(2)), 11: (340, y(2)), 9: (126, y(3)), 5: (250, y(3)),
           3: (250, y(4)), 4: (196, y(5)), 2: (304, y(5)), 1: (196, y(6))}
    a, b, c, l, r = 1, 2, 11, 3, 12
    s.zone([pos[v] for v in pos if Q.inS[v]] + [(pos[r][0] + 62, pos[r][1])], 26, fill=C.TL, stroke=C.TM)  # 右上多留一塊放根的名稱
    s.label(60, y(0) + 8, 'S', fs=20, fill=C.T, fw=700)
    g = s.graph(pos, Q.edges, r=17, fs=18, names=dict.fromkeys(pos, ''), edge='ink')
    name = {v: g.tag(v, t, side, fs=19, color=col) for v, t, side, col in
            ((a, 'a', 'left', C.V), (b, 'b', 'right', C.O), (c, '', 'right', C.V), (r, 'r', 'right', C.INK))}
    name[l] = s.mono(pos[l][0] + 32, pos[l][1] - 17, '', fs=19, fw=600, fill=C.R)

    def base():
        for p, q in Q.edges:
            both = Q.inS[p] and Q.inS[q]
            g.edge(p, q).path.set(stroke=C.T if both else C.LINE2, sw=3.6 if both else 2)
        for v in pos:
            g[v].style('tealfill' if v in Q.coins else 'plain')

    base()
    g[a].style('on')
    g[b].style('warmfill')
    x, rows = 430, []
    for k, (t, st, note) in enumerate((('|S|', 'teal', '只連接金幣的邊'), ('+ g[a]', 'on', 'a 往上走到 S'), ('+ g[b]', 'warmfill', 'b 往上走到 S'),
                                       ('− g[l]', 'badfill', '共用的邊扣掉一次'), ('= |T|', 'okfill', 'T 的所有邊'))):
        top = 40 + 54 * k + (14 if k == 4 else 0)
        v = s.var(x, top, t, '', w=52, h=38, fs=17, style=st, namew=80)
        rows.append((v, s.label(x + 146, top + 19, note, fs=16, fill=C.INK3, anchor='start')))
    rule = s.line(x + 4, 40 + 54 * 4 + 2, x + 136, 40 + 54 * 4 + 2, stroke=C.LINE2, sw=1.6)
    for v, t in rows[1:]:
        v.hide()
        t.hide()
    rule.hide()

    def term(k, value, note=None):
        v, t = rows[k]
        v.set(value).show()
        t.show()
        if note:
            t.set(text=note)

    def climb(v, style, bend):
        w, out = Q.climb(v), {}
        for p, q in zip(w, w[1:]):
            out[p, q] = g.link(p, q, bend, style, dash=None, head=8)
            s.phase(380)
        return out

    term(0, Q.cnt)
    s.step('自訂的樹，青色節點有金幣，根是其中的 r。青底是只連接金幣的最小連通子樹 S，有 5 條邊。a、b 在 S 之外，T 還要補上通往 a、b 的邊。')
    for v in pos:
        if Q.inS[v]:
            g[v].text(0)
    s.phase(700)
    for v in Q.order:
        if not Q.inS[v]:
            assert Q.g[v] == Q.g[Q.par[v]] + 1
            g[v].text(Q.g[v])
            s.phase(300)
    s.step('節點裡的數字是 `g`，代表往上走到 S 要經過幾條邊。S 裡的節點都是 0；其他節點是父節點的 `g` 加 1，由上往下填。')
    up = climb(a, 'on', 24)
    assert len(up) == Q.g[a] == 4
    term(1, Q.g[a])
    s.step('由 a 往上走，經過 4 條邊進入 S，正是 a 裡的數字，所以加上 `g[a]` = 4。紫色箭頭是 a 經過的邊。')
    ub = climb(b, 'warm', -24)
    assert len(ub) == Q.g[b] == 3
    term(2, Q.g[b])
    s.step('由 b 往上走，經過 3 條邊進入 S，所以加上 `g[b]` = 3。橙色箭頭是 b 經過的邊。')
    same = [e for e in up if e in ub]
    assert len(same) == Q.g[l] == 2 and Q.lca(a, b) == l and same == list(zip(Q.climb(l), Q.climb(l)[1:]))
    for e in same:
        g.edge(*e).path.set(stroke=C.R, sw=5)
    s.phase(900)
    g[l].style('badfill')
    name[l].set(text='l')
    term(3, Q.g[l])
    s.step('紅色的 2 條邊同時有兩種箭頭，算了兩次。a 與 b 在 LCA l 會合，之後一起往上走，所以共用的邊正好是 `g[l]` = 2 條，要扣掉一次。')
    for e in same:
        ub[e].hide()
    tree = Q.span({a, b, *Q.coins})
    for e in tree:
        g.edge(*e).path.set(stroke=C.G, sw=4)
    assert len(tree) == 5 + 4 + 3 - 2 == 10 == Q.query(a, b)[2]
    rule.show()
    term(4, len(tree))
    s.step('扣掉之後，每條邊都恰好算一次。綠色是 T 的所有邊，共 5 + 4 + 3 − 2 = 10 條。')
    for e in up:
        up[e].hide()
    for e in same:
        ub[e].show()
    base()
    name[a].set(text='')
    name[l].set(text='')
    name[c].set(text='a′')
    name[r].set(text='r = l')
    g[c].style('on')
    g[b].style('warmfill')
    rows[4][0].hide()
    rows[4][1].hide()
    rule.hide()
    rows[1][0].name.set(text='+ g[a′]')
    term(1, '', 'a′ 往上走到 S')
    term(3, '', '沒有共用的邊')
    s.phase(700)
    uc = climb(c, 'on', 24)
    assert Q.lca(c, b) == r and len(uc) == Q.g[c] == 1 and Q.g[r] == 0 and not set(uc) & set(ub)
    term(1, Q.g[c])
    term(3, Q.g[r])
    s.phase(700)
    tree = Q.span({c, b, *Q.coins})
    for e in tree:
        g.edge(*e).path.set(stroke=C.G, sw=4)
    assert len(tree) == 5 + 1 + 3 - 0 == 9 == Q.query(c, b)[2]
    rule.show()
    term(4, len(tree))
    s.step('換一筆詢問，起點改成 a′。a′ 與 b 的 LCA 是根 r，在 S 裡，`g[l]` 是 0。兩種箭頭沒有共用的邊，|T| 是 5 + 1 + 3 − 0 = 9。')
    return s


RPOS = {4: (126, 34), 2: (126, 100), 3: (126, 166), 1: (82, 232), 5: (170, 232)}
assert all(RPOS[v][1] == 34 + 66 * S.dep[v] for v in RPOS)


def run():
    """範例：求出 S 與 g，再回答四筆詢問，每一筆都畫出實際的走法。"""
    s = Scene('範例的樹以節點 4 為根，S 有 3 條邊，只有節點 5 的 g 是 1。四筆詢問的 |T| 是 4、3、3、4，答案是 2 × 4 − 2 = 6、2 × 3 − 1 = 5、2 × 3 − 0 = 6、2 × 4 − 0 = 8')
    zone = s.zone([RPOS[v] for v in RPOS if S.inS[v]] + [(98, 34)], 26, fill=C.TL, stroke=C.TM).hide()  # 左側多留一塊放 l
    for d in range(4):
        s.label(0, 34 + 66 * d, f'深度 {d}', fs=13, fill=C.MUTED, anchor='start')
    g = s.graph(RPOS, S.edges, r=19, fs=18, edge='ink')
    for v in S.coins:
        g[v].style('tealfill')
    for e in S.edges:
        g.edge(*e).path.set(stroke=C.LINE2, sw=2)
    tag = {v: s.mono(RPOS[v][0] + (0 if v in (1, 5) else 34), RPOS[v][1] + (35 if v in (1, 5) else 0), '', fs=15, fw=600, fill=C.INK3,
                     anchor='middle' if v in (1, 5) else 'start') for v in RPOS}
    lab = s.mono(0, 0, '', fs=19, fw=700, fill=C.R, anchor='end')
    x0 = 252
    edges = s.var(x0, 0, 'edges', 0, w=46, h=38, fs=16, style='plain', namew=58)
    # 前置處理：order 與兩列依序填上的數值
    pre = s.g(0, 0, op=1)
    grid = {}
    for k, (nm, h) in enumerate((('order', 38), ('inS', 34), ('g', 34))):
        top = 84 + 50 * k
        pre.mono(x0 + 50, top + h / 2, nm, fs=16, fill=C.MUTED, anchor='end')
        grid[nm] = [pre.cell(x0 + 58 + 52 * i, top, 46, h, v if k == 0 else '', 'plain', 18) for i, v in enumerate(S.order)]
    way = [pre.label(x0 + 58 + 128, 252, t, fs=15, fill=C.INK3).hide() for t in ('由右到左處理', '由左到右處理')]
    dirs = [pre.arrow(*p, stroke=C.INK3, sw=1.8).hide() for p in ((x0 + 58 + 254, 236, x0 + 58, 236), (x0 + 58, 236, x0 + 58 + 254, 236))]
    ops = s.ops(612, 52, [f'{a} {b}' for a, b in ASK], w=52, h=32, gap=10, heads=('詢問', '答案'))
    formula = [s.mono(x0, 84 + 66 * k, t, fs=14, fill=C.MUTED, anchor='start').hide() for k, t in
               enumerate(('dist = depth[a] + depth[b] − 2 × depth[l]', '|T| = edges + g[a] + g[b] − g[l]', '答案 = 2 × |T| − dist'))]
    value = [s.mono(x0, 84 + 66 * k + 26, '', fs=18, fw=700, anchor='start', fill=c) for k, c in enumerate((C.V, C.INK, C.G))]
    rings = [_ring(s, *RPOS[1]).hide() for _ in range(2)]

    def cell(nm, v):
        return grid[nm][S.order.index(v)]

    for v in S.order:
        cell('inS', v).text(int(v in COINS)).style('teal' if v in COINS else 'plain')
    s.step('範例的樹，青色的節點 1 與 4 有金幣，以節點 4 為根。`order` 是 BFS 的拜訪順序。有金幣的節點，`inS` 一開始是 1，其他是 0。')
    way[0].show()
    dirs[0].show()
    assert S.log[0][:3] == (5, 3, 0) and [x[:3] for x in S.log[1:]] == [(1, 3, 1), (3, 2, 1), (2, 4, 1)]

    def focus(v):
        for u in S.order:
            cell('order', u).style('on' if u == v else 'plain')
        if v:
            rings[0].move(*RPOS[v]).show()
        else:
            rings[0].hide()

    focus(5)
    s.step('由右到左處理 `order`，子節點會比父節點先處理，紫色是目前的節點。節點 5 的 `inS` 是 0，子樹內沒有金幣，所以通往父節點 3 的邊不屬於 S。')
    caps = {1: '節點 1 的 `inS` 是 1，子樹內有金幣，所以通往父節點 3 的邊屬於 S，`edges` 加 1。父節點 3 的子樹也包含這個金幣，`inS` 設為 1。',
            2: '節點 3 與 2 的 `inS` 已經是 1，處理方式相同，`edges` 變成 3。最後 `inS` 是 1 的節點都在 S 裡，青底是完成的 S。'}
    for v, p, _, now, cnt in S.log[1:]:
        focus(v)
        s.phase(600)
        g.edge(v, p).path.set(stroke=C.T, sw=4)
        edges.set(cnt, 'teal')
        for u in S.order:
            cell('inS', u).text(now[u]).style('teal' if now[u] else 'plain')
        if v != 1:
            s.phase(600)
        if v == 2:
            focus(0)
            zone.show()
        if v in caps:
            s.step(caps[v])
    assert cnt == S.cnt == 3
    way[0].hide()
    dirs[0].hide()
    way[1].show()
    dirs[1].show()
    for v in S.order:
        focus(v)
        assert S.g[v] == (0 if S.inS[v] else S.g[S.par[v]] + 1)
        cell('g', v).text(S.g[v]).style('plain' if S.inS[v] else 'warm')
        tag[v].set(text=f'g = {S.g[v]}')
        s.phase(450)
    focus(0)
    s.step('改成由左到右計算 `g`，父節點會比子節點先算好。前四個節點都在 S 裡，`g` 是 0；節點 5 不在 S 裡，`g` 是父節點 3 的 `g` 加 1，等於 1。')
    pre.hide()
    for f in formula:
        f.show()
    arcs = []

    def ask(k):
        """第 k 筆詢問：標出 a、b 與 l，把 a 到 b 路徑上的邊改成紫色，算出 dist。"""
        for x in arcs:
            x.hide()
        arcs.clear()
        for t in value[1:]:
            t.set(text='')
        a, b = ASK[k]
        ops.now(k)
        for r, v in zip(rings, (a, b)):
            r.move(*RPOS[v]).show()
        l, dist, total, ans = S.query(a, b)
        lab.set(text='l', x=RPOS[l][0] + (42 if l == 5 else -34), y=RPOS[l][1] - (10 if l == 3 else 0))
        for e in S.edges:
            g.edge(*e).path.set(stroke=C.V if frozenset(e) in _road(S, a, b) else C.LINE2, sw=4 if frozenset(e) in _road(S, a, b) else 2)
        value[0].set(text=f'{S.dep[a]} + {S.dep[b]} − 2 × {S.dep[l]} = {dist}')
        return a, b, l, dist, total, ans

    def size(a, b, l, dist, total, ans):
        """T 的其他邊改成橙色，算出 |T|。"""
        t = S.span({a, b, *COINS})
        for e in t - _road(S, a, b):
            g.edge(*e).path.set(stroke=C.O, sw=4)
        assert len(t) == total
        value[1].set(text=f'{S.cnt} + {S.g[a]} + {S.g[b]} − {S.g[l]} = {total}')

    def answer(k, a, b, l, dist, total, ans):
        """畫出實際的走法，再寫出答案。"""
        w, road = S.walk(a, b), _road(S, a, b)
        for p, q in zip(w, w[1:]):
            arcs.append(g.link(p, q, 28, 'on' if frozenset((p, q)) in road else 'warm', dash=None, head=8))
            s.phase(320)
        assert len(w) - 1 == ans == OUT[k]
        value[2].set(text=f'2 × {total} − {dist} = {ans}')
        ops.out(k, ans)
        return ' → '.join(map(str, w))

    q = ask(0)
    s.step('詢問 1 5。紫色外圈是 a 與 b，l 是兩點的 LCA，也就是節點 3。紫色是 a 到 b 的路徑，`dist` 是 3 + 3 − 2 × 2 = 2。')
    size(*q)
    s.step('節點 1 與 3 在 S 裡，`g` 都是 0，節點 5 的 `g` 是 1，所以 |T| 是 3 + 0 + 1 − 0 = 4。橙色的 2 條邊屬於 T，但不在路徑上。')
    w = answer(0, *q)
    s.step(f'答案是 2 × 4 − 2 = 6。實際走 {w}，紫色的邊各走 1 次，橙色的邊各走 2 次。')
    more = [('詢問 3 2。l 是節點 2，`dist` 是 2 + 1 − 2 × 1 = 1。a、b、l 都在 S 裡，`g` 都是 0，所以 T 就是 S，|T| 是 3。',
             '答案是 2 × 3 − 1 = 5。實際走 {}，在節點 3 先去節點 1 拿金幣，返回後再往節點 2 走。'),
            ('詢問 4 4。起點與終點相同，l 也是節點 4，`dist` 是 0，沒有路徑上的邊。T 仍然是 S 的 3 條邊。',
             '答案是 2 × 3 − 0 = 6。實際走 {}，每條邊都走 2 次。'),
            ('詢問 5 5。a、b、l 都是節點 5，`g` 都是 1。邊 3-5 在 `g[a]` 與 `g[b]` 各算一次，扣掉 `g[l]` 之後只算一次，|T| 是 3 + 1 + 1 − 1 = 4。',
             '答案是 2 × 4 − 0 = 8。實際走 {}，每條邊都走 2 次。四筆答案依序是 6、5、6、8。')]
    for k, (one, two) in enumerate(more, 1):
        q = ask(k)
        s.phase(900)
        size(*q)
        s.step(one)
        s.step(two.format(answer(k, *q)))
    return s
