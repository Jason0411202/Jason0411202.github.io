"""3415 All Letter Subgrid Count I：每個字母分開求「包含它的最小邊長」，三者的最大值就是包含全部字母的最小邊長。"""
from viz import C, Scene

GRID = ['ABBBC', 'BBBBC', 'BCAAA', 'AAAAA', 'AAAAA']
N, K, INF, ABC = len(GRID), 3, 10 ** 9, 'ABC'

# 自訂的小例子：右下角在 (3, 3)，邊長由 1 到 3 時每次多一種字母
SMALL = ['ABAC', 'BCBA', 'AABA', 'BBAA']


def _letters(g, i, j, d):
    """右下角在 (i, j)、邊長 d 的正方形落在方格內的部分包含哪些字母。"""
    return {g[y][x] for y in range(max(0, i - d + 1), i + 1) for x in range(max(0, j - d + 1), j + 1)}


def _solve(g):
    """與 AC 程式相同，以 up、cur 兩列滾動。回傳每一格的 d（超過 INF 的一律記成 INF）、need、side 與貢獻。"""
    n = len(g)
    up, cur = [INF] * ((n + 1) * K), [INF] * ((n + 1) * K)
    dd, info = [], []
    for i in range(n):
        dd.append([])
        info.append([])
        for j in range(n):
            p, q, x, need = (j + 1) * K, j * K, ABC.index(g[i][j]), 0
            for c in range(K):
                d = min(up[p + c], cur[q + c], up[q + c]) + 1
                if c == x:
                    d = 1
                cur[p + c] = d
                need = max(need, d)
                assert min(d, INF) == next((s for s in range(1, n + 1) if ABC[c] in _letters(g, i, j, s)), INF)
            side = min(i, j) + 1
            add = side - need + 1 if need <= side else 0
            assert add == sum(len(_letters(g, i, j, s)) == K for s in range(1, side + 1))
            dd[i].append([min(cur[p + c], INF) for c in range(K)])
            info[i].append((min(need, INF), side, add))
        up, cur = cur, up
    return dd, info


D, INFO = _solve(GRID)
ADD = [[v[2] for v in r] for r in INFO]
assert ADD == [[0] * 5, [0] * 5, [0, 0, 2, 1, 2], [0, 1, 1, 2, 2], [0, 0, 1, 1, 2]] and sum(map(sum, ADD)) == 15

_t = lambda v: 'INF' if v >= INF else str(v)


def _d(parent, x, y, c, fs=17, fill=C.INK3):
    """帶下標的 d_c，x 是左緣。"""
    parent.mono(x, y, 'd', fs=fs, fill=fill, anchor='start', fw=700)
    parent.mono(x + fs * 0.62, y + fs * 0.32, c, fs=fs * 0.72, fill=fill, anchor='start', fw=700)


def grow():
    s = Scene('自訂的 4 × 4 方格，右下角在 (3, 3)：邊長 1 只有 A，邊長 2 多了 B，邊長 3 多了 C，邊長 4 仍然三種都有，所以從邊長 3 開始全部合法，共 2 個')
    dd, info = _solve(SMALL)
    ds, (need, side, add) = dd[3][3], info[3][3]
    assert ds == [1, 2, 3] and (need, side, add) == (3, 4, 2)
    z, step = 31, 158
    X = lambda k: 78 + k * step          # 第 k 個小圖（邊長 k + 1）的左緣
    w = 4 * z
    for k in range(4):
        m = k + 1
        full = _letters(SMALL, 3, 3, m) == set(ABC)
        g = s.grid(X(k), 24, 4, 4, size=z, values=SMALL, style='plain', fs=15)
        color = C.G if full else C.R
        s.label(X(k) + w / 2, 8, f'邊長 {m}', fs=15, fill=color, fw=700)
        old = _letters(SMALL, 3, 3, k) if k else set()
        for r in range(4):
            for q in range(4):
                if r >= 4 - m and q >= 4 - m:
                    g[r][q].style('warm' if SMALL[r][q] not in old else 'ok' if full else 'soft')
                else:
                    g[r][q].t.set(fill=C.FAINT)
        s.rect(X(4 - m) - X(0) + X(k) - (4 - m) * step + (4 - m) * z, 24 + (4 - m) * z, m * z, m * z, fill='none', stroke=color, sw=2.8)
    y = 24 + w + 18
    for c, d in zip(ABC, ds):
        _d(s, 0, y + 14, c)
        s.mono(26, y + 14, f'= {d}', fs=16, fill=C.INK3, anchor='start', fw=700)
        s.cell(X(d - 1), y, X(3) + w - X(d - 1), 28, f'從邊長 {d} 開始都包含 {c}', 'soft', fs=15)
        y += 34
    y += 4
    s.mono(0, y + 15, f'need = max(1, 2, 3) = {need}', fs=16, fill=C.G, anchor='start', fw=700)
    s.cell(X(need - 1), y, X(3) + w - X(need - 1), 30, f'三種都有，共 {side} - {need} + 1 = {add} 個', 'ok', fs=15)
    return s


def letter():
    """右下角 (2, 3)：包含 C 的最小邊長，由三個邊長 2 的正方形判斷。"""
    i, j, c = 2, 3, 'C'
    top, left = 0, 1
    sub = [r[left:left + 3] for r in GRID[top:top + 3]]
    assert sub == ['BBB', 'BBB', 'CAA'] and D[i][j][2] == 3
    s = Scene('範例的右下角 (2, 3)，邊長 3 的正方形由三個邊長 2 的正方形與 (2, 3) 蓋滿：上方與左上方的都沒有 C，左方的有 C，所以包含 C 的最小邊長是 2 加 1 等於 3')
    z, gap = 58, 6
    g = s.grid(26, 40, 3, 3, size=z, gap=gap, values=sub, style='plain', fs=22, rx=6)
    for k in range(3):
        s.mono(10, g[k][0].cy, top + k, fs=14, fill=C.MUTED)
        s.mono(g[0][k].cx, 24, left + k, fs=14, fill=C.MUTED)
    near = (('up', '上方', (1, 3), C.V, 1), ('diag', '左上方', (1, 2), C.O, 5), ('left', '左方', (2, 2), C.T, 1))
    x0 = 262
    head = s.g(0, 0, op=0)
    head.label(x0, 24, '邊長 2 的正方形', fs=15, fill=C.INK3, fw=700, anchor='start')
    head.label(x0 + 170, 24, '包含 C', fs=15, fill=C.INK3, fw=700)
    head.label(x0 + 258, 24, 'C 的 d 值', fs=15, fill=C.INK3, fw=700)
    box, row = {}, {}
    for k, (name, text, (r, q), color, pad) in enumerate(near):
        a, b = g[r - 1 - top][q - 1 - left], g[r - top][q - left]
        box[name] = s.rect(a.x - pad, a.y - pad, b.x + z - a.x + 2 * pad, b.y + z - a.y + 2 * pad, fill='none', stroke=color, sw=3.2, rx=9, op=0)
        y = 62 + k * 40
        row[name] = s.g(0, 0, op=0)
        row[name].label(x0, y, f'{text} ({r}, {q})', fs=15, fill=color, anchor='start', fw=700)
        row[name].mark(x0 + 170, y, c in _letters(GRID, r, q, 2), r=11)
        row[name].mono(x0 + 258, y, _t(D[r][q][2]), fs=18, fill=color, fw=700)
    two = s.rect(g[1][1].x - 2, g[1][1].y - 2, 2 * z + gap + 4, 2 * z + gap + 4, fill='none', stroke=C.R, sw=3.2, rx=9, op=0)
    ask = s.label(x0, 206, '右下角 (2, 3) 的 d 值 = ?', fs=16, fill=C.INK3, anchor='start', fw=700, op=1)
    res = s.mono(x0, 206, '', fs=18, fill=C.G, anchor='start', fw=700)
    corner = g[2][2]

    def calm():
        for r in g:
            for q in r:
                q.style('plain')
        corner.style('on')

    corner.style('on')
    s.step('左圖是範例的第 0 到 2 列、第 1 到 3 行。右下角 (2, 3) 是 A，要找出包含 C 的最小邊長。')
    two.show()
    for r, q in ((1, 1), (1, 2), (2, 1)):
        g[r][q].style('bad')
    assert c not in _letters(GRID, i, j, 2)
    s.step('邊長 2 的正方形（紅框）是 B、B、A、A，沒有 C，還要再加大。')
    calm()
    two.hide()
    notes = {'up': '邊長 3 的正方形由三個邊長 2 的正方形與 (2, 3) 蓋滿。先看上方 (1, 3) 的紫框，四格都是 B，沒有 C。',
             'diag': '左上方 (1, 2) 的橙框也都是 B。方格外當作沒有字母，所以這兩格往左上再怎麼加大都遇不到 C，d 值記成 INF。',
             'left': '左方 (2, 2) 的青框包含 (2, 1) 的 C，d 值是 2。三個之中只要有一個包含 C，邊長 3 的正方形就包含 C。'}
    for name, _, (r, q), _, _ in near:
        calm()
        for n in box:
            box[n].set(op=1 if n == name else 0)
        head.show()
        row[name].show()
        for y in (r - 1, r):
            for x in (q - 1, q):
                g[y - top][x - left].style('okfill' if GRID[y][x] == c else 'soft' if name == 'up' else 'warm' if name == 'diag' else 'teal')
        s.step(notes[name])
    for n in box:
        box[n].hide()
    calm()
    for r in range(3):
        for q in range(3):
            g[r][q].style('okfill' if sub[r][q] == c else 'ok')
    corner.style('on')
    ask.hide()
    res.set(text='min(INF, INF, 2) + 1 = 3')
    assert min(D[1][3][2], D[1][2][2], D[2][2][2]) + 1 == 3
    s.step('三個 d 值之中最小的是 2：小正方形的邊長到 2 時，才第一次有一個包含 C。大正方形的邊長再多 1，所以是 2 + 1 = 3。')
    return s


def contrast():
    """同樣取最小值：3413 三個都要成立，本題任一個成立。"""
    s = Scene('兩題都取三個鄰格的最小值，理由不同：3413 的三個小正方形都要同字母，邊長超過最小的 1 就不成立；本題只要一個小正方形包含 C，邊長到最小的 2 就成立')
    names = ('上方', '左方', '左上方')
    dp, ds = (2, 2, 1), (D[1][3][2], D[2][2][2], D[1][2][2])
    assert ds == (INF, 2, INF)
    for k, (title, vals, test, join, foot, res) in enumerate((
            ('求最大邊長：三個都要同字母', dp, lambda v, m: m <= v, all, '三個都成立', 'min(2, 2, 1) + 1 = 2'),
            ('求最小邊長：任一個包含 C 即可', ds, lambda v, m: m >= v, any, '至少一個成立', 'min(INF, 2, INF) + 1 = 3'))):
        x0 = k * 356
        X = lambda m: x0 + 158 + (m - 1) * 54
        s.label(x0 + 150, 8, title, fs=16, fill=C.INK3, fw=700)
        s.label(x0 + 128, 38, '小正方形的邊長', fs=13, fill=C.MUTED, anchor='end')
        good = [join(test(v, m) for v in vals) for m in (1, 2, 3)]
        m0 = max(m for m in (1, 2, 3) if good[m - 1]) if k == 0 else min(m for m in (1, 2, 3) if good[m - 1])
        assert m0 == min(vals)
        s.rect(X(m0) - 24, 26, 48, 196, fill=C.GL, stroke='none', sw=0, rx=8)
        s.label(X(m0), 236, f'到 {m0} 為止' if k == 0 else f'從 {m0} 開始', fs=14, fill=C.G, fw=700)
        for m in (1, 2, 3):
            s.mono(X(m), 38, m, fs=16, fill=C.INK3, fw=700)
        for r, (name, v) in enumerate(zip(names, vals)):
            y = 74 + r * 38
            s.label(x0 + 58, y, name, fs=15, fill=C.INK3, anchor='end', fw=600)
            s.mono(x0 + 70, y, f'{"dp" if k == 0 else "d"}={_t(v)}', fs=14, fill=C.MUTED, anchor='start')
            for m in (1, 2, 3):
                s.mark(X(m), y, test(v, m), r=11)
        s.line(x0, 172, X(3) + 28, 172, stroke=C.LINE2, sw=1.6)
        s.label(x0 + 128, 200, foot, fs=15, fill=C.INK, anchor='end', fw=700)
        for m in (1, 2, 3):
            s.mark(X(m), 200, good[m - 1], r=12)
        s.mono(x0 + 150, 268, res, fs=17, fill=C.G, fw=700)
    return s


def run():
    s = Scene('範例第 2 列由左而右填入 A、B、C 的 d 值，三者的最大值是 need，再由 side - need + 1 得到每一格的貢獻；五列合計 0 + 0 + 5 + 6 + 4 = 15')
    idx = [str(v) for v in range(N)]
    T = s.table(0, 26, [list(r) for r in GRID], w=42, h=40, gap=5, first=(0, 0), rows=idx, cols=idx, style='plain', fs=18)
    s.label((T.x + T.right) / 2, 6, '方格的字母', fs=15, fill=C.INK3, fw=700)
    right = s.g(0, 0, op=1)
    xt = T.right + 74
    tabs = []
    right.label(xt + 180, 6, '每個字母的 d 值', fs=15, fill=C.INK3, fw=700)
    for c in range(K):
        y = 26 + (0 if c == 0 else 24 + c * 80)
        t = right.table(xt, y, [[''] * (N + 1) for _ in range(2)], w=46, h=31, gap=4, first=(0, -1), rows=['up', 'cur'],
                        cols=['-1'] + idx if c == 0 else None, style='ghost', fs=16)
        _d(right, xt - 34, (t[0, 0].cy + t[1, 0].cy) / 2, ABC[c], fs=20)
        for r in (0, 1):
            t[r, -1].text('INF').style('black').t.set(fs=14)
        tabs.append(t)
    y0 = tabs[2].bottom + 26
    calc, block, name = [], [], []
    for x, text in zip((T.x, T.x + 212, T.x + 404, T.x + 560), ('need', 'side', '這一格的貢獻', 'ans')):
        block.append(s.g(x, y0, op=1))
        name.append((block[-1].label if ord(text[0]) > 127 else block[-1].mono)(0, 0, text, fs=14, fill=C.MUTED, anchor='start'))
        calc.append(block[-1].mono(0, 26, '', fs=16, fill=C.INK, anchor='start', fw=700))
    for b in block[:3]:
        b.hide()
    calc[3].set(text='0')
    for q in T.cols + tabs[0].cols:       # 欄號往上移，避免被外框蓋住
        q.set(y=T.y - 18)
    fr = [T.frame(0, 0, 0, 0, color=C.G, pad=p, sw=2.8, dash='none') for p in (5, 1)]
    for f in fr:
        f.hide()

    def show_row(r, i, style='idle'):
        """把第 i 列的 d 值寫進三張表的第 r 列。"""
        for c in range(K):
            for j in range(N):
                v = D[i][j][c]
                tabs[c][r, j].text(_t(v)).style(style).t.set(fs=14 if v >= INF else 16)

    show_row(0, 1)
    for t in T.rows:
        t.set(fw=500)
    s.step('右邊每個字母有兩列：`up` 是已經算好的第 1 列，`cur` 是正要填的第 2 列。方格外的第 -1 行固定是 INF，代表沒有這個字母。')
    ans = 0
    notes = {
        0: '(2, 0) 是 B，B 的 d 值是 1。A 是 min(2, INF, INF) + 1 = 3。C 的三個鄰格都是 INF，仍然是 INF。`need` 取最大的 INF，沒有貢獻。',
        1: '(2, 1) 是 C。A 是 min(2, 3, 2) + 1 = 3，B 是 1 + 1 = 2。`need` = 3，但正方形最大只到邊長 2（紅框），沒有貢獻。',
        2: '(2, 2) 是 A。B 是 1 + 1 = 2，C 由左方的 1 得到 2。`need` = 2，`side` = 3，邊長 2 與 3 都合法（綠框），貢獻 2。',
        3: '(2, 3) 的 C 由左方的 2 得到 3，與前面的動畫相同。`need` = 3，`side` = 3，只有邊長 3 合法，貢獻 1。',
        4: '(2, 4) 的上方是 C，d 值是 1，所以 C 得到 2。`need` = 2，`side` = 3，貢獻 2。第 2 列合計 0 + 0 + 2 + 1 + 2 = 5。'}
    i = 2
    for j in range(N):
        need, side, add = INFO[i][j]
        for r in T.cells:
            for q in r:
                q.style('plain')
        for t in tabs:
            for r in (0, 1):
                t[r, -1].style('black')
                for q in range(N):
                    t[r, q].style('idle' if r == 0 or q < j else 'ghost')
        for f in fr:
            f.hide()
        for v in calc:
            v.set(fill=C.INK)
        for v in calc[:3]:
            v.set(text='')
        T[i, j].style('on')
        for b in block[:3]:
            b.show()
        s.phase(450)
        for c, t in enumerate(tabs):
            same = GRID[i][j] == ABC[c]
            if not same:
                near = ((0, j), (1, j - 1), (0, j - 1))
                vals = [INF if q < 0 else D[i - 1 + r][q][c] for r, q in near]
                assert min(D[i][j][c], INF) == min(min(vals) + 1, INF)
                for q, v in zip(near, vals):
                    t[q].style('tealfill' if v == min(vals) < INF else 'teal')
            v = D[i][j][c]
            t[1, j].text(_t(v)).style('okfill' if same else 'on').t.set(fs=14 if v >= INF else 16)
            s.phase(600)
        ds = D[i][j]
        calc[0].set(text=f'max({", ".join(map(_t, ds))}) = {_t(need)}')
        calc[1].set(text=f'min({i}, {j}) + 1 = {side}')
        s.phase(600)
        if add:
            for f, m in zip(fr, range(side, need - 1, -1)):
                T.fit(f, i - m + 1, j - m + 1, i, j)
                f.set(stroke=C.G, dash='none')
            calc[2].set(text=f'{side} - {need} + 1 = {add}', fill=C.G)
        else:
            T.fit(fr[0], i - side + 1, j - side + 1, i, j)
            fr[0].set(stroke=C.R, dash='6 4')
            calc[2].set(text='0', fill=C.R)
        ans += add
        calc[3].set(text=ans, fill=C.O if add else C.INK)
        s.step(notes[j])
    for f in fr:
        f.hide()
    for r in T.cells:
        for q in r:
            q.style('plain')
    for b in block[:2]:
        b.hide()
    calc[2].set(text='')
    calc[3].set(fill=C.INK)
    s.phase(300)
    show_row(0, 2)
    for t in tabs:
        t[0, -1].style('black')
        t[1, -1].style('black')
        for q in range(N):
            t[1, q].text('').style('ghost')
    s.phase(700)
    show_row(1, 3, 'soft')
    for q in range(N):
        T[3, q].style('soft')
    ans += sum(ADD[3])
    assert ADD[3] == [0, 1, 1, 2, 2] and ans == 11
    name[2].set(text='第 3 列的貢獻')
    calc[2].set(text='0+1+1+2+2=6', fill=C.INK)
    calc[3].set(text=ans, fill=C.O)
    s.step('換到第 3 列時，兩列互相交換，剛才的 `cur` 變成新的 `up`。五格的貢獻是 0、1、1、2、2，`ans` = 5 + 6 = 11。')
    right.hide()
    for q in range(N):
        T[3, q].style('plain')
    ans += sum(ADD[4])
    assert ans == 15
    block[2].hide()
    B = s.table(xt - 20, 26, ADD, w=42, h=40, gap=5, first=(0, 0), rows=idx, cols=idx, style='plain', fs=18)
    s.label((B.x + B.right) / 2, 6, '每一格的貢獻', fs=15, fill=C.INK3, fw=700)
    s.label(B.right + 46, 38, '合計', fs=14, fill=C.MUTED)
    for r in range(N):
        s.mono(B.right + 46, B[r, 0].cy, sum(ADD[r]), fs=18, fill=C.G, fw=700)
        for q in range(N):
            if ADD[r][q]:
                B[r, q].style('ok')
    calc[3].set(text=ans, fill=C.G)
    s.step('全部的貢獻如右表。第 0、1 列的 `need` 都大於 `side`，貢獻是 0。五列合計 0 + 0 + 5 + 6 + 4 = 15，與範例輸出相同。')
    return s
