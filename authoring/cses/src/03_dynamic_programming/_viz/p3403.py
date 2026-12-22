from viz import *

A = [3, 1, 3, 2, 7, 4, 8, 2]
B = [6, 5, 1, 2, 3, 4]
N, M = len(A), len(B)


def _table():
    dp = [[0] * (M + 1) for _ in range(N + 1)]
    for i in range(1, N + 1):
        for j in range(1, M + 1):
            dp[i][j] = dp[i - 1][j - 1] + 1 if A[i - 1] == B[j - 1] else max(dp[i - 1][j], dp[i][j - 1])
    return dp


DP = _table()
assert DP[N][M] == 3


def _back(tie_up=True):
    """從右下角往回走，回傳經過的每一格與配對成功的格子。tie_up=False 時，兩格相等改往左走。"""
    i, j, path, hit = N, M, [(N, M)], []
    while i > 0 and j > 0:
        if A[i - 1] == B[j - 1]:
            hit.append((i, j))
            i, j = i - 1, j - 1
        elif DP[i - 1][j] > DP[i][j - 1] or (tie_up and DP[i - 1][j] == DP[i][j - 1]):
            i -= 1
        else:
            j -= 1
        path.append((i, j))
    return path, hit


PATH, HIT = _back()
ALT, ALT_HIT = _back(False)
assert [A[i - 1] for i, _ in HIT] == [4, 3, 1] and [A[i - 1] for i, _ in ALT_HIT] == [4, 2, 1]


def _pair(s, x1, y1, x2, y2, color=C.G, sw=2.8, **kw):
    return s.line(x1, y1, x2, y2, stroke=color, sw=sw, cap='round', **kw)


def align():
    """兩組最長共同子序列畫成連線，2 與 3 的連線互相交叉。"""
    s = Scene('範例的兩個陣列上下對齊，用線連接共同子序列的元素：1、3、4 的三條線互不交叉；改選 2 時得到 1、2、4，而 2 與 3 的線互相交叉，不能同時選')
    p, size, ya, yb = 64, 44, 26, 152
    a = s.arr(100, ya, A, size=size, gap=p - size, index=False, style='dim', fs=20)
    b = s.arr(36, yb, B, size=size, gap=p - size, index=False, style='dim', fs=20)
    for name, y in (('a', ya), ('b', yb)):
        s.mono(8, y + size / 2, name, fs=18, fw=600, fill=C.INK3)
    for i in range(1, N + 1):
        s.mono(a.cx(i), ya - 14, i, fs=13, fill=C.MUTED)
    for j in range(1, M + 1):
        s.mono(b.cx(j), yb + size + 14, j, fs=13, fill=C.MUTED)
    seq, alt = HIT[::-1], ALT_HIT[::-1]
    for i, j in seq:
        assert A[i - 1] == B[j - 1]
        _pair(s, a.cx(i), ya + size + 3, b.cx(j), yb - 3)
        a[i].style('ok')
        b[j].style('ok')
    (i, j), = set(alt) - set(seq)
    (u, v), = set(seq) - set(alt)
    assert A[i - 1] == B[j - 1] == 2 and A[u - 1] == 3 and (u < i) != (v < j)   # 兩條線交叉
    _pair(s, a.cx(i), ya + size + 3, b.cx(j), yb - 3, C.T, dash='7 5')
    a[i].style('teal')
    b[j].style('teal')
    s.mark((a.cx(u) + b.cx(v)) / 2, (ya + size + yb) / 2, ok=False)
    x = b.cx(M) + 62
    s.line(x, yb + 10, x + 30, yb + 10, stroke=C.G, sw=2.8, cap='round')
    s.label(x + 40, yb + 10, '程式輸出的 1 3 4', fs=14, anchor='start', fill=C.G, fw=600)
    s.line(x, yb + 38, x + 30, yb + 38, stroke=C.T, sw=2.8, dash='7 5', cap='round')
    s.label(x + 40, yb + 38, '3 換成 2，得到 1 2 4', fs=14, anchor='start', fill=C.T, fw=600)
    return s


def cases():
    """最後一個元素相等與不相等時，接著要看哪兩個較短的前綴。"""
    s = Scene('最後一個元素相等時，3 1 3 與 6 5 1 2 3 的兩個 3 互相配對，剩下 3 1 與 6 5 1 2，長度 1 + 1 = 2；不相等時，3 1 3 與 6 5 1 2 3 4 捨棄 3 得到 1，捨棄 4 得到 2，取較大的 2')
    w, xa, xb, xt = 34, 118, 256, 500
    s.label(xa, 0, 'a 的前綴', fs=14, fill=C.MUTED, anchor='start')
    s.label(xb, 0, 'b 的前綴', fs=14, fill=C.MUTED, anchor='start')
    s.label(xt, 0, '長度', fs=14, fill=C.MUTED, anchor='start')

    def row(y, name, i, j, drop_a, drop_b, style, text, best=''):
        s.label(0, y + 17, name, fs=16, anchor='start', fw=700)
        for x, vals, k, drop in ((xa, A, i, drop_a), (xb, B, j, drop_b)):
            for q in range(k):
                s.cell(x + q * (w + 4), y, w, 34, vals[q], style if drop and q == k - 1 else 'soft', 17)
        s.mono(xt, y + 17, text, fs=17, anchor='start', fw=700, fill=C.G if best else C.INK3)
        s.label(xt + tw(text, 17) + 12, y + 17, best, fs=14, anchor='start', fill=C.G, fw=600)

    i, j = 3, 5
    assert A[i - 1] == B[j - 1] and DP[i][j] == DP[i - 1][j - 1] + 1 == 2
    s.label(0, 30, '最後一個元素相等', fs=14, anchor='start', fill=C.MUTED)
    row(46, '3 配對 3', i, j, True, True, 'okfill', f'{DP[i - 1][j - 1]} + 1 = {DP[i][j]}', ' ')
    j = 6
    assert A[i - 1] != B[j - 1] and DP[i - 1][j] == 1 and DP[i][j - 1] == DP[i][j] == 2
    s.line(0, 98, 610, 98, stroke=C.LINE2, sw=1.4, dash='5 5')
    s.label(0, 118, '最後一個元素不相等', fs=14, anchor='start', fill=C.MUTED)
    row(134, '捨棄 3', i, j, True, False, 'dim', str(DP[i - 1][j]))
    row(180, '捨棄 4', i, j, False, True, 'dim', str(DP[i][j - 1]), '較大')
    s.legend(0, 240, [('soft', '還要繼續比較的部分'), ('okfill', '互相配對'), ('dim', '這次捨棄的元素')], fs=14)
    return s


def swap():
    """最後一個元素相等時，任何配對方式都能改成讓這兩個元素互相配對，長度不會變短。"""
    s = Scene('最後兩個元素相等時：左圖兩個 3 都還沒配對，直接加上一條線，長度多 1；右圖 b 的最後一個 2 原本與 a 的第 4 個元素配對，把線移到 a 的最後一個 2，長度不變，也不會與其他線交叉')
    w, p, ya, yb = 32, 40, 62, 168

    def panel(x0, i, j, title, note, old):
        """old 是原本的配對；最後一條線是 a_i 與 b_j。"""
        a = s.arr(x0, ya, A[:i], size=w, gap=p - w, index=False, style='plain', fs=17)
        b = s.arr(x0, yb, B[:j], size=w, gap=p - w, index=False, style='plain', fs=17)
        for u, v in old:
            assert A[u - 1] == B[v - 1]
            moved = v == j
            _pair(s, a.cx(u), ya + w + 3, b.cx(v), yb - 3, C.R if moved else C.LINE2, 2.4, dash='6 5' if moved else None)
        assert A[i - 1] == B[j - 1]
        _pair(s, a.cx(i), ya + w + 3, b.cx(j), yb - 3, C.G, 3.2)
        a[i].style('okfill')
        b[j].style('okfill')
        s.label(x0, 4, title, fs=16, anchor='start', fw=700)
        s.label(x0, 228, note, fs=15, anchor='start', fill=C.G, fw=600)
        return a, b

    a, _ = panel(24, 3, 5, '兩個 3 都還沒有配對', '加上綠線，長度多 1', [(2, 3)])
    s.mono(4, ya + w / 2, 'a', fs=16, fw=600, fill=C.INK3)
    s.mono(4, yb + w / 2, 'b', fs=16, fw=600, fill=C.INK3)
    s.line(258, 0, 258, 236, stroke=C.LINE2, sw=1.4, dash='5 5')
    a, _ = panel(292, 8, 4, 'b 的最後一個 2 已經配對', '紅線移成綠線，長度不變', [(2, 3), (4, 4)])
    a[4].style('bad')
    s.arrow(a.cx(4) + 4, ya - 6, a.cx(8) - 6, ya - 6, stroke=C.G, bend=22, sw=2)
    return s


def _grid(s, filled):
    """表格與兩側的陣列。回傳表格、a 的格子（索引從 1 開始）與 b 的格子。"""
    vals = [[DP[i][j] if filled else '' for j in range(M + 1)] for i in range(N + 1)]
    t = s.table(66, 46, vals, w=44, h=30, gap=18, gapy=18, first=(0, 0), style='dim' if filled else 'ghost', fs=18)
    s.label((t.x + t.right) / 2, -20, 'b 的前 j 個元素', fs=14, fill=C.MUTED)
    s.label(-10, -20, 'a 的前 i 個', fs=14, fill=C.MUTED, anchor='start')
    s.label(t[0, 0].cx, 24, '空', fs=15, fill=C.MUTED)
    s.label(38, t[0, 0].cy, '空', fs=15, fill=C.MUTED)
    a, b = [None], [None]
    for j in range(1, M + 1):
        b.append(s.cell(t[0, j].cx - 15, 10, 30, 28, B[j - 1], 'idle', 16))
        s.mono(t[0, j].cx, 0, j, fs=12, fill=C.FAINT)
    for i in range(1, N + 1):
        a.append(s.cell(23, t[i, 0].cy - 14, 30, 28, A[i - 1], 'idle', 16))
        s.mono(10, t[i, 0].cy, i, fs=12, fill=C.FAINT)
    return t, a, b


def fill():
    """逐列填表：相等時從左上加 1，不相等時取上方與左方的較大值。"""
    s = Scene('逐列填滿最長共同子序列的表格：元素相等時是左上方加 1，不相等時取上方與左方的較大值，右下角得到長度 3')
    t, a, b = _grid(s, False)
    eq = s.label((t.x + t.right) / 2, t.bottom + 28, '', fs=16, fw=600)
    for i in range(N + 1):
        for j in range(M + 1):
            if i == 0 or j == 0:
                t[i, j].text(0).style('plain')
    s.step('第 i 列第 j 行是 a 的前 i 個與 b 的前 j 個元素的最長共同子序列長度。其中一邊取 0 個元素時，共同子序列只能是空的，所以最上面一列與最左邊一行都是 0。')
    held = []

    def clear():
        for c in held:
            c.hide()
        held.clear()
        for i in range(N + 1):
            for j in range(M + 1):
                if t[i, j].st != 'ghost':
                    t[i, j].style('plain')
        for c in a[1:] + b[1:]:
            c.style('idle')
        eq.set(text='')

    def look(i, j, hold=0):
        """第 i 列第 j 行：先標出用到的格子，hold 毫秒之後填入結果。"""
        clear()
        same = A[i - 1] == B[j - 1]
        a[i].style('ok' if same else 'soft')
        b[j].style('ok' if same else 'soft')
        src = [(i - 1, j - 1)] if same else [(i - 1, j), (i, j - 1)]
        for q in src:
            t[q].style('ok' if same else 'soft')
            held.append(t.arrow(q, (i, j), stroke=C.G if same else C.V, inset=0.55, sw=2.2, head=6))
        t[i, j].style('on').text('?')
        up, left, diag = DP[i - 1][j], DP[i][j - 1], DP[i - 1][j - 1]
        if same:
            eq.set(text=f'{A[i - 1]} 與 {B[j - 1]} 相等：左上 {diag} + 1 = {DP[i][j]}', fill=C.G)
        else:
            eq.set(text=f'{A[i - 1]} 與 {B[j - 1]} 不相等：上方 {up}，左方 {left}，取 {DP[i][j]}', fill=C.V)
        if hold:
            s.phase(hold)
        t[i, j].text(DP[i][j]).style('okfill' if same else 'on')

    def quick(cells, ms=90):
        clear()
        for i, j in cells:
            t[i, j].text(DP[i][j]).style('plain')
            s.phase(ms)

    look(1, 1, 900)
    s.phase(500)
    for j in range(2, 5):
        look(1, j)
        s.phase(260)
    s.step('第 1 列：3 與 6、5、1、2 都不相等，每一格取上方與左方的較大值。兩邊都是 0，所以這四格都是 0。')
    look(1, 5, 900)
    s.step('3 與 3 相等，互相配對：左上方的 0 是配對之前的長度，加上這一對變成 1。')
    look(1, 6, 900)
    s.step('3 與 4 不相等：上方是捨棄 3 的長度 0，左方是捨棄 4 的長度 1，取較大的 1。')
    quick([(2, j) for j in range(1, M + 1)] + [(3, j) for j in range(1, 5)])
    look(3, 5, 900)
    s.step('接著算到第 3 列第 5 行，3 與 3 相等。左上方的長度 1 來自前面配對的元素 1，加上 3 與 3 這一對，長度是 2。')
    quick([(3, 6)] + [(i, j) for i in range(4, 8) for j in range(1, M + 1)] + [(8, j) for j in range(1, 4)], 50)
    assert DP[7][3] + 1 == DP[7][4] == DP[8][4] == 2
    look(8, 4, 900)
    s.step('第 8 列第 4 行：2 與 2 相等，左上方的 1 加 1 是 2。上方與左方最多也只比左上方多 1，不會超過 2，所以不必比較。')
    quick([(8, 5), (8, 6)], 300)
    t[N, M].style('okfill')
    eq.set(text=f'最長共同子序列的長度是 {DP[N][M]}', fill=C.G)
    s.step('剩下的格子填完。右下角是整個 a 與整個 b 的最長共同子序列長度，也就是要輸出的 3。')
    return s


def back():
    """從右下角往回走，記錄配對成功的元素。"""
    s = Scene('從右下角往回走：元素相等時記錄並往左上，不相等時往上方與左方較大的一格，依序記錄 4、3、1，反轉後輸出 1 3 4')
    t, a, b = _grid(s, True)
    eq = s.label((t.x + t.right) / 2, t.bottom + 28, '', fs=16, fw=600)
    tray = s.tray(t.x + 92, t.bottom + 58, 3, w=40, h=34)
    name = s.label(t.x + 82, t.bottom + 82, '記錄的順序', fs=14, anchor='end', fill=C.MUTED)
    t[N, M].style('on')
    s.step('表格已經填完，從右下角的 3 出發往回走，走到最上面一列或最左邊一行就停止。途中配對成功的元素依序記錄在下方。')
    state = {(N, M): 'pale'}
    rec = []

    def go(k, wait=900):
        """處理路徑上的第 k 格：標出比較的對象，再畫出往下一格的箭頭。"""
        i, j = PATH[k]
        nxt = PATH[k + 1]
        same = A[i - 1] == B[j - 1]
        for u in range(N + 1):
            for v in range(M + 1):
                t[u, v].style(state.get((u, v), 'dim'))
        for c in a[1:] + b[1:]:
            c.style('idle')
        a[i].style('ok' if same else 'soft')
        b[j].style('ok' if same else 'soft')
        t[i, j].style('on')
        up, left = DP[i - 1][j], DP[i][j - 1]
        if same:
            assert nxt == (i - 1, j - 1)
            t[i, j].style('okfill')
            t[nxt].style('ok')
            state[i, j] = 'okfill'
            eq.set(text=f'{A[i - 1]} 與 {B[j - 1]} 相等：記錄 {A[i - 1]}，往左上走', fill=C.G)
        else:
            assert nxt == ((i - 1, j) if up >= left else (i, j - 1))
            t[i - 1, j].style('soft')
            t[i, j - 1].style('soft')
            state[i, j] = 'pale'
            eq.set(text=f'{A[i - 1]} 與 {B[j - 1]} 不相等：上方 {up}，左方 {left}，往{"上" if up >= left else "左"}走', fill=C.V)
        s.phase(wait)
        t.arrow((i, j), nxt, stroke=C.G if same else C.V, sw=2.6, inset=0.55, head=6)
        if same:
            c = s.cell(t[i, j].x + 2, t[i, j].y - 2, 40, 34, A[i - 1], 'ok', 18)
            s.phase(60)
            c.move(*tray.slot(len(rec)))
            rec.append(c)

    k = 0

    def say(cap, count=1):
        nonlocal k
        for q in range(count):
            if q:
                s.phase(500)
            go(k)
            k += 1
        s.step(cap)

    say('2 與 4、8 與 4 都不相等。兩次都是上方的 3 比左方的 2 大，所以往上走兩格。', 2)
    say('4 與 4 相等，這一格的 3 就是左上方的 2 加上這一對。記錄 4，往左上走。')
    assert all(DP[i - 1][j] == DP[i][j - 1] == 2 for i, j in PATH[3:5])
    say('7 與 3、2 與 3 都不相等，而且兩次的上方與左方都是 2。一樣大時任選一格都可以，程式固定往上走。', 2)
    say('3 與 3 相等，記錄 3，往左上走。')
    say('1 與 2 不相等：左方的 1 比上方的 0 大，往左走。')
    say('1 與 1 相等，記錄 1，往左上走。')
    say('3 與 5 不相等，兩格都是 0，往上走到最上面一列。a 已經沒有元素可以比較，停止。')
    assert k == len(PATH) - 1
    for u in range(N + 1):
        for v in range(M + 1):
            t[u, v].style(state.get((u, v), 'dim'))
    t[PATH[-1]].style('pale')
    for c in a[1:] + b[1:]:
        c.style('idle')
    for i, j in HIT:
        a[i].style('ok')
        b[j].style('ok')
    eq.set(text='', fill=C.G)
    s.phase(400)
    for q, c in enumerate(rec):
        c.move(*tray.slot(len(rec) - 1 - q))
        c.style('okfill')
    name.set(text='反轉之後', fill=C.G)
    out = [A[i - 1] for i, _ in HIT[::-1]]
    assert out == [1, 3, 4]
    eq.set(text='輸出 ' + ' '.join(map(str, out)))
    s.step('記錄的順序 4、3、1 是由後往前，反轉之後輸出 1 3 4。綠色的三格就是互相配對的三對元素。')
    return s
