import re
from fractions import Fraction
from viz import *


def _rich(s, x, y, text, fs=14, fill=C.INK, fw=600, anchor='middle'):
    """一行文字，^{…} 寫成上標，_{…} 寫成下標。逐段排列，上下標的數字高度一致。"""
    run, w = [], 0
    for mark, body, gap, han, word in re.findall(r'([\^_])\{([^}]*)\}|( +)|([\u2e80-\uffff]+)|([^\^_ \u2e80-\uffff]+)', text):
        if gap:
            w += fs * 0.3
            continue
        size = round(fs * 0.75) if mark else fs
        run.append((w, body or han or word, size, {'^': -0.4, '_': 0.3}.get(mark, 0) * fs, bool(han)))
        w += tw(body or han or word, size)
    x -= {'start': 0, 'middle': w / 2, 'end': w}[anchor]
    for dx, t, size, dy, han in run:
        (s.label if han else s.mono)(x + dx, y + dy, t, fs=size, fill=fill, fw=fw, anchor='start')


def _expect(n, k):
    """最大值的期望值，以分數精確計算。"""
    return sum(j * (Fraction(j, k) ** n - Fraction(j - 1, k) ** n) for j in range(1, k + 1))


def _split(n, k):
    """答案乘以 10^6 之後的整數部分 q 與小數部分 frac。"""
    y = _expect(n, k) * 10 ** 6
    return int(y), y - int(y)


def _output(n, k):
    """四捨六入五成雙到小數點後第六位。"""
    q, f = _split(n, k)
    if f > Fraction(1, 2) or f == Fraction(1, 2) and q % 2:
        q += 1
    return f'{q // 10 ** 6}.{q % 10 ** 6:06d}'


assert _output(2, 3) == '2.444444' and _expect(7, 10) == Fraction('9.1919575') and _output(7, 10) == '9.191958'


def run():
    K = 3
    s = Scene('兩個小孩各拿 1 到 3 顆糖果的 9 種結果：最大值是 1、2、3 的各有 1、3、5 格，9 格的平均是 22/9')
    s.label(214, 8, '第 1 個小孩的糖果數', fs=14, fill=C.MUTED)
    t = s.table(82, 22, [[max(a, b) for a in range(1, K + 1)] for b in range(1, K + 1)], w=66, h=58, gap=6,
                rows=[1, 2, 3], cols=[1, 2, 3], headfs=16, fs=22, style='plain')
    s.label(52, t.y + 74, '第 2 個', fs=14, fill=C.MUTED, anchor='end')
    s.label(52, t.y + 94, '小孩的', fs=14, fill=C.MUTED, anchor='end')
    s.label(52, t.y + 114, '糖果數', fs=14, fill=C.MUTED, anchor='end')
    info = s.mono((t.x + t.right) / 2, t.bottom + 30, '', fs=17, fw=700, fill=C.V)
    f = t.frame(1, 1, 1, 1, pad=4).hide()
    # 右側：把 9 格依 M 的值分成三列
    lx, ly, tw_, gap = 372, t.y + 6, 36, 5
    row = {j: ly + (j - 1) * 58 for j in range(1, K + 1)}
    for j in row:
        s.mono(lx, row[j] + tw_ / 2, f'M = {j}', fs=16, anchor='start', fw=600, fill=C.INK3)
    res = {j: s.mono(lx + 66 + 5 * (tw_ + gap) + 6, row[j] + tw_ / 2, '', fs=17, anchor='start', fw=700, fill=C.V) for j in row}
    s.step('9 格是 9 種機率相同的結果：直的一行是第 1 個小孩的糖果數，橫的一列是第 2 個小孩的。格子裡的數字是兩人之中較多的那個，也就是 M。')
    tiles = {}

    def collect(j):
        """把 M = j 的格子抄一份到右側的第 j 列。"""
        cells = [(a, b) for a in range(1, K + 1) for b in range(1, K + 1) if max(a, b) == j]
        for a in range(1, j + 1):
            for b in range(1, j + 1):
                t[a, b].style('on' if (a, b) in cells else 'dim')
        s.phase(420)
        out = []
        for a, b in cells:
            c = t[a, b]
            out.append(s.cell(c.cx - tw_ / 2, c.cy - tw_ / 2, tw_, tw_, j, 'soft', 17, 6).hide())
        s.phase(30)
        for c in out:
            c.show()
        s.phase(60)
        for q, c in enumerate(out):
            c.move(lx + 66 + q * (tw_ + gap), row[j])
        s.phase(640)
        res[j].set(text=f'= {j * len(cells)}')
        tiles[j] = out
        return len(cells)

    n = {}
    t.fit(f, 1, 1, 1, 1)
    f.show()
    s.phase(420)
    n[1] = collect(1)
    info.set(text='P(M ≤ 1) = P(M = 1) = 1/9')
    s.step('M ≤ 1 代表兩人都不超過 1 顆，只有紫框裡的 1 格，機率是 1/9。這一格的 M 就是 1，抄到右側的第一列。')
    for j in (2, 3):
        t.fit(f, 1, 1, j, j)
        for a in range(1, j + 1):
            for b in range(1, j + 1):
                t[a, b].style('pale')
        info.set(text=f'P(M ≤ {j}) = {j * j}/9')
        s.step(f'M ≤ {j} 代表兩人都不超過 {j} 顆，是左上角 {j} × {j} 的正方形，共 {j * j} 格，機率是 {j * j}/9。')
        n[j] = collect(j)
        assert n[j] == j * j - (j - 1) ** 2 and Fraction(n[j], 9) == Fraction(j, 3) ** 2 - Fraction(j - 1, 3) ** 2
        info.set(text=f'P(M = {j}) = {j * j}/9 − {(j - 1) ** 2}/9 = {n[j]}/9')
        s.step(f'灰色的 {(j - 1) ** 2} 格是 M ≤ {j - 1}，前面已經算過。扣掉之後，剩下的 L 形 {n[j]} 格就是 M = {j}，機率是 {j * j}/9 − {(j - 1) ** 2}/9 = {n[j]}/9。')
    total = sum(j * n[j] for j in n)
    assert total == 22 and Fraction(total, 9) == _expect(2, 3)
    f.hide()
    info.set(text='')
    for a in range(1, K + 1):
        for b in range(1, K + 1):
            t[a, b].style('plain')
    for j in tiles:
        for c in tiles[j]:
            c.style('ok')
        res[j].set(fill=C.G)
    yb = row[3] + tw_ + 22
    s.line(lx, yb - 10, lx + 330, yb - 10, stroke=C.LINE2, sw=1.6)
    s.mono(lx, yb + 14, f'(1 + 6 + 15) / 9 = {total}/9', fs=17, anchor='start', fw=700, fill=C.G)
    s.mono(lx, yb + 42, f'≈ {_output(2, 3)}', fs=17, anchor='start', fw=700, fill=C.G)
    s.step(f'期望值是 9 格的平均。M 是 1、2、3 的各有 1、3、5 格，合計 1 + 6 + 15 = {total}，除以 9 約為 {_output(2, 3)}，與範例的輸出相同。')
    return s


def double():
    mid = Fraction('9.1919575')
    near = Fraction(float(mid))             # 最接近中點的 double
    up = Fraction(math.nextafter(float(mid), 10))
    step = up - near
    assert near < mid < up and mid - near < up - mid and f'{float(mid):.6f}' == '9.191957'
    s = Scene('9.1919575 恰好在 9.191957 與 9.191958 的正中間；放大之後，double 只能存放固定間隔的數，最接近中點的一個在中點的左邊')
    ax = s.axis(60, 660, 34, 0, 2, fmt=lambda v: ('9.191957', '9.1919575', '9.191958')[v], fs=15)
    ax.dot(1, color=C.O, r=7)
    s.label(ax.at(1), 10, '答案恰好在正中間', fs=14, fill=C.O, fw=600)
    y2 = 158
    s.path(f'M{ax.at(1) - 7} 62 L48 {y2 - 30} H672 L{ax.at(1) + 7} 62 Z', fill=C.PAPER2, stroke=C.LINE, sw=1)
    s.label(ax.at(1), y2 - 50, '放大中點附近', fs=14, fill=C.INK3)
    U = 100 / 1e-15                         # 每 10^−15 畫 100 px
    s.line(48, y2, 672, y2, stroke=C.LINE2, sw=2)
    X = lambda v: ax.at(1) + float(v - mid) * U
    for q in (-1, 0, 1, 2):
        x = X(near + q * step)
        s.line(x, y2 - 14, x, y2 + 14, stroke=C.V if q == 0 else C.INK3, sw=2.4)
    s.brace(X(up), X(up + step), y2 + 18, '', color=C.INK3)
    _rich(s, X(up + step / 2), y2 + 42, '相鄰的 double 約差 1.8·10^{−15}', fill=C.INK3, fw=500)
    assert 1.7e-15 < float(step) < 1.8e-15
    s.circle(X(near), y2, 8, fill=C.V, stroke=C.WHITE, sw=1.5)
    s.circle(X(mid), y2, 8, fill=C.O, stroke=C.WHITE, sw=1.5)
    s.arrow(X(mid) - 6, y2 - 12, X(near) + 9, y2 - 12, stroke=C.V, sw=2.2, bend=-12)
    s.label(X(near), y2 + 30, '實際存放的數', fs=14, fill=C.V, fw=600)
    s.label(X(near), y2 + 50, '在中點的左邊', fs=14, fill=C.V, fw=600)
    yb = y2 + 92
    s.mark(70, yb, False, r=10)
    s.label(90, yb, '直接輸出：在中點左邊，捨去成 9.191957', fs=15, anchor='start', fill=C.R, fw=600)
    s.mark(70, yb + 30, True, r=10)
    s.label(90, yb + 30, '正確答案：恰好在中點，最後一位取偶數，9.191958', fs=15, anchor='start', fill=C.G, fw=600)
    return s


def rounding():
    s = Scene('答案乘以 10 的 6 次方之後在 q 與 q + 1 之間的位置：範例的小數部分約 0.44，捨去；n = 7、k = 10 恰好在中點，q 是奇數所以進位')
    for r, (n, k) in enumerate(((2, 3), (7, 10))):
        q, f = _split(n, k)
        y = 66 + r * 142
        s.label(14, y - 34, f'n = {n}、k = {k}', fs=16, fw=700, anchor='start')
        dec = 2 if f != Fraction(1, 2) else 1
        s.mono(14, y - 8, f'y {"≈" if dec == 2 else "="} {q + float(f):.{dec}f}', fs=14, anchor='start', fill=C.V, fw=600)
        x0, x1 = 176, 540
        X = lambda v: x0 + float(v) * (x1 - x0)
        s.line(x0 - 14, y, x1 + 14, y, stroke=C.LINE2, sw=2)
        tie = f == Fraction(1, 2)
        up = f > Fraction(1, 2) or tie and q % 2 == 1
        for v, name in ((0, 'q'), (1, 'q + 1')):
            good = v == int(up)
            s.line(X(v), y - 7, X(v), y + 7, stroke=C.G if good else C.INK3, sw=2.4)
            s.mono(X(v), y + 22, q + v, fs=16, fw=700, fill=C.G if good else C.INK3)
            s.mono(X(v) - (22 if tie else 0), y + 44, name, fs=14, fill=C.MUTED)
            if tie:
                s.label(X(v) + (18 if v == 0 else 32), y + 44, '奇數' if (q + v) % 2 else '偶數', fs=14, fw=600, fill=C.G if good else C.R)
        s.line(X(0.5), y - 24, X(0.5), y + 12, stroke=C.O, sw=2.2, dash='5 4')
        s.label(X(0.5), y + 28, '中點 0.5', fs=14, fill=C.O, fw=600)
        goal = X(int(up))
        a = X(f)
        s.arrow(a, y - 11, goal + (10 if goal < a else -10), y - 11, stroke=C.G, sw=2.4, bend=-26 if goal < a else 26, head=9)
        s.circle(a, y, 8, fill=C.V, stroke=C.WHITE, sw=1.5)
        s.mono(a + (0 if tie else -4), y - 40, f'frac = {float(f):.1f}' if tie else f'frac ≈ {float(f):.2f}', fs=16, fw=700, fill=C.V)
        s.label(586, y - 22, '捨去' if not tie else '取偶數，進位', fs=15, anchor='start', fw=600)
        s.mono(586, y + 2, _output(n, k), fs=18, anchor='start', fw=700, fill=C.G)
    s.line(14, 138, 680, 138, stroke=C.LINE, dash='4 5')
    return s


def gap():
    d = {(n, k): abs(_split(n, k)[1] - Fraction(1, 2)) for n in range(1, 101) for k in range(1, 101)}
    ties = [c for c in d if d[c] == 0]
    rest = min(v for v in d.values() if v)
    assert len(d) == 10 ** 4 and len(ties) == 6 and (7, 10) in ties and 3e-5 < float(rest) < 3.2e-5
    s = Scene('frac 與 0.5 的距離，對數刻度：恰好在中點的 6 組最多偏離約 10 的 −11 次方，其餘 9994 組至少約 3·10 的 −5 次方，門檻 10 的 −6 次方落在兩者之間')
    x0, x1, lo, hi, y = 40, 680, -12, 0, 150
    X = lambda e: x0 + (e - lo) / (hi - lo) * (x1 - x0)
    s.line(x0 - 8, y, x1 + 8, y, stroke=C.LINE2, sw=2)
    for e in range(lo, hi + 1, 2):
        s.line(X(e), y - 4, X(e), y + 4, stroke=C.LINE2, sw=1.6)
        _rich(s, X(e), y + 20, '1' if e == 0 else f'10^{{−{-e}}}', fill=C.MUTED, fw=500)
    s.label((x0 + x1) / 2, y + 42, 'frac 與 0.5 的距離，越往左越接近中點', fs=14, fill=C.MUTED)
    err = math.log10(1.5e-11)               # 與分數比對後得到的最大誤差
    a = s.cell(X(lo) - 8, y - 42, X(err) - X(lo) + 8, 36, '', 'soft', rx=4)
    s.label(X(lo) - 8, y - 82, f'恰好在中點的 {len(ties)} 組', fs=15, anchor='start', fw=700, fill=C.V)
    _rich(s, X(lo) - 8, y - 60, '只有浮點誤差，最多約 10^{−11}', anchor='start', fill=C.INK3, fw=500)
    b0 = X(math.log10(float(rest)))
    s.cell(b0, y - 42, X(math.log10(0.5)) - b0, 36, '', 'teal', rx=4)
    s.label(b0, y - 82, f'其餘 {len(d) - len(ties)} 組', fs=15, anchor='start', fw=700, fill=C.T)
    _rich(s, b0, y - 60, '最近的也有約 3·10^{−5}', anchor='start', fill=C.INK3, fw=500)
    s.line(X(-6), 22, X(-6), y + 4, stroke=C.O, sw=2.6, dash='7 5')
    _rich(s, X(-6), 8, '門檻 10^{−6}', fs=16, fw=700, fill=C.O)
    return s
