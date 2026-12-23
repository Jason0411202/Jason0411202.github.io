from viz import *

A = [2, 10, 5, 12, 9, 5, 1, 5]
N, L = 8, 3
OUT = [2, 8, 7, 1, 11, 4, 15, 9]


def _bin(v):
    return f'{v:03b}'


def _rows():
    """金字塔由底層往上的每一層。"""
    rows = [A]
    while len(rows[-1]) > 1:
        r = rows[-1]
        rows.append([r[i] ^ r[i + 1] for i in range(len(r) - 1)])
    assert [r[0] for r in rows] == OUT
    return rows


def _pyramid(s, x, y, rows, size=44, dy=52, style='plain'):
    """底層在最下面。g[j][i] 是第 j 層左起第 i 個數。"""
    g, top = [], len(rows) - 1
    for j, r in enumerate(rows):
        g.append([s.cell(x + (i + j / 2) * (size + 8), y + (top - j) * dy, size, size - 6, v, style, 18, 9) for i, v in enumerate(r)])
    return g


def expand():
    s = Scene('把第 2 層最左邊的 7 往下展開：它等於 8 XOR 15，再等於 2 XOR 10 XOR 10 XOR 5，中間的 10 有兩條路徑可以到達，出現兩次而抵消')
    rows = _rows()[:3]
    rows = [rows[0][:3], rows[1][:2], rows[2][:1]]
    size, dx, dy = 52, 96, 92
    pos = {(j, i): (150 + (i + j / 2) * dx, 30 + (2 - j) * dy) for j in range(3) for i in range(3 - j)}
    e = [((j, i), (j - 1, i + k)) for j in (2, 1) for i in range(3 - j) for k in (0, 1)]
    g = s.graph(pos, e, r=24, fs=19, names={p: rows[p[0]][p[1]] for p in pos}, edge='ink')
    g[2, 0].style('on')
    for i, (cnt, st) in enumerate(((1, 'soft'), (2, 'bad'), (1, 'soft'))):
        g[0, i].style(st)
        assert cnt == math.comb(2, i)
        s.label(pos[0, i][0], pos[0, i][1] + 44, f'{cnt} 條路徑', fs=15, fill=C.R if cnt == 2 else C.V, fw=600)
        s.mono(pos[0, i][0], pos[0, i][1] + 66, f'a_{i}', fs=15, fill=C.MUTED)
    for a, b in e:
        if (0, 1) == b:
            g.edge(a, b).style('bad')
    x = 420
    for j, t in ((2, '7'), (1, '= 8 XOR 15'), (0, '= 2 XOR 10 XOR 10 XOR 5')):
        s.mono(x, pos[j, 0][1], t, fs=17, anchor='start', fw=600)
    s.label(x, pos[0, 0][1] + 44, '兩個 10 抵消，剩下 2 XOR 5', fs=15, fill=C.R, anchor='start', fw=500)
    assert 2 ^ 5 == 7 == OUT[2]
    return s


def mask():
    s = Scene('每一列是一層 j，每一行是底層的 a_k；k 是 j 的子遮罩時塗成紫色，把一列中紫色的 a_k 全部 XOR，就是第 j 層最左邊的數')
    x, y, w, h, gap = 118, 62, 50, 32, 5
    s.label(x - 14, 16, '底層 a_k', fs=14, fill=C.MUTED, anchor='end')
    s.label(x - 14, 44, 'k', fs=14, fill=C.MUTED, anchor='end')
    for k in range(N):
        cx = x + k * (w + gap) + w / 2
        s.mono(cx, 16, A[k], fs=18, fw=700)
        s.mono(cx, 44, _bin(k), fs=14, fill=C.MUTED)
    rx = x + N * (w + gap) + 22
    s.label(rx + 23, 44, 'XOR', fs=14, fill=C.MUTED)
    for j in range(N):
        yy = y + j * (h + gap)
        s.mono(x - 14, yy + h / 2, f'j = {_bin(j)}', fs=15, anchor='end', fw=600, fill=C.V if j == 5 else C.INK3)
        t = 0
        for k in range(N):
            on = k & j == k
            assert on == bool(math.comb(j, k) % 2)
            if on:
                t ^= A[k]
            s.cell(x + k * (w + gap), yy, w, h, A[k] if on else '', ('on' if j == 5 else 'soft') if on else 'dim', 16)
        assert t == OUT[j]
        s.cell(rx, yy, 46, h, t, 'ok', 17)
    return s


def run():
    s = Scene('範例的三輪更新：第 b 輪讓第 b 個位元為 1 的格子 XOR 上這個位元為 0 的格子，三輪之後第 j 格就是第 j 層最左邊的數 2 8 7 1 11 4 15 9')
    names = ['原值', '第 0 位後', '第 1 位後', '第 2 位後']
    x, w, gap, dy, h = 104, 56, 14, 92, 40
    for k in range(N):
        cx = x + k * (w + gap) + w / 2
        s.mono(cx, 12, _bin(k), fs=16, fill=C.INK3, fw=600)
    s.label(x - 14, 12, '遮罩', fs=14, fill=C.MUTED, anchor='end')
    f = list(A)
    rows = []
    for r in range(4):
        y = 30 + r * dy
        rows.append([s.cell(x + k * (w + gap), y, w, h, '', 'ghost', 19) for k in range(N)])
        s.label(x - 14, y + h / 2, names[r], fs=14, fill=C.MUTED, anchor='end')
    for k in range(N):
        rows[0][k].text(f[k]).style('soft')
    arrows = []
    for b in range(L):
        lst = []
        for m in range(N):
            p, q = rows[b][m], rows[b + 1][m]
            lst.append((m, 'down', s.arrow(p.cx, p.y + h + 3, q.cx, q.y - 4, stroke=C.LINE2, sw=1.6).hide()))
            if m >> b & 1:
                o = rows[b][m ^ (1 << b)]
                lst.append((m, 'side', s.arrow(o.cx + 5, o.y + h + 3, q.cx - 7, q.y - 4, stroke=C.O, sw=2.4).hide()))
        arrows.append(lst)
    s.step('上方是每一格的遮罩，也就是索引 j 的二進位；最上面一列是底層的數 a_j。接下來處理三個位元，每一輪往下產生新的一列。')
    say = [
        (5, '第 0 輪看最右邊的位元：這一位是 1 的格子，XOR 上這一位是 0 的那一格（橙色箭頭）；這一位是 0 的格子照抄。例如 101 的 5 XOR 上 100 的 9，得到 12。'),
        (3, '第 1 輪看中間的位元，兩格相距 2。例如 011 的 9 XOR 上 001 的 8，得到 1；101 的中間位元是 0，照抄 12。'),
        (5, '第 2 輪看最左邊的位元，兩格相距 4。例如 101 的 12 XOR 上 001 的 8，得到 4，與範例輸出的第 6 個數相同。'),
    ]
    for b in range(L):
        old = list(f)
        for m in range(N):
            if m >> b & 1:
                f[m] ^= f[m ^ (1 << b)]
        for c in rows[b]:
            c.style('plain')
        for m in range(N):
            if m >> b & 1:
                o = m ^ (1 << b)
                rows[b][m].style('soft')
                rows[b][o].style('warm')
                for q, kind, ar in arrows[b]:
                    if q == m:
                        ar.show()
                    if q == o and kind == 'down':
                        ar.show()
                s.phase(320)
                rows[b + 1][o].text(f[o]).style('plain')
                rows[b + 1][m].text(f[m]).style('soft')
                s.phase(420)
                rows[b][m].style('plain')
                rows[b][o].style('plain')
        ex, cap = say[b]
        o = ex ^ (1 << b)
        assert f[ex] == old[ex] ^ old[o]
        rows[b][ex].style('on')
        rows[b][o].style('warm')
        rows[b + 1][ex].style('on')
        s.step(cap)
        for c in rows[b]:
            c.style('dim')
        for q, kind, ar in arrows[b]:
            ar.set(stroke=C.LINE if kind == 'down' else C.OM)
        for c in rows[b + 1]:
            c.style('plain')
    assert f == OUT
    for c in rows[3]:
        c.style('ok')
    s.step('三個位元都處理完，最下面一列就是由底層到頂端每一層最左邊的數：2 8 7 1 11 4 15 9，與範例的輸出相同。')
    return s


def collect():
    s = Scene('f[101] 在每一輪之後包含哪些底層的數：一開始只有 a_5，處理第 0 位後有 a_4、a_5，處理第 1 位後不變，處理第 2 位後有 a_0、a_1、a_4、a_5')
    x, w, gap, h = 150, 50, 6, 36
    has = {m: {m} for m in range(N)}
    f = list(A)
    stages = [('原值', set(has[5]), f[5], '')]
    for b in range(L):
        for m in range(N):
            if m >> b & 1:
                f[m] ^= f[m ^ (1 << b)]
                has[m] = has[m] | has[m ^ (1 << b)]
        why = {0: '併入 100 的', 1: '中間位元是 0，不變', 2: '併入 001 的'}[b]
        stages.append((f'第 {b} 位後', set(has[5]), f[5], why))
    assert has[5] == {k for k in range(N) if k & 5 == k} and f[5] == OUT[5]
    for k in range(N):
        cx = x + k * (w + gap) + w / 2
        s.mono(cx, 14, _bin(k), fs=14, fill=C.MUTED)
    s.label(x - 14, 14, 'k', fs=14, fill=C.MUTED, anchor='end')
    prev = set()
    for i, (name, cur, val, why) in enumerate(stages):
        y = 32 + i * 58
        s.label(x - 14, y + h / 2, name, fs=15, fill=C.INK3, anchor='end', fw=500)
        for k in range(N):
            st = 'dim' if k not in cur else 'warm' if i and k not in prev else 'soft'
            s.cell(x + k * (w + gap), y, w, h, A[k] if k in cur else '', st, 17)
        s.mono(x + N * (w + gap) + 14, y + h / 2, f'= {val}', fs=17, anchor='start', fw=700)
        prev = cur
    s.legend(x, 32 + 4 * 58 + 4, [('soft', '原本就包含的數'), ('warm', '這一輪併入的數')], fs=14)
    return s
