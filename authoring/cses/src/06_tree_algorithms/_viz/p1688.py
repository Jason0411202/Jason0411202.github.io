"""1688 Company Queries II：先調整到同一層，再一起往上跳，停在 LCA 的正下方。"""
from viz import C, Scene, rooted, tree_pos

BOSS = [1, 1, 3, 3]  # 員工 2 到 5 的上司
QUERY = [(4, 5), (2, 5), (1, 4)]
OUT = [3, 1, 1]


def _table(boss, log):
    n = len(boss) + 1
    up = [[0] * (n + 1) for _ in range(log)]
    dep = [0] * (n + 1)
    for i, p in enumerate(boss, 2):
        assert p < i
        up[0][i] = p
        dep[i] = dep[p] + 1
    for j in range(1, log):
        for v in range(1, n + 1):
            up[j][v] = up[j - 1][up[j - 1][v]]
    return up, dep


def jump():
    """自訂的樹橫著畫：左端是根，往右一格深度加 1。"""
    boss = [1] + [2] + list(range(3, 13)) + [2] + list(range(14, 19))  # 2 的下方分成 3–13 與 14–19 兩條
    up, dep = _table(boss, 4)
    n = len(boss) + 1
    a, b = 13, 19
    s = Scene('自訂的樹橫著畫，節點 13 深度 12、節點 19 深度 7：節點 13 先跳 1 層與 4 層到同一層，兩點再一起跳 4 層與 1 層，停在 LCA 節點 2 的正下方')
    x0, gap, ya, yb, r = 78, 48, 92, 200, 17
    mid = (ya + yb) / 2
    pos = {v: (x0 + gap * dep[v], mid if v <= 2 else ya if v <= 13 else yb) for v in range(1, n + 1)}
    pos[0] = (x0 - gap, mid)
    g = s.graph(pos, [(p, i) for i, p in enumerate(boss, 2)], r=r, fs=15)
    g[0].style('dim')
    for d in range(13):
        s.mono(x0 + gap * d, 292, d, fs=13, fill=C.MUTED)
    s.label(x0 - 22, 292, '深度', fs=13, fill=C.MUTED, anchor='end')
    pa, pb = s.pointer(pos[a][0], ya + r + 6, 'a', up=True), s.pointer(pos[b][0], yb - r - 6, 'b', up=False)
    arcs = []

    def arc(v, u, k, color, text):
        """由 v 往左跳到 u 的弧線，k = -1 畫在上方、1 畫在下方，標出層數。"""
        (x1, y1), (x2, y2) = pos[v], pos[u]
        y1, y2 = y1 + k * (r + 3), y2 + k * (r + 3)
        cy = (min(y1, y2) if k < 0 else max(y1, y2)) + k * (34 + 5 * (x1 - x2) / gap)
        top = (y1 + 2 * cy + y2) / 4
        arcs.append(s.path(f'M{x1} {y1} Q{(x1 + x2) / 2} {cy} {x2} {y2}', stroke=color, sw=2.2))
        arcs.append(s.label((x1 + x2) / 2, top + (-11 if k < 0 else 19), text, fs=14, fill=color, fw=600))

    def clear():
        for x in arcs:
            x.hide()
        arcs.clear()

    def paint(*hot, look=()):
        for v in g:
            g[v].style('on' if v in hot else 'warm' if v in look else 'plain' if v else 'dim')
        pa.move(pos[a][0], ya + r + 6)
        pb.move(pos[b][0], yb - r - 6)

    paint(a, b)
    s.step(f'自訂例子：樹橫著畫，左端是根節點 1，每往右一格深度加 1，灰色的 0 代表超出根節點。詢問 a = {a}、b = {b}，深度分別是 {dep[a]} 與 {dep[b]}。')
    diff = dep[a] - dep[b]
    assert diff == 5
    for j in range(4):
        if diff >> j & 1:
            old, a = a, up[j][a]
            clear()
            arc(old, a, -1, C.V, f'{1 << j} 層')
            paint(a, b)
            s.step({0: f'步驟一，調整到同一層。深度差 {diff} 的二進位是 101，第 0 個位元是 1，a 往上跳 1 層到節點 {a}。',
                    2: f'第 2 個位元是 1，a 再往上跳 4 層到節點 {a}。現在兩點的深度都是 {dep[a]}，而且不是同一個節點，進入步驟二。'}[j])
    assert dep[a] == dep[b] and a != b
    for j in (3, 2, 1, 0):
        u, w = up[j][a], up[j][b]
        clear()
        k = 1 << j
        if u != w:
            arc(a, u, -1, C.V, f'{k} 層')
            arc(b, w, 1, C.V, f'{k} 層')
            a, b = u, w
            paint(a, b)
            s.step(f'步驟二，嘗試 {k} 層：到達節點 {u} 與 {w}，兩者不同，代表還在 LCA 的下方，兩點一起跳過去。')
        else:
            arc(a, u, -1, C.R, f'{k} 層')
            arc(b, w, 1, C.R, f'{k} 層')
            paint(a, b, look=(u,))
            s.step(f'步驟二，層數由大到小嘗試。往上 {k} 層都超出根節點，`up[{j}]` 都是 0，兩者相同，不跳。' if not u else
                   f'嘗試 {k} 層：兩點都到達節點 {u}，相同。節點 {u} 是共同祖先，但可能不是最低的一個，為了避免跳過頭，不跳。')
    clear()
    paint(a, b)
    c = up[0][a]
    assert c == up[0][b] == 2 and a != b
    g[c].style('okfill')
    g.edge(c, a).style('ok')
    g.edge(c, b).style('ok')
    s.step(f'所有層數都嘗試完，兩點停在 LCA 正下方的節點 {a} 與 {b}，因此 LCA 是它們共同的上司 `up[0][{a}]` = {c}。')
    return s


def run():
    up, dep = _table(BOSS, 3)
    edges = [(p, i) for i, p in enumerate(BOSS, 2)]
    kids, _ = rooted(edges)
    s = Scene('範例的三筆詢問：4 與 5 的上司都是 3；5 先跳到 3，再與 2 取得共同的上司 1；4 往上 2 層到達 1，與另一點相等')
    g = s.graph(tree_pos(kids, 1, 60, 36, 100, 84), edges)
    for d in range(3):
        s.label(330, 41 + 84 * d, f'深度 {d}', fs=13, fill=C.MUTED, anchor='start')
    rows = []
    s.label(436, 34, '詢問', fs=14, fill=C.MUTED)
    s.label(560, 34, '答案', fs=14, fill=C.MUTED)
    for k, (a, b) in enumerate(QUERY):
        rows.append((s.cell(400, 48 + 48 * k, 72, 36, f'{a}  {b}', 'plain', 16), s.cell(532, 48 + 48 * k, 56, 36, '', 'plain', 17)))

    def paint(k, a, b, start=None, ans=None):
        for v in g:
            g[v].style('okfill' if v == ans else 'on' if v in (a, b) else 'pale' if v == start else 'plain')
        for p, q in edges:
            g.edge(p, q).style('idle')
        for i, (c, d) in enumerate(rows):
            c.style('on' if i == k else 'plain')

    def answer(k, c):
        assert c == OUT[k]
        rows[k][1].text(c).style('ok')

    s.step('範例的樹以員工 1 為根，三筆詢問依序處理。')
    a, b = QUERY[0]
    assert dep[a] == dep[b]
    paint(0, a, b)
    s.step('詢問 4、5：深度都是 2，不必調整。任何一種層數都會讓兩點到達同一個節點，例如往上 1 層都是 3、往上 2 層都是 1，所以都不跳。')
    c = up[0][a]
    paint(0, a, b, ans=c)
    g.edge(3, 4).style('ok')
    g.edge(3, 5).style('ok')
    answer(0, c)
    s.step('兩點原本就在 LCA 的正下方，答案是 `up[0][4]` = 3。')
    a, b = QUERY[1]
    x = up[0][b]
    assert dep[b] - dep[a] == 1 and up[0][x] == up[0][a] == 1
    paint(1, a, x, start=b)
    g.edge(3, 5).style('on')
    s.step('詢問 2、5：員工 5 較深，深度差 1，先往上跳 1 層到員工 3。現在是 2 與 3，深度都是 1。')
    paint(1, a, x, ans=1)
    g.edge(1, 2).style('ok')
    g.edge(1, 3).style('ok')
    answer(1, up[0][x])
    s.step('往上 1 層都是 1，再往上都是 0，每一種都相同，所以都不跳。答案是 `up[0][3]` = 1。')
    a, b = QUERY[2]
    x = up[1][b]
    assert dep[b] - dep[a] == 2 and x == a
    paint(2, 0, 0, start=b, ans=x)
    g.edge(3, 4).style('on')
    g.edge(1, 3).style('on')
    answer(2, x)
    s.step('詢問 1、4：深度差是 2，員工 4 往上跳 2 層到達員工 1，與另一點相等，代表員工 1 就是員工 4 的祖先，立即回傳 1。')
    return s
