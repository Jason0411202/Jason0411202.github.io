"""3400 Raab Game II：配對是一個排列 σ，平手是不動點，其餘是錯排，再追蹤 σ(i) > i 的個數。"""
from itertools import permutations
from math import comb, factorial

from viz import C, Scene

MOD = 10 ** 9 + 7


def _table(n):
    """與程式相同的遞迴，回傳 der 與每一格的三項。"""
    der, term = [[1]], {}
    for m in range(1, n + 1):
        row = [0] * (m + 1)
        for k in range(1, m):
            term[m, k] = (k * der[m - 1][k], (m - k) * der[m - 1][k - 1], (m - 1) * der[m - 2][k - 1])
            row[k] = sum(term[m, k])
        der.append(row)
    return der, term


DER, TERM = _table(9)
for _m in range(0, 7):
    _c = [0] * (_m + 1)
    for _p in permutations(range(_m)):
        if all(v != i for i, v in enumerate(_p)):
            _c[sum(v > i for i, v in enumerate(_p))] += 1
    assert DER[_m] == _c


def _answer(n, a, b):
    if a + b > n:
        return 0
    return factorial(n) * comb(n, a + b) * DER[a + b][b] % MOD


assert [_answer(*q) for q in ((3, 1, 2), (2, 0, 1), (5, 2, 2), (9, 3, 5), (4, 4, 1))] == [6, 0, 4200, 976757050, 0]

SIG = {1: 2, 2: 5, 3: 3, 4: 1, 5: 4}              # 第 3 筆測資 n = 5、a = 2、b = 2 的一種配對
assert sum(v < i for i, v in SIG.items()) == 2 == sum(v > i for i, v in SIG.items())
ORDER = [4, 1, 5, 3, 2]


def _style(i):
    return 'warm' if SIG[i] < i else 'teal' if SIG[i] > i else 'plain'


def match():
    s = Scene('n = 5、a = 2、b = 2 的一種配對：牌 1 到 5 依序對上 2、5、3、1、4；回合順序 4、1、5、3、2 是同一種配對的一場遊戲')
    s.label(150, 6, '配對 σ', fs=16, fw=700, anchor='middle')
    s.label(560, 6, '其中一場遊戲', fs=16, fw=700, anchor='middle')
    for x0, seq, up, down, h in ((78, [1, 2, 3, 4, 5], 'i', 'σ(i)', 0), (430, ORDER, 'x', 'y', 1)):
        s.label(x0 - 16, 50, '第一名', fs=14, fill=C.INK3, anchor='end')
        s.label(x0 - 16, 106, '第二名', fs=14, fill=C.INK3, anchor='end')
        for q, i in enumerate(seq):
            x = x0 + q * 56
            s.cell(x, 28, 44, 44, i, _style(i), fs=19)
            s.cell(x, 84, 44, 44, SIG[i], _style(i), fs=19)
            s.label(x + 22, 150, '一' if SIG[i] < i else '二' if SIG[i] > i else '平', fs=16, fw=700,
                    fill=C.O if SIG[i] < i else C.T if SIG[i] > i else C.MUTED)
            if h:
                s.label(x + 22, 178, f'第 {q + 1} 回', fs=13, fill=C.MUTED)
        s.label(x0 - 16, 150, '得分', fs=14, fill=C.INK3, anchor='end')
    s.line(366, 0, 366, 184, stroke=C.LINE2, sw=1.4)
    return s


R = 15


def _perm(s, x, y, sig, new=(), size=46, fs=16, names=None, hi=()):
    """把排列畫在一條線上：σ(i) > i 的弧線在上方，σ(i) < i 的在下方，箭頭由 i 指向 σ(i)。"""
    ks = sorted(sig)
    px = {k: x + q * size for q, k in enumerate(ks)}
    for i, j in sig.items():
        if i == j:
            continue
        up = j > i
        d = abs(ks.index(j) - ks.index(i))
        col = C.V if (i, j) in new else C.T if up else C.O
        yy = y - R - 2 if up else y + R + 2
        a, b = (px[i] + 4, px[j] - 4) if up else (px[i] - 4, px[j] + 4)
        s.arrow(a, yy, b, yy, stroke=col, sw=2.6 if (i, j) in new else 2, bend=(18 + 9 * d) * (1 if up else 1), head=7)
    for k in ks:
        st = 'on' if k in hi else 'plain'
        s.circle(px[k], y, R, fill=C.V if k in hi else C.WHITE, stroke=C.V if k in hi else C.INK3, sw=1.6)
        s.mono(px[k], y + 0.5, names[k] if names else k, fs=fs, fw=700, fill=C.WHITE if k in hi else C.INK)
    return px


def fixed():
    s = Scene('拿掉平手的牌 3，其餘 1、2、4、5 依大小重新編號為 1、2、3、4，每條弧線往右或往左的方向都不變')
    new = {q: r + 1 for r, q in enumerate(i for i in SIG if SIG[i] != i)}
    red = {new[i]: new[v] for i, v in SIG.items() if v != i}
    assert red == {1: 2, 2: 4, 3: 1, 4: 3} and sum(v > i for i, v in red.items()) == 2
    s.label(26, 6, '原本的 σ', fs=16, fw=700, anchor='start')
    px = _perm(s, 60, 90, SIG, size=54)
    s.circle(px[3], 90, R, fill=C.PAPER3, stroke=C.LINE2, sw=1.6)
    s.mono(px[3], 90.5, 3, fs=16, fw=700, fill=C.MUTED)
    s.arrow(334, 90, 392, 90, stroke=C.INK3, sw=2.4, head=9)
    s.label(363, 70, '重新編號', fs=14, fill=C.INK3)
    s.label(424, 6, '4 個元素的錯排', fs=16, fw=700, anchor='start')
    _perm(s, 458, 90, red, size=54)
    s.label(168, 172, '上方 2 條、下方 2 條', fs=15, fill=C.INK3)
    s.label(539, 172, '上方 2 條、下方 2 條', fs=15, fill=C.INK3)
    return s


def grow():
    base = {1: 2, 2: 4, 3: 1, 4: 3}
    s = Scene('加入元素 5 的三種方式：插在上方弧線的起點之後，上方條數不變；插在下方弧線的起點之後，多一條；與某個元素互換，多一條')
    ups = lambda q: sum(v > i for i, v in q.items())
    cases = []
    for title, i, b in (('插進上方的弧線', 2, base), ('插進下方的弧線', 4, base)):
        q = dict(b)
        q[5], q[i] = q[i], 5
        cases.append((title, b, q, [(i, b[i])], [(i, 5), (5, b[i])], i))
    b3 = {1: 3, 3: 4, 4: 1}
    q3 = dict(b3)
    q3[2], q3[5] = 5, 2
    cases.append(('與 2 互換', b3, q3, [], [(2, 5), (5, 2)], 2))
    W = 246
    for c, (title, before, after, cut, new, i) in enumerate(cases):
        x = 26 + c * W
        cx = x + 14 + 84
        s.label(cx, 6, title, fs=16, fw=700, fill=C.V)
        px = _perm(s, x + 14 + (18 if c < 2 else 36), 82, before, size=42, new=cut)
        s.arrow(cx, 142, cx, 166, stroke=C.MUTED, sw=2, head=7)
        _perm(s, x + 14, 236, after, size=42, new=new, hi=(5,))
        s.label(cx, 318, f'上方 {ups(before)} 條 → {ups(after)} 條', fs=15, fw=600, fill=C.T)
        if c:
            s.line(x - 14, 0, x - 14, 326, stroke=C.LINE2, sw=1.2)
    return s


def balance():
    right = [v - i for i, v in SIG.items() if v > i]
    left = [i - v for i, v in SIG.items() if v < i]
    assert sum(right) == sum(left) == 4
    s = Scene('每條弧線標上長度：上方往右走 1 + 3 = 4 格，下方往左走 3 + 1 = 4 格，兩邊相等')
    px = _perm(s, 60, 78, SIG, size=62)
    s.circle(px[3], 78, R, fill=C.PAPER3, stroke=C.LINE2, sw=1.6)
    s.mono(px[3], 78.5, 3, fs=16, fw=700, fill=C.MUTED)
    for i, v in SIG.items():
        if v != i:
            d = abs(v - i)
            s.label((px[i] + px[v]) / 2, 78 - 24 - (14 + 10 * d) / 1.35 if v > i else 78 + 24 + (14 + 10 * d) / 1.35, d, fs=16, fw=700,
                    fill=C.T if v > i else C.O)
    s.label(384, 48, f'上方往右：{" + ".join(map(str, right))} = {sum(right)} 格', fs=17, fw=600, fill=C.T, anchor='start')
    s.label(384, 108, f'下方往左：{" + ".join(map(str, sorted(left, reverse=True)))} = {sum(left)} 格', fs=17, fw=600, fill=C.O, anchor='start')
    return s


def run():
    s = Scene('der 表由 m = 0 填到 5，der[4][2] = 2 + 2 + 3 = 7，第 3 筆測資的答案是 120 × 5 × 7 = 4200')
    X, Y, u, v, M = 70, 42, 52, 46, 5
    s.label(X - 36, Y - 16, 'm \\ k', fs=13, fill=C.FAINT)
    s.label(X + 6 * u + 26, Y - 16, '合計', fs=14, fill=C.MUTED)
    cell, tot = {}, {}
    for k in range(M + 1):
        s.mono(X + k * u + 22, Y - 16, k, fs=13, fill=C.MUTED)
    for m in range(M + 1):
        s.mono(X - 24, Y + m * v + 19, m, fs=16, fw=700, fill=C.INK3)
        for k in range(m + 1):
            cell[m, k] = s.cell(X + k * u, Y + m * v, 44, 38, '', 'idle', fs=17)
        tot[m] = s.mono(X + 6 * u + 26, Y + m * v + 19, '', fs=16, fw=700, fill=C.INK3)
    PX = 458
    head = s.label(PX, 48, '', fs=18, fw=700, fill=C.V, anchor='start')
    L = [s.label(PX, 90 + q * 36, '', fs=16, fw=600, fill=col, anchor='start')
         for q, col in enumerate((C.T, C.O, C.V))]
    res = s.label(PX, 204, '', fs=17, fw=700, anchor='start')
    ext = s.label(PX, 246, '', fs=15, fill=C.INK3, anchor='start')

    def plain():
        for (m, k), c in cell.items():
            c.style('idle' if c.done is None else 'plain')

    for c in cell.values():
        c.done = None

    def put(m, k, st='plain'):
        cell[m, k].text(DER[m][k])
        cell[m, k].done = 1
        cell[m, k].style(st)

    def edge(m):
        put(m, 0)
        put(m, m)

    def show(m, k, cap):
        plain()
        a, b, c = TERM[m, k]
        for q, st in (((m - 1, k), 'teal'), ((m - 1, k - 1), 'warm'), ((m - 2, k - 1), 'soft')):
            assert cell[q].done
            cell[q].style(st)
        head.set(text=f'm = {m}、k = {k}', fill=C.V)
        L[0].set(text=f'上方的弧線：{k} × {DER[m - 1][k]} = {a}')
        L[1].set(text=f'下方的弧線：{m - k} × {DER[m - 1][k - 1]} = {b}')
        L[2].set(text=f'互換：{m - 1} × {DER[m - 2][k - 1]} = {c}')
        s.phase(500)
        put(m, k, 'on')
        assert a + b + c == DER[m][k]
        res.set(text=f'{a} + {b} + {c} = {DER[m][k]}')
        if k == m - 1:
            tot[m].set(text=sum(DER[m]))
        s.step(cap)

    put(0, 0)
    edge(1)
    tot[0].set(text=1)
    tot[1].set(text=0)
    head.set(text='初始值')
    res.set(text='der[0][0] = 1')
    ext.set(text='空的排列算一種')
    s.step('`der[0][0]` = 1 代表空的排列。m ≥ 1 時，k = 0 與 k = m 都是 0，不必計算。右側的合計是整列的總和。')
    ext.set(text='')
    edge(2)
    show(2, 1, 'm = 2、k = 1：前兩項的來源都是 0，只有兩個元素互換這一種，`der[2][1]` = 1。')
    edge(3)
    show(3, 1, 'm = 3、k = 1：`der[2][1]` 計數的錯排有 1 條上方弧線，把 3 插進去，上方的條數不變，貢獻 1 × 1 = 1。')
    show(3, 2, 'm = 3、k = 2：同一個錯排有 1 條下方弧線，把 3 插進去，上方變成 2 條，貢獻 1 × 1 = 1。整列合計 2，就是兩種錯排。')
    edge(4)
    show(4, 1, 'm = 4、k = 1：只有第一項有貢獻。`der[3][1]` 計數的錯排有 1 條上方弧線可以插，貢獻 1 × 1 = 1。')
    show(4, 2, 'm = 4、k = 2：三項都有貢獻。上方有 2 條、下方有 2 條可以插，互換有 3 個對象，合計 2 + 2 + 3 = 7。')
    show(4, 3, 'm = 4、k = 3：只有第二項有貢獻。`der[3][2]` 計數的錯排有 1 條下方弧線可以插，貢獻 1 × 1 = 1。整列合計 0 + 1 + 7 + 1 + 0 = 9。')
    plain()
    edge(5)
    for k in range(1, 5):
        put(5, k, 'warm')
    tot[5].set(text=sum(DER[5]))
    assert DER[5] == [0, 1, 21, 21, 1, 0] and sum(DER[5]) == 44 == 4 * (9 + 2)
    head.set(text='m = 5')
    for q in L:
        q.set(text='')
    res.set(text='0, 1, 21, 21, 1, 0')
    ext.set(text='合計 44')
    s.step('m = 5 的一列用相同的方式算出，整列合計 44。')
    plain()
    cell[4, 2].style('okfill')
    assert factorial(5) * comb(5, 1) * DER[4][2] == 4200 == _answer(5, 2, 2)
    head.set(text='n = 5、a = 2、b = 2', fill=C.G)
    L[0].set(text='出牌順序：5! = 120', fill=C.INK3)
    L[1].set(text='選出平手的牌：C(5, 1) = 5', fill=C.INK3)
    L[2].set(text='其餘的錯排：der[4][2] = 7', fill=C.INK3)
    res.set(text='120 × 5 × 7 = 4200')
    ext.set(text='')
    s.step('範例第 3 筆測資：m = a+b = 4、b = 2，查表得到 `der[4][2]` = 7，答案是 120 × 5 × 7 = 4200。')
    return s
