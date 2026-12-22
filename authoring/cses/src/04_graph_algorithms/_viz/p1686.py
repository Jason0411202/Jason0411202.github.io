from viz import *

N, COIN, E, ANSWER = 4, [4, 5, 2, 7], [(1, 2), (2, 1), (1, 3), (2, 4)], 16


def _kosaraju(n, edges):
    """與 AC 程式相同：第一次 DFS 記錄離開順序，第二次在反向圖上由後往前分組。回傳（order, comp, SCC 數）。"""
    g, rg = ({v: [] for v in range(1, n + 1)} for _ in range(2))
    for a, b in edges:
        g[a].append(b)
        rg[b].append(a)
    vis, order, comp, k = set(), [], {}, 0

    def dfs1(u):
        vis.add(u)
        for v in g[u]:
            if v not in vis:
                dfs1(v)
        order.append(u)

    def dfs2(u):
        comp[u] = k
        for v in rg[u]:
            if v not in comp:
                dfs2(v)

    for u in g:
        if u not in vis:
            dfs1(u)
    for u in reversed(order):
        if u not in comp:
            k += 1
            dfs2(u)
    return order, comp, k


def _dp(k, total, cg):
    """編號由大到小計算，回傳 dp 與每個 SCC 的 Max。"""
    dp, best = {}, {}
    for c in range(k, 0, -1):
        assert all(d in dp for d in cg[c])       # 指向的 SCC 都已經算好
        best[c] = max((dp[d] for d in cg[c]), default=0)
        dp[c] = total[c] + best[c]
    return dp, best


ORDER, COMP, K = _kosaraju(N, E)
SUM = {c: sum(COIN[v - 1] for v in COMP if COMP[v] == c) for c in range(1, K + 1)}
CG = {c: [COMP[b] for a, b in E if COMP[a] == c != COMP[b]] for c in SUM}
DP, BEST = _dp(K, SUM, CG)
assert ORDER == [4, 2, 3, 1] and COMP == {1: 1, 2: 1, 3: 2, 4: 3} and SUM == {1: 9, 2: 2, 3: 7}
assert CG == {1: [2, 3], 2: [], 3: []} and max(DP.values()) == DP[1] == ANSWER


def whole():
    """同一個 SCC 可以全部走遍，再從任意一個房間離開。"""
    route, gain = list('ABCAB'), {'A': 4, 'B': 5, 'C': 3}
    s = Scene('自訂例子：房間 A、B、C 沿著 A→B→C→A 互相抵達。從 A 進入，依序走 A、B、C、A、B，再從 B 離開，三個房間的硬幣 4、5、3 各拿一次，共 12 枚')
    pos = {'A': (150, 100), 'B': (290, 34), 'C': (290, 166)}
    s.rect(96, -6, 252, 212, fill=C.VL, stroke=C.VM, sw=1.6, rx=40)
    g = s.graph(pos, [('A', 'B', '1、4'), ('B', 'C', '2'), ('C', 'A', '3')], directed=True, r=23, fs=19, edge='on', wfs=17)
    s.arrow(40, 100, 122, 100, stroke=C.G, sw=2.8, head=11)
    s.label(34, 100, '進入', fs=17, fw=700, fill=C.G, anchor='end')
    s.arrow(318, 34, 406, 34, stroke=C.G, sw=2.8, head=11)
    s.label(414, 34, '離開', fs=17, fw=700, fill=C.G, anchor='start')
    s.label(414, 116, 'A、B、C 可以互相抵達', fs=16, anchor='start', fw=600)
    s.label(414, 142, '箭頭上的數字是走的順序', fs=16, anchor='start', fill=C.INK3)
    seen, x0, w, gap, y = set(), 112, 64, 10, 254
    s.label(x0 - 14, y + 20, '經過的房間', fs=16, anchor='end', fw=600)
    s.label(x0 - 14, y + 58, '拿到的硬幣', fs=16, anchor='end', fw=600)
    got = 0
    for i, v in enumerate(route):
        new = v not in seen
        seen.add(v)
        got += gain[v] if new else 0
        x = x0 + i * (w + gap)
        s.cell(x, y, w, 40, v, 'soft' if new else 'dim', fs=19)
        s.mono(x + w / 2, y + 58, f'+{gain[v] if new else 0}', fs=18, fw=700, fill=C.V if new else C.FAINT)
    assert got == sum(gain.values()) == 12 and all((a, b) in {('A', 'B'), ('B', 'C'), ('C', 'A')} for a, b in zip(route, route[1:]))
    s.label(x0 + 5 * (w + gap) + 4, y + 58, f'共 {got} 枚', fs=18, fw=700, anchor='start', fill=C.V)
    return s


def order():
    """依編號由大到小計算 dp，指向的 SCC 都已經算好。"""
    total, cg = {1: 4, 2: 5, 3: 1, 4: 6, 5: 2}, {1: [2, 3], 2: [3, 4], 3: [5], 4: [5], 5: []}
    dp, best = _dp(5, total, cg)
    assert dp == {5: 2, 4: 8, 3: 3, 2: 13, 1: 17} and all(c < d for c in cg for d in cg[c])
    now = 2
    s = Scene('自訂例子：五個 SCC 依編號由左到右排列，箭頭都往右。由右往左計算，輪到 2 號時，箭頭指向的 3 號與 4 號已經算好，dp 分別是 3 與 8，所以 2 號是 5 + 8 = 13')
    pos = {c: (60 + (c - 1) * 130, 92) for c in total}
    edges = [(c, d, '') for c in cg for d in cg[c]]
    g = s.graph(pos, edges, directed=True, r=26, fs=20, names=total, edge='ink', bend={(1, 3): 84, (2, 4): 84, (3, 5): -84})
    y = 176
    s.label(18, 92, '硬幣', fs=16, anchor='end', fw=600)
    s.mono(18, y + 20, 'dp', fs=17, anchor='end', fw=600)
    for c in total:
        g[c].style('on' if c == now else 'ok' if c > now else 'plain')
        s.label(pos[c][0], 160, f'{c} 號', fs=16, fw=600, fill=C.INK3)
        s.cell(pos[c][0] - 28, y, 56, 40, '' if c < now else dp[c], 'on' if c == now else 'ok' if c > now else 'ghost', fs=20)
    for d in cg[now]:
        g.edge(now, d).style('on')
    s.arrow(pos[5][0], 240, pos[1][0], 240, stroke=C.MUTED, sw=1.8, head=9)
    s.label(pos[3][0], 260, '計算的順序：編號由大到小', fs=16, fill=C.INK3)
    s.label(pos[3][0], 292, f'2 號的 dp = {total[now]} + max({", ".join(str(dp[d]) for d in cg[now])}) = {dp[now]}', fs=18, fw=700, fill=C.V)
    return s


def run():
    """範例推演：縮點，再依編號由大到小計算 dp。"""
    s = Scene('範例的房間 1 與 2 互相抵達，合併成硬幣 9 枚的 1 號 SCC，指向硬幣 2 枚的 2 號與硬幣 7 枚的 3 號；由大到小計算 dp，依序是 7、2、9 + 7 = 16')
    R = 21
    pos = {1: (84, 86), 2: (84, 206), 3: (236, 86), 4: (236, 206)}
    s.label(160, 8, '原圖', fs=17, fw=700)
    title = s.label(540, 8, '縮點之後', fs=17, fw=700).hide()
    split = s.line(330, 0, 330, 262, stroke=C.LINE, dash='4 5').hide()
    box = s.rect(84 - 36, 86 - 36, 72, 192, fill=C.VL, stroke=C.V, sw=1.8, rx=36).hide()
    alone = [s.rect(236 - 32, y - 32, 64, 64, fill=C.PAPER2, stroke=C.LINE2, sw=1.6, rx=32).hide() for y in (86, 206)]
    g = s.graph(pos, E, directed=True, r=R, fs=18, edge='ink')
    for v, (x, y) in pos.items():
        s.label(x + (-42 if v < 3 else 42), y, f'{COIN[v - 1]} 枚', fs=17, fw=700, fill=C.O, anchor='end' if v < 3 else 'start')
    s.step('範例的 4 個房間與通道，橙色是房間裡的硬幣數。起點與終點任選，目標是收集最多硬幣，每個房間的硬幣只能拿一次。')
    g.edge(1, 2).style('on')
    g.edge(2, 1).style('on')
    g[1].style('on')
    g[2].style('on')
    s.phase(900)
    box.show()
    for a in alone:
        a.show()
    g[1].style('soft')
    g[2].style('soft')
    s.step('房間 1 與 2 可以互相抵達，是同一個 SCC（紫框）。從 3 與 4 走不回其他房間，兩個房間各自是一個 SCC（灰框）。')
    # 右邊是縮點之後的圖
    big = {1: (446, 146), 2: (620, 86), 3: (620, 206)}
    rad = {1: 36, 2: 27, 3: 27}
    node, link = {}, {}
    for c in CG:
        for d in CG[c]:
            (x1, y1), (x2, y2) = big[c], big[d]
            L = math.hypot(x2 - x1, y2 - y1)
            dx, dy = (x2 - x1) / L, (y2 - y1) / L
            link[c, d] = s.arrow(x1 + dx * (rad[c] + 4), y1 + dy * (rad[c] + 4), x2 - dx * (rad[d] + 5), y2 - dy * (rad[d] + 5), stroke=C.INK3, sw=1.8, head=10).hide()
    for c, (x, y) in big.items():
        r = rad[c]
        node[c] = s.cell(x - r, y - r, 2 * r, 2 * r, SUM[c], 'soft' if c == 1 else 'plain', 24 if c == 1 else 20, r).hide()
    rooms = {c: '、'.join(str(v) for v in COMP if COMP[v] == c) for c in big}
    names = {c: s.label(x, y - rad[c] - 14, f'房間 {rooms[c]}', fs=15, fill=C.INK3).hide() for c, (x, y) in big.items()}
    # 從原圖飛過來的房間，圓圈裡寫硬幣數
    fly = {v: s.cell(x - R, y - R, 2 * R, 2 * R, COIN[v - 1], 'soft' if v < 3 else 'plain', 18, R).hide() for v, (x, y) in pos.items()}
    s.phase(30)
    title.show()
    split.show()
    for v, (x, y) in {1: (446, 112), 2: (446, 180), 3: big[2], 4: big[3]}.items():
        fly[v].show().move(x - R, y - R)
    s.phase(900)
    for v in (1, 2):
        fly[v].move(big[1][0] - R, big[1][1] - R)
    s.phase(500)
    for v in fly:
        fly[v].hide()
    for c in big:
        node[c].show()
    node[1].text(f'{COIN[0]}+{COIN[1]}')
    s.phase(1000)
    node[1].text(SUM[1])
    for c in big:
        names[c].show()
    for a in link.values():
        a.show()
    s.step('把每個 SCC 合成一個點，圓圈裡是硬幣總和。房間 1 與 2 合成 4 + 5 = 9 枚，原本通往 3 與 4 的兩條通道保留下來。')
    tag = {c: s.label(x, y + rad[c] + 16, f'{c} 號', fs=16, fw=700).hide() for c, (x, y) in big.items()}
    assert all(c < d for c in CG for d in CG[c])
    for t in tag.values():
        t.show()
    s.step('替 SCC 編號。Kosaraju 演算法找到它們的順序是 1 號、2 號、3 號，每個箭頭都由編號小的指向編號大的。')
    cell = {}
    for c, (x, y) in big.items():
        cx, cy = (x, y + rad[c] + 52) if c == 1 else (x + 64, y)
        cell[c] = s.cell(cx - 28, cy - 18, 56, 36, '', 'ghost', fs=19).hide()
    dpname = [s.mono(big[1][0] - 38, big[1][1] + rad[1] + 52, 'dp', fs=16, fw=600, anchor='end').hide(),
              s.mono(big[2][0] + 64, big[2][1] - 32, 'dp', fs=16, fw=600).hide(),
              s.mono(big[3][0] + 64, big[3][1] - 32, 'dp', fs=16, fw=600).hide()]
    eq = s.label(500, 292, '', fs=18, fw=700, fill=C.V)

    def visit(c, text, cap):
        eq.set(text='')
        for d in cell:
            if d > c:
                node[d].style('ok')
                cell[d].style('ok')
        node[c].style('on')
        for d in CG[c]:
            link[c, d].set(stroke=C.V, sw=2.8)
            cell[d].style('warm' if DP[d] != BEST[c] else 'okfill')
        if CG[c]:
            s.phase(900)
        cell[c].text(DP[c]).style('on')
        eq.set(text=text)
        s.step(cap)

    for n in dpname:
        n.show()
    for c in cell.values():
        c.show()
    visit(3, f'dp[3] = {SUM[3]}', '`dp` 是從該 SCC 出發最多能收集的硬幣數，由編號大的開始算。3 號沒有往外的箭頭，只能拿自己的 7 枚。')
    visit(2, f'dp[2] = {SUM[2]}', '2 號也沒有往外的箭頭，只能拿自己的 2 枚。')
    visit(1, f'dp[1] = {SUM[1]} + max({DP[2]}, {DP[3]}) = {DP[1]}', '1 號可以往 2 號再拿 2 枚，或往 3 號再拿 7 枚，兩個 `dp` 都已經算好。選較大的 7，得到 9 + 7 = 16 枚。')
    for d in cell:
        node[d].style('ok' if d != 2 else 'plain')
        cell[d].style('ok' if d == 1 else 'plain')
    link[1, 3].set(stroke=C.G)
    link[1, 2].set(stroke=C.LINE2, sw=1.8)
    eq.set(text=f'答案 = {max(DP.values())}', fill=C.G)
    for v in (1, 2, 4):
        g[v].style('ok')
    g.edge(1, 2).style('ok')
    g.edge(2, 4).style('ok')
    g.edge(2, 1).style('dim')
    g.edge(1, 3).style('dim')
    assert COIN[0] + COIN[1] + COIN[3] == ANSWER
    s.step('起點可以任選，所以答案是所有 `dp` 的最大值 16。對應的走法是 1 → 2 → 4，收集 4 + 5 + 7 = 16 枚硬幣。')
    return s
