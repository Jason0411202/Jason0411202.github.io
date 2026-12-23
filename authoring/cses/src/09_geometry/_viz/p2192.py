"""2192 Point in Polygon：射線穿過奇數條邊就在內部；下端點算、上端點不算，等同把射線稍微抬高。"""
from fractions import Fraction

from viz import C, Scene, arrow_d

POLY = [(1, 1), (4, 2), (3, 5), (1, 4)]
TESTS = [((2, 3), 'INSIDE'), ((3, 1), 'OUTSIDE'), ((1, 3), 'BOUNDARY')]


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _on(a, b, p):
    return _cross(a, b, p) == 0 and all(min(a[k], b[k]) <= p[k] <= max(a[k], b[k]) for k in (0, 1))


def _edges(poly):
    """依輸入順序的每條邊，端點換成由下往上。"""
    return [(a, b) if a[1] <= b[1] else (b, a) for a, b in zip(poly, poly[1:] + poly[:1])]


def _hit(a, b, p):
    """射線穿過邊 ab 的兩個條件，a 是下端點。"""
    return a[1] <= p[1] < b[1], _cross(a, b, p) > 0


def _solve(poly, p):
    """與程式相同的判斷，回傳是否在邊上、被計入的邊、輸出。"""
    boundary, hits = False, []
    for k, (a, b) in enumerate(_edges(poly)):
        boundary |= _on(a, b, p)
        if all(_hit(a, b, p)):
            hits.append(k)
    return boundary, hits, 'BOUNDARY' if boundary else 'INSIDE' if len(hits) % 2 else 'OUTSIDE'


def _at_y(a, b, y):
    """邊 ab 在高度 y 的 x 座標。"""
    return a[0] + Fraction(b[0] - a[0]) * (Fraction(y) - a[1]) / (b[1] - a[1])


def vertex():
    s = Scene('自訂的多邊形，從 p 往右的射線依序通過三個頂點：第一個頂點的兩條邊都在上方，第二個都在下方，第三個一條在上、一條在下；只算下端點時依序計 2、0、1 次，與稍微抬高的射線穿過的邊相同')
    poly = [(0, 0), (4, 0), (6, 3), (8, 0), (9, 3), (8, 6), (5, 6), (3, 3), (1, 6), (0, 6)]
    q, h, tops = (1, 3), Fraction(18, 5), [(3, 3), (6, 3), (9, 3)]
    es = _edges(poly)
    boundary, hits, ans = _solve(poly, q)
    assert not boundary and ans == 'INSIDE'
    # 抬高後的射線不通過頂點，穿過的邊恰好是只算下端點時計入的邊
    lifted = [k for k, (a, b) in enumerate(es) if a[1] < h < b[1] and _at_y(a, b, h) > q[0]]
    assert lifted == hits and len(hits) == 3
    p = s.plane(24, 22, -0.3, 10.4, -0.2, 6.2, unit=44, uy=32, ticks=0, axes=False)
    p.poly(poly, 'pale', op=0.9, edge=False)
    for k, (a, b) in enumerate(es):
        p.seg(a, b, 'on' if k in hits else 'ink', sw=5 if k in hits else 3)
    for y, dash in ((3, None), (3.6, '5 4')):
        p.lines.path(arrow_d(*p.at(1, y), *p.at(10.3, y), head=9), stroke=C.O, sw=2.6, dash=dash, cap='round', join='round')
    for k in hits:
        p.dots.circle(*p.at(float(_at_y(*es[k], h)), 3.6), 5, fill=C.WHITE, stroke=C.V, sw=2.4)
    for t in tops:
        p.dot(t, style='warm', r=6)
    p.dot(q, 'p', side='s', style='ink', r=6, fs=17)
    p.dot((1, 3.6), style='open', r=4.5)
    p.label((2.1, 0.9), '內部', side='n', fs=15, color=C.V, d=0, fw=600)
    right = p.at(10.4, 0)[0] + 6
    s.label(right, p.at(0, 3)[1] + 2, '射線', fs=15, fill=C.O, anchor='start', fw=600)
    s.label(right, p.at(0, 3.6)[1] - 2, '稍微抬高的射線', fs=15, fill=C.O, anchor='start', fw=600)
    y = p.y + p.h + 22
    kinds = {(2, 0): '兩條邊都在上方', (0, 2): '兩條邊都在下方', (1, 1): '一上一下'}
    for t in tops:
        near = [e for e in es if t in e]
        up = sum(a == t for a, _ in near)
        s.label(p.at(*t)[0], y, kinds[up, len(near) - up], fs=15, fill=C.INK3, fw=500)
    rules = [('兩端都算', lambda a, b: a[1] <= 3 <= b[1]), ('兩端都不算', lambda a, b: a[1] < 3 < b[1]), ('只算下端點', lambda a, b: a[1] <= 3 < b[1])]
    for r, (name, ok) in enumerate(rules):
        cy = y + 34 + r * 34
        cnt = [sum(ok(*e) for e in es if t in e) for t in tops]
        total = sum(ok(*e) for e in es if e[0][1] < e[1][1] and _at_y(*e, 3) > q[0])
        assert total == sum(cnt) and cnt == [[2, 2, 2], [0, 0, 0], [2, 0, 1]][r]
        good = total % 2 == 1
        if good:
            s.rect(p.x - 4, cy - 16, 716, 32, fill=C.GL, stroke=C.GM, sw=1.4, rx=8)
        s.label(p.x + 6, cy, name, fs=15, anchor='start', fw=600)
        for t, v in zip(tops, cnt):
            s.mono(p.at(*t)[0], cy, v, fs=18, fw=700, fill=C.G if good else C.INK3)
        s.mark(right + 10, cy, good, r=10)
        s.label(right + 28, cy, f'共 {total} 次，{"奇數，在內部" if good else "偶數，誤判為外部"}', fs=15, anchor='start', fw=600, fill=C.G if good else C.R)
    return s


def run():
    s = Scene('範例的四邊形與三個查詢點：(2, 3) 向右的射線穿過一條邊而在內部，(3, 1) 的射線沒有穿過任何邊而在外部，(1, 3) 落在邊上而在邊界')
    es = _edges(POLY)
    p = s.plane(30, 36, 0, 5.6, 0, 5.6, unit=44, origin='O')
    p.poly(POLY, 'pale', op=0.9, edge=False)
    segs = [p.seg(a, b, 'ink', sw=4) for a, b in es]
    arrows = [p.vec(a, b, 'on', head=13, sw=4.6).hide() for a, b in es]
    for k, (pt, side) in enumerate((((2.2, 1.4), 's'), ((3.5, 3.5), 'e'), ((2, 4.5), 'n'), ((1, 2.1), 'w')), 1):
        p.label(pt, f'邊 {k}', side=side, fs=14, d=9, fw=600)
    X, end = [384 + 50 * k for k in range(4)], 566
    for y in range(1, 6):
        s.line(p.x + p.w + 14, p.at(0, y)[1], end, p.at(0, y)[1], stroke=C.PAPER3, sw=1)
    s.label(352, 15, 'y 範圍', fs=14, fill=C.MUTED, anchor='end')
    bars, vals, adds = [], [], []
    for k, (a, b) in enumerate(es):
        lo, hi = p.at(0, a[1])[1], p.at(0, b[1])[1]
        s.label(X[k], 15, f'邊 {k + 1}', fs=15, fw=600)
        bars.append((s.line(X[k], lo, X[k], hi, stroke=C.INK3, sw=5), s.circle(X[k], lo, 6.5, fill=C.INK3, stroke=C.WHITE, sw=1.4),
                     s.circle(X[k], hi, 6, fill=C.WHITE, stroke=C.INK3, sw=2.6)))
        vals.append(s.mono(X[k], 284, '', fs=17, fw=700))
        adds.append(s.mono(X[k], 316, '', fs=17, fw=700))
    for y, t in ((284, '外積'), (316, '計入')):
        s.label(352, y, t, fs=15, fill=C.INK3, anchor='end', fw=500)
    ray = s.path('M0 0', stroke=C.O, sw=2.8, cap='round', join='round')
    ring = p.dots.circle(*p.at(11 / 3, 3), 7, fill=C.WHITE, stroke=C.G, sw=3).hide()
    q = p.dot(TESTS[0][0], 'p', side='nw', style='warm', r=7, fs=17)
    x0 = 586
    counter = s.var(x0, 28, 'counter', 0, w=64, h=34, fs=17, namew=82, style='plain')
    bound = s.var(x0, 70, 'boundary', 'false', w=64, h=34, fs=16, namew=82, style='plain')
    s.label(x0, 142, '輸出', fs=14, fill=C.MUTED, anchor='start')
    outs = []
    for r, (t, _) in enumerate(TESTS):
        s.mono(x0, 172 + r * 38, f'({t[0]}, {t[1]})', fs=15, anchor='start', fill=C.INK3)
        outs.append(s.cell(x0 + 62, 157 + r * 38, 84, 30, '', 'ghost', fs=14))

    def paint(k, color):
        """直條的顏色：紫是目前的邊，綠是計入，淺灰是不計入。"""
        for n, name in zip(bars[k], ('stroke', 'fill', 'stroke')):
            n.set(**{name: color})

    def aim(pt, side):
        """換到另一個查詢點，清掉上一個點的結果。"""
        q.at(pt)
        x, y = p.at(*pt)
        ray.set(d=arrow_d(x + 11, y, end, y, head=9))
        ring.hide()
        dx, dy, anchor = {'nw': (-9, -14, 'end'), 's': (0, 19, 'middle'), 'w': (-12, 0, 'end')}[side]
        q.t.set(x=dx, y=dy, text_anchor=anchor)
        counter.set(0, 'plain')
        bound.set('false', 'plain')
        for k in range(4):
            paint(k, C.INK3)
            segs[k].style('ink')
            arrows[k].style('on').hide()
            vals[k].set(text='')
            adds[k].set(text='')

    def check(k, pt, n):
        """檢查第 k 條邊，n 是目前的 counter，回傳新的 counter。"""
        a, b = es[k]
        inside, right = _hit(a, b, pt)
        c = _cross(a, b, pt)
        if inside:
            vals[k].set(text=c, fill=C.V if c > 0 else C.T if c < 0 else C.O)
        else:
            vals[k].set(text=c, fill=C.FAINT)
        if inside and right:
            adds[k].set(text='+1', fill=C.G)
            paint(k, C.G)
            segs[k].style('ok')
            ring.show()
            counter.set(n + 1, 'on')
            return n + 1
        adds[k].set(text='0', fill=C.FAINT)
        return n

    aim(TESTS[0][0], 'nw')
    s.step('橙色是第 1 個點 p = (2, 3) 與它向右的射線。右邊的直條是每條邊涵蓋的 y 範圍，下端實心代表算在內，上端空心代表不算。')
    pt, want = TESTS[0]
    n = 0
    notes = ['邊 1 涵蓋 y = 1 到 2，射線的高度是 3，比上端還高，碰不到這條邊，不計入。',
             '邊 2 涵蓋 y = 2 到 5，高度 3 在範圍內。外積 5 是正的，p 在箭頭的左側，代表邊在 p 的右方，射線穿過它，`counter` 變成 1。',
             '邊 3 涵蓋 y = 4 到 5，射線的高度 3 比下端還低，碰不到這條邊，不計入。',
             '邊 4 涵蓋 y = 1 到 4，高度 3 在範圍內。但外積 -3 是負的，p 在箭頭的右側，代表邊在 p 的左方，向右的射線碰不到它，不計入。']
    assert [_cross(*e, pt) for e in es] == [5, 5, -3, -3]
    for k in range(4):
        if k:
            arrows[k - 1].hide()
            counter.set(n, 'plain')
            if k - 1 not in _solve(POLY, pt)[1]:
                paint(k - 1, C.LINE2)
        paint(k, C.V)
        arrows[k].show()
        s.phase(640)
        n = check(k, pt, n)
        s.step(notes[k])
    arrows[3].hide()
    paint(3, C.LINE2)
    assert n == 1 and _solve(POLY, pt) == (False, [1], want)
    counter.set(n, 'soft')
    outs[0].text(want).style('ok')
    s.step('四條邊都檢查完畢，p 不在任何一條邊上，`counter` = 1 是奇數，所以 (2, 3) 在內部，輸出 `INSIDE`。')

    pt, want = TESTS[1]
    aim(pt, 's')
    assert [_cross(*e, pt) for e in es] == [-2, 4, -8, -6] and [_hit(*e, pt)[0] for e in es] == [True, False, False, True]
    s.phase(800)
    for k in (0, 3):
        arrows[k].show()
        paint(k, C.V)
    n = 0
    for k in range(4):
        n = check(k, pt, n)
        if k in (1, 2):
            paint(k, C.LINE2)
    s.step('第 2 個點 p = (3, 1)。邊 1 與邊 4 的下端點高度也是 1，算在範圍內，但外積 -2 與 -6 都是負的，兩條邊都在 p 的左方，不計入。')
    for k in (0, 3):
        arrows[k].hide()
        paint(k, C.LINE2)
    assert n == 0 and _solve(POLY, pt) == (False, [], want)
    counter.set(n, 'soft')
    outs[1].text(want).style('ok')
    s.step('p 不在任何一條邊上，`counter` = 0 是偶數，所以 (3, 1) 在外部，輸出 `OUTSIDE`。')

    pt, want = TESTS[2]
    aim(pt, 'w')
    assert [_cross(*e, pt) for e in es] == [6, 8, -2, 0]
    s.phase(800)
    n = 0
    for k in range(3):
        n = check(k, pt, n)
        if k != 1:
            paint(k, C.LINE2)
    s.step('第 3 個點 p = (1, 3)，射線的高度又是 3。邊 1 與邊 3 不在範圍內；邊 2 的外積 8 是正的，射線穿過它，`counter` 變成 1。')
    counter.set(n, 'plain')
    paint(3, C.O)
    arrows[3].style('warm').show()
    s.phase(640)
    n = check(3, pt, n)
    bound.set('true', 'warm')
    s.step('邊 4 的外積是 0，而且 p 的座標介於兩個端點之間，代表 p 恰好在邊 4 上，`boundary` 變成 `true`。外積不是正的，不計入 `counter`。')
    assert n == 1 and _solve(POLY, pt) == (True, [1], want)
    outs[2].text(want)
    for c in outs:
        c.style('okfill')
    s.step('先看 `boundary`，它是 `true`，所以輸出 `BOUNDARY`。若只看 `counter` = 1 是奇數，(1, 3) 會被誤判為內部。三個輸出與範例相同。')
    return s
