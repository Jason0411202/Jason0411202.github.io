from fractions import Fraction

from viz import *

MOD = 10 ** 9 + 7
DATA = [[2, 0, 1, 7], [1, 2, 0, 0], [1, 3, 1, 2]]
OUT = [2, 1000000006, 3]
ROW = ['第一列', '第二列', '第三列']
FREE = [[1, 2, 1, 4], [2, 4, 3, 9], [3, 6, 4, 13]]   # 自訂的小例子，x₂ 沒有主元


def _f(v):
    v = Fraction(v)
    t = str(abs(v.numerator)) + (f'/{v.denominator}' if v.denominator != 1 else '')
    return ('−' if v < 0 else '') + t


def _eq(row):
    """把一列寫成方程式，係數為 0 的變數省略。"""
    out = ''
    for j, v in enumerate(row[:-1]):
        if v == 0:
            continue
        a = abs(v)
        k = '' if a == 1 else _f(a) + (' ' if Fraction(a).denominator != 1 else '')
        sign = ('−' if v < 0 else '') if not out else (' − ' if v < 0 else ' + ')
        out += f'{sign}{k}x{sub(j + 1)}'
    return f'{out or "0"} = {_f(row[-1])}'


class _Aug:
    """增廣矩陣：前面是係數，虛線右邊是等號右邊的數。a[i, j] 是第 i 列第 j 行，從 0 開始。"""

    def __init__(self, p, x, y, M, w=58, h=42, gap=5, sep=26, fs=17, bracket=True, style='idle'):
        m = len(M[0]) - 1
        xs = [x + j * (w + gap) for j in range(m)] + [x + m * (w + gap) - gap + sep]
        self.c = [[p.cell(xs[j], y + i * (h + gap), w, h, _f(v), style, fs) for j, v in enumerate(r)] for i, r in enumerate(M)]
        self.x, self.y, self.w, self.h = x, y, w, h
        self.right, self.bottom = xs[-1] + w, y + len(M) * (h + gap) - gap
        self.bar = xs[-1] - sep / 2
        p.line(self.bar, y - 3, self.bar, self.bottom + 3, stroke=C.LINE2, sw=1.6, dash='4 4')
        if bracket:
            hh = self.bottom - y + 6
            for xx, k in ((x - 7, 1), (self.right + 7, -1)):
                p.path(f'M{num(xx + 7 * k)} {num(y - 3)} h{-7 * k} v{num(hh)} h{7 * k}', stroke=C.INK3, sw=1.8, join='round')

    def __getitem__(self, ij):
        return self.c[ij[0]][ij[1]]

    def cy(self, i):
        return self.c[i][0].cy

    def put(self, i, row):
        for c, v in zip(self.c[i], row):
            c.text(_f(v))

    def style(self, i, name):
        for c in self.c[i]:
            c.style(name)


def _solve(M):
    """高斯消去，回傳 (階梯形, 主元的行, 解或 None)，與程式的流程相同。"""
    a = [[Fraction(v) for v in r] for r in M]
    n, m = len(a), len(a[0]) - 1
    piv, row = [], 0
    for col in range(m):
        sel = next((i for i in range(row, n) if a[i][col] != 0), None)
        if sel is None:
            continue
        a[sel], a[row] = a[row], a[sel]
        a[row] = [v / a[row][col] for v in a[row]]
        for i in range(row + 1, n):
            a[i] = [u - a[i][col] * v for u, v in zip(a[i], a[row])]
        piv.append(col)
        row += 1
        if row == n:
            break
    if any(a[i][m] != 0 for i in range(row, n)):
        return a, piv, None
    x = [Fraction(0)] * m
    for r in range(row - 1, -1, -1):
        x[piv[r]] = a[r][m] - sum(a[r][j] * x[j] for j in range(piv[r] + 1, m))
    return a, piv, x


def run():
    s = Scene('範例的增廣矩陣逐步消去成階梯形：第一列乘 1/2，第二、三列減去第一列，第二列乘 1/2，第三列減去 3 倍的第二列再乘 4/5，最後由下往上回代得到 2、−1、3')
    a = [[Fraction(v) for v in r] for r in DATA]
    X, EQ = 104, 420
    t = _Aug(s, X, 40, a)
    heads = [s.mono(t[0, j].cx, 18, f'x{sub(j + 1)}', fs=17, fill=C.MUTED, fw=700) for j in range(3)]
    s.label(t[0, 3].cx, 18, '等號右邊', fs=14, fill=C.MUTED)
    for i in range(3):
        s.label(X - 20, t.cy(i), ROW[i], fs=15, fill=C.MUTED, anchor='end')
    eqs = [s.mono(EQ, t.cy(i), _eq(a[i]), fs=16, anchor='start', fw=600) for i in range(3)]
    y0 = t.bottom + 34

    def line(y):
        """下方的計算：一列與主矩陣對齊的數。"""
        g = s.g(0, 0, op=0)
        r = _Aug(g, X, y, [[0] * 4], h=34, fs=16, bracket=False, style='plain')
        r.g = g
        r.name = g.label(X - 20, r.cy(0), '', fs=14, fill=C.INK3, anchor='end')
        return r

    calc = [line(y0 + k * 40) for k in range(3)]
    bar = s.line(X - 4, y0 + 77, t.right + 4, y0 + 77, stroke=C.LINE2, sw=1.8, op=0)
    calc[2].g.move(0, 5)

    def reset():
        for i in range(3):
            t.style(i, 'idle')
            for j in range(4):
                if j < 3 and j < i and a[i][j] == 0 and j in done:
                    t[i, j].style('ok')
        for r in done:
            t[r, r].style('soft')
        for r in calc:
            r.g.hide()
        bar.hide()

    done = []

    def scale(i, note=''):
        """第 i 列乘上主元的倒數。"""
        reset()
        k = 1 / a[i][i]
        for j in range(3):
            heads[j].set(fill=C.V if j == i else C.MUTED)
        t.style(i, 'soft')
        t[i, i].style('on')
        s.phase(480)
        calc[0].put(0, a[i])
        calc[0].name.set(text=ROW[i])
        calc[0].g.show()
        a[i] = [v * k for v in a[i]]
        calc[1].put(0, a[i])
        calc[1].style(0, 'pale')
        calc[1].name.set(text=f'乘上 {_f(k)}')
        s.phase(420)
        calc[1].g.show()
        s.phase(560)
        t.put(i, a[i])
        eqs[i].set(text=_eq(a[i]))
        return k

    def sub_row(i, p):
        """第 i 列減去主元列 p 的倍數。"""
        reset()
        k = a[i][p]
        t.style(p, 'soft')
        t.style(i, 'warm')
        calc[0].put(0, a[i])
        calc[0].name.set(text=ROW[i])
        calc[1].put(0, [v * k for v in a[p]])
        calc[1].style(0, 'pale')
        calc[1].name.set(text=f'減 {_f(k)} × {ROW[p]}')
        a[i] = [u - k * v for u, v in zip(a[i], a[p])]
        calc[2].put(0, a[i])
        calc[2].style(0, 'warm')
        for j in range(p + 1):
            calc[2][0, j].style('ok')
        calc[2].name.set(text='結果')
        s.phase(420)
        calc[0].g.show()
        s.phase(320)
        calc[1].g.show()
        s.phase(420)
        calc[2].g.show()
        bar.show()
        s.phase(620)
        t.put(i, a[i])
        for j in range(p + 1):
            if a[i][j] == 0:
                t[i, j].style('ok')
        eqs[i].set(text=_eq(a[i]))
        assert a[i][p] == 0
        return k

    for i, j in ((1, 0), (2, 0), (2, 1)):
        t[i, j].style('warm')
    s.step('每一列是一條方程式，前三格是係數，虛線右邊是等號右邊的數，最右側是同一條方程式。目標是把橙色的三格變成 0。')
    t[0, 0].style('on')
    for i, j in ((1, 0), (2, 0), (2, 1)):
        t[i, j].style('idle')
    for j in range(1, 4):
        t[0, j].style('soft')
    heads[0].set(fill=C.V)
    s.step('先處理 x₁。第一列在這一行是 2，不為 0，選為主元列，深紫色的 2 是主元。這一列負責求出 x₁，下方兩列都要消去 x₁。')
    k = scale(0)
    assert k == Fraction(1, 2) and a[0] == [1, 0, k, Fraction(7, 2)]
    s.step('第一列整列乘上 1/2，主元變成 1。等號兩邊同乘一個不為 0 的數，方程式的解不變。')
    done.append(0)
    k = sub_row(1, 0)
    assert k == 1
    s.step('第二列的 x₁ 係數是 1，所以減去 1 倍的第一列，橙色是這一步改變後的數。綠色的格子變成 0，第二條方程式不再含有 x₁。')
    k = sub_row(2, 0)
    assert k == 1
    s.step('第三列的 x₁ 係數也是 1，同樣減去 1 倍的第一列。主元下方全部是 0，x₁ 處理完畢。')
    k = scale(1)
    assert k == Fraction(1, 2) and a[1] == [0, 1, Fraction(-1, 4), Fraction(-7, 4)]
    s.step('接著處理 x₂，在還沒用過的第二、三列中選第二列，主元是 2。第二列整列乘上 1/2，主元變成 1。')
    done.append(1)
    k = sub_row(2, 1)
    assert k == 3 and a[2] == [0, 0, Fraction(5, 4), Fraction(15, 4)]
    s.step('第三列的 x₂ 係數是 3，所以減去 3 倍的第二列。第三條方程式只剩下 x₃ 一個變數。')
    k = scale(2)
    assert k == Fraction(4, 5) and a[2] == [0, 0, 1, 3]
    s.step('最後處理 x₃，主元是第三列的 5/4，整列乘上 4/5。左下角全部是 0，每條方程式都有自己負責的變數，消去完成。')
    done.append(2)
    A, piv, x = _solve(DATA)
    assert A == a and piv == [0, 1, 2] and x == [2, -1, 3]
    assert [int(v) % MOD for v in x] == OUT

    reset()
    for h in heads:
        h.set(fill=C.MUTED)
    sol = [s.cell(t[0, j].x, y0 + 8, t.w, 42, '?', 'ghost', 18) for j in range(3)]
    s.label(X - 20, y0 + 29, '解', fs=15, fill=C.MUTED, anchor='end')

    def back(i, text, cap):
        for r in range(3):
            t.style(r, 'dim')
        t.style(i, 'soft')
        for r in range(i + 1, 3):
            sol[r].style('teal')
        for j in range(i + 1, 3):
            if a[i][j] != 0:
                t[i, j].style('teal')
        s.phase(520)
        eqs[i].set(text=text, fill=C.V)
        s.phase(520)
        sol[i].text(_f(x[i])).style('ok')
        s.step(cap)
        eqs[i].set(fill=C.INK)
        sol[i].style('plain')

    assert a[1][3] - a[1][2] * x[2] == -1 and a[0][3] - a[0][1] * x[1] - a[0][2] * x[2] == 2
    back(2, 'x₃ = 3', '開始回代，由最後一列往上求。第三條方程式只有 x₃，直接得到 x₃ = 3，填在下方。')
    back(1, 'x₂ = −7/4 + 1/4 × 3 = −1', '第二條方程式是 x₂ − 1/4 x₃ = −7/4。青色的 x₃ 已經求出，移項後代入 3，得到 x₂ = −1。')
    back(0, 'x₁ = 7/2 − 1/2 × 3 = 2', '第一條方程式是 x₁ + 1/2 x₃ = 7/2，x₂ 的係數是 0。代入 x₃ = 3，得到 x₁ = 2。')
    for r in range(3):
        t.style(r, 'dim')
        sol[r].style('ok')
    s.mono(EQ, y0 + 16, f'−1 + {MOD} = {OUT[1]}', fs=15, anchor='start', fw=600)
    s.label(EQ, y0 + 50, '輸出', fs=15, fill=C.MUTED, anchor='start')
    s.cell(EQ + 44, y0 + 34, 166, 32, ' '.join(map(str, OUT)), 'okfill', 16)
    s.step('輸出不能是負數。−1 加上模數 1000000007 是 1000000006，除以模數的餘數不變，輸出 2 1000000006 3，與範例相同。')
    return s


def zero():
    """處理第 col 行時，還沒用過的列在左側都是 0。"""
    a = [[Fraction(v) for v in r] for r in FREE]
    b = [a[0]] + [[u - r[0] * v for u, v in zip(r, a[0])] for r in a[1:]]
    assert b[1] == b[2] == [0, 0, 1, 1]
    s = Scene('自訂的三條方程式消去第一個變數之後，還沒用過的第二、三列在前兩行都是 0：第一行被主元消成 0，第二行沒有主元所以全是 0，接著處理第三行')
    p = _Aug(s, 24, 60, a, w=42, h=40, sep=24, fs=17)
    q = _Aug(s, 388, 60, b, w=52, h=40, sep=24, fs=17)
    for t in (p, q):
        for j in range(3):
            s.mono(t[0, j].cx, 40, f'x{sub(j + 1)}', fs=16, fill=C.MUTED, fw=600)
    p[0, 0].style('soft')
    s.label((p.x + p.right) / 2, p.bottom + 24, '開始', fs=15, fill=C.MUTED)
    s.arrow(p.right + 20, p.cy(1), q.x - 82, p.cy(1), stroke=C.V, sw=2)
    s.label((p.right + 20 + q.x - 82) / 2, p.cy(1) - 14, '消去 x₁', fs=14, fill=C.V, fw=600)
    for c in q.c[0]:
        c.style('dim')
    q[0, 0].style('soft')
    for i in (1, 2):
        for j in (0, 1):
            q[i, j].style('ok')
        q[i, 2].style('idle')
    s.mono(q.x - 14, q.cy(1), 'row →', fs=15, fill=C.V, anchor='end', fw=700)
    s.pointer(q[0, 2].cx, 26, '', up=False)
    s.mono(q[0, 2].cx, 4, 'col', fs=15, fill=C.V, fw=700)
    f = s.rect(q[1, 2].x - 3, q[1, 2].y - 3, q.w + 6, 2 * q.h + 5 + 6, fill='none', stroke=C.V, sw=2.4, rx=8)
    for j, (u, v) in enumerate((('有主元', '已消成 0'), ('沒有主元', '全是 0'))):
        x = q[2, j].cx + (-14 if j == 0 else 14)
        s.line(q[2, j].cx, q.bottom + 7, x, q.bottom + 18, stroke=C.G, sw=1.6)
        s.label(x, q.bottom + 30, u, fs=14, fill=C.G, fw=600)
        s.label(x, q.bottom + 49, v, fs=14, fill=C.G, fw=600)
    s.label(q[1, 2].cx + 14, q.bottom + 30, '在這裡', fs=14, fill=C.V, fw=600, anchor='start')
    s.label(q[1, 2].cx + 14, q.bottom + 49, '找主元', fs=14, fill=C.V, fw=600, anchor='start')
    s.line(q[1, 2].cx + 4, q.bottom + 7, q[1, 2].cx + 26, q.bottom + 18, stroke=C.V, sw=1.6)
    return s


def cases():
    """沒有主元的列：0 = 0 不影響，0 = 1 無解。"""
    s = Scene('兩個只差一個數的方程組消去後的階梯形：左圖最後一列是 0 = 0，自由變數設為 0 後得到 3、0、1；右圖最後一列是 0 = 1，無解')
    bad = [r[:] for r in FREE]
    bad[2][3] = 14
    A, piv, x = _solve(FREE)
    B, piv2, y = _solve(bad)
    assert piv == piv2 == [0, 2] and x == [3, 0, 1] and y is None
    assert A[2] == [0, 0, 0, 0] and B[2] == [0, 0, 0, 1]
    assert all(sum(u * v for u, v in zip(r, x)) == r[3] for r in FREE)
    for ox, M, title, last in ((20, A, '第三條的等號右邊是 13', 'ok'), (372, B, '第三條的等號右邊改成 14', 'bad')):
        t = _Aug(s, ox, 66, M, w=52, h=40, sep=24, fs=17)
        s.label((t.x + t.right) / 2, 10, title, fs=15, fw=600)
        for j in range(3):
            s.mono(t[0, j].cx, 46, f'x{sub(j + 1)}', fs=16, fill=C.O if j == 1 else C.MUTED, fw=600)
        t[0, 0].style('soft')
        t[1, 2].style('soft')
        t[0, 1].style('warm')
        t.style(2, last)
        cx = (t.x + t.right) / 2
        y0 = t.bottom + 26
        if last == 'ok':
            s.label(cx, y0, '0 = 0 一定成立，可以忽略', fs=14, fill=C.G, fw=600)
            s.mono(t.x, y0 + 28, 'x₂ = 0', fs=16, anchor='start', fill=C.O, fw=600)
            s.label(t.x + 76, y0 + 28, '自由變數，取 0', fs=14, anchor='start', fill=C.O)
            s.mono(t.x, y0 + 54, 'x₃ = 1', fs=16, anchor='start', fw=600)
            s.mono(t.x, y0 + 80, 'x₁ = 4 − 2 × 0 − 1 = 3', fs=16, anchor='start', fw=600)
        else:
            s.label(cx, y0, '0 = 1 不可能成立', fs=14, fill=C.R, fw=600)
            s.label(cx, y0 + 28, '無解，輸出 −1', fs=16, fill=C.R, fw=700)
    return s
