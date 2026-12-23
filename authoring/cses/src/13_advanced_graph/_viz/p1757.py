"""1757 Course Schedule II：由最後一位往前填，每次放後續課程都已排入、編號最大的課程。"""
import heapq
from itertools import combinations, permutations

from viz import C, Scene

N, REQ = 4, [(2, 1), (2, 3)]
SMALL_N, SMALL = 3, [(3, 1)]
SWAP_N, SWAP, OLD = 6, [(6, 1), (6, 5), (4, 3)], (6, 1, 5, 4, 2, 3)


def _back(n, req):
    """與 AC 程式相同。回傳 (每一步的 (大根堆由大到小, 取出的 x, [(先修課程, 新的 outdeg)]), 由前往後的順序)。"""
    radj, outdeg = {v: [] for v in range(1, n + 1)}, dict.fromkeys(range(1, n + 1), 0)
    for a, b in req:
        radj[b].append(a)
        outdeg[a] += 1
    pq = [-v for v in outdeg if outdeg[v] == 0]
    heapq.heapify(pq)
    log, order = [], []
    while pq:
        heap = sorted(-v for v in pq)[::-1]
        x = -heapq.heappop(pq)
        order.append(x)
        less = []
        for p in radj[x]:
            outdeg[p] -= 1
            less.append((p, outdeg[p]))
            if outdeg[p] == 0:
                heapq.heappush(pq, -p)
        log.append((heap, x, less))
    return log, order[::-1]


def _front(n, req):
    """由前往後，每次取編號最小的可修課程。回傳 (每一步的 (可選的課程, 取出的課程), 順序)。"""
    log, order = [], []
    while len(order) < n:
        can = [v for v in range(1, n + 1) if v not in order and all(a in order for a, b in req if b == v)]
        log.append((can, can[0]))
        order.append(can[0])
    return log, order


def _legal(n, req):
    """所有合法的順序，由字典序小到大。"""
    return [q for q in permutations(range(1, n + 1)) if all(q.index(a) < q.index(b) for a, b in req)]


def _place(q):
    """課程 1 到 n 各在第幾位，也就是題目比較的對象。"""
    return tuple(q.index(v) + 1 for v in range(1, len(q) + 1))


def _best(n, req):
    return min(_legal(n, req), key=_place)


# 對 4 門課程以內的所有要求暴力核對：由後往前的結果是最佳順序，由前往後的結果是字典序最小的順序
for _n in range(1, 5):
    _all = [(a, b) for a in range(1, _n + 1) for b in range(1, _n + 1) if a != b]
    for _k in range(len(_all) + 1):
        for _r in combinations(_all, _k):
            _ok = _legal(_n, _r)
            if _ok:
                assert tuple(_back(_n, _r)[1]) == _best(_n, _r) and tuple(_front(_n, _r)[1]) == _ok[0]
assert _back(N, REQ)[1] == [2, 1, 3, 4] == list(_best(N, REQ))
assert tuple(_back(SWAP_N, SWAP)[1]) == _best(SWAP_N, SWAP) and _best(SWAP_N, SWAP)[-1] == 5


def counter():
    """n = 3、只有要求 3 → 1：字典序與題目比較的對象不同。"""
    rows = _legal(SMALL_N, SMALL)
    place = [_place(q) for q in rows]
    small, best = 0, place.index(min(place))
    assert rows == [(2, 3, 1), (3, 1, 2), (3, 2, 1)] and place == [(3, 1, 2), (2, 3, 1), (3, 2, 1)] and best == 1
    s = Scene('要求只有 3 在 1 之前時，三種合法的順序是 2 3 1、3 1 2、3 2 1。字典序最小的 2 3 1 把課程 1 放在第 3 位，3 1 2 把課程 1 放在第 2 位，才是題目要的順序')
    w, h = 64, 44
    s.label(108, 8, '順序：每一位放哪門課程', fs=16, fw=700)
    s.label(488, 8, '位置：每門課程在第幾位', fs=16, fw=700)
    a = s.table(0, 28, rows, w=w, h=h, gap=12, gapy=6, cols=[f'第 {i} 位' for i in (1, 2, 3)], fs=20, headfs=15, style='plain')
    b = s.table(380, 28, place, w=w, h=h, gap=12, gapy=6, cols=[f'課程 {i}' for i in (1, 2, 3)], fs=20, headfs=15, style='plain')
    for c in a.cols + b.cols:
        c.set(y=a.y - 20)  # 標題往上移，與外框留出空隙
    for i in range(3):
        s.arrow(a.right + 40, a[i + 1, 1].cy, b.x - 40, a[i + 1, 1].cy, stroke=C.LINE2, sw=1.8, head=8)
        for j in range(1, 4):
            if i == small:
                a[i + 1, j].style('warm')
            if i == best:
                a[i + 1, j].style('ok')
                b[i + 1, j].style('ok')
    a[small + 1, 1].style('warmfill')
    b[best + 1, 1].style('okfill')
    a.frame(1, 1, 3, 1, color=C.O, pad=5)
    b.frame(1, 1, 3, 1, color=C.G, pad=5)
    y = a.bottom + 28
    s.label(a.x - 5, y, '字典序先比這一行', fs=16, fw=600, fill=C.O, anchor='start')
    s.label(a.x - 5, y + 25, f'第 1 位放 {rows[small][0]} 最小：{" ".join(map(str, rows[small]))}', fs=16, fw=600, fill=C.O, anchor='start')
    s.label(b.x - 5, y, '題目先比這一行', fs=16, fw=600, fill=C.G, anchor='start')
    s.label(b.x - 5, y + 25, f'課程 1 在第 {place[best][0]} 位最前面：{" ".join(map(str, rows[best]))}', fs=16, fw=600, fill=C.G, anchor='start')
    return s


def greedy():
    """同一個例子，由前往後取最小與由後往前取最大。"""
    fr, one = _front(SMALL_N, SMALL)
    bk, two = _back(SMALL_N, SMALL)
    assert [c for c, _ in fr] == [[2, 3], [3], [1]] and one == [2, 3, 1]
    assert [sorted(h) for h, *_ in bk] == [[1, 2], [1], [3]] and [x for _, x, _ in bk] == [2, 1, 3] and two == [3, 1, 2]
    s = Scene('只有要求 3 在 1 之前。由前往後取最小得到 2 3 1，課程 1 在第 3 位；由後往前取最大得到 3 1 2，課程 1 在第 2 位')
    pos = {3: (44, 44), 1: (164, 44), 2: (104, 122)}
    g = s.graph(pos, SMALL, directed=True, r=22, fs=19, edge='ink')
    s.label(20, 186, '可選的課程', fs=15, fill=C.MUTED, anchor='start')
    tray = s.tray(20, 202, 2, w=46, h=40)
    rows = []
    for y, title in ((44, '第一種：由前往後，每次取最小'), (174, '第二種：由後往前，每次取最大')):
        t = s.label(276, y - 22, title, fs=16, fw=700, anchor='start', fill=C.FAINT)
        a = s.arr(276, y, [''] * 3, size=56, h=44, gap=8, style='ghost', fs=20)
        s.mono(264, y + 56, '第幾位', fs=13, fill=C.MUTED, anchor='end')
        r = s.label(480, y + 22, '', fs=16, fw=700, anchor='start', fill=C.G if rows else C.O)
        rows.append((t, a, r))
    now = []

    def pick(k, can, x, i, cap):
        """第 k 種做法從 can 中取出 x，放進第 i 位。放入課程 1 時寫出它的位置。"""
        _, a, res = rows[k]
        for c in now:
            c.hide()
        now.clear()
        for j, v in enumerate(sorted(can)):
            now.append(s.cell(*tray.slot(j), 46, 40, v, 'soft', 18))
            g[v].style('soft')
        s.phase(700)
        c = now[sorted(can).index(x)]
        c.style('on')
        g[x].style('on')
        fly = s.cell(c.x, c.y, 56, 44, x, 'on', 20).hide()
        s.phase(600)
        fly.show().move(a[i].x, a[i].y)
        s.phase(600)
        g[x].style('dim')
        if x == 1:
            res.set(text=f'課程 1 在第 {i} 位')
        for (p, q), e in g.edges.items():
            if x in (p, q):
                e.style('dim')
        s.step(cap)
        fly.style('pale')
        return fly

    rows[0][0].set(fill=C.INK)
    s.step('自訂的 3 門課程，唯一的要求是 3 → 1，箭頭由先修課程指向後續課程。右邊用兩種方法各排一次，先看第一種。')
    got = []
    say = ['由第 1 位開始。2 與 3 都沒有先修課程，現在就可以修，取編號最小的 2，放進第 1 位。',
           '課程 1 要等 3，只有 3 可以選，放進第 2 位。',
           '3 已經排入，輪到 1，放進第 3 位。得到 2 3 1，課程 1 排在第 3 位。']
    for i, (can, x) in enumerate(fr):
        got.append(pick(0, can, x, i + 1, say[i]))
    got[-1].style('warmfill')
    rows[0][0].set(fill=C.MUTED)
    rows[1][0].set(fill=C.INK)
    for v in pos:
        g[v].style('plain')
    g.edge(3, 1).style('ink')
    say = ['改用第二種，由第 3 位往前填。1 與 2 都沒有後續課程，可以放在最後，取編號最大的 2，放進第 3 位。',
           '3 的後續課程 1 還沒排入，不能放在 1 後面，所以只有 1 可以選，放進第 2 位。',
           '1 已經排入，輪到 3，放進第 1 位。得到 3 1 2，課程 1 排在第 2 位，比第一種早一位。']
    got = []
    for k, (heap, x, _) in enumerate(bk):
        if k == 2:
            got[1].style('okfill')
        got.append(pick(1, heap, x, SMALL_N - k, say[k]))
    return s


def swap():
    """交換論證：最後一門不是 x 時，把 x 移到最後會得到更好的順序。"""
    free = [v for v in range(1, SWAP_N + 1) if all(a != v for a, _ in SWAP)]
    x, y = max(free), OLD[-1]
    k = OLD.index(x)
    new = OLD[:k] + OLD[k + 1:] + (x,)
    legal = _legal(SWAP_N, SWAP)
    assert OLD in legal and new in legal and free == [1, 2, 3, 5] and (x, y) == (5, 3) and new == (6, 1, 4, 2, 3, 5)
    p0, p1 = _place(OLD), _place(new)
    ahead = [v for v in range(1, SWAP_N + 1) if p1[v - 1] < p0[v - 1]]
    z = min(ahead)
    assert sorted(OLD[k + 1:]) == ahead == [2, 3, 4] and z == 2 and all(p1[v - 1] == p0[v - 1] - 1 for v in ahead)
    assert p1[:z - 1] == p0[:z - 1] and p1 < p0
    s = Scene('原本的順序是 6 1 5 4 2 3，把沒有後續課程而且編號最大的 5 移到最後，得到 6 1 4 2 3 5。課程 1 的位置不變，課程 2 由第 5 位提前到第 4 位，所以新的順序更好')
    a = s.arr(118, 84, [''] * SWAP_N, size=56, h=46, gap=14, style='ghost')
    s.label(104, 143, '第幾位', fs=14, fill=C.MUTED, anchor='end')
    cell = {v: s.cell(a[i + 1].x, a[i + 1].y, 56, 46, v, 'plain', 21) for i, v in enumerate(OLD)}
    at = lambda v, q: q.index(v) + 1
    arcs = {(u, v): a.arc(at(u, OLD), at(v, OLD), 'ink', head=8, h=22 + 9 * (at(v, OLD) - at(u, OLD))) for u, v in SWAP}
    t = s.table(6, 224, [list(p0), [''] * SWAP_N], w=56, h=38, gap=14, gapy=8, rows=['原本在第幾位', '移動後在第幾位'],
                cols=range(1, SWAP_N + 1), corner='課程', headfs=15, style='plain', fs=19)
    for c in t.row(2):
        c.style('ghost')
    for v in free:
        cell[v].style('soft')
    cell[x].style('on')
    s.step('自訂的 6 門課程，弧線是要求。沒有後續課程的是 1、2、3、5，編號最大的 5 標成紫色。假設最佳順序是圖中這一種，最後一門不是 5。')
    for v in free:
        cell[v].style('plain')
    cell[x].style('on')
    cell[y].style('warm')
    s.step('最後一門是 3。後面沒有任何課程，所以 3 也沒有後續課程。5 是這類課程中編號最大的，因此 3 比 5 小。')
    cell[y].style('plain')
    s.phase(300)
    cell[x].move(y=166)
    arcs[6, 5].hide()
    s.phase(700)
    for v in ahead:
        cell[v].style('teal').move(a[at(v, new)].x)
    for (u, v), e in arcs.items():
        if x not in (u, v):
            e.at(at(u, new), at(v, new))
    s.phase(800)
    cell[x].move(a[SWAP_N].x)
    s.phase(500)
    cell[x].move(y=a[SWAP_N].y)
    arcs[6, 5].at(at(6, new), at(5, new)).show()
    s.phase(500)
    for v in range(1, SWAP_N + 1):
        t[2, v].text(p1[v - 1]).style('teal' if v in ahead else 'soft' if v == x else 'plain')
    s.step('把 5 移到最後。原本在 5 後面的 4、2、3 各往前一格，標成青色；在 5 前面的 6 與 1 不動。下表列出每門課程移動前後的位置。')
    for e in arcs.values():
        e.style('ok')
    s.step('三條弧線仍然都由左指向右。5 沒有後續課程，移到最後不會違反任何要求，其他課程的前後關係也沒有改變，所以新的順序合法。')
    for e in arcs.values():
        e.style('idle')
    f = t.frame(1, 1, 2, 1)
    s.step('依照題目的規則，由課程 1 開始比較兩個順序。課程 1 前後都在第 2 位，分不出好壞，接著比課程 2。')
    t.fit(f, 1, z, 2, z)
    t[1, z].style('warm')
    t[2, z].style('okfill')
    s.step('課程 2 由第 5 位提前到第 4 位，新的順序更好。原本的順序就不是最佳，與假設矛盾，所以最佳順序的最後一門一定是 5。')
    return s


def run():
    """範例：由第 4 位往前填。"""
    log, ans = _back(N, REQ)
    outdeg = {v: sum(a == v for a, _ in REQ) for v in range(1, N + 1)}
    s = Scene('範例的兩項要求是 2 在 1 之前、2 在 3 之前。由第 4 位往前依序放入 4、3、1、2，得到順序 2 1 3 4')
    pos = {2: (52, 100), 1: (182, 44), 3: (182, 156), 4: (292, 100)}
    g = s.graph(pos, REQ, directed=True, r=22, fs=19, edge='ink')
    side = {1: 'up', 2: 'up', 3: 'down', 4: 'up'}
    tag = {v: g.tag(v, f'outdeg {outdeg[v]}', side[v], fs=15, color=C.INK3, d=15) for v in pos}
    q = s.queue(424, 14, N, w=44, h=38, key=lambda v: -v, fs=18)
    s.mono(412, 41, 'pq', fs=16, fill=C.MUTED, anchor='end')
    s.label(q.tray.x + q.tray.width / 2, 82, '最左邊的編號最大', fs=14, fill=C.MUTED)
    a = s.arr(431, 152, [''] * N, size=44, h=42, gap=6, style='ghost', fs=18)
    s.label(412, 173, '順序', fs=15, fill=C.MUTED, anchor='end')
    s.label(412, 206, '第幾位', fs=13, fill=C.MUTED, anchor='end')
    arcs = [a.arc(ans.index(u) + 1, ans.index(v) + 1, 'ok', head=8).hide() for u, v in REQ]
    s.step('箭頭由先修課程指向後續課程，`outdeg` 是還沒排入的後續課程數。右下的四格是第 1 到第 4 位，由最後一格往前填。')
    for v in log[0][0][::-1]:
        q.push(v)
        g[v].style('soft')
    s.step('1、3、4 的 `outdeg` 是 0，沒有後續課程，可以放在最後。三門都放進 `pq`，`pq` 會先取出編號最大的課程。')
    say = ['取出最大的 4，放進第 4 位。4 沒有先修課程，其他課程的 `outdeg` 都不變。',
           '取出 3，放進第 3 位。3 的先修課程是 2，`outdeg[2]` 由 2 減為 1，2 還有後續課程 1 沒排入。',
           '取出 1，放進第 2 位。1 的先修課程也是 2，`outdeg[2]` 由 1 減為 0，2 的後續課程都已經排入，放進 `pq`。',
           '取出 2，放進第 1 位。`pq` 空了，四門課程都已經排入。']
    placed = []
    for k, (heap, x, less) in enumerate(log):
        assert q.values() == heap
        for v in pos:
            tag[v].set(fill=C.FAINT if g[v].st == 'dim' else C.INK3)
        if placed:
            placed[-1].style('pale')
        q[0].style('on')
        g[x].style('on')
        fly = s.cell(q[0].x, q[0].y, 44, 42, x, 'on', 18).hide()
        s.phase(650)
        q.pop()
        fly.show().move(a[N - k].x, a[N - k].y)
        placed.append(fly)
        s.phase(650)
        g[x].style('dim')
        tag[x].set(fill=C.FAINT)
        for p, d in less:
            g.edge(p, x).style('dim')
            tag[p].set(text=f'outdeg {d}', fill=C.O)
            assert d == sum(1 for u, v in REQ if u == p and v not in ans[N - k - 1:])
            if d == 0:
                s.phase(500)
                q.push(p)
                g[p].style('soft')
        s.step(say[k])
    for c in placed:
        c.style('okfill')
    for v in pos:
        g[v].style('ok')
        tag[v].set(text='')
    for (u, v), e in g.edges.items():
        e.style('ok')
    for e in arcs:
        e.show()
    s.step('由左到右讀出 2 1 3 4，與範例相同。兩項要求的箭頭都由左指向右，順序合法；課程 1 必須排在 2 之後，第 2 位已經是最前面。')
    return s
