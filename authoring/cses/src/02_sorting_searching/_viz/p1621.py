from viz import *

X = [2, 3, 2, 2, 3]
COLOR = {2: 'teal', 3: 'pale'}  # 每一種值固定一種顏色


def _arc(s, x1, x2, y, h, color):
    """從 (x1, y) 往上繞到 (x2, y) 的弧形箭頭，h 是控制點的高度，弧頂約在 0.75 h。"""
    s.path(f'M{num(x1)} {y} C{num(x1)} {num(y - h)} {num(x2)} {num(y - h)} {num(x2)} {y}', stroke=color, sw=1.8)
    s.path(f'M{num(x2 - 5)} {y - 8} L{num(x2)} {y} L{num(x2 + 5)} {y - 8}', stroke=color, sw=1.8, cap='round', join='round')


def look():
    v = [4, 2, 7, 2, 4, 9]
    n = len(v)
    assert v[-1] not in v[:-1] and sorted(v)[-1] == v[-1]
    s = Scene('判斷最右邊的 9 是不是第一次出現：未排序時要與左邊五個數都比較，排序後只要與前一格的 7 比較')
    for k, (title, row) in enumerate((('未排序', v), ('排序後', sorted(v)))):
        y = 84 + k * 136
        a = s.arr(104, y, row, size=52, gap=12, index=False)
        s.label(20, y + 26, title, fs=16, fw=700, anchor='start')
        a[n].style('soft')
        seen = range(n - 1, 0, -1) if k == 0 else [n - 1]
        color = C.O if k == 0 else C.G
        for i in seen:
            _arc(s, a.cx(n) + 8 - 4 * (n - i), a.cx(i), y - 6, 24 + 13 * (n - i), color)
        s.label(a.cx(n) + 44, y + 26, f'比較 {len(seen)} 次', fs=16, fw=700, anchor='start', fill=color)
        if k:
            assert all(row[i] <= row[n - 2] < row[n - 1] for i in range(n - 1))
            s.brace(a[1].x, a[n - 1].x + 52, y + 58, f'都不超過 {row[n - 2]}，不可能有 {row[n - 1]}', color=C.G, fs=14)
    return s


def run():
    n = len(X)
    order = sorted(range(n), key=lambda i: (X[i], i))
    s = Scene('範例 2 3 2 2 3 排序後是 2 2 2 3 3，由左到右比較相鄰兩格，只有一處不同，所以分成 2 段')
    size, gap, x0 = 54, 38, 96
    pos = lambda i: x0 + i * (size + gap)
    y1, y2 = 12, 116
    s.label(x0 - 18, y1 + size / 2, '輸入', fs=15, fill=C.MUTED, anchor='end')
    s.label(x0 - 18, y2 + size / 2, '排序後', fs=15, fill=C.MUTED, anchor='end')
    for i, v in enumerate(X):
        s.cell(pos(i), y1, size, size, v, 'ghost', fs=22)
        s.cell(pos(i), y2, size, size, '', 'ghost', fs=22)
        s.mono(pos(i) + size / 2, y2 + size + 14, i, fs=13, fill=C.MUTED)
    frame = s.rect(pos(0) - 6, y2 - 6, size + 12, size + 12, fill='none', stroke=C.V, sw=2.6, rx=10, op=0)
    card = [s.cell(pos(i), y1, size, size, v, COLOR[v], fs=22) for i, v in enumerate(X)]
    sign = [s.mono(pos(i) - gap / 2, y2 + size / 2, '', fs=24, fw=700, op=0) for i in range(1, n)]
    # 每一段的括號，右端隨著比較往右延伸
    seg = []
    for k in range(len(set(X))):
        g = s.brace(0, size, y2 + size + 28, f'第 {k + 1} 段', color=C.INK3, fs=15, fw=600)
        g.hide()
        seg.append(g)

    def fit(k, l, r):
        a, b, y = pos(l), pos(r) + size, y2 + size + 28
        seg[k].p.set(d=f'M{num(a)} {num(y)} v8 H{num(b)} v-8')
        seg[k].t.set(x=(a + b) / 2)
        seg[k].show()

    counter = s.var(pos(n - 1) + size + 26, y2 + 10, 'counter', '', w=52, namew=78, style='idle')
    s.step('每一格是一個數，同一種顏色代表同一個值。目標是算出共有幾種不同的值。')
    for v in sorted(set(X)):
        for t, i in enumerate(order):
            if X[i] == v:
                card[i].move(pos(t), y2)
        s.phase(700)
    y = [X[i] for i in order]
    s.step('由小到大排序。三個 2 移到左邊，兩個 3 移到右邊，相同的值都連在一起，各成一段。')
    count, left = 1, 0
    frame.set(op=1)
    s.phase(300)
    fit(0, 0, 0)
    counter.set(count, 'warm')
    s.step('第 0 格的左邊沒有別的數，一定是第一段的開頭，所以 `counter` 從 1 開始。')
    for i in range(1, n):
        counter.set(style='idle')
        frame.set(x=pos(i - 1) - 6, width=size * 2 + gap + 12)
        s.phase(520)
        same = y[i] == y[i - 1]
        sign[i - 1].set(text='=' if same else '≠', fill=C.MUTED if same else C.O, op=1)
        s.phase(420)
        if same:
            fit(count - 1, left, i)
            s.step(f'第 {i} 格與前一格都是 {y[i]}，還在第 {count} 段，`counter` 不變。')
        else:
            left = i
            count += 1
            fit(count - 1, i, i)
            counter.set(count, 'warm')
            s.step(f'第 {i} 格是 {y[i]}，前一格是 {y[i - 1]}，兩者不同，新的一段從這裡開始。`counter` 加一，變成 {count}。')
    assert count == 2 == len(set(X))
    frame.set(op=0)
    counter.set(style='ok')
    for g in seg:
        g.p.set(stroke=C.G)
        g.t.set(fill=C.G)
    s.step('全部比較完，只有一處 ≠，所以分成 2 段，也就是 2 種不同的值。答案是 2。')
    return s
