"""2105 Distinct Substrings：後綴排序之後，每個後綴只有超過 LCP 的前綴是第一次出現。"""
from functools import cmp_to_key

from viz import C, Scene

TEXT = 'abaa'
OUT = 8


def _suffix_array(s):
    """AC 程式的倍增法，另外記下每一輪排序前的名次與排序結果。"""
    n = len(s)
    sa, rk = list(range(n)), [ord(c) for c in s]
    length, rounds = 1, []
    while True:
        pair = [(rk[i], rk[i + length] if i + length < n else -1) for i in range(n)]
        sa.sort(key=cmp_to_key(lambda a, b: (pair[a] > pair[b]) - (pair[a] < pair[b])))
        tmp = [0] * n
        for a, b in zip(sa, sa[1:]):
            tmp[b] = tmp[a] + (pair[a] < pair[b])
        rounds.append((length, pair, sa[:], tmp))
        rk = tmp
        if rk[sa[-1]] == n - 1:
            break
        length *= 2
    assert sa == sorted(range(n), key=lambda i: s[i:])
    return sa, rk, rounds


def _kasai(s, sa, rk):
    """lcp[r] 是第 r 名與第 r - 1 名的 LCP，lcp[0] 為 0。"""
    n, h, lcp = len(s), 0, [0] * len(s)
    for i in range(n):
        if rk[i] == 0:
            h = 0
            continue
        j = sa[rk[i] - 1]
        while i + h < n and j + h < n and s[i + h] == s[j + h]:
            h += 1
        lcp[rk[i]] = h
        h = max(h - 1, 0)
    return lcp


def sort():
    """倍增法的第一輪：依前兩個字元的數對排序。"""
    sa, rk, rounds = _suffix_array(TEXT)
    assert len(rounds) == 1
    length, pair, order, new = rounds[0]
    n = len(TEXT)
    show = lambda v: '-1' if v < 0 else chr(v)
    s = Scene('範例 abaa 的四個後綴依前兩個字元組成的數對排序：第 0 名是起點 3 的 a，第 1 名是起點 2 的 aa，第 2 名是起點 0 的 abaa，第 3 名是起點 1 的 baa')
    f = s.strings(120, 50, [TEXT[i:] for i in range(n)], size=36, gap=3, gapy=16, tags=range(n), heads=('', '起點', '後綴'), fs=18, tagw=44)
    px, rx = 330, 450
    s.label(px + 34, 34, '數對', fs=13, fill=C.MUTED)
    s.label(rx + 18, 34, 'rk', fs=13, fill=C.MUTED, mono=True)
    first, second, rank = [], [], []
    for i in range(n):
        g = f.row[i]
        first.append(g.cell(px - 120, 3, 32, 30, '', 'plain', 16, 5))
        second.append(g.cell(px - 120 + 36, 3, 32, 30, '', 'plain', 16, 5))
        rank.append(g.cell(rx - 120, 3, 36, 30, '', 'plain', 17, 5))
    s.step('範例 `abaa` 有四個後綴，起點是 0 到 3，還沒有排序。目標是排成字典序由小到大，並替每個後綴編上名次 `rk`。')
    for i in range(n):
        f.style(i, 0, 0, 'soft')
        first[i].text(show(pair[i][0])).style('soft')
    s.phase(800)
    for i in range(n):
        f.style(i, 1, 1, 'teal')
        second[i].text(show(pair[i][1])).style('teal' if pair[i][1] >= 0 else 'bad')
    s.step('第一輪只看前 2 個字元，拆成兩段各 1 個字元，組成數對。起點 3 的後綴只有一個字元，後半段超出結尾，以 -1 代替。')
    f.place(order)
    assert order == [3, 2, 0, 1]
    s.step('依數對由小到大排序：先比前一格，相同再比後一格。三個 a 開頭的後綴，後一格依序是 -1、a、b，b 開頭的排最後。')
    for i in range(n):
        rank[i].text(new[i]).style('ok')
        for c in f[i]:
            c.style('plain')
        first[i].style('plain')
        second[i].style('plain')
    assert new == [2, 3, 1, 0]
    s.step('重新編名次，數對與上一列不同就加一，依序是 0、1、2、3。名次全部不同，代表排序完成，不需要再比較更長的部分。')
    return s


def count():
    """依名次加入後綴，每個後綴只有超過 LCP 的前綴是新的。"""
    sa, rk, _ = _suffix_array(TEXT)
    lcp = _kasai(TEXT, sa, rk)
    n = len(TEXT)
    assert lcp == [0, 1, 1, 0]
    s = Scene('範例 abaa 排序後的後綴 a、aa、abaa、baa 依序新增 1、1、3、3 個子字串，合計 8 個')
    f = s.strings(120, 50, [TEXT[i:] for i in range(n)], size=36, gap=3, gapy=20, tags=range(n), rank=True, heads=('名次', '起點', '後綴'), order=sa, fs=18, tagw=44)
    lx, nx = 318, 372
    s.label(lx, 34, 'LCP', fs=13, fill=C.MUTED, mono=True)
    s.label(nx, 34, '第一次出現的前綴', fs=13, fill=C.MUTED, anchor='start')
    for k in range(n):
        f.style(k, 0, n, 'dim')
    s.label(nx, f.low + 42, '累計', fs=15, fill=C.MUTED, anchor='start')
    total = s.cell(nx + 44, f.low + 26, 52, 32, 0, 'soft', 17, 8)
    s.step('四個後綴已經排好，由上而下加入。後綴的每個前綴都是一個子字串，每加入一個後綴，就找出第一次出現的前綴，記在右側。')
    seen, ans = set(), 0
    text = {
        0: '名次 0 的 a 沒有前一名，唯一的前綴 a 是新的，以紫色標出。',
        1: '名次 1 的 aa 與上一列的 a 有 1 個相同的開頭字元，LCP = 1。灰色的前綴 a 已經算過，新的只有 aa。',
        2: '名次 2 的 abaa 與上一列的 aa 只有開頭的 a 相同，LCP = 1。長度 2、3、4 的前綴都是新的，共 3 個。',
        3: '名次 3 的 baa 與上一列的 abaa 第一個字元就不同，LCP = 0，3 個前綴都是新的。',
    }
    for r, i in enumerate(sa):
        h, w = lcp[r], TEXT[i:]
        for k in sa[:r]:
            f.style(k, 0, n, 'plain')
        f.style(i, 0, n, 'plain')
        if r:
            f.style(sa[r - 1], 0, h - 1, 'warm')
            f.style(i, 0, h - 1, 'warm')
            s.mono(lx, f.cy(r), h, fs=17, fw=600, fill=C.O)
            s.phase(900)
            f.style(sa[r - 1], 0, h - 1, 'plain')
            f.style(i, 0, h - 1, 'dim')
        f.style(i, h, n, 'on')
        new = [w[:L] for L in range(h + 1, len(w) + 1)]
        assert not seen & set(new) and all(w[:L] in seen for L in range(1, h + 1))
        seen |= set(new)
        ans += len(new)
        x = nx
        for v in new:
            c = s.pill(x, f.cy(r), v, 'soft', fs=16, pad=11, h=30, anchor='start', mono=True)
            x += c.w + 8
        total.text(ans).style('soft')
        s.step(text[r])
    whole = {TEXT[a:b] for a in range(n) for b in range(a + 1, n + 1)}
    assert seen == whole and ans == len(whole) == OUT == n * (n + 1) // 2 - sum(lcp)
    for r, i in enumerate(sa):
        f.style(i, 0, lcp[r] - 1, 'dim')
        f.style(i, lcp[r], n, 'pale')
    total.text(ans).style('okfill')
    s.step('紫色格子共 1 + 1 + 3 + 3 = 8 個，每一格對應一個相異子字串。全部的格子有 10 個，灰色的 2 個就是 LCP 的總和，10 - 2 = 8。')
    return s
