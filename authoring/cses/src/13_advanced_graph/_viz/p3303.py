"""3303 Nearest Shops：所有商店同時出發的 BFS，每座城市最多記錄兩間不同的商店。"""
from collections import deque

from viz import C, Scene, sub

N = 9
SHOPS = [2, 4, 5, 7]
ROADS = [(1, 2), (1, 3), (1, 8), (2, 4), (3, 4), (5, 6)]
OUT = [1, 1, 1, 1, -1, 1, -1, 2, -1]


def _adj(n, roads):
    adj = {v: [] for v in range(1, n + 1)}
    for a, b in roads:
        adj[a].append(b)
        adj[b].append(a)
    return adj


def _solve(n, shops, roads):
    """與 AC 程式相同。回傳 rec、答案，以及每次取出的 (城市, 商店, 距離, [(鄰居, 結果), …])。"""
    adj, rec, q, log = _adj(n, roads), {v: [] for v in range(1, n + 1)}, deque(), []
    for v in range(1, n + 1):
        if v in shops:
            rec[v].append((v, 0))
            q.append((v, 0))
    while q:
        u, j = q.popleft()
        s, d = rec[u][j]
        acts = []
        for v in adj[u]:
            if len(rec[v]) == 2:
                acts.append((v, 'full'))
            elif rec[v] and rec[v][0][0] == s:
                acts.append((v, 'same'))
            else:
                rec[v].append((s, d + 1))
                q.append((v, len(rec[v]) - 1))
                acts.append((v, 'new'))
        log.append((u, s, d, acts))
    ans = [rec[v][v in shops][1] if len(rec[v]) > (v in shops) else -1 for v in range(1, n + 1)]
    return rec, ans, log


def _dist(n, shops, roads):
    """從每間商店各做一次 BFS：dist[商店][城市]，走不到的不列。"""
    adj, out = _adj(n, roads), {}
    for s in shops:
        d, q = {s: 0}, deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in d:
                    d[v] = d[u] + 1
                    q.append(v)
        out[s] = d
    return out


def _check(n, shops, roads):
    """逐一核對：兩筆紀錄的距離就是最近兩間不同商店的距離，答案與暴力相同，取出的距離由小到大。"""
    rec, ans, log = _solve(n, shops, roads)
    dist = _dist(n, shops, roads)
    for v in rec:
        near = sorted(d[v] for d in dist.values() if v in d)[:2]
        assert [d for _, d in rec[v]] == near and all(dist[s][v] == d for s, d in rec[v])
        assert ans[v - 1] == min((d[v] for s, d in dist.items() if v in d and s != v), default=-1)
    assert [d for _, _, d, _ in log] == sorted(d for _, _, d, _ in log)
    return rec, ans, log


REC, ANS, LOG = _check(N, SHOPS, ROADS)
assert ANS == OUT and len(LOG) == 13
BW, BH = 52, 32


class _Box:
    """一筆紀錄：左邊的青色方塊是商店編號，右邊是距離。還沒有紀錄時只有外框。"""

    def __init__(self, s, x, y):
        self.c = s.cell(x, y, BW, BH, '', 'plain')
        self.g = s.g(x, y)
        self.chip = self.g.rect(5, 6, 21, 20, fill=C.T, stroke='none', sw=0, rx=4)
        self.shop = self.g.mono(15.5, 16, '', fs=14, fill=C.WHITE, fw=600)
        self.dist = self.g.mono(39, 16, '', fs=17, fill=C.INK, fw=600)
        self.g.hide()
        self.cx, self.cy = x + BW / 2, y + BH / 2

    def put(self, shop, d, style='plain'):
        self.shop.set(text=shop)
        self.dist.set(text=d)
        self.g.show()
        return self.style(style)

    def style(self, name):
        self.c.style(name)
        return self


class _Item:
    """queue 的一筆：哪一間商店走到哪一座城市，下面是距離。"""

    def __init__(self, s, x, y, shop, city, d, style='soft'):
        self.g = s.g(x, y)
        self.c = self.g.cell(0, 0, IW, IH, '', style)
        self.g.rect(7, 7, 21, 20, fill=C.T, stroke='none', sw=0, rx=4)
        self.g.mono(17.5, 17, shop, fs=14, fill=C.WHITE, fw=600)
        self.g.arrow(32, 17, 44, 17, stroke=C.INK3, sw=1.6, head=5)
        self.g.circle(58, 17, 10.5, fill=C.WHITE, stroke=C.LINE2, sw=1.4)
        self.g.mono(58, 17, city, fs=14, fw=600)
        self.g.label(IW / 2, 39, f'距離 {d}', fs=13, fill=C.INK3)
        self.key = (city, shop, d)


IW, IH = 76, 50


def two():
    """為什麼每座城市要記兩筆：答案在第一筆或第二筆，而且商店要靠第二筆才傳得過去。"""
    n, shops, roads = 6, [1, 4], [(v, v + 1) for v in range(1, 6)]
    rec, ans, _ = _check(n, shops, roads)
    assert rec == {1: [(1, 0), (4, 3)], 2: [(1, 1), (4, 2)], 3: [(4, 1), (1, 2)], 4: [(4, 0), (1, 3)], 5: [(4, 1), (1, 4)], 6: [(4, 2), (1, 5)]}
    assert ans == [3, 1, 1, 3, 1, 2]
    s = Scene('六座城市連成一條路，城市 1 與 4 有商店。城市 1、4 的第一筆是自己，答案取第二筆的 3；城市 2、3、5、6 取第一筆，答案依序是 1、1、1、2。商店 1 經過城市 2 的第一筆與城市 3 的第二筆傳到城市 4')
    dx, x0, y1, y2, y3 = 98, 110, 84, 142, 206
    cx = lambda v: x0 + (v - 1) * dx
    for y, t in ((36, '城市'), (y1 + BH / 2, '第一筆'), (y2 + BH / 2, '第二筆'), (y3, '答案')):
        s.label(x0 - 52, y, t, fs=15, fill=C.MUTED, anchor='end')
    g = s.graph({v: (cx(v), 36) for v in rec}, roads, r=20, fs=18, edge='ink')
    box = {}
    for v in rec:
        own = v in shops
        if own:
            g[v].style('teal')
        for j, (shop, d) in enumerate(rec[v]):
            use = j == own
            box[v, j] = _Box(s, cx(v) - BW / 2, (y1, y2)[j]).put(shop, d, 'ok' if use else 'dim' if own else 'plain')
        s.mono(cx(v), y3, ans[v - 1], fs=20, fw=700, fill=C.G)
    way = [(1, 0), (2, 0), (3, 1), (4, 1)]
    assert all(rec[v][j] == (1, v - 1) for v, j in way)
    for a, b in zip(way, way[1:]):
        p, q = box[a], box[b]
        k = 0.62 if p.cy != q.cy else 1
        x1, x2 = p.cx + BW / 2 + 5, q.cx - BW / 2 - 5
        s.arrow(x1, p.cy + (8 if k < 1 else 0), x2, q.cy - (8 if k < 1 else 0), stroke=C.O, sw=2.4, head=8)
    return s


POS = {8: (62, 104), 1: (202, 104), 2: (342, 104), 5: (500, 104), 6: (640, 104), 3: (202, 210), 4: (342, 210), 7: (500, 210), 9: (640, 210)}
TOP = (8, 1, 2, 5, 6)


def run():
    """範例推演：依序取出 13 筆，最後讀出答案。"""
    s = Scene('範例的九座城市，商店在 2、4、5、7。四間商店同時出發，每座城市最多記下兩筆商店與距離，最後得到答案 1 1 1 1 -1 1 -1 2 -1')
    g = s.graph(POS, ROADS, r=21, fs=18, edge='ink')
    box, why = {}, {}
    for v in SHOPS:
        g[v].style('teal')
    for v, (x, y) in POS.items():
        by = y - 33 - BH if v in TOP else y + 33
        for j in (0, 1):
            box[v, j] = _Box(s, x - BW - 2 + j * (BW + 4), by)
        why[v] = s.label(x, by - 13 if v in TOP else by + BH + 13, '', fs=14, fill=C.R, fw=600)
    for j, t in enumerate(('第一筆', '第二筆')):
        s.label(box[8, j].cx, box[8, j].cy - BH / 2 - 12, t, fs=13, fill=C.MUTED)
    arrow = {}
    for a, b in ROADS:
        for e in ((a, b), (b, a)):
            arrow[e] = g.link(*e, 0, 'warm', dash=None).hide()

    y = 334
    hand = s.g(0, 0)
    hand.rect(16, y - 7, IW + 14, IH + 14, fill='none', stroke=C.LINE2, sw=1.4, rx=10, dash='5 4')
    hand.label(23, y - 20, '取出', fs=14, fill=C.MUTED, anchor='start')
    tray = s.g(0, 0)
    slot = lambda k: 139 + k * (IW + 6)
    tray.rect(132, y - 7, 6 * (IW + 6) + 8, IH + 14, fill=C.PAPER2, stroke=C.LINE2, sw=1.4, rx=10)
    tray.mono(132, y - 20, 'queue', fs=14, fill=C.MUTED, anchor='start')
    items, held = [], [None]

    out = s.g(0, 0)
    out.hide()
    out.label(70, y + 20, '輸出', fs=16, fill=C.MUTED, anchor='end')
    cell = {}
    for v in range(1, N + 1):
        cell[v] = out.cell(84 + (v - 1) * 64, y, 56, 40, '', 'plain', 19)
        out.mono(cell[v].cx, y + 54, v, fs=14, fill=C.MUTED)
    out.label(84 + 9 * 64 + 4, y + 54, '城市', fs=13, fill=C.MUTED, anchor='start')

    have = {v: [] for v in POS}

    def rest():
        """上一步的顏色全部還原。"""
        for v in POS:
            g[v].style('teal' if v in SHOPS else 'plain')
            why[v].set(text='')
            for j in (0, 1):
                box[v, j].style('plain')
        for e in arrow.values():
            e.hide()
        for it in items:
            it.c.style('pale')
        if held[0]:
            held[0].g.hide()
            held[0] = None

    def push(shop, v, d):
        have[v].append((shop, d))
        box[v, len(have[v]) - 1].put(shop, d, 'warm')
        items.append(_Item(s, slot(len(items)), y, shop, v, d, 'warm'))

    def take(k):
        """處理 LOG 的第 k 筆：先取出，再檢查每個鄰居。"""
        u, shop, d, acts = LOG[k]
        if held[0]:
            held[0].g.hide()
        it = items.pop(0)
        assert it.key == (u, shop, d)
        it.c.style('soft')
        it.g.move(23, y)
        for i, x in enumerate(items):
            x.g.move(slot(i), y)
        held[0] = it
        g[u].style('on')
        box[u, have[u].index((shop, d))].style('soft')
        s.phase(560)
        for v, res in acts:
            e = arrow[u, v]
            if res == 'new':
                e.style('warm').show()
                push(shop, v, d + 1)
            else:
                e.style('bad').show()
                bad = [i for i in range(len(have[v])) if res == 'full' or have[v][i][0] == shop]
                for i in bad:
                    box[v, i].style('bad')
                why[v].set(text='已有兩筆' if res == 'full' else f'已記過商店 {shop}')
                assert len(bad) == (2 if res == 'full' else 1)

    s.step('青色的城市有商店。每座城市旁有兩格，存放離它最近的兩間商店。目標是填好這些格子，目前全部是空的。')
    for v in range(1, N + 1):
        if v in SHOPS:
            push(v, v, 0)
    s.step('格子裡依序是商店編號與距離。每間商店先記在自己的城市，距離是 0，再依序放入 `queue`，一筆代表哪一間商店走到哪一座城市。')
    say = [
        ((0,), '取出商店 2 走到城市 2 的這一筆，把商店 2 傳給鄰居。城市 1 與 4 都有空格，記下商店 2，距離 0 + 1 = 1，並放入 `queue`。'),
        ((1,), '取出商店 4 走到城市 4 的這一筆。城市 2 的第二格與城市 3 的第一格記下商店 4，距離都是 0 + 1 = 1。'),
        ((2, 3), '依序取出商店 5 與商店 7 的第一筆。城市 6 記下商店 5，距離 1；城市 7 沒有鄰居，無法傳給任何城市。'),
        ((4,), '取出商店 2 走到城市 1 的這一筆，距離是 1。城市 2 已有兩筆，跳過；城市 3 與 8 記下商店 2，距離 1 + 1 = 2。'),
        ((5,), '取出商店 2 走到城市 4 的這一筆。鄰居 2 與 3 都已有兩筆，全部跳過，沒有新的一筆。'),
        ((6,), '取出商店 4 走到城市 2 的這一筆。城市 1 的第二格記下商店 4，距離 1 + 1 = 2；城市 4 已有兩筆，跳過。'),
        ((7,), '取出商店 4 走到城市 3 的這一筆。鄰居 1 與 4 都已有兩筆，全部跳過。'),
        ((8,), '取出商店 5 走到城市 6 的這一筆。城市 5 還有空格，但是它記過的就是商店 5，同一間商店不重複記，所以跳過。'),
        ((9, 10), '依序取出商店 2 走到城市 3 與城市 8 的兩筆。它們的鄰居 1 與 4 都已有兩筆，全部跳過。'),
        ((11,), '取出商店 4 走到城市 1 的這一筆，距離是 2。只有城市 8 還有空格，記下商店 4，距離 2 + 1 = 3。'),
        ((12,), '取出最後一筆，商店 4 走到城市 8。鄰居 1 已有兩筆，跳過。`queue` 空了，BFS 結束。'),
    ]
    assert [k for ks, _ in say for k in ks] == list(range(len(LOG)))
    for ks, cap in say:
        rest()
        for k in ks:
            take(k)
            if k != ks[-1]:
                s.phase(900)
        s.step(cap)
    assert not items and have == {v: REC[v] for v in POS}

    rest()
    hand.hide()
    tray.hide()
    out.show()
    for v in (1, 3, 6, 8, 9):
        assert v not in SHOPS
        if have[v]:
            box[v, 0].style('ok')
        else:
            box[v, 0].style('bad')
        cell[v].text(OUT[v - 1]).style('okfill')
    s.step('沒有商店的城市 1、3、6、8 讀第一格，依序是 1、1、1、2。城市 9 的第一格是空的，走不到任何商店，輸出 `-1`。')
    for v in (1, 3, 6, 8, 9):
        box[v, 0].style('plain')
        cell[v].style('ok')
    for v in SHOPS:
        box[v, 0].style('dim')
        box[v, 1].style('ok' if len(have[v]) > 1 else 'bad')
        cell[v].text(OUT[v - 1]).style('okfill')
    s.step('有商店的城市，第一格是自己，不能算，改讀第二格：城市 2 與 4 都是 1。城市 5 與 7 的第二格是空的，走不到另一間商店，輸出 `-1`。')
    return s


def skip():
    """跳過第三間商店不會影響後面的城市。"""
    # 點 1、2、3 是商店 s1、s2、s，點 7 是 w，點 9 是 v，其餘是途中的城市
    n, shops = 9, [1, 2, 3]
    roads = [(1, 7), (2, 4), (4, 7), (3, 5), (5, 6), (6, 7), (7, 8), (8, 9)]
    rec, _, log = _check(n, shops, roads)
    far = {s: (_dist(n, shops, roads)[s][7], _dist(n, shops, roads)[s][9]) for s in shops}
    assert rec[7] == [(1, 1), (2, 2)] and rec[9] == [(1, 3), (2, 4)] and far == {1: (1, 3), 2: (2, 4), 3: (3, 5)}
    assert [(7, 'full')] == [a for u, shop, d, acts in log if (u, shop) == (6, 3) for a in acts if a[0] == 7]
    s = Scene('商店 s1、s2、s 分別走 1、2、3 條路到城市 w，w 記下 s1 與 s2 之後跳過 s。從 w 再走 2 條路到城市 v，三間商店到 v 的距離依序是 3、4、5')
    dx, x0 = 82, 30
    X = lambda k: x0 + k * dx
    ys = {1: 34, 2: 100, 3: 166}
    pos = {1: (X(2), ys[1]), 2: (X(1), ys[2]), 4: (X(2), ys[2]), 3: (X(0), ys[3]), 5: (X(1), ys[3]), 6: (X(2), ys[3]),
           7: (X(3) + 14, ys[2]), 8: (X(4) + 14, ys[2]), 9: (X(5) + 14, ys[2])}
    names = {v: '' for v in pos}
    names.update({1: 's' + sub(1), 2: 's' + sub(2), 3: 's', 7: 'w', 9: 'v'})
    g = s.graph(pos, roads, r=19, fs=17, names=names, edge='ink')
    for v in (1, 2, 3):
        g[v].style('tealfill')
    for e in ((1, 7), (2, 4), (4, 7)):
        g.edge(*e).style('teal')
    for e in ((3, 5), (5, 6), (6, 7)):
        g.edge(*e).style('bad')
    for e in ((7, 8), (8, 9)):
        g.edge(*e).style('on')
    g[7].style('on')
    g[9].style('soft')
    s.label(pos[7][0] - 2, ys[1] - 6, 'w 已有的兩筆', fs=15, fill=C.T, fw=600, anchor='start')
    for j, (shop, d) in enumerate(rec[7]):
        _Box(s, pos[7][0] - 2 + j * (BW + 6), ys[1] + 10).put('s' + sub(shop), d, 'teal')
    s.label(pos[8][0], ys[2] + 34, 'w 到 v 的距離是 2', fs=15, fill=C.V)
    s.label(pos[7][0] + 24, ys[3] + 2, 's 到 w 的距離是 3', fs=15, fill=C.R, fw=600, anchor='start')
    s.label(pos[7][0] + 24, ys[3] + 26, 'w 已有兩筆，跳過 s', fs=15, fill=C.R, anchor='start')
    x = pos[9][0] + 40
    s.label(x, ys[2] - 38, '到 v 的距離', fs=15, fill=C.MUTED, anchor='start')
    for k, (shop, color) in enumerate(((1, C.T), (2, C.T), (3, C.R))):
        a, b = far[shop]
        s.mono(x, ys[2] - 10 + k * 26, names[shop], fs=17, fill=color, fw=600, anchor='start')
        s.mono(x + 32, ys[2] - 10 + k * 26, f'{a} + {b - a} = {b}', fs=17, fill=color, fw=600, anchor='start')
    return s
