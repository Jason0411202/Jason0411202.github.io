from viz import *

LIM = 322267
TESTS = [5, 30, 322266]


def _table():
    """與程式相同的填表順序，後寫入的 c 會覆蓋先寫入的 c。"""
    two = [-1] * (LIM + 1)
    c = 0
    while c * c <= LIM:
        d = c
        while c * c + d * d <= LIM:
            two[c * c + d * d] = c
            d += 1
        c += 1
    return two


TWO = _table()


def _search(n):
    """依程式的順序枚舉 (a, b)，回傳嘗試過的 (a, b, r) 與輸出。"""
    tried = []
    a = 0
    while a * a <= n:
        b = a
        while a * a + b * b <= n:
            r = n - a * a - b * b
            tried.append((a, b, r))
            if TWO[r] != -1:
                c = TWO[r]
                d = math.isqrt(r - c * c)
                assert c * c + d * d == r and c <= d
                return tried, (a, b, c, d)
            b += 1
        a += 1
    raise AssertionError(n)


def _m(v):
    return str(v).replace('-', '−')


def _square(p, x, base, k, u, style):
    """邊長 k 的正方形，由 k × k 個單位格組成，底部對齊 base。"""
    fill, stroke, _, _ = STYLES[style]
    if k == 0:
        p.line(x - 7, base, x + 7, base, stroke=C.LINE2, sw=2.4)
        return
    y = base - k * u
    p.rect(x - k * u / 2, y, k * u, k * u, fill=fill, stroke=stroke, sw=1.8)
    for i in range(1, k):
        p.line(x - k * u / 2 + i * u, y, x - k * u / 2 + i * u, base, stroke=stroke, sw=0.8)
        p.line(x - k * u / 2, y + i * u, x + k * u / 2, y + i * u, stroke=stroke, sw=0.8)


def split():
    s = Scene('30 的兩組答案畫成四個正方形並分成前後兩半：0、1、2、5 的前半是 1 格、後半是 29 格，1、2、3、4 的前半是 5 格、後半是 25 格')
    u = 19
    mid = 388
    s.label(262, 8, '前半 a、b', fs=16, fill=C.V, fw=700)
    s.label(528, 8, '後半 c、d', fs=16, fill=C.T, fw=700)
    n = 30
    for (a, b, c, d), base, name in (((0, 1, 2, 5), 132, '程式的輸出'), ((1, 2, 3, 4), 296, '範例的輸出')):
        assert a * a + b * b + c * c + d * d == n
        s.label(20, base - 52, name, fs=15, anchor='start', fw=600)
        s.mono(20, base - 26, f'{a} {b} {c} {d}', fs=17, anchor='start', fw=700)
        s.mono(20, base + 48, f'{n} =', fs=17, anchor='start', fw=700)
        xs = (212, 312, 466, 590)
        for x, k, st in zip(xs, (a, b, c, d), ('soft', 'soft', 'teal', 'teal')):
            _square(s, x, base, k, u, st)
            s.mono(x, base + 18, f'{k}{sup(2)} = {k * k}', fs=16, fw=600, fill=C.V if st == 'soft' else C.T)
        for k, t, col in ((a * a + b * b, 262, C.V), (c * c + d * d, 528, C.T)):
            s.mono(t, base + 18, '+', fs=16, fill=col, fw=700)
            s.mono(t, base + 48, k, fs=18, fill=col, fw=700)
        s.mono(mid, base + 48, '+', fs=17, fw=700, stroke=C.PAPER, sw=6, paint_order='stroke')
    s.line(mid, 0, mid, 166, stroke=C.LINE2, sw=1.8, dash='6 5')
    s.line(mid, 194, mid, 330, stroke=C.LINE2, sw=1.8, dash='6 5')
    return s


def table():
    n, m = 30, 6
    s = Scene('不超過 30 的兩平方和排成三角形的格子，第 c 列第 d 行是 c 平方加 d 平方：5 在第 1 列第 2 行，25 出現在兩格，29 在第 2 列第 5 行，30 沒有出現')
    w, h, gap = 50, 42, 5
    x0, y0 = 62, 48
    pos = {}
    s.mono(x0 - 22, y0 - 22, 'c \\ d', fs=14, fill=C.MUTED)
    for d in range(m):
        s.mono(x0 + d * (w + gap) + w / 2, y0 - 22, d, fs=16, fill=C.MUTED, fw=600)
    seen = {}
    for c in range(m):
        s.mono(x0 - 22, y0 + c * (h + gap) + h / 2, c, fs=16, fill=C.MUTED, fw=600)
        for d in range(c, m):
            v = c * c + d * d
            pos[c, d] = s.cell(x0 + d * (w + gap), y0 + c * (h + gap), w, h, v, 'plain' if v <= n else 'dim', 17)
            if v <= n:
                seen.setdefault(v, []).append((c, d))
    assert seen[5] == [(1, 2)] and seen[29] == [(2, 5)] and seen[25] == [(0, 5), (3, 4)] and 30 not in seen
    assert [v for v, q in seen.items() if len(q) > 1] == [25]
    assert TWO[5] == 1 and TWO[29] == 2 and TWO[25] == 3 and TWO[30] == -1
    pos[1, 2].style('soft')
    pos[2, 5].style('ok')
    for q in seen[25]:
        pos[q].style('warm')
    x = 440
    for k, (col, a, b) in enumerate(((C.V, f'5 = 1{sup(2)} + 2{sup(2)}', 'two[5] = 1'), (C.G, f'29 = 2{sup(2)} + 5{sup(2)}', 'two[29] = 2'),
                                     (C.O, '25 出現兩次', 'two[25] = 3'), (C.R, '30 沒有出現', 'two[30] = −1'))):
        y = y0 + 14 + k * 62
        s.rect(x, y - 10, 5, 46, fill=col, stroke='none', sw=0, rx=2)
        s.label(x + 18, y, a, fs=16, anchor='start', mono=a[-1] == '²', fw=600)
        s.mono(x + 18, y + 26, b, fs=17, anchor='start', fw=700, fill=col)
    s.label(x0, y0 + 6 * (h + gap) - 16, '灰色超過 30，不需要', fs=14, fill=C.MUTED, anchor='start')
    return s


def run():
    s = Scene('三筆範例的查表過程：5 剩下 5 查到 c = 1；30 先剩下 30 查不到，改取 b = 1 剩下 29 查到 c = 2；322266 改取 b = 1 剩下 322265 查到 c = 187')
    x0 = 44
    s.mono(x0 - 12, 45, 'two', fs=16, fill=C.MUTED, anchor='end', fw=600)
    r1 = s.arr(x0, 26, [_m(v) for v in TWO[:16]], size=37, gap=4, first=0, fs=16)
    r2 = s.arr(x0, 96, [_m(v) for v in TWO[16:31]], size=37, gap=4, first=16, fs=16)
    cell = lambda v: r1[v] if v < 16 else r2[v]

    def rest():
        for v in range(31):
            cell(v).style('ok' if TWO[v] != -1 else 'dim')

    rest()
    y = 188
    ln = [s.mono(x0, y + k * 28, '', fs=17, anchor='start', fw=600) for k in range(6)]

    def say(*rows):
        for k, node in enumerate(ln):
            t, col = rows[k] if k < len(rows) else ('', C.INK)
            node.set(text=t, fill=col)

    def picture(sides, base=300, u=17):
        """四個正方形與加總的算式。"""
        g = s.g(0, 0, op=0)
        x = 400
        for i, k in enumerate(sides):
            half = max(k * u / 2, 13)
            x += half
            _square(g, x, base, k, u, 'soft' if i < 2 else 'teal')
            g.mono(x, base + 20, f'{k}{sup(2)}', fs=17, fw=700, fill=C.V if i < 2 else C.T)
            x += half
            if i < 3:
                g.mono(x + 14, base + 20, '+', fs=17, fw=600)
                x += 28
        g.mono(x + 12, base + 20, f'= {sum(k * k for k in sides)}', fs=17, anchor='start', fw=700)
        return g

    big = s.g(0, 0, op=0)
    big.mono(392, 236, '…', fs=20, fill=C.MUTED)
    bc = {v: big.cell(412 + i * 96, 214, 90, 42, _m(TWO[v]), 'ok' if TWO[v] != -1 else 'dim', 18) for i, v in enumerate((322265, 322266))}
    for v, c in bc.items():
        big.mono(c.cx, 272, v, fs=15, fill=C.MUTED)
    big.mono(622, 236, '…', fs=20, fill=C.MUTED)
    big.mono(412, 196, 'two', fs=16, fill=C.MUTED, anchor='start', fw=600)

    assert TWO[29] == 2 and 2 * 2 + 5 * 5 == 29 and TWO[30] == -1
    say((f'two[29] = 2：29 = 2{sup(2)} + 5{sup(2)}', C.G), ('two[30] = −1：不存在', C.MUTED))
    s.step('上方是表 `two`，格子下方是 v。綠色代表 v 可以寫成 c^2 + d^2，格內記錄其中一組的 c，而且 c ≤ d；灰色的 −1 代表 v 不能寫成兩個平方數的和。')

    out = []
    num_ = ['第一筆', '第二筆', '第三筆']
    shown = None
    for i, n in enumerate(TESTS):
        tried, ans = _search(n)
        out.append(ans)
        if shown:
            shown.hide()
            shown = None
        if n > 30:
            rest()
            big.show()
        for a, b, r in tried:
            look = cell(r) if r <= 30 else bc[r]
            rest()
            head = [(f'n = {n}', C.INK), (f'a = {a}, b = {b}', C.V), (f'r = {n} − {a}{sup(2)} − {b}{sup(2)} = {r}', C.INK)]
            say(*head)
            s.phase(620)
            look.style('on')
            s.phase(620)
            c = TWO[r]
            first = f'{num_[i]} n = {n}，先試 a = 0、b = 0，' if (a, b) == (0, 0) else f'改試下一組 a = {a}、b = {b}，'
            if c == -1:
                look.style('badfill')
                say(*head, (f'two[{r}] = −1', C.R))
                s.step(f'{first}剩下 r = {r}。`two[{r}]` 是 −1，{r} 不是兩平方和，這一組 (a, b) 失敗。')
                if r > 30:
                    look.style('dim')
                continue
            look.style('okfill')
            d = math.isqrt(r - c * c)
            say(*head, (f'c = two[{r}] = {c}', C.T))
            s.step(f'{first}剩下 r = {r}。`two[{r}]` 是 {c}，{r} 是兩平方和，得到 c = {c}。')
            tail = [(f'c = two[{r}] = {c}', C.T), (f'd = √({r} − {c}{sup(2)}) = {d}', C.T)]
            say(*head, *tail)
            s.phase(620)
            say(*head, *tail, (f'輸出 {a} {b} {c} {d}', C.G))
            if n <= 30:
                shown = picture(ans)
                s.phase(30)
                shown.show()
                s.step(f'd 是 r − c² = {r - c * c} 的平方根 {d}。四個正方形的面積相加是 {n}，輸出 `{a} {b} {c} {d}`。')
            else:
                big.mono(412, 304, f'{a}{sup(2)} + {b}{sup(2)} + {c}{sup(2)} + {d}{sup(2)}', fs=16, anchor='start', fw=600)
                big.mono(412, 330, f'= {n}', fs=16, anchor='start', fw=700)
                s.step(f'd 是 r − c² = {r - c * c} 的平方根 {d}，輸出 `{a} {b} {c} {d}`。這一筆同樣在第二組 (a, b) 就找到答案。')
    assert out == [(0, 0, 1, 2), (0, 1, 2, 5), (0, 1, 187, 536)]
    assert all(sum(k * k for k in q) == n for q, n in zip(out, TESTS))
    return s


def octant():
    R, u = 18, 9
    s = Scene('半徑為根號 N 的圓切成八等分，滿足 0 到 c 到 d 遞增的組合落在其中一份，每一組佔一格，格數約等於這一份的面積')
    cx, cy = 200, 186
    rad = R * u
    s.circle(cx, cy, rad, fill=C.PAPER2, stroke=C.LINE2, sw=1.6)
    for k in range(8):
        t = math.pi / 4 * k
        s.line(cx, cy, cx + rad * math.cos(t), cy - rad * math.sin(t), stroke=C.LINE2, sw=1.2)
    d_ = ''
    cnt = 0
    for c in range(R + 1):
        for d in range(c, R + 1):
            if c * c + d * d <= R * R:
                cnt += 1
                d_ += f'M{num(cx + d * u - u / 2)} {num(cy - c * u - u / 2)}h{u}v{u}h-{u}z'
    s.path(d_, fill=C.GL, stroke=C.G, sw=0.8)
    t = math.pi / 4
    s.path(f'M{cx} {cy} L{num(cx + rad)} {cy} A{rad} {rad} 0 0 0 {num(cx + rad * math.cos(t))} {num(cy - rad * math.sin(t))} Z', fill='none', stroke=C.V, sw=2.4, join='round')
    s.mono(cx + rad + 14, cy, 'c = 0', fs=15, fill=C.V, fw=600, anchor='start')
    s.label(cx + rad * math.cos(t) + 14, cy - rad * math.sin(t) - 12, 'c = d', fs=15, mono=True, fill=C.V, fw=600, anchor='start')
    x = 456
    tot = 0
    N = 10 ** 7
    c = 0
    while 2 * c * c <= N:
        tot += math.isqrt(N - c * c) - c + 1
        c += 1
    assert tot == 3929703 and abs(tot / (math.pi * N / 8) - 1) < 0.001
    s.label(x, 92, '整個圓的面積', fs=15, fill=C.MUTED, anchor='start')
    s.mono(x, 118, 'π × N', fs=19, anchor='start', fw=700)
    s.label(x, 160, '紫線圍成的八分之一', fs=15, fill=C.V, anchor='start', fw=600)
    s.mono(x, 186, 'π × N / 8', fs=19, anchor='start', fw=700)
    s.label(x, 228, f'N = 10{sup(7)} 時的組數', fs=15, fill=C.G, anchor='start', fw=600)
    s.mono(x, 254, f'約 3.9 × 10{sup(6)}', fs=19, anchor='start', fw=700)
    return s
