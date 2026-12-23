"""2106 Repeating Substring：最長重複子字串就是相鄰後綴的 LCP 最大值，Kasai 演算法依起點順序計算，已知相同的部分不重新比較。"""
from functools import cmp_to_key

from viz import C, Scene

TEXT = 'cabababc'
OUT = 'abab'


def _suffix_array(s):
    """AC 程式的倍增法：依數對 (rk[i], rk[i + k]) 排序，直到名次互不相同。"""
    n = len(s)
    sa, rk, k = list(range(n)), [ord(c) for c in s], 1
    while True:
        def cmp(a, b):
            pa = (rk[a], rk[a + k] if a + k < n else -1)
            pb = (rk[b], rk[b + k] if b + k < n else -1)
            return (pa > pb) - (pa < pb)
        sa.sort(key=cmp_to_key(cmp))
        tmp = [0] * n
        for a, b in zip(sa, sa[1:]):
            tmp[b] = tmp[a] + (cmp(a, b) < 0)
        rk = tmp
        if rk[sa[-1]] == n - 1:
            break
        k *= 2
    assert sa == sorted(range(n), key=lambda i: s[i:])
    return sa, rk


def _kasai(s, sa, rk):
    """AC 程式的 Kasai 演算法。每個起點記下 (i, 名次, 前一名 j, 開始時的 h, 比較後的 h)，名次 0 的 j 是 None。"""
    n, h, log = len(s), 0, []
    for i in range(n):
        if rk[i] == 0:
            assert h == 0
            log.append((i, 0, None, 0, 0))
            continue
        j, h0 = sa[rk[i] - 1], h
        while i + h < n and j + h < n and s[i + h] == s[j + h]:
            h += 1
        log.append((i, rk[i], j, h0, h))
        h = max(h - 1, 0)
    return log


def pair():
    """兩次出現就是兩個後綴的共同開頭。"""
    s = Scene('字串 cabababc 中，abab 從索引 1 與索引 3 各出現一次；從這兩個索引開始的後綴 abababc 與 ababc，共同的開頭就是 abab')
    size, gap, x = 40, 4, 110
    a, b, n = 1, 3, len(OUT)
    assert TEXT[a:a + n] == TEXT[b:b + n] == OUT
    top = s.arr(x, 52, list(TEXT), first=0, size=size, gap=gap, fs=18, name='s')
    top.brace(a, a + n - 1, f'從索引 {a} 開始的 {OUT}', down=False, color=C.O, fs=14, sw=2)
    top.brace(b, b + n - 1, f'從索引 {b} 開始的 {OUT}', color=C.O, fs=14, sw=2)
    f = s.strings(x, 190, [TEXT[a:], TEXT[b:]], size=size, gap=gap, gapy=12, tags=(a, b), heads=('', '起點', '後綴'), fs=18)
    for k in (0, 1):
        f.style(k, 0, n - 1, 'warm')
        f[k][n].style('bad')
    assert TEXT[a + n] != TEXT[b + n]
    s.brace(f.x, f.x + n * (size + gap) - gap, f.low + 6, f'共同的開頭 {n} 個字元', color=C.O, fs=14, sw=2)
    s.label(f.x + (n + 0.5) * (size + gap) + 4, f.low + 26, '不同', fs=14, fill=C.R, fw=500)
    return s


def between():
    """夾在兩個開頭相同的後綴之間的，開頭也相同。"""
    sa, rk = _suffix_array(TEXT)
    n = len(TEXT)
    lo, hi, pre = 0, 2, 'ab'
    s = Scene('排好序的 8 個後綴中，名次 0 與名次 2 都以 ab 開頭；開頭是 aa 的後綴會排到名次 0 上方，開頭是 ac 的後綴會排到名次 2 下方，所以夾在中間的名次 1 也以 ab 開頭')
    size, gap = 30, 3
    d = size + gap
    f = s.strings(120, 64, [TEXT[i:] for i in range(n)], size=size, gap=gap, gapy=11, tags=range(n), rank=True, heads=('名次', '起點', '後綴'), order=sa, fs=16)
    for r, i in enumerate(sa):
        inside = lo <= r <= hi
        assert TEXT[i:].startswith(pre) == inside
        f.style(i, 0, n, 'plain' if inside else 'dim')
        if inside:
            f.style(i, 0, len(pre) - 1, 'warm')
    s.label(f.x + 5 * d + 10, f.cy(1), '夾在中間，開頭也一定是 ab', fs=14, anchor='start', fill=C.O, fw=600)
    x, turn = 448, f.x + 7 * d + 26
    for ch, r, text, where in (('a', 0, '第 2 個字元比 b 小', '排在名次 0 上方'), ('c', 3, '第 2 個字元比 b 大', '排在名次 2 下方')):
        w = pre[0] + ch
        assert all((w < TEXT[i:]) == (ch < pre[1]) for i in sa[lo:hi + 1])
        y = f.y + r * f.h - 5.5                        # 兩列之間的空隙
        cy, tip = y - 18 if r == 0 else y + 18, f.x + len(TEXT[sa[r]:]) * d + 5
        s.cells(x, cy - 15, [pre[0], ch, '…'], size=size, gap=gap, style='plain', fs=16, rx=4)[1].style('bad')
        s.path(f'M{x - 8} {cy} H{turn} V{y} H{tip}', stroke=C.R, sw=2, join='round')
        s.path(f'M{tip + 7} {y - 5} L{tip} {y} L{tip + 7} {y + 5}', stroke=C.R, sw=2, cap='round', join='round')
        s.label(x + 3 * d + 8, cy - 10, text, fs=14, anchor='start', fill=C.R, fw=600)
        s.label(x + 3 * d + 8, cy + 10, where, fs=14, anchor='start', fill=C.INK3)
    return s


def shift():
    """自訂例子：起點往右移一格，共同的開頭最多少 1 個字元。"""
    t = 'ababbaba'
    sa, rk = _suffix_array(t)
    log = _kasai(t, sa, rk)
    (i, r, j, _, h), (i1, r1, x, known, h1) = log[0], log[1]
    assert (i, j, h) == (0, 5, 3) and (i1, x, known, h1) == (1, 4, h - 1, 3)
    assert (rk[j + 1], rk[x], rk[i1]) == (4, 5, 6)
    s = Scene('自訂例子 ababbaba：後綴 0 與前一名後綴 5 有 3 個相同的開頭字元；各去掉第一個字元後是後綴 1 與後綴 6，夾在中間的後綴 4 也有相同的 2 個字元，所以後綴 1 與前一名至少有 2 個字元相同')
    size, gap, x0 = 38, 4, 150
    d = size + gap
    f = s.strings(x0, 60, [t[j:], t[x:], t[i:]], size=size, gap=gap, gapy=16, tags=(j, x, i), heads=('', '起點', '後綴'), fs=18, order=(0, 2, 1))
    f.row[1].move(x=x0 + d, y=f.y + f.h)               # 中間那一列從第二格開始，與去掉一個字元之後的部分對齊
    f.tags[1].set(x=-22 - d)
    f.row[1].hide()
    s.label(x0 - 66, 44, '名次', fs=13, fill=C.MUTED)
    rank = [g.mono(-66 - (d if k == 1 else 0), size / 2, v, fs=18, fill=C.MUTED) for k, (g, v) in enumerate(zip(f.row, (rk[j], rk[x], rk[i])))]
    box = s.var(548, 62, 'h', h, w=46, namew=30)
    for k in (0, 2):
        f.style(k, 0, h - 1, 'warm')
    s.step(f'自訂例子 {t}：後綴 {i} 的上一列是後綴 {j}，橙色是兩列相同的開頭，共 {h} 個字元，h = {h}。接著要處理的是起點 {i1}。')
    for k in (0, 2):
        f[k][0].style('ghost')
    s.phase(800)
    for k, v in ((0, j + 1), (2, i1)):
        f.tags[k].set(text=v)
        f.style(k, 1, h - 1, 'teal')
        rank[k].set(text='')
    box.set(known)
    assert t[j] == t[i] and t[j + 1:j + h] == t[i + 1:i + h]
    s.step(f'兩列各去掉第一個字元 {t[i]}，剩下的就是後綴 {j + 1} 與後綴 {i1}。原本相同的 {h} 個字元，還剩青色的 {known} 個。')
    f.row[2].move(y=f.y + 2 * f.h)
    rank[0].set(text=rk[j + 1])
    rank[2].set(text=rk[i1])
    s.step(f'去掉的都是 {t[i]}，上下的順序由後面的部分決定，所以後綴 {j + 1} 仍然在後綴 {i1} 上方。但名次是 {rk[j + 1]} 與 {rk[i1]}，中間還有一個後綴。')
    f.row[1].show()
    s.phase(800)
    f.style(1, 0, known - 1, 'teal')
    assert t[x:].startswith(t[i1:i1 + known])
    s.step(f'中間是名次 {rk[x]} 的後綴 {x}。它夾在兩個以 {t[i1:i1 + known]} 開頭的後綴之間，所以開頭也一定是 {t[i1:i1 + known]}。')
    f.row[0].show(0.3)
    s.phase(600)
    for q in range(known, h1):
        assert t[x + q] == t[i1 + q]
        f[1][q].style('warm')
        f[2][q + 1].style('warm')
        box.set(q + 1)
        s.phase(600)
    assert t[x + h1] != t[i1 + h1]
    f[1][h1].style('bad')
    f[2][h1 + 1].style('bad')
    s.step(f'後綴 {i1} 的上一列就是後綴 {x}，青色的 {known} 個字元保證相同，不必重新比較。從下一個字元開始比較，多了 1 個相同，h = {h1}。')
    return s


def run():
    """範例：Kasai 演算法依起點 0 到 7 的順序計算 LCP。"""
    sa, rk = _suffix_array(TEXT)
    log = _kasai(TEXT, sa, rk)
    n = len(TEXT)
    s = Scene('範例 cabababc 的 Kasai 演算法：起點 0 到 7 的 LCP 依序是 1、無、0、4、3、2、1、0，起點 4、5、6 各沿用 3、2、1 個已知相同的字元，最大的 LCP 是 4，答案是 abab')
    size, gap = 30, 3
    top = s.arr(120, 44, list(TEXT), first=0, size=size, gap=gap, fs=16, name='s')
    pi = top.pointer(0, 'i', up=False)
    pe = top.pointer(0, 'i + h', color=C.O)
    f = s.strings(120, 166, [TEXT[i:] for i in range(n)], size=size, gap=gap, gapy=8, tags=range(n), rank=True, heads=('名次', '起點', '後綴'), order=sa, fs=16)
    lx = f.right + 40
    s.label(lx, 150, 'LCP', fs=13, fill=C.MUTED, mono=True)
    lcp = [s.mono(lx, f.cy(r), '', fs=18, fw=700, fill=C.O) for r in range(n)]
    ti, tj = (s.mono(24, f.cy(0), c, fs=17, fw=700, fill=C.V).hide() for c in 'ij')
    vx, vy = 500, 160
    box = {name: s.var(vx, vy + 44 * k, name, 0, w=48, namew=44) for k, name in enumerate(('h', 'Max', 'pos'))}
    for k, (style, text) in enumerate((('warm', '比較後相同'), ('teal', '已知相同，不比較'), ('bad', '比較後不同'))):
        s.legend(vx + 8, 330 + 28 * k, [(style, text)], fs=14)

    def clear():
        for c in top:
            c.style('plain')
        for k in range(n):
            f.style(k, 0, n, 'plain')
        for t in lcp:
            t.set(fill=C.MUTED if t.text == '無' else C.INK3)
        for v in box.values():
            v.set(style='soft')

    def paint(i, j, q, style):
        """兩列的第 q 個字元與最上方的 s[i + q]。"""
        f[i][q].style(style)
        f[j][q].style(style)
        top[i + q].style(style)

    clear()
    ti.set(y=f.cy(rk[0])).show()
    tj.set(y=f.cy(rk[0] - 1)).show()
    s.step('下方是排好序的 8 個後綴。依起點 i = 0 到 7 的順序，把後綴 i 與上一列的後綴 j 比較，LCP 填在右側。最上方的 i + h 指向下一個要比較的字元。')
    Max = pos = 0
    say = {
        0: 'i = 0 是最下面一列，上一列是後綴 7。第一個字元都是 c，接著後綴 7 就結束了，h = 1。這是目前最長的，`Max` = 1，`pos` = 0。',
        1: 'i = 1 是名次 0，上面沒有後綴可以比較，直接跳過，h 是 0。',
        2: 'i = 2 是名次 3，上一列是後綴 5。第一個字元 b 與 a 就不同，h = 0。',
        3: 'i = 3 是名次 1，上一列是後綴 1。從第一個字元開始比較，連續 4 個相同，第 5 個不同，h = 4，更新 `Max` = 4，`pos` = 3。',
        4: 'i = 4：上一步的兩列各去掉第一個 a，就是這兩列。青色的 bab 已知相同，直接從第 4 個字元開始比較，c 與 a 不同，h = 3。',
        5: 'i = 5：上一步的兩列再各去掉一個 b。青色的 ab 已知相同，只比較第 3 個字元，c 與 a 不同，h = 2。',
        6: 'i = 6：青色的 b 已知相同，只比較第 2 個字元，c 與 a 不同，h = 1。從 i = 3 以來，最上方的 i + h 一直停在 7，沒有往回。',
        7: 'i = 7：h 減為 0，沒有已知相同的部分。第一個字元 c 與 b 就不同，h = 0。',
    }
    prev, good, reused, end = None, 0, 0, 0
    for i, r, j, h0, h in log:
        for v in box.values():
            v.set(style='soft')
        if prev and h0:                                # 上一步的兩列各去掉第一個字元
            for q in range(len(TEXT)):
                for k in prev:
                    if q < len(f[k]):
                        f[k][q].style('ghost' if q == 0 else 'teal' if q <= h0 else 'plain')
            box['h'].set(h0)
            s.phase(900)
        clear()
        top.point(pi, i)
        assert i + h0 >= end
        top.point(pe, i + h0)
        box['h'].set(h0)
        ti.set(y=f.cy(r)).show()
        if j is None:
            tj.hide()
            lcp[r].set(text='無', fill=C.MUTED)
            s.step(say[i])
            prev, end = None, i
            continue
        assert rk[j] == r - 1
        tj.set(y=f.cy(r - 1)).show()
        for q in range(h0):
            paint(i, j, q, 'teal')
        reused += h0
        s.phase(700)
        for q in range(h0, h):
            assert TEXT[i + q] == TEXT[j + q]
            paint(i, j, q, 'warm')
            top.point(pe, i + q + 1)
            box['h'].set(q + 1)
            good += 1
            s.phase(420)
        if i + h < n and j + h < n:
            assert TEXT[i + h] != TEXT[j + h]
            paint(i, j, h, 'bad')
        end = i + h
        lcp[r].set(text=h, fill=C.O)
        if h > Max:
            Max, pos = h, i
            box['Max'].set(Max, 'warm')
            box['pos'].set(pos, 'warm')
        s.step(say[i])
        prev = (i, j)
    real = [0] + [next(q for q in range(n + 1) if TEXT[a:][:q + 1] != TEXT[b:][:q + 1] or q >= min(n - a, n - b)) for a, b in zip(sa, sa[1:])]
    assert [int(t.text) for t in lcp[1:]] == real[1:] and (good, reused) == (5, 6) and good + reused == sum(real)
    assert TEXT[pos:pos + Max] == OUT and Max == max(real)
    clear()
    for t in (ti, tj, pi, pe):
        t.hide()
    r = rk[pos]
    for k in (sa[r - 1], pos):
        f.style(k, 0, Max - 1, 'ok')
    top.style(pos, pos + Max - 1, 'ok')
    lcp[r].set(fill=C.G)
    box['Max'].set(style='ok')
    box['pos'].set(style='ok')
    s.step('8 個後綴都處理完，最大的 LCP 是名次 1 的 4。從 `pos` = 3 取出 4 個字元，`s.substr(3, 4)` 是 abab，與範例輸出相同。')
    return s
