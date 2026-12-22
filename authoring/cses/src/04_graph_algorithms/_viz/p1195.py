from viz import *

N = 3
FLIGHTS = [(1, 2, 3), (2, 3, 1), (1, 3, 7), (2, 1, 5)]
INF = 10 ** 18


def _half(c):
    return f'⌊{c}/2⌋'


def _label(e, t, text, color, fs=15):
    """在邊上比例 t 的位置加上文字，之後可以用 style() 一起換顏色。"""
    x, y = e.at(t)
    w = tw(text, fs) + 8
    e.box = e.g.rect(x - w / 2, y - fs * 0.62, w, fs * 1.24, fill=C.PAPER, stroke='none', sw=0, rx=4)
    e.t = e.g.mono(x, y, text, fs=fs, fw=600, fill=color)


def _thin(e):
    """使用折價券的邊：細的橙色。"""
    e.style('warm')
    e.path.set(sw=1.8)


def layer():
    """一個航班在分層圖中變成三條邊。"""
    s = Scene('範例的航班 1 → 2 價格 3，在分層圖中變成三條邊：上層與下層各有一條價格 3 的邊，另外一條從上層的城市 1 走到下層的城市 2，價格是 1')
    s.label(92, 74, '原本的航班', fs=15, fw=700)
    s.graph({1: (24, 134), 2: (160, 134)}, [(1, 2, 3)], directed=True, r=21, fs=19, edge='ink', wfs=17)
    s.arrow(204, 134, 256, 134, stroke=C.LINE2, sw=3, head=11)
    for y, text, fill, line in ((0, '上層：還沒用折價券', C.PAPER2, C.LINE2), (178, '下層：已經用掉折價券', C.OL, C.OM)):
        s.rect(280, y, 340, 92, fill=fill, stroke=line, sw=1.6, rx=18)
        s.label(296, y + 20 if y == 0 else y + 74, text, fs=15, anchor='start', fw=600, fill=C.INK3)
    pos = {'a0': (340, 60), 'b0': (560, 60), 'a1': (340, 212), 'b1': (560, 212)}
    g = s.graph(pos, [('a0', 'b0', 3), ('a1', 'b1', 3), ('a0', 'b1')], directed=True, r=21, fs=19, edge='ink', wfs=17,
                names={'a0': 1, 'b0': 2, 'a1': 1, 'b1': 2})
    for v in g:
        g[v].style('plain')
    e = g.edge('a0', 'b1')
    _label(e, 0.5, f'{_half(3)} = {3 // 2}', C.O, fs=17)
    e.style('warm')
    return s


def _steps():
    """與 AC 程式相同的 Dijkstra。回傳取出與更新的紀錄。"""
    adj = {v: [(b, c) for a, b, c in FLIGHTS if a == v] for v in range(1, N + 1)}
    dist = {(v, j): INF for v in adj for j in (0, 1)}
    dist[1, 0] = 0
    pq, log = [(0, 1, 0)], []
    while pq:
        pq.sort()
        d, v, j = pq.pop(0)
        old = d > dist[v, j]
        log.append(('pop', (d, v, j), old))
        if old:
            continue
        for u, c in adj[v]:
            res = []
            for nj, cost in ((j, c), (1, c // 2)) if j == 0 else ((j, c),):
                ok = d + cost < dist[u, nj]
                res.append((nj, cost, d + cost, dist[u, nj], ok))
                if ok:
                    dist[u, nj] = d + cost
                    pq.append((d + cost, u, nj))
            log.append(('fly', (v, j), u, c, res))
    return dist, log


DIST, LOG = _steps()
assert DIST[N, 1] == 2 and DIST[N, 0] == 4
assert DIST == {(1, 0): 0, (2, 0): 3, (3, 0): 4, (1, 1): 5, (2, 1): 1, (3, 1): 2}


def run():
    """範例推演：在六個狀態組成的分層圖上執行 Dijkstra。"""
    s = Scene('範例的分層圖：上層與下層各有三座城市，橙色的邊從上層走到下層，代表使用折價券。執行 Dijkstra 後，下層城市 3 的最低花費是 2，路線是 1 → 2 → 3，在 1 → 2 使用折價券')
    U, L, X = 112, 322, {1: 56, 2: 296, 3: 536}
    for y, h, text, fill, line in ((0, 160, '上層：還沒用折價券', C.PAPER2, C.LINE2), (274, 160, '下層：已經用掉折價券', C.OL, C.OM)):
        s.rect(0, y, 592, h, fill=fill, stroke=line, sw=1.4, rx=18)
        s.label(14, y + 18 if y == 0 else y + h - 18, text, fs=15, anchor='start', fw=600, fill=C.INK3)
    pos = {(v, j): (X[v], (U, L)[j]) for v in X for j in (0, 1)}
    E = [((a, j), (b, j), c) for j in (0, 1) for a, b, c in FLIGHTS]
    cross = [((a, 0), (b, 1)) for a, b, c in FLIGHTS]
    bend = {((1, 0), (3, 0)): 116, ((1, 1), (3, 1)): -116}
    g = s.graph(pos, E + cross, directed=True, r=21, fs=19, edge='ink', wfs=16, names={k: k[0] for k in pos}, bend=bend)
    at = {(1, 2): 0.32, (2, 3): 0.36, (1, 3): 0.64, (2, 1): 0.68}
    price = {(a, b): c for a, b, c in FLIGHTS}
    for a, b, c in FLIGHTS:
        e = g.edge((a, 0), (b, 1))
        _label(e, at[a, b], f'{_half(c)}={c // 2}', C.O)
        _thin(e)
    t = {k: g.tag(k, '0' if k == (1, 0) else '∞', 'down' if k[1] else 'up', fs=18, color=C.V if k == (1, 0) else C.MUTED) for k in pos}
    eq = [s.label(456, 202 + 28 * k, '', fs=17, fw=700, anchor='start', mono=True) for k in (0, 1)]
    pq = s.queue(170, 460, 5, w=84, h=38, key=lambda v: v, fs=17)
    s.label(156, 472, 'priority_queue', fs=15, anchor='end', fw=600)
    s.label(156, 494, '花費, 城市, 已用張數', fs=14, anchor='end', fill=C.MUTED)
    dist = {k: INF for k in pos}
    dist[1, 0] = 0
    inf = lambda v: '∞' if v == INF else v

    def push(d, v, j):
        pq.push((d, v, j), f'{d}, {v}, {j}')

    push(0, 1, 0)
    s.step('上下兩層各有範例的三座城市。上層代表還沒用折價券，下層代表已經用掉。城市旁的數字是目前的最低花費，從上層的城市 1 出發，花費是 0。')
    for a, b in cross:
        g.edge(a, b).style('warm')
    s.step('黑色箭頭照原價，留在同一層。橙色箭頭是使用折價券的航班，價格減半並捨去小數，只能從上層走到下層，所以整趟旅程最多使用一次。')
    for a, b in cross:
        _thin(g.edge(a, b))
    log = iter(LOG)

    def take(cap):
        """取出花費最小的一筆。"""
        kind, item, old = next(log)
        assert kind == 'pop' and item == pq.values()[0]
        d, v, j = item
        assert old == (d > dist[v, j])
        if old:
            pq[0].style('bad')
            eq[0].set(text=f'{d} > {dist[v, j]}，過期', fill=C.R)
            s.step(cap) if cap else s.phase(900)
            eq[0].set(text='')
            pq.pop()
            return
        pq[0].style('on')
        s.phase(700)
        pq.pop()
        g[v, j].style('okfill')
        t[v, j].set(fill=C.G)
        s.step(cap) if cap else s.phase(700)

    def fly(cap):
        """檢查一個航班，還沒用折價券時有兩種選擇。"""
        kind, src, u, c, res = next(log)
        assert kind == 'fly'
        used = []
        for k, (nj, cost, new, old, ok) in enumerate(res):
            e = g.edge(src, (u, nj))
            e.style('on')
            used.append((e, nj != src[1], (u, nj), ok))
            name = '' if len(res) == 1 else ('原價 ', '折價 ')[k]
            assert old == dist[u, nj] and new == dist[src] + cost
            eq[k].set(text=f'{name}{dist[src]} + {cost} = {new} {"<" if ok else "≥"} {inf(old)}', fill=C.G if ok else C.INK3)
            s.phase(800)
            if ok:
                dist[u, nj] = new
                t[u, nj].set(text=new, fill=C.O)
                push(new, u, nj)
                s.phase(500) if k + 1 < len(res) else None
        s.step(cap) if cap else s.phase(500)
        for e, x, to, ok in used:
            _thin(e) if x else e.style('ink')
            if ok:
                t[to].set(fill=C.V)
        eq[0].set(text='')
        eq[1].set(text='')

    take('取出花費最小的「0, 1, 0」，上層的城市 1 確定是 0，標成綠色。')
    fly('航班 1 → 2 有兩種選擇：照原價 3 飛到上層的城市 2，或是使用折價券，花費 1 飛到下層的城市 2。兩個狀態都放入 `priority_queue`。')
    fly('航班 1 → 3 也有兩種選擇：照原價 7 飛到上層的城市 3，或是使用折價券，花費 3 飛到下層的城市 3。')
    take('取出花費最小的「1, 2, 1」，下層的城市 2 確定是 1。折價券已經用掉，之後的航班都照原價，只能留在下層。')
    fly('下層的航班 2 → 3 價格是 1：1 + 1 = 2，比 3 小，下層城市 3 的花費改成 2。舊的「3, 3, 1」留在裡面，之後取出時再跳過。')
    fly('下層的航班 2 → 1 價格是 5：1 + 5 = 6，下層城市 1 的花費記為 6。')
    take('取出「2, 3, 1」，下層的城市 3 確定是 2。城市 3 是目的地，這就是答案。程式會繼續處理剩下的資料，以下確認這個花費不會再改變。')
    take(None)
    fly('取出「3, 2, 0」，上層的城市 2 確定是 3。航班 2 → 3 照原價是 3 + 1 = 4，比 7 小；使用折價券是 3 + 0 = 3，沒有比下層城市 3 的 2 小。')
    fly('航班 2 → 1 照原價是 3 + 5 = 8，沒有比上層城市 1 的 0 小；使用折價券是 3 + 2 = 5，下層城市 1 的花費由 6 改成 5。')
    take('取出「3, 3, 1」，花費 3 大於下層城市 3 目前的 2，是過期的資料，直接跳過。')
    take(None)
    take(None)
    fly(None)
    fly(None)
    s.step('依序取出「4, 3, 0」與「5, 1, 1」，上層的城市 3 確定是 4，下層的城市 1 確定是 5，都沒有讓其他花費變小。')
    take(None)
    take(None)
    assert next(log, None) is None and len(pq) == 0 and dist == DIST
    way = [((1, 0), (2, 1)), ((2, 1), (3, 1))]
    for a, b in [(x[0], x[1]) for x in E] + cross:
        g.edge(a, b).style('ok' if (a, b) in way else 'dim')
    for k in pos:
        g[k].style('okfill' if k == (3, 1) else 'ok' if k in ((1, 0), (2, 1)) else 'dim')
        t[k].set(fill=C.G if k in ((1, 0), (2, 1), (3, 1)) else C.MUTED)
    assert price[1, 2] // 2 + price[2, 3] == 2
    s.step('最後兩筆都過期，計算結束。下層的城市 3 是 2，對應綠色路線 1 → 2 → 3，在 1 → 2 使用折價券，花費 1 + 1 = 2。上層的城市 3 是 4，不用折價券比較貴。')
    return s
