from viz import *

N = 10
M = [[1, 1], [1, 0]]
F = [0, 1]
while len(F) < N + 3:
    F.append(F[-1] + F[-2])


def _mul(P, Q):
    return [[sum(P[i][l] * Q[l][j] for l in range(len(Q))) for j in range(len(Q[0]))] for i in range(len(P))]


def _mid(t):
    return (t.x + t.right) / 2


def step():
    i = 5
    new, up, low = F[i + 2], F[i + 1], F[i]
    assert _mul(M, [[up], [low]]) == [[new], [up]] == [[13], [8]]
    s = Scene('費氏數列中相鄰兩格的視窗由 5、8 往右移到 8、13：新的上格是 8 加 5，新的下格照抄 8，對應矩陣的第一列 1 1 與第二列 1 0')
    row = s.arr(76, 40, F[:9], size=46, gap=8, first=0, fs=19)
    s.label(76 - 14, 40 + 23, 'F', fs=16, fill=C.MUTED, anchor='end', mono=True)
    for k in range(9):
        if k not in (i, i + 1, i + 2):
            row[k].style('dim')
    row[i].style('teal')
    row[i + 1].style('soft')
    row[i + 2].style('warm')
    row.brace(i, i + 1, f'v{sub(i)}：目前的視窗', color=C.INK3, fs=14, dy=2)
    row.brace(i + 1, i + 2, f'v{sub(i + 1)}：往右移一格', down=False, color=C.INK3, fs=14, dy=-1)
    # 矩陣乘上行向量
    y = 176
    t = s.table(20, y, M, w=48, h=48, gap=6, bracket=True, fs=20)
    x = t.right + 28
    s.label(x, (t.y + t.bottom) / 2, '×', fs=20, fill=C.MUTED)
    a = s.table(x + 14, y, [[up], [low]], w=52, h=48, gap=6, bracket=True, fs=20)
    tag = lambda v, top: [s.mono(v.right + 16, v[r, 1].cy, f'F{sub(k)}', fs=15, anchor='start', fill=C.MUTED)
                          for r, k in ((1, top), (2, top - 1))]
    tag(a, i + 1)
    x = a.right + 66
    s.label(x, (t.y + t.bottom) / 2, '=', fs=20, fill=C.MUTED)
    b = s.table(x + 14, y, [[new], [up]], w=52, h=48, gap=6, bracket=True, fs=20)
    tag(b, i + 2)
    a[1, 1].style('soft')
    a[2, 1].style('teal')
    b[1, 1].style('warm')
    b[2, 1].style('soft')
    s.mono(_mid(t), t.bottom + 22, 'M', fs=17, fw=700)
    s.mono(_mid(a), t.bottom + 22, f'v{sub(i)}', fs=17, fw=700)
    s.mono(_mid(b), t.bottom + 22, f'v{sub(i + 1)}', fs=17, fw=700)
    x = b.right + 66
    s.label(x, b[1, 1].cy - 11, '第一列：兩格相加', fs=15, anchor='start', fw=600)
    s.mono(x, b[1, 1].cy + 11, f'1×{up} + 1×{low} = {new}', fs=15, anchor='start', fill=C.O)
    s.label(x, b[2, 1].cy - 11, '第二列：照抄上格', fs=15, anchor='start', fw=600)
    s.mono(x, b[2, 1].cy + 11, f'1×{up} + 0×{low} = {up}', fs=15, anchor='start', fill=C.V)
    return s


def column():
    P = M
    for _ in range(N - 1):
        P = _mul(P, M)
    v = _mul(P, [[1], [0]])
    assert P == [[89, 55], [55, 34]] and v == [[F[N + 1]], [F[N]]] == [[89], [55]]
    s = Scene('M 的 10 次方乘上 1、0 組成的行向量：第二行乘上 0 之後消失，第一行 89、55 原樣留下，下格的 55 就是第 10 項')
    y, w, h = 40, 56, 48
    t = s.table(40, y, P, w=w, h=h, gap=6, bracket=True, fs=20)
    x = t.right + 32
    s.label(x, (t.y + t.bottom) / 2, '×', fs=20, fill=C.MUTED)
    a = s.table(x + 16, y, [[1], [0]], w=w, h=h, gap=6, bracket=True, fs=20)
    x = a.right + 32
    s.label(x, (t.y + t.bottom) / 2, '=', fs=20, fill=C.MUTED)
    b = s.table(x + 16, y, v, w=w, h=h, gap=6, bracket=True, fs=20)
    for r in (1, 2):
        t[r, 1].style('ok')
        t[r, 2].style('dim')
        b[r, 1].style('ok')
    a[1, 1].style('ok')
    a[2, 1].style('dim')
    b[2, 1].style('okfill')
    s.label(t[1, 1].cx, y - 16, '乘上 1', fs=14, fill=C.G, fw=600)
    s.label(t[1, 2].cx, y - 16, '乘上 0', fs=14, fill=C.MUTED)
    s.mono(_mid(t), t.bottom + 22, f'M{sup(N)}', fs=17, fw=700)
    s.mono(_mid(a), t.bottom + 22, f'v{sub(0)}', fs=17, fw=700)
    s.mono(_mid(b), t.bottom + 22, f'v{sub(N)}', fs=17, fw=700)
    s.mono(b.right + 24, b[1, 1].cy, f'F{sub(N + 1)}', fs=17, anchor='start', fill=C.MUTED)
    s.mono(b.right + 24, b[2, 1].cy, f'F{sub(N)}', fs=17, anchor='start', fill=C.G, fw=700)
    return s


def run():
    bits = f'{N:b}'
    n = len(bits)
    s = Scene('n = 10 的二進位是 1010：M 自乘依序得到 2、4、8 次方，把 2 次方與 8 次方乘進 R，視窗跳兩次就從第 0 項移到第 10 項')
    A, R = M, [[1, 0], [0, 1]]
    y = 100
    left = s.g(0, 0, op=0)   # 二進位與 A，第 2 步才出現
    left.mono(24, 34, 'e', fs=17, anchor='start', fill=C.MUTED)
    cs = left.cells(52, 14, list(bits), size=40, gap=6, fs=19)
    for k, c in enumerate(cs):
        left.mono(c.cx, 68, 2 ** (n - 1 - k), fs=14, fill=C.MUTED)
    left.label(cs[-1].x + 56, 34, 'n = 10 的二進位，由右往左看', fs=14, fill=C.MUTED, anchor='start')
    left.label(cs[-1].x + 56, 68, '每一位代表移動幾格', fs=14, fill=C.MUTED, anchor='start')
    ta = left.table(40, y, A, w=58, h=42, gap=5, bracket=True, fs=19)
    na = left.mono(_mid(ta), ta.bottom + 23, 'A = M', fs=17, fw=700)
    tr = s.table(330, y, R, w=58, h=42, gap=5, bracket=True, fs=19)
    nr = s.mono(_mid(tr), tr.bottom + 23, f'R = M{sup(0)}', fs=17, fw=700)
    tr.frame(1, 1, 2, 1, pad=3)
    ry = 304
    row = s.arr(40, ry, [''] * (N + 2), size=44, gap=8, first=0, fs=18, style='ghost')
    s.label(40 - 12, ry + 22, 'F', fs=16, fill=C.MUTED, anchor='end', mono=True)
    win = row.frame(0, 1, pad=3)
    pos = 0

    def put(t, P, style):
        for i in range(2):
            for j in range(2):
                t[i + 1, j + 1].text(P[i][j]).style(style)

    def land():
        """視窗停在第 pos 項，內容就是 R 的第一行。"""
        assert R[0][0] == F[pos + 1] and R[1][0] == F[pos]
        for k in (pos, pos + 1):
            row[k].text(F[k]).style('soft')
        row.fit(win, pos, pos + 1)

    land()
    s.step('下方是費氏數列，紫框是目前的視窗，停在 F₀ 與 F₁。`R` 記錄已經移動了幾格，一開始是單位矩陣 M⁰，還沒移動。`R` 的第一行由上而下就是 F₁、F₀。')
    left.show()
    put(ta, A, 'soft')
    s.step('`A` 代表一次移動幾格，一開始是 M，也就是移動 1 格。目標是移動 10 格，10 的二進位是 1010，由最低位開始決定要不要移動。')
    put(ta, A, 'idle')
    for q, b in enumerate(reversed(bits)):
        c = cs[n - 1 - q]
        c.style('on')
        s.phase(420)
        e = 2 ** q
        if b == '1':
            put(ta, A, 'soft')
            s.phase(420)
            old, R = R, _mul(R, A)
            put(tr, R, 'ok')
            x1, x2 = row.cx(pos), row.cx(pos + e)
            top = ry - 34 - 5 * e
            arc = s.path(f'M{num(x1)} {ry - 8} Q{num((x1 + x2) / 2)} {num(top)} {num(x2)} {ry - 8}', stroke=C.V, sw=2.4)
            arc.tight = True
            ang = math.atan2(ry - 8 - top, (x2 - x1) / 2)
            p = [(x2 - 10 * math.cos(ang + d), ry - 8 - 10 * math.sin(ang + d)) for d in (0.45, -0.45)]
            s.path(f'M{num(p[0][0])} {num(p[0][1])} L{num(x2)} {ry - 8} L{num(p[1][0])} {num(p[1][1])}', stroke=C.V, sw=2.4, cap='round', join='round')
            s.mono((x1 + x2) / 2, (ry - 8 + top) / 2 - 12, f'+{e}', fs=16, fill=C.V, fw=700)
            for k in (pos, pos + 1):
                row[k].style('dim')
            pos += e
            land()
            nr.set(text=f'R = M{sup(pos)}')
            who = '這一位' if q < n - 1 else '最高位'
            s.step(f'第 {q + 1} 輪：{who}是 1，把 `A` = M{sup(e)} 乘進 `R`，`R` 成為 M{sup(pos)}。視窗往右移 {e} 格，停在 F{sub(pos)} 與 F{sub(pos + 1)}。')
            if q == n - 1:
                assert old[1] == [1, 1] and [r[0] for r in A] == [34, 21] and R[1][0] == 55
            put(ta, A, 'idle')
            put(tr, R, 'idle')
        if q < n - 1:
            A = _mul(A, A)
            put(ta, A, 'warm')
            na.set(text=f'A = M{sup(2 * e)}')
            if b == '1':
                s.step(f'還在第 {q + 1} 輪：`A` 自乘成為 M{sup(2 * e)}，一次可以移動 {2 * e} 格。')
            else:
                s.step(f'第 {q + 1} 輪：這一位是 0，不移動，`R` 不變。`A` 自乘成為 M{sup(2 * e)}，一次可以移動 {2 * e} 格。')
            put(ta, A, 'idle')
        c.style('ok' if b == '1' else 'dim')
    assert pos == N and R[1][0] == F[N] == 55
    tr[2, 1].style('okfill')
    row[N].style('okfill')
    s.step('2 + 8 = 10，視窗恰好停在第 10 項。`R` 第二列第一行的 55 就是 F₁₀，與範例的輸出相同。視窗跳過的格子不必逐一計算。')
    return s
