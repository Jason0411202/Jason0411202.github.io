from viz import *

N = 5
PORTALS = [(1, 2), (2, 3), (3, 1), (3, 4), (4, 5), (5, 4)]
G = {v: [b for a, b in PORTALS if a == v] for v in range(1, N + 1)}
RG = {v: [a for a, b in PORTALS if b == v] for v in range(1, N + 1)}
C1, C2 = (1, 2, 3), (4, 5)      # 兩個王國，C1 有傳送門通往 C2


def _dfs1(starts):
    """第一次 DFS，與 AC 程式相同，另外記錄每顆行星進入與離開的時間。回傳 order、進入時間、離開時間。"""
    order, t_in, t_out, clock = [], {}, {}, [0]

    def dfs(u):
        clock[0] += 1
        t_in[u] = clock[0]
        for v in G[u]:
            if v not in t_in:
                dfs(v)
        clock[0] += 1
        t_out[u] = clock[0]
        order.append(u)

    for u in starts:
        if u not in t_in:
            dfs(u)
    return order, t_in, t_out


def _dfs2(order):
    """第二次 DFS，與 AC 程式相同。回傳 comp，以及每個王國依序檢查的傳送門 [(從, 到, 是否走過去)]。"""
    comp, log = {}, []

    def dfs(u, c):
        comp[u] = c
        for v in RG[u]:
            log[-1].append((u, v, v not in comp))
            if v not in comp:
                dfs(v, c)

    for u in order[::-1]:
        if u not in comp:
            log.append([])
            dfs(u, len(log))
    return comp, log


ORDER, T_IN, T_OUT = _dfs1(range(1, N + 1))
COMP, LOG = _dfs2(ORDER)
assert ORDER == [5, 4, 3, 2, 1] and [COMP[v] for v in range(1, N + 1)] == [1, 1, 1, 2, 2]
assert LOG == [[(1, 3, True), (3, 2, True), (2, 1, False)], [(4, 3, False), (4, 5, True), (5, 4, False)]]


def _hull(points, d):
    """把一群點包在一起的圓角外框，每個點到外框的距離是 d。圓弧經過正上、正下、正左、正右時都放一個端點，畫布才量得到範圍。"""
    ps, q = sorted(set(points)), math.pi / 2

    def half(seq):
        h = []
        for p in seq:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) <= (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]):
                h.pop()
            h.append(p)
        return h[:-1]

    h = half(ps) + half(ps[::-1]) or ps
    out = [math.atan2(y2 - y1, x2 - x1) - q for (x1, y1), (x2, y2) in zip(h, h[1:] + h[:1])]   # 每條邊朝外的方向
    at = lambda v, a: f'{num(v[0] + d * math.cos(a))} {num(v[1] + d * math.sin(a))}'
    path = 'M' + at(h[0], out[-1])
    for k, v in enumerate(h):
        a = out[k - 1]
        b = a + ((out[k] - a) % math.tau or math.tau)
        stops = [j * q for j in range(math.floor(a / q + 1e-9) + 1, math.ceil(b / q - 1e-9))] + [b]
        path += ''.join(f' A{num(d)} {num(d)} 0 0 1 {at(v, t)}' for t in stops)
        path += f' L{at(h[(k + 1) % len(h)], b)}'
    return path + ' Z'


def _blob(s, pos, group, fill, stroke, d=33):
    return s.path(_hull([pos[v] for v in group], d), fill=fill, stroke=stroke, sw=1.8, join='round', op=1)


def _aim(e, back, head=9):
    """把箭頭移到另一端。線不動，箭頭沿著線滑過去。"""
    def shift(p, k):
        """沿著線在 p 這一端的方向移動 k，正值往線的外側。"""
        d = math.hypot(p[0] - e.c[0], p[1] - e.c[1])
        return p[0] + (p[0] - e.c[0]) / d * k, p[1] + (p[1] - e.c[1]) / d * k

    a, b = (shift(e.p, -3), shift(e.q, 3)) if back else (e.p, e.q)
    tip = a if back else b
    ang = math.atan2(tip[1] - e.c[1], tip[0] - e.c[0])
    h = [(tip[0] - head * math.cos(ang + t), tip[1] - head * math.sin(ang + t)) for t in (0.45, -0.45)]
    pt = lambda p: f'{num(p[0])} {num(p[1])}'
    mid = f'Q{pt(e.c)} ' if 'Q' in e.path.a['d'] else 'L'
    e.path.set(d=f'M{pt(a)} {mid}{pt(b)} M{pt(h[0])} L{pt(tip)} L{pt(h[1])}')


def _place(x, y, w=322):
    """五顆行星的位置，左右總寬 w。"""
    return {1: (x, y), 2: (x, y + 116), 3: (x + w * 0.32, y + 58), 4: (x + w * 0.68, y + 58), 5: (x + w, y + 58)}


def border():
    """反轉之後，先處理哪一個王國會影響結果。"""
    s = Scene('反轉所有傳送門之後的兩種處理順序：左圖先從 4 出發，沿著 4 到 3 走進另一個王國，五顆行星混在一起；右圖先從 1 出發只走到 3 與 2，再從 4 出發只走到 5')
    for x, title, ok in ((30, '先從下游的 4 出發', False), (384, '先從上游的 1 出發', True)):
        pos = _place(x, 78, 278)
        s.label(x + 139, 14, title, fs=17, fw=700, fill=C.G if ok else C.R)
        if ok:
            _blob(s, pos, C1, C.GL, C.G, 28)
            _blob(s, pos, C2, C.TL, C.T, 28)
        else:
            _blob(s, pos, C1 + C2, C.RL, C.R, 28)
        g = s.graph(pos, PORTALS, directed=True, r=20, fs=18, edge='ink')
        for e in PORTALS:
            _aim(g.edge(*e), True)
        if ok:
            walked, skip = [(u, v) for run in LOG for u, v, go in run if go], (4, 3)
            for u, v in walked:
                g.edge(v, u).style('ok' if COMP[u] == 1 else 'teal')
            g.edge(skip[1], skip[0]).style('bad')
            s.mark(*g.edge(skip[1], skip[0]).at(0.5), False, r=11)
        else:
            comp, log = _dfs2([1, 2, 3, 5, 4])
            assert set(comp.values()) == {1}
            for u, v, go in log[0]:
                if go:
                    g.edge(v, u).style('bad')
        g[1 if ok else 4].style('okfill' if ok else 'badfill')
        if ok:
            g[4].style('tealfill')
        s.label(x + 139, 244, '兩個王國各自分開' if ok else '五顆行星混成一個王國', fs=16, fw=600, fill=C.G if ok else C.R)
    return s


def time():
    """不論先走進哪一個王國，最晚離開的行星都在上游的 C。"""
    s = Scene('第一次 DFS 中每顆行星從進入到離開的時間：左圖先走進王國 C，右圖先走進王國 D，兩種情況最晚離開的行星都屬於 C')
    unit = 25
    for x, start, title in ((60, 1, '先走進 C：從 1 開始'), (420, 4, '先走進 D：從 4 開始')):
        order, t_in, t_out = _dfs1([start] + list(range(1, N + 1)))
        assert order[-1] in C1 and max(t_out[v] for v in C1) > max(t_out[v] for v in C2)
        s.label(x + 5 * unit, 14, title, fs=17, fw=700)
        for k, v in enumerate(C1 + C2):
            y = 38 + k * 34 + (14 if v in C2 else 0)
            up = v in C1
            last = v == max(C1 if up else C2, key=t_out.get)
            s.mono(x - 14, y + 13, v, fs=17, fw=700, fill=C.G if up else C.T)
            w = (t_out[v] - t_in[v] + 1) * unit - 4
            s.cell(x + (t_in[v] - 1) * unit, y, w, 26, '', ('okfill' if last else 'ok') if up else 'tealfill' if last else 'teal')
            if last:
                s.label(x + (t_in[v] - 1) * unit + w / 2, y + 13, '最晚離開', fs=15, fill=C.WHITE, fw=600)
        for name, y0, y1, color in (('C', 38, 132, C.G), ('D', 154, 214, C.T)):
            s.line(x - 32, y0, x - 32, y1, stroke=color, sw=2.4)
            s.label(x - 46, (y0 + y1) / 2, name, fs=18, fw=700, fill=color)
        s.arrow(x, 238, x + 10 * unit - 4, 238, stroke=C.MUTED, sw=1.8, head=8)
        s.label(x + 5 * unit, 258, '時間', fs=15, fill=C.MUTED)
    return s


def first():
    """第一次 DFS：離開時才放進 order。"""
    s = Scene('第一次 DFS 從行星 1 出發，依序走到 2、3、4、5，走到底之後依序離開 5、4、3、2、1，離開的順序就是 order')
    pos = _place(60, 50)
    g = s.graph(pos, PORTALS, directed=True, r=22, fs=19, edge='ink')
    s.mono(98, 239, 'order', fs=17, fill=C.MUTED, anchor='end', fw=600)
    q = s.queue(112, 214, N, w=48, h=36, fs=18, style='warm')
    s.legend(60, 292, [('plain', '還沒走過'), ('on', '在目前的路徑上'), ('warm', '已經離開')], fs=15, gap=26)

    def go(a, b):
        g.edge(a, b).style('on')
        s.phase(460)
        g[b].style('on')

    def leave(u, back=None):
        g[u].style('warm')
        q.push(u)
        if back:
            g.edge(back, u).style('ink')

    g[1].style('on')
    s.step('圓圈是行星，箭頭是傳送門。從行星 1 開始 DFS。一顆行星的傳送門全部檢查完之後才離開它，離開時放進下方的 `order`。')
    go(1, 2)
    s.phase(420)
    go(2, 3)
    s.step('從 1 走到 2，再走到 3。紫色的箭頭連成目前的路徑。')
    g.edge(3, 1).style('bad')
    s.phase(900)
    g.edge(3, 1).style('ink')
    go(3, 4)
    s.step('3 有兩個傳送門。第一個通往 1，已經走過，不必再走；第二個通往 4，走到 4。')
    go(4, 5)
    s.phase(500)
    g.edge(5, 4).style('bad')
    s.phase(900)
    g.edge(5, 4).style('ink')
    s.step('從 4 走到 5。5 唯一的傳送門通往 4，已經走過，所以 5 的傳送門全部檢查完了。')
    leave(5, 4)
    s.step('離開 5，放進 `order`，退回 4。5 是第一顆離開的行星。')
    leave(4, 3)
    s.step('4 的傳送門也全部檢查完了，離開 4，放進 `order`，退回 3。')
    leave(3, 2)
    s.phase(700)
    leave(2, 1)
    s.phase(700)
    leave(1)
    s.step('同樣的道理，3、2、1 依序離開。')
    assert q.values() == ORDER
    q[N - 1].style('okfill')
    g[1].style('okfill')
    s.step('五顆行星都走過了。`order` 由左到右是離開的先後，依序是 5 4 3 2 1，最晚離開的是綠色的 1。')
    return s


def second():
    """第二次 DFS：反轉所有傳送門，依 order 由後往前分配王國。"""
    s = Scene('第二次 DFS：反轉所有傳送門之後，依 order 由後往前處理，從 1 走到 3、2 得到王國 1，從 4 走到 5 得到王國 2，輸出 1 1 1 2 2')
    pos = _place(60, 50)
    blob = {1: _blob(s, pos, C1, C.GL, C.GM).hide(), 2: _blob(s, pos, C2, C.TL, C.TM).hide()}
    g = s.graph(pos, PORTALS, directed=True, r=22, fs=19, edge='ink')
    order = s.arr(112, 222, ORDER, size=48, gap=8, h=38, fs=18, index=False, style='plain')
    s.mono(98, 241, 'order', fs=17, fill=C.MUTED, anchor='end', fw=600)
    ptr = order.pointer(N, color=C.V).hide()
    comp = s.arr(112, 302, [0] * N, size=48, gap=8, h=38, fs=18, style='ghost')
    s.mono(98, 321, 'comp', fs=17, fill=C.MUTED, anchor='end', fw=600)
    k = s.var(444, 222, 'k', 0, w=48, h=38, fs=18, namew=26)
    fill, line = {1: 'okfill', 2: 'tealfill'}, {1: 'ok', 2: 'teal'}

    def edge(a, b):
        """反轉之後的 a → b 是原圖的 b → a，畫面上是同一條線。"""
        return g.edge(b, a)

    def give(v):
        g[v].style(fill[COMP[v]])
        comp[v].text(COMP[v]).style(fill[COMP[v]])

    def look(v):
        """指標移到 order 中的行星 v，右邊處理過的格子變淡。"""
        i = ORDER.index(v) + 1
        order.point(ptr, i)
        ptr.show()
        for j in range(1, N + 1):
            order[j].style('on' if j == i else 'dim' if j > i else 'plain')

    s.step('原圖與第一次 DFS 得到的 `order`。最下面的 `comp` 是每顆行星所屬的王國，0 代表還沒分配；`k` 是目前找到的王國數。')
    for e in PORTALS:
        g.edge(*e).style('warm')
        _aim(g.edge(*e), True)
    s.phase(1100)
    for e in PORTALS:
        g.edge(*e).style('ink')
    s.step('先把所有傳送門反轉。原本由 3 通往 4 的傳送門，現在由 4 通往 3。接下來依 `order` 由右往左處理。')
    look(1)
    s.phase(500)
    k.set(1)
    give(1)
    s.step('最右邊是 1，還沒分配，代表找到新的王國，`k` 變成 1。從 1 出發，把 1 分配給王國 1。')
    for u, v, go in LOG[0][:2]:
        edge(u, v).style(line[1])
        s.phase(520)
        give(v)
        s.phase(300) if v == 3 else None
    s.step('1 的傳送門通往 3，3 的傳送門通往 2。兩顆都還沒分配，同樣屬於王國 1。')
    edge(2, 1).style('bad')
    s.phase(900)
    edge(2, 1).style('ink')
    blob[1].show()
    s.step('2 的傳送門只通往 1，已經分配過。王國 1 找完了，沒有任何傳送門從綠框往外走。')
    look(2)
    s.phase(700)
    look(3)
    s.step('往左是 2 與 3，都已經分配，略過。')
    look(4)
    s.phase(500)
    k.set(2)
    give(4)
    s.step('接著是 4，還沒分配，又找到新的王國，`k` 變成 2。從 4 出發，把 4 分配給王國 2。')
    edge(4, 3).style('bad')
    x = s.mark(*edge(4, 3).at(0.5), False, r=11)
    s.step('4 的第一個傳送門通往 3。3 已經屬於王國 1，不再走進去，兩個王國就不會混在一起。')
    x.hide()
    edge(4, 3).style('ink')
    edge(4, 5).style(line[2])
    s.phase(520)
    give(5)
    s.phase(700)
    blob[2].show()
    s.step('4 的第二個傳送門通往 5，還沒分配，屬於王國 2。5 的傳送門只通往 4，已經分配過，王國 2 找完了。')
    look(5)
    s.phase(700)
    ptr.hide()
    order[1].style('dim')
    k.set(style='okfill')
    s.step('最左邊的 5 已經分配，處理完畢。共有 2 個王國，依編號輸出 1 1 1 2 2，與範例相同。')
    return s
