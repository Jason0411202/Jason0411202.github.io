"""1112 Required Substring：狀態是結尾已經匹配 p 的前幾個字元，失配時照 pi 退回，再以 DP 計算每個狀態的字串個數。"""
from viz import C, Scene

N, P, WANT = 6, 'ABCDB', 52


def _auto(p):
    """AC 程式的前綴函數與 KMP 自動機。"""
    m = len(p)
    pi = [0] * m
    for i in range(1, m):
        j = pi[i - 1]
        while j > 0 and p[i] != p[j]:
            j = pi[j - 1]
        if p[i] == p[j]:
            j += 1
        pi[i] = j
    nxt = [[0] * 26 for _ in range(m + 1)]
    for j in range(m + 1):
        for c in range(26):
            if j == m:
                nxt[j][c] = m
            elif ord(p[j]) - 65 == c:
                nxt[j][c] = j + 1
            elif j == 0:
                nxt[j][c] = 0
            else:
                nxt[j][c] = nxt[pi[j - 1]][c]
    return pi, nxt


def _state(s, p):
    """由定義求狀態，用來核對自動機。"""
    return len(p) if p in s else max(k for k in range(len(p)) if s.endswith(p[:k]))


def _overlap(s, x, y, tail, p, k, size, gap, style='ok'):
    """把 p 畫在字串 tail 下方，讓 p 的前 k 個字元對齊 tail 的結尾。"""
    row = s.arr(x + (len(tail) - k) * (size + gap), y, list(p), first=0, size=size, gap=gap, index=False, fs=18, name='p')
    row.style(0, k - 1, style)
    return row


def state():
    """狀態是最長的重疊，較短的重疊由 p 自己就能推得。"""
    tail, p = 'CAABAA', 'AABAAC'
    fits = [k for k in range(len(p), 0, -1) if tail.endswith(p[:k])]
    assert fits == [5, 2, 1] and _state(tail, p) == 5 and _auto(p)[0][4] == 2 and _auto(p)[0][1] == 1
    s = Scene('目前的字串 CAABAA 與 p = AABAAC 的重疊有 5、2、1 三種長度，狀態取最長的 5')
    size, gap, x = 40, 4, 40
    d = size + gap
    top = s.arr(x, 14, list(tail), first=0, size=size, gap=gap, name='s', fs=18, index=False)
    top[0].style('dim')
    y = 84
    notes = {5: '長度 5，最長，狀態 j = 5', 2: '長度 2：AABAA 的頭尾都是 AA', 1: '長度 1：AABAA 的頭尾都是 A'}
    for k in fits:
        _overlap(s, x, y, tail, p, k, size, gap, 'on' if k == 5 else 'pale')
        s.label(x + 11 * d + 8, y + size / 2, notes[k], fs=14, fill=C.V if k == 5 else C.INK3, anchor='start', fw=600 if k == 5 else None)
        y += size + 14
    edge = x + len(tail) * d - gap / 2
    s.line(edge, 4, edge, y - 4, stroke=C.LINE2, sw=1.6, dash='5 5')
    return s


def fallback():
    """失配時退回較短的重疊；狀態 5 的整列幾乎都抄自狀態 2。"""
    tail, p, j = 'CAABAA', 'AABAAC', 5
    pi, nxt = _auto(p)
    assert pi == [0, 1, 0, 1, 2, 0] and _state(tail, p) == j
    for c in 'ABCD':
        assert nxt[j][ord(c) - 65] == _state(tail + c, p)
    letters = ['A', 'B', 'C', '其他']
    col = {'A': 0, 'B': 1, 'C': 2, '其他': 3}
    val = lambda q, c: nxt[q][3 if c == '其他' else ord(c) - 65]
    s = Scene('自訂例子 p = AABAAC：狀態 5 接上 C 前進到 6，接上 B 退回狀態 2 再前進到 3，接上 A 退兩次到狀態 2，其他字母退到 0')
    size, gap, x, y = 34, 3, 34, 44
    d, n = size + gap, len(tail)
    top = s.arr(x, y, list(tail) + [''], first=0, size=size, gap=gap, name='s', fs=17, index=False)
    top[0].style('dim')
    s.label(top.cx(n), y - 22, '接上', fs=13, fill=C.V, fw=600)
    g = s.g(x + (n - j) * d, y + 62)
    low = g.arr(0, 0, list(p), first=0, size=size, gap=gap, name='p', index=False, fs=17)
    g.mono(-12, size + 16, 'pi', fs=14, fill=C.MUTED, anchor='end')
    num = [g.mono(low.cx(i), size + 16, v, fs=15, fill=C.INK3, fw=600) for i, v in enumerate(pi)]
    var = s.var(x + 112, y + 146, '狀態 j', j, w=44, namew=70)
    s.label(622, y - 34, '接上某個字母之後的狀態 nxt', fs=13, fill=C.MUTED)
    t = s.table(506, y - 16, [[val(q, c) for c in letters] for q in range(5)] + [[''] * 4], w=40, h=26, gap=4, first=0,
                rows=[f'j = {q}' for q in range(6)], cols=letters, fs=15, headfs=13)

    def show(k, ch='', kind='idle', hot=None):
        """p 的前 k 個字元對齊字串的結尾，接上 ch 並與 p[k] 比較。"""
        g.move(x + (n - k) * d)
        for i in range(n):
            top[i].style('ok' if i >= n - k else 'dim')
        top[n].text(ch).style(kind)
        for i, c in enumerate(low):
            c.style('ok' if i < k else 'plain')
        low[k].style(kind if ch else 'plain')
        for i, w in enumerate(num):
            w.set(fill=C.O if i == hot else C.INK3)

    def fill(c, style='warm'):
        t[5, col[c]].text(val(5, c)).style(style)

    done = []

    def base():
        for q in range(6):
            for c in range(4):
                t[q, c].style('pale' if q == 5 and c in done else 'idle')

    show(5)
    base()
    s.step('自訂例子 p = AABAAC。字串 s 的結尾 AABAA 等於 p 的前 5 個字元，狀態 j = 5。右側的 `nxt` 已經算好第 0 到第 4 列，接著填第 5 列。')
    show(5, 'C', 'ok')
    fill('C')
    var.set(6, 'ok')
    s.step('接上 C：與 p[5] 相同，匹配的長度增加到 6，p 完整出現。第 5 列的 C 填 6。')
    done.append(col['C'])
    base()
    var.set(5, 'soft')
    show(5, 'B', 'bad', 4)
    s.step('接上 B：與 p[5] = C 不同。橙色的 `pi[4]` = 2，表示 AABAA 的頭尾還有長度 2 的重疊 AA，所以退回狀態 2。')
    var.set(2, 'soft')
    show(2, 'B', 'on')
    s.phase(700)
    show(2, 'B', 'ok')
    var.set(3, 'ok')
    fill('B')
    s.step('p 往右滑，前 2 個字元 AA 對齊 s 的結尾。p[2] = B 與接上的 B 相同，狀態變成 3，第 5 列的 B 填 3。')
    t[2, col['B']].style('teal')
    s.step('上一步比較的，就是「狀態 2 接上 B」。這個結果在第 2 列早已算好，也是 3，所以不必真的比較，直接抄第 2 列。')
    done.append(col['B'])
    base()
    var.set(5, 'soft')
    show(5, 'A', 'bad', 4)
    s.phase(800)
    var.set(2, 'soft')
    show(2, 'A', 'bad', 1)
    s.step('接上 A：與 p[5] = C 不同，退回狀態 2；與 p[2] = B 也不同，AA 的頭尾還有長度 `pi[1]` = 1 的重疊 A，再退回狀態 1。')
    var.set(1, 'soft')
    show(1, 'A', 'on')
    s.phase(700)
    show(1, 'A', 'ok')
    var.set(2, 'ok')
    t[2, col['A']].style('teal')
    fill('A')
    assert val(5, 'A') == val(2, 'A') == val(1, 'A') == 2
    s.step('p[1] = A 相同，狀態變成 2。雖然退了兩次，第 2 列的 A 早已是退完之後的結果 2，所以同樣直接抄。')
    done.append(col['A'])
    base()
    for c in 'DE':
        assert val(5, '其他') == nxt[5][ord(c) - 65] == 0
    var.set(5, 'soft')
    show(5, 'D', 'bad', 4)
    s.phase(600)
    var.set(2, 'soft')
    show(2, 'D', 'bad', 1)
    s.phase(600)
    var.set(1, 'soft')
    show(1, 'D', 'bad', 0)
    s.phase(600)
    var.set(0, 'soft')
    show(0, 'D', 'bad')
    fill('其他')
    for c in range(4):
        if c != col['C']:
            t[2, c].style('teal')
            t[5, c].style('warm')
            assert t[2, c] is not t[5, c] and val(5, letters[c]) == val(2, letters[c])
    s.step('接上其他字母，例如 D：依序退到狀態 2、1、0，與 p[0] = A 仍然不同，結果是 0。第 5 列除了相符的 C，其餘三格都與第 2 列相同。')
    return s


def _collect(xs, dst, y1, ym, off=0):
    """把 xs 各處匯集到 dst 的線：先走到水平線 ym，再回到 y1，尾端是箭頭。"""
    k = 1 if ym > y1 else -1
    d = ' '.join(f'M{a + off} {y1} V{ym}' for a in xs)
    t, e = dst - off, y1 + 2 * k
    return d + f' M{max(xs) + off} {ym} H{t} V{e} M{t - 5} {e + 8 * k} L{t} {e} L{t + 5} {e + 8 * k}'


def automaton():
    """範例 ABCDB 的自動機：往右是相符，上方退回狀態 1，下方退回狀態 0。"""
    pi, nxt = _auto(P)
    m = len(P)
    assert pi == [0] * m
    for j in range(m):
        for c in range(26):
            assert nxt[j][c] == (j + 1 if chr(65 + c) == P[j] else 1 if c == 0 else 0)
    assert nxt[m] == [m] * 26
    s = Scene('範例 ABCDB 的自動機：每個狀態接上下一個字母就往右前進，接上 A 退回狀態 1，接上其他字母退回狀態 0，狀態 5 接上任何字母都不變')
    x, y, w, h, dx = 16, 80, 72, 50, 122
    mid = [x + j * dx + w / 2 for j in range(m + 1)]
    for j in range(m + 1):
        c = s.cell(x + j * dx, y, w, h, '', 'okfill' if j == m else 'pale', rx=9)
        ink = C.WHITE if j == m else None
        c.g.mono(w / 2, 17, j, fs=18, fw=700, fill=ink or C.V)
        c.g.label(w / 2, 37, P[:j] or '空字串', fs=13, fill=ink or C.INK3, mono=j > 0)
        if j < m:
            s.arrow(x + j * dx + w + 4, y + h / 2, x + (j + 1) * dx - 4, y + h / 2, stroke=C.V, sw=2.4, head=8)
            s.mono(x + j * dx + w + (dx - w) / 2, y + h / 2 - 14, P[j], fs=16, fw=700, fill=C.V)
    s.path(_collect(mid[1:m], mid[1], y - 3, y - 34, 12), stroke=C.T, sw=2, cap='round', join='round')
    s.label((mid[1] + mid[4]) / 2, y - 48, '失配時接上 A，退回狀態 1', fs=14, fill=C.T, fw=600)
    s.path(_collect(mid[:m], mid[0], y + h + 3, y + h + 38, 12), stroke=C.MUTED, sw=2, cap='round', join='round')
    for j in range(m):
        s.label(mid[j] + 19, y + h + 21, f'{25 if j == 0 else 24} 種', fs=13, fill=C.INK3, anchor='start')
    s.label((mid[0] + mid[4]) / 2, y + h + 53, '接上其他字母，退回狀態 0', fs=14, fill=C.INK3, fw=600)
    s.path(_collect([mid[m]], mid[m], y - 3, y - 34, 12), stroke=C.G, sw=2, cap='round', join='round')
    s.label(mid[m], y - 48, '26 種都留下', fs=14, fill=C.G, fw=600)
    return s


def run():
    """範例的 DP：每多一個字元，數量往右移一格，失配的部分回到狀態 1 或 0。"""
    _, nxt = _auto(P)
    m = len(P)
    s = Scene('範例 n = 6、p = ABCDB 的 DP，長度 6 的最後一列是 296559121、11881375、456976、17576、676、52，答案是狀態 5 的 52')
    widths, gapx, x, y, h, pitch = [104, 98, 84, 76, 68, 68], 22, 66, 66, 28, 54
    xs = [x + sum(widths[:j]) + j * gapx for j in range(m + 1)]
    for kx, color, note in ((x, C.V, '接上 p 的下一個字母，往右一格'), (x + 246, C.T, '失配時接上 A，退回狀態 1'), (x + 456, C.MUTED, '其他字母，退回狀態 0')):
        s.arrow(kx, 6, kx + 20, 6, stroke=color, sw=2.2, head=6)
        s.label(kx + 28, 6, note, fs=13, fill=C.INK3, anchor='start')
    s.label(x - 14, 32, '狀態 j', fs=13, fill=C.MUTED, anchor='end')
    s.label(x - 14, 50, '匹配', fs=13, fill=C.MUTED, anchor='end')
    for j in range(m + 1):
        cx = xs[j] + widths[j] / 2
        s.mono(cx, 32, j, fs=15, fw=700, fill=C.G if j == m else C.V)
        s.label(cx, 50, P[:j] or '空字串', fs=13, fill=C.MUTED, mono=j > 0)
    cell = [[s.cell(xs[j], y + i * pitch, widths[j], h, '', 'plain', 15, 5) for j in range(m + 1)] for i in range(N + 1)]
    name = [s.label(x - 14, y + i * pitch + h / 2, f'長度 {i}', fs=13, fill=C.MUTED, anchor='end') for i in range(N + 1)]
    rows = [[1] + [0] * m]
    for _ in range(N):
        nd = [0] * (m + 1)
        for j in range(m + 1):
            for c in range(26):
                nd[nxt[j][c]] += rows[-1][j]
        rows.append(nd)
    for i, r in enumerate(rows):
        assert sum(r) == 26 ** i
        if i:
            q = rows[i - 1]
            assert r[0] == 25 * q[0] + 24 * sum(q[1:5]) and r[1] == sum(q[:5]) and r[2:5] == q[1:4] and r[5] == q[4] + 26 * q[5]
    assert rows[N] == [296559121, 11881375, 456976, 17576, 676, WANT]
    fwd = [s.arrow(0, 0, 1, 1, stroke=C.V, sw=2, head=7, op=1).hide() for _ in range(m)]
    keep = s.arrow(0, 0, 0, 1, stroke=C.G, sw=2.4, head=7, op=1).hide()
    bus = {k: s.path('M0 0', stroke=c, sw=2, cap='round', join='round', op=1).hide() for k, c in (('A', C.T), ('o', C.MUTED))}
    mid = lambda j: xs[j] + widths[j] / 2

    def put(i, j, style, v=None):
        v = rows[i][j] if v is None else v
        cell[i][j].text(v).style(style if v else 'dim')

    def clear(i):
        """長度 i 之前的列回到一般顏色，準備計算長度 i。"""
        for k in range(i):
            for j in range(m + 1):
                cell[k][j].style('dim' if not rows[k][j] else 'soft' if k == i - 1 else 'idle')
        for a in fwd + [keep] + list(bus.values()):
            a.hide()
        for k, t in enumerate(name):
            t.set(fill=C.V if k == i else C.MUTED)

    def forward(i, only=None):
        """紫色箭頭：狀態 j 接上 p[j]，往右一格。"""
        y1, y2 = y + (i - 1) * pitch + h + 3, y + i * pitch - 3
        for j in range(m):
            if rows[i - 1][j] and (only is None or j in only):
                fwd[j].to(mid(j) + 8, y1, mid(j + 1) - 8, y2).show()

    def collect(i, k, src, dst):
        """把上一列 src 各狀態匯集到長度 i 的狀態 dst。"""
        y1, y2 = y + (i - 1) * pitch + h + 2, y + i * pitch - 3
        ym, t = y1 + 9, mid(dst)
        d = ' '.join(f'M{mid(j)} {y1} V{ym}' for j in src)
        bus[k].set(d=d + f' M{mid(max(src))} {ym} H{t} V{y2} M{t - 4.5} {y2 - 7} L{t} {y2} L{t + 4.5} {y2 - 7}').show()

    for j in range(m + 1):
        put(0, j, 'warm')
    s.step('每一行是一個狀態，下方寫著已經匹配的部分；每一列是一個長度。長度 0 只有空字串，處於狀態 0，所以 `dp[0]` = 1，其餘是 0。')

    clear(1)
    forward(1)
    for j in range(m + 1):
        put(1, j, 'warm')
    s.step('加上第 1 個字元：接上 A 進入狀態 1，只有 1 種；接上其他 25 種字母都留在狀態 0。所以長度 1 是 25 與 1。')

    clear(2)
    forward(2)
    for j in (1, 2):
        put(2, j, 'warm', rows[1][j - 1])
    s.step('加上第 2 個字元，先看接上 p 的下一個字母：狀態 0 的 25 個接上 A，進入狀態 1；狀態 1 的 1 個接上 B，進入狀態 2。')
    for a in fwd:
        a.hide()
    collect(2, 'A', [1], 1)
    put(2, 2, 'pale')
    put(2, 1, 'warm')
    s.step('再看失配時接上 A：狀態 1 的 1 個字串 A 接上 A，得到 AA，結尾仍匹配 1 個字元。狀態 1 變成 25 + 1 = 26。')
    bus['A'].hide()
    collect(2, 'o', [0, 1], 0)
    put(2, 1, 'pale')
    for j in (0, 3, 4, 5):
        put(2, j, 'warm')
    s.step('最後是其他字母，都退回狀態 0：狀態 0 的 25 個各有 25 種，狀態 1 的 1 個有 24 種，25·25 + 1·24 = 649。')

    text = {
        3: '長度 3 照同樣的方法。狀態 1 是 649 + 26 + 1 = 676，也就是上一列狀態 0 到 4 的總和；狀態 0 是 649·25 + (26 + 1)·24 = 16873。',
        4: '長度 4：上一列的 676、26、1 各往右移一格，狀態 1 是上一列的總和 16873 + 676 + 26 + 1 = 17576。',
        5: '長度 5：狀態 4 的 1 個字串 ABCD 接上 B，p 第一次完整出現，狀態 5 變成 1。',
    }
    for i in (3, 4, 5):
        clear(i)
        forward(i)
        for j in range(1, m + 1):
            put(i, j, 'warm', rows[i - 1][j - 1])
        s.phase(800)
        for a in fwd:
            a.hide()
        collect(i, 'A', [j for j in range(1, 5) if rows[i - 1][j]], 1)
        put(i, 1, 'warm')
        s.phase(700)
        bus['A'].hide()
        collect(i, 'o', [j for j in range(5) if rows[i - 1][j]], 0)
        put(i, 0, 'warm')
        s.phase(700)
        bus['o'].hide()
        forward(i)
        for j in range(m + 1):
            put(i, j, 'warm')
        s.step(text[i])

    clear(6)
    forward(6, [4])
    put(6, 5, 'warm', rows[5][4])
    s.step('長度 6 先看狀態 5。狀態 4 的 26 個字串都以 ABCD 結尾，各自接上 B 之後 p 完整出現，進入狀態 5，共 26 個。')
    fwd[4].hide()
    keep.to(mid(5), y + 5 * pitch + h + 3, mid(5), y + 6 * pitch - 3).show()
    put(6, 5, 'warm')
    s.step('上一列狀態 5 的 1 個字串是 ABCDB。p 已經出現，接上 26 種字母都留在狀態 5，再加 26 個，所以是 26 + 26 = 52。')
    keep.hide()
    forward(6, [0, 1, 2, 3])
    for j in range(5):
        put(6, j, 'pale')
    put(6, 5, 'okfill')
    s.step('其餘狀態照同樣的方法算出。n = 6 個字元都決定之後，狀態 5 的 `dp[5]` = 52 就是答案，與範例輸出相同。')
    return s


def count():
    """直接計數：ABCDB 從第 1 或第 2 個字元開始，不會同時成立。"""
    s = Scene('長度 6 的字串中，ABCDB 從第 1 個字元或第 2 個字元開始，各有 26 種；兩者同時成立時第 2 個字元必須同時是 B 與 A，不可能')
    size, gap, x = 44, 6, 150
    a = s.arr(x, 0, list(P) + ['x'], first=1, size=size, gap=gap, fs=19, index=False)
    b = s.arr(x, size + 14, ['x'] + list(P), first=1, size=size, gap=gap, fs=19)
    for arr, k in ((a, 6), (b, 1)):
        for i in range(1, 7):
            arr[i].style('pale')
        arr[k].style('warm')
        arr[2].style('bad')
    s.label(x - 16, a[1].cy, '從第 1 個字元開始', fs=14, fill=C.INK3, anchor='end')
    s.label(x - 16, b[1].cy, '從第 2 個字元開始', fs=14, fill=C.INK3, anchor='end')
    for arr in (a, b):
        s.label(x + 6 * (size + gap) + 12, arr[1].cy, 'x 有 26 種', fs=14, fill=C.O, anchor='start', fw=600)
    assert 26 + 26 == WANT and P[1] != P[0]
    return s
