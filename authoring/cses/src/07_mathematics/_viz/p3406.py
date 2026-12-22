from viz import *

TESTS = [1, 2, 3, 42, 1337]
OUT = [1, 2, 1, 2, 3]
SPLIT = [(1,), (1, 1), (3,), (21, 21), (1326, 10, 1)]


def _T(k):
    return k * (k + 1) // 2


def _is_tri(x):
    s = math.isqrt(8 * x + 1)
    return s * s == 8 * x + 1


def _factor(m):
    out, p = [], 2
    while p * p <= m:
        while m % p == 0:
            out.append(p)
            m //= p
        p += 1
    return out + ([m] if m > 1 else [])


def _two_squares(m):
    f = _factor(m)
    return all(p % 4 != 3 or f.count(p) % 2 == 0 for p in f)


def _least(n):
    """由定義直接搜尋最少個數，用來核對。"""
    tri = [_T(k) for k in range(1, math.isqrt(2 * n) + 2) if _T(k) <= n]
    s = set(tri)
    if n in s:
        return 1
    if any(n - t in s for t in tri):
        return 2
    return 3


assert [_least(n) for n in TESTS] == OUT
assert all(_least(n) == (1 if _is_tri(n) else 2 if _two_squares(4 * n + 1) else 3) for n in range(1, 400))
assert all(sum(q) == n and len(q) == a and all(_is_tri(v) for v in q) for q, n, a in zip(SPLIT, TESTS, OUT))


def _dots(p, cx, base, k, gap=16, r=5.5, fill=C.V):
    """k 列的三角形點陣，最下面一列在 base。"""
    for i in range(k):
        for j in range(i + 1):
            p.circle(cx + (j - i / 2) * gap, base - (k - 1 - i) * gap * 0.92, r, fill=fill, stroke='none', sw=0)


def terms():
    s = Scene('把 10、12、14 各寫成三個三角形數的和，允許 0：10 是 10 加兩個 0，12 是 6 加 6 加 0，14 是 10 加 3 加 1，去掉 0 之後分別剩下 1、2、3 個')
    w, h = 122, 92
    for i, ks in enumerate(((4, 0, 0), (3, 3, 0), (4, 2, 1))):
        y = 34 + i * (h + 16)
        n = sum(_T(k) for k in ks)
        cnt = sum(k > 0 for k in ks)
        assert n == (10, 12, 14)[i] and cnt == _least(n) == i + 1
        s.mono(20, y + h / 2, f'{n} =', fs=20, anchor='start', fw=700)
        for j, k in enumerate(ks):
            x = 92 + j * (w + 34)
            if k:
                s.rect(x, y, w, h, fill=C.VL, stroke=C.VM, sw=1.4, rx=8)
                _dots(s, x + w / 2, y + h - 34, k)
                s.mono(x + w / 2, y + h - 14, f'T{sub(k)} = {_T(k)}', fs=15, fw=600)
            else:
                s.rect(x, y, w, h, fill=C.PAPER2, stroke=C.PAPER3, sw=1.4, rx=8)
                s.mono(x + w / 2, y + h / 2, f'T{sub(0)} = 0', fs=15, fill=C.MUTED)
            if j < 2:
                s.mono(x + w + 17, y + h / 2, '+', fs=20, fw=600)
        s.label(92 + 3 * w + 2 * 34 + 26, y + h / 2, f'答案 {cnt}', fs=18, fill=C.G, fw=700, anchor='start')
    s.label(92 + 1.5 * w + 34, 10, '固定三項，不足的用 0 補', fs=15, fill=C.MUTED)
    return s


def match():
    n = 42
    s = Scene('42 的兩種拆法對應到數線上的兩個奇數：6 加 36 對應 7 與 17，中點 12、距離 5；21 加 21 對應兩個 13，中點 13、距離 0，兩者的平方和都是 169')
    x0, u = 214, 17
    X = lambda v: x0 + v * u
    s.label(82, 8, '兩個三角形數', fs=15, fill=C.V, fw=700)
    s.label(X(9), 8, '兩個奇數與它們的中點', fs=15, fw=700)
    s.label(622, 8, '兩個平方數', fs=15, fill=C.G, fw=700)
    for (a, b), y in (((3, 8), 92), ((6, 6), 226)):
        U, V = a + b + 1, b - a
        p, q = 2 * a + 1, 2 * b + 1
        assert _T(a) + _T(b) == n and p == U - V and q == U + V
        assert U * U + V * V == 4 * n + 1 == 169 and p * p + q * q == 8 * n + 2 == 338
        s.mono(82, y - 14, f'{_T(a)} + {_T(b)} = {n}', fs=18, fw=700)
        s.mono(82, y + 14, f'a = {a}, b = {b}', fs=15, fill=C.V, fw=600)
        s.line(X(0), y, X(18), y, stroke=C.LINE2, sw=2)
        for v in range(0, 19):
            s.line(X(v), y - 4, X(v), y + 4, stroke=C.LINE2, sw=1.4)
        if a != b:
            for v, t in ((p, '2a + 1'), (q, '2b + 1')):
                s.circle(X(v), y, 7, fill=C.V, stroke='none', sw=0)
                s.mono(X(v), y + 22, v, fs=17, fw=700, fill=C.V)
                s.mono(X(v), y + 42, t, fs=14, fill=C.V)
            s.brace(X(p) + 2, X(U) - 3, y - 14, f'v = {V}', down=False, color=C.O, fs=15, mono=True, fw=700)
            s.brace(X(U) + 3, X(q) - 2, y - 14, f'v = {V}', down=False, color=C.O, fs=15, mono=True, fw=700)
            s.circle(X(U), y, 6, fill=C.PAPER, stroke=C.G, sw=3)
            s.mono(X(U), y + 22, U, fs=17, fw=700, fill=C.G)
            s.mono(X(U), y + 42, 'u', fs=14, fill=C.G, fw=600)
        else:
            s.circle(X(U), y, 9, fill=C.V, stroke=C.G, sw=3)
            s.mono(X(U), y + 24, U, fs=17, fw=700, fill=C.V)
            s.mono(X(U), y + 44, '2a + 1 = 2b + 1', fs=14, fill=C.V)
            s.mono(X(U), y - 24, f'u = {U}, v = {V}', fs=15, fill=C.G, fw=700)
        s.mono(622, y - 14, f'{U}{sup(2)} + {V}{sup(2)}', fs=18, fw=700)
        s.mono(622, y + 14, f'{U * U} + {V * V} = 169', fs=15, fill=C.G, fw=600)
    s.line(20, 160, 700, 160, stroke=C.PAPER3, sw=1.4)
    return s


def divide():
    m0 = 585
    n = (m0 - 1) // 4
    s = Scene('自訂的例子 585 依序試除：除掉兩個 3 剩下 65，除掉一個 5 剩下 13，下一個質數 7 的平方 49 大於 13，停止試除，剩下的 13 是質數')
    assert 4 * n + 1 == m0 and _factor(m0) == [3, 3, 5, 13] and _two_squares(m0)
    assert 24 * 24 + 3 * 3 == m0 and _T(10) + _T(13) == n == 146
    y = 34
    xs = (20, 262, 470)
    for x, v, st in zip(xs, (585, 65, 13), ('plain', 'plain', 'ok')):
        s.cell(x, y, 84, 50, v, st, 22, 8)
    s.label(62, 10, '4n + 1', fs=15, fill=C.MUTED, mono=True)
    s.label(512, 10, '剩下的 m', fs=15, fill=C.G, fw=600)
    for x1, x2, t in ((104, 262, '除以 3 兩次'), (346, 470, '除以 5 一次')):
        s.arrow(x1 + 8, y + 25, x2 - 8, y + 25, stroke=C.INK3, sw=2)
        s.label((x1 + x2) / 2, y + 9, t, fs=14, fill=C.INK3)
    y2 = 112
    for i, x in enumerate((145, 183)):
        s.cell(x, y2, 34, 34, 3, 'warm', 18)
    s.brace(145, 217, y2 + 40, '成對', color=C.G, fs=15, fw=700)
    s.label(181, y2 + 86, '3 除以 4 餘 3', fs=14, fill=C.O, fw=600)
    s.label(181, y2 + 108, '次方必須是偶數', fs=14, fill=C.O)
    s.cell(391, y2, 34, 34, 5, 'plain', 18)
    s.label(408, y2 + 86, '5 除以 4 餘 1', fs=14, fill=C.INK3, fw=600)
    s.label(408, y2 + 108, '次方沒有限制', fs=14, fill=C.INK3)
    s.mono(622, y + 14, f'7{sup(2)} = 49 > 13', fs=16, fw=700)
    s.label(622, y + 38, '停止試除', fs=14, fill=C.INK3)
    s.cell(595, y2, 54, 34, 13, 'plain', 18)
    s.label(622, y2 + 62, '13 是質數', fs=14, fill=C.G, fw=600)
    s.label(622, y2 + 86, '13 除以 4 餘 1', fs=14, fill=C.INK3, fw=600)
    s.label(622, y2 + 108, '次方沒有限制', fs=14, fill=C.INK3)
    return s


def run():
    s = Scene('範例的五筆測資依序做兩項檢查：1 與 3 的 8n+1 是完全平方數，答案是 1；2 與 42 的 4n+1 是兩平方和，答案是 2；1337 兩項都不成立，答案是 3')
    w, gap = 112, 8
    x0 = 74
    s.mono(x0 - 16, 34, 'n', fs=17, fill=C.MUTED, anchor='end', fw=600)
    s.label(x0 - 16, 80, '答案', fs=15, fill=C.MUTED, anchor='end')
    ns = s.cells(x0, 14, TESTS, size=w, gap=gap, h=40, fs=19)
    res = s.cells(x0, 60, ['?'] * 5, size=w, gap=gap, h=40, fs=19, style='ghost')
    how = [s.mono(c.cx, 116, '', fs=14, fill=C.MUTED) for c in res]
    s.label(x0 - 16, 116, '拆法', fs=14, fill=C.MUTED, anchor='end')
    Y, H = 142, 190
    P = []
    for x, t in ((12, '第一項檢查'), (352, '第二項檢查')):
        r = s.rect(x, Y, 328, H, fill=C.PAPER, stroke=C.LINE2, sw=1.6, rx=10)
        a = s.label(x + 16, Y + 22, t, fs=15, fw=700, anchor='start')
        b = s.label(x + 104, Y + 22, '8n + 1 是完全平方數？' if x < 100 else '4n + 1 是兩平方和？', fs=15, fill=C.INK3, anchor='start')
        P.append((r, a, b))
    s.cell(368, Y + H - 28, 16, 16, '', 'warm', 12, 4)
    s.label(392, Y + H - 20, '除以 4 餘 3 的質因數，必須成對', fs=14, fill=C.MUTED, anchor='start')

    def focus(k):
        for i, (r, a, b) in enumerate(P):
            r.set(stroke=C.V if i == k else C.LINE2, sw=2.4 if i == k else 1.6)

    g0 = s.g(0, 0)
    for x, yes, no in ((28, '答案 1', '做第二項檢查'), (368, '答案 2', '答案 3')):
        for k, (t, v, col) in enumerate((('成立', yes, C.G), ('不成立', no, C.R))):
            yy = Y + 66 + k * 38
            g0.label(x + 52, yy, t, fs=16, fill=col, anchor='end', fw=600)
            g0.arrow(x + 64, yy, x + 110, yy, stroke=col, sw=2)
            g0.label(x + 122, yy, v, fs=16, anchor='start', fw=700)
    s.step('上方是五筆測資。第一項檢查成立時答案是 1；不成立時做第二項檢查，成立時答案是 2；兩項都不成立時答案是 3。')
    old = [g0]
    for i, n in enumerate(TESTS):
        for g in old:
            g.hide()
        old = []
        for c in ns:
            if c.st == 'on':
                c.style('dim')
        ns[i].style('on')
        focus(0)
        # 第一項：8n + 1 落在哪兩個平方數之間
        m = 8 * n + 1
        k = math.isqrt(m)
        g = s.g(0, 0, op=0)
        old.append(g)
        g.mono(176, Y + 56, f'8 × {n} + 1 = {m}', fs=17, fw=700)
        a, b, y = 60, 292, Y + 118
        g.line(a, y, b, y, stroke=C.LINE2, sw=2)
        for x, q in ((a, k), (b, k + 1)):
            g.line(x, y - 7, x, y + 7, stroke=C.INK3, sw=2)
            g.mono(x, y + 22, f'{q}{sup(2)}', fs=16, fw=600)
            g.mono(x, y + 42, q * q, fs=14, fill=C.MUTED)
        hit = k * k == m
        x = a + (m - k * k) / (2 * k + 1) * (b - a)
        col = C.G if hit else C.R
        g.circle(x, y, 7, fill=col, stroke='none', sw=0)
        g.mono(x, y - 20, m, fs=16, fill=col, fw=700)
        s.phase(420)
        g.show()
        if hit:
            assert OUT[i] == 1
            s.phase(700)
            g.mark(318, Y + 24, True, 11)
            res[i].text(1).style('okfill')
            how[i].set(text=' + '.join(map(str, SPLIT[i])))
            tail = '，不必做第二項檢查' if i == 0 else ''
            s.step(f'n = {n}：8n + 1 = {m} 恰好等於 {k}²，是完全平方數，所以 {n} 本身就是三角形數。答案是 1{tail}。')
            res[i].style('ok')
            continue
        s.phase(700)
        g.mark(318, Y + 24, False, 11)
        s.step(f'n = {n}：8n + 1 = {m} 介於 {k}² = {k * k} 與 {k + 1}² = {(k + 1) ** 2} 之間，不是完全平方數，所以 {n} 不是三角形數，接著做第二項檢查。')
        focus(1)
        m = 4 * n + 1
        f = _factor(m)
        g = s.g(0, 0, op=0)
        old.append(g)
        g.mono(516, Y + 56, f'4 × {n} + 1 = {m}', fs=17, fw=700)
        ok = _two_squares(m)
        s.phase(420)
        g.show()
        s.phase(600)
        ws = [46 if v < 100 else 66 for v in f]
        x = 516 - (sum(ws) + 26 * (len(f) - 1)) / 2
        cells = []
        for q, (v, ww) in enumerate(zip(f, ws)):
            st = 'plain' if v % 4 != 3 else 'warm'
            if not ok and q > 0:
                st = 'dim'
            cells.append(g.cell(x, Y + 80, ww, 40, v, st, 18))
            x += ww
            if q < len(f) - 1:
                g.mono(x + 13, Y + 100, '×', fs=17)
            x += 26
        s.phase(700)
        c0, c1 = cells[0], cells[-1]
        if ok:
            assert OUT[i] == 2 and len(f) == 2 and f[0] == f[1]
            if f[0] % 4 == 3:
                g.brace(c0.x, c1.x + c1.w, Y + 126, '兩個，成對', color=C.G, fs=14, fw=600)
                why = f'{f[0]} 除以 4 餘 3，但是有兩個，次方是偶數'
            else:
                g.label(516, Y + 138, f'{f[0]} 除以 4 餘 1，沒有限制', fs=14, fill=C.G, fw=600)
                why = f'{f[0]} 除以 4 餘 1，次方沒有限制'
            g.mark(658, Y + 24, True, 11)
            res[i].text(2).style('okfill')
            how[i].set(text=' + '.join(map(str, SPLIT[i])))
            s.step(f'4n + 1 = {m} = {f[0]} × {f[1]}。{why}，所以 {m} 是兩平方和，{n} 是兩個三角形數的和，答案是 2。')
            res[i].style('ok')
        else:
            assert OUT[i] == 3 and f == [3, 1783]
            c0.style('badfill')
            g.label(516, Y + 138, '3 只有一個，沒有成對', fs=14, fill=C.R, fw=600)
            g.mark(658, Y + 24, False, 11)
            s.step(f'4n + 1 = {m} = 3 × 1783。3 除以 4 餘 3，而且只有一個，次方是奇數，所以 {m} 不是兩平方和。程式在這時就停止，不必分解 1783。')
            focus(2)
            res[i].text(3).style('okfill')
            how[i].set(text=' + '.join(map(str, SPLIT[i])))
            ns[i].style('dim')
            for c in res[:-1]:
                c.style('ok')
            s.step('兩項檢查都不成立，答案是 3，例如 1326 + 10 + 1。五筆答案依序是 1、2、1、2、3，與範例的輸出相同。')
    return s
