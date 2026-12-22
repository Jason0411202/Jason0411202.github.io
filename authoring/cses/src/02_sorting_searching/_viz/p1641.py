from viz import *

INP, X = [2, 7, 5, 1], 8                    # 範例
MINE, MX = [2, 3, 5, 6, 8], 14              # 自訂的例子，已排序
STY = ['wall', 'teal', 'soft']              # 固定的數、l、r


class _Sum:
    """把幾個數頭尾相接成一條長條，長度就是總和，與橙色虛線 x 比較。與 p1640.py 的畫法相同。"""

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


def _compare(s, m, vals, l, r):
    """比較目前三個數的總和，回傳 (差距, 說明)。"""
    d = m.judge()
    expr = ' + '.join(map(str, vals)) + f' = {sum(vals)}'
    if d == 0:
        return d, f'{expr}，剛好碰到虛線，找到答案。'
    if d > 0:
        return d, f'{expr}，還差 {d}。{vals[1]} 已經配上剩下最大的 {vals[2]}，仍然不夠，所以捨棄 {vals[1]}。'
    return d, f'{expr}，超出 {-d}。{vals[2]} 已經配上剩下最小的 {vals[1]}，仍然太大，所以捨棄 {vals[2]}。'


def next_i():
    n = len(MINE)
    s = Scene('數列 2 3 5 6 8 要湊出 14：固定 2 時兩個指標相遇仍找不到，換成固定 3，再由兩端往中間找，找到 3 加 5 加 6')
    a = s.arr(60, 52, MINE, size=58, gap=12, first=0, index=False, fs=23)
    m = _Sum(s, 60, 196, 29, MX, STY)
    pi = a.pointer(0, 'i', up=False, color=C.INK3, fs=17, dy=3).hide()
    pl = a.pointer(1, 'l', color=C.T, fs=17, dy=3).hide()
    pr = a.pointer(n - 1, 'r', color=C.V, fs=17, dy=3).hide()
    for k, item in enumerate([('wall', '固定的數 a[i]'), ('teal', 'l 指向的數'), ('soft', 'r 指向的數'), ('bad', '這一步捨棄的數')]):
        s.legend(448, 50 + k * 26, [item], fs=14)
    s.step('5 個數已由小到大排好，要找三個數相加等於 14。做法是先固定三個數裡最左邊的一個，再從它的右邊找另外兩個。')
    found = None
    for i in range(n):
        for k in range(n):
            a[k].style('dim' if k < i else 'wall' if k == i else 'idle')
        a.point(pi, i).show()
        pl.hide()
        pr.hide()
        for c, st in zip(m.blk, STY):
            c.style(st)
        m.put([MINE[i], None, None])
        rest = m.judge()
        head = f'i 指向 {MINE[i]}，先固定 {MINE[i]}。' if i == 0 else f'換成固定 {MINE[i]}。先前捨棄的數只是不能配 {MINE[i - 1]}，現在要重新考慮。'
        s.step(head + f'長條還差 {rest}，由右邊{f" {n - 1 - i} 個數中的" if i == 0 else "的"}兩個數補上。')
        l, r = i + 1, n - 1
        a.point(pl, l)
        a.point(pr, r)
        s.phase(60)
        pl.show()
        pr.show()
        drop = None
        while l < r:
            head = ''
            if drop is None:
                head = 'l 與 r 從右邊範圍的兩端開始。'
            else:
                a[drop].style('dim')
                head = f'l 右移，指向 {MINE[l]}。' if drop < l else f'r 左移，指向 {MINE[r]}。'
            a.point(pl, l)
            a.point(pr, r)
            a[l].style('teal')
            a[r].style('soft')
            m.blk[1].style('teal')
            m.blk[2].style('soft')
            m.put([MINE[i], MINE[l], MINE[r]])
            s.phase(620)
            d, cap = _compare(s, m, [MINE[i], MINE[l], MINE[r]], l, r)
            if d == 0:
                found = (i, l, r)
                break
            drop = l if d > 0 else r
            a[drop].style('bad')
            m.blk[1 if d > 0 else 2].style('bad')
            s.step(head + cap)
            if d > 0:
                l += 1
            else:
                r -= 1
        if found:
            break
        a[drop].style('dim')
        a.point(pl, l)
        a.point(pr, r)
        a[l].style('idle')
        pl.move(a.cx(l) - 11)
        pr.move(a.cx(l) + 11)
        m.put([MINE[i], None, None])
        s.step(f'l 與 r 相遇，右邊只剩 {MINE[l]} 一個數，湊不出兩個數。所以三個數裡最左邊是 {MINE[i]} 的組合都不成立。')
    assert found == (1, 2, 3) and sum(MINE[k] for k in found) == MX
    for c in (*(a[k] for k in found), *m.blk):
        c.style('ok')
    s.step(head + cap + f'綠色三個數裡最左邊的是 {MINE[found[0]]}，所以固定 {MINE[found[0]]} 時就會找到。')
    return s


def run():
    s = Scene('範例 2 7 5 1 排序後是 1 2 5 7：固定 1，1 加 2 加 7 太大，捨棄 7 之後 1 加 2 加 5 剛好是 8，輸出位置 4、1、3')
    order = sorted(range(len(INP)), key=lambda i: (INP[i], i + 1))
    v, p = [INP[i] for i in order], [i + 1 for i in order]
    n, w, gap, x0 = len(v), 64, 14, 110
    at = lambda k: x0 + k * (w + gap) + w / 2
    val = [s.cell(at(k) - w / 2, 52, w, 48, q, 'idle', fs=22) for k, q in enumerate(v)]
    pos = [s.cell(at(k) - w / 2, 104, w, 30, q, 'plain', fs=17) for k, q in enumerate(p)]
    s.label(x0 - 16, 76, '數值', fs=15, anchor='end', fill=C.MUTED)
    s.label(x0 - 16, 119, '原本的位置', fs=15, anchor='end', fill=C.MUTED)
    m = _Sum(s, x0, 226, 38, X, STY)
    s.step('範例依數值排好之後的樣子，下方的小格是原本的位置。要找三個數，從黑線開始頭尾相接，剛好碰到 x = 8 的虛線。')
    i, l, r = 0, 1, n - 1
    s.pointer(at(i), 46, 'i', up=False, color=C.INK3, fs=17)
    val[i].style('wall')
    s.phase(420)
    m.put([v[i], None, None])
    rest = m.judge()
    s.step(f'i 指向最左邊的 {v[i]}，標成深色，先固定下來。長條還差 {rest}，要由右邊三個數中的兩個補上。')
    pl = s.pointer(at(l), 139, 'l', color=C.T, fs=17)
    pr = s.pointer(at(r), 139, 'r', color=C.V, fs=17)
    val[l].style('teal')
    val[r].style('soft')
    m.put([v[i], v[l], v[r]])
    s.phase(620)
    d, cap = _compare(s, m, [v[i], v[l], v[r]], l, r)
    assert d < 0
    val[r].style('bad')
    m.blk[2].style('bad')
    s.step('l 從右邊範圍的最左端開始，r 從最右端開始。' + cap)
    val[r].style('dim')
    r -= 1
    pr.move(at(r))
    val[r].style('soft')
    m.blk[2].style('soft')
    m.put([v[i], v[l], v[r]])
    s.phase(620)
    d, cap = _compare(s, m, [v[i], v[l], v[r]], l, r)
    assert d == 0
    for c in (val[i], val[l], val[r], *m.blk):
        c.style('ok')
    s.step(f'r 左移，指向 {v[r]}。' + cap)
    out = [p[i], p[l], p[r]]
    assert out == [4, 1, 3] and sorted(out) == [1, 3, 4]
    for k in (i, l, r):
        pos[k].style('okfill')
    s.label(470, 76, '輸出', fs=16, anchor='start', fw=700)
    for k, q in enumerate(out):
        s.cell(470 + k * 48, 98, 40, 36, q, 'okfill', fs=19)
    s.step('依序輸出 i、l、r 下方小格裡的位置，得到 4 1 3。範例輸出的 1 3 4 是同一組位置，只是順序不同，兩者都正確。')
    return s
