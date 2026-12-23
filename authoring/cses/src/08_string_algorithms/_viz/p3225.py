"""3225 Inverse Suffix Array：後綴 = 首字元 + 後面的部分，後面的部分誰比較小可以直接由名次看出。"""
from viz import C, Scene

SA1 = [4, 1, 3, 5, 6, 7, 2]  # 範例輸入，位置從 1 開始
SAMPLE = 'aybabtu'


def _solve():
    """AC 程式：回傳 sa、rk、字串，以及每個名次的 (前一列後面的名次, 這一列後面的名次, 是否換字母, 字母)。"""
    sa = [v - 1 for v in SA1]
    n = len(sa)
    rk = [0] * n + [-1]
    for k, p in enumerate(sa):
        rk[p] = k
    s, letter, log = ['a'] * n, 0, [None]
    for k in range(1, n):
        x, y = rk[sa[k - 1] + 1], rk[sa[k] + 1]
        if x > y:
            letter += 1
        assert letter < 26
        s[sa[k]] = chr(ord('a') + letter)
        log.append((x, y, x > y, s[sa[k]]))
    return sa, rk, ''.join(s), log


def _suffix_array(w):
    return sorted(range(len(w)), key=lambda i: w[i:])


def force():
    """名次相鄰的兩個後綴，後面的部分順序相同時首字元可以相同，顛倒時必須嚴格變大。"""
    sa, rk, ans, log = _solve()
    s = Scene('名次 0 與 1 的後面部分名次是 3 與 6，首字元可以相同；名次 1 與 2 的後面部分名次是 6 與 0，首字元相同時順序會顛倒，必須由 a 換成 b')
    rows = [(1, 'a', 'a', True, '首字元相同，比後面的部分', '3 < 6，上面的比較小，正確'),
            (2, 'a', 'a', False, '首字元相同，比後面的部分', '6 > 0，上面的反而比較大'),
            (2, 'a', 'b', True, '首字元換成較大的 b', 'a < b，上面的比較小，正確')]
    for q, (k, c1, c2, ok, t1, t2) in enumerate(rows):
        x, y, forced, _ = log[k]
        assert (f'{x} {">" if forced else "<"} {y}' in t2) or q == 2
        assert ((c1, x) < (c2, y)) == ok
        y0 = 24 + q * 100
        for j, (r, c, v) in enumerate(((k - 1, c1, x), (k, c2, y))):
            yy = y0 + j * 40
            s.label(12, yy + 17, f'名次 {r}', fs=14, fill=C.MUTED, anchor='start')
            s.cell(70, yy, 36, 34, c, 'warm' if q == 2 and j else 'soft', 18, 5)
            s.cell(110, yy, 176, 34, f'後面的部分，名次 {v}', 'plain' if q == 2 else 'ok' if ok else 'bad', 15, 5)
        s.mark(316, y0 + 37, ok, r=11)
        s.label(338, y0 + 25, t1, fs=15, anchor='start', fill=C.INK3)
        s.label(338, y0 + 50, t2, fs=16, anchor='start', fw=700, fill=C.G if ok else C.R)
        if q:
            s.line(12, y0 - 13, 556, y0 - 13, stroke=C.LINE, sw=1.2)
    return s


def run():
    """範例：由上而下決定每個名次的首字元。"""
    sa, rk, ans, log = _solve()
    n = len(sa)
    assert ans == 'acbabbc' and _suffix_array(ans) == sa == _suffix_array(SAMPLE)
    s = Scene('範例的後綴數組減一後是 3 0 2 4 5 6 1，依名次決定首字元，在名次 2 與名次 5 換字母，還原出 acbabbc')
    size, gap, x0 = 40, 6, 96
    top = s.arr(x0, 40, [''] * n, first=0, size=size, gap=gap, name='s', fs=19)
    end = s.cell(top.cx(n) - size / 2, 40, size, size, '空', 'ghost', 15)
    s.mono(top.cx(n), 92, n, fs=13, fill=C.MUTED)
    rank = s.arr(x0, 108, rk, first=0, size=size, h=30, gap=gap, index=False, name='rk', fs=17, style='plain')
    y0, h = 206, 34
    for hx, t in ((40, '名次'), (88, '起點'), (134, '首字元')):
        s.label(hx, y0 - 18, t, fs=13, fill=C.MUTED)
    s.label(164, y0 - 18, '去掉首字元後', fs=13, fill=C.MUTED, anchor='start')
    versus = s.label(290, y0 - 18, '與上一列比較', fs=13, fill=C.MUTED, anchor='start')
    head, rest, note, char = [], [], [], []
    for k, p in enumerate(sa):
        y = y0 + k * h
        s.mono(40, y + 14, k, fs=16, fill=C.MUTED)
        s.mono(88, y + 14, p, fs=16, fw=600)
        head.append(s.cell(119, y, 30, 28, '', 'plain', 17, 5))
        rest.append(s.cell(154, y, 112, 28, '', 'plain', 15, 5))
        note.append(s.label(290, y + 14, '', fs=15, anchor='start', fw=500))
        char.append(s.g(154, y, op=0))

    def base():
        for c in list(top) + list(rank):
            c.style('idle' if c in top.cells else 'plain')
        end.style('ghost')
        for c in head + rest:
            c.style('plain')

    s.step('上排是要還原的字串 s，下方的 rk 是從每個位置開始的後綴的名次，由輸入減一後的 3 0 2 4 5 6 1 得到。下半部把後綴依名次由小到大排成 7 列。')

    def look(k):
        """第 k 列去掉首字元後，從右邊一格開始。"""
        p = sa[k]
        rest[k].text(f'rk[{p + 1}] = {rk[p + 1]}')

    look(0)
    p = sa[0]
    rest[0].style('teal')
    top[p].style('soft')
    head[0].style('soft')
    rank[p + 1].style('teal')
    top[p + 1].style('teal')
    s.step('名次 0 的後綴從位置 3 開始，紫色是它的首字元。去掉首字元後從位置 4 開始，也就是青色的部分，名次是 `rk[4]` = 3。')
    base()
    for k in range(1, n):
        look(k)
    k = sa.index(n - 1)
    p = sa[k]
    head[k].style('soft')
    top[p].style('soft')
    rest[k].style('teal')
    end.style('teal')
    rk_end = s.cell(top.cx(n) - size / 2, 108, size, 30, -1, 'teal', 17)
    s.step('其他各列也一樣，看起點右邊一格的名次。位置 6 的後綴只有一個字元，去掉之後是空字串，它比任何後綴都小，名次記為 -1。')

    letters = {}

    def fly(k, style):
        """首字元先填在這一列，再複製到字串的位置。"""
        p, c = sa[k], ans[sa[k]]
        head[k].text(c).style(style)
        f = s.cell(119, y0 + k * h, 30, 28, c, style, 17, 6).hide()
        s.phase(500)
        f.show()
        f.move(top.cx(p) - size / 2, 40)
        f.resize(size, size)
        letters[p] = f

    def calm():
        base()
        rk_end.style('plain')
        for f in letters.values():
            f.style('pale')
        for j in range(len(letters)):
            head[j].style('pale')

    calm()
    fly(0, 'on')
    s.step('由名次 0 開始填。它的首字元不會比其他後綴大，填最小的字母 a，所以 `s[3]` = a。')
    cap = {
        1: '名次 1：後面的部分是 3 < 6，順序已經正確，首字元可以相同，沿用 a，填入 `s[0]`。',
        2: '名次 2：後面的部分是 6 > 0，順序顛倒。首字元若也是 a，這個後綴會比上一列小，所以換成 b，填入 `s[2]`。',
        3: '名次 3：0 < 4，順序正確，沿用 b，填入 `s[4]`。',
        4: '名次 4：4 < 5，順序正確，沿用 b，填入 `s[5]`。',
        5: '名次 5：5 > -1，順序顛倒，換成 c，填入 `s[6]`。上一列的 b 後面還有字元，這一列後面是空的，只能靠首字元變大。',
        6: '名次 6：-1 < 2，順序正確，沿用 c，填入 `s[1]`。7 個字元全部填完。',
    }
    for k in range(1, n):
        calm()
        x, y, forced, c = log[k]
        rest[k - 1].style('bad' if forced else 'ok')
        rest[k].style('bad' if forced else 'ok')
        note[k].set(text=f'{x} {">" if forced else "<"} {y}，' + (f'換成 {c}' if forced else f'沿用 {c}'), fill=C.R if forced else C.G)
        s.phase(800)
        fly(k, 'warmfill' if forced else 'on')
        s.step(cap[k])
    calm()
    assert ''.join(letters[p].t.text for p in range(n)) == ans
    for f in letters.values():
        f.style('ok')
    for k, p in enumerate(sa):
        head[k].style('ok')
        rest[k].hide()
        note[k].hide()
        for j, c in enumerate(ans[p + 1:]):
            char[k].cell(j * 30, 0, 28, 28, c, 'plain', 16, 5)
        char[k].show()
    versus.hide()
    suf = [ans[p:] for p in sa]
    assert suf == sorted(suf)
    s.step('得到 acbabbc。把每一列的後綴完整寫出來，由上而下確實依字典序由小到大。範例輸出是 aybabtu，兩者不同，但後綴數組相同，都是正確答案。')
    return s


def enough():
    """任意兩列首字元相同時，去掉首字元後仍維持上下順序。"""
    sa, rk, ans, log = _solve()
    n = len(sa)
    s = Scene('7 列依首字元分成 a、b、c 三段，每一段內後面的名次由上而下遞增。名次 2 與名次 4 的首字元都是 b，去掉首字元後是名次 0 與名次 5，上下順序不變')
    groups = {}
    for k, p in enumerate(sa):
        groups.setdefault(ans[p], []).append(k)
    x, y0, h, sep = 40, 44, 40, 14
    top = [y0 + k * h + sep * (ord(ans[p]) - 97) for k, p in enumerate(sa)]
    cy = [y + 16 for y in top]
    s.label(x, y0 - 24, '名次', fs=13, fill=C.MUTED)
    s.label(x + 61, y0 - 24, '首字元', fs=13, fill=C.MUTED)
    s.label(x + 143, y0 - 24, '後面的名次', fs=13, fill=C.MUTED)
    pair, below = (2, 4), tuple(rk[sa[k] + 1] for k in (2, 4))
    assert below == (0, 5) and ans[sa[2]] == ans[sa[4]] and ans[sa[0]] < ans[sa[5]]
    r = x + 194  # 虛線框的右緣
    tx = r + 100
    s.label(tx, y0 - 24, '同一段由上而下遞增', fs=13, fill=C.MUTED, anchor='start')
    for c, ks in groups.items():
        v = [rk[sa[k] + 1] for k in ks]
        assert v == sorted(v) and ks == list(range(ks[0], ks[-1] + 1))
        s.rect(x + 28, top[ks[0]] - 6, r - x - 28, len(ks) * h + 4, fill='none', stroke=C.LINE2, sw=1.6, rx=9, dash='6 4')
        s.mono(tx, (cy[ks[0]] + cy[ks[-1]]) / 2, ' < '.join(map(str, v)), fs=17, fw=700, fill=C.G, anchor='start')
    for k, p in enumerate(sa):
        s.mono(x, cy[k], k, fs=17, fill=C.MUTED)
        s.cell(x + 43, top[k], 36, 32, ans[p], 'on' if k in pair else 'warm' if k in below else 'plain', 18, 5)
        s.cell(x + 118, top[k], 50, 32, rk[p + 1], 'soft' if k in pair else 'plain', 17, 5)
    for (k, to), d in zip(zip(pair, below), (62, 40)):
        x2, t = r + d, 12 if to > k else -12
        s.path(f'M{x + 172} {cy[k]} H{x2 - 12} Q{x2} {cy[k]} {x2} {cy[k] + t} V{cy[to] - t} Q{x2} {cy[to]} {x2 - 12} {cy[to]} H{r + 6}',
               stroke=C.O, sw=2.2, cap='round')
        s.path(f'M{r + 13} {cy[to] - 6} L{r + 5} {cy[to]} L{r + 13} {cy[to] + 6}', stroke=C.O, sw=2.2, cap='round', join='round')
    return s
