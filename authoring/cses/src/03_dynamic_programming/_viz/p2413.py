from itertools import product

from viz import *

# 題目附圖由左數來第 3 座塔，高度 6
ART = ['+---+---+', '|   |   |', '+---+---+', '|       |', '|       |', '|       |', '+---+---+',
       '|   |   |', '+---+   |', '|   |   |', '+---+---+', '|       |', '+-------+']


def _parse(art):
    """由下往上讀出每一層：(是不是一塊寬 2, (左邊是否延伸下面的積木, 右邊是否延伸))。"""
    out = []
    for row in range(len(art) - 2, 0, -2):
        wide = art[row][4] == ' '
        ext = tuple(art[row + 1][c] == ' ' for c in (2, 6))
        assert not wide or ext[0] == ext[1]
        out.append((wide, ext))
    return out


def _next(wide):
    """下面一層是 wide 時，新的一層有哪些蓋法。"""
    if wide:
        return [(True, (True, True)), (True, (False, False)), (False, (False, False))]
    return [(True, (False, False))] + [(False, e) for e in product((True, False), repeat=2)]


def _towers(h):
    out = [[(True, (False, False))], [(False, (False, False))]]
    for _ in range(h - 1):
        out = [t + [n] for t in out for n in _next(t[-1][0])]
    return out


def _count(h):
    """與 AC 程式相同的遞推，回傳 a[1..h]、b[1..h]。"""
    a, b = [None, 1], [None, 1]
    for i in range(1, h):
        a.append(2 * a[i] + b[i])
        b.append(a[i] + 4 * b[i])
    return a, b


H = 6
A, B = _count(H)
assert A[2] + B[2] == 8 and A[6] + B[6] == 2864
for _h in range(1, 6):
    _t = _towers(_h)
    assert len({str(t) for t in _t}) == len(_t) == A[_h] + B[_h]
    assert sum(t[-1][0] for t in _t) == A[_h]
TOWER = _parse(ART)
assert len(TOWER) == H and all(n in _next(t[0]) for t, n in zip(TOWER, TOWER[1:]))


def _blocks(tower):
    """把逐層的選擇還原成積木：(起始層, 結束層, 左緣, 右緣)，層從 0 開始，左右以半寬為單位。"""
    out, open_ = [], {}
    for k, (wide, ext) in enumerate(tower):
        for side in ((0,) if wide else (0, 1)):
            if ext[side]:
                open_[side][1] = k
            else:
                open_[side] = [k, k, side, 2 if wide else side + 1]
                out.append(open_[side])
        if wide:
            open_[1] = open_[0]
    return [tuple(b) for b in out]


def _draw(s, x, base, tower, w, h, colored=True, sw=1.8, lower='plain'):
    """畫出一座塔，base 是底部的 y 座標。最上層新放的積木是橙色，延伸的積木是青色。"""
    g = s.g(0, 0)
    top = len(tower) - 1
    for k0, k1, l, r in _blocks(tower):
        style = lower
        if colored and k1 == top:
            style = 'warm' if k0 == top else 'teal'
        fill, stroke, _, _ = STYLES[style]
        if style == lower:
            stroke = C.INK3
        g.rect(x + l * w, base - (k1 + 1) * h, (r - l) * w, (k1 - k0 + 1) * h, fill=fill, stroke=stroke, sw=sw, rx=3)
    return g


def layers():
    """題目附圖的第 3 座塔，切成一層一層之後，每一層是新放或延伸。"""
    s = Scene('題目附圖由左數來第 3 座塔切成 6 層：由下往上依序是新放寬 2、左右都新放、左邊新放右邊延伸、新放寬 2、延伸寬 2、左右都新放')
    w, h, gap = 50, 32, 13
    n = len(TOWER)
    base = n * (h + gap) - gap
    _draw(s, 0, base - (n * gap - gap) / 2, TOWER, w, h, colored=False, sw=2.2)
    s.arrow(130, base / 2, 176, base / 2, stroke=C.MUTED, sw=2)
    x = 262
    for k, (wide, ext) in enumerate(TOWER):
        y = base - (k + 1) * h - k * gap
        s.label(x - 14, y + h / 2, f'第 {k + 1} 層', fs=15, anchor='end', fill=C.MUTED)
        for side in ((0,) if wide else (0, 1)):
            e = ext[side]
            fill, stroke, _, sw = STYLES['teal' if e else 'warm']
            ww = 2 * w if wide else w
            if e:   # 延伸：與下面那一段是同一塊積木，把空隙接起來
                s.rect(x + side * w + 5, y + h - 1, ww - 10, gap + 2, fill=fill, stroke='none', sw=0)
                for xx in (x + side * w + 5, x + side * w + ww - 5):
                    s.line(xx, y + h, xx, y + h + gap, stroke=stroke, sw=1.6)
            s.rect(x + side * w, y, ww, h, fill=fill, stroke=stroke, sw=sw, rx=3)
        if wide:
            txt = '一塊寬 2，' + ('延伸下面的積木' if ext[0] else '新放')
        elif ext == (False, False):
            txt = '兩塊寬 1，左右都新放'
        else:
            txt = '兩塊寬 1，' + '，'.join(f'{nm}邊{"延伸" if e else "新放"}' for nm, e in zip('左右', ext))
        s.label(x + 2 * w + 18, y + h / 2, txt, fs=15, anchor='start')
    s.legend(x, base + 30, [('warm', '新放的積木'), ('teal', '延伸，與下面是同一塊積木')], fs=14)
    return s


def trans():
    """第 i 層與第 i + 1 層各有兩種形狀，列出全部的蓋法。"""
    s = Scene('第 i 層是一塊寬 2 時，第 i+1 層有 2 種寬 2 的蓋法與 1 種兩塊寬 1 的蓋法；第 i 層是兩塊寬 1 時，有 1 種寬 2 的蓋法與 4 種兩塊寬 1 的蓋法')
    w, h = 29, 27
    x1, x2, rowh = 150, 344, 152
    top = 64
    s.label(x1 + 72, 6, '第 i+1 層是一塊寬 2', fs=15, fw=700)
    s.label(x2 + 158, 6, '第 i+1 層是兩塊寬 1', fs=15, fw=700)
    name = {(True, True): ('左延伸', '右延伸'), (True, False): ('左延伸', '右新放'), (False, True): ('左新放', '右延伸'), (False, False): ('左新放', '右新放')}
    for r, wide in enumerate((True, False)):
        y = top + r * rowh
        base = y + 2 * h
        s.label(0, y + 2, '第 i 層是', fs=15, anchor='start')
        s.label(0, y + 26, '一塊寬 2' if wide else '兩塊寬 1', fs=15, anchor='start', fw=700)
        s.label(0, y + 56, f'共 {"a" if wide else "b"}[i] 種塔', fs=15, anchor='start', fill=C.V, fw=600)
        opts = _next(wide)
        for col, (x, mine) in enumerate(((x1, [o for o in opts if o[0]]), (x2, [o for o in opts if not o[0]]))):
            s.rect(x - 14, y - 28, 172 if col == 0 else 344, rowh - 16, fill=C.WHITE, stroke=C.LINE, rx=10)
            step = 2 * w + 20
            for k, o in enumerate(mine):
                xx = x + 2 + k * step
                _draw(s, xx, base, [(wide, (False, False)), o], w, h)
                lab = (('延伸',) if o[1][0] else ('新放',)) if o[0] else name[o[1]]
                for q, tx in enumerate(lab):
                    s.label(xx + w, base + 16 + q * 18, tx, fs=13, fill=C.INK3)
            s.label(x + (146 if col == 0 else 318), y - 13, f'{len(mine)} 種', fs=15, fw=700, fill=C.V, anchor='end')
            assert len(mine) == [[2, 1], [1, 4]][r][col]
    yb = top + 2 * rowh + 4
    s.mono(x1 + 72, yb, 'a[i+1] =', fs=16, fw=600)
    s.mono(x1 + 72, yb + 24, '2 × a[i] + b[i]', fs=16, fw=600)
    s.mono(x2 + 158, yb, 'b[i+1] =', fs=16, fw=600)
    s.mono(x2 + 158, yb + 24, 'a[i] + 4 × b[i]', fs=16, fw=600)
    s.rect(x1 - 14, yb + 53, 14, 14, fill=C.WHITE, stroke=C.INK3, sw=1.6, rx=3)
    s.label(x1 + 7, yb + 60, '第 i 層原有的積木', fs=14, fill=C.INK3, anchor='start')
    s.legend(x1 + 7 + tw('第 i 層原有的積木', 14) + 22, yb + 60, [('warm', '新放的積木'), ('teal', '往上延伸的積木')], fs=14)
    return s


def run():
    """高度 1、2 畫出全部的塔，之後只保留 a、b 兩個數量，推到高度 6。"""
    s = Scene('由高度 1 的 a = 1、b = 1 開始，每一層由前一層的 a 與 b 推出：高度 2 是 3 與 5 共 8 種，高度 6 是 843 與 2021 共 2864 種')
    cx = [None, 40, 188, 326, 436, 546, 656]
    ya, yb, cw, ch = 74, 194, 66, 42
    w, h = 17, 15
    s.label(0, 0, 'a：最上層是一塊寬 2', fs=15, anchor='start', fw=700)
    s.label(0, yb + ch + 62, 'b：最上層是兩塊寬 1', fs=15, anchor='start', fw=700)
    s.legend(394, 0, [('warm', '新放的積木'), ('teal', '往上延伸的積木')], fs=14)
    ca, cb, tot = {}, {}, {}
    ytot = yb + ch + 96
    for i in range(1, H + 1):
        ca[i] = s.cell(cx[i] - cw / 2, ya, cw, ch, '', 'ghost', fs=19)
        cb[i] = s.cell(cx[i] - cw / 2, yb, cw, ch, '', 'ghost', fs=19)
        s.label(cx[i], ytot, f'高度 {i}', fs=14, fill=C.MUTED)
        tot[i] = s.label(cx[i], ytot + 22, '', fs=16, fw=700)
    eq = s.label(340, ytot + 58, '', fs=17, fw=600)
    links = {}
    for i in range(1, H):
        l, r = cx[i] + cw / 2 + 4, cx[i + 1] - cw / 2 - 4
        mid = (l + r) / 2
        parts = {'aa': (ya + ch / 2, ya + ch / 2, C.V, '×2', mid, ya + ch / 2 - 14), 'ba': (yb + 8, ya + ch - 8, C.V, '×1', l - 8, yb - 16),
                 'ab': (ya + ch - 8, yb + 8, C.T, '×1', l - 8, ya + ch + 16), 'bb': (yb + ch / 2, yb + ch / 2, C.T, '×4', mid, yb + ch / 2 + 15)}
        for k, (y1, y2, color, txt, tx, ty) in parts.items():
            g = s.g(0, 0, op=0)
            g.arrow(l, y1, r, y2, stroke=color, sw=2.2)
            g.mono(tx, ty, txt, fs=14, fill=color, fw=700)
            links[i, k] = g

    def thumbs(ts, i, y, up):
        """在第 i 個高度的上方（up）或下方排出塔的縮圖。"""
        gap = 10
        x = cx[i] - (len(ts) * (2 * w + gap) - gap) / 2
        out = []
        for k, t in enumerate(ts):
            out.append(_draw(s, x + k * (2 * w + gap), y if up else y + len(t) * h, t, w, h, colored=i > 1, sw=1.5))
        return out

    one = _towers(1)
    thumbs([one[0]], 1, ya - 10, True)
    thumbs([one[1]], 1, yb + ch + 10, False)
    ca[1].text(A[1]).style('okfill')
    cb[1].text(B[1]).style('okfill')
    tot[1].set(text=f'共 {A[1] + B[1]} 種')
    s.step('高度 1 只有兩種塔，依最上層的形狀分開記錄：一塊寬 2 的有 a = 1 種，兩塊寬 1 的有 b = 1 種。')
    for c in (ca, cb):
        c[1].style('plain')

    def show(i, keys, on=True):
        for k in keys:
            links[i, k].show() if on else links[i, k].hide()

    two = _towers(2)
    wide2 = [t for t in two if t[-1][0]]
    narrow2 = [t for t in two if not t[-1][0]]
    assert len(wide2) == A[2] and len(narrow2) == B[2]
    ca[1].style('soft')
    cb[1].style('soft')
    show(1, ('aa', 'ba'))
    ta = [g.hide() for g in thumbs(wide2, 2, ya - 10, True)]
    ca[2].style('on').text('?')
    s.phase(700)
    for g in ta:
        g.show()
        s.phase(320)
    ca[2].text(A[2]).style('okfill')
    eq.set(text=f'a[2] = 2 × {A[1]} + {B[1]} = {A[2]}', fill=C.V)
    s.step('高度 2 的最上層是一塊寬 2：下面是寬 2 時有延伸與新放 2 種，下面是兩塊寬 1 時只有新放 1 種，共 3 種。')
    ca[2].style('plain')
    show(1, ('aa', 'ba'), False)
    show(1, ('ab', 'bb'))
    tb = [g.hide() for g in thumbs(narrow2, 2, yb + ch + 10, False)]
    cb[2].style('on').text('?')
    eq.set(text='', fill=C.T)
    s.phase(700)
    for g in tb:
        g.show()
        s.phase(320)
    cb[2].text(B[2]).style('okfill')
    tot[2].set(text=f'共 {A[2] + B[2]} 種')
    eq.set(text=f'b[2] = {A[1]} + 4 × {B[1]} = {B[2]}')
    s.step('高度 2 的最上層是兩塊寬 1：下面是寬 2 時只有 1 種，下面是兩塊寬 1 時有 4 種，共 5 種。合計 8 種，與範例 n = 2 相同。')
    show(1, ('ab', 'bb'), False)
    for c in (ca[1], cb[1], cb[2]):
        c.style('plain')

    def go(i, k):
        """由高度 i 推出高度 i + 1 的 a 或 b。"""
        ca[i].style('soft')
        cb[i].style('soft')
        c, v = (ca[i + 1], A[i + 1]) if k == 'a' else (cb[i + 1], B[i + 1])
        show(i, ('aa', 'ba') if k == 'a' else ('ab', 'bb'))
        c.style('on').text('?')
        return c, v

    ca[2].style('plain')
    c, v = go(2, 'a')
    eq.set(text='', fill=C.V)
    s.phase(800)
    c.text(v).style('okfill')
    eq.set(text=f'a[3] = 2 × {A[2]} + {B[2]} = {v}')
    s.step('高度 3 不必再畫出每一座塔：寬 2 的 3 種上面各有 2 種蓋法，兩塊寬 1 的 5 種上面各有 1 種，共 2 × 3 + 5 = 11 種。')
    c.style('plain')
    show(2, ('aa', 'ba'), False)
    c, v = go(2, 'b')
    eq.set(text='', fill=C.T)
    s.phase(800)
    c.text(v).style('okfill')
    eq.set(text=f'b[3] = {A[2]} + 4 × {B[2]} = {v}')
    tot[3].set(text=f'共 {A[3] + B[3]} 種')
    s.step('最上層是兩塊寬 1：寬 2 的 3 種上面各有 1 種蓋法，兩塊寬 1 的 5 種上面各有 4 種，共 3 + 4 × 5 = 23 種。高度 3 合計 34 種。')
    c.style('plain')
    show(2, ('ab', 'bb'), False)
    ca[2].style('plain')
    cb[2].style('plain')
    eq.set(fill=C.INK)
    for i in range(3, H):
        eq.set(text='')
        for k in 'ab':
            c, v = go(i, k)
            s.phase(420)
            c.text(v).style('okfill')
            s.phase(300)
        tot[i + 1].set(text=f'共 {A[i + 1] + B[i + 1]} 種')
        eq.set(text=f'2 × {A[i]} + {B[i]} = {A[i + 1]}，{A[i]} + 4 × {B[i]} = {B[i + 1]}')
        if i + 1 < H:
            s.step(f'高度 {i + 1} 只用到高度 {i} 的兩個數量：a = {A[i + 1]}，b = {B[i + 1]}，合計 {A[i + 1] + B[i + 1]} 種。')
            show(i, ('aa', 'ba', 'ab', 'bb'), False)
            for c in (ca[i], cb[i], ca[i + 1], cb[i + 1]):
                c.style('plain')
        else:
            tot[H].set(fill=C.G)
            s.step(f'高度 6：a = {A[H]}，b = {B[H]}，合計 {A[H] + B[H]} 種，與範例 n = 6 相同。')
    return s
