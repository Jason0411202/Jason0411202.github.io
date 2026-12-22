from itertools import product

from viz import *

X, M = [2, 0, 2], 5


def _table(x, m):
    """rows[i][v]：第 i 個位置（從 1 開始）填 v 的填法數，第 0 格與第 m + 1 格固定為 0，與 AC 程式相同。"""
    rows = [None]
    for i, known in enumerate(x):
        row = [0] * (m + 2)
        for v in range(1, m + 1):
            if known and known != v:
                continue
            row[v] = sum(rows[-1][v - 1:v + 2]) if i else 1
        rows.append(row)
    return rows


def _arrays(x, m):
    """直接列出所有符合描述的陣列，用來核對。"""
    return [a for a in product(range(1, m + 1), repeat=len(x))
            if all(abs(p - q) <= 1 for p, q in zip(a, a[1:])) and all(k in (0, v) for k, v in zip(x, a))]


class _Dots:
    """點陣：每一行是一個位置，每一列是一個值，值越大越高。d[i, v] 是第 i 個位置填 v 的格子。"""

    def __init__(self, s, n, lo, hi, dx, dy, w=52, h=38, x=0, y=0):
        self.s, self.dx, self.dy, self.lo, self.hi, self.x, self.y = s, dx, dy, lo, hi, x, y
        self.lines = s.g(0, 0)
        self.c = {(i, v): s.cell(x + (i - 1) * dx, y + (hi - v) * dy, w, h, '', 'plain', 19, 9)
                  for i in range(1, n + 1) for v in range(lo, hi + 1)}
        self.names = {v: s.label(x - 16, self.c[1, v].cy, f'值 {v}', fs=14, fill=C.MUTED, anchor='end') for v in range(lo, hi + 1)}
        self.bottom = y + (hi - lo) * dy + h

    def __getitem__(self, iv):
        return self.c[iv]

    def link(self, i, u, v, **kw):
        """由第 i 個位置的值 u 連到下一個位置的值 v 的箭頭。"""
        p, q = self.c[i, u], self.c[i + 1, v]
        return Node.arrow(self.lines, p.x + p.w + 3, p.cy, q.x - 4, q.cy, **kw)


def merge():
    """三種不同的前段走到同一點之後，下一個位置的選擇完全相同。"""
    m, at = 5, (3, 2)
    pre = [((4, 3, 2), C.V), ((3, 2, 2), C.T), ((1, 1, 2), C.O)]
    s = Scene('前三個位置依序填 4 3 2、3 2 2、1 1 2 的三種填法都走到第 3 個位置的 2，第 4 個位置都只能填 1、2、3，不能填 4 與 5')
    dx, dy, r = 150, 52, 7
    X_, Y_ = lambda i: (i - 1) * dx, lambda v: (m - v) * dy
    for v in range(1, m + 1):
        s.line(-18, Y_(v), 3 * dx + 18, Y_(v), stroke=C.PAPER3, sw=1.2)
        s.label(-34, Y_(v), f'值 {v}', fs=14, fill=C.MUTED, anchor='end')
    for i in range(1, 5):
        s.label(X_(i), Y_(1) + 34, f'第 {i} 個位置', fs=14, fill=C.MUTED)
    for v in range(1, m + 1):
        ok = abs(v - at[1]) <= 1
        a = math.atan2(Y_(v) - Y_(at[1]), dx)
        if ok:
            s.arrow(X_(3) + 17 * math.cos(a), Y_(2) + 17 * math.sin(a), X_(4) - 14 * math.cos(a), Y_(v) - 14 * math.sin(a), stroke=C.G, sw=2.8, head=10)
        s.circle(X_(4), Y_(v), r, fill=C.G if ok else C.PAPER2, stroke=C.G if ok else C.LINE2, sw=1.6)
    for a, color in pre:
        assert a[-1] == at[1] and all(abs(p - q) <= 1 for p, q in zip(a, a[1:]))
        s.path('M' + ' L'.join(f'{X_(i)} {Y_(v)}' for i, v in enumerate(a, 1)), stroke=color, sw=3, join='round', cap='round')
        for i, v in enumerate(a[:-1], 1):
            s.circle(X_(i), Y_(v), r, fill=color, stroke=C.WHITE, sw=1.6)
    s.circle(X_(3), Y_(2), 11, fill=C.INK, stroke=C.WHITE, sw=2)
    s.label(X_(3), Y_(2) - 34, f'{len(pre)} 種填法', fs=15, fw=700)
    s.label(X_(4) + 20, Y_(2), '可以填', fs=15, fill=C.G, anchor='start', fw=600)
    s.label(X_(4) + 20, (Y_(5) + Y_(4)) / 2, '相差超過 1', fs=15, fill=C.MUTED, anchor='start')
    return s


def run():
    """範例：位置由左往右，每一格由前一個位置高度相差不超過 1 的格子相加。"""
    n = len(X)
    dp = _table(X, M)
    ways = _arrays(X, M)
    assert sum(dp[n]) == len(ways) == 3 and ways == [(2, 1, 2), (2, 2, 2), (2, 3, 2)]
    s = Scene('範例 2 0 2：第 1 個位置填 2 有 1 種；第 2 個位置填 1、2、3 各有 1 種；第 3 個位置填 2，由前一個位置的 1、2、3 相加得到 3 種')
    d = _Dots(s, n, 1, M, dx=200, dy=54)
    for i in range(1, n + 1):
        s.label(d[i, M].cx, -40, f'第 {i} 個位置', fs=15, fw=600)
        s.label(d[i, M].cx, -20, f'已知是 {X[i - 1]}' if X[i - 1] else '未知', fs=14, fill=C.MUTED)
    eq = s.label(d[2, 1].cx, d.bottom + 28, '', fs=17, fw=600)

    def free(i, v):
        return X[i - 1] in (0, v)

    def base(i, v):
        d[i, v].style('plain' if free(i, v) else 'dim')

    for i in range(1, n + 1):
        for v in range(1, M + 1):
            base(i, v)
            if not free(i, v):
                d[i, v].text(0)
    s.step('每一行是一個位置，越上面的格子代表值越大，格子裡要寫填法數。第 1 與第 3 個位置已知是 2，灰色的值不能填，填法數是 0。')
    d[1, 2].text(1).style('okfill')
    s.step('第 1 個位置只能填 2，有 1 種填法。')
    base(1, 2)

    def one(i, v, cap):
        src = [u for u in (v - 1, v, v + 1) if 1 <= u <= M]
        ar = [d.link(i - 1, u, v, stroke=C.V, sw=2.4) for u in src]
        for u in src:
            d[i - 1, u].style('soft')
        d[i, v].style('on').text('?')
        eq.set(text='')
        s.phase(900)
        assert sum(dp[i - 1][u] for u in src) == dp[i][v]
        d[i, v].text(dp[i][v]).style('okfill')
        eq.set(text=' + '.join(str(dp[i - 1][u]) for u in src) + f' = {dp[i][v]}')
        s.step(cap)
        for a in ar:
            a.hide()
        for u in src:
            base(i - 1, u)
        base(i, v)

    one(2, 1, '第 2 個位置填 1：前一個位置與它最多相差 1，只能是 1 或 2。把這兩格的填法數相加，0 + 1 = 1 種。')
    one(2, 2, '第 2 個位置填 2：前一個位置可以是 1、2、3，只有填 2 的格子有 1 種，合計 1 種。')
    one(2, 3, '第 2 個位置填 3：前一個位置可以是 2、3、4，同樣只有填 2 的格子有 1 種，合計 1 種。')
    pairs = [(u, v) for v in (4, 5) for u in (v - 1, v, v + 1) if u <= M]
    ar = [d.link(1, u, v, stroke=C.V, sw=2) for u, v in pairs]
    for u in {u for u, _ in pairs}:
        assert dp[1][u] == 0
        d[1, u].style('soft')
    for v in (4, 5):
        assert dp[2][v] == 0
        d[2, v].style('on').text('?')
    eq.set(text='')
    s.phase(900)
    for v in (4, 5):
        d[2, v].text(0).style('okfill')
    s.step('第 2 個位置填 4 或 5：前一個位置至少要填 3，紫色的三格都是 0，所以也都是 0 種。')
    for a in ar:
        a.hide()
    for u in (3, 4, 5):
        base(1, u)
    for v in (4, 5):
        base(2, v)
    one(3, 2, '第 3 個位置已知是 2，只計算這一格：前一個位置可以是 1、2、3，三格各有 1 種，合計 3 種。')
    eq.set(text='')
    for i in range(1, n + 1):
        for v in range(1, M + 1):
            d[i, v].style('dim' if not dp[i][v] else 'plain')
    for a, color in zip(ways, (C.O, C.V, C.T)):
        for i in range(1, n):
            d.link(i, a[i - 1], a[i], stroke=color, sw=3)
        d[2, a[1]].style({C.O: 'warm', C.V: 'soft', C.T: 'teal'}[color])
    d[3, 2].style('okfill')
    s.step('最後一個位置的填法數總和是 3，就是答案。橙色的走法是 [2,1,2]，紫色是 [2,2,2]，青色是 [2,3,2]。')
    return s


def edge():
    """自訂的例子：第一個位置未知、中間有已知值、最後要加總，並示範多開的第 0 格與第 m + 1 格。"""
    x, m = [0, 0, 3, 0], 4
    n = len(x)
    dp = _table(x, m)
    ans = sum(dp[n])
    assert ans == len(_arrays(x, m)) == 24
    s = Scene('自訂的例子 0 0 3 0，值是 1 到 4：上下各多開一格並固定為 0，填 1 與填 4 時同樣把三格相加；第 3 個位置只保留填 3 的 8 種，最後一個位置加總得到 24')
    d = _Dots(s, n, 0, m + 1, dx=150, dy=50)
    for i in range(1, n + 1):
        s.label(d[i, m + 1].cx, -40, f'第 {i} 個位置', fs=15, fw=600)
        s.label(d[i, m + 1].cx, -20, f'已知是 {x[i - 1]}' if x[i - 1] else '未知', fs=14, fill=C.MUTED)
    for v in (0, m + 1):
        d.names[v].set(text=f'第 {v} 格')
    eq = s.label((d[1, 0].cx + d[n, 0].cx) / 2, d.bottom + 28, '', fs=17, fw=600)

    def base(i, v):
        c = d[i, v]
        if v in (0, m + 1):
            c.style('ghost')
            c.r.set(dash='5 4')
            c.t.set(fill=C.MUTED)
        else:
            c.style('plain' if x[i - 1] in (0, v) else 'dim')
            c.r.set(dash='none')

    for i in range(1, n + 1):
        for v in range(m + 2):
            base(i, v)
            if v in (0, m + 1) or x[i - 1] not in (0, v):
                d[i, v].text(0)
    s.step('自訂的例子：4 個位置，值是 1 到 4，只有第 3 個位置已知是 3。虛線是上下各多開的一格，不是合法的值，固定是 0。')
    for v in range(1, m + 1):
        d[1, v].text(dp[1][v]).style('okfill')
    s.step('第 1 個位置未知，填 1、2、3、4 各有 1 種填法。')
    for v in range(1, m + 1):
        base(1, v)

    def calc(i, vs, ms=900):
        """把第 i 個位置的 vs 這些格子依序算出來，最後停在最後一格的畫面。"""
        for k, v in enumerate(vs):
            ar = [d.link(i - 1, u, v, stroke=C.V, sw=2.4) for u in (v - 1, v, v + 1)]
            for u in (v - 1, v, v + 1):
                d[i - 1, u].style('soft')
            d[i, v].style('on').text('?')
            eq.set(text='')
            s.phase(ms)
            assert sum(dp[i - 1][v - 1:v + 2]) == dp[i][v]
            d[i, v].text(dp[i][v]).style('okfill')
            eq.set(text=' + '.join(str(dp[i - 1][u]) for u in (v - 1, v, v + 1)) + f' = {dp[i][v]}')
            if k < len(vs) - 1:
                s.phase(700)
                undo(i, v, ar)
        return lambda: undo(i, vs[-1], ar)

    def undo(i, v, ar):
        for a in ar:
            a.hide()
        for u in (v - 1, v, v + 1):
            base(i - 1, u)
        base(i, v)
        eq.set(text='')

    back = calc(2, [1])
    s.step('第 2 個位置填 1：來源是前一個位置的第 0、1、2 格。第 0 格是多開的 0，直接把三格相加也不會多算，得到 0 + 1 + 1 = 2。')
    back()
    back = calc(2, [2, 3])
    s.step('第 2 個位置填 2 與填 3：三個來源都是 1，各得到 3。')
    back()
    back = calc(2, [4])
    s.step('第 2 個位置填 4：來源是前一個位置的第 3、4、5 格。第 5 格是多開的 0，得到 1 + 1 + 0 = 2。')
    back()
    back = calc(3, [3])
    s.step('第 3 個位置已知是 3，只計算這一格：3 + 3 + 2 = 8。灰色的值不能填，維持 0。')
    back()
    back = calc(4, [1, 2, 3, 4], 500)
    s.step('第 4 個位置未知。填 1 時三個來源都是 0，得到 0；填 2、3、4 時來源都包含填 3 的 8 種，各得到 8。')
    back()
    for v in range(1, m + 1):
        d[n, v].style('ok')
    s_ = ' + '.join(str(dp[n][v]) for v in range(1, m + 1))
    eq.set(text=f'{s_} = {ans}', fill=C.G)
    s.step(f'最後一個位置填 1 到 4 都可以，四格全部相加，共有 {ans} 個陣列符合描述。')
    return s
