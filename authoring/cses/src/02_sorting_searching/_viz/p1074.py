from viz import *

P = sorted([2, 3, 1, 5, 2])
cost = lambda p, L: sum(abs(x - L) for x in p)


class _Sticks:
    """木棍畫成由單位方塊疊成的柱子。灰色是長度，橙色是與目標長度 L 的差距，一格的成本是 1。"""

    def __init__(self, s, x, base, p, U, w=44, gap=12, top=None):
        self.s, self.x, self.base, self.p, self.U, self.w, self.gap = s, x, base, p, U, w, gap
        self.right = x + len(p) * (w + gap) - gap
        self.top = top or max(p)
        self.box = [[s.cell(self.cx(i) - w / 2, base - v * U + 1, w, U - 2, '', 'black', fs=16, rx=3)
                     for v in range(1, self.top + 1)] for i in range(len(p))]
        s.line(x - 8, base + 1, self.right + 8, base + 1, stroke=C.LINE2, sw=2)
        for i, v in enumerate(p):
            s.mono(self.cx(i), base + 17, v, fs=15, fill=C.INK3, fw=600)

    def cx(self, i):
        return self.x + i * (self.w + self.gap) + self.w / 2

    def y(self, L):
        return self.base - L * self.U

    def paint(self, L):
        """目標長度是 L 時的樣子，回傳總成本。"""
        n = 0
        for i, v in enumerate(self.p):
            for h, c in enumerate(self.box[i], 1):
                inside, gap = h <= v, min(v, L) < h <= max(v, L)
                c.text('').style('warm' if gap else 'black')
                c.show() if inside or gap else c.hide()
                n += gap
        assert n == cost(self.p, L)
        return n

    def band(self, L):
        """L 升到 L + 1 時掃過的那一層：不超過 L 的木棍多一格，其餘的少一格。"""
        up = 0
        for i, v in enumerate(self.p):
            c = self.box[i][L]
            c.show()
            if v <= L:
                c.text('+1').style('warmfill')
                up += 1
            else:
                c.text('−1').style('ok')
        return up, len(self.p) - up


def _target(s, k, L, color=C.V):
    """目標長度的水平線，右端標出 L 的值。"""
    g = s.g(0, k.y(L))
    g.l = g.line(k.x - 12, 0, k.right + 12, 0, stroke=color, sw=3)
    g.t = g.mono(k.right + 20, 0, f'L = {L}', fs=16, fill=color, anchor='start', fw=700)
    return g


def rise():
    s = Scene('目標長度由 2 升到 3：三根不超過 2 的木棍成本各加 1，兩根超過 2 的木棍成本各減 1，總成本由 5 變成 6')
    U, base = 30, 186
    a, b = _Sticks(s, 44, base, P, U, w=42, gap=8), _Sticks(s, 402, base, P, U, w=42, gap=8)
    ca, cb = a.paint(2), b.paint(3)
    up, down = b.band(2)
    assert (ca, cb, up, down) == (5, 6, 3, 2)
    _target(s, a, 2)
    _target(s, b, 3)
    s.arrow(344, a.y(2.5) - 46, 374, a.y(2.5) - 46, stroke=C.INK3, sw=2)
    s.label(0, base + 42, '成本', fs=14, fill=C.MUTED, anchor='start')
    for k, L in ((a, 2), (b, 3)):
        for i, v in enumerate(P):
            color = C.INK if k is a else C.O if v <= 2 else C.G
            s.mono(k.cx(i), base + 42, abs(v - L), fs=16, fw=700, fill=color)
    s.label((a.x + a.right) / 2, base + 72, f'總成本 {ca}', fs=16, fw=700)
    s.label((b.x + b.right) / 2, base + 72, f'總成本 {ca} + {up} − {down} = {cb}', fs=16, fw=700)
    return s


def run():
    s = Scene('範例的木棍 1 2 2 3 5：目標長度 L 由 1 升到 5，總成本依序是 8、5、6、9、12，最低點在中位數 L = 2')
    U, base, Lmax = 32, 206, max(P)
    k = _Sticks(s, 14, base, P, U)
    line = _target(s, k, 1)
    chart = s.bars(400, base + 1, [cost(P, L) for L in range(1, Lmax + 1)], unit=12, w=38, gap=10, fs=17)
    s.label(400, 24, '總成本', fs=15, fill=C.MUTED, anchor='start')
    s.mono(390, base + 15, 'L', fs=13, fill=C.MUTED, anchor='end')
    for L in range(2, Lmax + 1):
        chart[L].r.hide()
        chart[L].t.hide()
    now = k.paint(1)
    chart[1].style('soft')
    s.step(f'每根柱子是一根木棍，已由短到長排列。紫線是目標長度 L，橙色是柱子與紫線的差距，每格成本 1。L = 1 時共 {now} 格。')
    seen = [now]
    for L in range(1, Lmax):
        k.paint(L)
        chart[L].style('idle')
        s.phase(300)
        up, down = k.band(L)
        s.phase(760)
        line.move(y=k.y(L + 1))
        line.t.set(text=f'L = {L + 1}')
        s.phase(620)
        new = cost(P, L + 1)
        assert new == now + up - down
        chart[L + 1].style('soft')
        chart[L + 1].r.show()
        chart[L + 1].t.show()
        rest = f'其餘 {down} 根離紫線更近，{"各" if down > 1 else ""}減 1'
        s.step(f'紫線由 {L} 升到 {L + 1}。不超過 {L} 的有 {up} 根，離紫線更遠，{"各" if up > 1 else ""}加 1；{rest}。總成本是 {now} + {up} - {down} = {new}。')
        now = new
        seen.append(new)
    assert seen == [8, 5, 6, 9, 12]
    best = P[len(P) // 2]
    k.paint(Lmax)
    chart[Lmax].style('idle')
    line.move(y=k.y(best))
    line.t.set(text=f'L = {best}', fill=C.G)
    line.l.set(stroke=C.G)
    assert k.paint(best) == min(seen) == 5
    for c in k.box[len(P) // 2][:best]:
        c.style('ok')
    chart[best].style('okfill')
    s.step('總成本先降後升，最低點在 L = 2。正中間的木棍 `p[2]` 長度就是 2，也就是中位數。答案是 1 + 0 + 0 + 1 + 3 = 5。')
    return s


def even():
    p = [1, 2, 5, 6]
    n = len(p)
    s = Scene('木棍 1 2 5 6：目標長度在 2 到 5 之間移動時，兩根加 1、兩根減 1，總成本都是 8')
    U, base = 26, 196
    lo, hi = p[n // 2 - 1], p[n // 2]
    y = lambda L: base - L * U
    s.rect(4, y(hi), 268, (hi - lo) * U, fill=C.GL, stroke='none', sw=0)
    k = _Sticks(s, 34, base, p, U, w=44, gap=12)
    for i, v in enumerate(p):
        for h, c in enumerate(k.box[i], 1):
            if h > v:
                c.hide()
    for L in (lo, hi):
        s.line(4, y(L), 272, y(L), stroke=C.G, sw=2.4)
        s.mono(280, y(L), f'L = {L}', fs=16, fill=C.G, anchor='start', fw=700)
    for i, text, color in ((0, '各加 1', C.O), (2, '各減 1', C.G)):
        s.brace(k.cx(i) - 22, k.cx(i + 1) + 22, base + 32, text, down=True, color=color)
    v = [cost(p, L) for L in range(1, 7)]
    assert v == [10, 8, 8, 8, 8, 10] and all(v[L - 1] == min(v) for L in range(lo, hi + 1))
    chart = s.bars(400, base + 1, v, unit=13, w=36, gap=10, fs=17)
    s.label(400, 26, '總成本', fs=15, fill=C.MUTED, anchor='start')
    s.mono(390, base + 15, 'L', fs=13, fill=C.MUTED, anchor='end')
    for L in range(lo, hi + 1):
        chart[L].style('ok')
    return s
