from viz import *

X, K = [4, 1, 5, 3, 3, 2, 4, 1], 3
N, M = len(X), len(X) - K + 1
ANS = [5, 6, 9, 6, 6, 4]


def _spans():
    """單調堆疊，步驟與 AC 程式相同。"""
    l, r, st = [0] * N, [N - 1] * N, []
    for i in range(N):
        while st and X[st[-1]] >= X[i]:
            st.pop()
        if st:
            l[i] = st[-1] + 1
        st.append(i)
    st = []
    for i in reversed(range(N)):
        while st and X[st[-1]] >= X[i]:
            st.pop()
        if st:
            r[i] = st[-1] - 1
        st.append(i)
    return l, r


LO, HI = _spans()
PP = [min(LO[i], HI[i] - K + 1) for i in range(N)]
QQ = [max(LO[i], HI[i] - K + 1) for i in range(N)]
FLAT = [X[i] * min(HI[i] - LO[i] + 1, K) for i in range(N)]
UP = lambda i, s: X[i] * (s + K - LO[i])
DOWN = lambda i, s: X[i] * (HI[i] + 1 - s)
AREA = lambda i, s: X[i] * max(0, min(HI[i], s + K - 1) - max(LO[i], s) + 1)
assert (LO, HI) == ([0, 0, 2, 2, 2, 2, 6, 0], [0, 7, 2, 4, 4, 6, 6, 7])
assert (PP, QQ) == ([-2, 0, 0, 2, 2, 2, 4, 0], [0, 5, 2, 2, 2, 4, 6, 5])
assert [max(AREA(i, s) for i in range(N)) for s in range(M)] == ANS

RISE, FALL, KEEP = C.T, C.O, C.INK3  # 上升段、下降段、水平段


class _Fence:
    """圍籬：寬度 1 的木板緊鄰排列，木板內的數字是高度，底線下方是編號。"""

    def __init__(self, s, x, base, U, H, fs=16):
        self.s, self.x, self.base, self.U, self.H = s, x, base, U, H
        self.top = base - max(X) * H
        self.r = [s.rect(x + i * U, base - v * H, U, v * H, fill=C.PAPER2, stroke=C.LINE2, sw=1.4) for i, v in enumerate(X)]
        self.ad = s.rect(x, base, U, 0, fill=C.VM, stroke=C.V, sw=2.4, fill_opacity=0.65, op=0)
        self.num = [s.mono(self.cx(i), base - H / 2, v, fs=fs, fw=700) for i, v in enumerate(X)]
        s.line(x - 8, base, x + N * U + 8, base, stroke=C.LINE2, sw=2)
        for i in range(N):
            s.mono(self.cx(i), base + 13, i, fs=13, fill=C.MUTED)

    def cx(self, i):
        return self.x + (i + 0.5) * self.U

    def paint(self, i, fill, stroke, num=None):
        self.r[i].set(fill=fill, stroke=stroke)
        if num:
            self.num[i].set(fill=num)

    def paste(self, a, b, h, fill=C.VM, stroke=C.V):
        """在木板 a 到 b 貼上高度 h 的廣告。"""
        assert min(X[a:b + 1]) >= h
        self.ad.set(x=self.x + a * self.U, width=(b - a + 1) * self.U, y=self.base - h * self.H, height=h * self.H,
                    fill=fill, stroke=stroke).show()

    def outline(self, a, b, h, color=C.INK3):
        """廣告不受視窗限制時的最大範圍。"""
        return self.s.rect(self.x + a * self.U, self.base - h * self.H, (b - a + 1) * self.U, h * self.H, fill='none',
                           stroke=color, sw=2.4, dash='7 5')

    def frame(self, t, op=1):
        f = self.s.rect(self.x + t * self.U - 3, self.top - 9, K * self.U + 6, max(X) * self.H + 34, fill='none', stroke=C.V, sw=2.6, rx=8, op=op)
        return f

    def slide(self, f, t):
        f.set(x=self.x + t * self.U - 3)


class _Chart:
    """橫軸是視窗 s，縱軸是面積。"""

    def __init__(self, s, x, base, dx, uy, top=9, fs=15):
        self.s, self.x, self.base, self.dx, self.uy = s, x, base, dx, uy
        self.right = x + (M - 1) * dx
        s.line(x - 14, base, self.right + 14, base, stroke=C.LINE2, sw=2)
        for t in range(M):
            s.line(self.at(t), base - 4, self.at(t), base + 4, stroke=C.LINE2, sw=1.6)
            s.mono(self.at(t), base + 18, t, fs=fs, fill=C.INK3, fw=600)
        s.mono(self.right + 26, base, 's', fs=15, fill=C.MUTED)

    def at(self, t):
        return self.x + t * self.dx

    def y(self, v):
        return self.base - v * self.uy

    def seg(self, t1, v1, t2, v2, color, sw=3, **kw):
        return self.s.line(self.at(t1), self.y(v1), self.at(t2), self.y(v2), stroke=color, sw=sw, cap='round', **kw)

    def dot(self, t, v, color, r=6, **kw):
        return self.s.circle(self.at(t), self.y(v), r, fill=color, stroke=C.WHITE, sw=1.5, **kw)


def _parts(i):
    """木板 i 的三段，裁到 0 ≤ s ≤ M-1 且面積不小於 0：(種類, s1, 面積, s2, 面積)。"""
    out = []
    a, b = max(0, LO[i] - K), PP[i]
    if b >= 0:
        out.append(('up', a, UP(i, a), b, UP(i, b)))
    a, b = max(PP[i], 0), min(QQ[i], M - 1)
    out.append(('flat', a, FLAT[i], b, FLAT[i]))
    a, b = QQ[i], min(M - 1, HI[i] + 1)
    if a <= M - 1:
        out.append(('down', a, DOWN(i, a), b, DOWN(i, b)))
    for _, a, va, b, vb in out:
        assert a <= b and va == AREA(i, a) and vb == AREA(i, b)
    return out


def reach():
    s = Scene('木板 5 的高度是 2，廣告往兩側延伸到比它矮的木板 1 與 7 之前，範圍是 2 到 6；下方列出 8 塊木板各自的範圍')
    U, H, x0 = 54, 20, 96
    f = _Fence(s, x0, 118, U, H, fs=17)
    me = 5
    for i in (LO[me] - 1, HI[me] + 1):
        assert X[i] < X[me]
        f.paint(i, C.RL, C.RM, C.R)
    f.paste(LO[me], HI[me], X[me])
    f.ad.set(stroke='none')
    f.outline(LO[me], HI[me], X[me], C.V)
    f.num[me].set(fill=C.V)
    y0, step = 166, 27
    for i in range(N + 1):
        s.line(x0 + i * U, 146, x0 + i * U, y0 + N * step - 8, stroke=C.PAPER3, sw=1.2)
    s.label(x0 + N * U + 48, 146, '範圍', fs=14, fill=C.MUTED)
    for i in range(N):
        y = y0 + i * step
        on = i == me
        s.label(x0 - 14, y + 9, f'木板 {i}', fs=14, anchor='end', fill=C.V if on else C.INK3, fw=700 if on else None)
        s.rect(x0 + LO[i] * U + 3, y, (HI[i] - LO[i] + 1) * U - 6, 18, fill=C.VM if on else C.PAPER3, stroke=C.V if on else C.LINE2, sw=1.6 if on else 1.2, rx=5)
        s.circle(f.cx(i), y + 9, 4.5, fill=C.V if on else C.INK3, stroke='none', sw=0)
        s.label(x0 + N * U + 48, y + 9, f'{LO[i]} 到 {HI[i]}', fs=15, fill=C.V if on else C.INK3, fw=700 if on else 500)
    return s


def window():
    s = Scene('視窗 s = 2 涵蓋木板 2 到 4：木板 5 的廣告在視窗內的面積是 2 乘 3 等於 6，木板 3 的廣告是 3 乘 3 等於 9，後者是這個視窗的答案')
    t = 2
    for x0, i, fill, stroke in ((24, 5, C.VM, C.V), (366, 3, C.GM, C.G)):
        U, H = 36, 20
        f = _Fence(s, x0, 168, U, H, fs=16)
        a, b = max(LO[i], t), min(HI[i], t + K - 1)
        f.paste(a, b, X[i], fill, stroke)
        f.outline(LO[i], HI[i], X[i])
        f.num[i].set(fill=stroke)
        f.frame(t)
        mid = x0 + N * U / 2
        s.label(mid, 18, f'木板 {i}：高度 {X[i]}，範圍 {LO[i]} 到 {HI[i]}', fs=15, fw=700)
        s.label(x0 + (t + K / 2) * U, f.top - 22, f'視窗 s = {t}', fs=14, fill=C.V, fw=600)
        best = AREA(i, t) == ANS[t]
        s.label(mid - (12 if best else 0), 212, f'交集 {b - a + 1} 塊，面積 {X[i]} × {b - a + 1} = {AREA(i, t)}', fs=16, fw=700, fill=stroke)
        if best:
            s.mark(mid + 116, 212, True, r=10)
    return s


def slide():
    s = Scene('固定木板 5（高度 2、範圍 2 到 6），視窗 s 由 0 移到 5，廣告面積依序是 2 4 6 6 6 4，形成上升、水平、下降三段')
    i, U, H = 5, 60, 18
    f = _Fence(s, 40, 112, U, H, fs=16)
    f.num[i].set(fill=C.V)
    f.outline(LO[i], HI[i], X[i])
    fr = f.frame(0)
    ch = _Chart(s, f.cx(0), 310, U, 21)
    guide = s.line(ch.at(0), 0, ch.at(0), ch.base - 6, stroke=C.V, sw=1.8, dash='4 5', op=0)
    s.label(ch.at(0) - 12, ch.y(6.4), '面積', fs=14, fill=C.MUTED, anchor='end')
    note = s.mono(ch.right + 30, ch.y(3.4), '', fs=17, fw=700, fill=C.V, anchor='start', op=1)
    s.step(f'木板 {i} 的高度是 {X[i]}，黑色虛線框是它的廣告能延伸的範圍，也就是木板 {LO[i]} 到 {HI[i]}。紫框是 k = 3 的視窗，最左邊的木板編號就是 s。下方的座標記錄每個 s 的面積。')
    vals, dots, segs = [], [], []
    caps = ['視窗是木板 0 到 2，只有木板 2 落在虛線框內，面積是 2 × 1 = 2。',
            '視窗向右多涵蓋虛線框內的木板 3，面積增加為 2 × 2 = 4。',
            '視窗的左端對齊虛線框的左端，三塊木板都在框內，面積是 2 × 3 = 6。',
            '視窗整個位在虛線框內，左端失去一塊、右端增加一塊，面積仍是 6。',
            '視窗的右端對齊虛線框的右端，這是最後一個面積為 6 的視窗。',
            '右端新增的木板 7 在虛線框外，左端又失去木板 4，面積減少為 2 × 2 = 4。']
    for t in range(M):
        a, b = max(LO[i], t), min(HI[i], t + K - 1)
        v = AREA(i, t)
        assert v == X[i] * (b - a + 1) and f'= {v}。' in caps[t] or t in (3, 4)
        f.slide(fr, t)
        for d in dots:
            d.set(r=5)
        if t == 0:
            f.paste(a, a, X[i])
            f.ad.set(width=0)
            s.phase(30)
        f.paste(a, b, X[i])
        guide.hide()
        note.set(text=f'{X[i]} × {b - a + 1} = {v}').show()
        s.phase(620)
        if t:
            kind = 'up' if t <= PP[i] else 'flat' if t <= QQ[i] else 'down'
            g = ch.seg(t - 1, vals[-1], t - 1, vals[-1], {'up': RISE, 'flat': KEEP, 'down': FALL}[kind], sw=3.4)
            s.phase(30)
            g.set(x2=ch.at(t), y2=ch.y(v))
            segs.append((kind, g))
        d = ch.dot(t, v, C.V, 7)
        num_ = s.mono(ch.at(t), ch.y(v) - 18, v, fs=17, fw=700, fill=C.V)
        dots.append(d)
        vals.append(v)
        guide.set(x1=ch.at(t), x2=ch.at(t), y1=ch.y(v) + 11).show()
        s.step(f's = {t}：{caps[t]}')
    assert vals == [2, 4, 6, 6, 6, 4]
    fr.hide()
    f.ad.hide()
    guide.hide()
    note.hide()
    for d in dots:
        d.set(r=5)
    for v, name in ((PP[i], 'P'), (QQ[i], 'Q')):
        s.line(ch.at(v), ch.y(6) + 8, ch.at(v), ch.base - 6, stroke=C.V, sw=1.8, dash='4 5')
        s.mono(ch.at(v), ch.base + 42, f'{name} = {v}', fs=16, fw=700, fill=C.V)
    s.label(ch.at(0.4) - 10, ch.y(4.7), '上升', fs=15, fw=700, fill=RISE)
    s.label(ch.at(3), ch.y(6) + 20, '水平', fs=15, fw=700, fill=KEEP)
    s.label(ch.at(5) + 14, ch.y(5.5), '下降', fs=15, fw=700, fill=FALL, anchor='start')
    s.step('面積先沿青線上升，再沿黑線保持不變，最後沿橙線下降。兩個轉折點是 s = 2 與 s = 4，分別記為 P 與 Q。')
    return s


def turn():
    s = Scene('範圍比視窗長的木板 5，先左端對齊再右端對齊，P = 2、Q = 4；範圍比視窗短的木板 2，先右端對齊再左端對齊，P = 0、Q = 2')
    U = 37
    for x0, i, title in ((20, 5, '範圍比視窗長：木板 5'), (366, 2, '範圍比視窗短：木板 2')):
        a, b = LO[i], HI[i]
        X0 = lambda t: x0 + t * U
        s.label(X0(4), 14, title, fs=16, fw=700)
        ev = sorted([(a, '左端'), (b - K + 1, '右端')])
        assert [t for t, _ in ev] == [PP[i], QQ[i]]
        # 橫條外的文字：(左, 右, 上, 下)，格線在這些位置斷開
        gaps = [] if b - a + 1 >= 3 else [(X0(b + 1) + 6, X0(b + 1) + 94, 44, 68)]
        for (t, _), y in zip(ev, (90, 136)):
            x1 = X0(t + K) + 5 if t + K <= 5 else X0(t) - 71
            gaps.append((x1, x1 + 66, y + 3, y + 25))
        for t in range(N + 1):
            y0 = 36
            for _, _, y1, y2 in sorted((g for g in gaps if g[0] < X0(t) < g[1]), key=lambda g: g[2]) + [(0, 0, 172, 172)]:
                s.line(X0(t), y0, X0(t), y1, stroke=C.PAPER3, sw=1.2)
                y0 = y2
        for t in range(N):
            s.mono(X0(t + 0.5), 186, t, fs=13, fill=C.MUTED)
        s.rect(X0(a), 42, (b - a + 1) * U, 28, fill=C.PAPER3, stroke=C.INK3, sw=1.6, rx=3)
        if b - a + 1 >= 3:
            s.label(X0((a + b + 1) / 2), 56, f'範圍 {a} 到 {b}', fs=15, fw=600)
        else:
            s.label(X0(b + 1) + 10, 56, f'範圍 {a} 到 {b}', fs=15, fw=600, anchor='start')
        for (t, side), y, name in zip(ev, (90, 136), 'PQ'):
            s.rect(X0(t), y, K * U, 28, fill=C.VL, stroke=C.V, sw=2, rx=3)
            s.mono(X0(t + K / 2), y + 14, f'{name} = {t}', fs=15, fw=700, fill=C.V)
            x = X0(a) if side == '左端' else X0(b + 1)
            cross = y == 136 and X0(PP[i]) < x < X0(PP[i] + K)  # 會穿過 P 的橫條時分成兩段畫
            for y1, y2 in ((70, 90), (118, 136)) if cross else ((70, y),):
                s.line(x, y1 + 2, x, y2 - 2, stroke=C.V, sw=2.4, dash='4 3')
            right = t + K <= 5
            s.label(X0(t + K) + 9 if right else X0(t) - 9, y + 14, f'{side}對齊', fs=14, fill=C.V, anchor='start' if right else 'end', fw=600)
        w = min(b - a + 1, K)
        s.label(X0(4), 216, f'兩者之間，交集固定是 {w} 塊', fs=16, fw=700)
    return s


def _lines(ch, colors, sw=3):
    """所有木板的三段折線，相同的只畫一次。colors 是上升段、水平段、下降段的顏色。"""
    done, colors = set(), dict(zip(('up', 'flat', 'down'), colors))
    for i in range(N):
        for kind, a, va, b, vb in _parts(i):
            if (kind, a, va, b, vb) in done:
                continue
            done.add((kind, a, va, b, vb))
            if a < b:
                ch.seg(a, va, b, vb, colors[kind], sw)


def envelope():
    s = Scene('8 塊木板的面積折線畫在同一個座標：每個 s 的最高點依序是 5 6 9 6 6 4，就是 6 個視窗的答案')
    ch = _Chart(s, 70, 280, 100, 25, fs=16)
    _lines(ch, (RISE, KEEP, FALL))
    for t in range(M):
        s.line(ch.at(t), ch.base - 6, ch.at(t), ch.y(ANS[t]) + 9, stroke=C.LINE2, sw=1.2, dash='3 5')
    for t, v in enumerate(ANS):
        ch.dot(t, v, C.G, 8)
        s.mono(ch.at(t), ch.y(v) - 20, v, fs=19, fw=700, fill=C.G)
    for text, t, v, anchor in (('木板 3、4', 2.16, 8.95, 'start'), ('木板 5', 3.5, 6.55, 'middle'), ('木板 2', 0.5, 5.5, 'middle'),
                               ('木板 0', 1.07, 0.8, 'start'), ('木板 1、7', 1.55, 2.45, 'middle'), ('木板 6', 5.14, 4, 'start')):
        s.label(ch.at(t), ch.y(v), text, fs=14, fill=C.INK3, anchor=anchor, fw=500)
    s.label(ch.at(0) - 20, ch.y(9), '面積', fs=14, fill=C.MUTED)
    return s


def split():
    s = Scene('木板 5 的三段分別處理：上升段由右往左掃描、到 P 才加入 rise；下降段由左往右、到 Q 才加入 fall；水平段由左往右、到 P 放入 flat、超過 Q 丟掉')
    i, dx, uy = 5, 31, 12
    p, q = PP[i], QQ[i]
    for k, (name, box, kind, color) in enumerate((('rise', '李超線段樹', 'up', RISE), ('fall', '李超線段樹', 'down', FALL), ('flat', 'priority_queue', 'flat', KEEP))):
        x0 = 26 + k * 232
        ch = _Chart(s, x0, 200, dx, uy, fs=14)
        mid = ch.at((M - 1) / 2)
        s.mono(mid, 16, name, fs=19, fw=700, fill=color)
        s.label(mid, 40, box, fs=14, fill=C.MUTED, mono=box.isascii())
        for kd, a, va, b, vb in _parts(i):
            ch.seg(a, va, b, vb, color if kd == kind else C.LINE, 3.6 if kd == kind else 2.4)
        if kind == 'up':
            ch.seg(p, UP(i, p), p + 2, UP(i, p + 2), C.R, 2.2, dash='5 5')
            s.label(ch.at(p + 2) + 6, ch.y(UP(i, p + 2)) + 26, '高估', fs=14, fill=C.R, fw=600, anchor='start')
            a, b, at, text = M - 1, 0, p, 's = P 時加入'
        elif kind == 'down':
            ch.seg(q, DOWN(i, q), q - 2, DOWN(i, q - 2), C.R, 2.2, dash='5 5')
            s.label(ch.at(q - 2) - 6, ch.y(DOWN(i, q - 2)) + 26, '高估', fs=14, fill=C.R, fw=600, anchor='end')
            a, b, at, text = 0, M - 1, q, 's = Q 時加入'
        else:
            a, b, at, text = 0, M - 1, p, 's = P 時放入'
        ch.dot(at, 6, color, 7)
        s.mono(ch.at(at) + 12, ch.base - 15, 'Q' if kind == 'down' else 'P', fs=16, fw=700, fill=color)
        if kind == 'flat':
            s.line(ch.at(q), ch.y(6) + 10, ch.at(q), ch.base - 6, stroke=color, sw=1.6, dash='4 4')
            s.mono(ch.at(q) + 12, ch.base - 15, 'Q', fs=16, fw=700, fill=color)
            ch.dot(q, 6, color, 7)
            s.label(ch.at(q) + 2, ch.y(6) - 18, '超過 Q 丟掉', fs=13, fill=C.INK3)
        s.line(ch.at(at), ch.y(6) + 10, ch.at(at), ch.base - 6, stroke=color, sw=1.6, dash='4 4')
        s.arrow(ch.at(a), 240, ch.at(b), 240, stroke=C.V, sw=2.4, head=8)
        s.label(mid, 258, '掃描方向', fs=14, fill=C.V, fw=600)
        s.label(mid, 284, text, fs=15, fw=700, fill=color)
    return s


def rise():
    s = Scene('第一趟掃描：s 由 5 往 0，在 s = P 加入上升段的直線並查詢最大值，ans 依序填入 0 4 0 9 6 5')
    ch = _Chart(s, 100, 226, 84, 20, fs=16)
    _lines(ch, (C.PAPER3,) * 3, 2.6)
    sweep = s.line(ch.at(M - 1) + 48, 20, ch.at(M - 1) + 48, ch.base + 4, stroke=C.V, sw=2.4)
    s.label(ch.at(0) - 34, ch.y(9.4), '面積', fs=14, fill=C.MUTED)
    OY = 268
    s.mono(ch.at(0) - 40, OY + 19, 'ans', fs=15, fill=C.MUTED, anchor='end')
    out = [s.cell(ch.at(t) - 25, OY, 50, 38, '', 'ghost', fs=19) for t in range(M)]
    s.step('灰線是 8 塊木板的面積折線，紫線是掃描到的 s，由右往左移動。每到一個 s，先加入 P = s 的上升段直線，再查詢所有直線在紫線上的最大值，存進 `ans[s]`。')
    place = {(6,): (3.55, 3.7, 'end'), (3, 4): (0.86, 7.1, 'end'), (5,): (1.32, 2.2, 'start'), (2,): (-0.36, 5, 'end'), (1, 7): (-0.36, 3, 'end')}
    active, ans, marks = [], [0] * M, []
    for t in range(M - 1, -1, -1):
        for e in marks:
            e.hide()
        marks = []
        sweep.set(x1=ch.at(t), x2=ch.at(t))
        s.phase(420)
        new = [i for i in range(N) if PP[i] == t]
        groups = {}
        for i in new:
            groups.setdefault((LO[i], X[i]), []).append(i)
        grow = []
        for (_, _), ids in groups.items():
            i = ids[0]
            a = max(0, LO[i] - K)
            v = UP(i, t)
            assert v == FLAT[i]
            if a < t:
                grow.append((ch.seg(t, v, t, v, RISE, 3.4), a, UP(i, a)))
            else:
                ch.dot(t, v, RISE, 5)
            px, py, anchor = place[tuple(ids)]
            s.label(ch.at(px), ch.y(py), '木板 ' + '、'.join(map(str, ids)), fs=14, fill=RISE, anchor=anchor, fw=600)
        active += new
        if grow:
            s.phase(120)
        for g, a, v in grow:
            g.set(x2=ch.at(a), y2=ch.y(v))
        if new:
            s.phase(720)
        vals = sorted({UP(i, t) for i in active if UP(i, t) >= 0} | {0})
        best = max(vals)
        for v in vals:
            if v == best or v > 0:
                marks.append(ch.dot(t, v, RISE if v == best else C.TM, 8 if v == best else 6))
                nx, ny = {5: (14, -14), 4: (14, -14), 3: (-22, -13), 0: (-13, 0)}.get(t, (14, 0 if v == best else 7))
                marks.append(s.mono(ch.at(t) + nx, ch.y(v) + ny, v, fs=17 if v == best else 15, fw=700,
                                    fill=RISE if v == best else C.MUTED, anchor='start' if nx > 0 else 'end'))
        ans[t] = best
        s.phase(420)
        out[t].text(best).style('teal')
        s.step({5: 's = 5：沒有木板的 P 等於 5，樹中只有初始的直線 y = 0，`ans[5]` = 0。',
                4: 's = 4：加入木板 6 的直線，在紫線上的值是 4，`ans[4]` = 4。',
                3: 's = 3：沒有新的直線。木板 6 的直線在這裡降到 0，`ans[3]` = 0。',
                2: 's = 2：加入木板 3、4、5 的直線。木板 3、4 的值是 3 × 3 = 9，木板 5 是 2 × 3 = 6，最大值是 9。',
                1: 's = 1：沒有新的直線。木板 3、4 的值降到 3 × 2 = 6，木板 5 降到 2 × 2 = 4，最大值是 6。',
                0: 's = 0：加入木板 1、2、7 的直線，值是 3、5、3。先前的直線在這裡都不超過 3，最大值是木板 2 的 5。'}[t])
    assert ans == [5, 6, 9, 0, 4, 0]
    sweep.hide()
    for e in marks:
        e.hide()
    s.step('第一趟結束，木板 0 的 P = -2 小於 0，沒有加入。`ans` 目前是 5 6 9 0 4 0，等第二趟再與另外兩段取最大值。')
    return s


def sweep():
    s = Scene('第二趟掃描：s 由 0 往 5，下降段在 Q 加入 fall，水平段在 P 放入 flat，與第一趟的結果取最大值，答案是 5 6 9 6 6 4')
    U, H = 60, 15
    f = _Fence(s, 40, 96, U, H, fs=15)
    fr = f.frame(0, op=0)
    ch = _Chart(s, f.cx(0), 284, U, 15, fs=15)
    _lines(ch, (C.TM, C.PAPER3, C.PAPER3), 2.4)
    line = s.line(ch.at(0), 124, ch.at(0), ch.base + 4, stroke=C.V, sw=2.2, op=0)
    s.label(ch.at(0) - 14, ch.y(9), '面積', fs=14, fill=C.MUTED, anchor='end')
    first = [5, 6, 9, 0, 4, 0]
    OY = 316
    out = [s.cell(ch.at(t) - 21, OY, 42, 34, first[t], 'teal', fs=17) for t in range(M)]
    s.mono(ch.at(0) - 32, OY + 17, 'ans', fs=15, fill=C.MUTED, anchor='end')
    PX = ch.right + 44
    vr = s.var(PX, 146, 'rise', '', w=44, h=32, namew=50, style='teal')
    vf = s.var(PX, 188, 'fall', '', w=44, h=32, namew=50, style='warm')
    vk = s.var(PX, 230, 'flat', '', w=44, h=32, namew=50, style='plain')
    vk.box.r.set(stroke=KEEP, sw=1.8)
    heap = s.queue(20, 388, 7, w=58, h=34, gap=6, title='flat 的內容：面積, Q（最左邊是堆頂）', key=lambda v: (-v[0], -v[1]), style='idle', fs=16)
    s.step('第二趟由左往右掃描，`ans` 先存著第一趟的青色結果。橙色的下降段在 s = Q 時加入 `fall`，黑色的水平段在 s = P 時放入 `flat`。右邊三格是三段在 s 的最大值。')
    pick = {0: (2, 2, 5), 1: (2, 3, 3), 2: (2, 4, 3), 3: (3, 5, 2), 4: (4, 6, 2), 5: (6, 6, 4)}
    active, ans, marks, fresh = [], [], [], []
    segs = {}
    for t in range(M):
        for e in marks:
            e.hide()
        marks = []
        for g in fresh:
            g.set(sw=2.4)
        fresh = []
        for k, (_, q) in enumerate(heap.values()):
            heap[k].style('dim' if q < t else 'idle')  # 灰色是已經過期、還埋在堆中的項目
        for v in (vr, vf, vk):
            v.set('')
        f.ad.hide()
        f.slide(fr, t)
        fr.show()
        line.set(x1=ch.at(t), x2=ch.at(t)).show()
        s.phase(420)
        # 加入下降段與水平段
        new = [i for i in range(N) if QQ[i] == t]
        put = [i for i in range(N) if max(PP[i], 0) == t]
        grow = []
        for kind, i in [('down', i) for i in new] + [('flat', i) for i in put]:
            down = kind == 'down'
            f_ = (lambda u, i=i: DOWN(i, u)) if down else (lambda u, i=i: FLAT[i])
            b = min(M - 1, HI[i] + 1 if down else QQ[i])
            key = (kind, b, f_(t), f_(b))
            if key in segs:
                continue
            if b > t:
                segs[key] = g = ch.seg(t, f_(t), t, f_(t), FALL if down else KEEP, 3.6)
                fresh.append(g)
                grow.append((g, b, f_(b)))
            else:
                segs[key] = ch.dot(t, f_(t), FALL if down else KEEP, 4.5)
        active += new
        if grow:
            s.phase(120)
        for g, b, v in grow:
            g.set(x2=ch.at(b), y2=ch.y(v))
        if new:
            s.phase(720)
        for i in put:
            heap.push((FLAT[i], QQ[i]), f'{FLAT[i]}, {QQ[i]}', 'soft')
        if put:
            s.phase(620)
        # 丟掉過期的堆頂
        gone = []
        while heap.values()[0][1] < t:
            heap[0].style('bad')
            s.phase(420)
            gone.append(heap.pop())
            s.phase(320)
        fall = max([0] + [DOWN(i, t) for i in active])
        keep = heap.values()[0][0]
        vr.set(first[t])
        vf.set(fall)
        vk.set(keep)
        heap[0].style('soft' if heap.values()[0] in [(FLAT[i], QQ[i]) for i in put] else 'plain').r.set(stroke=KEEP, sw=2.4)  # 堆頂是深色外框
        marks += [ch.dot(t, first[t], RISE, 6), ch.dot(t, fall, FALL, 6), ch.dot(t, keep, KEEP, 6)]
        s.phase(520)
        best = max(first[t], fall, keep)
        ans.append(best)
        a, b, h = pick[t]
        assert t <= a <= b <= t + K - 1 and (b - a + 1) * h == best
        marks.append(ch.dot(t, best, C.G, 8))
        out[t].text(best).style('ok')
        f.paste(a, b, h, C.GM, C.G)
        s.step({0: 's = 0：加入木板 0 的下降段，值是 4；放入木板 0、1、2、7 的水平段，堆頂是 5。與青色的 5 取最大，答案是 5。',
                1: 's = 1：沒有新的線。`rise` 的 6 最大，答案是 6。灰色的 4, 0 已經過期，但不在堆頂，先留在 `flat` 裡。',
                2: 's = 2：加入木板 2、3、4 的下降段，放入木板 3、4、5 的水平段。木板 3、4 的三段在這裡都是 9，答案是 9。',
                3: 's = 3：堆頂的兩筆 9 都是 Q = 2，已經過期，依序彈出後堆頂變成木板 5 的 6。`fall` 也是 6，答案是 6。',
                4: 's = 4：加入木板 5 的下降段，放入木板 6 的水平段。`fall` 與 `flat` 都是 6，答案是 6。',
                5: 's = 5：加入木板 1、7 的下降段，值是 3。堆頂的 6 與 5 依序過期彈出，堆頂變成木板 6 的 4。三段的最大值是 4。'}[t])
    assert ans == ANS
    for e in marks:
        e.hide()
    fr.hide()
    line.hide()
    f.ad.hide()
    for v in (vr, vf, vk):
        v.hide()
    for g in fresh:
        g.set(sw=2.4)
    for c in out:
        c.style('okfill')
    for k, (_, q) in enumerate(heap.values()):
        heap[k].style('dim' if q < M - 1 else 'idle')
    s.step('六個視窗的答案依序是 5 6 9 6 6 4，與範例的輸出相同。')
    return s
