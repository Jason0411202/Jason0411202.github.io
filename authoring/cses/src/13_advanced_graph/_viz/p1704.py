"""1704 Network Renovation：葉節點依 DFS 順序排成一列，位置相差 h 的兩兩相連，每條樹邊都有新邊接通。"""
from viz import C, Scene, hull

N = 5
EDGES_IN = [(1, 2), (1, 3), (3, 4), (3, 5)]
OUT = [(2, 4), (4, 5)]


def _solve(n, edges):
    """與 AC 程式相同。回傳根、DFS 順序、父節點、葉節點序列、h、新邊。"""
    adj = {v: [] for v in range(1, n + 1)}
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    root = 1
    while len(adj[root]) == 1:
        root += 1
    order, par, leaves = [], {root: 0}, []

    def dfs(u, p):
        order.append(u)
        if len(adj[u]) == 1:
            leaves.append(u)
        for v in adj[u]:
            if v != p:
                par[v] = u
                dfs(v, u)

    dfs(root, 0)
    L = len(leaves)
    h = L // 2
    return root, order, par, leaves, h, [(leaves[i], leaves[i + h]) for i in range((L + 1) // 2)]


def _joined(n, edges):
    seen, st = {1}, [1]
    while st:
        u = st.pop()
        for a, b in edges:
            for x, y in ((a, b), (b, a)):
                if x == u and y not in seen:
                    seen.add(y)
                    st.append(y)
    return len(seen) == n


def _safe(n, edges):
    """暴力檢查：任何一條邊斷掉後仍然連通。"""
    return all(_joined(n, edges[:k] + edges[k + 1:]) for k in range(len(edges)))


def _below(par, v):
    """v 的子樹。"""
    out = [v]
    for u in out:
        out += [w for w in par if par[w] == u]
    return out


ROOT, ORDER, PAR, LEAVES, H, NEW = _solve(N, EDGES_IN)
assert (ROOT, LEAVES, H, NEW) == (1, [2, 4, 5], 1, OUT) and _safe(N, EDGES_IN + NEW)
assert not any(_safe(N, EDGES_IN + [(a, b)]) for a in range(1, N) for b in range(a + 1, N + 1))      # 一條不夠

# 自訂的樹：1 到 5 是 R、A、B、C、D，6 到 12 是葉節點，位置 0 到 6
MINE = [(1, 2), (1, 12), (2, 6), (2, 3), (3, 4), (3, 9), (3, 5), (4, 7), (4, 8), (5, 10), (5, 11)]
_, _, MPAR, MLEAVES, MH, MNEW = _solve(12, MINE)
M = len(MLEAVES)
assert MLEAVES == list(range(6, 13)) and MH == 3 and len(MNEW) == 4 and _safe(12, MINE + MNEW)
PAIRS = [(a - 6, b - 6) for a, b in MNEW]
assert PAIRS == [(0, 3), (1, 4), (2, 5), (3, 6)]
MNAME = {1: 'R', 2: 'A', 3: 'B', 4: 'C', 5: 'D', **{6 + i: i for i in range(M)}}


def _part(v):
    """v 的子樹在葉節點序列上的一段，並確認是連續的。"""
    spot = sorted(MLEAVES.index(u) for u in _below(MPAR, v) if u in MLEAVES)
    assert spot == list(range(spot[0], spot[-1] + 1)) and len(spot) < M
    return spot[0], spot[-1]


def leaf():
    """每個葉節點都至少要接一條新邊。"""
    s = Scene('左圖中，葉節點唯一的邊斷掉後，它就與其他電腦分開。右圖有 7 個葉節點，三條新邊最多接到 6 個，第 7 個還需要另一條新邊')
    s.label(130, 10, '葉節點只有一條邊', fs=17, fw=700)
    pos = {0: (40, 66), 1: (40, 142), 2: (112, 104), 3: (222, 104)}
    s.zone([pos[v] for v in (0, 1, 2)], 32)
    g = s.graph(pos, [(0, 2), (1, 2), (2, 3)], r=18, names=dict.fromkeys(pos, ''), edge='ink')
    g.edge(2, 3).style('bad')
    g[3].style('bad')
    s.mark(pos[2][0] + 55, 104, False, r=10)
    s.label(130, 198, '斷掉之後，紅色的點連不到其他電腦', fs=15, fill=C.R, fw=600)
    x0, y = 344, 118
    s.label(x0 + 3 * 54, 10, '7 個葉節點至少要 4 條新邊', fs=17, fw=700)
    row = s.graph({i: (x0 + 54 * i, y) for i in range(7)}, [], r=18, names=dict.fromkeys(range(7), ''), style='warm')
    for i in (0, 2, 4):
        row.link(i, i + 1, 56, 'warm', dash=None, directed=False)
    row[6].style('bad')
    for i in (0, 2, 4):
        s.label(x0 + 54 * i + 27, 160, '2 個', fs=15, fill=C.O, fw=600)
    s.label(x0 + 54 * 6, 160, '還少一條', fs=15, fill=C.R, fw=600)
    s.label(x0 + 3 * 54, 198, '3 條新邊最多接到 2 + 2 + 2 = 6 個', fs=15, fill=C.O, fw=600)
    return s


def _tree(s, y0=24, dy=62, dx=84, x0=40):
    """自訂的樹：葉節點由左到右對齊下方的序列。"""
    col = {1: 3.75, 2: 1.5, 3: 3, 4: 1.5, 5: 4.5, **{6 + i: i for i in range(M)}}
    deep = {1: 0}
    for v in MPAR:
        if MPAR[v]:
            deep[v] = deep[MPAR[v]] + 1
    return {v: (x0 + dx * col[v], y0 + dy * deep[v]) for v in col}


def block():
    """每條樹邊下方的葉節點，在序列上是連續的一段。"""
    s = Scene('自訂的樹有 7 個葉節點，依 DFS 順序排成一列。C、B、A 的子樹各自對應序列上的位置 1 到 2、1 到 5、0 到 5，都是連續的一段')
    pos = _tree(s)
    zone = s.zone([pos[4]], 27, op=0)
    base = 322
    for v in MLEAVES:
        s.line(pos[v][0], pos[v][1] + 22, pos[v][0], base - 8, stroke=C.LINE2, sw=1.3, dash='3 5')
    g = s.graph(pos, MINE, r=19, fs=18, names=MNAME, edge='ink')
    reach = g.link(9, 12, -22, 'ok', dash=None, directed=False).hide()
    a = s.arr(pos[6][0] - 22, base, [''] * M, size=44, gap=40, first=0, style='plain', fs=18, index=False)
    for i in range(M):
        a[i].text(i)
    s.mono(pos[6][0] - 34, base + 66, 'leaves', fs=15, fill=C.MUTED, anchor='start')
    frame = a.frame(0, 0, color=C.T).hide()
    cut = {v: s.mark((pos[v][0] + pos[MPAR[v]][0]) / 2, (pos[v][1] + pos[MPAR[v]][1]) / 2, False, r=10).hide() for v in (2, 3, 4, 9)}
    note = s.label(pos[12][0] + 22, base + 66, '', fs=17, fw=700, fill=C.T, anchor='end')
    s.step('自訂的樹，R 是根。數字是葉節點在 DFS 順序中的位置，從 0 開始。下方的序列 `leaves` 依位置排列，虛線連到對應的葉節點。')
    old = []

    def cutting(v):
        """斷開 v 上方的樹邊。"""
        while old:
            w = old.pop()
            cut[w].hide()
            g.edge(MPAR[w], w).style('ink')
            a.style(0, M - 1, 'plain')
            frame.hide()
            note.set(text='')
        for u in g:
            g[u].style('plain')
        g.edge(MPAR[v], v).style('bad')
        cut[v].show()
        old.append(v)
        zone.set(d=hull([pos[u] for u in _below(MPAR, v)], 27)).show()
        s.phase(700)
        l, r = _part(v)
        for i in range(l, r + 1):       # 依 DFS 順序逐一加入
            a[i].style('teal')
            a.fit(frame, l, i)
            if i < r:
                s.phase(320)
        note.set(text=f'位置 {l} 到 {r}，長度 {r - l + 1}')
        return l, r

    assert cutting(4) == (1, 2)
    s.step('斷開 C 上方的樹邊，青色是 C 的子樹，會與其他部分分開。裡面的葉節點在位置 1 與 2，在序列中相鄰。')
    assert cutting(3) == (1, 5)
    s.step('斷開 B 上方的樹邊。DFS 走進 B 之後，走完整棵子樹才離開，所以這段期間加入的 1 到 5 中間不會有別的葉節點。')
    assert cutting(2) == (0, 5)
    s.step('斷開 A 上方的樹邊，對應位置 0 到 5。根 R 的另一邊還有葉節點 6，所以這一段不會是全部的葉節點。')
    assert (3, 6) in PAIRS
    g[9].style('ok')
    g[12].style('ok')
    reach.show()
    a[3].style('okfill')
    a[6].style('okfill')
    s.step('要接回 A 的子樹，需要一條新邊，一端在青色範圍內，一端在外面，例如綠色的 3 與 6。在序列上，就是跨出青色外框的一對。')
    return s


def pair():
    """位置相差 h 的葉節點兩兩相連，奇數個時中間的用兩次。"""
    s = Scene('7 個葉節點排成一列，h 是 3，新邊連接位置 0 與 3、1 與 4、2 與 5、3 與 6，中間的位置 3 用了兩次')
    a = s.arr(0, 92, list(range(M)), size=48, gap=36, first=0, style='plain', fs=19, index=False)
    for k, (i, j) in enumerate(PAIRS):
        assert j - i == MH
        a.arc(i, j, 'warm', h=52, up=k != 3).p.tight = True
    a[3].style('warm')
    used = [sum(i in e for e in PAIRS) for i in range(M)]
    assert used == [1, 1, 1, 2, 1, 1, 1] and sum(used) == 2 * len(PAIRS) == 8
    s.label(a.cx(1) - 24, 180, '位置 3 用了兩次', fs=16, fill=C.O, fw=700)
    s.label(a.cx(1) - 24, 206, '分別連到 0 與 6', fs=15, fill=C.MUTED)
    return s


def cases():
    """三種長度與位置的段，都有新邊跨出去。"""
    rows = [
        (4, [(1, 4), (2, 5)], '長度 2，不超過 h = 3', '段內的 1 連到段外的 4'),
        (3, [(0, 3)], '長度 5，超過 h = 3', '段前的 0 連到段內的 3'),
        (2, [(3, 6)], '長度 6，超過 h = 3', '段後的 6 連到段內的 3'),
    ]
    s = Scene('C 的段是位置 1 到 2，新邊 1 到 4 與 2 到 5 跨出去。B 的段是 1 到 5，新邊 0 到 3 跨出去。A 的段是 0 到 5，新邊 3 到 6 跨出去')
    for k, (v, cross, size, why) in enumerate(rows):
        l, r = _part(v)
        n = r - l + 1
        y = 54 + 134 * k
        assert all((l <= i <= r) != (l <= j <= r) for i, j in cross) and all(e in PAIRS for e in cross)
        if n <= MH:
            assert cross == [e for e in PAIRS if l <= e[0] <= r]
        else:
            assert cross == ([(l - 1, l - 1 + MH)] if l else [(r + 1 - MH, r + 1)])
        a = s.arr(116, y, list(range(M)), size=42, gap=10, first=0, style='plain', fs=17, index=False)
        a.style(l, r, 'teal')
        a.frame(l, r, color=C.T)
        for e in PAIRS:
            if e not in cross:
                a.arc(*e, 'dim', h=30).p.tight = True
        for e in cross:
            a.arc(*e, 'ok', h=30).p.tight = True
            for i in e:
                a[i].style('ok')
        s.label(0, y + 10, f'{MNAME[v]} 的子樹', fs=17, fw=700, anchor='start')
        s.label(0, y + 34, f'位置 {l} 到 {r}', fs=15, fill=C.T, fw=600, anchor='start')
        s.label(500, y + 8, size, fs=16, fw=700, fill=C.T, anchor='start')
        s.label(500, y + 34, why, fs=15, fw=600, fill=C.G, anchor='start')
    return s


POS = {1: (118, 26), 2: (44, 112), 3: (192, 112), 4: (126, 198), 5: (258, 198)}


def run():
    """範例推演：選根、收集葉節點、加上新邊，再逐一斷開每條樹邊。"""
    s = Scene('範例的樹以 1 為根，葉節點序列是 2、4、5，加上新邊 2 到 4 與 4 到 5。逐一斷開四條原有的邊，都有新邊接通')
    zone = s.zone([POS[2]], 30, op=0)
    g = s.graph(POS, EDGES_IN, r=21, fs=19, edge='ink')
    new = {(2, 4): g.link(2, 4, 0, 'warm', dash=None, directed=False).hide(), (4, 5): g.link(4, 5, 0, 'warm', dash=None, directed=False).hide()}
    cut = {v: s.mark((POS[v][0] + POS[PAR[v]][0]) / 2, (POS[v][1] + POS[PAR[v]][1]) / 2, False, r=10).hide() for v in PAR if PAR[v]}
    x = 372
    a = s.arr(x + 76, 14, [''] * 3, size=46, gap=8, first=0, style='plain', fs=19)
    s.mono(x + 64, 37, 'leaves', fs=16, fill=C.MUTED, anchor='end')
    calc = [s.label(x, 112 + 30 * k, '', fs=17, fw=600, anchor='start') for k in range(3)]
    now = s.label(x, 112, '', fs=17, fw=700, anchor='start')
    s.step('範例的樹有 4 條邊，每一條斷掉都會讓網路分開。目標是加上最少的新邊，使任何一條邊斷掉後仍然連通。')
    g[ROOT].style('on')
    now.set(text='1 有兩條邊，當根', fill=C.V)
    s.step('從編號 1 開始檢查，1 有兩條邊，不是葉節點，所以選 1 當根。')
    say = {
        2: '從 1 走到 2。2 只有一條邊，是葉節點，加入 `leaves`，位置是 0。',
        4: '退回 1，走到 3，再走到 4。4 只有一條邊，是葉節點，位置是 1。',
        5: '退回 3，走到 5。5 只有一條邊，是葉節點，位置是 2。整棵樹走完。',
    }
    for k, v in enumerate(LEAVES):
        for u in ORDER[(ORDER.index(LEAVES[k - 1]) if k else 0) + 1:ORDER.index(v) + 1]:
            for w in POS:
                if g[w].st == 'on':
                    g[w].style('warm' if w in LEAVES else 'pale')
            g[u].style('on')
            if u != v:
                s.phase(700)
        for i in range(k):
            a[i].style('plain')
        a[k].text(v).style('warm')
        now.set(text=f'{v} 是葉節點', fill=C.O)
        s.step(say[v])
    L = len(LEAVES)
    now.set(text='')
    for v in POS:
        g[v].style('warm' if v in LEAVES else 'plain')
    a[L - 1].style('plain')
    assert L == 3 and H == 1 and len(NEW) == 2
    for line, text in zip(calc, (f'葉節點 L = {L} 個', f'間隔 h = ⌊{L}/2⌋ = {H}', f'新邊 ⌈{L}/2⌉ = {len(NEW)} 條')):
        line.set(text=text, fill=C.INK3)
    s.step('葉節點有 3 個，間隔 h = ⌊3/2⌋ = 1，需要 ⌈3/2⌉ = 2 條新邊，每一條連接位置相差 1 的兩個葉節點。')
    tell = ['位置 0 是 2，位置 0 + 1 是 4，加上新邊 2-4。', '位置 1 是 4，位置 1 + 1 是 5，加上新邊 4-5。葉節點 4 用了兩次，3 個葉節點都接上了新邊。']
    for i, e in enumerate(NEW):
        a.style(0, L - 1, 'plain')
        for f in new:
            if f in NEW[:i]:
                new[f].style('ink')
        a[i].style('warm')
        a[i + H].style('warm')
        new[e].show()
        s.step(tell[i])
    a.style(0, L - 1, 'plain')
    for line in calc:
        line.set(text='')
    talk = {
        2: '最後檢查每條邊。斷開 1-2，青色的 2 與其他電腦分開，綠色的新邊 2-4 把兩邊接通。',
        3: '斷開 1-3，青色的 3、4、5 與其他電腦分開，同樣由新邊 2-4 接通。',
        4: '斷開 3-4，青色的 4 與其他電腦分開，新邊 2-4 與 4-5 都能接通。',
        5: '斷開 3-5，青色的 5 與其他電腦分開，由新邊 4-5 接通。',
    }
    before = None
    for v in ORDER[1:]:
        inside = _below(PAR, v)
        cross = [e for e in NEW if (e[0] in inside) != (e[1] in inside)]
        assert cross == {2: [(2, 4)], 3: [(2, 4)], 4: [(2, 4), (4, 5)], 5: [(4, 5)]}[v]
        if before:
            cut[before].hide()
            g.edge(PAR[before], before).style('ink')
        before = v
        for u in POS:
            g[u].style('plain')
        for e in new:
            new[e].style('ink')
        g.edge(PAR[v], v).style('bad')
        cut[v].show()
        zone.set(d=hull([POS[u] for u in inside], 30)).show()
        now.set(text=f'{PAR[v]}-{v} 斷開', fill=C.R)
        calc[1].set(text='')
        s.phase(900)
        for e in cross:
            new[e].style('ok')
        calc[1].set(text='由 ' + '、'.join('{}-{}'.format(*e) for e in cross) + ' 接通', fill=C.G)
        s.step(talk[v])
    cut[before].hide()
    g.edge(PAR[before], before).style('ink')
    zone.hide()
    for v in POS:
        g[v].style('ok')
    for e in new:
        new[e].style('ok')
    now.set(text='輸出 2 條新邊', fill=C.G)
    calc[1].set(text='2-4 與 4-5', fill=C.G)
    s.step('如果斷掉的是新邊，原本的樹仍然完整，也保持連通。輸出 2，接著是 `2 4` 與 `4 5`，與範例相同。')
    return s
