from viz import *

MOD = 10 ** 9 + 7
V = 9
Q = [((5, 3), 10), ((8, 1), 8), ((9, 5), 126)]


class _Frac:
    """分數格：分子 1、橫線、分母。分母是 1 時只寫 1。"""

    def __init__(self, parent, x, y, w, h, den, fs=13):
        self.c = parent.cell(x, y, w, h, '', 'ghost')
        self.g = self.c.g
        self.parts = []
        if den == 1:
            self.parts.append(self.g.mono(w / 2, h / 2, 1, fs=fs + 2, fw=600))
        else:
            half = tw(den, fs) / 2 + 2
            self.parts += [self.g.mono(w / 2, h / 2 - 12, 1, fs=fs + 1, fw=600),
                           self.g.line(w / 2 - half, h / 2, w / 2 + half, h / 2, stroke=C.INK, sw=1.4),
                           self.g.mono(w / 2, h / 2 + 12, den, fs=fs, fw=600)]

    def style(self, name):
        self.c.style(name)
        color = STYLES[name][2]
        for p in self.parts:
            p.set(stroke=color) if p.tag == 'line' else p.set(fill=color)
        return self

    def fill(self, on):
        for p in self.parts:
            p.show() if on else p.hide()
        return self


def inverse():
    num_, den = math.factorial(5), math.factorial(3)
    k, inv = num_ // den, pow(den, MOD - 2, MOD)
    assert den * inv == MOD + 1 and num_ * inv % MOD == k == 20
    s = Scene('120 是 20 個 6。每個 6 乘上 166666668 得到 1000000008，除以 10^9+7 餘 1，因此 20 個 6 變成 20 個 1，合計 20')
    w, gap, x0 = 29, 5, 20
    s.label(x0, 10, f'5! = {num_} 是 {k} 個 {den}', fs=15, fw=700, anchor='start')
    s.label(x0, 164, f'{k} 個 1，合計 {k}，與 {num_} / {den} 相同', fs=15, fw=700, anchor='start', fill=C.G)
    for i in range(k):
        x = x0 + i * (w + gap)
        s.cell(x, 26, w, 32, den, 'idle', fs=16)
        s.cell(x, 114, w, 32, 1, 'ok', fs=16)
        if min(i, k - 1 - i) < 4:
            s.arrow(x + w / 2, 64, x + w / 2, 108, stroke=C.V, sw=1.8)
    mid = x0 + (k * (w + gap) - gap) / 2
    s.label(mid, 77, f'每個 {den} 乘上 {inv}，得到 {den * inv}', fs=15, fill=C.V, fw=500)
    s.label(mid, 97, f'除以 {MOD} 餘 1', fs=15, fill=C.V, fw=500)
    return s


def run():
    F = [math.factorial(i) for i in range(V + 1)]
    fact = [v % MOD for v in F]
    inv = [0] * (V + 1)
    inv[V] = pow(fact[V], MOD - 2, MOD)
    for i in range(V, 0, -1):
        inv[i - 1] = inv[i] * i % MOD
    assert all(a * b % MOD == 1 for a, b in zip(fact, inv))
    s = Scene('V = 9 的階乘表與反階乘表：上排由左到右填 0! 到 9!，下排先算出 9! 的模反元素再由右到左填，之後三筆查詢各取三格相乘，得到 10、8、126')
    x0, w, gap = 78, 58, 5
    X = lambda i: x0 + i * (w + gap)
    y1, y2 = 40, 116
    s.mono(x0 - 10, y1 + 20, 'fact', fs=15, fill=C.MUTED, anchor='end')
    s.mono(x0 - 10, y2 + 26, 'invFact', fs=15, fill=C.MUTED, anchor='end')
    s.mono(x0 - 10, 98, 'i', fs=14, fill=C.MUTED, anchor='end')
    a = [s.cell(X(i), y1, w, 40, '', 'ghost', fs=14) for i in range(V + 1)]
    b = [_Frac(s, X(i), y2, w, 52, F[i]).fill(False) for i in range(V + 1)]
    for i in range(V + 1):
        s.mono(X(i) + w / 2, 98, i, fs=14, fill=C.MUTED)
    up, dn = {}, {}
    for i in range(1, V + 1):
        l, r = X(i - 1) + w / 2 + 6, X(i) + w / 2 - 6
        up[i] = [s.arrow(l, y1 - 5, r, y1 - 5, stroke=C.V, sw=1.8, bend=13, op=0),
                 s.mono((l + r) / 2, y1 - 24, f'×{i}', fs=14, fill=C.V, fw=600, op=0)]
        dn[i] = [s.arrow(r, y2 + 57, l, y2 + 57, stroke=C.V, sw=1.8, bend=13, op=0),
                 s.mono((l + r) / 2, y2 + 77, f'×{i}', fs=14, fill=C.V, fw=600, op=0)]
    a[0].text(1).style('soft')
    yq = 236
    ql = s.mono(20, yq, '', fs=18, anchor='start', fw=700)
    f1 = s.cell(128, yq - 20, 76, 40, '', 'soft', fs=17)
    fr = {}
    m1, m2 = s.mono(219, yq, '×', fs=18), s.mono(309, yq, '×', fs=18)
    eq = s.mono(399, yq, '=', fs=18)
    res = s.cell(416, yq - 20, 60, 40, '', 'okfill', fs=18)
    note = s.mono(20, yq + 46, '', fs=14, anchor='start', fill=C.INK3)
    out = [s.cell(536 + k * 54, yq - 20, 48, 40, '', 'ghost', fs=17) for k in range(3)]
    ot = s.label(536, yq - 34, '輸出', fs=14, fill=C.MUTED, anchor='start')
    fly = [ql, f1, m1, m2, eq, res, note, ot] + out
    for q in fly:
        q.hide()
    todo = s.label(20, yq, '接著要回答的查詢：' + '、'.join(f'C({n}, {r})' for (n, r), _ in Q), fs=15, fill=C.MUTED, anchor='start', op=1)
    s.step('上排 `fact[i]` 存 i!，下排 `invFact[i]` 存 i! 的模反元素。乘上模反元素等於相除，所以下排畫成分數。兩張表存的都是除以 MOD 的餘數，這裡以 V = 9 示範。')
    for i in range(1, V + 1):
        for q in up[i]:
            q.show()
        a[i - 1].style('idle')
        a[i].text(F[i]).style('soft')
        s.phase(230)
    s.step('上排由左到右填：從 0! = 1 開始，每一格是左邊那一格乘上 i。最右邊的 `fact[9]` = 362880。')
    for i in up:
        for q in up[i]:
            q.hide()
    a[V].style('on')
    s.phase(420)
    b[V].fill(True).style('soft')
    s.step('下排從最右邊開始：只對 `fact[9]` 做一次快速冪，求出它的模反元素，填入 `invFact[9]`。')
    a[V].style('idle')
    for i in range(V, 0, -1):
        for q in dn[i]:
            q.show()
        b[i].style('idle')
        b[i - 1].fill(True).style('soft')
        s.phase(230)
    s.step('下排由右到左填：每一格乘上 i，就是左邊那一格。例如 1/9! 乘上 9 約去分母中的 9，得到 1/8!。兩張表都完成。')
    for i in dn:
        for q in dn[i]:
            q.hide()
    b[0].style('idle')
    todo.hide()
    for q in fly:
        if q not in (res, note, eq):
            q.show()
    for k, ((n, r), ans) in enumerate(Q):
        assert fact[n] * inv[r] % MOD * inv[n - r] % MOD == ans == math.comb(n, r)
        for q in (res, note, eq):
            q.hide()
        for c in fr.values():
            c.g.hide()
        for i in range(V + 1):
            a[i].style('idle')
            b[i].style('idle')
        ql.set(text=f'C({n}, {r}) =')
        f1.hide()
        s.phase(120)
        a[n].style('on')
        b[r].style('on')
        b[n - r].style('on')
        s.phase(520)
        fr = {}
        f1.move(X(n) - 9, y1).text(F[n])
        for slot, i in ((1, r), (2, n - r)):
            fr[slot] = _Frac(s, X(i), y2, w, 52, F[i]).style('soft')
            fr[slot].g.hide()
        s.phase(30)
        f1.show()
        for c in fr.values():
            c.g.show()
        s.phase(30)
        f1.move(128, yq - 20)
        fr[1].g.move(236, yq - 26)
        fr[2].g.move(326, yq - 26)
        if k == 0:
            s.step(f'查詢 C({n}, {r}) = {n}! / ({r}! {n - r}!)：分子在上排，取 i = {n} 的格子；分母的 {r}! 與 {n - r}! 在下排，取 i = {r} 與 i = {n - r} 的格子。')
        s.phase(420)
        mid = fact[n] * inv[r] % MOD
        eq.show()
        res.text(ans).show()
        note.set(text=f'{fact[n]} × {inv[r]} → {mid}，{mid} × {inv[n - r]} → {ans}').show()
        out[k].text(ans).style('ok')
        if k == 0:
            s.step(f'{F[n]} / {F[r]} / {F[n - r]} = {ans}。最下面一列是程式的計算過程，箭頭代表取餘數：先得到 {mid}，再得到 {ans}。')
        else:
            same = f' i = {r} 與 i = {n - r} 的格子'
            s.step(f'查詢 C({n}, {r})：取上排 i = {n} 的格子，與下排{same}，{F[n]} / {F[r]} / {F[n - r]} = {ans}。')
    for i in range(V + 1):
        a[i].style('idle')
        b[i].style('idle')
    for c in out:
        c.style('okfill')
    s.step('三筆查詢的輸出是 10、8、126，與範例相同。每筆查詢只取三格相乘，不論 a 多大，計算量都一樣。')
    return s
