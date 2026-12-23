"""2191 Polygon Area：每條邊與原點圍成一個三角形，逆時針加、順時針減，外部互相抵消。"""
from viz import C, Scene, sub

O = (0, 0)
P = [(1, 1), (4, 2), (3, 5), (1, 4)]
X = (1, 5 / 3)  # 射線 O→P_3 與邊 P_4 P_1 的交點


def _cross(a, b):
    return a[0] * b[1] - b[0] * a[1]


def _area2(q):
    """多邊形面積的兩倍，帶正負號。"""
    return sum(_cross(q[i], q[(i + 1) % len(q)]) for i in range(len(q)))


def _inside(p, tri):
    s = [_cross((b[0] - a[0], b[1] - a[1]), (p[0] - a[0], p[1] - a[1])) for a, b in zip(tri, tri[1:] + tri[:1])]
    return all(v > 0 for v in s) or all(v < 0 for v in s)


def _center(q):
    return sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q)


# 射線 O→P_3 把平面切成五塊，每一塊不是整塊被三角形蓋住，就是完全沒有碰到
CELLS = {'T1': [O, P[0], P[1]], 'Ta': [O, P[0], X], 'Tb': [O, X, P[3]], 'Qa': [P[0], P[1], P[2], X], 'Qb': [X, P[2], P[3]]}
EDGES = [(i, (i + 1) % 4) for i in range(4)]
TERM = [_cross(P[i], P[j]) for i, j in EDGES]
COVER = [[k for k, q in CELLS.items() if _inside(_center(q), [O, P[i], P[j]])] for i, j in EDGES]
assert abs(sum(TERM)) == 16
for t, cs in zip(TERM, COVER):
    assert abs(sum(abs(_area2(CELLS[k])) for k in cs) - abs(t)) < 1e-9


def run():
    s = Scene('範例的四條邊依序與原點圍成三角形：逆時針轉的加上兩倍面積，順時針轉的減去兩倍面積，多邊形外部的淨次數都回到 0，總和是 16')
    p = s.plane(34, 16, 0, 5, 0, 6, unit=66, origin='O')
    cells = {k: p.poly(q, 'soft', op=0.9, edge=False).hide() for k, q in CELLS.items()}
    body = p.poly(P, 'ok', op=0, sw=2.4)
    body.p.set(stroke=C.INK3)
    tri = p.poly([O, P[0], P[1]], 'on', op=0, sw=3).hide()
    turn = p.turn(O, P[0], P[1], r=54).hide()
    vec = p.vec(P[0], P[1], 'on', head=11).hide()
    off = {'T1': (1.42, 0.93), 'Ta': (0.8, 1.06), 'Tb': (0.76, 2.0), 'Qa': (2.6, 2.6), 'Qb': (1.7, 3.6)}
    nums = {}
    for k in CELLS:
        nums[k] = p.label(off[k], '0', side='n', d=0, fs=15, mono=True, color=C.FAINT, fw=700)
        # 細長的區域放不下整個數字，加上與底色相同的外框，壓到線也看得清楚
        nums[k].set(y=p.at(*off[k])[1], stroke=C.PAPER, sw=4, join='round', paint_order='stroke')
    for i, (q, side) in enumerate(zip(P, ('ne', 'e', 'ne', 'nw')), 1):
        p.dot(q, '' if i == 1 else 'P' + sub(i), side=side)
    p.label((1.12, 1.42), 'P' + sub(1), side='e', d=0, fs=14, mono=True, fw=600)
    p.dot(O)

    x0 = 426
    s.label(x0, 34, '邊', fs=14, fill=C.MUTED, anchor='start')
    s.label(x0 + 96, 34, '外積', fs=14, fill=C.MUTED, anchor='start')
    rows = []
    for r, ((i, j), t) in enumerate(zip(EDGES, TERM)):
        y = 68 + r * 40
        bg = s.rect(x0 - 12, y - 17, 268, 34, fill=C.PAPER2, stroke='none', rx=6).hide()
        a = s.mono(x0, y, f'P{sub(i + 1)}→P{sub(j + 1)}', fs=15, fill=C.FAINT, anchor='start', fw=600)
        b = s.mono(x0 + 96, y, f'{P[i][0]}·{P[j][1]} - {P[j][0]}·{P[i][1]} = {t}', fs=15, fill=C.FAINT, anchor='start', fw=600)
        rows.append((bg, a, b))
    total = s.var(x0 + 96, 236, 'sum', 0, w=64, style='plain')
    lg = [('soft', '淨次數 +1'), ('teal', '淨次數 -1')]
    for k, (st, text) in enumerate(lg):
        s.cell(x0 + k * 122, 292, 16, 16, '', st, rx=4)
        s.label(x0 + 23 + k * 122, 300, text, fs=13, fill=C.INK3, anchor='start')

    net = {k: 0 for k in CELLS}
    look = {0: (None, C.FAINT, C.PAPER), 1: ('soft', C.V, C.VL), -1: ('teal', C.T, C.TL)}
    s.step('粗框是多邊形，頂點依輸入的順序編號，O 是原點。每條邊與 O 圍成一個三角形，數字是每一塊目前被加上的淨次數，一開始都是 0。')
    acc = 0
    for r, ((i, j), t) in enumerate(zip(EDGES, TERM)):
        st = 'on' if t > 0 else 'teal'
        color = C.V if t > 0 else C.T
        if r:
            rows[r - 1][0].hide()
        tri.at([O, P[i], P[j]]).show()
        tri.p.set(stroke=color)
        turn.at(O, P[i], P[j]).style(st).show()
        vec.at(P[i], P[j]).style(st).show()
        bg, a, b = rows[r]
        bg.show()
        a.set(fill=color)
        b.set(fill=color)
        s.phase(700)
        for k in COVER[r]:
            net[k] += 1 if t > 0 else -1
            name, color_, halo = look[net[k]]
            cells[k].style(name).show() if name else cells[k].hide()
            nums[k].set(text=f'{net[k]:+d}' if net[k] else '0', fill=color_, stroke=halo)
        acc += t
        total.set(acc, 'soft')
        turned = '逆時針轉，加上' if t > 0 else '順時針轉，減去'
        head = f'從 P_{i + 1} 走到 P_{j + 1}，繞 O {turned}三角形的兩倍面積 {abs(t)}。'
        tail = ['底下這一塊的淨次數變成 -1。',
                '底下的 -1 抵消成 0；三角形的另外兩塊變成 +1，其中一塊是 P_1 左邊的細長區域。',
                '多邊形左邊又多出一塊 +1，這兩塊 +1 都在多邊形外面。',
                '左邊的兩塊 +1 恰好抵消成 0。'][r]
        s.step(head + tail)
    assert net == {'T1': 0, 'Ta': 0, 'Tb': 0, 'Qa': 1, 'Qb': 1} and acc == 16
    rows[-1][0].hide()
    tri.hide()
    turn.hide()
    vec.hide()
    for k in ('Qa', 'Qb'):
        cells[k].style('ok')
        nums[k].set(fill=C.G, stroke=C.GL)
    body.p.set(stroke=C.G)
    total.set(style='okfill')
    s.step('四條邊都處理完，外部的淨次數全部是 0，內部恰好是 +1。所以總和 16 就是多邊形的兩倍面積 2a，正是範例的輸出。')
    return s


SHAPE = [(2, 1), (8, 1), (8, 6), (6, 6), (6, 3), (4, 3), (4, 6), (2, 6)]


def _hits(q, u):
    """由原點往 u 方向的射線穿過哪些邊：由近到遠列出 (位置, 正負號)。"""
    out = []
    for a, b in zip(q, q[1:] + q[:1]):
        d = (b[0] - a[0], b[1] - a[1])
        den = _cross(u, d)
        if den == 0:
            continue
        t, k = _cross(a, d) / den, _cross(a, u) / den
        if t > 0 and 0 <= k < 1:
            out.append((t, 1 if den > 0 else -1))
    return sorted(out)


def ray():
    u = (1, 0.6)
    hits = _hits(SHAPE, u)
    assert _area2(SHAPE) > 0 and [h[1] for h in hits] == [-1, 1, -1, 1]
    s = Scene('自訂的 U 形多邊形與從原點出發的射線：射線由近到遠穿過四條邊，正負號依序是 -1、+1、-1、+1，外部的 A 與 C 淨次數是 0，內部的 B 與 D 淨次數是 1')
    p = s.plane(34, 16, 0, 9, 0, 7, unit=46, ticks=0, origin='O')
    p.poly(SHAPE, 'pale', op=1, sw=2.2)
    p.seg(O, (9 * u[0], 9 * u[1]), 'ink', head=9)
    # 射線穿過的四條邊加上行進方向的箭頭
    for (t, sign), (a, b) in zip(hits, [((2, 6), (2, 1)), ((6, 3), (4, 3)), ((6, 6), (6, 3)), ((8, 1), (8, 6))]):
        st, color = ('on', C.V) if sign > 0 else ('teal', C.T)
        p.vec(a, b, st, head=10)
        x, y = p.at(t * u[0], t * u[1])
        dx, dy = {2: (-19, -13), 5: (4, 20), 6: (20, 12), 8: (20, 14)}[round(t)]
        s.mono(x + dx, y + dy, f'{sign:+d}', fs=17, fill=color, fw=700)
    x0, y0 = 486, 74
    s.label(x0, y0 - 34, '由近到遠，在它後面的邊', fs=14, fill=C.MUTED, anchor='start')
    for r, (name, t) in enumerate({'A': 1.2, 'B': 3.4, 'C': 5.5, 'D': 7}.items()):
        far = [sg for h, sg in hits if h > t]
        inside = sum(far) == 1
        assert sum(far) in (0, 1) and inside == (name in 'BD')
        color = C.G if inside else C.INK3
        p.dot((t * u[0], t * u[1]), name, side='nw' if name == 'C' else 'n', style='ok' if inside else 'ink', r=6, fs=16)
        y = y0 + r * 46
        s.mono(x0, y, name, fs=17, fill=color, anchor='start', fw=700)
        s.label(x0 + 20, y, '內部' if inside else '外部', fs=14, fill=color, anchor='start')
        s.mono(x0 + 66, y, ' '.join(f'{v:+d}' for v in far) + f' = {sum(far)}', fs=16, fill=color, anchor='start', fw=600)
    return s
