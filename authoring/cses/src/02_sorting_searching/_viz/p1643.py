from viz import *

X = [-1, 3, -2, 5, 3, -5, 2, 2]


def _span(y0, U, a, b):
    """數值 a 到 b 的長條在畫面上的 y 與高度，y0 是數值 0 的位置。"""
    return y0 - max(a, b) * U, abs(a - b) * U


def end():
    i = 4
    s = Scene('以第 4 個數結尾的子陣列有四個：前三個是以第 3 個數結尾的子陣列接上 5，第四個只有 5 自己')
    w, gap, row = 48, 6, 62
    cx = lambda k: 128 + (k - 1) * (w + gap) + (26 if k == i else 0)
    head = [sum(X[l - 1:i - 1]) for l in range(1, i)]
    best = max(head)
    assert head == [0, 1, -2] and best + X[i - 1] == 6
    s.brace(cx(1), cx(i - 1) + w, 38, '以第 3 個數結尾', down=False, color=C.T, fs=14, fw=600)
    s.brace(cx(i), cx(i) + w, 38, '目前的數', down=False, color=C.V, fs=14, fw=600)
    s.label(cx(i) + w + 26, 19, f'前面的總和 + {X[i - 1]}', fs=14, fill=C.MUTED, anchor='start', fw=600)
    for r, l in enumerate(range(1, i + 1)):
        y = 50 + r * row
        lead = l < i and head[l - 1] == best
        for k in range(l, i):
            s.cell(cx(k), y, w, w, X[k - 1], 'teal' if lead else 'idle', fs=18)
        s.cell(cx(i), y, w, w, X[i - 1], 'soft', fs=18)
        tx, ty = cx(i) + w + 26, y + w / 2
        if l < i:
            s.mono(tx, ty, f'{head[l - 1]} + {X[i - 1]} = {head[l - 1] + X[i - 1]}', fs=18, anchor='start',
                   fw=700 if lead else 500, fill=C.INK if lead else C.MUTED)
        else:
            s.mono(tx, ty, X[i - 1], fs=18, anchor='start', fw=700)
        if lead:
            s.label(cx(l) - 16, ty, '舊的 cur = 1', fs=15, fill=C.T, fw=700, anchor='end')
            s.label(tx + 150, ty, '接上時最大', fs=15, anchor='start', fw=700)
        if l == i:
            s.label(tx + 150, ty, '重新開始', fs=15, anchor='start', fw=700)
    return s


def drop():
    s = Scene('同樣高度的長條，從 -1 開始往上疊只到 2，從 0 開始到 3；從 1 開始則到 6，比從 0 開始的 5 高')
    U, y0, w = 24, 178, 50
    for q, (cur, x) in enumerate(((-1, 3), (1, 5))):
        x0 = 24 + q * 364
        neg = cur < 0
        s.label(x0 + 150, -20, f'舊的 cur 是 {cur}，目前的數是 {x}', fs=15, fw=700)
        s.line(x0, y0, x0 + 300, y0, stroke=C.LINE2, sw=2)
        s.mono(x0 - 10, y0, 0, fs=14, fill=C.MUTED, anchor='end')
        a, b, c = x0 + 22, x0 + 82, x0 + 220
        for left, lo, hi, style, text in ((a, 0, cur, 'bad' if neg else 'teal', cur),
                                          (b, cur, cur + x, 'soft', f'+{x}'), (c, 0, x, 'soft', f'+{x}')):
            y, h = _span(y0, U, lo, hi)
            fill, stroke, tx, sw = STYLES[style]
            s.rect(left, y, w, h, fill=fill, stroke=stroke, sw=sw, rx=3)
            s.mono(left + w / 2, y + h / 2, text, fs=16, fill=tx, fw=600)
        y = y0 - cur * U
        s.line(a + w, y, b, y, stroke=C.R if neg else C.T, sw=2)          # 接上時的起點
        win = max(cur + x, x)
        for left, v in ((b, cur + x), (c, x)):
            s.mono(left + w / 2, y0 - v * U - 14, v, fs=20, fw=700, fill=C.G if v == win else C.FAINT)
        s.label((a + b + w) / 2, y0 + 46, '接上前一段', fs=15, fw=600, fill=C.INK if win == cur + x else C.MUTED)
        s.label(c + w / 2, y0 + 46, '重新開始', fs=15, fw=600, fill=C.INK if win == x else C.MUTED)
        s.label(x0 + 150, y0 + 74, '起點低 1，終點也低 1' if neg else '起點高 1，終點也高 1', fs=14, fw=500,
                fill=C.R if neg else C.T)
        if q:
            s.line(x0 - 44, -28, x0 - 44, y0 + 82, stroke=C.LINE, dash='4 5')
    return s


def run():
    n = len(X)
    s = Scene('範例 -1 3 -2 5 3 -5 2 2：每個位置的柱子 cur 都從前一根柱子的高度出發，前一根低於 0 時改從 0 出發，最高的柱子是 9')
    U, y0, w = 17, 278, 34
    a = s.arr(40, 10, X, size=46, gap=18)
    f = a.frame(1, 1).hide()
    s.line(a.x - 14, y0, a.cx(n) + 40, y0, stroke=C.LINE2, sw=2)
    s.mono(a.x - 20, y0, 0, fs=14, fill=C.MUTED, anchor='end')
    s.label(a.x - 14, 96, '柱子的高度：以這個數結尾的最大總和 cur', fs=14, fill=C.MUTED, anchor='start')
    left = lambda i: a.cx(i) - 23
    top = s.g(0, y0)                                              # ans 的虛線
    top.line(a.x - 14, 0, a.cx(n) + 44, 0, stroke=C.O, sw=2.2, dash='7 5')
    tt = top.mono(a.cx(n) + 52, 0, '', fs=16, fill=C.O, anchor='start', fw=700)
    top.hide()
    s.step('每個數的下方會畫一根柱子，高度是 `cur`，也就是以這個數結尾的最大總和，負數畫在 0 的下方。紫色是目前的數，青色或紅色是舊的 `cur`，最高的柱子就是答案。')
    bars, cur, start, ans = {}, 0, 1, None
    last = None                                                   # 上一步的起點線、箭頭與文字
    seen = []
    for i in range(1, n + 1):
        x, old = X[i - 1], cur
        if last:
            for e in last:
                e.hide()
        if i > 1:
            bars[i - 1].style('bad' if old < 0 else 'teal')
        if i > 2:
            bars[i - 2].style('dim' if i - 2 < start else 'idle')
        a[i].style('soft')
        neg = i > 1 and old < 0
        base = 0 if neg else old
        ax = left(i) + w + 9
        x1 = left(i - 1) + w if i > 1 else a.x - 14
        guide = s.line(x1, y0 - old * U, ax, y0 - old * U, stroke=C.R if neg else C.T, sw=2)
        s.phase(520)
        if neg:                                                   # 舊的 cur 是負數：捨棄，起點回到 0
            for k in range(start, i):
                a[k].style('dim')
            start = i
            guide.set(y1=y0, y2=y0, stroke=C.V)
            s.phase(620)
        cur = max(old + x, x)
        assert cur == base + x == max(sum(X[l:i]) for l in range(i)) == sum(X[start - 1:i])
        ar = s.arrow(ax, y0 - base * U, ax, y0 - cur * U, stroke=C.V, sw=2.6)
        tx = s.mono(ax + 8, y0 - (base + cur) / 2 * U if i > 1 else y0 - 13, f'{x:+d}', fs=15, fill=C.V, anchor='start', fw=700)
        s.phase(520)
        bars[i] = _Pillar(s, left(i), w, y0, U)
        bars[i].style('soft')
        s.phase(30)
        bars[i].grow(cur)
        for k in range(start, i):
            a[k].style('pale')
        a.fit(f, start, i)
        s.phase(520)
        cap = f'第 {i} 個數是 {x}。'
        if i == 1:
            cap += f'前面沒有子陣列，從 0 出發，`cur` 變成 {cur}，柱子在 0 的下方。橙色虛線 `ans` 記下目前最高的柱子。'
        elif neg:
            cap += f'紅色柱子是舊的 `cur` = {old}，低於 0，接上它只會更低。所以捨棄前一段，從 0 重新開始，`cur` = {cur}。'
        else:
            cap += f'青色柱子是舊的 `cur` = {old}，沒有低於 0，所以從它的高度接著{"往上" if x > 0 else "往下"} {abs(x)}，`cur` = {cur}。'
        if ans is None or cur > ans:
            if ans is not None:
                cap += f'比虛線高，`ans` 升到 {cur}。'
            ans = cur
            top.move(y=y0 - ans * U).show()
            tt.set(text=f'ans = {ans}')
        elif i > 1:
            cap += f'沒有超過虛線，`ans` 仍是 {ans}。'
        s.step(cap)
        seen.append(cur)
        last = (guide, ar, tx)
    assert seen == [-1, 3, 1, 6, 9, 4, 6, 8] and ans == 9
    for e in last:
        e.hide()
    for i in range(1, n + 1):
        a[i].style('ok' if 2 <= i <= 5 else 'dim')
        bars[i].style('okfill' if i == 5 else 'dim')
    f.set(stroke=C.G)
    a.fit(f, 2, 5)
    s.step('全部 8 個數都處理完。最高的柱子在第 5 個數，對應綠框裡的子陣列 3 -2 5 3，總和是 9，與範例的輸出相同。')
    return s


class _Pillar:
    """以 0 為基準的柱子，正數向上、負數向下；grow() 從 0 長到指定的數值。"""

    def __init__(self, s, x, w, y0, U):
        self.y0, self.U = y0, U
        self.r = s.rect(x, y0, w, 0, rx=3)
        self.t = s.mono(x + w / 2, y0, '', fs=16, fw=700)

    def style(self, name):
        fill, stroke, tx, sw = STYLES[name]
        self.r.set(fill=fill, stroke=stroke, sw=sw)
        self.t.set(fill=tx)
        return self

    def grow(self, v):
        y, h = _span(self.y0, self.U, 0, v)
        self.r.set(y=y, height=h)
        # 夠高的柱子把數值寫在裡面，避免被虛線穿過
        self.t.set(text=v, y=y + 14 if v > 2 else y - 12 if v > 0 else y + h + 13)
