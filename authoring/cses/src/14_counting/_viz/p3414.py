"""3414 Filled Subgrid Count II：右下角固定時，每個合法的左上角對應一個長方形，f[j] 就是合法左上角的格數。"""
from viz import C, Scene

GRID = ['ABBBC', 'BBBBC', 'BCAAA', 'AAAAA', 'AAAAA']
N = len(GRID)
IDX = [str(i) for i in range(N)]

# 自訂的小例子：最後一列全是 A，h 是每一行往上連續的 A 的個數
HS, ROWS = [1, 3, 2, 4, 3], 4


def _corners(g, i, j):
    """直接檢查：與右下角 (i, j) 圍出的長方形每一格都同字母的左上角。"""
    return {(r, l) for r in range(i + 1) for l in range(j + 1)
            if all(g[y][x] == g[i][j] for y in range(r, i + 1) for x in range(l, j + 1))}


def _solve(g):
    """與 AC 程式相同，回傳每一列的 h、f，以及每一格的彈出紀錄 (彈出的行, p, start, 處理後的堆疊)。"""
    n = len(g)
    h, hs, fs, logs = [0] * n, [], [], []
    for i in range(n):
        for j in range(n):
            h[j] = h[j] + 1 if i and g[i - 1][j] == g[i][j] else 1
        start, st, f, log = 0, [], [0] * n, []
        for j in range(n):
            cut = j > 0 and g[i][j] != g[i][j - 1]
            if cut:
                start, st = j, []
            popped = []
            while st and h[st[-1]] >= h[j]:
                popped.append(st.pop())
            p = st[-1] if st else None
            f[j] = h[j] * (j - start + 1) if p is None else f[p] + h[j] * (j - p)
            st.append(j)
            log.append((cut, popped, p, start, st[:]))
            assert f[j] == len(_corners(g, i, j))
        hs.append(h[:])
        fs.append(f)
        logs.append(log)
    return hs, fs, logs


H, F, LOG = _solve(GRID)
assert H[4] == [2, 2, 3, 3, 3] and F[4] == [2, 4, 7, 10, 13] and sum(F[4]) == 36
SUM = {c: sum(F[i][j] for i in range(N) for j in range(N) if GRID[i][j] == c) for c in 'ABC'}
assert SUM == {'A': 64, 'B': 24, 'C': 4} and sum(SUM.values()) == 92

SMALL = [''.join('A' if ROWS - r <= HS[l] else 'B' for l in range(len(HS))) for r in range(ROWS)]
_small_h, _st, SF = HS, [], []
for _j, _h in enumerate(HS):
    while _st and HS[_st[-1]] >= _h:
        _st.pop()
    SF.append(_h * (_j + 1) if not _st else SF[_st[-1]] + _h * (_j - _st[-1]))
    _st.append(_j)
assert SF[2] == 5 and SF[4] == 11 and all(SF[j] == len(_corners(SMALL, ROWS - 1, j)) for j in range(len(HS)))


def corner():
    """右下角 (4, 4)：正方形只有 3 個左上角，長方形有 13 個。"""
    s = Scene('範例的右下角 (4, 4)：正方形的左上角只能是 (4, 4)、(3, 3)、(2, 2) 三格，長方形的左上角由第 0 到 4 行各有 2、2、3、3、3 格，共 13 格')
    good = _corners(GRID, 4, 4)
    square = {(r, l) for r, l in good if r == l}
    assert len(good) == 13 and len(square) == 3
    z, gap = 42, 4
    for k, (title, ok, pick) in enumerate((('3413 的正方形', square, (3, 3)), ('本題的長方形', good, (3, 1)))):
        t = s.table(k * 340, 30, [list(r) for r in GRID], w=z, h=z, gap=gap, first=(0, 0), rows=IDX, cols=IDX, style='plain', fs=18)
        s.label((t.x + t.right) / 2, 8, title, fs=16, fill=C.INK3, fw=700)
        for q in ok:
            t[q].style('ok')
        for r, l in [(4 - H[4][l], l) for l in range(N)] if k else [(1, 1)]:
            assert GRID[r][l] != 'A'
            t[r, l].style('bad')
        t[4, 4].style('on')
        t.frame(*pick, 4, 4, color=C.INK, pad=2, sw=2.8)
        y = t.bottom + 20
        if k:
            cnt = [sum(1 for r, l in ok if l == j) for j in range(N)]
            assert cnt == H[4]
            for j in range(N):
                s.mono(t[4, j].cx, y, cnt[j], fs=18, fill=C.G, fw=700)
            s.label(t.x - 12, y, '格數', fs=14, fill=C.MUTED, anchor='end')
            s.mono((t.x + t.right) / 2, y + 28, f'{" + ".join(map(str, cnt))} = {sum(cnt)}', fs=17, fill=C.G, fw=700)
        else:
            s.label((t.x + t.right) / 2, y, '左上角只能在這條斜線上', fs=14, fill=C.MUTED)
            s.label((t.x + t.right) / 2, y + 28, '3 格', fs=17, fill=C.G, fw=700)
    return s


def split():
    """自訂的例子 h = 1 3 2 4 3：右下角在第 4 行的 11 格，拆成 f[2] 的 5 格與 3 × 2 的 6 格。"""
    s = Scene('自訂的方格，最後一列都是 A，h 是 1、3、2、4、3：右下角在第 2 行時有 5 個左上角，右下角在第 4 行時同樣的 5 格仍然可用，再加上第 3、4 行各 3 格，共 11 格')
    n, p, j, bot = len(HS), 2, 4, ROWS - 1
    old, new = _corners(SMALL, bot, p), _corners(SMALL, bot, j)
    assert old == {q for q in new if q[1] <= p} and len(old) == SF[p] == 5
    fresh = new - old
    assert fresh == {(r, l) for l in range(p + 1, j + 1) for r in range(ROWS - HS[j], ROWS)} and len(fresh) == HS[j] * (j - p) == 6
    assert max(l for l in range(j) if HS[l] < HS[j]) == p
    z, gap = 44, 4
    for k, (title, end) in enumerate((('右下角在第 2 行', p), ('右下角在第 4 行', j))):
        t = s.table(k * 366, 30, [list(r) for r in SMALL], w=z, h=z, gap=gap, first=(0, 0), rows=IDX[:ROWS], cols=IDX, style='plain', fs=18)
        s.label((t.x + t.right) / 2, 8, title, fs=16, fill=C.INK3, fw=700)
        for r in range(ROWS):
            for l in range(n):
                q = (r, l)
                if q in old:
                    t[q].style('teal')
                elif k and q in fresh:
                    t[q].style('soft')
                elif SMALL[r][l] == 'A':
                    t[q].style('dim')
                else:
                    t[q].t.set(fill=C.FAINT)
        t[bot, end].style('on' if k else 'tealfill')
        if k:
            t[ROWS - HS[j], p].style('bad')
        t.frame(2, 1, bot, end, color=C.INK, pad=2, sw=2.8)
        y = t.bottom + 18
        s.mono(t.x - 10, y, 'h', fs=15, fill=C.MUTED, anchor='end')
        for l in range(n):
            s.mono(t[bot, l].cx, y, HS[l], fs=16, fill=C.T if l == p else C.V if k and l == j else C.INK3, fw=700)
        s.brace(t[bot, 0].x, t[bot, p].x + z, y + 16, f'f[2] = {len(old)} 格', color=C.T, fs=15, fw=600)
        if k:
            s.brace(t[bot, p + 1].x, t[bot, j].x + z, y + 16, f'{HS[j]} × {j - p} = {len(fresh)} 格', color=C.V, fs=15, fw=600)
            s.mono((t.x + t.right) / 2, y + 66, f'f[4] = {len(old)} + {len(fresh)} = {len(new)}', fs=18, fill=C.INK, fw=700)
    return s


def pop():
    """第 4 行彈出第 3 行之後，第 5 行不論高矮，左邊最近的較矮行都不會是第 3 行。"""
    s = Scene('第 4 行彈出較高的第 3 行：之後的第 5 行若比第 4 行高，往左先停在第 4 行；若不比第 4 行高，第 3 行也不比第 5 行矮，兩種情況的 p 都不是第 3 行')
    assert HS[3] >= HS[4]
    z, gap = 38, 4
    for k, (title, h5) in enumerate((('第 5 行比第 4 行高', 4), ('第 5 行不比第 4 行高', 3))):
        hs = HS + [h5]
        p = max(l for l in range(5) if hs[l] < h5)
        assert p == (4, 2)[k] and p != 3
        x0 = k * 350
        s.label(x0 + 3 * (z + gap) - gap / 2, 0, title, fs=16, fill=C.INK3, fw=700)
        X = lambda l: x0 + l * (z + gap)
        Y = lambda up: 46 + (ROWS - up) * (z + gap)       # up 是由下往上第幾格
        for l, v in enumerate(hs):
            for up in range(1, v + 1):
                s.cell(X(l), Y(up), z, z, '', 'ok' if l == p else 'dim' if l == 3 else 'soft' if l == 4 else 'warm' if l == 5 else 'idle')
        s.line(x0 - 8, Y(0) + 1, X(5) + z + 8, Y(0) + 1, stroke=C.LINE2, sw=2)
        for l, v in enumerate(hs):
            s.mono(X(l) + z / 2, Y(0) + 16, l, fs=14, fill=C.MUTED)
        y = Y(h5) + z / 2
        s.arrow(X(5) + z / 2, y, X(p) + z / 2, y, stroke=C.O, sw=2.6)
        s.mono(X(p) + z / 2, Y(0) + 38, f'p = {p}', fs=17, fill=C.G, fw=700)
        s.label(X(3) + z / 2, Y(4) - 13, '已彈出', fs=14, fill=C.MUTED, fw=600)
    return s


def run():
    s = Scene('範例由第 2 列開始逐格填入 f：以單調堆疊找出左邊最近的較矮行，字母改變時清空堆疊，最後 A、B、C 的計數是 64、24、4')
    w, h, gap = 42, 38, 4
    T = s.table(0, 26, [list(r) for r in GRID], w=w, h=h, gap=gap, first=(0, 0), rows=IDX, cols=IDX, style='plain', fs=18)
    D = s.table(T.right + 44, 26, [[''] * N for _ in range(N)], w=w, h=h, gap=gap, first=(0, 0), rows=IDX, cols=IDX, style='ghost', fs=18)
    for r in T.rows + D.rows:
        r.set(fw=500)
    s.label((T.x + T.right) / 2, 6, '方格的字母', fs=15, fill=C.INK3, fw=700)
    s.label((D.x + D.right) / 2, 6, 'f：長方形的個數', fs=15, fill=C.INK3, fw=700)
    yh = T.bottom + 12
    hc = [s.cell(T[0, j].x, yh, w, 32, '', 'idle', 17) for j in range(N)]
    s.mono(T.x - 10, yh + 16, 'h', fs=16, fill=C.MUTED, anchor='end', fw=600)
    ps = s.pointer(hc[0].cx, yh + 36, 'start', color=C.INK3, fs=13).hide()
    expr = s.mono((D.x + D.right) / 2, yh + 16, '', fs=16, fill=C.INK, fw=700)
    tray = s.tray(D.right + 38, T.y + 34, 3, w=82, h=36, gap=6, vertical=True, title='堆疊 st')
    yc = yh + 76
    cnt = {c: s.var(T.x + 62 + k * 190, yc, f'{c} 的計數', 0, w=52, h=36, style='plain', namew=88) for k, c in enumerate('ABC')}
    tot, item, stack = dict.fromkeys('ABC', 0), {}, []

    def put(i, j, style='plain'):
        D[i, j].text(F[i][j]).style(style)
        tot[GRID[i][j]] += F[i][j]
        cnt[GRID[i][j]].set(tot[GRID[i][j]])

    def heights(i):
        """換到第 i 列：更新 h，清空堆疊。"""
        for a in (T, D):
            for r, t in enumerate(a.rows):
                t.set(fill=C.V if r == i else C.MUTED, fw=700 if r == i else 500)
        for j in range(N):
            hc[j].text(H[i][j]).style('idle')
        while stack:
            item.pop(stack.pop()).hide()

    def calm():
        for a in (T, D):
            for r in a.cells:
                for c in r:
                    c.style('ghost' if c.st == 'ghost' else 'plain')
        for j in range(N):
            hc[j].style('idle')
        for v in cnt.values():
            v.set(style='plain')
        for c in item.values():
            c.style('idle')

    def bar(i, j, style):
        """第 j 行由第 i 列往上連續同字母的格子。"""
        for r in range(i - H[i][j] + 1, i + 1):
            T[r, j].style(style)

    def go(i, j, cap):
        """處理一格，步驟的順序與 AC 程式相同。"""
        cut, popped, p, start, after = LOG[i][j]
        calm()
        for q in range(j):
            hc[q].style('soft' if q in stack else 'dim')
        ps.move(hc[start].cx).show()
        bar(i, j, 'soft')
        T[i, j].style('on')
        hc[j].style('on')
        D[i, j].style('on')
        expr.set(text='')
        if cut:
            for c in item.values():
                c.style('bad')
        s.phase(500)
        gone = stack[:] if cut else popped
        for q in reversed(gone) if cut else gone:
            if not cut:
                item[q].style('bad')
                hc[q].style('bad')
                s.phase(600)
            x, y = item[q].x, item[q].y
            item[q].move(x + 40)
            item[q].hide()
            item.pop(q)
            stack.remove(q)
            hc[q].style('dim')
            s.phase(260)
        left = start if p is None else p + 1
        cells = {(r, l) for l in range(left, j + 1) for r in range(i - H[i][j] + 1, i + 1)}
        old = _corners(GRID, i, p) if p is not None else set()
        assert cells | old == _corners(GRID, i, j) and len(cells) + len(old) == F[i][j]
        for q in cells:
            T[q].style('soft')
        for q in old:
            T[q].style('teal')
        T[i, j].style('on')
        if p is None:
            expr.set(text=f'f[{j}] = {H[i][j]} × {j - left + 1} = {F[i][j]}')
        else:
            hc[p].style('teal')
            item[p].style('teal')
            D[i, p].style('teal')
            expr.set(text=f'f[{j}] = {F[i][p]} + {H[i][j]} × {j - p} = {F[i][j]}')
        s.phase(700)
        put(i, j, 'on')
        cnt[GRID[i][j]].set(style='warm')
        x, y = tray.slot(len(stack))
        c = s.cell(x, y, 82, 36, f'h[{j}]={H[i][j]}', 'soft', fs=16)
        c.hide()
        s.phase(30)
        c.show()
        item[j] = c
        stack.append(j)
        assert stack == after and all(H[i][a] < H[i][b] for a, b in zip(stack, stack[1:]))
        s.step(cap)

    for i in (0, 1):
        for j in range(N):
            put(i, j)
    heights(2)
    for j in range(N):
        bar(2, j, 'pale')
    s.step('`h` 是目前這一列的每一行往上有幾個連續的相同字母，淺紫色的格子就是 `h` 數到的格子。右邊的第 0、1 列已經填好，接著填第 2 列。')
    go(2, 0, '右下角是深紫色的 (2, 0)，`h` = 2。堆疊是空的，左邊沒有更矮的行，`f` = 2 × 1 = 2，也就是紫色的 2 格。算完之後把第 0 行放進堆疊。')
    go(2, 1, '第 1 行換成 C。長方形不能包含兩種字母，所以清空堆疊，`start` 移到第 1 行，重新開始一段。`f` = 1 × 1 = 1。')
    go(2, 2, '第 2 行又換成 A，再清空一次，`start` 移到第 2 行，`f` = 1 × 1 = 1。')
    go(2, 3, '第 3 行也是 A，與第 2 行同樣高，把第 2 行彈出。堆疊空了，從 `start` 到第 3 行共 2 行，每行都有 1 格可用，`f` = 1 × 2 = 2。')
    go(2, 4, '第 4 行同樣彈出第 3 行，從 `start` 到第 4 行共 3 行，`f` = 1 × 3 = 3。第 2 列填完。')
    calm()
    ps.hide()
    expr.set(text='')
    heights(3)
    assert H[3] == [1, 1, 2, 2, 2] and F[3] == [1, 2, 4, 6, 8]
    for j in range(N):
        bar(3, j, 'pale')
        put(3, j, 'pale')
    cnt['A'].set(style='warm')
    s.step('第 3 列整列都是 A，`h` 是 1、1、2、2、2。做法相同，`f` 依序是 1、2、4、6、8，A 的計數由 7 變成 28。')
    heights(4)
    go(4, 0, '最後是第 4 列，`h` 是 2、2、3、3、3。第 0 行的堆疊是空的，`f` = 2 × 1 = 2。')
    go(4, 1, '第 1 行與第 0 行同樣高，彈出第 0 行：之後的行往左找更矮的行時，會先遇到同樣高的第 1 行。`f` = 2 × 2 = 4。')
    go(4, 2, '第 2 行的 `h` = 3，頂端的第 1 行只有 2，比較矮，不必彈出，p = 1。青色的 4 格就是 `f[1]`，紫色是新的 3 × 1 格，合計 7。')
    go(4, 3, '第 3 行彈出同樣高的第 2 行，頂端又是第 1 行，p = 1。青色 4 格加上紫色 3 × 2 = 6 格，合計 10。')
    go(4, 4, '第 4 行彈出第 3 行，p 仍然是 1。青色 4 格加上紫色 3 × 3 = 9 格，合計 13，與前面圖中數出的 13 格相同。')
    calm()
    ps.hide()
    expr.set(text='')
    for r in range(N):
        for l in range(N):
            if GRID[r][l] == 'A':
                T[r, l].style('ok')
                D[r, l].style('ok')
    for v in cnt.values():
        v.set(style='ok')
    assert tot == SUM
    s.step('全部填完。左邊的綠色是 A 的格子，右邊同樣位置的 `f` 加起來是 64。B 與 C 也依字母分開加總，得到 24 與 4，與範例輸出相同。')
    return s
