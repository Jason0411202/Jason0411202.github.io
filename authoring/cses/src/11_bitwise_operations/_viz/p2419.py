from viz import *

A = [2, 10, 5, 12, 9, 5, 1, 5]
N, OUT = 8, 9


def _rows(a):
    """金字塔由底層往上的每一層。"""
    rows = [a]
    while len(rows[-1]) > 1:
        r = rows[-1]
        rows.append([r[i] ^ r[i + 1] for i in range(len(r) - 1)])
    return rows


def _kept(m):
    """AC 程式的判斷：會留在頂端的索引 k。"""
    return [k for k in range(m + 1) if (k & m) == k]


def _xor(values):
    t = 0
    for v in values:
        t ^= v
    return t


def _bin(v):
    return f'{v:03b}'


def _look(c, style, faint=False):
    """換掉一格的樣式，連同下方的次數一起換色。"""
    c.style(style)
    if faint:
        c.t.set(fill=C.MUTED)
    c.n.set(fill=C.WHITE if style == 'on' else c.t.a['fill'])


def run():
    s = Scene('範例 n = 8 由頂端往下展開：每個數出現的次數是左上與右上的次數相加，偶數次抵消，奇數次留下；到達底層時 8 個數都是奇數次，全部 XOR 得到 9')
    rows = _rows(A)
    assert rows[-1] == [OUT] == [_xor(A[k] for k in _kept(N - 1))]
    w, h, px, py, x0, y0 = 58, 44, 64, 52, 20, 14
    card = {}
    for j in range(N):
        for i, v in enumerate(rows[j]):
            c = s.cell(x0 + (i + j / 2) * px, y0 + (N - 1 - j) * py, w, h, v, 'plain', 18)
            c.t.set(fill=C.MUTED)
            c.n = c.g.mono(w / 2, 33, '', fs=14, fw=600, fill=C.MUTED)
            card[j, i] = c
    for k in range(N):
        s.mono(card[0, k].cx, y0 + N * py + 4, k, fs=14, fill=C.MUTED)
    s.mono(x0 - 12, y0 + N * py + 4, 'k', fs=14, fill=C.MUTED, anchor='end')
    for q, (st, text) in enumerate((('soft', '奇數次，留下'), ('bad', '偶數次，抵消'))):
        s.legend(x0, y0 + 10 + q * 28, [(st, text)], fs=14)
    s.label(356, y0 + 10, '這一層留下的數做 XOR', fs=14, fill=C.MUTED, anchor='start')
    ex = [s.mono(356, y0 + 38 + q * 26, '', fs=16, fw=700, anchor='start') for q in range(2)]

    cnt = {(N - 1, 0): 1}

    def count(j, i):
        """寫上次數，數值往上移，讓出下方的位置。"""
        card[j, i].t.set(y=16)
        card[j, i].n.set(text=f'{cnt[j, i]} 次')

    def rest(j):
        """已經換下去的一層：奇數次淡紫色，偶數次灰色。"""
        for i in range(N - j):
            _look(card[j, i], 'pale' if cnt[j, i] % 2 else 'dim')

    def show(j):
        """第 j 層留下的數 XOR 起來仍然等於頂端。"""
        left = [rows[j][i] for i in range(N - j) if cnt[j, i] % 2]
        assert _xor(left) == OUT
        if len(left) > 5:
            ex[0].set(text=' XOR '.join(map(str, left[:4])))
            ex[1].set(text='XOR ' + ' XOR '.join(map(str, left[4:])) + ' = 9')
        else:
            ex[0].set(text=' XOR '.join(map(str, left)) + (' = 9' if len(left) > 1 else ''))
        return left

    top = card[N - 1, 0]
    count(N - 1, 0)
    _look(top, 'soft')
    show(N - 1)
    s.step('目標是把頂端 9 寫成底層的數做 XOR 的式子。每格上方是數值，下方是這個數在目前的式子裡出現的次數。一開始式子只有 9 自己，出現 1 次。')

    say = {
        6: (None, '9 是左下的 15 與右下的 6 做 XOR，所以把式子裡的 9 換成這兩個數，各出現 1 次。'),
        5: (1, '15 換成 4 與 11，6 換成 11 與 13。11 從左上與右上各得到 1 次，共 1 + 1 = 2 次，兩個 11 互相抵消，剩下 4 與 13。'),
        4: (1, '再往下換一層。每個數的次數都是左上與右上兩個次數相加，例如 15 的次數是 1 + 2 = 3，抵消一對之後還剩一個，所以留下。'),
        3: (2, '中間的 5 出現 3 + 3 = 6 次。中間三個數 10、5、1 都是偶數次，全部抵消，只剩下最左邊的 1 與最右邊的 8。'),
        2: (2, '這一層的 12 出現 4 + 6 = 10 次，9 也出現 10 次，兩個數都抵消，剩下 7、6、8、0。'),
        1: (2, '這一層的 9 出現 5 + 10 = 15 次，是奇數，所以留下。紅色的三個數是偶數次而抵消，剩下 8、9、12、4，XOR 仍然是 9。'),
        0: (3, '到達底層。12 出現 15 + 20 = 35 次，其餘 7 個數的次數也都是奇數，所以底層的 8 個數全部留下。'),
    }
    for j in range(N - 2, -1, -1):
        rest(j + 1)
        if j + 2 < N:
            rest(j + 2)
        focus, cap = say[j]
        for i in range(N - j):
            cnt[j, i] = cnt.get((j + 1, i - 1), 0) + cnt.get((j + 1, i), 0)
            assert cnt[j, i] == math.comb(N - 1 - j, i)
        s.phase(300)
        for i in range(N - j):
            if i != focus:
                count(j, i)
                _look(card[j, i], 'soft')
        s.phase(420)
        if focus is not None:
            a, b = cnt[j + 1, focus - 1], cnt[j + 1, focus]
            assert f'{a} + {b} = {cnt[j, focus]}' in cap and str(rows[j][focus]) in cap
            _look(card[j + 1, focus - 1], 'warm')
            _look(card[j + 1, focus], 'warm')
            s.phase(520)
            count(j, focus)
            _look(card[j, focus], 'on')
            s.phase(620)
        for i in range(N - j):
            if cnt[j, i] % 2 == 0:
                _look(card[j, i], 'bad')
        left = show(j)
        assert j not in (5, 3, 2, 1) or left == {5: [4, 13], 3: [1, 8], 2: [7, 6, 8, 0], 1: [8, 9, 12, 4]}[j]
        s.step(cap)
    assert [k for k in range(N) if cnt[0, k] % 2] == _kept(N - 1) == list(range(N))
    rest(1)
    for k in range(N):
        _look(card[0, k], 'ok')
    _look(top, 'okfill')
    top.n.set(fill=C.WHITE)
    for e in ex:
        e.set(fill=C.G)
    s.step('底層的 8 個數全部 XOR，得到 9，正是頂端的數，與範例的輸出相同。')
    return s


def mask():
    n, m = 6, 5
    a = A[:n]
    s = Scene('n = 6 時 m = 5 = 101：k = 2 與 k = 3 的第 1 位是 1，但 m 的第 1 位是 0，對應的 C(5, k) = 10 是偶數；其餘四個 k 的 C(5, k) 都是奇數，留下的數 XOR 得到 4')
    x, y, w, h, gx, gy = 112, 44, 44, 34, 16, 8
    cx = [x + q * (w + gx) + w / 2 for q in range(3)]
    kept = _kept(m)
    bottom = y + 7 * (h + gy) + 14
    # m 為 0 的那一行：k 在這裡不可以是 1
    s.rect(cx[1] - w / 2 - 5, y - 5, w + 10, bottom - y + 2, fill=C.PAPER2, stroke=C.R, sw=1.8, rx=9, dash='6 4')
    for q in range(3):
        s.label(cx[q], 16, f'第 {2 - q} 位', fs=14, fill=C.MUTED)
    s.mono(x - 16, y + h / 2, f'm = {m}', fs=16, anchor='end', fw=700, fill=C.V)
    for q, b in enumerate(_bin(m)):
        s.cell(cx[q] - w / 2, y, w, h, b, 'on' if b == '1' else 'plain', 18)
    c1, c2 = 366, 462
    s.mono(c1, 16, 'C(5, k)', fs=15, fill=C.MUTED)
    s.mono(c2 - 4, 16, 'a', fs=15, fill=C.MUTED)
    s.mono(c2 + 5, 20, 'k', fs=11, fill=C.MUTED)
    ylast = 0
    for k in range(n):
        yy = y + (k + 1) * (h + gy) + 14
        on = k in kept
        cc = math.comb(m, k)
        assert on == (cc % 2 == 1)
        s.mono(x - 16, yy + h / 2, f'k = {k}', fs=16, anchor='end', fw=600, fill=C.INK3)
        for q, b in enumerate(_bin(k)):
            hit = _bin(m)[q] == '1'
            s.cell(cx[q] - w / 2, yy, w, h, b, 'plain' if b == '0' else 'soft' if hit else 'badfill', 18)
        s.mono(c1, yy + h / 2, cc, fs=18, fw=700, fill=C.V if on else C.R)
        s.cell(c2 - 24, yy, 48, h, a[k], 'ok' if on else 'dim', 18)
        s.label(c2 + 42, yy + h / 2, '奇數次，留下' if on else '偶數次，抵消', fs=15, anchor='start', fw=500, fill=C.G if on else C.R)
        ylast = yy + h
    s.line(x - 76, y + h + 11, c2 + 140, y + h + 11, stroke=C.LINE, sw=1.4)
    left = [a[k] for k in kept]
    assert left == [2, 10, 9, 5] and _xor(left) == 4 == _rows(a)[-1][0] == _rows(A)[5][0]
    s.mono(c2 - 24, ylast + 28, ' XOR '.join(map(str, left)) + ' = 4', fs=16, fw=700, fill=C.G, anchor='middle')
    s.label(cx[1], ylast + 28, '這一行必須是 0', fs=14, fill=C.R, fw=500)
    return s
