"""1732 Finding Borders：最長的 border 是 pi[n-1]，較短的 border 都是它的 border，沿著 pi 往回跳就能全部列出。"""
from viz import C, Scene

TEXT = 'abcababcab'
OUT = [2, 5]


def _prefix(p):
    pi = [0] * len(p)
    for i in range(1, len(p)):
        j = pi[i - 1]
        while j > 0 and p[i] != p[j]:
            j = pi[j - 1]
        if p[i] == p[j]:
            j += 1
        pi[i] = j
    return pi


def _borders(w):
    """暴力法：前 L 個字元與後 L 個字元相同的長度，由小到大。"""
    return [k for k in range(1, len(w)) if w[:k] == w[-k:]]


SIZE, GAP, X = 40, 6, 66


def _mid(a, l, r):
    return (a.cx(l) + a.cx(r)) / 2


def _pair():
    """最長的 border u 與次長的 border v 的長度。"""
    v, u = _borders(TEXT)
    assert _borders(TEXT[:u]) == [v] and [v, u] == OUT
    return u, v


def chain():
    """u 的 border 也是 s 的 border：由 u 推到 s。"""
    (u, v), n, d = _pair(), len(TEXT), SIZE + GAP
    s = Scene('u = abcab 的開頭與結尾都是 v = ab。s 的開頭與結尾各有一份 u，所以 s 的開頭與結尾也都是 ab')
    a = s.arr(X + (n - u) / 2 * d, 20, list(TEXT[:u]), first=0, size=SIZE, gap=GAP, fs=18, index=False, name='u', style='pale')
    b = s.arr(X, 124, list(TEXT), first=0, size=SIZE, gap=GAP, fs=18, name='s', style='pale')
    for row, m in ((a, u), (b, n)):
        row.style(0, v - 1, 'ok')
        row.style(m - v, m - 1, 'ok')
    s.arrow(_mid(a, 0, v - 1), 20 + SIZE + 6, _mid(b, 0, v - 1), 124 - 7, stroke=C.G, sw=2)
    s.arrow(_mid(a, u - v, u - 1), 20 + SIZE + 6, _mid(b, n - v, n - 1), 124 - 7, stroke=C.G, sw=2)
    for l, r, dx in ((0, v - 1, -14), (u - v, u - 1, 14)):  # 箭頭的中點
        s.mono((_mid(a, l, r) + _mid(b, l + (n - u if l else 0), r + (n - u if l else 0))) / 2 + dx, 82, 'v', fs=17, fill=C.G, fw=700)
    b.brace(0, u - 1, '開頭的 u', color=C.V, fs=14)
    b.brace(n - u, n - 1, '結尾的 u', color=C.V, fs=14)
    return s


def inside():
    """s 中比 u 短的 border 一定是 u 的 border：由 s 推到 u。"""
    (u, w), n, d = _pair(), len(TEXT), SIZE + GAP
    s = Scene('w = ab 是 s 的 border 而且比 u 短，開頭的 w 落在開頭那份 u 的開頭，結尾的 w 落在結尾那份 u 的結尾，所以 u 的開頭與結尾都是 w')
    b = s.arr(X, 50, list(TEXT), first=0, size=SIZE, gap=GAP, fs=18, name='s', style='pale')
    a = s.arr(X + (n - u) / 2 * d, 176, list(TEXT[:u]), first=0, size=SIZE, gap=GAP, fs=18, index=False, name='u', style='pale')
    for row, m in ((a, u), (b, n)):
        row.style(0, w - 1, 'teal')
        row.style(m - w, m - 1, 'teal')
    s.arrow(_mid(b, 0, w - 1), b.low + 2, _mid(a, 0, w - 1), 176 - 7, stroke=C.T, sw=2)
    s.arrow(_mid(b, n - w, n - 1), b.low + 2, _mid(a, u - w, u - 1), 176 - 7, stroke=C.T, sw=2)
    for l, r, dx in ((0, w - 1, -14), (u - w, u - 1, 14)):
        s.mono((_mid(a, l, r) + _mid(b, l + (n - u if l else 0), r + (n - u if l else 0))) / 2 + dx, 150, 'w', fs=17, fill=C.T, fw=700)
    b.brace(0, u - 1, '開頭的 u', down=False, color=C.V, fs=14)
    b.brace(n - u, n - 1, '結尾的 u', down=False, color=C.V, fs=14)
    return s


def run():
    """範例：len 由 pi[9] = 5 跳到 pi[4] = 2，再跳到 pi[1] = 0。"""
    n, pi = len(TEXT), _prefix(TEXT)
    s = Scene('範例 abcababcab：從 pi[9] = 5 跳到 pi[4] = 2，再跳到 pi[1] = 0，依序得到 border 長度 5 與 2，反轉後輸出 2 5')
    size, gap, x, y = 42, 10, 60, 46
    a = s.arr(x, y, list(TEXT), first=0, size=size, gap=gap, fs=19, name='s')
    low = a.low + 20
    s.mono(x - 12, low, 'pi', fs=15, fill=C.MUTED, anchor='end')
    num = [s.mono(a.cx(i), low, v, fs=17, fill=C.INK3, fw=600) for i, v in enumerate(pi)]
    ring = s.circle(a.cx(n - 1), low, 15, fill='none', stroke=C.O, sw=2.2, op=0)
    front, back = a.frame(0, 0, pad=3, sw=2.4).hide(), a.frame(0, 0, pad=3, sw=2.4).hide()
    tf, tb = (s.label(a.cx(i), y - 17, '', fs=14, fill=C.V, fw=600).hide() for i in (0, n - 1))
    vl = s.var(x + 20, low + 44, 'len', '', w=48)
    tray = s.tray(x + 190, low + 38, 3, w=48, h=34)
    s.mono(x + 180, low + 62, 'borders', fs=15, fill=C.MUTED, anchor='end')
    note = s.label(x + 380, low + 62, '', fs=16, anchor='start', fill=C.G, fw=600)
    s.step('上排是字串 s，下排是算好的 `pi`，`pi[i]` 是 s[0..i] 最長的 border 長度。目標是由長到短找出所有 border，把長度放進 `borders`。')

    def look(i):
        """圈出要查的 pi[i]。"""
        for k, t in enumerate(num):
            t.set(fill=C.O if k == i else C.INK3)
        ring.set(cx=a.cx(i)).show()

    def paint(k, inner=0):
        """紫色是目前長度 k 的 border，綠色是它的頭尾各 inner 格。"""
        for i in range(n):
            a[i].style('soft' if i < k or i >= n - k else 'plain')
        for l, r in ((0, inner - 1), (k - inner, k - 1), (n - k, n - k + inner - 1), (n - inner, n - 1)):
            for i in range(l, r + 1):
                a[i].style('ok')

    text = {
        5: '先查 `pi[9]` = 5：整個字串最長的 border 長度是 5。兩個紫框是 s 的前 5 個與後 5 個字元，都是 abcab。把 5 放進 `borders`。',
        2: '`len` 變成 2，紫框縮小成 s 的前 2 個與後 2 個字元，都是 ab。把 2 放進 `borders`。',
    }
    ask = {
        5: '接著找 abcab 的 border。abcab 就是開頭的紫框 s[0..4]，所以查 `pi[4]` = 2：它的開頭與結尾都是綠色的 ab。',
        2: '再找 ab 的 border。ab 是 s[0..1]，`pi[1]` = 0，代表 ab 沒有 border，`len` 變成 0，迴圈結束。',
    }
    out, cells = [], []
    look(n - 1)
    s.phase(700)
    k = pi[n - 1]
    while k > 0:
        assert TEXT[:k] == TEXT[-k:]
        paint(k)
        a.fit(front, 0, k - 1)
        a.fit(back, n - k, n - 1)
        tf.set(text=f'前 {k} 個', x=_mid(a, 0, k - 1)).show()
        tb.set(text=f'後 {k} 個', x=_mid(a, n - k, n - 1)).show()
        vl.set(k, 'warm')
        s.phase(700)
        c = s.cell(a[k - 1].x, y, 48, 34, k, 'warm', fs=18).hide()
        s.phase(30)
        c.show()
        c.move(*tray.slot(len(out)))
        out.append(k)
        cells.append(c)
        s.step(text[k])
        c.style('soft')
        vl.set(style='soft')
        look(k - 1)
        nxt = pi[k - 1]
        assert nxt == max(_borders(TEXT[:k]), default=0)
        paint(k, nxt)
        if nxt == 0:
            vl.set(nxt, 'warm')
        s.step(ask[k])
        k = nxt
    assert out == OUT[::-1] == _borders(TEXT)[::-1]
    for g in (front, back, tf, tb, ring):
        g.hide()
    for t in num:
        t.set(fill=C.INK3)
    for i in range(n):
        a[i].style('plain')
    vl.set(style='soft')
    for r, c in enumerate(reversed(cells)):
        c.move(*tray.slot(r))
        c.style('okfill')
    note.set(text='反轉後由小到大')
    s.step('依序得到的長度是 5、2，由長到短。以 `reverse` 反轉之後輸出 2 5，與範例輸出相同。')
    return s
