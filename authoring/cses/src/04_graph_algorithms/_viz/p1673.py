from viz import *

N = 4
E = [(1, 2, 3), (2, 4, -1), (1, 3, -2), (3, 4, 7), (1, 4, 4)]
NEG = None  # 對應程式的 LLONG_MIN，代表還沒有走到


def _sign(x):
    return f'+{x}' if x >= 0 else str(x)


def _plus(a, x):
    """式子 a + x，x 是負數時寫成減法。"""
    return f'{a} + {x}' if x >= 0 else f'{a} - {-x}'


def _solve(n, edges):
    """與 AC 程式相同：n - 1 輪之後再檢查一輪。回傳（dist, 還能更新的隧道, 走得到 n 的房間, 輸出）。"""
    dist = {v: NEG for v in range(1, n + 1)}
    dist[1] = 0
    for _ in range(n - 1):
        for a, b, x in edges:
            if dist[a] is not NEG and (dist[b] is NEG or dist[a] + x > dist[b]):
                dist[b] = dist[a] + x
    still = [(a, b) for a, b, x in edges if dist[a] is not NEG and dist[a] + x > dist[b]]
    to_n, stack = {n}, [n]
    while stack:
        v = stack.pop()
        for a, b, _ in edges:
            if b == v and a not in to_n:
                to_n.add(a)
                stack.append(a)
    return dist, still, to_n, -1 if any(b in to_n for a, b in still) else dist[n]


assert _solve(N, E) == ({1: 0, 2: 3, 3: -2, 4: 5}, [], {1, 2, 3, 4}, 5)


def run():
    """範例推演：依輸入順序逐條檢查隧道，第 1 輪之後不再改變。"""
    s = Scene('在範例的四個房間上執行 Bellman-Ford：第 1 輪依輸入順序檢查五條隧道，房間 4 的分數先是 2，再變成 5；之後各輪都沒有變化，最高分數是 5')
    pos = {1: (36, 136), 2: (232, 46), 3: (232, 226), 4: (428, 136)}
    g = s.graph(pos, [(a, b, _sign(x)) for a, b, x in E], directed=True, r=22, fs=19, edge='ink', wfs=17)
    t = {v: g.tag(v, '0' if v == 1 else '-∞', 'down' if v == 3 else 'up', fs=18, color=C.V if v == 1 else C.MUTED) for v in pos}
    s.label(36, 178, '起點', fs=14, fill=C.MUTED)
    s.label(428, 178, '終點', fs=14, fill=C.MUTED)
    s.label(530, 10, '隧道（輸入順序）', fs=14, fill=C.MUTED, anchor='start')
    row = [s.cell(530, 26 + k * 42, 132, 34, f'{a} → {b}\u00a0\u00a0{_sign(x)}', 'plain', fs=16) for k, (a, b, x) in enumerate(E)]
    rnd = s.pill(596, 262, '尚未開始', 'plain', fs=16, h=32, w=132)
    eq = s.mono(232, 290, '', fs=18, fw=700)
    dist = {1: 0, 2: NEG, 3: NEG, 4: NEG}
    s.step('圓圈是房間，箭頭上是通過隧道的分數變化。房間旁是目前走到這裡的最高分數，-∞ 代表還沒有走到。每一輪依照右邊的輸入順序，由上往下檢查五條隧道。')

    def look(k):
        """檢查第 k 條隧道，回傳是否更新。"""
        a, b, x = E[k]
        row[k].style('on')
        g.edge(a, b).style('on')
        old = dist[b]
        new = dist[a] + x
        ok = old is NEG or new > old
        eq.set(text=f'{_plus(dist[a], x)} = {new} {">" if ok else "≤"} {"-∞" if old is NEG else old}', fill=C.G if ok else C.INK3)
        s.phase(800)
        if ok:
            dist[b] = new
            t[b].set(text=new, fill=C.O)
        return ok

    def off(k):
        a, b, x = E[k]
        row[k].style('dim')
        g.edge(a, b).style('ink')
        t[b].set(fill=C.V)
        eq.set(text='')

    rnd.text('第 1 輪')
    caps = ['第 1 條隧道 1 → 2：0 + 3 = 3，房間 2 還沒有走到，分數記為 3。',
            '第 2 條隧道 2 → 4：3 - 1 = 2，房間 4 還沒有走到，分數記為 2。',
            '第 3 條隧道 1 → 3：0 - 2 = -2，房間 3 還沒有走到，分數記為 -2。分數是負的也要記錄，後面的隧道可能加很多分。',
            '第 4 條隧道 3 → 4：-2 + 7 = 5，比房間 4 目前的 2 高，改成 5。經過房間 3 的路線先扣分，最後反而比較高。',
            '第 5 條隧道 1 → 4：0 + 4 = 4，沒有比 5 高，不更新。五條隧道都檢查過，第 1 輪結束。']
    res = []
    for k, cap in enumerate(caps):
        res.append(look(k))
        s.step(cap)
        off(k)
    assert res == [True, True, True, True, False] and dist == {1: 0, 2: 3, 3: -2, 4: 5}

    def again(text):
        rnd.text(text)
        for r in row:
            r.style('plain')
        s.phase(500)
        for k in range(len(E)):
            assert not look(k)
            off(k)

    again('第 2 輪')
    again('第 3 輪')
    s.step('n = 4，一共做 n - 1 = 3 輪。第 2 輪與第 3 輪再檢查所有隧道，每個房間的分數都沒有變高。')
    again('多檢查一輪')
    for a, b in ((1, 3), (3, 4)):
        g.edge(a, b).style('ok')
    for a, b in ((1, 2), (2, 4), (1, 4)):
        g.edge(a, b).style('dim')
    for v in (1, 3, 4):
        g[v].style('okfill' if v == 4 else 'ok')
        t[v].set(fill=C.G)
    s.step('多檢查一輪，仍然沒有隧道能讓分數變高，代表分數有上限。房間 4 的 5 就是答案，對應綠色路線 1 → 3 → 4，與範例相同。')
    return s


# 自訂的例子：兩張圖只差房間 3 與 5 之間那條隧道的方向
OUT = [(1, 2, 1), (2, 3, 2), (3, 2, 1), (1, 4, 4), (4, 5, 1), (3, 5, 1)]
IN = [(1, 2, 1), (2, 3, 2), (3, 2, 1), (1, 4, 4), (4, 5, 1), (5, 3, 1)]


def cycle():
    """正環走得到 n 時分數沒有上限，走不到 n 時不影響答案。"""
    a, b = _solve(5, OUT), _solve(5, IN)
    assert a[2] == {1, 2, 3, 4, 5} and a[3] == -1 and a[1]
    assert b[2] == {1, 4, 5} and b[3] == 5 and b[1] and all(y in (2, 3) for _, y in b[1])
    s = Scene('兩張圖都有正環 2 → 3 → 2，每繞一圈加 3 分。左圖有隧道 3 → 5，繞完可以走到終點 5，輸出 -1；右圖的隧道方向是 5 → 3，正環走不到 5，最高分數仍是 1 → 4 → 5 的 5')
    for q, (edges, (_, _, to_n, ans)) in enumerate(((OUT, a), (IN, b))):
        x = q * 372
        s.label(x + 154, 10, ('正環走得到房間 5', '正環走不到房間 5')[q], fs=16, fw=700)
        pos = {1: (x + 20, 168), 2: (x + 98, 82), 3: (x + 210, 82), 4: (x + 154, 240), 5: (x + 288, 168)}
        g = s.graph(pos, [(u, v, _sign(w)) for u, v, w in edges], directed=True, r=20, fs=18, edge='ink', wfs=16, bend={(2, 3): 30, (3, 2): 30})
        for v in pos:
            g[v].style('teal' if v in to_n else 'plain')
        for e in ((2, 3), (3, 2)):
            g.edge(*e).style('warm')
        s.label(x + 154, 40, '每繞一圈 +3', fs=15, fill=C.O, fw=600)
        if q == 0:
            g.edge(3, 5).style('warm')
        else:
            g.edge(1, 4).style('ok')
            g.edge(4, 5).style('ok')
        s.label(x + 20, 204, '起點', fs=14, fill=C.MUTED)
        s.label(x + 288, 204, '終點', fs=14, fill=C.MUTED)
        s.pill(x + 154, 292, f'輸出 {ans}', ('bad', 'ok')[q], fs=17, h=34)
    s.line(340, 0, 340, 310, stroke=C.LINE, dash='4 5')
    return s


def stair():
    """假設正環上沒有隧道能更新，繞一圈會推出同一個房間的分數比自己高。"""
    X, start = [4, -3, 2], 5
    h = [start]
    for x in X:
        h.append(h[-1] + x)
    assert h == [5, 9, 6, 8] and h[-1] - h[0] == sum(X) == 3
    s = Scene('正環 A、B、C 的三條隧道分數是 +4、-3、+2。假設都不能更新，從 dist[A] = 5 推出 dist[B] 至少 9、dist[C] 至少 6，繞回 A 時至少 8，比 5 多出 3，產生矛盾')
    b = s.bars(40, 214, h, unit=17, w=72, gap=84, fs=18, index=False)
    for k, name in enumerate('ABCA', 1):
        s.label(b.cx(k), 234, f'房間 {name}', fs=16, fw=600)
        s.mono(b.cx(k), 260, f'{"=" if k == 1 else "≥"} {h[k - 1]}', fs=17, fw=700, fill=C.INK3 if k < 4 else C.R)
    s.label(20, 260, 'dist', fs=15, fill=C.MUTED, anchor='end', mono=True)
    b[1].style('soft')
    b[4].style('bad')
    s.rect(b[4].x, b.base - start * b.unit, b.w, start * b.unit, fill=C.VL, stroke=C.V, sw=1.6)
    for k, x in enumerate(X, 1):
        y1, y2 = b[k].top - 4, b[k + 1].top + 6
        s.arrow(b[k].x + b.w + 6, y1, b[k + 1].x - 6, y2, stroke=C.O, sw=2.4)
        s.mono((b[k].x + b.w + b[k + 1].x) / 2, min(y1, y2) - 8 if k != 2 else y1 - 2, _sign(x), fs=18, fw=700, fill=C.O)
    y = b.base - start * b.unit
    s.line(b[1].x + b.w + 4, y, b[4].x - 4, y, stroke=C.V, sw=1.8, dash='6 5')
    s.brace(b[4].x, b[4].x + b.w, b[4].top - 24, '比自己多 3', down=False, color=C.R, fs=15, fw=600)
    return s
