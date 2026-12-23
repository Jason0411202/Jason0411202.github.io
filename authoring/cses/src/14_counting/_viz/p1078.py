"""1078 Grid Paths II：用二項式係數算兩點之間的路徑數，再依第一個經過的陷阱分類，扣掉經過陷阱的路徑。"""
from itertools import combinations
from math import comb

from viz import C, Scene

TRAPS, N = [(2, 3), (3, 2), (4, 4)], 5       # 自訂的例子


def _paths(a, b):
    dy, dx = b[0] - a[0], b[1] - a[1]
    return 0 if dy < 0 or dx < 0 else comb(dy + dx, dy)


def _solve(n, traps):
    """與程式相同，回傳點的清單與 dp。"""
    p = sorted(traps) + [(n, n)]
    dp = []
    for i, q in enumerate(p):
        dp.append(_paths((1, 1), q) - sum(dp[j] * _paths(p[j], q) for j in range(i)))
    return p, dp


def _all(a, b):
    """a 到 b 的全部路徑，每條是依序經過的格子。"""
    dy, dx = b[0] - a[0], b[1] - a[1]
    out = []
    for down in combinations(range(dy + dx), dy):
        q = [a]
        for k in range(dy + dx):
            y, x = q[-1]
            q.append((y + 1, x) if k in down else (y, x + 1))
        out.append(q)
    return out


def _first(path, traps):
    """路徑第一個經過的陷阱，沒有則是 None。"""
    return next((c for c in path if c in traps), None)


_P, _DP = _solve(N, TRAPS)
_ALL = _all((1, 1), (N, N))
assert _P == TRAPS + [(5, 5)] and _DP == [3, 3, 2, 6] and len(_ALL) == 70
_CNT = {t: sum(_first(q, TRAPS) == t for q in _ALL) for t in TRAPS + [None]}
assert [_CNT[t] for t in TRAPS] == [30, 30, 4] and _CNT[None] == 6 == _DP[-1]
assert [sum(t in q for q in _ALL) for t in TRAPS] == [30, 30, 40]
assert _solve(3, [(2, 2)]) == ([(2, 2), (3, 3)], [2, 2])


class _Grid:
    """從 1 開始編號的方格。"""

    def __init__(self, s, x, y, h, w, u, heads=True):
        self.s, self.x, self.y, self.h, self.w, self.u = s, x, y, h, w, u
        for i in range(h):
            for j in range(w):
                s.rect(x + j * u, y + i * u, u, u, fill=C.WHITE, stroke=C.LINE2, sw=1)
        if heads:
            for i in range(h):
                s.mono(x - 12, y + (i + .5) * u, i + 1, fs=13, fill=C.MUTED)
            for j in range(w):
                s.mono(x + (j + .5) * u, y - 11, j + 1, fs=13, fill=C.MUTED)

    def at(self, c):
        return self.x + (c[1] - .5) * self.u, self.y + (c[0] - .5) * self.u

    def area(self, a, b, fill, stroke):
        """a 到 b 的矩形區域。"""
        return self.s.rect(self.x + (a[1] - 1) * self.u + 2, self.y + (a[0] - 1) * self.u + 2, (b[1] - a[1] + 1) * self.u - 4,
                           (b[0] - a[0] + 1) * self.u - 4, fill=fill, stroke=stroke, sw=2.4, rx=6, op=1)

    def trap(self, c, text='', m=3, fs=16):
        x, y = self.at(c)
        k = self.u / 2 - m
        return self.s.cell(x - k, y - k, 2 * k, 2 * k, text, 'badfill', fs=fs, rx=4)

    def dot(self, c, text='', style='ink', k=.3, fs=15):
        x, y = self.at(c)
        r = self.u * k
        return self.s.cell(x - r, y - r, 2 * r, 2 * r, text, 'wall' if style == 'ink' else style, fs=fs, rx=r)

    def walk(self, cells, color=C.V, sw=3.2, **kw):
        p = [self.at(c) for c in cells]
        return self.s.path('M' + ' L'.join(f'{a} {b}' for a, b in p), stroke=color, sw=sw, join='round', cap='round', **kw)


def choose():
    s = Scene('3 列 5 行的方格，由左上角走到右下角共 6 步，其中第 2、5 步往下，其餘往右；選出 2 步往下共 15 種選法，也就是 15 條路徑')
    u, moves = 46, '右下右右下右'
    g = _Grid(s, 26, 26, 3, 5, u)
    q = [(1, 1)]
    for ch in moves:
        y, x = q[-1]
        q.append((y + 1, x) if ch == '下' else (y, x + 1))
    assert q[-1] == (3, 5) and q in _all((1, 1), (3, 5)) and len(_all((1, 1), (3, 5))) == comb(6, 2) == 15
    for a, b in zip(q, q[1:]):
        g.walk([a, b], color=C.O if b[0] > a[0] else C.V, sw=4)
    g.dot((1, 1), k=.17)
    g.dot((3, 5), k=.17)
    x = 26 + 5 * u + 46
    a = s.arr(x, 40, list(moves), size=42, gap=6, first=1, style='pale', fs=17)
    for i, ch in enumerate(moves, 1):
        if ch == '下':
            a[i].style('warm')
    s.label(x - 2, 14, '依序走的 6 步', fs=14, fill=C.MUTED, anchor='start')
    s.label(x - 2, 126, '往下 3 - 1 = 2 步，往右 5 - 1 = 4 步', fs=15, fill=C.INK3, anchor='start')
    s.label(x - 2, 154, '從 6 步選 2 步往下：C(6, 2) = 15 條', fs=15, fill=C.O, anchor='start', fw=700)
    return s


def first():
    s = Scene('5×5 方格、三個陷阱：依第一個經過的陷阱分成三類，分別有 3×10、3×10、2×2 條路徑，合計 64 條')
    u = 32
    demo = [[(1, 1), (1, 2), (1, 3), (2, 3), (3, 3), (3, 4), (4, 4), (4, 5), (5, 5)],
            [(1, 1), (2, 1), (3, 1), (3, 2), (4, 2), (4, 3), (4, 4), (5, 4), (5, 5)],
            [(1, 1), (1, 2), (2, 2), (2, 2), (3, 3), (3, 3), (4, 3), (4, 4), (5, 4), (5, 5)]]
    demo[2] = next(q for q in _ALL if _first(q, TRAPS) == (4, 4))
    for k, (t, q) in enumerate(zip(TRAPS, demo)):
        assert q in _ALL and _first(q, TRAPS) == t
        x = 26 + k * 232
        s.label(x + 2.5 * u, 6, f'第一個經過陷阱 {k}', fs=16, fw=700, fill=C.INK3)
        g = _Grid(s, x, 46, 5, 5, u)
        for i, c in enumerate(TRAPS):
            g.trap(c, i)
        cut = q.index(t)
        g.walk(q[cut:], color=C.O, sw=4)
        g.walk(q[:cut + 1], color=C.V, sw=4)
        for i, c in enumerate(TRAPS):
            if c in q:
                g.dot(c, i, 'bad', k=.33, fs=14)
        a, b = _DP[k], _paths(t, (N, N))
        assert a * b == _CNT[t]
        y = 46 + 5 * u + 24
        s.mono(x + 2.5 * u - 56, y, a, fs=18, fill=C.V, fw=700)
        s.mono(x + 2.5 * u - 34, y, '×', fs=16, fill=C.INK3)
        s.mono(x + 2.5 * u - 8, y, b, fs=18, fill=C.O, fw=700)
        s.label(x + 2.5 * u + 38, y, f'= {a * b} 條', fs=16, fill=C.R, fw=700)
    return s


def run():
    s = Scene('範例 3×3、陷阱在 (2, 2)：全部 6 條路徑中，經過陷阱的有 2 × 2 = 4 條，剩下 2 條')
    u = 50
    g = _Grid(s, 26, 26, 3, 3, u)
    front = [g.walk(q, color=C.V, sw=3.6, op=1) for q in _all((1, 1), (2, 2))]
    back = [g.walk(q, color=C.O, sw=3.6, op=1) for q in _all((2, 2), (3, 3))]
    for w in front + back:
        w.hide()
    g.trap((2, 2), 0)
    g.dot((3, 3), 1, 'ink')
    g.dot((1, 1), k=.13)
    x = 26 + 3 * u + 40
    rows = []
    for k, name in enumerate(('dp[0]', 'dp[1]')):
        y = 40 + k * 62
        s.label(x, y, f'點 {k}', fs=16, fw=700, fill=C.INK3, anchor='start')
        s.label(x + 52, y, ('陷阱 (2, 2)', '終點 (3, 3)')[k], fs=15, fill=C.MUTED, anchor='start')
        f = s.mono(x + 158, y, '', fs=16, fill=C.INK3, anchor='start')
        v = s.var(x + 372, y - 17, name, '?', w=46, style='idle')
        rows.append((f, v))
    minis = []
    paths = sorted(_all((1, 1), (3, 3)), key=lambda q: (2, 2) not in q)
    s.label(26, 210, '不考慮陷阱時，從起點走到終點的 6 條路徑', fs=14, fill=C.MUTED, anchor='start')
    for k, q in enumerate(paths):
        m = _Grid(s, 26 + k * 112, 230, 3, 3, 26, heads=False)
        m.trap((2, 2), m=2)
        minis.append(m.walk(q, color=C.LINE2, sw=3.4, op=1))
    s.step('紅格是範例的陷阱 (2, 2)，編號 0；終點 (3, 3) 當成最後一個點，編號 1。dp[i] 是從起點走到點 i、途中不經過其他陷阱的路徑數，答案是 dp[1]。')
    for w in front:
        w.show()
    rows[0][0].set(text='C(2, 1) = 2')
    rows[0][1].set(2, 'on')
    s.step('先算陷阱 0。往下 1 步、往右 1 步，共 C(2, 1) = 2 條。前面沒有其他陷阱，不需要扣除，dp[0] = 2。')
    rows[0][1].set(2, 'soft')
    for w in front:
        w.hide()
    for w in minis:
        w.set(stroke=C.INK3)
    rows[1][0].set(text='C(4, 2) = 6')
    s.step('再算終點。先不管陷阱，往下 2 步、往右 2 步，共 C(4, 2) = 6 條，就是下方的全部路徑。')
    for w in front + back:
        w.show()
    for w, q in zip(minis, paths):
        if (2, 2) in q:
            w.set(stroke=C.R)
    assert sum((2, 2) in q for q in paths) == 4
    rows[1][0].set(text='6 - 2 × 2')
    s.step('經過陷阱的路徑，前半段是 dp[0] = 2 種（紫色），後半段從陷阱走到終點也有 C(2, 1) = 2 種（橙色），共 2 × 2 = 4 條，標成紅色。')
    for w, q in zip(minis, paths):
        if (2, 2) not in q:
            w.set(stroke=C.G)
    rows[1][0].set(text='6 - 2 × 2 = 2')
    rows[1][1].set(2, 'okfill')
    s.step('扣掉 4 條，剩下 2 條（綠色）沒有經過陷阱，dp[1] = 2，與範例輸出相同。')
    return s


def dp():
    s = Scene('5×5 方格、陷阱在 (2, 3)、(3, 2)、(4, 4)：依序算出各點的 dp 是 3、3、2，終點是 70 - 30 - 30 - 4 = 6')
    u = 52
    g = _Grid(s, 26, 26, 5, 5, u)
    zones = {}
    for j, a in enumerate(_P):
        zones['front', j] = g.area((1, 1), a, C.VL, C.V)
        for i in range(j + 1, len(_P)):
            if _paths(a, _P[i]):
                zones[j, i] = g.area(a, _P[i], C.OL, C.O)
    for z in zones.values():
        z.set(op=0)
    good = [g.walk(q, color=C.G, sw=3, op=1).hide() for q in _ALL if _first(q, TRAPS) is None]
    for j, a in enumerate(TRAPS):
        g.trap(a, j, m=9)
    end = g.dot((N, N), 3, 'ink', k=.32)
    g.dot((1, 1), k=.12)
    x = 26 + 5 * u + 34
    for t, dx, an in (('點', 0, 'start'), ('全部 - 扣除', 120, 'start'), ('dp', 348, 'middle')):
        s.label(x + dx, 10, t, fs=13, fill=C.MUTED, anchor=an)
    names, forms, vals = [], [], []
    for k, c in enumerate(_P):
        y = 44 + k * 44
        names.append(s.pill(x, y, f'{k}  ({c[0]}, {c[1]})', 'plain', fs=15, h=30, w=96, anchor='start', mono=True))
        forms.append(s.mono(x + 120, y, '', fs=16, fill=C.INK3, anchor='start'))
        vals.append(s.cell(x + 326, y - 17, 44, 34, '', 'idle', fs=17))
    note = [s.label(x, 226 + k * 28, '', fs=15, fill=c, anchor='start', fw=600) for k, c in enumerate((C.V, C.O))]

    def show(*keys):
        for k, z in zones.items():
            z.set(op=1 if k in keys else 0)

    def say(a='', b=''):
        note[0].set(text=a)
        note[1].set(text=b)

    assert _paths((2, 3), (3, 2)) == 0
    s.step('自訂的例子，n = 5。陷阱依列、再依行排序，編號 0、1、2，終點編號 3。依照編號計算每個點的 dp，寫在右邊。')

    def whole(i):
        c = _P[i]
        dy, dx = c[0] - 1, c[1] - 1
        show(('front', i))
        for k, n in enumerate(names):
            n.style('on' if k == i else 'plain')
        w = _paths((1, 1), c)
        assert w == comb(dy + dx, dy)
        forms[i].set(text=w)
        say(f'起點 → 點 {i}：C({dy + dx}, {dy}) = {w} 條')
        return w

    def minus(i, j, last=False):
        """扣掉第一個經過的陷阱是 j 的路徑。"""
        a, c = _P[j], _P[i]
        dy, dx = c[0] - a[0], c[1] - a[1]
        w = _paths(a, c)
        show(('front', j), (j, i))
        forms[i].set(text=f'{forms[i].text} - {_DP[j] * w}')
        say(f'起點 → 點 {j}：dp[{j}] = {_DP[j]}', f'點 {j} → 點 {i}：C({dy + dx}, {dy}) = {w}')
        return _DP[j] * w

    def done(i, style='soft'):
        vals[i].text(_DP[i])
        vals[i].style(style)

    assert whole(0) == 3
    done(0)
    s.step('點 0 是 (2, 3)。紫色區域是起點走得到點 0 的範圍，共 C(3, 1) = 3 條。前面沒有其他點，dp[0] = 3。')
    assert whole(1) == 3
    done(1)
    s.step('點 1 是 (3, 2)，共 C(3, 2) = 3 條。點 0 在點 1 的右上方，必須往左才走得到，路徑數是 0，不需要扣除，dp[1] = 3。')
    assert whole(2) == 20
    s.step('點 2 是 (4, 4)。先不管陷阱，共 C(6, 3) = 20 條，接著扣掉途中經過點 0 或點 1 的路徑。')
    assert minus(2, 0) == 9
    s.step('第一個經過點 0 的路徑：前半段在紫色區域，有 dp[0] = 3 種；後半段在橙色區域，有 C(3, 2) = 3 種。扣掉 3 × 3 = 9 條。')
    assert minus(2, 1) == 9
    done(2)
    s.step('第一個經過點 1 的路徑同樣有 3 × 3 = 9 條。20 - 9 - 9 = 2，所以 dp[2] = 2。')
    assert whole(3) == 70
    s.step('最後算終點，共 C(8, 4) = 70 條，前面三個陷阱都要扣除。')
    assert minus(3, 0) == 30
    s.step('第一個經過點 0：3 × C(5, 3) = 3 × 10 = 30 條。後半段可以再經過點 2，不受限制。')
    assert minus(3, 1) == 30
    s.step('第一個經過點 1：3 × C(5, 2) = 3 × 10 = 30 條。')
    assert minus(3, 2) == 4
    s.step('第一個經過點 2：前半段不能經過點 0 與點 1，所以用 dp[2] = 2，不是 20。後半段有 C(2, 1) = 2 種，扣掉 2 × 2 = 4 條。')
    show()
    say()
    for w in good:
        w.show()
    done(3, 'okfill')
    end.style('okfill')
    names[3].style('ok')
    assert len(good) == 6 == 70 - 30 - 30 - 4
    s.step('70 - 30 - 30 - 4 = 6，dp[3] = 6 就是答案。綠線畫出避開所有陷阱的 6 條路徑。')
    return s
