from bisect import bisect_left, bisect_right

from viz import *

PAY = [3, 7, 2, 2, 5]
QS = [('?', 2, 3), ('!', 3, 6), ('?', 2, 3)]
OUT = [3, 2]


class _Bit:
    """與 AC 程式相同：先收集全部薪水再壓縮，BIT 以壓縮後的索引記錄人數。"""

    def __init__(self, pay, qs):
        self.p = [0] + list(pay)
        self.vals = sorted(set(pay) | {q[2] for q in qs if q[0] == '!'})
        self.m = len(self.vals)
        self.b = [0] * (self.m + 1)
        for v in pay:
            self.add(self.idx(v), 1)

    def idx(self, v):
        return bisect_left(self.vals, v) + 1

    def add(self, i, d):
        while i <= self.m:
            self.b[i] += d
            i += i & -i

    def sum(self, i):
        s = 0
        while i > 0:
            s += self.b[i]
            i -= i & -i
        return s

    def change(self, k, x):
        self.add(self.idx(self.p[k]), -1)
        self.p[k] = x
        self.add(self.idx(x), 1)

    def bounds(self, a, b):
        """回傳 (lo, hi)。"""
        return bisect_left(self.vals, a), bisect_right(self.vals, b)

    def count(self):
        """每一種薪水的人數，由相鄰兩個前綴和相減得到。"""
        return [self.sum(i) - self.sum(i - 1) for i in range(1, self.m + 1)]


def _check():
    t, out = _Bit(PAY, QS), []
    for op, a, b in QS:
        if op == '!':
            t.change(a, b)
        else:
            lo, hi = t.bounds(a, b)
            out.append(t.sum(hi) - t.sum(lo))
            assert out[-1] == sum(a <= v <= b for v in t.p[1:])
    assert out == OUT
    for a in range(1, 10):  # 邊界不在 vals 中也正確
        for b in range(a, 10):
            lo, hi = t.bounds(a, b)
            assert t.sum(hi) - t.sum(lo) == sum(a <= v <= b for v in t.p[1:])


_check()


def run():
    t = _Bit(PAY, QS)
    vals = t.vals
    assert vals == [2, 3, 5, 6, 7]
    s = Scene('五位員工依薪水排成五欄：查詢 2 到 3 得到 3 人；員工 3 的薪水由 2 改成 6 之後再查一次，得到 2 人')
    x0, w, gap, base = 78, 66, 10, 178
    p = s.arr(x0, 0, PAY, size=w, gap=gap, h=34, fs=18, style='plain')
    col = lambda i: x0 + (i - 1) * (w + gap)
    cx = lambda i: col(i) + w / 2
    for y, text in ((17, '薪水 p'), (46, '員工')):
        s.label(x0 - 14, y, text, fs=14, fill=C.MUTED, anchor='end')
    # 薪水的五欄：底線、薪水、索引、人數
    g = s.g(0, 0, op=1)
    g.line(x0 - 6, base, cx(5) + w / 2 + 6, base, stroke=C.LINE2, sw=2)
    for y, text in ((base + 18, '薪水'), (base + 42, '索引'), (base + 72, '人數')):
        g.label(x0 - 14, y, text, fs=14, fill=C.MUTED, anchor='end')
    pay = [g.mono(cx(i), base + 18, v, fs=18, fw=700) for i, v in enumerate(vals, 1)]
    for i in range(1, 6):
        g.mono(cx(i), base + 42, i, fs=13, fill=C.MUTED)
    num_ = [g.cell(col(i), base + 56, w, 32, '', 'idle', 17) for i in range(1, 6)]
    g.hide()
    px = cx(5) + w / 2 + 30
    s.label(px + 40, -6, '查詢', fs=13, fill=C.MUTED)
    s.label(px + 104, -6, '輸出', fs=13, fill=C.MUTED)
    rows = []
    for i, (op, a, b) in enumerate(QS):
        c = s.cell(px, 10 + i * 40, 80, 32, f'{op} {a} {b}', 'dim', 15)
        rows.append((c, s.mono(px + 104, 26 + i * 40, '', fs=17, fw=700, fill=C.G)))
    s.step('上排是 5 位員工的初始薪水，格子下方是員工編號。右側是三筆查詢：`?` 詢問薪水在範圍內的人數，`!` 修改一位員工的薪水。')
    # 收集薪水
    rows[1][0].style('warm')
    g.show()
    pay[3].set(fill=C.O)
    s.step('先讀入全部查詢，橙色的 `! 3 6` 會出現新的薪水 6。把 5 個初始薪水與 6 一起排序去重，得到 2、3、5、6、7，依序對應索引 1 到 5。')
    # 每位員工放進自己的欄位
    rows[1][0].style('dim')
    pay[3].set(fill=C.INK)
    R0 = 32
    stack = {i: [] for i in range(1, 6)}
    top = lambda k: base - 6 - (k + 1) * (R0 + 4)
    tok = {}
    for k, v in enumerate(PAY, 1):
        tok[k] = s.cell(p.cx(k) - R0 / 2, 1, R0, R0, k, 'teal', 16, R0 / 2).hide()
    s.phase(30)
    for k, v in enumerate(PAY, 1):
        i = t.idx(v)
        tok[k].show()
        tok[k].move(cx(i) - R0 / 2, top(len(stack[i])))
        stack[i].append(k)
    s.phase(700)
    cnt = t.count()
    assert cnt == [len(stack[i]) for i in range(1, 6)] == [2, 1, 1, 0, 1]
    for c, v in zip(num_, cnt):
        c.text(v)
    s.step('青色圓圈是員工編號，每位員工放進自己薪水的那一欄，一欄有幾個圓圈，人數就是多少。員工 3 與 4 的薪水都是 2；薪水 6 目前沒有人。程式以 BIT 存放這些人數。')

    def ask(k, extra=''):
        """標出查詢範圍內的欄位並輸出。"""
        op, a, b = QS[k]
        lo, hi = t.bounds(a, b)
        assert (lo, hi) == (0, 2)
        for i in range(1, 6):
            on = lo < i <= hi
            num_[i - 1].style('on' if on else 'idle')
            for e in stack[i]:
                tok[e].style('tealfill' if on else 'teal')
        got = [t.count()[i - 1] for i in range(lo + 1, hi + 1)]
        res = t.sum(hi) - t.sum(lo)
        assert res == sum(got) == OUT[0 if k == 0 else 1]
        rows[k][1].set(text=res)
        return lo, hi, ' + '.join(map(str, got)), res

    rows[0][0].style('on')
    s.phase(300)
    lo, hi, expr, res = ask(0)
    s.step(f'`? 2 3`：不超過 3 的薪水有 {hi} 種，`hi` = {hi}；小於 2 的薪水有 {lo} 種，`lo` = {lo}。答案是 `sum({hi}) - sum({lo})`，也就是前 2 欄的人數 {expr} = {res}。')
    # 修改：先從舊的欄位移除
    for i in range(1, 6):
        num_[i - 1].style('idle')
        for e in stack[i]:
            tok[e].style('teal')
    rows[0][0].style('pale')
    rows[1][0].style('on')
    p[3].style('on')
    tok[3].style('warm')
    s.phase(560)
    old = t.count()
    t.add(t.idx(t.p[3]), -1)
    assert stack[1] == [3, 4]
    stack[1].remove(3)
    tok[3].move(cx(1) - R0 / 2, top(2))
    s.phase(520)
    tok[4].move(cx(1) - R0 / 2, top(0))
    num_[0].text(t.count()[0]).style('warm')
    s.step(f'`! 3 6`：員工 3 目前的薪水 `p[3]` 是 2，先從薪水 2 的那一欄移走，索引 1 的人數由 {old[0]} 變成 {t.count()[0]}。')
    num_[0].style('idle')
    old = t.count()
    t.p[3] = 6
    t.add(t.idx(6), 1)
    stack[4].append(3)
    tok[3].move(cx(4) - R0 / 2, top(0))
    num_[3].text(t.count()[3]).style('warm')
    p[3].text(6).style('warm')
    assert t.count() == [len(stack[i]) for i in range(1, 6)] == [1, 1, 1, 1, 1]
    s.step(f'再放進薪水 6 的那一欄，索引 4 的人數由 {old[3]} 變成 {t.count()[3]}，並把 `p[3]` 改成 6，之後再修改員工 3 時才知道舊薪水是多少。')
    rows[1][0].style('pale')
    rows[2][0].style('on')
    p[3].style('plain')
    tok[3].style('teal')
    s.phase(300)
    lo, hi, expr, res = ask(2)
    s.step(f'再次查詢 `? 2 3`：`hi` 與 `lo` 仍是 {hi} 與 {lo}，前 2 欄的人數變成 {expr} = {res}。員工 3 的薪水已經不在範圍內。')
    return s


def bounds():
    t = _Bit(PAY, QS)
    t.change(3, 6)
    a, b = 4, 6
    lo, hi = t.bounds(a, b)
    vals, cnt = t.vals, t.count()
    assert (lo, hi) == (2, 4) and t.sum(hi) == 4 and t.sum(lo) == 2 and a not in vals
    s = Scene('查詢 4 到 6：vals 中小於 4 的有 2 種，不超過 6 的有 4 種，相減剩下索引 3 與 4，也就是薪水 5 與 6 的兩位員工', minw=700)
    w, gap, y1 = 64, 14, 146
    unit = w + gap
    ax = s.axis(60, 60 + 7 * unit, 64, 1, 8, name='薪水')
    ax.bar(a, b, 14, f'查詢 [{a}, {b}]', 'soft', h=28, fs=15)
    for v in (a, b):
        s.line(ax.at(v), 42, ax.at(v), 60, stroke=C.V, sw=2, dash='4 4')
    x0 = ax.at(5) - 2 * unit - w / 2
    c = s.arr(x0, y1, vals, size=w, gap=gap, h=36, fs=18)
    style = lambda i: 'bad' if i <= lo else 'ok' if i <= hi else 'dim'
    for i, v in enumerate(vals, 1):
        c[i].style(style(i))
        s.line(ax.at(v), 90, c.cx(i), y1 - 4, stroke={'bad': C.R, 'ok': C.G, 'dim': C.LINE2}[style(i)], sw=1.8)
        ax.dot(v, color={'bad': C.R, 'ok': C.G, 'dim': C.FAINT}[style(i)], r=6)
    s.mono(x0 - 16, c[1].cy, 'vals', fs=15, fill=C.INK3, anchor='end')
    s.label(x0 - 16, y1 + 48, '索引', fs=14, fill=C.MUTED, anchor='end')
    y2 = y1 + 68
    n = s.cells(x0, y2, cnt, size=w, gap=gap, h=32, fs=17)
    for i, k in enumerate(n, 1):
        k.style(style(i))
    s.label(x0 - 16, n[0].cy, '人數', fs=14, fill=C.INK3, anchor='end')
    # 兩個前綴與相減的結果
    right = x0 + 5 * (w + gap) - gap
    for y, l, r, text, st in ((y2 + 48, 1, hi, f'sum({hi})：共 {t.sum(hi)} 人', 'soft'), (y2 + 84, 1, lo, f'sum({lo})：共 {t.sum(lo)} 人', 'bad'),
                              (y2 + 120, lo + 1, hi, f'{t.sum(hi)} - {t.sum(lo)} = {t.sum(hi) - t.sum(lo)} 人', 'ok')):
        s.cell(c[l].x, y, c[r].x + w - c[l].x, 28, text, st, 15)
    s.label(right + 14, y2 + 62, '薪水不超過 6', fs=14, fill=C.V, anchor='start')
    s.label(right + 14, y2 + 98, '薪水小於 4', fs=14, fill=C.R, anchor='start')
    s.label(right + 14, y2 + 134, '薪水是 5 或 6', fs=14, fill=C.G, anchor='start')
    # 兩條分界
    for k, name in ((lo, 'lo'), (hi, 'hi')):
        x = c[k].x + w + gap / 2
        s.line(x, y1 - 10, x, y2 + 40, stroke=C.O, sw=2.2, dash='6 5')
        s.mono(x, y1 - 24, f'{name} = {k}', fs=15, fill=C.O, fw=700)
    return s
