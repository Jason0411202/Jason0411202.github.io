from viz import *

N, X = 8, [3, 2, 4, 5, 1, 1, 5, 3]
OPS = [(2, 1, 4), (2, 5, 6), (1, 3, 1), (2, 1, 4)]
W0, GAP = 52, 6


class Bit:
    """與 AC 程式相同的 add 與 sum。"""

    def __init__(self, x):
        self.x, self.b = [0] * (N + 1), [0] * (N + 1)
        for i, v in enumerate(x, 1):
            self.x[i] = v
            self.add(i, v)

    def add(self, k, d):
        while k <= N:
            self.b[k] += d
            k += k & -k

    def sum(self, k):
        s = 0
        while k > 0:
            s += self.b[k]
            k -= k & -k
        return s


def _check():
    t, out = Bit(X), []
    for op in OPS:
        if op[0] == 1:
            t.add(op[1], op[2] - t.x[op[1]])
            t.x[op[1]] = op[2]
        else:
            out.append(t.sum(op[2]) - t.sum(op[1] - 1))
    assert out == [14, 2, 11]
    for k in range(1, N + 1):  # bit[k] 恰好是 [k - lowbit + 1, k] 的總和
        assert Bit(X).b[k] == sum(X[k - (k & -k):k])


_check()


def _base(s, x0, y0, t):
    """上方是 BIT，下方是對齊的陣列。"""
    f = s.fenwick(x0, y0, N, w=W0, gap=GAP, vals={k: t.b[k] for k in range(1, N + 1)}, index=False)
    a = s.arr(x0, f.bottom + 26, t.x[1:], size=W0, gap=GAP, h=34, fs=17)
    s.label(x0 - 14, a[1].cy, '陣列', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 14, (y0 + f.bottom) / 2, 'BIT', fs=14, fill=C.MUTED, anchor='end')
    return f, a


def cost():
    s = Scene('位置 3 從 4 改成 1 之後，前綴和有 6 格要重算，BIT 只有 bit[3]、bit[4]、bit[8] 三格要更新')
    t = Bit(X)
    x0 = 90
    old = [sum(X[:i]) for i in range(1, N + 1)]
    f = s.fenwick(x0, 0, N, w=W0, gap=GAP, vals={k: t.b[k] for k in range(1, N + 1)}, index=False)
    a = s.arr(x0, f.bottom + 26, X, size=W0, gap=GAP, h=34, fs=17)
    p = s.cells(x0, a.low + 20, old, size=W0, gap=GAP, h=34, fs=17)
    s.label(x0 - 14, f[8].cy + 70, 'BIT', fs=15, anchor='end')
    s.label(x0 - 14, a[3].cy, '陣列', fs=15, anchor='end')
    s.label(x0 - 14, p[0].cy, '前綴和', fs=15, anchor='end')
    a[3].style('on')
    new = Bit([v if i != 2 else 1 for i, v in enumerate(X)])
    hit = [k for k in range(1, N + 1) if new.b[k] != t.b[k]]
    assert hit == f.update(3) == [3, 4, 8]
    f.style(hit, 'warm')
    bad = [i for i in range(N) if i >= 2]
    for i in bad:
        p[i].style('bad')
    s.label(f.right + 16, f[8].cy + 70, f'{len(hit)} 格要更新', fs=14, fill=C.O, anchor='start', fw=600)
    s.label(f.right + 16, a[3].cy, '位置 3 改變', fs=14, fill=C.V, anchor='start', fw=600)
    s.label(f.right + 16, p[0].cy, f'{len(bad)} 格要重算', fs=14, fill=C.R, anchor='start', fw=600)
    return s


def _bits(s, x, y, k, low=None):
    """k 的四個位元。"""
    out = s.cells(x, y, list(f'{k:04b}'), size=28, gap=4, h=30, fs=17, style='plain')
    return out


def _paint(cs, k):
    low = (k & -k).bit_length() - 1
    for i, c in enumerate(cs):
        j = 3 - i
        c.text(k >> j & 1).style('warm' if k and j == low else 'soft' if k >> j & 1 else 'plain')


def _walk(kind):
    """sum(7) 或 add(3, -3) 的跳躍過程。"""
    t = Bit(X)
    up = kind == 'add'
    s = Scene('add(3, -3) 依序更新 bit[3]、bit[4]、bit[8]，恰好是所有包含位置 3 的方塊' if up else
              'sum(7) 依序取用 bit[7]、bit[6]、bit[4]，三段恰好拼成 [1, 7]')
    f, a = _base(s, 70, 0, t)
    px = f.right + 34
    s.label(px + 62, 6, 'k 的二進位', fs=13, fill=C.MUTED)
    cs = _bits(s, px, 18, 3 if up else 7)
    kv = s.var(px, 62, 'k', 3 if up else 7, w=52, namew=30)
    sv = None if up else s.var(px, 106, 's', 0, w=52, namew=30)
    return t, s, f, a, cs, kv, sv


def prefix():
    t, s, f, a, cs, kv, sv = _walk('sum')
    k, tot = 7, 0
    _paint(cs, k)
    s.step('每個方塊是一段事先算好的總和，`bit[k]` 的右端對齊位置 k，長度是 k 的最低位 1 所代表的數（橙色）。要計算前 7 個數的總和，從 k = 7 開始。')
    seg = []
    names = {7: '1', 6: '2', 4: '4'}
    while k > 0:
        low = k & -k
        for j in seg:
            f[j].style('pale')
        f[k].style('on')
        a.style(k - low + 1, k, 'soft')
        tot += t.b[k]
        sv.set(tot, 'warm')
        kv.set(k)
        _paint(cs, k)
        assert str(low) == names[k]
        nxt = k - low
        cap = f'k = {k}，取用 `bit[{k}]` = {t.b[k]}，它負責 [{k - low + 1}, {k}]，`s` 變成 {tot}。'
        cap += f'最低位的 1 代表 {low}，' + (f'減去之後 k = {nxt}，正好是下一段的右端。' if nxt else '減去之後 k = 0，結束。')
        s.step(cap)
        seg.append(k)
        k = nxt
    assert seg == [7, 6, 4] and tot == sum(X[:7]) == t.sum(7)
    for j in seg:
        f[j].style('ok')
    a.style(1, 7, 'ok')
    kv.set(0)
    _paint(cs, 0)
    sv.set(style='ok')
    s.step(f'三段 [7, 7]、[5, 6]、[1, 4] 互不重疊，恰好拼成 [1, 7]，總和 5 + 2 + 14 = {tot}。')
    return s


def update():
    t, s, f, a, cs, kv, _ = _walk('add')
    k = 3
    _paint(cs, k)
    kv.set(k)
    for y1, y2 in ((a[3].y - 3, f[3].y + f.h + 2), (f[3].y - 2, f[8].y - 12)):
        s.line(a.cx(3), y1, a.cx(3), y2, stroke=C.O, sw=2.2, dash='6 5')
    a[3].text(1).style('on')
    assert [j for j in range(1, 9) if j - (j & -j) < 3 <= j] == f.update(3)
    s.step('位置 3 由 4 改成 1，也就是增加 -3。從位置 3 往上畫一條橙色虛線，穿過的方塊都包含位置 3，總和都要加上 -3。`add` 從 k = 3 開始。')
    old = dict(enumerate(t.b))
    while k <= N:
        low = k & -k
        t.b[k] -= 3
        kv.set(k)
        _paint(cs, k)
        for j in f.update(3):
            if j < k:
                f[j].style('warm')
        f[k].text(t.b[k]).style('on')
        nxt = k + low
        s.step(f'k = {k}，`bit[{k}]` 由 {old[k]} 變成 {t.b[k]}。最低位的 1 代表 {low}，加上之後 k = {nxt}，'
               + ('是下一個包含位置 3 的方塊。' if nxt <= N else f'超過 n = {N}，結束。'))
        k = nxt
    f.style([3, 4, 8], 'ok')
    s.step('更新的三格正好是虛線穿過的三個方塊，其餘方塊都不包含位置 3，不需要改變。')
    return s


def run():
    s = Scene('範例的四筆操作：兩次區間查詢、把位置 3 改成 1、再查詢一次')
    t = Bit(X)
    f, a = _base(s, 70, 0, t)
    px = f.right + 26
    rows = []
    for i, op in enumerate(OPS):
        txt = f'{op[0]} {op[1]} {op[2]}'
        c = s.cell(px, i * 40, 74, 32, txt, 'dim', 15)
        r = s.mono(px + 84, i * 40 + 16, '', fs=17, fw=700, anchor='start', fill=C.G)
        rows.append((c, r))
    s.step('讀入範例的 8 個數，每個數呼叫一次 `add`，建立好的 BIT 如圖。右側是四筆操作，依序處理。')

    def clear():
        f.style(range(1, 9), 'plain')
        a.style(1, 8, 'idle')

    for i, op in enumerate(OPS):
        clear()
        rows[i][0].style('on')
        if i:
            rows[i - 1][0].style('pale')
        if op[0] == 2:
            l, r = op[1], op[2]
            res = t.sum(r) - t.sum(l - 1)
            qa, qb = f.query(r), f.query(l - 1)
            a.style(l, r, 'soft')
            for j in qa:
                f[j].style('bad' if j in qb else 'on')
            rows[i][1].set(text=res)
            if qb:
                both = [j for j in qa if j in qb]
                assert both == [4] and qa == [6, 4] and qb == [4]
                s.step(f'查詢 [{l}, {r}]：`sum({r})` 取用 `bit[6]` 與 `bit[4]`，`sum({l - 1})` 取用 `bit[4]`。相減時紅色的 `bit[4]` 抵銷，答案是 {t.sum(r)} - {t.sum(l - 1)} = {res}。')
            else:
                s.step(f'{"再次查詢" if i == 3 else "查詢"} [{l}, {r}]：`sum({r})` 只取用 `bit[4]` = {t.b[4]}，`sum(0)` = 0，答案是 {res}。')
        else:
            k, u = op[1], op[2]
            d = u - t.x[k]
            t.add(k, d)
            old, t.x[k] = t.x[k], u
            a[k].text(u).style('on')
            for j in f.update(k):
                f[j].text(t.b[j]).style('warm')
            assert d == -3
            s.step(f'把位置 {k} 改成 {u}：原本是 {old}，差值 {u} - {old} = {d}，呼叫 `add({k}, {d})`，`bit[3]`、`bit[4]`、`bit[8]` 都加上 {d}。')
    return s

