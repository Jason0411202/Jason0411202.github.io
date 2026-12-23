from viz import *

N, X = 8, [3, 2, 4, 5, 1, 1, 5, 3]
QS, OUT = [(2, 4), (5, 6), (1, 8), (3, 3)], [11, 2, 24, 4]


def _prefix(op):
    """與 AC 程式相同：prefix[0] = 0，prefix[i] 由 prefix[i - 1] 與第 i 個數算出。"""
    p = [0]
    for v in X:
        p.append(op(p[-1], v))
    return p


P = _prefix(lambda u, v: u + v)
assert [P[b] - P[a - 1] for a, b in QS] == OUT == [sum(X[a - 1:b]) for a, b in QS]


# ── 以下兩個畫法與題目 1650 共用，差別只在運算 ──
def _cancel(s, p, name, sign, row, res, a=2, b=4):
    """上方是陣列，下方逐列對齊：前 b 個數、前 a-1 個數、合併之後剩下的數。
    name 是前綴的名稱，sign 是直式的運算符號，row 是最後一列的標題。回傳陣列。"""
    size, gap, x0 = 46, 6, 128
    q = s.arr(x0, 0, X, size=size, gap=gap, h=40, fs=18)
    s.label(x0 - 16, q[1].cy, '陣列', fs=15, fill=C.INK3, anchor='end')
    q.brace(a, b, f'查詢 [{a}, {b}]', down=False, color=C.V, fs=15, fw=600)
    for i in range(b + 1, N + 1):
        q[i].style('dim')
    y1, y2, y3 = 84, 134, 194
    for y, k in ((y1, b), (y2, a - 1)):
        s.mono(x0 - 16, y + 11, f'prefix[{k}]', fs=15, fill=C.INK3, anchor='end')
        s.label(x0 - 16, y + 31, f'前 {k} 個數的{name}', fs=13, fill=C.MUTED, anchor='end')
    s.label(x0 - 16, y3 + 20, row, fs=15, fill=C.INK3, anchor='end')
    for i in range(1, b + 1):
        s.cell(q[i].x, y1, size, 40, X[i - 1], 'bad' if i < a else 'soft', 18)
        if i < a:
            s.cell(q[i].x, y2, size, 40, X[i - 1], 'bad', 18)
            s.cell(q[i].x, y3, size, 40, '抵銷', 'ghost', 14).t.set(fill=C.R)
        else:
            s.cell(q[i].x, y3, size, 40, X[i - 1], 'ok', 18)
    # 右側是兩個前綴的直式
    xr = q.cx(6) + 26
    s.mono(xr, y1 + 20, p[b], fs=20, fw=700, fill=C.V, anchor='end')
    s.mono(xr, y2 + 20, f'{sign} {p[a - 1]}', fs=20, fw=700, fill=C.R, anchor='end')
    s.line(xr - 72, y3 - 10, xr + 8, y3 - 10, stroke=C.INK3, sw=1.8)
    s.mono(xr, y3 + 20, res, fs=20, fw=700, fill=C.G, anchor='end')
    return q


def _run(s, p, ans, caps, signs=('+', '-'), fmts=(str,), slot=2):
    """建表與四筆查詢：ans(a, b) 是查詢的結果，caps 依序是每一步的說明，signs 是建表與查詢的運算符號。
    下方的算式每種寫法一行，fmts 把數值換成文字，slot 是一個數最多幾個字元。"""
    size, gap, x0 = 46, 6, 70
    px = s.arr(x0, 68, [0] + [''] * N, size=size, gap=gap, h=40, fs=17, first=0, name='prefix')
    x = s.arr(x0 + size + gap, 0, X, size=size, gap=gap, h=40, fs=17, index=False)
    s.label(x0 - 12, x[1].cy, '陣列', fs=15, fill=C.MUTED, anchor='end')
    # 算式的五個部分各自上色：兩個數、運算符號、等號、結果
    fs, ch = 18, 10.8
    w = [slot * ch, len(signs[0]) * ch, slot * ch, ch, slot * ch]
    left = px.cx(4) - (sum(w) + 4 * 9) / 2
    at = [left + sum(w[:k]) + 9 * k + w[k] / 2 for k in range(5)]
    lines = [[s.mono(c, px.low + 24 + k * 25, '', fs=fs, fw=700, fill=C.INK3) for c in at] for k in range(len(fmts))]
    qx = px.cx(N) + size / 2 + 28
    rows = []
    for i, (a, b) in enumerate(QS):
        c = s.cell(qx, i * 40, 60, 32, f'{a} {b}', 'dim', 15)
        rows.append((c, s.mono(qx + 70, i * 40 + 16, '', fs=17, fw=700, anchor='start', fill=C.G)))

    def show(u, v, r, sign, colors):
        for f, t in zip(fmts, lines):
            for node, text in zip(t, (f(u), sign, f(v), '=', f(r))):
                node.set(text=text)
            for node, color in zip(t[::2], colors):
                node.set(fill=color)

    def fill(i):
        for c in (*x, *px):
            c.style('idle')
        px[i - 1].style('soft')
        x[i].style('soft')
        px[i].text(p[i]).style('warm')
        show(p[i - 1], X[i - 1], p[i], signs[0], (C.V, C.V, C.O))

    caps = iter(caps)
    s.step(next(caps))
    for i in (1, 2):
        fill(i)
        s.step(next(caps))
    for i in range(3, N + 1):
        fill(i)
        if i < N:
            s.phase(420)
    s.step(next(caps))
    for k, (a, b) in enumerate(QS):
        for j in range(1, N + 1):
            x[j].style('bad' if j < a else 'soft' if j <= b else 'idle')
        for j in range(N + 1):
            px[j].style('on' if j == b else 'bad' if j == a - 1 else 'idle')
        show(p[b], p[a - 1], ans(a, b), signs[1], (C.V, C.R, C.G))
        rows[k][0].style('on')
        rows[k][1].set(text=ans(a, b))
        if k:
            rows[k - 1][0].style('pale')
        s.step(next(caps))
    assert next(caps, None) is None


def cancel():
    s = Scene('前 4 個數的總和 14 減去前 1 個數的總和 3：兩者都包含第 1 個數，相減後抵銷，剩下第 2 到第 4 個數，總和 11')
    _cancel(s, P, '總和', '-', '相減', P[4] - P[1])
    return s


def run():
    s = Scene('範例的前綴和由左往右逐格填入，再依序回答 [2, 4]、[5, 6]、[1, 8]、[3, 3] 四筆查詢，答案是 11、2、24、4')
    f = lambda a, b: P[b] - P[a - 1]
    add = lambda i: f'{P[i - 1]} + {X[i - 1]} = {P[i]}'
    sub = lambda a, b: f'{P[b]} - {P[a - 1]} = {f(a, b)}'
    _run(s, P, f, [
        '上排是範例的 8 個數，下排的 `prefix[i]` 要存前 i 個數的總和。一個數都不加時總和是 0，所以 `prefix[0]` 先填入 0。右側是四筆查詢。',
        f'i = 1：橙色是新填入的格子，等於左邊一格的 {P[0]} 加上第 1 個數 {X[0]}，得到 {P[1]}。',
        f'i = 2：左邊一格的 {P[1]} 加上第 2 個數 {X[1]}，得到 {P[2]}，也就是前 2 個數的總和。',
        f'其餘各格依同樣的方式由左往右填入：{add(3)}、{add(4)}，一直到 {add(8)}。每一格只需要一次加法。',
        f'查詢 [2, 4]：紫色的 `prefix[4]` 是前 4 個數的總和，紅色的 `prefix[1]` 是前 1 個數的總和。相減後紅色的數抵銷，剩下淺紫色的三個數，輸出 {sub(2, 4)}。',
        f'查詢 [5, 6]：`prefix[6]` 減去 `prefix[4]`，紅色的前 4 個數抵銷，剩下第 5、6 個數，輸出 {sub(5, 6)}。',
        f'查詢 [1, 8]：a = 1，左邊沒有要扣掉的數，減去的是 `prefix[0]` = {P[0]}，輸出 {sub(1, 8)}。',
        f'查詢 [3, 3]：區間只有一個數，`prefix[3]` 減去 `prefix[2]`，剩下第 3 個數，輸出 {sub(3, 3)}。'])
    return s
