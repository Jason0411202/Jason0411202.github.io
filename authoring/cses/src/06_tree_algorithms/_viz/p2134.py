"""2134 Path Queries II：把樹拆成重鏈，每條重鏈在陣列中連成一段，路徑因此只拆成少數幾段。"""
from viz import C, Scene, rooted, tree_pos

TREE = [(1, 2), (1, 3), (2, 4), (3, 5), (4, 6), (4, 7), (5, 8), (5, 9), (9, 10)]  # 自訂的樹，10 個節點
EDGES = [(1, 2), (1, 3), (2, 4), (2, 5)]  # 範例
VAL = [2, 4, 1, 3, 3]
QUERY = [(2, 3, 5), (1, 2, 2), (2, 3, 5)]
OUT = [4, 3]


class _Hld:
    """與 AC 程式相同的兩次 DFS 與 pathMax 的跳躍順序。"""

    def __init__(self, edges):
        adj = {v: [] for v in range(1, len(edges) + 2)}
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        self.par, self.dep, self.sz, self.heavy = {}, {1: 0}, {}, dict.fromkeys(adj, 0)
        self.head, self.pos, self.at, self.edges = {}, {}, [], edges

        def dfs1(u, p):
            self.par[u], self.sz[u] = p, 1
            for v in adj[u]:
                if v == p:
                    continue
                self.dep[v] = self.dep[u] + 1
                dfs1(v, u)
                self.sz[u] += self.sz[v]
                if self.heavy[u] == 0 or self.sz[v] > self.sz[self.heavy[u]]:
                    self.heavy[u] = v

        def dfs2(u, h):
            self.head[u], self.pos[u] = h, len(self.at)
            self.at.append(u)
            if self.heavy[u]:
                dfs2(self.heavy[u], h)
            for v in adj[u]:
                if v not in (self.par[u], self.heavy[u]):
                    dfs2(v, v)

        dfs1(1, 0)
        dfs2(1, 1)

    def chain(self, h):
        return [v for v in self.at if self.head[v] == h]

    def thick(self, a, b):
        return self.heavy[a] == b or self.heavy[b] == a

    def path(self, a, b):
        """每一步 (查詢的下端, 另一點, 位置 l, 位置 r, 跳到哪裡)，最後一步不跳，跳到哪裡是 0。"""
        out = []
        while self.head[a] != self.head[b]:
            if self.dep[self.head[a]] < self.dep[self.head[b]]:
                a, b = b, a
            h = self.head[a]
            out.append((a, b, self.pos[h], self.pos[a], self.par[h]))
            a = self.par[h]
        if self.dep[a] > self.dep[b]:
            a, b = b, a
        return out + [(a, b, self.pos[a], self.pos[b], 0)]


T, S = _Hld(TREE), _Hld(EDGES)


def _route(h, a, b):
    """a 到 b 的路徑，由 a 開始依序列出節點。"""
    up, down = [a], [b]
    while up[-1] != down[-1]:
        if h.dep[up[-1]] >= h.dep[down[-1]]:
            up.append(h.par[up[-1]])
        else:
            down.append(h.par[down[-1]])
    return up + down[-2::-1]


for _h in (T, S):  # 每條路徑拆出的幾段，恰好是路徑上的所有節點，不重複也不遺漏
    for _a in _h.sz:
        for _b in _h.sz:
            _got = [v for _, _, l, r, _ in _h.path(_a, _b) for v in _h.at[l:r + 1]]
            assert sorted(_got) == sorted(_route(_h, _a, _b))


def _draw(s, h, pos, color=C.INK3, plain=False, **kw):
    """畫出樹，重邊粗、輕邊細虛線；plain=True 時還沒有區分。"""
    g = s.graph(pos, h.edges, **kw)
    for a, b in h.edges:
        thick = h.thick(a, b) and not plain
        g.edge(a, b).path.set(stroke=color if thick else C.LINE2, sw=5 if thick else 1.8, dash='1 0' if thick or plain else '5 4')
    return g


def _paint(g, h, a, b, color, sw=None):
    g.edge(a, b).path.set(stroke=color, sw=sw or (5 if h.thick(a, b) else 2.6))


class _Two:
    """目前的兩點：樹上的紫色外圈，以及列出鏈頭與鏈頭深度的小表，(x, y) 是小表的左上角。"""

    def __init__(self, s, h, pos, a, b, x, y):
        self.h, self.pos, self.now = h, pos, [a, b]
        self.g = s.g(0, 0, op=1)
        for k, t in enumerate(('目前的點', '鏈頭', '鏈頭深度')):
            self.g.label(x + 24 + 62 * k, y - 16, t, fs=13, fill=C.MUTED)
        self.tab = [[self.g.cell(x + 62 * k, y + 48 * i, 48, 38, '', 'plain', 18) for k in range(3)] for i in (0, 1)]
        self.rings = []
        for v in self.now:
            r = self.g.g(*pos[v])
            r.circle(0, 0, 24, fill='none', stroke=C.V, sw=3.2)
            self.rings.append(r)
        self.fill()

    def fill(self):
        for row, v in zip(self.tab, self.now):
            for c, t in zip(row, (v, self.h.head[v], self.h.dep[self.h.head[v]])):
                c.text(t).style('plain')
            row[0].style('soft')

    def put(self, a, b):
        self.now = [a, b]
        for r, v in zip(self.rings, self.now):
            r.move(*self.pos[v])
        self.fill()

    def jump(self, a, v):
        """目前的點 a 移到 v。"""
        i = self.now.index(a)
        self.now[i] = v
        self.rings[i].move(*self.pos[v])
        self.fill()

    def judge(self, a, up):
        """標出這一步的依據：由 a 往上跳時標它的鏈頭深度，鏈頭相同時標兩個鏈頭。"""
        if up:
            self.tab[self.now.index(a)][2].style('warm')
        else:
            for row in self.tab:
                row[1].style('ok')


def _segment(g, arr, h, route, done, seg, link=None, plain=C.LINE2):
    """替路徑上色：淺紫是還沒查的節點，橙色是正在查詢的一段與接著要走的邊，綠色是查過的節點。"""
    for v in g:
        st = 'warm' if v in seg else 'ok' if v in done else 'pale' if v in route else 'plain'
        g[v].style(st)
        arr[h.pos[v]].style(st)
    for a, b in h.edges:
        on = a in seg and b in seg or link == (a, b)
        fin = a in route and b in done and (a in done or h.head[a] != h.head[b])
        thick = h.thick(a, b)
        _paint(g, h, a, b, C.O if on else C.G if fin else C.INK3 if thick else plain, None if on or fin or thick else 1.8)


def line():
    s = Scene('左邊是一條鏈，路徑 2 到 4 在陣列中是連續的一段；右邊是 10 個節點的樹，路徑 1–3–5–9–10 依編號排進陣列後散成 4 段')
    chain = {v: (110, 60 + 62 * (v - 1)) for v in range(1, 6)}
    kids, _ = rooted(TREE)
    panels = [(chain, [(v, v + 1) for v in range(1, 5)], (2, 3, 4), 20, '樹是一條鏈', 40),
              (tree_pos(kids, 1, 358, 60, 84, 62), TREE, (1, 3, 5, 9, 10), 278, '一般的樹，依編號排進陣列', 40)]
    for pos, edges, route, x, title, w in panels:
        n = len(pos)
        width = n * (w + 4) - 4
        s.label(x + width / 2, 16, title, fs=15, fw=700)
        g = s.graph(pos, edges)
        arr = s.arr(x, 352, list(range(1, n + 1)), size=w, gap=4, index=False, fs=17)
        for v in route:
            g[v].style('on')
            arr[v].style('on')
        for a, b in edges:
            if a in route and b in route:
                g.edge(a, b).style('on')
        runs = [[route[0]]]
        for v in route[1:]:
            if v == runs[-1][-1] + 1:
                runs[-1].append(v)
            else:
                runs.append([v])
        for r in runs:
            arr.brace(r[0], r[-1], color=C.V, sw=2)
        s.label(x + width / 2, 424, f'路徑是連續的 {len(runs)} 段' if len(runs) == 1 else f'路徑散成 {len(runs)} 段', fs=15, fill=C.V, fw=600)
        assert len(runs) == (1 if n == 5 else 4)
    s.line(257, 4, 257, 430, stroke=C.LINE, dash='4 5')
    return s


def split():
    s = Scene('自訂的 10 個節點的樹：先算子樹大小，每個節點選出重兒子，再依先走重兒子的順序把節點排進陣列，4 條重鏈各自連成一段')
    kids, _ = rooted(TREE)
    pos = tree_pos(kids, 1, 78, 34, 84, 62)
    g = _draw(s, T, pos, plain=True)
    side = {1: 'right', 2: 'left', 3: 'right', 4: 'left', 5: 'right', 9: 'right'}
    tags = {v: g.tag(v, '', side.get(v, 'down'), fs=16) for v in g}
    arr = s.arr(46, 366, [''] * 10, first=0, size=44, gap=6)
    s.mono(36, 422, 'pos', fs=13, fill=C.MUTED, anchor='end')
    key = [s.line(404, y, 440, y, stroke=c, sw=w, dash=d, op=1) for y, c, w, d in ((60, C.INK3, 5, '1 0'), (90, C.LINE2, 1.8, '5 4'))]
    key += [s.label(450, 60, '重邊，連向重兒子', fs=13, fill=C.INK3, anchor='start', op=1), s.label(450, 90, '輕邊，連向輕兒子', fs=13, fill=C.INK3, anchor='start', op=1)]
    for x in key:
        x.hide()
    s.step('自訂的樹，以節點 1 為根。下方的陣列有位置 0 到 9，目標是替每個節點分配一個位置 `pos`，讓同一條重鏈的節點連在一起。')
    for v in g:
        tags[v].set(text=T.sz[v])
    s.step('第一次 DFS 由下往上算出子樹大小 `sz`，寫在節點旁。例如節點 5 的子樹是 5、8、9、10，共 4 個節點。')
    assert T.sz[5] == 4 and (T.sz[2], T.sz[3]) == (4, 5)

    def pick(u):
        for a, b in TREE:
            if a == u:
                thick = T.heavy[u] == b
                g.edge(a, b).path.set(stroke=C.INK3 if thick else C.LINE2, sw=5 if thick else 1.8, dash='1 0' if thick else '5 4')

    for v in g:
        tags[v].set(fill=C.MUTED)
    g[1].style('on')
    g[2].style('pale')
    g[3].style('warm')
    for v in (2, 3):
        tags[v].set(fill=C.O)
    s.phase()
    pick(1)
    for x in key:
        x.show()
    s.step('每個節點選出重兒子。節點 1 的子節點是 2 與 3，子樹大小是 4 與 5，較大的節點 3 是重兒子，1–3 畫成粗線；節點 2 是輕兒子，1–2 畫成虛線。')
    for v in (1, 2, 3):
        g[v].style('plain')
        tags[v].set(fill=C.MUTED)
    for v in (6, 7):
        tags[v].set(fill=C.O)
    g[4].style('on')
    g[6].style('warm')
    g[7].style('pale')
    for u in (2, 3, 4, 5, 9):
        pick(u)
    assert T.heavy[4] == 6 and T.sz[6] == T.sz[7]
    s.step('其餘節點用同樣的方法選出重兒子。節點 4 的子節點 6 與 7 子樹大小都是 1，一樣大時保留先遇到的 6。')
    heads = sorted(set(T.head.values()))
    assert heads == [1, 2, 7, 8] and [len(T.chain(h)) for h in heads] == [5, 3, 1, 1]
    for v in g:
        g[v].style('warm' if v in heads else 'plain')
        tags[v].set(text='', fill=C.MUTED)
    s.step('粗線把節點串成 4 條重鏈：1–3–5–9–10、2–4–6，以及各自只有一個節點的 7 與 8。橙色是每條重鏈最上方的節點，稱為鏈頭。')
    caps = {1: '第二次 DFS 分配位置，每到一個節點都先走粗線。從節點 1 出發，依序走過 1、3、5、9、10，放進位置 0 到 4。',
            8: '走到底之後往回退，退到節點 5 時，輕兒子 8 還沒有走過。節點 8 是新的鏈頭，放進位置 5。',
            2: '繼續退回節點 1，走輕兒子 2。節點 2 是新的鏈頭，同樣先走粗線，2、4、6 放進位置 6 到 8。',
            7: '退回節點 4，走輕兒子 7，放進最後的位置 9。每條重鏈都占據連續的位置，而且越靠近鏈頭，位置越小。'}
    order = [h for h in T.at if T.head[h] == h]
    assert order == [1, 8, 2, 7]
    tok = {}
    for h in order:
        for v in g:
            g[v].style('ok' if v in tok else 'plain')
        for v in tok:
            tok[v].style('ok')
        for v in T.chain(h):
            x, y = pos[v]
            tok[v] = s.cell(x - 22, y - 22, 44, 44, v, 'warm', 18).hide()
            g[v].style('on')
            s.phase(60)
            tok[v].show()
            tok[v].move(arr[T.pos[v]].x, arr[T.pos[v]].y)
            s.phase(420)
        if h == 7:
            for k in order:
                c = T.chain(k)
                arr.brace(T.pos[c[0]], T.pos[c[-1]], '–'.join(map(str, c)) if len(c) > 1 else '', color=C.INK3, sw=1.8, mono=True)
            for v in g:
                g[v].style('ok')
                tok[v].style('ok')
        s.step(caps[h])
    assert [v for v in T.at] == [1, 3, 5, 9, 10, 8, 2, 4, 6, 7]
    return s


def half():
    s = Scene('節點 4 的子樹有 3 個節點，輕兒子 7 只占 1 個；節點 1 的子樹有 10 個節點，輕兒子 2 的子樹占 4 個，都不到一半')
    u, x0 = 44, 128

    def sub(v):
        return [w for w in sorted(T.sz) if w == v or v in _route(T, w, 1)]

    for q, (p, light) in enumerate(((4, 7), (1, 2))):
        y = 34 + q * 112
        h = T.heavy[p]
        total = T.sz[p]
        assert T.par[light] == p and h != light and 2 * T.sz[light] < total and T.sz[h] >= T.sz[light]
        s.label(x0 - 16, y + 11, f'節點 {p} 的子樹', fs=15, anchor='end', fw=600)
        s.label(x0 - 16, y + 31, f'共 {total} 個節點', fs=13, anchor='end', fill=C.MUTED)
        k = 0
        for part, style in ((sub(light), 'warm'), (sub(h), 'teal'), ([p], 'plain')):
            for i, v in enumerate(part):
                s.cell(x0 + (k + i) * u + 2, y, u - 4, 40, v, style, 17)
            k += len(part)
        s.pointer(x0 + total * u / 2, y - 3, '', up=False)
        s.label(x0 + total * u / 2, y - 23, '一半', fs=14, fill=C.V, fw=600)
        if q:
            s.brace(x0 + 2, x0 + 4 * u - 2, y + 46, '輕兒子 2 的子樹', color=C.O, fs=14, fw=600)
            s.brace(x0 + 4 * u + 2, x0 + 9 * u - 2, y + 46, '重兒子 3 的子樹', color=C.T, fs=14, fw=600)
        else:
            s.label(x0 + 3 * u + 14, y + 20, '7 是輕兒子，6 是重兒子', fs=14, anchor='start', fill=C.INK3)
    return s


def jump():
    a0, b0 = 7, 8
    route = _route(T, a0, b0)
    assert route == [7, 4, 2, 1, 3, 5, 8]
    s = Scene('查詢節點 7 到 8 的路徑：每次由鏈頭較深的一點跳到上一條重鏈，7 個節點拆成位置 [9, 9]、[5, 5]、[6, 7]、[0, 2] 共 4 段')
    kids, _ = rooted(TREE)
    pos = tree_pos(kids, 1, 66, 38, 84, 62)
    g = _draw(s, T, pos)
    for d in range(5):
        s.label(356, pos[1][1] + 62 * d, f'深度 {d}', fs=13, fill=C.MUTED, anchor='start')
    arr = s.arr(46, 338, T.at, first=0, size=44, gap=6, fs=18, style='plain')
    s.mono(36, 394, 'pos', fs=13, fill=C.MUTED, anchor='end')
    two = _Two(s, T, pos, a0, b0, 426, 58)
    _segment(g, arr, T, route, [], [])
    s.step('自訂的樹，查詢節點 7 到 8 的路徑，也就是淺紫色的 7 個節點，它們在陣列中是分散的。紫色外圈是目前的兩點，右側列出兩點的鏈頭與鏈頭的深度。')
    caps = ['鏈頭是 7 與 8，深度都是 3。一樣深時由任一點先跳，程式選節點 7。橙色的這一段只有節點 7，查詢位置 9，之後沿著橙色虛線跳到父節點 4。',
            '節點 7 的外圈移到 4，鏈頭深度是 1 與 3，由鏈頭較深的節點 8 跳。這一段只有節點 8，查詢位置 5，之後跳到父節點 5。',
            '現在的兩點是 4 與 5，鏈頭深度是 1 與 0，由節點 4 跳。節點 4 到鏈頭 2 是位置 6 到 7，一次查完，之後跳到鏈頭 2 的父節點 1。',
            '現在的兩點是 1 與 5，鏈頭都是 1，位在同一條重鏈上，不必再跳。最後查詢兩點之間的 1、3、5，也就是位置 0 到 2。']
    segs, done = [], []
    for k, (a, b, l, r, up) in enumerate(T.path(a0, b0)):
        seg = T.at[l:r + 1]
        assert set(two.now) == {a, b}
        s.phase(500)
        two.judge(a, up)
        s.phase(500)
        _segment(g, arr, T, route, done, seg, (up, T.head[a]))
        arr.brace(l, r, f'第 {k + 1} 段', color=C.O, fs=13, fw=600)
        segs.append((l, r))
        s.step(caps[k])
        done += seg
        if up:
            two.jump(a, up)
        _segment(g, arr, T, route, done, [])
    assert segs == [(9, 9), (5, 5), (6, 7), (0, 2)] and sorted(done) == sorted(route)
    for r in two.rings:
        r.hide()
    s.step('路徑上的 7 個節點恰好拆成 4 段連續的位置：[9, 9]、[5, 5]、[6, 7]、[0, 2]。每一段用線段樹查詢一次，四個結果再取最大值。')
    return s


def head():
    a, b, w = 10, 8, 5
    assert _route(T, a, b) == [10, 9, 5, 8] and T.dep[a] > T.dep[b] and T.dep[T.head[a]] < T.dep[w] < T.dep[T.head[b]]
    s = Scene('查詢節點 10 到 8 的路徑：由節點 10 往上跳會越過 LCA 節點 5，多算節點 1 與 3；由節點 8 往上跳則恰好停在節點 5')
    kids, _ = rooted(TREE)
    for q, x in enumerate((44, 400)):
        pos = tree_pos(kids, 1, x, 76, 72, 60)
        m = (pos[6][0] + pos[10][0]) / 2
        y = pos[w][1]
        s.line(x - 18, y, x + 234, y, stroke=C.V, sw=2, dash='7 5')
        g = _draw(s, T, pos, color=C.LINE2, r=17, fs=15)
        s.label(m, 12, ('比較節點的深度', '比較鏈頭的深度')[q], fs=16, fw=700)
        s.label(m, 34, ('節點 10 較深，由它往上跳', '節點 8 的鏈頭較深，由它往上跳')[q], fs=14, fill=C.INK3)
        for v in g:
            g[v].style('plain')
        if q == 0:
            for v in T.chain(1):
                g[v].style('badfill' if v in (1, 3) else 'warm')
            for p, c in TREE:
                if T.head[p] == T.head[c] == 1:
                    _paint(g, T, p, c, C.R if c in (3, 5) else C.O)
            g.tag(1, '10 的鏈頭', 'right', fs=14, color=C.R, mono=False)
        else:
            g[w].style('okfill')
            _paint(g, T, 5, 8, C.G, 3.4)
            g.tag(8, '鏈頭', 'down', fs=14, color=C.G, mono=False)
        g[a].style('on')
        g[b].style('on')
        s.mark(m - 92, 350, bool(q))
        s.label(m - 76, 350, ('越過 LCA，多算了 1 與 3', '停在 LCA，沒有越過虛線')[q], fs=15, fill=C.G if q else C.R, anchor='start', fw=600)
    s.label(343, 76 + 60 * T.dep[w] - 14, 'LCA 的深度', fs=14, fill=C.V, fw=600)
    return s


def seg():
    n = 5
    val = [VAL[v - 1] for v in S.at]
    t = [0] * n + val
    for i in range(n - 1, 0, -1):
        t[i] = max(t[2 * i], t[2 * i + 1])
    cover = {i: [i - n] for i in range(n, 2 * n)}
    for i in range(n - 1, 0, -1):
        cover[i] = cover[2 * i] + cover[2 * i + 1]
    assert val == [2, 4, 3, 3, 1] and cover[2] == [3, 4, 0]

    def query(l, r):
        """與 AC 程式相同，另外記錄每一輪取走的節點。"""
        out, res = [], 0
        l, r = l + n, r + n + 1
        while l < r:
            a, b, got = l, r, []
            if l & 1:
                got.append(l)
                l += 1
            if r & 1:
                r -= 1
                got.append(r)
            res = max([res] + [t[i] for i in got])
            out.append((a, b, got, l, r))
            l, r = l // 2, r // 2
        return res, out, (l, r)

    for a in range(n):
        for b in range(a, n):
            res, log, _ = query(a, b)
            got = [p for x in log for i in x[2] for p in cover[i]]
            assert sorted(got) == list(range(a, b + 1)) and res == max(val[a:b + 1])
            assert all(i not in (1, 2) for x in log for i in x[2])
    s = Scene('n = 5 的線段樹，葉節點是 5 到 9；查詢位置 0 到 3 時依序取走節點 5、8、3，分成兩塊的節點 2 不會用到')
    w, gap, x0, y0, h, gy = 84, 8, 52, 16, 40, 26
    row = {1: 0, 2: 1, 3: 2, 4: 2}
    box, left = {}, {}

    def top(i):
        return y0 + row.get(i, 3) * (h + gy)

    def block(i, p1, p2):
        left.setdefault(i, x0 + p1 * (w + gap) - gap / 2)
        c = s.cell(x0 + p1 * (w + gap), top(i), (p2 - p1 + 1) * (w + gap) - gap, h, t[i], 'plain', 18)
        lab = c.g.mono(7, 11, i, fs=13, fill=C.MUTED, anchor='start')
        box.setdefault(i, []).append((c, lab))

    def style(i, name):
        for c, lab in box[i]:
            c.style(name)
            lab.set(fill=C.WHITE if name in ('on', 'okfill') else C.MUTED)

    xa, xb = x0 + w + gap - gap, x0 + 3 * (w + gap)
    s.line(xa, top(2) + h / 2, xb, top(2) + h / 2, stroke=C.LINE2, sw=1.8, dash='5 4')
    c = s.cell((xa + xb) / 2 - 58, top(2) + h / 2 - 12, 116, 24, '同一個節點 2', 'idle', 13)
    c.r.set(stroke='none')
    c.t.set(fill=C.MUTED)
    block(1, 0, 4)
    block(2, 0, 0)
    block(2, 3, 4)
    block(3, 1, 2)
    block(4, 3, 4)
    for i in range(5, 10):
        block(i, i - n, i - n)
    base = top(5) + h
    for p in range(n):
        s.mono(x0 + p * (w + gap) + w / 2, base + 14, p, fs=14, fill=C.MUTED)
    s.label(x0 - 10, base + 14, '位置', fs=13, fill=C.MUTED, anchor='end')
    s.brace(x0, x0 + 4 * (w + gap) - gap, base + 26, '查詢位置 0 到 3', color=C.V, fs=14, fw=600)
    mv = s.var(x0 + n * (w + gap) + 4, top(5), 'res', 0, w=46, h=h, namew=40, style='plain')

    def bound(name, i, anchor):
        g = s.g(left[i], top(i), op=1)
        g.line(0, -20, 0, h + 5, stroke=C.V, sw=3)
        g.t = g.mono(-6 if anchor == 'end' else 6, -13, f'{name}={i}', fs=14, fill=C.V, anchor=anchor, fw=700)
        return g

    def put(g, name, i):
        g.move(left[i], top(i))
        g.t.set(text=f'{name}={i}')

    res, log, end = query(0, 3)
    assert res == 4 and [x[2] for x in log] == [[5, 8], [3]] and end == (2, 2)
    assert (left[3], left[4]) == (left[6], left[8])
    for i in (5, 6, 7, 8):
        style(i, 'pale')
    lb, rb = bound('l', 5, 'end'), bound('r', 9, 'start')
    s.step('範例的線段樹，左上角是節點編號，中間是最大值，位置 i 的葉節點是 `seg[5 + i]`。查詢位置 0 到 3：兩條紫線之間是還沒取走的範圍，節點 r = 9 不包含在內。')
    style(5, 'on')
    s.phase()
    mv.set(2, 'warm')
    put(lb, 'l', 6)
    s.step('l = 5 是奇數，也就是右子節點。它的父節點 2 還包含位置 4，超出範圍，不能用父節點代替，所以單獨取走 `seg[5]`，l 變成 6。')
    style(5, 'ok')
    style(8, 'on')
    s.phase()
    mv.set(3)
    put(rb, 'r', 8)
    s.step('r = 9 是奇數，範圍內最後一個節點 r - 1 = 8 是左子節點。它的父節點 4 也包含位置 4，所以單獨取走 `seg[8]`，r 變成 8。')
    style(8, 'ok')
    mv.set(style='plain')
    s.phase(300)
    for i in (6, 7):
        style(i, 'plain')
    style(3, 'pale')
    put(lb, 'l', 3)
    put(rb, 'r', 4)
    s.step('範圍內剩下 6 與 7，恰好是一對，由父節點 3 代表。l 與 r 各除以 2 變成 3 與 4，紫線往上移一層，左右的位置不變。')
    style(3, 'on')
    s.phase()
    style(3, 'ok')
    mv.set(4, 'ok')
    put(lb, 'l', 4)
    s.step('l = 3 是奇數，單獨取走 `seg[3]`，l 變成 4，與 r 相等，查詢結束。綠色的 5、3、8 恰好拼成位置 0 到 3，最大值是 4。')
    return s


def run():
    s = Scene('範例的三筆詢問：路徑 3 到 5 拆成三段，最大值是 4；節點 2 的值改成 2 之後，同樣的三段最大值變成 3')
    kids, _ = rooted(EDGES)
    pos = tree_pos(kids, 1, 60, 36, 96, 76)
    g = _draw(s, S, pos)
    val = {v: VAL[v - 1] for v in S.sz}
    side = {1: 1, 2: -1, 3: 1, 4: -1, 5: 1}  # 值寫在左邊或右邊，留出外圈的寬度
    tags = {v: s.label(pos[v][0] + 32 * side[v], pos[v][1], f'值 {val[v]}', fs=14, fill=C.INK3, fw=600, anchor='start' if side[v] > 0 else 'end') for v in g}
    arr = s.arr(76, 270, [val[v] for v in S.at], first=0, size=48, gap=6, fs=18, style='plain')
    for i, v in enumerate(S.at):
        s.label(arr.cx(i), 254, f'節點 {v}', fs=13, fill=C.MUTED)
    s.label(66, 294, '值', fs=14, fill=C.MUTED, anchor='end')
    s.mono(66, 330, 'pos', fs=13, fill=C.MUTED, anchor='end')
    s.label(432, 16, '詢問', fs=13, fill=C.MUTED)
    s.label(530, 16, '答案', fs=13, fill=C.MUTED)
    rows = [(s.cell(392, 30 + 42 * k, 80, 34, ' '.join(map(str, q)), 'plain', 16), s.cell(506, 30 + 42 * k, 48, 34, '', 'plain', 17)) for k, q in enumerate(QUERY)]
    two = _Two(s, S, pos, 3, 5, 392, 192)
    rv = s.var(392, 296, 'res', '', w=48, h=36, namew=62)
    assert S.at == [1, 2, 4, 5, 3] and S.heavy[2] == 4
    two.g.hide()
    rv.hide()
    s.step('範例的樹。節點 2 的子樹較大，是節點 1 的重兒子；4 與 5 一樣大，保留先遇到的 4。重鏈 1–2–4 占據位置 0 到 2，5 與 3 各自成為一條重鏈。')
    caps = {0: ['第一筆詢問 3 到 5，路徑是淺紫色的 1、2 與兩端的 3、5。鏈頭深度是 1 與 2，由節點 5 跳：查詢位置 3，得到 3，`res` = 3，之後移到父節點 2。',
                '現在的兩點是 3 與 2，鏈頭深度是 1 與 0，由節點 3 跳：查詢位置 4，得到 1，比 3 小，`res` 不變，之後移到父節點 1。',
                '現在的兩點是 1 與 2，鏈頭都是 1，查詢兩點之間的位置 0 到 1。得到 2 與 4 的較大者 4，`res` = 4，輸出 4。'],
            2: ['', '第三筆詢問也是 3 到 5，拆出的三段與第一筆詢問相同。前兩段仍是位置 3 與位置 4，得到 3 與 1，`res` = 3。',
                '最後一段仍是位置 0 到 1，但是節點 2 的值已經改成 2，這一段的最大值是 2，比 3 小，`res` 不變，輸出 3。']}
    segs, out = [], []
    for k, q in enumerate(QUERY):
        for i, (c, _) in enumerate(rows):
            c.style('on' if i == k else 'plain')
        _segment(g, arr, S, [], [], [])
        if q[0] == 1:
            _, v, x = q
            two.g.hide()
            rv.hide()
            s.phase(400)
            g[v].style('on')
            arr[S.pos[v]].style('bad')
            tags[v].set(fill=C.R)
            s.phase(800)
            s_old, val[v] = val[v], x
            arr[S.pos[v]].text(x).style('warm')
            tags[v].set(text=f'值 {x}', fill=C.O)
            s.step(f'第二筆詢問把節點 {v} 的值由 {s_old} 改成 {x}。節點 {v} 在位置 {S.pos[v]}，陣列只有這一格改變，也就是線段樹的一次單點修改。')
            tags[v].set(fill=C.INK3)
            continue
        res, done, route = 0, [], _route(S, q[1], q[2])
        assert route == [3, 1, 2, 5]
        two.put(q[1], q[2])
        two.g.show()
        rv.set(0, 'plain')
        rv.show()
        _segment(g, arr, S, route, [], [])
        steps = S.path(q[1], q[2])
        segs.append([(l, r) for _, _, l, r, _ in steps])
        for i, (a, b, l, r, up) in enumerate(steps):
            seg = S.at[l:r + 1]
            s.phase(500)
            two.judge(a, up)
            s.phase(500)
            _segment(g, arr, S, route, done, seg, (up, S.head[a]))
            new = max([res] + [val[v] for v in seg])
            rv.set(new, 'warm' if new != res else 'plain')
            res = new
            if not up:
                rows[k][1].text(res).style('ok')
                out.append(res)
            if caps[k][i]:
                s.step(caps[k][i])
            else:
                s.phase(700)
            rv.set(style='plain')
            done += seg
            if up:
                two.jump(a, up)
            _segment(g, arr, S, route, done, [])
    assert out == OUT and segs[0] == segs[1] == [(3, 3), (4, 4), (0, 1)] and sorted(done) == [1, 2, 3, 5]
    two.g.hide()
    rv.hide()
    for c, _ in rows:
        c.style('plain')
    s.step('三段合起來恰好是路徑 3–1–2–5 的四個節點，沒有遺漏，也沒有重複。兩筆路徑詢問的答案依序是 4 與 3，與範例輸出相符。')
    return s
