"""3423 Permutation Prime Sums：以大於 m 的最小質數 p，把 p - m 到 m 這一段首尾配對。"""
from viz import C, Scene


def _sieve(top):
    """與程式相同，回傳 isPrime 與每個質數標記的倍數。"""
    ok, log = [False, False] + [True] * (top - 1), []
    i = 2
    while i * i <= top:
        if ok[i]:
            log.append((i, list(range(i * i, top + 1, i))))
            for j in range(i * i, top + 1, i):
                ok[j] = False
        i += 1
    return ok, log


def _build(n):
    """與程式相同，回傳 b 與每一輪的 (m, p)。"""
    ok, _ = _sieve(2 * n)
    b, m, log = [0] * (n + 1), n, []
    while m > 0:
        p = m + 1
        while not ok[p]:
            p += 1
        assert p <= 2 * m
        for i in range(p - m, m + 1):
            b[i] = p - i
        log.append((m, p))
        m = p - m - 1
    return b, log


def _check():
    for n in range(1, 400):
        ok, _ = _sieve(2 * n)
        b, _ = _build(n)
        assert sorted(b[1:]) == list(range(1, n + 1)) and all(ok[i + b[i]] for i in range(1, n + 1))
    assert _build(5)[0][1:] == [1, 5, 4, 3, 2]
    assert _build(100000)[1][:2] == [(100000, 100003), (2, 3)]


_check()

SA, SB = [2, 1, 3, 5, 4], [5, 1, 4, 2, 3]


def fix():
    b, _ = _build(5)
    order = sorted(range(5), key=lambda i: SA[i])
    assert [SA[i] for i in order] == [1, 2, 3, 4, 5] and [SB[i] for i in order] == b[1:]
    s = Scene('把範例輸出的五個位置依 a 由小到大重新排列，a 變成 1 2 3 4 5，b 變成 1 5 4 3 2，每個位置的和不變')
    for k, (ids, title) in enumerate(((range(5), '範例輸出'), (order, '依 a 重新排列'))):
        x0 = 60 + k * 400
        s.label(x0 + 125, 10, title, fs=16, fw=700, fill=C.INK3)
        for j, i in enumerate(ids):
            x, on = x0 + j * 52, i == 0
            s.cell(x, 32, 44, 40, SA[i], 'on' if on else 'plain', fs=19)
            s.cell(x, 80, 44, 40, SB[i], 'on' if on else 'plain', fs=19)
            s.mono(x + 22, 138, SA[i] + SB[i], fs=17, fill=C.G, fw=700)
        for y, t in ((52, 'a'), (100, 'b')):
            s.mono(x0 - 18, y, t, fs=16, fill=C.MUTED)
        s.label(x0 - 18, 138, '和', fs=15, fill=C.MUTED)
    s.arrow(346, 76, 388, 76, stroke=C.LINE2, sw=2.2, head=10)
    return s


def _rows(s, n, x0, y, size, gap, sums=True):
    a = s.arr(x0, y, list(range(1, n + 1)), size=size, gap=gap, h=40, fs=18, index=False, style='plain')
    b = s.arr(x0, y + 62, [''] * n, size=size, gap=gap, h=40, fs=18, index=False, style='ghost')
    s.mono(x0 - 16, a[1].cy, 'a', fs=16, fill=C.MUTED, anchor='end')
    s.mono(x0 - 16, b[1].cy, 'b', fs=16, fill=C.MUTED, anchor='end')
    t = [s.mono(a.cx(i), y + 122, '', fs=17, fill=C.G, fw=700) for i in range(1, n + 1)] if sums else []
    lab = s.label(x0 - 16, y + 122, '和', fs=15, fill=C.MUTED, anchor='end', op=1).hide() if sums else None
    return a, b, t, lab


def pair():
    n = 13
    b, log = _build(n)
    assert log == [(13, 17), (3, 5), (1, 2)]
    s = Scene('n = 13 的三輪配對：第一輪以質數 17 把 4 到 13 首尾配對，第二輪以質數 5 配對 2 與 3，第三輪以質數 2 讓 1 與自己配對')
    a, bb, t, lab = _rows(s, n, 44, 128, 42, 8)
    title = s.label(a.cx(1) - 21, 0, '', fs=16, fw=700, fill=C.V, anchor='start')
    mid = s.line(a.cx(8.5), 26, a.cx(8.5), 178, stroke=C.O, sw=1.8, dash='5 5', op=1).hide()
    midt = s.label(a.cx(8.5), 14, 'p/2 = 8.5', fs=14, fill=C.O, op=1).hide()
    fr = a.frame(1, 0, color=C.V)
    title.set(text='尚未配對：1 到 13，m = 13')
    s.step('n = 13。`a` 固定為 1 到 13，要為每個 i 找一個 b_i，讓 i + b_i 是質數。大於 13 的最小質數是 p = 17。')
    title.set(text='m = 13，p = 17，配對 4 到 13')
    a.fit(fr, 4, 13)
    a.style(4, 13, 'soft')
    s.phase(500)
    arcs = []
    for i, j in ((4, 13), (5, 12), (6, 11), (7, 10), (8, 9)):
        assert i + j == 17
        arcs.append(a.arc(i, j, 'on', h=13 + (j - i) * 8))
    for q in arcs:
        q.hide()
    for q in arcs:
        q.show()
        s.phase(260)
    s.step('與 13 配對的數字是 17 - 13 = 4。4 到 13 這一段首尾配對：4 與 13、5 與 12，一直到 8 與 9，每一對的和都是 17。')
    mid.show()
    midt.show()
    for i in range(4, 14):
        bb[i].text(b[i]).style('soft')
    s.step('這一段以 p/2 = 8.5 為中心左右對稱，每個數字的對象都在同一段內，恰好全部配完。配對的數字互相填入 `b`。')
    mid.hide()
    midt.hide()
    for q in arcs:
        q.style('dim')
    a.style(4, 13, 'dim')
    bb.style(4, 13, 'plain')
    a.fit(fr, 2, 3)
    a.style(2, 3, 'soft')
    q = a.arc(2, 3, 'on', h=30)
    for i in (2, 3):
        bb[i].text(b[i]).style('soft')
    title.set(text='m = 3，p = 5，配對 2 到 3')
    s.step('剩下 1 到 3，所以 m = 3。大於 3 的最小質數是 5，5 - 3 = 2，把 2 與 3 配成一對。')
    q.style('dim')
    a.style(2, 3, 'dim')
    bb.style(2, 3, 'plain')
    a.fit(fr, 1, 1)
    a[1].style('soft')
    bb[1].text(b[1]).style('soft')
    title.set(text='m = 1，p = 2，1 與自己配對')
    s.step('只剩 1，m = 1。大於 1 的最小質數是 2，2 - 1 = 1，1 與自己配對，1 + 1 = 2 也是質數。')
    a.fit(fr, 1, 0)
    a.style(1, 13, 'plain')
    bb.style(1, 13, 'ok')
    lab.show()
    for i in range(1, n + 1):
        t[i - 1].set(text=i + b[i])
    title.set(text='全部配完', fill=C.G)
    s.step('全部配完。最下面一列是 i + b_i，依序是 2、5、5 與十個 17，都是質數。')
    return s


def run():
    n = 5
    b, log = _build(n)
    ok, marks = _sieve(2 * n)
    assert log == [(5, 7), (1, 2)] and marks == [(2, [4, 6, 8, 10]), (3, [9])]
    s = Scene('範例 n = 5：先篩出 10 以內的質數 2、3、5、7；以 7 配對 2 到 5，再以 2 讓 1 與自己配對，得到 b = 1 5 4 3 2')
    sv = s.arr(122, 0, list(range(2, 11)), size=42, gap=8, h=38, fs=17, first=2, index=False, style='plain')
    s.label(106, sv[2].cy, 'isPrime', fs=15, fill=C.MUTED, anchor='end', mono=True)
    a, bb, t, lab = _rows(s, n, 122, 130, 42, 8)
    title = s.label(408, 150, '', fs=16, fw=700, fill=C.V, anchor='start')
    fr = a.frame(1, 0, color=C.V)
    sv[2].style('on')
    for j in marks[0][1]:
        sv[j].style('dim')
    s.step('需要的質數不超過 2n = 10。2 是質數，把它的倍數 4、6、8、10 標記為合數。')
    sv[2].style('ok')
    sv[3].style('on')
    sv[9].style('dim')
    s.step('3 沒有被標記，是質數。從 3 × 3 = 9 開始標記，更小的倍數 6 已經被 2 標記過。')
    for j in range(2, 11):
        sv[j].style('ok' if ok[j] else 'dim')
    s.step('4 × 4 = 16 超過 10，已經沒有倍數需要標記，篩選結束。10 以內的質數是 2、3、5、7。')
    sv[7].style('okfill')
    a.fit(fr, 2, 5)
    a.style(2, 5, 'soft')
    q1, q2 = a.arc(2, 5, 'on', h=48), a.arc(3, 4, 'on', h=24)
    for i in range(2, 6):
        bb[i].text(b[i]).style('soft')
    title.set(text='m = 5，p = 7')
    s.step('m = 5，大於 5 的最小質數是 7。7 - 5 = 2，2 到 5 配成 2 與 5、3 與 4 兩對。')
    sv[7].style('ok')
    sv[2].style('okfill')
    q1.style('dim')
    q2.style('dim')
    a.style(2, 5, 'dim')
    bb.style(2, 5, 'plain')
    a.fit(fr, 1, 1)
    a[1].style('soft')
    bb[1].text(b[1]).style('soft')
    title.set(text='m = 1，p = 2')
    s.step('m = 7 - 5 - 1 = 1，只剩 1。大於 1 的最小質數是 2，1 與自己配對。')
    sv[2].style('ok')
    a.fit(fr, 1, 0)
    a.style(1, 5, 'plain')
    bb.style(1, 5, 'ok')
    lab.show()
    for i in range(1, 6):
        t[i - 1].set(text=i + b[i])
    title.set(text='')
    s.step('m = 2 - 1 - 1 = 0，全部配完。a = 1 2 3 4 5、b = 1 5 4 3 2，和依序是 2、7、7、7、7，都是質數。')
    return s
