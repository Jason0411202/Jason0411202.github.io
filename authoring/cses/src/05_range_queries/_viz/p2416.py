from viz import *

X = [2, 10, 4, 2, 5]
QS = [(3, 5), (2, 2), (1, 4)]
OUT = [2, 0, 14]
MINE = [2, 5, 3, 7, 4, 6, 9]  # 自訂的例子


def _pmax(x, a, b):
    """位置 a 到 b 的前綴最大值。"""
    return [max(x[a - 1:i]) for i in range(a, b + 1)]


def _stack(x, a):
    """與 AC 程式相同：由右往左處理到 a 時的 st 與 acc，索引 0 是底部。"""
    st, acc = [], []
    for i in range(len(x), a - 1, -1):
        while st and x[st[-1] - 1] <= x[i - 1]:
            st.pop()
            acc.pop()
        r, below = (st[-1] - 1, acc[-1]) if st else (len(x), 0)
        st.append(i)
        acc.append(below + x[i - 1] * (r - i + 1))
    return st, acc


def _query(x, a, b):
    """回傳包含 b 的平台 j、只算到 b 的面積、完整平台的面積、答案。"""
    st, acc = _stack(x, a)
    j = next(k for k, p in enumerate(st) if p <= b)
    part, full = x[st[j] - 1] * (b - st[j] + 1), acc[-1] - acc[j]
    return j, part, full, part + full - sum(x[a - 1:b])


def _end(x, st, k):
    """st[k] 的平台負責到哪個位置。"""
    return st[k - 1] - 1 if k else len(x)


for _x in (X, MINE):
    for _a in range(1, len(_x) + 1):
        _st, _acc = _stack(_x, _a)
        assert sum(_x[p - 1] * (_end(_x, _st, k) - p + 1) for k, p in enumerate(_st)) == _acc[-1] == sum(_pmax(_x, _a, len(_x)))
        for _b in range(_a, len(_x) + 1):
            _j, _part, _full, _ans = _query(_x, _a, _b)
            assert _part + _full == sum(_pmax(_x, _a, _b)) and _ans == sum(p - v for p, v in zip(_pmax(_x, _a, _b), _x[_a - 1:_b]))
assert [_query(X, a, b)[3] for a, b in QS] == OUT


class _Land:
    """相鄰的格子各放一根柱子，平台畫在柱子後面，高度是數值 × unit。"""

    def __init__(self, s, x0, base, vals, unit, w, first=1, m=9, fs=16):
        self.s, self.x0, self.base, self.unit, self.w, self.first, self.m, self.vals = s, x0, base, unit, w, first, m, vals
        self.back = s.g(0, 0)
        self.bars = {i: s.cell(self.left(i) + m, base - v * unit, w - 2 * m, v * unit, v, 'plain', fs, 3) for i, v in enumerate(vals, first)}
        s.line(x0 - 8, base, self.left(first + len(vals)) + 8, base, stroke=C.LINE2, sw=2)
        self.index = {i: s.mono(self.cx(i), base + 14, i, fs=13, fill=C.MUTED) for i in self.bars}

    def left(self, i):
        return self.x0 + (i - self.first) * self.w

    def cx(self, i):
        return self.left(i) + self.w / 2

    def y(self, h):
        return self.base - h * self.unit

    def plat(self, l, r, h, style='teal'):
        """位置 l 到 r、高度 h 的平台。"""
        return self.back.cell(self.left(l), self.y(h), (r - l + 1) * self.w, h * self.unit, '', style, rx=2)

    def area(self, l, r, h, text, color=C.T, fs=14):
        """平台上方的面積。"""
        return self.s.mono((self.left(l) + self.left(r + 1)) / 2, self.y(h) - 12, text, fs=fs, fill=color, fw=700)

    def need(self, i, h):
        """位置 i 要補到高度 h 的部分，h 與原本的值相同時不畫。"""
        v = self.vals[i - self.first]
        return self.s.cell(self.left(i) + self.m, self.y(h), self.w - 2 * self.m, (h - v) * self.unit, h - v, 'warm', 16, 3) if h > v else None


def fill():
    a, b = 1, 4
    x, pm = X[a - 1:b], _pmax(X, a, b)
    need = [p - v for p, v in zip(pm, x)]
    assert (pm, need, sum(pm), sum(x)) == ([2, 10, 10, 10], [0, 0, 6, 8], 32, 18)
    s = Scene('子陣列 2、10、4、2 補到前綴最大值 2、10、10、10，四個位置分別補上 0、0、6、8，總和 14')
    g = _Land(s, 120, 186, x, 15, 66, first=a)
    for i, p in enumerate(pm, a):
        g.need(i, p)
    for l, r, h in ((1, 1, 2), (2, 4, 10)):
        s.line(g.left(l) + 2, g.y(h) - 3, g.left(r + 1) - 2, g.y(h) - 3, stroke=C.V, sw=3.4)
    s.label(g.left(b + 1) + 12, g.y(10) - 3, '前綴最大值', fs=14, fill=C.V, anchor='start', fw=600)
    s.label(g.x0 - 14, g.base + 14, '位置', fs=13, fill=C.MUTED, anchor='end')
    for k, (name, row, st, col) in enumerate((('前綴最大值', pm, 'pale', C.V), ('原本的值', x, 'plain', C.INK), ('要補上的量', need, 'warm', C.O))):
        y = g.base + 32 + k * 38
        s.label(g.x0 - 14, y + 16, name, fs=14, fill=col, anchor='end')
        for i, v in enumerate(row, a):
            s.cell(g.left(i) + 9, y, g.w - 18, 32, v, st if v or st != 'warm' else 'dim', 16)
        s.label(g.left(b + 1) + 12, y + 16, f'總和 {sum(row)}' if k < 2 else f'{sum(pm)} - {sum(x)} = {sum(need)}', fs=15, fill=col, anchor='start', fw=700)
    return s


def cover():
    a, n = 4, len(MINE)
    old, new = _stack(MINE, a + 1)[0], _stack(MINE, a)[0]
    assert old == [7, 6, 5] and new == [7, 4]
    s = Scene('處理位置 4 之前，右邊有高度 4、6、9 的三個平台；處理之後，高度 7 的平台蓋過前兩個，延伸到位置 6')
    for k, (x0, title) in enumerate(((30, 'a = 4 處理之前'), (366, 'a = 4 處理之後'))):
        g = _Land(s, x0, 176, MINE[a - 1:], 15, 60, first=a)
        s.label((g.left(a) + g.left(n + 1)) / 2, g.y(9) - 32, title, fs=15, fw=600)
        st = new if k else old
        for j, p in enumerate(st):
            h, r = MINE[p - 1], _end(MINE, st, j)
            style = 'teal' if p == 7 else 'warm' if k else 'bad'
            g.plat(p, r, h, style)
            if style == 'bad':
                s.label(g.cx(p), g.base + 34, '彈出', fs=14, fill=C.R, fw=600)
            else:
                g.area(p, r, h, f'{h}×{r - p + 1}={h * (r - p + 1)}', C.T if style == 'teal' else C.O)
        g.bars[a].style('soft')
        if not k:
            s.line(g.left(a) + g.w - g.m + 3, g.y(7), g.left(7) - 1, g.y(7), stroke=C.V, sw=2.4, dash='7 5')
    s.arrow(296, 116, 340, 116, stroke=C.INK3, sw=2.2, head=10)
    return s


def cut():
    a, b = 1, 5
    st, acc = _stack(MINE, a)
    j, part, full, ans = _query(MINE, a, b)
    assert (st, acc, j, part, full, ans) == ([7, 4, 2, 1], [9, 30, 40, 42], 1, 14, 12, 5)
    s = Scene('查詢 [1, 5] 截斷位置 4 到 6 的平台：這個平台只算到位置 5 是 14，左邊兩個完整平台的面積是 42 減 30 等於 12')
    g = _Land(s, 60, 190, MINE, 15, 54)
    for k, p in enumerate(st):
        h, r = MINE[p - 1], _end(MINE, st, k)
        if k < j:
            g.plat(p, r, h, 'dim')
            g.area(p, r, h, f'{h}×{r - p + 1}={h * (r - p + 1)}', C.MUTED)
        elif k == j:
            g.plat(b + 1, r, h, 'dim')
            g.area(b + 1, r, h, f'{h}×{r - b}={h * (r - b)}', C.MUTED)
            g.plat(p, b, h, 'soft')
            g.area(p, b, h, f'{h}×{b - p + 1}={part}', C.V)
        else:
            g.plat(p, r, h, 'ok')
            g.area(p, r, h, f'{h}×{r - p + 1}={h * (r - p + 1)}', C.G)
    for i, c in g.bars.items():
        if i > b:
            c.style('dim')
    cx = g.left(b + 1)
    s.line(cx, 22, cx, g.base + 24, stroke=C.V, sw=2.4, dash='7 5')
    s.mono(cx, 10, f'b = {b}', fs=15, fill=C.V, fw=700)
    y1, y2 = g.base + 42, g.base + 56
    s.label(g.x0 - 14, g.base + 14, '位置', fs=13, fill=C.MUTED, anchor='end')
    s.label(g.x0 - 14, y1, '堆疊', fs=13, fill=C.MUTED, anchor='end')
    s.mono(g.x0 - 14, y2 + 16, 'acc', fs=14, fill=C.MUTED, anchor='end')
    for k, p in enumerate(st):
        s.mono(g.cx(p), y1, f'st[{k}]', fs=13, fill=C.INK3)
        s.cell(g.left(p) + 5, y2, g.w - 10, 32, acc[k], 'ok' if k == len(st) - 1 else 'bad' if k == j else 'plain', 16)
    px = g.left(len(MINE) + 1) + 28
    for y, name, expr, col in ((66, '完整的平台', f'{acc[-1]} - {acc[j]} = {full}', C.G), (124, '包含 b 的平台', f'{MINE[st[j] - 1]} × {b - st[j] + 1} = {part}', C.V),
                               (182, '前綴最大值總和', f'{full} + {part} = {full + part}', C.INK)):
        s.label(px, y, name, fs=14, fill=col, anchor='start')
        s.mono(px, y + 23, expr, fs=17, fill=col, anchor='start', fw=700)
    return s


def run():
    n = len(X)
    s = Scene('範例的 a 由 5 處理到 1：較高的平台蓋過右邊較矮的平台，再以 acc 相減回答左端點是 a 的查詢')
    g = _Land(s, 60, 192, X, 15, 58)
    ptr = s.pointer(g.cx(n), g.base + 26, 'a').hide()
    cutl = s.line(0, 24, 0, g.base + 24, stroke=C.V, sw=2.4, dash='7 5', op=1).hide()
    cutt = s.mono(0, 8, '', fs=15, fill=C.V, fw=700).hide()
    y1, y2 = g.base + 72, g.base + 86
    s.label(g.x0 - 14, g.base + 14, '位置', fs=13, fill=C.MUTED, anchor='end')
    s.label(g.x0 - 14, y1, '堆疊', fs=13, fill=C.MUTED, anchor='end')
    s.mono(g.x0 - 14, y2 + 16, 'acc', fs=14, fill=C.MUTED, anchor='end')
    for i in range(1, n + 1):
        s.rect(g.left(i) + 5, y2, g.w - 10, 32, fill='none', stroke=C.PAPER3, sw=1.2, rx=6, dash='4 4')
    px = g.left(n + 1) + 48
    s.label(px, 14, '查詢', fs=13, fill=C.MUTED, anchor='start')
    rows = [(s.cell(px, 28 + i * 40, 84, 34, f'[{l}, {r}]', 'dim', 16),
             s.mono(px + 96, 28 + i * 40 + 17, '', fs=18, fw=700, anchor='start', fill=C.G)) for i, (l, r) in enumerate(QS)]
    calc = []
    for k, (name, col) in enumerate((('完整的平台', C.G), ('包含 b 的平台', C.V), ('前綴最大值總和', C.INK), ('減去區間總和', C.O))):
        y = 176 + k * 30
        calc.append((s.label(px, y, name, fs=14, fill=col, anchor='start').hide(), s.mono(px + 222, y, '', fs=16, fill=col, anchor='end', fw=700).hide()))
    for c in g.bars.values():
        c.style('dim')
    s.step('柱子是範例的 5 個元素，灰色代表還沒處理。a 由 5 往 1，每一步疊上位置 a 的平台，平台上方寫面積。`acc` 是從這個平台到最右端的面積總和。右側是三筆查詢。')

    st, acc, plat, area, tag, cell, ans, over = [], [], {}, {}, {}, {}, [None] * len(QS), []

    def rest():
        for c in over:
            c.hide()
        cutl.hide()
        cutt.hide()
        for l, v in calc:
            l.hide()
            v.hide()
        for p in st:
            plat[p].style('teal')
            area[p].set(fill=C.T).show()
            cell[p].style('plain')
            tag[p].set(fill=C.INK3)
        for i in range(1, n + 1):
            g.bars[i].style('plain' if st and i >= st[-1] else 'dim')
        for i, (c, _) in enumerate(rows):
            c.style('pale' if ans[i] is not None else 'dim')

    for a in range(n, 0, -1):
        rest()
        h = X[a - 1]
        ptr.move(g.cx(a)).show()
        g.bars[a].style('soft')
        s.phase(420)
        popped = []
        while st and X[st[-1] - 1] <= h:
            p = st.pop()
            acc.pop()
            popped.append(p)
            plat[p].style('bad')
            area[p].set(fill=C.R)
            cell[p].style('bad')
            tag[p].set(fill=C.R)
            s.phase(700)
        r, below = (st[-1] - 1, acc[-1]) if st else (n, 0)
        w = h * (r - a + 1)
        plat[a] = g.plat(a, a, h, 'warm').hide()
        area[a] = g.area(a, r, h, f'{h}×{r - a + 1}={w}', C.O).hide()
        s.phase(30)
        plat[a].show()
        s.phase(260)
        plat[a].resize(w=(r - a + 1) * g.w)
        for p in popped:
            for d in (plat, area, tag, cell):
                d[p].hide()
        s.phase(420)
        area[a].show()
        st.append(a)
        acc.append(below + w)
        assert (st, acc) == _stack(X, a)
        tag[a] = s.mono(g.cx(a), y1, f'st[{len(st) - 1}]', fs=13, fill=C.O)
        cell[a] = s.cell(g.left(a) + 5, y2, g.w - 10, 32, acc[-1], 'warm', 16)
        none = '' if any(l == a for l, _ in QS) else f'沒有左端點是 {a} 的查詢。'
        if a == 5:
            cap = f'a = 5：堆疊是空的，平台從位置 5 延伸到最右端，高度 5、寬度 1，面積是 5，`acc` 也是 5。{none}'
        elif not popped:
            H = X[st[-2] - 1]
            cap = f'a = {a}：右邊平台的高度 {H} 比 {h} 大，不必彈出。新平台只有位置 {a}，面積是 {w}，`acc` = {w} + {below} = {below + w}。{none}'
        elif st[:-1]:
            assert (a, popped, r) == (3, [4], 4)
            cap = f'a = 3：值 4 蓋過高度 2 的平台，位置 4 彈出；碰到高度 5 的平台就停止。新平台負責 [3, 4]，面積 4 × 2 = 8，`acc` = 8 + 5 = 13。'
        else:
            assert (a, popped, r) == (2, [3, 5], 5)
            cap = f'a = 2：值 10 依序蓋過高度 4 與 5 的平台，堆疊變成空的。新平台延伸到最右端，面積 10 × 4 = 40，`acc` = 40。'
        s.step(cap)
        for i, (l, b) in enumerate(QS):
            if l != a:
                continue
            rest()
            rows[i][0].style('on')
            cutl.set(x1=g.left(b + 1), x2=g.left(b + 1))
            cutt.set(text=f'b = {b}', x=g.left(b + 1))
            s.phase(30)
            cutl.show()
            cutt.show()
            s.phase(520)
            j, part, full, res = _query(X, l, b)
            p = st[j]
            hj, e = X[p - 1], _end(X, st, j)
            for k, u in enumerate(st):
                if k > j:
                    plat[u].style('ok')
                    area[u].set(fill=C.G)
                elif k < j or e > b:
                    plat[u].style('dim')
                    area[u].hide()
                else:
                    plat[u].style('soft')
                    area[u].set(fill=C.V)
            for k in range(b + 1, n + 1):
                g.bars[k].style('dim')
            if e > b:
                over.append(g.plat(p, b, hj, 'soft'))
                t = g.area(p, b, hj, f'{hj}×{b - p + 1}={part}', C.V, 13 if b == p else 14)
                over.append(t.set(x=g.cx(p) - 3) if b == p else t)  # 只有一格寬時往左移，避免碰到虛線
            if j < len(st) - 1:
                cell[st[-1]].style('ok')
                cell[p].style('bad')
            for (lab, val), txt in zip(calc, (f'{acc[-1]} - {acc[j]} = {full}', f'{hj} × {b - p + 1} = {part}', f'{full} + {part} = {full + part}', f'{full + part} - {sum(X[l - 1:b])} = {res}')):
                val.set(text=txt)
            for lab, val in calc[:3]:
                lab.show()
                val.show()
            if (l, b) == (3, 5):
                assert (j, part, full) == (0, 5, 8)
                s.step(f'回答 [3, 5]：b = 5 落在 `st[0]` 的平台，紫色的部分是 5 × 1 = 5。左邊綠色的平台完整落在區間內，用兩個 `acc` 相減，13 - 5 = 8。')
            elif (l, b) == (1, 4):
                assert (j, part, full, e) == (0, 30, 2, 5)
                s.step(f'回答 [1, 4]：b = 4 落在 `st[0]` 的平台，它延伸到位置 5，只算到位置 4 的紫色部分，10 × 3 = 30。左邊完整的平台是 42 - 40 = 2。')
            gap = [(k, v) for k, v in zip(range(l, b + 1), _pmax(X, l, b)) if v > X[k - 1]]
            for k, v in gap:
                over.append(g.need(k, v))
            calc[3][0].show()
            calc[3][1].show()
            ans[i] = res
            assert res == sum(v - X[k - 1] for k, v in gap)
            rows[i][1].set(text=res)
            tot = ' + '.join(map(str, X[l - 1:b]))
            if (l, b) == (3, 5):
                s.step(f'前綴最大值總和是 8 + 5 = 13，減去區間總和 {tot} = {sum(X[l - 1:b])}，答案是 {res}，也就是橙色的部分：位置 4 由 2 補到 4。')
            elif (l, b) == (2, 2):
                assert (j, part, full, res) == (0, 10, 0, 0)
                s.step(f'回答 [2, 2]：b = 2 落在 `st[0]` 的平台，只算到位置 2，10 × 1 = 10；左邊沒有其他平台。減去區間總和 10，答案是 0。')
            else:
                assert [v - X[k - 1] for k, v in gap] == [6, 8]
                s.step(f'前綴最大值總和是 2 + 30 = 32，減去區間總和 {tot} = {sum(X[l - 1:b])}，答案是 {res}，也就是橙色的 6 + 8。')
    assert ans == OUT
    rest()
    ptr.hide()
    for c, _ in rows:
        c.style('ok')
    s.step(f'所有查詢都已回答，依輸入順序輸出 {"、".join(map(str, ans))}。')
    return s
