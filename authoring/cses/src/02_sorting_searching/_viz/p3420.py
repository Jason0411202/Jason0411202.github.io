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


def run():
    n, vals = len(X), sorted(set(X))
    s = Scene('範例 1 2 1 3 依右端點累加合法的子陣列：以 0、1、2、3 結尾的分別有 1、2、2、3 個，共 8 個')
    a = s.arr(76, 40, X, size=54, gap=8, first=0, name='x', style='dim')
    pl = a.pointer(0, 'l', color=C.T, dy=2)
    pr = a.pointer(0, 'r', up=False, dy=4).hide()
    f = a.frame(0, 0).hide()
    # inWindow 每格對應一種出現過的值，亮起代表目前在視窗內
    w = s.arr(432, 40, vals, size=54, gap=8, first=0, name='inWindow', style='dim')
    va = s.var(432, 168, 'ans', 0, w=54, namew=0, style='idle')
    va.name.set(x=-12, y=17, anchor='end')
    y0, pitch, gap = 162, 26, 10
    s.step('左上是陣列，箭頭 `l` 指著左端點。右上的 `inWindow` 每格對應一種出現過的值，亮起代表目前在視窗內，格子下方是壓縮後的索引。r 每右移一格，就把以 r 結尾的合法子陣列畫成橫條，放在陣列下方。')
    want, inside, l, ans, rows, new = _lefts(X), set(), 0, 0, 0, []
    for r, v in enumerate(X):
        # 第一步：加入 x[r] 前先移出重複的值
        for g in new:
            _dye(g, 'ok')
        va.set(style='idle')
        flag = w[vals.index(v)]
        a.point(pr, r).show()
        a[r].style('on')
        s.phase(420)
        out = []
        if v in inside:
            a[r].style('bad')
            flag.style('bad')
            j = next(i for i in range(l, r) if X[i] == v)
            a[j].style('bad')
            s.phase(620)
        l0 = l
        while v in inside:
            out.append(X[l])
            inside.discard(X[l])
            a[l].style('dim')
            w[vals.index(X[l])].style('dim')
            l += 1
            a.point(pl, l)
            a.fit(f, l, r - 1)
            s.phase(460)
        inside.add(v)
        a[r].style('soft')
        flag.style('teal')
        a.fit(f, l, r)
        a.style(l, r, 'soft')
        assert l == want[r]
        if out:
            cap = f'r = {r}：值 {v} 已經亮起，視窗內已有 {v}。從左端移出 {"、".join(map(str, out))}，`l` 由 {l0} 移到 {l}，再加入新的 {v}。紫框是視窗 [{l}, {r}]。'
        else:
            cap = f'r = {r}：值 {v} 沒有亮起，直接加入視窗，`l` 維持 {l}。紫框是視窗 [{l}, {r}]。'
        s.step(cap)
        # 第二步：累加橫條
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
        s.step(f'{who}，新增 {r} - {l} + 1 = {r - l + 1} 條橙色橫條，`ans` 變成 {ans}。')
    assert ans == rows == 8 == sum(len(set(X[l:r + 1])) == r - l + 1 for r in range(n) for l in range(r + 1))
    for g in new:
        _dye(g, 'ok')
    pl.hide()
    pr.hide()
    f.hide()
    for c in w:
        c.style('dim')
    a.style(0, n - 1, 'idle')
    va.set(style='ok')
    s.step('4 個右端點都處理完。綠色的橫條就是全部合法的子陣列，每一條只在自己的右端點算過一次，共 1 + 2 + 2 + 3 = 8 個。')
    return s
