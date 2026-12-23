"""2215 Monotone Subsequences：切成長度 k 的段再反過來；(inc, dec) 放進 k×k 的方格證明 n > k^2 無解。"""
import itertools

from viz import C, Scene


def _build(n, k):
    """與程式相同，回傳每一段；無解時回傳 None。"""
    if n > k * k:
        return None
    return [list(range(min(l + k - 1, n), l - 1, -1)) for l in range(1, n + 1, k)]


def _inc_dec(p):
    out = []
    for j, x in enumerate(p):
        inc = 1 + max((out[i][0] for i in range(j) if p[i] < x), default=0)
        dec = 1 + max((out[i][1] for i in range(j) if p[i] > x), default=0)
        out.append((inc, dec))
    return out


def _longest(p):
    return max(max(d) for d in _inc_dec(p))


def _check():
    for n in range(1, 8):
        for k in range(1, n + 1):
            segs = _build(n, k)
            if segs:
                p = sum(segs, [])
                assert sorted(p) == list(range(1, n + 1)) and _longest(p) == k
            else:
                assert all(_longest(p) != k for p in itertools.permutations(range(1, n + 1)))


_check()


def blocks():
    segs = _build(8, 3)
    p = sum(segs, [])
    assert p == [3, 2, 1, 6, 5, 4, 8, 7] and _inc_dec(p)[-1][0] == 3 and _longest(p) == 3
    s = Scene('n = 8、k = 3 的排列 3 2 1 6 5 4 8 7：三段的高度一段比一段高，每段內部由左到右下降；遞增子序列 1、4、7 每段取一個，遞減子序列 3、2、1 都在第一段')
    X, BASE, U, W, G = 90, 222, 22, 46, 16
    cx = lambda i: X + i * (W + G) + W / 2
    top = lambda i: BASE - p[i] * U
    i0 = 0
    for k, seg in enumerate(segs):
        a, b = X + i0 * (W + G) - 7, X + (i0 + len(seg) - 1) * (W + G) + W + 7
        s.rect(a, BASE - max(seg) * U - 32, b - a, max(seg) * U + 64, fill=C.PAPER, stroke=C.V, sw=2.2, rx=10)
        s.label((a + b) / 2, BASE + 48, f'第 {k + 1} 段', fs=15, fill=C.V, fw=700)
        i0 += len(seg)
    up, down = [p.index(v) for v in (1, 4, 7)], [p.index(v) for v in (3, 2, 1)]
    for i, v in enumerate(p):
        s.rect(cx(i) - W / 2, top(i), W, v * U, fill=C.PAPER2, stroke=C.LINE2, sw=1.2, rx=4)
        s.mono(cx(i), BASE + 15, v, fs=18, fill=C.INK, fw=600)
    for ids, col in ((up, C.T), (down, C.O)):
        s.path('M' + ' L'.join(f'{cx(i)} {top(i)}' for i in ids), stroke=col, sw=3)
        for i in ids:
            s.circle(cx(i), top(i), 5.5, fill=col, stroke=C.PAPER, sw=1.6)
    s.line(X - 16, BASE, cx(7) + W / 2 + 16, BASE, stroke=C.LINE2, sw=1.6)
    x0 = cx(7) + W / 2 + 34
    s.label(x0, 74, '遞增：每段一個', fs=15, fill=C.T, anchor='start', fw=700)
    s.label(x0, 96, '最長 3 = 段數', fs=14, fill=C.T, anchor='start')
    s.label(x0, 146, '遞減：不跨段', fs=15, fill=C.O, anchor='start', fw=700)
    s.label(x0, 168, '最長 3 = 段長', fs=14, fill=C.O, anchor='start')
    return s


def differ():
    s = Scene('前面的數字 p_i 與後面的數字 p_j：p_j 比較大時，可以接在以 p_i 結尾的遞增子序列後面；p_j 比較小時，可以接在以 p_i 結尾的遞減子序列後面')
    for k, big in enumerate((True, False)):
        x0 = 20 + k * 380
        col, light = (C.T, C.TL) if big else (C.O, C.OL)
        s.label(x0 + 160, 12, '後面的數字比較大' if big else '後面的數字比較小', fs=16, fw=700, fill=col)
        ys = [168, 140, 112, 60] if big else [60, 88, 116, 168]
        xs = [x0 + 30, x0 + 92, x0 + 170, x0 + 280]
        s.path('M' + ' L'.join(f'{x} {y}' for x, y in zip(xs[:3], ys[:3])), stroke=col, sw=2.6)
        s.arrow(xs[2] + 20, ys[2] + (-9 if big else 9), xs[3] - 23, ys[3] + (10 if big else -10), stroke=C.V, sw=2.8, head=10)
        for x, y in zip(xs[:2], ys[:2]):
            s.circle(x, y, 8, fill=light, stroke=col, sw=2)
        for x, y, t in ((xs[2], ys[2], '前'), (xs[3], ys[3], '後')):
            s.circle(x, y, 17, fill=light if t == '前' else C.V, stroke=col if t == '前' else C.V, sw=2.2)
            s.label(x, y, t, fs=15, fw=700, fill=col if t == '前' else '#fff')
        name = 'inc' if big else 'dec'
        s.label(x0 + 100, 212, f'以「前」結尾，{name} 個數字', fs=14, fill=col)
        s.label(x0 + 280, 212, f'{name} 至少多 1', fs=14, fill=C.V, fw=700)
    return s


def full():
    p, k = [2, 1, 4, 5, 3], 2
    pairs = _inc_dec(p)
    assert pairs == [(1, 1), (1, 2), (2, 1), (3, 1), (2, 2)] and len(set(pairs)) == 5
    s = Scene('範例 n = 5、k = 2 無解的原因：排列 2 1 4 5 3 的數對依序是 (1, 1)、(1, 2)、(2, 1)、(3, 1)、(2, 2)，方框只有 4 格，5 落在框外')
    a = s.arr(74, 40, p, size=46, gap=8, fs=20, index=False, style='plain')
    s.label(60, a[1].cy, '排列', fs=14, fill=C.MUTED, anchor='end')
    ri = s.arr(74, 110, [''] * 5, size=46, gap=8, h=34, fs=17, index=False, style='ghost')
    rd = s.arr(74, 150, [''] * 5, size=46, gap=8, h=34, fs=17, index=False, style='ghost')
    s.label(60, ri[1].cy, 'inc', fs=16, fill=C.T, anchor='end', mono=True)
    s.label(60, rd[1].cy, 'dec', fs=16, fill=C.O, anchor='end', mono=True)
    ta = s.label(74, 212, '', fs=15, fill=C.T, anchor='start', fw=700)
    tb = s.label(74, 236, '', fs=15, fill=C.O, anchor='start', fw=700)
    X, Y, Z = 446, 146, 58
    cell = {}
    for i in range(1, 4):
        for d in range(1, 3):
            inside = i <= k
            cell[i, d] = s.cell(X + (i - 1) * Z, Y - (d - 1) * Z, Z - 6, Z - 6, '', 'plain' if inside else 'ghost', fs=22)
        s.mono(X + (i - 1) * Z + (Z - 6) / 2, Y + Z + 8, i, fs=15, fill=C.MUTED)
    for d in range(1, 3):
        s.mono(X - 20, Y - (d - 1) * Z + (Z - 6) / 2, d, fs=15, fill=C.MUTED)
    s.label(X + 81, Y + Z + 32, 'inc', fs=16, fill=C.T, mono=True)
    s.label(X - 50, Y - Z / 2 + (Z - 6) / 2, 'dec', fs=16, fill=C.O, mono=True)
    s.rect(X - 6, Y - Z - 6, 2 * Z + 6, 2 * Z + 6, fill='none', stroke=C.V, sw=2.6, rx=10)
    s.label(X + 55, Y - Z - 22, 'k = 2：只有 4 格', fs=15, fill=C.V, fw=700)
    s.step('由左往右為每個數字算出 `inc` 與 `dec`，再把數字放進右側第 `inc` 行、高度 `dec` 的格子。兩者都不超過 k = 2 時，格子在紫框內。')

    def chain(j, up):
        """以 p[j] 結尾的一條最長子序列（位置，從 0 開始）。"""
        best = {}
        for i in range(j + 1):
            c = [best[t] for t in range(i) if (p[t] < p[i]) == up]
            best[i] = max(c, key=len, default=[]) + [i]
        return best[j]

    caps = [
        '2 是第一個數字，前面沒有可以接的數字，所以 `inc` = 1、`dec` = 1，放進 (1, 1)。',
        '1 比前面的 2 小，遞減子序列 2、1 的長度是 2，所以 `dec` = 2，放進 (1, 2)。',
        '4 可以接在 2 的後面，`inc` = 2；前面沒有比 4 大的數字，`dec` = 1，放進 (2, 1)。',
        '5 可以接在 2、4 的後面，`inc` = 3，超過 k = 2，落在紫框外。這就是長度 3 的遞增子序列 2、4、5。',
        '3 接在 2 的後面，`inc` = 2；接在 4 的後面，`dec` = 2，放進 (2, 2)。五個數對都不同，但框內只有 4 格。',
    ]
    for j, x in enumerate(p):
        for t in range(1, 6):
            a[t].style('plain')
        ci, cd = chain(j, True), chain(j, False)
        assert (len(ci), len(cd)) == pairs[j]
        a[j + 1].style('on')
        ta.set(text='遞增：' + '、'.join(str(p[t]) for t in ci))
        tb.set(text='遞減：' + '、'.join(str(p[t]) for t in cd))
        ri[j + 1].text(pairs[j][0]).style('teal' if pairs[j][0] <= k else 'bad')
        rd[j + 1].text(pairs[j][1]).style('warm')
        for q in cell.values():
            if q.st == 'on':
                q.style('soft')
        cell[pairs[j]].text(x).style('on' if pairs[j][0] <= k else 'badfill')
        s.step(caps[j])
    return s


def run():
    tests = [(5, 3), (5, 2), (7, 7)]
    s = Scene('範例三筆測資：n = 5、k = 3 輸出 3 2 1 5 4；n = 5、k = 2 輸出 IMPOSSIBLE；n = 7、k = 7 輸出 7 6 5 4 3 2 1')
    ops = s.ops(500, 30, [f'{n} {k}' for n, k in tests], w=64, heads=('n k', '輸出'), fs=16)
    up = s.arr(70, 30, [1, 2, 3, 4, 5, '', ''], size=46, gap=8, fs=20, index=False, style='plain')
    lab1 = s.label(56, up[1].cy, '數字', fs=14, fill=C.MUTED, anchor='end')
    lo = s.arr(70, 136, [''] * 7, size=46, gap=8, fs=20, index=False, style='ghost')
    lab2 = s.label(56, lo[1].cy, '排列', fs=14, fill=C.MUTED, anchor='end')
    fr = up.frame(1, 0, color=C.V)
    pl, pr = up.pointer(1, 'l').hide(), up.pointer(3, 'r').hide()
    note = s.label(70, 212, '', fs=16, fill=C.INK3, anchor='start', fw=700, op=1)
    for i in (6, 7):
        up[i].hide()
        lo[i].hide()
    ops.now(0)
    note.set(text='5 ≤ 3 × 3，有解')
    s.step('第一筆 n = 5、k = 3。5 不超過 k^2 = 9，所以有解。把 1 到 5 每 3 個切成一段。')
    segs = _build(5, 3)
    assert segs == [[3, 2, 1], [5, 4]]
    note.set(text='')
    up.fit(fr, 1, 3)
    up.style(1, 3, 'soft')
    for i, v in enumerate(segs[0], 1):
        lo[i].text(v).style('soft')
    pl.show()
    pr.show()
    s.step('第一段由 `l` = 1 到 `r` = 3，由大到小輸出 3、2、1。')
    up.style(1, 3, 'dim')
    lo.style(1, 3, 'plain')
    up.fit(fr, 4, 5)
    up.style(4, 5, 'soft')
    up.point(pl, 4)
    up.point(pr, 5)
    for i, v in enumerate(segs[1], 4):
        lo[i].text(v).style('soft')
    s.step('`l` = 4，這一段只剩 2 個數字，`r` 取 6 與 n = 5 的較小值 5，輸出 5、4。')
    p = sum(segs, [])
    assert max(i for i, _ in _inc_dec(p)) == 2 and max(d for _, d in _inc_dec(p)) == 3
    up.fit(fr, 1, 0)
    pl.hide()
    pr.hide()
    up.style(4, 5, 'dim')
    lo.style(1, 3, 'warm')
    lo.style(4, 5, 'plain')
    note.set(text='最長遞減 3、2、1；最長遞增例如 1、4')
    ops.out(0, '3 2 1 5 4')
    s.step('最長遞減子序列是橙色的 3、2、1，長度 3；遞增子序列每段最多取一個，長度 2。較長的是 3，恰好等於 k。')
    ops.now(1)
    for i in range(1, 6):
        up[i].style('plain')
        lo[i].text('').style('ghost')
    note.set(text='5 > 2 × 2，無解', fill=C.R)
    ops.out(1, 'IMPOSSIBLE', C.R)
    s.step('第二筆 n = 5、k = 2。5 超過 k^2 = 4，任何排列都有長度 3 的單調子序列，直接輸出 `IMPOSSIBLE`。')
    ops.now(2)
    segs = _build(7, 7)
    assert segs == [[7, 6, 5, 4, 3, 2, 1]]
    note.set(text='最長遞減 7，最長遞增 1', fill=C.INK3)
    for i in range(1, 8):
        up[i].show()
        up[i].text(i).style('dim')
        lo[i].show()
        lo[i].text(segs[0][i - 1]).style('warm')
    ops.out(2, '7 6 5 4 3 2 1')
    s.step('第三筆 n = 7、k = 7。只有一段，整段由大到小輸出，最長遞減子序列就是全部 7 個數字。')
    return s
