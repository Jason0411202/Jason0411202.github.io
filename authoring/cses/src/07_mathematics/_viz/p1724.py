from viz import *

INF = float('inf')
E = [(1, 2, 5), (2, 3, 4), (3, 1, 1), (3, 2, 2)]
N, K = 3, 8
A = [[INF] * 3 for _ in range(3)]
for _a, _b, _c in E:
    A[_a - 1][_b - 1] = min(A[_a - 1][_b - 1], _c)
CNT = [[int(v < INF) for v in r] for r in A]


def _mp(P, Q):
    """min-plus 矩陣乘法。"""
    return [[min(P[i][l] + Q[l][j] for l in range(N)) for j in range(N)] for i in range(N)]


def _mul(P, Q):
    return [[sum(P[i][l] * Q[l][j] for l in range(N)) for j in range(N)] for i in range(N)]


def _pow(M, e, f):
    R = M
    for _ in range(e - 1):
        R = f(R, M)
    return R


def _t(v):
    return '∞' if v == INF else str(v)


def _fan(s, y, r, dst, left, right, best, xm=232, xd=404):
    """起點 1 → 三個中間點 → 終點 dst，left、right 是兩段的長度，best 是選中的中間點。"""
    s.cell(20, y[1] - r, 2 * r, 2 * r, 1, 'plain', 19, r)
    s.label(20 + r, y[1] + 38, '起點', fs=14, fill=C.MUTED)
    s.cell(xd, y[1] - r, 2 * r, 2 * r, dst, 'soft', 19, r)
    s.label(xd + r, y[1] + 38, '終點', fs=14, fill=C.V)
    for l in range(3):
        a, b = left[l], right[l]
        ok = a + b < INF
        st = 'ok' if l == best else 'plain' if ok else 'dim'
        col = C.G if l == best else C.INK3
        off = (l - 1) * 14
        x1, x2 = 20 + 2 * r + 5, xm - r - 6
        if a < INF:
            s.arrow(x1, y[1] + off, x2, y[l], stroke=col, sw=2.4 if l == best else 1.8)
            s.pill((x1 + x2) / 2, (y[1] + off + y[l]) / 2, _t(a), 'plain', fs=16, h=26, mono=True)
        else:
            s.label((x1 + x2) / 2 + 6, y[l] + 14, '走不到', fs=14, fill=C.R)
        s.cell(xm - r, y[l] - r, 2 * r, 2 * r, l + 1, st, 19, r)
        x1, x2 = xm + r + 5, xd - 6
        if b < INF:
            s.arrow(x1, y[l], x2, y[1] + off, stroke=col, sw=2.4 if l == best else 1.8)
            s.pill((x1 + x2) / 2, (y[1] + off + y[l]) / 2, _t(b), 'plain', fs=16, h=26, mono=True)
        else:
            s.label((x1 + x2) / 2, y[l], '沒有邊', fs=14, fill=C.R)


def last():
    s1 = 6
    D, W = _pow(A, s1, _mp)[0], _pow(CNT, s1, _mul)[0]
    col = [A[l][1] for l in range(3)]
    ccol = [CNT[l][1] for l in range(3)]
    tot = [D[l] + col[l] for l in range(3)]
    best = tot.index(min(tot))
    assert D == [20, 21, 21] and W == [1, 2, 1] and tot == [25, INF, 23]
    assert min(tot) == _pow(A, 7, _mp)[0][1] == 23 and sum(w * c for w, c in zip(W, ccol)) == _pow(CNT, 7, _mul)[0][1] == 2
    s = Scene('從點 1 走 7 條邊到點 2，依倒數第二個點分成三類：求走法數是 1×1、2×0、1×1 相加得 2，求最短長度是 20+5、21+∞、21+2 取最小得 23')
    y = [52, 128, 204]
    _fan(s, y, 21, 2, D, col, best)
    s.label(134, 10, f'前 {s1} 條邊', fs=14, fill=C.MUTED)
    s.label(232, 10, '倒數第二個點', fs=14, fill=C.INK3, fw=600)
    s.label(330, 10, '最後 1 條邊', fs=14, fill=C.MUTED)
    xa, xb = 470, 598
    s.label(xa, -12, '本題的最短長度', fs=15, fw=700, anchor='start')
    s.label(xa, 11, '相加再取最小', fs=14, fill=C.G, anchor='start', fw=600)
    s.label(xb, -12, '對照：走法數', fs=15, fw=700, anchor='start', fill=C.MUTED)
    s.label(xb, 11, '相乘再加總', fs=14, fill=C.MUTED, anchor='start')
    for l in range(3):
        ok = tot[l] < INF
        s.mono(xa, y[l], f'{_t(D[l])}+{_t(col[l])} = {_t(tot[l])}', fs=17, anchor='start', fw=600,
               fill=C.G if l == best else C.INK3 if ok else C.FAINT)
        s.mono(xb, y[l], f'{W[l]}×{ccol[l]} = {W[l] * ccol[l]}', fs=17, anchor='start', fw=500, fill=C.MUTED)
    s.line(xa - 2, 234, xa + 110, 234, stroke=C.LINE2, sw=1.6)
    s.line(xb - 2, 234, xb + 92, 234, stroke=C.LINE2, sw=1.6)
    s.label(xa, 256, '最小 23', fs=16, anchor='start', fw=700, fill=C.G)
    s.label(xb, 256, '總和 2', fs=16, anchor='start', fw=700, fill=C.MUTED)
    return s


def middle():
    h = K // 2
    D = _pow(A, h, _mp)
    left, right = D[0], [D[l][2] for l in range(3)]
    tot = [a + b for a, b in zip(left, right)]
    best = tot.index(min(tot))
    assert left == [INF, 15, 15] and right == [15, 14, 12] and tot == [INF, 29, 27]
    assert min(tot) == _pow(A, K, _mp)[0][2] == 27
    s = Scene('從點 1 走 8 條邊到點 3，依走完 4 條邊時所在的中間點分成三類：經過點 1 走不到，經過點 2 是 15+14=29，經過點 3 是 15+12=27')
    y = [52, 128, 204]
    _fan(s, y, 21, 3, left, right, best)
    s.label(140, 10, f'前 {h} 條邊', fs=14, fill=C.MUTED)
    s.label(232, 10, '中間點', fs=14, fill=C.INK3, fw=600)
    s.label(326, 10, f'後 {h} 條邊', fs=14, fill=C.MUTED)
    x = 500
    for l in range(3):
        s.mono(x, y[l], f'{_t(left[l])} + {_t(right[l])} = {_t(tot[l])}', fs=17, anchor='start', fw=600,
               fill=C.G if l == best else C.INK3 if tot[l] < INF else C.FAINT)
    s.line(x - 4, 234, x + 150, 234, stroke=C.LINE2, sw=1.6)
    s.label(x, 256, '取最小值 27', fs=16, anchor='start', fw=700, fill=C.G)
    return s


def walk():
    s = Scene('從點 1 出發，走 0 到 8 條邊停在各點的最短長度：每走一步，長度沿著箭頭加上邊權，點 2 收到兩個長度時取較小值，走 8 條邊到點 3 是 27')
    pos = {1: (60, 174), 2: (222, 84), 3: (222, 264)}
    g = s.graph(pos, E, directed=True, r=27, fs=20, edge='ink', wfs=16)
    for v, dy in ((1, -42), (2, -42), (3, 42)):
        s.label(pos[v][0], pos[v][1] + dy, f'點 {v}', fs=14, fill=C.MUTED)
    t = s.table(400, 26, [[''] * 3 for _ in range(K + 1)], w=60, h=27, gap=4, first=(0, 1), rows=list(range(K + 1)),
                cols=['到點 1', '到點 2', '到點 3'], corner='邊數', headfs=13, fs=15, style='ghost')
    cur = [0, INF, INF]

    def show(k):
        for j in range(3):
            fin = cur[j] < INF
            g[j + 1].text(_t(cur[j])).style('soft' if fin else 'dim')
            t[k, j + 1].text(_t(cur[j])).style('pale' if fin else 'dim')

    show(0)
    s.step('圓圈內是從點 1 恰好走完目前的邊數、停在這個點的最短長度，箭頭旁是邊權。走 0 條邊只能停在起點，所以點 1 是 0，其他點走不到，記為 ∞。')
    for k in range(1, K + 1):
        for j in range(3):
            if cur[j] < INF:
                t[k - 1, j + 1].style('idle')
        toks = []
        for a, b, w in E:
            if cur[a - 1] < INF:
                e = g.edge(a, b)
                x, y = e.at(0.25)
                c = s.cell(x - 17, y - 14, 34, 28, cur[a - 1], 'warmfill', 16, 14).hide()
                toks.append((e, c, a, b, w))
        s.phase(30)
        for e, c, a, b, w in toks:
            e.style('warm')
            c.show()
        s.phase(420)
        for e, c, a, b, w in toks:   # 跨過邊權之後，長度加上邊權
            x, y = e.at(0.76)
            c.move(x - 17, y - 14).text(cur[a - 1] + w)
        s.phase(620)
        old, cur = cur, _mp([cur] + [[INF] * 3] * 2, A)[0]
        two = [(old[a - 1] + w, c) for e, c, a, b, w in toks if b == 2]
        if len(two) == 2:
            lose = max(two, key=lambda q: q[0])
            if two[0][0] != two[1][0]:
                lose[1].style('bad')
                s.phase(520)
        for e, c, a, b, w in toks:
            c.hide()
            e.style('ink')
        show(k)
        # 說明：每個點的長度從哪裡來
        part = []
        if old[2] < INF:
            part.append(f'點 1 是 {old[2]} + 1 = {cur[0]}')
        x, y = old[0] + 5, old[2] + 2
        if x < INF and y < INF:
            part.append(f'點 2 比較 {old[0]} + 5 = {x} 與 {old[2]} + 2 = {y}，' + ('兩者相同' if x == y else f'取較小的 {min(x, y)}'))
        elif x < INF:
            part.append(f'點 2 是 {old[0]} + 5 = {x}')
        elif y < INF:
            part.append(f'點 2 是 {old[2]} + 2 = {y}')
        if old[1] < INF:
            part.append(f'點 3 是 {old[1]} + 4 = {cur[2]}')
        gone = [str(j + 1) for j in range(3) if cur[j] == INF]
        cap = f'走第 {k} 條邊：' + '；'.join(part) + '。'
        if k == 1:
            cap = '走第 1 條邊：每個點的長度沿著箭頭加上邊權，傳到下一個點。只有點 1 走得到，所以點 2 是 0 + 5 = 5，其他點是 ∞。'
        elif gone:
            cap += f'點 {"、".join(gone)} 走不到。'
        s.step(cap)
    assert cur == [26, 27, 27]
    for j in range(3):
        t[K, j + 1].style('idle')
        g[j + 1].style('plain')
    g[3].style('okfill')
    t[K, 3].style('okfill')
    s.step('走 8 條邊停在點 3 的最短長度是 27，與範例的輸出相同。')
    return s


def power():
    s = Scene('k = 8 的二進位是 1000：邊權矩陣 A 以相加再取最小的乘法自乘三次，依序是走 2、4、8 條邊的最短長度，R 乘上 A⁸ 之後第 1 列第 3 行是答案 27')
    names = ['A', 'A²', 'A⁴', 'A⁸']
    bits = f'{K:b}'
    s.mono(20, 34, 'e', fs=17, anchor='start', fill=C.MUTED)
    cells = s.cells(46, 14, list(bits), size=40, gap=5, fs=19)
    s.label(240, 34, 'k = 8 的二進位，由右往左看', fs=14, fill=C.MUTED, anchor='start')
    P = A
    R = [[0 if i == j else INF for j in range(N)] for i in range(N)]
    ta = s.table(20, 112, [[''] * N for _ in range(N)], w=58, h=44, bracket=True, fs=19)
    tr = s.table(350, 112, [[''] * N for _ in range(N)], w=58, h=44, bracket=True, fs=19)
    na = s.mono((ta.x + ta.right) / 2, ta.bottom + 26, 'A', fs=18, fw=700)
    ea = s.label((ta.x + ta.right) / 2, ta.bottom + 50, '走 1 條邊', fs=14, fill=C.MUTED)
    nr = s.mono((tr.x + tr.right) / 2, tr.bottom + 26, 'R', fs=18, fw=700)
    er = s.label((tr.x + tr.right) / 2, tr.bottom + 50, '走 0 條邊', fs=14, fill=C.MUTED)
    s.label(ta.x, 92, '紫框：從點 1 出發', fs=14, fill=C.V, anchor='start', fw=600)

    def put(t, M, style='idle'):
        for i in range(N):
            for j in range(N):
                t[i + 1, j + 1].text(_t(M[i][j])).style(style if M[i][j] < INF else 'dim')

    put(ta, P)
    put(tr, R)
    ta.frame(1, 1, 1, N, pad=3)
    s.step('左邊的 `A` 一開始是邊權矩陣，也就是走 1 條邊的最短長度。右邊的 `R` 收集答案，一開始是走 0 條邊：停在原地的長度是 0，其他點走不到，所以是 ∞。')
    rows = [P[0]]
    for q, b in enumerate(reversed(bits)):
        c = cells[len(bits) - 1 - q]
        c.style('on')
        s.phase(420)
        if b == '1':
            put(ta, P, 'soft')
            s.phase(420)
            old, R = R, _mp(R, P)
            assert R == P
            put(tr, R, 'ok')
            nr.set(text=f'R = {names[q]}')
            er.set(text=f'走 {2 ** q} 條邊')
            s.step(f'最高位是 1，把目前的 {names[q]} 乘進 `R`。先走 0 條邊再走 8 條邊，與直接走 8 條邊相同，所以 `R` 變成 {names[q]}。')
            put(ta, P)
        else:
            P = _mp(P, P)
            rows.append(P[0])
            put(ta, P, 'warm')
            na.set(text=names[q + 1])
            ea.set(text=f'走 {2 ** (q + 1)} 條邊')
            s.step(f'這一位是 0，`R` 不變。`A` 自乘一次成為 {names[q + 1]}，兩段各走 {2 ** q} 條邊接起來，成為走 {2 ** (q + 1)} 條邊的最短長度。')
            put(ta, P)
            c.style('dim')
    one = [[0, INF, INF]]
    for _ in range(K):
        one.append(_mp([one[-1]] + [[INF] * 3] * 2, A)[0])
    assert rows == [one[1], one[2], one[4], one[8]] and R[0][2] == 27
    put(tr, R)
    cells[0].style('dim')
    tr[1, 3].style('okfill')
    s.step('`R` 第 1 列第 3 行是從點 1 走 8 條邊到點 3 的最短長度，答案是 27。`A` 只自乘三次就得到走 8 條邊的結果。')
    return s


def inf():
    top = 2 ** 63 - 1
    big = top // 2
    fin = 2 ** 30 * 10 ** 9
    assert 10 ** 9 < 2 ** 30 and 2 * fin < big and 2 * big <= top
    s = Scene('數線上比較大小：有限的長度最多約 1.1，兩段相加最多約 2.1，都小於 INF 的 4.6；兩個 INF 相加約 9.2，沒有超過 long long 的上限，單位是 10 的 18 次方')
    u = 10 ** 18
    x0, x1, y = 40, 660, 118
    X = lambda v: x0 + v / top * (x1 - x0)
    s.line(x0, y, x1, y, stroke=C.LINE2, sw=2)
    for v, txt in ((0, '0'), (fin, f'{fin / u:.1f}'), (2 * fin, f'{2 * fin / u:.1f}'), (big, f'{big / u:.1f}'), (2 * big, f'{2 * big / u:.1f}')):
        s.line(X(v), y - 5, X(v), y + 5, stroke=C.LINE2, sw=1.8)
        s.mono(X(v), y + 20, txt, fs=15, fill=C.INK3)
    s.label(x0 - 14, y + 46, '單位：10 的 18 次方', fs=14, fill=C.MUTED, anchor='start')
    h = 32
    s.cell(X(0), y - 44, X(2 * fin) - X(0), h, '', 'ok', 14, 5)
    s.cell(X(0), y - 44, X(fin) - X(0), h, '', 'okfill', 14, 5)
    s.cell(X(big), y - 44, X(2 * big) - X(big), h, '', 'warm', 14, 5)
    s.label(X(0), y - 90, '深綠：一段有限的長度', fs=14, anchor='start', fill=C.G, fw=600)
    s.label(X(0), y - 66, '深綠加淺綠：兩段有限的長度相加', fs=14, anchor='start', fill=C.G, fw=600)
    s.label((X(big) + X(2 * big)) / 2, y - 66, '橙：至少一段是 INF 的和', fs=14, fill=C.O, fw=600)
    m = (X(2 * fin) + X(big)) / 2
    s.label(m, y - 28, '沒有重疊', fs=14, fill=C.MUTED)
    s.arrow(m - 36, y - 28, X(2 * fin) + 6, y - 28, stroke=C.MUTED, sw=1.6)
    s.arrow(m + 36, y - 28, X(big) - 6, y - 28, stroke=C.MUTED, sw=1.6)
    s.line(X(top), y - 58, X(top), y + 6, stroke=C.R, sw=2.4)
    s.mono(X(big), y + 46, 'INF', fs=16, fill=C.O, fw=700)
    s.label(X(2 * big) + 8, y + 46, 'long long 的上限', fs=14, fill=C.R, fw=600, anchor='end')
    return s
