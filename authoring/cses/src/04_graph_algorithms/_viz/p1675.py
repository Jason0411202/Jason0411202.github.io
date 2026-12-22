from itertools import combinations

from viz import *

N = 5
ROADS = [(1, 2, 3), (2, 3, 5), (2, 4, 2), (3, 4, 8), (5, 1, 7), (5, 4, 4)]


def _kruskal(n, roads):
    """與 AC 程式相同：依成本由小到大檢查。回傳 (成本, a, b, 是否選入, 檢查之後的集合) 與總成本。"""
    parent = list(range(n + 1))
    sz = [1] * (n + 1)

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    log, total = [], 0
    for c, a, b in sorted((c, a, b) for a, b, c in roads):
        ra, rb = find(a), find(b)
        if ra != rb:
            if sz[ra] < sz[rb]:
                ra, rb = rb, ra
            parent[rb] = ra
            sz[ra] += sz[rb]
            total += c
        sets = {}
        for v in range(1, n + 1):
            sets.setdefault(find(v), []).append(v)
        log.append((c, a, b, ra != rb, sorted(sets.values())))
    return log, total


def _brute(n, roads):
    """枚舉所有 n - 1 條道路的選法，求最小的總成本。"""
    best = None
    for pick in combinations(roads, n - 1):
        log, total = _kruskal(n, pick)
        if len(log[-1][4]) == 1 and (best is None or total < best):
            best = total
    return best


LOG, TOTAL = _kruskal(N, ROADS)
assert TOTAL == 14 == _brute(N, ROADS)
assert [(c, a, b, ok) for c, a, b, ok, _ in LOG] == [(2, 2, 4, True), (3, 1, 2, True), (4, 5, 4, True), (5, 2, 3, True), (7, 5, 1, False), (8, 3, 4, False)]


def _hull(points, d):
    """把一群點包在一起的圓角外框，每個點到外框的距離是 d。圓弧經過正上、正下、正左、正右時都放一個端點，畫布才量得到範圍。"""
    ps, q = sorted(set(points)), math.pi / 2

    def half(seq):
        h = []
        for p in seq:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) <= (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]):
                h.pop()
            h.append(p)
        return h[:-1]

    h = half(ps) + half(ps[::-1]) or ps
    out = [math.atan2(y2 - y1, x2 - x1) - q for (x1, y1), (x2, y2) in zip(h, h[1:] + h[:1])]   # 每條邊朝外的方向
    at = lambda v, a: f'{num(v[0] + d * math.cos(a))} {num(v[1] + d * math.sin(a))}'
    path = 'M' + at(h[0], out[-1])
    for k, v in enumerate(h):
        a = out[k - 1]
        b = a + ((out[k] - a) % math.tau or math.tau)
        stops = [j * q for j in range(math.floor(a / q + 1e-9) + 1, math.ceil(b / q - 1e-9))] + [b]
        path += ''.join(f' A{num(d)} {num(d)} 0 0 1 {at(v, t)}' for t in stops)
        path += f' L{at(h[(k + 1) % len(h)], b)}'
    return path + ' Z'


def _blob(s, pos, group, d, op=1):
    return s.path(_hull([pos[v] for v in group], d), fill=C.TL, stroke=C.TM, sw=1.8, join='round', op=op)


def run():
    """範例推演：依成本由小到大檢查，兩端在不同的框才選入。"""
    s = Scene('範例的六條道路依成本由小到大檢查：選入成本 2、3、4、5 的四條道路，成本 7 與 8 的兩端已經連通而跳過，總成本是 14')
    pos = {1: (52, 52), 2: (222, 52), 3: (392, 52), 5: (52, 206), 4: (222, 206)}
    groups = {(v,) for v in pos} | {tuple(g) for *_, sets in LOG for g in sets}
    blob = {g: _blob(s, pos, g, 36, op=1 if len(g) == 1 else 0) for g in sorted(groups, key=len, reverse=True)}
    shown = {(v,) for v in pos}
    g = s.graph(pos, ROADS, r=22, fs=19, edge='ink', wfs=18)
    total = s.var(486, 40, 'total', 0, w=62, h=38, fs=17, namew=76)
    counter = s.var(486, 92, 'counter', 0, w=62, h=38, fs=17, namew=76)
    row = s.arr(76, 278, [c for c, *_ in LOG], size=64, gap=12, h=42, fs=20, index=False)
    names = [s.mono(c.cx, 336, f'{a}-{b}', fs=16, fill=C.INK3) for c, (_, a, b, _, _) in zip(row, LOG)]
    s.label(62, 299, '成本', fs=15, fill=C.MUTED, anchor='end')
    s.label(62, 336, '道路', fs=15, fill=C.MUTED, anchor='end')
    s.step('線上的數字是修復成本，青框圈出已經互相連通的城市，一開始每座城市各自一個框。道路依成本由小到大排在下方，`total` 是總成本，`counter` 是選入的條數。')
    cost = picked = 0
    prev = None
    caps = {
        2: '最便宜的是 2-4，成本 2。兩端在不同的框，選入這條道路，標成綠色，兩個框合併成一個。',
        3: '接著是 1-2，成本 3。兩端在不同的框，選入，兩個框再合併成一個。',
        4: '接著是 5-4，成本 4。兩端在不同的框，選入，現在只剩下 3 還在自己的框裡。',
        5: '接著是 2-3，成本 5。兩端在不同的框，選入，五座城市都在同一個框裡。',
        7: '接著是 5-1，成本 7。兩端已經在同一個框裡，選入只會多出一個環，所以跳過。',
        8: '最後是 3-4，成本 8。兩端也已經在同一個框裡，同樣跳過。',
    }
    for k, (c, a, b, ok, sets) in enumerate(LOG, 1):
        if prev:
            g.edge(*prev).style('dim')
            row[k - 1].style('dim')
            names[k - 2].set(fill=C.FAINT)
            cross.hide()
            prev = None
        row[k].style('on')
        g.edge(a, b).style('on')
        for v in (a, b):
            g[v].style('on')
        s.phase(900)
        for v in (a, b):
            g[v].style('plain')
        if ok:
            cost += c
            picked += 1
            now = {tuple(x) for x in sets}
            for x in shown - now:
                blob[x].hide()
            for x in now - shown:
                blob[x].show()
            shown = now
            g.edge(a, b).style('ok')
            row[k].style('okfill')
            total.set(cost)
            counter.set(picked)
        else:
            g.edge(a, b).style('bad')
            row[k].style('bad')
            x, y = g.edge(a, b).at(0.24)
            cross = s.mark(x, y, False, r=11)
            prev = (a, b)
        s.step(caps[c])
    g.edge(*prev).style('dim')
    row[len(LOG)].style('dim')
    names[-1].set(fill=C.FAINT)
    cross.hide()
    for v in pos:
        g[v].style('ok')
    total.set(style='okfill')
    counter.set(style='okfill')
    assert cost == TOTAL and picked == N - 1
    s.step('檢查完畢。選入 4 條，恰好是 n - 1，代表所有城市都已連通。總成本是 2 + 3 + 4 + 5 = 14，與範例相同。')
    return s


def swap():
    """檢查到 2-3 時，不選它的方案都能換成選它，而且成本不會增加。"""
    inner = [(2, 4), (1, 2), (5, 4)]
    cost = {(a, b): c for a, b, c in ROADS}
    out = sorted((c, a, b) for a, b, c in ROADS if (a in (1, 2, 4, 5)) != (b in (1, 2, 4, 5)))
    assert out == [(5, 2, 3), (8, 3, 4)] and LOG[2][4] == [[1, 2, 4, 5], [3]]
    old, new = [sum(cost[e] for e in inner + [x]) for x in ((3, 4), (2, 3))]
    assert (old, new) == (17, 14)
    s = Scene('檢查到成本 5 的 2-3 時，1、2、4、5 已經連通。左圖是改用 3-4 的方案，總成本 17；加上 2-3 會形成環 2、3、4，拿掉環上的 3-4 就得到右圖，總成本 14')
    for q, title in enumerate(('沒有選 2-3 的方案', '加上 2-3，拿掉 3-4')):
        x0 = q * 372
        pos = {1: (x0 + 40, 76), 2: (x0 + 160, 76), 3: (x0 + 282, 76), 5: (x0 + 40, 196), 4: (x0 + 160, 196)}
        s.label(x0 + 161, 10, title, fs=17, fw=700)
        _blob(s, pos, (1, 2, 4, 5), 33)
        g = s.graph(pos, [(a, b, cost[a, b]) for a, b in inner + [(2, 3), (3, 4)]], r=21, fs=18, edge='ok', wfs=17)
        g.edge(2, 3).style('on')
        g.edge(3, 4).style('dim' if q else 'warm')
        dash = g.edge(3, 4) if q else g.edge(2, 3)
        dash.path.set(dash='7 6')
        if not q:
            s.label(x0 + 211, 110, '環', fs=16, fill=C.V, fw=700)
        s.mono(x0 + 161, 258, ' + '.join(str(cost[e]) for e in inner + [(2, 3) if q else (3, 4)]) + f' = {new if q else old}',
               fs=18, fw=700, fill=C.G if q else C.INK)
    s.arrow(318, 136, 356, 136, stroke=C.MUTED, sw=2.4, head=9)
    return s
