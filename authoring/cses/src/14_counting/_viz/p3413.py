"""3413 Filled Subgrid Count I：每一格往左上延伸的同字母正方形，由三個鄰格的結果推出。"""
from viz import C, Scene

GRID = ['ABBBC', 'BBBBC', 'BCAAA', 'AAAAA', 'AAAAA']
N = len(GRID)


def _solve(g):
    n = len(g)
    dp = [[1] * n for _ in range(n)]
    for i in range(1, n):
        for j in range(1, n):
            if g[i - 1][j] == g[i][j - 1] == g[i - 1][j - 1] == g[i][j]:
                dp[i][j] = min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1]) + 1
    return dp


def _side(g, i, j):
    """直接檢查：右下角在 (i, j) 的同字母正方形最大邊長。"""
    d = 0
    while d <= min(i, j) and all(g[y][x] == g[i][j] for y in range(i - d, i + 1) for x in range(j - d, j + 1)):
        d += 1
    return d


DP = _solve(GRID)
assert all(DP[i][j] == _side(GRID, i, j) for i in range(N) for j in range(N))
SUM = {c: sum(DP[i][j] for i in range(N) for j in range(N) if GRID[i][j] == c) for c in 'ABC'}
assert SUM == {'A': 21, 'B': 10, 'C': 3}

IDX = [str(i) for i in range(N)]


def nested():
    s = Scene('範例的右下角 (4, 4)：邊長 1、2、3 的正方形每一格都是 A，邊長 4 的正方形包含 C 與 B，所以右下角在這一格的合法正方形恰好 3 個')
    z = 29
    for k in range(4):
        d = k + 1
        x0 = k * (N * z + 34)
        ok = d <= DP[4][4]
        g = s.grid(x0, 26, N, N, size=z, values=GRID, style='plain', fs=15)
        s.label(x0 + N * z / 2, 10, f'邊長 {d}', fs=15, fill=C.G if ok else C.R, fw=700)
        for i in range(N - d, N):
            for j in range(N - d, N):
                g[i][j].style('ok' if GRID[i][j] == 'A' else 'bad')
        s.rect(x0 + (N - d) * z, 26 + (N - d) * z, d * z, d * z, fill='none', stroke=C.G if ok else C.R, sw=2.8)
        s.mark(x0 + N * z / 2, 26 + N * z + 20, ok=ok, r=10)
    assert _side(GRID, 4, 4) == 3
    return s


def cover():
    left = [r[2:] for r in GRID[2:]]
    right = ['BAA', 'AAA', 'AAA']
    assert left == ['AAA'] * 3 and _solve(right)[2][2] == 2 and _solve(left)[2][2] == 3
    s = Scene('右下角在 (4, 4)、邊長 3 的正方形，由上方、左方、左上方三格各自的 2 × 2 正方形加上 (4, 4) 本身蓋滿；左上角換成 B 時，左上方的正方形只剩邊長 1')
    z, gap = 58, 6
    boxes = []
    for k, g in enumerate((left, right)):
        x0 = 34 + k * 366
        c = s.grid(x0, 46, 3, 3, size=z, gap=gap, values=g, style='plain', fs=22, rx=6)
        for i in range(3):
            s.mono(x0 - 16, c[i][0].cy, i + 2, fs=14, fill=C.MUTED)
            s.mono(c[0][i].cx, 29, i + 2, fs=14, fill=C.MUTED)
        s.label(x0 + 93, 2, '範例的右下角' if k == 0 else '左上角換成 B', fs=16, fill=C.INK3, fw=700)
        boxes.append((x0, c, _solve(g)))
    f = {}
    for k, (x0, c, dp) in enumerate(boxes):
        for name, (i, j), color in (('up', (1, 2), C.V), ('left', (2, 1), C.T), ('diag', (1, 1), C.O)):
            d = dp[i][j]
            pad = {'up': 1, 'left': 1, 'diag': 5}[name]
            a, b = c[i - d + 1][j - d + 1], c[i][j]
            f[k, name] = s.rect(a.x - pad, a.y - pad, b.x + b.w - a.x + 2 * pad, b.y + b.h - a.y + 2 * pad, fill='none', stroke=color,
                                sw=3.2, rx=9, op=0)
    NAMES = (('up', '上方 (3, 4)', C.V), ('left', '左方 (4, 3)', C.T), ('diag', '左上方 (3, 3)', C.O))
    rows = {}
    for k in range(2):
        x0 = boxes[k][0]
        for q, (name, text, color) in enumerate(NAMES):
            y = 262 + q * 27
            rows[k, name] = s.g(0, 0, op=0)
            rows[k, name].label(x0 + 2, y, f'{text} 的 dp', fs=15, fill=color, anchor='start', fw=600)
            i, j = {'up': (1, 2), 'left': (2, 1), 'diag': (1, 1)}[name]
            rows[k, name].mono(x0 + 178, y, boxes[k][2][i][j], fs=17, fill=color, fw=700)
    res = [s.mono(boxes[k][0] + 93, 352, '', fs=16, fill=C.INK, fw=700) for k in range(2)]
    c = boxes[0][1]
    c[2][2].style('on')
    s.step('先看左圖，右圖留到最後一步對照。左圖是範例右下角的 3 × 3，要判斷以 (4, 4) 為右下角、邊長 3 的正方形是否都是 A，不必重新檢查九格。')
    for name, cells, cap in (
            ('up', [(0, 1), (0, 2), (1, 1), (1, 2)], '上方 (3, 4) 的 `dp` 是 2，代表它的 2 × 2 正方形（紫框）已經確認都是 A。'),
            ('left', [(1, 0), (1, 1), (2, 0), (2, 1)], '左方 (4, 3) 的 `dp` 也是 2，青框的 2 × 2 也都是 A。左上角 (2, 2) 還沒有被框到。'),
            ('diag', [(0, 0), (0, 1), (1, 0), (1, 1)], '左上方 (3, 3) 的 `dp` 是 2，橙框補上 (2, 2)。三個框加上 (4, 4) 本身，恰好蓋滿九格。')):
        f[0, name].show()
        rows[0, name].show()
        for i, j in cells:
            c[i][j].style('ok')
        s.step(cap)
    res[0].set(text='min(2, 2, 2) + 1 = 3', fill=C.G)
    c[2][2].style('okfill')
    s.step('三格的 `dp` 都至少是 2，邊長 3 就成立，所以 `dp[4][4]` = 2 + 1 = 3。邊長 4 需要三格都至少是 3，不成立。')
    c = boxes[1][1]
    c[2][2].style('okfill')
    for name, cells in (('up', [(0, 1), (0, 2), (1, 1), (1, 2)]), ('left', [(1, 0), (1, 1), (2, 0), (2, 1)]), ('diag', [(1, 1)])):
        f[1, name].show()
        rows[1, name].show()
        for i, j in cells:
            c[i][j].style('ok')
    c[0][0].style('bad')
    res[1].set(text='min(2, 2, 1) + 1 = 2', fill=C.INK)
    s.step('右圖把左上角換成 B。上方與左方的 `dp` 仍是 2，左上方只剩 1，蓋不到 (2, 2)。最小值是 1，所以邊長只到 2。')
    return s


def run():
    s = Scene('範例 5 × 5 方格：由上而下、由左而右填入 dp，每填一格就把它加到該格字母的計數上，最後 A、B、C 分別是 21、10、3')
    T = s.table(0, 26, [list(r) for r in GRID], w=46, h=40, gap=4, first=(0, 0), rows=IDX, cols=IDX, style='plain', fs=19)
    D = s.table(T.right + 74, 26, [[''] * N for _ in range(N)], w=46, h=40, gap=4, first=(0, 0), rows=IDX, cols=IDX, style='ghost', fs=19)
    s.label((T[0, 0].x + T.right) / 2, 8, '方格的字母', fs=15, fill=C.INK3, fw=700)
    s.label((D[0, 0].x + D.right) / 2, 8, 'dp：最大邊長', fs=15, fill=C.INK3, fw=700)
    y = T.bottom + 24
    cnt = {c: s.var(T[0, 0].x + 74 + k * 190, y, f'{c} 的計數', 0, w=52, h=36, style='plain', namew=88) for k, c in enumerate('ABC')}
    tot = dict.fromkeys('ABC', 0)
    f = T.frame(0, 0, 0, 0, color=C.G)
    f.hide()
    done = []

    def calm():
        for i, j in done:
            D[i, j].style('idle')
        for r in T.cells:
            for q in r:
                q.style('plain')
        for v in cnt.values():
            v.set(style='plain')
        f.hide()

    def put(cells, style='soft'):
        for i, j in cells:
            c = GRID[i][j]
            tot[c] += DP[i][j]
            D[i, j].text(DP[i][j]).style(style)
            T[i, j].style(style)
            cnt[c].set(tot[c], 'warm')
            done.append((i, j))

    def look(i, j, good=None):
        """先標出三個鄰格，再填入這一格。good 為 False 的鄰格標成紅色。"""
        calm()
        T[i, j].style('on')
        D[i, j].style('on')
        for q in ((i - 1, j), (i, j - 1), (i - 1, j - 1)):
            st = 'teal' if GRID[q[0]][q[1]] == GRID[i][j] else 'bad'
            T[q].style(st)
            D[q].style(st)
        s.phase(700)
        put([(i, j)], 'on')
        d = DP[i][j]
        T.fit(f, i - d + 1, j - d + 1, i, j)

    s.step('左邊是方格，右邊要填入 `dp`：以這一格為右下角、每一格都同字母的正方形，最大的邊長。填好一格就加到該字母的計數。')
    put([(0, j) for j in range(N)] + [(i, 0) for i in range(1, N)])
    s.step('第 0 列與第 0 行的格子，往左上沒有空間延伸，只有邊長 1，`dp` 都是 1。')
    look(1, 1)
    s.step('(1, 1) 是 B，上方與左方也是 B，左上方卻是 A（紅色）。邊長 2 不成立，`dp` 是 1。')
    look(1, 2)
    s.step('(1, 2) 的三個鄰格（青色）都是 B，`dp` 都是 1，所以是 1 + 1 = 2。綠框是邊長 2 的正方形，B 的計數加 2。')
    look(1, 3)
    s.step('(1, 3) 的三個鄰格也都是 B，`dp` 是 1、2、1，最小值 1 加一得到 2。')
    calm()
    rest = [(1, 4)] + [(2, j) for j in range(1, N)]
    put(rest)
    for i, j in rest:
        assert DP[i][j] == 1
    s.step('(1, 4) 與第 2 列的每一格，都至少有一個鄰格的字母不同，`dp` 全部是 1。')
    calm()
    put([(3, 1), (3, 2)])
    s.step('第 3 列的前幾格也一樣，上方或左上方是 C，`dp` 是 1。')
    look(3, 3)
    s.step('(3, 3) 的三個鄰格都是 A，`dp` 都是 1，得到 2。')
    calm()
    put([(3, 4), (4, 1), (4, 2), (4, 3)])
    for q in ((3, 4), (4, 1), (4, 2), (4, 3)):
        i, j = q
        assert DP[i][j] == 2 and min(DP[i - 1][j], DP[i][j - 1], DP[i - 1][j - 1]) == 1
    s.step('接下來的四格，三個鄰格都是 A，`dp` 的最小值都是 1，所以都得到 2。')
    look(4, 4)
    s.step('(4, 4) 的三個鄰格 `dp` 都是 2，得到 3。它一次貢獻邊長 1、2、3 三個正方形，A 的計數加 3。')
    calm()
    for v in cnt.values():
        v.set(style='ok')
    assert tot == SUM and len(done) == N * N
    s.step('全部填完，A、B、C 的計數是 21、10、3，與範例輸出相同。')
    return s
