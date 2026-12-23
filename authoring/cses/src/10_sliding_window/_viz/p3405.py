from viz import *

N, K = 8, 5
V = [3]
while len(V) < N:
    V.append((7 * V[-1] + 1) % 11)
assert V == [3, 0, 1, 8, 2, 4, 7, 6]


def _or(nums):
    r = 0
    for v in nums:
        r |= v
    return r


def _accumulate():
    """與程式相同：每一塊先由左往右填 pre，再由右往左填 suf。回傳兩個陣列與填入的順序。"""
    pre, suf, log = [None] * N, [None] * N, []
    for s in range(0, N, K):
        e = min(s + K, N) - 1
        for i in range(s, e + 1):
            pre[i] = V[i] if i == s else pre[i - 1] | V[i]
            assert pre[i] == _or(V[s:i + 1])
            log.append(('pre', s, e, i))
        for i in range(e, s - 1, -1):
            suf[i] = V[i] if i == e else suf[i + 1] | V[i]
            assert suf[i] == _or(V[i:e + 1])
            log.append(('suf', s, e, i))
    return pre, suf, log


PRE, SUF, LOG = _accumulate()
assert PRE == [3, 3, 3, 11, 11, 4, 7, 7] and SUF == [11, 11, 11, 10, 2, 7, 7, 6]


def _put(row, v, style):
    """把 v 寫成二進位：1 是實心格，0 是空心格。"""
    n = len(row)
    for j, c in enumerate(row):
        b = v >> (n - 1 - j) & 1
        c.text(b).style(style if b else 'plain')
        if not b:
            c.t.set(fill=C.FAINT)
    return row


def _row(s, x, y, n, v=0, style='on', w=34, h=32, gap=5):
    return _put([s.cell(x + j * (w + gap), y, w, h, '', 'plain', 17, 5) for j in range(n)], v, style)


def _done(c, q):
    """已經填好的格子：pre 是淺紫色，suf 是淺青色。"""
    c.style('pale')
    if q == 'suf':
        c.r.set(fill=C.TL, stroke=C.TM)
    return c


def lost():
    s = Scene('兩個自訂的視窗 2 1 與 2 3：OR 值都是 3，離開的元素都是 2，剩下的 OR 卻分別是 1 與 3，所以只靠 OR 值與離開的元素推算不出答案')
    wins = [(2, 1), (2, 3)]
    X = [104, 262, 424, 586]
    W2 = 73
    for x, t in zip(X, ('視窗的元素', '視窗的 OR', '離開的元素', '剩下的 OR')):
        s.label(x + W2 / 2, 14, t, fs=15, fw=700)
        for j, b in enumerate((2, 1)):
            s.mono(x + j * 39 + 17, 42, b, fs=14, fill=C.MUTED)
    seen = []
    for k, (out, stay) in enumerate(wins):
        y = 56 + k * 98
        m = y + 36
        total = out | stay
        seen.append((total, out))
        s.label(12, m, f'視窗{"一二"[k]}', fs=15, anchor='start', fill=C.INK3)
        for r, (v, st, color) in enumerate(((out, 'badfill', C.R), (stay, 'on', C.V))):
            s.mono(X[0] - 14, y + r * 38 + 16, v, fs=17, fw=600, fill=color)
            _row(s, X[0], y + r * 38, 2, v, st)
        for x, v, st, color in ((X[1], total, 'on', C.V), (X[2], out, 'badfill', C.R), (X[3], stay, 'okfill', C.G)):
            _row(s, x, m - 17, 2, v, st)
            s.mono(x + W2 + 12, m - 1, f'= {v}', fs=17, fw=700, fill=color, anchor='start')
        if k == 0:
            s.line(12, y + 84, 698, y + 84, stroke=C.LINE, sw=1.4, dash='4 5')
    assert seen[0] == seen[1] == (3, 2) and wins[0][1] != wins[1][1]
    s.brace(X[1] - 6, X[2] + W2 + 44, 236, '兩個視窗的這兩項完全相同', fs=15, color=C.INK3, fw=600)
    s.brace(X[3] - 6, X[3] + W2 + 44, 236, '答案卻不同', fs=15, color=C.G, fw=600)
    return s


def span():
    s = Scene('每 5 個元素切成一塊：長度 5 的視窗從塊頭開始時恰好是一整塊，否則由左塊的後綴與右塊的前綴組成；要碰到三塊至少需要 7 個元素，超過視窗長度')
    size, gap = 36, 6
    X = lambda i: 20 + i * (size + gap)
    for b in range(3):
        for i in range(b * K, (b + 1) * K):
            s.cell(X(i), 40, size, size, i, 'plain', fs=15, rx=5)
        s.brace(X(b * K), X(b * K + K - 1) + size, 34, f'第 {b + 1} 塊', down=False, fs=14)
    for b in (1, 2):
        s.line(X(b * K) - gap / 2, 22, X(b * K) - gap / 2, 232, stroke=C.INK3, sw=3)

    def bar(l, r, y, style, text):
        return s.cell(X(l), y, X(r) + size - X(l), 32, text, style, fs=14, rx=6)

    def name(l, y, text, color=C.V):
        s.label(X(l) - 12, y + 16, text, fs=14, fill=color, anchor='end', fw=600)

    y = 98
    assert 5 % K == 0 and 5 // K == 9 // K == 1
    name(5, y, '視窗 [5, 9]')
    bar(5, 9, y, 'soft', '恰好是一整塊')
    y += 48
    assert 3 // K == 4 // K == 0 and 5 // K == 7 // K == 1 and 7 - 3 + 1 == K
    name(3, y, '視窗 [3, 7]')
    bar(3, 4, y, 'teal', '左塊後綴')
    bar(5, 7, y, 'soft', '右塊前綴')
    y += 48
    assert 4 // K == 0 and 10 // K == 2 and 10 - 4 + 1 == 1 + K + 1 == 7 > K
    name(4, y, '索引 4 到 10', C.R)
    c = bar(4, 10, y, 'bad', '碰到三塊：至少 1 + 5 + 1 = 7 個元素')
    c.r.set(dash='6 4')
    s.mark(X(10) + size + 20, y + 16, False, r=11)
    return s


def build():
    s = Scene('範例 3 0 1 8 2 4 7 6 每 5 個切成一塊：每一塊先由左往右累積 pre，再由右往左累積 suf，換到下一塊時重新開始')
    a = s.arr(64, 48, V, size=52, gap=10, first=0, name='v', style='plain', fs=21)
    a.brace(0, 4, '第 1 塊：索引 0 到 4', down=False, dy=4, fs=14)
    a.brace(5, 7, '第 2 塊：索引 5 到 7', down=False, dy=4, fs=14)
    rows = {q: s.arr(64, y, [''] * N, size=52, gap=10, h=40, first=0, name=q, style='ghost', fs=19, index=False)
            for q, y in (('pre', 146), ('suf', 198))}
    val = {'pre': PRE, 'suf': SUF}
    mid = (a.cx(4) + a.cx(5)) / 2
    s.line(mid, 20, mid, 246, stroke=C.INK3, sw=3)
    fr = {'pre': a.frame(0, 0, color=C.V).hide(), 'suf': a.frame(0, 0, color=C.T).hide()}
    e1 = s.mono(64, 272, '', fs=18, anchor='start', fw=600)
    e2 = s.mono(64, 298, '', fs=16, anchor='start', fill=C.MUTED)
    done = []

    def fill(items, cap):
        """依序填入 items 這幾格，最後一格的算式留在畫面上。"""
        for n, (q, b, e, i) in enumerate(items):
            for c in a:
                c.style('plain')
            for d in done:
                _done(rows[d[0]][d[1]], d[0])
            other = 'suf' if q == 'pre' else 'pre'
            fr[other].hide()
            head = i == (b if q == 'pre' else e)
            back = i - 1 if q == 'pre' else i + 1
            l, r = (b, i) if q == 'pre' else (i, e)
            a.fit(fr[q], l, r)
            for j in range(l, r + 1):
                _done(a[j], q)
            a[i].style('warm')
            x = val[q][i]
            if head:
                e1.set(text=f'{q}[{i}] = v[{i}] = {x}')
                e2.set(text=f'二進位 {x:04b}')
            else:
                assert x == val[q][back] | V[i]
                e1.set(text=f'{q}[{i}] = {q}[{back}] | v[{i}] = {val[q][back]} | {V[i]} = {x}')
                e2.set(text=f'二進位 {val[q][back]:04b} | {V[i]:04b} = {x:04b}')
            s.phase(520)
            rows[q][i].text(x).style('warm')
            done.append((q, i))
            if n < len(items) - 1:
                s.phase(620)
        s.step(cap)

    s.step('範例的陣列每 5 個切成一塊，粗線是分界，第 2 塊只剩 3 個元素。`pre[i]` 是塊頭到 i 的 OR，`suf[i]` 是 i 到塊尾的 OR，目前都還沒填。')
    log = list(LOG)
    take = lambda n: [log.pop(0) for _ in range(n)]
    fill(take(3), '第 1 塊先由左往右填 `pre`。紫框是已經累積的範圍，每加長一格，就把前一格的 `pre` 與橙色的新元素 OR 起來。前三格都是 3。')
    fill(take(2), '紫框加長到元素 8，多了一個新的位元，`pre[3]` = 3 | 8 = 11。再加長到元素 2，`pre[4]` = 11 | 2 仍是 11，這就是整塊的 OR。')
    fill(take(2), '同一塊再由右往左填 `suf`，青框從塊尾開始往左加長。`suf[4]` = 2，`suf[3]` = 2 | 8 = 10。')
    fill(take(3), '青框繼續往左加長，`suf[2]` = 10 | 1 = 11，`suf[1]` 與 `suf[0]` 也是 11。`suf[0]` 與 `pre[4]` 都涵蓋整塊，所以相同。')
    fill(take(3), '換到第 2 塊，`pre` 從塊頭重新開始：`pre[5]` 就是 4，不使用左塊的 11。往右依序是 4、7、7。')
    fill(take(3), '第 2 塊的 `suf` 從塊尾的索引 7 開始，由右往左依序是 6、7、7。兩列都填完，每一格最多只做一次 OR。')
    assert not log
    return s


def run():
    s = Scene('範例 k = 5 的四個視窗：每個視窗由左塊的 suf 與右塊的 pre 兩格 OR 起來，依序是 11、15、15、15，全部 XOR 起來是 4')
    a = s.arr(76, 36, V, size=50, gap=8, first=0, name='v', style='dim', fs=21)
    p = a.pointer(0, 'i', up=False, dy=2).hide()
    f = a.frame(0, 0).hide()
    pre = s.arr(76, 174, PRE, size=50, gap=8, h=38, first=0, name='pre', style='plain', fs=19, index=False)
    suf = s.arr(76, 220, SUF, size=50, gap=8, h=38, first=0, name='suf', style='plain', fs=19, index=False)
    # 兩條橫條：視窗在左塊與右塊的部分
    bar = {'suf': s.rect(a.cx(0) - 25, 118, 50, 16, fill=C.TL, stroke=C.T, sw=1.6, rx=5, op=0),
           'pre': s.rect(a.cx(0) - 25, 142, 50, 16, fill=C.VL, stroke=C.V, sw=1.6, rx=5, op=0)}
    tag = {'suf': s.mono(66, 126, 'suf[0]', fs=15, anchor='end', fw=600, fill=C.T, op=0),
           'pre': s.mono(66, 150, 'pre[0]', fs=15, anchor='end', fw=600, fill=C.V, op=0)}
    mid = (a.cx(4) + a.cx(5)) / 2
    s.line(mid, 14, mid, 264, stroke=C.INK3, sw=3)
    x = 134
    for j, b in enumerate((8, 4, 2, 1)):
        s.mono(x + j * 34 + 15, 292, b, fs=14, fill=C.MUTED)
    ys = {'suf': 318, 'pre': 354, 'OR': 402}
    color = {'suf': C.T, 'pre': C.V, 'OR': C.G}
    lab = {q: s.mono(x - 12, y, q, fs=16, anchor='end', fw=600, fill=color[q]) for q, y in ys.items()}
    bits = {q: _row(s, x, y - 15, 4, 0, w=30, h=30, gap=4) for q, y in ys.items()}
    dec = {q: s.mono(x + 144, y, '', fs=17, anchor='start', fw=700, fill=color[q]) for q, y in ys.items()}
    s.line(x - 70, 378, x + 186, 378, stroke=C.LINE2, sw=1.8)
    s.label(342, 304, '每個視窗的 OR', fs=14, anchor='start', fill=C.MUTED)
    t = s.cells(342, 318, [''] * (N - K + 1), size=44, gap=8, style='ghost', h=36, fs=18)
    va = s.var(342, 382, 'ans', 0, w=60, h=38, namew=46, style='idle')

    def wipe():
        for q in ys:
            for c in bits[q]:
                c.text('').style('ghost')
            dec[q].set(text='')
            lab[q].set(text=q)

    wipe()
    s.step('`pre` 與 `suf` 已經填好，之後以紫框標出視窗。每個視窗取左端的一格 `suf` 與右端的一格 `pre`，並以兩條橫條標出這兩格各自累積的範圍。')
    ans, vals = 0, []
    for i in range(K - 1, N):
        l, w = i - K + 1, i - K + 1
        va.set(style='idle')
        if w:
            t[w - 1].style('pale')
            pre[i - 1].style('plain')
            suf[l - 1].style('plain')
            for q in ('pre', 'suf'):
                bar[q].hide()
                tag[q].hide()
            wipe()
            s.phase(260)
        a.style(0, N - 1, 'dim')
        a.style(l, i, 'pale')
        a.point(p, i).show()
        a.fit(f, l, i)
        s.phase(520)
        e = min(l // K * K + K, N) - 1      # 左端點所在的塊的塊尾
        b = i // K * K                      # 右端點所在的塊的塊頭
        assert set(range(l, e + 1)) | set(range(b, i + 1)) == set(range(l, i + 1))
        for q, m, r1, r2, arr in (('suf', l, l, e, suf), ('pre', i, b, i, pre)):
            v = SUF[l] if q == 'suf' else PRE[i]
            assert v == _or(V[r1:r2 + 1])
            bar[q].set(x=a.cx(r1) - 25, width=a.cx(r2) - a.cx(r1) + 50).show()
            tag[q].set(text=f'{q}[{m}]').show()
            lab[q].set(text=f'{q}[{m}]')
            arr[m].style('soft' if q == 'pre' else 'teal')
            _put(bits[q], v, 'on' if q == 'pre' else 'tealfill')
            dec[q].set(text=f'= {v}')
            s.phase(620)
        res = SUF[l] | PRE[i]
        assert res == _or(V[l:i + 1])
        _put(bits['OR'], res, 'okfill')
        dec['OR'].set(text=f'= {res}')
        s.phase(520)
        t[w].text(res).style('ok')
        old = ans
        ans ^= res
        vals.append(res)
        va.set(ans, 'warm')
        tail = f'{SUF[l]} | {PRE[i]} = {res}，`ans` = {old} XOR {res} = {ans}。'
        if b == l:
            s.step(f'i = {i}：視窗 [{l}, {i}] 恰好是第 1 塊。`suf[{l}]` 與 `pre[{i}]` 都涵蓋整塊，兩條橫條的範圍相同。' + tail)
        else:
            s.step(f'i = {i}：視窗 [{l}, {i}] 跨過分界。`suf[{l}]` 涵蓋左塊的 {e - l + 1} 個元素，`pre[{i}]` 涵蓋右塊的 {i - b + 1} 個元素。' + tail)
    assert vals == [11, 15, 15, 15] and ans == 4
    p.hide()
    f.hide()
    a.style(0, N - 1, 'dim')
    pre[N - 1].style('plain')
    suf[N - K].style('plain')
    for q in ('pre', 'suf'):
        bar[q].hide()
        tag[q].hide()
    wipe()
    for c in t:
        c.style('soft')
    va.set(ans, 'ok')
    s.step('四個視窗的 OR 依序是 11、15、15、15，XOR 起來是 4，與範例的輸出相同。每個視窗都只讀取 `suf` 與 `pre` 各一格。')
    return s
