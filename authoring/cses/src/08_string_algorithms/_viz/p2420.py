"""2420 Palindrome Queries：正向與反向的加權總和，乘上不同的次方之後對齊，再逐項比較。"""
from viz import C, Scene, sub, sup

TEXT = 'aybabtu'
OPS = [(2, 3, 5), (1, 3, 'x'), (2, 3, 5), (1, 5, 'x'), (2, 3, 5)]
WANT = ['YES', 'NO', 'YES']
MOD = (1 << 61) - 1


def _val(c):
    return ord(c) - 96


class _Hash:
    """AC 程式的兩個 BIT，底數固定以便核對。"""

    def __init__(self, s, base=1234567890123456789 % MOD):
        self.n, self.s = len(s), [''] + list(s)
        self.pw = [1]
        for _ in range(self.n + 1):
            self.pw.append(self.pw[-1] * base % MOD)
        self.fwd, self.rev = [0] * (self.n + 1), [0] * (self.n + 1)
        for i in range(1, self.n + 1):
            self._put(i, _val(s[i - 1]))

    def _put(self, k, d):
        for bit, w in ((self.fwd, self.pw[k]), (self.rev, self.pw[self.n + 1 - k])):
            i = k
            while i <= self.n:
                bit[i] = (bit[i] + d * w) % MOD
                i += i & -i

    def change(self, k, x):
        d = _val(x) - _val(self.s[k])
        self._put(k, d)
        self.s[k] = x
        return d

    def _sum(self, bit, k):
        t = 0
        while k > 0:
            t = (t + bit[k]) % MOD
            k -= k & -k
        return t

    def query(self, a, b):
        F = self._sum(self.fwd, b) - self._sum(self.fwd, a - 1)
        R = self._sum(self.rev, b) - self._sum(self.rev, a - 1)
        res = F * self.pw[self.n + 1 - b] % MOD == R * self.pw[a] % MOD
        t = self.s[a:b + 1]
        assert res == (t == t[::-1])
        return res


def _pow(s, x, y, exp, fs=15, fill=C.INK3, fw=600, pre=''):
    """以 x 為中心寫出 pre 接上 B 的 exp 次方；exp 可以含字母。"""
    small = round(fs * 0.76)
    w1, w2 = 0.6 * fs * (len(pre) + 1), 0.6 * small * len(str(exp))
    left = x - (w1 + w2) / 2
    s.mono(left, y, pre + 'B', fs=fs, fill=fill, fw=fw, anchor='start')
    s.mono(left + w1 + 1, y - fs * 0.38, exp, fs=small, fill=fill, fw=fw, anchor='start')


def align():
    """兩段總和的次方不同，各自往右移到以 B 的 n + 1 次方結尾，再逐格比較。"""
    n, h = len(TEXT), _Hash(TEXT)
    s = Scene('字串 aybabtu 的正向與反向總和：查詢 [1, 3] 時正向乘以 B 的 5 次方、反向乘以 B 的 1 次方，查詢 [3, 5] 時都乘以 B 的 3 次方，兩段都落在 6 到 8 次方')
    x0, d, w = 84, 62, 48
    cx = lambda e: x0 + (e - 1) * d + w / 2
    top = s.arr(x0, 0, list(TEXT), first=1, size=w, gap=d - w, h=38, name='s', fs=19)
    box = top.frame(1, 0)
    y0, yf, yr = 92, 110, 162
    s.label(x0 - 12, y0, '次方', fs=14, fill=C.MUTED, anchor='end')
    for e in range(1, n + 2):
        s.mono(cx(e), y0, f'B{sup(e)}', fs=15, fill=C.INK3, fw=600)
        s.line(x0 + (e - 1) * d - 7, y0 + 14, x0 + (e - 1) * d - 7, yr + 46, stroke=C.LINE, sw=1)
    s.line(x0 + (n + 1) * d - 7, y0 + 14, x0 + (n + 1) * d - 7, yr + 46, stroke=C.LINE, sw=1)
    s.label(x0 - 14, yf + 20, '正向', fs=15, fill=C.INK3, anchor='end')
    s.label(x0 - 14, yr + 20, '反向', fs=15, fill=C.INK3, anchor='end')
    fwd = {i: s.cell(x0 + (i - 1) * d, yf, w, 40, TEXT[i - 1] + sub(i), 'pale', 19) for i in range(1, n + 1)}
    rev = {i: s.cell(x0 + (n - i) * d, yr, w, 40, TEXT[i - 1] + sub(i), 'pale', 19).hide() for i in range(1, n + 1)}
    mark = {e: (s.mark(cx(e), yr + 62, True).hide(), s.mark(cx(e), yr + 62, False).hide()) for e in (6, 7, 8)}
    note = [s.mono(x0 + (n + 1) * d + 6, yy + 20, '', fs=17, fw=700, fill=C.V, anchor='start') for yy in (yf, yr)]

    def pick(a, b):
        """只留下位置 a 到 b 的項。"""
        top.fit(box, a, b)
        for i in range(1, n + 1):
            for row, e in ((fwd, i), (rev, n + 1 - i)):
                row[i].move(x0 + (e - 1) * d).show().style('soft' if a <= i <= b else 'dim')

    def only(a, b):
        for i in range(1, n + 1):
            for row in (fwd, rev):
                row[i].show(1 if a <= i <= b else 0)

    def shift(row, i, e):
        row[i].move(x0 + (e - 1) * d)

    def compare(a, b):
        """乘完之後逐格比較，回傳是否全部相同。"""
        same = True
        for i in range(a, b + 1):
            e = i + n + 1 - b
            j = a + b - i
            assert (n + 1 - j) + a == e
            ok = TEXT[i - 1] == TEXT[j - 1]
            same &= ok
            for c in (fwd[i], rev[j]):
                c.style('ok' if ok else 'bad')
            mark[e][0 if ok else 1].show()
        assert same == h.query(a, b)
        return same

    s.step('上排是字串 s，位置從 1 開始。正向總和給位置 i 的權重是 B^i，所以 7 個字元由左到右排在 B^1 到 B^7。字母右下角的小字是位置。')
    for c in rev.values():
        c.show()
    s.step('反向總和給位置 i 的權重是 B^(8 - i)，順序恰好相反：位置 1 在 B^7，位置 7 在 B^1。')
    a, b = 1, 3
    pick(a, b)
    s.step('查詢 [1, 3] 只取位置 1、2、3 的項，其餘變灰。正向由左到右是 a、y、b，反向是 b、y、a，但是兩段的次方不同，還不能比較。')
    only(a, b)
    s.phase(500)
    for i in range(a, b + 1):
        shift(fwd, i, i + n + 1 - b)
    note[0].set(text=f'×B{sup(n + 1 - b)}')
    s.step('正向總和乘以 B^5，每一項的次方都加 5，整段往右移 5 格，由 B^1 到 B^3 變成 B^6 到 B^8。')
    for i in range(a, b + 1):
        shift(rev, i, n + 1 - i + a)
    note[1].set(text=f'×B{sup(a)}')
    s.step('反向總和乘以 B^1，整段往右移 1 格，由 B^5 到 B^7 變成 B^6 到 B^8。兩段的次方對齊了。')
    assert not compare(a, b)
    s.step('同一個次方上下比較：B^6 是 a 與 b，B^8 是 b 與 a，都不相同，所以兩個總和不相等，ayb 不是迴文。')
    for pair in mark.values():
        for m in pair:
            m.hide()
    for t in note:
        t.set(text='')
    a, b = 3, 5
    pick(a, b)
    s.step('改成查詢 [3, 5]。正向的三項在 B^3 到 B^5，反向的三項也在 B^3 到 B^5，左右順序相反。')
    only(a, b)
    s.phase(500)
    for i in range(a, b + 1):
        shift(fwd, i, i + n + 1 - b)
        shift(rev, i, n + 1 - i + a)
    assert n + 1 - b == a == 3
    for t in note:
        t.set(text=f'×B{sup(3)}')
    s.phase(900)
    assert compare(a, b)
    s.step('這一次兩邊都乘以 B^3，同樣落在 B^6 到 B^8。每一格上下都相同，兩個總和相等，所以 bab 是迴文。')
    return s


def general():
    """任意區間 [a, b]：兩段的右端離 n + 1 次方各差 n + 1 - b 與 a。"""
    N1, a, b = 13, 3, 5  # N1 代表 n + 1
    s = Scene('任意查詢 [a, b]：正向的次方是 a 到 b，離 n+1 還差 n+1-b；反向的次方是 n+1-b 到 n+1-a，離 n+1 還差 a；各自補足之後都以 n+1 次方結尾')
    x0, d, h = 70, 44, 34
    left = lambda e: x0 + (e - 1) * d
    right = lambda e: left(e) + d
    y1, y2, y3, y4 = 34, 96, 186, 228

    def seg(p, q, y, names, style):
        c = s.cell(left(p), y, (q - p + 1) * d, h, '', style, rx=7)
        for e, t in ((p, names[0]), (q, names[1])):
            s.mono(left(e) + d / 2 - 4, y + h / 2, 'v', fs=17, fw=600)
            s.mono(left(e) + d / 2 + 7, y + h / 2 + 6, t, fs=13, fw=600)
        s.mono((left(p) + right(q)) / 2, y + h / 2, '…', fs=17, fill=C.MUTED)
        return c

    def ends(p, q, y, names):
        for e, t in ((p, names[0]), (q, names[1])):
            _pow(s, left(e) + d / 2, y - 13, t, fs=14)

    end = right(N1)
    s.line(end, 0, end, y4 + h + 10, stroke=C.G, sw=2, dash='6 5')
    _pow(s, end + 26, 8, 'n+1', fs=15, fill=C.G)
    s.label(x0 - 14, y1 + h / 2, '正向', fs=15, fill=C.INK3, anchor='end')
    s.label(x0 - 14, y2 + h / 2, '反向', fs=15, fill=C.INK3, anchor='end')
    seg(a, b, y1, 'ab', 'pale')
    ends(a, b, y1, 'ab')
    p, q = N1 - b, N1 - a
    assert (p, q) == (8, 10) and b + (N1 - b) == N1 == q + a
    seg(p, q, y2, 'ba', 'pale')
    ends(p, q, y2, ('n+1-b', 'n+1-a'))
    for r, y, t in ((b, y1, 'n+1-b'), (q, y2, 'a')):
        s.arrow(right(r) + 6, y + h / 2, end - 4, y + h / 2, stroke=C.O, sw=2.2, head=8)
        s.label((right(r) + end) / 2, y + h / 2 - 13, f'還差 {t}', fs=14, fill=C.O, fw=600)
    s.label(x0 - 14, (y3 + y4 + h) / 2, '對齊後', fs=15, fill=C.INK3, anchor='end')
    ends(N1 - b + a, N1, y3, ('n+1+a-b', 'n+1'))
    seg(N1 - b + a, N1, y3, 'ab', 'soft')
    seg(N1 - b + a, N1, y4, 'ba', 'soft')
    xr = left(N1 - b + a) - 16
    for y, base, t in ((y3, 'F·', 'n+1-b'), (y4, 'R·', 'a')):
        w = 0.6 * 16 * 3 + 0.6 * 12 * len(t)
        _pow(s, xr - w / 2, y + h / 2, t, fs=16, fill=C.O, pre=base)
    return s


def run():
    """範例的五筆操作。"""
    n, h = len(TEXT), _Hash(TEXT)
    s = Scene('範例 aybabtu 的五筆操作：查詢 [3, 5] 得到 YES，位置 3 改成 x 之後得到 NO，位置 5 也改成 x 之後得到 YES')
    x0, size, gap = 78, 46, 10
    d = size + gap
    top = s.arr(x0, 0, list(TEXT), first=1, size=size, gap=gap, h=38, name='s', fs=19)
    val = s.cells(x0, 74, [_val(c) for c in TEXT], size=size, gap=gap, h=30, fs=16, style='plain')
    s.mono(x0 - 12, 89, 'val', fs=15, fill=C.MUTED, anchor='end')
    wf = [s.mono(top.cx(i), 124, f'B{sup(i)}', fs=15, fill=C.INK3, fw=600) for i in range(1, n + 1)]
    wr = [s.mono(top.cx(i), 148, f'B{sup(n + 1 - i)}', fs=15, fill=C.INK3, fw=600) for i in range(1, n + 1)]
    s.mono(x0 - 12, 124, 'fwd', fs=15, fill=C.MUTED, anchor='end')
    s.mono(x0 - 12, 148, 'rev', fs=15, fill=C.MUTED, anchor='end')
    box = top.frame(1, 0)
    ops = s.ops(520, 26, [' '.join(map(str, q)) for q in OPS], w=86, h=30, gap=10, fs=16)
    ya, yb = 208, 246
    g = s.g(0, 0)
    for e in (6, 7, 8):
        g.mono(top.cx(e - 3), ya - 13, f'B{sup(e)}', fs=14, fill=C.MUTED, fw=600)
    g.mono(top.x + 2 * d - 14, ya + 15, f'F·B{sup(3)}', fs=15, fill=C.INK3, anchor='end', fw=600)
    g.mono(top.x + 2 * d - 14, yb + 15, f'R·B{sup(3)}', fs=15, fill=C.INK3, anchor='end', fw=600)
    cf = [g.cell(top.cx(e) - size / 2, ya, size, 30, '', 'plain', 16) for e in (3, 4, 5)]
    cr = [g.cell(top.cx(e) - size / 2, yb, size, 30, '', 'plain', 16) for e in (3, 4, 5)]
    eq = s.label(top.x + 5 * d + 4, (ya + yb + 30) / 2, '', fs=16, fw=700, anchor='start', op=1)
    g.hide()
    inc = [s.mono(top.x, yy + 15, '', fs=16, fw=700, fill=C.O, anchor='start') for yy in (ya, yb)]

    def reset():
        for i in range(1, n + 1):
            top[i].style('idle')
            val[i - 1].style('plain')
            wf[i - 1].set(fill=C.INK3)
            wr[i - 1].set(fill=C.INK3)
        top.fit(box, 1, 0)
        g.hide()
        eq.set(text='')
        for t in inc:
            t.set(text='')

    def load(a, b):
        """填入對齊後的係數，回傳每一格是否相同。"""
        out = []
        for k, i in enumerate(range(a, b + 1)):
            u, v = _val(h.s[i]), _val(h.s[a + b - i])
            cf[k].text(u).style('soft')
            cr[k].text(v).style('soft')
            out.append(u == v)
        return out

    s.step('`val` 是字元值，a 到 z 對應 1 到 26。`fwd` 與 `rev` 兩排是每個位置在兩個總和中的權重。右側是五筆操作，依序處理。')
    out = []
    for k, op in enumerate(OPS):
        reset()
        ops.now(k)
        if op[0] == 1:
            _, p, x = op
            old = _val(h.s[p])
            diff = h.change(p, x)
            assert old == 2 and _val(x) == 24 and diff == 22
            val[p - 1].style('bad')
            top[p].style('bad')
            s.phase(700)
            top[p].text(x).style('warm')
            val[p - 1].text(24).style('warm')
            wf[p - 1].set(fill=C.O)
            wr[p - 1].set(fill=C.O)
            inc[0].set(text=f'fwd 的總和 + {diff}·B{sup(p)}')
            inc[1].set(text=f'rev 的總和 + {diff}·B{sup(n + 1 - p)}')
            s.step(f'第 {k + 1} 筆：位置 {p} 由 b 改成 x，`val[{p}]` 由 2 變成 24，`diff` = 24 - 2 = 22。`fwd` 加上 22·B^{p}，`rev` 加上 22·B^{n + 1 - p}。')
            continue
        _, a, b = op
        assert n + 1 - b == a == 3
        top.fit(box, a, b)
        for i in range(a, b + 1):
            top[i].style('pale')
            wf[i - 1].set(fill=C.V)
            wr[i - 1].set(fill=C.V)
        same = load(a, b)
        g.show()
        if k == 0:
            s.step('第 1 筆查詢 [3, 5]：F、R 是兩個總和在這一段的部分。兩者都乘以 B^3，次方對齊到 B^6 至 B^8，格子內是各個次方的係數。')
        else:
            s.phase(800)
        for i, ok in enumerate(same):
            for c in (cf[i], cr[i]):
                c.style('ok' if ok else 'bad')
        res = h.query(a, b)
        assert res == all(same)
        out.append('YES' if res else 'NO')
        ops.out(k, out[-1], C.G if res else C.R)
        eq.set(text='相等' if res else '不相等', fill=C.G if res else C.R)
        s.step({0: '每個次方的係數都相同：2 與 2、1 與 1、2 與 2。兩個總和相等，子字串 bab 是迴文，輸出 `YES`。',
                2: '第 3 筆再查 [3, 5]：B^6 的係數是 24 與 2，B^8 的係數是 2 與 24，都不相同。子字串 xab 不是迴文，輸出 `NO`。',
                4: '第 5 筆再查 [3, 5]：兩排的係數都是 24、1、24，總和相等。子字串 xax 是迴文，輸出 `YES`，三筆輸出與範例相同。'}[k])
    assert out == WANT
    return s
