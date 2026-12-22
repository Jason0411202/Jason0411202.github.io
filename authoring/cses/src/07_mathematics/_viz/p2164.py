from viz import *


def _solve(n, k):
    """回傳 (第 k 個被移除的編號, 每一層的 (n, k))，寫法與 AC 程式相同。"""
    m = (n + 1) // 2
    if k <= m:
        return (2 * k if 2 * k <= n else 1), [(n, k)]
    j, path = _solve(n // 2, k - m)
    return (2 * j - 1 if n % 2 == 0 else 2 * j + 1), [(n, k)] + path


def _play(n):
    """逐一模擬，依序回傳 (跳過的人, 移除的人)。"""
    q, out = list(range(1, n + 1)), []
    while q:
        q.append(q.pop(0))
        out.append((q[-1], q.pop(0)))
    return out


def circle():
    n = 7
    moves = _play(n)
    order = [b for _, b in moves]
    assert order == [2, 4, 6, 1, 5, 3, 7] == [_solve(n, k)[0] for k in range(1, n + 1)]
    first = (n + 1) // 2
    s = Scene('7 個小孩圍成一圈，跳過一個、移除下一個：第一圈移除 2、4、6、1，剩下的 3、5、7 重新編號為 1、2、3，就是 3 個人的同一個遊戲')
    cx, cy, R, r = 132, 150, 100, 23
    at = lambda v, d=0: (cx + (R + d) * math.sin(2 * math.pi * (v - 1) / n), cy - (R + d) * math.cos(2 * math.pi * (v - 1) / n))
    s.circle(cx, cy, R, fill='none', stroke=C.LINE, sw=2)
    seat = {}
    for v in range(1, n + 1):
        x, y = at(v)
        s.circle(x, y, r, fill=C.PAPER2, stroke=C.PAPER3, sw=1.2)
        seat[v] = s.cell(x - r, y - r, 2 * r, 2 * r, v, 'plain', 19, r)
    skip = s.label(cx, cy - 13, '', fs=16, fill=C.V, fw=700)
    out = s.label(cx, cy + 13, '', fs=16, fill=C.O, fw=700)
    x0 = 316
    a = s.arr(x0, 76, [''] * n, size=44, gap=8, style='ghost', fs=19)
    s.label(x0, 24, '被移除的順序', fs=15, fw=700, anchor='start')
    s.mono(x0 - 14, a.y + 56, 'k', fs=15, fill=C.MUTED, anchor='end')
    b1 = a.brace(1, first, f'第一圈移除 {first} 人', down=False, color=C.O, fs=14).hide()
    b2 = a.brace(first + 1, n, '新遊戲', down=False, color=C.T, fs=14).hide()
    new = {}
    for j, v in enumerate(sorted(order[first:]), 1):
        x, y = at(v, 41)
        new[v] = (j, s.label(x, y, f'新 {j}', fs=14, fill=C.T, fw=700).hide())
    nk = [s.mono(a.cx(first + i), a.y + 78, i, fs=15, fill=C.T, fw=700).hide() for i in range(1, n - first + 1)]
    nkt = s.label(a.cx(first + 1) - 34, a.y + 78, '在新遊戲中是第幾個', fs=13, fill=C.T, anchor='end').hide()
    seat[1].style('on')
    skip.set(text='從 1 號開始')
    s.step('7 個小孩圍成一圈，從 1 號開始順時針前進：跳過一個（紫）、移除下一個（橙），直到沒有人。右邊依序記錄被移除的人，k 是第幾個被移除。')

    def remove(i):
        """第 i 次移除（從 1 起算）：跳過的人標紫色，移除的人移到右邊。"""
        sk, rm = moves[i - 1]
        for v in seat:
            if v in order[i - 1:]:
                seat[v].style('teal' if i > first else 'plain')
        seat[sk].style('on')
        tag = (lambda v: f'新 {new[v][0]}') if i > first else str
        skip.set(text=f'跳過{" " if i <= first else ""}{tag(sk)}' if sk != rm else '')
        out.set(text='')
        s.phase(420)
        seat[rm].style('warmfill')
        out.set(text=f'移除{" " if i <= first else ""}{tag(rm)}')
        s.phase(420)
        fly = s.cell(seat[rm].x, seat[rm].y, 2 * r, 2 * r, rm, 'warmfill', 19, r).hide()
        s.phase(30)
        fly.show()
        seat[rm].hide()
        s.phase(40)
        fly.move(a.cx(i) - r, a.y + 22 - r)
        s.phase(520)
        fly.hide()
        a[i].text(rm).style('warm' if i <= first else 'teal')
        if i > first:
            new[rm][1].hide()

    remove(1)
    s.step('跳過 1，移除 2。2 是第 1 個被移除的人。')
    remove(2)
    s.step('跳過 3，移除 4。')
    remove(3)
    s.step('跳過 5，移除 6。到目前為止都在移除偶數，第 k 個被移除的就是 2k。')
    remove(4)
    b1.show()
    s.step('跳過 7，下一個人繞回開頭，移除的是 1。第一圈到此結束，共移除 (7 + 1) / 2 = 4 人。')
    skip.set(text='')
    out.set(text='')
    for v in new:
        seat[v].style('teal')
        new[v][1].show()
    seat[7].style('teal')
    b2.show()
    nkt.show()
    for t in nk:
        t.show()
    s.step('剩下 3、5、7。接下來從 3 開始，同樣跳過一個、移除下一個。把三人重新編號為 1、2、3，就是 n = 3 的同一個遊戲。')
    remove(5)
    s.step('新遊戲的第 1 個：跳過新 1，移除新 2，也就是原本的 5。')
    remove(6)
    s.step('新遊戲的第 2 個：跳過新 3，繞回開頭，移除新 1，也就是原本的 3。')
    remove(7)
    skip.set(text='')
    s.step('最後剩下新 3，也就是原本的 7。完整的移除順序是 2、4、6、1、5、3、7。')
    out.set(text='')
    k = 6
    j = _solve(n // 2, k - first)[0]
    assert _solve(n, k)[0] == 2 * j + 1 == 3
    a[k].style('okfill')
    a.frame(k, k)
    y = 226
    chain = [('k = 6', 'soft', 66), (f'新遊戲第 {k - first} 個', 'teal', 110), (f'新編號 {j}', 'teal', 74), ('原編號 3', 'okfill', 82)]
    x = x0 - 24
    for q, (txt, st, w) in enumerate(chain):
        s.cell(x, y - 16, w, 32, txt, st, 14, 16)
        if q < len(chain) - 1:
            s.arrow(x + w + 4, y, x + w + 18, y, stroke=C.INK3, sw=1.8, head=6)
        x += w + 22
    s.step('例如 k = 6：第一圈已經移除 4 人，所以要找新遊戲的第 6 - 4 = 2 個。這個人的新編號是 1，換回原編號就是 3。')
    return s


def renumber():
    s = Scene('n = 6 時剩下 1、3、5，新編號 j 對應原編號 2j - 1；n = 7 時 1 也被移除，剩下 3、5、7，新編號 j 對應原編號 2j + 1')
    size, gap, x0 = 44, 10, 92
    for q, n in enumerate((6, 7)):
        y = 30 + q * 164
        left = sorted(b for _, b in _play(n)[(n + 1) // 2:])
        s.mono(x0 - 26, y + size / 2, f'n = {n}', fs=17, fw=700, anchor='end')
        a = s.arr(x0, y, list(range(1, n + 1)), size=size, gap=gap, index=False, fs=18)
        for i in range(1, n + 1):
            a[i].style('teal' if i in left else 'dim')
        s.label(x0 - 26, y + 104, '新編號 j', fs=14, fill=C.T, anchor='end', fw=600)
        for j, v in enumerate(left, 1):
            assert v == (2 * j - 1 if n % 2 == 0 else 2 * j + 1)
            s.cell(a[v].x + 4, y + 86, 36, 36, j, 'tealfill', 17, 18)
            s.arrow(a.cx(v), y + 83, a.cx(v), y + size + 5, stroke=C.T, sw=2.2)
        x = 494
        s.label(x, y + 16, '原編號 =', fs=16, fw=600, anchor='start', fill=C.G)
        s.mono(x + 76, y + 16, '2j - 1' if n % 2 == 0 else '2j + 1', fs=20, fw=700, anchor='start', fill=C.G)
        s.label(x, y + 42, '新遊戲從原本的 1 開始' if n % 2 == 0 else '1 也被移除，從 3 開始', fs=14, fill=C.INK3, anchor='start')
        j = 2
        s.mono(x, y + 104, f'j = 2：2 × 2 {"-" if n % 2 == 0 else "+"} 1 = {left[j - 1]}', fs=15, fill=C.MUTED, anchor='start')
    s.line(20, 178, 690, 178, stroke=C.LINE, dash='4 5')
    return s


def run():
    N, K = 1337, 1313
    ans, path = _solve(N, K)
    assert ans == 1107 and len(path) == 6
    res = [_solve(n, k)[0] for n, k in path]
    s = Scene('n = 1337、k = 1313 的遞迴：每一層的橫條是移除順序，第 k 個落在右半就放大右半，落到左半時直接算出 34，再往上換回原編號得到 1107')
    x0, w, h, dy = 116, 340, 28, 56
    Y = lambda i: 40 + i * dy
    s.label(x0, 14, '由左到右是移除的順序', fs=14, fill=C.MUTED, anchor='start')
    s.label(646, 14, '第 k 個的編號', fs=14, fill=C.MUTED)
    lv = []

    def level(i):
        """畫出第 i 層：前一層的右半放大成這一層的整條。"""
        n, k = path[i]
        m = (n + 1) // 2
        y, mid = Y(i), x0 + w * m / n
        zoom = None
        if i:
            pn, pk = path[i - 1]
            pm = x0 + w * ((pn + 1) // 2) / pn
            py = Y(i - 1) + h
            zoom = s.path(f'M{num(pm)} {num(py)} L{num(x0 + w)} {num(py)} L{num(x0 + w)} {num(y)} L{num(x0)} {num(y)} Z', fill=C.TL, stroke='none', sw=0, op=0)
            full = s.rect(pm, Y(i - 1), x0 + w - pm, h, fill=C.TL, stroke=C.T, sw=1.6, rx=4, op=0)
            s.phase(30)
            full.show()
            s.phase(60)
            full.set(x=x0, y=y, width=w)
            zoom.show(0.5)
            s.phase(620)
        else:
            full = s.rect(x0, y, w, h, fill=C.TL, stroke=C.T, sw=1.6, rx=4)
        left = s.rect(x0, y, mid - x0, h, fill=C.OL, stroke=C.O, sw=1.6, rx=4)
        tl = s.label(x0 + 10, y + h / 2, f'第一圈 {m} 人', fs=13, fill=C.O, anchor='start', fw=600)
        tr = s.label(mid + 9, y + h / 2, f'剩 {n - m} 人', fs=13, fill=C.T, anchor='start', fw=600)
        s.mono(x0 - 14, y + 5, f'n = {n}', fs=15, anchor='end', fw=600)
        s.mono(x0 - 14, y + 24, f'k = {k}', fs=15, anchor='end', fill=C.V, fw=700)
        xk = x0 + w * k / n
        mark = s.g(xk, y)
        mark.line(0, -4, 0, h - 1, stroke=C.V, sw=3.4)
        mark.path('M0 -3 L-6 -13 L6 -13 Z', fill=C.V, stroke='none', sw=0)
        lv.append((full, left, tl, tr))
        return n, k, m

    n, k, m = level(0)
    s.step(f'橫條由左到右是第 1 到第 {n} 個被移除的人。橙色是第一圈移除的 {m} 人，青色是剩下的 {n - m} 人。紫線標出要找的第 {k} 個。')
    for i in range(1, len(path)):
        pn, pk = path[i - 1]
        pm = (pn + 1) // 2
        assert pk > pm and pn - pk == N - K
        n, k, m = level(i)
        s.step(f'{pk} 大於 {pm}，紫線在右半。右半的 {n} 人就是新遊戲，放大成一整條，要找其中第 {pk} - {pm} = {k} 個。')
    cells = [None] * len(path)

    def back(i, text, note):
        y = Y(i)
        s.label(480, y + 4, note, fs=13, fill=C.MUTED, anchor='start')
        s.mono(480, y + 23, text, fs=15, anchor='start', fw=600)
        if i < len(path) - 1:
            s.arrow(646, Y(i + 1) - 3, 646, y + 33, stroke=C.G, sw=2.2)
        cells[i] = s.cell(613, y - 1, 66, 30, res[i], 'okfill', 17)

    last = len(path) - 1
    n, k = path[last]
    assert k <= (n + 1) // 2 and 2 * k <= n
    back(last, f'2 × {k} = {res[last]}', '在第一圈')
    s.step(f'{k} 不超過 {(n + 1) // 2}，紫線在左半，也就是第一圈就被移除，編號是 2 × {k} = {res[last]}。遞迴到此停止。')
    for i in range(last - 1, -1, -1):
        n, j = path[i][0], res[i + 1]
        odd = n % 2
        assert res[i] == (2 * j + 1 if odd else 2 * j - 1)
        cells[i + 1].style('ok')
        back(i, f'2 × {j} {"+" if odd else "-"} 1', f'n 是{"奇" if odd else "偶"}數')
        tail = '這就是範例的答案。' if i == 0 else ''
        s.step(f'往上一層：n = {n} 是{"奇" if odd else "偶"}數，新編號 {j} 換回原編號 2 × {j} {"+" if odd else "-"} 1 = {res[i]}。{tail}')
    return s
