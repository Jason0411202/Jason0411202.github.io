"""2193 Polygon Lattice Points：每條邊的格點數是 gcd(|dx|, |dy|)，面積與邊界格點數由 Pick 定理換成內部格點數。"""
from fractions import Fraction
from math import gcd, hypot

from viz import C, Scene

POLY = [(1, 1), (5, 3), (3, 5), (1, 4)]
ANSWER = (6, 8)


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _solve(poly):
    """與程式相同的計算，回傳每條邊的 (dx, dy, g, 外積項) 與 (內部, 邊界)。"""
    rows, total, boundary = [], 0, 0
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        dx, dy = x2 - x1, y2 - y1
        g, item = gcd(abs(dx), abs(dy)), x1 * y2 - x2 * y1
        rows.append((dx, dy, g, item))
        total += item
        boundary += g
    return rows, ((abs(total) - boundary + 2) // 2, boundary)


def _lattice(poly):
    """直接逐點檢查得到的內部格點與邊界格點，只適用於凸多邊形，用來驗證。"""
    xs, ys = [q[0] for q in poly], [q[1] for q in poly]
    inner, edge = [], []
    for a in range(min(xs), max(xs) + 1):
        for b in range(min(ys), max(ys) + 1):
            c = [_cross(u, v, (a, b)) for u, v in zip(poly, poly[1:] + poly[:1])]
            if min(c) > 0:
                inner.append((a, b))
            elif min(c) == 0:
                edge.append((a, b))
    return inner, edge


def _tip(p, a, b, gap):
    """由 a 指向 b 的箭頭停在離 b 還有 gap 的位置，箭頭才不會被圓圈蓋住。"""
    (x1, y1), (x2, y2) = p.at(*a), p.at(*b)
    k = 1 - gap / hypot(x2 - x1, y2 - y1)
    return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k


def pick():
    W, H = 4, 3
    s = Scene('4 乘 3 的矩形，每個格點放一個以它為中心的單位正方形：內部 6 個格點各佔 1 格，邊上 10 個格點各佔半格，4 個頂點各佔四分之一格，合計 12 格')
    corners = [(0, 0), (W, 0), (W, H), (0, H)]
    inner, edge = _lattice(corners)
    sides = [q for q in edge if q not in corners]
    assert (len(inner), len(edge)) == _solve(corners)[1] == (6, 14) and len(sides) == 10
    p = s.plane(20, 16, -0.6, 4.6, -0.6, 3.6, unit=62, ticks=0, axes=False)
    share = {}
    for q in edge:  # 正方形落在矩形外的部分只畫虛線
        x, y = p.at(q[0] - 0.5, q[1] + 0.5)
        p.fills.rect(x, y, p.ux, p.uy, fill='none', stroke=C.LINE2, sw=1.2, dash='3 4', rx=0)
    for group, st in ((inner, 'ok'), (sides, 'teal'), (corners, 'warm')):
        for a, b in group:
            x1, x2, y1, y2 = max(a - 0.5, 0), min(a + 0.5, W), max(b - 0.5, 0), min(b + 0.5, H)
            share.setdefault(st, []).append((x2 - x1) * (y2 - y1))
            p.rect(x1, y1, x2, y2, st)
    assert [set(share[k]) for k in ('ok', 'teal', 'warm')] == [{1}, {0.5}, {0.25}] and sum(map(sum, share.values())) == W * H
    for a, b in zip(corners, corners[1:] + corners[:1]):
        p.seg(a, b, 'ink', sw=3.4)
    for group, st in ((inner, 'ok'), (sides, 'teal'), (corners, 'warm')):
        for q in group:
            p.dot(q, style=st, r=6)
    x, y = 384, 44
    for r, (st, name, num, one, color) in enumerate((('ok', '內部', 6, '1 格', C.G), ('teal', '邊上', 10, '1/2 格', C.T), ('warm', '頂點', 4, '1/4 格', C.O))):
        cy = y + r * 40
        s.cell(x, cy - 13, 26, 26, '', st, rx=3)
        s.label(x + 38, cy, f'{name} {num} 個，各佔 {one}', fs=16, anchor='start', fw=500)
        s.label(x + 330, cy, f'{sum(share[st]):g} 格', fs=16, anchor='end', fw=700, fill=color)
    s.line(x, y + 104, x + 332, y + 104, stroke=C.LINE2, sw=1.4)
    s.label(x, y + 126, '合計就是矩形的面積 4 × 3', fs=16, anchor='start', fw=500)
    s.label(x + 330, y + 126, f'{W * H} 格', fs=16, anchor='end', fw=700)
    s.rect(x - 8, y + 152, 348, 62, fill=C.PAPER2, stroke=C.LINE, rx=8)
    s.label(x + 4, y + 170, '14 個邊界格點都當成 1/2 格：6 + 14/2 = 13', fs=15, anchor='start', fw=500)
    s.label(x + 4, y + 196, '多算了 1 格，所以面積 = 6 + 14/2 - 1 = 12', fs=15, anchor='start', fw=700, fill=C.V)
    return s


def side():
    DX, DY = 9, 6
    g = gcd(DX, DY)
    a, b = DX // g, DY // g
    assert (g, a, b) == (3, 3, 2) and gcd(a, b) == 1
    s = Scene('從 (0, 0) 到 (9, 6) 的邊，往右走 1 到 9 格時的高度依序是 2/3、4/3、2、8/3、10/3、4、14/3、16/3、6，只有第 3、6、9 格是整數，恰好 gcd(9, 6) = 3 個')
    p = s.plane(74, 20, 0, 9.3, 0, 6.3, unit=46, ticks=0, names=('', ''))
    for k in range(g):
        q = [(k * a, k * b), (k * a + a, k * b), (k * a + a, k * b + b)]
        p.poly(q, 'soft', op=0.75)
        p.label((k * a + a * 0.68, k * b), str(a), side='n', fs=16, color=C.V, mono=True, fw=700, d=4)
        p.label((k * a + a, k * b + b / 2), str(b), side='e', fs=16, color=C.V, mono=True, fw=700, d=6)
    p.seg((0, 0), (DX, DY), 'ink', sw=3.6)
    y1, y2 = p.y + p.h + 20, p.y + p.h + 50
    s.label(p.x - 12, y1, '往右', fs=15, fill=C.INK3, anchor='end', fw=500)
    s.label(p.x - 12, y2, '高度', fs=15, fill=C.INK3, anchor='end', fw=500)
    hits = 0
    for t in range(1, DX + 1):
        h = Fraction(DY * t, DX)
        ok = h.denominator == 1
        assert ok == (t % a == 0)
        hits += ok
        x = p.at(t, 0)[0]
        if ok:
            s.rect(x - 19, y1 - 14, 38, 58, fill=C.GL, stroke=C.GM, sw=1.4, rx=8)
        s.mono(x, y1, t, fs=16, fill=C.G if ok else C.MUTED, fw=700 if ok else 500)
        s.mono(x, y2, str(h), fs=15, fill=C.G if ok else C.MUTED, fw=700 if ok else 500)
        p.dot((t, float(h)), style='ok' if ok else 'open', r=7 if ok else 4)
    assert hits == g
    p.dot((0, 0), style='ink', r=6)
    p.label((0, 0), '起點', side='nw', fs=14, d=9)
    p.label((DX, DY), '(9, 6)', side='nw', fs=15, mono=True, d=10, fw=600)
    x = 532
    for r, (t, color, fw) in enumerate(((f'g = gcd(9, 6) = {g}', C.INK, 700), (f'每段往右 9 / 3 = {a} 格', C.INK, 500), (f'每段往上 6 / 3 = {b} 格', C.INK, 500),
                                        (f'分成 {g} 段，遇到 {g} 個', C.G, 700), ('格點，不含起點', C.G, 700))):
        s.label(x, 92 + r * 32 - (6 if r == 4 else 0), t, fs=16, anchor='start', fill=color, fw=fw)
    return s


def run():
    rows, ans = _solve(POLY)
    inner, edge = _lattice(POLY)
    assert ans == ANSWER == (len(inner), len(edge)) and [r[2:] for r in rows] == [(2, -2), (2, 16), (1, 7), (3, -3)]
    s = Scene('範例的四邊形沿著四條邊各計入 2、2、1、3 個邊界格點，鞋帶公式的四項是 -2、16、7、-3，總和 18，內部格點數是 (18 - 8 + 2) / 2 = 6')
    p = s.plane(30, 30, 0, 6, 0, 6, unit=45, origin='O')
    p.poly(POLY, 'pale', op=0.9, edge=False)
    for a in range(0, 7):
        for b in range(0, 7):
            p.dots.circle(*p.at(a, b), 3, fill=C.LINE2)
    ends = POLY[1:] + POLY[:1]
    for a, b in zip(POLY, ends):
        p.seg(a, b, 'ink', sw=3.4)
    arrow = p.vec(POLY[0], ends[0], 'on', head=13, sw=4.6).hide()
    goal = p.dots.circle(*p.at(*ends[0]), 9, fill=C.WHITE, stroke=C.V, sw=2.6).hide()
    marks = []
    for (u, v), (dx, dy, g, _) in zip(zip(POLY, ends), rows):
        marks.append([p.dot((u[0] + dx // g * k, u[1] + dy // g * k), style='warm', r=8).hide() for k in range(g)])
    assert sorted((u[0] + dx // g * k, u[1] + dy // g * k) for u, (dx, dy, g, _) in zip(POLY, rows) for k in range(g)) == sorted(edge)
    dots = [p.dot(q, style='ok', r=8).hide() for q in inner]
    x0, y0 = 344, 24
    cols = [(x0 + 8, 'start'), (x0 + 62, 'start'), (x0 + 224, 'start'), (x0 + 338, 'middle')]
    for (x, anchor), t in zip(cols, ('', '鞋帶公式的項', '(dx, dy)', 'g')):
        if t:
            s.label(x, y0, t, fs=14, fill=C.MUTED, anchor=anchor)
    lines = []
    for r in range(4):
        cy = y0 + 32 + r * 36
        bg = s.rect(x0, cy - 16, 366, 32, fill=C.PAPER, stroke=C.LINE, sw=1.4, rx=7)
        name = s.label(cols[0][0], cy, f'邊 {r + 1}', fs=15, anchor='start', fill=C.MUTED, fw=600)
        cells = [s.mono(x, cy, '', fs=16, anchor=anchor, fw=600) for x, anchor in cols[1:]]
        lines.append((bg, name, cells))
    by = y0 + 184
    S = s.var(x0, by, 'sum', 0, w=64, h=34, fs=16, namew=38, style='plain')
    B = s.var(x0 + 230, by, 'boundary', 0, w=56, h=34, fs=16, namew=80, style='plain')
    f = s.mono(x0, by + 57, '', fs=17, anchor='start', fw=700, fill=C.INK)
    s.label(x0, by + 94, '輸出', fs=14, fill=C.MUTED, anchor='start')
    outs = []
    for k, t in enumerate(('內部', '邊界')):
        s.label(x0 + 92 + k * 110, by + 94, t, fs=15, fill=C.INK3, anchor='end', fw=500)
        outs.append(s.cell(x0 + 100 + k * 110, by + 79, 40, 30, '', 'ghost', fs=16))
    s.step('灰點是格點。從 (1, 1) 出發沿著邊走一圈，每條邊算兩個數：鞋帶公式的一項，加進 `sum`；不含終點的格點數 g，加進 `boundary`。')
    total = bnd = 0
    for k, ((u, v), (dx, dy, g, item)) in enumerate(zip(zip(POLY, ends), rows)):
        if k:
            for d in marks[k - 1]:
                d.style('teal')
            lines[k - 1][0].set(fill=C.PAPER, stroke=C.LINE)
            lines[k - 1][2][2].set(fill=C.T)
            B.set(bnd, 'plain')
            S.set(total, 'plain')
        bg, name, cells = lines[k]
        bg.set(fill=C.WHITE, stroke=C.V)
        name.set(fill=C.INK)
        arrow.at(u, _tip(p, u, v, 12)).show()
        cx, cy = p.at(*v)
        goal.set(cx=cx, cy=cy).show()
        s.phase(640)
        cells[0].set(text=f'{u[0]}·{v[1]} - {v[0]}·{u[1]} = {item}')
        total += item
        S.set(total, 'soft')
        s.phase(760)
        cells[1].set(text=f'({dx}, {dy})')
        cells[2].set(text=g, fill=C.O)
        for d in marks[k]:
            d.show()
        bnd += g
        B.set(bnd, 'warm')
        note = ['橙色是計入的 2 個格點，白圈是終點，留給下一條邊。', '每走 (-1, 1) 遇到一個格點，計入 2 個。', '途中沒有其他格點，只計入起點 (3, 5)。',
                '垂直的邊每走 1 格就遇到一個格點，計入 3 個，終點 (1, 1) 已在邊 1 計入。'][k]
        s.step(f'邊 {k + 1} 從 {u} 到 {v}。鞋帶公式的項是 {item}，`sum` 變成 {total}。g = gcd({abs(dx)}, {abs(dy)}) = {g}，{note}')
    assert (total, bnd) == (18, 8)
    arrow.hide()
    goal.hide()
    for d in marks[3]:
        d.style('teal')
    lines[3][0].set(fill=C.PAPER, stroke=C.LINE)
    lines[3][2][2].set(fill=C.T)
    B.set(bnd, 'teal')
    S.set(total, 'soft')
    s.step('四條邊處理完畢，`sum` = 18 是面積的兩倍，也就是 2A。每個邊界格點恰好計入一次，青色的點共有 B = 2 + 2 + 1 + 3 = 8 個。')
    f.set(text=f'I = ({total} - {bnd} + 2) / 2 = {ans[0]}')
    s.phase(700)
    for d in dots:
        d.show()
    outs[0].text(ans[0]).style('okfill')
    outs[1].text(ans[1]).style('okfill')
    s.step('代入 Pick 定理，內部格點數 I = (18 - 8 + 2) / 2 = 6。綠色是多邊形內部的格點，恰好 6 個，輸出 `6 8`，與範例相同。')
    return s
