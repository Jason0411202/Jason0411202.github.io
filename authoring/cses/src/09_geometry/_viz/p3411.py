"""3411 All Manhattan Distances：x 差與 y 差分開加總；排序後，第 i 個數與前面 i 個數的差總和是 i × v[i] 減去 prefix。"""
from itertools import combinations

from viz import C, Scene

PTS = [(1, 1), (3, 2), (2, 4), (2, 1), (4, 5)]
ANS = 36
NAMES = 'ABCDE'
XS, YS = sorted(x for x, _ in PTS), sorted(y for _, y in PTS)


def _scan(v):
    """與 sumOfDiffs 相同的掃描。回傳 (總和, 每一步的 (i, v[i], prefix, 這一步加上的量, 加上之後的 total))。"""
    v, total, prefix, log = sorted(v), 0, 0, []
    for i in range(len(v)):
        add = i * v[i] - prefix
        assert add == sum(v[i] - v[j] for j in range(i))
        total += add
        log.append((i, v[i], prefix, add, total))
        prefix += v[i]
    return total, log


SX, LOGX = _scan(XS)
SY, LOGY = _scan(YS)
PAIRS = [(NAMES[i] + NAMES[j], abs(a[0] - b[0]), abs(a[1] - b[1])) for (i, a), (j, b) in combinations(enumerate(PTS), 2)]
assert XS == [1, 2, 2, 3, 4] and YS == [1, 1, 2, 4, 5]
assert [t[3] for t in LOGX] == [0, 1, 1, 4, 8] and [t[3] for t in LOGY] == [0, 0, 2, 8, 12]
assert (SX, SY) == (14, 22) == (sum(p[1] for p in PAIRS), sum(p[2] for p in PAIRS))
assert SX + SY == ANS == sum(p[1] + p[2] for p in PAIRS)


def split():
    s = Scene('範例的 10 個點對：每一柱是一個點對的距離，紫色是 x 差、青色是 y 差。所有紫色合計 14，所有青色合計 22，加起來是 36')
    p = s.plane(36, 38, 0, 5, 0, 6, unit=28, uy=27, origin='O')
    (xa, ya), (xe, ye) = p.at(*PTS[0]), p.at(*PTS[4])
    p.lines.path(f'M{xa:.0f} {ya:.0f} V{ye:.0f}', stroke=C.T, sw=3.4, cap='round')
    p.lines.path(f'M{xa:.0f} {ye:.0f} H{xe:.0f}', stroke=C.V, sw=3.4, cap='round')
    s.mono(xa - 8, (ya + ye) / 2, PTS[4][1] - PTS[0][1], fs=15, fill=C.T, anchor='end', fw=700)
    s.mono((xa + xe) / 2, ye - 13, PTS[4][0] - PTS[0][0], fs=15, fill=C.V, fw=700)
    for q, name, side in zip(PTS, NAMES, ('sw', 'e', 'e', 's', 'e')):
        p.dot(q, name, side=side, style='ink', r=6, fs=15)
    x0, pitch, w, base, unit = 262, 40, 28, p.y + p.h, 22
    cx = [x0 + k * pitch + w / 2 for k in range(len(PAIRS))]
    k = [name for name, *_ in PAIRS].index('AE')
    s.rect(cx[k] - pitch / 2 + 1, 20, pitch - 2, base + 104, fill='none', stroke=C.LINE2, sw=1.6, rx=8, dash='5 4')
    for c, (name, dx, dy) in zip(cx, PAIRS):
        for lo, h, fill, stroke in ((0, dx, C.VL, C.V), (dx, dy, C.TL, C.T)):
            if h:
                s.rect(c - w / 2, base - (lo + h) * unit, w, h * unit, fill=fill, stroke=stroke, sw=1.5, rx=2)
                for t in range(1, h):
                    s.line(c - w / 2 + 2, base - (lo + t) * unit, c + w / 2 - 2, base - (lo + t) * unit, stroke=stroke, sw=0.7, op=0.5)
        s.mono(c, base + 16, name, fs=15, fill=C.INK3, fw=600)
    s.line(x0 - 8, base, cx[-1] + w / 2 + 8, base, stroke=C.LINE2, sw=2)
    right = cx[-1] + w / 2 + 34
    s.label(right, base + 16, '合計', fs=14, fill=C.INK3, fw=600)
    rows = (('x 差', [d for _, d, _ in PAIRS], C.V, SX), ('y 差', [d for *_, d in PAIRS], C.T, SY),
            ('距離', [a + b for _, a, b in PAIRS], C.INK, ANS))
    for r, (name, vals, color, total) in enumerate(rows):
        y = base + 46 + r * 26 + (6 if r == 2 else 0)
        s.label(x0 - 12, y, name, fs=15, fill=color, anchor='end', fw=700)
        for c, v in zip(cx, vals):
            s.mono(c, y, v, fs=16, fill=color, fw=600)
        s.mono(right, y, total, fs=18, fill=C.G if r == 2 else color, fw=700)
        assert sum(vals) == total
    y = base + 46 + 26 + 16
    s.line(x0 - 44, y, right + 18, y, stroke=C.LINE2, sw=1.4)
    return s


def sign():
    v, n = XS, len(XS)
    s = Scene('排序後的 1、2、2、3、4：v[3] 與左邊 3 個數相減時被加 3 次，與右邊 1 個數相減時被減 1 次；五個數被加的次數是 0 到 4，被減的次數是 4 到 0，全部合計 14')
    # 左圖：v[3] 出現的每一個差，寫成大的減小的
    k, x1, w1, h1 = 3, 26, 44, 34
    s.label(136, 4, f'v[{k}] = {v[k]} 出現在 {n - 1} 個差裡', fs=16, fw=700)
    rows = [(k, j) for j in range(k)] + [(j, k) for j in range(k + 1, n)]
    ys = [44 + 42 * r + (20 if r >= k else 0) for r in range(len(rows))]
    for y, (big, small) in zip(ys, rows):
        s.cell(x1, y, w1, h1, v[big], 'on' if big == k else 'plain', fs=18)
        s.mono(x1 + w1 + 15, y + h1 / 2, '-', fs=19, fill=C.INK3, fw=700)
        s.cell(x1 + w1 + 30, y, w1, h1, v[small], 'tealfill' if small == k else 'plain', fs=18)
    x2 = x1 + 2 * w1 + 42
    for lo, hi, color, text, note in ((0, k - 1, C.V, f'加 {k} 次', f'左邊有 {k} 個數'), (k, n - 2, C.T, f'減 {n - 1 - k} 次', f'右邊有 {n - 1 - k} 個數')):
        ya, yb = ys[lo], ys[hi] + h1
        s.path(f'M{x2} {ya + 2} h8 V{yb - 2} h-8', stroke=color, sw=1.8, join='round')
        s.label(x2 + 18, (ya + yb) / 2 - 11, text, fs=17, fill=color, anchor='start', fw=700)
        s.label(x2 + 18, (ya + yb) / 2 + 12, note, fs=14, fill=C.MUTED, anchor='start')
    # 右圖：每個數被加與被減的次數
    y, x0, pitch, w, h = 128, 390, 48, 42, 19
    s.label(x0 + (n * pitch - 6) / 2, 4, '每個數被加與被減的次數', fs=16, fw=700)
    s.label(x0 - 14, y - 28, '加', fs=16, fill=C.V, anchor='end', fw=700)
    s.mono(x0 - 14, y + 20, 'v[i]', fs=15, fill=C.MUTED, anchor='end', fw=600)
    s.label(x0 - 14, y + 68, '減', fs=16, fill=C.T, anchor='end', fw=700)
    yi, ycount, ysum = y + 152, y + 180, y + 208
    s.mono(x0 - 14, yi, 'i', fs=15, fill=C.MUTED, anchor='end', fw=600)
    s.label(x0 - 14, ycount, '淨次數', fs=15, fill=C.INK3, anchor='end', fw=600)
    s.label(x0 - 14, ysum, '淨次數 × v[i]', fs=15, fill=C.INK3, anchor='end', fw=600)
    total = 0
    for i in range(n):
        x = x0 + i * pitch
        s.cell(x, y, w, 40, v[i], 'plain', fs=18)
        plus, minus = sum(1 for j in range(i)), sum(1 for j in range(i + 1, n))
        for t in range(plus):
            s.cell(x, y - 7 - h - t * (h + 3), w, h, f'+{v[i]}', 'soft', fs=14, rx=4).t.set(fill=C.V)
        for t in range(minus):
            s.cell(x, y + 47 + t * (h + 3), w, h, f'-{v[i]}', 'teal', fs=14, rx=4)
        s.mono(x + w / 2, yi, i, fs=15, fill=C.MUTED)
        s.mono(x + w / 2, ycount, plus - minus, fs=16, fill=C.INK3, fw=600)
        s.mono(x + w / 2, ysum, (plus - minus) * v[i], fs=16, fill=C.INK, fw=700)
        total += (plus - minus) * v[i]
    assert total == SX
    s.mono(x0 + n * pitch + 2, ysum, f'= {total}', fs=17, fill=C.G, anchor='start', fw=700)
    return s


class _Blocks:
    """以方塊堆出柱子：第 j 根柱子的高度是 v[j]，一個方塊代表 1。"""
    W, H, G, TOP = 52, 27, 3, 5

    def __init__(self, s, x, base):
        self.s, self.x, self.base = s, x, base
        self.b = [[s.cell(x + j * (self.W + self.G), base - (r + 1) * (self.H + self.G), self.W, self.H, '', 'plain', rx=3).hide()
                   for r in range(self.TOP)] for j in range(5)]
        self.diff = [s.mono(self.cx(j), 0, '', fs=17, fill=C.O, fw=700, op=0) for j in range(5)]
        self.box = s.rect(x, base, 10, 10, fill='none', stroke=C.V, sw=2.8, rx=6, op=0)

    def cx(self, j):
        return self.x + j * (self.W + self.G) + self.W / 2

    def load(self, v):
        self.v = v
        self.box.hide()
        for j in range(5):
            self.diff[j].hide()
            for r in range(self.TOP):
                self.b[j][r].style('plain').show(1 if r < v[j] else 0)

    def column(self, j, style):
        for r in range(self.TOP):
            self.b[j][r].style(style).show(1 if r < self.v[j] else 0)

    def now(self, i):
        """第 i 根是目前的柱子，左邊的是處理過的。"""
        self.box.hide()
        for j in range(5):
            self.diff[j].hide()
            self.column(j, 'on' if j == i else 'pale' if j < i else 'plain')

    def compare(self, i):
        """紫框是 i × v[i] 格，柱子上方到框頂的橙色方塊是差。"""
        if i == 0:
            return 0
        h, count = self.v[i], 0
        for j in range(i):
            for r in range(self.v[j], h):
                self.b[j][r].style('warm').show()
                count += 1
            self.diff[j].set(text=h - self.v[j], y=self.base - h * (self.H + self.G) - 16).show()
        self.box.set(x=self.x - 4, y=self.base - h * (self.H + self.G) - 4, width=i * (self.W + self.G) + 5, height=h * (self.H + self.G) + 5).show()
        return count


def run():
    s = Scene('x 座標排序後是 1、2、2、3、4，逐一加上每個數與前面各數的差，總和是 14；y 座標以同樣的做法得到 22，合計 36')
    base = 192
    g = _Blocks(s, 46, base)
    a = s.arr(46, base + 8, XS, size=g.W, gap=g.G, first=0, h=32, fs=18, style='plain', name='v')
    # 右側：這一步的計算
    px, pv = 372, 492
    head = s.label(px, 12, 'x 方向', fs=18, fill=C.INK, anchor='start', fw=700, op=1)
    names = ('i × v[i]', 'prefix', '剩下', 'total')
    ys = [52 + 36 * k for k in range(4)]
    panel = []
    for y, name, look in zip(ys, names, ((C.PAPER, C.V, 2.4), (C.VL, C.VM, 1.4), (C.OL, C.O, 1.6), None)):
        if look:
            panel.append(s.rect(px, y - 9, 18, 18, fill=look[0], stroke=look[1], sw=look[2], rx=3, op=1))
        panel.append(s.label(px + 26, y, name, fs=16, fill=C.INK3, anchor='start', fw=600, mono=name != '剩下', op=1))
    val = [s.mono(pv, y, '', fs=17, fill=c, anchor='start', fw=600, op=1) for y, c in zip(ys, (C.V, C.INK3, C.O, C.INK))]
    # 下方：兩個方向的結果，最後一步移到上方直式相加
    ry = base + 8
    tx = s.label(px, ry + 16, 'x 差總和', fs=16, fill=C.INK3, anchor='start', fw=600)
    cx = s.cell(px + 74, ry, 48, 32, '', 'dim', fs=18)
    ty = s.label(px + 142, ry + 16, 'y 差總和', fs=16, fill=C.INK3, anchor='start', fw=600)
    cy = s.cell(px + 216, ry, 48, 32, '', 'dim', fs=18)
    rule = s.line(px, 136, px + 146, 136, stroke=C.LINE2, sw=1.6, op=0)
    tz = s.label(px, 166, '答案', fs=16, fill=C.INK3, anchor='start', fw=700, op=0)
    cz = s.cell(px + 98, 150, 48, 32, ANS, 'okfill', fs=18).hide()

    def calc(log, k, v):
        """寫出第 k 步的四行計算；total 是加上之前的值加上這一步的量。"""
        i, x, prefix, add, total = log[k]
        parts = ' + '.join(str(t) for t in v[:i]) if i else ''
        val[0].set(text=f'{i} × {x} = {i * x}')
        val[1].set(text=f'{parts} = {prefix}' if i > 1 else f'{prefix}')
        val[2].set(text=f'{i * x} - {prefix} = {add}')
        val[3].set(text=f'{total - add} + {add} = {total}')

    def clear(total=0):
        """清掉上一步的算式，只留下目前的 total。"""
        for t in val[:3]:
            t.set(text='')
        val[3].set(text=total)

    def one(log, k, v, slow=True):
        i = log[k][0]
        g.now(i)
        clear(log[k][4] - log[k][3])
        for j in range(5):
            a[j].style('on' if j == i else 'pale' if j < i else 'plain')
        s.phase(520 if slow else 380)
        assert g.compare(i) == log[k][3]
        calc(log, k, v)

    clear()
    g.load(XS)
    s.step('先算 x 方向。五個點的 x 座標由小到大排序後是 1、2、2、3、4，每個數畫成一根柱子，一個方塊代表 1。要算的是每兩根柱子的高度差，全部加起來。')
    caps = [
        '由左往右處理，目前的柱子是紫色。i = 0 時左邊沒有柱子，沒有差要計算，`total` 是 0。',
        'i = 1，柱高 2。紫框的寬是左邊的 1 根柱子，高是 2，共 1 × 2 = 2 個方塊。扣掉淺紫色的 `prefix` = 1，剩下橙色的 1 個，就是差 2 - 1 = 1。',
        'i = 2，柱高 2。紫框共 2 × 2 = 4 個方塊，扣掉 `prefix` = 3，剩下 1 個，也就是與左邊兩根柱子的差 1 + 0 = 1。',
        'i = 3，柱高 3。紫框共 3 × 3 = 9 個方塊，扣掉 `prefix` = 5，剩下 4 個，也就是三個差 2 + 1 + 1 = 4。',
        'i = 4，柱高 4。紫框共 4 × 4 = 16 個方塊，扣掉 `prefix` = 8，剩下 8 個，也就是四個差 3 + 2 + 2 + 1 = 8。x 差總和是 14。',
    ]
    for k, cap in enumerate(caps):
        one(LOGX, k, XS)
        if k == 4:
            s.phase(620)
            cx.text(SX).style('soft')
        s.step(cap)

    head.set(text='y 方向')
    clear()
    g.load(YS)
    for j in range(5):
        a[j].text(YS[j]).style('plain')
    cx.style('plain')
    s.step('再算 y 方向。y 座標排序後是 1、1、2、4、5，以同樣的做法重新掃描一次，`total` 與 `prefix` 都從 0 開始。')
    one(LOGY, 0, YS, slow=False)
    s.phase(420)
    one(LOGY, 1, YS, slow=False)
    s.phase(520)
    one(LOGY, 2, YS)
    s.step('i = 0 與 i = 1 加上的都是 0。i = 2 時，紫框共 2 × 2 = 4 個方塊，扣掉 `prefix` = 2，剩下 2 個，也就是兩個差 1 + 1 = 2。')
    one(LOGY, 3, YS)
    s.step('i = 3，柱高 4。紫框共 3 × 4 = 12 個方塊，扣掉 `prefix` = 4，剩下 8 個，也就是三個差 3 + 3 + 2 = 8。')
    one(LOGY, 4, YS)
    s.phase(620)
    cy.text(SY).style('soft')
    s.step('i = 4，柱高 5。紫框共 4 × 5 = 20 個方塊，扣掉 `prefix` = 8，剩下 12 個，也就是四個差 4 + 4 + 3 + 1 = 12。y 差總和是 22。')
    for j in range(5):
        a[j].style('plain')
    g.load(YS)
    for t in (head, *panel, *val):
        t.hide()
    s.phase(420)
    tx.set(x=px, y=66), cx.move(px + 98, 50)
    ty.set(x=px, y=106), cy.move(px + 98, 90)
    s.phase(620)
    cx.style('ok'), cy.style('ok')
    assert SX + SY == ANS
    rule.show(), tz.show(), cz.show()
    s.step('兩個方向的結果相加，x 差總和 14 加上 y 差總和 22，答案是 36，與範例輸出相同。')
    return s
