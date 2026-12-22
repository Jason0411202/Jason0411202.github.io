from viz import *

SEG = [(1, 6), (2, 4), (4, 8), (3, 6)]


def _name(p):
    return f'[{p[0]}, {p[1]}]'


def _inside(p, q):
    """q 是否包含 p。"""
    return q[0] <= p[0] and p[1] <= q[1]


def _key(p):
    return p[0], -p[1]


class _Seg:
    """一個區間的橫條，兩個端點的數值寫在兩端的內側，掃描線才不會穿過數字。parent 是場景或群組。"""

    def __init__(self, parent, ax, p, y, style, h=30, fs=16):
        x1, x2 = ax.at(p[0]), ax.at(p[1])
        self.r = parent.rect(x1, y, x2 - x1, h, rx=6)
        self.t = [parent.mono(x1 + 9, y + h / 2, p[0], fs=fs, fw=700, anchor='start'),
                  parent.mono(x2 - 9, y + h / 2, p[1], fs=fs, fw=700, anchor='end')]
        self.style(style)

    def style(self, name):
        fill, stroke, tx, sw = STYLES[name]
        self.r.set(fill=fill, stroke=stroke, sw=sw)
        for t in self.t:
            t.set(fill=tx)
        return self


def farthest():
    s = Scene('前面的區間是 [1, 5]、[2, 9]、[3, 7]，右端點最大值是 9。目前的區間是 [4, 8] 時被 [2, 9] 包含；是 [4, 10] 時，前面沒有任何區間伸到 10')
    front = [(1, 5), (2, 9), (3, 7)]
    top = max(q[1] for q in front)
    for k, cur in enumerate(((4, 8), (4, 10))):
        rows = front + [cur]
        assert rows == sorted(rows, key=_key)
        hit = [q for q in front if _inside(cur, q)]
        assert (top >= cur[1]) == bool(hit)
        x0 = 20 + k * 362
        ax = s.axis(x0, x0 + 306, 226, 1, 10)
        s.label(x0 - 8, 6, f'目前的區間是 {_name(cur)}', fs=16, fw=700, anchor='start')
        ax.vline(cur[0], 34, 220, stroke=C.VM, sw=2)
        for t, q in enumerate(rows):
            y = 44 + t * 42
            style = 'soft' if t == 3 else 'warm' if q[1] == top else 'plain'
            _Seg(s, ax, q, y, style)
        ax.vline(top, 34, 220, stroke=C.O, sw=2.6, dash='6 5')
        s.mono(ax.at(top), 24, f'Max = {top}', fs=15, fw=700, fill=C.O)
        text = f'Max = {top} ≥ {cur[1]}，被 {_name(hit[0])} 包含' if hit else f'Max = {top} < {cur[1]}，沒有區間包含它'
        s.label(x0 + 149, 270, text, fs=16, fw=700, fill=C.G if hit else C.INK3)
    return s


def tie():
    s = Scene('左端點相同的 [2, 5] 與 [2, 7]：右端點小的在前時，掃描到 [2, 5] 之前沒有任何區間，誤判成沒有被包含；右端點大的在前時判斷正確')
    a, b = (2, 5), (2, 7)
    assert _inside(a, b) and sorted([a, b], key=_key) == [b, a]
    for k, rows in enumerate(([a, b], [b, a])):
        x0 = 20 + k * 362
        ok = k == 1
        s.label(x0 - 8, 6, '右端點大的在前' if ok else '右端點小的在前', fs=16, fw=700, anchor='start')
        s.mark(x0 - 8 + 7 * 16 + 18, 6, ok, r=10)
        ax = s.axis(x0, x0 + 306, 148, 1, 8)
        at = rows.index(a)
        big = max((q[1] for q in rows[:at]), default=0)
        assert (big >= a[1]) == ok
        for t, q in enumerate(rows):
            y = 46 + t * 44
            style = 'soft' if q == a else 'warm' if t < at else 'dim'
            _Seg(s, ax, q, y, style)
        if big:
            ax.vline(big, 38, 142, stroke=C.O, sw=2.6, dash='6 5')
            s.mono(ax.at(big), 28, f'Max = {big}', fs=15, fw=700, fill=C.O)
        text = f'掃描到 [2, 5]：Max = {big} ≥ {a[1]}，被包含' if ok else '掃描到 [2, 5]：前面沒有區間，誤判'
        s.label(x0 + 150, 192, text, fs=15, fw=700, fill=C.G if ok else C.R)
    return s


def run():
    n = len(SEG)
    order = sorted(range(n), key=lambda i: _key(SEG[i]))
    assert order == [0, 1, 3, 2]
    s = Scene('範例的四個區間依左端點排序後掃描兩次：由前往後以右端點的最大值判斷是否被包含，由後往前以最小值判斷是否包含其他區間')
    y0, pitch, h = 62, 44, 32
    ax = s.axis(84, 420, y0 + n * pitch + 12, 1, 8)
    s.label(30, 30, '編號', fs=14, fill=C.MUTED)
    s.label(500, 30, '包含其他', fs=14, fill=C.MUTED)
    s.label(590, 30, '被包含', fs=14, fill=C.MUTED)
    rows = []
    for i, (a, b) in enumerate(SEG):
        g = s.g(0, y0 + i * pitch)
        g.mono(30, h / 2, i, fs=16, fw=600, fill=C.MUTED)
        g.bar = _Seg(g, ax, (a, b), 0, 'plain', h=h, fs=17)
        g.res = [g.cell(480, 0, 40, h, '', 'ghost', fs=18), g.cell(570, 0, 40, h, '', 'ghost', fs=18)]
        rows.append(g)

    def guide(color, name):
        g = s.g(ax.at(1), 0)
        g.line(0, y0 - 12, 0, ax.y - 4, stroke=color, sw=2.6, dash='6 5')
        g.t = g.mono(0, y0 - 24, name, fs=15, fw=700, fill=color)
        return g.hide()

    gmax, gmin = guide(C.O, 'Max'), guide(C.T, 'Min')
    s.step('每一列是一個區間，橫條兩端的數字是左右端點，左邊的編號是輸入的順序。右邊兩欄要填入答案，1 代表是，0 代表否。')
    for t, i in enumerate(order):
        rows[i].move(y=y0 + t * pitch)
    s.step('依左端點由小到大排序，編號 3 的 [3, 6] 移到 [4, 8] 前面。由上往下讀編號，就是 `order` = 0 1 3 2。')
    contained, contains = [0] * n, [0] * n

    def scan(seq, better, start, g, style, name, col, res):
        """依 seq 的順序掃描，先比較再更新，回傳每一步的 (區間編號, 比較用的值, 該值的來源)。"""
        best, owner = start, None
        for t, i in enumerate(seq):
            for r in rows:
                for c in r.res:
                    if c.st in ('ok', 'soft'):
                        c.style('plain')
            # 先把上一個區間的右端點併入
            if t:
                last = seq[t - 1]
                rows[last].bar.style('plain')
                if better(SEG[last][1], best):
                    best = SEG[last][1]
                    if owner is not None:
                        rows[owner].bar.style('plain')
                    owner = last
                rows[owner].bar.style(style)
                g.show().move(x=ax.at(best))
                g.t.set(text=f'{name} = {best}')
                s.phase(620)
            rows[i].bar.style('soft')
            s.phase(480)
            y = SEG[i][1]
            hit = best >= y if name == 'Max' else best <= y
            if owner is None:
                hit = False
            res[i] = int(hit)
            rows[i].res[col].style('ok' if hit else 'soft').text(int(hit))
            yield i, best, owner

    def clear():
        for r in rows:
            r.bar.style('dim')
            for c in r.res:
                if c.st in ('ok', 'soft'):
                    c.style('plain')

    clear()
    capsf = {
        0: '第一次掃描由前往後，判斷每個區間有沒有被包含。紫色的 [1, 6] 前面沒有區間，不可能被包含，填 0。',
        1: '橙色虛線是前面右端點的最大值 `Max` = 6，來自 [1, 6]。[2, 4] 的右端點沒有超出虛線，所以被 [1, 6] 包含，填 1。',
        3: '[3, 6] 的右端點 6 剛好碰到虛線，`Max` 大於等於 6 仍然成立，所以也被 [1, 6] 包含，填 1。',
        2: '[4, 8] 的右端點 8 超出虛線，前面沒有任何區間伸到 8，所以沒有被包含，填 0。',
    }
    for i, best, owner in scan(order, lambda a, b: a > b, 0, gmax, 'warm', 'Max', 1, contained):
        assert contained[i] == any(_inside(SEG[i], SEG[j]) for j in range(n) if j != i)
        s.step(capsf[i])
    gmax.hide()
    clear()
    capsb = {
        2: '第二次掃描由後往前，判斷每個區間有沒有包含其他區間。[4, 8] 後面沒有區間，不可能包含其他區間，填 0。',
        3: '青色虛線是後面右端點的最小值 `Min` = 8，來自 [4, 8]。[3, 6] 沒有伸到虛線，後面沒有任何區間完全落在它的範圍內，填 0。',
        1: '`Min` 變成 6，來自 [3, 6]。[2, 4] 的右端點是 4，沒有伸到虛線，填 0。',
        0: '`Min` 變成 4，來自 [2, 4]。[1, 6] 的右端點 6 超過虛線，所以包含 [2, 4]，填 1。',
    }
    for i, best, owner in scan(order[::-1], lambda a, b: a < b, 99, gmin, 'teal', 'Min', 0, contains):
        assert contains[i] == any(_inside(SEG[j], SEG[i]) for j in range(n) if j != i)
        s.step(capsb[i])
    assert contains == [1, 0, 0, 0] and contained == [0, 1, 0, 1]
    gmin.hide()
    for r in rows:
        r.bar.style('plain')
        for c in r.res:
            c.style('ok')
    s.phase(300)
    for i, r in enumerate(rows):
        r.move(y=y0 + i * pitch)
    s.step('換回輸入的順序，由上往下讀這兩欄，就是輸出的兩行 1 0 0 0 與 0 1 0 1，與範例相同。')
    return s
