from viz import *

SEG = [(1, 6), (2, 4), (4, 8), (3, 6)]


def _name(p):
    return f'[{p[0]}, {p[1]}]'


def _inside(p, q):
    """q 是否包含 p。"""
    return q[0] <= p[0] and p[1] <= q[1]


class _Scale:
    """只換算座標、不畫刻度的數線，端點的數值已寫在橫條上。"""

    def __init__(self, x0, x1, lo, hi):
        self.at = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)


class _Seg:
    """一個區間的橫條，兩個端點的數值寫在兩端的內側。parent 是場景或群組。"""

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


def count():
    vals, y = [2, 4, 6, 6, 7, 9], 6
    n = len(vals)
    less_y = sum(v < y for v in vals)
    ge_y = n - less_y
    le_y = sum(v < y + 1 for v in vals)
    gt_y = n - le_y
    assert (n, less_y, ge_y, le_y, gt_y) == (6, 2, 4, 4, 2)
    assert ge_y == sum(v >= y for v in vals) and le_y == sum(v <= y for v in vals)

    s = Scene('集合 seen 中有 6 個右端點 2、4、6、6、7、9，目前右端點為 6：算被幾個包含時以 order_of_key(6) 扣掉小於 6 的 2 個得 4；算包含幾個時以 order_of_key(7) 數出小於 7 的 4 個，兩個 6 在兩種查詢中都落在綠色範圍')
    s.label(14, 14, f'目前區間的右端點 y[i] = {y}，seen 已有 {n} 個右端點（由小到大）', fs=15, fw=700, anchor='start')

    x0, w, gap, h = 118, 50, 10, 40
    pitch = w + gap
    cx = lambda k: x0 + k * pitch
    cut1 = cx(less_y) - gap / 2          # 分界：小於 6 | 大於等於 6
    cut2 = cx(le_y) - gap / 2            # 分界：小於 7（不大於 6）| 大於 6
    box_l, box_r = x0 - 8, cx(n - 1) + w + 8

    # 上排：算被幾個包含（右端點 >= y）
    y1 = 80
    s.label(box_l - 12, y1 + 11, '被幾個包含', fs=15, fw=700, anchor='end')
    s.label(box_l - 12, y1 + 31, f'右端點 ≥ {y}', fs=13, fill=C.MUTED, anchor='end')
    s.rect(box_l, y1 - 8, cut1 - 3 - box_l, h + 16, fill=C.PAPER2, stroke=C.LINE2, sw=1.4, rx=8)
    s.rect(cut1 + 3, y1 - 8, box_r - (cut1 + 3), h + 16, fill=C.GL, stroke=C.G, sw=1.6, rx=8)
    s.line(cut1, y1 - 22, cut1, y1 + h + 16, stroke=C.V, sw=2, dash='5 4')
    s.label((box_l + cut1 - 3) / 2, y1 - 22, f'小於 {y}（{less_y} 個）', fs=13, fw=600, fill=C.INK3)
    s.label((cut1 + 3 + box_r) / 2, y1 - 22, f'大於等於 {y}（{ge_y} 個）', fs=13, fw=700, fill=C.G)
    for k, v in enumerate(vals):
        s.cell(cx(k), y1, w, h, v, 'black' if v < y else 'ok', fs=18)
    s.mono(box_r + 18, y1 + 10, f'size() - order_of_key({y})', fs=14, fw=600, fill=C.INK3, anchor='start')
    s.mono(box_r + 18, y1 + 32, f'= {n} - {less_y} = {ge_y}', fs=16, fw=700, fill=C.G, anchor='start')

    # 下排：算包含幾個（右端點 <= y，即 < y + 1）
    y2 = 192
    s.label(box_l - 12, y2 + 11, '包含幾個', fs=15, fw=700, anchor='end')
    s.label(box_l - 12, y2 + 31, f'右端點 ≤ {y}', fs=13, fill=C.MUTED, anchor='end')
    s.rect(box_l, y2 - 8, cut2 - 3 - box_l, h + 16, fill=C.GL, stroke=C.G, sw=1.6, rx=8)
    s.rect(cut2 + 3, y2 - 8, box_r - (cut2 + 3), h + 16, fill=C.PAPER2, stroke=C.LINE2, sw=1.4, rx=8)
    s.line(cut2, y2 - 22, cut2, y2 + h + 16, stroke=C.V, sw=2, dash='5 4')
    s.label((box_l + cut2 - 3) / 2, y2 - 22, f'小於 {y + 1}，即不大於 {y}（{le_y} 個）', fs=13, fw=700, fill=C.G)
    s.label((cut2 + 3 + box_r) / 2, y2 - 22, f'大於 {y}（{gt_y} 個）', fs=13, fw=600, fill=C.INK3)
    for k, v in enumerate(vals):
        s.cell(cx(k), y2, w, h, v, 'ok' if v <= y else 'black', fs=18)
    s.mono(box_r + 18, y2 + 10, f'order_of_key({y} + 1)', fs=14, fw=600, fill=C.INK3, anchor='start')
    s.mono(box_r + 18, y2 + 32, f'= order_of_key({y + 1}) = {le_y}', fs=16, fw=700, fill=C.G, anchor='start')

    # 指出兩個相等的 6 兩次都在綠色範圍內
    eq_l, eq_r = cx(less_y), cx(le_y - 1) + w
    s.brace(eq_l, eq_r, y2 + h + 16, f'相等的 {y} 兩次都算進綠色', color=C.V, fs=14, fw=600)
    return s


def run():
    n = len(SEG)
    ys = sorted({q[1] for q in SEG})
    m = len(ys)
    order = sorted(range(n), key=lambda i: (SEG[i][0], -SEG[i][1]))
    assert ys == [4, 6, 8] and order == [0, 1, 3, 2]
    s = Scene('範例的四個區間：排序後掃描兩次，把右端點放進 seen，由前往後以 size() - order_of_key(y) 算出被幾個包含，由後往前以 order_of_key(y + 1) 算出包含幾個')
    y0, pitch, h, base = 40, 38, 30, 276
    ax = _Scale(84, 420, 1, 8)
    s.label(30, 12, '編號', fs=14, fill=C.MUTED)
    s.label(502, 12, '包含幾個', fs=14, fill=C.MUTED)
    s.label(592, 12, '被幾個包含', fs=14, fill=C.MUTED)
    # 計數範圍的底色：灰色是不計入的，綠色是計入答案的
    lo = ax.at(ys[0]) - 40
    edge = lambda k: (ax.at(ys[k]) + ax.at(ys[k + 1])) / 2 if k + 1 < m else ax.at(ys[-1]) + 38
    band = [s.rect(lo, base - 64, 10, 102, fill=C.PAPER2, stroke=C.LINE2, sw=1.4, rx=8).hide(),
            s.rect(lo, base - 64, 10, 102, fill=C.GL, stroke=C.G, sw=1.6, rx=8).hide()]
    s.line(lo, base, edge(m - 1), base, stroke=C.LINE2, sw=2)
    s.mono(lo - 14, base - 16, 'seen', fs=15, fw=700, fill=C.MUTED, anchor='end')
    s.label(lo - 14, base + 19, '右端點', fs=14, fill=C.MUTED, anchor='end')
    val_cells = [s.cell(ax.at(v) - 18, base + 5, 36, 26, v, 'plain', fs=16) for v in ys]
    rows = []
    for t, i in enumerate(order):
        g = s.g(0, y0 + t * pitch)
        g.mono(30, h / 2, i, fs=16, fw=600, fill=C.MUTED)
        g.bar = _Seg(g, ax, SEG[i], 0, 'plain')
        g.res = [g.cell(482, 0, 40, h, '', 'ghost', fs=17), g.cell(572, 0, 40, h, '', 'ghost', fs=17)]
        g.i = i
        rows.append(g)
    row = {g.i: g for g in rows}
    drop = s.line(ax.at(8), 0, ax.at(8), 1, stroke=C.V, sw=2, dash='5 4').hide()
    calc = [s.mono(472, base - 38, '', fs=14, fw=600, anchor='start', fill=C.INK3),
            s.mono(472, base - 12, '', fs=15, fw=700, anchor='start', fill=C.G)]
    s.step('四個區間已依左端點排序，橫條兩端的數字是端點。下方是 `seen` 記錄的右端點分布，右邊兩欄要填入個數。')

    seen_vals = []
    stack = {v: [] for v in ys}
    contained, contains = [0] * n, [0] * n

    def order_of_key(x):
        return sum(v < x for v in seen_vals)

    def rest():
        for g in rows:
            for c in g.res:
                if c.st in ('ok', 'soft'):
                    c.style('plain')
        for b in band:
            b.hide()
        drop.hide()
        for c in val_cells:
            c.style('plain')
        for q in stack.values():
            for b in q:
                b.style('teal')
        for c in calc:
            c.set(text='')

    def record(i):
        """把區間 i 的右端點放入 seen。"""
        v = SEG[i][1]
        w = 62
        x, y = ax.at(v) - w, row[i].pos[1] + 3
        b = s.cell(x, y, w, 24, _name(SEG[i]), 'teal', fs=14).hide()
        b.who = i
        s.phase(30)
        b.show().move(ax.at(v) - w / 2, base - 4 - (len(stack[v]) + 1) * 27)
        stack[v].append(b)
        seen_vals.append(v)
        row[i].bar.style('plain')
        s.phase(620)

    def show_band(k, a, b):
        """底色蓋住 ys[a..b]，a > b 時不顯示。"""
        if a > b:
            band[k].hide()
            return
        x1 = lo if a == 0 else edge(a - 1)
        band[k].set(x=x1 + 3, width=edge(b) - x1 - 6).show()

    def look(i):
        """標出目前的區間與它的右端點。"""
        row[i].bar.style('soft')
        v = SEG[i][1]
        x = ax.at(v)
        drop.set(x1=x, x2=x, y1=row[i].pos[1] + h, y2=base - 68).show()
        val_cells[ys.index(v)].style('on')
        s.phase(460)

    for g in rows:
        g.bar.style('dim')
    capsf = {
        0: '第一次掃描由前往後，算每個區間被幾個包含。[1, 6] 之前 `seen` 是空的，答案是 0。',
        1: '把 [1, 6] 的右端點 6 放入 `seen`。看 [2, 4]：小於 4 的有 0 個，1 - 0 = 1，綠色的 [1, 6] 包含它。',
        3: '放入 [2, 4] 的 4。看 [3, 6]：灰色範圍小於 6 的有 1 個，2 - 1 = 1，綠色的 [1, 6] 包含它。',
        2: '放入 [3, 6] 的 6，兩個 6 並存。看 [4, 8]：三個右端點都小於 8，3 - 3 = 0。',
    }
    for t, i in enumerate(order):
        rest()
        if t:
            record(order[t - 1])
        look(i)
        v = SEG[i][1]
        k = ys.index(v)
        less = order_of_key(v)
        got = len(seen_vals) - less
        contained[i] = got
        assert got == sum(_inside(SEG[i], SEG[j]) for j in range(n) if j != i)
        show_band(0, 0, k - 1)
        show_band(1, k, m - 1)
        for val, q in stack.items():
            for b in q:
                b.style('black' if val < v else 'ok')
                assert (val >= v) == _inside(SEG[i], SEG[b.who])
        calc[0].set(text=f'size() - order_of_key({v})')
        calc[1].set(text=f'= {len(seen_vals)} - {less} = {got}')
        row[i].res[1].style('ok' if got else 'soft').text(got)
        s.step(capsf[i])

    # 清空 seen，開始第二次掃描
    rest()
    for g in rows:
        g.bar.style('dim')
    for q in stack.values():
        for b in q:
            b.hide()
        q.clear()
    seen_vals.clear()
    capsb = {
        2: '清空 `seen`，第二次掃描由後往前，算每個區間包含幾個。[4, 8] 之後沒有區間，`order_of_key(9)` = 0。',
        3: '放入 [4, 8] 的 8。看 [3, 6]：綠色範圍小於 7 的沒有任何記錄，`order_of_key(7)` = 0。',
        1: '放入 [3, 6] 的 6。看 [2, 4]：綠色範圍小於 5 的沒有任何記錄，`order_of_key(5)` = 0。',
        0: '放入 [2, 4] 的 4。看 [1, 6]：綠色範圍小於 7 的有 [2, 4] 與 [3, 6]，`order_of_key(7)` = 2，它包含這兩個區間。',
    }
    for t in range(n - 1, -1, -1):
        i = order[t]
        rest()
        if t < n - 1:
            record(order[t + 1])
        else:
            s.phase(420)
        look(i)
        v = SEG[i][1]
        k = ys.index(v)
        got = order_of_key(v + 1)
        contains[i] = got
        assert got == sum(_inside(SEG[j], SEG[i]) for j in range(n) if j != i)
        show_band(1, 0, k)
        show_band(0, k + 1, m - 1)
        for val, q in stack.items():
            for b in q:
                b.style('ok' if val <= v else 'black')
                assert (val <= v) == _inside(SEG[b.who], SEG[i])
        calc[0].set(text=f'order_of_key({v} + 1)')
        calc[1].set(text=f'= order_of_key({v + 1}) = {got}')
        row[i].res[0].style('ok' if got else 'soft').text(got)
        s.step(capsb[i])

    assert contains == [2, 0, 0, 0] and contained == [0, 1, 0, 1]
    rest()
    for q in stack.values():
        for b in q:
            b.hide()
    for g in rows:
        g.bar.style('plain')
        for c in g.res:
            c.style('ok')
    s.phase(300)
    for g in rows:
        g.move(y=y0 + g.i * pitch)
    s.step('換回輸入的順序，由上往下讀這兩欄，就是輸出的兩行 2 0 0 0 與 0 1 0 1，與範例相同。')
    return s
