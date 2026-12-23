from viz import *

A = [2, 10, 5, 12, 9, 5, 1, 5]
N, K = 8, 5
OUT = [1, 10, 5, 1, 8]


def _rows():
    """逐層往上算出的金字塔，_rows()[j] 是第 j 層，用來核對。"""
    rows = [A]
    while len(rows[-1]) > 1:
        r = rows[-1]
        rows.append([r[i] ^ r[i + 1] for i in range(len(r) - 1)])
    return rows


def _solve():
    """AC 程式的更新過程，每處理一個 j 就產生一筆 (s, len, j, 更新前的陣列, 更新後的陣列)。"""
    a, d, ln, t = list(A), N - K, N, 0
    while (1 << t) <= d:
        if d >> t & 1:
            s = 1 << t
            for j in range(ln - s):
                old = list(a)
                a[j] ^= a[j + s]
                yield s, ln, j, old, list(a)
            ln -= s
        t += 1


def jump():
    s = Scene('左圖每條線往上 1 層：6 = 15 XOR 9 = 10 XOR 5 XOR 5 XOR 12，中間的 5 抵消，剩下相距 2 的 10 與 12。右圖每條線往上 2 層，形狀相同而大一倍：中間的 12 抵消，剩下相距 4 的 10 與 5')
    rows = _rows()
    p, dy, base, r = 62, 54, 278, 21
    for q, (x0, step, title) in enumerate(((78, 1, '每條線往上 1 層'), (330, 2, '每條線往上 2 層'))):
        at = lambda j, i: (x0 + (i - 1 + j / 2) * p, base - j * dy)
        top = 2 * step
        use = {(0, 1), (0, 1 + step), (0, 1 + 2 * step), (step, 1), (step, 1 + step), (top, 1)}
        e = [((0, 1), (step, 1)), ((0, 1 + step), (step, 1)), ((0, 1 + step), (step, 1 + step)), ((0, 1 + 2 * step), (step, 1 + step)),
             ((step, 1), (top, 1)), ((step, 1 + step), (top, 1))]
        g = s.graph({v: at(*v) for v in use}, e, r=r, fs=18, names={(j, i): rows[j][i] for j, i in use}, edge='ink')
        for j in range(top + 1):  # 跳過的位置
            for i in range(1, 1 + top - j + 1):
                if (j, i) not in use:
                    s.circle(*at(j, i), 5, fill=C.LINE2, stroke=C.WHITE, sw=1.5)
        mid = (0, 1 + step)
        g[mid].style('bad')
        for a, b in e:
            if a == mid:
                g.edge(a, b).style('bad')
        for v in ((0, 1), (0, 1 + 2 * step)):
            g[v].style('soft')
        g[top, 1].style('ok')
        assert rows[step][1] == A[1] ^ A[1 + step] and rows[step][1 + step] == A[1 + step] ^ A[1 + 2 * step]
        assert rows[top][1] == rows[step][1] ^ rows[step][1 + step] == A[1] ^ A[1 + 2 * step]
        for j in (0, step, top):
            if q == 0:
                s.label(x0 - 34, at(j, 1)[1], f'第 {j} 層', fs=14, fill=C.MUTED, anchor='end')
            else:
                s.label(x0 + 4 * p + 34, at(j, 1)[1], f'第 {j} 層', fs=14, fill=C.MUTED, anchor='start')
        for i in range(1, 2 + top):
            s.mono(at(0, i)[0], base + 34, f'b{sub(i)}', fs=14, fill=C.MUTED)
        l, rr = at(0, 1)[0], at(0, 1 + top)[0]
        s.brace(l, rr, base + 50, f'相距 {top}', fs=14, color=C.V, fw=500)
        s.label((l + rr) / 2, 20, title, fs=15, fw=700)
        s.mono((l + rr) / 2, base + 104, f'{rows[top][1]} = {A[1]} XOR {A[1 + top]}', fs=17, fw=700, fill=C.G)
    s.line(258, 10, 258, base + 114, stroke=C.LINE, dash='4 5')
    return s


def run():
    s = Scene('範例 n = 8、k = 5：d = 3 = 11，先往上 1 層，每個數與相距 1 的數做 XOR；再往上 2 層，與相距 2 的數做 XOR，直接得到第 3 層 1 10 5 1 8')
    rows = _rows()
    d = N - K
    px, dy, w, h, x0, base = 62, 62, 50, 38, 96, 274
    left = lambda j, i: x0 + (i + j / 2) * px
    ypos = lambda j: base - j * dy
    # 上方：d 的二進位與變數
    s.label(x0 - 12, 20, 'd = 3', fs=15, fill=C.INK3, anchor='end', fw=600, mono=True)
    bit = {}
    for q, t in enumerate((1, 0)):
        bit[t] = s.cell(x0 + q * 68, 4, 44, 32, d >> t & 1, 'plain', 18)
        s.label(x0 + q * 68 + 22, 49, f'第 {t} 位', fs=13, fill=C.MUTED)
    vs = s.var(x0 + 190, 4, 's', '', w=46, h=32, style='idle')
    vl = s.var(x0 + 300, 4, 'len', N, w=46, h=32, style='idle')
    cell = {}
    for j, name in ((0, '第 0 層'), (1, '第 1 層'), (3, '第 3 層')):
        s.label(x0 - 12, ypos(j) + h / 2, name, fs=14, fill=C.MUTED, anchor='end')
        for i in range(N - j):
            cell[j, i] = s.cell(left(j, i), ypos(j), w, h, A[i] if j == 0 else '', 'plain' if j == 0 else 'ghost', 18)
    s.label(x0 - 12, ypos(2) + h / 2, '第 2 層', fs=14, fill=C.FAINT, anchor='end')
    goal = s.rect(left(3, 0) - 6, ypos(3) - 6, 4 * px + w + 12, h + 12, fill='none', stroke=C.O, sw=2.2, rx=10, dash='7 5')
    gl = s.label(left(3, 4) + w + 16, ypos(3) + h / 2, '由上往下第 5 列', fs=14, fill=C.O, anchor='start', fw=600)
    for i in range(N):
        s.mono(left(0, i) + w / 2, base + h + 14, i, fs=13, fill=C.MUTED)
    legs = {}
    for lo, hi, sp in ((0, 1, 1), (1, 3, 2)):
        for i in range(N - hi):
            c = cell[hi, i]
            for q, (src, off) in enumerate(((i, -7), (i + sp, 7))):
                o = cell[lo, src]
                legs[hi, i, q] = s.arrow(o.cx, o.y - 3, c.cx + off, c.y + h + 4, stroke=C.LINE2, sw=1.8, head=6).hide()
    for i in range(N - 2):  # 跳過的位置，畫在線的上面
        s.circle(left(2, i) + w / 2, ypos(2) + h / 2, 5, fill=C.LINE2, stroke=C.WHITE, sw=1.5)
    times = [s.label(left(0, i) + w / 2, base + h + 36, f'{math.comb(3, i)} 次', fs=14, fill=C.V, fw=600).hide() for i in range(4)]
    for c in (cell[0, i] for i in range(N)):
        c.style('soft')
    s.step('最下面一列是底層，也就是第 0 層。橙色虛線框是要求的第 5 列，位於底層往上 d = 8 - 5 = 3 層。d 的二進位是 11，也就是 3 = 1 + 2，分兩段往上。')

    say = {
        (1, 0): '第 0 個位元是 1，往上 2^0 = 1 層，`s` = 1。每個數與相距 1 的數做 XOR，最左邊是 2 XOR 10 = 8。',
        (1, 1): '其餘的數依序處理，得到第 1 層。底層最右邊的 5，右邊已經沒有數可以配對，所以新的一列少 1 個數，`len` = 8 - 1 = 7。',
        (2, 0): '第 1 個位元是 1，往上 2^1 = 2 層，`s` = 2。每個數與相距 2 的數做 XOR，最左邊是 8 XOR 9 = 1，不必算出第 2 層（灰點）。',
        (2, 1): '其餘依序是 15 XOR 5 = 10、9 XOR 12 = 5、5 XOR 4 = 1、12 XOR 4 = 8。第 1 層最右邊的兩個 4 沒有數可以配對，`len` = 7 - 2 = 5。',
    }
    log = list(_solve())
    level = {1: (0, 1), 2: (1, 3)}

    def pair(sp, j, strong):
        lo, hi = level[sp]
        for q in range(2):
            legs[hi, j, q].set(stroke=(C.V, C.O)[q] if strong else C.LINE2, sw=2.6 if strong else 1.8).show()

    for sp in (1, 2):
        part = [x for x in log if x[0] == sp]
        lo, hi = level[sp]
        ln = part[0][1]
        for i in range(ln):
            cell[lo, i].style('plain')
        for t in bit:
            bit[t].style('on' if 1 << t == sp else 'dim' if 1 << t < sp else 'plain')
        vs.set(sp, 'soft')
        vl.set(style='idle')
        s.phase(420)
        for _, _, j, old, new in part:
            assert old[j] == rows[lo][j] and old[j + sp] == rows[lo][j + sp] and new[j] == rows[hi][j]
            cell[lo, j].style('on')
            cell[lo, j + sp].style('warm')
            pair(sp, j, True)
            s.phase(520 if j == 0 else 260)
            cell[hi, j].text(new[j]).style('on')
            if j == 0:
                assert f'{old[j]} XOR {old[j + sp]} = {new[j]}' in say[sp, 0]
                s.step(say[sp, 0])
            else:
                assert sp == 1 or f'{old[j]} XOR {old[j + sp]} = {new[j]}' in say[sp, 1]
                s.phase(300)
            pair(sp, j, False)
            cell[lo, j].style('plain')
            cell[lo, j + sp].style('plain')
            cell[hi, j].style('soft')
        vl.set(ln - sp, 'warm')
        for i in range(ln - sp, ln):  # 沒有配對對象的數
            cell[lo, i].style('dim')
        s.step(say[sp, 1])
        for i in range(ln):
            cell[lo, i].style('plain')
    assert log[-1][4][:K] == OUT == rows[d] and N - sum(1 << t for t in bit if d >> t & 1) == K
    vl.set(style='idle')
    vs.set('', 'idle')
    for t in bit:
        bit[t].style('dim')
    # 由最左邊的結果往下追到底層
    for i in range(1, K):
        cell[3, i].style('plain')
    cell[3, 0].style('on')
    s.phase(400)
    for q, i in enumerate((0, 2)):
        legs[3, 0, q].set(stroke=C.V, sw=2.6)
        cell[1, i].style('soft')
    s.phase(480)
    for q, i in enumerate((0, 2)):
        for z in range(2):
            legs[1, i, z].set(stroke=C.V, sw=2.6)
            cell[0, i + z].style('soft')
    for t in times:
        t.show()
    assert A[0] ^ A[1] ^ A[2] ^ A[3] == OUT[0] and [math.comb(3, i) for i in range(4)] == [1, 3, 3, 1]
    s.step('驗算最左邊的 1：它來自 8 與 9，8 來自 2 與 10，9 來自 5 與 12，所以是底層前 4 個數的 XOR。往上 3 層時各數的次數 C(3, i) 是 1、3、3、1，全是奇數，4 個都留下。')
    for q, i in enumerate((0, 2)):
        legs[3, 0, q].set(stroke=C.LINE2, sw=1.8)
        cell[1, i].style('plain')
        for z in range(2):
            legs[1, i, z].set(stroke=C.LINE2, sw=1.8)
            cell[0, i + z].style('plain')
    for t in times:
        t.hide()
    for i in range(K):
        cell[3, i].style('ok')
    goal.set(stroke=C.G)
    gl.set(fill=C.G)
    vl.set(style='ok')
    s.step('d 的位元都處理完，`len` = 5 = k。第 3 層的 1 10 5 1 8 就是由上往下第 5 列，與範例的輸出相同。')
    return s


def order():
    s = Scene('往上 2 層、處理 j = 2 時的陣列：j 由小到大時 a[4] 還是舊值 12，得到正確的 5；j 由大到小時 a[4] 已經被改成 8，得到錯誤的 1')
    x, w, gap = 40, 54, 10
    good = next(o for sp, _, j, o, _ in _solve() if (sp, j) == (2, 2))
    # 錯誤的順序：只在第二段把 j 反過來
    bad = list(next(o for sp, _, j, o, _ in _solve() if (sp, j) == (2, 0)))
    for j in (4, 3):
        bad[j] ^= bad[j + 2]
    right = good[2] ^ good[4]
    wrong = bad[2] ^ bad[4]
    assert right == OUT[2] == 5 and wrong == 1 and (good[4], bad[4]) == (12, 8)
    for q, (a, title, ok) in enumerate(((good, 'j 由小到大（程式的順序）', True), (bad, 'j 由大到小', False))):
        y = 88 + q * 176
        s.label(x, y - 74, title, fs=15, fw=700, anchor='start')
        t = s.arr(x, y, a, size=w, gap=gap, h=42, first=0, name='a', style='plain', fs=19)
        for i in range(N):
            done = i < 2 if ok else i in (3, 4)
            t[i].style('dim' if i >= 7 else 'teal' if done else 'plain')
        t[2].style('on')
        t[4].style('warm' if ok else 'badfill')
        color = C.O if ok else C.R
        s.arrow(t.cx(4), y - 4, t.cx(2) + 4, y - 4, stroke=color, sw=2.4, bend=-46)
        s.mono(t.cx(3), y - 42, f'9 XOR {a[4]} = {right if ok else wrong}', fs=17, fw=700, fill=color)
        s.mark(t.cx(3) + 98, y - 42, ok, r=11)
        s.label(t.cx(3) + 118, y - 42, '正確' if ok else '正確的值是 5', fs=15, fill=C.G if ok else C.R, anchor='start', fw=500)
        s.label(t.cx(4), y + 72, '還沒更新，仍是舊值' if ok else '已經由 12 改成 8', fs=14, fill=color, fw=500)
    s.legend(x, 88 + 176 + 108, [('teal', '已更新'), ('on', '正在更新'), ('plain', '還沒更新'), ('dim', '不屬於這一列')], fs=14)
    return s
