from viz import *

E = [(1, 2), (2, 3), (3, 1), (3, 2)]
N, K = 3, 8
A = [[1 if (i, j) in E else 0 for j in (1, 2, 3)] for i in (1, 2, 3)]


def _mul(P, Q):
    return [[sum(P[i][l] * Q[l][j] for l in range(N)) for j in range(N)] for i in range(N)]


def _pos(x, y):
    return {1: (x, y + 70), 2: (x + 150, y), 3: (x + 150, y + 140)}


def matrix():
    s = Scene('範例的四條邊與鄰接矩陣：1 到 2、2 到 3、3 到 1、3 到 2 四格是 1，其餘是 0')
    g = s.graph(_pos(50, 60), E, directed=True, r=22, fs=19, edge='ink')
    t = s.table(352, 40, A, w=52, h=46, rows=['1', '2', '3'], cols=['1', '2', '3'], bracket=True, headfs=16, fs=19)
    for a, b in E:
        t[a, b].style('soft')
    s.label((t.x + t.right) / 2, 22, '走到哪一點', fs=14, fill=C.MUTED)
    s.label(t.x - 46, (t.y + t.bottom) / 2, '從哪一點', fs=14, fill=C.MUTED, anchor='end')
    s.brace(t[3, 1].x, t[3, 2].x + 52, t.bottom + 10, '從點 3 出發的兩條邊', color=C.V, fs=14)
    g[3].style('soft')
    for b in (1, 2):
        g.edge(3, b).style('on')
    return s


def last():
    row = [1, 0, 0]
    for _ in range(5):
        row = _mul([row] + [[0] * 3] * 2, A)[0]
    assert row == [1, 1, 1]
    s = Scene('從點 1 走 6 條邊到點 2：前 5 條邊停在點 1、2、3 各有 1 種走法，最後一條邊只能從點 1 或點 3 出發，共 1 + 0 + 1 = 2 種')
    y = [40, 120, 200]
    r = 22
    s.cell(20, y[1] - r, 2 * r, 2 * r, 1, 'plain', 19, r)
    s.label(42, y[1] + 38, '起點', fs=14, fill=C.MUTED)
    s.cell(420, y[1] - r, 2 * r, 2 * r, 2, 'soft', 19, r)
    s.label(442, y[1] + 38, '終點', fs=14, fill=C.V)
    s.label(140, 4, '前 5 條邊', fs=14, fill=C.MUTED)
    s.label(246, 4, '倒數第二個點', fs=14, fill=C.INK3, fw=600)
    s.label(352, 4, '最後 1 條邊', fs=14, fill=C.MUTED)
    out = []
    for l in range(3):
        ok = A[l][1] == 1
        s.arrow(20 + 2 * r + 4, y[1] + (l - 1) * 14, 246 - r - 6, y[l], stroke=C.LINE2, sw=2)
        s.pill(142, y[1] + (l - 1) * 44 , f'{row[l]} 種', 'plain', fs=14)
        s.cell(246 - r, y[l] - r, 2 * r, 2 * r, l + 1, 'ok' if ok else 'dim', 19, r)
        if ok:
            s.arrow(246 + r + 4, y[l], 420 - 6, y[1] + (l - 1) * 14, stroke=C.G, sw=2.6)
        else:
            s.label(352, y[l], '沒有邊', fs=14, fill=C.R)
        v = row[l] * A[l][1]
        s.mono(520, y[l], f'{row[l]} × {A[l][1]} = {v}', fs=17, anchor='start', fw=600, fill=C.G if ok else C.FAINT)
        out.append(v)
    s.line(514, 230, 640, 230, stroke=C.LINE2, sw=1.6)
    s.mono(520, 252, f'合計 {sum(out)}', fs=17, anchor='start', fw=700, fill=C.G)
    return s


def walk():
    s = Scene('從點 1 出發，走 0 到 8 條邊停在各點的路徑數：每走一步，數字沿著箭頭傳到下一個點再相加，走 8 條邊到點 3 有 2 種')
    g = s.graph(_pos(60, 96), E, directed=True, r=26, fs=20, edge='ink')
    for v, side in ((1, 'left'), (2, 'up'), (3, 'down')):
        x, y = g.pos[v]
        s.label(x, y - 40 if v != 3 else y + 40, f'點 {v}', fs=14, fill=C.MUTED)
    t = s.table(392, 18, [[''] * 3 for _ in range(K + 1)], w=62, h=26, gap=4, first=(0, 1), rows=list(range(K + 1)),
                cols=['到點 1', '到點 2', '到點 3'], corner='邊數', headfs=13, fs=15, style='ghost')
    cur = [1, 0, 0]
    hist = [cur]

    def show(k):
        for j in range(3):
            g[j + 1].text(cur[j]).style('soft' if cur[j] else 'dim')
            t[k, j + 1].text(cur[j]).style('pale')

    show(0)
    s.step('圓圈內的數字，是從點 1 出發、目前走到這個點的走法數。走 0 條邊只能停在起點，所以點 1 是 1，其他是 0。右邊逐列記錄每一次的結果。')
    for k in range(1, K + 1):
        for j in range(3):
            t[k - 1, j + 1].style('idle')
        toks = []
        for a, b in E:
            if cur[a - 1]:
                e = g.edge(a, b)
                x, y = e.at(0)
                c = s.cell(x - 13, y - 13, 26, 26, cur[a - 1], 'warmfill', 15, 13).hide()
                toks.append((e, c, b))
        s.phase(30)
        for e, c, b in toks:
            e.style('warm')
            c.show()
        s.phase(320)
        for q in (0.5, 1):
            for e, c, b in toks:
                x, y = e.at(q)
                c.move(x - 13, y - 13)
            s.phase(300)
        cur = _mul([cur] + [[0] * 3] * 2, A)[0]
        hist.append(cur)
        for e, c, b in toks:
            c.hide()
            e.style('ink')
        show(k)
        a, b, c = hist[-2]
        if k == 1:
            s.step('走第 1 條邊：每個點把自己的數字沿著箭頭傳給下一個點。只有點 1 不是 0，它的 1 傳到點 2。')
        else:
            s.step(f'走第 {k} 條邊：點 1 收到點 3 的 {c}；點 2 收到點 1 與點 3 的數字，{a} + {c} = {cur[1]}；點 3 收到點 2 的 {b}。')
    assert cur[2] == 2
    for j in range(3):
        t[K, j + 1].style('idle')
        g[j + 1].style('plain')
    g[3].style('okfill')
    t[K, 3].style('okfill')
    s.step('走 8 條邊停在點 3 的走法有 2 種，與範例的輸出相同。')
    return s


def power():
    s = Scene('k = 8 的二進位是 1000：矩陣 A 自乘三次成為 A 的 8 次方，最高位的 1 讓 R 乘上它，第 1 列第 3 行是答案 2')
    names = ['A', 'A²', 'A⁴', 'A⁸']
    bits = f'{K:b}'
    s.mono(20, 34, 'e', fs=17, anchor='start', fill=C.MUTED)
    cells = s.cells(46, 14, list(bits), size=40, gap=5, fs=19)
    s.label(240, 34, 'k = 8 的二進位，由右往左看', fs=14, fill=C.MUTED, anchor='start')
    P = A
    I = [[int(i == j) for j in range(3)] for i in range(3)]
    ta = s.table(20, 92, P, w=54, h=44, bracket=True, fs=19)
    tr = s.table(330, 92, I, w=54, h=44, bracket=True, fs=19)
    na = s.mono((ta.x + ta.right) / 2, ta.bottom + 24, 'A', fs=18, fw=700)
    nr = s.mono((tr.x + tr.right) / 2, tr.bottom + 24, 'R', fs=18, fw=700)

    def put(t, M, style='idle'):
        for i in range(3):
            for j in range(3):
                t[i + 1, j + 1].text(M[i][j]).style(style)

    s.step('左邊的 `A` 一開始是鄰接矩陣，代表走 1 條邊的走法數。右邊的 `R` 收集答案，一開始是單位矩陣，代表走 0 條邊。')
    R = I
    for q, b in enumerate(reversed(bits)):
        c = cells[len(bits) - 1 - q]
        c.style('on')
        s.phase(420)
        if b == '1':
            for i in range(3):
                for j in range(3):
                    ta[i + 1, j + 1].style('soft')
            s.phase(420)
            R = _mul(R, P)
            put(tr, R, 'ok')
            nr.set(text=f'R = {names[q]}')
            s.step(f'最高位是 1，把目前的 {names[q]} 乘進 `R`。單位矩陣乘上任何矩陣都不變，所以 `R` 變成 {names[q]}。')
            put(ta, P)
        else:
            P = _mul(P, P)
            c.style('dim')
            put(ta, P, 'warm')
            na.set(text=names[q + 1])
            s.step(f'這一位是 0，`R` 不變。`A` 自乘一次成為 {names[q + 1]}，代表走 {2 ** (q + 1)} 條邊的走法數。')
            put(ta, P)
    assert R[0][2] == 2
    for i in range(3):
        for j in range(3):
            tr[i + 1, j + 1].style('idle')
    cells[0].style('dim')
    tr[1, 3].style('okfill')
    s.step('`R` 第 1 列第 3 行是從點 1 走 8 條邊到點 3 的走法數，答案是 2。`A` 只自乘三次就得到 A⁸，不必連乘 8 次。')
    return s
