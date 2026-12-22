from viz import *

X = [5, 4, 20, 1, 16, 17, 5, 15]


def _mu(d):
    m, p = 1, 2
    while d > 1:
        if d % p == 0:
            d //= p
            if d % p == 0:
                return 0
            m = -m
        p += 1
    return m


SIGN = {1: '+1', -1: '−1', 0: '0'}


def run():
    n = len(X)
    s = Scene('範例 8 個數兩兩配成 28 對：d = 1 時每一對加 1，d = 2 時 4、20、16 之間的 3 對減 1，d = 5 時 5、20、5、15 之間的 6 對減 1，剩下 19 對')
    w, h, gx, gy = 46, 32, 4, 4
    x0, y0 = 76, 56
    top = {j: s.cell(x0 + (j - 1) * (w + gx), 14, w, h, X[j], 'plain', 17) for j in range(1, n)}
    left = {i: s.cell(14, y0 + i * (h + gy), w, h, X[i], 'plain', 17) for i in range(n - 1)}
    box = {(i, j): s.cell(x0 + (j - 1) * (w + gx), y0 + i * (h + gy), w, h, 0, 'idle', 16)
           for i in range(n) for j in range(i + 1, n)}
    px = 466
    vd = s.var(px, 14, 'd', '', w=62, h=34, fs=17, namew=60, style='idle')
    vm = s.var(px, 56, 'μ(d)', '', w=62, h=34, fs=17, namew=60, style='idle')
    tt = s.label(px + 6, 116, 'd 的倍數', fs=14, fill=C.MUTED, anchor='start')
    tl = s.mono(px + 6, 140, '', fs=17, anchor='start', fw=600, fill=C.V)
    tc = s.label(px + 6, 166, '', fs=15, anchor='start', fill=C.INK3)
    va = s.var(px, 204, 'ans', 0, w=62, h=36, fs=17, namew=60, style='idle')
    s.step('每一格是一對數，由最左邊與最上面的兩個數配成，共 28 格。格內是這一對目前被計算的次數，目標是互質的格子留下 1，不互質的格子變成 0。')
    times = {k: 0 for k in box}
    ans = 0

    def heads(d):
        for i in range(n):
            for c in (top.get(i), left.get(i)):
                if c:
                    c.style('on' if d and X[i] % d == 0 else 'plain')

    def paint():
        for k, c in box.items():
            c.text(times[k]).style('dim' if times[k] == 0 and ans else 'idle')

    for d in range(1, max(X) + 1):
        idx = [i for i in range(n) if X[i] % d == 0]
        pairs = [k for k in box if k[0] in idx and k[1] in idx]
        assert len(pairs) == len(idx) * (len(idx) - 1) // 2
        m = _mu(d)
        if not idx or (d > 5 and len(idx) < 2):
            continue
        paint()
        heads(d)
        vd.set(d, 'soft')
        vm.set(SIGN[m], 'soft' if m else 'idle')
        names = ' '.join(str(X[i]) for i in idx)
        tl.set(text=names if len(idx) < n else '全部 8 個')
        tc.set(text=f'共 {len(idx)} 個，配成 {len(pairs)} 對')
        va.set(style='idle')
        for k in pairs:
            box[k].style('soft' if m else 'teal')
        s.phase(620)
        if m and pairs:
            for k in pairs:
                box[k].text(SIGN[m]).style('warm')
            s.phase(620)
            for k in pairs:
                times[k] += m
                box[k].text(times[k]).style('soft' if m > 0 else 'bad')
            ans += m * len(pairs)
            va.set(ans, 'soft')
        who = '、'.join(str(X[i]) for i in idx)
        if d == 1:
            s.step('d = 1：8 個數都是 1 的倍數，配成 28 對。μ(1) = 1，每一對都先加 1，`ans` = 28。')
        elif m == 0:
            assert all(times[k] == 0 for k in pairs)
            s.step(f'd = {d}：倍數同樣是 {who}。這 {len(pairs)} 對在 d = 2 時已經減過，不能再減，所以 μ({d}) = 0，直接跳過。')
        elif not pairs:
            s.step(f'd = {d}：倍數只有 {who} 一個，配不成一對，`ans` 不變。')
        else:
            assert all(times[k] == 0 for k in pairs)
            s.step(f'd = {d}：{who} 都是 {d} 的倍數，其中任選兩個都不互質。μ({d}) = −1，這 {len(pairs)} 對各減 1，`ans` = {ans}。')
    rest = [d for d in range(6, max(X) + 1) if _mu(d) and any(v % d == 0 for v in X)]
    assert rest == [10, 15, 17] and all(sum(v % d == 0 for v in X) == 1 for d in rest)
    paint()
    heads(0)
    vd.set('> 5', 'idle')
    vm.set('', 'idle')
    tt.set(text='d = 10、15、17 的倍數')
    tl.set(text='20 15 17', fill=C.T)
    tc.set(text='各只有 1 個，配不成對')
    for i in range(n):
        if X[i] in (20, 15, 17):
            for c in (top.get(i), left.get(i)):
                if c:
                    c.style('teal')
    va.set(style='idle')
    s.step('更大的 d 之中，μ(d) 不是 0 而且有倍數的只有 10、15、17，各自只有 20、15、17 一個倍數，配不成一對，`ans` 不變。')
    heads(0)
    vd.set('')
    for t in (tt, tl, tc):
        t.hide()
    cop = [k for k in box if math.gcd(X[k[0]], X[k[1]]) == 1]
    assert ans == 19 == len(cop) and all(times[k] == (k in cop) for k in box)
    for k in cop:
        box[k].style('ok')
    va.set(style='ok')
    s.step('留下 1 的 19 格恰好是互質的數對，變成 0 的 9 格都有大於 1 的公因數。`ans` = 28 − 3 − 6 = 19，與範例的輸出相同。')
    return s


def cancel():
    s = Scene('最大公因數是 1 的數對只被 d = 1 計算一次；最大公因數是 60 時，不含 2 的因數 1、3、5、15 與乘上 2 之後的因數係數相反，兩兩抵銷')
    w, h = 92, 40

    def chip(x, y, d):
        m = _mu(d)
        c = s.cell(x, y, w, h, '', {1: 'ok', -1: 'bad', 0: 'dim'}[m], rx=8)
        s.mono(x + 30, y + h / 2, d, fs=18, fw=700, fill=C.INK if m else C.FAINT)
        s.mono(x + 68, y + h / 2, SIGN[m], fs=16, fw=600, fill={1: C.G, -1: C.R, 0: C.FAINT}[m])
        return c

    s.label(66, 6, '最大公因數是 1', fs=15, fw=700)
    chip(20, 32, 1)
    s.line(20, 196, 112, 196, stroke=C.LINE2, sw=1.6)
    s.label(66, 216, '合計 1 次', fs=15, fw=700, fill=C.G)
    s.line(150, -4, 150, 226, stroke=C.LINE, dash='4 5')
    x0 = 262
    s.label(x0 + 2 * (w + 10) - 5, 6, '最大公因數是 60', fs=15, fw=700)
    for r, t in enumerate(('不含 2', '乘上 2', '乘上 4')):
        s.label(x0 - 14, 32 + r * 54 + h / 2, t, fs=14, fill=C.MUTED, anchor='end')
    seen = []
    for c, b in enumerate((1, 3, 5, 15)):
        x = x0 + c * (w + 10)
        for r in range(3):
            chip(x, 32 + r * 54, b * 2 ** r)
            seen.append(b * 2 ** r)
        assert sum(_mu(b * 2 ** r) for r in range(3)) == 0
        s.line(x, 196, x + w, 196, stroke=C.LINE2, sw=1.6)
        s.label(x + w / 2, 216, '抵銷為 0', fs=15, fw=700, fill=C.INK3)
    assert sorted(seen) == [d for d in range(1, 61) if 60 % d == 0]
    return s


def mu():
    N = 12
    s = Scene('以質數篩求 1 到 12 的 μ：每個質數讓倍數變號，再把平方的倍數設為 0；4、8、12 在 p = 2 時設為 0，9 在 p = 3 時設為 0')
    val = [1] * (N + 1)
    comp = [False] * (N + 1)
    rows = [('開始', list(val), set(), set())]
    for p in range(2, N + 1):
        if comp[p]:
            continue
        flip, zero = set(), set()
        for j in range(p, N + 1, p):
            if j > p:
                comp[j] = True
            val[j] = -val[j]
            flip.add(j)
        for j in range(p * p, N + 1, p * p):
            val[j] = 0
            zero.add(j)
        rows.append((f'p = {p}', list(val), flip, zero))
    assert val[1:] == [_mu(d) for d in range(1, N + 1)]
    w, h, gx, gy, x0, y0 = 44, 30, 5, 7, 88, 34
    for d in range(1, N + 1):
        s.mono(x0 + (d - 1) * (w + gx) + w / 2, 14, d, fs=16, fill=C.MUTED, fw=600)
    s.label(x0 - 16, 14, 'd', fs=15, fill=C.MUTED, anchor='end', mono=True)
    for r, (name, v, flip, zero) in enumerate(rows):
        y = y0 + r * (h + gy)
        s.label(x0 - 16, y + h / 2, name, fs=15, anchor='end', fw=600, mono=name.isascii())
        for d in range(1, N + 1):
            st = 'bad' if d in zero else 'warm' if d in flip and v[d] else 'dim' if v[d] == 0 else 'plain'
            s.cell(x0 + (d - 1) * (w + gx), y, w, h, SIGN[v[d]].replace('+', ''), st, fs=16)
    y = y0 + len(rows) * (h + gy) + 14
    s.legend(x0, y, [('warm', '這一輪變號'), ('bad', '這一輪設為 0'), ('dim', '之後一直是 0')], fs=14)
    return s
