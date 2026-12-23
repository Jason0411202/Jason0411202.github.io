"""1705 Forbidden Cities：DFS 樹上刪掉一個點之後的分塊，以及用 tin 找出點所在的子樹。"""
from bisect import bisect_right

from viz import C, Dsu, Scene, dfs_low, hull

N = 5
ROADS = [(1, 2), (1, 3), (2, 3), (2, 4), (3, 4), (4, 5)]
ASK = [(1, 4, 2), (3, 5, 4), (3, 5, 2)]
OUT = ['YES', 'NO', 'YES']
T = dfs_low(ROADS, 1, 0, parent=True)
assert T.kids == {1: [2], 2: [3], 3: [4], 4: [5], 5: []} and T.back == [(3, 1), (4, 2)]
assert T.low == {1: 0, 2: 0, 3: 0, 4: 1, 5: 3} and T.tout == dict.fromkeys(range(1, 6), 4)

# 自訂的例子：刪掉 3 之後，三棵子樹分別是接回上方、只連到 3、沒有回邊
TREE = [(1, 2), (2, 3), (3, 4), (4, 5), (3, 6), (6, 7), (3, 8), (8, 9)]
EXTRA = [(5, 1), (7, 3)]
CUT = 3


def _low(edges):
    return dfs_low(edges, 1, 0, parent=True)


U = _low(TREE + EXTRA)
assert U.kids[3] == [4, 6, 8] and U.back == [(5, 1), (7, 3)] and {v: U.low[v] for v in U.kids[3]} == {4: 0, 6: 2, 8: 2}


def _block(t, x, c):
    """與 AC 程式相同：刪掉 c 之後 x 所在的那一塊。"""
    if t.tin[x] < t.tin[c] or t.tin[x] > t.tout[c]:
        return 0
    kids = t.kids[c]
    v = kids[bisect_right([t.tin[w] for w in kids], t.tin[x]) - 1]
    return 0 if t.low[v] < t.tin[c] else v


def _same(n, edges, a, b, c):
    d = Dsu(range(1, n + 1))
    for u, v in edges:
        if c not in (u, v):
            d.unite(u, v)
    return a != c and b != c and d.find(a) == d.find(b)


for _t, _e, _n in ((T, ROADS, 5), (U, TREE + EXTRA, 9)):
    for _c in range(1, _n + 1):
        for _a in range(1, _n + 1):
            for _b in range(1, _n + 1):
                if _c not in (_a, _b):
                    assert (_block(_t, _a, _c) == _block(_t, _b, _c)) == _same(_n, _e, _a, _b, _c)
assert ['YES' if _same(N, ROADS, *q) else 'NO' for q in ASK] == OUT


def cross():
    """回邊只會連到祖先：另一種情況不可能發生。"""
    s = Scene('左圖假設有一條邊連接兩棵互不包含的子樹；右圖說明 DFS 先走到 x 時 y 還沒走過，會從 x 走到 y，所以 y 是 x 的子孫')
    r, k = 19, 66
    # 左：不可能的情況
    pos = {'p': (110, 60), 'x': (110 - k, 150), 'y': (110 + k, 150)}
    s.label(110, 14, '不可能出現', fs=16, fw=700, fill=C.R)
    g = s.graph(pos, [('p', 'x'), ('p', 'y')], r=r, fs=17, names={'p': ''}, edge='ink')
    g.link('x', 'y', 0, 'bad', directed=False)
    s.label(110, 186, 'x 與 y 在兩棵不同的子樹', fs=15, fill=C.INK3)
    # 右：實際的 DFS
    ox = 330
    pos = {'p': (ox, 60), 'x': (ox, 150), 'y': (ox + 96, 150)}
    s.label(ox + 130, 14, 'DFS 實際的走法', fs=16, fw=700, fill=C.G)
    g = s.graph(pos, [('p', 'x')], r=r, fs=17, names={'p': ''}, edge='ink')
    g['x'].style('on')
    g.link('x', 'y', 0, 'ok', dash=None)
    s.label(ox + 132, 58, '先走到 x', fs=15, fill=C.INK3, anchor='start')
    s.label(ox + 132, 82, '檢查 x-y 時 y 還沒走過', fs=15, fill=C.INK3, anchor='start')
    s.label(ox + 132, 150, '所以從 x 走到 y', fs=15, fill=C.G, fw=700, anchor='start')
    s.label(ox + 48, 186, 'y 成為 x 的子孫', fs=15, fill=C.INK3)
    return s


UPOS = {1: (170, 26), 2: (170, 96), 3: (170, 166), 4: (60, 250), 5: (60, 330), 6: (170, 250), 7: (170, 330), 8: (280, 250), 9: (280, 330)}


def blocks():
    """刪掉 c 之後，每棵子樹是否接得回上方。"""
    s = Scene('自訂的 DFS 樹刪掉點 3：上方的 1、2 是一塊；子樹 4、5 有回邊連到 1，與上方同一塊；子樹 6、7 與子樹 8、9 各自成為一塊')
    top = s.zone([UPOS[v] for v in (1, 2)], 31, op=0)
    mine = {v: s.zone([UPOS[v], UPOS[v + 1]], 31, fill=C.TL if v == 4 else C.OL, stroke=C.TM if v == 4 else C.OM, op=0) for v in U.kids[CUT]}
    g = s.graph(UPOS, TREE, r=20, fs=18, edge='ink')
    up = g.link(5, 1, 118, 'on')
    own = g.link(7, 3, 64, 'on')
    x = 372
    s.mono(x, 26, 'tin[3] = 2', fs=17, fw=700, anchor='start', fill=C.INK)
    rows = {v: (s.mono(x, 250 + (k - 1) * 40, f'low[{v}] = {U.low[v]}', fs=17, fw=600, anchor='start', fill=C.INK3),
                s.label(x + 122, 250 + (k - 1) * 40, '', fs=16, fw=700, anchor='start')) for k, v in enumerate(U.kids[CUT])}
    for v in UPOS:
        side = -1 if v in (4, 5) else 1
        s.mono(UPOS[v][0] + side * 40, UPOS[v][1], U.tin[v], fs=15, fill=C.MUTED, anchor='end' if side < 0 else 'start')
    head = s.label(x, 172, '子節點的 low 與 tin[3] 比較', fs=15, fill=C.MUTED, anchor='start')
    for a, b in rows.values():
        a.hide()
    head.hide()
    s.step('自訂的 DFS 樹。深色是樹邊，紫色虛線是回邊，點旁的小字是 `tin`。接著要刪掉點 3。')
    g[3].style('ghost')
    for a, b in TREE:
        if CUT in (a, b):
            g.edge(a, b).style('dim')
    own.style('dim')
    top.show()
    s.step('刪掉 3 與它的邊。不在 3 的子樹內的點仍然由樹邊相連，稱為上方那一塊，標成青色。')
    head.show()
    say = {
        4: '子樹 4、5 由樹邊相連，回邊 5-1 又接到 3 的祖先。`low[4]` = 0 比 `tin[3]` 小，所以與上方同一塊。',
        6: '子樹 6、7 的回邊只到 3，3 已經刪掉，接不回上方。`low[6]` = 2 沒有比 `tin[3]` 小，自成一塊。',
        8: '子樹 8、9 沒有回邊，只能經由 3 連到其他點。`low[8]` = 2 也沒有比 `tin[3]` 小，自成一塊。',
    }
    for v in U.kids[CUT]:
        a, b = rows[v]
        joined = U.low[v] < U.tin[CUT]
        assert joined == (_block(U, v, CUT) == 0)
        a.set(fill=C.V).show()
        mine[v].show()
        if joined:
            up.path.set(sw=4)
        b.set(text='< 2，接回上方' if joined else '不小於 2，自成一塊', fill=C.T if joined else C.O)
        s.step(say[v])
        a.set(fill=C.INK3)
        if joined:
            up.path.set(sw=3.2)
    s.step('刪掉 3 之後共有三塊：青色的 1、2、4、5，以及兩個橙色的子樹。兩個點在同一塊，就能不經過 3 互相抵達。')
    return s


def find():
    """二分搜：x 在 c 的哪一棵子樹。"""
    s = Scene('點 3 的三個子節點 4、6、8 的子樹，拜訪時間分別是 3 到 4、5 到 6、7 到 8；要找的 x 是點 7，tin 是 6，落在子節點 6 的那一段')
    order = U.order
    size, gap, x0 = 54, 8, 92
    cx = lambda t: x0 + t * (size + gap) + size / 2
    target = 7
    v = _kid(U, target)
    assert v == 6
    s.label(x0 - 14, 40 + 20, '點', fs=15, fill=C.MUTED, anchor='end')
    for t, u in enumerate(order):
        inside = U.tin[v] <= t <= U.tout[v]
        s.cell(x0 + t * (size + gap), 40, size, 40, u, 'on' if u == target else 'soft' if inside else 'dim' if t <= U.tin[CUT] else 'plain', 18)
        s.mono(cx(t), 96, t, fs=14, fill=C.MUTED)
    s.mono(x0 - 14, 96, 'tin', fs=15, fill=C.MUTED, anchor='end')
    s.label(cx(target - 1), 22, 'x', fs=16, fw=700, fill=C.V, mono=True)
    for w in U.kids[CUT]:
        a, b = U.tin[w], U.tout[w]
        good = w == v
        s.brace(cx(a) - size / 2 + 2, cx(b) + size / 2 - 2, 112, f'{w} 的子樹', fs=15, color=C.V if good else C.MUTED, fw=700 if good else None, sw=2 if good else 1.4)
    y = 176
    s.label(x0 - 14, y + 17, 'kids[3]', fs=15, fill=C.MUTED, anchor='end', mono=True)
    for w in U.kids[CUT]:
        t = U.tin[w]
        s.cell(x0 + t * (size + gap), y, size, 34, w, 'on' if w == v else 'plain', 17)
        s.mono(cx(t), y + 50, f'{t}', fs=14, fill=C.MUTED)
    s.mono(x0 - 14, y + 50, 'tin', fs=15, fill=C.MUTED, anchor='end')
    a, b = cx(U.tin[8]), cx(U.tin[6])
    s.arrow(a - 30, y + 17, b + 32, y + 17, stroke=C.O, sw=2.2, head=9)
    s.label((a + b) / 2, y + 1, 'prev', fs=14, fill=C.O, fw=700, mono=True)
    s.label(a, y + 76, '第一個 tin > 6', fs=15, fill=C.INK3)
    s.label(b, y + 76, '6 的子樹包含 x', fs=15, fill=C.V, fw=700)
    return s


def _kid(t, x):
    """c = CUT 的子節點中，子樹包含 x 的那一個。"""
    kids = t.kids[CUT]
    return kids[bisect_right([t.tin[w] for w in kids], t.tin[x]) - 1]


POS = {v: (96, 26 + (v - 1) * 70) for v in range(1, N + 1)}
BEND = {(3, 1): 74, (4, 2): -74}


def _tree(s):
    g = s.graph(POS, [(v, u) for v in T.kids for u in T.kids[v]], r=20, fs=18, edge='idle')
    plain = {e: g.link(*e, BEND[e], 'idle', dash=None, directed=False) for e in T.back}
    return g, plain


def dfs():
    """範例：一次 DFS 算出 tin、low、tout。"""
    s = Scene('範例的圖從城市 1 做 DFS，走成 1-2-3-4-5 一條鏈，回邊是 3-1 與 4-2，low 依序是 0、0、0、1、3')
    g, plain = _tree(s)
    back = {e: g.link(*e, BEND[e], 'on') for e in T.back}
    for e in back.values():
        e.hide()
    t = s.table(240, 6, [[''] * 3 for _ in range(N)], w=74, h=44, gap=6, rows=[f'城市 {v}' for v in range(1, N + 1)], cols=['tin', 'low', 'tout'], style='plain', fs=18)
    s.step('範例的圖，城市 1 畫在最上方。從城市 1 開始 DFS，右側記錄每座城市的 `tin`、`low` 與 `tout`。')

    def paint(*hot):
        for v in POS:
            g[v].style('on' if v in hot else 'pale' if (v, 1) in val else 'plain')
        for v in range(1, N + 1):
            for j in (1, 2, 3):
                t[v, j].style('plain')

    val = {}

    def put(v, j, x):
        val[v, j] = x
        t[v, j].text(x).style('warm')

    paint(1)
    put(1, 1, 0)
    put(1, 2, 0)
    s.step('走到城市 1，`tin` 是 0。`low` 先等於自己的 `tin`，之後看到更早的城市再變小。')
    for v, cap in ((2, '從 1 走到 2，`tin` 是 1。它的鄰居 1 已經走過，`tin` 是 0，所以 `low[2]` 變成 0。'),
                   (3, '從 2 走到 3，`tin` 是 2。鄰居 1 已經走過，3-1 是回邊，`low[3]` 變成 0。'),
                   (4, '從 3 走到 4，`tin` 是 3。鄰居 2 已經走過，4-2 是回邊，`low[4]` 變成 1。'),
                   (5, '從 4 走到 5，`tin` 是 4。它的鄰居只有 4，`low[5]` 是 4 的 `tin`，也就是 3。5 沒有子節點，`tout` 是 4。')):
        paint(v)
        g.edge(v - 1, v).style('ink')
        for e in T.back:
            if e[0] == v:
                plain[e].hide()
                back[e].show()
        put(v, 1, T.tin[v])
        low = min([T.tin[v], T.tin[v - 1]] + [T.tin[b] for a, b in T.back if a == v])
        put(v, 2, low)
        if v == N:
            put(v, 3, T.tout[v])
            assert low == T.low[v]
        s.step(cap)
    paint(*range(1, N))
    for v in range(N - 1, 0, -1):
        put(v, 3, T.tout[v])
        assert val[v, 2] == T.low[v] <= T.low[v + 1]
    s.step('依序退回 4、3、2、1。退回時用子節點的 `low` 更新父節點，這裡都沒有變小；子樹最後走到的都是 5，`tout` 都是 4。')
    return s


def query():
    """範例的三筆詢問。"""
    s = Scene('範例的三筆詢問：刪掉 2 時其餘城市在同一塊，刪掉 4 時 5 自成一塊，答案依序是 YES、NO、YES')
    zones = {}
    for c, parts in ((2, [(1,), (3, 4, 5)]), (4, [(1, 2, 3), (5,)])):
        for p in parts:
            own = _block(T, p[0], c)
            zones[c, p] = s.zone([POS[v] for v in p], 31, fill=C.OL if own else C.TL, stroke=C.OM if own else C.TM, op=0)
    g, plain = _tree(s)
    back = {e: g.link(*e, BEND[e], 'on') for e in T.back}
    for e in plain.values():
        e.hide()
    for v in range(1, N):
        g.edge(v, v + 1).style('ink')
    side = {v: s.mono(POS[v][0] + 118, POS[v][1], f'tin {T.tin[v]}  low {T.low[v]}', fs=15, fill=C.MUTED, anchor='start') for v in POS}
    ops = s.ops(430, 40, [f'{a} {b} {c}' for a, b, c in ASK], w=96, h=36, gap=12, fs=17, heads=('a b c', '答案'))
    l1 = s.label(430, 208, '', fs=16, fill=C.INK3, anchor='start')
    l2 = s.label(430, 236, '', fs=16, fill=C.INK3, anchor='start')
    l3 = s.label(430, 268, '', fs=17, fw=700, anchor='start')
    s.step('DFS 的結果寫在點旁。右側是三筆詢問，每一筆都先刪掉 c，再看 a 與 b 各在哪一塊。')
    say = [
        ('詢問 1 4 2：刪掉 2。子節點 3 的 `low` 是 0，比 `tin[2]` = 1 小，3、4、5 與上方的 1 是同一塊。',
         '1 不在 2 的子樹內，在上方那一塊。4 在子節點 3 的子樹內，也在上方那一塊，所以輸出 `YES`。'),
        ('詢問 3 5 4：刪掉 4。子節點 5 的 `low` 是 3，沒有比 `tin[4]` = 3 小，5 自成一塊，標成橙色。',
         '3 不在 4 的子樹內，在上方那一塊；5 在自己那一塊。兩點在不同塊，輸出 `NO`。'),
        ('詢問 3 5 2：再次刪掉 2，分塊與第一筆詢問相同。',
         '3 與 5 都在子節點 3 的子樹內，這棵子樹與上方是同一塊，兩點在同一塊，輸出 `YES`。'),
    ]
    prev = None
    for k, (a, b, c) in enumerate(ASK):
        for z in zones.values():
            z.hide()
        for v in POS:
            g[v].style('ghost' if v == c else 'plain')
            side[v].set(fill=C.MUTED)
        for v in range(1, N):
            g.edge(v, v + 1).style('dim' if c in (v, v + 1) else 'ink')
        for e, x in back.items():
            x.style('dim' if c in e else 'on')
        for (cc, p), z in zones.items():
            if cc == c:
                z.show()
        ops.now(k)
        kid = T.kids[c][0]
        side[c].set(fill=C.V)
        side[kid].set(fill=C.V)
        for l in (l1, l2, l3):
            l.set(text='')
        s.step(say[k][0])
        x, y = _block(T, a, c), _block(T, b, c)
        name = lambda q: '上方那一塊' if q == 0 else f'子樹 {q}'
        g[a].style('on')
        g[b].style('on')
        l1.set(text=f'{a} 在{name(x)}')
        l2.set(text=f'{b} 在{name(y)}')
        ok = x == y
        l3.set(text='同一塊' if ok else '不同塊', fill=C.G if ok else C.R)
        ops.out(k, OUT[k], C.G if ok else C.R)
        assert ('YES' if ok else 'NO') == OUT[k]
        s.step(say[k][1])
    return s
