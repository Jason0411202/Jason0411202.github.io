"""1139 Distinct Colors：重兒子子樹的統計留給父節點沿用，只把輕兒子的子樹重新加入。"""
from viz import C, Scene, rooted, tree_pos

EDGES = [(1, 2), (1, 3), (3, 4), (3, 5)]  # 範例
COLOR = [0, 2, 3, 2, 2, 1]
OUT = [3, 1, 2, 1, 1]
TREE = [(1, 2), (1, 3), (2, 4), (3, 5), (4, 6), (4, 7), (5, 8), (5, 9), (9, 10)]  # 自訂的樹，與 2134 相同
DYE = {1: ('#93c5fd', '#1d4ed8'), 2: ('#fde68a', '#a16207'), 3: ('#fbcfe8', '#be185d')}  # 題目的顏色：底色、框線


class _Dfs:
    """與 AC 程式的 dfs1 相同：子樹大小、重兒子與樹壓平。"""

    def __init__(self, edges):
        self.edges = edges
        adj = {v: [] for v in range(1, len(edges) + 2)}
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        self.adj, self.par, self.sz, self.heavy = adj, {}, {}, dict.fromkeys(adj, 0)
        self.tin, self.tout, self.ver = {}, {}, []

        def dfs1(u, p):
            self.par[u], self.sz[u], self.tin[u] = p, 1, len(self.ver)
            self.ver.append(u)
            for v in adj[u]:
                if v == p:
                    continue
                dfs1(v, u)
                self.sz[u] += self.sz[v]
                if self.heavy[u] == 0 or self.sz[v] > self.sz[self.heavy[u]]:
                    self.heavy[u] = v
            self.tout[u] = len(self.ver)

        dfs1(1, 0)

    def sub(self, v):
        return self.ver[self.tin[v]:self.tout[v]]

    def light(self, u):
        return [v for v in self.adj[u] if v not in (self.par[u], self.heavy[u])]

    def thick(self, a, b):
        return self.heavy[a] == b or self.heavy[b] == a


S, T = _Dfs(EDGES), _Dfs(TREE)


def _draw(s, h, pos, **kw):
    g = s.graph(pos, h.edges, **kw)
    for a, b in h.edges:
        thick = h.thick(a, b)
        g.edge(a, b).path.set(stroke=C.INK3 if thick else C.LINE2, sw=5 if thick else 1.8, dash='1 0' if thick else '5 4')
    return g


def _dye(cell, x, sw=1.8):
    """把格子塗成題目的顏色 x。"""
    fill, stroke = DYE[x]
    cell.r.set(fill=fill, stroke=stroke, sw=sw)
    cell.t.set(fill=C.INK)
    return cell


def dup():
    s = Scene('範例中節點 2 的子樹有 1 種顏色、節點 3 的子樹有 2 種、節點 1 自己有 1 種，相加得到 4；顏色 2 出現兩次，實際只有 3 種')
    kids, _ = rooted(EDGES)
    pos = tree_pos(kids, 1, 54, 52, 92, 84)
    s.rect(pos[2][0] - 34, pos[2][1] - 32, 68, 64, fill=C.PAPER2, stroke=C.LINE2, rx=14, dash='5 4')
    s.rect(pos[4][0] - 34, pos[3][1] - 32, pos[5][0] - pos[4][0] + 68, 84 + 64, fill=C.PAPER2, stroke=C.LINE2, rx=14, dash='5 4')
    g = s.graph(pos, EDGES)
    for v in g:
        _dye(g[v], COLOR[v])
    x0, y0, dy = 330, 30, 54
    s.label(x0 + 124, 8, '子樹中的顏色', fs=13, fill=C.MUTED, anchor='start')
    s.label(x0 + 240, 8, '種類數', fs=13, fill=C.MUTED, anchor='start')
    groups = [('節點 2 的子樹', S.sub(2)), ('節點 3 的子樹', S.sub(3)), ('節點 1 自己', [1])]
    seen, total = {}, 0
    for k, (name, nodes) in enumerate(groups):
        y = y0 + k * dy
        s.label(x0, y + 18, name, fs=15, anchor='start')
        kinds = []
        for v in nodes:
            if COLOR[v] not in kinds:
                kinds.append(COLOR[v])
        for i, c in enumerate(kinds):
            box = _dye(s.cell(x0 + 124 + 52 * i, y, 44, 36, c, fs=18), c)
            seen.setdefault(c, []).append(box)
        s.label(x0 + 240, y + 18, f'{len(kinds)} 種', fs=16, anchor='start', fw=600)
        total += len(kinds)
    real = len({COLOR[v] for v in S.sub(1)})
    assert (total, real) == (4, 3) and [c for c in seen if len(seen[c]) > 1] == [2]
    for box in seen[2]:
        s.rect(box.x - 5, box.y - 5, 54, 46, fill='none', stroke=C.R, sw=2.6, rx=9)
    y = y0 + 3 * dy
    s.line(x0, y - 4, x0 + 290, y - 4, stroke=C.LINE2)
    s.mark(x0 + 10, y + 18, False)
    s.label(x0 + 28, y + 18, '直接相加', fs=15, anchor='start', fill=C.R, fw=600)
    s.label(x0 + 124, y + 18, f'1 + 2 + 1 = {total} 種', fs=16, anchor='start', fill=C.R, fw=600)
    s.mark(x0 + 10, y + 54, True)
    s.label(x0 + 28, y + 54, '實際的顏色', fs=15, anchor='start', fill=C.G, fw=600)
    for i, c in enumerate(sorted(seen)):
        _dye(s.cell(x0 + 124 + 40 * i, y + 38, 34, 32, c, fs=16), c)
    s.label(x0 + 254, y + 54, f'{real} 種', fs=16, anchor='start', fill=C.G, fw=600)
    return s


def keep():
    size = [5, 2, 1]
    s = Scene('子節點的子樹各有 5、2、1 個節點：都不保留要加入 9 個，保留最小的要加入 8 個，保留最大的只要加入 4 個')
    x0, u = 118, 32
    starts, x = [], x0
    for k in size + [1]:
        starts.append(x)
        x += k * u + 24
    for a, k, name in zip(starts, size + [1], ('子樹 A', '子樹 B', '子樹 C', '自己')):
        s.label(a + k * u / 2, 12, name, fs=14, fill=C.MUTED)
    for row, (name, hold) in enumerate((('都不保留', None), ('保留最小的 C', 2), ('保留最大的 A', 0))):
        y = 30 + 50 * row
        s.label(x0 - 14, y + 14, name, fs=15, anchor='end', fw=600)
        cost = 0
        for i, (a, k) in enumerate(zip(starts, size + [1])):
            for j in range(k):
                s.cell(a + j * u + 1, y, u - 2, 28, '', 'ok' if i == hold else 'warm', rx=5)
            cost += 0 if i == hold else k
        assert cost == (9, 8, 4)[row]
        s.label(x - 4, y + 14, f'加入 {cost} 個節點', fs=16, anchor='start', fw=600, fill=C.G if row == 2 else C.INK)
    s.legend(x0, 192, [('ok', '沿用已有的統計'), ('warm', '重新加入')], fs=14)
    return s


class _Count:
    """counter 畫成柱子：每個顏色一欄，欄中每一塊是一個已加入的節點，(x, base) 是第一欄的左緣與底線。"""

    def __init__(self, s, x, base, w=52, gap=18):
        self.s, self.x, self.base, self.w, self.gap = s, x, base, w, gap
        self.stack, self.cells = {c: [] for c in DYE}, {}
        for i, c in enumerate(DYE):
            cx = self.cx(c)
            s.line(cx - w / 2, base, cx + w / 2, base, stroke=C.INK3, sw=2)
            self.cells[c] = s.cell(cx - w / 2, base + 12, w, 36, 0, 'plain', 18)
            s.mono(cx, base + 61, i, fs=14, fill=C.MUTED)
            _dye(s.cell(cx - w / 2, base + 74, w, 24, f'顏色 {c}', fs=13), c)
        s.mono(x - 12, base + 30, 'counter', fs=14, fill=C.MUTED, anchor='end')
        s.label(x - 12, base + 61, '編號', fs=13, fill=C.MUTED, anchor='end')

    def cx(self, c):
        return self.x + (c - 1) * (self.w + self.gap) + self.w / 2

    @property
    def distinct(self):
        return sum(1 for c in self.stack if self.stack[c])

    def add(self, v, x, y):
        """節點 v 由 (x, y) 飛進它的顏色那一欄。"""
        c = COLOR[v]
        chip = _dye(self.s.cell(x - 21, y - 14, 42, 28, v, fs=16), c)
        chip.hide()
        self.s.phase(60)
        chip.show()
        chip.r.set(stroke=C.O, sw=3)
        k = len(self.stack[c])
        chip.move(self.cx(c) - 21, self.base - 4 - 32 * (k + 1) + 2)
        self.stack[c].append(chip)
        self.s.phase(520)
        self.cells[c].text(len(self.stack[c])).style('warm')

    def calm(self):
        for c, chips in self.stack.items():
            for q in chips:
                q.r.set(stroke=DYE[c][1], sw=1.8)
            self.cells[c].style('plain')

    def clear(self):
        for c, chips in self.stack.items():
            for q in chips:
                q.r.set(stroke=C.R, sw=3)
            if chips:
                self.cells[c].style('bad')
        self.s.phase(800)
        for c, chips in self.stack.items():
            for q in chips:
                q.hide()
            self.stack[c] = []
            self.cells[c].text(0).style('plain')


def run():
    s = Scene('範例的執行過程：輕兒子 2 與 5 記錄答案後清空，重兒子 4 與 3 的統計保留，最後五個節點的答案是 3 1 2 1 1')
    kids, _ = rooted(EDGES)
    pos = tree_pos(kids, 1, 44, 50, 92, 82)
    g = _draw(s, S, pos, r=20)
    for v in g:
        _dye(g[v], COLOR[v])
    ring = s.g(*pos[1], op=1)
    ring.circle(0, 0, 26, fill='none', stroke=C.V, sw=3.4)
    ans = s.arr(20, 270, [''] * 5, size=44, gap=6, fs=18, style='plain')
    s.mono(20, 256, 'ans', fs=14, fill=C.MUTED, anchor='start')
    col = _Count(s, 338, 186)
    call = s.cell(338, 14, 178, 34, '', 'on', 16)
    call.t.set(text='dfs2(1, 0, true)')
    after = s.label(528, 31, '', fs=15, anchor='start', fw=600)
    dv = s.cell(562, 198, 56, 36, 0, 'plain', 18)
    s.mono(590, 184, 'distinct', fs=14, fill=C.MUTED)
    ring.hide()
    call.hide()
    s.step('範例的樹，圓內是節點編號，底色是節點的顏色；粗線連向重兒子，虛線連向輕兒子。右側每種顏色一欄，`counter` 是這一欄有幾塊，`distinct` 是有幾欄不是空的。')
    log = []

    def enter(u, p, hold):
        col.calm()
        dv.style('plain')
        for i in range(1, 6):
            if log and i == log[-1]:
                ans[i].style('ok')
        ring.move(*pos[u]).show()
        call.show()
        call.t.set(text=f'dfs2({u}, {p}, {str(hold).lower()})')
        after.set(text='結束後保留' if hold else '結束後清空', fill=C.G if hold else C.R)

    def put(u, nodes):
        s.phase(300)
        for v in nodes:
            old = col.distinct
            col.add(v, *pos[v])
            dv.text(col.distinct)
            if col.distinct != old:
                dv.style('warm')
            s.phase(200)
        ans[u].text(col.distinct).style('okfill')
        log.append(u)
        assert col.distinct == OUT[u - 1]

    def wipe():
        col.calm()
        dv.style('bad')
        col.clear()
        dv.text(0).style('plain')

    order = []

    def dfs2(u, p, hold):
        for v in S.light(u):
            dfs2(v, u, False)
        if S.heavy[u]:
            dfs2(S.heavy[u], u, True)
        order.append((u, p, hold, [w for v in S.light(u) for w in S.sub(v)] + [u]))

    dfs2(1, 0, True)
    assert [x[:3] for x in order] == [(2, 1, False), (5, 3, False), (4, 3, True), (3, 1, True), (1, 0, True)]
    caps = {2: ('節點 1 先處理輕兒子 2。子樹只有節點 2，加入之後顏色 3 有 1 塊，`distinct` = 1，所以 `ans[2]` = 1。',
                '節點 2 是輕兒子，`keep` 是 `false`，結束前把統計清空。下一個節點就能從空的 `counter` 開始。'),
            5: ('接著處理節點 1 的重兒子 3，它同樣先處理輕兒子 5。子樹只有節點 5，`distinct` = 1，所以 `ans[5]` = 1。',
                '節點 5 也是輕兒子，統計同樣清空。'),
            4: ('輕兒子都處理完，才輪到節點 3 的重兒子 4。`ans[4]` = 1，而且 `keep` 是 `true`，這一塊留在 `counter` 中。', None),
            3: ('回到節點 3。重兒子 4 的統計已經在 `counter` 中，只要重新加入輕兒子 5，再加入節點 3 自己。`distinct` = 2，所以 `ans[3]` = 2。', None),
            1: ('回到節點 1。重兒子 3 的整棵子樹 4、5、3 都不用重新加入，只要加入輕兒子 2 與節點 1 自己。`distinct` = 3，所以 `ans[1]` = 3。', None)}
    for u, p, hold, nodes in order:
        enter(u, p, hold)
        assert nodes == {2: [2], 5: [5], 4: [4], 3: [5, 3], 1: [2, 1]}[u]
        put(u, nodes)
        s.step(caps[u][0])
        if not hold:
            wipe()
            s.step(caps[u][1])
    col.calm()
    dv.style('plain')
    ring.hide()
    call.hide()
    after.set(text='')
    ans.style(1, 5, 'okfill')
    assert [int(q.t.text) for q in ans] == OUT
    s.step('五個節點的答案都已記錄，依節點編號輸出 3 1 2 1 1。過程中只有輕兒子 2 與 5 被加入兩次，其餘節點各加入一次。')
    return s


def again():
    x = 7
    way = [7, 4, 2, 1]
    s = Scene('自訂的樹中，節點 7 往根走經過兩條輕邊，因此在處理節點 7、4、1 時各加入一次，所在子樹依序有 1、3、10 個節點')
    kids, _ = rooted(TREE)
    pos = tree_pos(kids, 1, 56, 36, 80, 66)
    g = _draw(s, T, pos)
    g[x].style('warm')
    x0, u = 436, 23
    s.label(x0 - 14, 14, '處理的節點', fs=13, fill=C.MUTED, anchor='end')
    s.label(x0, 14, '子樹的所有節點', fs=13, fill=C.MUTED, anchor='start')
    s.step('自訂的樹，粗線連向重兒子，虛線連向輕兒子。追蹤橙色的節點 7，從它自己往根走，數一數它總共被加入幾次。')
    times = 0
    caps = ['處理節點 7 自己時，第 1 次加入。節點 7 的子樹只有它自己，共 1 個節點。',
            '處理節點 4：7 是輕兒子，統計已經清空，所以第 2 次加入。節點 7 所在的子樹由 1 個節點變成 3 個。',
            '處理節點 2：4 是重兒子，它的子樹 4、6、7 的統計直接沿用，節點 7 不必重新加入。',
            '處理節點 1：2 是輕兒子，2、4、6、7 全部重新加入，這是節點 7 的第 3 次。所在的子樹由 4 個節點變成 10 個。']
    size = []
    for k, v in enumerate(way):
        below = way[k - 1] if k else None
        re = k == 0 or below != T.heavy[v]
        times += re
        inside = T.sub(v)
        size.append((len(inside), re))
        for w in g:
            g[w].style('warm' if w == x else 'on' if w == v else 'pale' if w in inside else 'plain')
        for a, b in TREE:
            thick = T.thick(a, b)
            hot = below and {a, b} == {v, below}
            g.edge(a, b).path.set(stroke=(C.O if re else C.G) if hot else C.INK3 if thick else C.LINE2, sw=5 if thick else 3 if hot else 1.8)
        y = 34 + 56 * k
        s.mono(x0 - 14, y + 15, v, fs=17, fw=700, anchor='end')
        for i, w in enumerate(inside):
            s.cell(x0 + u * i + 1, y, u - 2, 30, w, 'warm' if w == x else 'pale' if re else 'dim', 13, rx=4)
        s.label(x0, y + 42, f'第 {times} 次加入' if re else '沿用統計，不必加入', fs=13, anchor='start', fill=C.O if re else C.G, fw=600)
        s.step(caps[k])
    assert times == 3 and size == [(1, True), (3, True), (4, False), (10, True)]
    count = {}
    for v in g:
        w, n = v, 1
        while T.par[w]:
            n += T.heavy[T.par[w]] != w
            w = T.par[w]
        count[v] = n
    total, naive = sum(count.values()), sum(T.sz.values())
    assert (count[x], total, naive) == (3, 16, 32)
    side = {1: 'right', 2: 'left', 3: 'right', 4: 'left', 5: 'right', 9: 'right'}
    for v in g:
        g[v].style({1: 'plain', 2: 'pale', 3: 'warm'}[count[v]])
        g.tag(v, f'{count[v]} 次', side.get(v, 'down'), fs=14, color={1: C.MUTED, 2: C.V, 3: C.O}[count[v]], mono=False)
    for a, b in TREE:
        thick = T.thick(a, b)
        g.edge(a, b).path.set(stroke=C.INK3 if thick else C.LINE2, sw=5 if thick else 1.8)
    s.step(f'每個節點的次數都是 1 加上往根走時經過的虛線數，10 個節點總共加入 {total} 次。若每棵子樹都從頭統計，次數是所有子樹大小的總和，也就是 {naive} 次。')
    return s


def loop():
    v = 2
    s = Scene('樹壓平之後，節點 2 的子樹是 ver 的第 1 到 4 格；tin[2] 是 1，tout[2] 是 5，是離開節點 2 之後下一個要分配的編號')
    kids, _ = rooted(TREE)
    pos = tree_pos(kids, 1, 78, 24, 84, 54)
    g = _draw(s, T, pos)
    arr = s.arr(50, 316, T.ver, first=0, size=44, gap=6, fs=18, style='plain', name='ver')
    s.mono(38, 372, 't', fs=14, fill=C.MUTED, anchor='end')
    assert T.ver == [1, 2, 4, 6, 7, 3, 5, 8, 9, 10] and (T.tin[v], T.tout[v]) == (1, 5)
    for w in T.sub(v):
        g[w].style('warm')
        arr[T.tin[w]].style('warm')
    arr.pointer(T.tin[v], 'tin[2]', up=False, color=C.O)
    arr.pointer(T.tout[v], 'tout[2]', up=False, color=C.INK3)
    arr.brace(T.tin[v], T.tout[v] - 1, '節點 2 的子樹：t = 1 到 4', color=C.O, fs=14, fw=600)
    return s
