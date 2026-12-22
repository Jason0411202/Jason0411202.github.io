import re
from fractions import Fraction
from viz import *

R = [5, 2, 7]


def _prob(ra, rb):
    """x_a > x_b 的機率，直接數格子並與公式核對。回傳 (格子數, 分子, 分母)，分母是 2 × max(ra, rb)。"""
    k = sum(u > v for u in range(1, ra + 1) for v in range(1, rb + 1))
    num, den = (ra - 1, 2 * rb) if ra <= rb else (2 * ra - rb - 1, 2 * ra)
    assert Fraction(k, ra * rb) == Fraction(num, den)
    return k, num, den


def _trace(r):
    """照程式的步驟計算：回傳不為 0 的 num、q、未約分的 N / D（尚未乘以 2）、G 與輸出。"""
    num = {}
    for a in range(len(r)):
        for b in range(a + 1, len(r)):
            _, p, d = _prob(r[a], r[b])
            num[d // 2] = num.get(d // 2, 0) + p
    q, n, d, parts = 0, 0, 1, []
    for m in sorted(num):
        k, rem = divmod(num[m] * 500000, m)
        q += k
        parts.append((m, num[m], k, rem))
        if rem:
            n, d = n * m + rem * d, d * m
    g = 2 * n // d
    out = q + g // 2
    if g % 2 and (g * d != 2 * n or out % 2):
        out += 1
    exact = sum(Fraction(num[m], 2 * m) for m in num) * 10 ** 6
    assert exact == q + Fraction(n, d) and abs(out - exact) <= Fraction(1, 2)
    return parts, q, n, d, g, out


def _rich(s, x, y, text, fs=14, fill=C.INK, fw=600, anchor='middle'):
    """一行文字，^{…} 寫成上標，_{…} 寫成下標。逐段排列，上下標的數字高度一致。"""
    run, w = [], 0
    for mark, body, gap, han, word in re.findall(r'([\^_])\{([^}]*)\}|( +)|([\u2e80-\uffff]+)|([^\^_ \u2e80-\uffff]+)', text):
        if gap:
            w += fs * 0.3
            continue
        size = round(fs * 0.75) if mark else fs
        run.append((w, body or han or word, size, {'^': -0.4, '_': 0.3}.get(mark, 0) * fs, bool(han)))
        w += tw(body or han or word, size)
    x -= {'start': 0, 'middle': w / 2, 'end': w}[anchor]
    for dx, t, size, dy, han in run:
        (s.label if han else s.mono)(x + dx, y + dy, t, fs=size, fill=fill, fw=fw, anchor='start')


def pair():
    s = Scene('兩個範圍 4 與 6 的格子圖。左圖有 4 列 6 行，綠色每列是 0、1、2、3 格；右圖有 6 列 4 行，綠色每行是 5、4、3、2 格')
    w, gap = 32, 3
    for k, (ra, rb) in enumerate(((4, 6), (6, 4))):
        x0, y0 = 62 + k * 372, 74
        _rich(s, x0 - 40, 10, f'r_{{a}} = {ra}、r_{{b}} = {rb}', fs=16, fw=700, anchor='start')
        _rich(s, x0 - 38, y0 + ra * (w + gap) / 2 - 2, 'x_{a}', fs=16, fw=700, fill=C.MUTED)
        _rich(s, x0 + (rb * (w + gap) - gap) / 2, y0 - 36, 'x_{b}', fs=16, fw=700, fill=C.MUTED)
        for u in range(1, ra + 1):
            s.mono(x0 - 12, y0 + (u - 0.5) * (w + gap) - 1, u, fs=14, fill=C.MUTED)
            for v in range(1, rb + 1):
                if u == 1:
                    s.mono(x0 + (v - 0.5) * (w + gap) - 1, y0 - 13, v, fs=14, fill=C.MUTED)
                s.cell(x0 + (v - 1) * (w + gap), y0 + (u - 1) * (w + gap), w, w, '', 'ok' if u > v else 'idle', rx=4)
        n, _, _ = _prob(ra, rb)
        if ra <= rb:
            line = [min(u - 1, rb) for u in range(1, ra + 1)]
            for u, q in enumerate(line, 1):
                s.label(x0 + rb * (w + gap) + 8, y0 + (u - 0.5) * (w + gap) - 1, f'{q} 格', fs=15, anchor='start', fill=C.G if q else C.MUTED, fw=600)
            yb = y0 + ra * (w + gap) + 24
        else:
            line = [ra - v for v in range(1, rb + 1)]
            for v, q in enumerate(line, 1):
                s.label(x0 + (v - 0.5) * (w + gap) - 1, y0 + ra * (w + gap) + 14, f'{q} 格', fs=15, fill=C.G, fw=600)
            yb = y0 + ra * (w + gap) + 44
        assert sum(line) == n
        s.mono(x0 - 6, yb, f'{" + ".join(map(str, line))} = {n}', fs=17, anchor='start', fw=700, fill=C.G)
        s.mono(x0 - 6, yb + 28, f'機率 {n}/{ra * rb}', fs=17, anchor='start', fw=700, fill=C.G)
    s.line(382, 0, 382, 356, stroke=C.LINE, dash='4 5')
    return s


def run():
    s = Scene('範例 5 2 7 的三對位置各畫成一張格子圖，綠色是前面比後面大的組合：7/10、4/14、1/14，相加是 74/70')
    w, gap, x0, y0 = 34, 3, 76, 128
    arr = s.arr(76, 10, R, size=44, gap=10, name='r')
    s.label(arr.cx(3) + 40, 32, '下方是位置編號', fs=14, fill=C.MUTED, anchor='start')
    g = s.g(0, 0, op=1)
    cell = {(u, v): g.cell(x0 + (v - 1) * (w + gap), y0 + (u - 1) * (w + gap), w, w, '', 'idle', rx=4) for u in range(1, 6) for v in range(1, 8)}
    rows = {u: g.mono(x0 - 14, cell[u, 1].cy, u, fs=14, fill=C.MUTED) for u in range(1, 6)}
    cols = {v: g.mono(cell[1, v].cx, y0 - 13, v, fs=14, fill=C.MUTED) for v in range(1, 8)}
    na = g.mono(x0 - 46, y0 + 60, '', fs=17, fw=700, fill=C.V)
    nb = g.mono(x0 + 34, y0 - 36, '', fs=17, fw=700, fill=C.T)
    side = {u: g.mono(0, cell[u, 1].cy, '', fs=15, fw=700, fill=C.G, anchor='start') for u in range(1, 6)}
    foot = {v: g.mono(cell[1, v].cx, 0, '', fs=15, fw=700, fill=C.G) for v in range(1, 8)}
    lx = 402
    s.label(lx, 32, '每一對是逆序對的機率', fs=15, fw=700, anchor='start')
    names = [(1, 2), (1, 3), (2, 3)]
    led = {}
    for k, (a, b) in enumerate(names):
        yy = 76 + k * 46
        s.label(lx, yy, f'位置 {a} 與 {b}', fs=15, anchor='start', fill=C.INK3)
        led[a, b] = s.mono(lx + 104, yy, '?', fs=17, anchor='start', fw=700, fill=C.FAINT)
    tot = s.mono(lx, 238, '', fs=17, anchor='start', fw=700, fill=C.G)
    tot2 = s.mono(lx, 268, '', fs=17, anchor='start', fw=700, fill=C.G)
    tot3 = s.mono(lx, 298, '', fs=17, anchor='start', fw=700, fill=C.G)

    def board(a, b):
        ra, rb = R[a - 1], R[b - 1]
        for i in (1, 2, 3):
            arr[i].style('on' if i == a else 'tealfill' if i == b else 'dim')
        for (u, v), c in cell.items():
            c.style('idle')
            c.show(1 if u <= ra and v <= rb else 0)
        for u in rows:
            rows[u].show(1 if u <= ra else 0)
            side[u].set(text='', x=x0 + rb * (w + gap) + 8)
        for v in cols:
            cols[v].show(1 if v <= rb else 0)
            foot[v].set(text='', y=y0 + ra * (w + gap) + 14)
        na.set(text=f'x{sub(a)}')
        nb.set(text=f'x{sub(b)}')
        led[a, b].set(fill=C.V)
        return ra, rb

    def paint(a, b):
        """把前面比後面大的格子塗成綠色：前面的範圍較大時逐行數，否則逐列數。"""
        ra, rb = R[a - 1], R[b - 1]
        n, p, d = _prob(ra, rb)
        parts = []
        if ra > rb:
            for v in range(1, rb + 1):
                for u in range(v + 1, ra + 1):
                    cell[u, v].style('ok')
                foot[v].set(text=ra - v)
                parts.append(ra - v)
                s.phase(380)
        else:
            for u in range(1, ra + 1):
                for v in range(1, u):
                    cell[u, v].style('ok')
                side[u].set(text=u - 1)
                parts.append(u - 1)
                s.phase(320)
        assert sum(parts) == n
        led[a, b].set(text=f'{n}/{ra * rb}' + (f' = {p}/{d}' if d != ra * rb else ''), fill=C.G)
        return n, parts, p, d

    board(1, 2)
    s.step('r = 5、2、7 共有 3 對位置，先看紫色的位置 1 與青色的位置 2。每一格是一種組合，列是 x₁ 的值，行是 x₂ 的值，5 × 2 = 10 格的機率相同。要數的是 x₁ > x₂ 的格子。')
    n, parts, p, d = paint(1, 2)
    s.step(f'前面的範圍比較大，逐行數。x₂ = 1 時 x₁ 可以是 2 到 5，共 {parts[0]} 格；x₂ = 2 時共 {parts[1]} 格。合計 {n} 格，機率是 {n}/10。')
    fr = [Fraction(p, d)]
    board(1, 3)
    s.phase(420)
    n, parts, p, d = paint(1, 3)
    s.step(f'位置 1 與 3：後面的範圍比較大，逐列數。x₁ 是 1 到 5 時，比它小的 x₃ 依序有 {"、".join(map(str, parts))} 個，合計 {n} 格，機率是 {n}/35，也就是 {p}/{d}。')
    fr.append(Fraction(p, d))
    board(2, 3)
    s.phase(420)
    n, parts, p, d = paint(2, 3)
    s.step(f'位置 2 與 3：只有 x₂ = 2、x₃ = 1 這 {n} 格符合，機率是 {n}/14。')
    fr.append(Fraction(p, d))
    total = sum(fr)
    assert total == Fraction(74, 70) and f'{float(total):.6f}' == '1.057143'
    for i in (1, 2, 3):
        arr[i].style('idle')
    g.show(0.25)
    tot.set(text='7/10 + 4/14 + 1/14')
    tot2.set(text='= 74/70')
    tot3.set(text='≈ 1.057143')
    s.step('逆序對個數的期望值，是三對的機率相加：7/10 + 4/14 + 1/14 = 74/70 ≈ 1.057143，與範例的輸出相同。')
    return s


def near():
    mid, ans = Fraction('53.4183365'), Fraction('53.41833650000000000009')
    u = Fraction(1, 2 ** 58)                # 32 到 64 之間相鄰的 long double 的間隔
    near_ = lambda v: round(v / u) * u
    assert near_(mid) == near_(ans) and 3.4e-18 < float(u) < 3.5e-18
    s = Scene('中點 53.4183365 與只大約 10 的 −19 次方的答案，應該輸出不同的結果，但是存進 long double 都變成同一個數')
    y, cx = 128, 360
    U = 250 / 1e-19
    X = lambda v: cx + float(v - (mid + ans) / 2) * U
    s.line(40, y, 680, y, stroke=C.LINE2, sw=2)
    for v, name, val, color, out in ((mid, '恰好在中點', '53.4183365', C.O, '53.418336'),
                                     (ans, '測資的答案', '53.41833650000000000009…', C.G, '53.418337')):
        k = -1 if v == mid else 1
        x = X(v)
        s.circle(x, y, 9, fill=color, stroke=C.WHITE, sw=1.5)
        s.label(x + k * 12, 8, name, fs=15, fw=700, fill=color, anchor='end' if k < 0 else 'start')
        s.mono(x + k * 12, 32, val, fs=15, fw=600, fill=color, anchor='end' if k < 0 else 'start')
        s.label(x + k * 12, 58, f'應輸出 {out}', fs=15, fw=600, anchor='end' if k < 0 else 'start')
        s.line(x, 2, x, y - 10, stroke=color, sw=1.6, dash='4 4')
    s.brace(X(mid), X(ans), y - 14, '', down=False, color=C.INK3)
    _rich(s, (X(mid) + X(ans)) / 2, y - 38, '相差約 10^{−19}', fill=C.INK3)
    z = X(near_(mid))
    s.line(z, y - 10, z, y + 52, stroke=C.V, sw=4)
    for v in (mid, ans):
        k = -1 if v == mid else 1
        s.arrow(X(v), y + 13, z + k * 6, y + 34, stroke=C.V, sw=2.2, head=9, bend=8 * k)
    s.pill(z, y + 70, 'long double 都存成紫色的這個數', 'soft', fs=16, h=34)
    _rich(s, z, y + 108, '下一個可以存放的數在約 3.5·10^{−18} 之外，已經超出畫面', fill=C.INK3, fw=500)
    return s


def exact():
    s = Scene('三個例子的取捨：先把答案乘以 10 的 6 次方拆成整數 q 與分數 Y，再由紫點越過的半格數 G 判斷 Y 在前半段、後半段或恰好在中點')
    X0, U, ya = 70, 290, 284
    P = lambda v: X0 + float(v) * U
    title = s.label(14, 6, '', fs=17, fw=700, anchor='start')
    ty, cq, cy = (68, 106), 424, 560
    for x, name, an in ((14, '依分母分組', 'start'), (150, '乘以 10^{6} 之後', 'start'), (cq, '商', 'middle'), (cy, '餘數分數', 'middle')):
        _rich(s, x, 38, name, fill=C.MUTED, fw=500, anchor=an)
    left = [s.mono(14, y, '', fs=16, anchor='start', fw=600) for y in ty]
    mid = [s.mono(150, y, '', fs=16, anchor='start') for y in ty]
    quo = [s.cell(cq - 48, y - 16, 96, 32, '', 'ghost', 16) for y in ty]
    rem = [s.cell(cy - 42, y - 16, 84, 32, '', 'ghost', 16) for y in ty]
    s.line(300, 130, 614, 130, stroke=C.LINE2, sw=1.6)
    s.label(334, 156, '合計', fs=15, anchor='end', fill=C.INK3)
    vq = s.cell(cq - 66, 138, 132, 36, '', 'ghost', 16)
    vy = s.cell(cy - 54, 138, 108, 36, '', 'ghost', 16)
    vg = s.cell(636, 138, 76, 36, '', 'ghost', 16)
    s.label(674, 122, '半格數', fs=14, fill=C.MUTED)
    # 數線：灰色是前半段，橙色是後半段
    for k in range(4):
        s.line(P(k / 2), ya, P((k + 1) / 2), ya, stroke=C.OM if k % 2 else C.LINE2, sw=5)
        s.label(P(k / 2 + 0.25), ya + 20, '後半段' if k % 2 else '前半段', fs=14, fill=C.O if k % 2 else C.MUTED)
    tick = []
    for k in range(3):
        s.line(P(k), ya - 9, P(k), ya + 9, stroke=C.INK3, sw=2.6)
        tick.append(s.mono(P(k), ya + 24, '', fs=16, fw=700))
        if k < 2:
            s.line(P(k + 0.5), ya - 9, P(k + 0.5), ya + 9, stroke=C.O, sw=2.2)
    brick = [s.cell(P(k / 2) + 2, ya - 44, U / 2 - 4, 30, '', 'pale', 16, 4).hide() for k in range(3)]
    for c in brick:
        c.t.set(x=c.w / 2 - 24)     # 字靠左，紫點的直線才不會穿過數字
    dot = s.circle(P(0), ya, 9, fill=C.V, stroke=C.WHITE, sw=2, op=0)
    lead = s.line(P(0), ya - 64, P(0), ya - 9, stroke=C.V, sw=2, op=0)
    dn = s.mono(P(0), ya - 78, '', fs=16, fw=700, fill=C.V)
    res = s.pill(P(1), ya + 64, '', 'okfill', fs=17, w=200, h=36).hide()

    def load(name, r):
        """換一個例子：填入不為 0 的 num，清掉前一個例子的結果。"""
        tr = _trace(r)
        assert len(tr[0]) == 2
        title.set(text=name)
        for k, (m, v, _, _) in enumerate(tr[0]):
            left[k].set(text=f'num[{m}] = {v}')
            mid[k].set(text=f'{v} × 500000 / {m}')
            quo[k].text('').style('ghost')
            rem[k].text('').style('ghost')
        for c in (vq, vy, vg):
            c.text('').style('ghost')
        for b in brick:
            b.hide()
        for n in (dot, lead):
            n.hide()
        dn.set(text='')
        res.hide()
        for t in tick:
            t.set(text='', fill=C.INK)
        return tr

    def split(tr):
        """每一項拆成商與餘數分數，分別加總成 q 與 Y，並在數線上標出 q + Y。"""
        parts, q, n, d, _, _ = tr
        for k, (m, _, a, b) in enumerate(parts):
            quo[k].text(a).style('teal')
            rem[k].text(f'{b}/{m}' if b else 0).style('warm' if b else 'dim')
            s.phase(420)
        vq.text(f'q = {q}').style('tealfill')
        vy.text(f'Y = {n}/{d}').style('warmfill')
        s.phase(460)
        for k, t in enumerate(tick):
            t.set(text=q + k)
        x = P(Fraction(n, d))
        dot.set(cx=x).show()
        lead.set(x1=x, x2=x).show()
        dn.set(text=f'Y = {n}/{d}', x=x)

    def bricks(tr):
        """從左邊開始逐次加入一個半格（分子多 D），直到超過 2Y 的分子。"""
        _, _, n, d, g, _ = tr
        dn.set(text=f'2Y = {2 * n}/{d}')
        s.phase(420)
        for k in range(g + 1):
            ok = (k + 1) * d <= 2 * n
            assert ok == (k < g)
            brick[k].text(f'{(k + 1) * d} {"≤" if ok else ">"} {2 * n}').style('soft' if ok else 'bad')
            brick[k].show()
            s.phase(460)
        vg.text(f'G = {g}').style('on')

    def finish(tr):
        """取捨之後的 q 變成綠色，數線上對應的刻度也標成綠色。"""
        _, q, _, _, g, out = tr
        brick[g].hide()
        vq.text(f'q = {out}').style('okfill')
        tick[out - q].set(fill=C.G)
        res.text(f'輸出 {out // 10 ** 6}.{out % 10 ** 6:06d}').show()

    a = load('範例：r = 5、2、7', [5, 2, 7])
    s.step('上方是範例不為 0 的兩個 `num[m]`，乘以 10^6 之後是 `num[m]` × 500000 / m。接著把每一項拆成商與餘數，再到下方的數線上判斷取捨。')
    split(a)
    assert a[0] == [(5, 7, 700000, 0), (7, 5, 357142, 6)] and a[1:4] == (1057142, 6, 7)
    s.step('7 × 500000 / 5 的餘數是 0。5 × 500000 / 7 的商是 357142、餘數是 6，留下分數 6/7。合計得到 `q` 與 Y，紫點是 `q` + Y 的位置。')
    bricks(a)
    assert a[4] == 1
    s.step('要知道紫點越過幾個半格，先乘以 2：2Y = 12/7。每半格在 2Y 中是 1，也就是 7/7，所以只比分子：1 個半格是 7，2 個是 14，超過 12。因此 `G` = 1。')
    finish(a)
    assert a[5] == 1057143
    s.step('`G` 是奇數，紫點在橙色的後半段。7 不等於 12，代表紫點不是恰好在中點，所以 `q` 進位成 1057143，輸出 1.057143，與範例相同。')
    b = load('自訂的例子：r = 2、5、64', [2, 5, 64])
    s.phase(420)
    split(b)
    assert b[0] == [(5, 1, 100000, 0), (64, 5, 39062, 32)] and b[1:4] == (139062, 32, 64)
    s.step('換成 r = 2、5、64。第一項的餘數是 0，第二項的商是 39062、餘數是 32。合計得到 `q` = 139062，Y = 32/64。')
    bricks(b)
    assert b[4] == 1
    s.step('2Y = 64/64。1 個半格是 64，恰好等於 64；2 個是 128，超過 64。所以 `G` = 1，而且紫點剛好停在中點上。')
    finish(b)
    assert b[5] == 139062
    s.step('恰好在中點時，最後一位要取偶數。`q` = 139062 已經是偶數，所以不進位，輸出 0.139062。')
    c = load('自訂的例子：r = 2、3、7', [2, 3, 7])
    s.phase(420)
    split(c)
    assert c[0] == [(3, 1, 166666, 2), (7, 3, 214285, 5)] and c[1:4] == (380951, 29, 21)
    s.step('換成 r = 2、3、7，這次兩項都有餘數。通分後相加：2/3 + 5/7 = (2 × 7 + 5 × 3) / (3 × 7) = 29/21。Y 超過 1，紫點在 `q` + 1 的右邊。')
    bricks(c)
    assert c[4] == 2
    s.step('2Y = 58/21。1 個半格是 21，2 個是 42，都不超過 58；3 個是 63，超過 58。所以 `G` = 2，紫點越過 2 個半格，也就是 1 個整格。')
    finish(c)
    assert c[5] == 380952
    s.step('先把 1 個整格加進 `q`，380951 變成 380952。`G` 是偶數，紫點在灰色的前半段，還不到中點，所以直接捨去，輸出 0.380952。')
    return s
