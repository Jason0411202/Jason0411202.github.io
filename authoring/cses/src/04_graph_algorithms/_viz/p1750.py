from viz import *

T = [0, 2, 3, 4, 5, 1, 1, 6]  # 自訂的 7 顆星球，T[x] 是星球 x 的傳送門通往的星球
SAMPLE = [0, 2, 1, 1, 4]
QUERIES = [(1, 2), (3, 4), (4, 1)]


def _lift(t, layers):
    """與 AC 程式相同的倍增表：up[j][x] 是從 x 走 2^j 步後抵達的星球。"""
    up = [t[:]]
    for j in range(1, layers):
        up.append([0] + [up[j - 1][up[j - 1][x]] for x in range(1, len(t))])
    return up


def _walk(t, x, k):
    """逐步走 k 步，回傳經過的星球。"""
    out = [x]
    for _ in range(k):
        out.append(t[out[-1]])
    return out


def _jump(up, x, k):
    for j in range(len(up)):
        if k & (1 << j):
            x = up[j][x]
    return x


UP, UPS = _lift(T, 3), _lift(SAMPLE, 3)
for _t, _u in ((T, UP), (SAMPLE, UPS)):
    for _j in range(3):
        for _x in range(1, len(_t)):
            assert _u[_j][_x] == _walk(_t, _x, 1 << _j)[-1]
assert UP[1:] == [[0, 3, 4, 5, 1, 2, 2, 1], [0, 5, 1, 2, 3, 4, 4, 3]]
assert [_jump(_lift(SAMPLE, 30), x, k) for x, k in QUERIES] == [1, 2, 4]


def _route(s, k, y, x0=40, gap=100, r=20):
    """從星球 7 出發的路線攤平成一列，前 k 步。"""
    seq = _walk(T, 7, k)
    assert len(set(seq)) == len(seq)
    return s.graph({v: (x0 + i * gap, y) for i, v in enumerate(seq)}, list(zip(seq, seq[1:])), directed=True, r=r, fs=18, edge='ink')


def _arc(s, g, a, b, bend, text, color, dy=0):
    """路線上方一次跳好幾步的弧線。"""
    (x1, y1), (x2, y2) = g.pos[a], g.pos[b]
    arrow = s.arrow(x1 + 7, y1 - g.r - 3, x2 - 7, y2 - g.r - 4, stroke=color, sw=2.6, bend=bend, head=9)
    return arrow, s.label((x1 + x2) / 2, y1 - g.r - 3 - bend / 2 - 13 + dy, text, fs=16, fw=700, fill=color)


def _hop(s, t, a, b, color):
    """從格子 a 的下緣沿著列之間的空隙走到格子 b 的下緣：a 的值就是 b 的行號。"""
    p, q = t[a], t[b]
    y, ym = p.y + p.h + 1, p.y + p.h + t.gapy * 0.56
    d = f'M{num(p.cx)} {num(y)} V{num(ym)} H{num(q.cx)} V{num(y + 1)} M{num(q.cx - 5)} {num(y + 8)} L{num(q.cx)} {num(y + 1)} L{num(q.cx + 5)} {num(y + 8)}'
    return s.path(d, stroke=color, sw=2.4, cap='round', join='round')


def _table(s, x, y, up, w=46, h=36, gapy=26, blank=False):
    """倍增表，右側標出每一列走幾步。"""
    n = len(up[0]) - 1
    t = s.table(x, y, [[v if j == 0 or not blank else '' for v in row[1:]] for j, row in enumerate(up)], w=w, h=h, gap=8, gapy=gapy,
                first=(0, 1), rows=[f'up[{j}]' for j in range(len(up))], cols=range(1, n + 1), headfs=16, fs=18)
    for j in range(len(up)):
        s.label(t.right + 16, t[j, 1].cy, f'走 {1 << j} 步', fs=16, fill=C.INK3, anchor='start', fw=600)
    s.label(t.x - 10, t.y - 15, '星球', fs=15, fill=C.MUTED, anchor='end')
    return t


def build():
    """倍增表的建立：走 2^j 步是兩段 2^(j-1) 步接起來。"""
    s = Scene('自訂七顆星球的倍增表。從 7 走 1 步到 6，再從 6 走 1 步到 1，因此從 7 走 2 步到 1；從 7 走 2 步到 1，再從 1 走 2 步到 3，因此從 7 走 4 步到 3')
    g = _route(s, 4, 100, x0=60, gap=110)
    t = _table(s, 0, 168, UP, blank=True)
    eq = s.label((t.x + t.right) / 2, t.bottom + 34, '', fs=18, fw=700, mono=True)
    n = len(T) - 1
    s.step('上方是從星球 7 出發的路線，每個箭頭是 1 步。下方的表格中，`up[j]` 這一列記錄從每顆星球走 2^j 步之後抵達的星球。`up[0]` 是走 1 步，就是輸入的 t。')

    def fill(j, x, first, second, bend, cap1, cap2):
        """計算 up[j][x]：first、second 是路線上的兩段，已經存在的線段改變顏色。"""
        m = UP[j - 1][x]
        for v in range(1, n + 1):
            t[j - 1, v].style('idle')
        t[j - 1, x].style('on')
        t.cols[x - 1].set(fill=C.V)
        g[x].style('on')
        first('on')
        g[m].style('on')
        eq.set(text=f'up[{j - 1}][{x}] = {m}', fill=C.V)
        s.step(cap1)
        hop = _hop(s, t, (j - 1, x), (j - 1, m), C.T)
        t.cols[m - 1].set(fill=C.T)
        s.phase(700)
        r = UP[j - 1][m]
        assert UP[j][x] == r
        t[j - 1, m].style('teal')
        second('teal')
        g[r].style('teal')
        eq.set(text=f'up[{j - 1}][{m}] = {r}', fill=C.T)
        s.phase(800)
        arc = _arc(s, g, x, r, bend, f'{1 << j} 步', C.O)
        t[j, x].text(r).style('warm')
        eq.set(text=f'up[{j}][{x}] = up[{j - 1}][{m}] = {r}', fill=C.O)
        s.step(cap2)
        return hop, arc

    def rest(j, hop, cap):
        hop.hide()
        eq.set(text='')
        for v in range(1, n + 1):
            t[j - 1, v].style('idle')
            t.cols[v - 1].set(fill=C.MUTED)
            t[j, v].text(UP[j][v]).style('warm')
        for v in g:
            g[v].style('plain')
        s.step(cap)
        for v in range(1, n + 1):
            t[j, v].style('idle')

    hop, (arc, lab) = fill(1, 7, lambda st: g.edge(7, 6).style(st), lambda st: g.edge(6, 1).style(st), 40,
                           '要知道從 7 走 2 步到哪裡，先走 1 步：看 `up[0]` 的第 7 格，寫著 6，所以走到 6。',
                           '再從 6 走 1 步：改看同一列的第 6 格，寫著 1，所以走到 1。兩段 1 步接成 2 步，在 `up[1]` 的第 7 格填入 1。')
    g.edge(7, 6).style('ink')
    g.edge(6, 1).style('ink')
    for e in (arc, lab):
        e.a['stroke' if e is arc else 'fill'] = C.INK3
    rest(1, hop, '其他 6 顆星球用同樣的方法計算，`up[1]` 整列填完。')
    second, slab = _arc(s, g, 1, 3, 40, '2 步', C.INK3)
    second.hide()
    slab.hide()

    def a1(st):
        arc.set(stroke=C.V)
        lab.set(fill=C.V)

    def a2(st):
        second.set(stroke=C.T).show()
        slab.set(fill=C.T).show()

    hop, (arc2, lab2) = fill(2, 7, a1, a2, 164,
                             '要知道從 7 走 4 步到哪裡，先走 2 步：看 `up[1]` 的第 7 格，寫著 1，所以走到 1。',
                             '再從 1 走 2 步：改看同一列的第 1 格，寫著 3，所以走到 3。兩段 2 步接成 4 步，在 `up[2]` 的第 7 格填入 3。')
    for a, b in ((arc, lab), (second, slab), (arc2, lab2)):
        a.set(stroke=C.INK3)
        b.set(fill=C.INK3)
    rest(2, hop, '`up[2]` 的其他格也用同樣的方法填完。每往下一列，步數加倍：1、2、4，再下一列就是 8 步。')
    return s


def split():
    """把 k = 5 拆成 1 + 4，依位元分段跳。"""
    x, k = 7, 5
    path = _walk(T, x, k)
    assert path == [7, 6, 1, 2, 3, 4] and _jump(UP, x, k) == path[-1] == 4
    s = Scene('從星球 7 走 5 步。5 的二進位是 101，第 0 位元是 1，先跳 1 步到 6；第 1 位元是 0，略過；第 2 位元是 1，從 6 跳 4 步到 4')
    g = _route(s, k, 70, x0=40)
    t = _table(s, 78, 140, UP, gapy=12)
    bits = [s.cell(6, t[j, 1].y, 40, 36, k >> j & 1, 'idle', fs=18) for j in range(3)]
    s.label(26, t.y - 15, 'k 的位元', fs=15, fill=C.MUTED)
    f = t.frame(0, x, 2, x, color=C.V, dash='6 5')
    s.label(t.right + 16, t.y - 15, '虛線框：目前的星球', fs=14, fill=C.V, anchor='start')
    g[x].style('on')
    s.step('從星球 7 走 k = 5 步。5 = 1 + 4，二進位是 101。表格左邊由上到下是第 0、1、2 個位元：1 代表這一列的步數要走，0 代表不走。')

    def jump(j, cap, bend):
        nonlocal x
        y = UP[j][x]
        bits[j].style('on')
        s.phase(650)
        t[j, x].style('on')
        s.phase(750)
        _arc(s, g, x, y, bend, f'{1 << j} 步', C.V)
        g[x].style('soft')
        g[y].style('on')
        s.phase(500)
        t.fit(f, 0, y, 2, y)
        x = y
        s.step(cap)
        t[j, x].style('idle')
        bits[j].style('soft')

    jump(0, '第 0 個位元是 1，要走 1 步：看 `up[0]` 的第 7 格，寫著 6，從 7 跳到 6。目前的星球換成 6，虛線框移到第 6 行，下一次查表看這一行。', 40)
    t[0, 7].style('pale')
    bits[1].style('dim')
    for c in t.row(1):
        c.style('dim')
    s.step('第 1 個位元是 0，不走 2 步，`up[1]` 這一列略過。')
    jump(2, '第 2 個位元是 1，要走 4 步：看 `up[2]` 的第 6 格，寫著 4，從 6 跳到 4，虛線框移到第 4 行。', 90)
    t[2, 6].style('pale')
    assert x == 4
    f.hide()
    g[4].style('okfill')
    s.step('位元都檢查完，停在星球 4，這就是答案。逐步走 7 → 6 → 1 → 2 → 3 → 4 也是 5 步到 4，但用表格只跳了 2 次。')
    return s


def order():
    """先跳 1 步再跳 4 步，與先跳 4 步再跳 1 步，停在同一顆星球。"""
    s = Scene('從星球 7 走 5 步的同一條路線。左圖先跳 1 步到 6、再跳 4 步到 4；右圖先跳 4 步到 3、再跳 1 步到 4，都停在 4')
    for q, (first, second) in enumerate(((0, 2), (2, 0))):
        x0 = 24 + q * 372
        s.label(x0 + 145, -8, f'先跳 {1 << first} 步，再跳 {1 << second} 步', fs=17, fw=700)
        g = _route(s, 5, 112, x0=x0, gap=58, r=18)
        m = UP[first][7]
        end = UP[second][m]
        assert end == 4 and m == (6 if q == 0 else 3)
        for a, b, j, color in ((7, m, first, C.V), (m, end, second, C.T)):
            _arc(s, g, a, b, 28 if j == 0 else 84, f'{1 << j} 步', color)
        g[7].style('soft')
        g[m].style('teal')
        g[4].style('okfill')
    s.line(350, -18, 350, 136, stroke=C.LINE, dash='4 5')
    return s


def run():
    """範例推演：三筆詢問各查一格，再到圖上核對。"""
    s = Scene('範例的四顆星球與三筆詢問：從 1 走 2 步查 up[1][1] 得到 1，從 3 走 4 步查 up[2][3] 得到 2，從 4 走 1 步查 up[0][4] 得到 4')
    pos = {3: (30, 170), 1: (130, 170), 2: (230, 170), 4: (30, 70)}
    g = s.graph(pos, [(x, SAMPLE[x]) for x in range(1, 5)], directed=True, r=21, fs=19, edge='ink', bend={(1, 2): 30, (2, 1): 30, (4, 4): 'right'})
    t = _table(s, 370, 24, UPS, w=44, gapy=12)
    bits = [s.cell(300, t[j, 1].y, 40, 36, '', 'idle', fs=18) for j in range(3)]
    s.label(320, t.y - 15, 'k 的位元', fs=15, fill=C.MUTED)
    rows = []
    for i, (x, k) in enumerate(QUERIES):
        bx = 30 + i * 214
        rows.append(s.label(bx, 268, f'從 {x} 走 {k} 步', fs=17, anchor='start', fw=600, fill=C.MUTED))
        rows.append(s.cell(bx + 116, 250, 44, 36, '', 'idle', fs=19))
    s.step('左邊是範例的 4 顆星球，4 的傳送門通往自己。右邊是用同樣方法算好的倍增表，範例的 k 最大是 4，用到前三列。下方是三筆詢問。')
    tok = s.g(*pos[1])
    tok.circle(0, 0, 26, fill='none', stroke=C.V, sw=3)
    tok.hide()

    def lookup(i, cap):
        x, k = QUERIES[i]
        for j in range(3):
            bits[j].text(k >> j & 1).style('dim' if not k >> j & 1 else 'soft')
            for c in t.row(j):
                c.style('dim' if not k >> j & 1 else 'idle')
        for v in pos:
            g[v].style('plain')
        g[x].style('on')
        rows[2 * i].set(fill=C.INK)
        s.phase(900)
        used = [j for j in range(3) if k >> j & 1]
        assert len(used) == 1
        t[used[0], x].style('on')
        s.phase(700)
        ans = _jump(UPS, x, k)
        assert t[used[0], x].t.text == str(ans)
        rows[2 * i + 1].text(ans).style('warm')
        s.step(cap)
        return x, k, ans

    def check(x, k, ans, cap, last=None):
        path = _walk(SAMPLE, x, k)
        tok.move(*pos[x])
        s.phase(40)
        tok.show()
        for a, b in zip(path, path[1:]):
            g.edge(a, b).style('ok')
            if a != b:
                tok.move(*g.edge(a, b).at(0.5))
                s.phase(320)
            tok.move(*pos[b])
            s.phase(320)
        assert path[-1] == ans
        tok.hide()
        g[x].style('ok' if x != ans else 'okfill')
        g[ans].style('okfill')
        s.step(cap)
        for a, b in zip(path, path[1:]):
            g.edge(a, b).style('ink')

    a = lookup(0, '從 1 走 2 步：2 的二進位是 010，只有第 1 個位元是 1，看 `up[1]` 的第 1 格，寫著 1，答案是 1。')
    check(*a, '在左邊的圖上核對：1 → 2 → 1，走 2 步回到 1。')
    a = lookup(1, '從 3 走 4 步：4 的二進位是 100，只有第 2 個位元是 1，看 `up[2]` 的第 3 格，寫著 2，答案是 2。')
    check(*a, '在圖上核對：3 → 1 → 2 → 1 → 2，走 4 步停在 2。程式只查 1 次表，不需要走這 4 步。')
    a = lookup(2, '從 4 走 1 步：1 的二進位是 001，看 `up[0]` 的第 4 格，寫著 4，答案是 4。4 的傳送門通往自己，走幾步都停在 4。')
    for v in pos:
        g[v].style('plain')
    for j in range(3):
        bits[j].text('').style('idle')
        for c in t.row(j):
            c.style('idle')
    for i in range(3):
        rows[2 * i + 1].style('okfill')
    s.step('三筆詢問的答案依序是 1、2、4，與範例相同。')
    return s
