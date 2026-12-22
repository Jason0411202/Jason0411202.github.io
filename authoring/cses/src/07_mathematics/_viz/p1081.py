from viz import *

A = [3, 14, 15, 7, 9]
M = max(A)
ANS = 7
MULT = {d: sorted(x for x in A if x % d == 0) for d in range(1, M + 1)}
assert ANS == max(d for d in MULT if len(MULT[d]) >= 2)
assert ANS == max(math.gcd(x, y) for i, x in enumerate(A) for y in A[:i])


def level():
    s = Scene('d = 1 到 15，每一行疊著陣列中 d 的倍數：d = 1 有 5 塊、d = 3 有 3 塊、d = 7 有 2 塊，其餘的 d 不到 2 塊，達到 2 塊的 d 之中最大的是 7')
    w, gap, bh, x0, base = 36, 7, 27, 40, 150
    X = lambda d: x0 + (d - 1) * (w + gap)
    s.line(x0 - 8, base, X(M) + w + 8, base, stroke=C.LINE2, sw=2)
    s.mono(x0 - 14, base + 17, 'd', fs=16, fill=C.MUTED, anchor='end')
    good = [d for d in MULT if len(MULT[d]) >= 2]
    assert good == [1, 3, 7]
    for d, xs in MULT.items():
        ok = d in good
        s.mono(X(d) + w / 2, base + 17, d, fs=17 if ok else 15, fill=C.G if ok else C.MUTED, fw=700 if ok else 500)
        for q, x in enumerate(xs):
            st = 'okfill' if d == ANS else 'ok' if ok else 'plain'
            s.cell(X(d), base - (q + 1) * bh + 1, w, bh - 3, x, st, 16, 4)
    y = base - 2 * bh - 0.5
    s.line(x0 - 8, y, X(M) + w + 8, y, stroke=C.O, sw=2, dash='7 5')
    s.label(X(M) + w + 8, y - 13, '達到 2 塊才符合條件', fs=14, fill=C.O, anchor='end', fw=600)
    s.pointer(X(ANS) + w / 2, base + 30, '', True, C.G)
    s.label(X(ANS) + w / 2, base + 54, '符合條件的最大 d', fs=14, fill=C.G, fw=600)
    return s


def run():
    s = Scene('先以 counter 記錄每個數值出現的次數，再讓 d 由 15 往下枚舉，加總 d 的每個倍數的 counter；d = 7 時走訪 7 與 14，個數首次達到 2，答案是 7')
    x0, size, gap = 92, 35, 5
    s.label(x0 - 12, size / 2, '陣列', fs=15, fill=C.MUTED, anchor='end')
    top = s.cells(x0, 0, A, size=size, gap=gap, style='teal', fs=17)
    s.label(x0 + 5 * (size + gap) + 18, size / 2 - 11, '青色：陣列中出現的數', fs=14, fill=C.T, anchor='start')
    s.label(x0 + 5 * (size + gap) + 18, size / 2 + 11, '紫框：正在走訪的 d 的倍數', fs=14, fill=C.V, anchor='start')
    cnt = s.arr(x0, 78, [0] * M, size=size, gap=gap, name='counter', fs=17)
    res = s.cells(x0, 146, [''] * M, size=size, gap=gap, style='ghost', fs=17)
    s.mono(x0 - 12, 146 + size / 2, 'multiples', fs=15, fill=C.MUTED, anchor='end')
    ptr = s.pointer(cnt.cx(M), 146 + size + 6, 'd = 15', True, C.V, 16).hide()
    frames = []
    s.step('中排的 `counter[v]` 記錄數值 v 出現幾次，一開始都是 0。下排的 `multiples` 準備記錄每個 d 的倍數個數。')

    for c in top:
        v = int(c.t.text)
        fly = s.cell(c.x, 0, size, size, v, 'teal', 17).hide()
        s.phase(30)
        fly.show()
        s.phase(60)
        fly.move(cnt[v].x, 78)
        s.phase(330)
        fly.hide()
        cnt[v].text(int(cnt[v].t.text) + 1).style('teal')
        s.phase(120)
    s.step('把陣列的數逐一計入 `counter`。3、7、9、14、15 各出現一次，對應的格子變成 1。')

    def clear():
        for f in frames:
            f.hide()
        frames.clear()

    def check(d, slow=True):
        """走訪 d、2d、3d、…，把 counter 加總到下排第 d 格。"""
        clear()
        cnt.point(ptr, d)
        ptr.t.set(text=f'd = {d}')
        ptr.show()
        res[d - 1].text(0).style('soft')
        s.phase(380 if slow else 200)
        got = 0
        for v in range(d, M + 1, d):
            if v > d:
                hop = _arc(s, cnt.cx(v - d), cnt.cx(v), 72)
                frames.append(hop)
            f = s.rect(cnt[v].x - 3, 75, size + 6, size + 6, fill='none', stroke=C.V, sw=2.8, rx=8, op=1)
            frames.append(f)
            s.phase(420 if slow else 220)
            if int(cnt[v].t.text):
                fly = s.cell(cnt[v].x, 78, size, size, cnt[v].t.text, 'teal', 17).hide()
                s.phase(30)
                fly.show()
                s.phase(60)
                fly.move(res[d - 1].x, 146)
                s.phase(420)
                fly.hide()
                got += int(cnt[v].t.text)
                res[d - 1].text(got)
                s.phase(240)
        assert got == len(MULT[d])
        res[d - 1].style('okfill' if got >= 2 else 'plain')
        return got

    assert check(15) == 1
    s.step('從 d = 15 開始。15 在範圍內的倍數只有自己，`counter[15]` 是 1，所以個數是 1，不足 2。')
    assert check(14) == 1
    s.step('d = 14：倍數只有 14 自己，個數是 1，不足 2。')
    for d in (13, 12, 11, 10):
        assert check(d, False) == 0
    s.step('d = 13、12、11、10：自己不在陣列中，2 倍又超過 15，個數都是 0。')
    assert check(9) == 1
    s.step('d = 9：9 在陣列中，2 × 9 = 18 已經超過 15，個數是 1，不足 2。')
    assert check(8) == 0
    s.step('d = 8：8 不在陣列中，2 × 8 = 16 已經超過 15，個數是 0。')
    assert check(7) == 2
    s.step('d = 7：依序走訪 7 與 14，兩個數都在陣列中，個數是 1 + 1 = 2。這是第一個達到 2 的 d。')
    for c in top:
        c.style('okfill' if int(c.t.text) in (7, 14) else 'dim')
    for c in cnt:
        c.style('dim')
    for v in (7, 14):
        cnt[v].style('ok')
    ptr.kids[0].set(fill=C.G)
    ptr.t.set(text='答案 7', fill=C.G)
    s.step('停止枚舉，輸出 7。它就是 14 與 7 的最大公因數。6 以下的 d 不需要再檢查。')
    return s


def _arc(s, x1, x2, y):
    """由 (x1, y) 跳到 (x2, y) 的弧線箭頭。"""
    top, mx = y - 44, (x1 + x2) / 2
    t = math.atan2(y - top, x2 - mx)
    p = [(x2 - 9 * math.cos(t + d), y - 9 * math.sin(t + d)) for d in (0.45, -0.45)]
    g = s.g(0, 0, op=1)
    g.path(f'M{num(x1)} {num(y)} Q{num(mx)} {num(top)} {num(x2)} {num(y)}', stroke=C.V, sw=2.2).tight = True
    g.path(f'M{num(p[0][0])} {num(p[0][1])} L{num(x2)} {num(y)} L{num(p[1][0])} {num(p[1][1])}', stroke=C.V, sw=2.2, cap='round', join='round')
    return g
