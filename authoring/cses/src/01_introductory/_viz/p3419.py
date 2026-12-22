from viz import *


def fill():
    n, sz = 5, 48
    s = Scene('5×5 的方格表逐格填入 mex：左側與上方出現過的數字在 seen 上標記，填入第一個沒有標記的數字')
    x0, y0 = 40, 30
    for i in range(n):
        s.mono(x0 + (i + .5) * sz, y0 - 14, i, fs=13, fill=C.MUTED)
        s.mono(x0 - 14, y0 + (i + .5) * sz, i, fs=13, fill=C.MUTED)
    cell = s.grid(x0 + 1.5, y0 + 1.5, n, n, sz - 3, gap=3, rx=4, fs=19)
    sx, sy = 340, 92
    s.mono(sx, sy - 24, 'seen', fs=16, fw=700, anchor='start')
    strip = [s.cell(sx + (x % 5) * 52, sy + (x // 5) * 56, 46, 46, x, 'idle', fs=18) for x in range(2 * n)]
    info = s.label(sx, 226, '', fs=16, anchor='start', fw=600)
    g = [[None] * n for _ in range(n)]

    def look(i, j):
        """標出要檢查的格子與 seen，回傳 mex。"""
        left, up = [g[i][k] for k in range(j)], [g[k][j] for k in range(i)]
        for r in range(n):
            for c in range(n):
                q = cell[r][c]
                q.style('on' if (r, c) == (i, j) else 'soft' if r == i and c < j else 'teal' if c == j and r < i else 'idle')
        cell[i][j].text('?')
        seen = set(left + up)
        x = 0
        while x in seen:
            x += 1
        for v in range(2 * n):
            strip[v].style('dim' if v in seen else 'okfill' if v == x else 'idle')
        info.set(text=f'第 {i} 列第 {j} 行')
        return seen, x

    def put(i, j, x):
        g[i][j] = x
        cell[i][j].text(x)

    s.step('由上往下、由左往右逐格填入。右邊的 `seen` 有 2n = 10 格，用來標記左側與上方出現過的數字。')
    seen, x = look(0, 0)
    s.phase(700)
    put(0, 0, x)
    s.step('第 0 列第 0 行：左側與上方都沒有格子，`seen` 沒有任何標記，填入最小的 0。')
    seen, x = look(0, 1)
    s.phase(700)
    put(0, 1, x)
    s.step('第 0 列第 1 行：左側（紫色）出現過 0，把 0 標記成灰色。第一個沒有標記的數字是 1。')
    for j in range(2, n):
        seen, x = look(0, j)
        s.phase(500)
        put(0, j, x)
        s.phase(380)
    s.step('第 0 列剩下的格子依序填入 2、3、4。')
    seen, x = look(1, 0)
    s.phase(600)
    put(1, 0, x)
    s.phase(400)
    seen, x = look(1, 1)
    s.phase(700)
    put(1, 1, x)
    s.step('第 1 列第 1 行：左側是 1，上方（青色）也是 1。0 沒有出現過，所以填入 0。')
    for i, j in [(1, 2), (1, 3), (1, 4), (2, 0), (2, 1), (2, 2)]:
        seen, x = look(i, j)
        s.phase(330)
        put(i, j, x)
        s.phase(230)
    seen, x = look(2, 3)
    assert seen == {0, 2, 3} and x == 1
    s.step('一路填到第 2 列第 3 行。左側是 2、3、0，上方是 3、2，合起來標記了 0、2、3。')
    put(2, 3, x)
    s.step('第一個沒有標記的數字是 1，填入 1。同一個數字出現幾次都只標記一次，不影響結果。')
    for i in range(2, n):
        for j in range(n):
            if g[i][j] is None:
                seen, x = look(i, j)
                s.phase(260)
                put(i, j, x)
                s.phase(160)
    for r in range(n):
        for c in range(n):
            cell[r][c].style('idle')
            assert g[r][c] == r ^ c
    for q in strip:
        q.style('idle')
    info.set(text='')
    s.step('其餘的格子用同樣的方式填完，與範例的輸出相同。')
    return s


def bound():
    n = 5
    s = Scene('n = 5 時左側與上方最多各 4 格，最多標記 8 個數字，0 到 9 共 10 個數字，一定有剩下的')
    sz = 30
    for r in range(n):
        for c in range(n):
            st = 'on' if (r, c) == (4, 4) else 'soft' if r == 4 else 'teal' if c == 4 else 'idle'
            s.cell(20 + c * sz, 14 + r * sz, sz - 3, sz - 3, '?' if (r, c) == (4, 4) else '', st, fs=15, rx=4)
    s.label(220, 34, '左側最多 n-1 格，上方最多 n-1 格', fs=15, anchor='start')
    s.label(220, 60, '最差情況：8 格的數字都不同，標記 8 個數字', fs=15, anchor='start', fw=600)
    for x in range(2 * n):
        s.cell(220 + x * 44, 92, 38, 38, x, 'dim' if x < 8 else 'okfill', fs=16)
    s.label(220, 152, '0 到 2n-1 共有 2n = 10 個數字，標記不完，一定找得到', fs=15, anchor='start', fill=C.G, fw=600)
    return s
