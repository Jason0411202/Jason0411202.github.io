"""2110 Substring Distribution：每一列新增的子字串占據一段連續的長度，以差分把這一段的個數各加 1。"""
from viz import C, Scene

TEXT = 'abab'
OUT = [2, 2, 2, 1]


def _suffix_array(s):
    """AC 程式的倍增法：每一輪先排好第二關鍵字，再依第一關鍵字做穩定的計數排序。"""
    n = len(s)
    sa, rk, size = sorted(range(n), key=lambda p: s[p]), [0] * n, 1
    for a, b in zip(sa, sa[1:]):
        rk[b] = rk[a] + (s[a] < s[b])
    while rk[sa[-1]] < n - 1:
        order = list(range(n - size, n)) + [p - size for p in sa if p >= size]
        counter = [sum(v <= x for v in rk) for x in range(n)]
        for p in reversed(order):
            counter[rk[p]] -= 1
            sa[counter[rk[p]]] = p
        pair = [(rk[p], rk[p + size] if p + size < n else -1) for p in range(n)]
        tmp = [0] * n
        for a, b in zip(sa, sa[1:]):
            tmp[b] = tmp[a] + (pair[a] != pair[b])
        rk, size = tmp, size * 2
    assert sa == sorted(range(n), key=lambda p: s[p:])
    return sa, rk


def _kasai(s, sa, rk):
    """lcp[i] 是名次 i - 1 與名次 i 的 LCP，lcp[0] 為 0。"""
    n, h, lcp = len(s), 0, [0] * len(s)
    for p in range(n):
        if rk[p] == 0:
            h = 0
            continue
        q = sa[rk[p] - 1]
        while p + h < n and q + h < n and s[p + h] == s[q + h]:
            h += 1
        lcp[rk[p]] = h
        h = max(h - 1, 0)
    return lcp


def _span(x, y):
    """長度區間的寫法。"""
    return f'{x} 到 {y}' if x < y else str(x)


def _heads(s, f, n, y):
    """每一行的標題就是子字串的長度。"""
    for x in range(1, n + 1):
        s.label(f.cx(x - 1), y, f'長度 {x}', fs=13, fill=C.MUTED)


def cells():
    """每一格寫出它代表的子字串：每個相異子字串恰好有一格是紫色，第 x 行就是長度 x。"""
    sa, rk = _suffix_array(TEXT)
    lcp, n = _kasai(TEXT, sa, rk), len(TEXT)
    s = Scene('abab 的四個後綴，每一格是從開頭到這一格的子字串。紫色是 a、ab、aba、abab、b、ba、bab 各一格，灰色是上一列已經有的 a、ab、b。每一行的紫色格數是 2、2、2、1')
    size, gap = 52, 8
    f = s.strings(116, 58, [[TEXT[p:p + x] for x in range(1, n - p + 1)] for p in sa], size=size, gap=gap, gapy=8, tags=sa, rank=True, heads=('名次', '起點', ''), fs=16, tagw=42)
    _heads(s, f, n, 42)
    cols = (f.right + 34, f.right + 104, f.right + 192)
    for x, name in zip(cols, ('LCP', '後綴長度', '新增的長度')):
        s.label(x, 42, name, fs=13, fill=C.MUTED, mono=name == 'LCP')
    new = []
    for r, p in enumerate(sa):
        f.style(r, 0, lcp[r] - 1, 'dim')
        f.style(r, lcp[r], n, 'soft')
        new += [TEXT[p:p + x] for x in range(lcp[r] + 1, n - p + 1)]
        s.mono(cols[0], f.cy(r), lcp[r], fs=17, fw=600, fill=C.O)
        s.mono(cols[1], f.cy(r), n - p, fs=17, fw=600)
        s.label(cols[2], f.cy(r), _span(lcp[r] + 1, n - p), fs=16, fw=600, fill=C.V)
    assert sorted(new) == sorted({TEXT[a:b] for a in range(n) for b in range(a + 1, n + 1)})
    y = f.low + 26
    s.label(f.x - 14, y, '紫色格數', fs=14, anchor='end', fw=600, fill=C.V)
    for x in range(1, n + 1):
        v = sum(len(t) == x for t in new)
        assert v == OUT[x - 1]
        s.mono(f.cx(x - 1), y, v, fs=19, fw=700, fill=C.V)
    return s


def diff():
    """一段長度各加 1，差分只改兩格。"""
    n, lo, hi = len(TEXT), 3, 4
    d = [0] * (n + 2)
    d[lo] += 1
    d[hi + 1] -= 1
    total = [sum(d[:x + 1]) for x in range(n + 2)]
    assert total[1:] == [int(lo <= x <= hi) for x in range(1, n + 2)]
    s = Scene('長度 3 到 4 各加 1：diff[3] 加 1、diff[5] 減 1，由左到右累加之後是 0、0、1、1、0，只有長度 3 與 4 多 1')
    size, gap, x0 = 52, 8, 132
    top = s.arr(x0, 82, d[1:], size=size, gap=gap, h=40, fs=18, name='diff')
    low = s.arr(x0, 172, total[1:], size=size, gap=gap, h=40, fs=18, index=False)
    s.label(x0 - 12, 192, '累加之後', fs=15, fill=C.MUTED, anchor='end')
    left, right = top.cx(lo) - size / 2, top.cx(hi) + size / 2
    s.cell(left, 28, right - left, 32, '這一段各加 1', 'on', fs=14, rx=6)
    s.label(x0 - 12, 44, '目標', fs=15, fill=C.MUTED, anchor='end')
    top[lo].style('soft')
    top[hi + 1].style('soft')
    low.style(lo, hi, 'on')
    tx = top.cx(n + 1) + size / 2 + 26
    s.label(tx, 91, f'從長度 {lo} 開始多 1', fs=14, anchor='start', fill=C.INK3)
    s.label(tx, 113, f'到長度 {hi + 1} 扣回來', fs=14, anchor='start', fill=C.INK3)
    s.label(tx, 192, f'只有長度 {lo} 與 {hi} 多 1', fs=14, anchor='start', fill=C.V, fw=600)
    s.arrow(top.cx(1), 152, top.cx(n + 1), 152, stroke=C.LINE2, sw=1.8)
    s.label(tx, 152, '由左到右累加', fs=14, anchor='start', fill=C.INK3)
    return s


def run():
    """範例：逐列修改 diff 的兩格，最後累加一次。"""
    sa, rk = _suffix_array(TEXT)
    lcp, n = _kasai(TEXT, sa, rk), len(TEXT)
    s = Scene('範例 abab：四個後綴依序讓長度 1 到 2、3 到 4、1、2 到 3 的個數各加 1，diff 變成 2、0、0、-1、-1，由左到右累加得到 2 2 2 1')
    size, gap = 46, 8
    f = s.strings(132, 58, [TEXT[p:] for p in sa], size=size, gap=gap, gapy=6, tags=sa, rank=True, heads=('名次', '起點', ''), fs=18, tagw=42)
    _heads(s, f, n, 42)
    cols = (f.x + 5 * (size + gap) + 26, f.x + 5 * (size + gap) + 116)
    for x, name in zip(cols, ('LCP', '新增的長度')):
        s.label(x, 42, name, fs=13, fill=C.MUTED, mono=name == 'LCP')
    y = f.low + 38
    d = s.arr(f.x, y, [0] * (n + 1), size=size, gap=gap, h=38, fs=18, style='plain', name='diff')
    ans = s.arr(f.x, y + 72, [''] * n, size=size, gap=gap, h=38, fs=18, style='idle', index=False, name='ans')
    plus, minus = (s.mono(d.cx(1), y - 15, v, fs=16, fw=700, fill=C.V, op=0) for v in ('+1', '-1'))
    s.step(f'範例的 {n} 個後綴已經排好，第 x 行的格子代表長度 x 的子字串。由上而下標出每一列新增的格子，並記錄在下方的 `diff`，一開始全部是 0。')
    v = [0] * (n + 2)
    say = {
        0: '名次 0 沒有上一列，2 格都是新的，長度 1 到 2 各多 1 個。從長度 1 開始多 1，`diff[1]` 加 1；到長度 3 扣回來，`diff[3]` 減 1。',
        1: '開頭的 ab 與上一列相同，變成灰色。新增長度 3 到 4，`diff[3]` 加 1，由 -1 變回 0；`diff[5]` 減 1。',
        2: 'b 與上一列沒有相同的開頭。新增長度 1，`diff[1]` 加 1，變成 2；`diff[2]` 減 1。',
        3: '開頭的 b 與上一列相同，變成灰色。新增長度 2 到 3，`diff[2]` 加 1，由 -1 變回 0；`diff[4]` 減 1。',
    }
    for r, p in enumerate(sa):
        h = lcp[r]
        a, b = h + 1, n - p
        plus.hide()
        minus.hide()
        d.style(1, n + 1, 'plain')
        if r:
            f.style(r - 1, lcp[r - 1], n, 'pale')
            for q in (r - 1, r):
                f.style(q, 0, h - 1, 'warm')
        s.mono(cols[0], f.cy(r), h, fs=17, fw=600, fill=C.O)
        s.phase(1000)
        if r:
            f.style(r - 1, 0, h - 1, 'pale')
            f.style(r - 1, 0, lcp[r - 1] - 1, 'dim')
        f.style(r, 0, h - 1, 'dim')
        f.style(r, h, n, 'on')
        s.label(cols[1], f.cy(r), _span(a, b), fs=16, fw=600, fill=C.V)
        s.phase(1000)
        for x, u, mark in ((a, 1, plus), (b + 1, -1, minus)):
            v[x] += u
            d[x].text(v[x]).style('on')
            mark.set(x=d.cx(x)).show()
            s.phase(800)
        s.step(say[r])
    assert v[1:] == [2, 0, 0, -1, -1]
    plus.hide()
    minus.hide()
    d.style(1, n + 1, 'plain')
    f.style(n - 1, lcp[n - 1], n, 'pale')
    total, got = 0, []

    def add(x):
        """累加到長度 x，同時標出第 x 行新增的格子。"""
        nonlocal total
        total += v[x]
        got.append(total)
        for q in range(n):
            for k, c in enumerate(f[q]):
                if c.st in ('on', 'pale'):
                    c.style('on' if k == x - 1 else 'pale')
        assert sum(k == x - 1 and c.st == 'on' for q in range(n) for k, c in enumerate(f[q])) == total
        for q in range(1, n + 1):
            d[q].style('on' if q == x else 'plain')
        ans[x].text(total).style('on')
        if x > 1:
            ans[x - 1].style('pale')

    s.phase(600)
    add(1)
    s.step(f'由左到右累加 `diff`。`ans` 從 0 開始，加上 `diff[1]` = {v[1]} 得到 {total}，這就是長度 1 的答案，與長度 1 那一行深紫色的格數相同。')
    for x in range(2, n + 1):
        add(x)
        s.phase(1100)
    assert got == OUT
    for q in range(n):
        for c in f[q]:
            if c.st == 'on':
                c.style('pale')
    d.style(1, n, 'plain')
    d[n + 1].style('dim')
    ans.style(1, n, 'okfill')
    s.step(f'`diff[2]` 與 `diff[3]` 是 0，`ans` 維持 2；加上 `diff[4]` = -1，`ans` 變成 1。答案是 {" ".join(map(str, got))}，等於每一行的淺紫色格數。`diff[5]` 不會用到。')
    return s
