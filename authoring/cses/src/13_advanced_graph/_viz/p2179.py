"""2179 Even Outdegree Edges：DFS 退回時，用連到父節點的那條樹邊把每個點的出度修正成偶數。"""
from itertools import product

from viz import C, Scene

N = 4
EDGES_IN = [(1, 2), (2, 3), (3, 4), (1, 4)]
SAMPLE_OUT = [(1, 2), (3, 2), (3, 4), (1, 4)]


def _solve(n, edges):
    """與 AC 程式相同。回傳每條邊的方向 way、出度 deg、每個連通塊的根是否為偶數，以及逐步的事件 log。"""
    adj = {v: [] for v in range(1, n + 1)}
    for i, (a, b) in enumerate(edges):
        adj[a].append((b, i))
        adj[b].append((a, i))
    way, deg, vis, done, log, ok = {}, dict.fromkeys(adj, 0), set(), set(), [], {}

    def orient(i, a, b):
        way[i] = (a, b)
        deg[a] += 1

    def dfs(u):
        vis.add(u)
        log.append(('walk', u, None, None, dict(deg)))
        for v, i in adj[u]:
            if i in done:
                continue
            done.add(i)
            if v in vis:
                orient(i, u, v)
                log.append(('back', u, v, i, dict(deg)))
            else:
                log.append(('tree', u, v, i, dict(deg)))
                dfs(v)
                before = dict(deg)
                if deg[v] % 2 == 1:
                    orient(i, v, u)
                else:
                    orient(i, u, v)
                log.append(('leave', u, v, i, (before, dict(deg))))

    for r in adj:
        if r not in vis:
            dfs(r)
            ok[r] = deg[r] % 2 == 0
    return way, deg, ok, log


def _deg(n, arrows):
    d = dict.fromkeys(range(1, n + 1), 0)
    for a, _ in arrows:
        d[a] += 1
    return d


def _possible(n, edges):
    """暴力枚舉所有定向，是否有一種讓每個點的出度都是偶數。"""
    return any(all(x % 2 == 0 for x in _deg(n, [e if p else e[::-1] for e, p in zip(edges, pick)]).values()) for pick in product((0, 1), repeat=len(edges)))


WAY, DEG, OK, LOG = _solve(N, EDGES_IN)
assert OK == {1: True} and DEG == {1: 0, 2: 2, 3: 0, 4: 2} == _deg(N, WAY.values())
assert [WAY[i] for i in range(N)] == [(2, 1), (2, 3), (4, 3), (4, 1)]
assert _deg(N, SAMPLE_OUT) == {1: 2, 2: 0, 3: 2, 4: 0} and _possible(N, EDGES_IN)

TRI = [(1, 2), (2, 3), (1, 3)]
assert not _possible(3, TRI)


def _badge(s, x, y, v, w=34):
    """目前的出度：奇數紅色、偶數綠色。"""
    return s.pill(x, y, v, 'bad' if v % 2 else 'ok', fs=16, h=26, w=w, mono=True)


def _mark(cell, v):
    return cell.text(v).style('bad' if v % 2 else 'ok')


def parity():
    """每條邊只讓起點的出度加一，總和固定等於邊數。"""
    s = Scene('一條由 a 指向 b 的邊只讓 a 的出度加一。同一個三角形的兩種定向，出度分別是 1、1、1 與 2、1、0，總和都是 3')
    r = 19
    pos = {'a': (30, 92), 'b': (130, 92)}
    s.label(80, 10, '一條邊', fs=17, fw=700)
    g = s.graph(pos, [('a', 'b')], directed=True, r=r, fs=18, edge='ink')
    g['a'].style('on')
    s.mono(30, 130, '+1', fs=18, fw=700, fill=C.V)
    s.mono(130, 130, '+0', fs=18, fw=700, fill=C.MUTED)
    s.label(80, 178, '起點的出度加一', fs=16, fw=600, fill=C.V)
    for ox, name, arrows in ((250, '三角形，第一種定向', [(1, 2), (2, 3), (3, 1)]), (500, '三角形，第二種定向', [(1, 2), (2, 3), (1, 3)])):
        assert {tuple(sorted(e)) for e in arrows} == {tuple(sorted(e)) for e in TRI}
        d = _deg(3, arrows)
        assert sum(d.values()) == len(TRI) == 3
        pos = {1: (ox + 90, 46), 2: (ox + 38, 134), 3: (ox + 142, 134)}
        s.label(ox + 90, 10, name, fs=17, fw=700)
        s.graph(pos, arrows, directed=True, r=r, fs=18, edge='ink')
        for v, (dx, dy) in {1: (44, 0), 2: (-44, 0), 3: (44, 0)}.items():
            _badge(s, pos[v][0] + dx, pos[v][1] + dy, d[v])
        s.mono(ox + 90, 178, f'{d[1]} + {d[2]} + {d[3]} = 3', fs=18, fw=700, fill=C.INK)
    return s


# 自訂的圖：DFS 走完 4 的子樹時，4 的五條邊只剩 3-4 還沒定向
MINE = [(1, 2), (2, 3), (3, 4), (1, 4), (4, 5), (5, 6), (4, 6), (4, 7)]
MWAY, MDEG, MOK, MLOG = _solve(7, MINE)
assert MOK == {1: True} and MDEG == {1: 0, 2: 2, 3: 0, 4: 4, 5: 0, 6: 2, 7: 0} and len(MINE) == sum(MDEG.values()) == 8
MPOS = {1: (112, 24), 2: (112, 88), 3: (112, 152), 4: (112, 216), 5: (56, 284), 7: (168, 284), 6: (56, 348)}


def last():
    """退回之前，v 的邊只剩連到父節點的那一條還沒定向。"""
    v, p = 4, 3
    leave = next(k for k, e in enumerate(MLOG) if e[0] == 'leave' and e[2] == v)
    before = MLOG[leave][4][0]
    fixed = {e[3]: MWAY[e[3]] for e in MLOG[:leave] if e[0] in ('back', 'leave')}      # 這一刻已經定向的邊
    mine = [i for i, e in enumerate(MINE) if v in e]
    left = [i for i in mine if i not in fixed]
    assert len(mine) == 5 and [MINE[i] for i in left] == [(p, v)] and before[v] == sum(a == v for a, _ in fixed.values()) == 3
    rows = [((4, 5), '連到子節點的樹邊'), ((4, 7), '連到子節點的樹邊'), ((4, 1), '往上的回邊'), ((6, 4), '子孫連上來的回邊'), ((3, 4), '連到父節點的樹邊')]
    ids = [next(i for i in mine if set(MINE[i]) == set(e)) for e, _ in rows]

    s = Scene('自訂的圖，DFS 剛走完點 4 的子樹。4 的五條邊中，4 到 5、4 到 7、4 到 1、6 到 4 都已經定向，只剩連到父節點 3 的邊；4 的出度是 3，定成 4 到 3 之後變成 4')
    curve = {(4, 1): -96, (6, 4): -44}
    g = s.graph(MPOS, [(1, 2), (2, 3)], r=19, fs=18, edge='idle')
    base = {}
    for i, (a, b) in fixed.items():
        tree = (a, b) not in curve
        base[i] = g.link(a, b, curve.get((a, b), 0), 'ink' if i in mine else 'idle', dash=None if tree else '6 5')
    plain = g.link(p, v, 0, 'ink', dash=None, directed=False)
    final = g.link(v, p, 0, 'ok', dash=None).hide()
    s.label(MPOS[p][0] - 28, MPOS[p][1], '父節點', fs=15, fill=C.MUTED, anchor='end')
    g[v].style('on')
    badge = _badge(s, MPOS[v][0] - 46, MPOS[v][1], before[v])
    badge.hide()
    hint = s.label(MPOS[v][0] - 68, MPOS[v][1], '出度', fs=15, fill=C.MUTED, anchor='end', op=0)
    x, y0, h = 290, 40, 52
    s.label(x + 34, 14, '4 的邊', fs=15, fill=C.MUTED)
    s.label(x + 86, 14, '種類', fs=15, fill=C.MUTED, anchor='start')
    s.label(x + 290, 14, '方向', fs=15, fill=C.MUTED)
    line = []
    for k, (e, kind) in enumerate(rows):
        y = y0 + k * h
        a, b = MINE[ids[k]]
        line.append((s.cell(x, y, 68, 38, f'{a}-{b}', 'plain', 17), s.label(x + 86, y + 19, kind, fs=16, fill=C.INK3, anchor='start', fw=500),
                     s.cell(x + 246, y, 88, 38, '', 'plain', 17)))
    total = s.label(x, y0 + 5 * h + 20, '', fs=17, fw=700, anchor='start')
    s.step('自訂的圖，實線是樹邊，虛線是回邊。DFS 剛走完 4 的整棵子樹，準備退回父節點 3。右側列出 4 的五條邊，逐一確認方向是否已經決定。')

    def show(ks):
        for k in ks:
            line[k][0].style('on')
            line[k][2].text('{} → {}'.format(*fixed[ids[k]])).style('soft')
            base[ids[k]].style('on')

    def rest(ks):
        for k in ks:
            line[k][0].style('pale')
            line[k][2].style('pale')
            base[ids[k]].style('ink')

    show((0, 1))
    s.step('4-5 與 4-7 是連到子節點的樹邊。從 5 與 7 退回 4 的時候，方向就已經決定。')
    rest((0, 1))
    show((2,))
    s.step('1-4 是 4 往上的回邊。4 檢查到它的時候，1 已經走過，當時就定成 4 → 1。')
    rest((2,))
    show((3,))
    s.step('4-6 是子孫連上來的回邊。6 檢查到它的時候，4 已經走過，當時就定成 6 → 4。')
    rest((3,))
    line[4][0].style('warm')
    line[4][2].text('未定').style('warm')
    plain.style('warm')
    s.step('最後是連到父節點的樹邊 3-4。只有它的方向還沒決定，要等 DFS 從 4 退回 3 的時候才定向。')
    outs = [k for k in range(4) if fixed[ids[k]][0] == v]
    assert outs == [0, 1, 2] and len(outs) == before[v]
    for k in outs:
        line[k][2].style('bad')
    badge.show()
    hint.show()
    total.set(text=f'從 4 出發的有 {len(outs)} 條，出度是奇數', fill=C.R)
    s.step('從 4 出發的是紅框的 4 → 5、4 → 7、4 → 1，所以出度是 3，是奇數。這三條的方向都已經固定，只有 3-4 還能讓出度加一。')
    after = MLOG[leave][4][1]
    assert after[v] == 4 and MWAY[ids[4]] == (v, p)
    plain.hide()
    final.show()
    line[4][0].style('ok')
    line[4][2].text('4 → 3').style('ok')
    for k in outs:
        line[k][2].style('ok')
    _mark(badge, after[v])
    total.set(text='從 4 出發的有 4 條，出度是偶數', fill=C.G)
    s.step('把 3-4 定成 4 → 3，出度由 3 變成 4，成為偶數。4 的五條邊都已經定向，出度不會再改變。')
    return s


def _chain(s, x, y, dy, way, deg, n, bend, r=19):
    """DFS 樹是一條鏈的圖：依方向畫出箭頭，點的右側是出度。"""
    pos = {v: (x, y + (v - 1) * dy) for v in range(1, n + 1)}
    g = s.graph(pos, [], r=r, fs=18)
    for a, b in way.values():
        far = abs(a - b) > 1
        g.link(a, b, bend if far else 0, 'ink', dash='6 5' if far else None)
    return g, {v: _badge(s, x + 48, pos[v][1], deg[v]) for v in pos}


def root():
    """根沒有邊可以調整，出度的奇偶由邊數決定。"""
    s = Scene('左圖有 4 條邊，其他三個點的出度是 2、0、2，根的出度是 0，是偶數。右圖有 3 條邊，其他兩個點的出度是 0、2，根的出度是 1，是奇數，無解')
    tway, tdeg, tok, _ = _solve(3, TRI)
    assert tok == {1: False} and tdeg == {1: 1, 2: 0, 3: 2}
    for ox, title, way, deg, n, good in ((0, '邊數是偶數', WAY, DEG, N, True), (380, '邊數是奇數', tway, tdeg, 3, False)):
        s.label(ox + 158, 8, title, fs=17, fw=700)
        g, b = _chain(s, ox + 46, 62, 72, way, deg, n, 66)
        g[1].style('on')
        s.label(ox + 46, 30, '根', fs=15, fill=C.V, fw=700)
        m, others = len(way), [deg[v] for v in range(2, n + 1)]
        assert deg[1] == m - sum(others) and all(d % 2 == 0 for d in others) and good == (deg[1] % 2 == 0)
        x = ox + 142
        for k, (a, t, color) in enumerate((('邊數', m, C.INK3), ('其他點', ' + '.join(map(str, others)) + f' = {sum(others)}', C.G), ('根', f'{m} - {sum(others)} = {deg[1]}', C.G if good else C.R))):
            y = 72 + k * 40
            s.label(x, y, a, fs=16, fill=color, fw=600, anchor='start')
            s.mono(x + 62, y, t, fs=17, fill=color, fw=700, anchor='start')
        s.mark(x + 9, 210, good, r=9)
        s.label(x + 26, 210, '根是偶數，有解' if good else '根是奇數，無解', fs=17, fw=700, fill=C.G if good else C.R, anchor='start')
    return s


POS = {v: (96, 26 + (v - 1) * 82) for v in range(1, N + 1)}


def run():
    """範例推演：退回時依出度的奇偶決定樹邊的方向。"""
    s = Scene('範例的四個點從 1 依序走到 4，回邊定成 4 到 1，退回時樹邊依序定成 4 到 3、2 到 3、2 到 1，四個點的出度是 0、2、0、2')
    bend = 100
    tree = [(1, 2), (2, 3), (3, 4)]
    g = s.graph(POS, tree, r=22, fs=19)
    plain = {i: g.edge(*e) for i, e in enumerate(EDGES_IN) if e in tree}
    plain[3] = g.link(4, 1, bend, 'idle', dash=None, directed=False)
    arrow = {i: g.link(*WAY[i], bend if i == 3 else 0, 'ink', dash='6 5' if i == 3 else None).hide() for i in WAY}
    badge = {v: _badge(s, POS[v][0] + 58, POS[v][1], 0, w=40) for v in POS}
    s.label(POS[1][0] + 58, 0, '出度', fs=14, fill=C.MUTED)
    t = s.table(270, 22, [[f'{a}-{b}', ''] for a, b in EDGES_IN], w=84, h=38, gap=6, cols=['兩端', '方向'], style='plain', fs=17)
    now = s.label(270, 252, '', fs=17, fw=700, anchor='start')
    calc = [s.label(270, 252 + 30 * k, '', fs=17, fw=600, anchor='start') for k in range(1, 3)]
    s.step('範例的圖有 4 條邊，點 1 畫在最上方。點旁的方框是目前的出度，綠色是偶數，紅色是奇數，一開始都是 0。')

    def calm():
        for i in range(N):
            for j in (1, 2):
                t[i + 1, j].style('plain')
            if i in shown:
                arrow[i].style('ink')

    shown, walked = set(), []
    for what, u, _, i, _ in LOG:
        if what == 'walk':
            for x in walked:
                g[x].style('pale')
            g[u].style('on')
            walked.append(u)
            if u != N:
                s.phase(350)
        elif what == 'tree':
            plain[i].style('on')
            t[i + 1, 1].style('soft')
    assert walked == [1, 2, 3, 4]
    now.set(text='依序走到 1、2、3、4', fill=C.V)
    s.step('從 1 開始 DFS，依序走到 2、3、4。經過的三條邊標成紫色，都是樹邊，先不決定方向。')

    look = {
        4: '4 的邊只剩橙色的 3-4 還沒定向。4 的出度是 1，是奇數，需要再增加 1。',
        3: '3 的邊只剩橙色的 2-3 還沒定向。3 的出度是 0，已經是偶數，不能再增加。',
        2: '2 的邊只剩橙色的 1-2 還沒定向。2 的出度是 1，是奇數，需要再增加 1。',
    }
    fix = {
        4: '出度是奇數，所以把 3-4 定成 4 → 3，4 的出度變成 1 + 1 = 2。4 的邊全部定向，退回 3。',
        3: '出度是偶數，所以把 2-3 定成 2 → 3，3 的出度維持 0。增加的是 2 的出度，變成 0 + 1 = 1。退回 2。',
        2: '出度是奇數，所以把 1-2 定成 2 → 1，2 的出度變成 1 + 1 = 2。2 的邊全部定向，退回 1。',
    }

    def settle(i, deg):
        """第 i 條邊定向，更新出度。"""
        plain[i].hide()
        shown.add(i)
        arrow[i].show().style('warm')
        t[i + 1, 1].style('warm')
        t[i + 1, 2].text('{} → {}'.format(*WAY[i])).style('warm')
        for v in badge:
            _mark(badge[v], deg[v])

    for what, u, w, i, d in LOG:
        if what == 'back':
            calm()
            now.set(text=f'{u} 檢查鄰居 {w}', fill=C.V)
            settle(i, d)
            s.step('4 檢查鄰居 1。1 已經走過，所以 1-4 是回邊，立刻定成 4 → 1。4 的出度變成 1，是奇數。')
        elif what == 'leave':
            before, deg = d
            odd = before[w] % 2 == 1
            assert [j for j, e in enumerate(EDGES_IN) if w in e and j not in shown] == [i]      # 只剩這一條邊
            calm()
            now.set(text=f'{w} 的出度 {before[w]} 是{"奇數" if odd else "偶數"}', fill=C.R if odd else C.G)
            plain[i].style('warm')
            t[i + 1, 1].style('warm')
            s.step(look[w])
            settle(i, deg)
            assert WAY[i] == ((w, u) if odd else (u, w)) and deg[w] == before[w] + odd == DEG[w]
            now.set(text=f'{w} 的出度{"變成" if odd else "維持"} {deg[w]}', fill=C.G)
            g[w].style('pale')
            g[u].style('on')
            s.step(fix[w])
    calm()
    others = [DEG[v] for v in range(2, N + 1)]
    now.set(text=f'邊數 {len(EDGES_IN)}', fill=C.INK3)
    calc[0].set(text='其他點 ' + ' + '.join(map(str, others)) + f' = {sum(others)}', fill=C.G)
    calc[1].set(text=f'根 1 的出度 {len(EDGES_IN)} - {sum(others)} = {DEG[1]}', fill=C.V)
    assert DEG[1] == len(EDGES_IN) - sum(others) == 0
    s.step('根 1 沒有父節點，沒有邊可以調整。出度的總和等於邊數 4，扣掉其他點的 2 + 0 + 2 = 4，根的出度是 0，是偶數。')
    for v in POS:
        g[v].style('ok')
    for i in range(N):
        t[i + 1, 2].style('ok')
    s.step('依輸入順序輸出 `2 1`、`2 3`、`4 3`、`4 1`。與範例的定向不同，但四個點的出度 0、2、0、2 都是偶數，同樣合法。')
    return s
