from viz import *

X = [1, 2, 1, 3]


def _lefts(x):
    """每個右端點 r 的最小合法左端點，直接依定義檢查。"""
    return [next(l for l in range(r + 1) if len(set(x[l:r + 1])) == r - l + 1) for r in range(len(x))]


def _strip(s, a, l, r, y, vals, style, h=26, bad=()):
    """子陣列 [l, r] 畫成一條橫條，對齊陣列 a 的位置，值寫在各自的正下方；bad 是要標成紅色的位置。"""
    x1, x2 = a._span(l, r, 0)
    g = s.g(0, y)
    fill, stroke, tx, sw = STYLES[style]
    g.r = g.rect(x1, 0, x2 - x1, h, fill=fill, stroke=stroke, sw=sw, rx=h / 2)
    g.ts = []
    for i in range(l, r + 1):
        if i in bad:
            g.rect(a.cx(i) - 13, 2, 26, h - 4, fill=C.R, stroke='none', sw=0, rx=5)
        g.ts.append(g.mono(a.cx(i), h / 2, vals[i], fs=16, fw=700, fill=C.WHITE if i in bad else tx))
    return g


def _dye(g, style):
    fill, stroke, tx, sw = STYLES[style]
    g.r.set(fill=fill, stroke=stroke, sw=sw)
    for t in g.ts:
        t.set(fill=tx)


def _vbrace(s, x, y1, y2, lines, color):
    """右側的直向括號，文字寫在括號右邊。lines 是 (文字, 字級, 是否等寬) 的清單。"""
    s.path(f'M{num(x)} {num(y1)} h9 V{num(y2)} h-9', stroke=color, sw=1.8, join='round')
    m = (y1 + y2) / 2 - (len(lines) - 1) * 11
    for k, (t, fs, mono) in enumerate(lines):
        s.label(x + 20, m + k * 22, t, fs=fs, fill=color, anchor='start', fw=700 if k == 0 else 500, mono=mono)


def count():
    v, r = [4, 2, 7, 2, 5, 3], 5
    l = _lefts(v)[r]
    assert l == 2 and v[1] == v[3] == 2
    s = Scene('陣列 4 2 7 2 5 3 固定右端點 5：左端點 2 到 5 的四個子陣列互不相同，左端點 0 與 1 的兩個都同時包含兩個 2')
    a = s.arr(130, 34, v, size=50, gap=8, first=0)
    a[1].style('bad')
    a[3].style('bad')
    a.pointer(r, 'r = 5', up=False)
    y0, p = 122, 34
    for i in range(r + 1):
        ok = len(set(v[i:r + 1])) == r + 1 - i
        assert ok == (i >= l)
        y = y0 + i * p
        s.label(20, y + 13, f'左端點 {i}', fs=15, anchor='start', fill=C.G if ok else C.R, fw=500)
        _strip(s, a, i, r, y, v, 'ok' if ok else 'bad', bad=() if ok else (1, 3))
    xr = a.cx(r) + 40
    _vbrace(s, xr, y0 + 2, y0 + p + 24, [('都包含兩個 2', 15, False), ('不合法', 15, False)], C.R)
    _vbrace(s, xr, y0 + l * p + 2, y0 + r * p + 24, [(f'合法的有 {r - l + 1} 個', 16, False), (f'r - l + 1 = {r} - {l} + 1', 15, True)], C.G)
    return s


def keep():
    v, r = [1, 2, 2, 1], 3
    old, last = _lefts(v)[r - 1], 0
    assert (old, last + 1) == (2, 1) and v[last] == v[r] and _lefts(v)[r] == max(old, last + 1)
    s = Scene('陣列 1 2 2 1 處理最後的 1：上一個 1 在索引 0，只避開它的話左端點是 1，視窗仍有兩個 2；取較大的 2 才沒有重複')
    a = s.arr(140, 74, v, size=54, gap=12, first=0)
    a[0].style('warm')
    a[3].style('warm')
    a[1].style('teal')
    a[2].style('teal')
    x1, x2, yt = a.cx(0), a.cx(3), a.y - 6
    s.path(f'M{x1} {yt} C{x1 + 26} {yt - 34} {x2 - 26} {yt - 34} {x2} {yt}', stroke=C.O, sw=2)
    s.label((x1 + x2) / 2, yt - 40, '兩個 1 不能都在視窗內，左端點至少是 1', fs=15, fill=C.O, fw=500)
    x1, x2, yb = a.cx(1), a.cx(2), a.low + 4
    s.path(f'M{x1} {yb} C{x1 + 14} {yb + 22} {x2 - 14} {yb + 22} {x2} {yb}', stroke=C.T, sw=2)
    s.label((x1 + x2) / 2, yb + 30, '兩個 2 不能都在視窗內，左端點至少是 2，也就是原本的 l', fs=15, fill=C.T, fw=500)
    y = yb + 58
    for k, (l, title, ok) in enumerate(((last + 1, 'l = last[1] + 1 = 1', False), (old, 'l = max(2, 1) = 2', True))):
        yy = y + k * 44
        assert (len(set(v[l:r + 1])) == r + 1 - l) == ok
        _strip(s, a, l, r, yy, v, 'ok' if ok else 'bad', h=30, bad=() if ok else (1, 2))
        s.mono(a.cx(r) + 48, yy + 15, title, fs=15, fw=700, anchor='start', fill=C.G if ok else C.R)
        s.mark(a.cx(r) + 48 + tw(title, 15) + 20, yy + 15, ok, r=10)
    return s


def run():
    n, vals = len(X), sorted(set(X))
    s = Scene('範例 1 2 1 3 依右端點累加合法的子陣列：以 0、1、2、3 結尾的分別有 1、2、2、3 個，共 8 個')
    a = s.arr(76, 40, X, size=54, gap=8, first=0, name='x', style='dim')
    pl = a.pointer(0, 'l', color=C.T, dy=2)
    pr = a.pointer(0, 'r', up=False, dy=4).hide()
    f = a.frame(0, 0).hide()
    # last 以數值查詢，下方標的是數值
    b = s.arr(416, 40, [-1] * len(vals), size=54, gap=8, index=False, name='last')
    for c, v in zip(b, vals):
        s.label(c.cx, b.y + 66, f'值 {v}', fs=13, fill=C.MUTED)
    calc = s.mono(416, 150, '', fs=15, anchor='start', fw=700, fill=C.T)
    va = s.var(416, 178, 'ans', 0, w=54, namew=0, style='idle')
    va.name.set(x=-12, y=17, anchor='end')
    y0, pitch, gap = 162, 26, 10
    s.step('左上是陣列，箭頭 `l` 指著左端點。右上的 `last` 記錄每個值上一次出現的索引，-1 代表還沒出現過。r 每右移一格，就把以 r 結尾的合法子陣列畫成橫條，放在陣列下方。')
    want, last, l, ans, rows, new, red = _lefts(X), {v: -1 for v in vals}, 0, 0, 0, [], None
    for r, v in enumerate(X):
        # 第一步：決定左端點
        for g in new:
            _dye(g, 'ok')
        va.set(style='idle')
        k = vals.index(v)
        for c in b:
            c.style('idle')
        a.point(pr, r).show()
        a[r].style('on')
        s.phase(420)
        b[k + 1].style('warm')
        old, seen = l, last[v]
        l = max(l, seen + 1)
        calc.set(text=f'l = max({old}, {seen} + 1) = {l}')
        if seen >= old:
            red = seen
            a[seen].style('bad')
            a[r].style('bad')
            s.phase(700)
            a.style(old, l - 1, 'dim')
            a[seen].style('bad')
            a.point(pl, l)
        a.fit(f, l, r)
        a.style(l, r, 'soft')
        assert l == want[r]
        if seen < 0:
            cap = f'r = {r}：值 {v} 的 `last` 是 -1，還沒出現過。-1 + 1 = 0 不比原本的 `l` 大，`l` 維持 {l}。紫框是視窗 [{l}, {r}]。'
        else:
            cap = f'r = {r}：值 {v} 的 `last` 是 {seen}，就是紅色的那一格，它在視窗內會與新的 {v} 重複。`l` 直接跳到它的下一格，{seen} + 1 = {l}。'
        s.step(cap)
        # 第二步：累加橫條，並更新 last
        if red is not None:
            a[red].style('dim')
            red = None
        last[v] = r
        b[k + 1].text(r)
        s.phase(420)
        new = []
        for i in range(l, r + 1):
            new.append(_strip(s, a, i, r, a.y + 14, X, 'warm', h=22).hide())
        s.phase(30)
        top = y0 + rows * pitch + r * gap
        mid = top + (len(new) - 1) * pitch / 2 + 11
        for q, g in enumerate(new):
            g.show().move(y=top + q * pitch)
        s.mono(22, mid, f'r = {r}', fs=14, anchor='start', fill=C.MUTED)
        s.label(a.cx(n - 1) + 38, mid, f'{len(new)} 個', fs=15, anchor='start', fill=C.INK3, fw=700)
        rows += len(new)
        ans += r - l + 1
        va.set(ans, 'warm')
        who = f'左端點只能是 {l}' if l == r else f'左端點可以是 {"、".join(map(str, range(l, r + 1)))}'
        s.step(f'`last` 更新為 {r}。{who}，新增 {r} - {l} + 1 = {r - l + 1} 條橙色橫條，`ans` 變成 {ans}。')
    assert ans == rows == 8 == sum(len(set(X[l:r + 1])) == r - l + 1 for r in range(n) for l in range(r + 1))
    for g in new:
        _dye(g, 'ok')
    pl.hide()
    pr.hide()
    f.hide()
    calc.set(text='')
    for c in b:
        c.style('idle')
    a.style(0, n - 1, 'idle')
    va.set(style='ok')
    s.step('4 個右端點都處理完。綠色的橫條就是全部合法的子陣列，每一條只在自己的右端點算過一次，共 1 + 2 + 2 + 3 = 8 個。')
    return s
