"""1130 Tree Matching：每個節點兩個狀態；u 與 v 配對時，把 v 的子樹換成 dp[v][0] 再加 1。"""
from viz import C, Scene, rooted, tree_pos

EDGES = [(1, 2), (1, 3), (3, 4), (3, 5)]
OUT = 2
BIG = [(1, 2), (1, 3), (1, 4), (3, 5), (4, 6), (6, 7)]


def _dp(kids, root=1):
    """與 AC 程式相同的轉移，回傳 {節點: (不配對, 配對)}。"""
    dp = {}

    def dfs(u):
        for v in kids[u]:
            dfs(v)
        d0 = sum(max(dp[v]) for v in kids[u])
        d1 = 0
        for v in kids[u]:
            d1 = max(d1, d0 - max(dp[v]) + dp[v][0] + 1)
        dp[u] = (d0, d1)

    dfs(root)
    return dp


def _chosen(kids, dp, u, k):
    """節點 u 取第 k 格時，子樹內選了哪些邊。"""
    pick = lambda v: 0 if dp[v][0] >= dp[v][1] else 1
    mate = next((v for v in kids[u] if dp[u][0] - max(dp[v]) + dp[v][0] + 1 == dp[u][1]), None) if k else None
    out = [(u, mate)] if mate else []
    for v in kids[u]:
        out += _chosen(kids, dp, v, 0 if v == mate else pick(v))
    return out


def _valid(edges):
    ends = [v for e in edges for v in e]
    return len(ends) == len(set(ends))


def state():
    """節點 3 有沒有與子節點配對，決定父節點還能不能選 1–3。"""
    kids, _ = rooted(EDGES)
    s = Scene('範例的節點 3 有兩種情況：沒有與子節點配對時，1–3 還可以選；已經與節點 4 配對時，1–3 不能再選')
    for k, (title, name, used) in enumerate((('3 沒有與子節點配對', 'dp[3][0]', False), ('3 已經與 4 配對', 'dp[3][1]', True))):
        x = 60 + k * 340
        pos = tree_pos(kids, 1, x, 78, 84, 78)
        (cx, cy), (lx, ly), (rx, _) = pos[3], pos[4], pos[5]
        s.label(x + 84, 10, title, fs=16, fw=700)
        s.mono(x + 84, 34, name, fs=15, fill=C.MUTED)
        s.rect(lx - 34, cy - 30, rx - lx + 68, ly - cy + 60, fill=C.PAPER2, stroke='none', sw=0, rx=18)
        s.label(cx, ly + 44, '3 的子樹', fs=13, fill=C.MUTED)
        g = s.graph(pos, EDGES)
        g.edge(1, 3).style('bad' if used else 'ok').path.set(dash='6 6')
        g[3].style('ok' if used else 'plain')
        if used:
            g.edge(3, 4).style('ok')
            g[4].style('ok')
        mx, my = g.edge(1, 3).at(0.5)
        s.mark(mx, my, not used, r=10)
        s.label(mx + 22, my - 8, '不能選 1–3' if used else '還可以選 1–3', fs=15, fw=600, anchor='start', fill=C.R if used else C.G)
        if k:
            s.line(x - 62, 2, x - 62, ly + 50, stroke=C.LINE, dash='4 5')
    return s


def pair():
    kids, _ = rooted(BIG)
    dp = _dp(kids)
    assert (dp[2], dp[3], dp[4], dp[1]) == ((0, 0), (0, 1), (1, 1), (2, 3))
    s = Scene('自訂的樹：節點 1 有三個子節點，依序嘗試與 2、3、4 配對，配對的子樹改取左格再加 1，三種結果是 3、2、3')
    X = {2: 110, 3: 270, 4: 430}
    pos = {1: (270, 30), 2: (X[2], 104), 3: (X[3], 104), 4: (X[4], 104), 5: (X[3], 172), 6: (X[4], 172), 7: (X[4], 240)}
    g = s.graph(pos, BIG)
    cell = {}
    for v in kids[1]:
        x0 = X[v] - 27 - 84 if v == 2 else X[v] + 27  # 2 的格子放在左邊，避免碰到 1–2 這條邊
        for k in (0, 1):
            cell[v, k] = s.cell(x0 + k * 44, 89, 40, 30, dp[v][k], 'plain', 17)
            s.label(x0 + 20 + k * 44, 131, ('不配對', '配對')[k], fs=13, fill=C.MUTED)
    vd = [s.var(540, 14 + 44 * k, f'dp[1][{k}]', '', w=46, style='idle') for k in (0, 1)]
    # 第一排：每棵子樹取用的邊數；第二排：與各個子節點配對的結果
    ya, yb = 286, 362
    s.label(64, ya + 18, '取用的值', fs=14, fill=C.MUTED, anchor='end')
    s.label(64, yb + 18, '配對結果', fs=14, fill=C.MUTED, anchor='end')
    take = {v: s.cell(X[v] - 24, ya, 48, 36, '', 'idle', 18) for v in kids[1]}
    plus = s.cell(530, ya, 48, 36, '', 'idle', 18)
    total = s.cell(630, ya, 48, 36, '', 'idle', 18)
    for v in kids[1]:
        s.label(X[v], ya + 48, f'{v} 的子樹', fs=13, fill=C.MUTED)
        s.label(X[v], yb + 48, f'與 {v} 配對', fs=13, fill=C.MUTED)
    s.label(554, ya + 48, '新的一對', fs=13, fill=C.MUTED)
    s.label(654, ya + 48, '合計', fs=13, fill=C.MUTED)
    for x, t in ((190, '+'), (350, '+'), (492, '+'), (604, '=')):
        s.mono(x, ya + 18, t, fs=18, fill=C.MUTED)
    res = {v: s.cell(X[v] - 24, yb, 48, 36, '', 'idle', 18) for v in kids[1]}
    form = s.label(500, yb + 18, '', fs=17, anchor='start', fw=600)

    def paint(mate=None):
        """依目前的選法塗色，回傳每棵子樹取用的值。"""
        used = {}
        for a, b in BIG:
            g.edge(a, b).style('idle')
        for v in g:
            g[v].style('on' if v in (1, mate) else 'plain')
        for v in kids[1]:
            k = 0 if v == mate or dp[v][0] >= dp[v][1] else 1
            used[v] = dp[v][k]
            cell[v, k].style('ok')
            cell[v, 1 - k].style('plain')
            take[v].text(used[v]).style('ok')
            for a, b in _chosen(kids, dp, v, k):
                g.edge(a, b).style('ok')
        if mate:
            g.edge(1, mate).style('on')
        return used

    g[1].style('on')
    s.step('自訂例子：要計算節點 1，三個子節點都已經算好，左格是 `dp[v][0]`，右格是 `dp[v][1]`。下方兩排是每棵子樹取用的值，以及每一種配對的結果。')
    base = paint()
    d0 = sum(base.values())
    assert d0 == dp[1][0]
    total.text(d0).style('ok')
    vd[0].set(d0, 'warm')
    s.step('節點 1 不配對：三棵子樹互不影響，各取兩格的較大值，合計 0 + 1 + 1 = 2，這就是 `dp[1][0]`。綠線是子樹內選的邊，也是 2 條。')
    vd[0].set(style='ok')
    caps = {2: '節點 1 與 2 配對：紫線是新的一對，加 1。節點 2 的左格是 0，與原本取用的 0 相同，合計由 2 變成 2 − 0 + 0 + 1 = 3，`dp[1][1]` 先記為 3。',
            3: '節點 1 與 3 配對：原本取用的右格 1 來自紅色的 3–5，節點 3 已經用掉，這條邊不能再選，改取左格 0。合計是 2 − 1 + 0 + 1 = 2，沒有超過 3。',
            4: '節點 1 與 4 配對：節點 4 的左格也是 1，綠線 6–7 沒有用到節點 4，不受影響。合計是 2 − 1 + 1 + 1 = 3，沒有超過 3。'}
    best = 0
    for v in kids[1]:
        paint()
        for w in kids[1]:
            if res[w].st == 'warm':
                res[w].style('plain')
        plus.text('').style('idle')
        total.text(d0).style('idle')
        form.set(text='')
        g[v].style('on')
        g.edge(1, v).style('on')
        old, new = max(dp[v]), dp[v][0]
        if old != new:
            cell[v, 1].style('bad')
            take[v].style('bad')
            for a, b in _chosen(kids, dp, v, 1):
                g.edge(a, b).style('bad')
        s.phase(800)
        used = paint(v)
        if old != new:
            cell[v, 1].style('bad')
            cell[v, 0].style('warm')
            take[v].style('warm')
            for a, b in _chosen(kids, dp, v, 1):
                g.edge(a, b).style('bad')
        plus.text(1).style('warm')
        got = sum(used.values()) + 1
        assert got == d0 - old + new + 1
        sel = [(1, v)] + [e for w in kids[1] for e in _chosen(kids, dp, w, 0 if w == v or dp[w][0] >= dp[w][1] else 1)]
        assert _valid(sel) and len(sel) == got
        total.text(got).style('warm')
        res[v].text(got).style('warm')
        form.set(text=f'{d0} − {old} + {new} + 1 = {got}')
        vd[1].set(max(best, got), 'warm' if got > best else 'plain')
        best = max(best, got)
        s.step(caps[v])
    assert best == dp[1][1] and [res[v].t.text for v in kids[1]] == ['3', '2', '3']
    paint(2)
    g.edge(1, 2).style('ok')
    for v in (1, 2):
        g[v].style('ok')
    plus.text(1).style('ok')
    total.text(best).style('ok')
    for v in kids[1]:
        res[v].style('ok' if res[v].t.text == str(best) else 'dim')
    vd[1].set(best, 'ok')
    form.set(text='')
    s.step('三種配對的結果是 3、2、3，取最大值，`dp[1][1]` = 3。綠線是其中一種選法 1–2、3–5、6–7，每個節點最多用到一次。')
    return s


def run():
    kids, _ = rooted(EDGES)
    dp = _dp(kids)
    s = Scene('範例的樹由葉節點往上計算兩個狀態，節點 3 得到 0 與 1，節點 1 得到 1 與 2，答案 2 對應的邊是 1–2 與 3–4')
    g = s.graph(tree_pos(kids, 1, 104, 40, 112, 88), EDGES)
    W = 36
    cells = {}
    for v, (x, y) in g.pos.items():
        x0 = x - 27 - 2 * W - 4 if v in (2, 4) else x + 27
        cells[v] = [s.cell(x0 + k * (W + 4), y - 15, W, 30, '', 'idle', 17) for k in (0, 1)]
    s.label(452, 24, '左格', fs=14, fill=C.MUTED, anchor='start')
    s.mono(490, 24, 'dp[u][0]', fs=14, fill=C.MUTED, anchor='start')
    s.label(566, 24, '不與子節點配對', fs=14, fill=C.MUTED, anchor='start')
    s.label(452, 48, '右格', fs=14, fill=C.MUTED, anchor='start')
    s.mono(490, 48, 'dp[u][1]', fs=14, fill=C.MUTED, anchor='start')
    s.label(566, 48, '與某個子節點配對', fs=14, fill=C.MUTED, anchor='start')
    head = s.mono(452, 104, '', fs=16, anchor='start', fw=600)
    lines = [s.label(452, 138 + 30 * k, '', fs=16, anchor='start') for k in range(2)]
    done, stack = set(), [1]

    def show(hot=None, mate=None, look=(), drop=None):
        """hot 是剛算出來的 (節點, 第幾格)，mate 是目前嘗試配對的子節點，look 是這一步取用的格子，drop 是被換掉的格子。"""
        for v in g:
            g[v].style('ok' if v in done and v != mate else 'on' if v in stack or v == mate else 'plain')
            for k, c in enumerate(cells[v]):
                c.style('warm' if (v, k) == hot else 'bad' if (v, k) == drop else 'soft' if (v, k) in look else 'dim' if k and c.t.text == '0' and not kids[v] else
                        'ok' if v in done and c.t.text else 'plain')
        for a, b in EDGES:
            g.edge(a, b).style('on' if b == mate or a in stack and b in stack else 'idle')

    show()
    s.step('範例的樹以節點 1 為根。每個節點旁有兩格，父節點要用到子節點的這兩格，因此由葉節點往上計算。')

    def dfs(u):
        for v in kids[u]:
            stack.append(v)
            dfs(v)
        for t in [head] + lines:
            t.set(text='')
        if not kids[u]:
            for c in cells[u]:
                c.text(0)
            show((u, 0))
            path = ' → '.join(f'dfs({v})' for v in stack)
            if u == 2:
                s.step(f'沿著 `{path}` 往下走。節點 2 是葉節點，沒有子節點可以配對，左格是 0，右格維持初始值 0，以灰色表示。')
            else:
                s.step(f'沿著 `{path}` 往下走，節點 {u} 也是葉節點，兩格都是 0。')
            done.add(u)
            stack.pop()
            return
        best = {v: 0 if dp[v][0] >= dp[v][1] else 1 for v in kids[u]}
        d0 = sum(dp[v][k] for v, k in best.items())
        cells[u][0].text(d0)
        head.set(text=f'dp[{u}][0] = ' + ' + '.join(str(max(dp[v])) for v in kids[u]) + f' = {d0}')
        show((u, 0), look=list(best.items()))
        nums = ' + '.join(str(max(dp[v])) for v in kids[u])
        s.step(f'返回節點 {u}，先算左格。不與子節點配對時，子節點 {kids[u][0]}、{kids[u][1]} 各取兩格的較大值，`dp[{u}][0]` = {nums} = {d0}。')
        d1 = 0
        for i, v in enumerate(kids[u]):
            old, new = max(dp[v]), dp[v][0]
            got = d0 - old + new + 1
            better = got > d1
            lines[i].set(text=f'與 {v} 配對：{d0} − {old} + {new} + 1 = {got}')
            d1 = max(d1, got)
            cells[u][1].text(d1)
            other = [(w, best[w]) for w in kids[u] if w != v]
            if best[v]:  # 先標出要換掉的右格，再換成左格
                show(None, v, other, drop=(v, 1))
                s.phase(700)
            show((u, 1) if better else None, v, [(v, 0)] + other, drop=(v, 1) if best[v] else None)
            if u == 3 and i == 0:
                cap = f'右格要逐一嘗試每個子節點。與 4 配對：4 的子樹由原本取用的 0 換成左格 0，再加上 3–4 這條邊，0 − 0 + 0 + 1 = {got}。'
            elif u == 3:
                cap = f'與 5 配對：情況與 4 相同，也得到 {got}，沒有比較大，`dp[3][1]` 維持 1。'
            elif i == 0:
                cap = f'再算節點 1 的右格。與 2 配對：2 的子樹由原本取用的 0 換成左格 0，再加上 1–2 這條邊，1 − 0 + 0 + 1 = {got}。'
            else:
                cap = f'與 3 配對：3 的子樹由紅色的右格 1 換成左格 0，再加上 1–3 這條邊，1 − 1 + 0 + 1 = {got}，比 2 小，`dp[1][1]` 維持 2。'
            s.step(cap)
        assert (d0, d1) == dp[u]
        done.add(u)
        stack.pop()

    dfs(1)
    ans = max(dp[1])
    pick = _chosen(kids, dp, 1, 0 if dp[1][0] >= dp[1][1] else 1)
    assert ans == OUT == len(pick) and _valid(pick) and pick == [(1, 2), (3, 4)]
    show()
    head.set(text=f'max({dp[1][0]}, {dp[1][1]}) = {ans}')
    lines[0].set(text='')
    lines[1].set(text='')
    for a, b in pick:
        g.edge(a, b).style('ok')
        g[a].style('okfill')
        g[b].style('okfill')
    g[5].style('plain')
    cells[1][1].style('okfill')
    s.step('根節點兩格的較大值 2 就是答案，與範例相同。綠線 1–2 與 3–4 是對應的選法，節點 5 沒有配對，每個節點最多用到一次。')
    return s
