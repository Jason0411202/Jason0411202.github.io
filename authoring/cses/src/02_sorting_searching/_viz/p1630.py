from viz import *
from itertools import accumulate, permutations

TASK = [(6, 10), (8, 15), (5, 12)]       # (處理時間, 期限)，依輸入順序
A = [a for a, _ in TASK]
D = sum(d for _, d in TASK)


def count():
    s = Scene('每一列是一個工作的完成時間。第 1 個處理的工作出現在三列，第 2 個出現在兩列，第 3 個只出現在一列；短的先做時三列的總長度比較小')
    U, h, row = 13, 34, 48
    for q, order in enumerate((sorted(A), sorted(A, reverse=True))):
        x0 = 72 + q * 372
        f = list(accumulate(order))
        assert sum(f) == (35, 41)[q] == sum(a * (3 - k) for k, a in enumerate(order))
        s.label(x0, -20, ('短的先做', '長的先做')[q], fs=16, fw=700, anchor='start', fill=C.G if q == 0 else C.R)
        for j in range(3):
            s.label(x0 - 12, j * row + h / 2, f'第 {j + 1} 個', fs=14, anchor='end', fill=C.MUTED)
            x = x0
            for k in range(j + 1):
                s.cell(x, j * row, order[k] * U, h, order[k], ('soft', 'teal', 'idle')[k], fs=17, rx=3)
                x += order[k] * U
            s.mono(x + 12, j * row + h / 2, f[j], fs=18, fw=700, anchor='start')
        s.line(x0, -4, x0, 3 * row - 8, stroke=C.INK3, sw=2)
        s.mono(x0, 3 * row + 14, ' + '.join(f'{a}×{3 - k}' for k, a in enumerate(order)) + f' = {sum(f)}', fs=17,
               anchor='start', fw=700)
        if q:
            s.line(x0 - 78, -30, x0 - 78, 3 * row + 26, stroke=C.LINE, dash='4 5')
    return s


def swap():
    T, p, q, rest = 6, 8, 5, 5
    assert (T, p, q) in set(permutations(A)) and (T, q, p) in set(permutations(A))
    s = Scene('先前已經過了 6 個單位時間。長的 8 排在 5 前面時完成時刻是 14 與 19，交換後是 11 與 19，只有第一個完成時刻提早 3')
    U, x0, h = 23, 108, 44
    X = lambda v: x0 + v * U
    y = (30, 170)
    for v, color in ((T, C.LINE2), (T + p + q, C.G)):
        s.line(X(v), y[0] - 6, X(v), y[1] + h + 8, stroke=color, sw=1.8, dash='5 4')
    for k, (title, a, b, na, nb) in enumerate((('交換前', p, q, 'p', 'q'), ('交換後', q, p, 'q', 'p'))):
        s.label(x0 - 16, y[k] + h / 2, title, fs=16, fw=700, anchor='end')
        s.cell(X(0), y[k], T * U, h, f'T = {T}', 'idle', fs=17, rx=3)
        s.cell(X(T), y[k], a * U, h, f'{na} = {a}', 'warm' if na == 'p' else 'soft', fs=17, rx=3)
        s.cell(X(T + a), y[k], b * U, h, f'{nb} = {b}', 'warm' if nb == 'p' else 'soft', fs=17, rx=3)
        s.cell(X(T + p + q), y[k], rest * U, h, '之後的工作', 'idle', fs=15, rx=3)
        yy = y[k] - 20 if k == 0 else y[k] + h + 22
        s.mono(X(T + a), yy, T + a, fs=20, fw=700, fill=C.R if k == 0 else C.G)
        s.mono(X(T + p + q), yy, T + p + q, fs=20, fw=700, fill=C.G)
    # 第一個完成的時刻由 14 提早到 11，第二個維持 19
    m = (y[0] + h + y[1]) / 2
    s.line(X(T + p), y[0] + h, X(T + p), m, stroke=C.R, sw=1.8, dash='5 4')
    s.line(X(T + q), m, X(T + q), y[1], stroke=C.G, sw=1.8, dash='5 4')
    s.arrow(X(T + p), m, X(T + q) + 2, m, stroke=C.O, sw=2.8)
    s.label(X(T + p) + 14, m - 10, '提早', fs=16, fill=C.O, anchor='start', fw=700)
    s.label(X(T + p) + 14, m + 12, f'p - q = {p - q}', fs=16, fill=C.O, anchor='start', fw=700)
    s.label(X(T + p + q) + 14, m, '不變', fs=16, fill=C.G, anchor='start', fw=700)
    return s


def orders():
    s = Scene('範例的 6 種處理順序排成圖，每條箭頭把相鄰的長在前、短在後交換，完成時間總和都變小，最後都走到由短到長的 5 6 8')
    U, h, W0 = 11, 34, sum(A) * 11
    pos = {(8, 6, 5): (1, 0), (8, 5, 6): (0, 1), (6, 8, 5): (2, 1), (5, 8, 6): (0, 2), (6, 5, 8): (2, 2), (5, 6, 8): (1, 3)}
    assert set(pos) == set(permutations(A))
    px, py = lambda c: 20 + c * 193, lambda r: r * 118
    tot = {}
    for o, (c, r) in pos.items():
        x, y, f = px(c), py(r), list(accumulate(o))
        tot[o] = sum(f)
        best = o == tuple(sorted(A))
        for k, a in enumerate(o):
            s.cell(x + (f[k] - a) * U, y, a * U, h, a, 'ok' if best else 'idle', fs=17, rx=3)
            s.mono(x + f[k] * U, y + h + 13, f[k], fs=14, fill=C.G if best else C.MUTED)
        s.label(x + W0 + 14, y + 8, f'總和 {tot[o]}', fs=16, anchor='start', fw=700, fill=C.G if best else C.INK)
        s.label(x + W0 + 14, y + 30, f'獎勵 {D - tot[o]}', fs=15, anchor='start', fill=C.G if best else C.MUTED, fw=500)
    assert min(tot, key=tot.get) == tuple(sorted(A)) and D - min(tot.values()) == 2
    n = 0
    for o in pos:
        for k in (0, 1):
            if o[k] < o[k + 1]:
                continue
            t = list(o)
            t[k], t[k + 1] = t[k + 1], t[k]
            d = tot[o] - tot[tuple(t)]
            assert d == o[k] - o[k + 1]
            (c1, r1), (c2, r2) = pos[o], pos[tuple(t)]
            side = 1 if max(c1, c2) == 2 else -1                 # 文字放在箭頭外側
            x1 = px(c1) + W0 / 2 + (44 * side if c1 == 1 else -44 * side if c2 == 1 else 0)
            x2 = px(c2) + W0 / 2 + (30 * side if c2 == 1 else 0)
            y1, y2 = py(r1) + h + 27, py(r2) - 9
            s.arrow(x1, y1, x2, y2, stroke=C.V, sw=2.2)
            s.label((x1 + x2) / 2 + 16 * side, (y1 + y2) / 2 + (0 if c1 == c2 else -9 if c1 == 1 else 10),
                    f'{o[k]}、{o[k + 1]} 交換，少 {d}', fs=15, fill=C.V, fw=500, anchor='start' if side > 0 else 'end')
            n += 1
    assert n == 6
    return s


def run():
    s = Scene('範例的最佳順序：由短到長處理 5、6、8，完成時間是 5、11、19，從期限總和 37 逐一扣掉，總獎勵是 2')
    U, h, x0, base = 19, 40, 128, 252
    X = lambda v: x0 + v * U
    ax = s.axis(X(0), X(20), base, 0, 20, ticks=(0,), name='時間', fs=15)
    row = lambda k: 6 + k * 56
    block, right, name = [], [], []
    for i, (a, d) in enumerate(TASK):
        name.append(s.label(x0 - 18, row(i) + h / 2, f'工作 {i + 1}', fs=15, anchor='end', fw=500))
        block.append(s.cell(X(0), row(i), a * U, h, a, 'idle', fs=18, rx=4))
        right.append(s.label(X(9), row(i) + h / 2, f'期限 {d}', fs=16, anchor='start'))
    va = s.var(560, 14, 'ans', D, w=62, h=38, namew=44, fs=17, style='soft')
    vf = s.var(560, 66, 'f', 0, w=62, h=38, namew=44, fs=17, style='idle')
    s.step(f'每個方塊是一個工作，長度是處理時間，處理中的標成紫色，完成時間標成橙色。獎勵是期限減去完成時間，所以先把期限加起來存進 `ans`：10 + 15 + 12 = {D}。')
    order = sorted(range(3), key=lambda i: A[i])
    for k, i in enumerate(order):
        block[i].move(y=row(k))
        name[i].set(y=row(k) + h / 2)
        right[i].set(y=row(k) + h / 2)
    s.step('期限的總和已經固定，剩下的問題是讓完成時間的總和最小。把方塊由短到長排成 5、6、8，依序處理。')
    f, ans, ends, pay = 0, D, [], []
    for k, i in enumerate(order):
        a, d = TASK[i]
        block[i].style('soft')
        s.phase(360)
        block[i].move(X(f), base - h - 3)
        s.phase(620)
        f += a
        old, ans = ans, ans - f
        tick = s.line(X(f), base - h - 14, X(f), base + 6, stroke=C.O, sw=2.4).hide()
        num_ = s.pill(X(f), base + 24, f, 'warm', fs=16, h=28, w=40, mono=True).hide()
        s.phase(30)
        tick.show()
        num_.show()
        vf.set(f, 'warm')
        s.phase(420)
        va.set(ans)
        ends.append(f)
        pay.append(d - f)
        right[i].set(text=f'獎勵 {d} - {f} = {d - f}', x=X(0), fill=C.G if d >= f else C.R)
        s.step(f'{"先" if k == 0 else "接著" if k == 1 else "最後"}處理 {a}，從時刻 {f - a} 做到時刻 {f}。'
               f'`f` = {f} 是它的完成時間，從 `ans` 扣掉：{old} - {f} = {ans}。')
        block[i].style('teal')
        vf.set(style='idle')
    assert ends == [5, 11, 19] and ans == 2 == sum(pay)
    for i in range(3):
        block[i].style('ok')
    va.set(style='ok')
    s.step(f'三個工作都完成。完成時間的總和是 5 + 11 + 19 = {sum(ends)}，總獎勵是 {D} - {sum(ends)} = {ans}，也等於上方三個獎勵 7、-1、-4 的和。')
    return s
