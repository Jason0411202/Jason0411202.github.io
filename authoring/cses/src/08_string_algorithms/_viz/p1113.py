"""1113 String Transform：第 j 列左旋一格後在第 nxt[j] 列，nxt 只需要把最後一行 L 做一次計數排序。"""
from viz import C, Scene

T = 'cb#ab'  # 範例輸入，也就是旋轉表格的最後一行
OUT = 'babc'


def _solve():
    """AC 程式：回傳每個字元的起始位置、依序放入的 (列, 字元, 位置)、nxt、還原時每一步的 (cur, 取出的字元, 下一個 cur)。"""
    m = len(T)
    counter, start = [0] * 128, [0] * 128
    for c in T:
        counter[ord(c)] += 1
    for c in range(1, 128):
        start[c] = start[c - 1] + counter[c - 1]
    first = {c: start[ord(c)] for c in sorted(set(T))}
    nxt, put = [0] * m, []
    for i, c in enumerate(T):
        put.append((i, c, start[ord(c)]))
        nxt[start[ord(c)]] = i
        start[ord(c)] += 1
    s, cur, walk = '', nxt[0], []
    for _ in range(m - 1):
        walk.append((cur, T[nxt[cur]], nxt[cur]))
        s += T[nxt[cur]]
        cur = nxt[cur]
    assert s == OUT and cur == 0 and nxt == [2, 3, 1, 4, 0]
    return first, put, nxt, walk


def _rows():
    """排序後的旋轉表格，並確認 nxt 就是左旋一格後所在的列。"""
    w, nxt = OUT + '#', _solve()[2]
    rows = sorted(w[i:] + w[:i] for i in range(len(w)))
    assert ''.join(r[-1] for r in rows) == T and [r[0] for r in rows] == sorted(T)
    assert all(rows[j][1:] + rows[j][0] == rows[nxt[j]] for j in range(len(rows)))
    return rows


def rotate():
    """由 # 接上 s 的那一列開始，每次左旋一格，首字元依序是 s 的每個字元。"""
    rows, (_, _, nxt, walk) = _rows(), _solve()
    order = [0] + [cur for cur, _, _ in walk]
    assert order == [0, 2, 1, 3, 4] and ''.join(rows[j][0] for j in order[1:]) == OUT and nxt[order[-1]] == 0
    s = Scene('由第 0 列的 #babc 開始，每次把首字元移到最後，依序得到第 2 列、第 1 列、第 3 列、第 4 列，首字元依序是 b、a、b、c')
    size, gap, x, y0, h = 38, 3, 86, 20, 58
    right = x + len(rows) * (size + gap) - gap
    cy = [y0 + k * h + size / 2 for k in range(len(order))]
    for k, j in enumerate(order):
        s.label(14, cy[k], f'第 {j} 列', fs=15, anchor='start', fill=C.INK3)
        for q, c in enumerate(rows[j]):
            style = 'plain' if k == 0 else 'ok' if q == 0 else 'warm' if q == len(rows) - 1 else 'plain'
            s.cell(x + q * (size + gap), y0 + k * h, size, size, c, style, 18, 5)
        if k:
            a, b, x1, x2 = cy[k - 1] + 7, cy[k] - 7, right + 10, right + 36
            s.path(f'M{x1} {a} H{x2 - 10} Q{x2} {a} {x2} {a + 10} V{b - 10} Q{x2} {b} {x2 - 10} {b} H{x1}', stroke=C.INK3, sw=1.8, cap='round')
            s.path(f'M{x1 + 7} {b - 5} L{x1} {b} L{x1 + 7} {b + 5}', stroke=C.INK3, sw=1.8, cap='round', join='round')
            p = order[k - 1]
            s.label(right + 50, (a + b) / 2, '左旋一格', fs=14, anchor='start', fill=C.INK3)
            s.mono(right + 122, (a + b) / 2, f'nxt[{p}] = {nxt[p]}', fs=16, anchor='start', fw=600)
    y, p = y0 + (len(order) - 1) * h + size + 24, order[-1]
    s.label(x, y, f'第 {p} 列再左旋一格，回到第 {nxt[p]} 列', fs=14, anchor='start', fill=C.INK3)
    s.mono(right + 122, y, f'nxt[{p}] = {nxt[p]}', fs=16, anchor='start', fw=600)
    return s


def match():
    """F 的第 k 個 b 所在的列左旋一格，正好是 L 的第 k 個 b 所在的列。"""
    rows, nxt = _rows(), _solve()[2]
    n = len(rows)
    head = [j for j in range(n) if rows[j][0] == 'b']
    tail = [j for j in range(n) if rows[j][-1] == 'b']
    assert head == [2, 3] and tail == [1, 4] == [nxt[j] for j in head]
    rest = [rows[j][1:] for j in head]
    assert rest == ['abc#', 'c#ba'] == [rows[j][:-1] for j in tail] and rest[0] < rest[1]
    s = Scene('旋轉表格中第 2 列與第 3 列都以 b 開頭，左旋一格後是第 1 列與第 4 列，兩者的先後順序不變，所以 F 的第 k 個 b 對應 L 的第 k 個 b')
    size, gap, x, y = 36, 3, 148, 58
    f = s.strings(x, y, rows, size=size, gap=gap, gapy=12, rank=True, heads=('列', '', ''), fs=17, rx=5, tagw=4)
    s.mono(f.cx(0), y - 18, 'F', fs=17, fw=700, fill=C.INK3)
    s.mono(f.cx(n - 1), y - 18, 'L', fs=17, fw=700, fill=C.INK3)
    fill, pale = ('on', 'tealfill'), ('soft', 'teal')
    names = [s.pill(56, f.cy(j), f'第 {k + 1} 個 b', pale[k], fs=14, h=28).hide() for k, j in enumerate(head)]
    ends = [s.pill(f.right + 16, f.cy(j), f'第 {k + 1} 個 b', pale[k], fs=14, h=28, anchor='start').hide() for k, j in enumerate(tail)]
    # 右側是取出來的兩列
    x2, step = 400, size + gap
    title = s.label(x2 + (n * step - gap) / 2, y - 18, '取出以 b 開頭的兩列', fs=14, fill=C.MUTED).hide()
    copy = []
    for k, j in enumerate(head):
        g = s.g(x2, y + j * f.h, op=0)
        g.c = [g.cell(q * step, 0, size, size, c, pale[k] if q else fill[k], 17, 5) for q, c in enumerate(rows[j])]
        g.f = g.rect(step - 5, -5, (n - 1) * step - gap + 10, size + 10, fill='none', stroke=C.O, sw=2.2, rx=9, op=1)
        copy.append(g)
    note = s.label(x2 + (n * step - gap) / 2, f.low + 26, '', fs=17, fw=600, fill=C.O, op=1)

    f.style(0, 0, 0, 'black')
    for j in range(n):
        f.style(j, 0, 0, 'black')
        f.style(j, n - 1, n - 1, 'black')
    s.step('範例答案 babc 接上 # 後的五個旋轉，依字典序排成第 0 列到第 4 列。第一行記為 F，最後一行記為 L，L 由上而下是 cb#ab，就是輸入 t。')

    for k, j in enumerate(head):
        f.style(j, 0, 0, fill[k])
        f.style(j, 1, n - 1, pale[k])
        names[k].show()
        copy[k].show()
    title.show()
    note.set(text=f'後面的部分：{rest[0]} < {rest[1]}')
    s.step('F 有兩個 b，在第 2 列與第 3 列，取出來放在右側。首字元都是 b，先後由橙框內後面的部分決定：abc# 小於 c#ba，所以紫色在上。')

    for g in copy:
        g.f.hide()
    note.hide()
    title.set(text='各自左旋一格')
    copy[0].c[0].move(y=-f.h)
    copy[1].c[0].move(y=f.h)
    s.phase(500)
    for g in copy:
        for q in range(1, n):
            g.c[q].move((q - 1) * step)
        g.c[0].move((n - 1) * step)
    s.phase(700)
    for g in copy:
        g.c[0].move(y=0)
        g.f.set(x=-5)
    s.step('兩列各左旋一格：首字元 b 移到最後，後面的部分整段往前移一格，內容沒有改變。')

    for g in copy:
        g.f.show()
    note.set(text=f'最前面的部分：{rest[0]} < {rest[1]}').show()
    s.step('左旋之後，剛才後面的部分變成最先比較的部分，仍是 abc# 小於 c#ba，所以紫色仍然排在青色前面。')

    for k, (j, to) in enumerate(zip(head, tail)):
        f.style(j, 1, n - 1, 'plain')
        copy[k].move(y=y + to * f.h)
        f.style(to, 0, n - 2, pale[k])
        f.style(to, n - 1, n - 1, fill[k])
    for j in head:
        f.style(j, n - 1, n - 1, 'black')
    title.set(text='對照左邊的表格')
    note.hide()
    for g in copy:
        g.f.hide()
    s.step('左旋的結果也是五個旋轉之一。對照左邊的表格，紫色是第 1 列，青色是第 4 列，紫色仍在青色上面。')

    for k, to in enumerate(tail):
        f.style(to, 0, 0, 'black')
        f.style(to, 1, n - 2, 'plain')
        copy[k].hide()
        ends[k].show()
    title.hide()
    s.step('這兩列的最後一個字元，就是 L 由上而下的第 1 個 b 與第 2 個 b。所以 F 的第 1 個 b 對應 L 的第 1 個 b，第 2 個對應第 2 個。')
    return s


def run():
    """計數排序求出 nxt，再沿著連線依序讀出 s。"""
    first, put, nxt, walk = _solve()
    rows, m = _rows(), len(T)
    s = Scene('範例 cb#ab 由計數排序得到 nxt = 2 3 1 4 0，從第 2 列出發沿 nxt 經過第 1、3、4 列，依序讀出 b、a、b、c')
    size, h, y0 = 38, 48, 52
    xi, xn, xf, xl, xr = 22, 44, 112, 292, 404
    cy = [y0 + j * h + size / 2 for j in range(m)]
    s.label(xi, y0 - 20, '列', fs=14, fill=C.MUTED)
    for hx, t in ((xn, 'nxt'), (xf, 'F'), (xl, 'L')):
        s.mono(hx + size / 2, y0 - 20, t, fs=16, fw=700, fill=C.INK3)
    for j in range(m):
        s.mono(xi, cy[j], j, fs=16, fill=C.MUTED)
    box = s.rect(xi - 14, y0 - 6, xl + size + 6 - xi + 14, size + 12, fill='none', stroke=C.V, sw=2.6, rx=10, op=0)
    line = [s.line(xf + size + 6, cy[j], xl - 6, cy[nxt[j]], stroke=C.LINE2, sw=2, cap='round', op=0) for j in range(m)]
    N = [s.cell(xn, y0 + j * h, size, size, '', 'plain', 17, 5) for j in range(m)]
    F = [s.cell(xf, y0 + j * h, size, size, '', 'plain', 18, 5) for j in range(m)]
    L = [s.cell(xl, y0 + j * h, size, size, c, 'plain', 18, 5) for j, c in enumerate(T)]
    # 右側：前半段是 start，後半段是每一列的完整內容
    panel = s.g(xr, y0, op=1)
    panel.mono(56, -20, 'start', fs=16, fw=700, fill=C.INK3)
    st, now = {}, dict(first)
    for k, c in enumerate(first):
        panel.mono(18, k * 44 + 17, c, fs=17, fw=600)
        st[c] = panel.cell(36, k * 44, 44, 34, '', 'plain', 17, 6)
    full = s.strings(xr, y0 + (size - 28) / 2, rows, size=28, gap=2, gapy=h - 28, style='dim', fs=15)
    top = s.label(xr, y0 - 20, '整列，只供對照', fs=14, fill=C.MUTED, anchor='start').hide()
    for g in full.row:
        g.hide()
    ys = y0 + m * h + 14
    s.mono(xf - 12, ys + size / 2, 's', fs=17, fw=700, fill=C.INK3, anchor='end')
    slot = [s.cell(xf + k * (size + 6), ys, size, size, '', 'idle', 18, 5) for k in range(m - 1)]

    s.step('L 是輸入 t = cb#ab，由上而下是第 0 列到第 4 列。F 是每一列的首字元，還沒有算出。目標是把 F 的每一格連到 L，再沿連線讀出 s。')
    order = ''.join(sorted(T))
    for j, c in enumerate(order):
        F[j].text(c).style('dim')
    for c in first:
        st[c].text(first[c]).style('warm')
    assert list(first.items()) == [('#', 0), ('a', 1), ('b', 2), ('c', 4)]
    s.step('F 是 L 由小到大排序的結果，也就是 #、a、b、b、c。`start` 是比該字元小的字元個數，等於它在 F 的起始位置，例如比 b 小的有 # 與 a，所以是 2。')

    def calm():
        for c in first:
            st[c].style('plain')
        for j in range(m):
            N[j].style('plain')
            if F[j].st == 'on':
                F[j].style('pale')
            if L[j].st == 'on':
                L[j].style('pale')
            line[j].set(stroke=C.LINE2, sw=2)

    def link(i, c, j):
        """L 第 i 列的字元 c 放進 F 的第 j 格。"""
        assert now[c] == j and order[j] == c and nxt[j] == i
        calm()
        L[i].style('on')
        st[c].style('soft')
        s.phase(600)
        F[j].style('on')
        line[j].set(stroke=C.V, sw=3).show()
        N[j].text(i).style('warm')
        s.phase(700)
        now[c] += 1
        st[c].text(now[c]).style('warm')

    link(*put[0])
    s.step('由上而下讀 L。第 0 列是 c，連到 F 的第 `start[c]` = 4 格，記下 `nxt[4]` = 0，再把 `start[c]` 加一。')
    link(*put[1])
    s.step('第 1 列是 b，`start[b]` = 2，連到 F 的第 2 格，記下 `nxt[2]` = 1。`start[b]` 加一變成 3，下一個 b 會連到第 3 格。')
    link(*put[2])
    s.phase(500)
    link(*put[3])
    L[2].style('on')
    F[0].style('on')
    N[0].style('warm')
    line[0].set(stroke=C.V, sw=3)
    st['#'].style('warm')
    s.step('第 2 列的 # 連到 F 的第 0 格，第 3 列的 a 連到第 1 格，記下 `nxt[0]` = 2、`nxt[1]` = 3。')
    calm()
    link(*put[4])
    line[2].set(stroke=C.VM, sw=3)
    s.step('第 4 列是 L 的第 2 個 b，放入前 `start[b]` 是 3，連到 F 的第 3 格，也是第 2 個 b。兩個 b 的連線不交叉，代表先後順序不變。')
    calm()
    assert [c.t.text for c in N] == [str(v) for v in nxt]

    for c in F + L:
        c.style('plain')
    panel.hide()
    top.show()
    for g in full.row:
        g.show()

    def follow(j):
        """由 F 的第 j 格沿連線到 L，cur 移到第 nxt[j] 列。"""
        line[j].set(stroke=C.V, sw=3)
        N[j].style('warm')
        s.phase(600)
        L[nxt[j]].style('soft')
        full.style(nxt[j], m - 1, m - 1, 'soft')
        box.set(y=y0 + nxt[j] * h - 6).show()

    def clean():
        for c in F + L + N:
            c.style('plain')
        for j in range(m):
            line[j].set(stroke=C.LINE2, sw=2)
            full.style(j, 0, m - 1, 'dim')

    F[0].style('on')
    full.style(0, 0, 0, 'on')
    follow(0)
    s.step('第 0 列是 # 接上 s。左旋一格把 # 移到最後，得到 s 接上 #，沿連線到第 `nxt[0]` = 2 列。紫框是目前的列，從 `cur` = 2 開始。')
    cur = nxt[0]
    for k, (a, c, b) in enumerate(walk):
        assert a == cur and rows[a][0] == c == T[b]
        clean()
        F[a].style('on')
        full.style(a, 0, 0, 'on')
        fly = s.cell(xf, y0 + a * h, size, size, c, 'on', 18, 5).hide()
        s.phase(500)
        fly.show()
        fly.move(slot[k].x, ys)
        s.phase(700)
        follow(a)
        cur = b
        s.step(f'讀第 {a} 列的首字元 {c}，是 s 的第 {k + 1} 個字元。沿連線到 L 的第 {b} 列，那裡的 {c} 就是移到最後的首字元，`cur` 變成 `nxt[{a}]` = {b}。')
        fly.style('pale')
        slot[k].fly = fly
    assert cur == 0
    clean()
    for k, (a, c, b) in enumerate(walk):
        slot[k].fly.style('okfill')
        F[a].style('ok')
    s.step('n = 4 個字元都已取出，得到 babc，與範例輸出相同。`cur` 回到 # 開頭的第 0 列，再取就會取到 #，所以迴圈只執行 n 次。')
    return s
