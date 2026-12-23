from viz import *

X = [2, 9, 1, 2, 7]
QS = [(2, 4), (4, 4), (1, 5)]
OUT = [4, 1, 6]
N = len(X)


def _lg(v):
    """二進位最高位的 1 在第幾位，與 __lg 相同。"""
    return v.bit_length() - 1


def _brute(coins):
    """直接列出所有湊得出的金額，回傳湊不出的最小正整數。"""
    got = {0}
    for c in coins:
        got |= {v + c for v in got}
    return next(v for v in range(1, sum(coins) + 2) if v not in got)


def _events():
    """依 AC 程式的順序逐組處理，回傳 (k, 查詢, 這一組在區間內的硬幣, 處理前的 s, 處理後的 s, 是否停止)。"""
    s, done, out = [0] * len(QS), [False] * len(QS), []
    for k in range(30):
        for i, (a, b) in enumerate(QS):
            if done[i]:
                continue
            c = [v for v in X[a - 1:b] if _lg(v) == k]
            t = s[i]
            if c and min(c) > t + 1:
                done[i] = True
            else:
                s[i] += sum(c)
            out.append((k, i, c, t, s[i], done[i]))
    assert [v + 1 for v in s] == OUT == [_brute(X[a - 1:b]) for a, b in QS]
    return out


EV = _events()
for _k in range(1, 8):  # 一組中最小的面額 c 加得進去，整組就都加得進去
    for _c in range(1 << _k, 2 << _k):
        for _s in range(_c - 1, 4 << _k):
            assert _s + _c >= (2 << _k) - 1


def _coin(s, x, y, v, style='plain', r=17, fs=16):
    g = s.g(x, y)
    g.c = g.circle(0, 0, r)
    g.t = g.mono(0, 0, v, fs=fs, fw=700)
    return _paint(g, style)


def _paint(g, style):
    fill, stroke, tx, sw = STYLES[style]
    g.c.set(fill=fill, stroke=stroke, sw=sw)
    g.t.set(fill=tx)
    return g


def greedy():
    coins = sorted(X[1:4])
    assert coins == [1, 2, 9]
    s = Scene('面額 1、2、9：加入 1 湊得出 0 到 1，加入 2 湊得出 0 到 3，面額 9 從 9 開始，空出 4')
    w, gap, x0, last = 37, 4, 104, 12
    cx = lambda v: x0 + v * (w + gap)
    t = 0
    for r, c in enumerate(coins):
        y = r * 56
        ok = c <= t + 1
        s.label(30, y + w / 2, '加入', fs=15, fw=600)
        _coin(s, 70, y + w / 2, c, 'on')
        for v in range(last + 1):
            new = c <= v <= t + c
            s.cell(cx(v), y, w, w, v, 'ok' if v <= t else 'badfill' if not ok and v == t + 1 else 'teal' if new else 'ghost', 16)
        if ok:
            t += c
        s.label(cx(last) + w + 14, y + w / 2, f's = {t}' if ok else f'答案 {t + 1}', fs=16, fw=700, fill=C.INK if ok else C.G, anchor='start')
    assert t + 1 == OUT[0]
    return s


def group():
    k, coins, t = 2, [4, 6, 7], 3
    c, hi = min(coins), (2 << k) - 1
    assert c <= t + 1 and all(_lg(v) == k for v in coins) and t + c == hi == 7
    s = Scene('面額 1 到 15 分成四組，第 2 組是 4 到 7。原本湊得出 1 到 3，加入 4 之後湊得出 1 到 7，蓋住整個第 2 組')
    w, gap, x0, last = 31, 6, 100, 15
    cx = lambda v: x0 + (v - 1) * (w + gap) + w / 2
    ys = (94, 194)
    for g in range(4):
        a, b = 1 << g, (2 << g) - 1
        assert _lg(a) == _lg(b) == g and (g == 3 or _lg(b + 1) == g + 1)
        s.brace(cx(a) - w / 2 + 1, cx(b) + w / 2 - 1, 28, f'第 {g} 組', down=False, color=C.V if g == k else C.INK3, fs=14, fw=700)
    s.rect(cx(1 << k) - (w + gap) / 2, 36, (hi - (1 << k) + 1) * (w + gap), ys[1] + w - 28, fill='none', stroke=C.V, sw=2.2, rx=9, dash='7 5')
    for r, y in enumerate(ys):
        s.label(x0 - 14, y + w / 2, f'加入 {c} 之後' if r else '加入之前', fs=15, fw=600, anchor='end')
        for v in range(1, last + 1):
            s.cell(cx(v) - w / 2, y, w, w, v, 'ok' if v <= t else 'teal' if r and v <= t + c else 'ghost', 16)
        s.label(cx(last) + w / 2 + 14, y + w / 2, f's = {t + c if r else t}', fs=16, fw=700, anchor='start')
        for v in coins:
            _coin(s, cx(v), y - 23, v, 'on' if v == c else 'soft', r=15)
    return s


def run():
    s = Scene('範例的三筆查詢逐組處理：最小的面額不超過 s + 1 就加入整組，否則停止，答案依序是 4、1、6')
    arr = s.arr(112, 30, X, size=46, gap=14, h=40, fs=18, style='dim')
    s.label(100, arr[1].cy, '硬幣', fs=14, fill=C.MUTED, anchor='end')
    s.label(100, 82, '編號', fs=13, fill=C.MUTED, anchor='end')
    for i in range(1, N + 1):
        s.label(arr.cx(i), 14, f'第 {_lg(X[i - 1])} 組', fs=13, fill=C.INK3)
    frame = arr.frame(1, 1, pad=5).hide()
    tx = arr.cx(N) + 52
    title = s.label(tx, 40, '', fs=18, fill=C.V, fw=700, anchor='start')
    rng = s.label(tx, 64, '', fs=14, fill=C.V, anchor='start')
    x0, w, gap, last = 112, 33, 4, 10
    cx = lambda v: x0 + (v - 1) * (w + gap) + w / 2
    row = []
    for i, (a, b) in enumerate(QS):
        y = 138 + i * 76
        chip = s.cell(10, y, 82, w, f'[{a}, {b}]', 'dim', 16)
        amt = {v: s.cell(cx(v) - w / 2, y, w, w, v, 'warm' if v == 1 else 'ghost', 15) for v in range(1, last + 1)}
        nx = cx(last) + w / 2 + 16
        row.append({'y': y, 'chip': chip, 'amt': amt, 'n1': s.label(nx, y + 5, '', fs=15, fill=C.MUTED, fw=600, anchor='start'),
                    'n2': s.label(nx, y + 27, 's = 0', fs=16, fill=C.INK, fw=700, anchor='start')})
    s.step('上排是範例的 5 枚硬幣，上方標出組別。下面每一列是一筆查詢，格子是金額，綠色是已經湊得出的 1 到 s，橙色是下一個金額 s + 1。一開始 s = 0，沒有綠色的格子。')
    tmp, val, fin = [], [0] * len(QS), [False] * len(QS)

    def paint(i):
        for v, c in row[i]['amt'].items():
            c.style('ok' if v <= val[i] else ('badfill' if fin[i] else 'warm') if v == val[i] + 1 else 'ghost')

    def rest():
        for o in tmp:
            o.hide()
        tmp.clear()
        frame.hide()
        for i, r in enumerate(row):
            paint(i)
            r['chip'].style('ok' if fin[i] else 'dim')
            if not fin[i]:
                r['n1'].set(text='')
                r['n2'].set(text=f's = {val[i]}')

    def act(k, i, c, before, after, stop):
        """第 k 組對第 i 筆查詢的處理：框出區間、放上硬幣，再比較或加入。"""
        r, (a, b) = row[i], QS[i]
        for p in range(1, N + 1):
            arr[p].style(('on' if a <= p <= b else 'soft') if _lg(X[p - 1]) == k else 'dim')
        for j, o in enumerate(row):
            if j != i and not fin[j]:
                o['chip'].style('dim')
        r['chip'].style('on')
        arr.fit(frame, a, b)
        s.phase(620)
        if not c:
            r['n1'].set(text='沒有這一組的硬幣', fill=C.MUTED)
            return
        for j, v in enumerate(c):
            tmp.append(_coin(s, cx(v) + (j - (len(c) - 1) / 2) * 24, r['y'] - 14, v, 'on', r=11.5, fs=14))
        m = min(c)
        r['n1'].set(text=f'{m} {">" if stop else "≤"} {before} + 1', fill=C.R if stop else C.G)
        s.phase(620)
        if stop:
            fin[i] = True
            paint(i)
            r['n2'].set(text=f'答案 {before + 1}', fill=C.G)
        else:
            val[i] = after
            paint(i)
            for v in range(before + 1, after + 1):
                r['amt'][v].style('teal')
            r['n2'].set(text=f's = {before} + {sum(c)} = {after}')

    caps = {(0, 0): '第 0 組只有編號 3 的 1，在查詢 [2, 4] 的紫框內。右側的比較 1 ≤ 0 + 1 成立，可以加入，s 變成 1，青色是新增的金額。',
            (0, 2): '查詢 [4, 4] 的區間內沒有第 0 組的硬幣，s 不變。查詢 [1, 5] 包含編號 3 的 1，同樣加入，s 變成 1。',
            (1, 0): '第 1 組是編號 1 與 4 的 2，查詢 [2, 4] 只包含編號 4 的那一枚。2 ≤ 1 + 1 成立，加入之後 s = 1 + 2 = 3。',
            (1, 1): '查詢 [4, 4] 的 s 是 0，2 > 0 + 1，硬幣落在紅色的 1 右邊，1 湊不出來。貪心停止，答案是 1。',
            (1, 2): '查詢 [1, 5] 包含兩枚 2。只比較最小的面額，2 ≤ 1 + 1 成立，整組一次加入，總和是 2 + 2 = 4，s = 1 + 4 = 5。',
            (2, 2): '第 2 組只有編號 5 的 7。查詢 [2, 4] 不包含它，s 不變。查詢 [1, 5] 的 7 > 5 + 1，硬幣落在紅色的 6 右邊，答案是 6。',
            (3, 0): '第 3 組只有編號 2 的 9，只剩查詢 [2, 4] 還沒完成。9 > 3 + 1，硬幣落在紅色的 4 右邊，答案是 4。'}
    prev, fresh, used = -1, True, []
    for k, i, c, before, after, stop in EV:
        if k > max(_lg(v) for v in X):
            assert not c
            continue
        if fresh:
            rest()
        if k != prev:
            title.set(text=f'處理第 {k} 組')
            rng.set(text='面額 1' if k == 0 else f'面額 {1 << k} 到 {(2 << k) - 1}')
            prev = k
        act(k, i, c, before, after, stop)
        fresh = (k, i) in caps
        if fresh:
            used.append((k, i))
            s.step(caps[k, i])
        else:
            s.phase(620)
    assert used == list(caps) and [v + 1 for v in val] == OUT and all(fin)
    rest()
    for p in range(1, N + 1):
        arr[p].style('dim')
    title.set(text='')
    rng.set(text='')
    s.step(f'第 4 組以後沒有硬幣，三筆查詢都已經停止。答案是停止時的 s + 1，也就是紅色的格子，依序是 {"、".join(map(str, OUT))}。')
    return s


def pack():
    k = 1
    pre, line, psum = [], [], [0]
    for v in X:
        pre.append(len(line))
        if _lg(v) == k:
            line.append(v)
            psum.append(psum[-1] + v)
    pre.append(len(line))
    assert (pre, line, psum) == ([0, 1, 1, 1, 2, 2], [2, 2], [0, 2, 4])
    s = Scene('取出第 1 組的兩枚 2 排成一列，preCount 是 0、1、1、1、2、2，查詢 [1, 4) 對應到這一列的 [1, 2)')
    w, gap, x0, h = 52, 22, 128, 42
    bx = lambda i: x0 + i * (w + gap) - gap / 2          # 第 i 條分隔線
    y1, yp, y2, ys = 34, 104, 200, 268
    s.label(x0 - 34, 14, '分隔線 i', fs=13, fill=C.MUTED, anchor='end')
    s.mono(x0 - 34, y1 + h / 2, 'x[i]', fs=15, fill=C.MUTED, anchor='end')
    s.mono(x0 - 34, yp + 15, 'preCount[i]', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 34, y2 + h / 2, '第 1 組的硬幣', fs=14, fill=C.MUTED, anchor='end')
    s.mono(x0 - 34, ys + 15, 'preSum', fs=14, fill=C.MUTED, anchor='end')
    top, cnt, sm = {}, {}, {}
    for i in range(N + 1):
        s.line(bx(i), 24, bx(i), yp - 3, stroke=C.LINE2, sw=1.6)
        top[i] = s.mono(bx(i), 14, i, fs=14, fill=C.MUTED, fw=700)
        cnt[i] = s.cell(bx(i) - 16, yp, 32, 30, '', 'plain', 16)
    coins = {i: s.cell(x0 + i * (w + gap), y1, w, h, v, 'soft' if _lg(v) == k else 'dim', 18) for i, v in enumerate(X)}
    for i in range(3):
        s.line(bx(i), y2 - 8, bx(i), ys - 3, stroke=C.LINE2, sw=1.6)
        s.mono(bx(i), y2 - 18, i, fs=14, fill=C.MUTED, fw=700)
        sm[i] = s.cell(bx(i) - 16, ys, 32, 30, '', 'plain', 16)
    for i in range(2):
        s.rect(x0 + i * (w + gap), y2, w, h, fill='none', stroke=C.PAPER3, sw=1.4, rx=6, dash='5 4')
    sm[0].text(0)
    fr = [s.rect(0, yy - 5, 10, h + 10, fill='none', stroke=C.V, sw=2.6, rx=9, op=1).hide() for yy in (y1, y2)]
    s.step('上排是範例的硬幣，程式改從 0 開始編號，淺紫色是第 1 組的兩枚 2。直線是硬幣之間的分隔線，編號 0 到 5，第 i 條分隔線的左邊恰好有 i 枚硬幣。')
    m, got = 0, []

    def rest():
        for c in cnt.values():
            c.style('plain')
        for c in sm.values():
            c.style('plain')
        for c in got:
            c.style('teal')
        for f in fr:
            f.hide()

    def scan(i):
        nonlocal m
        cnt[i].text(pre[i]).style('warm')
        assert pre[i] == m
        if i < N and _lg(X[i]) == k:
            s.phase(480)
            c = s.cell(coins[i].x, y1, w, h, X[i], 'warm', 18).hide()
            s.phase(30)
            c.show()
            c.move(x0 + m * (w + gap), y2)
            coins[i].style('teal')
            got.append(c)
            s.phase(520)
            m += 1
            sm[m].text(psum[m]).style('warm')

    scan(0)
    s.step('由左往右掃描，橙色是剛填入的值。最左邊的分隔線之前沒有硬幣，`preCount[0]` = 0。`x[0]` 屬於第 1 組，取出放在下排的第一格，`preSum` 是下排的前綴和。')
    rest()
    for i in (1, 2):
        scan(i)
        s.phase(420)
    s.step('`preCount[1]` = 1，代表前 1 枚中有 1 枚屬於第 1 組。`x[1]` = 9 不屬於第 1 組，不取出，所以 `preCount[2]` 仍然是 1。')
    rest()
    scan(3)
    s.step('`x[2]` = 1 也不屬於第 1 組，`preCount[3]` 仍然是 1。`x[3]` 屬於第 1 組，取出放在下排的第二格。')
    rest()
    for i in (4, 5):
        scan(i)
        s.phase(420)
    assert m == 2
    s.step('`preCount[4]` = 2，前 4 枚中有 2 枚屬於第 1 組。`x[4]` = 7 不屬於第 1 組，所以 `preCount[5]` 也是 2。')
    links = []
    px = bx(N) + 44
    info = [s.label(px, y, '', fs=f, fill=c, fw=700, anchor='start') for y, f, c in ((y1 + 10, 16, C.V), (y1 + 34, 16, C.V), (yp + 15, 16, C.V), (y2 + 10, 16, C.G), (y2 + 34, 16, C.G))]
    for (a, b), cap in (((2, 4), '查詢 [2, 4] 改寫成 [1, 4)。`preCount[1]` = 1、`preCount[4]` = 2，對應到下排的分隔線 1 到 2，只有一枚 2，總和是綠色的 4 減去紅色的 2。'),
                        ((1, 5), '查詢 [1, 5] 改寫成 [0, 5)，`preCount[0]` = 0、`preCount[5]` = 2，對應到下排的分隔線 0 到 2，兩枚 2 都在內，總和是綠色的 4 減去紅色的 0。')):
        rest()
        for o in links:
            o.hide()
        links.clear()
        for t in info:
            t.set(text='')
        l, r = a - 1, b
        lo, hi = pre[l], pre[r]
        in_ = [v for v in X[l:r] if _lg(v) == k]
        assert line[lo:hi] == in_ and psum[hi] - psum[lo] == sum(in_)
        fr[0].set(x=bx(l) + 4, width=bx(r) - bx(l) - 8)
        fr[1].set(x=bx(lo) + 4, width=bx(hi) - bx(lo) - 8)
        s.phase(30)
        fr[0].show()
        info[0].set(text=f'查詢 [{a}, {b}]')
        info[1].set(text=f'改寫成 [{l}, {r})')
        s.phase(700)
        cnt[l].style('on')
        cnt[r].style('on')
        info[2].set(text=f'lo = {lo}，hi = {hi}')
        s.phase(520)
        for p, d in ((l, lo), (r, hi)):
            links.append(s.arrow(bx(p), yp + 32, bx(d) + (4 if p != d else 0), y2 - 31, stroke=C.V, sw=2.2, head=9, op=1))
        s.phase(520)
        fr[1].show()
        for j in range(lo, hi):
            got[j].style('ok')
        sm[lo].style('bad')
        sm[hi].style('ok')
        info[3].set(text=f'最小的面額 {min(in_)}')
        info[4].set(text=f'總和 {psum[hi]} - {psum[lo]} = {psum[hi] - psum[lo]}')
        s.step(cap)
    return s
