"""1111 Longest Palindrome：Manacher。插入 # 之後，把右端最遠的迴文當成對稱的範圍，沿用對稱位置已經算好的 p。"""
from viz import C, Scene

TEXT, OUT = 'aybabtu', 'bab'
DEMO = 'babcbaa'  # 鏡像的三種情況都會出現：整段在框內、伸出框外、恰好到框邊


def _manacher(s):
    """AC 程式的步驟，另外記下每個位置的對稱位置 j、起始的 k0、逐對比較的結果與前後的 [l, r]。"""
    t = '#' + ''.join(c + '#' for c in s)
    m, l, r, best = len(t), 0, -1, 0
    p, log = [0] * m, []
    for i in range(m):
        k, j, old = 1, None, (l, r)
        if i <= r:
            j = l + r - i
            k = min(p[j], r - i + 1)
        k0, pairs = k, []
        while i - k >= 0 and i + k < m:
            pairs.append((i - k, i + k, t[i - k] == t[i + k]))
            if not pairs[-1][2]:
                break
            k += 1
        p[i] = k
        if i + k - 1 > r:
            l, r = i - k + 1, i + k - 1
        if p[i] > p[best]:
            best = i
        # 與暴力法核對：p[i] 確實是以 i 為中心的最長迴文，而且頭尾都是 #
        w = max(q for q in range(1, min(i, m - 1 - i) + 2) if t[i - q + 1:i + q] == t[i - q + 1:i + q][::-1])
        assert p[i] == w and t[i - k + 1] == t[i + k - 1] == '#'
        log.append(dict(i=i, j=j, k0=k0, pairs=pairs, k=k, old=old, new=(l, r)))
    return t, p, log, best


class _Row:
    """上下對齊的 t 與 p。紫框是右端最遠的迴文 [l, r]；i 與對稱位置 j 上方的長條標出各自的迴文，長條裡的數字是 p。"""

    def __init__(self, s, t, x, y, size=36, gap=4):
        self.s, self.y, self.size = s, y, size
        self.axis = s.line(0, y - 78, 0, y + size / 2, stroke=C.V, sw=1.8, dash='5 4', op=1).hide()
        self.a = s.arr(x, y, list(t), first=0, size=size, gap=gap, name='t', fs=18)
        self.f = self.a.frame(0, 0, pad=5)
        self.pl, self.pr = self.a.pointer(0, 'l'), self.a.pointer(0, 'r')
        self.py = self.a.low + 38
        self.p = s.cells(x, self.py, [''] * len(t), size=size, gap=gap, h=30, fs=17)
        s.mono(x - 12, self.py + 15, 'p', fs=15, fill=C.MUTED, anchor='end')
        self.low = self.py + 30
        self.arc = self.a.arc(0, 1, 'teal', h=26, dy=49, text='').hide()
        self.bj, self.bi = self._bar('teal'), self._bar('soft')
        self.over = [self._bar('bad'), self._bar('bad')]
        self.tj, self.ti = (s.mono(0, y - 46, ch, fs=16, fw=700, fill=c, op=1).hide() for ch, c in (('j', C.T), ('i', C.V)))
        self.box(0, -1)

    def _bar(self, style):
        return self.s.cell(0, self.y - 33, self.size, 22, '', style, 15, 5).hide()

    def _span(self, b, u, v, text=''):
        """讓長條 b 蓋住第 u 到 v 格。"""
        x1, x2 = self.a.cx(u) - self.size / 2, self.a.cx(v) + self.size / 2
        b.move(x1)
        b.resize(x2 - x1).text(text).show()

    def box(self, l, r, axis=False):
        for q, v in ((self.pl, l), (self.pr, r)):
            q.move(self.a.cx(max(v, 0)))
            q.show() if l < r else q.hide()
        self.a.fit(self.f, l, r)
        c = (self.a.cx(l) + self.a.cx(max(l, r))) / 2
        self.axis.set(x1=c, x2=c)
        self.axis.show() if axis else self.axis.hide()

    def clear(self):
        for c in self.a:
            c.style('idle')
        for c in self.p:
            if c.t.text != '':
                c.style('pale')
        for o in (self.bi, self.bj, self.arc, self.ti, self.tj, *self.over):
            o.hide()

    def at(self, i, k, text=None):
        """目前的中心 i 與它的長條。"""
        self.a[i].style('on')
        self.ti.set(x=self.a.cx(i)).show()
        self._span(self.bi, i - k + 1, i + k - 1, k if text is None else text)

    def mirror(self, i, j, pj, text=''):
        """對稱位置 j、它的迴文，以及連接 j 與 i 的弧線。"""
        self.tj.set(x=self.a.cx(j)).show()
        self.arc.at(j, i).text(text).show()
        if pj:
            self._span(self.bj, j - pj + 1, j + pj - 1, pj)
            self.p[j].style('teal')

    def tint(self, u, v, style, skip=()):
        for x in range(u, v + 1):
            if x not in skip:
                self.a[x].style(style)

    def put(self, i, v):
        self.p[i].text(v).style('warm')


def center():
    """奇數與偶數長度的迴文，插入 # 之後都有一個落在格子上的中心；p 是中心到一端的格數。"""
    s = Scene('bab 的中心是字元 a，abba 的中心在兩個 b 之間；插入 # 之後分別成為第 3 格的 a 與第 4 格的 #，p 是 4 與 5，原本的長度是 3 與 4')
    size, gap, x1, x2 = 34, 4, 20, 232
    s.label(x1, 4, '原字串', fs=14, fill=C.MUTED, anchor='start')
    s.label(x2, 4, '插入 # 之後的 t', fs=14, fill=C.MUTED, anchor='start')
    for w, y in (('bab', 26), ('abba', 146)):
        n = len(w)
        t, p, _, best = _manacher(w)
        assert best == n and p[best] == n + 1 and best - p[best] + 1 == 0
        a = s.arr(x1, y, list(w), size=size, gap=gap, index=False, fs=18)
        if n % 2:
            a[2].style('on')
        else:
            mid = (a.cx(2) + a.cx(3)) / 2
            s.line(mid, y - 8, mid, y + size + 8, stroke=C.V, sw=2.4, dash='5 4')
        s.arrow(a.cx(n) + size / 2 + 12, y + size / 2, x2 - 14, y + size / 2, stroke=C.LINE2)
        b = s.arr(x2, y, list(t), first=0, size=size, gap=gap, fs=18)
        for i, ch in enumerate(t):
            b[i].style('dim' if ch == '#' else 'pale')
        b[best].style('on')
        b.brace(best, best + p[best] - 1, f'p[{best}] = {p[best]}', color=C.V, fs=16, mono=True, fw=600, dy=-2)
        assert t.count('#') == p[best]
        s.label(x2 + len(t) * (size + gap) + 10, y + size / 2 - 11, f'{t.count("#")} 個 #', fs=15, fill=C.MUTED, anchor='start')
        s.label(x2 + len(t) * (size + gap) + 10, y + size / 2 + 11, f'{n} 個字元', fs=15, fill=C.V, anchor='start', fw=600)
    return s


def mirror():
    """自訂例子：對稱位置的 p 什麼時候可以直接沿用、什麼時候只能沿用框內的部分。"""
    t, p, log, _ = _manacher(DEMO)
    l, r = log[8]['old']
    c = (l + r) // 2
    assert (l, r, c) == (2, 12, 7) and all(t[c - d] == t[c + d] for d in range(r - c + 1))
    s = Scene('自訂例子 babcbaa：紫框 t[2..12] 對稱於位置 7，位置 9 沿用位置 5 的結果，位置 11 只能沿用框內的 2 格，位置 12 從 1 格繼續往外比較')
    s.legend(60, 8, [('teal', '對稱位置與沿用的部分'), ('ok', '比較後相同'), ('bad', '不同或超出紫框')])
    w = _Row(s, t, 60, 134)
    for i in range(9):
        w.p[i].text(p[i])
    w.clear()
    w.box(l, r, True)
    w.a[c].style('soft')
    s.step(f'自訂例子 {DEMO} 插入 # 之後的 t，位置 0 到 8 的 `p` 已經算好。紫框 t[2..12] 是目前右端最遠的迴文，以位置 7 的 c 為中心，虛線兩側左右對稱。')

    # i = 9：對稱位置的迴文完整落在框內
    q = log[9]
    i, j = q['i'], q['j']
    assert j == l + r - i == 5 and p[j] < r - i + 1
    w.clear()
    w.at(i, 1, '')
    s.phase(500)
    w.mirror(i, j, 0, f'{l} + {r} - {i} = {j}')
    w.a[j].style('tealfill')
    s.step('i = 9 在虛線右邊 2 格，虛線左邊 2 格的位置 5 就是它的對稱位置 j。i 往右多少，j 就往左多少，兩者相加總是 l + r，所以 j = 2 + 12 - 9 = 5。')
    w.mirror(i, j, p[j], f'{l} + {r} - {i} = {j}')
    w.tint(j - 1, j + 1, 'teal', [j])
    s.phase(900)
    x, y, same = q['pairs'][0]
    assert not same and len(q['pairs']) == 1 and t[j - 2] == t[y] and t[j + 2] == t[x] and l <= j - 2 and y <= r
    w.tint(i - 1, i + 1, 'teal', [i])
    w.at(i, p[i])
    for u in (j - 2, x, y):
        w.a[u].style('bad')
    w.put(i, p[i])
    s.step(f'`p[5]` = 2：j 兩側的 # 相同，再外面是 a 與 c，不同。這些格子都在紫框內，對稱到 i 的兩側也一樣：# 相同，再外面是 c 與 a，不同。所以 `p[9]` = 2。')

    # i = 11：對稱位置的迴文伸出框外
    w.clear()
    w.put(10, p[10])
    assert log[10]['j'] == 4 and p[4] == p[10] == 1
    s.phase(600)
    q = log[11]
    i, j = q['i'], q['j']
    assert j == 3 and p[j] == 4 > r - i + 1 == 2 == q['k0'] == p[i]
    w.clear()
    w.at(i, 1, '')
    w.mirror(i, j, p[j], f'{l} + {r} - {i} = {j}')
    w.a[j].style('tealfill')
    s.phase(900)
    w._span(w.over[0], j - p[j] + 1, l - 1)
    w._span(w.over[1], r + 1, i + p[j] - 1)
    w._span(w.bi, i - p[j] + 1, i + p[j] - 1, '')
    s.step('i = 11 的對稱位置是 2 + 12 - 11 = 3，`p[3]` = 4。它的迴文 t[0..6] 有兩格伸出紫框左端，對稱到 i 這一側，就是伸出紫框右端的兩格，以紅色標出。')
    a, b = i - 2, i + 2
    assert (a, b) == (9, 13) and t[1] != t[13] and t[a] != t[b]
    w.a[1].style('bad')
    w.a[13].style('bad')
    w.tint(j - 1, j + 1, 'teal', [j])
    w.tint(i - 1, i + 1, 'teal', [i])
    w.at(i, q['k0'], '')
    w.over[1].hide()
    s.step('紫框以外沒有對稱的保證：位置 1 是 b，位置 13 卻是 a。所以只能沿用框內的部分，也就是從 i 到 r 的 r - i + 1 = 12 - 11 + 1 = 2 格。')
    w.clear()
    w.box(l, r)
    w.at(i, p[i])
    w.tint(i - 1, i + 1, 'teal', [i])
    w.a[a].style('bad')
    w.a[b].style('bad')
    w.put(i, p[i])
    assert t[8:15].replace('#', '') == 'baa'
    s.step('從 2 開始繼續往外比較：位置 9 的 b 與位置 13 的 a 不同，`p[11]` = 2。若直接抄對稱位置的 4，就會把 t[8..14] 的 baa 誤認成迴文。')

    # i = 12：恰好到框邊，往外比較成功
    q = log[12]
    i, j = q['i'], q['j']
    assert j == 2 and p[j] == 1 == r - i + 1 and p[i] == 3
    w.clear()
    w.box(l, r, True)
    w.at(i, 1)
    w.mirror(i, j, p[j], f'{l} + {r} - {i} = {j}')
    w.a[j].style('tealfill')
    s.step('i = 12 就是 r，對稱位置是 2，`p[2]` = 1，從 i 到 r 也只有 1 格。能沿用的只有中心本身，紫框右邊的字元沒有對稱的保證，必須繼續往外比較。')
    w.box(l, r)
    w.bj.hide()
    w.tj.hide()
    w.arc.hide()
    w.a[j].style('idle')
    w.p[j].style('pale')
    for k, (x, y, same) in enumerate(q['pairs'], 2):
        assert same and y > r
        w.a[x].style('ok')
        w.a[y].style('ok')
        w.at(i, k)
        s.phase(600)
    w.put(i, p[i])
    s.phase(700)
    assert q['new'] == (10, 14)
    w.box(*q['new'])
    s.step('位置 11 與 13 都是 a，位置 10 與 14 都是 #，都相同，`p[12]` = 3。新的迴文 t[10..14] 右端更遠，紫框換成它，之後的位置改以它來對稱。')
    return s


def run():
    """範例。"""
    t, p, log, best = _manacher(TEXT)
    assert p == [1, 2, 1, 2, 1, 2, 1, 4, 1, 2, 1, 2, 1, 2, 1]
    s = Scene('範例 aybabtu 插入 # 之後由左到右算出 p，最大的是位置 7 的 4，對應原字串從索引 2 開始、長度 3 的 bab')
    s.legend(60, 8, [('teal', '對稱位置與沿用的部分'), ('ok', '比較後相同'), ('bad', '比較後不同')])
    w = _Row(s, t, 60, 134)
    sy = w.low + 26
    row = [s.cell(w.a.cx(2 * j + 1) - 18, sy, 36, 30, ch, 'idle', 17) for j, ch in enumerate(TEXT)]
    idx = [s.mono(c.cx, sy + 42, j, fs=13, fill=C.MUTED) for j, c in enumerate(row)]
    s.mono(48, sy + 15, 's', fs=15, fill=C.MUTED, anchor='end')
    s.step('範例 aybabtu 插入 # 之後是 15 格的 t，位置從 0 開始。最下排是原字串 s，每個字元對齊它在 t 中的位置。目標是由左到右算出每個 `p[i]`。')
    text = {
        1: 'i = 0 的左邊沒有字元，`p[0]` = 1。i = 1 兩側的 # 相同，再往外超出開頭，`p[1]` = 2。紫框是目前右端最遠的迴文 t[0..2]。',
        2: 'i = 2 在紫框內，對稱位置是 0 + 2 - 2 = 0，`p[0]` = 1，從 i 到 r 也只有 1 格。從 1 開始往外比較，a 與 y 不同，`p[2]` = 1。',
        6: 'i = 3 到 6 的情況與前面相同：y 與 b 只有兩側的 # 相同，`p` 是 2；# 兩側的字元都不同，`p` 是 1。紫框依序換成 t[2..4]、t[4..6]。',
        7: 'i = 7 在紫框右邊，沒有結果可以沿用，從 1 開始。往外比較，#、b、# 都相同，再外面的 y 與字元 t 不同，`p[7]` = 4，紫框換成 t[4..10]。',
        8: 'i = 8 的對稱位置是 4 + 10 - 8 = 6，`p[6]` = 1，從 i 到 r 有 3 格，取較小的 1。往外比較，a 與 b 不同，`p[8]` = 1。',
        9: 'i = 9 的對稱位置是 5，`p[5]` = 2，從 i 到 r 也是 2 格，兩側的 # 不必再比較。往外比較，a 與字元 t 不同，`p[9]` = 2。',
        10: 'i = 10 的對稱位置是 4，`p[4]` = 1，從 i 到 r 只有 1 格。往外比較，b 與字元 t 不同，`p[10]` = 1。',
        14: 'i = 11 到 14 的情況與 i = 3 到 6 相同，字元 t 與 u 的 `p` 是 2，# 的 `p` 是 1，沒有出現更長的迴文。',
    }
    for q in log:
        i, j, k0 = q['i'], q['j'], q['k0']
        fast = i in (0, 3, 4, 5, 6, 11, 12, 13, 14)
        w.clear()
        w.box(*q['old'], axis=not fast and j is not None and i > 2)
        w.at(i, k0)
        if j is not None and not fast:
            l, r = q['old']
            w.mirror(i, j, p[j], f'{l} + {r} - {i} = {j}')
            w.a[j].style('tealfill')
            w.tint(j - k0 + 1, j + k0 - 1, 'teal', [j])
            w.tint(i - k0 + 1, i + k0 - 1, 'teal', [i])
            s.phase(700)
        for k, (x, y, same) in enumerate(q['pairs'], k0 + 1):
            for u in (x, y):
                if not (same and w.a[u].st == 'teal'):
                    w.a[u].style('ok' if same else 'bad')
            if same:
                w.at(i, k)
            if not fast and k - k0 < len(q['pairs']):
                s.phase(480)
        w.put(i, p[i])
        if fast and i not in text:
            s.phase(420)
        w.box(*q['new'], axis=q['new'] == q['old'] and not fast and i > 2)
        if i in text:
            s.step(text[i])
        elif fast:
            s.phase(320)
    w.clear()
    w.box(0, -1)
    lo, hi = best - p[best] + 1, best + p[best] - 1
    assert best == 7 and (lo, hi) == (4, 10) and max(p) == p[best]
    w.tint(lo, hi, 'ok')
    w.a[best].style('okfill')
    w.p[best].style('okfill')
    w.ti.set(text='best', x=w.a.cx(best)).show()
    s.step('全部算完，最大的是 `p[7]` = 4，記為 `best` = 7。對應的迴文是綠色的 t[4..10]，共 7 格，其中 4 格是 #，3 格是原字串的字元。')
    a, L = lo // 2, p[best] - 1
    assert TEXT[a:a + L] == OUT and t[lo] == '#' and lo % 2 == 0
    for x in range(lo, hi + 1):
        if t[x] == '#':
            w.a[x].style('dim')
    for x in range(a, a + L):
        row[x].style('okfill')
        idx[x].set(fill=C.G)
    s.step('去掉 # 之後長度是 4 - 1 = 3。左端在 7 - 4 + 1 = 4，t[4] 是 #，它右邊的字元在 s 的索引是 4 / 2 = 2，所以答案是從 s[2] 開始的 bab。')
    return s
