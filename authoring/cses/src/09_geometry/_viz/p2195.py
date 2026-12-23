"""2195 Convex Hull：排序後以堆疊建出下凸包與上凸包，最後兩點與新點右轉時彈出最後一點，共線的點保留。"""
import math

from viz import C, Scene

PTS = sorted([(2, 1), (2, 5), (3, 3), (4, 3), (4, 4), (6, 3)])
ANS = {(2, 1), (2, 5), (4, 4), (6, 3)}


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _hull(p):
    """與程式相同的兩輪掃描。回傳 (完成的 hull, 每一輪的外積檢查 [(a, b, c, 外積)], 每一輪移除終點之前的 hull)。"""
    p, hull, checks, full = list(p), [], [], []
    for _ in range(2):
        start, log = len(hull), []
        for c in p:
            while len(hull) - start >= 2:
                v = _cross(hull[-2], hull[-1], c)
                log.append((hull[-2], hull[-1], c, v))
                if v >= 0:
                    break
                hull.pop()
            hull.append(c)
        full.append(list(hull))
        checks.append(log)
        hull.pop()
        p.reverse()
    return hull, checks, full


HULL, CHECKS, FULL = _hull(PTS)
assert HULL == [(2, 1), (6, 3), (4, 4), (2, 5)] and set(HULL) == ANS
assert [[v for *_, v in log] for log in CHECKS] == [[-4, -2, 2, -2, -4], [2, -1, 3, -3, 0, 8]]
assert FULL == [[(2, 1), (6, 3)], [(2, 1), (6, 3), (4, 4), (2, 5), (2, 1)]]


def _name(q):
    return f'({q[0]}, {q[1]})'


def _par(v):
    return f'({v})' if v < 0 else str(v)


SIDE = {(2, 1): 's', (2, 5): 'ne', (3, 3): 'n', (4, 3): 'se', (4, 4): 'ne', (6, 3): 'e'}


def _ahead(a, b, k):
    """由 a 走到 b 之後，再往同一個方向前進長度 k 的位置。"""
    d = math.dist(a, b)
    return b[0] + (b[0] - a[0]) / d * k, b[1] + (b[1] - a[1]) / d * k


def _short(p, a, b, gap=9):
    """線段 ab 的終點往回縮 gap 像素，箭頭才不會被點蓋住。"""
    L = math.dist(p.at(*a), p.at(*b))
    return a, (b[0] - (b[0] - a[0]) * gap / L, b[1] - (b[1] - a[1]) * gap / L)


def _free(p, q, others):
    """點 q 周圍離所有連線最遠的方向（畫布上的角度），用來放標籤。"""
    x, y = p.at(*q)
    used = [math.atan2(p.at(*r)[1] - y, p.at(*r)[0] - x) for r in others]
    gap = lambda t: min(abs((t - u + math.pi) % (2 * math.pi) - math.pi) for u in used)
    return max((math.pi * k / 8 for k in range(16)), key=lambda t: round(gap(t), 6))


class _Board:
    """左邊是平面與目前的折線，中間是堆疊 hull，右邊是外積的計算。"""

    def __init__(self, s, base=(), side=SIDE):
        self.s = s
        self.p = p = s.plane(40, 34, 1, 7, 0, 6, unit=54, uy=50)
        self.dots = {q: p.dot(q, _name(q), side=side[q], style='open', r=6, fs=13) for q in PTS}
        self.edges = [p.seg((2, 1), (6, 3), 'on').hide() for _ in range(5)]
        self.ahead = p.seg((2, 1), (6, 3), 'idle', dash='4 5', sw=2, op=0)
        self.new = p.seg((2, 1), (6, 3), 'warm', dash='7 5', op=0)
        self.arc = p.turn((2, 1), (6, 3), (4, 4), r=30, style='bad').hide()
        self.tray = s.tray(404, 124, 5, w=80, h=34, gap=6, vertical=True)
        s.mono(self.tray.x + self.tray.width / 2, self.tray.y + self.tray.height + 17, 'hull', fs=15, fill=C.INK3, fw=600)
        self.tag = {k: s.mono(self.tray.x + self.tray.width + 13, 0, k, fs=16, fill=C.INK3, fw=700, op=0) for k in 'ab'}
        self.mark = {k: s.mono(0, 0, k, fs=17, fill=C.INK3, fw=700, op=0) for k in 'abc'}
        x = 536
        self.lines = [s.mono(x, 60 + 25 * i + (10 if i > 2 else 0) + (10 if i > 4 else 0), '', fs=15, fill=C.INK3, anchor='start', fw=600, op=0) for i in range(6)]
        self.verdict = s.label(x, 236, '', fs=19, fill=C.R, anchor='start', fw=700, op=0)
        self.chain, self.cells, self.base = [], [], len(base)
        for q in base:
            self.cells.append((q, s.cell(*self.tray.slot(len(self.cells)), 80, 34, _name(q), 'ok', fs=15)))

    def draw(self):
        """依目前的折線重畫線段。"""
        pairs = list(zip(self.chain, self.chain[1:]))
        for e, ab in zip(self.edges, pairs):
            e.at(*ab).show()
        for e in self.edges[len(pairs):]:
            e.hide()

    def calm(self):
        """收起上一次檢查的標示，留在折線上的點恢復紫色。"""
        for n in [self.ahead, self.new, self.arc, self.verdict, *self.tag.values(), *self.mark.values(), *self.lines]:
            n.hide()
        for d in self.dots.values():
            d.t.show()
        for q in self.chain:
            self.dots[q].style('on')
        for _, c in self.cells[self.base:]:
            c.style('soft')

    def coming(self, c):
        self.dots[c].style('warm')

    def check(self, a, b, c, v):
        """畫出 a → b → c 的轉彎與外積的計算。"""
        color = C.R if v < 0 else C.G
        far = _ahead(a, b, 0.95)
        self.new.at(b, c).show()
        self.ahead.at(b, far).show(1 if v else 0)
        self.arc.at(b, far, c).style('bad' if v < 0 else 'ok').show(1 if v else 0)
        for k, r in (('a', -2), ('b', -1)):
            cell = self.cells[r][1]
            self.tag[k].set(y=cell.y + cell.h / 2).show()
        # 三個點改標成 a、b、c，與右側的算式對應；標籤放在沒有線經過的方向
        prev = self.chain[-3:-2]
        mid = [(far[0] + c[0]) / 2, (far[1] + c[1]) / 2]
        near = {'a': [b] + prev, 'b': [a, far, c, mid], 'c': [b]}
        for k, q in zip('abc', (a, b, c)):
            t = _free(self.p, q, near[k])
            x, y = self.p.at(*q)
            color_ = {'a': C.V, 'b': C.R if v < 0 else C.V, 'c': C.O}[k]
            self.mark[k].set(x=x + 19 * math.cos(t), y=y + 19 * math.sin(t), fill=color_).show()
            self.dots[q].t.hide()
        u, w = (b[0] - a[0], b[1] - a[1]), (c[0] - a[0], c[1] - a[1])
        text = [f'a = {_name(a)}', f'b = {_name(b)}', f'c = {_name(c)}', f'b - a = {_name(u)}', f'c - a = {_name(w)}',
                f'{_par(u[0])}·{_par(w[1])} - {_par(u[1])}·{_par(w[0])}']
        assert u[0] * w[1] - u[1] * w[0] == v
        for n, t in zip(self.lines, text):
            n.set(text=t, fill=C.O if t[0] == 'c' and t[2] == '=' else C.INK3).show()
        self.verdict.set(text=f'= {v}，' + ('右轉' if v < 0 else '左轉' if v else '共線'), fill=color).show()
        if v < 0:
            self.dots[b].style('bad')
            self.cells[-1][1].style('bad')

    def pop(self):
        q, c = self.cells.pop()
        assert q == self.chain.pop()
        c.hide()
        self.dots[q].style('dim')
        self.draw()

    def push(self, q):
        x, y = self.tray.slot(len(self.cells))
        c = self.s.cell(x, self.tray.y - 44, 80, 34, _name(q), 'soft', fs=15).hide()
        self.s.phase(30)
        c.show()
        c.move(x, y)
        self.cells.append((q, c))
        self.chain.append(q)
        self.dots[q].style('on')
        self.new.hide()
        self.draw()


def _play(b, order, log, caps):
    """依序加入 order 的點；log 是外積檢查，caps 是每一步的說明。右轉時先停在標成紅色的畫面，下一步才彈出。"""
    log, caps, s = iter(log), iter(caps), b.s
    b.push(order[0])
    s.phase(480)
    b.push(order[1])
    s.step(next(caps))
    for c in order[2:]:
        b.calm()
        b.coming(c)
        s.phase(480)
        while len(b.chain) >= 2:
            a, m, c2, v = next(log)
            assert (a, m, c2) == (*b.chain[-2:], c) and v == _cross(a, m, c)
            b.check(a, m, c, v)
            if v >= 0:
                s.phase(760)
                b.push(c)
                s.step(next(caps))
                break
            s.step(next(caps))
            b.calm()
            b.coming(c)
            b.pop()
            s.phase(560)
        else:
            b.push(c)
            s.step(next(caps))
    assert next(log, None) is None and next(caps, None) is None


def why():
    a, c = (0, 1), (4, 3)
    s = Scene('a、c 固定，b 在三個不同的高度：在連線 ac 的下方 2 格時左轉，外積是 8，b 在三角形的下緣上；在上方 2 格時右轉，外積是 -8，下緣是 ac，b 在下緣的上方；恰好在連線上時外積是 0')
    for k, (b, title, note) in enumerate((((2, 0), '左轉：b 留下', 'b 在下緣上'), ((2, 4), '右轉：b 移除', 'b 在下緣的上方'), ((2, 2), '共線：b 留下', 'b 在下緣上'))):
        v = _cross(a, b, c)
        assert v == (8, -8, 0)[k]
        good = v >= 0
        color = C.G if good else C.R
        p = s.plane(30 + k * 236, 52, -0.4, 4.4, -0.7, 4.7, unit=38, axes=False, ticks=0)
        p.base.hide()
        s.label(p.x + p.w / 2, 14, title, fs=17, fill=color, fw=700)
        p.poly([a, b, c], 'soft', op=0.9, edge=False)
        low = [a, b, c] if good else [a, c]
        for q, r in zip(low, low[1:]):
            p.seg(q, r, 'ok', sw=9).p.set(stroke=C.GM)
        if v > 0:
            p.seg(a, c, 'idle', dash='4 5', sw=2)
        for q, r in ((a, b), (b, c)):
            p.vec(*_short(p, q, r), 'on' if good else 'bad', sw=2.6, head=10)
        if v:
            far = _ahead(a, b, 1.1)
            p.seg(b, far, 'idle', dash='4 5', sw=2)
            p.turn(b, far, c, r=26, style='ok' if good else 'bad')
        for q, name, side in ((a, 'a', 'w'), (c, 'c', 'e'), (b, 'b', 's' if k == 0 else 'n')):
            p.dot(q, name, side=side, style='on' if name != 'b' or good else 'bad', r=6, fs=17)
        (ux, uy), (wx, wy) = (b[0] - a[0], b[1] - a[1]), (c[0] - a[0], c[1] - a[1])
        assert ux * wy - uy * wx == v
        cx, y = p.x + p.w / 2, p.y + p.h
        s.mono(cx, y + 16, f'b = {_name(b)}', fs=15, fill=C.INK3, fw=600)
        s.label(cx, y + 42, f'外積 {_par(ux)}·{_par(wy)} - {_par(uy)}·{_par(wx)} = {v}', fs=16, fill=color, fw=700)
        s.label(cx, y + 68, note, fs=15, fill=C.INK3)
    return s


def join():
    s = Scene('範例的凸包切成兩段：綠色的下凸包由最左點 (2, 1) 走到最右點 (6, 3)，紫色的上凸包由 (6, 3) 經過 (4, 4)、(2, 5) 走回 (2, 1)。兩段各去掉終點再接起來，四個點各出現一次')
    p = s.plane(40, 34, 1, 7, 0, 6, unit=48, uy=44)
    p.poly(HULL, 'pale', op=0.7, edge=False)
    low, up = FULL[0], FULL[1][1:]
    assert low[-1] == up[0] and up[-1] == low[0]
    for chain, style in ((low, 'ok'), (up, 'on')):
        for a, b in zip(chain, chain[1:]):
            p.vec(*_short(p, a, b), style, sw=3.2, head=11)
    for q in PTS:
        p.dot(q, _name(q), side='s' if q == (4, 3) else SIDE[q], style='ink' if q in ANS else 'dim', r=6, fs=13)
    s.label(p.at(4.6, 0)[0], p.at(0, 1.55)[1], '下凸包', fs=15, fill=C.G, fw=700, anchor='start')
    s.label(p.at(3.4, 0)[0], p.at(0, 4.95)[1], '上凸包', fs=15, fill=C.V, fw=700, anchor='start')
    x0, w, h, gap = 452, 60, 34, 8

    def row(y, title, pts, styles):
        s.label(x0, y - 16, title, fs=15, fill=C.INK3, anchor='start', fw=600)
        return [s.cell(x0 + i * (w + gap), y, w, h, _name(q), st, fs=14) for i, (q, st) in enumerate(zip(pts, styles))]

    a = row(56, '下凸包', low, ['ok', 'bad'])
    b = row(142, '上凸包', up, ['soft', 'soft', 'soft', 'bad'])
    for c in (a[-1], b[-1]):
        s.line(c.x + 6, c.y + h - 5, c.x + w - 6, c.y + 5, stroke=C.R, sw=2)
    s.label(a[-1].x + w + 14, a[-1].cy, '去掉終點', fs=14, fill=C.R, anchor='start', fw=600)
    s.label(b[-1].cx, b[-1].y + h + 14, '去掉終點', fs=14, fill=C.R, fw=600)
    assert low[:-1] + up[:-1] == HULL
    row(236, '接起來', HULL, ['ok', 'soft', 'soft', 'soft'])
    return s


def lower():
    s = Scene('第一輪由左往右建下凸包：(2, 5)、(3, 3)、(4, 4)、(4, 3) 依序因為右轉而從堆疊彈出，最後剩下 (2, 1) 與 (6, 3)')
    b = _Board(s)
    s.step('六個點依 x 由小到大排序，x 相同時依 y 由小到大，之後依序加入。堆疊 `hull` 存放目前折線上的點，最上面是最後加入的點。')
    _play(b, PTS, CHECKS[0], [
        '放入 (2, 1) 與 (2, 5)。放入之前，堆疊還沒有兩個點，沒有轉彎可以檢查。紫線是目前的折線。',
        '準備加入橙色的 c = (3, 3)。折線由 a 走到 b = (2, 5) 之後右轉，外積是 -4，所以 b 不在下凸包上，標成紅色。',
        '彈出 (2, 5)。堆疊只剩一點，不必再檢查，放入 (3, 3)。',
        '準備加入 c = (4, 3)。折線在 b = (3, 3) 右轉，外積是 -2，b 標成紅色。',
        '彈出 (3, 3)，堆疊只剩一點，放入 (4, 3)。',
        '加入 c = (4, 4)。折線在 b = (4, 3) 左轉，外積是 2，沒有點要彈出，直接放入。',
        '準備加入 c = (6, 3)。折線在 b = (4, 4) 右轉，外積是 -2，b 標成紅色。',
        '彈出 (4, 4)，再檢查新的最後兩點。折線在 b = (4, 3) 也是右轉，外積是 -4，b 同樣標成紅色。',
        '彈出 (4, 3)，堆疊只剩一點，放入 (6, 3)。',
    ])
    b.calm()
    assert b.chain == FULL[0] and all(_cross(*b.chain, q) >= 0 for q in PTS)
    b.edges[0].style('ok')
    for q, c in b.cells:
        c.style('ok')
        b.dots[q].style('ok')
    s.step('六個點都處理完。綠線就是下凸包，由最左邊的 (2, 1) 走到最右邊的 (6, 3)，其他的點都在它的上方。')
    return s


def upper():
    s = Scene('第二輪由右往左建上凸包：(4, 3) 與 (3, 3) 因為右轉而彈出，(4, 4) 的外積是 0 而保留，移除終點之後 hull 由下到上是 (2, 1)、(6, 3)、(4, 4)、(2, 5)')
    b = _Board(s, base=FULL[0][:-1], side={**SIDE, (3, 3): 's'})
    p, tray = b.p, b.tray
    p.seg(*FULL[0], 'ok', sw=3.2)
    y = tray.slot(0)[1] - tray.gap / 2
    s.line(tray.x - 4, y, tray.x + tray.width + 4, y, stroke=C.O, sw=2, dash='5 4')
    s.mono(tray.x - 8, y - 9, 'start', fs=13, fill=C.O, anchor='end', fw=600)
    b.dots[2, 1].style('ok')
    order = PTS[::-1]
    s.step('綠線是第一輪完成的下凸包，它的終點 (6, 3) 已經移除，`hull` 只剩 (2, 1)。這一輪由右往左重新加入六個點，只檢查 `start` 虛線以上的部分。')
    _play(b, order, CHECKS[1], [
        '放入 (6, 3) 與 (4, 4)。(6, 3) 是下凸包的終點，也是上凸包的起點。',
        '加入 c = (4, 3)。折線在 b = (4, 4) 左轉，外積是 2，直接放入。',
        '準備加入 c = (3, 3)。折線在 b = (4, 3) 右轉，外積是 -1，b 標成紅色。',
        '彈出 (4, 3)，再檢查新的最後兩點。折線在 b = (4, 4) 左轉，外積是 3，放入 c = (3, 3)。',
        '準備加入 c = (2, 5)。折線在 b = (3, 3) 右轉，外積是 -3，b 標成紅色。',
        '彈出 (3, 3)，再檢查新的最後兩點。a、b、c 共線，外積是 0，所以 b = (4, 4) 保留，放入 c = (2, 5)。',
        '加入 c = (2, 1)。折線在 b = (2, 5) 左轉，外積是 8，直接放入。折線回到了下凸包的起點。',
    ])
    b.calm()
    assert [q for q, _ in b.cells] == FULL[1]
    b.cells[-1][1].style('bad')
    s.phase(620)
    b.cells.pop()[1].hide()
    assert [q for q, _ in b.cells] == HULL
    for q, c in b.cells:
        c.style('ok')
        b.dots[q].style('ok')
    for e in b.edges:
        e.style('ok')
    s.step('終點 (2, 1) 與 `hull` 最下面的點重複，所以移除。剩下 4 個綠色的點就是答案，灰色的點在凸包內部。輸出順序與範例不同，但題目不限順序。')
    return s
