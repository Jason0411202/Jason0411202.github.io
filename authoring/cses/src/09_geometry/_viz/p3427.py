"""3427 Line Segments Trace I：直線依斜率加入堆疊，留下的就是上包絡線由左到右的各段。"""
from fractions import Fraction

from viz import C, Scene, sub

M = 5
SEGS = [(1, 6), (7, 2), (5, 5), (10, 0)]
ANS = [10, 8, 6, 5, 5, 6]
LINES = sorted(((b - a) // M, a) for a, b in SEGS)
assert LINES == [(-2, 10), (-1, 7), (0, 5), (1, 1)]


def _cross(l, r):
    """兩條直線交點的 x 座標。"""
    return Fraction(l[1] - r[1], r[0] - l[0])


def _useless(a, b, c):
    """與程式相同的整數比較，同時核對等價的分數寫法。"""
    left, right = (b[1] - c[1]) * (b[0] - a[0]), (a[1] - b[1]) * (c[0] - b[0])
    assert (left <= right) == (_cross(b, c) <= _cross(a, b))
    return left, right


def _name(l):
    k, b = l
    if k == 0:
        return str(b)
    return {1: '', -1: '-'}.get(k, str(k)) + f'x + {b}'


def _tag(l):
    return f'l{sub(LINES.index(l) + 1)}: {_name(l)}'


def _at(l, x):
    return l[0] * x + l[1]


def _plane(s, unit=62, uy=25):
    return s.plane(40, 24, 0, M, 0, 10, unit=unit, uy=uy, ticks=1, origin='')


def keep():
    """l_2 的範圍不是空的（留下）與空的（移除）並排。"""
    s = Scene('左圖的 l_2 是 -x + 8，在 x = 2 到 x = 3 之間最高，必須留下；右圖的 l_2 是 -x + 7，與 l_3 的交點 x = 2 在與 l_1 的交點 x = 3 左邊，每個位置都有更高的線，可以移除')
    l1, l3 = (-2, 10), (0, 5)
    for k, l2 in enumerate(((-1, 8), (-1, 7))):
        x12, x23 = _cross(l1, l2), _cross(l2, l3)
        stay = x12 < x23
        assert stay == (k == 0)
        p = s.plane(40 + k * 360, 48, 0, M, 0, 10, unit=56, uy=24, ticks=0, step=1)
        s.label(p.x + p.w / 2, 14, f'l{sub(2)} 必須留下' if stay else f'l{sub(2)} 可以移除', fs=16, fill=C.G if stay else C.R, fw=700)
        for l in (l1, l3):
            p.line(k=l[0], b=l[1], style='idle')
        p.line(k=l2[0], b=l2[1], style='warm', dash=None if stay else '6 5', sw=2.6)
        pts = [0, x12, x23, M] if stay else [0, _cross(l1, l3), M]
        ls = [l1, l2, l3] if stay else [l1, l3]
        for a, b, l in zip(pts, pts[1:], ls):
            p.seg((float(a), float(_at(l, a))), (float(b), float(_at(l, b))), 'warm' if l == l2 else 'on', sw=5)
        left = min(x12, x23)
        for x, name, l in ((x12, 'x' + sub(12), l2), (x23, 'x' + sub(23), l2)):
            y = float(_at(l, x))
            X = p.at(float(x), 0)[0]
            s.line(X, p.at(0, y)[1], X, p.y + p.h, stroke=C.LINE2, sw=1.6, dash='4 4')
            p.dot((float(x), y), style='ink', r=5)
            s.label(X + (12 if x == left else -12), p.y + p.h + 17, f'{name} = {x}', fs=15, fill=C.INK3, mono=True, anchor='end' if x == left else 'start')
        for l, t, x, side in ((l1, 'l₁', 0.55, 'ne'), (l3, 'l₃', 4.6, 'n'), (l2, 'l₂', 4.1, 's')):
            p.label((x, _at(l, x)), t, side=side, fs=15, mono=True, fw=700, color=C.O if l == l2 else C.V, d=6)
    return s


class _Stack:
    """右側由下往上疊的直線。"""

    def __init__(self, s, x, y, w=144, h=38, gap=8, cap=4):
        self.s, self.x, self.y, self.w, self.h, self.gap = s, x, y, w, h, gap
        self.items = []
        H = cap * (h + gap) + gap
        s.path(f'M{x - 8} {y - H} V{y} H{x + w + 8} V{y - H}', stroke=C.LINE2, sw=2)
        s.mono(x + w / 2, y + 16, 'hull', fs=15, fill=C.MUTED)

    def slot(self, r):
        return self.x, self.y - (r + 1) * (self.h + self.gap)

    def push(self, l, style='on'):
        c = self.s.cell(self.x, self.y - 250, self.w, self.h, _tag(l), style, fs=16).hide()
        self.s.phase(30)
        c.show()
        c.move(*self.slot(len(self.items)))
        self.items.append((l, c))
        return c

    def pop(self):
        l, c = self.items.pop()
        c.hide()
        return l


def _envelope(hull):
    """上包絡線在 0 到 M 之間的折線點。"""
    cut = [Fraction(0)] + [max(Fraction(0), min(Fraction(M), _cross(a, b))) for a, b in zip(hull, hull[1:])] + [Fraction(M)]
    pts = [(cut[0], _at(hull[0], cut[0]))] + [(x, _at(l, x)) for x, l in zip(cut[1:], hull)]
    return [(float(x), float(y)) for x, y in pts]


def build():
    s = Scene('範例的四條直線依斜率加入堆疊：y = -x + 7 在 y = 5 加入時被移除，最後留下 -2x + 10、5、x + 1')
    p = _plane(s)
    ln = {l: p.line(k=l[0], b=l[1], style='idle') for l in LINES}
    where = {(-2, 10): ((0.35, 9.3), 'ne'), (-1, 7): ((0.2, 6.8), 'sw'), (0, 5): ((0.5, 5), 's'), (1, 1): ((0.7, 1.7), 's')}
    tag = {}
    for i, l in enumerate(LINES):
        pt, side = where[l]
        if l == (-1, 7):
            pt, side = (4.35, _at(l, 4.35)), 's'
        if l == (-2, 10):
            pt, side = (4.45, _at(l, 4.45)), 's'
        tag[l] = p.label(pt, f'l{sub(i + 1)}', side=side, fs=15, mono=True, fw=700, color=C.FAINT, d=6)
    env = [p.seg((0, 0), (1, 1), 'on', sw=5).hide() for _ in LINES]
    mk = [p.dot((0, 0), style='ink', r=5).hide() for _ in '12']
    mt = [s.mono(0, 0, '', fs=14, fill=C.INK3, fw=600, op=0) for _ in '12']
    st = _Stack(s, 440, 236)
    e1 = s.label(440 + 72, 280, '', fs=15, fill=C.INK3, mono=True, op=0, fw=600)

    def draw(hull):
        pts = _envelope(hull)
        for e, a, b in zip(env, pts, pts[1:]):
            e.at(a, b).show()
        for e in env[len(hull):]:
            e.hide()

    def mark(k, x, l, text, side):
        X, Y = p.at(float(x), float(_at(l, x)))
        mk[k].at((float(x), float(_at(l, x)))).show()
        dx, dy = {'ne': (12, -14), 'sw': (-10, 16), 'se': (10, 17)}[side]
        mt[k].set(x=X + dx, y=Y + dy, text=text, text_anchor={'e': 'start', 'w': 'end'}.get(side[-1], 'middle') if len(side) == 2 else 'middle').show()

    def clear():
        for k in (0, 1):
            mk[k].hide()
            mt[k].hide()
        e1.hide()

    for t in mt:
        t.set(text_anchor='middle')
    s.step('四條線段換成直線，依斜率由小到大編號：l_1 是 -2x + 10，l_2 是 -x + 7，l_3 是 5，l_4 是 x + 1。右邊的 `hull` 目前是空的。')

    def push(l, i):
        ln[l].style('ink')
        tag[l].set(fill=C.V)
        st.push(l, 'soft')
        s.phase(520)
        draw([h for h, _ in st.items])

    push(LINES[0], 0)
    s.step('放入 l_1。只有一條線，粗線標出的最大值就是 l_1 本身。')
    push(LINES[1], 1)
    x12 = _cross(LINES[0], LINES[1])
    mark(0, x12, LINES[0], f'x = {x12}', 'ne')
    s.step(f'放入 l_2。兩條線在 x = {x12} 相交，右邊由斜率較大的 l_2 接手。')

    a, b, c = LINES[0], LINES[1], LINES[2]
    left, right = _useless(a, b, c)
    x23 = _cross(b, c)
    assert left <= right and (left, right) == (2, 3)
    ln[c].style('ink')
    tag[c].set(fill=C.V)
    mark(1, x23, c, f'x = {x23}', 'sw')
    s.phase(520)
    tag[b].set(fill=C.R)
    ln[b].style('bad')
    st.items[-1][1].style('bad')
    e1.set(text=f'x{sub(23)} = {x23} ≤ x{sub(12)} = {x12}', fill=C.R).show()
    s.step(f'準備放入 l_3。它與 l_2 相交在 x = {x23}，比 l_1 與 l_2 的交點 x = {x12} 還左邊，所以 l_2 永遠不會是最高的一條，標成紅色。')
    st.pop()
    ln[b].style('dim')
    tag[b].set(fill=C.FAINT)
    clear()
    s.phase(420)
    push(c, 2)
    x13 = _cross(a, c)
    assert x13 == Fraction(5, 2)
    mark(0, x13, c, 'x = 2.5', 'sw')
    s.step('移除 l_2，再放入 l_3。現在 l_1 與 l_3 相鄰，交點在 x = 2.5。')
    d = LINES[3]
    left, right = _useless(a, c, d)
    x34 = _cross(c, d)
    assert left > right and (left, right) == (8, 5) and x34 == 4
    push(d, 3)
    mark(1, x34, c, f'x = {x34}', 'se')
    e1.set(text=f'x{sub(34)} = 4 > x{sub(13)} = 2.5', fill=C.G).show()
    s.step('l_4 與 l_3 相交在 x = 4，在 2.5 的右邊，所以 l_3 在 2.5 到 4 之間是最高的，保留。直接放入 l_4。')
    hull = [h for h, _ in st.items]
    assert hull == [LINES[0], LINES[2], LINES[3]]
    assert [max(_at(l, x) for l in LINES) for x in range(M + 1)] == ANS
    e1.hide()
    for _, c_ in st.items:
        c_.style('on')
    for i in (0, 2, 3):
        ln[LINES[i]].style('idle')
    s.step('四條直線處理完畢。`hull` 由下到上是上包絡線由左到右的三段：x ≤ 2.5 是 l_1，2.5 到 4 是 l_3，4 之後是 l_4。')
    return s


def query():
    hull = [LINES[0], LINES[2], LINES[3]]
    s = Scene('x 由 0 到 5，指標 p 在 hull 的三條直線上只往後移：前三個 x 用 -2x + 10，x = 3 用 5，x = 4、5 用 x + 1，輸出 10 8 6 5 5 6')
    p = _plane(s)
    for l in LINES:
        p.line(k=l[0], b=l[1], style='dim' if l not in hull else 'idle')
    pts = _envelope(hull)
    part = [p.seg(a, b, 'on', sw=4.5) for a, b in zip(pts, pts[1:])]

    def paint(q):
        for i, g in enumerate(part):
            g.p.set(stroke=C.V if i == q else C.VM)

    paint(None)
    v = p.vline(0, 'ink')
    v.set(stroke=C.O, op=0)
    dt = p.dot((0, 10), style='ok', r=7).hide()
    x0 = 430
    cells = [s.cell(x0, 24 + i * 50, 144, 40, _tag(l), 'plain', fs=16) for i, l in enumerate(hull)]
    vals = [s.mono(x0 + 158, 44 + i * 50, '', fs=16, fill=C.INK3, anchor='start', fw=600, op=0) for i in range(3)]
    ptr = s.g(x0 - 14, 44, op=0)
    ptr.path('M-11 -7 L0 0 L-11 7 Z', fill=C.V, stroke='none')
    ptr.mono(-22, 0, 'p', fs=16, fill=C.V, fw=700, anchor='end')
    out = [s.cell(x0 - 24 + i * 46, 214, 40, 38, '', 'ghost', fs=17) for i in range(M + 1)]
    for i, c in enumerate(out):
        s.mono(c.cx, 264, i, fs=13, fill=C.MUTED)
    s.label(x0 - 24, 196, '每個 x 的最大值', fs=14, fill=C.MUTED, anchor='start')
    s.step('右側把 `hull[0]` 畫在最上面，由上到下是上包絡線由左到右的三段。指標 `p` 指向目前最高的直線，x 由 0 往 5 移動時，`p` 只會往後移。')
    q, res = 0, []
    text = {
        0: 'x = 0：l_1 的值是 10，下一條 l_3 是 5，比較小，`p` 不動，輸出 10。',
        1: 'x = 1：l_1 是 8，l_3 仍是 5，`p` 不動，輸出 8。',
        2: 'x = 2：l_1 是 6，l_3 是 5，`p` 不動，輸出 6。',
        3: 'x = 3：l_1 降到 4，l_3 的 5 不小於 4，`p` 往後移一格。再下一條 l_4 是 4，比 5 小，停止。輸出 5。',
        4: 'x = 4：l_4 的值是 5，不小於 l_3 的 5，`p` 再往後移一格，已經是最後一條。輸出 5。',
        5: 'x = 5：`p` 已經在最後一條，l_4 的值是 6，輸出 6。六個輸出依序是 10 8 6 5 5 6，與範例相同。',
    }
    for x in range(M + 1):
        v.at(x).show()
        dt.hide()
        for i, l in enumerate(hull):
            vals[i].set(text=f'= {_at(l, x)}', fill=C.INK3).show()
            if i < q:
                vals[i].hide()
        cells[q].style('on')
        paint(q)
        ptr.show()
        s.phase(560)
        while q + 1 < len(hull) and _at(hull[q + 1], x) >= _at(hull[q], x):
            cells[q].style('dim')
            vals[q].hide()
            q += 1
            ptr.move(y=44 + q * 50)
            cells[q].style('on')
            paint(q)
            s.phase(520)
        best = _at(hull[q], x)
        assert best == max(_at(l, x) for l in LINES)
        res.append(best)
        vals[q].set(fill=C.G)
        dt.at((x, best)).show()
        out[x].text(best).style('ok')
        s.step(text[x])
    assert res == ANS
    return s
