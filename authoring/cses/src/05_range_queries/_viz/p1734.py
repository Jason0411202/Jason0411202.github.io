from viz import *

X = [3, 2, 3, 1, 2]
QS = [(1, 3), (2, 4), (1, 5)]
OUT = [2, 3, 3]
N = len(X)


def _marks(r):
    """右端點為 r 時的標記：每個值只在位置 1 到 r 之間最後一次出現的位置是 1。"""
    return [0] + [int(i <= r and X[i - 1] not in X[i:r]) for i in range(1, N + 1)]


for _r in range(1, N + 1):
    for _a in range(1, _r + 1):
        assert sum(_marks(_r)[_a:]) == len(set(X[_a - 1:_r]))
assert [sum(_marks(b)[a:]) for a, b in QS] == OUT


def last():
    a, b = 4, 5
    m = _marks(b)
    s = Scene('右端點是 5 時，值 3 最後一次在位置 3，值 1 在位置 4，值 2 在位置 5；區間 [4, 5] 只包含後兩個標記')
    size, gap, x0 = 50, 10, 74
    q = s.arr(x0, 40, X, size=size, gap=gap, h=42, fs=19)
    s.label(x0 - 14, q[1].cy, '陣列', fs=14, anchor='end')
    q.style(a, b, 'soft')
    q.brace(a, b, '查詢 [4, 5]', down=False, color=C.V, fs=14, fw=600)
    order = sorted(set(X), key=lambda v: max(i for i in range(1, N + 1) if X[i - 1] == v))
    assert order == [3, 1, 2]
    y0, dy = 136, 44
    lx = q.cx(a) - size / 2 - gap / 2
    s.line(lx, 30, lx, y0 + 3 * dy + 44, stroke=C.V, sw=2.2, dash='6 5')
    s.mono(lx, y0 + 3 * dy + 56, f'a = {a}', fs=15, fill=C.V, fw=700)
    for k, v in enumerate(order):
        y = y0 + k * dy
        pos = [i for i in range(1, N + 1) if X[i - 1] == v]
        s.label(x0 - 14, y, f'值 {v}', fs=14, anchor='end')
        s.line(q.cx(1) - 22, y, q.cx(N) + 22, y, stroke=C.PAPER3, sw=2)
        for i in pos:
            end = i == pos[-1]
            assert end == bool(m[i])
            ok = pos[-1] >= a
            s.cell(q.cx(i) - 15, y - 15, 30, 30, 1 if end else 0, ('okfill' if ok else 'warmfill') if end else 'dim', 16, 15)
        ok = pos[-1] >= a
        assert ok == (v in X[a - 1:b])
        rx = q.cx(N) + 46
        s.mark(rx, y, ok, r=10)
        s.label(rx + 18, y, f'最後一次在位置 {pos[-1]}，' + ('在區間內' if ok else '在 a 的左邊'), fs=14, fill=C.G if ok else C.R, anchor='start', fw=500)
    y = y0 + 3 * dy - 2
    row = s.cells(x0, y, m[1:], size=size, gap=gap, h=36, fs=18)
    s.label(x0 - 14, y + 18, '標記', fs=14, anchor='end')
    for i, c in enumerate(row, 1):
        c.style('ok' if i >= a and m[i] else 'dim' if not m[i] else 'plain')
    s.label(q.cx(N) + 36, y + 18, f'[4, 5] 的總和是 1 + 1 = {sum(m[a:b + 1])}', fs=15, fill=C.G, anchor='start', fw=700)
    return s


def run():
    s = Scene('範例的 r 由 1 掃到 5：值再次出現時標記移到新的位置，掃到查詢的右端點就計算標記總和')
    size, gap, x0 = 50, 10, 62
    q = s.arr(x0, 60, X, size=size, gap=gap, h=42, fs=19, style='dim')
    s.label(x0 - 12, q[1].cy, '陣列', fs=14, fill=C.MUTED, anchor='end')
    my = 172
    mark = {i: s.cell(q[i].x, my, size, 38, 0, 'dim', 18) for i in range(1, N + 1)}
    s.label(x0 - 12, my + 19, '標記', fs=14, fill=C.MUTED, anchor='end')
    frame = s.rect(0, my - 5, 10, 48, fill='none', stroke=C.V, sw=2.4, rx=9, op=1).hide()
    ptr = q.pointer(1, 'r').hide()
    vals = sorted(set(X))
    lx = q.cx(N) + size / 2 + 74
    s.mono(lx + 23, 40, 'last', fs=14, fill=C.MUTED)
    last_ = {}
    for k, v in enumerate(vals):
        y = 56 + k * 44
        s.label(lx - 10, y + 18, f'值 {v}', fs=14, fill=C.MUTED, anchor='end')
        last_[v] = s.cell(lx, y, 46, 36, 0, 'plain', 17)
    px = lx + 98
    s.label(px, 40, '查詢', fs=13, fill=C.MUTED, anchor='start')
    rows = [(s.cell(px, 56 + i * 44, 84, 36, f'[{a}, {b}]', 'dim', 16),
             s.mono(px + 96, 56 + i * 44 + 18, '', fs=18, fw=700, anchor='start', fill=C.G)) for i, (a, b) in enumerate(QS)]
    arcs = {}
    for r in range(1, N + 1):  # 同一個值前後兩次出現的位置之間的弧線
        p = max([i for i in range(1, r) if X[i - 1] == X[r - 1]], default=0)
        if p:
            a, b = q.cx(p), q.cx(r)
            g = s.g(0, 0)
            g.arrow(a, 54, b, 54, stroke=C.O, sw=2.2, bend=44, head=9)
            g.label((a + b) / 2, 20, f'同樣是 {X[r - 1]}', fs=14, fill=C.O, fw=600)
            arcs[r] = g.hide()
    s.step('上排是陣列，灰色代表還沒掃到。r 由 1 掃到 5，下排的標記只在每個值最後一次出現的位置是 1；`last` 記錄這個位置，0 代表還沒出現。右側是三筆查詢。')
    m, last, ans = [0] * (N + 1), {v: 0 for v in vals}, [None] * len(QS)

    def rest():
        frame.hide()
        for g in arcs.values():
            g.hide()
        for i in range(1, N + 1):
            mark[i].style('teal' if m[i] else 'dim')
        for c in last_.values():
            c.style('plain')
        for i, (c, _) in enumerate(rows):
            c.style('pale' if ans[i] is not None else 'dim')

    for r in range(1, N + 1):
        rest()
        v = X[r - 1]
        if r > 1:
            q[r - 1].style('idle')
        q.point(ptr, r).show()
        q[r].style('on')
        s.phase(420)
        old = last[v]
        if old:
            arcs[r].show()
            last_[v].style('bad')
            mark[old].style('bad')
            s.phase(700)
            m[old] = 0
            mark[old].text(0).style('bad')
            s.phase(420)
        m[r] = 1
        mark[r].text(1).style('warm')
        last[v] = r
        last_[v].text(r).style('warm')
        assert m == _marks(r)
        if old:
            cap = f'r = {r}：值 {v} 先前在位置 {old} 出現過，現在最後一次出現的位置變成 {r}。位置 {old} 的標記由 1 改成 0，位置 {r} 標記為 1，`last` 也改成 {r}。'
        else:
            cap = f'r = {r}：值 {v} 第一次出現，直接把位置 {r} 標記為 1，`last` 由 0 改成 {r}。'
        here = [i for i, (_, b) in enumerate(QS) if b == r]
        if not here:
            cap += f'沒有右端點是 {r} 的查詢。'
        s.step(cap)
        for i in here:
            rest()
            a, b = QS[i]
            rows[i][0].style('on')
            x1, x2 = q[a].x - 5, q[b].x + size + 5
            frame.set(x=x1, width=x2 - x1)
            s.phase(30)
            frame.show()
            s.phase(520)
            for j in range(a, b + 1):
                if m[j]:
                    mark[j].style('okfill')
            ans[i] = sum(m[a:b + 1])
            rows[i][1].set(text=ans[i])
            expr = ' + '.join(str(m[j]) for j in range(a, b + 1))
            who = '、'.join(str(X[j - 1]) for j in range(a, b + 1) if m[j])
            s.step(f'回答右端點是 {b} 的查詢 [{a}, {b}]：紫框內的標記總和是 {expr} = {ans[i]}，計入的值是 {who}。')
    assert ans == OUT
    rest()
    ptr.hide()
    q[N].style('idle')
    for c, _ in rows:
        c.style('ok')
    s.step(f'掃描結束，三筆查詢的答案是 {"、".join(map(str, ans))}。每個值始終只有一個標記，所以不會重複計算。')
    return s
