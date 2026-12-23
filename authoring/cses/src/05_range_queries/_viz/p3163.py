from viz import *

X = [3, 2, 4, 5, 1, 1, 5, 3]
QS = [(2, 4, 2, 4), (5, 6, 2, 9), (1, 8, 1, 5), (3, 3, 4, 4)]
OUT = [2, 0, 8, 1]
N = len(X)


def _f(a, b, v):
    """位置在 [a, b] 內、值不超過 v 的位置。"""
    return [i for i in range(a, b + 1) if X[i - 1] <= v]


def _events():
    """與 AC 程式相同：每筆查詢拆成兩個子問題，依上限排序；上限相同時依輸入順序。"""
    ev = []
    for i, (a, b, c, d) in enumerate(QS):
        ev += [(d, a, b, i, 1), (c - 1, a, b, i, -1)]
    return sorted(ev, key=lambda e: e[0])


def _check():
    pts, mark, ptr, ans = sorted((v, i + 1) for i, v in enumerate(X)), [0] * (N + 1), 0, [0] * len(QS)
    for v, a, b, i, sg in _events():
        while ptr < N and pts[ptr][0] <= v:
            mark[pts[ptr][1]] = 1
            ptr += 1
        assert sum(mark[a:b + 1]) == len(_f(a, b, v))
        ans[i] += sg * sum(mark[a:b + 1])
    assert ans == OUT
    assert [i for _, i in pts] == [5, 6, 2, 1, 8, 3, 4, 7] and [v for v, _ in pts] == [1, 1, 2, 3, 3, 4, 5, 5]


_check()


def _side(s, x, y1, y2, color, sw=1.8, d=8):
    """垂直的括號，開口朝左。"""
    s.path(f'M{num(x)} {num(y1)} h{d} V{num(y2)} h{-d}', stroke=color, sw=sw, join='round')


def rect():
    a, b, c, d = 2, 6, 2, 4
    big, low = _f(a, b, d), _f(a, b, c - 1)
    keep = [i for i in big if i not in low]
    assert (len(big), len(low), len(keep)) == (4, 2, 2)
    s = Scene('位置 2 到 6、值 2 到 4 的矩形：值不超過 4 的點有 4 個，值不超過 1 的點有 2 個，相減剩下矩形內的 2 個')
    p = s.plane(52, 20, 0.4, 8.6, 0, 5.7, unit=44, uy=38, names=('', ''), fs=13)
    s.label(p.x + p.w + 12, p.at(0, 0)[1] + 13, '位置', fs=13, fill=C.MUTED, anchor='start')
    s.label(p.x - 4, p.y - 6, '值', fs=13, fill=C.MUTED, anchor='end')
    p.rect(a - 0.5, c - 0.5, b + 0.5, d + 0.5, 'ok')
    p.rect(a - 0.5, 0, b + 0.5, c - 0.5, 'bad')
    for i, v in enumerate(X, 1):
        p.dot((i, v), '', style='ok' if i in keep else 'bad' if i in low else 'dim', r=8)
    rx, y0, yc, yd = p.x + p.w + 16, p.at(0, 0)[1], p.at(0, c - 0.5)[1], p.at(0, d + 0.5)[1]
    _side(s, rx, yc + 1, y0, C.R)
    s.mono(rx + 18, (yc + y0) / 2, f'f({c - 1}) = {len(low)}', fs=16, fill=C.R, anchor='start', fw=700)
    _side(s, rx + 118, yd, y0, C.INK3)
    s.mono(rx + 136, (yd + y0) / 2, f'f({d}) = {len(big)}', fs=16, anchor='start', fw=700)
    s.label(rx + 18, (yd + yc) / 2 - 12, '剩下', fs=14, fill=C.G, anchor='start', fw=600)
    s.mono(rx + 18, (yd + yc) / 2 + 10, f'{len(big)} - {len(low)} = {len(keep)}', fs=16, fill=C.G, anchor='start', fw=700)
    return s


def run():
    s = Scene('範例的 8 個子問題依上限由小到大處理：橙線往上移，掃過的元素把標記由 0 變成 1，再數出範圍內的標記')
    p = s.plane(44, 24, 0.5, 8.5, 0, 9.5, unit=36, uy=20, names=('', ''), fs=12)
    s.label(p.x - 6, p.y - 8, '值', fs=13, fill=C.MUTED, anchor='end')
    area = p.rect(1, 0, 2, 1, 'pale').hide()
    dots = {i: p.dot((i, v), '', style='open', r=6) for i, v in enumerate(X, 1)}
    line = p.hline(0, 'warm', over=5)
    lt = s.mono(p.x + p.w + 11, p.at(0, 0)[1], 'v = 0', fs=15, fill=C.O, anchor='start', fw=700)
    my = p.y + p.h + 30
    s.label(p.x - 8, my + 14, '標記', fs=13, fill=C.MUTED, anchor='end')
    mark = {i: s.cell(p.at(i, 0)[0] - 15, my, 30, 28, 0, 'dim', 16) for i in range(1, N + 1)}
    s.label(p.x - 8, p.y + p.h + 13, '位置', fs=13, fill=C.MUTED, anchor='end')
    frame = s.rect(0, my - 5, 10, 38, fill='none', stroke=C.V, sw=2.4, rx=8, op=1).hide()
    # 右側：四筆查詢，各拆成加與減兩個子問題
    qx, w1, w2, w3, g = p.x + p.w + 74, 82, 70, 42, 6
    X1, X2, X3 = qx + w1 + g, qx + w1 + w2 + 2 * g, qx + w1 + 2 * w2 + 3 * g
    for x, t, col in ((qx + w1 / 2, 'a b c d', C.MUTED), (X1 + w2 / 2, '加 f(d)', C.G), (X2 + w2 / 2, '減 f(c-1)', C.R), (X3 + w3 / 2, 'ans', C.MUTED)):
        s.label(x, 14, t, fs=13, fill=col, mono=t.isascii())
    rows = []
    for i, (a, b, c, d) in enumerate(QS):
        y = 30 + i * 42
        rows.append({'q': s.cell(qx, y, w1, 34, f'{a} {b} {c} {d}', 'dim', 15), 1: s.cell(X1, y, w2, 34, f'f({d})', 'plain', 14),
                     -1: s.cell(X2, y, w2, 34, f'f({c - 1})', 'plain', 14), 'ans': s.cell(X3, y, w3, 34, 0, 'plain', 16)})
    s.step('圓點是範例的 8 個元素，空心代表還沒加入。橙線是目前的上限 v，會由下往上移動。右側每筆查詢拆成加與減兩個子問題，依上限由小到大處理。')

    pts, ptr, ans, cur, left = sorted((v, i + 1) for i, v in enumerate(X)), 0, [0] * len(QS), 0, [2] * len(QS)
    on = set()

    def rest():
        frame.hide()
        area.hide()
        for i in range(1, N + 1):
            mark[i].style('teal' if i in on else 'dim')
            dots[i].style('teal' if i in on else 'open')
        for i, r in enumerate(rows):
            r['ans'].style('plain')
            r['q'].style('dim' if left[i] == 2 else 'pale')

    for v, a, b, i, sg in _events():
        rest()
        cap, new = '', []
        if v != cur:
            line.at(v)
            lt.set(text=f'v = {v}', y=p.at(0, v)[1])
            s.phase(620)
        while ptr < N and pts[ptr][0] <= v:
            new.append(pts[ptr][1])
            ptr += 1
        for j in new:
            on.add(j)
            dots[j].style('warm')
            mark[j].text(1).style('warm')
        assert on == set(_f(1, N, v))
        if v == 0:
            cap = 'v = 0：每個元素的值都大於 0，還沒有元素加入，標記全部是 0。'
        elif new and v == 1:
            assert new == [5, 6]
            s.step('v = 1：橙線碰到兩個值為 1 的元素，位置 5 與 6 加入，塗成橙色，下方對應的標記由 0 變成 1。')
            rest()
        elif new:
            s.phase(620)
            cap = {3: 'v = 3：位置 2、1、8 加入。', 4: 'v = 4：位置 3 加入。', 5: 'v = 5：位置 4 與 7 加入。'}[v]
            assert new == {3: [2, 1, 8], 4: [3], 5: [4, 7]}[v]
        elif v != cur:
            cap = f'v = {v}：沒有新的元素加入。'
        elif v == 4:
            cap = '上限同樣是 4，沒有新的元素加入。'
        cur = v
        rows[i]['q'].style('on')
        x1, x2 = p.at(a - 0.5, 0)[0], p.at(b + 0.5, 0)[0]
        frame.set(x=x1 + 0.5, width=x2 - x1 - 1)
        if v:
            y1 = p.at(0, v)[1]
            area.g.move(x1, y1)
            area.resize(x2 - x1, p.at(0, 0)[1] - y1)
        s.phase(30)
        frame.show()
        if v:
            area.show()
        s.phase(520)
        hit = _f(a, b, v)
        k, st = len(hit), 'ok' if sg > 0 else 'bad'
        for j in hit:
            mark[j].style(st)
            dots[j].style(st)
        old = ans[i]
        ans[i] += sg * k
        left[i] -= 1
        rows[i][sg].text(f'f({v})={k}').style(st)
        rows[i]['ans'].text(ans[i]).style('warm')
        span = f'[{a}, {b}]'
        head = f'第 {i + 1} 筆要{"加上" if sg > 0 else "減去"} f({v})，'
        if v == 0:
            cap += head + f'{span} 的標記總和是 0，`ans` 維持 0。'
        elif (v, i) == (1, 0):
            cap += head + f'紫框內 {span} 的標記都是 0，所以 f(1) = 0，`ans` 維持 0。'
        elif (v, i) == (1, 1):
            assert k == 2 and ans[i] == -2
            cap += head + f'{span} 有 2 個標記，f(1) = 2，`ans` 由 0 變成 -2。要加上的 f(9) 還沒處理，所以暫時是負數。'
        elif (v, i) == (3, 3):
            assert k == 0
            cap += head + f'{span} 只有位置 3，標記還是 0，`ans` 維持 0。'
        elif (v, i) == (4, 0):
            assert hit == [2, 3]
            cap += head + f'{span} 內的位置 2 與 3 有標記，f(4) = 2，`ans` 變成 {old} + {k} = {ans[i]}。'
        elif (v, i) == (4, 3):
            cap += head + f'位置 3 的標記是 1，`ans` 變成 {old} + {k} = {ans[i]}。'
        elif (v, i) == (5, 2):
            assert k == 8
            cap += '8 個標記都是 1。' + head + f'{span} 的總和是 8，`ans` 變成 {old} + {k} = {ans[i]}。'
        else:
            assert (v, i, old, k) == (9, 1, -2, 2)
            cap += head + f'{span} 有 2 個標記，`ans` 變成 -2 + 2 = {ans[i]}。這兩個元素先減後加，正好抵銷。'
        s.step(cap)
    assert ans == OUT and left == [0] * len(QS)
    rest()
    for r in rows:
        r['ans'].style('ok')
    s.step(f'8 個子問題都處理完，四筆查詢的答案依輸入順序是 {"、".join(map(str, ans))}。')
    return s
