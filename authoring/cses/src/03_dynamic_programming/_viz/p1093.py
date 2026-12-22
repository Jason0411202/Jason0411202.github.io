from itertools import combinations

from viz import *

N = 7                                   # 範例
SUM = N * (N + 1) // 2
HALF = SUM // 2


def _rows():
    """rows[i][s]：加入 1 到 i 之後，挑出總和 s 的方法數；更新順序與 AC 程式相同。"""
    dp = [1] + [0] * HALF
    rows = [dp[:]]
    for i in range(1, N):
        for s in range(HALF, i - 1, -1):
            dp[s] += dp[s - i]
        rows.append(dp[:])
    return rows


def _sets(i, total):
    """從 1 到 i 挑出總和 total 的所有挑法。"""
    return [w for k in range(i + 1) for w in combinations(range(1, i + 1), k) if sum(w) == total]


ROWS = _rows()
assert ROWS[-1][HALF] == 4
assert all(len(_sets(i, s)) == ROWS[i][s] for i in range(N) for s in range(HALF + 1))
# 題目敘述列出的 4 種分法
GIVEN = [((1, 3, 4, 6), (2, 5, 7)), ((1, 2, 5, 6), (3, 4, 7)), ((3, 5, 6), (1, 2, 4, 7)), ((2, 3, 4, 5), (1, 6, 7))]
assert sorted(a for a, _ in GIVEN) == sorted(_sets(N - 1, HALF)) and len(_sets(N, HALF)) == 8
assert all(sorted(a + b) == list(range(1, N + 1)) and sum(a) == sum(b) == HALF for a, b in GIVEN)


def _bar(g, x, y, parts, u, h, fs):
    """把挑選的數字畫成長條，每一段的長度等於數字的大小。parts 是 (數字, 樣式) 的清單。"""
    for v, style in parts:
        g.cell(x, y, v * u - 3, h, v, style, fs, 5)
        x += v * u


def fix():
    """8 個總和 14 的子集合配成 4 種分法；7 固定在第二個集合時只剩上半部。"""
    s = Scene('1 到 7 分成兩個總和 14 的集合，每種分法畫成左右兩條長度相同的長條。上半部的 4 種分法把 7 放在第二個集合，下半部是左右對調之後的結果，與上半部重複')
    u, h, step, gap = 20, 27, 34, 34
    x2 = HALF * u + gap
    s.label(HALF * u / 2, 0, '第一個集合', fs=16, fw=700)
    s.label(x2 + HALF * u / 2, 0, '第二個集合', fs=16, fw=700)
    y = 20
    for k in range(2):
        if k:
            s.line(0, y + 5, x2 + HALF * u, y + 5, stroke=C.LINE2, sw=1.4, dash='5 5')
            y += 17
        top = y
        for a, b in GIVEN:
            for x, w in ((0, b if k else a), (x2, a if k else b)):
                _bar(s, x, y, [(v, 'warm' if v == N else 'dim' if k else 'ok') for v in w], u, h, 16)
            y += step
        s.label(x2 + HALF * u + 14, (top + y - step + h) / 2, ('4 種', '重複')[k], fs=16, fw=700, fill=(C.G, C.MUTED)[k], anchor='start')
    return s


def _pick(s, t, i, a, b):
    """挑 i 的箭頭：從上一列第 a 格沿著空隙走到第 i 列第 b 格，途中的圓圈是數字 i。"""
    e = t.elbow((i - 1, a), (i, b), stroke=C.O, sw=2.2)
    g = s.g(0, 0, op=1)                 # 圓圈在線的上面，線不會穿過數字
    p, q = t[i - 1, a], t[i, b]
    g.cell((p.cx + q.cx) / 2 - 10, q.y - t.gapy / 2 - 10, 20, 20, i, 'warm', 13, 10)
    return e, g


def run():
    """依序加入 1 到 6，表格下方列出目前這一格的每一種挑法。"""
    s = Scene('依序加入數字 1 到 6，每一格是挑出總和 s 的方法數，等於上一列正上方的格子加上左邊第 i 格；表格下方用長條列出實際的挑法，右下角得到 4')
    t = s.table(0, 0, [[''] * (HALF + 1) for _ in range(N)], w=35, h=31, gap=5, gapy=26, first=(0, 0), style='ghost', fs=17,
                headfs=14, rows=['還沒有數字'] + [f'加入 {i}' for i in range(1, N)], cols=list(range(HALF + 1)))
    s.label(t.x - 10, -4, '總和 s', fs=14, anchor='end', fill=C.MUTED)
    u, h = 18, 25
    x1, x2, ye = t.x, t.right - HALF * u + 3, t.bottom + 30
    no_t = s.label(x1, ye, '', fs=16, fw=700, fill=C.V, anchor='start')
    yes_t = s.label(x2, ye, '', fs=16, fw=700, fill=C.O, anchor='start')
    y0 = ye + 18

    def put(i, j):
        """填入第 i 列第 j 格：比上一列多的是綠色，總和比 i 小的是灰色。"""
        old, new = ROWS[i - 1][j], ROWS[i][j]
        t[i, j].text(new).style('dim' if j < i else 'ok' if new > old else 'plain')

    def settle(i):
        """第 0 到 i − 1 列恢復成一般的格子。"""
        for r in range(i):
            for j in range(HALF + 1):
                t[r, j].style('plain')

    def detail(i, j):
        """第 i 列第 j 格的兩個來源與實際的挑法，停在相加完的畫面。"""
        old, add = ROWS[i - 1][j], ROWS[i - 1][j - i]
        no, yes = _sets(i - 1, j), [w + (i,) for w in _sets(i - 1, j - i)]
        assert len(no) == old and len(yes) == add and sorted(no + yes) == sorted(_sets(i, j))
        t[i - 1, j].style('soft')
        t[i - 1, j - i].style('warm')
        t[i, j].style('on').text('?')
        out = [t.elbow((i - 1, j), (i, j), sw=2.2), *_pick(s, t, i, j - i, j)]
        no_t.set(text=f'不挑 {i}：{old} 種')
        yes_t.set(text=f'挑 {i}：{add} 種')
        g = s.g(0, 0, op=1)
        for x, ways, new in ((x1, no, False), (x2, yes, True)):
            for k, w in enumerate(ways):
                _bar(g, x, y0 + k * (h + 5), [(v, 'warm' if new and v == i else 'pale') for v in w], u, h, 15)
        s.phase(1200)
        t[i, j].text(ROWS[i][j]).style('ok' if add else 'plain')
        return out + [g]

    def clear(i, items):
        for e in items:
            e.hide()
        no_t.set(text='')
        yes_t.set(text='')
        for j in range(HALF + 1):
            t[i - 1, j].style('plain')

    def fill(i, hi, lo=0, ms=90):
        """由大到小填入第 i 列的第 hi 到 lo 格。"""
        for j in range(hi, lo - 1, -1):
            put(i, j)
            if j >= i:
                s.phase(ms)

    for j in range(HALF + 1):
        t[0, j].text(ROWS[0][j]).style('plain')
    s.step('每一列多加入一個數字，第 s 格是挑出總和 s 的方法數。還沒有數字時，只有總和 0 有 1 種方法，就是什麼都不挑。')

    fill(1, HALF, 2)
    it = detail(1, 1)
    s.step('加入 1，看總和 1。不挑 1 有正上方的 0 種；挑 1 時，去掉 1 之後剩下總和 0，是上一列第 0 格的 1 種。0 + 1 = 1 種。')
    clear(1, it)
    put(1, 1)
    put(1, 0)
    s.phase(500)
    settle(2)
    fill(2, HALF, 4)
    it = detail(2, 3)
    s.step('加入 2，看總和 3。不挑 2 有 0 種；挑 2 時，剩下總和 1，是上一列第 1 格的 1 種，加上 2 變成 1 + 2。')
    clear(2, it)
    put(2, 3)
    fill(2, 2)
    s.step('同一列的其他格子也由右往左計算。綠色的格子多了包含 2 的挑法；總和比 2 小的灰色格子不能挑 2，沿用上一列的值。')

    settle(3)
    fill(3, HALF, 4)
    it = detail(3, 3)
    s.step('加入 3，再看總和 3。不挑 3 有正上方的 1 種，就是 1 + 2；挑 3 時剩下總和 0，也有 1 種。1 + 1 = 2 種。')
    clear(3, it)
    put(3, 3)
    fill(3, 2)
    s.phase(400)
    settle(4)
    fill(4, HALF)
    s.step('用同樣的方法算完加入 3 與加入 4 的兩列。1 到 4 的總和只有 10，所以總和 11 以上仍然是 0 種。')
    assert sum(range(5)) == 10 and ROWS[4][10] == 1 and not any(ROWS[4][11:])

    settle(5)
    fill(5, HALF, 9)
    it = detail(5, 8)
    s.step('加入 5，看總和 8。不挑 5 有 1 種；挑 5 時剩下總和 3，是上一列第 3 格的 2 種，各加上 5。1 + 2 = 3 種。')
    clear(5, it)
    put(5, 8)
    fill(5, 7)
    s.phase(400)

    settle(6)
    it = detail(6, HALF)
    s.step('最後加入 6，看總和 14。不挑 6 有 1 種；挑 6 時剩下總和 8，就是上一步算出的 3 種，各加上 6。1 + 3 = 4 種。')
    clear(6, it)
    put(6, HALF)
    fill(6, HALF - 1)
    settle(7)
    t[6, HALF].style('okfill')
    no_t.set(text='總和 14 的 4 種挑法', fill=C.G)
    g = s.g(0, 0, op=1)
    ways = [a for a, _ in GIVEN]
    for k, w in enumerate(ways):
        _bar(g, (x1, x2)[k % 2], y0 + k // 2 * (h + 5), [(v, 'ok') for v in w], u, h, 15)
    s.step('右下角的 4 就是答案。下方的 4 種挑法各是一個不含 7 的集合，其餘的數字與 7 組成另一個集合。')
    return s


def order():
    """加入數字 1 時，兩種更新方向的結果。"""
    s = Scene('加入數字 1 時更新總和 2 的格子：由大到小更新讀到總和 1 的舊值 0，結果是 0 種；由小到大更新讀到新值 1，結果變成 1 種，等於數字 1 挑了兩次')
    m = 6
    down, up = [1] + [0] * m, [1] + [0] * m
    for v in range(m, 0, -1):
        down[v] += down[v - 1]
    for v in range(1, 3):                # 由小到大，停在剛更新完總和 2 的時候
        up[v] += up[v - 1]
    assert down[:3] == [1, 1, 0] and up[:3] == [1, 1, 1]
    for k, (name, ok) in enumerate((('s 由大到小', True), ('s 由小到大', False))):
        y = 34 + k * 136
        a = s.arr(110, y, [''] * (m + 1), size=48, gap=10, h=40, first=0, style='ghost', fs=18)
        s.label(94, y + 20, name, fs=16, anchor='end', fw=600)
        seen = 0 if ok else up[1]
        for v in range(m + 1):
            a[v].text((1 if v == 0 else 0) if ok else up[v]).style('plain')
        a[1].style('warm')
        a[2].style('ok' if ok else 'bad')
        color = C.G if ok else C.R
        s.path(f'M{num(a.cx(1))} {y - 3} V{y - 16} H{num(a.cx(2))} V{y - 4} m-4 -7 l4 7 l4 -7', stroke=color, sw=2, cap='round', join='round')
        s.mono((a.cx(1) + a.cx(2)) / 2, y - 27, f'0 + {seen} = {seen}', fs=16, fw=700, fill=color)
        s.label(a.cx(1) - 24, y + 76, '舊值，還沒加入 1' if ok else '新值，已經挑過 1', fs=15, fill=C.O, anchor='start')
        s.arrow(a.cx(6 if ok else 4), y + 76, a.cx(4 if ok else 6), y + 76, stroke=C.MUTED, sw=1.8)
        s.label(a.cx(6) + 40, y + 20, '挑不出總和 2' if ok else '1 + 1，挑了兩次', fs=15, fw=600, fill=color, anchor='start')
    return s
