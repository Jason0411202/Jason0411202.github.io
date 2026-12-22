from viz import *

A, B = 'LOVE', 'MOVIE'


def _table(a, b):
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(m + 1):
            if i == 0 or j == 0:
                dp[i][j] = i + j
            else:
                dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
    return dp


DP = _table(A, B)
assert DP[-1][-1] == 2


def align():
    """LOVE 與 MOVIE 的字元對應，連線互不交叉。"""
    s = Scene('LOVE 轉換成 MOVIE：L 對應 M 需要替換，O、V、E 各自對應相同的字元，I 沒有對應而由新增得到，共 2 次操作')
    link = [(0, 0), (1, 1), (2, 2), (3, 4)]
    a = s.arr(90, 20, list(A), size=46, gap=26, index=False, name='LOVE', style='plain', fs=20)
    b = s.arr(54, 130, list(B), size=46, gap=26, index=False, name='MOVIE', style='plain', fs=20)
    cost = 0
    for i, j in link:
        same = A[i] == B[j]
        cost += not same
        s.line(a[i + 1].cx, 69, b[j + 1].cx, 127, stroke=C.G if same else C.O, sw=2.6)
        a[i + 1].style('ok' if same else 'warm')
        b[j + 1].style('ok' if same else 'warm')
    b[4].style('warmfill')
    cost += 1
    s.label(b[1].cx - 6, 196, '替換', fs=15, fill=C.O, fw=600)
    s.label(b[4].cx, 196, '新增', fs=15, fill=C.O, fw=600)
    s.legend(440, 34, [('ok', '相同，不需要操作')], fs=14)
    s.legend(440, 66, [('warm', '不同，替換 1 次')], fs=14)
    s.legend(440, 98, [('warmfill', '沒有對應，新增 1 次')], fs=14)
    assert cost == DP[4][5]
    return s


def cases():
    """dp[3][4]：LOV 轉換成 MOVI，最後一個字元的三種情況。"""
    i, j = 3, 4
    a, b = A[:i], B[:j]
    s = Scene('把 LOV 轉換成 MOVI 的三種情況：刪除 V 之後剩下 LO 轉換成 MOVI；新增 I 之前要先把 LOV 轉換成 MOV；V 對應 I 時剩下 LO 轉換成 MOV')
    rows = [('刪除 V', a[:-1], b, DP[i - 1][j], 1, 'del'), ('新增 I', a, b[:-1], DP[i][j - 1], 1, 'ins'),
            ('V 對應 I', a[:-1], b[:-1], DP[i - 1][j - 1], int(a[-1] != b[-1]), 'sub')]
    vals = [r[3] + r[4] for r in rows]
    assert min(vals) == DP[i][j] == 2 and len(set(vals)) == 3
    s.label(256, 4, '剩下的工作', fs=14, fill=C.MUTED)
    s.label(508, 4, '次數', fs=14, fill=C.MUTED)
    w = 32
    for k, (name, pa, pb, d, c, kind) in enumerate(rows):
        y = 28 + k * 62
        best = d + c == min(vals)
        s.label(0, y + 17, name, fs=16, anchor='start', fw=700, fill=C.INK)
        x = 120
        for q, ch in enumerate(a):
            s.cell(x + q * (w + 4), y, w, 34, ch, 'soft' if q < len(pa) else 'warm', 17)
        x2 = 292
        for q, ch in enumerate(b):
            s.cell(x2 + q * (w + 4), y, w, 34, ch, 'soft' if q < len(pb) else 'warm', 17)
        s.arrow(238, y + 17, 282, y + 17, stroke=C.V, sw=2)
        s.mono(466, y + 17, f'{d} + {c} = {d + c}', fs=17, anchor='start', fw=700, fill=C.G if best else C.INK3)
        if best:
            s.label(566, y + 17, '最少', fs=14, anchor='start', fill=C.G, fw=600)
    s.legend(120, 224, [('soft', '還要處理的部分'), ('warm', '這一次操作處理的字元')], fs=14)
    return s


def _grid(s, values, gap=16):
    n, m = len(A), len(B)
    t = s.table(0, 0, values, w=62, h=44, gap=gap, first=(0, 0), style='ghost', fs=19, headfs=15,
                rows=['空'] + [A[:i] for i in range(1, n + 1)], cols=['空'] + [B[:j] for j in range(1, m + 1)])
    return t


def run():
    """逐列填表，最後沿著來源往回走。"""
    n, m = len(A), len(B)
    s = Scene('逐列填滿 LOVE 轉換成 MOVIE 的表格，每一格取上、左、左上三個來源的最小值，右下角得到 2，再沿著來源往回走出兩次操作')
    t = _grid(s, [[''] * (m + 1) for _ in range(n + 1)])
    s.label((t.x + t.right) / 2, -14, '轉換成', fs=14, fill=C.MUTED)
    s.label(t.x - 34, -14, '從', fs=14, fill=C.MUTED)
    eq = s.label((t.x + t.right) / 2, t.bottom + 28, '', fs=16, fw=600)

    def put(i, j, style='plain'):
        t[i, j].text(DP[i][j]).style(style)

    for j in range(m + 1):
        put(0, j)
    for i in range(n + 1):
        put(i, 0)
    s.step('每一格是把左邊的字串轉換成上面的字串所需的最少次數。最上面一列從空字串開始，只能逐一新增；最左邊一行要變成空字串，只能逐一刪除。')

    def sources(i, j):
        return (i - 1, j), (i, j - 1), (i - 1, j - 1)

    def look(i, j):
        for q in sources(i, j):
            t[q].style('soft')
        t[i, j].style('on').text('?')

    def back(i, j):
        for q in sources(i, j):
            t[q].style('plain')

    def text(i, j):
        same = A[i - 1] == B[j - 1]
        return f'上 {DP[i - 1][j]} + 1，左 {DP[i][j - 1]} + 1，左上 {DP[i - 1][j - 1]} + {0 if same else 1}，最小是 {DP[i][j]}'

    ar = {q: [t.arrow(p, q, inset=0.56).hide() for p in sources(*q)] for q in ((1, 1), (2, 2))}
    look(1, 1)
    for a in ar[1, 1]:
        a.show()
    eq.set(text='上：刪除，左：新增，左上：兩個字元對應')
    s.phase(1100)
    put(1, 1, 'okfill')
    eq.set(text=text(1, 1))
    s.step('L 轉換成 M：從上方來是刪除 L，從左方來是新增 M，各要 2 次；從左上來是把 L 替換成 M，只要 0 + 1 = 1 次，取最小值 1。')
    for a in ar[1, 1]:
        a.hide()
    back(1, 1)
    put(1, 1)
    for j in range(2, m + 1):
        look(1, j)
        s.phase(180)
        put(1, j)
        back(1, j)
    eq.set(text='')
    s.step('L 這一列剩下的格子，用同樣的方式由左往右計算。')
    put(2, 1)
    look(2, 2)
    for a in ar[2, 2]:
        a.show()
    s.phase(900)
    put(2, 2, 'okfill')
    eq.set(text=text(2, 2))
    s.step('LO 轉換成 MO：最後的 O 與 O 相同，直接對應，不需要操作，因此與左上方的 1 相同。')
    for a in ar[2, 2]:
        a.hide()
    back(2, 2)
    put(2, 2)
    for i in range(2, n + 1):
        for j in range(1, m + 1):
            if i == 2 and j <= 2:
                continue
            look(i, j)
            s.phase(120)
            put(i, j)
            back(i, j)
    eq.set(text='')
    t[n, m].style('okfill')
    s.step(f'其餘的格子逐列填完。右下角是把 LOVE 轉換成 MOVIE 的最少次數，也就是答案 {DP[n][m]}。')
    path = [((4, 5), (3, 4), 'E 與 E 相同'), ((3, 4), (3, 3), '新增 I'), ((3, 3), (2, 2), 'V 與 V 相同'),
            ((2, 2), (1, 1), 'O 與 O 相同'), ((1, 1), (0, 0), 'L 替換成 M')]
    for i in range(n + 1):
        for j in range(m + 1):
            t[i, j].style('dim')
    t[n, m].style('okfill')
    walk = [t.arrow(a, b, stroke=C.O if DP[a[0]][a[1]] > DP[b[0]][b[1]] else C.G, sw=3, inset=0.56).hide() for a, b, _ in path]
    ops = 0
    for ((i, j), (u, v), why), ar1 in zip(path, walk):
        d = DP[i][j] - DP[u][v]
        assert d == (0 if '相同' in why else 1)
        ops += d
        ar1.show()
        t[i, j].style('warmfill' if d else 'okfill')
        t[u, v].style('ok')
        eq.set(text=why)
        s.phase(520)
    assert ops == 2
    eq.set(text='L 替換成 M，再新增 I')
    s.step('從右下角往回走，每次走向得出最小值的那一格。綠色箭頭兩端的數值相同，代表字元相同；橙色箭頭少 1，就是兩次操作：新增 I、把 L 替換成 M。')
    return s


def roll():
    """滾動陣列：只保留上一列與這一列。"""
    n, m = len(A), len(B)
    s = Scene('計算 LOV 這一列時只用到上一列 LO：prev 存上一列、cur 存這一列，更早的列不必保留，更後面的列還沒計算')
    i, j = 3, 4
    t = _grid(s, [[DP[r][c] if r < i or (r == i and c < j) else '' for c in range(m + 1)] for r in range(n + 1)], gap=24)
    for r in range(n + 1):
        for c in range(m + 1):
            if r == i - 1 or (r == i and c < j):
                t[r, c].style('plain')
            elif r < i - 1:
                t[r, c].style('dim')
    for q in ((i - 1, j), (i, j - 1), (i - 1, j - 1)):
        t[q].style('soft')
        t.arrow(q, (i, j), inset=0.6)
    t[i, j].style('on').text(DP[i][j])
    t.frame(i - 1, 0, i - 1, m, color=C.T, pad=4)
    t.frame(i, 0, i, m, color=C.V, pad=4)
    s.mono(t.right + 16, t[i - 1, 0].cy, 'prev', fs=17, anchor='start', fw=700, fill=C.T)
    s.mono(t.right + 16, t[i, 0].cy, 'cur', fs=17, anchor='start', fw=700, fill=C.V)
    s.label(t.right + 16, t[0, 0].cy + 30, '不再需要', fs=14, anchor='start', fill=C.MUTED)
    s.label(t.right + 16, t[n, 0].cy, '尚未計算', fs=14, anchor='start', fill=C.MUTED)
    return s
