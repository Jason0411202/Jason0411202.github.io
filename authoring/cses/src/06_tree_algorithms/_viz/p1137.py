"""1137 Subtree Queries：DFS 重新編號之後，子樹就是陣列上連續的一段。"""
from viz import C, Scene, rooted, tree_pos

EDGES = [(1, 2), (1, 3), (3, 4), (3, 5)]
VAL = [4, 2, 5, 2, 1]
QUERY = [(2, 3), (1, 5, 3), (2, 3)]
OUT = [8, 10]


def _number(kids):
    """與 AC 程式相同的 dfs，回傳 tin、tout 與進入的順序。"""
    tin, tout, order = {}, {}, []

    def dfs(v):
        order.append(v)
        tin[v] = len(order)
        for u in kids[v]:
            dfs(u)
        tout[v] = len(order)

    dfs(1)
    return tin, tout, order


def _sub(kids, v):
    return [v] + [w for u in kids[v] for w in _sub(kids, u)]


def number():
    edges = [(1, 3), (1, 2), (3, 6), (3, 4), (4, 7), (2, 5)]
    kids, par = rooted(edges)
    tin, tout, order = _number(kids)
    assert order == [1, 3, 6, 4, 7, 2, 5]
    n = len(order)
    s = Scene('自訂的樹依 DFS 進入的順序 1、3、6、4、7、2、5 重新編號，節點 3 的子樹拿到連續的編號 2 到 5')
    g = s.graph(tree_pos(kids, 1, 60, 26, 104, 66), edges)
    side = {1: 'right', 3: 'left', 2: 'left', 4: 'right', 6: 'down', 7: 'down', 5: 'down'}
    tags = {v: g.tag(v, '', side[v], fs=14, color=C.MUTED) for v in g}
    x0, w, step = 372, 44, 49
    timer = s.var(x0, 0, 'timer', 0, w=46, namew=58)
    s.label(x0 - 12, 58, '新編號', fs=13, fill=C.MUTED, anchor='end')
    s.label(x0 - 12, 90, '節點', fs=13, fill=C.MUTED, anchor='end')
    s.label(x0 - 12, 137, '子樹', fs=13, fill=C.MUTED, anchor='end')
    cell = {i: s.cell(x0 + step * (i - 1), 70, w, 40, '', 'plain', 18) for i in range(1, n + 1)}
    for i in cell:
        s.mono(cell[i].cx, 58, i, fs=13, fill=C.MUTED)
    dep = {1: 0}
    for v in order[1:]:
        dep[v] = dep[par[v]] + 1
    bar, stack, left, count = {}, [], set(), [0]

    def paint(new=None):
        for v in g:
            st = 'warm' if v == new else 'on' if v in stack else 'ok' if v in left else 'plain'
            g[v].style(st)
            if v in bar:
                cell[tin[v]].style('soft' if st == 'on' else st)
                bar[v].style('ok' if v in left else 'soft')
        for p, q in edges:
            g.edge(p, q).style('on' if p in stack and q in stack else 'idle')

    def enter(v):
        """進入 v：給新編號，路徑上每個節點的橫條都延伸一格。"""
        count[0] += 1
        t = count[0]
        assert t == tin[v]
        stack.append(v)
        timer.set(t)
        cell[t].text(v)
        tags[v].set(text=t, fill=C.O)
        bar[v] = s.cell(cell[t].x, 126 + 28 * dep[v], w, 22, v, 'soft', 14, 5)
        for u in stack[:-1]:
            bar[u].resize(w=cell[t].x + w - cell[tin[u]].x)
        for u in stack[:-1]:
            tags[u].set(fill=C.MUTED)
        paint(v)

    def leave(v):
        assert stack[-1] == v and count[0] == tout[v]
        stack.pop()
        left.add(v)
        tags[v].set(text=f'[{tin[v]}, {tout[v]}]', fill=C.G)
        paint()

    enter(1)
    s.step('自訂例子：DFS 從節點 1 開始。每進入一個節點，`timer` 加 1 當作它的新編號 `tin`，再把節點寫進陣列的那一格。橙色是剛進入的節點。')
    enter(3)
    s.step('進入節點 3，`tin[3]` = 2。下方的橫條記錄每個節點從進入到現在發出的編號。紫色的節點 1 還沒離開，它的橫條也延伸到第 2 格。')
    enter(6)
    s.phase(700)
    leave(6)
    s.step('進入節點 6，`tin[6]` = 3。它沒有子節點，隨即離開，記下 `tout[6]` = 3。綠色代表已經離開，橫條不再改變。')
    enter(4)
    s.step('進入節點 4，`tin[4]` = 4。路徑上的節點 1、3 都還沒離開，橫條一起延伸到第 4 格；節點 6 已經離開，橫條停在第 3 格。')
    enter(7)
    s.phase(700)
    leave(7)
    s.step('進入節點 7，`tin[7]` = 5，隨即離開，`tout[7]` = 5。節點 1、3、4 的橫條都延伸到第 5 格。')
    leave(4)
    s.phase(700)
    leave(3)
    assert [order[i - 1] for i in range(tin[3], tout[3] + 1)] == [3, 6, 4, 7] and sorted(_sub(kids, 3)) == [3, 4, 6, 7]
    s.step('節點 4、3 的子樹都走完，依序離開，`tout` 都是目前的 `timer`，也就是 5。節點 3 的橫條停在第 2 到 5 格，正好是 3、6、4、7。')
    enter(2)
    s.step('進入節點 2，`tin[2]` = 6。只有節點 1 還沒離開，所以只有它的橫條跟著延伸；節點 3 的橫條不會再改變。')
    enter(5)
    s.phase(700)
    leave(5)
    s.phase(500)
    leave(2)
    s.phase(500)
    leave(1)
    s.step('進入節點 5，`tin[5]` = 7。之後節點 5、2、1 依序離開，`tout` 都是 7。每個節點都得到一段 [`tin`, `tout`]。')
    for v in g:
        mine = v in _sub(kids, 3)
        g[v].style('tealfill' if mine else 'plain')
        cell[tin[v]].style('tealfill' if mine else 'plain')
        bar[v].style('teal' if v == 3 else 'dim')
        tags[v].set(fill=C.T if v == 3 else C.MUTED)
    for p, q in edges:
        g.edge(p, q).style('teal' if p in _sub(kids, 3) else 'idle')
    s.step('每棵子樹都對應到連續的一段。例如青色是節點 3 的子樹，在陣列上就是第 `tin[3]` = 2 格到第 `tout[3]` = 5 格。')
    return s


def run():
    kids, _ = rooted(EDGES)
    tin, tout, order = _number(kids)
    n = len(order)
    assert order == [1, 2, 3, 4, 5] and [tout[v] for v in order] == [5, 2, 5, 4, 5]
    val, arr, out = [0] + VAL, [0] * (n + 1), []
    for v in range(1, n + 1):
        arr[tin[v]] = val[v]
    query = lambda i: sum(arr[1:i + 1])
    s = Scene('範例的三筆詢問：節點 3 的子樹對應位置 3 到 5，總和是 8；節點 5 的值由 1 改成 3 之後，總和變成 10')
    g = s.graph(tree_pos(kids, 1, 40, 30, 108, 82), EDGES)
    side = {1: 'right', 2: 'down', 3: 'right', 4: 'down', 5: 'down'}
    tags = {v: g.tag(v, f'值 {val[v]}', side[v], fs=14, color=C.INK3) for v in g}
    x0 = 372
    ask, ans = [], []
    s.label(x0 - 14, 18, '詢問', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 14, 60, '輸出', fs=14, fill=C.MUTED, anchor='end')
    for k, q in enumerate(QUERY):
        ask.append(s.cell(x0 + 88 * k, 0, 78, 36, ' '.join(map(str, q)), 'plain', 17))
        ans.append(s.cell(x0 + 88 * k, 44, 78, 32, '', 'plain', 17))
    a = s.arr(x0, 138, arr[1:], size=46, gap=6, fs=18, h=42)
    s.label(x0 - 14, 122, '節點', fs=13, fill=C.MUTED, anchor='end')
    s.label(x0 - 14, a[1].cy, '值', fs=14, fill=C.MUTED, anchor='end')
    s.label(x0 - 14, a.y + a.h + 12, '位置', fs=13, fill=C.MUTED, anchor='end')
    for v in g:
        s.mono(a.cx(tin[v]), 122, v, fs=13, fill=C.MUTED)
    extra = []

    def begin(k):
        for q in extra:
            q.hide()
        extra.clear()
        for i, q in enumerate(ask):
            q.style('on' if i == k else 'plain')
        for v in g:
            g[v].style('plain')
            tags[v].set(fill=C.INK3)
        a.style(1, n, 'idle')
        for p, q in EDGES:
            g.edge(p, q).style('idle')

    def show(u):
        """節點 u 的子樹與它在陣列上的區間用同一種顏色。"""
        mine = _sub(kids, u)
        assert sorted(tin[v] for v in mine) == list(range(tin[u], tout[u] + 1))
        for v in mine:
            g[v].style('tealfill')
            a[tin[v]].style('tealfill')
        for p, q in EDGES:
            g.edge(p, q).style('teal' if p in mine else 'idle')

    def ask_sum(k, u):
        hi, lo = query(tout[u]), query(tin[u] - 1)
        extra.append(a.brace(1, tout[u], f'query({tout[u]}) = {hi}', dy=34, color=C.INK3, fs=14, mono=True))
        extra.append(a.brace(1, tin[u] - 1, f'query({tin[u] - 1}) = {lo}', dy=0, color=C.O, fs=14, mono=True))
        out.append(hi - lo)
        ans[k].text(hi - lo).style('ok')
        return hi, lo, ' + '.join(str(arr[i]) for i in range(tin[u], tout[u] + 1))

    s.step('範例的 DFS 依 1、2、3、4、5 的順序進入，新編號與原編號相同。節點旁是它的值，右側陣列的第 `tin[v]` 格存放節點 v 的值。')
    begin(0)
    show(3)
    s.step('詢問 `2 3`：節點 3 的子樹是 3、4、5，對應陣列的第 `tin[3]` = 3 格到第 `tout[3]` = 5 格，樹與陣列用相同的青色標出。')
    hi, lo, parts = ask_sum(0, 3)
    assert (hi, lo, parts) == (14, 6, '5 + 2 + 1')
    s.step(f'BIT 求出前 `tout[3]` = 5 格的總和 {hi}，再減去橙色括號中前 `tin[3] - 1` = 2 格的總和 {lo}，剩下的就是青色的 {parts} = {out[-1]}，輸出 {out[-1]}。')
    begin(1)
    _, u, x = QUERY[1]
    d = x - val[u]
    g[u].style('on')
    a[tin[u]].style('bad')
    s.phase(900)
    arr[tin[u]] += d
    val[u] = x
    assert arr[tin[u]] == x and d == 2
    a[tin[u]].text(arr[tin[u]]).style('warm')
    tags[u].set(text=f'值 {x}', fill=C.O)
    s.step(f'詢問 `1 5 3`：節點 5 的值由 1 改成 3，差值 `x - val[5]` = 3 - 1 = {d}，所以在位置 `tin[5]` = {tin[u]} 加上 {d}，再把 `val[5]` 更新為 3。這一筆不輸出。')
    begin(2)
    show(3)
    s.phase(700)
    hi, lo, parts = ask_sum(2, 3)
    assert out == OUT and parts == '5 + 2 + 3'
    s.step(f'詢問 `2 3`：樹沒有改變，仍然是第 3 到 5 格。前 5 格的總和變成 {hi}，減去前 2 格的總和 {lo}，得到 {parts} = {out[-1]}，輸出 {out[-1]}。')
    return s
