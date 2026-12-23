import random

from viz import *

P = [8, 6, 4, 5, 7, 5]
QS, OUT = [(2, 2), (1, 5, 1), (2, 2)], [5, 4]
N = len(P)


class _MinTree:
    """與 AC 程式的 MinTree 相同，size 不必是 2 的冪次。"""

    def __init__(self, size):
        self.sz, self.t = size, [math.inf] * (2 * size)

    def update(self, k, val):
        k += self.sz
        self.t[k] = val
        k //= 2
        while k >= 1:
            self.t[k] = min(self.t[2 * k], self.t[2 * k + 1])
            k //= 2

    def query(self, l, r):
        l, r, m = l + self.sz, r + self.sz, math.inf
        while l <= r:
            if l % 2 == 1:
                m = min(m, self.t[l])
                l += 1
            if r % 2 == 0:
                m = min(m, self.t[r])
                r -= 1
            l, r = l // 2, r // 2
        return m


def _build(p):
    L, R = _MinTree(len(p) + 1), _MinTree(len(p) + 1)
    for a, v in enumerate(p, 1):
        L.update(a, v - a)
        R.update(a, v + a)
    return L, R


def _brute(p, k):
    return min(v + abs(a - k) for a, v in enumerate(p, 1))


def _check():
    p, out = list(P), []
    L, R = _build(p)
    for q in QS:
        if q[0] == 1:
            p[q[1] - 1] = q[2]
            L.update(q[1], q[2] - q[1])
            R.update(q[1], q[2] + q[1])
        else:
            out.append(min(L.query(1, q[1]) + q[1], R.query(q[1], N) - q[1]))
            assert out[-1] == _brute(p, q[1])
    assert out == OUT
    rnd = random.Random(1)
    for _ in range(200):  # 大小不是 2 的冪次時也正確
        n = rnd.randint(1, 20)
        p = [rnd.randint(1, 30) for _ in range(n)]
        L, R = _build(p)
        assert all(min(L.query(1, k) + k, R.query(k, n) - k) == _brute(p, k) for k in range(1, n + 1))


_check()


def _pa(s, x, y, op, fs=16, fill=C.INK3):
    """右端對齊 x 的式子 p_a - a 或 p_a + a，第一個 a 是下標。回傳群組。"""
    g = s.g(x, y, op=1)
    ch, sub = fs * 0.6, round(fs * 0.7)
    x1 = -3 * ch
    x2 = x1 - fs * 0.35 - sub * 0.6
    g.mono(x1, 0, f'{op} a', fs=fs, fill=fill, anchor='start', fw=600)
    g.mono(x2, fs * 0.28, 'a', fs=sub, fill=fill, anchor='start', fw=600)
    g.mono(x2 - ch, 0, 'p', fs=fs, fill=fill, anchor='start', fw=600)
    return g


def walk():
    s = Scene('人由建築 2 往右走到建築 4：左側的總價每步都加 1，右側的都減 1，抵銷 k 的影響之後，每棟建築的值始終不變')
    X0, W0, GAP, U, BASE = 110, 56, 14, 17, 212
    cx = lambda a: X0 + (a - 1) * (W0 + GAP) + W0 / 2
    s.line(X0 - 10, BASE, cx(N) + W0 / 2 + 10, BASE, stroke=C.LINE2, sw=2)
    s.label(X0 - 18, BASE + 15, '建築', fs=14, fill=C.MUTED, anchor='end')
    low, far, dist, total = {}, {}, {}, {}
    for a, v in enumerate(P, 1):
        low[a] = s.rect(cx(a) - W0 / 2, BASE - v * U, W0, v * U, fill=C.WHITE, stroke=C.LINE2, sw=1.6, rx=3)
        far[a] = s.rect(cx(a) - W0 / 2, BASE - v * U, W0, 0, fill=C.OL, stroke=C.O, sw=1.6, rx=3, op=1)
        dist[a] = s.mono(cx(a), BASE - v * U, '', fs=13, fill=C.O, fw=700)
        total[a] = s.mono(cx(a), BASE - v * U - 13, v, fs=18, fw=700)
        s.mono(cx(a), BASE - v * U / 2, v, fs=16, fill=C.INK3, fw=500)
        s.mono(cx(a), BASE + 15, a, fs=13, fill=C.MUTED)
    ptr = s.pointer(cx(2), BASE + 27, 'k = 2')
    y1, y2 = BASE + 76, BASE + 118
    rows, lab, fin = {}, {}, {}
    for name, y, op, fill in (('L', y1, '-', C.V), ('R', y2, '+', C.T)):
        rows[name] = [None] + [s.cell(cx(a) - W0 / 2, y, W0, 33, '', 'ghost', 17).hide() for a in range(1, N + 1)]
        lab[name] = s.label(X0 - 18, y + 16.5, f'總價 {op} k', fs=15, fill=fill, anchor='end', fw=600).hide()
        fin[name] = _pa(s, X0 - 18, y + 16.5, op, fill=fill).hide()
    cost = lambda a, k: P[a - 1] + abs(a - k)

    def bars(k, sides=True):
        """依人的位置更新距離與總價。"""
        for a in range(1, N + 1):
            d = abs(a - k)
            y = BASE - (P[a - 1] + d) * U
            far[a].set(y=y, height=d * U)
            far[a].show() if d else far[a].hide()
            dist[a].set(text=f'+{d}' if d else '', y=y + d * U / 2)
            total[a].set(text=cost(a, k), y=y - 13)
            if sides:
                low[a].set(fill=C.VL if a < k else C.TL if a > k else C.WHITE, stroke=C.V if a < k else C.T if a > k else C.INK3)
        ptr.move(cx(k))
        ptr.t.set(text=f'k = {k}')

    def fill_row(name, k):
        """寫出一列：左側（含 k）的總價減 k，或右側（含 k）的總價加 k。"""
        lab[name].show()
        for a in range(1, N + 1):
            inside = a <= k if name == 'L' else a >= k
            v = cost(a, k) - k if name == 'L' else cost(a, k) + k
            c = rows[name][a].show()
            c.text(v if inside else '').style(('pale' if name == 'L' else 'teal') if inside else 'ghost')
            if inside:
                assert v == (P[a - 1] - a if name == 'L' else P[a - 1] + a)

    bars(2, False)
    best = min(range(1, N + 1), key=lambda a: cost(a, 2))
    assert (best, cost(best, 2)) == (3, 5)
    total[3].set(fill=C.G)
    s.step('每根柱子是一棟建築：下段是披薩價格，橙色是它與人的距離，柱頂的數字是兩者相加的總價。人在建築 k = 2，最低總價是建築 3 的 4 + 1 = 5。')
    total[3].set(fill=C.INK)
    assert all(cost(a, 3) - cost(a, 2) == (1 if a < 3 else -1) for a in range(1, N + 1))
    bars(3)
    s.step('人往右走到白色的建築 3。左側的紫色柱子都遠了 1，總價加 1；右側的青色柱子都近了 1，總價減 1。k 一改變，每棟建築的總價全部跟著改變。')
    fill_row('L', 3)
    s.step('k 加 1 時，左側的總價也加 1，因此減去 k 就能抵銷。把左側（含建築 3）的總價減去 k = 3，寫在第一列：10 - 3 = 7、7 - 3 = 4、4 - 3 = 1。')
    fill_row('R', 3)
    assert cost(6, 3) == 8
    s.step('k 加 1 時，右側的總價減 1，因此改成加上 k 來抵銷。把右側（含建築 3）的總價加上 k = 3，寫在第二列，例如建築 6 是 8 + 3 = 11。')
    assert all(cost(a, 4) != cost(a, 3) for a in range(1, N + 1))
    bars(4)
    s.phase(900)
    fill_row('L', 4)
    fill_row('R', 4)
    s.step('再往右走到建築 4：柱頂的總價又全部改變，兩列原有的數字卻都不變。差別只有建築 3 離開第二列，建築 4 加入第一列。')
    for a in range(1, N + 1):
        if a > 4:
            rows['L'][a].text(P[a - 1] - a).style('dim')
        if a < 4:
            rows['R'][a].text(P[a - 1] + a).style('dim')
    for name in 'LR':
        lab[name].hide()
        fin[name].show()
    s.step('兩列的數字只與建築本身有關：第一列是 p_a - a，例如 8 - 1 = 7；第二列是 p_a + a，例如 7 + 5 = 12。兩列都能事先算好，灰色是這次查詢用不到的格子。')
    mL, mR = min(P[a - 1] - a for a in range(1, 5)), min(P[a - 1] + a for a in range(4, N + 1))
    ans = min(mL + 4, mR - 4)
    assert (mL, mR, ans) == (1, 9, 5) and ans == min(cost(a, 4) for a in range(1, N + 1))
    for a in range(1, N + 1):
        if a <= 4 and P[a - 1] - a == mL:
            rows['L'][a].style('on')
        if a >= 4 and P[a - 1] + a == mR:
            rows['R'][a].style('tealfill')
    s.phase(700)
    for a in range(1, N + 1):
        if cost(a, 4) == ans:
            total[a].set(fill=C.G)
    s.step(f'以 k = 4 驗算：第一列紫色部分的最小值 {mL} 加 4 得到 {mL + 4}，第二列青色部分的最小值 {mR} 減 4 得到 {mR - 4}。兩者取較小的 {ans}，就是柱頂的最小值，也就是最低總價。')
    return s


def run():
    p = list(P)
    L, R = _build(p)
    s = Scene('範例的三筆查詢：左側取 p 減 a 的最小值加 k，右側取 p 加 a 的最小值減 k，較小者就是最低總價，依序輸出 5 與 4')
    x0, size, gap = 128, 52, 8
    a0 = s.arr(x0, 0, p, size=size, gap=gap, h=36, fs=18, style='plain')
    a1 = s.arr(x0, 76, [v - a for a, v in enumerate(p, 1)], size=size, gap=gap, h=36, fs=18, style='plain', index=False)
    a2 = s.arr(x0, 134, [v + a for a, v in enumerate(p, 1)], size=size, gap=gap, h=36, fs=18, style='plain', index=False)
    s.label(x0 - 16, a0[1].cy, '披薩價格', fs=15, fill=C.INK3, anchor='end')
    s.label(x0 - 16, 48, '建築', fs=14, fill=C.MUTED, anchor='end')
    for arr, name, op in ((a1, 'treeL', '-'), (a2, 'treeR', '+')):
        s.mono(x0 - 16, arr[1].cy - 10, name, fs=15, fill=C.INK3, anchor='end', fw=600)
        _pa(s, x0 - 16, arr[1].cy + 9, op, fs=15, fill=C.MUTED)
    who = s.pointer(a0.cx(2), -6, 'k = 2', up=False).hide()
    fl = a1.frame(1, 2, color=C.V).hide()
    fr = a2.frame(2, 6, color=C.T).hide()
    bw = (6 * (size + gap) - gap - 12) / 2
    bl = s.cell(x0, 196, bw, 32, '', 'pale', 15).hide()
    br = s.cell(x0 + bw + 12, 196, bw, 32, '', 'teal', 15).hide()
    px = a0.cx(6) + size / 2 + 32
    s.label(px + 40, -20, '查詢', fs=13, fill=C.MUTED)
    s.label(px + 104, -20, '輸出', fs=13, fill=C.MUTED)
    rows = []
    for i, q in enumerate(QS):
        c = s.cell(px, -4 + i * 40, 80, 32, ' '.join(map(str, q)), 'dim', 15)
        rows.append((c, s.mono(px + 104, 12 + i * 40, '', fs=17, fw=700, fill=C.G)))
    s.step('上排是 6 棟建築的披薩價格，下方是兩棵線段樹存放的 p_a - a 與 p_a + a，同一行屬於同一棟建築。畫面右方是三筆查詢：`2 k` 求最低總價，`1 k x` 把建築 k 的披薩價格改成 x。')

    def clear():
        for arr in (a0, a1, a2):
            arr.style(1, N, 'plain')

    def left(k):
        """左側的最低總價。"""
        m = L.query(1, k)
        at = next(a for a in range(1, k + 1) if p[a - 1] - a == m)
        a1.style(1, k, 'pale')
        a1.fit(fl, 1, k)
        s.phase(420)
        a1[at].style('on')
        bl.text(f'左側：{m} + {k} = {m + k}').style('pale').show()
        return m, at

    def right(k):
        """右側的最低總價。"""
        m = R.query(k, N)
        at = next(a for a in range(k, N + 1) if p[a - 1] + a == m)
        a2.style(k, N, 'teal')
        a2.fit(fr, k, N)
        s.phase(420)
        a2[at].style('tealfill')
        br.text(f'右側：{m} - {k} = {m - k}').style('teal').show()
        return m, at

    # 第一筆查詢
    k = 2
    rows[0][0].style('on')
    who.show()
    m1, _ = left(k)
    assert m1 == 4
    s.step(f'`2 2`：人在建築 k = {k}。左側是紫框標示的 [1, {k}]，`treeL` 在這一段的最小值是 {m1}，加上 k 得到左側的最低總價 {m1} + {k} = {m1 + k}。')
    m2, at = right(k)
    assert m2 == 7 and at == 3
    s.step(f'右側是青框標示的 [{k}, {N}]，`treeR` 在這一段的最小值是 {m2}，減去 k 得到右側的最低總價 {m2} - {k} = {m2 - k}。')
    ans = min(m1 + k, m2 - k)
    assert ans == OUT[0] == p[at - 1] + abs(at - k)
    br.style('ok')
    bl.style('dim')
    a0[at].style('ok')
    rows[0][1].set(text=ans)
    s.step(f'兩側的最低總價是 {m1 + k} 與 {m2 - k}，輸出較小的 {ans}。它來自建築 {at}：披薩價格 {p[at - 1]}，加上距離 {abs(at - k)}。')
    # 修改
    _, j, x = QS[1]
    clear()
    fl.hide()
    fr.hide()
    bl.hide()
    br.hide()
    who.hide()
    rows[0][0].style('pale')
    rows[1][0].style('on')
    a0[j].style('bad')
    a1[j].style('bad')
    a2[j].style('bad')
    s.phase(620)
    old = p[j - 1]
    p[j - 1] = x
    L.update(j, x - j)
    R.update(j, x + j)
    a0[j].text(x).style('warm')
    a1[j].text(x - j).style('warm')
    a2[j].text(x + j).style('warm')
    s.step(f'`1 5 1`：建築 {j} 的披薩價格由 {old} 改成 {x}。兩棵樹的第 {j} 個位置都要更新，分別變成 {x} - {j} = {x - j} 與 {x} + {j} = {x + j}，以橙色標示。')
    # 第二筆查詢
    clear()
    rows[1][0].style('pale')
    rows[2][0].style('on')
    who.show()
    m1, _ = left(k)
    assert m1 == 4 and min(v - a for a, v in enumerate(p, 1)) == x - j
    s.step(f'再次查詢 `2 2`。`treeL` 整列最小的是 {x - j}，但建築 {j} 在人的右側，不在紫框 [1, {k}] 內，不能取用。左側的最低總價仍是 {m1} + {k} = {m1 + k}。')
    m2, at = right(k)
    ans = min(m1 + k, m2 - k)
    assert (m2, at, ans) == (6, 5, OUT[1]) and ans == p[at - 1] + abs(at - k)
    s.phase(520)
    br.style('ok')
    bl.style('dim')
    a0[at].style('ok')
    rows[2][1].set(text=ans)
    s.step(f'`treeR` 在 [{k}, {N}] 的最小值變成 {m2}，減去 k 得到 {m2 - k}，比左側的最低總價 {m1 + k} 小，輸出 {ans}。它來自建築 {at}：披薩價格 {p[at - 1]}，加上距離 {abs(at - k)}。')
    return s
