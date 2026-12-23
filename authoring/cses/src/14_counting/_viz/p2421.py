"""2421 Counting Reorders：相鄰的相同字元是壞事件，指定的事件把字元黏成塊，再依總塊數做 DP。"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb, factorial

from viz import C, Scene, sub

COL = {'a': ('pale', C.V), 'b': ('teal', C.T), 'c': ('warm', C.O)}


def _strings(s):
    return sorted({''.join(p) for p in permutations(s)})


def _good(t):
    return all(p != q for p, q in zip(t, t[1:]))


def _w(m):
    """字母出現 m 次、分成 k 塊的權重，k 從 1 到 m。"""
    return {k: Fraction((-1) ** (m - k) * comb(m - 1, k - 1), factorial(k)) for k in range(1, m + 1)}


def _dp(s):
    """依程式的順序逐個字母加入，回傳每一輪的 dp。"""
    cnt, dp, out = Counter(s), {0: Fraction(1)}, []
    for c in sorted(cnt):
        nxt = {}
        for K, v in dp.items():
            for k, w in _w(cnt[c]).items():
                nxt[K + k] = nxt.get(K + k, 0) + v * w
        dp = nxt
        out.append((c, dp))
    return out


def _answer(s):
    return sum(v * factorial(K) for K, v in _dp(s)[-1][1].items())


for _s, _n in (('aabc', 6), ('aabb', 2), ('aaabb', 1), ('aaab', 0)):
    assert _answer(_s) == _n == sum(_good(t) for t in _strings(_s))


def _txt(v):
    v = Fraction(v)
    return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'


def _block(s, x, y, text, u=30, style=None, gap=0):
    """一塊：把同一塊的字元畫在一個框內。回傳右端的 x。"""
    st, col = COL[text[0]]
    n = len(text)
    s.rect(x, y, n * u, u, fill={'pale': C.VL, 'teal': C.TL, 'warm': C.OL}[st], stroke=col, sw=1.6, rx=6)
    for i, ch in enumerate(text):
        s.mono(x + (i + .5) * u, y + u / 2, ch, fs=round(u * .56), fill=col, fw=700)
    return x + n * u


def number():
    """把相同的字元由左到右編號，相鄰的相同字元就是編號相鄰的兩個字元。"""
    s = Scene('字串 a a b a b：a 由左到右編號 1、2、3，b 編號 1、2。只有第 1 與第 2 個 a 相鄰')
    t, u, X, Y = 'aabab', 54, 126, 8
    seen, pos = Counter(), {}
    for i, ch in enumerate(t):
        seen[ch] += 1
        pos[ch, seen[ch]] = i
        st, col = COL[ch]
        s.cell(X + i * u, Y, u - 6, u - 6, ch, st, fs=22)
        s.mono(X + i * u + (u - 6) / 2, Y + u + 8, ch + sub(seen[ch]), fs=17, fill=col, fw=700)
    s.label(26, Y + (u - 6) / 2, '自訂的字串', fs=15, fill=C.MUTED, anchor='start')
    s.label(26, Y + u + 8, '編號', fs=15, fill=C.MUTED, anchor='start')
    x = X + 5 * u + 40
    ev = [('a', 1), ('a', 2), ('b', 1)]
    hap = []
    for k, (ch, j) in enumerate(ev):
        ok = pos[ch, j + 1] == pos[ch, j] + 1
        hap.append(ok)
        s.label(x, Y + 12 + k * 32, f'{ch}{sub(j)} 與 {ch}{sub(j + 1)}', fs=16, fill=COL[ch][1], anchor='start', fw=700)
        s.label(x + 74, Y + 12 + k * 32, '相鄰，事件發生' if ok else '不相鄰，事件沒有發生', fs=15, fill=C.R if ok else C.INK3, anchor='start', fw=700 if ok else 500)
    assert hap == [True, False, False] and not _good(t)
    return s


def blocks():
    """aaabb 指定第 1、2 個 a 相鄰、第 1、2 個 b 相鄰，黏成三塊。"""
    s = Scene('aaabb 指定第 1、2 個 a 相鄰與第 1、2 個 b 相鄰，黏成 aa、a、bb 三塊，排法有 3! / (2! × 1!) = 3 種')
    t = 'aaabb'
    chosen = [('a', 1), ('b', 1)]
    parts = ['aa', 'a', 'bb']
    s.label(26, 40, '指定的事件', fs=15, fill=C.MUTED, anchor='start')
    u, X, Y = 34, 140, 23
    x = X
    for ch, n in (('a', 3), ('b', 2)):
        st, col = COL[ch]
        for j in range(1, n + 1):
            if j < n:
                on = (ch, j) in chosen
                s.line(x + u, Y + u / 2, x + u + 22, Y + u / 2, stroke=col if on else C.LINE2, sw=6 if on else 1.6, dash='none' if on else '4 4')
            s.cell(x, Y, u, u, ch + sub(j), st, fs=16)
            x += u + 22
        x += 24
    s.label(26, 100, '黏成三塊', fs=15, fill=C.MUTED, anchor='start')
    x = X
    for p in parts:
        x = _block(s, x, 84, p, 32) + 22
    s.label(x + 6, 100, 'K = 3 塊，a 有 2 塊，b 有 1 塊', fs=15, fill=C.INK3, anchor='start', fw=600)
    good, bad = [], []
    for o in permutations(range(3)):
        (good if o.index(0) < o.index(1) else bad).append(o)
    assert len(good) == len(bad) == 3 == factorial(3) // factorial(2)
    want = [x_ for x_ in _strings(t) if all(_adj(x_, ch, j) for ch, j in chosen)]
    assert sorted(''.join(parts[i] for i in o) for o in good) == want and len(want) == 3
    s.label(26, 160, '可以的排法', fs=15, fill=C.G, anchor='start', fw=700)
    s.label(26, 212, '不算的排法', fs=15, fill=C.R, anchor='start', fw=700)
    for row, (os, y) in enumerate(((good, 144), (bad, 196))):
        x = X
        for o in os:
            for i in o:
                x = _block(s, x, y, parts[i], 28) + 5
            x += 26
    s.label(X, 246, '較長的 aa 是前面兩個 a，較短的 a 是第 3 個，aa 一定要在 a 的左邊', fs=14, fill=C.INK3, anchor='start')
    return s


def _adj(t, ch, j):
    p = [i for i, q in enumerate(t) if q == ch]
    return p[j] == p[j - 1] + 1


def weight():
    """字母出現 3 次時的四種切法與權重。"""
    s = Scene('a 出現 3 次：分成 3 塊 1 種、分成 2 塊 2 種、分成 1 塊 1 種，權重依序是 1/6、-1、1')
    W = _w(3)
    assert W == {1: 1, 2: -1, 3: Fraction(1, 6)}
    X = {'k': 46, 'cut': 90, 'n': 398, 'sg': 494, 'dv': 570, 'w': 664}
    for k_, tx, an in (('k', '塊數 k', 'middle'), ('cut', '所有切法', 'start'), ('n', '切法數', 'middle'), ('sg', '正負號', 'middle'), ('dv', '除以 k!', 'middle'), ('w', '權重 w(k)', 'middle')):
        s.label(X[k_], 12, tx, fs=14, fill=C.MUTED, anchor=an)
    ways = {3: [('a', 'a', 'a')], 2: [('a', 'aa'), ('aa', 'a')], 1: [('aaa',)]}
    for r, k in enumerate((3, 2, 1)):
        y = 36 + r * 50
        s.cell(X['k'] - 17, y, 34, 34, k, 'plain', fs=17)
        x = X['cut']
        for w in ways[k]:
            for p in w:
                x = _block(s, x, y + 2, p, 30) + 6
            x += 24
        n = comb(2, k - 1)
        assert n == len(ways[k]) and all(len(w) == k and sum(map(len, w)) == 3 for w in ways[k])
        s.mono(X['n'], y + 17, f'C(2,{k - 1}) = {n}', fs=15, fw=600)
        s.mono(X['sg'], y + 17, '+' if (3 - k) % 2 == 0 else '-', fs=20, fill=C.G if (3 - k) % 2 == 0 else C.R, fw=700)
        s.mono(X['dv'], y + 17, f'1/{factorial(k)}', fs=15, fw=600)
        s.mono(X['w'], y + 17, _txt(W[k]), fs=18, fill=C.V, fw=700)
    return s


def mix():
    """aabb：兩個字母的權重逐對相乘，總塊數相同的放在一起。"""
    s = Scene('aabb 的四個乘積：K = 2 的和是 1，K = 3 的和是 -1，K = 4 的和是 1/4，分別乘上 2!、3!、4! 得 2 - 6 + 6 = 2')
    W = _w(2)
    dp = _dp('aabb')[-1][1]
    assert W == {1: -1, 2: Fraction(1, 2)} and dp == {2: 1, 3: -1, 4: Fraction(1, 4)}
    X, Y, cw, ch = 126, 74, 96, 58
    st = {2: 'pale', 3: 'warm', 4: 'ok'}
    s.label(X + cw, 8, 'b 分成的塊數', fs=14, fill=C.T, fw=700)
    s.label(52, Y - 16, 'a 分成的塊數', fs=14, fill=C.V, fw=700)
    for i, k in enumerate((1, 2)):
        s.label(X + (i + .5) * cw, 32, f'{k} 塊', fs=14, fill=C.MUTED)
        s.mono(X + (i + .5) * cw, 55, _txt(W[k]), fs=18, fill=C.T, fw=700)
        s.label(38, Y + (i + .5) * ch, f'{k} 塊', fs=14, fill=C.MUTED)
        s.mono(92, Y + (i + .5) * ch, _txt(W[k]), fs=18, fill=C.V, fw=700)
    for i, p in enumerate((1, 2)):
        for j, q in enumerate((1, 2)):
            K = p + q
            c = s.cell(X + j * cw + 3, Y + i * ch + 3, cw - 6, ch - 6, '', st[K])
            s.mono(c.cx, c.cy - 8, _txt(W[p] * W[q]), fs=18, fw=700)
            s.label(c.cx, c.cy + 14, f'K = {K}', fs=13, fill=C.INK3)
    x = X + 2 * cw + 40
    for d, tx in ((0, 'K'), (70, 'dp[K]'), (142, 'K!'), (222, '相乘')):
        s.label(x + d + 14, 32, tx, fs=14, fill=C.MUTED)
    tot = 0
    for r, K in enumerate(sorted(dp)):
        y = 62 + r * 38
        v = dp[K] * factorial(K)
        tot += v
        s.cell(x, y - 15, 30, 30, K, st[K], fs=15)
        s.mono(x + 84, y, _txt(dp[K]), fs=17, fw=600)
        s.mono(x + 156, y, factorial(K), fs=17, fw=600)
        s.mono(x + 236, y, f'{int(v):+d}', fs=17, fill=C.R if v < 0 else C.G, fw=700)
    assert tot == 2 and [t for t in _strings('aabb') if _good(t)] == ['abab', 'baba']
    s.label(x, 184, '總和 2 - 6 + 6 = 2，也就是 abab 與 baba', fs=15, fill=C.G, anchor='start', fw=700)
    return s


def run():
    s = Scene('範例 aabc：逐個加入字母 a、b、c，dp 依序是 dp[1] = -1、dp[2] = 1/2，最後 dp[3] = -1、dp[4] = 1/2，答案 -6 + 12 = 6')
    D = _dp('aabc')
    assert [d for _, d in D] == [{1: -1, 2: Fraction(1, 2)}, {2: -1, 3: Fraction(1, 2)}, {3: -1, 4: Fraction(1, 2)}]
    X, cw, Y, rh = 96, 58, 34, 50
    for K in range(5):
        s.mono(X + (K + .5) * cw, Y - 16, K, fs=14, fill=C.MUTED)
    s.label(X - 14, Y - 16, '總塊數 K', fs=13, fill=C.MUTED, anchor='end')
    names = ['尚未加入', '加入 a', '加入 b', '加入 c']
    lab = [s.label(X - 14, Y + r * rh + 17, tx, fs=14, fill=C.MUTED, anchor='end', fw=400) for r, tx in enumerate(names)]
    dp = [[s.cell(X + K * cw + 3, Y + r * rh, cw - 6, 34, '', 'idle', fs=16) for K in range(5)] for r in range(4)]
    ar = {}

    def move(r, K, k, op=0):
        """第 r-1 列的 K 加上 k 塊之後，轉移到第 r 列的 K + k。"""
        a, b = dp[r - 1][K], dp[r][K + k]
        ar[r, K, k] = s.arrow(a.cx + 8, Y + (r - 1) * rh + 36, b.cx - 8, Y + r * rh - 2, stroke=C.O, sw=2, op=1)
        return ar[r, K, k]
    prev = {0: Fraction(1)}
    cnt = Counter('aabc')
    for r, (c, d) in enumerate(D, 1):
        for K in prev:
            for k in _w(cnt[c]):
                move(r, K, k).hide()
        prev = d
    PX = X + 5 * cw + 34
    head = s.label(PX, 24, '', fs=15, fill=C.V, anchor='start', fw=700)
    wl = [s.label(PX, 56 + 26 * i, '', fs=14, fill=C.INK3, anchor='start') for i in range(5)]
    shapes = []

    def panel(title, lines=(), col=C.V):
        head.set(text=title, fill=col)
        for i, q in enumerate(wl):
            q.set(text=lines[i] if i < len(lines) else '')

    YF = Y + 4 * rh + 6
    lf = s.label(X - 14, YF + 8, 'K!', fs=14, fill=C.MUTED, anchor='end', op=1)
    lp = s.label(X - 14, YF + 34, '相乘', fs=14, fill=C.MUTED, anchor='end', op=1)
    fact = [s.mono(X + (K + .5) * cw, YF + 8, '', fs=16, fill=C.INK3) for K in range(5)]
    term = [s.mono(X + (K + .5) * cw, YF + 34, '', fs=17, fill=C.INK, fw=700) for K in range(5)]
    lf.hide()
    lp.hide()
    ans = s.var(PX + 44, YF + 8, 'ans', '', w=58, h=32, style='idle')
    all12 = _strings('aabc')
    ok6 = [t for t in all12 if _good(t)]
    assert len(all12) == 12 and ok6 == ['abac', 'abca', 'acab', 'acba', 'baca', 'caba']
    bad6 = [t for t in all12 if 'aa' in t]
    assert len(bad6) == 6 and sorted(ok6 + bad6) == all12
    lt = []
    for i, t in enumerate(ok6 + bad6):
        cx, cy = PX + 30 + (i % 3) * 74, 60 + (i // 3) * 32 + (16 if i >= 6 else 0)
        good = i < 6
        m = s.mono(cx, cy, t, fs=17, fill=C.G if good else C.R, fw=700, op=1)
        q = [m]
        if not good:
            q.append(s.line(cx - 25, cy, cx + 25, cy, stroke=C.R, sw=1.8, op=1))
        for e in q:
            e.hide()
        lt.append(q)
    dp[0][0].style('on').text('1')
    lab[0].set(fill=C.V, fw=700)
    panel('範例 aabc', ['a 出現 2 次', 'b 出現 1 次', 'c 出現 1 次'])
    s.step('範例 aabc 有兩個 a、一個 b、一個 c。`dp[K]` 是分成 K 塊時權重乘積的總和，還沒加入字母時只有 `dp[0]` = 1。')
    prev = {0: Fraction(1)}
    caps = {'a': '加入 a。分成 1 塊的權重是 -1，K 由 0 變成 1；分成 2 塊的權重是 1/2，K 由 0 變成 2。',
            'b': '加入 b。b 只出現 1 次，只能是 1 塊，權重是 1。每個狀態的 K 都加 1，數值不變。',
            'c': '加入 c，情況與 b 相同。全部字母加入之後，只剩下 `dp[3]` = -1 與 `dp[4]` = 1/2。'}
    for r, (c, d) in enumerate(D, 1):
        lab[r - 1].set(fill=C.MUTED, fw=400)
        lab[r].set(fill=C.V, fw=700)
        for K in range(5):
            if K in prev:
                dp[r - 1][K].style('pale')
        for K, v in prev.items():
            for k in _w(cnt[c]):
                ar[r, K, k].show()
        for K, v in d.items():
            dp[r][K].style('warm').text(_txt(v))
        if r > 1:
            for (rr, K, k), e in ar.items():
                if rr == r - 1:
                    e.set(stroke=C.LINE2)
        if c == 'a':
            panel('a 的權重', ['w(1)：aa 黏成 1 塊', '1 種切法，負號，除以 1! = -1', 'w(2)：兩個 a 各自 1 塊', '1 種切法，正號，除以 2! = 1/2'])
        else:
            panel(f'{c} 的權重', [f'w(1)：{c} 自己是 1 塊', '1 種切法，正號，除以 1! = 1'], col=COL[c][1])
        s.step(caps[c])
        prev = d
    for (rr, K, k), e in ar.items():
        e.set(stroke=C.LINE2)
    lab[3].set(fill=C.MUTED, fw=400)
    lf.show()
    lp.show()
    tot = 0
    for K, v in prev.items():
        t = v * factorial(K)
        tot += t
        dp[3][K].style('pale')
        fact[K].set(text=factorial(K))
        term[K].set(text=f'{int(t):+d}', fill=C.R if t < 0 else C.G)
    assert tot == 6
    ans.set(6, 'okfill')
    panel('乘上 K! 再加總', ['K = 3：-1 × 3! = -6', 'K = 4：1/2 × 4! = 12', '總和 -6 + 12 = 6'], col=C.G)
    s.step('最後把 `dp[K]` 乘上 K! 再加總。3 塊的項是 -1 × 6 = -6，4 塊的項是 1/2 × 24 = 12，答案是 6。')
    panel('12 種字串')
    for q in lt:
        for e in q:
            e.show()
    s.step('核對：4 塊的 12 是 aabc 排成的全部 12 種字串，3 塊的 6 是其中兩個 a 相鄰的 6 種（紅色）。剩下綠色的 6 種就是範例的答案。')
    return s
