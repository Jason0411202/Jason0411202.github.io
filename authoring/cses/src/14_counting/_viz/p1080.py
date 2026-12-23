"""1080 Empty String：依最左字元的配對對象分類，左塊與右段的刪除步驟再任意交錯。"""
from functools import lru_cache
from itertools import combinations
from math import comb

from viz import C, Scene

SAMPLE, T = 'aabccb', 'abbaaa'                  # T 是自訂的例子，最左邊的 a 有兩個配對對象


def _solve(s):
    """與程式相同的區間 DP，位置從 1 開始。回傳 dp 與每個區間各個 k 的 (中間, 右段, 係數, 乘積)。"""
    n = len(s)
    dp = {(l, l - 1): 1 for l in range(1, n + 2)}
    term = {}
    for l in range(n, 0, -1):
        for r in range(l + 1, n + 1, 2):
            q = {}
            for k in range(l + 1, r + 1, 2):
                if s[l - 1] == s[k - 1]:
                    a, b, c = dp[l + 1, k - 1], dp[k + 1, r], comb((r - l + 1) // 2, (k - l + 1) // 2)
                    q[k] = (a, b, c, a * b * c)
            dp[l, r], term[l, r] = sum(v[3] for v in q.values()), q
    return dp, term


def _orders(s):
    """窮舉所有刪除順序，每一步記下刪除的兩個原始位置。"""
    @lru_cache(None)
    def go(left):
        if not left:
            return [()]
        out = []
        for i in range(len(left) - 1):
            p, q = left[i], left[i + 1]
            if s[p - 1] == s[q - 1]:
                out += [((p, q),) + o for o in go(left[:i] + left[i + 2:])]
        return out
    return go(tuple(range(1, len(s) + 1)))


DP, TERM = _solve(SAMPLE)
assert DP[1, 6] == 3 == len(_orders(SAMPLE))
for _s in (T, 'abab', 'aaaaaa', 'abbacc', 'aabbaabb'):
    assert _solve(_s)[0][1, len(_s)] == len(_orders(_s))

COL = {'a': ('pale', C.V), 'b': ('warm', C.O), 'c': ('teal', C.T)}


def _str(s, x, y, t, size=44, gap=6):
    a = s.arr(x, y, list(t), size=size, gap=gap)
    for i, ch in enumerate(t, 1):
        a[i].style(COL[ch][0])
    return a


def orders():
    od = _orders(SAMPLE)
    pairs = [(1, 2), (4, 5), (3, 6)]
    assert sorted(od) == sorted([((1, 2), (4, 5), (3, 6)), ((4, 5), (1, 2), (3, 6)), ((4, 5), (3, 6), (1, 2))])
    s = Scene('範例 aabccb 的三對字元：第 1 與 2、第 3 與 6、第 4 與 5。三種刪除順序中，cc 一定在 bb 之前')
    a = _str(s, 26, 62, SAMPLE)
    a.arc(1, 2, 'on', h=20)
    a.arc(4, 5, 'teal', h=20)
    a.arc(3, 6, 'warm', h=44)
    x, u = 372, 122
    for k in range(3):
        s.label(x + 46 + k * u, 12, f'第 {k + 1} 步', fs=15, fill=C.MUTED)
    for r, o in enumerate(sorted(od, key=lambda q: q.index((1, 2)))):
        y = 44 + r * 44
        for k, (p, q) in enumerate(o):
            st, col = COL[SAMPLE[p - 1]]
            s.pill(x + 46 + k * u, y, f'{SAMPLE[p - 1]}{SAMPLE[q - 1]}（{p}, {q}）', st, fs=16, h=32, w=92)
            if k:
                s.arrow(x + 46 + k * u - 71, y, x + 46 + k * u - 51, y, stroke=C.MUTED, sw=1.8, head=6)
    return s


def cross():
    s = Scene('兩對字元的位置關係：分開、一對包住另一對都可以；互相交叉時，兩對都要等對方先消失，刪不掉')
    assert len(_orders('aabb')) == 2 and len(_orders('abba')) == 1 and not _orders('abab')
    for x, t, ps, title, note, col in ((26, 'aabb', ((1, 2), (3, 4)), '兩對分開', '順序任意', C.G),
                                       (278, 'abba', ((1, 4), (2, 3)), '一對包住另一對', '裡面的 bb 先刪', C.G),
                                       (530, 'abab', ((1, 3), (2, 4)), '兩對交叉', '兩對都刪不掉', C.R)):
        a = _str(s, x, 74, t, size=38, gap=6)
        for i, j in ps:
            bad = t == 'abab'
            a.arc(i, j, 'bad' if bad else 'on' if t[i - 1] == 'a' else 'warm', h=18 if j - i == 1 else 40 if j - i == 3 else 30)
        cx = x + 85
        s.label(cx, 6, title, fs=16, fw=700, fill=col)
        s.label(cx, 160, note, fs=15, fill=col, fw=600)
    return s


def split():
    dp, term = _solve(T)
    q = term[1, 6]
    assert q == {4: (1, 1, 3, 3), 6: (2, 1, 1, 2)} and dp[1, 6] == 5 == len(_orders(T))
    s = Scene('自訂字串 abbaaa：第 1 個 a 與第 4 個配對時有 1 × 1 × 3 = 3 種，與第 6 個配對時有 2 × 1 × 1 = 2 種，合計 5 種')
    for r, k in enumerate((4, 6)):
        y = 62 + r * 168
        s.label(26, y - 48, f'k = {k}', fs=18, fw=700, fill=C.V, anchor='start')
        a = _str(s, 26, y, T)
        for i in range(1, 7):
            a[i].style('on' if i in (1, k) else 'soft' if i < k else 'teal')
        a.arc(1, k, 'on', h=26)
        a.brace(2, k - 1, '中間段', dy=4, color=C.V, fw=700, fs=15)
        if k < 6:
            a.brace(k + 1, 6, '右段', dy=4, color=C.T, fw=700, fs=15)
        x = 360
        mid, right, c, v = q[k]
        s.label(x, y - 14, f'中間段 {T[1:k - 1]}：{mid} 種', fs=16, fill=C.V, anchor='start', fw=600)
        s.label(x, y + 14, f'右段 {T[k:]}：{right} 種' if k < 6 else '右段是空的：1 種', fs=16, fill=C.T, anchor='start', fw=600)
        A, B = k // 2, (6 - k) // 2
        s.label(x, y + 42, f'左塊 {A} 步、右段 {B} 步交錯：C({A + B}, {A}) = {c} 種', fs=16, fill=C.O, anchor='start', fw=600)
        s.label(x, y + 74, f'{mid} × {right} × {c} = {v}', fs=18, fw=700, anchor='start')
    return s


def interleave():
    """T 取 k = 4：左塊先刪 bb、再刪 aa，右段刪 aa，交錯共 C(3, 2) = 3 種。"""
    L, R = [('bb', 2, 3), ('aa', 1, 4)], [('aa', 5, 6)]
    got = [o for o in _orders(T) if (1, 4) in o]
    assert len(got) == comb(3, 2) == 3
    s = Scene('abbaaa 取 k = 4：左塊的兩步順序固定，右段一步，三個位置選兩個給左塊，共 3 種')
    s.label(26, 16, '左塊：順序固定', fs=15, fw=700, fill=C.V, anchor='start')
    s.label(26, 100, '右段：1 步', fs=15, fw=700, fill=C.T, anchor='start')
    for k, (t, p, q) in enumerate(L):
        s.pill(70 + k * 118, 48, f'{t}（{p}, {q}）', 'pale', fs=15, h=32, w=88)
        if k:
            s.arrow(118, 48, 140, 48, stroke=C.V, sw=2)
    s.pill(70, 132, 'aa（5, 6）', 'teal', fs=15, h=32, w=88)
    s.line(284, 6, 284, 156, stroke=C.LINE2, sw=1.4)
    x = 316
    s.label(x, 16, '合併後的三個位置，選兩個給左塊', fs=15, fw=700, fill=C.INK3, anchor='start')
    left, seen = [(2, 3), (1, 4)], []
    for r, w in enumerate(combinations(range(3), 2)):
        o, i = [None] * 3, 0
        for j in range(3):
            if j in w:
                o[j], i = left[i], i + 1
            else:
                o[j] = (5, 6)
        seen.append(tuple(o))
        y = 50 + r * 42
        for j, (p, q) in enumerate(o):
            s.pill(x + 44 + j * 112, y, f'{T[p - 1] * 2}（{p}, {q}）', 'pale' if j in w else 'teal', fs=15, h=32, w=88)
            if j:
                s.arrow(x + 44 + j * 112 - 64, y, x + 44 + j * 112 - 48, y, stroke=C.MUTED, sw=1.6, head=6)
    assert sorted(seen) == sorted(got)
    s.label(x + 356, 92, '3 種', fs=17, fw=700, fill=C.G, anchor='start')
    return s


def run():
    s = Scene('範例 aabccb 的區間 DP：依左端點由大到小填表，dp[4][5] = 1、dp[3][6] = 1、dp[1][2] = 1、dp[1][4] = 0、dp[1][6] = 3')
    n = len(SAMPLE)
    a = _str(s, 26, 62, SAMPLE, size=42, gap=6)
    fr = a.frame(1, 6)
    a.fit(fr, 1, 0)
    arc = a.arc(1, 2, 'on', h=26)
    arc.p.hide()
    X, Y, u = 56, 176, 40
    for r in range(2, n + 1):
        s.mono(X + (r - 2) * u + u / 2, Y - 13, r, fs=13, fill=C.MUTED)
    s.label(X - 30, Y - 13, 'l \\ r', fs=13, fill=C.FAINT)
    cell = {}
    for l in range(1, n):
        s.mono(X - 14, Y + (l - 1) * u + u / 2, l, fs=13, fill=C.MUTED)
        for r in range(l + 1, n + 1):
            odd = (r - l) % 2 == 0
            cell[l, r] = s.cell(X + (r - 2) * u + 2, Y + (l - 1) * u + 2, u - 4, u - 4, '', 'dim' if odd else 'idle', fs=17)
    PX = 366
    head = s.label(PX, 28, '', fs=17, fw=700, fill=C.V, anchor='start')
    ls = [s.label(PX, 64 + i * 31, '', fs=16, fill=C.INK3, anchor='start') for i in range(7)]

    def note(t, *rest, col=C.V):
        head.set(text=t, fill=col)
        for i, q in enumerate(ls):
            q.set(text=rest[i] if i < len(rest) else '')

    def clear():
        for (l, r), c in cell.items():
            if (r - l) % 2:
                c.style('idle' if (l, r) not in done else 'plain')
    done = set()

    def go(l, r, k=None, use=()):
        clear()
        a.fit(fr, l, r)
        if k:
            arc.at(l, k)
            arc.p.show()
        else:
            arc.p.hide()
        for q in use:
            cell[q].style('soft')
        done.add((l, r))
        cell[l, r].style('warm').text(DP[l, r])
        for q in use:
            assert q in done

    note('先看表格的樣子', '第 l 列第 r 行是 dp[l][r]', '灰色：長度是奇數，不可能刪光', '空區間不畫，值是 1')
    s.step('`dp[l][r]` 是把第 l 到第 r 個字元刪光的方法數。l 由大到小填，用到的區間左端點都比 l 大，已經算好。')
    go(5, 6)
    note('區間 [5, 6]：cb', 'k = 6：b 與 c 不同，不能配對', 'dp[5][6] = 0')
    assert TERM[5, 6] == {}
    s.step('l = 5。`cb` 兩個字元不同，沒有可以配對的 k，`dp[5][6]` = 0。')
    go(4, 5, 5)
    assert TERM[4, 5] == {5: (1, 1, 1, 1)}
    note('區間 [4, 5]：cc', 'k = 5：', '中間段是空的，1 種', '右段是空的，1 種', '左塊 1 步、右段 0 步：C(1, 1) = 1', 'dp[4][5] = 1 × 1 × 1 = 1')
    s.step('l = 4。`cc` 可以直接一起刪除，中間段與右段都是空的，`dp[4][5]` = 1 × 1 × C(1, 1) = 1。')
    go(3, 4)
    assert TERM[3, 4] == {}
    note('區間 [3, 4]：bc', 'k = 4：c 與 b 不同', 'dp[3][4] = 0')
    s.step('l = 3，先看 `bc`。兩個字元不同，`dp[3][4]` = 0。')
    go(3, 6, 6, [(4, 5)])
    assert TERM[3, 6] == {6: (1, 1, 1, 1)}
    note('區間 [3, 6]：bccb', 'k = 4：c 與 b 不同，略過', 'k = 6：', '中間段 [4, 5]：1 種', '右段是空的，1 種', '左塊 2 步、右段 0 步：C(2, 2) = 1', 'dp[3][6] = 1 × 1 × 1 = 1')
    s.step('再看 `bccb`。第 3 個字元 b 只能與第 6 個配對，中間段 [4, 5] 有 1 種，`dp[3][6]` = 1。')
    go(2, 3)
    go(2, 5)
    clear()
    for q in ((2, 3), (2, 5)):
        cell[q].style('warm')
        assert TERM[q] == {}
    note('區間 [2, 3]、[2, 5]', '第 2 個字元是 a，', '右邊沒有其他的 a', '兩格都是 0')
    s.step('l = 2。第 2 個字元是 a，右邊沒有其他的 a，[2, 3] 與 [2, 5] 都沒有可以配對的 k，兩格都是 0。')
    go(1, 2, 2)
    assert TERM[1, 2] == {2: (1, 1, 1, 1)}
    note('區間 [1, 2]：aa', 'k = 2：', '中間段與右段都是空的', 'dp[1][2] = 1 × 1 × C(1, 1) = 1')
    s.step('l = 1，先看 `aa`。兩個字元一起刪除，`dp[1][2]` = 1。')
    go(1, 4, 2, [(3, 4)])
    assert TERM[1, 4] == {2: (1, 0, 2, 0)}
    note('區間 [1, 4]：aabc', 'k = 2：', '中間段是空的，1 種', '右段 [3, 4]：0 種', '左塊 1 步、右段 1 步：C(2, 1) = 2', 'k = 4：c 與 a 不同，略過', 'dp[1][4] = 1 × 0 × 2 = 0')
    s.step('再看 `aabc`。`aa` 可以刪除，但右段 `bc` 刪不掉，方法數是 0，乘起來 `dp[1][4]` = 0。')
    go(1, 6, 2, [(3, 6)])
    assert TERM[1, 6] == {2: (1, 1, 3, 3)}
    cell[1, 6].style('okfill')
    note('區間 [1, 6]：整個字串', 'k = 2：', '中間段是空的，1 種', '右段 [3, 6]：1 種', '左塊 1 步、右段 2 步：C(3, 1) = 3', 'k = 4、k = 6：不是 a，略過', 'dp[1][6] = 1 × 1 × 3 = 3', col=C.G)
    s.step('最後是整個字串。第 1 個字元只能與第 2 個配對，左塊 1 步與右段 2 步交錯，`dp[1][6]` = 1 × 1 × C(3, 1) = 3，與範例輸出相同。')
    assert {q for q in DP if q[1] > q[0]} == done
    return s
