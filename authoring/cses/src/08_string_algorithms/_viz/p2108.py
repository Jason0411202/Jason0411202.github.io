"""2108 Substring Order I：排好序的後綴由上而下，每一列只有超過 LCP 的格子是新的子字串，而且恰好由小到大。"""
from viz import C, Scene

TEXT, K = 'babaacbaab', 10
OUT = 'aba'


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


def _list(s, sa, ranks, x, y, size, gap, gapy, fs):
    """列出部分名次的後綴，f[k] 是 ranks[k] 那一列。"""
    f = s.strings(x, y, [TEXT[sa[r]:] for r in ranks], size=size, gap=gap, gapy=gapy, tags=[sa[r] for r in ranks], heads=('名次', '起點', '後綴'), fs=fs, tagw=42)
    for k, r in enumerate(ranks):
        s.mono(x - 64, f.cy(k), r, fs=fs, fill=C.MUTED)
    return f


def once():
    """同一個子字串 ba 出現在三列，只有第一列是新的。"""
    sa, rk = _suffix_array(TEXT)
    lcp = _kasai(TEXT, sa, rk)
    t, ranks = 'ba', range(5, 10)
    s = Scene('以 ba 開頭的後綴是名次 6、7、8，相鄰成一段。名次 6 的 LCP 是 1，比 ba 的長度 2 小，所以 ba 在這一列第一次出現；名次 7 與 8 的 LCP 是 3 與 2，都不小於 2，上一列已經有 ba')
    size, gap = 28, 6
    d = size + gap
    f = _list(s, sa, ranks, 110, 58, size, gap, 14, 16)
    lx = f.right + 30
    s.label(lx, 42, 'LCP', fs=13, fill=C.MUTED, mono=True)
    box = []
    for k, r in enumerate(ranks):
        w, h = TEXT[sa[r]:], lcp[r]
        f.style(k, 0, h - 1, 'dim')
        f.style(k, h, len(w) - 1, 'soft')
        s.mono(lx, f.cy(k), h, fs=17, fw=600, fill=C.O)
        if not w.startswith(t):
            continue
        box.append(k)
        new = h < len(t)
        assert new == (not TEXT[sa[r - 1]:].startswith(t))
        s.label(lx + 26, f.cy(k), '超過 LCP：ba 第一次出現' if new else '在 LCP 之內：上一列已經有 ba', fs=14, anchor='start',
                fill=C.V if new else C.INK3, fw=600 if new else 500)
    assert box == [1, 2, 3]
    s.rect(f.x - 4, f.cy(1) - size / 2 - 4, 2 * d - gap / 2 + 4, 2 * f.h + size + 8, fill='none', stroke=C.O, sw=2.6, rx=8)
    return s


def order():
    """上方列新增的 Y 一定比下方列新增的 X 小。"""
    sa, rk = _suffix_array(TEXT)
    lcp = _kasai(TEXT, sa, rk)
    s = Scene('X 是名次 3 新增的 aba。名次 2 新增的 ab 在共同的開頭之內，是 X 的前半段；名次 1 新增的 aacb 與 X 在第 2 個字元分出大小，a 比 b 小。兩種情況都是上方的 Y 較小')
    size, gap, i, X = 30, 3, 3, 'aba'
    d = size + gap
    assert TEXT[sa[i]:].startswith(X) and len(X) > lcp[i]
    y = 74
    for j, Y in ((2, 'ab'), (1, 'aacb')):
        a, b = TEXT[sa[j]:], TEXT[sa[i]:]
        L = next(q for q in range(len(b) + 1) if a[:q + 1] != b[:q + 1] or q == min(len(a), len(b)))
        assert a.startswith(Y) and len(Y) > lcp[j] and L <= lcp[i] and Y < X
        inside = len(Y) <= L
        f = _list(s, sa, (j, i), 110, y, size, gap, 10, 16)
        f.style(0, 0, len(Y) - 1, 'soft')
        f.style(1, 0, len(X) - 1, 'soft')
        for k in (0, 1):
            f.style(k, 0, L - 1, 'warm')
            if not inside:
                f[k][L].style('bad')
        s.brace(f.x, f.x + len(X) * d - gap, f.low + 5, f'X = {X}', color=C.V, fs=14, sw=2, fw=600)
        s.mono(f.x + len(a) * d + 8, f.cy(0), f'Y = {Y}', fs=14, fill=C.V, anchor='start', fw=600)
        tx, ty = 442, (f.cy(0) + f.cy(1)) / 2
        text = ('Y 在共同的開頭之內', 'Y 是 X 的前半段，比較短') if inside else ('Y 超出共同的開頭', f'第 {L + 1} 個字元 {a[L]} 比 {b[L]} 小')
        s.label(tx, ty - 22, text[0], fs=15, anchor='start', fw=600)
        s.label(tx, ty, text[1], fs=14, anchor='start', fill=C.INK3)
        s.label(tx, ty + 22, '所以 Y 較小', fs=14, anchor='start', fill=C.G, fw=600)
        y += 158
    return s


def run():
    """範例：由上而下扣掉每一列新增的個數。"""
    sa, rk = _suffix_array(TEXT)
    lcp = _kasai(TEXT, sa, rk)
    n, ranks, k = len(TEXT), range(4), K
    subs = sorted({TEXT[a:b] for a in range(n) for b in range(a + 1, n + 1)})
    s = Scene('範例 babaacbaab、k = 10：名次 0、1、2 的後綴依序新增 3、5、1 個子字串，k 由 10 變成 7、2、1，停在名次 3，取前 2 + 1 = 3 個字元得到 aba')
    size, gap = 34, 4
    f = _list(s, sa, ranks, 110, 58, size, gap, 28, 17)
    lx, ax, kx = f.right + 34, f.right + 92, f.right + 168
    for x, name in ((lx, 'LCP'), (ax, 'added'), (kx, 'k')):
        s.label(x, 42, name, fs=13, fill=C.MUTED, mono=True)
    s.label(f.x, f.low + 40, f'名次 4 到 {n - 1} 的後綴省略，這個例子不會處理到', fs=14, fill=C.MUTED, anchor='start')
    ks = [s.mono(kx, f.cy(r), '', fs=17, fw=700, fill=C.INK3) for r in ranks]
    ks[0].set(text=k)
    s.step(f'範例的 10 個後綴已經排好，這裡列出前 4 名。每一格代表從這一列開頭到這一格的子字串。由上而下標出第一次出現的子字串，要找第 {k} 小的一個。')
    count, marks = 0, []
    say = {
        0: 'aab 沒有上一列，3 格都是新的：a、aa、aab。下方的數字代表第幾小，這一列是第 1 到第 3 小。',
        1: '開頭的 aa 與上一列相同，變成灰色，已經算過。剩下 5 格是新的：aac 到 aacbaab，是第 4 到第 8 小。',
        2: '開頭的 a 與上一列相同，只有 1 格是新的：ab，是第 9 小。',
        3: '開頭的 ab 與上一列相同，剩下 7 格是新的，由第 10 小開始。',
    }
    more = {0: '10 大於 3，答案不在這一列，扣掉 3，k = 7。', 1: '7 大於 5，扣掉 5，k = 2。', 2: '2 大於 1，扣掉 1，k = 1。', 3: '1 不超過 7，答案就在這一列。'}
    for r in ranks:
        w, h = TEXT[sa[r]:], lcp[r]
        ks[r].set(text=k, fill=C.V)
        if r:
            ks[r - 1].set(fill=C.MUTED)
            f.style(r - 1, lcp[r - 1], n, 'pale')
        for t in marks:
            t.set(fill=C.MUTED)
        if r:
            for q in (r - 1, r):
                f.style(q, 0, h - 1, 'warm')
            s.phase(1000)
            f.style(r - 1, 0, h - 1, 'pale')
            f.style(r - 1, 0, lcp[r - 1] - 1, 'dim')
            f.style(r, 0, h - 1, 'dim')
        s.mono(lx, f.cy(r), h, fs=17, fw=600, fill=C.O)
        f.style(r, h, n, 'on')
        added = len(w) - h
        assert added == n - sa[r] - h
        for q in range(h, len(w)):
            count += 1
            assert subs[count - 1] == w[:q + 1]
            marks.append(s.mono(f.cx(q), f.cy(r) + size / 2 + 11, count, fs=13, fill=C.V, fw=600))
        s.mono(ax, f.cy(r), added, fs=17, fw=600, fill=C.V)
        s.phase(1200)
        stop = k <= added
        if not stop:
            ks[r].set(text=f'{k} - {added} = {k - added}')
            k -= added
        else:
            ks[r].set(text=f'{k} ≤ {added}', fill=C.G)
        s.step(say[r] + more[r])
        if stop:
            break
    h = lcp[r]
    assert (r, h, k) == (3, 2, 1) and TEXT[sa[r]:sa[r] + h + k] == OUT == subs[K - 1]
    f.style(r, h + k, n, 'pale')
    f.style(r, 0, h + k - 1, 'okfill')
    marks[K - 1].set(fill=C.G)
    for t in marks[K:]:
        t.set(fill=C.MUTED)
    s.step(f'這一列前 {h} 格不是新的，第 {k} 個新的子字串長度是 {h} + {k} = {h + k}，取出 `s.substr({sa[r]}, {h + k})`，答案是 {OUT}，正好是編號 {K} 的那一格。')
    return s
