"""1674 Subordinates：子樹大小由下往上累加。"""
from viz import C, Scene, rooted, tree_pos

BOSS = [1, 1, 2, 3]  # 員工 2 到 5 的直屬上司
OUT = [4, 1, 1, 0, 0]


def run():
    edges = [(p, i) for i, p in enumerate(BOSS, 2)]
    kids, _ = rooted(edges)
    n = len(BOSS) + 1
    s = Scene('範例的 5 位員工排成一棵樹，DFS 先算完下屬的子樹大小，再加總得到上司的子樹大小，最後各減 1')
    g = s.graph(tree_pos(kids, 1, 60, 30, 130, 80), edges)
    tags = {v: g.tag(v, '', 'left' if v in (2, 4) else 'right') for v in g}
    out = s.arr(392, 92, [''] * n, name='下屬人數', size=46)
    sub, stack, done = {}, [1], set()

    def show(hot=None, add=()):
        for v in g:
            g[v].style('warm' if v == hot else 'ok' if v in done else 'on' if v in stack else 'plain')
            tags[v].set(text=f'sub={sub[v]}' if v in sub else '', fill=C.O if v == hot else C.G)
        for a, b in edges:
            g.edge(a, b).style('warm' if b in add else 'on' if a in stack and b in stack else 'idle')

    show()
    s.step('每位員工是一個節點，線的上端是直屬上司。員工 1 是根，`dfs(1)` 要先算完所有下屬，才能算出自己的子樹大小。')

    def dfs(u):
        for v in kids[u]:
            stack.append(v)
            dfs(v)
        sub[u] = 1 + sum(sub[v] for v in kids[u])
        show(u, kids[u])
        if not kids[u]:
            path = ' → '.join(f'dfs({v})' for v in stack)
            s.step(f'沿著 `{path}` 往下走。員工 {u} 沒有下屬，子樹只有自己，`sub[{u}] = 1`。')
        else:
            expr = ' + '.join(['1'] + [f'sub[{v}]' for v in kids[u]])
            nums = ' + '.join(['1'] + [str(sub[v]) for v in kids[u]])
            s.step(f'返回員工 {u}，下屬都已經算完：`sub[{u}] = {expr}` = {nums} = {sub[u]}，其中的 1 是員工 {u} 自己。')
        done.add(u)
        stack.pop()

    dfs(1)
    ans = [sub[v] - 1 for v in range(1, n + 1)]
    assert ans == OUT
    for i, a in enumerate(ans, 1):
        out[i].text(a).style('ok')
    show()
    s.step('子樹大小包含自己，每位員工各減 1 就是下屬人數，輸出 4 1 1 0 0。')
    return s


def order():
    boss = {2: 3, 3: 1, 4: 2}
    line = (1, 3, 2, 4)
    edges = [(boss[i], i) for i in line[1:]]
    s = Scene('員工 2 的上司是員工 3，依編號由大到小累加時，員工 3 太早把自己的值加給員工 1，員工 1 最後只得到 2')
    g = s.graph({v: (90 + 150 * k, 60) for k, v in enumerate(line)}, edges)
    s.label(90, 24, '根', fs=13, fill=C.MUTED)
    val = {v: s.cell(g.pos[v][0] - 24, 100, 48, 38, 1, 'plain', 17) for v in g}
    s.mono(52, 124, 'sub', fs=14, fill=C.MUTED, anchor='end')
    sub = dict.fromkeys(g, 1)
    s.step('自訂例子：線的左端是上司，員工 3 的上司是 1，員工 2 的上司是 3，員工 4 的上司是 2。`sub` 一開始都是 1，正確的結果由左到右應是 4、3、2、1。')
    cap = {4: '依編號由大到小處理。i = 4：把 `sub[4] = 1` 加給上司 2，`sub[2]` 變成 2。',
           3: 'i = 3：把 `sub[3] = 1` 加給上司 1，`sub[1]` 變成 2。這時員工 2 還沒有加到員工 3，加上去的 1 不是員工 3 真正的子樹大小。',
           2: 'i = 2：把 `sub[2] = 2` 加給上司 3，`sub[3]` 變成 3。員工 1 先前拿到的是舊的值，不會再更新，最後停在 2，正確答案是 4。'}
    for i in (4, 3, 2):
        p = boss[i]
        sub[p] += sub[i]
        for v in g:
            g[v].style('plain')
            val[v].style('plain')
        for a, b in edges:
            g.edge(a, b).style('idle')
        bad = i == 3
        g[i].style('bad' if bad else 'on')
        g.edge(p, i).style('bad' if bad else 'on')
        val[i].style('bad' if bad else 'soft')
        val[p].text(sub[p]).style('bad' if bad else 'warm')
        if i == 2:
            val[1].style('badfill')
        s.step(cap[i])
    assert sub == {1: 2, 3: 3, 2: 2, 4: 1}
    return s
