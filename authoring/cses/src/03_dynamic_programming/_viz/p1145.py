from bisect import bisect_left, bisect_right

from viz import *

X = [7, 3, 5, 3, 6, 2, 9, 8]


def _solve(xs):
    """依序處理每個元素，回傳 (位置, 處理後的 tail) 的清單，以及最後每一格對應的真正子序列（位置從 1 開始）。"""
    tail, at, prev, log = [], [], {}, []
    for i, x in enumerate(xs, 1):
        k = bisect_left(tail, x)
        prev[i] = at[k - 1] if k else None
        if k == len(tail):
            tail.append(x)
            at.append(i)
        else:
            assert x <= tail[k]
            tail[k], at[k] = x, i
        assert all(a < b for a, b in zip(tail, tail[1:]))
        log.append((k, tail[:]))
    seqs = []
    for i in at:
        seq = [i]
        while prev[seq[0]]:
            seq.insert(0, prev[seq[0]])
        assert all(xs[a - 1] < xs[b - 1] for a, b in zip(seq, seq[1:]))
        seqs.append(seq)
    return log, seqs


LOG, SEQS = _solve(X)
assert [t for _, t in LOG] == [[7], [3], [3, 5], [3, 5], [3, 5, 6], [2, 5, 6], [2, 5, 6, 9], [2, 5, 6, 8]]


def ending():
    """長度同為 2，結尾 5 接得上的元素包含結尾 6 接得上的全部。"""
    s = Scene('長度 2 的遞增子序列 3 5 與 3 6：結尾是 5 時，之後的 6 到 10 都接得上；結尾是 6 時只有 7 到 10 接得上，6 接不上')
    x0, size, gap = 176, 38, 6
    s.label(44, 6, '子序列', fs=14, fill=C.MUTED)
    s.label(x0 + 5 * (size + gap), 6, '下一個元素的值，綠色才接得上', fs=14, fill=C.MUTED)
    ok = {}
    for q, seq in enumerate(((3, 5), (3, 6))):
        assert any((X[a], X[b]) == seq for a in range(8) for b in range(a + 1, 8))
        y = 26 + q * 66
        s.cells(0, y, seq, size=42, gap=6, style='soft', fs=18)
        s.arrow(104, y + 21, x0 - 16, y + 21, stroke=C.INK3, sw=1.8)
        for v in range(1, 11):
            ok[q, v] = v > seq[-1]
            s.cell(x0 + (v - 1) * (size + gap), y + 2, size, size, v, 'ok' if ok[q, v] else 'dim', fs=17)
    diff = [v for v in range(1, 11) if ok[0, v] != ok[1, v]]
    assert diff == [6] and ok[0, 6]
    x = x0 + 5 * (size + gap)
    s.rect(x - 5, 21, size + 10, 118, fill='none', stroke=C.O, sw=2.4, dash='6 4', rx=9)
    s.label(x + size / 2, 156, '只有結尾 5 接得上', fs=15, fill=C.O, fw=600)
    return s


def _bars(s, x, base, vals, unit, w, gap):
    """tail 的柱狀圖：數值寫在柱子裡面的底部，讓 x 的虛線不會穿過數字。"""
    b = s.bars(x, base, vals, unit=unit, w=w, gap=gap, first=0, fs=17)
    for c in b:
        c.t.set(y=base - 12)
    return b


def _paint(c, name):
    c.style(name)
    c.t.set(fill=STYLES[name][2])


def place():
    """新元素 x 只會改變 tail 的一格。"""
    tail = [2, 5, 7, 9]
    s = Scene('tail 是 2、5、7、9：x = 6 時第一根不低於虛線的是 7，換成 6，左邊的 2、5 與右邊的 9 都不變；x = 10 比全部都大，接在最後')
    unit, w, gap, base = 14, 46, 14, 200
    x0 = 20
    for x, title in ((6, '找得到不低於 x 的柱子'), (10, '全部都比 x 低')):
        k = bisect_left(tail, x)
        found = k < len(tail)
        new = tail[:k] + [x] + tail[k + 1:]
        assert new == sorted(set(new))
        s.label(x0, 10, title, fs=16, fw=700, anchor='start')
        b = _bars(s, x0 + 6, base, new, unit, w, gap)
        for i in range(len(new)):
            _paint(b[i], 'soft' if i == k else 'ok' if i < k else 'idle')
        y = base - x * unit
        if found:
            s.rect(b[k].x, base - tail[k] * unit, w, (tail[k] - x) * unit, fill='none', stroke=C.O, sw=1.8, dash='5 4', rx=3)
            s.mono(b.cx(k), base - tail[k] * unit - 13, tail[k], fs=17, fill=C.O, fw=700)
        s.line(x0 - 6, y, b.right + 12, y, stroke=C.V, sw=2.2, dash='7 5')
        s.mono(x0 - 6, y - 14, f'x = {x}', fs=17, fill=C.V, fw=700, anchor='start')
        s.brace(b[0].x, b[k - 1].x + w, base + 28, f'比 {x} 小，不變', fs=14, color=C.G)
        s.label(b.cx(k), base + 48, f'{tail[k]} 換成 {x}' if found else '新增一格', fs=14, fw=600, fill=C.O if found else C.V)
        if found:
            s.label(b.cx(k + 1) + 4, base + 48, '不變', fs=14, fill=C.INK3)
            s.line(b.right + 40, 2, b.right + 40, base + 58, stroke=C.LINE, dash='4 5')
        x0 = b.right + 74
    return s


def run():
    n, size, gap = len(X), 44, 10
    s = Scene('範例 7 3 5 3 6 2 9 8 逐一處理：虛線是目前元素的高度，以目前元素取代第一根不低於虛線的柱子，沒有這種柱子時接在最後，最後 tail 有 4 格')
    a = s.arr(96, 10, X, size=size, gap=gap, name='陣列', style='plain', fs=18)
    unit, w, bg, base = 13, 58, 24, 256
    bx = 150
    m = max(len(t) for _, t in LOG)
    slot = [s.rect(bx + k * (w + bg), base - 30, w, 30, fill='none', stroke=C.LINE2, sw=1.4, dash='5 4', rx=4, op=1) for k in range(m)]
    b = _bars(s, bx, base, [0] * m, unit, w, bg)
    for c in b:
        c.t.set(text='', op=1)
    s.mono(bx - 26, base + 14, 'tail', fs=15, fill=C.MUTED, anchor='end')
    for k in range(m):
        s.label(b.cx(k), base + 35, f'長度 {k + 1}', fs=14, fill=C.MUTED)
    note = [s.label(b.cx(k), base + 58, '', fs=15, fw=600, fill=C.V) for k in range(m)]
    was = s.rect(bx, base, w, 1, fill='none', stroke=C.O, sw=1.8, dash='5 4', rx=3).hide()
    line = s.g(0, base, op=0)
    line.line(bx - 40, 0, b.right + 18, 0, stroke=C.V, sw=2.2, dash='7 5')
    lt = line.mono(b.right + 26, 0, '', fs=17, fill=C.V, anchor='start', fw=700)
    ptr = a.pointer(1, 'x').hide()
    leg = s.g(0, 0, op=1)
    leg.legend(96, base + 92, [('soft', '目前的元素'), ('ok', '比虛線低的柱子')], fs=14)
    leg.rect(354, base + 85, 14, 14, fill='none', stroke=C.O, sw=1.8, dash='4 3', rx=3)
    leg.label(375, base + 92, '取代之前的高度', fs=14, fill=C.INK3, anchor='start')
    s.step('上方是陣列，由左到右處理。下方每一格對應一種長度，柱子的高度是這個長度的遞增子序列之中最小的結尾，目前還沒有任何柱子。')
    caps = [
        '紫色是目前的元素 x = 7，虛線畫在高度 7。還沒有任何柱子，7 自己就是長度 1 的遞增子序列，所以新增第 0 根。',
        'x = 3：第一根不低於虛線的柱子是 7，換成 3。橙色外框是原本的高度。長度仍然是 1，但是結尾變小了。',
        'x = 5：綠色的 3 比虛線低，5 可以接在 3 的後面。沒有不低於虛線的柱子，所以新增一根，長度變成 2。',
        'x = 3：第 0 根恰好與虛線等高，也算不低於虛線，以 3 取代 3，`tail` 沒有改變。',
        'x = 6：綠色的 3 與 5 都比虛線低，6 接在最後面，長度變成 3。',
        'x = 2：第一根不低於虛線的柱子是第 0 根的 3，換成 2。其他柱子不動，長度仍然是 3。',
        'x = 9：三根柱子都比虛線低，9 接在最後面，長度變成 4。',
        'x = 8：第一根不低於虛線的柱子是最後的 9，換成 8。長度仍然是 4，結尾變小了。',
    ]
    tail = []
    for i, x in enumerate(X, 1):
        if i > 1:
            a[i - 1].style('dim')
        for t in note:
            t.set(text='')
        was.hide()
        for k in range(len(tail)):
            _paint(b[k], 'idle')
        a[i].style('soft')
        a.point(ptr, i).show()
        line.move(y=base - x * unit).show()
        lt.set(text=f'x = {x}')
        s.phase(560)
        k, after = LOG[i - 1]
        for q in range(k):
            _paint(b[q], 'ok')
        if k < len(tail):
            _paint(b[k], 'warm')
        s.phase(720)
        old = tail[k] if k < len(tail) else None
        if old is None:
            slot[k].hide()
        elif old > x:
            was.set(x=b[k].x, y=base - old * unit, height=(old - x) * unit).show()
        b[k].v = x
        b[k].r.set(y=base - x * unit, height=x * unit)
        b[k].t.set(text=x)
        _paint(b[k], 'soft')
        note[k].set(text='新增' if old is None else f'{old} 換成 {x}')
        tail = after
        s.step(caps[i - 1])
    assert len(tail) == 4
    a[n].style('dim')
    ptr.hide()
    line.hide()
    was.hide()
    leg.hide()
    for t in note:
        t.set(text='')
    for c in b:
        _paint(c, 'ok')
    s.brace(b[0].x, b[m - 1].x + w, base + 48, '共 4 格，最長的長度是 4', fs=15, color=C.G, fw=600)
    s.step('8 個元素都處理完。`tail` 有 4 格，代表最長的遞增子序列長度是 4，這就是答案。')
    return s


def real():
    """tail 的每一格各自對應一個真正的子序列。"""
    tail = LOG[-1][1]
    s = Scene('最後的 tail 是 2、5、6、8，四個結尾各自來自一個真正的子序列：2；3 5；3 5 6；3 5 6 8。其中 2 在陣列中的位置比 5 與 6 都晚')
    x0, size, gap, dy = 78, 42, 8, 70
    for i in range(1, len(X) + 1):
        s.mono(x0 + (i - 1) * (size + gap) + size / 2, -14, i, fs=14, fill=C.MUTED)
    s.label(x0 - 14, -14, '位置', fs=14, fill=C.MUTED, anchor='end')
    ends = []
    for k, seq in enumerate(SEQS):
        y = 4 + k * dy
        s.label(x0 - 14, y + size / 2, f'長度 {k + 1}', fs=15, anchor='end', fw=600)
        for i, x in enumerate(X, 1):
            st = 'okfill' if i == seq[-1] else 'ok' if i in seq else 'dim'
            s.cell(x0 + (i - 1) * (size + gap), y, size, size, x, st, fs=18)
        assert X[seq[-1] - 1] == tail[k]
        s.mono(x0 + 8 * (size + gap) + 14, y + size / 2, f'tail[{k}] = {tail[k]}', fs=17, anchor='start', fw=700, fill=C.G)
        ends.append((x0 + (seq[-1] - 1) * (size + gap) + size / 2, y, seq[-1]))
    back = 0
    for (xa, ya, i), (xb, yb, j) in zip(ends, ends[1:]):
        bad = j < i
        back += bad
        s.arrow(xa, ya + size + 4, xb, yb - 4, stroke=C.R if bad else C.MUTED, sw=2.2)
    assert back == 1 and [e[2] for e in ends] == [6, 3, 5, 8]
    return s
