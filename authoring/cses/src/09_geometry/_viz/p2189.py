"""2189 Point Location Test：把整張圖旋轉到 u 朝右，外積就是底乘上高，正負號由 v 在上方或下方決定。"""
from viz import C, Scene, math, sub

P1, P2 = (1, 1), (5, 3)
TESTS = [((2, 3), 'LEFT'), ((4, 1), 'RIGHT'), ((3, 2), 'TOUCH')]
# 外積的正負號 → 面的樣式、線的樣式、文字顏色、平行四邊形的填色、輸出格的樣式
LOOK = {1: ('soft', 'on', C.V, C.VM, 'on'), -1: ('teal', 'teal', C.T, C.TM, 'tealfill'), 0: ('warm', 'warm', C.O, C.OM, 'warmfill')}


def _cross(u, v):
    return u[0] * v[1] - u[1] * v[0]


def _sgn(v):
    return (v > 0) - (v < 0)


def _n(v):
    return f'({v})' if v < 0 else str(v)


def _pt(q):
    return f'({q[0]}, {q[1]})'


def _vy(p, pt, v, color):
    """在 pt 的右側標出 v 的 y 座標，y 畫成下標。"""
    x, y = p.at(*pt)
    for dx, dy, t, fs in ((9, 0, 'v', 15), (18.4, 5, 'y', 11), (30, 0, f'= {v}', 15)):
        p.dots.mono(x + dx, y + dy, t, fs=fs, fill=color, anchor='start', fw=700)


def _half(p, a, u, side):
    """繪圖區裡位於直線左側（side=1）或右側（side=-1）的部分，直線通過 a、方向是 u。"""
    f = lambda q: side * _cross(u, (q[0] - a[0], q[1] - a[1]))
    box, out = [(p.x0, p.y0), (p.x1, p.y0), (p.x1, p.y1), (p.x0, p.y1)], []
    for q, r in zip(box, box[1:] + box[:1]):
        s, t = f(q), f(r)
        if s >= 0:
            out.append(q)
        if s * t < 0:
            k = s / (s - t)
            out.append((q[0] + (r[0] - q[0]) * k, q[1] + (r[1] - q[1]) * k))
    return out


def _tip(p, a, b, gap=8):
    """由 a 指向 b 的箭頭停在點 b 的邊緣，箭頭才不會被點蓋住。"""
    (x1, y1), (x2, y2) = p.at(*a), p.at(*b)
    k = 1 - gap / math.hypot(x2 - x1, y2 - y1)
    return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k


def sign():
    """同一組向量在旋轉前後：外積不變，旋轉後正負號就是上方或下方。"""
    s = Scene('左圖的 u = (4, 3) 是斜的，A 在左側、B 在右側；右圖把整張圖旋轉到 u 朝右，A 在上方而高度是 1，B 在下方而高度是 2，兩張圖的外積都是 5 與 -10')
    O, U, A, B, L = (0, 0), (4, 3), (1, 2), (2, -1), 5
    assert U[0] ** 2 + U[1] ** 2 == L * L
    turn = lambda q: ((U[0] * q[0] + U[1] * q[1]) / L, (U[0] * q[1] - U[1] * q[0]) / L)
    for k, title in enumerate(('u 是斜的', '整張圖旋轉到 u 朝右')):
        u, a, b = (U, A, B) if k == 0 else tuple(turn(q) for q in (U, A, B))
        assert all(c == int(c) for q in (u, a, b) for c in q)  # 旋轉後剛好也是整數
        u, a, b = (tuple(int(c) for c in q) for q in (u, a, b))
        assert (_cross(u, a), _cross(u, b)) == (5, -10) and u[0] ** 2 + u[1] ** 2 == L * L
        p = s.plane(20 + k * 372, 40, -0.8, 5.4, -2.7, 3.7, unit=52, ticks=0, names=('', ''))
        s.label(p.x + p.w / 2, 14, title, fs=16, fw=700)
        for side, st in ((1, 'pale'), (-1, 'teal')):
            p.poly(_half(p, O, u, side), st, op=0.55, edge=False)
        p.line(O, u, style='idle')
        p.vec(O, u, 'ink', head=12, sw=3.6)
        for q, name, st, color in ((a, 'A', 'on', C.V), (b, 'B', 'teal', C.T)):
            p.vec(O, _tip(p, O, q), st, head=10, sw=2.8)
            t = (q[0] * u[0] + q[1] * u[1]) / L ** 2
            foot = (u[0] * t, u[1] * t)
            h = _cross(u, q) / L  # 帶正負號的高
            assert h == (1 if name == 'A' else -2) and (k == 0 or h == q[1])
            p.seg(q, foot, st, dash='5 4', sw=2)
            p.dot(q, f'{name} {_pt(q)}', side='n' if name == 'A' else 's', style=st, r=6, fs=16)
            mid = ((q[0] + foot[0]) / 2, (q[1] + foot[1]) / 2)
            if k == 0 and name == 'A':
                mid = (1.3, 1.9)  # 移到虛線右上方，避開 u
            if k:
                _vy(p, mid, q[1], color)
            else:
                p.label(mid, f'高 {abs(h):g}', side='e', fs=15, color=color, fw=600, d=9)
        p.dot(O, 'p' + sub(1), side='nw', r=5, fs=18)
        p.label(u if k == 0 else (4.2, 0), f'u = {_pt(u)}', side='nw' if k == 0 else 's', fs=16, mono=True, fw=700, d=10)
        p.label((-0.65, 3.3), '左側' if k == 0 else '左側（上方）', side='e', fs=15, color=C.V, fw=600, d=0)
        p.label((5.25, -2.35), '右側' if k == 0 else '右側（下方）', side='w', fs=15, color=C.T, fw=600, d=0)
        for r, (q, name, color) in enumerate(((a, 'A', C.V), (b, 'B', C.T))):
            y = p.y + p.h + 26 + r * 27
            s.mono(p.x + 30, y, f'{name}：{u[0]}·{_n(q[1])} - {u[1]}·{_n(q[0])} = {_cross(u, q)}', fs=17, fill=color, anchor='start', fw=700)
    s.arrow(349, 206, 384, 206, stroke=C.INK3, sw=2.4, head=9)
    return s


def run():
    u = (P2[0] - P1[0], P2[1] - P1[1])
    s = Scene('直線從 (1, 1) 朝向 (5, 3)，三個點 (2, 3)、(4, 1)、(3, 2) 的外積依序是 6、-6、0，分別在左側、右側與直線上')
    p = s.plane(34, 26, 0, 9, 0, 6, unit=41, origin='O')
    for side, st in ((1, 'pale'), (-1, 'teal')):
        p.poly(_half(p, P1, u, side), st, op=0.45, edge=False)
    p.line(P1, P2, style='idle')
    par = p.poly([P1, P2, P2, P1], 'soft', op=0.8).hide()
    p.vec(P1, _tip(p, P1, P2, 7), 'ink', head=12, sw=3.6)
    p.label((3.75, 2.375), 'u', side='se', fs=16, mono=True, fw=700, d=6)
    vec = p.vec(P1, P2, 'on', head=10, sw=3).hide()
    arc = p.turn(P1, P2, (2, 3), r=54).hide()
    p.dot(P1, 'p' + sub(1), side='s', r=5, fs=18)
    p.dot(P2, 'p' + sub(2), side='se', r=5, fs=18)
    dots = [p.dot(q, 'p' + sub(3), side=side, style='dim', r=6, fs=18).hide() for (q, _), side in zip(TESTS, ('nw', 's', 'nw'))]
    x0, w = 436, 284
    s.label(x0 + 2, 22, 'u = (4, 2)，每筆計算 u 與 v 的外積', fs=14, fill=C.INK3, anchor='start')
    cards = []
    for k, (q, _) in enumerate(TESTS):
        y = 42 + k * 82
        bg = s.rect(x0, y, w, 72, fill=C.PAPER, stroke=C.LINE, sw=1.6, rx=8)
        t1 = s.label(x0 + 14, y + 21, f'第 {k + 1} 筆', fs=14, anchor='start', fill=C.MUTED, fw=600)
        t2 = s.mono(x0 + 70, y + 21, f'p{sub(3)} = {_pt(q)}', fs=16, anchor='start', fill=C.MUTED, fw=600)
        t3 = s.mono(x0 + 14, y + 51, '', fs=15, anchor='start', fill=C.INK, fw=600)
        t4 = s.mono(x0 + 122, y + 51, '', fs=16, anchor='start', fw=700)
        out = s.cell(x0 + w - 76, y + 8, 66, 27, '', 'ghost', fs=15)
        cards.append((bg, t1, t2, t3, t4, out))
    s.step('粗箭頭 u 從 p_1 = (1, 1) 指向 p_2 = (5, 3)。從 p_1 朝 p_2 看，紫色區域是左側，青色區域是右側。右邊是三個要判斷的 p_3。')
    for k, (q, want) in enumerate(TESTS):
        v = (q[0] - P1[0], q[1] - P1[1])
        c = _cross(u, v)
        got = 'LEFT' if c > 0 else 'RIGHT' if c < 0 else 'TOUCH'
        assert got == want
        fill, st, color, mid, outst = LOOK[_sgn(c)]
        if k:
            cards[k - 1][0].set(fill=C.PAPER, stroke=C.LINE)
        bg, t1, t2, t3, t4, out = cards[k]
        bg.set(fill=C.WHITE, stroke=color)
        t1.set(fill=C.INK)
        t2.set(fill=C.INK)
        dots[k].style(st).show()
        par.hide()
        arc.hide()
        vec.at(P1, _tip(p, P1, q)).style(st).show()
        t3.set(text=f'v = {_pt(v)}')
        s.phase(640)
        if c:
            arc.at(P1, P2, q).style(st).show()
        par.at([P1, P2, (P2[0] + v[0], P2[1] + v[1]), q]).style(fill).show()
        par.p.set(fill=mid, sw=1.6 if c else 7)
        s.phase(640)
        calc = f'{u[0]}·{v[1]} - {u[1]}·{v[0]} = {c}'
        t4.set(text=calc, fill=color)
        out.text(got).style(outst)
        head = f'第 {k + 1} 筆的 v 是 {_pt(v)}。'
        if c:
            way, side = ('逆', '左') if c > 0 else ('順', '右')
            s.step(head + f'由 u 轉到 v 是{way}時針，平行四邊形落在{side}側，外積 {calc}，輸出 `{got}`。')
        else:
            s.step(head + f'v 與 u 同方向，平行四邊形壓扁成一條線段，外積 {calc}，輸出 `{got}`。')
    cards[-1][0].set(fill=C.PAPER, stroke=C.LINE)
    vec.hide()
    par.hide()
    for d, (*_, out), (_, want) in zip(dots, cards, TESTS):
        out.style('okfill')
        d.t.set(text=want, font_size=15)
    s.step('三筆都判斷完畢：紫色區域的點外積為正，青色區域的點外積為負，直線上的點外積是 0。三個輸出與範例相同。')
    return s
