from viz import *

N = 3
EDGES_IN = [(1, 2, 6), (1, 3, 2), (3, 2, 3), (1, 3, 4)]
INF = float('inf')


def run():
    """在範例上執行 Dijkstra，每次取出距離最小的一筆。"""
    s = Scene('在三座城市、四條航線的範例上執行 Dijkstra：依序取出距離 0 的城市 1、距離 2 的城市 3、距離 5 的城市 2，最後跳過過期的資料 6，得到 0 5 2')
    pos = {1: (40, 120), 2: (320, 40), 3: (320, 200)}
    g = s.graph(pos, EDGES_IN, directed=True, r=22, fs=19, edge='ink', wfs=17)
    t = {1: g.tag(1, '0', 'up', fs=18, color=C.V), 2: g.tag(2, '∞', 'up', fs=18, color=C.MUTED), 3: g.tag(3, '∞', 'down', fs=18, color=C.MUTED)}
    s.label(40, 162, '起點', fs=14, fill=C.MUTED)
    pq = s.queue(150, 268, 3, w=74, h=38, key=lambda v: v, fs=18)
    s.label(136, 280, 'priority_queue', fs=15, anchor='end', fw=600)
    s.label(136, 301, '距離, 城市', fs=14, anchor='end', fill=C.MUTED)
    s.label(420, 294, '最左邊的距離最小', fs=14, anchor='start', fill=C.MUTED)
    eq = s.label(390, 120, '', fs=18, fw=700, mono=True, anchor='start')
    dist = {1: 0, 2: INF, 3: INF}
    order, seen = [], {}

    def edge(a, b, k):
        """第 k 條輸入的航線。"""
        same = [i for i, e in enumerate(EDGES_IN) if (e[0], e[1]) == (a, b)]
        return g.edge(a, b, same.index(k))

    def push(d, v):
        pq.push((d, v), f'{d}, {v}')

    push(0, 1)
    s.step('圓圈是城市，旁邊的數字是目前找到的最短距離：城市 1 是 0，其他城市還沒有路線，記為 ∞。下方存放待處理的資料，依距離由小到大排列。')

    def relax(u, k, cap):
        a, b, c = EDGES_IN[k]
        e = edge(a, b, k)
        e.style('on')
        ok = dist[u] + c < dist[b]
        old = '∞' if dist[b] == INF else dist[b]
        eq.set(text=f'{dist[u]} + {c} = {dist[u] + c} {"<" if ok else "≥"} {old}', fill=C.G if ok else C.INK3)
        t[b].set(fill=C.O)
        s.phase(800)
        if ok:
            dist[b] = dist[u] + c
            t[b].set(text=dist[b])
            push(dist[b], b)
        else:
            e.style('dim')
        s.step(cap)
        t[b].set(fill=C.V)
        if ok:
            e.style('ink')
        eq.set(text='')

    def take(cap):
        d, u = pq.values()[0]
        pq[0].style('on')
        s.phase(700)
        pq.pop()
        assert d == dist[u] and u not in order
        order.append(u)
        g[u].style('okfill')
        t[u].set(fill=C.G)
        s.step(cap)
        return u

    u = take('取出距離最小的「0, 1」。城市 1 的最短距離確定是 0，標成綠色，接著用它更新能直接抵達的城市。')
    relax(u, 0, '航線 1 → 2 的長度是 6：0 + 6 比 ∞ 小，城市 2 的距離改成 6，放入「6, 2」。')
    relax(u, 1, '第一條 1 → 3 的長度是 2：0 + 2 比 ∞ 小，城市 3 的距離改成 2，放入「2, 3」。這一筆的距離較小，因此在最左邊。')
    relax(u, 3, '第二條 1 → 3 的長度是 4：0 + 4 沒有比 2 小，不更新。同一對城市有好幾條航線時，自然會留下較短的。')
    u = take('取出距離最小的「2, 3」，城市 3 的最短距離確定是 2。')
    relax(u, 2, '航線 3 → 2 的長度是 3：2 + 3 比 6 小，城市 2 的距離改成 5，放入「5, 2」。舊的「6, 2」留在裡面，不必刪除。')
    take('取出「5, 2」，城市 2 的最短距離確定是 5。城市 2 沒有出發的航線，不必更新。')
    d, u = pq.values()[0]
    assert d == 6 > dist[u] and len(pq) == 1
    pq[0].style('bad')
    eq.set(text=f'{d} > {dist[u]}，過期', fill=C.R)
    s.step('最後一筆是「6, 2」，它的距離 6 大於城市 2 目前的 5，是之前留下的過期資料，直接跳過。')
    pq.pop()
    eq.set(text='')
    assert [dist[v] for v in (1, 2, 3)] == [0, 5, 2] and order == [1, 3, 2]
    s.step('沒有待處理的資料，計算結束。三座城市的最短距離依序是 0、5、2，與範例相同。')
    return s


def settle():
    """取出距離最小的點時，距離已經確定。"""
    s = Scene('綠色區域是已經確定的點，外面 u 的距離 5 最小；任何另外的路線都要先離開綠色區域抵達某個 w，到 w 為止至少是 7，再走到 u 不會比 5 短')
    s.rect(0, 0, 236, 210, fill=C.GL, stroke=C.G, sw=1.6, rx=26)
    s.label(118, 22, '已經確定', fs=15, fill=C.G, fw=700)
    pos = {'s': (44, 112), 'a': (176, 66), 'b': (176, 164), 'u': (350, 66), 'w': (350, 164)}
    g = s.graph(pos, [('s', 'a'), ('s', 'b'), ('a', 'u'), ('b', 'w'), ('w', 'u')], directed=True, r=21, fs=18, edge='ink', bend={('w', 'u'): -46})
    for v in 'sab':
        g[v].style('ok')
    g['u'].style('on')
    g['w'].style('warm')
    g.edge('a', 'u').style('on')
    g.edge('b', 'w').style('warm')
    g.edge('w', 'u').style('warm')
    s.label(384, 62, 'dist[u] = 5，最小', fs=16, anchor='start', fill=C.V, fw=700)
    s.label(384, 115, '長度 ≥ 0', fs=16, anchor='start', fill=C.O, fw=600)
    s.label(384, 170, 'dist[w] = 7', fs=16, anchor='start', fill=C.O, fw=700)
    s.label(44, 148, '起點', fs=14, fill=C.MUTED)
    return s
