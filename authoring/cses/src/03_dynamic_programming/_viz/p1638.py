from viz import *

GRID = ['....', '.*..', '...*', '*...']
N = len(GRID)


def _dp():
    """dp[i][j]：走到第 i 列第 j 行的路徑數，第 0 列與第 0 行是值為 0 的外圍，與 AC 程式相同。"""
    dp = [[0] * (N + 1) for _ in range(N + 1)]
    for i in range(1, N + 1):
        for j in range(1, N + 1):
            if GRID[i - 1][j - 1] == '*':
                continue
            dp[i][j] = 1 if (i, j) == (1, 1) else dp[i - 1][j] + dp[i][j - 1]
    return dp


def _paths(end):
    """實際列出從 (1, 1) 走到 end 的所有路徑。"""
    out = []

    def go(i, j, p):
        if i > N or j > N or GRID[i - 1][j - 1] == '*':
            return
        p = p + [(i, j)]
        if (i, j) == end:
            out.append(p)
            return
        go(i + 1, j, p)
        go(i, j + 1, p)

    go(1, 1, [])
    return out


DP = _dp()
assert DP[N][N] == 3 == len(_paths((N, N)))
assert all(DP[i][j] == len(_paths((i, j))) for i in range(1, N + 1) for j in range(1, N + 1))


def _trap(i, j):
    return i and j and GRID[i - 1][j - 1] == '*'


def last():
    """走到第 4 列第 3 行的 3 條路徑，依最後一步分成兩組。"""
    end = (4, 3)
    up, left = (3, 3), (4, 2)
    groups = [(up, C.V, 'soft', '最後一步往下走'), (left, C.T, 'teal', '最後一步往右走')]
    s = Scene('走到第 4 列第 3 行的 3 條路徑：2 條的最後一步是從上方的第 3 列第 3 行往下走，1 條的最後一步是從左方的第 4 列第 2 行往右走')
    size, gap = 42, 40
    x = 0
    total = 0
    for src, color, style, title in groups:
        ps = sorted((p for p in _paths(end) if p[-2] == src), reverse=True)
        assert sorted(p[:-1] for p in ps) == sorted(_paths(src)) and len(ps) == DP[src[0]][src[1]]
        x0 = x
        for p in ps:
            g = s.grid(x, 24, N, N, size=size, style='plain')
            for i in range(1, N + 1):
                for j in range(1, N + 1):
                    if _trap(i, j):
                        g[i - 1][j - 1].style('wall').text('*')
            for j in range(1, N + 1):
                s.mono(g[0][j - 1].cx, 12, j, fs=13, fill=C.MUTED)
            if x == 0:
                for i in range(1, N + 1):
                    s.mono(-12, g[i - 1][0].cy, i, fs=13, fill=C.MUTED)
            g[src[0] - 1][src[1] - 1].style(style)
            c = lambda q: (g[q[0] - 1][q[1] - 1].cx, g[q[0] - 1][q[1] - 1].cy)
            pts = [c(q) for q in p[:-1]]
            s.path('M' + ' L'.join(f'{num(a)} {num(b)}' for a, b in pts), stroke=C.INK3, sw=3, join='round', cap='round')
            s.circle(*pts[0], 5.5, fill=C.INK3, stroke='none', sw=0)
            (x1, y1), (x2, y2) = c(src), c(end)
            s.arrow(x1, y1, x2, y2, stroke=color, sw=4.2, head=11)
            s.rect(x2 - size / 2, y2 - size / 2, size, size, fill='none', stroke=C.INK, sw=2.4)
            x += N * size + gap
        n = len(ps)
        total += n
        s.brace(x0, x - gap, 24 + N * size + 8, f'{title}：{n} 條', color=color, fs=15, fw=600)
    s.mono((x - gap) / 2, 24 + N * size + 60, f'dp[4][3] = dp[3][3] + dp[4][2] = {DP[3][3]} + {DP[4][2]} = {total}', fs=17, fw=700)
    assert total == DP[4][3] == 3
    return s


def run():
    """逐格填入路徑數，外圍的第 0 列與第 0 行固定為 0。"""
    s = Scene('在範例的 4 × 4 方格上由上而下、由左而右填入路徑數，每一格是上方與左方兩格的和，陷阱與外圍是 0，右下角得到 3')
    vals = [['' if i and j else 0 for j in range(N + 1)] for i in range(N + 1)]
    t = s.table(0, 0, vals, w=66, h=46, gap=17, first=(0, 0), fs=20, headfs=15, rows=list(range(N + 1)), cols=list(range(N + 1)), style='plain')
    s.label((t.x + t.right) / 2, -16, '第 j 行', fs=14, fill=C.MUTED)
    s.label(t.x - 48, (t.y + t.bottom) / 2, '第 i 列', fs=14, fill=C.MUTED, anchor='end')
    eq = s.label((t.x + t.right) / 2, t.bottom + 30, '', fs=17, fw=600)

    def base(i, j):
        """格子平常的樣子。"""
        c = t[i, j]
        if not i or not j:
            c.style('ghost')
            c.r.set(dash='5 4')
            c.t.set(fill=C.MUTED)
        else:
            c.style('wall' if _trap(i, j) else 'plain')
            c.r.set(dash='none')

    for i in range(N + 1):
        for j in range(N + 1):
            base(i, j)
            if _trap(i, j):
                t[i, j].text('*')
    up = {}

    def look(i, j):
        """標出上方與左方兩個來源與目前的格子。"""
        for p in ((i - 1, j), (i, j - 1)):
            c = t[p]
            if _trap(*p):
                c.r.set(stroke=C.V, sw=3.6)
            else:
                c.style('soft')
        up[i, j] = [t.arrow(p, (i, j), inset=0.56, sw=2.4) for p in ((i - 1, j), (i, j - 1))]
        t[i, j].style('on').text('?')

    def put(i, j):
        t[i, j].text(DP[i][j]).style('okfill')
        eq.set(text=f'上方 {DP[i - 1][j]} + 左方 {DP[i][j - 1]} = {DP[i][j]}')
        assert DP[i - 1][j] + DP[i][j - 1] == DP[i][j]

    def clear(i, j):
        for a in up.pop((i, j), []):
            a.hide()
        for p in ((i - 1, j), (i, j - 1), (i, j)):
            base(*p)
        eq.set(text='')

    def one(i, j, cap):
        look(i, j)
        s.phase(800)
        put(i, j)
        s.step(cap)
        clear(i, j)

    def quick(i, j, ms=170):
        if _trap(i, j):
            t[i, j].text(0)
            t[i, j].r.set(stroke=C.V, sw=3.6)
        else:
            t[i, j].style('on').text(DP[i][j])
        s.phase(ms)
        base(i, j)

    s.step('白色是可以走的格子，深色的 * 是陷阱。每一格要填入從左上角走到這一格的路徑數，右下角就是答案。最外圍的虛線格是多加的第 0 列與第 0 行，固定是 0。')
    t[1, 1].text(DP[1][1]).style('okfill')
    s.step('左上角是起點，還沒有移動，這本身就是一條路徑，填 1。')
    base(1, 1)
    one(1, 2, '第 1 列第 2 行：上方是虛線格的 0，左方是 1，相加得到 1。')
    for j in range(3, N + 1):
        quick(1, j)
    s.step('第 1 列剩下的格子，上方都是虛線格的 0，數值與左方相同，全部是 1。')
    one(2, 1, '第 2 列第 1 行：左方是虛線格的 0，上方是 1，相加得到 1。')
    t[2, 2].text(0)
    t[2, 2].r.set(stroke=C.V, sw=3.6)
    s.step('第 2 列第 2 行是陷阱，沒有路徑能走進去，填 0。')
    base(2, 2)
    one(2, 3, '第 2 列第 3 行：上方是 1，左方是陷阱的 0，相加得到 1。陷阱填 0，經過陷阱的路徑就不會被算進來。')
    one(2, 4, '第 2 列第 4 行：上方是 1，左方是 1，相加得到 2，代表有 2 條路徑走到這一格。')
    for i, j in [(3, 1), (3, 2), (3, 3), (3, 4), (4, 1), (4, 2)]:
        quick(i, j, 260)
    s.step('第 3 列的四格，以及第 4 列的前兩格，都用同樣的方式計算，其中兩格是陷阱，填 0。')
    one(4, 3, '第 4 列第 3 行：上方是 2，左方是 1，相加得到 3，就是前一張圖的 3 條路徑。')
    one(4, 4, '右下角：上方是陷阱的 0，左方是 3，相加得到 3，這就是範例的答案。')
    return s
