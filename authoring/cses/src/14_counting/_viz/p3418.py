"""3418 Border Subgrid Count II：固定上下兩列後，每一行分成中斷、只能經過、可用三種，再數同一個區段內的配對。"""
from viz import C, Scene

GRID = ['ABBBC', 'ABABC', 'ABBBC', 'ABBBC', 'CCCCC']
N, ABC = len(GRID), 'ABC'
IDX = [str(i) for i in range(N)]


def _border(g, r1, r2, c1, c2):
    """外框全部是同一個字母時回傳那個字母，否則回傳 None。"""
    s = {g[r][c] for r in range(r1, r2 + 1) for c in range(c1, c2 + 1) if r in (r1, r2) or c in (c1, c2)}
    return s.pop() if len(s) == 1 else None


def _solve(g):
    """與 AC 程式相同。回傳 downLen、每一對 (r1, r2) 的個數，以及每一行的 (種類, cur, counter, 加進答案的數)。"""
    n = len(g)
    down = [[1] * n for _ in range(n)]
    for i in range(n - 2, -1, -1):
        for j in range(n):
            if g[i + 1][j] == g[i][j]:
                down[i][j] = down[i + 1][j] + 1
    count, logs = {}, {}
    for r1 in range(n):
        for r2 in range(r1, n):
            cur, counter, got, log = '.', 0, dict.fromkeys(ABC, 0), []
            for c in range(n):
                x = g[r1][c]
                add = 0
                if g[r2][c] != x:
                    cur, kind = '.', 'cut'
                else:
                    if x != cur:
                        cur, counter = x, 0
                    kind = 'pass'
                    if down[r1][c] >= r2 - r1 + 1:
                        kind, counter = 'use', counter + 1
                        got[x] += counter
                        add = counter
                same = {g[r][c] for r in range(r1, r2 + 1)}
                assert (kind == 'use') == (len(same) == 1) and add == sum(_border(g, r1, r2, a, c) == x for a in range(c + 1))
                log.append((kind, cur, counter, add))
            count[r1, r2], logs[r1, r2] = got, log
    return down, count, logs


DOWN, COUNT, LOGS = _solve(GRID)
HEIGHT = [[sum(v[x] for (a, b), v in COUNT.items() if b - a + 1 == h) for x in ABC] for h in range(1, N + 1)]
TOTAL = [sum(r[k] for r in HEIGHT) for k in range(3)]
assert HEIGHT == [[5, 20, 19], [3, 10, 4], [2, 5, 3], [1, 3, 2], [0, 0, 1]] and TOTAL == [11, 38, 29]


def _paint(cells, kind):
    """三種行的樣式：可用是紫底，只能經過是白底紫框，中斷是灰色。"""
    for q in cells:
        q.style({'use': 'soft', 'pass': 'plain', 'cut': 'dim', None: 'idle'}[kind])
        if kind == 'pass':
            q.r.set(stroke=C.V, sw=1.6)


def twoparts():
    """範例的三個長方形：上下兩邊與左右兩邊分開檢查。"""
    s = Scene('範例的三個長方形分開檢查上下兩邊與左右兩邊：第 0 到 2 列、第 1 到 3 行兩組都成立；第 0 到 1 列、第 1 到 3 行的下邊有 A；第 0 到 2 列、第 1 到 2 行的右邊有 A')
    z = 32
    X = lambda k: 128 + k * 196
    Y = (58, 184)
    for y, name, color in zip(Y, ('上下兩邊', '左右兩邊'), (C.V, C.T)):
        s.label(0, y + 1.5 * z, name, fs=16, fill=color, anchor='start', fw=700)
    s.label(0, 314, '合法', fs=16, fill=C.INK, anchor='start', fw=700)
    for k, (r1, r2, c1, c2) in enumerate(((0, 2, 1, 3), (0, 1, 1, 3), (0, 2, 1, 2))):
        m = X(k) + 1.5 * z
        s.label(m, 6, f'第 {r1} 到 {r2} 列', fs=15, fill=C.INK3, fw=700)
        s.label(m, 26, f'第 {c1} 到 {c2} 行', fs=15, fill=C.INK3, fw=700)
        goods = []
        for part, y in enumerate(Y):
            good = True
            x0 = m - (c2 - c1 + 1) * z / 2
            y0 = y + (2 - (r2 - r1)) * z / 2
            for c in range(c1, c2 + 1):
                s.mono(x0 + (c - c1) * z + z / 2, y0 - 9, c, fs=13, fill=C.MUTED)
            for r in range(r1, r2 + 1):
                s.mono(x0 - 11, y0 + (r - r1) * z + z / 2, r, fs=13, fill=C.MUTED)
                for c in range(c1, c2 + 1):
                    q = s.cell(x0 + (c - c1) * z, y0 + (r - r1) * z, z, z, GRID[r][c], 'plain', fs=16, rx=0)
                    if (r in (r1, r2)) if part == 0 else (c in (c1, c2)):
                        same = GRID[r][c] == 'B'
                        good = good and same
                        q.style(('soft' if part == 0 else 'teal') if same else 'badfill')
                    else:
                        q.t.set(fill=C.FAINT)
            s.mark(X(k) + 3 * z + 26, y + 1.5 * z, good, r=11)
            goods.append(good)
        assert all(goods) == (_border(GRID, r1, r2, c1, c2) == 'B') and goods == [[True, True], [False, True], [True, False]][k]
        s.mark(m, 314, all(goods), r=13)
    s.line(0, 292, X(2) + 3 * z + 38, 292, stroke=C.LINE2, sw=1.6)
    return s


def kinds():
    """三種行的差別，都取自範例。"""
    s = Scene('範例的三種行：第 2 行在 r1 = 0、r2 = 1 時上下是 B 與 A，不能經過；在 r2 = 2 時上下都是 B、中間是 A，可以經過但不能當左右邊；第 1 行整行都是 B，兩者都可以')
    w, h, gap = 58, 34, 4
    X = lambda k: 262 + k * 168
    for k, (name, c, r2, want, note) in enumerate((('中斷的行', 2, 1, 'cut', '上下兩格不同'), ('只能經過的行', 2, 2, 'pass', '上下相同，中間不同'),
                                                  ('可用的行', 1, 2, 'use', '整行相同'))):
        kind = LOGS[0, r2][c][0]
        assert kind == want
        x = X(k)
        s.label(x, 6, name, fs=16, fill={'cut': C.MUTED, 'pass': C.INK, 'use': C.V}[kind], fw=700)
        y0 = 30 + (2 - r2) * (h + gap) / 2
        cells = [s.cell(x - w / 2, y0 + r * (h + gap), w, h, GRID[r][c], 'idle', fs=18) for r in range(r2 + 1)]
        _paint(cells, kind)
        for r, q in enumerate(cells):
            if GRID[r][c] != GRID[0][c]:
                q.style('bad')
            if r in (0, r2):
                s.mono(x - w / 2 - 10, q.cy, 'r1' if r == 0 else 'r2', fs=14, fill=C.MUTED, anchor='end', fw=600)
        s.label(x, 160, note, fs=14, fill=C.MUTED)
        s.mark(x, 204, kind != 'cut', r=12)
        s.mark(x, 244, kind == 'use', r=12)
    s.line(0, 180, X(2) + 74, 180, stroke=C.LINE2, sw=1.6)
    s.label(0, 204, '上下兩邊可以經過', fs=16, fill=C.INK3, anchor='start', fw=600)
    s.label(0, 244, '可以當左邊或右邊', fs=16, fill=C.INK3, anchor='start', fw=600)
    return s


def pairs():
    """自訂的區段：第 0、2、3 行可用，第 1 行只能經過，長方形依右邊分組。"""
    g = ['BBBB', 'BABB', 'BBBB']
    s = Scene('自訂的一個區段，第 0、2、3 行可用，第 1 行只能經過：右邊在第 0 行時有 1 個長方形，在第 2 行時有 2 個，在第 3 行時有 3 個，共 6 個')
    w, h, gap = 66, 32, 6
    t = s.table(0, 0, [list(r) for r in g], w=w, h=h, gap=gap, first=(0, 0), cols=[str(c) for c in range(4)], rows=['r1', '', 'r2'], style='idle', fs=18)
    use = [c for c in range(4) if len({r[c] for r in g}) == 1]
    assert use == [0, 2, 3]
    for c in range(4):
        _paint(t.col(c), 'use' if c in use else 'pass')
    t[1, 1].style('bad')
    s.legend(t.right + 36, t[0, 0].cy, [('soft', '可用的行')], fs=15)
    q = s.rect(t.right + 36, t[1, 0].cy - 7, 14, 14, fill=C.WHITE, stroke=C.V, sw=1.6, rx=3)
    s.label(q.a['x'] + 21, t[1, 0].cy, '只能經過的行', fs=15, fill=C.INK3, anchor='start')
    y, total = t.bottom + 26, 0
    for k, c2 in enumerate(use):
        if k:
            s.line(t.x - 20, y - 8, t.right + 250, y - 8, stroke=C.LINE, sw=1.2, dash='4 5')
        y0 = y
        lefts = [c for c in use if c <= c2]
        for c1 in lefts:
            s.cell(t[0, c1].x, y, t[0, c2].x + w - t[0, c1].x, 22, '', 'ok', rx=5)
            y += 28
        n = len(lefts)
        total += n
        assert n == k + 1 and all(len({g[r][c] for r in range(3) for c in range(a, c2 + 1) if r in (0, 2) or c in (a, c2)}) == 1 for a in lefts)
        m = (y0 + y - 6) / 2
        s.label(t.right + 36, m, f'右邊在第 {c2} 行', fs=15, fill=C.INK3, anchor='start', fw=600)
        s.mono(t.right + 168, m, f'counter = {n}', fs=15, fill=C.G, anchor='start', fw=700)
        y += 16
    s.mono(t.right + 168, y + 4, f'1 + 2 + 3 = {total}', fs=17, fill=C.G, anchor='start', fw=700)
    assert total == 6
    return s


def run():
    s = Scene('範例固定 r1 = 0，r2 由第 0 列移到第 2 列：第 2 行依序是可用、中斷、只能經過，B 在這三對列各增加 6、2、3 個；全部的列加總後 A、B、C 是 11、38、29')
    w, h, gap = 50, 36, 7
    T = s.table(76, 26, [list(r) for r in GRID], w=w, h=h, gap=gap, first=(0, 0), rows=IDX, cols=IDX, style='plain', fs=18)
    for q in T.cols:
        q.set(y=T.y - 17)
    tag = {'r1': s.g(T.x - 64, T[0, 0].cy), 'r2': s.g(T.x - 38, T[0, 0].cy)}
    for k, q in tag.items():
        q.mono(0, 0, k, fs=15, fill=C.V, fw=700)
    ys = T.bottom + 16
    yd, ya = ys + 32, ys + 70
    low = s.g(0, 0, op=1)
    for y, text in ((ys + 11, '區段'), (ya + 15, '加進答案')):
        low.label(T.x - 12, y, text, fs=14, fill=C.MUTED, anchor='end')
    low.mono(T.x - 12, yd + 15, 'downLen[0]', fs=13, fill=C.MUTED, anchor='end')
    dl = [low.cell(T[0, c].x, yd, w, 30, DOWN[0][c], 'idle', 16) for c in range(N)]
    ad = [low.cell(T[0, c].x, ya, w, 30, '', 'ghost', 16) for c in range(N)]
    x1 = T.right + 40
    pan = s.g(0, 0, op=1)
    hh = pan.label(x1, 34, '', fs=16, fill=C.INK, anchor='start', fw=700)
    vc = pan.var(x1, 62, 'cur', '.', w=44, h=34, style='plain', namew=42)
    vk = pan.var(x1 + 104, 62, 'counter', 0, w=44, h=34, style='plain', namew=78)
    pan.label(x1, 134, '目前的答案', fs=15, fill=C.INK3, anchor='start', fw=700)
    va = {x: pan.var(x1 + k * 78, 152, x, 0, w=46, h=34, style='plain', namew=22) for k, x in enumerate(ABC)}
    fr = [T.frame(0, 0, 0, 0, color=C.G, pad=p, sw=2.8) for p in (4, 1)]
    ans, bars, kind, box = dict.fromkeys(ABC, 0), [], [None] * N, []
    r1 = r2 = 0

    def paint():
        """依每一行的種類上色，r1 到 r2 之外的列只留淡色的字母。"""
        for r in range(N):
            for c in range(N):
                if r1 <= r <= r2:
                    _paint([T[r, c]], kind[c])
                else:
                    T[r, c].style('plain').t.set(fill=C.FAINT)

    def calm():
        paint()
        for f in fr:
            f.hide()
        for c in range(N):
            dl[c].style('idle' if kind[c] is None else 'dim' if kind[c] == 'cut' else 'pale' if kind[c] == 'use' else 'idle')
            if ad[c].st == 'warm':
                ad[c].style('idle')
        for v in va.values():
            v.set(style='plain')
        vc.set(style='plain')
        vk.set(style='plain')

    def pair(b):
        """換到 (0, b) 這一對列。"""
        nonlocal r2, kind
        r2, kind = b, [None] * N
        while bars:
            bars.pop().hide()
        for c in range(N):
            ad[c].text('').style('ghost')
        calm()
        tag['r2'].move(y=T[b, 0].cy)
        for r, t in enumerate(T.rows):
            t.set(fill=C.V if r in (r1, r2) else C.MUTED, fw=700 if r in (r1, r2) else 500)
        hh.set(text=f'高度 {b} - 0 + 1 = {b + 1}')
        vc.set('.')
        vk.set(0)

    def column(c, slow=True):
        """處理第 c 行，判斷的順序與 AC 程式相同。slow=False 時中間畫面較少，也不畫出每個長方形。"""
        nonlocal box
        k, cur, counter, add = LOGS[r1, r2][c]
        x = GRID[r1][c]
        for r in {r1, r2}:
            T[r, c].style('on')
        s.phase(500 if slow else 280)
        vc.set(cur, 'plain')
        kind[c] = k
        if k == 'cut':
            paint()
            T[r2, c].style('bad')
            T[r1, c].style('bad')
            dl[c].style('dim')
            ad[c].text('0').style('dim')
            vc.set(style='warm')
            return
        if c and LOGS[r1, r2][c - 1][1] == cur:
            b = bars[-1]
            b.resize(T[0, c].x + w - b.x)
        else:
            bars.append(low.cell(T[0, c].x, ys, w, 22, f'區段 {cur}', 'pale', 13, 5))
            vk.set(0, 'plain')
        if slow:
            s.phase(500)
        dl[c].style('ok' if k == 'use' else 'bad')
        if slow:
            s.phase(500)
        paint()
        if k == 'pass':
            for r in range(r1, r2 + 1):
                if GRID[r][c] != x:
                    T[r, c].style('bad')
            ad[c].text('0').style('dim')
            return
        vk.set(counter, 'warm')
        ad[c].text(f'+{add}').style('warm')
        ans[x] += add
        va[x].set(ans[x], 'warm')
        if slow:
            for a in range(c + 1):
                if _border(GRID, r1, r2, a, c) == x:
                    box.append((a, c))
            assert len(box) <= 2
            for f, (a, b) in zip(fr, box):
                T.fit(f, r1, a, r2, b)
        if c < N - 1:
            s.phase(420)

    pair(0)
    s.step('先固定上邊在第 r1 = 0 列，下邊 r2 也從第 0 列開始。`downLen[0]` 是從第 0 列往下連續同字母的格數。`cur` 是目前區段的字母，`.` 代表沒有區段。')
    for c in range(N):
        column(c, slow=False)
    assert ans == {'A': 1, 'B': 6, 'C': 1}
    s.step('高度 1 時每一行都可用。第 1 到 3 行都是 B，屬於同一個區段，`counter` 依序是 1、2、3，共有 6 個橫條。')
    pair(1)
    box = []
    s.phase(500)
    column(0)
    column(1)
    s.step('r2 移到第 1 列，高度 2。第 0 行上下都是 A，`downLen` 4 ≥ 2，可用。第 1 行同樣可用，是新的區段 B，兩行各加 1（綠框）。')
    calm()
    column(2)
    s.step('第 2 行的上面是 B、下面是 A，上下兩邊不能經過，區段在這裡中斷。`cur` 改成 `.`，代表目前沒有區段。')
    calm()
    box = []
    column(3)
    column(4)
    assert ans == {'A': 2, 'B': 8, 'C': 2}
    s.step('第 3 行又是 B，但中間已經中斷，所以是新的區段，`counter` 重新從 1 開始，只加 1。第 4 行的 C 也加 1。')
    pair(2)
    box = []
    s.phase(500)
    column(0)
    column(1)
    s.step('r2 移到第 2 列，高度 3。第 0、1 行的 `downLen` 都是 4 ≥ 3，仍然可用，各加 1。')
    calm()
    column(2)
    s.step('第 2 行上下都是 B，還在區段 B 裡；但是中間的 (1, 2) 是 A，`downLen` 1 < 3，不能當左右邊。`counter` 維持 1，不加進答案。')
    calm()
    box = []
    column(3)
    s.step('第 3 行可用，區段沒有中斷，`counter` = 2。以它為右邊，左邊可以是第 1 行或第 3 行，也就是兩個綠框，B 加 2。')
    calm()
    box = []
    column(4)
    assert ans == {'A': 3, 'B': 11, 'C': 3}
    s.step('第 4 行是 C，換成新的區段，加 1。這一對列得到 A 1 個、B 1 + 2 = 3 個、C 1 個。')
    pan.hide()
    low.hide()
    for f in fr:
        f.hide()
    for r in range(N):
        for c in range(N):
            T[r, c].style('plain')
        T.rows[r].set(fill=C.MUTED, fw=500)
    for q in tag.values():
        q.hide()
    t = s.table(x1 - 6, 10, HEIGHT + [TOTAL], w=56, h=41, gap=5, first=(0, 0), rows=[f'高度 {i}' for i in range(1, N + 1)] + ['合計'], cols=list(ABC), style='plain', fs=18, headfs=15)
    for k in range(3):
        t[N, k].style('ok')
    s.step('其餘的列也用同樣的方式處理。右表依高度 r2 - r1 + 1 加總，三個字母的合計是 11、38、29，與範例輸出相同。')
    return s
