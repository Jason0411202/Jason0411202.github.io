"""3409 MST Edge Cost：強制加入一條邊，換掉 MST 路徑上最重的邊；路徑的最大邊權用倍增求出。"""
from itertools import combinations

from viz import C, Dsu, Scene, rooted

N = 5
EDGES = [(1, 2, 4), (1, 3, 2), (2, 4, 2), (3, 4, 1), (3, 5, 4), (4, 5, 3)]
OUT = [10, 8, 8, 8, 9, 8]
POS = {1: (56, 52), 3: (216, 52), 4: (216, 196), 2: (56, 196), 5: (356, 124)}
WT = {}
for _a, _b, _w in EDGES:
    WT[_a, _b] = WT[_b, _a] = _w


def _kruskal(n, edges):
    """與 AC 程式相同：依權重由小到大，兩端還不連通就選入。"""
    d, tree, total = Dsu(range(1, n + 1)), [], 0
    for a, b, w in sorted(edges, key=lambda e: e[2]):
        if d.unite(a, b):
            tree.append((a, b, w))
            total += w
    return tree, total


def _path(tree, a, b):
    """樹上 a 到 b 依序經過的點。"""
    par = rooted([e[:2] for e in tree], b)[1]
    out = [a]
    while out[-1] != b:
        out.append(par[out[-1]])
    return out


def _brute(n, edges, e):
    """枚舉所有包含 e 的生成樹，取最小的總權重。"""
    costs = []
    for pick in combinations(edges, n - 1):
        d = Dsu(range(1, n + 1))
        if e in pick and all([d.unite(a, b) for a, b, _ in pick]):
            costs.append(sum(w for *_, w in pick))
    return min(costs)


TREE, TOTAL = _kruskal(N, EDGES)
PATHS = [_path(TREE, a, b) for a, b, _ in EDGES]
TOP = [max(WT[u, v] for u, v in zip(p, p[1:])) for p in PATHS]
assert [e[:2] for e in TREE] == [(3, 4), (1, 3), (2, 4), (4, 5)] and TOTAL == 8
assert [TOTAL - t + e[2] for t, e in zip(TOP, EDGES)] == OUT == [_brute(N, EDGES, e) for e in EDGES]


def _small(dx, dy, k):
    return {v: (dx + x * k, dy + y * k) for v, (x, y) in POS.items()}


def swap():
    """強制加入 1-2，換掉路徑上最重的邊。"""
    s = Scene('範例強制加入權重 4 的邊 1-2。左邊是總權重 8 的 MST，1 到 2 的路徑是 1-3-4-2，權重依序是 2、1、2；右邊拿掉權重 2 的邊 1-3，總權重是 10')
    way = list(zip(PATHS[0], PATHS[0][1:]))
    assert [WT[e] for e in way] == [2, 1, 2]
    for dx, title, done in ((0, '把 1-2 加進 MST', False), (384, '拿掉路徑上最重的邊', True)):
        s.label(dx + 178, 12, title, fs=16, fw=700)
        g = s.graph(_small(dx, 30, 0.86), EDGES, r=19, fs=17, edge='dim', wfs=17)
        for a, b, _ in TREE:
            g.edge(a, b).style('ink')
        for u, v in way:
            g.edge(u, v).style('ink' if done else 'on')
        g.edge(1, 2).style('ok' if done else 'warm')
        if done:
            g.edge(1, 3).path.set(dash='5 5')
            g.edge(1, 3).style('bad')
            s.mono(dx + 178, 240, f'{TOTAL} - {TOP[0]} + {WT[1, 2]} = {OUT[0]}', fs=18, fw=700, fill=C.G)
        else:
            s.label(dx + 178, 240, f'紫色路徑的最大邊權是 {TOP[0]}', fs=16, fw=600, fill=C.V)
    s.arrow(338, 137, 384, 137, sw=2, head=9)
    return s


def lower():
    """任取一棵包含 1-2 的生成樹，總權重都不會小於 10。"""
    e, f = (1, 2, 4), (2, 4, 2)
    t = [e, (1, 3, 2), (3, 4, 1), (3, 5, 4)]
    d = Dsu(POS)
    assert all([d.unite(a, b) for a, b, _ in t])
    d = Dsu(POS)
    for a, b, _ in t[1:]:
        d.unite(a, b)
    parts = d.groups()
    cross = [(u, v) for u, v in zip(PATHS[0], PATHS[0][1:]) if d.find(u) != d.find(v)]
    t2 = t[1:] + [f]
    cost, cost2 = (sum(w for *_, w in x) for x in (t, t2))
    assert sorted(map(sorted, parts)) == [[1, 3, 4, 5], [2]] and cross == [(4, 2)] and d.unite(*f[:2])
    assert (cost, cost2) == (11, 9) and cost2 >= TOTAL
    s = Scene('任取一棵包含 1-2 的生成樹 T，總權重 11。拿掉 1-2 之後分成兩群，MST 路徑上的邊 2-4 跨越兩群，接上之後是另一棵生成樹，總權重 9，不小於 8')
    w = 250
    data = [('包含 1-2 的生成樹 T', '總權重 11', t), ('拿掉 1-2，分成兩群', '剩下 11 - 4 = 7', t[1:]), ('接上跨越兩群的 2-4', '總權重 7 + 2 = 9', t2)]
    for k, (title, cap, tree) in enumerate(data):
        dx, pos = k * w, _small(k * w, 34, 0.56)
        s.label(dx + 114, 12, title, fs=15, fw=700)
        if k:
            for g0 in parts:
                two = len(g0) == 1
                s.zone([pos[v] for v in g0], 21, fill=C.OL if two else C.TL, stroke=C.OM if two else C.TM)
        g = s.graph(pos, EDGES, r=15, fs=15, edge='dim', wfs=15)
        for a, b, _ in tree:
            g.edge(a, b).style('ink')
        if k == 0:
            g.edge(1, 2).style('warm')
        elif k == 1:
            g.edge(1, 2).path.set(dash='4 4')
            g.edge(2, 4).path.set(dash='4 4')
            g.edge(2, 4).style('on')
        else:
            g.edge(2, 4).style('ok')
        s.label(dx + 114, 188, cap, fs=15, fw=600, fill=C.G if k == 2 else C.INK)
        if k:
            s.arrow(dx - 25, 103, dx + 4, 103, sw=1.8, head=8)
    return s


def run():
    """範例推演：先求 MST，再依輸入順序處理六條邊。"""
    s = Scene('範例的 MST 總權重 8。六條邊依輸入順序，MST 路徑上的最大邊權是 2、2、2、1、3、3，答案依序是 10、8、8、8、9、8')
    g = s.graph(POS, EDGES, r=22, fs=19, edge='idle', wfs=18)
    total = s.var(520, 28, 'total', '', w=64, h=38, fs=18, namew=70, style='idle')
    s.label(436, 106, '路徑的最大邊權', fs=15, fill=C.MUTED, anchor='start')
    top = s.mono(436, 132, '', fs=20, fw=700, anchor='start', fill=C.O)
    s.label(436, 170, '強制包含這條邊的總權重', fs=15, fill=C.MUTED, anchor='start')
    calc = s.mono(436, 196, '', fs=20, fw=700, anchor='start')
    x0, y0, w, gap = 92, 258, 88, 10
    cells, outs = [], []
    for k, (a, b, x) in enumerate(EDGES):
        cells.append(s.cell(x0 + k * (w + gap), y0, w, 36, f'{a}-{b}', 'plain', 18))
        outs.append(s.cell(x0 + k * (w + gap), y0 + 46, w, 36, '', 'idle', 19))
    s.label(x0 - 14, y0 + 18, '輸入的邊', fs=15, fill=C.MUTED, anchor='end')
    s.label(x0 - 14, y0 + 64, '輸出', fs=15, fill=C.MUTED, anchor='end')

    def base():
        for a, b, _ in EDGES:
            g.edge(a, b).style('dim')
        for a, b, _ in TREE:
            g.edge(a, b).style('ink')
        for v in POS:
            g[v].style('plain')

    s.step('線上的數字是邊權。每一條邊都要求出：規定生成樹必須包含它時，最小的總權重是多少。')
    base()
    total.set(TOTAL, style='ok')
    s.step('先用 Kruskal 求出一棵 MST，選入 3-4、1-3、2-4、4-5，總權重 `total` = 1 + 2 + 2 + 3 = 8。')
    total.set(TOTAL, style='plain')
    say = {
        0: '邊 1-2 不在 MST 中。MST 上 1 到 2 的路徑是 1-3-4-2，最大邊權 2，換邊之後是 10。',
        1: '邊 1-3 在 MST 中，MST 上 1 到 3 的路徑就是它自己，最大邊權 2。減去 2 再加上 2，答案等於 `total`。',
        2: '邊 2-4 也在 MST 中，路徑同樣是它自己，答案是 8。',
        3: '邊 3-4 也在 MST 中，權重 1，減去 1 再加上 1，答案是 8。',
        4: '邊 3-5 不在 MST 中。MST 上 3 到 5 的路徑是 3-4-5，權重 1 與 3，最大邊權 3，換邊之後是 9。',
        5: '邊 4-5 在 MST 中，答案是 8。六條邊都處理完畢，與範例輸出相同。',
    }
    for k, (a, b, x) in enumerate(EDGES):
        base()
        way = list(zip(PATHS[k], PATHS[k][1:]))
        if len(way) > 1:
            g.edge(a, b).style('warm')
            assert (a, b) not in {e[:2] for e in TREE}
        for u, v in way:
            g.edge(u, v).style('on')
        for v in (a, b):
            g[v].style('soft')
        for i, c in enumerate(cells):
            c.style('on' if i == k else 'pale' if i < k else 'plain')
            if i < k:
                outs[i].style('plain')
        top.set(text=TOP[k])
        ans = TOTAL - TOP[k] + x
        assert ans == OUT[k]
        calc.set(text=f'{TOTAL} - {TOP[k]} + {x} = {ans}')
        outs[k].text(ans).style('ok')
        s.step(say[k])
    return s


def table():
    """往上 8 條邊由前後兩段各 4 條邊組成，最大邊權取較大者。"""
    ws = [7, 1, 9, 4, 5, 2, 6, 3]
    near, far = max(ws[4:]), max(ws[:4])
    assert (near, far, max(ws)) == (6, 9, 9)
    s = Scene('自訂的例子，左端靠近根。從 v 往上 4 條邊到 u，最大邊權 6；從 u 再往上 4 條邊到 t，最大邊權 9；合起來是往上 8 條邊，最大邊權 9')
    x0, gap, y, r = 36, 80, 96, 17
    pos = {i: (x0 + gap * i, y) for i in range(9)}
    g = s.graph(pos, [(i, i + 1, w) for i, w in enumerate(ws)], r=r, fs=17, edge='ink', wfs=17, names={i: {0: 't', 4: 'u', 8: 'v'}.get(i, '') for i in pos})
    for i in (0, 4, 8):
        g[i].style('soft')
    for i in range(8):
        g.edge(i, i + 1).style('teal' if i < 4 else 'on')
    s.brace(pos[4][0] + 6, pos[8][0] - 6, y - 32, f'upMax[2][v] = {near}', down=False, color=C.V, fs=17, mono=True)
    s.brace(pos[0][0] + 6, pos[4][0] - 6, y - 32, f'upMax[2][u] = {far}', down=False, color=C.T, fs=17, mono=True)
    s.brace(pos[0][0] + 6, pos[8][0] - 6, y + 32, f'upMax[3][v] = max({near}, {far}) = {max(ws)}', down=True, color=C.INK, fs=17, mono=True)
    return s


# 自訂的樹：節點 v 的 (父節點, 連到父節點的邊權)
_PAR = {2: (1, 3), 3: (2, 6), 4: (3, 7), 5: (4, 5), 6: (5, 1), 7: (6, 2), 8: (7, 3), 9: (8, 4), 10: (3, 9), 11: (10, 6), 12: (11, 8)}


def climb():
    """自訂的樹橫著畫：左端是根。pathMax 每往上跳一次，就把那一段的最大邊權併入 Max。"""
    n, log = 12, 4
    up, big, dep = [[0] * (n + 1) for _ in range(log)], [[0] * (n + 1) for _ in range(log)], [0] * (n + 1)
    for v, (p, w) in _PAR.items():
        up[0][v], big[0][v], dep[v] = p, w, dep[p] + 1
    for j in range(1, log):
        for v in range(1, n + 1):
            up[j][v] = up[j - 1][up[j - 1][v]]
            big[j][v] = max(big[j - 1][v], big[j - 1][up[j - 1][v]])
    a, b, Max = 9, 12, 0
    tree = [(p, v, w) for v, (p, w) in _PAR.items()]
    way = _path(tree, a, b)
    real = max(w for p, v, w in tree if p in way and v in way)
    s = Scene('自訂的樹橫著畫，求節點 9 到節點 12 的路徑最大邊權。節點 9 先跳 1 層與 2 層到同一層，兩點再一起跳 2 層，最後各走一條邊到達 LCA 節點 3，最大邊權是 9')
    x0, gap, ya, yb, r = 40, 76, 92, 196, 17
    mid = (ya + yb) / 2
    pos = {v: (x0 + gap * dep[v], mid if v <= 3 else ya if v <= 9 else yb) for v in range(1, n + 1)}
    g = s.graph(pos, tree, r=r, fs=15, edge='idle', wfs=16)
    for d in range(max(dep) + 1):
        s.mono(x0 + gap * d, 292, d, fs=14, fill=C.MUTED)
    s.label(x0 + gap * 8 + 26, 292, '深度', fs=14, fill=C.MUTED, anchor='start')
    pa, pb = s.pointer(pos[a][0], ya + r + 6, 'a', up=True), s.pointer(pos[b][0], yb - r - 6, 'b', up=False)
    box = s.var(x0 + gap * 6 + 70, 208, 'Max', 0, w=60, h=38, fs=18, namew=52)
    arcs, done = [], []

    def arc(v, u, k, color, text):
        """由 v 往左跳到 u 的弧線，k = -1 畫在上方、1 畫在下方。"""
        (x1, y1), (x2, y2) = pos[v], pos[u]
        y1, y2 = y1 + k * (r + 3), y2 + k * (r + 3)
        cy = (min(y1, y2) if k < 0 else max(y1, y2)) + k * (30 + 5 * (x1 - x2) / gap)
        arcs.append(s.path(f'M{x1} {y1} Q{(x1 + x2) / 2} {cy} {x2} {y2}', stroke=color, sw=2.2))
        dx = 0 if y1 == y2 else -20  # 兩端不等高時弧線的最高點偏右，標籤往左移開
        arcs.append(s.label((x1 + x2) / 2 + dx, (y1 + 2 * cy + y2) / 4 + (-11 if k < 0 else 19), text, fs=15, fill=color, fw=600))

    def clear():
        for x in arcs:
            x.hide()
        arcs.clear()
        for e in done:
            g.edge(*e).style('ok')

    def cover(v, u, style):
        """把 v 往上到 u 的邊塗色。"""
        while v != u:
            g.edge(up[0][v], v).style(style)
            done.append((up[0][v], v))
            v = up[0][v]

    def paint(look=()):
        for v in pos:
            g[v].style('on' if v in (a, b) else 'warm' if v in look else 'plain')
        pa.move(pos[a][0], ya + r + 6)
        pb.move(pos[b][0], yb - r - 6)

    paint()
    s.step(f'自訂例子：左端是根，線上是邊權。求節點 {a} 到節點 {b} 的路徑最大邊權，兩點的深度是 {dep[a]} 與 {dep[b]}。`Max` 從 0 開始。')
    diff = dep[a] - dep[b]
    assert diff == 3
    for j in range(log):
        if diff >> j & 1:
            old, seg = a, big[j][a]
            keep = Max
            Max, a = max(Max, seg), up[j][a]
            clear()
            cover(old, a, 'on')
            arc(old, a, -1, C.V, f'{1 << j} 層，最大 {seg}')
            paint()
            box.set(Max, style='on' if Max > keep else 'plain')
            s.step({0: f'先調整到同一層。深度差 3 的二進位是 11，先往上跳 1 層，經過的邊權 {seg} 併入 `Max`。',
                    1: f'再往上跳 2 層，這一段的最大邊權是 {seg}，`Max` 仍是 {Max}。現在兩點同一層，而且不是同一個節點。'}[j])
    assert dep[a] == dep[b] and a != b
    for j in reversed(range(log)):
        u, w, k = up[j][a], up[j][b], 1 << j
        if u == w == 0:
            continue
        clear()
        box.set(Max, style='plain')
        if u != w:
            x, y = big[j][a], big[j][b]
            arc(a, u, -1, C.V, f'{k} 層，最大 {x}')
            arc(b, w, 1, C.V, f'{k} 層，最大 {y}')
            cover(a, u, 'on')
            cover(b, w, 'on')
            Max, a, b = max(Max, x, y), u, w
            paint()
            box.set(Max, style='on')
            s.step(f'嘗試 {k} 層：到達 {u} 與 {w}，兩者不同，代表仍在 LCA 的下方。兩點一起跳，兩段的最大邊權 {x} 與 {y} 都併入 `Max`。')
        else:
            arc(a, u, -1, C.R, f'{k} 層')
            arc(b, w, 1, C.R, f'{k} 層')
            paint(look=(u,))
            s.step({4: '接著兩點一起往上，層數由大到小嘗試。8 層超出根，4 層都到達節點 2，兩者相同，可能跳過頭，所以不跳。',
                    1: f'嘗試 {k} 層：都到達節點 {u}，兩者相同，不跳。所有層數都嘗試完，兩點停在 LCA 的正下方。'}[k])
    clear()
    c, x, y = up[0][a], big[0][a], big[0][b]
    assert c == up[0][b] == 3
    cover(a, c, 'on')
    cover(b, c, 'on')
    Max = max(Max, x, y)
    assert Max == real == 9
    paint()
    g[c].style('okfill')
    box.set(Max, style='ok')
    s.step(f'最後各走一條邊到達 LCA 節點 {c}，邊權 {x} 與 {y} 併入 `Max`。路徑上的每條邊都算過，最大邊權是 {Max}。')
    return s
