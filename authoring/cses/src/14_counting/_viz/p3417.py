"""3417 Border Subgrid Count I：外框條件拆成兩個角落的長度上限，沿對角線以失效事件計數，再以分塊的位元集合回答。"""
from random import Random

from viz import C, Scene

GRID = ['ABBBC', 'ABABC', 'ABBBC', 'ABBBC', 'CCCCC']
N, ABC = len(GRID), 'ABC'
FILL = {'A': 'warm', 'B': 'pale', 'C': 'teal'}
# 自訂的方格，主對角線的 a 依序是 6、2、4、1、2、1，右下角的 b 是 4
MINE = ['AAAAAA', 'AAABAA', 'AABBBB', 'AABABB', 'AABBBB', 'AABBBB']


def _len(g, di, dj):
    """每一格往 (di, dj) 方向連續同字母的格數，包含這一格本身。"""
    n = len(g)
    t = [[1] * n for _ in range(n)]
    for i in (range(n) if di <= 0 else range(n - 1, -1, -1)):
        for j in (range(n) if dj <= 0 else range(n - 1, -1, -1)):
            x, y = i + di, j + dj
            if 0 <= x < n and 0 <= y < n and g[x][y] == g[i][j]:
                t[i][j] += t[x][y]
    return t


def _frame(g, i, j, s):
    """左上角 (i, j)、邊長 s 的正方形，外框是不是同一個字母。"""
    return len({g[x][y] for x in range(i, i + s) for y in range(j, j + s) if x in (i, i + s - 1) or y in (j, j + s - 1)}) == 1


class _Blocks:
    """程式的三個陣列。"""

    def __init__(self):
        self.bits, self.word, self.group = [0] * 64, [0] * 64, [0] * 8

    def mark(self, p):
        w = p >> 6
        g = w >> 3
        self.bits[w] |= 1 << (p & 63)
        for t in range(8):
            self.word[g * 8 + t] += t > (w & 7)
            self.group[t] += t > g

    def before(self, L):
        w = L >> 6
        return self.group[w >> 3], self.word[w], (self.bits[w] & ((1 << (L & 63)) - 1)).bit_count()


def _solve(g):
    """沿每條對角線掃描，回傳每一格當右下角的個數、a、b，以及每條對角線的紀錄 (q, 失效的 p, total, before, 個數)。"""
    n = len(g)
    R, D, L, U = _len(g, 0, 1), _len(g, 1, 0), _len(g, 0, -1), _len(g, -1, 0)
    a = [[min(R[i][j], D[i][j]) for j in range(n)] for i in range(n)]
    b = [[min(L[i][j], U[i][j]) for j in range(n)] for i in range(n)]
    got, logs = [[0] * n for _ in range(n)], {}
    for e in range(-(n - 1), n):
        lo, hi = max(0, -e), min(n - 1, n - 1 - e)
        ds, gone, dead, log = _Blocks(), {}, [], []
        for q in range(lo, hi + 1):
            now = gone.pop(q, [])
            for p in now:
                ds.mark(p)
            dead += now
            gone.setdefault(q + a[q][q + e], []).append(q)
            bb = b[q][q + e]
            pre = sum(ds.before(q - bb + 1))
            assert pre == sum(p < q - bb + 1 for p in dead)
            got[q][q + e] = bb - (len(dead) - pre)
            log.append((q, now, len(dead), pre, got[q][q + e]))
            assert got[q][q + e] == sum(_frame(g, p, p + e, q - p + 1) for p in range(lo, q + 1))
        logs[e] = log
    return got, a, b, logs


GOT, AA, BB, LOGS = _solve(GRID)
SUM = [sum(GOT[i][j] for i in range(N) for j in range(N) if GRID[i][j] == x) for x in ABC]
assert SUM == [5, 14, 9]
for _t in range(60):
    _r = Random(_t)
    _n = _r.randint(1, 8)
    _solve([''.join(_r.choice('AB' if _t % 3 else 'A') for _ in range(_n)) for _ in range(_n)])
_MG, _MA, _MB, _ML = _solve(MINE)
A6 = [_MA[i][i] for i in range(6)]
assert A6 == [6, 2, 4, 1, 2, 1] and _MB[5][5] == 4 and _ML[0][5] == (5, [], 2, 1, 3)


def _letters(s, x, y, g, u, fs=15, idx=True, gap=0):
    """畫出方格，上方與左側標出行號與列號，回傳格子的二維清單。"""
    n = len(g)
    if idx:
        for k in range(n):
            s.mono(x + (k + .5) * u, y - 10, k, fs=13, fill=C.MUTED)
            s.mono(x - 11, y + (k + .5) * u, k, fs=13, fill=C.MUTED)
    return [[s.cell(x + j * u, y + i * u, u - gap, u - gap, g[i][j], 'idle', fs=fs, rx=0) for j in range(n)] for i in range(n)]


def _tint(q, style):
    """只換底色與文字顏色，框線維持方格線。"""
    q.style(style)
    q.r.set(stroke=C.LINE2, sw=1.2)


def shrink():
    """左上角固定在 (0, 1)：邊長 1 與 3 合法，邊長 2 不合法。"""
    s = Scene('左上角都是 (0, 1)：邊長 1 的外框是 B，邊長 2 的外框含有 A，邊長 3 的外框全是 B')
    u = 32
    for k in range(3):
        side, X, Y = k + 1, 24 + k * 250, 54
        ok = _frame(GRID, 0, 1, side)
        assert ok == (side != 2)
        s.label(X + 2.5 * u - 12, 14, f'邊長 {side}', fs=16, fill=C.INK, fw=700)
        s.mark(X + 2.5 * u + 32, 14, ok, r=11)
        t = _letters(s, X, Y, GRID, u)
        for i in range(N):
            for j in range(N):
                inside = i < side and 1 <= j < 1 + side
                edge = inside and (i in (0, side - 1) or j in (1, side))
                if edge:
                    _tint(t[i][j], 'pale' if GRID[i][j] == 'B' else 'badfill')
                else:
                    t[i][j].t.set(fill=C.INK if inside else C.FAINT)
        s.rect(X + u, Y, side * u, side * u, fill='none', stroke=C.G if ok else C.R, sw=3, rx=4)
    return s


def corner():
    """左上角往右、往下與右下角往左、往上的連續長度，以及邊長 3 的外框。"""
    i, j, s3 = 0, 1, 3
    R, D, L, U = (_len(GRID, *d) for d in ((0, 1), (1, 0), (0, -1), (-1, 0)))
    x, y = i + s3 - 1, j + s3 - 1
    r, d, lf, up = R[i][j], D[i][j], L[x][y], U[x][y]
    a, b = min(r, d), min(lf, up)
    assert (r, d, a) == (3, 4, 3) and (lf, up, b) == (3, 3, 3) and _frame(GRID, i, j, s3)
    s = Scene('左上角 (0, 1) 往右 3 格、往下 4 格都是 B，a = 3；右下角 (2, 3) 往左、往上各 3 格都是 B，b = 3；邊長 3 的外框全是 B')
    u, X, Y = 52, 26, 24
    t = _letters(s, X, Y, GRID, u, fs=19)
    for p in t:
        for q in p:
            q.t.set(fill=C.FAINT)
    for q in range(s3):
        _tint(t[i][j + q], 'pale')
        _tint(t[i + q][j], 'pale')
    for q in range(s3 - 1):
        _tint(t[x][y - q], 'teal')
        _tint(t[x - q][y], 'teal')
    t[i][j].style('on')
    t[x][y].style('tealfill')
    t[1][2].t.set(fill=C.INK)
    c = lambda p, q: (X + (q + .5) * u, Y + (p + .5) * u)
    k = 17
    x0, y0 = c(i, j)
    s.arrow(x0 + 20, y0 - k, x0 + (r - 1) * u + 18, y0 - k, stroke=C.V, sw=3, head=8)
    s.arrow(x0 - k, y0 + 20, x0 - k, y0 + (d - 1) * u + 18, stroke=C.V, sw=3, head=8)
    x1, y1 = c(x, y)
    s.arrow(x1 - 20, y1 + k, x1 - (lf - 1) * u - 18 + 8, y1 + k, stroke=C.T, sw=3, head=8)
    s.arrow(x1 + k, y1 - 20, x1 + k, y1 - (up - 1) * u - 18 + 6, stroke=C.T, sw=3, head=8)
    tx = 340
    for yy, name, col, l1, l2, res in ((40, f'左上角 ({i}, {j})', C.V, f'往右 {r} 格', f'往下 {d} 格', f'a = min({r}, {d}) = {a}'),
                                       (142, f'右下角 ({x}, {y})', C.T, f'往左 {lf} 格', f'往上 {up} 格', f'b = min({lf}, {up}) = {b}')):
        s.label(tx, yy, name, fs=17, fill=col, anchor='start', fw=700)
        s.label(tx, yy + 28, f'{l1}、{l2}', fs=16, fill=C.INK, anchor='start')
        s.mono(tx, yy + 56, res, fs=17, fill=col, anchor='start', fw=700)
    s.line(tx, 224, tx + 330, 224, stroke=C.LINE, sw=1.2)
    s.mono(tx, 250, f'{s3} ≤ a 而且 {s3} ≤ b', fs=17, fill=C.G, anchor='start', fw=700)
    s.mark(tx + 206, 250, True, r=11)
    return s


class _Chart:
    """左上角 p 與右下角 q 的關係：每個 p 一條橫條，蓋住它當左上角時右下角可以在的列。"""

    def __init__(self, s, x, y, a, cw, rh):
        n = len(a)
        self.s, self.x, self.y, self.cw, self.rh, self.a = s, x, y, cw, rh, a
        s.label(x + n * cw / 2, y - 42, '右下角 q', fs=15, fill=C.T, fw=700)
        s.label(x - 88, y - 17, '左上角 p', fs=15, fill=C.V, fw=700)
        s.mono(x - 24, y - 17, 'a', fs=15, fill=C.V, fw=700)
        self.band = s.rect(x + 2, y - 28, cw - 4, n * rh + 34, fill=C.TL, stroke=C.TM, sw=1.4, rx=8, op=1)
        self.pick = s.rect(x - 104, y + 3, 100, rh - 6, fill=C.VL, stroke=C.VM, sw=1.4, rx=8, op=1)
        for q in range(n):
            s.mono(x + (q + .5) * cw, y - 17, q, fs=16, fill=C.INK, fw=700)
        self.bars = []
        for p in range(n):
            cy = y + (p + .5) * rh
            s.line(x + p * cw, cy, x + n * cw, cy, stroke=C.LINE, sw=1, dash='3 5')
            s.mono(x - 74, cy, p, fs=16, fill=C.INK, fw=700)
            s.mono(x - 24, cy, a[p], fs=16, fill=C.V, fw=600)
            w = min(a[p], n - p) * cw
            self.bars.append(s.cell(x + p * cw + 5, cy - rh * .3, w - 10, rh * .6, '', 'pale', rx=7))
        self.band.hide()
        self.pick.hide()

    def at(self, q):
        self.band.set(x=self.x + q * self.cw + 2)
        self.band.show()

    def choose(self, l, q):
        self.pick.set(y=self.y + l * self.rh + 3, height=(q - l + 1) * self.rh - 6)
        self.pick.show()

    def gone(self, p):
        self.bars[p].style('dim')
        self.bars[p].r.set(stroke=C.LINE2)

    def center(self, p, q):
        return self.x + (q + .5) * self.cw, self.y + (p + .5) * self.rh


def pairs():
    """自訂的對角線在 q = 5 時：4 個候選，1 個已失效，剩下 3 個正方形。"""
    s = Scene('自訂的方格，右下角在第 5 列時 b = 4，候選的左上角是第 2 到 5 列，其中第 3 列已失效，剩下 3 個合法的正方形')
    q, n = 5, 6
    _, _, total, pre, v = _ML[0][q]
    b = _MB[q][q]
    l = q - b + 1
    u, X, Y = 36, 18, 46
    t = _letters(s, X, Y, MINE, u, fs=16)
    for i in range(n):
        for j in range(n):
            t[i][j].t.set(fill=C.INK if i == j else C.FAINT)
            if i == j:
                t[i][j].style('pale' if i < q else 'tealfill')
    for p in range(l, q + 1):
        ok = _frame(MINE, p, p, q - p + 1)
        assert ok == (p + A6[p] > q)
        if ok:
            z = (q - p + 1) * u
            m = 1 + (q - p) * .6
            s.rect(X + p * u + m, Y + p * u + m, z - 2 * m, z - 2 * m, fill='none', stroke=C.G, sw=3, rx=4)
    s.label(X + 3 * u, Y + n * u + 24, '綠框是合法的 3 個正方形', fs=15, fill=C.G, fw=600)
    c = _Chart(s, 388, 62, A6, 54, 33)
    c.at(q)
    c.choose(l, q)
    good = []
    for p in range(n):
        alive = p + A6[p] > q
        if not alive:
            c.gone(p)
        if p >= l:
            s.mark(*c.center(p, q), alive, r=10)
            good.append(alive)
    assert sum(good) == v == 3 and len(good) == b == 4
    dead = [p for p in range(n) if p + A6[p] <= q]
    assert dead == [1, 3] and total == 2 and pre == 1
    y = 62 + n * 33 + 34
    s.mono(284, y, f'b = {b}，候選是第 {l} 到 {q} 列', fs=16, fill=C.T, anchor='start', fw=700)
    s.mono(284, y + 28, f'已失效 {total} 個，第 {l} 列之前有 {pre} 個', fs=16, fill=C.INK3, anchor='start', fw=600)
    s.mono(284, y + 56, f'{b} - ({total} - {pre}) = {v}', fs=17, fill=C.G, anchor='start', fw=700)
    return s


def run():
    """範例的對角線 j - i = 1，由 q = 0 掃描到 q = 3，最後換成整個方格的個數。"""
    e, n = 1, 4
    a, b = [AA[i][i + e] for i in range(n)], [BB[i][i + e] for i in range(n)]
    assert a == [3, 1, 1, 1] and b == [1, 1, 3, 1]
    s = Scene('沿著對角線 j - i = 1 由上往下掃描，依序得到 1、1、2、1 個正方形，全部對角線加總是 5、14、9')
    u, X, Y = 40, 16, 62
    s.label(X + 2.5 * u, 14, '方格', fs=15, fill=C.INK3, fw=700)
    t = _letters(s, X, Y, GRID, u, fs=17)
    diag = [(i, i + e) for i in range(n)]
    for i in range(N):
        for j in range(N):
            t[i][j].t.set(fill=C.INK if (i, j) in diag else C.FAINT)
    for i, j in diag:
        t[i][j].style('pale')
    c = _Chart(s, 380, 62, a, 60, 36)
    sq = [s.rect(X, Y, u, u, fill='none', stroke=C.G, sw=3.4, rx=4, op=1) for _ in range(2)]
    for r in sq:
        r.hide()
    marks = {}
    for q in range(n):
        for p in range(q - b[q] + 1, q + 1):
            m = s.mark(*c.center(p, q), p + a[p] > q, r=10)
            m.set(op=1)
            m.hide()
            marks[p, q] = m
    ty = 62 + n * 36 + 34
    l1 = s.mono(272, ty, '', fs=16, fill=C.T, anchor='start', fw=700)
    l2 = s.mono(272, ty + 27, '', fs=16, fill=C.INK3, anchor='start', fw=600)
    l3 = s.mono(272, ty + 54, '', fs=17, fill=C.G, anchor='start', fw=700)
    box = {}
    s.label(651, ty - 2, '這條對角線', fs=14, fill=C.INK3, fw=700)
    for k, x in enumerate(ABC):
        s.mono(604 + k * 47, ty + 20, x, fs=15, fill=C.INK3, fw=700)
        box[x] = s.cell(583 + k * 47, ty + 32, 42, 32, 0, 'idle', fs=16)
    s.step('對角線 j - i = 1 的四格是 (0, 1)、(1, 2)、(2, 3)、(3, 4)，以列號 0 到 3 代表。右邊每條橫條是一個左上角，蓋住右下角可以在的列。')
    got, prev = dict.fromkeys(ABC, 0), None
    cap = [
        'q = 0：b = 1，候選只有第 0 列，也就是這一格本身，B 加 1。',
        'q = 1：b = 1，候選只有第 1 列，A 加 1。第 0 列雖然還有效，但不在候選範圍內。',
        'q = 2：第 1 列的橫條在第 1 列結束，現在失效。b = 3，候選是第 0 到 2 列，扣掉第 1 列剩 2 個，B 加 2。',
        'q = 3：第 0、2 列也失效，共 3 個，但都在候選範圍之前，不必扣。候選只有第 3 列，C 加 1。',
    ]
    for q, (qq, now, total, pre, v) in enumerate(LOGS[e]):
        assert q == qq
        if q:
            t[q - 1][q].style('pale')
            t[q - 1][q].t.set(fill=C.INK)
            for (p, z), m in marks.items():
                m.hide()
            for r in sq:
                r.hide()
        for bx in box.values():
            bx.style('idle')
        for p in range(q):
            t[p][p + e].style('pale')
        t[q][q + e].style('tealfill')
        c.at(q)
        c.pick.hide()
        l1.set(text='')
        l2.set(text='')
        l3.set(text='')
        for p in range(n):
            if p in now:
                c.bars[p].style('warm')
            elif p + a[p] <= q:
                c.gone(p)
        s.phase(900 if now else 600)
        for p in now:
            c.gone(p)
        l = q - b[q] + 1
        c.choose(l, q)
        rng = f'第 {l} 到 {q} 列' if l < q else f'第 {q} 列'
        l1.set(text=f'b = {b[q]}，候選是{rng}')
        s.phase(900)
        ok = 0
        for p in range(l, q + 1):
            marks[p, q].show()
            if p + a[p] > q:
                z = (q - p + 1) * u
                sq[ok].set(x=X + (p + e) * u + 1.7 * ok, y=Y + p * u + 1.7 * ok, width=z - 3.4 * ok, height=z - 3.4 * ok)
                sq[ok].show()
                assert _frame(GRID, p, p + e, q - p + 1)
                ok += 1
        assert ok == v
        l2.set(text=f'已失效 {total} 個，第 {l} 列之前有 {pre} 個')
        l3.set(text=f'{b[q]} - ({total} - {pre}) = {v}')
        x = GRID[q][q + e]
        got[x] += v
        box[x].text(got[x])
        box[x].style('okfill')
        s.step(cap[q])
    assert [got[x] for x in ABC] == [1, 3, 1]
    return s


def total():
    """每一格當右下角的個數，依字母加總。"""
    s = Scene('每一格寫上以它為右下角的正方形數：A 有 5 格各 1 個，B 的 11 格合計 14 個，C 有 9 格各 1 個')
    u, Y = 40, 30
    a = _letters(s, 20, Y, GRID, u, fs=17)
    b = _letters(s, 288, Y, [[str(v) for v in r] for r in GOT], u, fs=17)
    s.arrow(232, Y + 2.5 * u, 262, Y + 2.5 * u, stroke=C.INK3, sw=2.4, head=9)
    for i in range(N):
        for j in range(N):
            _tint(a[i][j], FILL[GRID[i][j]])
            _tint(b[i][j], FILL[GRID[i][j]])
    for k, x in enumerate(ABC):
        cells = [GOT[i][j] for i in range(N) for j in range(N) if GRID[i][j] == x]
        y = Y + 24 + k * 74
        s.cell(526, y - 16, 32, 32, x, FILL[x], fs=17)
        s.mono(570, y, f'{len(cells)} 格，合計 {sum(cells)}', fs=17, fill=C.INK, anchor='start', fw=700)
    return s


def _levels(s, y, small=False):
    """三層：八組、第 2 組的八段、第 17 段的 64 個位元。回傳三列格子。"""
    w, h, gap, W = 76, 40, 5, 8 * 81 - 5
    X = 26
    for k, sel in ((0, 2), (1, 1)):
        x1 = X + sel * (w + gap)
        s.path(f'M{x1} {y[k] + h + 3} L{x1 + w} {y[k] + h + 3} L{X + W} {y[k + 1] - 4} L{X} {y[k + 1] - 4} Z', fill=C.VL, stroke='none', sw=0)
    g = [s.cell(X + k * (w + gap), y[0], w, h, '', 'idle', fs=18) for k in range(8)]
    d = [s.cell(X + k * (w + gap), y[1], w, h, '', 'idle', fs=18) for k in range(8)]
    z = W / 64
    r = [s.cell(X + k * z, y[2], z, h, '', 'idle', rx=0) for k in range(64)]
    return X, W, z, g, d, r


def lookup():
    """查詢第 1100 列之前的個數，拆成三段連續的範圍。"""
    L = 1100
    w, r = L >> 6, L & 63
    g = w >> 3
    assert (g, w, r) == (2, 17, 12) and g * 512 + (w - g * 8) * 64 + r == L
    s = Scene('第 1100 列之前分成三段：第 0 到 1023 列是完整的兩組，第 1024 到 1087 列是第 2 組的第 16 段，第 1088 到 1099 列是第 17 段的低 12 個位元')
    y = (34, 142, 250)
    X, W, z, G, D, R = _levels(s, y)
    for k in range(8):
        G[k].text(k)
        G[k].style('okfill' if k < g else 'on' if k == g else 'idle')
        D[k].text(g * 8 + k)
        D[k].style('okfill' if g * 8 + k < w else 'on' if g * 8 + k == w else 'idle')
    for k in range(64):
        R[k].style('okfill' if k < r else 'on' if k == r else 'idle')
    for yy, a, b in ((y[0], f'第 0 到 {g * 512 - 1} 列：groupPre[{g}]', '每組 512 列'),
                     (y[1], f'第 {g * 512} 到 {w * 64 - 1} 列：wordPre[{w}]', '每段 64 列'),
                     (y[2], f'第 {w * 64} 到 {L - 1} 列：bits[{w}] 的低 {r} 個位元', '每個位元 1 列')):
        s.label(X, yy - 15, a, fs=16, fill=C.G, anchor='start', fw=700)
        s.label(X + W, yy - 15, b, fs=15, fill=C.MUTED, anchor='end')
    s.arrow(X + (r + .5) * z, y[2] + 68, X + (r + .5) * z, y[2] + 46, stroke=C.V, sw=2.2, head=8)
    s.label(X + (r + .5) * z + 12, y[2] + 64, f'第 {L} 列，本身不計入', fs=15, fill=C.V, anchor='start', fw=700)
    return s


def blocks():
    """依序標記四列，再查詢第 1100 列之前的個數。"""
    s = Scene('標記第 300、1030、1095、1120 列之後，groupPre[2]、wordPre[17] 與 bits[17] 的低 12 個位元各提供 1，第 1100 列之前共 3 個')
    y = (36, 140, 244)
    X, W, z, G, D, R = _levels(s, y)
    for k in range(8):
        s.mono(G[k].cx, y[0] - 11, f'g = {k}', fs=13, fill=C.MUTED)
        s.mono(D[k].cx, y[1] - 11, f'w = {16 + k}', fs=13, fill=C.MUTED)
        G[k].text(0)
        D[k].text(0)
    for k in (0, 12, 32, 63):
        s.mono(X + (k + .5) * z, y[2] - 11, k, fs=13, fill=C.MUTED)
    for yy, t in zip(y, ('groupPre', 'wordPre', 'bits[17]')):
        s.mono(X, yy + 54, t, fs=15, fill=C.V, anchor='start', fw=700)
    ex = s.mono(X + W, y[2] + 56, '', fs=17, fill=C.INK, anchor='end', fw=700)
    ds = _Blocks()
    s.step('上排是 8 組的 `groupPre`，中排是第 2 組八段的 `wordPre`，下排是第 17 段的 64 個位元。一開始全部是 0。')
    cap = {
        300: '標記第 300 列：在第 0 組，第 0 組之後的 `groupPre` 都加 1。它所在的第 4 段不在第 2 組，中排沒有變化。',
        1030: '標記第 1030 列：在第 2 組的第 16 段。同一組裡後面的段 `wordPre` 加 1，後面的組 `groupPre` 加 1。',
        1095: '標記第 1095 列：1095 = 17 × 64 + 7，第 17 段的第 7 個位元設為 1，後面的段與後面的組各加 1。',
        1120: '標記第 1120 列：第 17 段的第 32 個位元設為 1，後面的段與後面的組再各加 1。',
    }

    def clear():
        for c in G + D:
            c.style('idle')
        for k in range(64):
            R[k].style('warmfill' if ds.bits[17] >> k & 1 else 'idle')

    marked = []
    for p in (300, 1030, 1095, 1120):
        clear()
        before = ds.group[:], ds.word[:]
        ds.mark(p)
        marked.append(p)
        ex.set(text=f'mark({p})')
        w = p >> 6
        if w == 17:
            R[p & 63].style('on')
            s.phase(700)
        if w >> 3 == 2:
            for k in range(8):
                if ds.word[16 + k] != before[1][16 + k]:
                    D[k].text(ds.word[16 + k])
                    D[k].style('warm')
            s.phase(700)
        for k in range(8):
            if ds.group[k] != before[0][k]:
                G[k].text(ds.group[k])
                G[k].style('warm')
        s.step(cap[p])
    clear()
    L = 1100
    v = ds.before(L)
    assert v == (1, 1, 1) and sum(v) == sum(p < L for p in marked) == 3
    ex.set(text='before(1100) = 1')
    G[2].style('okfill')
    s.phase(800)
    ex.set(text='before(1100) = 1 + 1')
    D[1].style('okfill')
    s.phase(800)
    ex.set(text=f'before(1100) = 1 + 1 + 1 = {sum(v)}', fill=C.G)
    for k in range(12):
        R[k].style('okfill' if ds.bits[17] >> k & 1 else 'ok')
    s.step('查詢第 1100 列之前：`groupPre[2]` = 1、`wordPre[17]` = 1，低 12 個位元裡有 1 個 1，合計 3，就是 300、1030、1095。')
    return s


def layout():
    """方格依對角線重新排列，每條對角線前後各一格 '.'，四個鄰格都在上下兩條對角線。"""
    n = N
    m = 2 * n - 1
    lo = [max(0, n - 1 - d) for d in range(m)] + [0]
    hi = [min(n - 1, 2 * n - 2 - d) for d in range(m)] + [0]
    off, cells = [], 0
    for d in range(m + 1):
        off.append(cells + 1 - lo[d])
        cells += hi[d] - lo[d] + 3
    diag = ['.'] * cells
    for i in range(n):
        for j in range(n):
            diag[off[j - i + n - 1] + i] = GRID[i][j]
    assert cells == n * n + 2 * m + 3
    s = Scene('方格依對角線重新排列，每條對角線一列，前後各一格牆壁；(2, 3) 的右、上鄰格在下一條對角線，左、下鄰格在上一條')
    u, X, Y = 40, 16, 78
    t = _letters(s, X, Y, GRID, u, fs=17)
    s.label(X + 2.5 * u, 14, '方格', fs=16, fill=C.INK, fw=700)
    i, j = 2, 3
    d0 = j - i + n - 1
    near = {(i, j + 1): ('right', 'teal'), (i - 1, j): ('up', 'teal'), (i, j - 1): ('left', 'warm'), (i + 1, j): ('down', 'warm')}
    cw, ch, DX, DY = 36, 28, 322, 42
    s.label(DX + 3.5 * cw, 14, '依對角線重新排列', fs=16, fill=C.INK, fw=700)
    for k in range(-1, n + 1):
        s.mono(DX + (k + 1.5) * cw, DY - 11, k, fs=13, fill=C.MUTED)
    s.label(DX - 30, DY - 11, '列', fs=14, fill=C.MUTED, anchor='end')
    pos = {}
    for d in range(m + 1):
        yy = DY + d * (ch + 2)
        s.mono(DX - 12, yy + ch / 2, f'd = {d}', fs=14, fill=C.V if d == d0 else C.MUTED, anchor='end', fw=700 if d == d0 else 500)
        for k in range(lo[d] - 1, hi[d] + 2):
            ch0 = diag[off[d] + k]
            q = s.cell(DX + (k + 1) * cw, yy, cw - 2, ch, ch0, 'dim' if ch0 == '.' else 'idle', fs=16, rx=4)
            if ch0 != '.':
                pos[k, k + d - n + 1] = q
                assert GRID[k][k + d - n + 1] == ch0
    for (a, b), (_, st) in near.items():
        t[a][b].style(st)
        pos[a, b].style(st)
        assert (b - a + n - 1) - d0 == (1 if st == 'teal' else -1)
    t[i][j].style('on')
    pos[i, j].style('on')
    s.legend(X - 6, Y + 5 * u + 26, [('teal', '右、上：d + 1')], fs=15)
    s.legend(X - 6, Y + 5 * u + 52, [('warm', '左、下：d - 1')], fs=15)
    ax = DX + 7 * cw + 18
    y0, y1 = DY + 4, DY + 10 * (ch + 2) - 6
    s.arrow(ax, y1, ax, y0, stroke=C.T, sw=2.6, head=9)
    s.arrow(ax + 62, y0, ax + 62, y1, stroke=C.O, sw=2.6, head=9)
    s.label(ax + 8, y0 + 40, '第 1 輪', fs=14, fill=C.T, anchor='start', fw=700)
    s.label(ax + 70, y0 + 40, '第 2 輪', fs=14, fill=C.O, anchor='start', fw=700)
    return s
