"""3232 Tournament Graph Distribution：SCC 排成唯一的順序，依第一個 SCC 的大小分類，強連通競賽圖以總數扣除。"""
from collections import Counter
from itertools import combinations, product
from math import comb

from viz import C, Scene, sub, sup


def _tours(n):
    """n 個點的全部競賽圖，每張是有向邊的集合。"""
    pairs = list(combinations(range(1, n + 1), 2))
    for bits in product((0, 1), repeat=len(pairs)):
        yield {(a, b) if t else (b, a) for (a, b), t in zip(pairs, bits)}


def _sccs(n, es):
    """依先後順序列出 SCC：排在前面的指向排在後面的。"""
    to = {v: 1 << v for v in range(1, n + 1)}
    for a, b in es:
        to[a] |= 1 << b
    while True:
        new = {v: m for v, m in to.items()}
        for v in to:
            for u in to:
                if new[v] >> u & 1:
                    new[v] |= new[u]
        if new == to:
            break
        to = new
    comps = {}
    for v, m in to.items():
        comps.setdefault(m, []).append(v)
    out = [c for _, c in sorted(comps.items(), key=lambda t: -bin(t[0]).count('1'))]
    for i, x in enumerate(out):
        for y in out[i + 1:]:
            assert all((a, b) in es for a in x for b in y)
    return out


def _solve(n):
    """與程式相同的順序，另外記下每一次 (m, j) 的內容。"""
    dp, T, log = [[0] * (n + 1) for _ in range(n + 1)], {}, []
    total, pw = 1, 1
    for m in range(1, n + 1):
        total, pw = total * pw, pw * 2
        T[m] = total
        for j in range(1, m):
            w = comb(m, j) * dp[j][1]
            add = {}
            for k in range(2, m - j + 2):
                add[k] = w * dp[m - j][k - 1]
                dp[m][k] += add[k]
            log.append((m, j, w, add, {k: dp[m][k] for k in range(2, m + 1)}))
        dp[m][1] = total - sum(dp[m][2:])
        log.append((m, 0, None, None, dp[m][1]))
    return dp, T, log


DP, T, LOG = _solve(5)
BRUTE = {n: Counter(len(_sccs(n, es)) for es in _tours(n)) for n in range(1, 6)}
for _n in BRUTE:
    assert [BRUTE[_n][k] for k in range(1, _n + 1)] == DP[_n][1:_n + 1] and sum(BRUTE[_n].values()) == T[_n] == 2 ** (_n * (_n - 1) // 2)
assert DP[3][1:4] == [2, 0, 6]


def eight():
    """3 個點的全部 8 張競賽圖，依 SCC 的個數分組。"""
    s = Scene('3 個點的全部 8 張競賽圖：1 個 SCC 的有 2 張，2 個 SCC 的有 0 張，3 個 SCC 的有 6 張')
    groups = {1: [], 2: [], 3: []}
    for es in _tours(3):
        groups[len(_sccs(3, es))].append(es)
    assert [len(groups[k]) for k in (1, 2, 3)] == [2, 0, 6]
    X, W, H = {1: 0, 2: 150, 3: 270}, {1: 140, 2: 110, 3: 440}, 292
    P = {1: (50, 16), 2: (16, 76), 3: (84, 76)}
    for k in (1, 2, 3):
        col = (C.V, C.MUTED, C.INK)[k - 1]
        s.rect(X[k], 28, W[k], H, fill=C.VL if k == 1 else C.PAPER, stroke=C.VM if k == 1 else C.LINE2, sw=1.4, rx=10)
        s.label(X[k] + W[k] / 2, 12, f'{k} 個 SCC', fs=16, fill=col, fw=700)
        s.label(X[k] + W[k] / 2, 28 + H + 18, f'{len(groups[k])} 張', fs=17, fill=C.G, fw=700)
        cols = 1 if k == 1 else 3
        gs = groups[k]
        if k == 1:
            gs = sorted(gs, key=lambda e: (1, 2) not in e)
        else:
            gs = sorted(gs, key=lambda e: _sccs(3, e))
        for i, es in enumerate(gs):
            x = X[k] + (20 if k == 1 else 20 + (i % cols) * 142)
            y = 44 + (i // cols) * 140
            pos = {v: (x + p[0], y + p[1]) for v, p in P.items()}
            g = s.graph(pos, sorted(es), directed=True, r=15, fs=15, edge='on' if k == 1 else 'ink', head=8)
            for v in g:
                g[v].style('pale' if k == 1 else 'plain')
            if k == 1:
                txt = '1 → 2 → 3 → 1' if (1, 2) in es else '1 → 3 → 2 → 1'
                a = [int(c) for c in txt.split(' → ')]
                assert all(e in es for e in zip(a, a[1:]))
            else:
                o = [c[0] for c in _sccs(3, es)]
                txt = ' → '.join(map(str, o))
            s.mono(x + 50, y + 112, txt, fs=14, fill=col, fw=700)
    s.label(X[2] + W[2] / 2, 28 + H / 2, '沒有', fs=15, fill=C.MUTED)
    s.label(355, 28 + H + 48, f'2 + 0 + 6 = 8 = 2{sup(3)}', fs=17, fill=C.G, fw=700)
    return s


def _blob(s, x, y, w, h, name, fill, stroke, col):
    s.rect(x, y, w, h, fill=fill, stroke=stroke, sw=1.8, rx=16)
    s.label(x + w / 2, y + h + 14, name, fs=15, fill=col, fw=700)


def oneway():
    """兩個 SCC 之間不能有兩個方向，幾個 SCC 也不能指成一圈，所以能排成一列。"""
    s = Scene('左圖兩個 SCC 之間有兩個方向的邊，中圖三個 SCC 指成一圈，都會合併成一個 SCC；右圖三個 SCC 排成一列')
    for x, t, ok in ((95, '兩個方向都有', False), (335, '指成一圈', False), (590, '全部由前指向後', True)):
        s.label(x, 8, t, fs=16, fill=C.G if ok else C.R, fw=700)
    # 左：X、Y 之間有兩個方向
    _blob(s, 0, 40, 70, 116, 'X', C.VL, C.VM, C.V)
    _blob(s, 120, 40, 70, 116, 'Y', C.TL, C.TM, C.T)
    pos = {'a': (35, 68), 'b': (35, 128), 'c': (155, 68), 'd': (155, 128)}
    s.graph(pos, [('a', 'c'), ('d', 'b')], directed=True, r=11, edge='bad', names={k: '' for k in pos}, head=9)
    for p, q in (('b', 'a'), ('c', 'd')):
        x, y1, y2 = pos[p][0], pos[p][1], pos[q][1]
        k = 1 if y2 > y1 else -1
        s.arrow(x, y1 + k * 13, x, y2 - k * 13, stroke=C.INK3, sw=1.8, dash='4 4')
    # 中：三個 SCC 指成一圈
    tri = {'X': (335, 60), 'Y': (394, 138), 'Z': (276, 138)}
    st = {'X': (C.VL, C.VM, C.V), 'Y': (C.TL, C.TM, C.T), 'Z': (C.OL, C.OM, C.O)}
    g = s.graph(tri, [('X', 'Y'), ('Y', 'Z'), ('Z', 'X')], directed=True, r=21, fs=16, edge='bad', head=11)
    for v in g:
        g[v].style({'X': 'pale', 'Y': 'teal', 'Z': 'warm'}[v])
    # 右：排成一列
    row = {'X': (490, 108), 'Y': (590, 108), 'Z': (690, 108)}
    g = s.graph(row, [('X', 'Y'), ('Y', 'Z'), ('X', 'Z')], directed=True, r=21, fs=16, edge='ok', head=11, bend={('X', 'Z'): 62})
    for v in g:
        g[v].style({'X': 'pale', 'Y': 'teal', 'Z': 'warm'}[v])
    y = 196
    s.label(95, y, '繞得回來，X 與 Y 要合併', fs=14, fill=C.R, fw=600)
    s.label(335, y, '繞得回來，三個要合併', fs=14, fill=C.R, fw=600)
    s.label(590, y, '離開 X 就回不去', fs=14, fill=C.G, fw=600)
    for x in (215, 455):
        s.line(x, 24, x, 204, stroke=C.LINE, sw=1.2)
    return s


EX = [(2, 1), (2, 3), (2, 4), (2, 5), (1, 3), (3, 5), (5, 1), (1, 4), (3, 4), (5, 4)]


def order():
    """5 個點的競賽圖，整理成 C1、C2、C3 由前往後。"""
    comps = _sccs(5, set(EX))
    assert comps == [[2], [1, 3, 5], [4]] and len(EX) == comb(5, 2)
    s = Scene('5 個點、10 條邊的競賽圖，整理後 C1 = {2}、C2 = {1, 3, 5}、C3 = {4}，不同 SCC 之間的邊都由前往後')
    s.label(120, 6, '原本的圖', fs=16, fw=700)
    s.label(500, 6, '把 SCC 由前往後排', fs=16, fw=700)
    pos = {1: (120, 44), 2: (206, 108), 3: (173, 206), 4: (67, 206), 5: (34, 108)}
    inside = {(1, 3), (3, 5), (5, 1)}
    g = s.graph(pos, EX, directed=True, r=18, fs=17, edge='idle', head=8)
    for a, b in EX:
        g.edge(a, b).style('on' if (a, b) in inside else 'ink')
    for v in g:
        g[v].style({2: 'warm', 4: 'teal'}.get(v, 'pale'))
    # 右側：三個外框
    y = 124
    F = {1: (290, 62), 2: (404, 152), 3: (608, 62)}
    names = {1: f'C{sub(1)}', 2: f'C{sub(2)}', 3: f'C{sub(3)}'}
    cc = {1: (C.OL, C.OM, C.O), 2: (C.VL, C.VM, C.V), 3: (C.TL, C.TM, C.T)}
    for k, (x, w) in F.items():
        h = 128 if k == 2 else 62
        s.rect(x, y - h / 2, w, h, fill=cc[k][0], stroke=cc[k][1], sw=1.8, rx=14)
        s.mono(x + w / 2, y + 88, names[k], fs=17, fill=cc[k][2], fw=700)
    g2 = s.graph({2: (321, y), 1: (480, y - 40), 3: (524, y + 34), 5: (436, y + 34), 4: (639, y)}, sorted(inside), directed=True, r=18, fs=17, edge='on', head=8)
    for v in g2:
        g2[v].style({2: 'warm', 4: 'teal'}.get(v, 'pale'))
    n12, n23, n13 = (sum((a, b) in EX for a in comps[i] for b in comps[j]) for i, j in ((0, 1), (1, 2), (0, 2)))
    assert (n12, n23, n13) == (3, 3, 1) and 3 + n12 + n23 + n13 == 10
    s.arrow(358, y, 398, y, stroke=C.INK3, sw=5, head=13)
    s.arrow(562, y, 602, y, stroke=C.INK3, sw=5, head=13)
    s.arrow(322, y - 36, 638, y - 36, stroke=C.INK3, sw=2.6, bend=66, head=11)
    s.label(378, y - 20, f'{n12} 條', fs=14, fill=C.INK3, fw=600)
    s.label(582, y - 20, f'{n23} 條', fs=14, fill=C.INK3, fw=600)
    s.label(480, y - 84, f'{n13} 條', fs=14, fill=C.INK3, fw=600)
    return s


def _dots(s, x, y, n, st, r=9, d=24):
    """一個外框裝 n 個點，回傳右端的 x。"""
    fill, line, dot = {'on': (C.VL, C.VM, C.V), 'teal': (C.TL, C.TM, C.T)}[st]
    w = n * d + 14
    s.rect(x, y - 19, w, 38, fill=fill, stroke=line, sw=1.6, rx=12)
    for i in range(n):
        s.circle(x + 7 + d * (i + .5), y, r, fill=dot, stroke='none', sw=0)
    return x + w


def split():
    """5 個點、3 個 SCC 的競賽圖，依第一個 SCC 的大小分成三種。"""
    m, k = 5, 3
    s = Scene('5 個點、3 個 SCC 的競賽圖依第一個 SCC 的大小 j 分類：j = 1 有 80 張，j = 2 有 0 張，j = 3 有 40 張，合計 120 張')
    by = Counter(len(_sccs(m, es)[0]) for es in _tours(m) if len(_sccs(m, es)) == k)
    X = (292, 408, 536, 664)
    s.label(20, 10, '第一個 SCC', fs=14, fill=C.V, anchor='start', fw=700)
    s.label(118, 10, '其餘的點', fs=14, fill=C.T, anchor='start', fw=700)
    for x, t1, col in zip(X, ('選出 j 個點', '內部強連通', '其餘分成 2 個 SCC', '張數'), (C.INK, C.V, C.T, C.G)):
        s.label(x, 10, t1, fs=14, fill=col, fw=700)
    tot = 0
    for r, j in enumerate((1, 2, 3)):
        y = 58 + r * 76
        a, b, c = comb(m, j), DP[j][1], DP[m - j][k - 1]
        x = _dots(s, 0, y, j, 'on')
        s.arrow(x + 4, y, x + 30, y, stroke=C.INK3, sw=4, head=11)
        _dots(s, x + 34, y, m - j, 'teal')
        zero = b == 0
        for x, v, t, st in zip(X, (a, b, c), (f'C({m}, {j})', f'S({j})', f'dp[{m - j}][{k - 1}]'), ('plain', 'bad' if zero else 'pale', 'teal')):
            s.cell(x - 32, y - 19, 64, 38, v, st, fs=18)
            s.mono(x, y + 33, t, fs=13, fill=C.INK3)
        s.cell(X[3] - 32, y - 19, 64, 38, a * b * c, 'dim' if zero else 'ok', fs=18)
        s.mono(X[3], y + 33, f'j = {j}', fs=13, fill=C.INK3)
        for x, t in zip(X, '××='):
            s.mono(x + (X[X.index(x) + 1] - x) / 2, y, t, fs=18, fill=C.INK3)
        assert by[j] == a * b * c
        tot += a * b * c
    assert tot == DP[m][k] == sum(by.values()) == 120
    s.line(0, 268, 700, 268, stroke=C.LINE, sw=1.2)
    s.mono(X[3] + 32, 290, f'dp[5][3] = 80 + 0 + 40 = {tot}', fs=17, fill=C.G, fw=700, anchor='end')
    return s


def run():
    """由 1 個點推到 4 個點：來源列往右移一格乘上 w，再用總數扣出 S(m)。"""
    s = Scene('dp 表由第 1 列填到第 4 列：每一列先由前面的列往右移一格相加，再用總數扣出 S(m)，第 3 列就是範例答案 2、0、6')
    n, cw, ch, gap, gy = 4, 58, 40, 8, 16
    s.label(46 + 2 * cw + 1.5 * gap, 2, 'SCC 的個數 k', fs=14, fill=C.MUTED, fw=600)
    t = s.table(0, 14, [[''] * n for _ in range(n)], w=cw, h=ch, gap=gap, gapy=gy, rows=[f'm = {m}' for m in range(1, n + 1)], cols=[f'{k}' for k in range(1, n + 1)], style='ghost', fs=18)
    for m in range(1, n + 1):
        for k in range(1, n + 1):
            t[m, k].style('idle' if k <= m else 'ghost')
            if k > m:
                t[m, k].hide()
    tx = t.right + 40
    s.label(tx + 34, t.y - 14, '總數 T(m)', fs=14, fill=C.MUTED, fw=600)
    tot = {}
    for m in range(1, n + 1):
        tot[m] = s.cell(tx, t[m, 1].y, 68, ch, T[m], 'soft', fs=18)
    expr = s.mono(t.x, t.bottom + 30, '', fs=17, fill=C.INK, anchor='start', fw=700)
    # 右側的說明圖：每一個 (m, j) 一組
    px, top = tx + 116, t.y + 6
    pan = {}
    for m, j, w, add, _ in LOG:
        if j == 0 or m > n:
            continue
        g = s.g(px, top, op=1)
        g.label(0, 0, '第一個 SCC', fs=14, fill=C.V, anchor='start', fw=700)
        x = _dots(g, 0, 36, j, 'on')
        g.arrow(x + 4, 36, x + 30, 36, stroke=C.INK3, sw=4, head=11)
        x2 = _dots(g, x + 34, 36, m - j, 'teal')
        g.label(max(x + 34, 84), 0, '其餘的點', fs=14, fill=C.T, anchor='start', fw=700)
        g.mono(0, 84, f'w = C({m}, {j}) × S({j})', fs=16, anchor='start', fw=600)
        g.mono(0, 110, f'  = {comb(m, j)} × {DP[j][1]} = {w}', fs=16, fill=C.R if w == 0 else C.O, anchor='start', fw=700)
        g.label(0, 146, f'第 {m - j} 列往右移一格，乘上 {w}' if w else f'S({j}) = 0，沒有這樣的圖', fs=15, fill=C.INK3 if w else C.R, anchor='start', fw=600)
        g.hide()
        pan[m, j] = g
    two = s.g(px, top, op=1)
    two.label(0, 0, '兩個點只有一條邊', fs=15, fill=C.INK3, anchor='start', fw=600)
    for q, (a, b) in enumerate(((1, 2), (2, 1))):
        two.graph({1: (18, 40 + q * 50), 2: (118, 40 + q * 50)}, [(a, b)], directed=True, r=16, fs=16, edge='ink')
    two.label(0, 134, '走過去就回不來', fs=15, fill=C.R, anchor='start', fw=600)
    two.hide()
    three = s.g(px, top, op=1)
    three.label(0, 0, '兩張三角形環', fs=15, fill=C.V, anchor='start', fw=700)
    for q, es in enumerate(([(1, 2), (2, 3), (3, 1)], [(1, 3), (3, 2), (2, 1)])):
        assert len(_sccs(3, set(es))) == 1
        o = q * 116
        three.graph({1: (50 + o, 38), 2: (16 + o, 98), 3: (84 + o, 98)}, es, directed=True, r=15, fs=15, edge='on', style='pale', head=8)
    three.hide()
    s.step('第 m 列是 m 個點的競賽圖，依 SCC 的個數 k 分開計數，k = 1 那一格就是 S(m)。每一列的合計等於右邊的總數 T(m)。')
    cap = {
        (1, 0): '一個點本身就是一個 SCC，S(1) = 1。',
        (2, 1): '第一個 SCC 取 1 個點，其餘 1 個點看第 1 列。前面多了一個 SCC，所以往右移一格，再乘上 2，`dp[2][2]` = 2。',
        (2, 0): '總數 2 全部被 k = 2 用掉，S(2) = 2 - 2 = 0。兩個點之間只有一條單向的邊，不可能互相抵達。',
        (3, 1): '3 個點，第一個 SCC 取 1 個點。第 2 列的 0、2 往右移一格、乘上 3，變成 0、6。',
        (3, 2): '第一個 SCC 取 2 個點時，S(2) = 0，乘起來是 0，`dp[3][2]` 不變。',
        (3, 0): '總數 8 扣掉 0 與 6，剩下 S(3) = 2，就是兩個方向相反的三角形環。第 3 列填完。',
        (4, 1): '4 個點，第一個 SCC 取 1 個點。第 3 列的 2、0、6 往右移一格、乘上 4，變成 8、0、24。',
        (4, 2): '第一個 SCC 取 2 個點，S(2) = 0，仍然加上 0。',
        (4, 3): '第一個 SCC 取 3 個點，w = 4 × 2 = 8。第 1 列的 1 往右移一格、乘上 8，加進 `dp[4][2]`：8 + 8 = 16。',
        (4, 0): '總數 64 扣掉 16、0、24，剩下 S(4) = 24。',
    }
    prev, arrows = None, []
    for m, j, w, add, now in LOG:
        if m > n:
            break
        if prev:
            prev.hide()
            prev = None
        for a in arrows:
            a.hide()
        arrows = []
        for i in range(1, m + 1):
            for k in range(1, i + 1):
                if t[i, k].t is not None and (i < m or k > 1 and j != 1):
                    t[i, k].style('plain')
        for c in tot.values():
            c.style('soft')
        if j:
            prev = pan[m, j].show()
            for k in add:
                t[m - j, k - 1].style('teal')
            expr.set(text='')
            s.phase(700)
            for k, v in add.items():
                arrows.append(t.arrow((m - j, k - 1), (m, k), stroke=C.V if w else C.LINE2, sw=2.2, inset=.42, op=1))
                t[m, k].text(now[k])
                t[m, k].style('on' if w else 'soft')
        else:
            if m == 2:
                prev = two.show()
            elif m == 3:
                prev = three.show()
            tot[m].style('warm')
            rest = [DP[m][k] for k in range(2, m + 1)]
            assert T[m] - sum(rest) == now
            expr.set(text=f'S({m}) = {T[m]}' + ''.join(f' - {v}' for v in rest) + (f' = {now}' if rest else ''))
            s.phase(600)
            t[m, 1].text(now)
            t[m, 1].style('ok')
        s.step(cap[m, j])
    tot[n].style('soft')
    expr.set(text='n = 3 的輸出：2、0、6', fill=C.G)
    t[4, 1].style('plain')
    for k in (1, 2, 3):
        t[3, k].style('okfill')
    s.step('範例 n = 3 的答案就是第 3 列：2、0、6。求 n 個點的答案時，填到第 n 列再輸出這一整列。')
    return s
