"""2229 Permutation Inversions：依序插入 1 到 n，新的一列是上一列中長度 i 的視窗總和。"""
from itertools import permutations
from math import factorial

from viz import C, Scene

N, K = 4, 3
MOD = 10 ** 9 + 7


def _inv(p):
    return sum(p[a] > p[b] for a in range(len(p)) for b in range(a + 1, len(p)))


def _rows(n, k):
    """與程式相同的滑動視窗，回傳每一輪結束時的 dp。"""
    dp, ndp, out = [1] + [0] * k, [0] * (k + 1), []
    out.append(dp[:])
    for i in range(2, n + 1):
        top, w = min(k, i * (i - 1) // 2), 0
        for j in range(top + 1):
            w = (w + dp[j]) % MOD
            if j >= i:
                w = (w - dp[j - i]) % MOD
            ndp[j] = w
        dp, ndp = ndp, dp
        out.append(dp[:])
    return out


FULL = _rows(5, 10)
assert _rows(N, K)[-1][K] == 6 == FULL[N - 1][K]
for _i in range(1, 6):
    _c = [_inv(p) for p in permutations(range(_i))]
    assert FULL[_i - 1] == [_c.count(j) for j in range(11)]


def insert():
    base = [2, 1, 3]
    s = Scene('把 4 插入 2 1 3 的四個位置。4 的右邊有 t 個數，就多出 t 個逆序對，總數是 1、2、3、4 個')
    s.label(26, 34, '插入之前', fs=16, fw=700, fill=C.INK3, anchor='start')
    b = s.arr(26, 58, base, size=42, gap=6, index=False)
    b.arc(1, 2, 'idle', up=False, h=16)
    s.label(26, 138, '1 個逆序對', fs=15, fill=C.INK3, anchor='start')
    s.line(196, 4, 196, 214, stroke=C.LINE2, sw=1.4)
    for t in range(4):
        x, y = 218 + (t % 2) * 256, 44 + (t // 2) * 118
        p = base[:3 - t] + [4] + base[3 - t:]
        assert _inv(p) == _inv(base) + t
        a = s.arr(x, y, p, size=40, gap=5, index=False)
        k = 3 - t + 1
        a[k].style('on')
        a.arc(p.index(2) + 1, p.index(1) + 1, 'idle', up=False, h=14)
        for q in range(k + 1, 5):
            a.arc(k, q, 'on', h=8 + 9 * (q - k))
        s.label(x + 190, y + 9, f't = {t}', fs=16, fw=700, fill=C.V, anchor='start')
        s.label(x + 190, y + 33, f'1 + {t} = {_inv(p)}', fs=15, fill=C.INK3, anchor='start')
    return s


def shift():
    """n = 4、j = 3：由 dp[3 - t] 加上 t 個新的逆序對。"""
    s = Scene('插入 4 之後恰有 3 個逆序對，來自插入之前有 3、2、1、0 個逆序對的排列，加總 1 + 2 + 2 + 1 = 6')
    dp = FULL[2]
    a = s.arr(86, 30, [dp[j] for j in range(6)], size=56, gap=46, first=0, h=42, name='dp', fs=18)
    for j in (4, 5):
        a[j].style('dim')
    c = s.cell(a.cx(3) - 40, 196, 80, 46, 6, 'ok', fs=20)
    assert sum(dp[3 - t] for t in range(4)) == 6 == FULL[3][3]
    s.mono(c.cx - 56, c.cy, 'ndp[3]', fs=16, fw=700, anchor='end')
    for t in range(4):
        x = a.cx(3 - t)
        a[3 - t].style('soft')
        s.arrow(x, 122, c.cx - 27 + (3 - t) * 18, 190, stroke=C.V, sw=1.8, head=8)
        s.pill(x, 110, f'加 {t} 個', 'pale', fs=15, h=26)
    return s


def slide():
    i, dp = 4, FULL[2]
    s = Scene('i = 4 的一輪：外框是 dp 中長度 4 的視窗，由左往右移動，視窗總和依序是 1、3、5、6、5、3、1')
    lo, hi = -3, 6
    a = s.arr(66, 50, [dp[j] if j >= 0 else 0 for j in range(lo, hi + 1)], size=44, gap=6, first=lo, name='dp', fs=18)
    for j in range(lo, hi + 1):
        a[j].style('plain' if 0 <= j <= 3 else 'dim')
    b = s.arr(66 + 3 * 50, 166, [''] * 7, size=44, gap=6, first=0, name='', fs=18)
    s.mono(66 + 3 * 50 - 14, 188, 'ndp', fs=16, fw=700, anchor='end')
    fr = a.frame(-3, 0)
    a.fit(fr, 1, 0)
    s.mono(626, 151, 'window', fs=15, fw=700, fill=C.INK3)
    w = s.cell(596, 166, 60, 44, 0, 'soft', fs=20)
    inn = s.pill(0, 0, '進入', 'ok', fs=14, h=24)
    out = s.pill(0, 0, '離開', 'bad', fs=14, h=24)
    inn.hide()
    out.hide()
    base = lambda j: a[j].style('plain' if 0 <= j <= 3 else 'dim')
    s.step('i = 4 時，`ndp[j]` 是 `dp[j - 3]` 到 `dp[j]` 共四格的總和。灰色格子的索引小於 0 或超過 3，值都是 0。')
    tot = 0
    for j in range(7):
        for q in range(lo, hi + 1):
            base(q)
        for q in range(7):
            if q < j:
                b[q].style('plain')
        a.fit(fr, j - 3, j)
        add, sub_ = dp[j], dp[j - i] if j >= i else None
        a[j].style('ok')
        inn.move(a.cx(j), 14)
        inn.show()
        if sub_ is not None:
            a[j - i].style('bad')
            out.move(a.cx(j - i), 14)
            out.show()
        s.phase(500)
        old = tot
        tot += add - (sub_ or 0)
        assert tot == FULL[3][j]
        w.style('warm').text(tot)
        b[j].style('warm').text(tot)
        if sub_ is None:
            cap = f'j = {j}：`dp[{j}]` = {add} 進入，`window` = {old} + {add} = {tot}。'
            if j == 3:
                cap += '範例 k = 3，答案就是 `ndp[3]` = 6。'
        else:
            cap = f'j = {j}：`dp[{j}]` = {add} 進入，`dp[{j - i}]` = {sub_} 離開，`window` = {old} + {add} - {sub_} = {tot}。'
        s.step(cap)
    return s


def run():
    s = Scene('i 由 1 到 5 的每一列：1；1 1；1 2 2 1；1 3 5 6 5 3 1；1 4 9 15 20 22 20 15 9 4 1')
    X, Y, u, v = 62, 40, 50, 54
    for j in range(11):
        s.mono(X + j * u + 22, Y - 15, j, fs=13, fill=C.MUTED)
    s.label(X - 30, Y - 15, 'i \\ j', fs=13, fill=C.FAINT)
    cell, tot = {}, {}
    for i in range(1, 6):
        s.mono(X - 24, Y + (i - 1) * v + 20, i, fs=16, fw=700, fill=C.INK3)
        for j in range(11):
            cell[i, j] = s.cell(X + j * u, Y + (i - 1) * v, 44, 40, '', 'idle' if j <= i * (i - 1) // 2 else 'dim', fs=17)
        tot[i] = s.label(X + 11 * u + 6, Y + (i - 1) * v + 20, '', fs=15, fill=C.MUTED, anchor='start')
    fr = s.rect(0, 0, 10, 10, fill='none', stroke=C.V, sw=2.6, rx=8, op=1)
    fr.hide()

    def frame(i, l, r):
        l = max(l, 0)
        fr.set(x=X + l * u - 4, y=Y + (i - 1) * v - 4, width=(r - l) * u + 52, height=48)
        fr.show()

    def fill(i):
        for (a, j), c in cell.items():
            if a < i and j <= a * (a - 1) // 2:
                c.style('plain')
        for j in range(i * (i - 1) // 2 + 1):
            cell[i, j].style('warm').text(FULL[i - 1][j])
        assert sum(FULL[i - 1]) == factorial(i)
        tot[i].set(text=f'共 {factorial(i)} 個')

    fill(1)
    s.step('i = 1：只有一個排列，沒有逆序對，`dp[0]` = 1。灰色格子的 j 超過 i(i-1)/2，不可能出現。')
    show = {2: 1, 3: 2, 4: 3, 5: 6}
    for i in (2, 3, 4, 5):
        fill(i)
        j = show[i]
        l = j - i + 1
        frame(i - 1, l, j)
        cell[i, j].style('on' if i != 4 else 'okfill')
        q = [FULL[i - 2][t] for t in range(max(l, 0), j + 1)]
        assert sum(q) == FULL[i - 1][j]
        ex = ' + '.join(map(str, q)) + f' = {sum(q)}'
        cap = {2: f'i = 2：每一格是上一列長度 2 的視窗總和。外框是 j = 1 的視窗，{ex}。',
               3: f'i = 3：視窗長度變成 3。外框是 j = 2 的視窗，{ex}。',
               4: f'i = 4：外框是 j = 3 的視窗，{ex}，這就是範例 n = 4、k = 3 的答案。',
               5: f'i = 5：再插入 5。外框是 j = 6 的視窗，第 2 到第 6 格加總，{ex}。'}[i]
        s.step(cap)
    return s
