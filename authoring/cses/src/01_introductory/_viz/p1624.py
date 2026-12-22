from viz import *


def _crown(g, x, y, color=C.WHITE, k=1.0):
    """皇后：以皇冠的外形表示，不依賴字型。"""
    q = g.g(x, y)
    p = [(-11, 8), (-13, -6), (-6, 0), (0, -10), (6, 0), (13, -6), (11, 8)]
    q.path('M' + ' L'.join(f'{num(a * k)} {num(b * k)}' for a, b in p) + ' Z', fill=color, stroke=color, sw=1.5, join='round')
    return q


def attack():
    n, sz = 8, 32
    s = Scene('皇后能攻擊同一列、同一行與兩條斜線；保留格不能放皇后，但不會擋住攻擊')
    qr, qc = 4, 2
    star = (4, 5)
    g = s.grid(20, 14, n, n, sz)
    for r in range(n):
        for c in range(n):
            if (r, c) == (qr, qc):
                g[r][c].style('on')
            elif r == qr or c == qc or r - c == qr - qc or r + c == qr + qc:
                g[r][c].style('pale')
    g[star[0]][star[1]].style('wall').text('*')
    cx, cy = 20 + (qc + .5) * sz, 14 + (qr + .5) * sz
    ln = lambda a, b: s.line(20 + (a[1] + .5) * sz, 14 + (a[0] + .5) * sz, 20 + (b[1] + .5) * sz, 14 + (b[0] + .5) * sz, stroke=C.V, sw=1.6, dash='2 4', cap='round')
    ln((4, 0), (4, 4))
    ln((4, 6), (4, 7))
    ln((0, 2), (7, 2))
    ln((2, 0), (7, 5))
    ln((6, 0), (0, 6))
    s.rect(20 + qc * sz, 14 + qr * sz, sz, sz, fill=C.V, stroke=C.V)
    _crown(s, cx, cy, k=0.85)
    x = 316
    s.label(x, 40, '淺紫色是皇后能攻擊的格子：', fs=15, anchor='start', fw=600)
    s.label(x, 66, '同一列、同一行、兩條斜線', fs=15, anchor='start')
    s.cell(x, 112, 30, 30, '*', 'wall', fs=16)
    s.label(x + 42, 127, '保留格：不能放皇后', fs=15, anchor='start', fw=600)
    s.label(x, 164, '但攻擊會穿過它，右邊的格子仍然受到攻擊', fs=15, anchor='start')
    return s


def diagonals():
    s = Scene('兩個方向的斜線編號：往右下的斜線上 r-c+7 相同，往左下的斜線上 r+c 相同')
    n, sz = 8, 34
    qr, qc = 4, 2
    for k, (title, f, name) in enumerate([('往右下：編號 r-c+7', lambda r, c: r - c + 7, 'd1[9]'), ('往左下：編號 r+c', lambda r, c: r + c, 'd2[6]')]):
        x0, y0 = 40 + k * 350, 56
        s.label(x0 + n * sz / 2, 12, title, fs=16, fw=700)
        for i in range(n):
            s.mono(x0 + (i + .5) * sz, y0 - 14, i, fs=12, fill=C.MUTED)
            s.mono(x0 - 14, y0 + (i + .5) * sz, i, fs=12, fill=C.MUTED)
        want = f(qr, qc)
        for r in range(n):
            for c in range(n):
                q = (r, c) == (qr, qc)
                s.cell(x0 + c * sz + 1, y0 + r * sz + 1, sz - 2, sz - 2, f(r, c), 'on' if q else 'soft' if f(r, c) == want else 'idle', fs=14, rx=3)
        s.label(x0 + n * sz / 2, y0 + n * sz + 20, f'皇后在第 4 列第 2 行，佔用 {name}', fs=15, fill=C.V, fw=600)
    return s


def backtrack():
    n, sz = 4, 50
    s = Scene('以 4×4 的棋盤示範回溯：左邊是目前的棋盤，右邊的樹記錄每一次選擇')
    x0, y0 = 34, 30
    for i in range(n):
        s.mono(x0 + (i + .5) * sz, y0 - 14, i, fs=13, fill=C.MUTED)
        s.mono(x0 - 14, y0 + (i + .5) * sz, i, fs=13, fill=C.MUTED)
    g = s.grid(x0 + 1.5, y0 + 1.5, n, n, sz - 3, gap=3, rx=4, fs=20)
    # 先完整跑一次，取得樹與葉子的位置
    nodes, sols = [()], []

    def ok(pre, c):
        r = len(pre)
        return all(c != q and r - c != i - q and r + c != i + q for i, q in enumerate(pre))

    def walk(pre):
        if len(pre) == n:
            sols.append(pre)
            return
        for c in range(n):
            if ok(pre, c):
                nodes.append(pre + (c,))
                walk(pre + (c,))

    walk(())
    assert len(nodes) == 17 and len(sols) == 2
    leaves = [p for p in nodes if not any(q[:len(p)] == p and len(q) > len(p) for q in nodes)]
    tx, dx, ty = 366, 62, [24, 74, 124, 174, 224]
    X = {}
    for p in nodes:
        idx = [i for i, q in enumerate(leaves) if q[:len(p)] == p]
        X[p] = tx + dx * (idx[0] + idx[-1]) / 2
    edge, node = {}, {}
    for p in nodes[1:]:
        edge[p] = s.line(X[p[:-1]], ty[len(p) - 1] + 13, X[p], ty[len(p)] - 13, stroke=C.LINE2, sw=1.6, op=0.25)
    for p in nodes:
        w = 30 if p else 64
        node[p] = s.cell(X[p] - w / 2, ty[len(p)] - 13, w, 26, p[-1] if p else 'dfs(0)', 'ghost', fs=14).show(0.35)
    for r in range(n):
        s.label(tx - 62, ty[r + 1], f'第 {r} 列', fs=13, fill=C.MUTED, anchor='end')
    dead = {p: s.mark(X[p] + 17, ty[len(p)] + 13, False, r=7).hide() for p in leaves if len(p) < n}
    vc = s.var(x0 + 20, y0 + n * sz + 20, 'ans', 0, w=52, namew=48, style='ok')
    queens = [_crown(s, 0, 0, k=1.15).hide() for _ in range(n)]

    def draw(pre, check=None):
        """pre 是目前已放的皇后，check 是正在嘗試的列。"""
        for r in range(n):
            for c in range(n):
                g[r][c].style('idle').text('')
                if r < len(pre) and pre[r] == c:
                    g[r][c].style('on')
            queens[r].hide()
            if r < len(pre):
                queens[r].move(x0 + (pre[r] + .5) * sz, y0 + (r + .5) * sz).show()
        if check is not None and check < n:
            for c in range(n):
                if not ok(pre[:check], c):
                    if not (len(pre) > check and pre[check] == c):
                        g[check][c].style('bad').text('✕')
        for p in nodes:
            on = pre[:len(p)] == p
            seen = p in done or on
            node[p].style('on' if on else 'dim' if seen else 'ghost').show(1 if seen else 0.35)
            if p in edge:
                edge[p].set(stroke=C.V if on else C.LINE2, sw=2.4 if on else 1.6).show(1 if seen else 0.25)
        for p in sols:
            if p in done:
                node[p].style('okfill')

    done = {()}
    draw(())
    s.step('以 4×4 的小棋盤示範。dfs(r) 負責第 r 列，由左到右嘗試每一行。右邊的樹是所有的嘗試，節點裡的數字是皇后放在第幾行。')
    draw((0,))
    done.add((0,))
    s.step('第 0 列先放第 0 行，接著處理第 1 列。')
    draw((0, 2), 1)
    done.add((0, 2))
    s.step('第 1 列：第 0 行與皇后同一行，第 1 行與皇后同一條斜線，都不能放。放在第 2 行，接著處理第 2 列。')
    draw((0, 2), 2)
    dead[(0, 2)].show()
    s.step('第 2 列的 4 個位置全部受到攻擊。這條路不可能成功，不必再看第 3 列。')
    draw((0, 3), 1)
    done.add((0, 3))
    s.step('撤回第 1 列的皇后，換到下一個可以放的位置，也就是第 3 行。')
    draw((0, 3, 1), 2)
    done.add((0, 3, 1))
    s.step('第 2 列只有第 1 行可以放。')
    draw((0, 3, 1), 3)
    dead[(0, 3, 1)].show()
    s.step('第 3 列又全部受到攻擊。第 0 列放在第 0 行的所有可能都試完了，沒有任何放法。')
    draw((1,), 0)
    done.add((1,))
    s.step('一路撤回到第 0 列，把皇后換到第 1 行，重新往下嘗試。')
    draw((1, 3), 1)
    done.add((1, 3))
    s.phase(700)
    draw((1, 3, 0), 2)
    done.add((1, 3, 0))
    s.phase(700)
    done.add((1, 3, 0, 2))
    draw((1, 3, 0, 2), 3)
    vc.set(1)
    s.step('接著依序放在第 3 行、第 0 行、第 2 行。4 列都放好了，找到一種放法，`ans` 加 1。')
    rest = nodes[nodes.index((1, 3, 0, 2)) + 1:]
    a = 1
    for p in rest:
        done.add(p)
        draw(p, len(p) - 1)
        if p in sols:
            a += 1
            vc.set(a)
        s.phase(560)
        if p in dead:
            draw(p, len(p))
            dead[p].show()
            s.phase(560)
    draw(())
    s.step('其餘的可能也用同樣的方式試完，共有 2 種放法。整棵樹只有 17 個節點，而每列任選一格就有 4^4 = 256 種放法。')
    return s


def cost():
    return log_bars([('每列任選一格，最後才檢查', 8 ** 8, '16777216', 'bad'),
                     ('每行恰好一個，最後才檢查斜線', 40320, '40320', 'warm'),
                     ('回溯，每放一個就檢查', 2057, '2057', 'ok')],
                    '8×8 空棋盤三種列舉方式的搜尋量，對數刻度', x0=232, x1=600, hi=8)
