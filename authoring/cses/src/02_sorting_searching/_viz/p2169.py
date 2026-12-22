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


def minus():
    ranks, r, m = [2, 5, 3, 1, 4, 3], 3, 5
    t, less = len(ranks), sum(v < r for v in ranks)
    assert (t, less) == (6, 2) and t - less == sum(v >= r for v in ranks) == 4
    s = Scene('已記錄 6 個右端點，目前區間的排名是 3：排名小於 3 的有 2 個，6 - 2 = 4，剩下排名是 3、3、4、5 的四個都不小於 3')
    x0, w, gap, base, h = 40, 74, 18, 166, 34
    left = lambda v: x0 + (v - 1) * (w + gap)
    s.rect(left(1) - 9, base - 92, left(r - 1) + w + 18 - left(1), 138, fill=C.PAPER2, stroke=C.LINE2, sw=1.4, rx=10)
    s.rect(left(r) - 7, base - 92, left(m) + w + 16 - left(r), 138, fill=C.GL, stroke=C.G, sw=1.6, rx=10)
    s.line(left(1) - 4, base, left(m) + w + 4, base, stroke=C.LINE2, sw=2)
    high = {v: 0 for v in range(1, m + 1)}
    for v in ranks:
        s.cell(left(v) + 8, base - (high[v] + 1) * (h + 5), w - 16, h, v, 'black' if v < r else 'ok', fs=17)
        high[v] += 1
    for v in range(1, m + 1):
        s.mono(left(v) + w / 2, base + 22, v, fs=17, fw=700, fill=C.V if v == r else C.INK3)
    for v, c, a, b in ((1, C.INK3, f'排名小於 {r}', f'query({r - 1}) = {less} 個'), (r, C.G, f'排名大於等於 {r}', f'{t} - {less} = {t - less} 個')):
        s.label(left(v) - 8, 24, a, fs=15, fw=500, fill=c, anchor='start')
        s.label(left(v) - 8, 50, b, fs=17, fw=700, fill=c, anchor='start')
    s.pointer(left(r) + w / 2, base + 52, '')
    s.label(left(r) + w / 2, base + 78, f'目前區間的排名 r[i] = {r}', fs=15, fw=700, fill=C.V)
    s.label(left(m) + w + 22, base + 22, '排名', fs=14, fill=C.MUTED, anchor='start')
    return s


def run():
    n = len(SEG)
    ys = sorted({q[1] for q in SEG})
    rank = [ys.index(q[1]) + 1 for q in SEG]
    m = len(ys)
    order = sorted(range(n), key=lambda i: (SEG[i][0], -SEG[i][1]))
    assert ys == [4, 6, 8] and rank == [2, 1, 3, 2] and order == [0, 1, 3, 2]
    s = Scene('範例的四個區間：掃描時把右端點換成排名後逐一記錄，由前往後以 t - query(r - 1) 算出被幾個包含，由後往前以 query(r) 算出包含幾個')
    y0, pitch, h, base = 40, 38, 30, 276
    ax = _Scale(84, 420, 1, 8)
    s.label(30, 12, '編號', fs=14, fill=C.MUTED)
    s.label(502, 12, '包含幾個', fs=14, fill=C.MUTED)
    s.label(592, 12, '被幾個包含', fs=14, fill=C.MUTED)
    # 計數範圍的底色：灰色是要扣掉的，綠色是要留下的
    lo, edge = ax.at(ys[0]) - 44, lambda v: (ax.at(ys[v - 1]) + ax.at(ys[v])) / 2 if v < m else ax.at(ys[-1]) + 44
    band = [s.rect(lo, base - 64, 10, 102, fill=C.PAPER2, stroke=C.LINE2, sw=1.4, rx=8).hide(),
            s.rect(lo, base - 64, 10, 102, fill=C.GL, stroke=C.G, sw=1.6, rx=8).hide()]
    s.line(lo, base, edge(m), base, stroke=C.LINE2, sw=2)
    s.label(lo - 14, base - 14, '已記錄', fs=14, fill=C.MUTED, anchor='end')
    s.label(lo - 14, base + 19, '排名', fs=14, fill=C.MUTED, anchor='end')
    rank_ = [s.cell(ax.at(v) - 18, base + 5, 36, 26, k + 1, 'plain', fs=16) for k, v in enumerate(ys)]
    s.label(lo - 14, base + 52, '右端點', fs=14, fill=C.MUTED, anchor='end')
    for v in ys:
        s.mono(ax.at(v), base + 52, v, fs=15, fill=C.MUTED)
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
    calc = [s.mono(482, base - 40, '', fs=16, fw=700, anchor='start', fill=C.INK3), s.mono(482, base - 14, '', fs=16, fw=700, anchor='start', fill=C.G)]
    s.step('四個區間已依左端點排序，橫條兩端的數字是端點。右端點只有 4、6、8 三種，由小到大換成排名 1、2、3，列在下方。右邊兩欄要填入個數。')
    stack = {v: [] for v in range(1, m + 1)}
    contained, contains = [0] * n, [0] * n

    def query(i):
        return sum(len(stack[v]) for v in range(1, i + 1))

    def rest():
        for g in rows:
            for c in g.res:
                if c.st in ('ok', 'soft'):
                    c.style('plain')
        for b in band:
            b.hide()
        drop.hide()
        for c in rank_:
            c.style('plain')
        for q in stack.values():
            for b in q:
                b.style('teal')
        for c in calc:
            c.set(text='')

    def record(i):
        """把區間 i 的右端點記錄到排名軸上。"""
        v = rank[i]
        w = 62
        x, y = ax.at(SEG[i][1]) - w, row[i].pos[1] + 3
        b = s.cell(x, y, w, 24, _name(SEG[i]), 'teal', fs=14).hide()
        b.who = i
        s.phase(30)
        b.show().move(ax.at(SEG[i][1]) - w / 2, base - 4 - (len(stack[v]) + 1) * 27)
        stack[v].append(b)
        row[i].bar.style('plain')
        s.phase(620)

    def show_band(k, a, b):
        """底色蓋住排名 a 到 b，a > b 時不顯示。"""
        if a > b:
            band[k].hide()
            return
        x1 = lo if a == 1 else edge(a - 1)
        band[k].set(x=x1 + 3, width=edge(b) - x1 - 6).show()

    def look(i):
        """標出目前的區間與它的排名。"""
        row[i].bar.style('soft')
        x = ax.at(SEG[i][1])
        drop.set(x1=x, x2=x, y1=row[i].pos[1] + h, y2=base - 68).show()
        rank_[rank[i] - 1].style('on')
        s.phase(460)

    for g in rows:
        g.bar.style('dim')
    capsf = {
        0: '第一次掃描由前往後，算每個區間被幾個包含。[1, 6] 前面有 t = 0 個區間，還沒有任何記錄，答案是 0。',
        1: '先記錄 [1, 6] 的排名 2，再看排名 1 的 [2, 4]。t = 1，沒有比 1 小的排名，`query(0)` = 0，剩下綠色的 1 個包含它。',
        3: '再記錄 [2, 4]。[3, 6] 的排名是 2，t = 2，扣掉灰色範圍的 `query(1)` = 1 個，剩下綠色的 [1, 6] 包含它。',
        2: '再記錄 [3, 6]。[4, 8] 的排名是 3，t = 3，三個記錄的排名都比 3 小，全部扣掉，答案是 0。',
    }
    for t, i in enumerate(order):
        rest()
        if t:
            record(order[t - 1])
        look(i)
        r = rank[i]
        less = query(r - 1)
        got = t - less
        contained[i] = got
        assert got == sum(_inside(SEG[i], SEG[j]) for j in range(n) if j != i)
        show_band(0, 1, r - 1)
        show_band(1, r, m)
        for v in range(1, m + 1):
            for b in stack[v]:
                b.style('black' if v < r else 'ok')
                assert (v >= r) == _inside(SEG[i], SEG[b.who])
        calc[0].set(text=f't - query({r - 1})')
        calc[1].set(text=f'= {t} - {less} = {got}')
        row[i].res[1].style('ok' if got else 'soft').text(got)
        s.step(capsf[i])
    # 清空記錄，開始第二次掃描
    rest()
    for g in rows:
        g.bar.style('dim')
    for q in stack.values():
        for b in q:
            b.hide()
        q.clear()
    capsb = {
        2: '清空記錄，第二次掃描由後往前，算每個區間包含幾個。[4, 8] 後面沒有區間，`query(3)` = 0。',
        3: '記錄 [4, 8] 的排名 3。[3, 6] 的排名是 2，綠色範圍是排名 1 到 2，裡面沒有任何記錄，`query(2)` = 0。',
        1: '再記錄 [3, 6] 的排名 2。[2, 4] 的排名是 1，綠色範圍只有排名 1，裡面沒有任何記錄，`query(1)` = 0。',
        0: '再記錄 [2, 4] 的排名 1。[1, 6] 的排名是 2，綠色範圍內有 [2, 4] 與 [3, 6]，`query(2)` = 2，它包含這兩個區間。',
    }
    for t in range(n - 1, -1, -1):
        i = order[t]
        rest()
        if t < n - 1:
            record(order[t + 1])
        else:
            s.phase(420)
        look(i)
        r = rank[i]
        got = query(r)
        contains[i] = got
        assert got == sum(_inside(SEG[j], SEG[i]) for j in range(n) if j != i)
        show_band(1, 1, r)
        for v in range(1, m + 1):
            for b in stack[v]:
                b.style('ok' if v <= r else 'black')
                assert (v <= r) == _inside(SEG[b.who], SEG[i])
        calc[0].set(text='')
        calc[1].set(text=f'query({r}) = {got}')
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
