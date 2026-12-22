from viz import *

N = 8
DP = {i: 0 for i in range(-5, 0)}
DP[0] = 1
for _i in range(1, N + 1):
    DP[_i] = sum(DP[_i - j] for j in range(1, 7))
M = [[1] * 6] + [[int(j == i - 1) for j in range(6)] for i in range(1, 6)]


def _mul(P, Q):
    return [[sum(P[i][l] * Q[l][j] for l in range(len(Q))) for j in range(len(Q[0]))] for i in range(len(P))]


def _vec(i):
    """v_i：dp[i] 到 dp[i - 5]，由上而下。"""
    return [[DP[i - k]] for k in range(6)]


def _mid(t):
    return (t.x + t.right) / 2


def last():
    s = Scene('總和 8 依最後一次擲出的點數分成六類：最後擲出 1 到 6 時，前面的總和依序是 7 到 2，方法數 63、32、16、8、4、2 相加得到 125')
    U, x0, y0, h, g = 42, 112, 44, 34, 8
    s.label(x0 + 3.5 * U, 24, '前面的點數總和', fs=15, fill=C.V, fw=600)
    s.label(x0 + 7.5 * U, 24, '最後一次', fs=15, fill=C.O, fw=600)
    s.label(x0 + 8 * U + 96, 24, '前面的方法數', fs=15, fill=C.INK3, fw=600)
    tot = 0
    for j in range(1, 7):
        y = y0 + (j - 1) * (h + g)
        k = N - j
        s.label(x0 - 16, y + h / 2, f'最後擲出 {j}', fs=15, fill=C.INK3, anchor='end')
        s.cell(x0, y, k * U, h, k, 'soft', 18, 4)
        s.cell(x0 + k * U, y, j * U, h, j, 'warm', 18, 4)
        s.mono(x0 + 8 * U + 30, y + h / 2, f'dp[{k}] = {DP[k]}', fs=17, anchor='start', fw=600, fill=C.INK3)
        tot += DP[k]
    assert tot == DP[N] == 125
    y = y0 + 6 * (h + g)
    s.line(x0 + 8 * U + 26, y, x0 + 8 * U + 166, y, stroke=C.LINE2, sw=1.6)
    s.mono(x0 + 8 * U + 30, y + 22, f'dp[{N}] = {tot}', fs=17, anchor='start', fw=700, fill=C.G)
    s.brace(x0, x0 + 8 * U, y - 2, '每一條的總長都是 8', fs=14, color=C.MUTED)
    return s


def run():
    s = Scene('六格的視窗沿著 dp 由左往右移，每次把框內六格相加寫進右邊的下一格，依序得到 1、2、4、8、16、32、63、125')
    size, gap = 42, 5
    a = s.arr(40, 40, [DP[i] if i <= 0 else '' for i in range(-5, N + 1)], size=size, gap=gap, first=-5, fs=18, name='dp')
    for i in range(-5, 0):
        a[i].style('dim')
    for i in range(1, N + 1):
        a[i].style('ghost')
    a.index[N + 5].set(fill=C.G)
    a.index[N + 5].a['font-weight'] = 700
    fr = a.frame(-5, 0, pad=4)
    fr.hide()
    die = s.g(0, 0, op=0)   # 每一格對應的最後一次點數，跟著紫框移動
    for k in range(6):
        die.mono(a.cx(k - 5), 18, 6 - k, fs=15, fill=C.O, fw=700)
    form = s.mono(40, 134, '', fs=18, anchor='start', fw=600, fill=C.INK3)
    s.step('每一格是擲出這個總和的方法數。總和 0 只有一種方法，就是一次都不擲。總和不會是負數，所以灰色的格子都是 0。要求的是 `dp[8]`。')
    for i in range(1, N + 1):
        a.fit(fr, i - 6, i - 1)
        die.move((i - 1) * (size + gap)).show()
        if i > 1:
            a[i - 7].style('dim')
            a[i - 1].style('idle')
        for k in range(i - 6, i):
            a[k].style('pale' if DP[k] else 'dim')
        form.set(text='')
        s.phase(520)
        w = [DP[k] for k in range(i - 6, i)]
        assert sum(w) == DP[i]
        form.set(text=' + '.join(map(str, w)) + f' = {DP[i]}')
        a[i].text(DP[i]).style('okfill' if i == N else 'warm')
        if i == 1:
            s.step('橙色是要填的一格，紫框是橙色左邊的六格。框上方的數字是最後一次擲出的點數，把六類的方法數相加，得到 `dp[1]` = 1。')
        elif i == N:
            form.set(fill=C.G)
            s.step(f'紫框往右移一格，六格相加得到 `dp[8]` = {DP[i]}，與範例的輸出相同。')
        elif i == 6:
            s.step(f'紫框往右移一格，六格相加得到 `dp[6]` = {DP[i]}。紫框內第一次沒有灰色的 0。')
        else:
            s.step(f'紫框往右移一格，六格相加得到 `dp[{i}]` = {DP[i]}。')
    assert DP[N] == 125
    return s


def matrix():
    i = N - 1
    a, b = _vec(i), _vec(i + 1)
    assert _mul(M, a) == b and [r[0] for r in b] == [125, 63, 32, 16, 8, 4]
    s = Scene('6 乘 6 的矩陣乘上 dp[7] 到 dp[2] 組成的行向量：第一列六個 1 把六格相加得到 125，其餘每列只有一個 1，把舊的一格照抄到下一格')
    h, g, y = 34, 5, 20
    t = s.table(20, y, M, w=34, h=h, gap=g, bracket=True, fs=17)
    for c in range(1, 7):
        t[1, c].style('warm')
    for r in range(2, 7):
        for c in range(1, 7):
            t[r, c].style('soft' if M[r - 1][c - 1] else 'plain')
            if not M[r - 1][c - 1]:
                t[r, c].t.set(fill=C.FAINT)
    xa = t.right + 84
    ta = s.table(xa, y, a, w=54, h=h, gap=g, bracket=True, fs=17, style='soft')
    ta[6, 1].style('dim')
    tb = s.table(ta.right + 116, y, b, w=54, h=h, gap=g, bracket=True, fs=17, style='soft')
    tb[1, 1].style('warm')
    for r in range(1, 7):
        s.mono(ta.x - 22, ta[r, 1].cy, f'dp[{i + 1 - r}]', fs=14, anchor='end', fill=C.MUTED)
        s.mono(tb.right + 16, tb[r, 1].cy, f'dp[{i + 2 - r}]', fs=14, anchor='start', fill=C.MUTED)
    s.rect(ta.x - 13, ta.y - 9, ta.right - ta.x + 26, ta.bottom - ta.y + 18, fill='none', stroke=C.O, sw=2.2, rx=9)
    x1, x2 = ta.right + 14, tb.x - 12
    s.arrow(x1, tb[1, 1].cy - 8, x2, tb[1, 1].cy - 8, stroke=C.O, sw=2.4)
    for r in range(1, 6):
        s.arrow(x1 + 4, ta[r, 1].cy + (6 if r == 1 else 0), x2, tb[r + 1, 1].cy, stroke=C.V, sw=1.8)
    yb = t.bottom + 30
    for x, v in ((_mid(t), 'M'), ((t.right + ta.x) / 2 - 4, '×'), (_mid(ta), f'v{sub(i)}'), ((ta.right + tb.x) / 2, '='), (_mid(tb), f'v{sub(i + 1)}')):
        s.mono(x, yb, v, fs=17, fw=700)
    s.legend(30, yb + 36, [('warm', '第一列六個 1：橙框內六格全部相加，63 + 32 + 16 + 8 + 4 + 2 = 125')], fs=15)
    s.legend(30, yb + 62, [('soft', '其餘每列只有一個 1：照抄舊的一格，位置往下移一格')], fs=15)
    return s


def column():
    P = M
    for _ in range(N - 1):
        P = _mul(P, M)
    v0 = _vec(0)
    v = _mul(P, v0)
    assert v0 == [[1], [0], [0], [0], [0], [0]] and v == _vec(N)
    s = Scene('M 的 8 次方乘上 v0：v0 只有第一格是 1，留下第一行的 125、63、32、16、8、4，依序是 dp[8] 到 dp[3]')
    h, g, y = 32, 5, 40
    t = s.table(20, y, P, w=46, h=h, gap=g, bracket=True, fs=16, style='dim')
    a = s.table(t.right + 60, y, v0, w=46, h=h, gap=g, bracket=True, fs=16, style='dim')
    b = s.table(a.right + 60, y, v, w=50, h=h, gap=g, bracket=True, fs=16, style='ok')
    for r in range(1, 7):
        t[r, 1].style('ok')
        s.mono(b.right + 18, b[r, 1].cy, f'dp[{N + 1 - r}]', fs=15, anchor='start', fill=C.G if r == 1 else C.MUTED, fw=700 if r == 1 else 500)
    a[1, 1].style('ok')
    b[1, 1].style('okfill')
    s.label(t[1, 1].cx, y - 16, '乘上 1', fs=14, fill=C.G, fw=600)
    s.brace(t[1, 2].x, t.right, y - 6, '其餘五行都乘上 0', down=False, fs=14)
    yb = t.bottom + 24
    for x, w in ((_mid(t), f'M{sup(N)}'), ((t.right + a.x) / 2, '×'), (_mid(a), f'v{sub(0)}'), ((a.right + b.x) / 2, '='), (_mid(b), f'v{sub(N)}')):
        s.mono(x, yb, w, fs=17, fw=700)
    return s
