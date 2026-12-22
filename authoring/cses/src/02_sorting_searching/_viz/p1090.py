from viz import *

P, X = [7, 2, 3, 9], 10


def _cab(s, x, base, U, w=60, title='', op=None):
    """一個車廂：開口朝上的容器，高度恰好是上限 X。"""
    g = s.g(0, 0, op=op)
    g.path(f'M{num(x)} {num(base - X * U)} V{num(base)} H{num(x + w)} V{num(base - X * U)}',
           fill=C.PAPER2, stroke=C.LINE2, sw=2, join='round')
    if title:
        g.label(x + w / 2, base + 17, title, fs=14, fill=C.MUTED)
    return g


def _limit(s, x1, x2, base, U, text=f'x = {X}'):
    y = base - X * U
    s.line(x1, y, x2, y, stroke=C.O, sw=2.2, dash='7 5')
    if text:
        s.mono(x2 + 8, y, text, fs=15, fill=C.O, anchor='start', fw=700)


def pick():
    U, w, base = 11, 52, 196
    s = Scene('最重的 9 配最輕的 2 就超過上限，配 3 或 7 只會更高；之後最重的 7 配最輕的 2 沒有超過上限')
    p = sorted(P)
    for x0, title, heavy, tops, ok in ((8, '最輕的坐不下', p[-1], p[:-1], False), (418, '最輕的坐得下', p[-2], p[:1], True)):
        W3 = 270 if not ok else 130
        s.label(x0 + W3 / 2, -2, title, fs=16, fw=700)
        xs = [x0 + W3 / 2 + (k - (len(tops) - 1) / 2) * 90 - 30 for k in range(len(tops))]
        for x in xs:
            _cab(s, x, base, U)
        _limit(s, x0 - 4, x0 + W3 + 4, base, U)  # 虛線在方塊後面，不會穿過數字
        for x, v in zip(xs, tops):
            s.cell(x + 4, base - heavy * U, w, heavy * U, heavy, 'soft', fs=18, rx=4)
            s.cell(x + 4, base - (heavy + v) * U, w, v * U, v, 'ok' if ok else 'bad', fs=16, rx=4)
            assert (heavy + v <= X) == ok
            s.mono(x + 30, base + 18, f'{v}+{heavy}={heavy + v}', fs=15, fw=600, fill=C.G if ok else C.R)
    s.line(382, 0, 382, base + 24, stroke=C.LINE, dash='4 5')
    return s


def swap():
    U, w, base = 13, 68, 176
    heavy, light, y, z = 7, 2, 3, 5
    assert max(y, z) <= heavy and min(y, z) >= light and heavy + light <= X and heavy + y <= X and z + light <= X and z + y <= X
    s = Scene('交換論證：把最輕的小孩換到最重的小孩上面，原本的同伴 y 改與 z 同坐或獨坐，兩個車廂都沒有超過上限')
    H, L, Y, Z = (f'最重 {heavy}', heavy, 'soft'), (f'最輕 {light}', light, 'teal'), (f'y = {y}', y, 'warm'), (f'z = {z}', z, 'black')
    for p, (title, before, after) in enumerate((('兩人各有同伴', [(H, Y), (Z, L)], [(H, L), (Z, Y)]),
                                                ('最重的獨坐', [(H,), (Z, L)], [(H, L), (Z,)]))):
        x0 = 8 + p * 372
        s.label(x0 + 158, 4, title, fs=16, fw=700)
        for q, cabs in enumerate((before, after)):
            x1 = x0 + q * 174
            for k in range(2):
                _cab(s, x1 + k * 74 - 1, base, U, w + 2)
            _limit(s, x1 - 8, x1 + 74 + w + 8, base, U, '')
            for k, blocks in enumerate(cabs):
                x, h = x1 + k * 74, 0
                for text, v, st in blocks:
                    h += v
                    s.cell(x + 2, base - h * U, w - 4, v * U, text, st, fs=15, rx=4)
                assert h <= X
            s.label(x1 + 71, base + 20, ('原本', '交換之後')[q] + '：2 個車廂', fs=14, fw=600, fill=(C.INK3, C.G)[q])
        s.arrow(x0 + 149, base - 60, x0 + 167, base - 60, stroke=C.INK3, sw=2)
        if p:
            s.line(x0 - 28, 0, x0 - 28, base + 28, stroke=C.LINE, dash='4 5')
    return s


def run():
    U, w, base = 14, 48, 206
    n = len(P)
    p = sorted(P)
    s = Scene('範例 x = 10、體重 7 2 3 9：每輪讓剩下最重的小孩坐進新車廂，最輕的坐得下就同坐，共用 3 個車廂')
    qx = lambda k: 14 + k * (w + 12)
    cx = lambda c: 306 + c * 84
    s.line(4, base, qx(n - 1) + w + 10, base, stroke=C.LINE2, sw=2)
    kid = [s.cell(qx(k), base - v * U, w, v * U, v, 'idle', fs=18, rx=4) for k, v in enumerate(P)]
    index = [s.mono(qx(k) + w / 2, base + 14, k, fs=13, fill=C.MUTED, op=0) for k in range(n)]
    cabs = [_cab(s, cx(c), base, U, title=f'車廂 {c + 1}', op=0 if c else 1) for c in range(3)]
    _limit(s, cx(0) - 12, cx(2) + 72, base, U)  # 畫在方塊後面，超過上限時不會穿過數字
    copy = {v: s.cell(0, base - v * U, w, v * U, v, 'soft', fs=18, rx=4).hide() for v in P}
    total = s.mono(0, base - X * U - 34, '', fs=15, fw=700, op=0)
    va = s.var(cx(2) + 80, base - 70, 'ans', 0, w=44, namew=42, style='idle')
    pi = s.pointer(qx(0) + w / 2, base + 26, 'i', color=C.T, fs=15).hide()
    pj = s.pointer(qx(n - 1) + w / 2, base - 9 * U - 7, 'j', up=False, fs=15).hide()
    s.step(f'每個方塊是一個小孩，高度是體重。右邊的車廂最多坐兩人，疊起來不能超過橙色虛線 x = {X}。目標是用最少的車廂。')
    order = sorted(range(n), key=lambda k: P[k])
    for t, k in enumerate(order):
        kid[k].move(qx(t))
    kid = [kid[k] for k in order]
    s.phase(700)
    for t in index:
        t.set(op=1)
    pi.show()
    pj.show()
    s.step('先依體重由小到大排序。`i` 指向剩下最輕的小孩，`j` 指向剩下最重的小孩。')

    def seat(v, src, c, below, style):
        """把第 src 格的小孩放進第 c 個車廂，下面已經有重量 below。"""
        b = copy[v]
        b.style(style).move(qx(src), base - v * U)
        s.phase(30)
        b.show()
        kid[src].style('dim')
        b.move(cx(c) + 6, base - (below + v) * U)

    i, j, ans, seats = 0, n - 1, 0, []
    while i <= j:
        va.set(style='idle')
        total.set(op=0)
        pj.move(qx(j) + w / 2, base - p[j] * U - 7)
        pi.move(qx(i) + w / 2)
        cabs[ans].show()
        for c in range(ans):
            for v in seats[c]:
                copy[v].style('ok')
        s.phase(480)
        seat(p[j], j, ans, 0, 'soft')
        s.phase(560)
        if i < j:
            seat(p[i], i, ans, p[j], 'teal')
            s.phase(560)
            ok = p[i] + p[j] <= X
            total.set(text=f'{p[i]} + {p[j]} = {p[i] + p[j]} {"≤" if ok else ">"} {X}', x=cx(ans) + 30, fill=C.G if ok else C.R, op=1)
            if ok:
                copy[p[i]].style('ok')
                copy[p[j]].style('ok')
                seats.append([p[i], p[j]])
                va.set(ans + 1, 'warm')
                s.step(f'剩下最重的是 {p[j]}，坐進新的車廂。把最輕的 {p[i]} 疊上去，{p[i]} + {p[j]} = {p[i] + p[j]}，沒有超過虛線，兩人同坐，`ans` 變成 {ans + 1}。')
                i += 1
            else:
                copy[p[i]].style('bad')
                s.step(f'最重的 {p[j]} 一定要占用一個車廂。把最輕的 {p[i]} 疊上去，{p[i]} + {p[j]} = {p[i] + p[j]}，超過虛線，坐不下。')
                total.set(op=0)
                copy[p[i]].style('teal').move(qx(i), base - p[i] * U)
                s.phase(520)
                copy[p[i]].hide()
                kid[i].style('idle')
                copy[p[j]].style('ok')
                seats.append([p[j]])
                va.set(ans + 1, 'warm')
                s.step(f'最輕的 {p[i]} 都坐不下，其他小孩更重，也坐不下。所以 {p[j]} 獨坐，`ans` 變成 {ans + 1}。')
        else:
            copy[p[j]].style('ok')
            seats.append([p[j]])
            va.set(ans + 1, 'warm')
            s.step(f'`i` 與 `j` 指向同一格，只剩 {p[j]} 這一個小孩，沒有人可以同坐。{p[j]} 獨坐，`ans` 變成 {ans + 1}。')
        j -= 1
        ans += 1
    assert ans == 3 and sorted(v for c in seats for v in c) == p and all(sum(c) <= X for c in seats)
    pi.hide()
    pj.hide()
    va.set(style='ok')
    s.step('所有小孩都坐進車廂。9 獨坐、7 與 2 同坐、3 獨坐，共 3 個車廂，與範例的輸出相同。')
    return s
