"""2214 Inverse Inversions：每一步放剩下的最大值或最小值，右側的階梯是還能形成的逆序數對。"""
from viz import C, Scene

N, K = 5, 4


def _build(n, k):
    """與程式相同，回傳排列與每一步的 (m, k, 放入的數字, 是否放最大)。"""
    lo, hi, out, log = 1, n, [], []
    for i in range(n):
        m = n - i
        assert 0 <= k <= m * (m - 1) // 2
        if k >= m - 1:
            log.append((m, k, hi, True))
            out.append(hi)
            k -= m - 1
            hi -= 1
        else:
            log.append((m, k, lo, False))
            out.append(lo)
            lo += 1
    assert k == 0
    return out, log


def _inv(p):
    return [sum(1 for b in p[i + 1:] if b < a) for i, a in enumerate(p)]


def _check():
    for n in range(1, 8):
        for k in range(n * (n - 1) // 2 + 1):
            p, _ = _build(n, k)
            assert sorted(p) == list(range(1, n + 1)) and sum(_inv(p)) == k


_check()


def pairs():
    p = [1, 5, 2, 4, 3]
    cnt = _inv(p)
    assert cnt == [0, 3, 0, 1, 0] and sum(cnt) == K
    s = Scene('範例的排列 1 5 2 4 3：5 與後面的 2、4、3 各形成一個逆序數對，4 與後面的 3 形成一個，總共 4 個')
    a = s.arr(150, 78, p, size=54, gap=16, fs=22)
    for i, x in enumerate(p, 1):
        for j in range(i + 1, 6):
            if p[j - 1] < x:
                a.arc(i, j, 'on' if x == 5 else 'teal', head=8)
    a[2].style('on')
    a[4].style('tealfill')
    b = s.arr(150, 172, cnt, size=54, gap=16, h=38, fs=19, index=False, style='plain')
    b[2].style('soft')
    b[4].style('teal')
    s.label(136, a[1].cy, '排列', fs=15, fill=C.MUTED, anchor='end')
    s.label(136, a[1].cy + 39, '位置', fs=13, fill=C.MUTED, anchor='end')
    s.label(136, b[1].cy, '後面比它小的個數', fs=15, fill=C.MUTED, anchor='end')
    s.label(b.cx(5) + 46, b[1].cy, '合計 4', fs=16, fill=C.INK3, anchor='start', fw=700)
    return s


def choice():
    s = Scene('剩下 1 到 5 五個數字時：放入最大值 5，與後面四個數字各形成一個逆序數對；放入最小值 1，不形成任何逆序數對')
    for k, (v, rest) in enumerate(((5, [1, 2, 3, 4]), (1, [2, 3, 4, 5]))):
        x0 = 16 + k * 380
        big = k == 0
        s.label(x0 + 164, 12, '放入最大值' if big else '放入最小值', fs=16, fill=C.V if big else C.INK3, fw=700)
        c = s.cell(x0, 100, 50, 50, v, 'on' if big else 'pale', fs=22)
        t = s.tray(x0 + 92, 92, 4, w=44, h=50, gap=8, title='', pad=8)
        for j, u in enumerate(rest):
            d = s.cell(*t.slot(j), 44, 50, u, 'soft' if big else 'plain', fs=20)
            if big:
                x1, x2, h = c.cx + 5, d.cx, 22 + j * 11
                s.arrow(x1, 84, x2, 78, stroke=C.V, sw=2, bend=h * 1.7, head=8)
        s.label(t.slot(1)[0] + 48, 176, '後面的 4 個數字，順序還沒決定', fs=13, fill=C.MUTED)
        s.label(x0 + 164, 208, '形成 4 個逆序數對' if big else '形成 0 個逆序數對', fs=16, fill=C.V if big else C.INK3, fw=700)
    return s


def _walk(n, k, caps, aria):
    out, log = _build(n, k)
    assert sum(_inv(out)) == k
    s = Scene(aria)
    U, G = 26, 5
    a = s.arr(64, 14, list(range(1, n + 1)), size=44, gap=6, fs=19, index=False)
    s.label(52, a[1].cy, '剩下', fs=14, fill=C.MUTED, anchor='end')
    lo, hi = a.pointer(1, 'lo', color=C.INK3), a.pointer(n, 'hi', color=C.V)
    both = a.pointer(1, 'lo = hi', color=C.INK3).hide()
    r = s.arr(64, 150, [''] * n, size=44, gap=6, fs=19, style='ghost')
    s.label(52, r[1].cy, '排列', fs=14, fill=C.MUTED, anchor='end')
    X, Y = 64 + n * 50 + 66, 38
    s.label(X - 4, 10, '還能形成的逆序數對', fs=14, fill=C.MUTED, anchor='start')
    kv = s.var(X - 4 + 150, 172 if n == 6 else 150, 'k', k, w=48, h=36, namew=24)
    back = {}
    for i in range(n - 1):
        for j in range(n - 1 - i):
            back[i, j] = s.rect(X + j * (U + G), Y + i * (U + G), U, U, fill=C.PAPER, stroke=C.LINE2, sw=1.4, rx=4, op=1)
    tokens = []
    left = k
    for i in range(n - 1):
        for j in range(n - 1 - i):
            if left:
                g = s.g(X + j * (U + G), Y + i * (U + G))
                g.rect(0, 0, U, U, fill=C.OL, stroke=C.O, sw=1.8, rx=4)
                tokens.append(g)
                left -= 1
    s.step(caps[0])
    for t, (m, kk, v, big) in enumerate(log):
        kv.set(style='soft')
        for i in range(1, n + 1):
            if a[i].st in ('on', 'ink', 'pale'):
                a[i].style('dim')
        a[v].style('on' if big else 'pale')
        r[t + 1].text(v).style('on' if big else 'pale')
        s.phase(560)
        row = [back[t, j] for j in range(m - 1)] if m > 1 else []
        if big:
            for g in tokens[:m - 1]:
                g.hide()
            tokens = tokens[m - 1:]
        else:
            for q, g in enumerate(tokens):
                g.move(X + q * (U + G), Y + (t + 1) * (U + G))
        for b in row:
            b.set(op=0.0)
        if t + 1 < n:
            nk = log[t + 1][1]
            kv.set(nk, 'warm' if nk != kk else 'soft')
            if big:
                a.point(hi, v - 1)
            else:
                a.point(lo, v + 1)
            if t + 2 == n:
                lo.hide()
                hi.hide()
                a.point(both, v + 1 if not big else v - 1).show()
        else:
            both.hide()
            for c in r:
                c.style('ok')
        s.step(caps[t + 1])
    return s


def run():
    out, _ = _build(N, K)
    assert out == [5, 1, 2, 3, 4]
    return _walk(N, K, [
        '`lo` 與 `hi` 是剩下數字的兩端。右側的階梯每一列代表一個位置，列的長度是在這個位置放最大值時形成的個數。橙色是還需要的 k = 4 格。',
        '剩下 5 個數字，放最大值會形成 4 個。k = 4 不小於 4，放入最大值 5，用掉第一列的 4 格，k 變成 0。',
        '剩下 4 個數字，放最大值會形成 3 個。k = 0 小於 3，放入最小值 1，不形成逆序數對。',
        'k 仍然是 0，放入最小值 2。',
        'k 仍然是 0，放入最小值 3。',
        '最後只剩 4，直接放入。得到 5 1 2 3 4，5 與後面四個數字形成 4 個逆序數對，恰好是題目要求的個數。',
    ], '範例 n = 5、k = 4：先放入最大值 5，用掉全部 4 個逆序數對，之後都放最小值，得到 5 1 2 3 4')


def more():
    out, log = _build(6, 8)
    assert out == [6, 1, 5, 2, 3, 4] and [(m, k) for m, k, _, _ in log] == [(6, 8), (5, 3), (4, 3), (3, 0), (2, 0), (1, 0)]
    return _walk(6, 8, [
        '改用 n = 6、k = 8。階梯各列的長度是 5、4、3、2、1，總共 15 格，就是 6 個數字最多能形成的個數。8 格橙色由上往下、由左往右填入。',
        '第一列有 5 格，8 不小於 5，整列都填滿。放入最大值 6，拿掉第一列，k 變成 3。剩下的橙色仍在階梯內。',
        '現在的第一列有 4 格，3 小於 4，沒有填滿。放入最小值 1，這一列用不到，3 格橙色移到下一列，恰好放得下。',
        '第一列有 3 格，3 不小於 3，整列填滿。放入最大值 5，拿掉這一列，k 變成 0。',
        'k = 0，放入最小值 2。',
        'k = 0，放入最小值 3。',
        '最後放入 4，得到 6 1 5 2 3 4。6 形成 5 個，5 形成 3 個，合計 8 個。',
    ], 'n = 6、k = 8：放入 6 用掉 5 個，放入 1，放入 5 用掉 3 個，其餘依序放最小值，得到 6 1 5 2 3 4')
