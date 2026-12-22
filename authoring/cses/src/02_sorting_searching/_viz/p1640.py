from viz import *

INP, X = [2, 7, 5, 1], 8                    # 範例
MINE, MX = [1, 3, 5, 8, 9, 11], 13          # 自訂的例子，已排序


class _Sum:
    """把幾個數頭尾相接成一條長條，長度就是總和，與橙色虛線 x 比較。"""

    def __init__(self, s, x0, y, U, x, styles, h=44):
        self.s, self.x0, self.y, self.U, self.x, self.h = s, x0, y, U, x, h
        s.line(x0, y - 10, x0, y + h + 10, stroke=C.INK3, sw=2.2)
        self.blk = [s.cell(x0, y, U, h, '', st, fs=20, rx=4).hide() for st in styles]
        xt = x0 + x * U
        s.line(xt, y - 14, xt, y + h + 14, stroke=C.O, sw=2.4, dash='7 5')
        s.mono(xt, y - 26, f'x = {x}', fs=17, fill=C.O, fw=700)
        self.e = s.mono(x0, y - 26, '', fs=17, anchor='start', fw=600)
        self.gap = s.path(self._d(x, x), stroke=C.O, sw=2, join='round', op=0)
        self.t = s.label(xt, y + h + 38, '', fs=16, fill=C.O, fw=700)

    def at(self, v):
        return self.x0 + v * self.U

    def _d(self, a, b):
        return f'M{num(self.at(a))} {num(self.y + self.h + 16)} v8 H{num(self.at(b))} v-8'

    def put(self, vals):
        """依序放上每一塊，None 代表還沒有放。"""
        at = 0
        for c, v in zip(self.blk, vals):
            if v is None:
                c.hide()
                continue
            c.text(v).resize(w=v * self.U).move(self.at(at)).show()
            at += v
        self.total = at
        on = [v for v in vals if v is not None]
        self.e.set(f'{" + ".join(map(str, on))} = {at}' if len(on) > 1 else '')
        self.gap.hide()
        self.t.hide()
        return self

    def judge(self):
        """標出長條末端與虛線的差距。"""
        d = self.x - self.total
        if d:
            color = C.O if d > 0 else C.R
            self.gap.set(d=self._d(min(self.x, self.total), max(self.x, self.total)), stroke=color).show()
            self.t.set(f'{"還差" if d > 0 else "超出"} {abs(d)}', x=self.at((self.x + self.total) / 2), fill=color).show()
        else:
            self.t.set('剛好碰到虛線', x=self.at(self.x), fill=C.G).show()
        return d


def discard():
    s = Scene('數列 1 3 5 8 9 11 要湊出 13：1 配上任何剩下的數都不到 13，所以捨棄 1；11 配上任何剩下的數都超過 13，所以捨棄 11')
    U, x0, h = 24, 150, 28
    y = 34
    rows = [('1 配上最大的 11 還不夠，換成別的數只會更短', [(1, v) for v in MINE[:0:-1]], 0),
            ('11 配上最小的 3 已經超過，換成別的數只會更長', [(v, 11) for v in MINE[1:-1]], 1)]
    lines = []
    for title, pairs, who in rows:
        s.label(20, y, title, fs=16, fw=700, anchor='start')
        y += 22
        top = y
        for k, p in enumerate(pairs):
            total = sum(p)
            assert (total < MX) if who == 0 else (total > MX)
            s.mono(x0 - 14, y + h / 2, f'{p[0]} + {p[1]} = {total}', fs=15, anchor='end', fw=700 if k == 0 else 500,
                   fill=C.INK if k == 0 else C.MUTED)
            at = 0
            for q, v in enumerate(p):
                st = 'bad' if q == who else ('soft' if who == 0 else 'teal') if k == 0 else 'dim'
                c = s.cell(x0 + at * U, y, v * U, h, v, st, fs=16, rx=3)
                if st == 'dim':
                    c.t.set(fill=C.MUTED)
                if abs(at + v / 2 - MX) < 1:
                    c.t.set(x=(MX + 1.2 - at) * U)  # 數字避開虛線
                at += v
            y += h + 7
        lines.append((top - 8, y + 1))
        y += 30
    for a, b in lines:
        s.line(x0, a, x0, b, stroke=C.INK3, sw=2.2)
        s.line(x0 + MX * U, a, x0 + MX * U, b, stroke=C.O, sw=2.4, dash='7 5')
    s.mono(x0 + MX * U + 10, lines[0][0] + 14, f'x = {MX}', fs=16, fill=C.O, fw=700, anchor='start')
    return s


def search():
    s = Scene('數列 1 3 5 8 9 11 要湊出 13：總和太小就捨棄 l 指向的數，太大就捨棄 r 指向的數，最後找到 5 加 8')
    a = s.arr(60, 24, MINE, size=56, gap=10, first=0, index=False, fs=22)
    m = _Sum(s, 60, 168, 26, MX, ['teal', 'soft'])
    l, r = 0, len(MINE) - 1
    pl = a.pointer(l, 'l', color=C.T, fs=17)
    pr = a.pointer(r, 'r', color=C.V, fs=17)
    a[l].style('teal')
    a[r].style('soft')
    m.put([MINE[l], MINE[r]])
    s.step('6 個數已由小到大排好，要找兩個數相加等於 13。下方把 l 與 r 指向的數頭尾相接，長條的長度就是總和，要剛好碰到橙色虛線。')
    drop = None
    while l < r:
        head = ''
        if drop is not None:
            a[drop].style('dim')
            if drop < l:
                a.point(pl, l)
                a[l].style('teal')
                head = f'l 右移，指向 {MINE[l]}。'
            else:
                a.point(pr, r)
                a[r].style('soft')
                head = f'r 左移，指向 {MINE[r]}。'
            m.blk[0].style('teal')
            m.blk[1].style('soft')
            m.put([MINE[l], MINE[r]])
            s.phase(620)
        d = m.judge()
        total = MINE[l] + MINE[r]
        expr = f'{MINE[l]} + {MINE[r]} = {total}'
        if d == 0:
            for c in (a[l], a[r], *m.blk):
                c.style('ok')
            break
        if d > 0:
            assert MINE[r] == max(MINE[l + 1:r + 1])
            cap = f'{expr}，還差 {d} 才碰到虛線。{MINE[l]} 已經配上剩下最大的 {MINE[r]}，仍然不夠，所以捨棄 {MINE[l]}。'
            drop = l
            l += 1
        else:
            assert MINE[l] == min(MINE[l:r])
            cap = f'{expr}，超出虛線 {-d}。{MINE[r]} 已經配上剩下最小的 {MINE[l]}，仍然太大，所以捨棄 {MINE[r]}。'
            drop = r
            r -= 1
        a[drop].style('bad')
        m.blk[0 if drop < l else 1].style('bad')
        s.step(head + cap)
    assert (MINE[l], MINE[r]) == (5, 8)
    s.step(head + f'{expr}，剛好碰到虛線，找到答案。灰色的四個數都是比較之後捨棄的。')
    return s


def run():
    s = Scene('範例 2 7 5 1：每個數綁著原本的位置一起排序，排序後最小的 1 與最大的 7 相加剛好是 8，輸出位置 4 與 2')
    n, w, gap, x0 = len(INP), 64, 14, 110
    at = lambda i: x0 + i * (w + gap)
    val = [s.cell(at(i), 24, w, 48, v, 'idle', fs=22) for i, v in enumerate(INP)]
    pos = [s.cell(at(i), 76, w, 30, i + 1, 'plain', fs=17) for i in range(n)]
    s.label(x0 - 16, 48, '數值', fs=15, anchor='end', fill=C.MUTED)
    s.label(x0 - 16, 91, '原本的位置', fs=15, anchor='end', fill=C.MUTED)
    m = _Sum(s, x0, 196, 38, X, ['teal', 'soft'])
    s.step('範例的 4 個數，每個數下方的小格是它原本的位置。要找兩個數，從黑線開始頭尾相接，剛好碰到 x = 8 的橙色虛線。')
    order = sorted(range(n), key=lambda i: (INP[i], i + 1))
    for k, i in enumerate(order):
        val[i].move(at(k))
        pos[i].move(at(k))
    s.step('依數值由小到大排序。小格跟著自己的數一起移動，排序後仍然查得到每個數原本的位置。', ms=900)
    l, r = 0, n - 1
    s.pointer(at(l) + w / 2, 111, 'l', color=C.T, fs=17)
    s.pointer(at(r) + w / 2, 111, 'r', color=C.V, fs=17)
    vl, vr = val[order[l]], val[order[r]]
    vl.style('teal')
    vr.style('soft')
    s.phase(420)
    m.put([INP[order[l]], INP[order[r]]])
    s.phase(520)
    assert m.judge() == 0
    for c in (vl, vr, *m.blk):
        c.style('ok')
    s.step('l 指向最小的 1，r 指向最大的 7。1 + 7 = 8，剛好碰到虛線，第一次比較就找到答案。')
    out = [order[l] + 1, order[r] + 1]
    assert out == [4, 2] and sorted(out) == [2, 4]
    pos[order[l]].style('okfill')
    pos[order[r]].style('okfill')
    s.label(486, 48, '輸出', fs=16, anchor='start', fw=700)
    for k, v in enumerate(out):
        s.cell(486 + k * 48, 70, 40, 36, v, 'okfill', fs=19)
    s.step('輸出 l 與 r 下方小格裡的位置，得到 4 2。範例輸出的 2 4 是同一組位置，只是先後相反，兩者都正確。')
    return s
