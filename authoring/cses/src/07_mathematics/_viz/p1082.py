from viz import *

N, ANS = 5, 21
SIG = {i: sum(d for d in range(1, i + 1) if i % d == 0) for i in range(1, N + 1)}
assert list(SIG.values()) == [1, 3, 4, 7, 6] and sum(SIG.values()) == ANS
assert sum(d * (N // d) for d in range(1, N + 1)) == ANS


def segments(n):
    """n / d 相同的 d 合併成一段，回傳每一段的 (l, r, q)。"""
    out, l = [], 1
    while l <= n:
        q = n // l
        r = n // q
        assert all(n // d == q for d in range(l, r + 1)) and (r == n or n // (r + 1) < q)
        out.append((l, r, q))
        l = r + 1
    return out


def swap():
    s = Scene('n = 5，第 i 列放 i 的因數，每個因數 d 對齊第 d 行。逐列相加是 1、3、4、7、6，逐行相加是 5、4、3、4、5，兩種加法的總和都是 21')
    size, pitch, x0, y0 = 44, 54, 76, 36
    X, Y = (lambda d: x0 + (d - 1) * pitch), (lambda i: y0 + (i - 1) * pitch)
    cell = {}
    for i in range(1, N + 1):
        s.mono(x0 - 16, Y(i) + size / 2, f'i = {i}', fs=15, fill=C.MUTED, anchor='end')
        s.mono(X(i) + size / 2, y0 - 16, f'd = {i}', fs=15, fill=C.MUTED)
        for d in range(1, N + 1):
            if i % d == 0:
                cell[i, d] = s.cell(X(d), Y(i), size, size, d, 'plain', 20)
            else:
                s.rect(X(d), Y(i), size, size, fill='none', stroke=C.PAPER3, sw=1.2, rx=6)
    xs, ys = X(N) + size + 34, Y(N) + size + 22
    s.step('第 i 列放 i 的因數，每個因數 d 都對齊第 d 行，所以同一行的數字都相同。空格表示 d 不是 i 的因數。之後的紫色是正在相加的數字。')

    rows = []
    s.label(xs + 52, y0 - 16, '逐列相加', fs=15, fill=C.T, fw=600)
    for i in range(1, N + 1):
        line = [cell[i, d] for d in range(1, N + 1) if i % d == 0]
        for c in line:
            c.style('soft')
        s.phase(260)
        rows.append(s.cell(xs, Y(i), 104, size, f'σ({i}) = {SIG[i]}', 'teal', 17))
        s.phase(320)
        for c in line:
            c.style('plain')
    down = s.arrow(xs + 52, Y(N) + size + 3, xs + 52, ys - 3, stroke=C.T, sw=2)
    corner = s.cell(xs, ys, 104, 40, f'總和 {ANS}', 'tealfill', 18)
    s.step('逐列相加：第 i 列的總和就是 σ(i)，依序是 1、3、4、7、6，合計 21。這是題目原本的定義。')

    for c in rows:
        c.style('dim')
    corner.style('dim')
    down.set(stroke=C.LINE2)
    s.label(x0 - 10, ys + 20, '逐行相加', fs=15, fill=C.O, anchor='end', fw=600)

    def column(d):
        line = [cell[i, d] for i in range(d, N + 1, d)]
        for c in line:
            c.style('soft')
        s.phase(420)
        k = N // d
        assert len(line) == k
        s.cell(X(d), ys, size, 40, d * k, 'warm', 19)
        s.mono(X(d) + size / 2, ys + 54, f'{d} × {k}', fs=14, fill=C.O)
        return line

    def done(line):
        for c in line:
            c.style('plain')

    s.phase(400)
    a = column(1)
    s.step('改成逐行相加。第 1 行都是 1，每一列都有，共 5 個，合計 1 × 5 = 5。')
    done(a)
    a = column(2)
    s.step('第 2 行的 2 出現在 i = 2 與 i = 4，也就是 2 的倍數。5 以內有 ⌊5/2⌋ = 2 個，合計 2 × 2 = 4。')
    done(a)
    for d in (3, 4, 5):
        a = column(d)
        s.phase(260)
        if d < 5:
            done(a)
    for d in (3, 4, 5):
        cell[d, d].style('soft')
    s.step('第 3、4、5 行各只有 1 個數字，合計是 3、4、5。')
    for c in cell.values():
        c.style('plain')
    s.arrow(X(N) + size + 5, ys + 20, xs - 4, ys + 20, stroke=C.O, sw=2)
    corner.style('okfill')
    down.set(stroke=C.T)
    for c in rows:
        c.style('teal')
    s.step('各行合計 5 + 4 + 3 + 4 + 5 = 21，與逐列相加的結果相同，因為加的是同一批數字，只是順序不同。')
    return s


def blocks():
    n = 24
    seg = segments(n)
    root = math.isqrt(n)
    assert len(seg) == 8 and root == 4
    left = [x for x in seg if x[1] <= root]
    right = [x for x in seg if x[0] > root]
    assert len(left) == 4 and [q for _, _, q in right] == [4, 3, 2, 1]
    assert (5, 6, 4) in seg and 4 * (5 + 6) == 44
    s = Scene('n = 24 時每個 d 的柱高是 24 除以 d 的整數部分，高度相同的 d 連成一段，共 8 段：d ≤ 4 每個數自成一段，d ≥ 5 的高度只有 4、3、2、1 四種')
    w, base, u = 24, 226, 8
    x, mid = 30, 0
    for k, (l, r, q) in enumerate(seg):
        a = x
        for d in range(l, r + 1):
            st = 'teal' if k % 2 else 'soft'
            fill, stroke, _, _ = STYLES[st]
            s.rect(x, base - q * u, w, q * u, fill=fill, stroke=stroke, sw=1.2, rx=2)
            s.mono(x + w / 2, base + 15, d, fs=14, fill=C.INK3)
            x += w
        s.mono((a + x) / 2, base - q * u - 12, q, fs=17, fw=700, fill=C.T if k % 2 else C.V)
        s.brace(a + 2, x - 2, base + 28, f'{k + 1}', fs=14, depth=6, mono=True)
        x += 7
        if r == root:
            mid = x - 3.5
    s.line(24, base, x - 1, base, stroke=C.LINE2, sw=2)
    s.mono(20, base + 15, 'd', fs=15, fill=C.MUTED, anchor='end')
    s.label(20, base + 46, '段', fs=14, fill=C.MUTED, anchor='end')
    s.line(mid, 24, mid, base + 22, stroke=C.O, sw=2, dash='6 5')
    s.label(mid + 12, 34, '虛線是 √24 ≈ 4.9', fs=15, fill=C.O, anchor='start', fw=600)
    s.label(mid + 12, 66, '左邊：d 只有 1 到 4，最多 4 段', fs=15, fill=C.INK3, anchor='start')
    s.label(mid + 12, 92, '右邊：柱高只有 4、3、2、1，最多 4 段', fs=15, fill=C.INK3, anchor='start')
    return s


def run():
    seg = segments(N)
    assert seg == [(1, 1, 5), (2, 2, 2), (3, 5, 1)]
    s = Scene('n = 5 的數字往下靠攏，各行高度是 5、2、1、1、1；高度相同的行合併成三段，依序貢獻 5、4、12，總和 21')
    w, h, px, py, x0, base = 50, 30, 64, 34, 40, 210
    X = lambda d: x0 + (d - 1) * px
    s.line(x0 - 10, base, X(N) + w + 10, base, stroke=C.LINE2, sw=2)
    s.mono(x0 - 16, base + 17, 'd', fs=16, fill=C.MUTED, anchor='end')
    for d in range(1, N + 1):
        s.mono(X(d) + w / 2, base + 17, d, fs=16, fill=C.MUTED)
    col = {d: [s.cell(X(d), base - (N + 1 - i) * py + 2, w, h, d, 'plain', 18) for i in range(N // d * d, 0, -d)] for d in range(1, N + 1)}
    xr = X(N) + w + 46
    s.label(xr + 206, 20, '各段的合計', fs=15, fill=C.MUTED, anchor='end')
    s.line(xr, 192, xr + 206, 192, stroke=C.LINE2, sw=1.6)
    s.mono(xr + 128, 216, 'ans', fs=16, fill=C.MUTED, anchor='end')
    tot = s.cell(xr + 146, 199, 60, 34, 0, 'plain', 19)
    s.step('左邊是上一個動畫的同一批數字，第 d 行都是 d，共 ⌊5/d⌋ 個。之後的紫框是正在計算的一段，綠色是已算完的部分，右邊記錄每一段的合計。')
    for d, cs in col.items():
        for k, c in enumerate(cs):
            c.move(y=base - (k + 1) * py + 2)
    s.phase(620)
    s.step('讓每一行往下靠攏，高度就是數字的個數 ⌊5/d⌋，依序是 5、2、1、1、1。接下來把高度相同的行合併成一段。')

    ans, old = 0, []

    def section(k):
        nonlocal ans
        l, r, q = seg[k]
        for n in old:
            n.hide()
        old.clear()
        top = base - q * py - 3
        f = s.rect(X(l) - 5, top, w + 10, q * py + 5, fill='none', stroke=C.V, sw=2.8, rx=8, op=1)
        qt = s.mono(X(l) + w / 2, top - 14, f'q = {q}', fs=17, fill=C.V, fw=700).show()
        old.extend((f, qt))
        for c in col[l]:
            c.style('soft')
        s.phase(520)
        for d in range(l + 1, r + 1):
            f.set(width=X(d) + w - X(l) + 10)
            qt.set(x=(X(l) + X(d) + w) / 2)
            for c in col[d]:
                c.style('soft')
            s.phase(300)
        b = s.brace(X(l), X(r) + w, base + 32, f'l = {l}, r = {r}', color=C.V, fs=16, mono=True, sw=2, fw=700)
        b.show()
        old.append(b)
        s.phase(420)
        total = sum(range(l, r + 1))
        y = 40 + k * 48
        body = f'{q} × ({"+".join(map(str, range(l, r + 1)))})' if r > l else f'{q} × {l}'
        s.mono(xr + 128, y + 17, body, fs=16, anchor='end')
        add = s.cell(xr + 146, y, 60, 34, q * total, 'soft', 19)
        s.phase(420)
        ans += q * total
        tot.text(ans)
        return add

    def finish(k, add):
        l, r, _ = seg[k]
        for d in range(l, r + 1):
            for c in col[d]:
                c.style('ok')
        add.style('ok')

    a = section(0)
    s.step('l = 1：高度 q = ⌊5/1⌋ = 5，這個高度最遠到 r = ⌊5/5⌋ = 1，只有第 1 行。合計 5 × 1 = 5。')
    finish(0, a)
    a = section(1)
    s.step('l = 2：高度 q = ⌊5/2⌋ = 2，這個高度最遠到 r = ⌊5/2⌋ = 2，只有第 2 行。合計 2 × 2 = 4。')
    finish(1, a)
    a = section(2)
    s.step('l = 3：高度 q = ⌊5/3⌋ = 1，這個高度最遠到 r = ⌊5/1⌋ = 5。第 3、4、5 行一次算完，合計 1 × (3 + 4 + 5) = 12。')
    finish(2, a)
    for n in old:
        n.hide()
    assert ans == ANS
    tot.style('okfill')
    s.step('下一段的起點是 6，超過 n = 5，結束。5 + 4 + 12 = 21，就是範例的答案。')
    return s
