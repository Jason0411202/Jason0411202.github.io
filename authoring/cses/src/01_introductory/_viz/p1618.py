from viz import *


def _cnt(v, p):
    c = 0
    while v % p == 0:
        v //= p
        c += 1
    return c


def _tok(s, x, y, v, r=10):
    g = s.g(x, y)
    g.circle(0, 0, r, fill=C.VL if v == 2 else C.OL, stroke=C.V if v == 2 else C.O, sw=1.5)
    g.mono(0, 0, v, fs=13, fill=C.V if v == 2 else C.O, fw=700)
    return g


def pairs():
    n, dx, x0 = 20, 34, 14
    s = Scene('把 1 到 20 拆成因數 2 與因數 5，2 有 18 個、5 有 4 個，只能配出 4 對')
    X = lambda v: x0 + (v - 1) * dx
    for v in range(1, n + 1):
        s.cell(X(v), 10, 30, 30, v, 'idle', fs=14)
    two, five = [], []
    for v in range(1, n + 1):
        y = 56
        for _ in range(_cnt(v, 5)):
            five.append(_tok(s, X(v) + 15, y, 5).hide())
            y += 23
        for _ in range(_cnt(v, 2)):
            two.append(_tok(s, X(v) + 15, y, 2).hide())
            y += 23
    cap = s.label(354, 172, '', fs=16, fw=600)
    big = s.g(354, 236).hide()
    f = math.factorial(n)
    z = 4
    head, tail = str(f)[:-z], str(f)[-z:]
    unit = 24 * 0.6
    L = len(str(f)) * unit
    big.mono(-L / 2 - 74, 0, '20! =', fs=22, fw=700, anchor='start')
    big.mono(-L / 2 + 14, 0, head, fs=24, fw=700, anchor='start')
    big.mono(-L / 2 + 14 + len(head) * unit, 0, tail, fs=24, fw=700, anchor='start', fill=C.G)
    s.step('20! 是 1 到 20 全部相乘。尾端每多一個 0，就代表裡面多了一個因數 10，也就是一個 2 配一個 5。')
    for t in two + five:
        t.show()
    assert len(two) == 18 and len(five) == 4
    cap.set('2 有 18 個，5 只有 4 個')
    s.step('把每個數含有的 2（紫色）與 5（橙色）拆出來。2 有 18 個，5 只有 4 個。')
    use = [two[0], two[4], two[9], two[14]]
    cap.set('')
    s.phase(200)
    for i in range(4):
        cx = 120 + i * 156
        five[i].move(cx + 12, 176)
        use[i].move(cx - 12, 176)
    s.phase(800)
    tens = [s.mono(120 + i * 156 + 32, 176, '= 10', fs=16, fw=700, anchor='start', fill=C.G) for i in range(4)]
    for t in two:
        if t not in use:
            t.show(0.3)
    s.step('每個 5 各配一個 2，配成 4 對。5 用完之後，剩下的 2 再多也配不出 10，所以 0 的個數等於 5 的個數。')
    big.show()
    s.step('實際算出 20!，尾端確實是 4 個 0。')
    return s


def rows():
    n, dx, x0 = 130, 23.6, 100
    m = [v for v in range(5, n + 1, 5)]
    s = Scene('n = 130：把每個 5 的倍數含有的因數 5 往下堆疊，橫著數是 26 + 5 + 1 = 32 個')
    X = lambda i: x0 + i * dx
    nums = [s.cell(X(i), 10, 21.6, 24, v, 'idle', fs=10.5, rx=4) for i, v in enumerate(m)]
    s.label(x0 - 12, 22, '5 的倍數', fs=14, anchor='end', fill=C.MUTED)
    ys = [52, 78, 104]
    toks = [[_tok(s, X(i) + 10.8, ys[r], 5, r=9.5).hide() for i, v in enumerate(m) if _cnt(v, 5) > r] for r in range(3)]
    lab = [s.mono(x0 - 12, ys[r], '', fs=14, anchor='end', fw=600, fill=C.O) for r in range(3)]
    s.step(f'以 n = 130 為例。只有 5 的倍數含有因數 5，從 5 到 130 共有 {len(m)} 個。')
    text = ['第一列：每個 5 的倍數都至少有一個 5，共 130/5 = 26 個。',
            '第二列：25 = 5 × 5，所以 25 的倍數還有第二個 5，共 130/25 = 5 個。',
            '第三列：125 = 5 × 5 × 5，還有第三個 5，共 130/125 = 1 個。']
    p = 5
    for r in range(3):
        for i, v in enumerate(m):
            nums[i].style('warm' if v % p == 0 else 'idle')
        s.phase(400)
        for t in toks[r]:
            t.show()
        lab[r].set(f'{n}/{p}={n // p}')
        assert n // p == len(toks[r])
        s.step(text[r])
        p *= 5
    for c in nums:
        c.style('idle')
    total = s.label(x0 + 26 * dx / 2, 140, '26 + 5 + 1 = 32', fs=18, fw=700, mono=True, fill=C.G)
    s.step('把每一列的個數加起來，因數 5 共有 26 + 5 + 1 = 32 個，所以 130! 的尾端有 32 個 0。')
    y, xs = 178, [130, 250, 370, 490, 610]
    chain = [130, 26, 5, 1, 0]
    s.mono(x0 - 12, y + 18, 'n', fs=16, anchor='end', fw=700)
    for i, v in enumerate(chain):
        s.cell(xs[i], y, 60, 36, v, 'idle' if i in (0, 4) else 'warm', fs=18)
        if i:
            s.arrow(xs[i - 1] + 63, y + 18, xs[i] - 3, y + 18)
            s.mono(xs[i] - 30, y + 4, '/5', fs=13, fill=C.MUTED)
    s.step('程式不必算出 25 和 125。把 n 一直除以 5，依序得到 26、5、1，剛好就是每一列的個數，直到 n 變成 0。')
    return s
