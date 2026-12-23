"""3410 Maximum Manhattan Distances：換成 u = x + y、v = x - y 之後，最大距離是 u-v 平面上外框較長的一邊。"""
from viz import C, Scene

PTS = [(1, 1), (3, 2), (2, 4), (2, 1), (4, 5)]
ANS = [0, 3, 4, 4, 7]
NAMES = 'ABCDE'


def _uv(q):
    return q[0] + q[1], q[0] - q[1]


def _dist(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _run(pts):
    """與程式相同：逐點更新四個最值，回傳每次更新後的 (MaxU, MinU, MaxV, MinV)。"""
    big = 2 ** 63
    maxu, minu, maxv, minv, out = -big, big - 1, -big, big - 1, []
    for x, y in pts:
        maxu, minu = max(maxu, x + y), min(minu, x + y)
        maxv, minv = max(maxv, x - y), min(minv, x - y)
        out.append((maxu, minu, maxv, minv))
    return out


BOX = _run(PTS)
assert [max(a - b, c - d) for a, b, c, d in BOX] == ANS
# 與定義核對：每次加入之後，逐一計算所有點對的距離
assert [max(_dist(a, b) for a in PTS[:k] for b in PTS[:k]) for k in range(1, 6)] == ANS


def _par(v):
    return f'({v})' if v < 0 else str(v)


def walk():
    s = Scene('沿著格線由 P 走到 Q 的五步與每一步的 u、v：Q 在右上方時，u 由 2 每步加 1 到 7；Q 在右下方時，v 由 -2 每步加 1 到 3，兩種情況的差都恰好是步數 5')
    cases = [('Q 在 P 的右上方', (1, 1), [(1, 0)] * 3 + [(0, 1)] * 2, ('n', 's', 's', 'se', 'e', 'e'), 'u'),
             ('Q 在 P 的右下方', (1, 3), [(1, 0)] * 3 + [(0, -1)] * 2, ('s', 'n', 'n', 'ne', 'e', 'e'), 'v')]
    for k, (title, start, moves, sides, key) in enumerate(cases):
        x0 = 30 + k * 360
        path = [start]
        for dx, dy in moves:
            path.append((path[-1][0] + dx, path[-1][1] + dy))
        steps = len(moves)
        rows = {'u': [_uv(q)[0] for q in path], 'v': [_uv(q)[1] for q in path]}
        other = 'v' if key == 'u' else 'u'
        # 每一步 u、v 都恰好改變 1，其中一個一路增加，差恰好等於步數，也就是曼哈頓距離
        assert all(abs(b - a) == 1 for r in rows.values() for a, b in zip(r, r[1:]))
        assert rows[key][-1] - rows[key][0] == steps == _dist(path[0], path[-1]) and abs(rows[other][-1] - rows[other][0]) < steps
        p = s.plane(x0 + 40, 44, 0, 5, 0, 4, unit=46, uy=42, origin='O')
        s.label(p.x + p.w / 2, 8, title, fs=17, fill=C.INK, fw=700)
        for a, b in zip(path, path[1:]):
            p.vec(a, (b[0] - (b[0] - a[0]) * 0.16, b[1] - (b[1] - a[1]) * 0.16), 'on', head=9, sw=2.6)
        names = ['P', '1', '2', '3', '4', 'Q']
        for q, name, side in zip(path, names, sides):
            end = name in 'PQ'
            p.dot(q, f'{name} ({q[0]}, {q[1]})' if end else name, side=side, style='on', r=6 if end else 5, fs=15 if end else 13)
        # 下方：每一步的 u 與 v
        w, gap, h, cx, y = 32, 22, 32, x0 + 20, p.y + p.h + 62
        for i, name in enumerate(names):
            s.mono(cx + i * (w + gap) + w / 2, y - 14, name, fs=14, fill=C.V, fw=600)
        for r, name in enumerate('uv'):
            yy = y + r * 72
            good = name == key
            s.mono(cx - 14, yy + h / 2, name, fs=17, fill=C.G if good else C.INK3, fw=700)
            cells = s.cells(cx, yy, rows[name], w, gap, 'ok' if good else 'plain', fs=16, h=h)
            for a, b, i, j in zip(cells, cells[1:], rows[name], rows[name][1:]):
                s.mono((a.x + w + b.x) / 2, yy + h / 2, f'{j - i:+d}', fs=13, fill=C.G if good else C.MUTED, fw=600)
            i, j = rows[name][0], rows[name][-1]
            text = f'差 {j} - {_par(i)} = {j - i}' + ('，等於步數' if good else '，比步數小')
            s.brace(cells[0].x, cells[-1].x + w, yy + h + 4, text, color=C.G if good else C.MUTED, fs=14, fw=600, depth=6)
    return s


class _Dim:
    """外框的尺寸線與文字。vertical 時畫在左側，否則畫在下方。"""

    def __init__(self, p, name, color, vertical):
        self.p, self.name, self.vertical = p, name, vertical
        self.path = p.lines.path('M0 0', stroke=color, sw=1.8, join='round')
        self.t = p.dots.label(0, 0, name, fs=15, fill=color, anchor='end' if vertical else 'middle', fw=700)

    def at(self, box):
        maxu, minu, maxv, minv = box
        (x1, y1), (x2, y2) = self.p.at(minu, maxv), self.p.at(maxu, minv)
        if self.vertical:
            self.path.set(d=f'M{x1 - 9:.0f} {y1:.0f} h-7 V{y2:.0f} h7')
            self.t.set(text=f'{self.name} {maxv - minv}', x=x1 - 22, y=(y1 + y2) / 2)
        else:
            self.path.set(d=f'M{x1:.0f} {y2 + 9:.0f} v7 H{x2:.0f} v-7')
            self.t.set(text=f'{self.name} {maxu - minu}', x=(x1 + x2) / 2, y=y2 + 27)

    def hide(self):
        self.path.hide()
        self.t.hide()

    def show(self):
        self.path.show()
        self.t.show()


def run():
    s = Scene('依序加入 A 到 E 五個點：u-v 平面上包住所有點的外框逐步變大，每次的答案是外框較長的一邊，依序是 0、3、4、4、7')
    # 上方：輸入的點與每次的答案
    x0, w, gap = 96, 96, 12
    s.label(x0 - 14, 16, '加入的點', fs=14, fill=C.INK3, anchor='end', fw=600)
    s.label(x0 - 14, 54, '答案', fs=14, fill=C.INK3, anchor='end', fw=600)
    items = [s.cell(x0 + i * (w + gap), 0, w, 32, f'{n} ({x}, {y})', 'dim', fs=15) for i, (n, (x, y)) in enumerate(zip(NAMES, PTS))]
    outs = [s.cell(x0 + i * (w + gap), 38, w, 32, '', 'dim', fs=17) for i in range(5)]
    # 兩個平面
    p = s.plane(40, 124, 0, 5, 0, 6, unit=38, origin='O')
    q = s.plane(300, 124, 0, 10, -3, 2, unit=36, names=('u', 'v'))
    box = q.rect(0, 0, 1, 1, 'soft')
    box.r.set(fill_opacity=0.75)
    box.hide()
    width, height = _Dim(q, '寬', C.V, False), _Dim(q, '高', C.T, True)
    width.hide(), height.hide()
    route = p.lines.path('M0 0', stroke=C.G, sw=3, join='round', cap='round', op=0)
    legs = [p.dots.mono(0, 0, '', fs=15, fill=C.G, fw=700, op=0, anchor=a) for a in ('end', 'middle')]
    left = [p.dot(a, n, side=d, style='open', r=6, fs=15) for a, n, d in zip(PTS, NAMES, ('sw', 'e', 'e', 's', 'e'))]
    right = [q.dot(_uv(a), n, side=d, style='open', r=6, fs=15) for a, n, d in zip(PTS, NAMES, ('ne', 'ne', 'ne', 'n', 'e'))]
    # 下方：四個最值與外框的寬、高
    y1, y2 = q.y + q.h + 34, q.y + q.h + 74
    vs, res = {}, []
    for y, a, b, name, color in ((y1, 'MaxU', 'MinU', '寬', C.V), (y2, 'MaxV', 'MinV', '高', C.T)):
        vs[a] = s.var(q.x - 4, y, a, '', w=46, h=32, fs=15, style='plain', namew=46)
        s.mono(q.x + 104, y + 16, '-', fs=17, fill=C.INK3, fw=600)
        vs[b] = s.var(q.x + 112, y, b, '', w=46, h=32, fs=15, style='plain', namew=46)
        s.label(q.x + 232, y + 16, f'= {name}', fs=16, fill=color, fw=700)
        res.append(s.cell(q.x + 260, y, 46, 32, '', 'plain', fs=17))
    keys = ('MaxU', 'MinU', 'MaxV', 'MinV')
    s.step('空心的是還沒加入的五個點。左邊是原本的 x-y 平面；右邊把同樣的點改畫在 (u, v)，橫軸是 u = x + y，縱軸是 v = x - y，下方記錄四個最值。')

    def far(k):
        """加入第 k 個點之後，u 最小與最大的兩點。它們的距離就是答案。"""
        a, b = min(PTS[:k + 1], key=lambda t: _uv(t)[0]), max(PTS[:k + 1], key=lambda t: _uv(t)[0])
        assert _dist(a, b) == ANS[k] == BOX[k][0] - BOX[k][1] >= BOX[k][2] - BOX[k][3]
        return a, b

    def trace(a, b):
        """左邊平面上由 a 往上、再往右走到 b。"""
        (xa, ya), (xb, yb) = p.at(*a), p.at(*b)
        route.set(d=f'M{xa:.0f} {ya:.0f} V{yb:.0f} H{xb:.0f}').show()
        legs[0].set(text=b[1] - a[1], x=xa - 7, y=(ya + yb) / 2).show()
        legs[1].set(text=b[0] - a[0], x=(xa + xb) / 2, y=yb - 13).show()

    caps = [
        '加入 A = (1, 1)，u = 1 + 1 = 2，v = 1 - 1 = 0。只有一個點，`MaxU` 與 `MinU` 都是 2，`MaxV` 與 `MinV` 都是 0，寬與高都是 0，答案是 0。',
        '加入 B = (3, 2)，u = 3 + 2 = 5，v = 3 - 2 = 1。外框變成寬 3、高 1，答案是較長的 3。左邊的綠線是最遠的兩點，距離同樣是 1 + 2 = 3。',
        '加入 C = (2, 4)，u = 2 + 4 = 6，v = 2 - 4 = -2。外框往右、往下變大，寬 4、高 3，答案是 4。左邊 A 到 C 的距離同樣是 3 + 1 = 4。',
        '加入 D = (2, 1)，u = 2 + 1 = 3，v = 2 - 1 = 1。它落在外框的邊上，沒有超出範圍，四個最值都不變，答案仍然是 4。',
        '加入 E = (4, 5)，u = 4 + 5 = 9，v = 4 - 5 = -1。外框往右變大，寬 7、高仍是 3，答案是 7。',
    ]
    for k, (pt, now, cap) in enumerate(zip(PTS, BOX, caps)):
        u, v = _uv(pt)
        assert f'{NAMES[k]} = ({pt[0]}, {pt[1]})，u = {pt[0]} + {pt[1]} = {u}，v = {pt[0]} - {pt[1]} = {v}。' in cap
        # 收起上一步的標示
        for c in [*(vs[n].box for n in keys), *res]:
            c.style('plain')
        for d in (*left[:k], *right[:k]):
            d.style('on')
        if k:
            items[k - 1].style('plain')
            outs[k - 1].style('plain')
        items[k].style('warm')
        left[k].style('warm')
        right[k].style('warm')
        s.phase(620)
        (xa, ya), (xb, yb) = q.at(now[1], now[2]), q.at(now[0], now[3])
        box.move(xa, ya)
        box.resize(max(xb - xa, 0.1), max(yb - ya, 0.1))
        box.show()
        width.at(now), height.at(now)
        width.show(), height.show()
        old = BOX[k - 1] if k else (None,) * 4
        for name, a, b in zip(keys, now, old):
            vs[name].set(a, style='plain' if a == b else 'warm')
        spans = (now[0] - now[1], now[2] - now[3])
        for c, d in zip(res, spans):
            c.text(d)
        assert spans[0] >= spans[1] and spans[0] == ANS[k]
        s.phase(620)
        res[0].style('ok')
        outs[k].text(ANS[k]).style('ok')
        if k:
            trace(*far(k))
        s.step(cap)
    for c in (*(vs[n].box for n in keys), *res):
        c.style('plain')
    items[-1].style('plain')
    a, b = far(4)
    for d in (*left, *right):
        d.style('on')
    for t in (a, b):
        left[PTS.index(t)].style('ok')
        right[PTS.index(t)].style('ok')
    res[0].style('ok')
    for c in outs:
        c.style('ok')
    assert (NAMES[PTS.index(a)], NAMES[PTS.index(b)]) == ('A', 'E')
    s.step('五次的答案依序是 0、3、4、4、7，與範例輸出相同。最後的 7 來自外框左右兩邊上的 A 與 E，它們在左邊平面上的距離同樣是 4 + 3 = 7。')
    return s
