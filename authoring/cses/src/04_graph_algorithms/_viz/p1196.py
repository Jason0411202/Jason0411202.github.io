from viz import *

N, K = 4, 3
FLIGHTS = [(1, 2, 1), (1, 3, 3), (2, 3, 2), (2, 4, 6), (3, 2, 8), (3, 4, 1)]


def _solve(n, flights, k):
    """與 AC 程式相同，另外記錄每一筆代表的航線。回傳每次取出的（花費, 城市, 航線, 第幾次, 新放入的航線）與答案。"""
    adj = {v: [(b, c) for a, b, c in flights if a == v] for v in range(1, n + 1)}
    counter, pq, order, ans, log = {v: 0 for v in adj}, [(0, 1, 0, (1,))], 0, [], []
    while len(ans) < k:
        pq.sort()
        d, v, _, way = pq.pop(0)
        if counter[v] == k:
            continue
        counter[v] += 1
        if v == n:
            ans.append(d)
        new = []
        for u, c in adj[v]:
            if counter[u] < k:
                order += 1
                pq.append((d + c, u, order, way + (u,)))
                new.append((d + c, u, order, way + (u,)))
        log.append((d, v, way, counter[v], new))
    return log, ans


LOG, ANS = _solve(N, FLIGHTS, K)
assert ANS == [4, 4, 7]
assert [x[2] for x in LOG if x[1] == N] == [(1, 3, 4), (1, 2, 3, 4), (1, 2, 4)]


def run():
    """範例推演：每一筆資料代表一條航線，城市 4 取出 3 次之後結束。"""
    s = Scene('範例的四座城市，k = 3。每次取出花費最小的航線並接上下一個航班，城市 3 被取出兩次，城市 4 依序在花費 4、4、7 時被取出，輸出 4 4 7')
    pos = {1: (60, 138), 2: (250, 62), 3: (250, 214), 4: (440, 138)}
    g = s.graph(pos, FLIGHTS, directed=True, r=22, fs=19, edge='ink', wfs=17)
    at = {1: (-84, 122), 2: (190, 0), 3: (190, 244), 4: (472, 122)}
    box = {v: s.cells(x, y, [''] * K, size=36, gap=5, style='ghost', fs=17, h=32) for v, (x, y) in at.items()}
    s.label(at[1][0] + 59, 106, '第 1、2、3 次', fs=14, fill=C.MUTED)
    s.label(60, 176, '起點', fs=14, fill=C.MUTED)
    s.label(440, 176, '終點', fs=14, fill=C.MUTED)
    W, H = 92, 48
    pq = s.queue(54, 316, 5, w=W, h=H, key=lambda v: v, fs=18)
    s.label(40, 326, 'priority_queue', fs=15, anchor='end', fw=600)
    s.label(40, 348, '花費, 城市', fs=14, anchor='end', fill=C.MUTED)
    s.label(40, 367, '航線', fs=14, anchor='end', fill=C.MUTED)
    way_of = {}

    def push(item, style='soft'):
        d, v, _, way = item
        c = pq.push(item, f'{d}, {v}', style)
        c.t.set(y=16)
        way_of[item] = c, c.g.mono(W / 2, H - 12, '→'.join(map(str, way)), fs=13, fill=C.INK3)
        return c

    push((0, 1, 0, (1,)))
    s.step('k = 3，因此每座城市旁有三格，依序記錄第 1、2、3 次被取出時的花費。`priority_queue` 的每一筆代表一條從城市 1 出發的航線，上方是花費與抵達的城市，下方是航線。')
    fresh = []
    caps = ['取出「0, 1」，城市 1 第 1 次取出，花費 0。接上航班之後放入兩條航線：1 → 2 花費 0 + 1 = 1，1 → 3 花費 0 + 3 = 3。',
            '取出「1, 2」，也就是航線 1 → 2。接上航班之後放入 1 → 2 → 3，花費 1 + 2 = 3，以及 1 → 2 → 4，花費 1 + 6 = 7。現在有兩筆「3, 3」，是不同的航線。',
            '取出第一筆「3, 3」，航線是 1 → 3，城市 3 第 1 次取出。放入 1 → 3 → 4，花費 3 + 1 = 4，以及 1 → 3 → 2，花費 3 + 8 = 11。',
            '取出第二筆「3, 3」，航線是 1 → 2 → 3。一般的 Dijkstra 會跳過城市 3 的第 2 次取出，這裡照樣處理，放入 1 → 2 → 3 → 4，花費 4，以及 1 → 2 → 3 → 2，花費 11。',
            '取出「4, 4」，航線是 1 → 3 → 4。這是城市 4 第 1 次取出，最便宜的價格是 4。',
            '再取出一筆「4, 4」，航線是 1 → 2 → 3 → 4。價格相同但航線不同，要分別計入，第 2 便宜的價格也是 4。',
            '取出「7, 4」，航線是 1 → 2 → 4，第 3 便宜的價格是 7。城市 4 的三格都填滿，程式結束，輸出 4 4 7。']
    assert len(caps) == len(LOG)
    for (d, v, way, cnt, new), cap in zip(LOG, caps):
        for c in fresh:
            c.style('soft')
        for u in pos:
            g[u].style('plain')
        for a, b, _ in FLIGHTS:
            g.edge(a, b).style('ink')
        for u in pos:
            for q in range(K):
                if box[u][q].st != 'ghost':
                    box[u][q].style('ok' if u == N else 'pale')
        item = pq.values()[0]
        assert item[0] == d and item[1] == v and item[3] == way
        c, lab = way_of[item]
        c.style('on')
        lab.set(fill=C.WHITE)
        s.phase(700)
        pq.pop()
        for a, b in zip(way, way[1:]):
            g.edge(a, b).style('on')
        for u in way[:-1]:
            g[u].style('soft')
        g[v].style('on')
        s.phase(600)
        box[v][cnt - 1].text(d).style('okfill' if v == N else 'on')
        s.phase(500)
        fresh = []
        for it in new:
            fresh.append(push(it, 'warm'))
            if (v, it[1]) not in list(zip(way, way[1:])):
                g.edge(v, it[1]).style('warm')
        if cnt == K and v == N:
            for q in range(K):
                box[N][q].style('okfill')
        s.step(cap)
    return s


def prefix():
    """抵達 v 的前半段不在前 k 名時，整條航線不可能是需要的答案。"""
    pre, rest = [3, 5, 6, 8], 4
    s = Scene('k = 3：從城市 1 到 v 有花費 3、5、6、8 的四種前半段，都接上花費 4 的後半段抵達 n，總花費是 7、9、10、12。第四種前半段的航線之前已經有三條比較便宜的航線')
    pos = {'1': (30, 124), 'v': (252, 124), 'n': (418, 124)}
    g = s.graph(pos, [('1', 'v', c) for c in reversed(pre)] + [('v', 'n', rest)], directed=True, r=22, fs=19, edge='ink', wfs=17)
    for q, c in enumerate(reversed(pre)):
        g.edge('1', 'v', q).style('bad' if c == pre[-1] else 'ok')
    g.edge('v', 'n').style('on')
    s.label(141, 22, '抵達 v 的前半段', fs=15, fw=600)
    s.label(335, 22, '相同的後半段', fs=15, fw=600, fill=C.V)
    s.label(490, 22, '整條航線', fs=15, fw=600, anchor='start')
    for q, c in enumerate(pre):
        y = 124 + (q - 1.5) * 32
        s.mono(490, y, f'{c} + {rest} = {c + rest}', fs=18, fw=700, anchor='start', fill=C.R if q == 3 else C.G)
    s.brace(490, 600, 192, '前面已有 3 條更便宜', fs=14, color=C.R)
    assert sorted(c + rest for c in pre)[:K] == [c + rest for c in pre[:K]]
    return s


def again():
    """航線可以經過城市 n，再繞回來。"""
    flights = [(1, 2, 1), (2, 1, 1)]
    log, ans = _solve(2, flights, 2)
    ways = [x[2] for x in log if x[1] == 2]
    assert ans == [1, 3] and ways == [(1, 2), (1, 2, 1, 2)]
    s = Scene('只有兩座城市的例子，航班 1 → 2 與 2 → 1 的價格都是 1。第 1 便宜的航線是 1 → 2，花費 1；第 2 便宜的航線是 1 → 2 → 1 → 2，花費 3，中途經過終點城市 2')
    s.graph({1: (24, 92), 2: (148, 92)}, flights, directed=True, r=22, fs=19, edge='ink', wfs=17)
    s.label(24, 130, '起點', fs=14, fill=C.MUTED)
    s.label(148, 130, '終點', fs=14, fill=C.MUTED)
    s.line(192, 14, 192, 190, stroke=C.LINE, dash='4 5')
    for q, (way, d) in enumerate(zip(ways, ans)):
        y = (50, 134)[q]
        s.label(212, y, f'第 {q + 1} 便宜', fs=16, anchor='start', fw=600)
        pos = {i: (318 + 98 * i, y) for i in range(len(way))}
        g = s.graph(pos, [(i, i + 1, 1) for i in range(len(way) - 1)], directed=True, r=21, fs=18, edge='on', wfs=16, names=dict(enumerate(way)))
        for i in pos:
            g[i].style('okfill' if i == len(way) - 1 else 'warm' if way[i] == 2 else 'soft')
        s.label(318 + 98 * 3 + 36, y, f'花費 {d}', fs=17, anchor='start', fw=700, fill=C.G)
        assert d == len(way) - 1
    s.label(318 + 98, 176, '中途經過終點', fs=15, fill=C.O, fw=600)
    return s
