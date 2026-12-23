"""3138 All Palindromes：每個中心只把最長的迴文記在結尾位置，再由右往左去掉頭尾，補上較短的迴文。"""
from viz import C, Scene

TEXT = 'ababbababaa'
OUT = [1, 1, 3, 3, 2, 4, 6, 8, 5, 5, 2]


def _manacher(s):
    t = '#' + ''.join(c + '#' for c in s)
    m, l, r = len(t), 0, -1
    p = [0] * m
    for i in range(m):
        k = min(p[l + r - i], r - i + 1) if i <= r else 1
        while i - k >= 0 and i + k < m and t[i - k] == t[i + k]:
            k += 1
        p[i] = k
        if i + k - 1 > r:
            l, r = i - k + 1, i + k - 1
    return p


def _solve(s):
    """AC 程式的步驟：每個中心的 (起點, 結尾, 長度)、記錄之後的 ans、傳遞之後的 ans。"""
    n, p = len(s), _manacher(s)
    ans, rec = [1] * n, []
    for i, q in enumerate(p):
        L = q - 1
        if L == 0:
            continue
        a = (i - q + 1) // 2
        e = a + L - 1
        assert s[a:e + 1] == s[a:e + 1][::-1]
        ans[e] = max(ans[e], L)
        rec.append((a, e, L))
    mid = ans[:]
    for e in range(n - 2, -1, -1):
        ans[e] = max(ans[e], ans[e + 1] - 2)
    assert ans == [max(e - a + 1 for a in range(e + 1) if s[a:e + 1] == s[a:e + 1][::-1]) for e in range(n)]
    return rec, mid, ans


def _span(b, arr, u, v, text=None):
    """讓長條 b 蓋住第 u 到 v 格。"""
    x1, x2 = arr.cx(u) - arr.size / 2, arr.cx(v) + arr.size / 2
    b.move(x1)
    b.resize(x2 - x1).show()
    if text is not None:
        b.text(text)
    return b


def nested():
    """同一個中心的迴文一層包著一層，每往內一層，結尾往左一格、長度少 2。"""
    rec, _, ans = _solve(TEXT)
    a0, e0, L0 = max(rec, key=lambda q: q[2])
    assert (a0, e0, L0) == (0, 7, 8)
    s = Scene('範例中以 s[3] 與 s[4] 之間為中心的迴文：ababbaba、babbab、abba、bb，結尾依序是 7、6、5、4，長度依序是 8、6、4、2')
    size, gap, x = 40, 5, 40
    top = s.arr(x, 20, list(TEXT), first=0, size=size, gap=gap, name='s', fs=18)
    top.style(e0 + 1, len(TEXT) - 1, 'dim')
    ex, lx = top.cx(len(TEXT) - 1) + 62, top.cx(len(TEXT) - 1) + 138
    s.label(ex, 40, '結尾', fs=14, fill=C.MUTED)
    s.label(lx, 40, '長度', fs=14, fill=C.MUTED)
    mid = top.cx(3) + (size + gap) / 2
    y, a, e, step = 104, a0, e0, 52
    ends = []
    while a < e:
        w = TEXT[a:e + 1]
        assert w == w[::-1]
        if a > a0:
            for k in (a - 1, e + 1):
                s.cell(top.cx(k) - size / 2, y, size, 34, TEXT[k], 'ghost', 17)
            for cx, d in ((ex, 1), (lx, 2)):
                s.arrow(cx, y - 24, cx, y - 1, stroke=C.O, sw=1.8, head=5)
                s.mono(cx + 10, y - 13, f'-{d}', fs=14, fill=C.O, anchor='start', fw=700)
        for k in range(a, e + 1):
            s.cell(top.cx(k) - size / 2, y, size, 34, TEXT[k], 'on' if k == e else 'pale', 17)
        s.mono(ex, y + 12, e, fs=18, fw=700, fill=C.V)
        s.mono(lx, y + 12, len(w), fs=18, fw=700)
        ends.append((e, len(w)))
        a, e, y = a + 1, e - 1, y + step
    assert ends == [(7, 8), (6, 6), (5, 4), (4, 2)] and all(ans[q] == v for q, v in ends)
    s.line(mid, 10, mid, y - 10, stroke=C.V, sw=1.8, dash='5 4')
    return s


def record():
    """每個中心的最長迴文畫成長條，把長度記在結尾的位置。"""
    rec, mid, ans = _solve(TEXT)
    n = len(TEXT)
    s = Scene('範例 ababbababaa 每個中心的最長迴文，長度記在結尾的位置並取最大值，得到 1 1 3 3 1 1 3 8 5 5 2')
    size, gap, x = 44, 6, 56
    long = [q for q in rec if q[2] > 1]
    assert [q for q in rec if q not in long] == [(k, k, 1) for k in (0, 3, 4, 9, 10)]
    h, step = 20, 26
    sy = len(long) * step + 14
    arr = s.arr(x, sy, list(TEXT), first=0, size=size, gap=gap, name='s', fs=19)
    ry = arr.low + 8
    row = s.cells(x, ry, [1] * n, size=size, gap=gap, h=36, fs=18)
    s.mono(x - 12, ry + 18, 'ans', fs=15, fill=C.MUTED, anchor='end')
    bars = []
    for k, (a, e, L) in enumerate(long):
        b = _span(s.cell(0, sy - 10 - h - k * step, 10, h, L, 'dim', 14, 5), arr, a, e)
        b.t.set(x=b.w / 2 + 14)
        b.dot = b.g.circle(b.w / 2, h / 2, 4, fill=C.LINE2, stroke='none', sw=0)
        bars.append(b)
    drop = s.arrow(0, 0, 0, 1, stroke=C.V, sw=2, head=6, op=1).hide()
    s.step('上方每條長條是一個中心的最長迴文，圓點是中心，數字是長度。下排的 `ans[e]` 要記錄結尾在 e 的最長迴文長度；單一字元就是迴文，所以先都填 1。')
    text = {
        (0, 2): '以 s[1] 為中心的是 aba，長度 3。長條的右端落在位置 2，所以把 3 記在 `ans[2]`。',
        (1, 3): '以 s[2] 為中心的是 bab，結尾在 3，`ans[3]` 記為 3。',
        (0, 7): '中心在 s[3] 與 s[4] 之間的是 ababbaba，長度 8，結尾在 7，`ans[7]` 記為 8。',
        (4, 6): '以 s[5] 為中心的是 bab，結尾在 6，`ans[6]` 記為 3。',
        (4, 8): '以 s[6] 為中心的是 babab，結尾在 8，`ans[8]` 記為 5。',
        (5, 9): '以 s[7] 為中心的是 ababa，結尾在 9，`ans[9]` 記為 5。',
        (7, 9): '以 s[8] 為中心的是 aba，結尾也在 9。長度 3 比已經記錄的 5 小，`ans[9]` 維持 5。',
        (9, 10): '中心在 s[9] 與 s[10] 之間的是 aa，長度 2，結尾在 10，`ans[10]` 記為 2。',
    }
    assert set(text) == {(a, e) for a, e, _ in long}
    now, prev = [1] * n, None

    def rest():
        """上一條長條與 ans 回到一般顏色。"""
        for c in arr:
            c.style('idle')
        if prev is not None:
            bars[prev].style('pale')
            bars[prev].dot.set(fill=C.V)
            row[long[prev][1]].style('pale')

    for k, (a, e, L) in enumerate(long):
        rest()
        b = bars[k]
        b.style('on')
        b.dot.set(fill=C.WHITE)
        arr.style(a, e, 'pale')
        arr[e].style('on')
        drop.to(arr.cx(e), b.y + h + 1, arr.cx(e), sy - 4).show()
        s.phase(800)
        if L > now[e]:
            now[e] = L
            row[e].text(L).style('warm')
        else:
            row[e].style('soft')
        s.step(text[a, e])
        prev = k
    assert now == mid == [1, 1, 3, 3, 1, 1, 3, 8, 5, 5, 2]
    rest()
    drop.hide()
    low = [e for e in range(n) if mid[e] != ans[e]]
    assert low == [4, 5, 6]
    for e in range(n):
        row[e].style('bad' if e in low else 'pale')
    s.step('其餘中心的最長迴文最多只有 1 個字元，不影響結果。紅色的三格仍然太小：結尾在 4 的 bb、在 5 的 abba、在 6 的 babbab，都包在 ababbaba 裡面。')
    return s


def spread():
    """由右往左，把結尾在 e + 1 的迴文去掉頭尾，得到結尾在 e 的候選。"""
    _, mid, ans = _solve(TEXT)
    n = len(TEXT)
    s = Scene('由右往左令 ans[e] 與 ans[e + 1] - 2 取較大值，位置 6、5、4 由 3、1、1 變成 6、4、2，得到 1 1 3 3 2 4 6 8 5 5 2')
    size, gap, x = 44, 6, 56
    s.legend(x, 6, [('teal', '結尾在 e + 1 的最長迴文'), ('warm', '去掉頭尾之後比較長，更新'), ('dim', '去掉的頭尾，或沒有比較長')], gap=18)
    sy = 92
    arr = s.arr(x, sy, list(TEXT), first=0, size=size, gap=gap, name='s', fs=19)
    ry = arr.low + 8
    row = s.cells(x, ry, mid, size=size, gap=gap, h=36, fs=18)
    s.mono(x - 12, ry + 18, 'ans', fs=15, fill=C.MUTED, anchor='end')
    src = s.cell(0, 28, 10, 22, '', 'teal', 14, 5).hide()
    cut = s.cell(0, 58, 10, 22, '', 'warm', 14, 5).hide()
    hop = s.arrow(0, 0, 10, 0, stroke=C.O, sw=2, bend=1, head=6, op=1).hide()
    calc = s.mono(0, ry + 68, '', fs=15, fw=700, fill=C.O, op=1).hide()
    cur = list(mid)
    row[n - 1].style('ok')
    s.step('`ans` 是上一個動畫記錄的結果，接著由右往左處理。最右邊的 `ans[10]` 沒有更右邊的位置可以參考，已經是答案，標成綠色。')
    text = {
        9: 'e = 9：結尾在 10 的 aa 去掉頭尾之後是空字串，2 - 2 = 0，`ans[9]` 維持 5。',
        8: 'e = 8：結尾在 9 的 ababa 去掉頭尾是 bab，結尾在 8，長度 5 - 2 = 3，比原本的 5 小，`ans[8]` 維持 5。',
        7: 'e = 7：結尾在 8 的 babab 去掉頭尾是 aba，長度 3，比原本的 8 小，`ans[7]` 維持 8。',
        6: 'e = 6：結尾在 7 的 ababbaba 去掉頭尾是 babbab，結尾在 6，長度 8 - 2 = 6，比原本的 3 大，`ans[6]` 更新為 6。',
        5: 'e = 5：結尾在 6 的 babbab 再去掉頭尾是 abba，長度 6 - 2 = 4，`ans[5]` 由 1 更新為 4。',
        4: 'e = 4：結尾在 5 的 abba 再去掉頭尾是 bb，長度 4 - 2 = 2，`ans[4]` 由 1 更新為 2。',
        3: 'e = 3：結尾在 4 的 bb 去掉頭尾之後是空字串，長度 0，`ans[3]` 維持 3。',
        0: 'e = 2、1、0：`ans[e + 1] - 2` 依序是 1、1、-1，都不比原本的 3、1、1 大，不必更新。',
    }
    for e in range(n - 2, -1, -1):
        L = cur[e + 1]
        a = e + 1 - L + 1
        fast = e in (2, 1)
        for c in arr:
            c.style('idle')
        for k in range(e + 1, n):
            row[k].style('ok')
        calc.hide()
        hop.hide()
        _span(cut, arr, a, e + 1).hide()
        _span(src, arr, a, e + 1, L)
        arr.style(a, e + 1, 'teal')
        s.phase(320 if fast else 700)
        w = TEXT[a:e + 2]
        assert w == w[::-1] and TEXT[a + 1:e + 1] == TEXT[a + 1:e + 1][::-1]
        better = L - 2 > cur[e]
        arr[a].style('dim')
        arr[e + 1].style('dim')
        if L - 2 > 0:
            _span(cut, arr, a + 1, e, L - 2)
            cut.style('warm' if better else 'dim')
        hop.to(row[e + 1].cx - 4, ry + 40, row[e].cx + 4, ry + 40, bend=26)
        hop.set(stroke=C.O if better else C.LINE2).show()
        calc.set(text=f'{L} - 2 = {L - 2}', x=(row[e + 1].cx + row[e].cx) / 2, fill=C.O if better else C.MUTED).show()
        if better:
            cur[e] = L - 2
            row[e].text(L - 2).style('warm')
        else:
            row[e].style('soft')
        if fast:
            s.phase(520)
        else:
            s.step(text[e])
    assert cur == ans == OUT
    for c in arr:
        c.style('idle')
    for c in row:
        c.style('okfill')
    for o in (src, cut, hop, calc):
        o.hide()
    s.step('全部處理完，`ans` 是 1 1 3 3 2 4 6 8 5 5 2，與範例輸出相同。第 i 個輸出是 `ans[i - 1]`。')
    return s
