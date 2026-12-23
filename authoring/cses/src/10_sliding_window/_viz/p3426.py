from viz import *

N, K = 8, 5
V = [3]
while len(V) < N:
    V.append((7 * V[-1] + 1) % 11)
assert V == [3, 0, 1, 8, 2, 4, 7, 6]
POW = (8, 4, 2, 1)
BW, BH, BG = 38, 32, 6
WIDE = 4 * (BW + BG) - BG


def _bit(v, j):
    """第 j 行的位元，由左到右依序代表 8、4、2、1。"""
    return v >> (3 - j) & 1


def _put(row, v, style):
    """把 v 寫成二進位：1 是實心格，0 是空心格。"""
    for j, c in enumerate(row):
        b = _bit(v, j)
        c.text(b).style(style if b else 'plain')
        if not b:
            c.t.set(fill=C.FAINT)
    return row


def _row(s, x, y, v=0, style='on'):
    return _put([s.cell(x + j * (BW + BG), y, BW, BH, '', 'plain', 17, 5) for j in range(4)], v, style)


def _clear(row):
    for c in row:
        c.text('').style('ghost')


def _mid(x, j):
    return x + j * (BW + BG) + BW / 2


def _heads(s, x, y):
    for j, b in enumerate(POW):
        s.mono(_mid(x, j), y, b, fs=14, fill=C.MUTED)


def _xor(nums):
    r = 0
    for v in nums:
        r ^= v
    return r


def undo():
    s = Scene('左邊是第一個視窗的 3 0 1 8 2 逐行 XOR 得到 8；右邊再多一列 3，兩列 3 在每一行都貢獻偶數個 1，所以結果 11 等於其餘四個數 0 1 8 2 的 XOR')
    win = V[:K]
    keep = win[1:]
    assert _xor(win) == 8 and _xor(win) ^ win[0] == _xor(keep) == 11
    H, top = 38, 76
    Y = lambda r: top + r * H
    xl, xr = 40, 372
    s.label(xl + WIDE / 2, Y(1) - 40, '第一個視窗的 5 個數', fs=15, fw=700)
    s.label(xr + WIDE / 2, Y(0) - 40, '最上面多一列離開的 3', fs=15, fw=700)
    _heads(s, xl, Y(1) - 14)
    _heads(s, xr, Y(0) - 14)
    for r, v in enumerate(win, 1):
        s.mono(xl - 16, Y(r) + BH / 2, v, fs=17, fw=600)
        _row(s, xl, Y(r), v)
    for r, v in enumerate([win[0]] + win):
        s.mono(xr - 16, Y(r) + BH / 2, v, fs=17, fw=600, fill=C.R if r < 2 else C.INK)
        _row(s, xr, Y(r), v, 'badfill' if r < 2 else 'on')
    yl = Y(6) + 2
    for x in (xl, xr):
        s.line(x - 28, yl, x + WIDE + 6, yl, stroke=C.LINE2, sw=1.8)
    for j in range(4):
        n = sum(_bit(v, j) for v in win)
        m = sum(_bit(v, j) for v in keep)
        two = 2 * _bit(win[0], j)
        assert n % 2 == _bit(_xor(win), j) and (two + m) % 2 == m % 2 == _bit(_xor(keep), j)
        s.mono(_mid(xl, j), yl + 18, n, fs=16, fill=C.INK3)
        for d, t, color in ((-11, two, C.R), (0, '+', C.MUTED), (11, m, C.V)):
            s.mono(_mid(xr, j) + d, yl + 18, t, fs=16, fill=color, fw=600)
    s.label((xl + WIDE + xr - 28) / 2 + 2, yl + 18, '每一行 1 的個數', fs=14, fill=C.MUTED)
    yr = yl + 38
    _row(s, xl, yr, _xor(win), 'okfill')
    _row(s, xr, yr, _xor(keep), 'okfill')
    s.mono(xl + WIDE + 14, yr + BH / 2, f'= {_xor(win)}', fs=18, fw=700, anchor='start', fill=C.G)
    s.mono(xr + WIDE + 14, yr + BH / 2, f'= {_xor(keep)}', fs=18, fw=700, anchor='start', fill=C.G)
    s.arrow(xl + WIDE + 64, yr + BH / 2, xr - 14, yr + BH / 2, stroke=C.R, sw=2)
    s.mono((xl + WIDE + 64 + xr - 14) / 2, yr + BH / 2 + 16, 'XOR 3', fs=15, fill=C.R, fw=700)

    def side(r1, r2, color, lines):
        x, y1, y2 = xr + WIDE + 8, Y(r1) + 3, Y(r2) + BH - 3
        s.path(f'M{x} {y1} h7 V{y2} h-7', stroke=color, sw=1.8, join='round')
        for k, t in enumerate(lines):
            s.label(x + 18, (y1 + y2) / 2 + (k - (len(lines) - 1) / 2) * 20, t, fs=14, fill=color, anchor='start', fw=500)

    side(0, 1, C.R, ['兩列相同，每一行', '有 0 個或 2 個 1'])
    side(2, 5, C.V, ['結果只由這 4 個', '數決定'])
    return s


def run():
    s = Scene('範例 3 0 1 8 2 4 7 6、k = 5 的視窗 XOR 值：每一步把 cur 與加入的元素、離開的元素逐行 XOR，四個視窗依序是 8、15、8、15，全部 XOR 起來是 0')
    a = s.arr(60, 54, V, size=52, gap=10, first=0, name='v', style='dim', fs=22)
    p = a.pointer(0, 'i').hide()
    f = a.frame(0, 0).hide()
    x, y = 158, 208
    _heads(s, x, y - 14)
    lab = [s.label(x - 14, y + d + BH / 2, t, fs=15, anchor='end', fill=q, fw=600)
           for d, t, q in ((0, '原本的 cur', C.V), (38, '加入', C.O), (76, '離開', C.R), (128, '新的 cur', C.V))]
    rows = [_row(s, x, y + d) for d in (0, 38, 76, 128)]
    dec = [s.mono(x + WIDE + 14, y + d + BH / 2, '', fs=17, anchor='start', fw=600, fill=q)
           for d, q in ((0, C.V), (38, C.O), (76, C.R), (128, C.V))]
    s.line(x - 104, y + 116, x + WIDE + 6, y + 116, stroke=C.LINE2, sw=1.8)
    s.label(404, 222, '每個視窗的 XOR 值', fs=13, fill=C.MUTED, anchor='start')
    t = s.cells(404, 236, [''] * (N - K + 1), size=46, gap=8, style='ghost', h=38, fs=18)
    va = s.var(404, 304, 'ans', 0, w=64, h=38, namew=46, style='idle')

    def fill(r, v, style):
        _put(rows[r], v, style)
        dec[r].set(text=f'= {v}')

    def wipe(r):
        _clear(rows[r])
        dec[r].set(text='')

    for r in range(3):
        wipe(r)
    fill(3, 0, 'on')
    s.step('上排是範例的元素，之後以紫框標出視窗。下方把數寫成二進位，實心格是 1。上面三列在同一行有奇數個 1 時，新的 `cur` 在這一行是 1，否則是 0。')
    cur = ans = 0
    vals = []
    for i, v in enumerate(V):
        # 上一步的結果移到最上面一列，成為原本的 cur
        va.set(style='idle')
        if i:
            a[i - 1].style('soft')
        if i > K:
            a[i - 1 - K].style('dim')
        if i >= K:
            t[i - K].style('pale')
        old = cur
        fill(0, old, 'on')
        for r in (1, 2, 3):
            wipe(r)
        lab[1].set(text='加入')
        lab[2].set(text='離開')
        s.phase(380)
        a.point(p, i).show()
        a[i].style('warm')
        a.fit(f, max(0, i - K), i)
        lab[1].set(text=f'加入 v[{i}]')
        fill(1, v, 'warmfill')
        cur ^= v
        s.phase(620 if i >= K - 1 else 420)
        if i >= K:
            u = V[i - K]
            a[i - K].style('bad')
            lab[2].set(text=f'離開 v[{i - K}]')
            fill(2, u, 'badfill')
            cur ^= u
            s.phase(620)
            a.fit(f, i - K + 1, i)
        fill(3, cur, 'on')
        assert cur == _xor(V[max(0, i - K + 1):i + 1])
        if i < K - 2:
            s.phase(420)
            continue
        if i == K - 2:
            s.step(f'i = 0 到 3：依序把 3、0、1、8 XOR 進 `cur`，畫面是加入 8 之後的結果 {cur}。視窗還沒湊滿 5 個，沒有元素離開。')
            continue
        s.phase(520)
        vals.append(cur)
        t[i - K + 1].text(cur).style('soft')
        o2 = ans
        ans ^= cur
        va.set(ans, 'warm')
        two = [str(POW[j]) for j in range(4) if _bit(old, j) + _bit(v, j) + (_bit(V[i - K], j) if i >= K else 0) == 2]
        one = [j for j in range(4) if _bit(old, j) + _bit(v, j) + (_bit(V[i - K], j) if i >= K else 0) == 1]
        if i == K - 1:
            assert two == ['2']
            cap = f'i = {i}：加入橙色的 {v}。標示 2 的那一行有兩個 1，變成 0，所以 `cur` = {cur:04b}，也就是 {cur}。視窗第一次湊滿，`ans` = {o2} XOR {cur} = {ans}。'
        elif len(one) == 4:
            cap = f'i = {i}：加入橙色的 {v}，離開的是紅色的 {V[i - K]}。每一行都只有一個 1，`cur` = {cur:04b}，也就是 {cur}。`ans` = {o2} XOR {cur} = {ans}。'
        else:
            assert two == ['4', '2', '1'] and len(one) == 1
            cap = f'i = {i}：加入橙色的 {v}，離開的是紅色的 {V[i - K]}。{"、".join(two)} 三行各有兩個 1，變成 0，`cur` = {cur:04b}，也就是 {cur}。`ans` = {o2} XOR {cur} = {ans}。'
        s.step(cap)
    assert vals == [8, 15, 8, 15] and ans == 0
    p.hide()
    f.hide()
    for c in a:
        c.style('dim')
    for r in (0, 1, 2):
        wipe(r)
    lab[1].set(text='加入')
    lab[2].set(text='離開')
    for w, c in enumerate(t):
        c.style('soft' if vals[w] == 8 else 'teal')
    va.set(ans, 'ok')
    s.step('四個視窗的 XOR 值依序是 8、15、8、15。兩個紫色的 8 互相抵消，兩個青色的 15 也互相抵消，所以 `ans` = 0，與範例的輸出相同。')
    return s
