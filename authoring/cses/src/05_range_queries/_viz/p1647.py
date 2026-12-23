from viz import *

N, X = 8, [3, 2, 4, 5, 1, 1, 5, 3]
QS, OUT = [(2, 4), (5, 6), (1, 8), (3, 3)], [2, 1, 1, 4]
K = N.bit_length()  # __lg(8) + 1
lg = lambda v: v.bit_length() - 1


def _table():
    """與 AC 程式相同：sp[j][i] 是從位置 i 開始、長度 2^j 的區間最小值，算不出來的格子是 None。"""
    sp = [[None] * (N + 1) for _ in range(K)]
    sp[0][1:] = X
    for j in range(1, K):
        for i in range(1, N - (1 << j) + 2):
            sp[j][i] = min(sp[j - 1][i], sp[j - 1][i + (1 << (j - 1))])
            assert sp[j][i] == min(X[i - 1:i - 1 + (1 << j)])
    return sp


SP = _table()


def _ask(a, b):
    """回傳 k、第二段的起點、兩格的值與答案。"""
    k = lg(b - a + 1)
    c = b - (1 << k) + 1
    return k, c, SP[k][a], SP[k][c], min(SP[k][a], SP[k][c])


assert [_ask(a, b)[4] for a, b in QS] == OUT == [min(X[a - 1:b]) for a, b in QS]
assert all(_ask(a, b)[4] == min(X[a - 1:b]) for a in range(1, N + 1) for b in range(a, N + 1))
SIZE, GAP = 48, 6


def _board(s, x0, y0, full):
    """稀疏表：第 0 列就是陣列，上方是位置。full=True 時全部填好，否則只有第 0 列。"""
    vals = [[SP[j][i] if SP[j][i] is not None and (full or j == 0) else '' for i in range(1, N + 1)] for j in range(K)]
    t = s.table(x0, y0, vals, w=SIZE, h=38, gap=GAP, gapy=24, first=(0, 1), cols=range(1, N + 1), headfs=13, fs=17)
    s.label(t.x - 12, y0 + 10, '位置 i', fs=13, fill=C.MUTED, anchor='end')
    for j in range(K):
        s.mono(t.x - 12, t[j, 1].cy - 8, f'j = {j}', fs=14, fill=C.INK3, anchor='end')
        s.label(t.x - 12, t[j, 1].cy + 10, f'長度 {1 << j}', fs=13, fill=C.MUTED, anchor='end')
        for i in range(1, N + 1):
            if SP[j][i] is None:
                t[j, i].style('dim')
    return t


def _left(t, i):
    return t[0, i].x


def _right(t, i):
    return t[0, i].x + SIZE


def build():
    s = Scene('範例陣列的稀疏表由上往下逐列填入：每一格是上一列兩格的較小值，兩格負責的區間前後相接')
    t = _board(s, 86, 66, False)
    barA = s.cell(_left(t, 1), 28, SIZE, 26, '', 'soft', 15).hide()
    barB = s.cell(_left(t, 2), 28, SIZE, 26, '', 'teal', 15).hide()
    span = s.g(0, 0, op=0)
    line = span.path(f'M{_left(t, 1)} 22 v-8 H{_right(t, 2)} v8', stroke=C.O, sw=1.8, join='round')
    name = span.mono((_left(t, 1) + _right(t, 2)) / 2, 2, '', fs=15, fill=C.O, fw=700)
    down = s.arrow(0, 0, 0, 1, stroke=C.V, sw=2.2, op=0)
    turn = s.path('M0 0 V1 H1 V2 M0 0 L0 1 L1 1', stroke=C.T, sw=2.2, cap='round', join='round', op=0)
    s.step('第 0 列是範例的 8 個數，長度 1 的區間最小值就是自己。第 j 列第 i 格要存從位置 i 開始、長度 2^j 的區間最小值；灰色的格子區間會超出陣列，不計算。')

    def put(j, i):
        half = 1 << (j - 1)
        for r in range(K):
            for q in range(1, N + 1):
                if SP[r][q] is not None:
                    t[r, q].style('idle')
        a, b = t[j - 1, i], t[j - 1, i + half]
        a.style('soft')
        b.style('teal')
        t[j, i].text(SP[j][i]).style('warm')
        barA.move(_left(t, i)).resize(w=_right(t, i + half - 1) - _left(t, i)).text(SP[j - 1][i]).show()
        barB.move(_left(t, i + half)).resize(w=_right(t, i + 2 * half - 1) - _left(t, i + half)).text(SP[j - 1][i + half]).show()
        l, r = _left(t, i), _right(t, i + 2 * half - 1)
        line.set(d=f'M{l} 22 v-8 H{r} v8')
        name.set(text=f'sp[{j}][{i}] 負責 [{i}, {i + 2 * half - 1}]', x=(l + r) / 2)
        span.show()
        y1, y2 = a.y + a.h, t[j, i].y
        down.to(a.cx, y1 + 2, a.cx, y2 - 2).show()
        ym = (y1 + y2) / 2
        turn.set(d=f'M{b.cx} {y1 + 2} V{ym} H{a.cx + 7} M{a.cx + 13} {ym - 4} L{a.cx + 7} {ym} L{a.cx + 13} {ym + 4}').show()

    def rest(j):
        last = N - (1 << j) + 1
        for i in range(2, last + 1):
            put(j, i)
            if i < last:
                s.phase(460)
        return last

    v = SP
    put(1, 1)
    s.step(f'j = 1、i = 1：長度 2 的區間 [1, 2] 由紫色的 [1, 1] 與青色的 [2, 2] 接成。比較上一列的第 1 格 {v[0][1]} 與第 2 格 {v[0][2]}，填入較小的 {v[1][1]}。')
    last = rest(1)
    assert last == 7
    s.step(f'第 1 列其餘各格同樣比較上一列相鄰的兩格。填到 i = {last} 為止，i = 8 的區間會是 [8, 9]，超出陣列。')
    put(2, 1)
    s.step(f'j = 2、i = 1：長度 4 的 [1, 4] 由 [1, 2] 與 [3, 4] 接成，後半從位置 1 + 2 = 3 開始。比較上一列的第 1 格 {v[1][1]} 與第 3 格 {v[1][3]}，填入 {v[2][1]}。')
    last = rest(2)
    assert last == 5
    s.step(f'第 2 列其餘各格都比較上一列相距 2 格的兩格，填到 i = {last} 為止。最後一格的 [5, 8] 比較 {v[1][5]} 與 {v[1][7]}，填入 {v[2][5]}。')
    put(3, 1)
    s.step(f'j = 3、i = 1：長度 8 的 [1, 8] 由 [1, 4] 與 [5, 8] 接成。比較上一列的第 1 格 {v[2][1]} 與第 5 格 {v[2][5]}，填入 {v[3][1]}。長度再加倍就超過 8 個數，建表結束。')
    return s


def cover():
    a, b = QS[0]
    s = Scene('查詢 [2, 4] 的長度是 3：兩段長度 1 會漏掉位置 3，兩段長度 2 恰好蓋住，兩段長度 4 會超出查詢區間')
    x0 = 118
    q = s.arr(x0, 0, X, size=44, gap=6, h=38, fs=17)
    q.style(a, b, 'soft')
    q.brace(a, b, f'查詢 [{a}, {b}]，長度 {b - a + 1}', down=False, color=C.V, fs=15, fw=600)
    s.label(x0 - 16, q[1].cy, '陣列', fs=15, fill=C.INK3, anchor='end')
    rows = [(0, False, '漏掉位置 3'), (1, True, '恰好蓋住，在位置 3 重疊'), (2, False, '超出查詢區間')]
    top, h = 78, 64
    for v in (q[a].x - 3, q[b].x + 47):
        s.line(v, q.low + 2, v, top + 3 * h - 14, stroke=C.V, sw=1.6, dash='5 5')
    for r, (k, ok, note) in enumerate(rows):
        y, L = top + r * h, 1 << k
        got = set()
        for j, l in enumerate((a, b - L + 1)):
            got |= set(range(l, l + L))
            s.cell(q[l].x, y + j * 24, q[l + L - 1].x + 44 - q[l].x, 20, '', 'soft' if j == 0 else 'teal', rx=5)
        assert ok == (got == set(range(a, b + 1)))
        s.mono(x0 - 16, y + 12, f'k = {k}', fs=15, anchor='end', fw=700)
        s.label(x0 - 16, y + 32, f'兩段長度 {L}', fs=13, fill=C.MUTED, anchor='end')
        x = q[6].x + 26
        s.mark(x, y + 22, ok, r=10)
        s.label(x + 18, y + 22, note, fs=15, anchor='start', fw=500, fill=C.G if ok else C.R)
    return s


def overlap():
    a, b = QS[0]
    k, c, u, v, ans = _ask(a, b)
    assert (k, c, ans) == (1, 3, 2)
    s = Scene('[2, 3] 與 [3, 4] 重疊在位置 3：取最小值得到正確的 2，相加卻得到 15，比正確的總和 11 多算了一次 4')
    size, gap = 46, 6
    left, right = X[a - 1:c], X[c - 1:b]
    for p, (title, f, sym) in enumerate((('取最小值', min, 'min'), ('取總和', sum, 'sum'))):
        x0 = 62 + p * 344
        s.label(x0, 0, title, fs=16, fw=700, anchor='start')
        pos = lambda i: x0 + (i - a) * (size + gap)
        for i in range(a, b + 1):
            s.mono(pos(i) + size / 2, 28, i, fs=13, fill=C.MUTED)
        s.label(x0 - 12, 28, '位置', fs=13, fill=C.MUTED, anchor='end')
        for r, (l, part) in enumerate(((a, left), (c, right))):
            y = 42 + r * 46
            s.mono(x0 - 12, y + 20, f'[{l},{l + 1}]', fs=14, fill=C.INK3, anchor='end')
            for j, z in enumerate(part):
                s.cell(pos(l + j), y, size, 40, z, 'warm' if l + j == c else 'soft' if r == 0 else 'teal', 18)
            res = min(part) if p == 0 else sum(part)
            txt = f'最小值 {res}' if p == 0 else f'{part[0]} + {part[1]} = {res}'
            s.label(pos(b) + size + 14, y + 20, txt, fs=16, anchor='start', fw=600, fill=C.V if r == 0 else C.T, mono=p == 1)
        y = 158
        ok = p == 0
        got = min(min(left), min(right)) if ok else sum(left) + sum(right)
        true = min(X[a - 1:b]) if ok else sum(X[a - 1:b])
        assert ok == (got == true)
        s.mark(x0 + 8, y, ok, r=10)
        s.mono(x0 + 26, y, f'min({min(left)}, {min(right)}) = {got}' if ok else f'{sum(left)} + {sum(right)} = {got}', fs=17, fw=700, anchor='start',
               fill=C.G if ok else C.R)
        s.label(x0 - 2, y + 28, '4 比較兩次，結果不變' if ok else f'4 多加了一次，正確是 {" + ".join(map(str, X[a - 1:b]))} = {true}', fs=15, anchor='start', fill=C.G if ok else C.R, fw=500)
    s.line(322, -10, 322, 196, stroke=C.LINE2, dash='4 5')
    return s


def run():
    s = Scene('以稀疏表回答範例的四筆查詢：每筆取同一列的兩格，兩段分別貼齊查詢區間的左端與右端，答案是 2、1、1、4')
    t = _board(s, 86, 66, True)
    barA = s.cell(_left(t, 2), 0, SIZE, 24, '', 'soft', 15).hide()
    barB = s.cell(_left(t, 3), 30, SIZE, 24, '', 'teal', 15).hide()
    la = s.label(t.x - 12, 12, '從 a 往右', fs=13, fill=C.V, anchor='end', fw=600, op=0)
    lb = s.label(t.x - 12, 42, '從 b 往左', fs=13, fill=C.T, anchor='end', fw=600, op=0)
    pick = t.frame(1, 1, 1, N, pad=5, sw=2.2)
    pick.hide()
    # 算式 min(u, v) = m 共 13 個字元，六個部分各自上色
    ch = 10.8
    eq = [s.mono((t.x + t.right) / 2 + (at + n / 2 - 6.5) * ch, t.bottom + 28, '', fs=18, fw=700, fill=c)
          for at, n, c in ((0, 4, C.INK3), (4, 1, C.V), (5, 1, C.INK3), (7, 1, C.T), (8, 3, C.INK3), (12, 1, C.G))]
    qx = t.right + 28
    rows = []
    for i, (a, b) in enumerate(QS):
        c = s.cell(qx, 66 + i * 40, 60, 32, f'{a} {b}', 'dim', 15)
        rows.append((c, s.mono(qx + 70, 66 + i * 40 + 16, '', fs=17, fw=700, anchor='start', fill=C.G)))
    s.step('這是上一個動畫建好的稀疏表，右側是四筆查詢。每筆查詢只取同一列的兩格：紫色是從 a 往右的一段，青色是從 b 往左的一段。')

    def clear(n):
        for j in range(K):
            for i in range(1, N + 1):
                if SP[j][i] is not None:
                    t[j, i].style('idle')
        for x in (barA, barB, la, lb):
            x.hide()
        for x in eq:
            x.set(text='')
        rows[n][0].style('on')
        if n:
            rows[n - 1][0].style('pale')

    def bar(c, l, k, v, lab):
        c.move(_left(t, l)).resize(w=_right(t, l + (1 << k) - 1) - _left(t, l)).text(v).show()
        lab.show()

    def total(u, v, m):
        for x, text in zip(eq, ('min(', u, ',', v, ') =', m)):
            x.set(text=text)

    def scope(a, b):
        for i in range(a, b + 1):
            t[0, i].style('pale')

    a, b = QS[0]
    k, c, u, v, m = _ask(a, b)
    clear(0)
    scope(a, b)
    t.fit(pick, k, 1, k, N)
    s.step(f'查詢 [{a}, {b}]：長度是 {b} - {a} + 1 = {b - a + 1}。不超過 {b - a + 1} 的最大 2 的冪次是 2^{k} = {1 << k}，所以 k = {k}，使用紫框的第 {k} 列。')
    bar(barA, a, k, u, la)
    t[k, a].style('on')
    s.step(f'從 a = {a} 往右、長度 {1 << k} 的一段是 [{a}, {a + (1 << k) - 1}]，最小值存在 `sp[{k}][{a}]` = {u}。')
    bar(barB, c, k, v, lb)
    t[k, c].style('tealfill')
    total(u, v, m)
    rows[0][1].set(text=m)
    s.step(f'從 b = {b} 往左、長度 {1 << k} 的一段從位置 {b} - {1 << k} + 1 = {c} 開始，是 [{c}, {b}]，最小值存在 `sp[{k}][{c}]` = {v}。兩段在位置 {c} 重疊，較小的是 {m}，輸出 {m}。')
    for n, (a, b) in enumerate(QS[1:], 1):
        k, c, u, v, m = _ask(a, b)
        assert c == a and b - a + 1 == 1 << k
        clear(n)
        scope(a, b)
        t.fit(pick, k, 1, k, N)
        s.phase(420)
        bar(barA, a, k, u, la)
        bar(barB, c, k, v, lb)
        t[k, a].style('on')
        total(u, v, m)
        rows[n][1].set(text=m)
        head = f'查詢 [{a}, {b}]：長度是 {b - a + 1}，' + ('恰好是 2 的冪次，' if n == 1 else '')
        s.step(head + f'k = {k}。兩段都是 [{a}, {b}]，取到同一格 `sp[{k}][{a}]` = {u}，輸出 {m}。'
               + ('第 0 列就是陣列本身。' if k == 0 else ''))
    return s
