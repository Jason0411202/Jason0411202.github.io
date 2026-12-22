from viz import *

X = [4, 5, 1, 3]                 # 範例
G = [1, 1, 3, 2]                 # 每次拿較大一端會輸的例子
MINUS = '−'


def _solve(x):
    """dp[l][r]：只剩 x_l 到 x_r 時，輪到的玩家最多能領先幾分。"""
    n = len(x)
    dp = [[None] * n for _ in range(n)]
    for l in range(n - 1, -1, -1):
        dp[l][l] = x[l]
        for r in range(l + 1, n):
            dp[l][r] = max(x[l] - dp[l + 1][r], x[r] - dp[l][r - 1])
    return dp


def _best(x, turn=0):
    """直接試遍所有拿法，回傳 (先手, 後手) 的得分；兩人都讓自己的分數最大。"""
    if not x:
        return (0, 0)
    out = []
    for v, rest in ((x[0], x[1:]), (x[-1], x[:-1])):
        s = list(_best(rest, 1 - turn))
        s[turn] += v
        out.append(tuple(s))
    return max(out, key=lambda s: s[turn])


DP = _solve(X)
N = len(X)
assert _best(X) == (8, 5) and DP[0][N - 1] == 3 and (sum(X) + DP[0][N - 1]) // 2 == 8
assert _best(G)[0] == 4 and _solve(G)[0][3] == 1


def _n(v):
    """負號用數學減號。"""
    return f'{MINUS}{-v}' if v < 0 else str(v)


def _play(x, first=None):
    """依最佳策略玩完一局，first 是強迫先手第一步拿的一端（0 開頭、1 結尾）；差值相同時拿較大的一端。
    回傳每一次的 (玩家, 拿走的位置, 拿之前剩下的範圍)。"""
    dp, l, r, turn, out = _solve(x), 0, len(x) - 1, 0, []
    while l <= r:
        if l == r:
            end = 0
        elif not out and first is not None:
            end = first
        else:
            a, b = x[l] - dp[l + 1][r], x[r] - dp[l][r - 1]
            end = int(b > a or (a == b and x[r] > x[l]))
        i = r if end else l
        out.append((turn, i, l, r))
        l, r, turn = l + (not end), r - end, 1 - turn
    return out


def greedy():
    """1 1 3 2 的兩種開局：先拿較大的 2 只得 3 分，先拿開頭的 1 可得 4 分。"""
    s = Scene('序列 1 1 3 2 的兩局。左圖先手拿走較大的 2，後手接著拿走 3，先手共 3 分、後手 4 分；右圖先手拿走開頭的 1，之後拿到 3，先手共 4 分、後手 3 分')
    size, gap, rowh = 38, 6, 54
    for x0, first, title in ((0, 1, '第一步拿較大的 2'), (356, 0, '第一步拿開頭的 1')):
        moves = _play(G, first)
        got = [[], []]
        s.label(x0 + 46, 0, title, fs=16, fw=700, anchor='start')
        s.label(x0 + 46 + 4 * (size + gap) + 8, 0, '累計得分', fs=14, fill=C.MUTED, anchor='start')
        for q, (turn, i, l, r) in enumerate(moves):
            y = 22 + q * rowh
            got[turn].append(G[i])
            color = C.V if turn == 0 else C.T
            s.label(x0 + 34, y + size / 2, ('先手', '後手')[turn], fs=15, fw=600, fill=color, anchor='end')
            for k, v in enumerate(G):
                if l <= k <= r:
                    s.cell(x0 + 46 + k * (size + gap), y, size, size, v, ('on', 'tealfill')[turn] if k == i else 'plain', 17)
            tot = got[turn]
            s.mono(x0 + 46 + 4 * (size + gap) + 8, y + size / 2, str(tot[0]) if len(tot) == 1 else ' + '.join(map(str, tot)) + f' = {sum(tot)}',
                   fs=16, fw=700, fill=color, anchor='start')
        a, b = map(sum, got)
        assert (a, b) == ((3, 4) if first else (4, 3))
        s.label(x0 + 46, 22 + 4 * rowh + 14, f'先手 {a} 分，後手 {b} 分', fs=17, fw=700, fill=C.G if a > b else C.R, anchor='start')
    return s


def choice():
    """4 5 1 3 的第一步：先手拿走的分數，減去對手之後最多能領先的分數。"""
    s = Scene('先手面對 4 5 1 3 的兩種選擇，用領先的分數表示。拿走 4 之後領先 4 分，對手面對 5 1 3 最多追回 3 分，剩下領先 1 分；拿走 3 之後領先 3 分，對手面對 4 5 1 最多追回 0 分，仍領先 3 分')
    size, gap = 42, 6
    for y, end in ((0, 0), (190, 1)):
        i = N - 1 if end else 0
        l, r = (0, N - 2) if end else (1, N - 1)
        lead = DP[l][r]
        res = X[i] - lead
        good = res == DP[0][N - 1]
        a = s.arr(0, y + 34, X, size=size, gap=gap, first=0, style='teal', index=False, fs=18)
        a[i].style('on')
        s.label(0, y + 14, f'拿走{("開頭", "結尾")[end]}的 {X[i]}', fs=16, fw=700, fill=C.V, anchor='start')
        a.brace(l, r, f'對手面對 {" ".join(map(str, X[l:r + 1]))}', fs=15, color=C.T, dy=2, fw=600)
        ax = s.axis(262, 262 + 5 * 58, y + 96, 0, 5, name='領先的分數')
        s.arrow(ax.at(0), y + 36, ax.at(X[i]), y + 36, stroke=C.V, sw=3, head=9)
        s.label((ax.at(0) + ax.at(X[i])) / 2, y + 20, f'拿到 {X[i]} 分', fs=15, fw=600, fill=C.V)
        if lead:
            s.arrow(ax.at(X[i]), y + 74, ax.at(res), y + 74, stroke=C.T, sw=3, head=9)
            s.label((ax.at(X[i]) + ax.at(res)) / 2, y + 58, f'對手最多追回 {lead} 分', fs=15, fw=600, fill=C.T)
        else:
            s.label(ax.at(X[i]) + 14, y + 66, '對手最多追回 0 分', fs=15, fw=600, fill=C.T, anchor='start')
        s.line(ax.at(res), y + 84 if lead else y + 44, ax.at(res), y + 96, stroke=C.G if good else C.INK3, sw=1.6, dash='4 4')
        ax.dot(res, color=C.G if good else C.INK3, r=7)
        s.label(ax.at(res), y + 136, f'領先 {res} 分' + ('，較大' if good else ''), fs=16, fw=700, fill=C.G if good else C.INK3)
    return s


def _board(s, x=0, y=0, w=60, h=42, gap=22, gapy=18, filled=False):
    """上方是陣列 x，下方是右上三角的表格，第 r 行對齊 x_r。"""
    head = 52
    a = s.arr(x + head, y, X, size=w, gap=gap, h=40, first=0, style='plain', fs=19, index=False)
    for i in range(N):
        s.mono(a.cx(i), y + 60, i, fs=14, fill=C.MUTED)          # 索引離外框遠一點
    t = s.table(x + head, y + 84, [['' for _ in range(N)] for _ in range(N)], w=w, h=h, gap=gap, gapy=gapy, first=0, style='ghost', fs=19)
    s.mono(x + head - 14, y + 20, 'x', fs=17, fill=C.MUTED, anchor='end')
    for l in range(N):
        s.label(x + head - 14 + l * (w + gap), t[l, l].cy, f'l = {l}', fs=14, fill=C.MUTED, anchor='end')
        for r in range(N):
            if l > r:
                t[l, r].hide()
            elif filled:
                t[l, r].text(DP[l][r]).style('idle')
    return a, t


def run():
    """依程式的順序填右上三角的表格，每一格比較拿走開頭與拿走結尾。"""
    s = Scene('範例 4 5 1 3 的區間表格由下往上、由左往右填滿：每一格用正下方與正左方兩格計算拿走開頭與拿走結尾之後領先的分數，右上角的結果是 3')
    a, t = _board(s)
    px = t.right + 46
    val, held = {}, []
    win = a.frame(0, N - 1, pad=6)

    def base():
        for l in range(N):
            for r in range(l, N):
                t[l, r].style('plain' if (l, r) in val else 'ghost')
        for c in a:
            c.style('plain')

    def clear():
        for g in held:
            g.hide()
        held.clear()
        base()

    def line(end, l, r, y):
        """右側的一種選擇：拿走哪一個數字、對手面對什麼、領先幾分。"""
        i, src = (r, (l, r - 1)) if end else (l, (l + 1, r))
        color, st = (C.T, 'teal') if end else (C.O, 'warm')
        rest = X[src[0]:src[1] + 1]
        res = X[i] - DP[src[0]][src[1]]
        a[i].style(st)
        t[src].style(st)
        held.append(t.arrow(src, (l, r), stroke=color, sw=2.6, inset=0.56, op=1))
        held.append(s.label(px, y, f'拿走{("開頭", "結尾")[end]}的 {X[i]}', fs=16, fw=700, fill=color, anchor='start', op=1))
        held.append(s.label(px, y + 24, f'對手面對 {" ".join(map(str, rest))}', fs=15, fill=C.INK3, anchor='start', op=1))
        held.append(s.mono(px, y + 50, f'{X[i]} {MINUS} {_n(DP[src[0]][src[1]])} = {_n(res)}', fs=18, fw=700, fill=color, anchor='start', op=1))
        return res

    def look(l, r):
        clear()
        a.fit(win, l, r)
        t[l, r].style('on')

    def keep(l, r, y0, y1, p, q):
        """兩種選擇都算完，較大的一種打勾並寫進格子。"""
        best = max(p, q)
        assert best == DP[l][r]
        for y, v in ((y0, p), (y1, q)):
            if v == best:
                held.append(s.mark(px + 128, y + 50))
        val[l, r] = best
        t[l, r].text(_n(best))

    y0, y1 = t.y + 8, t.y + 120
    aim = t.frame(0, N - 1, 0, N - 1, dash='6 4')
    s.step('上排是範例的數字。表格第 l 列第 r 行代表只剩紫框中的 x_l 到 x_r，數值是輪到的玩家最多能領先幾分。目標是虛線框的 dp[0][3]。')
    aim.hide()
    a.fit(win, 1, 0)
    for l in range(N - 1, -1, -1):
        val[l, l] = X[l]
        t[l, l].text(X[l]).style('soft')
        a[l].style('soft')
    s.step('只剩一個數字時，只能拿走這個數字，領先的分數就是數字本身。斜邊上的四格依序是 4、5、1、3。')

    l, r = 2, 3
    look(l, r)
    s.phase(700)
    p = line(0, l, r, y0)
    s.step('剩下 1 3，先看拿走開頭的 1。對手面對 3，最多領先 3 分，就是正下方那一格，所以結果是 1 − 3 = −2，落後 2 分。')
    q = line(1, l, r, y1)
    s.phase(900)
    keep(l, r, y0, y1, p, q)
    s.step('再看拿走結尾的 3。對手面對 1，最多領先 1 分，就是正左方那一格，結果是 3 − 1 = 2。兩種選擇取較大的 2。')

    caps = {(1, 2): '往上一列，剩下 5 1。拿走 5 的結果是 5 − 1 = 4，拿走 1 的結果是 1 − 5 = −4，取 4。',
            (1, 3): '剩下 5 1 3。拿走 5 之後，對手面對 1 3 最多領先 2 分；拿走 3 之後，對手面對 5 1 最多領先 4 分。取較大的 5 − 2 = 3。',
            (0, 1): '最上面一列，剩下 4 5。拿走 4 的結果是 4 − 5 = −1，拿走 5 的結果是 5 − 4 = 1，取 1。',
            (0, 2): '剩下 4 5 1。拿走 4 的結果是 4 − 4 = 0，拿走 1 的結果是 1 − 1 = 0，兩種選擇一樣，填入 0。'}
    for (l, r), cap in caps.items():
        look(l, r)
        s.phase(500)
        p, q = line(0, l, r, y0), line(1, l, r, y1)
        s.phase(1000)
        keep(l, r, y0, y1, p, q)
        s.step(cap)

    l, r = 0, N - 1
    look(l, r)
    s.phase(500)
    p = line(0, l, r, y0)
    assert p == 1
    s.step('最後是完整的 4 5 1 3。拿走開頭的 4，對手面對 5 1 3，最多領先 3 分，結果是 4 − 3 = 1。')
    q = line(1, l, r, y1)
    assert q == 3
    s.phase(900)
    keep(l, r, y0, y1, p, q)
    s.phase(400)
    t[l, r].style('okfill')
    s.step('拿走結尾的 3，對手面對 4 5 1，最多領先 0 分，結果是 3 − 0 = 3。較大的是 3，所以先手最多領先 3 分。')
    assert val == {(l, r): DP[l][r] for l in range(N) for r in range(l, N)}
    return s


def diff():
    """由總和與分數差還原先手的分數：B 補上 3 之後與 A 一樣長。"""
    s = Scene('先手 A 拿到 3 與 5 共 8 分，後手 B 拿到 4 與 1 共 5 分；B 補上相差的 3 之後與 A 等長，兩條合計 13 + 3 = 16，所以 A 是 8')
    got = [[], []]
    for turn, i, *_ in _play(X):
        got[turn].append(X[i])
    A, B = map(sum, got)
    assert (A, B) == (8, 5) and A + B == sum(X) == 13 and A - B == DP[0][N - 1] == 3
    u, h, x0 = 44, 42, 74
    for y, name, parts, st, color in ((0, '先手 A', got[0], 'soft', C.V), (64, '後手 B', got[1], 'teal', C.T)):
        s.label(x0 - 14, y + h / 2, name, fs=16, fw=700, fill=color, anchor='end')
        x = x0
        for v in parts:
            s.cell(x, y, v * u - 3, h, v, st, 19)
            x += v * u
    f = s.cell(x0 + B * u, 64, (A - B) * u - 3, h, '', 'warm', 19)
    s.label(f.cx, f.cy, f'補上 {A - B}', fs=17, fw=700, fill=C.O)
    s.line(x0 + A * u - 1, -12, x0 + A * u - 1, 64 + h + 12, stroke=C.G, sw=2.2, dash='6 5')
    s.label(x0 + A * u + 16, h / 2, f'A = {A}', fs=18, fw=700, fill=C.G, anchor='start')
    s.label(x0 + A * u + 16, 64 + h / 2, f'B + {A - B} = {A}', fs=17, fw=600, fill=C.INK3, anchor='start')
    y = 64 + h + 44
    s.label(x0 + A * u / 2, y, f'兩條合計：{A + B} + {A - B} = {2 * A}，一條是 {2 * A} ÷ 2 = {A}', fs=17, fw=600)
    return s


def roll():
    """一維陣列原地更新：每一格是表格同一行目前算到的最上面一格。"""
    s = Scene('一維陣列 dp 在原地更新的過程：每一格保存表格同一行目前算到的最上面一格，l 由 3 到 0，最後 dp[3] 等於表格右上角的 3')
    a, t = _board(s, filled=True)
    row = s.arr(t.x, t.bottom + 46, [''] * N, size=60, gap=22, h=42, first=0, style='ghost', fs=19)
    s.mono(t.x - 14, t.bottom + 67, 'dp', fs=17, fw=700, fill=C.INK, anchor='end')
    px = t.right + 46
    top = {}                       # 每一行目前算到的最上面一列
    held = []
    now = s.label(px, t.y + 8, '', fs=17, fw=700, fill=C.V, anchor='start', op=1)

    def paint(l):
        for g in held:
            g.hide()
        held.clear()
        for c in a:
            c.style('plain')
        for i in range(N):
            for r in range(i, N):
                t[i, r].style('idle')
        for r, i in top.items():
            st = 'teal' if i == l else 'warm'
            t[i, r].style(st)
            row[r].text(_n(DP[i][r])).style(st)

    def write(l, r):
        top[r] = l
        paint(l)

    # l = 3、2、1 各一步
    write(3, 3)
    now.set(text='l = 3')
    s.step('上方是前一個動畫算好的表格，程式實際只保存最下方的一維陣列 dp。l = 3 時只算了一格，dp[3] 是 3。')
    for l, cap in ((2, 'l = 2：dp[2] 填入 1，dp[3] 由 3 改成 2。陣列的每一格，就是表格同一行目前算到的最上面一格。'),
                   (1, 'l = 1：填入 5，另外兩格改成 4 與 3。陣列的內容 5、4、3 就是表格的第 1 列。')):
        now.set(text=f'l = {l}')
        for r in range(l, N):
            write(l, r)
            if r < N - 1:
                s.phase(620)
        assert [DP[l][r] for r in range(l, N)] == ([1, 2] if l == 2 else [5, 4, 3])
        s.step(cap)
    # l = 0 逐格說明
    now.set(text='l = 0')
    write(0, 0)
    s.step('l = 0：先填入 dp[0] = 4。青色是已經更新的第 0 列，橙色仍是第 1 列的舊值。')
    caps = {1: 'r = 1：下方的 5 是 dp[1] 的舊值，左方的 4 是 dp[0] 的新值。較大的是 5 − 4 = 1，覆蓋 dp[1]。',
            2: 'r = 2：下方的 4 是 dp[2] 的舊值，左方的 1 是 dp[1] 剛寫入的新值。4 − 4 與 1 − 1 都是 0，覆蓋 dp[2]。',
            3: 'r = 3：下方的 3 是舊值，左方的 0 是新值。較大的是 3 − 0 = 3。更新結束，dp[3] 就是表格右上角的答案。'}
    for r, cap in caps.items():
        l = 0
        old, new = DP[1][r], DP[0][r - 1]
        paint(l)
        now.set(text=f'l = 0、r = {r}')
        a[l].style('warm')
        a[r].style('teal')
        t[l, r].style('on')
        held.append(t.arrow((1, r), (0, r), stroke=C.O, sw=2.6, inset=0.56, op=1))
        held.append(t.arrow((0, r - 1), (0, r), stroke=C.T, sw=2.6, inset=0.56, op=1))
        for y, color, name, v, w in ((t.y + 44, C.O, f'舊的 dp[{r}]', X[l], old), (t.y + 104, C.T, f'新的 dp[{r - 1}]', X[r], new)):
            held.append(s.label(px, y, f'減去{name}', fs=15, fw=600, fill=color, anchor='start', op=1))
            held.append(s.mono(px, y + 25, f'{v} {MINUS} {_n(w)} = {_n(v - w)}', fs=18, fw=700, fill=color, anchor='start', op=1))
        assert max(X[l] - old, X[r] - new) == DP[l][r]
        s.phase(1300)
        top[r] = l
        row[r].text(_n(DP[l][r])).style('on')
        if r == N - 1:
            s.phase(600)
            row[r].style('okfill')
            t[l, r].style('okfill')
        s.step(cap)
    return s
