"""2190 Line Segment Intersection：端點依它在另一條直線的哪一側上色，兩組端點都不同色才相交；四點共線時改看投影。"""
import re
from fractions import Fraction

from viz import SIDES, C, Scene, sub

P1, P2 = (1, 1), (5, 3)
TESTS = [((1, 2), (4, 3), 'NO'), ((1, 1), (4, 3), 'YES'), ((2, 3), (4, 1), 'YES'), ((2, 4), (4, 1), 'YES'), ((3, 2), (7, 4), 'YES')]
# 外積的正負號 → 點的樣式、格子的樣式：正（左側）是紫、負（右側）是青、0（在直線上）是橙
DOT = {1: 'on', -1: 'teal', 0: 'warm'}
CELL = {1: 'soft', -1: 'teal', 0: 'warm'}


def _name(t):
    """圖內文字的 p_1 換成下標數字，說明文字則由網站轉換。"""
    return re.sub(r'p_(\d)', lambda m: 'p' + sub(m[1]), t)


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _sgn(v):
    return (v > 0) - (v < 0)


def _four(p1, p2, p3, p4):
    return _cross(p1, p2, p3), _cross(p1, p2, p4), _cross(p3, p4, p1), _cross(p3, p4, p2)


def _meet(p1, p2, p3, p4):
    """兩條直線的交點，兩條直線不平行。"""
    d1, d2, _, _ = _four(p1, p2, p3, p4)
    t = Fraction(d1, d1 - d2)
    return tuple(p3[k] + (p4[k] - p3[k]) * t for k in (0, 1))


def _on(a, b, x):
    return _cross(a, b, x) == 0 and all(min(a[k], b[k]) <= x[k] <= max(a[k], b[k]) for k in (0, 1))


def _overlap(a1, a2, b1, b2):
    a1, a2, b1, b2 = min(a1, a2), max(a1, a2), min(b1, b2), max(b1, b2)
    return max(a1, b1) <= min(a2, b2)


def _solve(p1, p2, p3, p4):
    """與程式相同的判斷。"""
    d1, d2, d3, d4 = _four(p1, p2, p3, p4)
    if d1 == 0 and d2 == 0:
        return _overlap(p1[0], p2[0], p3[0], p4[0]) and _overlap(p1[1], p2[1], p3[1], p4[1])
    return _sgn(d1) * _sgn(d2) <= 0 and _sgn(d3) * _sgn(d4) <= 0


def _half(p, a, b, side):
    """繪圖區裡位於直線 ab 左側（side=1）或右側（side=-1）的部分。"""
    box, out = [(p.x0, p.y0), (p.x1, p.y0), (p.x1, p.y1), (p.x0, p.y1)], []
    for q, r in zip(box, box[1:] + box[:1]):
        s, t = side * _cross(a, b, q), side * _cross(a, b, r)
        if s >= 0:
            out.append(q)
        if s * t < 0:
            k = s / (s - t)
            out.append((q[0] + (r[0] - q[0]) * k, q[1] + (r[1] - q[1]) * k))
    return out


def _f(q):
    return float(q[0]), float(q[1])


def _side(d, side, far=0):
    """把點的標籤換到另一個方向，far 是再往外移的距離。"""
    dx, dy, anchor = SIDES[side]
    k = d.r + 4 + far
    d.t.set(x=dx * k, y=dy * (k + d.fs * 0.42), text_anchor=anchor)


def both():
    s = Scene('三組自訂的線段：兩組端點都分在另一條直線的兩側時，兩條直線的交點 X 同時在兩條線段上；只有一組分在兩側時，X 只在其中一條線段上；兩組都在同一側時，X 不在任何一條線段上')
    p1, p2 = (0, 1), (4, 3)
    cases = [((1, 4), (3, 0), '兩組都不同色', {'p_1': 's', 'p_2': 'se', 'p_3': 'nw', 'p_4': 'e'}),
             ((5, 5), (7, 3), '只有一組不同色', {'p_1': 's', 'p_2': 'se', 'p_3': 'ne', 'p_4': 'sw'}),
             ((3, 7), (5, 5), '兩組都同色', {'p_1': 's', 'p_2': 'se', 'p_3': 'w', 'p_4': 'w'})]
    for k, (p3, p4, title, side) in enumerate(cases):
        d = _four(p1, p2, p3, p4)
        x = _meet(p1, p2, p3, p4)
        in34, in12 = _on(p3, p4, x), _on(p1, p2, x)
        assert (_sgn(d[0]) * _sgn(d[1]) <= 0) == in34 and (_sgn(d[2]) * _sgn(d[3]) <= 0) == in12 and 0 not in d
        assert (in34, in12) == ((True, True), (True, False), (False, False))[k]
        p = s.plane(20 + k * 246, 44, -0.4, 8, -0.6, 7.8, unit=25.5, ticks=0, axes=False)
        s.label(p.x + p.w / 2, 18, title, fs=16, fw=700, fill=C.G if in34 and in12 else C.R)
        for a, b in ((p1, p2), (p3, p4)):
            p.line(a, b, style='idle', dash='5 4')
            p.seg(a, b, 'ink', sw=4)
        for q, name, v in zip((p3, p4, p1, p2), ('p_3', 'p_4', 'p_1', 'p_2'), d):
            p.dot(q, _name(name), side=side[name], style=DOT[_sgn(v)], r=6, fs=18)
        X, Y = p.at(*_f(x))
        ok = in34 and in12
        p.dots.circle(X, Y, 6, fill=C.G if ok else C.WHITE, stroke=C.WHITE if ok else C.INK3, sw=2)
        p.dots.mono(X + 14 if k == 0 else X + 2, Y + (0 if k == 0 else 19), 'X', fs=16, fill=C.G if ok else C.INK3, fw=700, anchor='start' if k == 0 else 'middle')
        y = p.y + p.h + 22
        for r, (a, b, good) in enumerate((('p_3', 'p_4', in34), ('p_1', 'p_2', in12))):
            s.mark(p.x + 16, y + r * 27, good, r=9)
            s.mono(p.x + 32, y + r * 27, _name(f'{a}、{b} {"不同色" if good else "同色"}'), fs=16, anchor='start', fw=500)
        note = 'X 在兩條線段上' if ok else 'X 只在一條線段上' if in34 else 'X 不在任何一條上'
        s.label(p.x + 7, y + 58, f'{note}，{"相交" if ok else "不相交"}', fs=15, anchor='start', fw=700, fill=C.G if ok else C.R)
    return s


def _bars(s, p, a, b, c, d):
    """兩條線段在 x 軸下方與 y 軸左方的投影：第一條紫色、第二條青色。"""
    for (q, r), color, k in (((a, b), C.V, 0), ((c, d), C.T, 1)):
        o = 9 + k * 9
        (x1, y1), (x2, y2) = p.at(*q), p.at(*r)
        for v in (0, 1):
            if v == 0:
                u1, u2, w = min(x1, x2), max(x1, x2), p.y + p.h + o
                s.line(u1, w, u2 + (0.01 if u1 == u2 else 0), w, stroke=color, sw=6, cap='round')
            else:
                u1, u2, w = min(y1, y2), max(y1, y2), p.x - o
                s.line(w, u1, w, u2, stroke=color, sw=6, cap='round')


def collinear():
    s = Scene('同一條直線上的三組線段與它們在 x 軸、y 軸上的投影：斜線重疊時兩個方向的投影都重疊；斜線分開時兩個方向都分開；垂直線分開時 x 方向的投影仍然重疊，只有 y 方向分開')
    cases = [('斜線，有重疊', (P1, P2) + TESTS[4][:2]),
             ('斜線，沒有重疊', ((1, 1), (3, 2), (5, 3), (7, 4))),
             ('垂直線，沒有重疊', ((4, 0), (4, 2), (4, 3), (4, 5)))]
    for k, (title, q) in enumerate(cases):
        assert _four(*q) == (0, 0, 0, 0)
        ox, oy = (_overlap(*(t[v] for t in q)) for v in (0, 1))
        assert (ox, oy) == ((True, True), (False, False), (True, False))[k] and _solve(*q) == (ox and oy) == (k == 0)
        p = s.plane(44 + k * 244, 46, 0, 8, 0, 5.4, unit=24.5, ticks=0, names=('', ''))
        s.label(p.x + p.w / 2, 18, title, fs=16, fw=700, fill=C.G if ox and oy else C.R)
        if k == 0:
            lo, hi = (3, 2), (5, 3)
            for pts in ([(3, 0), (5, 0), hi, lo], [(0, 2), lo, hi, (0, 3)]):
                p.poly(pts, 'ok', op=0.9, edge=False)
        else:
            for t in q:
                p.seg(t, (t[0], 0), 'idle', dash='3 4', sw=1.4)
                p.seg(t, (0, t[1]), 'idle', dash='3 4', sw=1.4)
        p.line(q[0], q[1], style='idle')
        p.seg(q[0], q[1], 'on', sw=9 if k == 0 else 5)
        p.seg(q[2], q[3], 'teal', sw=4 if k == 0 else 5)
        _bars(s, p, *q)
        y = p.y + p.h + 44
        for r, (v, good) in enumerate((('x', ox), ('y', oy))):
            iv = [f'[{min(a[r], b[r])}, {max(a[r], b[r])}]' for a, b in (q[:2], q[2:])]
            s.mark(p.x - 16, y + r * 27, good, r=9)
            s.mono(p.x + 2, y + r * 27, v, fs=16, anchor='start', fw=700)
            s.mono(p.x + 24, y + r * 27, iv[0], fs=15, anchor='start', fw=700, fill=C.V)
            s.mono(p.x + 88, y + r * 27, iv[1], fs=15, anchor='start', fw=700, fill=C.T)
        s.label(p.x - 25, y + 58, '兩個方向都重疊，相交' if k == 0 else '兩個方向都分開，不相交' if k == 1 else 'y 方向分開，不相交', fs=15, anchor='start', fw=700,
                fill=C.G if k == 0 else C.R)
    return s


def run():
    s = Scene(_name('範例的五筆測試：依序以直線 p_1p_2 與直線 p_3p_4 檢查另一條線段的兩個端點，第 1 筆同側而不相交，第 2 到 4 筆通過兩組檢查，第 5 筆四點共線而投影重疊'))
    p = s.plane(48, 26, 0, 8, 0, 5, unit=43, origin='O')
    ln = p.line(P1, P2, style='idle')
    halves = {}
    for k, (a, b) in enumerate([(P1, P2)] + [t[:2] for t in TESTS[1:4]]):
        halves[k] = [p.poly(_half(p, a, b, side), st, op=0.6, edge=False).hide() for side, st in ((1, 'pale'), (-1, 'teal'))]
    g12 = p.seg(P1, P2, 'ink', sw=4.5)
    g34 = p.seg(*TESTS[0][:2], 'ink', sw=4.5).hide()
    same = p.seg((3, 2), (5, 3), 'ok', sw=9).hide()
    d1p, d2p = p.dot(P1, _name('p_1'), side='sw', r=6, fs=18), p.dot(P2, _name('p_2'), side='sw', r=6, fs=18)
    d3p, d4p = p.dot(TESTS[0][0], _name('p_3'), side='nw', r=6, fs=18).hide(), p.dot(TESTS[0][1], _name('p_4'), side='nw', r=6, fs=18).hide()
    _side(d1p, 's')
    _side(d2p, 'se')
    ring = p.dots.circle(*p.at(*P1), 12, fill='none', stroke=C.G, sw=3).hide()
    x0 = 448
    head = s.label(x0, 22, '', fs=16, anchor='start', fw=700)
    rows = []
    for r, (t, names) in enumerate((('p_3、p_4 在直線 p_1p_2 的哪一側', ('d1', 'd2')), ('p_1、p_2 在直線 p_3p_4 的哪一側', ('d3', 'd4')))):
        y = 44 + r * 76
        lab = s.mono(x0, y + 8, _name(t), fs=16, fill=C.INK3, anchor='start', fw=500)
        cells = [s.var(x0 + c * 104, y + 22, n, '', w=54, h=34, fs=16, namew=32, style='plain') for c, n in enumerate(names)]
        marks = [s.mark(x0 + 222, y + 39, good, r=11).hide() for good in (True, False)]
        rows.append((lab, cells, marks))
    proj = [s.label(x0, 204 + r * 24, t, fs=15, anchor='start', fw=600, fill=C.G, op=0) for r, t in
            enumerate(('x：[1, 5] 與 [3, 7] 重疊', 'y：[1, 3] 與 [2, 4] 重疊'))]
    outs = s.arr(x0, 252, [''] * 5, size=50, gap=6, h=30, style='ghost', fs=15)
    s.label(x0 - 12, 267, '輸出', fs=14, fill=C.MUTED, anchor='end')
    for g in halves[0]:
        g.show()
    s.step('粗線是第一條線段 p_{1}p_{2}，五筆都相同，灰線是它的延長線。紫色區域在左側，外積為正；青色區域在右側，外積為負。')

    def fill(r, vals):
        """填入一組外積，並標出這一組有沒有通過。"""
        for v, d in zip(rows[r][1], vals):
            v.set(d, CELL[_sgn(d)])
        good = _sgn(vals[0]) * _sgn(vals[1]) <= 0
        rows[r][2][0 if good else 1].show()
        rows[r][2][1 if good else 0].hide()
        return good

    def clear():
        ring.hide()
        for d in (d1p, d2p, d3p, d4p):
            d.style('ink')
        for _, cells, marks in rows:
            for v in cells:
                v.set('', 'plain')
            for m in marks:
                m.hide()

    def base(k):
        """改以第 k 組半平面為準：0 是直線 p_1p_2，其餘是第 k + 1 筆的直線 p_3p_4。"""
        for j, gs in halves.items():
            for g in gs:
                g.show() if j == k else g.hide()
        ln.at(*((P1, P2) if k == 0 else TESTS[k][:2]))
        rows[0][0].set(fill=C.INK if k == 0 else C.FAINT)
        rows[1][0].set(fill=C.FAINT if k == 0 else C.INK)

    sides = {0: ('nw', 'nw'), 1: ('nw', 'nw'), 2: ('ne', 'ne'), 3: ('ne', 'ne'), 4: ('nw', 'nw')}
    first = {1: '第 2 筆的 p_3 與 p_1 重合，恰好在直線 p_{1}p_{2} 上，`d1` = 0；p_4 在左側，`d2` = 2。兩點沒有嚴格落在同一側，這一組通過。',
             2: '第 3 筆的 `d1` = 6、`d2` = -6，一正一負，p_3 與 p_4 分在直線 p_{1}p_{2} 的兩側，這一組通過。',
             3: '第 4 筆的 `d1` = 10、`d2` = -6，p_3 與 p_4 同樣分在直線 p_{1}p_{2} 的兩側，這一組通過。'}
    second = {1: '改以直線 p_{3}p_{4} 為準：p_1 在直線上，`d3` = 0；p_2 在右側，`d4` = -2。這一組也通過，公共點是 (1, 1)，輸出 `YES`。',
              2: '改以直線 p_{3}p_{4} 為準：`d3` = -6、`d4` = 6，p_1 與 p_2 也分在兩側。兩組都通過，兩條線段交於 (3, 2)，輸出 `YES`。',
              3: '改以直線 p_{3}p_{4} 為準：`d3` = -9、`d4` = 7，p_1 與 p_2 也分在兩側。兩組都通過，綠圈是交點，輸出 `YES`。'}
    want = {0: (4, 2, -3, -1), 1: (0, 2, 0, -2), 2: (6, -6, -6, 6), 3: (10, -6, -9, 7), 4: (0, 0, 0, 0)}
    for k, (p3, p4, ans) in enumerate(TESTS):
        d = _four(P1, P2, p3, p4)
        assert d == want[k] and _solve(P1, P2, p3, p4) == (ans == 'YES')
        clear()
        _side(d1p, 's')
        base(0)
        head.set(text=f'第 {k + 1} 筆：{p3} 到 {p4}')
        g34.at(p3, p4).show()
        for q, pt, side in ((d3p, p3, sides[k][0]), (d4p, p4, sides[k][1])):
            q.at(pt).show()
            _side(q, side)
        s.phase(620)
        d3p.style(DOT[_sgn(d[0])])
        d4p.style(DOT[_sgn(d[1])])
        good = fill(0, d[:2])
        if k == 0:
            assert not good
            for v, t in zip(rows[1][1], d[2:]):
                v.set(t, 'dim')
            outs[1].text(ans).style('bad')
            s.step('第 1 筆的 `d1` = 4、`d2` = 2 都是正的，p_3 與 p_4 在同一側，整條線段碰不到直線 p_{1}p_{2}。不必再看 `d3`、`d4`，輸出 `NO`。')
        elif k < 4:
            assert good
            s.step(first[k])
            for q in (d3p, d4p):
                q.style('ink')
            base(k)
            s.phase(620)
            d1p.style(DOT[_sgn(d[2])])
            d2p.style(DOT[_sgn(d[3])])
            assert fill(1, d[2:])
            x = _meet(P1, P2, p3, p4)
            assert _on(P1, P2, x) and _on(p3, p4, x)
            assert x == ((1, 1), (3, 2), (Fraction(13, 4), Fraction(17, 8)))[k - 1]
            cx, cy = p.at(*_f(x))
            ring.set(cx=cx, cy=cy).show()
            if x == P1:  # 綠圈套在 p_1 與 p_3 上，標籤往外移
                _side(d1p, 's', 7)
                _side(d3p, 'nw', 5)
            outs[k + 1].text(ans).style('ok')
            s.step(second[k])
        else:
            for q in (d1p, d2p):
                q.style('warm')
            fill(1, d[2:])
            for _, _, marks in rows:
                for m in marks:
                    m.hide()
            for g in halves[0]:
                g.hide()
            rows[1][0].set(fill=C.INK)
            s.step('第 5 筆的四個外積都是 0，四個點在同一條直線上。外積分不出兩條線段有沒有重疊，改看它們在 x 與 y 方向的投影。')
            for a, b, st, o in ((P1, P2, C.V, 0), (p3, p4, C.T, 1)):
                (x1, y1), (x2, y2) = p.at(*a), p.at(*b)
                s.line(x1, p.y + p.h + 27 + o * 9, x2, p.y + p.h + 27 + o * 9, stroke=st, sw=6, cap='round')
                s.line(p.x - 24 - o * 9, y1, p.x - 24 - o * 9, y2, stroke=st, sw=6, cap='round')
            g12.style('on')
            g12.p.set(sw=4.5)
            g34.style('teal')
            g34.p.set(sw=4.5)
            s.phase(700)
            same.show()
            for t in proj:
                t.show()
            outs[5].text(ans).style('ok')
            assert _overlap(1, 5, 3, 7) and _overlap(1, 3, 2, 4)
            s.step('紫色是 p_{1}p_{2} 的投影，青色是 p_{3}p_{4} 的投影，兩個方向都重疊。綠色是兩條線段重疊的部分，輸出 `YES`。五個輸出與範例相同。')
    return s
