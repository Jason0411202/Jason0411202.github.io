"""3157 Collecting Numbers Distribution：回合數等於位置序列 q 的遞增段數，再以插入最大數的方式計數。"""
from itertools import permutations
from math import factorial

from viz import C, Scene, sub

A = [3, 1, 4, 5, 2]
TINT = [(C.VL, C.VM, C.V), (C.TL, C.TM, C.T)]


def _q(a):
    return [a.index(v) + 1 for v in range(1, len(a) + 1)]


def _runs(p):
    out = [[p[0]]]
    for x, y in zip(p, p[1:]):
        if y > x:
            out[-1].append(y)
        else:
            out.append([y])
    return out


def _rounds(a):
    """照題目的規則模擬，回傳每一回合收集的 (位置, 數字)。"""
    nxt, out = 1, []
    while nxt <= len(a):
        got = []
        for i, v in enumerate(a, 1):
            if v == nxt:
                got.append((i, v))
                nxt += 1
        out.append(got)
    return out


for _n in range(1, 7):
    for _p in permutations(range(1, _n + 1)):
        assert len(_rounds(list(_p))) == len(_runs(_q(list(_p))))


def _dp(n):
    """dp[m][k]，與程式的遞迴式相同。"""
    dp = {1: {0: 0, 1: 1, 2: 0}}
    for m in range(2, n + 1):
        dp[m] = {0: 0, m + 1: 0}
        for k in range(m, 0, -1):
            dp[m][k] = k * dp[m - 1].get(k, 0) + (m - k + 1) * dp[m - 1][k - 1]
    return dp


DP = _dp(7)
for _n in range(1, 8):
    _c = [0] * (_n + 1)
    for _p in permutations(range(1, _n + 1)):
        _c[len(_runs(_p))] += 1
    assert _c[1:] == [DP[_n][k] for k in range(1, _n + 1)] and sum(_c) == factorial(_n)
assert [DP[3][k] for k in (1, 2, 3)] == [1, 4, 1]


def rounds():
    """兩回合各自由左往右走，收集到的位置就是 q 的兩段。"""
    s = Scene('陣列 3 1 4 5 2：第 1 回合在位置 2、5 收集 1、2，第 2 回合在位置 1、3、4 收集 3、4、5，位置依序是 2 5 1 3 4')
    u, gap, X = 58, 12, 122
    a = s.arr(X, 26, A, size=u, gap=gap, h=46, style='plain', fs=20, index=False)
    for i in range(1, 6):
        s.mono(a.cx(i), 12, i, fs=15, fill=C.MUTED)
    s.label(X - 22, 49, '陣列', fs=15, fill=C.MUTED, anchor='end')
    s.label(X - 22, 12, '位置', fs=15, fill=C.MUTED, anchor='end')
    R = _rounds(A)
    assert [[p for p, _ in r] for r in R] == [[2, 5], [1, 3, 4]]
    for k, r in enumerate(R):
        y = 100 + k * 50
        fill, line, col = TINT[k]
        s.label(X - 22, y, f'第 {k + 1} 回合', fs=15, fill=col, anchor='end', fw=700)
        s.arrow(X - 6, y, a.cx(5) + 48, y, stroke=line, sw=3, head=10)
        for i, v in r:
            s.circle(a.cx(i), y, 16, fill=col, stroke=C.PAPER, sw=2)
            s.mono(a.cx(i), y, v, fs=17, fill=C.WHITE, fw=700)
        s.label(a.cx(5) + 62, y, f'收集 {"、".join(str(v) for _, v in r)}', fs=15, fill=col, anchor='start', fw=700)
    q = _q(A)
    y = 206
    s.line(X - 90, y - 20, X + 5 * (u + gap) + 150, y - 20, stroke=C.LINE, sw=1.2)
    s.label(X - 22, y + 14, '收集順序', fs=15, fill=C.MUTED, anchor='end')
    s.label(X - 22, y + 48, '位置 q', fs=15, fill=C.INK, anchor='end', fw=700)
    x, v = X, 1
    for k, run in enumerate(_runs(q)):
        x0 = x
        for w in run:
            s.mono(x + u / 2, y + 14, v, fs=15, fill=C.MUTED)
            s.cell(x, y + 28, u, 42, w, ('pale', 'teal')[k], fs=20)
            x += u + 4
            v += 1
        s.brace(x0, x - 4, y + 78, f'第 {k + 1} 段', color=TINT[k][2], fs=15, fw=700)
        x += 26
    return s


def bijection():
    """由 q 還原陣列：把數字 v 放到第 q_v 格。"""
    s = Scene('由 q = 2 5 1 3 4 還原陣列 3 1 4 5 2：數字 v 放到第 q_v 個位置')
    q = _q(A)
    u, gap, X = 58, 26, 150
    s.label(X - 24, 12, '數字 v', fs=15, fill=C.MUTED, anchor='end')
    s.label(X - 24, 48, '位置 q', fs=15, fill=C.INK, anchor='end', fw=700)
    s.label(X - 24, 188, '陣列', fs=15, fill=C.INK, anchor='end', fw=700)
    s.label(X - 24, 226, '位置', fs=15, fill=C.MUTED, anchor='end')
    cx = [X + i * (u + gap) + u / 2 for i in range(5)]
    run = [0, 0, 1, 1, 1]
    back = [0] * 5
    for v in range(1, 6):
        col, st = TINT[run[v - 1]][2], ('pale', 'teal')[run[v - 1]]
        s.arrow(cx[v - 1], 72, cx[q[v - 1] - 1], 162, stroke=col, sw=2.2, head=9)
        s.mono(cx[v - 1], 12, v, fs=16, fill=C.INK, fw=700)
        s.cell(cx[v - 1] - u / 2, 27, u, 42, q[v - 1], st, fs=20)
        s.cell(cx[q[v - 1] - 1] - u / 2, 167, u, 42, v, st, fs=20)
        back[q[v - 1] - 1] = v
    for i in range(5):
        s.mono(cx[i], 226, i + 1, fs=16, fill=C.MUTED)
    assert back == A
    s.mono(cx[4] + 56, 48, f'q{sub(1)} = 2：1 放在第 2 格', fs=15, fill=C.V, anchor='start', fw=600)
    return s


def _perm(s, x, y, p, new=None, u=32, h=32, gap=8, fs=17):
    """把排列依遞增段分成幾塊畫出來，new 是剛插入的數。回傳右端的 x。"""
    for k, run in enumerate(_runs(p)):
        fill, line, col = TINT[k % 2]
        w = len(run) * u
        s.rect(x, y, w, h, fill=fill, stroke=line, sw=1.5, rx=7)
        for i, v in enumerate(run):
            if v == new:
                s.rect(x + i * u + 3, y + 3, u - 6, h - 6, fill=C.O, stroke='none', sw=0, rx=5)
            s.mono(x + (i + .5) * u, y + h / 2, v, fs=fs, fill=C.WHITE if v == new else col, fw=700)
        x += w + gap
    return x - gap


def _ins(p, m):
    """把 m 插入每一個空隙，回傳 (空隙是不是段尾之後, 結果) 的清單。"""
    ends, n = set(), 0
    for r in _runs(p):
        n += len(r)
        ends.add(n)
    out = []
    for g in range(len(p) + 1):
        r = list(p[:g]) + [m] + list(p[g:])
        assert len(_runs(r)) == len(_runs(p)) + (0 if g in ends else 1)
        out.append((g in ends, r))
    return out


def insert():
    """2 5 1 3 4 插入 6 的六個空隙：段尾之後兩個，其餘四個。"""
    p, m = [2, 5, 1, 3, 4], 6
    s = Scene('排列 2 5 1 3 4 有 2 段，插入 6 有 6 個空隙：插在段尾之後的 2 個段數不變，其餘 4 個段數變成 3')
    res = _ins(p, m)
    same, more = [r for e, r in res if e], [r for e, r in res if not e]
    assert (len(same), len(more)) == (2, 4) and len(_runs(p)) == 2
    u, x0, y0 = 46, 236, 18
    s.label(x0 - 22, y0 + 22, '原本的排列', fs=15, fill=C.INK, anchor='end', fw=700)
    x, gaps = x0, [x0 - 13]
    for k, run in enumerate(_runs(p)):
        fill, line, col = TINT[k]
        s.rect(x, y0, len(run) * u, 44, fill=fill, stroke=line, sw=1.6, rx=8)
        for i, v in enumerate(run):
            s.mono(x + (i + .5) * u, y0 + 22, v, fs=20, fill=col, fw=700)
            if i + 1 < len(run):
                gaps.append(x + (i + 1) * u)
        x += len(run) * u
        gaps.append(x + 13)
        x += 26
    for (e, _), gx in zip(res, gaps):
        col = C.G if e else C.O
        s.path(f'M{gx:g} {y0 + 50:g} l-6 11 h12 z', fill=col, stroke=col, sw=1)
    s.label(x0 - 32, y0 + 57, '6 個空隙', fs=15, fill=C.MUTED, anchor='end')
    yy = 116
    for X, t, col, rows in ((20, '段尾之後：段數不變', C.G, same), (372, '其他空隙：段數加 1', C.O, more)):
        s.label(X, yy, t, fs=16, fill=col, anchor='start', fw=700)
        for i, r in enumerate(rows):
            y = yy + 20 + i * 44
            e = _perm(s, X, y, r, m, u=34, h=34, gap=10)
            s.label(max(e, X + 6 * 34 + 20) + 14, y + 17, f'{len(_runs(r))} 段', fs=15, fill=col, anchor='start', fw=700)
    s.label(20, yy + 20 + 2 * 44 + 26, 'k = 2 段時有 2 個', fs=15, fill=C.G, anchor='start', fw=600)
    s.label(20, yy + 20 + 2 * 44 + 52, '其餘 6 - 2 = 4 個', fs=15, fill=C.O, anchor='start', fw=600)
    s.line(352, yy - 8, 352, yy + 194, stroke=C.LINE, sw=1.2)
    return s


def run():
    """n = 3：每一格由上方兩格各乘上空隙數，右邊列出實際的排列。"""
    s = Scene('dp 表由第 1 列填到第 3 列，每一格由上方與左上方各乘上空隙數相加，右側列出插入後的排列，第 3 列是 1、4、1')
    n, cw, ch, gap, gy = 3, 60, 42, 26, 46
    t = s.table(0, 22, [[''] * n for _ in range(n)], w=cw, h=ch, gap=gap, gapy=gy, rows=[f'm = {m}' for m in range(1, n + 1)], cols=[f'k = {k}' for k in range(1, n + 1)], style='ghost', fs=19)
    for m in range(1, n + 1):
        for k in range(1, n + 1):
            t[m, k].style('idle')
            if k > m:
                t[m, k].hide()
    s.label((t.x + t.right) / 2, 4, 'k 是遞增段的數量', fs=14, fill=C.MUTED, fw=600)
    px = t.right + 46
    s.line(px - 24, 8, px - 24, t.bottom, stroke=C.LINE, sw=1.2)
    s.label(px, 6, '實際的排列', fs=15, fill=C.INK, anchor='start', fw=700)
    perms = {1: [(1,)]}
    for m in range(2, n + 1):
        perms[m] = [tuple(r) for p in perms[m - 1] for _, r in _ins(p, m)]
        assert sorted(perms[m]) == sorted(permutations(range(1, m + 1)))
    first = s.g(px, 0, op=1)
    _perm(first, 0, 40, [1])
    first.label(48, 56, '1 段', fs=15, fill=C.V, anchor='start', fw=600)
    pan, arrows, seen = {}, {}, []
    for m in range(2, n + 1):
        for k in range(m, 0, -1):
            g, y, cnt = s.g(px, 0, op=1), 40, 0
            for src, end, col, txt in ((k, True, C.G, '插在段尾之後'), (k - 1, False, C.O, '插在其他空隙')):
                ps = [p for p in perms[m - 1] if len(_runs(p)) == src]
                if not ps:
                    continue
                g.label(0, y, txt, fs=15, fill=col, anchor='start', fw=700)
                y += 18
                for p in ps:
                    rs = [r for e, r in _ins(p, m) if e == end]
                    assert len(rs) == (k if end else m - k + 1) and all(len(_runs(r)) == k for r in rs)
                    x = _perm(g, 0, y, p, u=28, h=30, gap=7, fs=16)
                    g.arrow(x + 8, y + 15, 100, y + 15, stroke=C.INK3, sw=1.6, head=7)
                    x = 110
                    for r in rs:
                        x = _perm(g, x, y, r, m, u=28, h=30, gap=7, fs=16) + 24
                        cnt += 1
                        seen.append(tuple(r))
                    y += 42
                y += 16
            assert cnt == DP[m][k]
            g.hide()
            pan[m, k] = g
            ar = []
            if k <= m - 1:
                ar.append((s.arrow(t[m - 1, k].cx, t[m - 1, k].y + ch + 3, t[m, k].cx, t[m, k].y - 3, stroke=C.G, sw=2.4, head=8, op=1),
                           s.mono(t[m, k].cx + 8, t[m, k].y - gy / 2 + 2, f'×{k}', fs=16, fill=C.G, anchor='start', fw=700, op=1)))
            if k >= 2:
                p, q = t[m - 1, k - 1], t[m, k]
                ar.append((s.arrow(p.x + cw - 2, p.y + ch + 3, q.x + 6, q.y - 3, stroke=C.O, sw=2.4, head=8, op=1),
                           s.mono(p.x + cw - 4, q.y - gy / 2 + 6, f'×{m - k + 1}', fs=16, fill=C.O, anchor='end', fw=700, op=1)))
            for a, b in ar:
                a.hide()
                b.hide()
            arrows[m, k] = ar
    assert sorted(seen) == sorted(perms[2] + perms[3])
    last = s.g(px, 0, op=1)
    last.label(56, 40, '排列 q', fs=15, fill=C.V, anchor='start', fw=700)
    last.label(224, 40, '還原的陣列', fs=15, fill=C.INK3, anchor='start', fw=700)
    for i, q in enumerate(sorted(perms[3], key=lambda p: (len(_runs(p)), p))):
        y = 56 + i * 34
        a = [q.index(v) + 1 for v in (1, 2, 3)]
        assert _q(a) == list(q) and len(_rounds(a)) == len(_runs(q))
        last.label(0, y + 13, f'{len(_runs(q))} 段', fs=15, fill=C.INK3, anchor='start', fw=600)
        x = _perm(last, 56, y, q, u=28, h=27, gap=7, fs=15)
        last.arrow(max(x, 154) + 10, y + 13, 212, y + 13, stroke=C.INK3, sw=1.6, head=7)
        last.mono(224, y + 13, f'[{",".join(map(str, a))}]', fs=16, fill=C.INK, anchor='start', fw=600)
    last.hide()
    ex = s.mono(t.x, t.bottom + 28, '', fs=17, fill=C.INK, anchor='start', fw=700)
    t[1, 1].text(1)
    t[1, 1].style('on')
    s.step('第 m 列是 1 到 m 的排列，依遞增段的數量 k 計數。m = 1 只有一個排列，1 段，`dp[1][1]` = 1。右邊的方塊是一個遞增段。')
    cap = {
        (2, 2): '把 2 插入排列 1。插在開頭是其他空隙，段數變成 2，有 1 個。每一列由右往左填，先填 k = 2。',
        (2, 1): '2 插在 1 的後面，也就是段尾之後，段數仍然是 1，`dp[2][1]` = 1。',
        (3, 3): '3 段的排列只能由 2 段的排列 2 1 得到。3 個空隙扣掉 2 個段尾，剩下 1 個，`dp[3][3]` = 1。',
        (3, 2): '兩個來源：2 段的 2 1 有 2 個段尾，1 段的 1 2 有 3 - 1 = 2 個其他空隙。2 × 1 + 2 × 1 = 4。',
        (3, 1): '1 段的排列 1 2 只有 1 個段尾，插入後是 1 2 3，`dp[3][1]` = 1。',
    }
    prev = first
    old = []
    for m in range(2, n + 1):
        for k in range(m, 0, -1):
            prev.hide()
            for a in old:
                a.hide()
            for i in range(1, n + 1):
                for j in range(1, i + 1):
                    if t[i, j].t is not None and (i < m or i == m and j > k):
                        t[i, j].style('plain')
            old = [x for pair in arrows[m, k] for x in pair]
            terms = []
            if k <= m - 1:
                t[m - 1, k].style('ok')
                terms.append(f'{k} × {DP[m - 1][k]}')
            if k >= 2:
                t[m - 1, k - 1].style('warm')
                terms.append(f'{m - k + 1} × {DP[m - 1][k - 1]}')
            for a in old:
                a.show()
            prev = pan[m, k].show()
            ex.set(text=f'dp[{m}][{k}] = ' + ' + '.join(terms) + f' = {DP[m][k]}')
            s.phase(700)
            t[m, k].text(DP[m][k])
            t[m, k].style('on')
            s.step(cap[m, k])
    prev.hide()
    for a in old:
        a.hide()
    for j in (1, 2):
        t[2, j].style('plain')
    for k in (1, 2, 3):
        t[3, k].style('okfill')
    last.show()
    ex.set(text='n = 3 的答案：1、4、1', fill=C.G)
    s.step('第 3 列的 1、4、1 就是範例的答案，合計 6 個排列。右邊把每個排列 q 還原成陣列，段數就是題目中的回合數。')
    return s


def inplace():
    """同一個陣列更新 dp[3] 的瞬間：由大到小用到舊的 dp[2]，由小到大用到已被覆蓋的值。"""
    s = Scene('由第 3 列更新成第 4 列、正要計算 dp[3] 時：k 由大到小仍讀得到舊的 dp[2] = 4，由小到大時 dp[2] 已經變成 11')
    m, k = 4, 3
    for X, down in ((0, True), (376, False)):
        dp = [0] + [DP[3].get(i, 0) for i in range(1, 5)]
        new = set()
        for i in (range(m, k, -1) if down else range(1, k)):
            dp[i] = i * dp[i] + (m - i + 1) * dp[i - 1]
            new.add(i)
        a, b = dp[k], dp[k - 1]
        v = k * a + (m - k + 1) * b
        assert (v == DP[m][k] == 11) == down and v == (11 if down else 25)
        col = C.G if down else C.R
        s.label(X + 168, 10, 'k 由大到小' if down else 'k 由小到大', fs=17, fill=col, fw=700)
        s.mark(X + 168 + 58, 10, down, r=10)
        for i in range(1, 5):
            x = X + 30 + (i - 1) * 72
            s.mono(x + 30, 42, f'dp[{i}]', fs=14, fill=C.MUTED)
            bad = not down and i == k - 1
            s.cell(x, 54, 60, 44, dp[i], 'bad' if bad else 'pale' if i in new else 'plain', fs=20)
            s.label(x + 30, 112, '新' if i in new else '舊', fs=14, fill=C.R if bad else C.V if i in new else C.INK3, fw=700)
        for i, kk in ((k - 1, m - k + 1), (k, k)):
            x = X + 30 + (i - 1) * 72 + 30
            s.arrow(x, 126, X + 30 + (k - 1) * 72 + 30 - (16 if i < k else 0), 166, stroke=C.R if not down and i < k else C.INK3, sw=2, head=8)
            s.mono(x - (4 if i < k else -10), 148, f'×{kk}', fs=15, fill=C.R if not down and i < k else C.INK3, anchor='end' if i < k else 'start', fw=700)
        s.mono(X + 168, 186, f'dp[3] = 2 × {b} + 3 × {a} = {v}', fs=17, fill=col, fw=700)
        s.label(X + 168, 212, '兩格都還是第 3 列的值' if down else 'dp[2] 已經是第 4 列的值', fs=15, fill=col, fw=600)
    s.line(356, 4, 356, 218, stroke=C.LINE, sw=1.2)
    return s
