from viz import *

N = 6
E = [(1, 2), (1, 3), (2, 3), (2, 4), (2, 6), (3, 5), (3, 6), (4, 5)]
SAMPLE = [1, 2, 6, 3, 2, 4, 5, 3, 1]
POS = {1: (40, 112), 2: (190, 30), 3: (190, 194), 6: (320, 112), 4: (450, 30), 5: (450, 194)}
R = 21


def _hierholzer():
    """與 AC 程式相同的堆疊寫法，鄰居依輸入順序檢查。回傳（事件清單, path）。事件是 ('go', u, v) 或 ('pop', u)。"""
    adj = {v: [] for v in range(1, N + 1)}
    for i, (a, b) in enumerate(E):
        adj[a].append((b, i))
        adj[b].append((a, i))
    assert all(len(adj[v]) % 2 == 0 for v in adj)
    used, ptr, st, path, log = [False] * len(E), dict.fromkeys(adj, 0), [1], [], []
    while st:
        u = st[-1]
        while ptr[u] < len(adj[u]) and used[adj[u][ptr[u]][1]]:
            ptr[u] += 1
        if ptr[u] == len(adj[u]):
            path.append(u)
            st.pop()
            log.append(('pop', u))
        else:
            v, i = adj[u][ptr[u]]
            used[i] = True
            st.append(v)
            log.append(('go', u, v))
    return log, path


LOG, PATH = _hierholzer()
ROUTE = PATH[::-1]


def _legal(route):
    """路線是否從 1 出發回到 1，而且每條街道恰好走一次。"""
    walked = sorted(tuple(sorted(e)) for e in zip(route, route[1:]))
    return route[0] == route[-1] == 1 and walked == sorted(E)


assert ROUTE == [1, 2, 3, 5, 4, 2, 6, 3, 1] != SAMPLE and _legal(ROUTE) and _legal(SAMPLE)
CUT = next(i for i, e in enumerate(LOG) if e[0] == 'pop')
FIRST = [e[1:] for e in LOG[:CUT]]                          # 第一圈走過的街道
SECOND = [e[1:] for e in LOG[CUT:] if e[0] == 'go']         # 第二圈走過的街道
assert FIRST == [(1, 2), (2, 3), (3, 1)] and SECOND == [(3, 5), (5, 4), (4, 2), (2, 6), (6, 3)]


def _node(s, x, y, name='', style='plain', r=R, fs=18):
    return s.cell(x - r, y - r, 2 * r, 2 * r, name, style, fs, r)


def _spoke(s, x, y, ang, kind, style, text='', r=R, out=78, fs=15, dash=None):
    """路口 (x, y) 旁的一條街道，ang 是角度（0 度朝右，正值朝下）。kind 是 in（走進來）、out（離開）或空字串（還沒走過）。"""
    c, d = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    near, far = (x + c * (r + 3), y + d * (r + 3)), (x + c * out, y + d * out)
    color, sw = EDGES[style]
    if kind == 'in':
        s.arrow(*far, *near, stroke=color, sw=sw, head=10, dash=dash)
    elif kind == 'out':
        s.arrow(*near, *far, stroke=color, sw=sw, head=10, dash=dash)
    else:
        s.line(*near, *far, stroke=color, sw=sw, dash=dash, cap='round')
    if text:
        s.label(x + c * (out + 14), y + d * (out + 14), text, fs=fs, fill=color, fw=700, anchor='end' if c < -0.3 else 'start' if c > 0.3 else 'middle')


def degree():
    """經過路口時街道兩兩成對，度數是奇數時湊不成對。"""
    s = Scene('左圖：途中的路口每經過一次，用掉走進來與離開的街道各一條。中圖：路口 1 最先離開與最後回來的街道湊成一對。右圖：度數是 3 的路口第二次走進來之後沒有街道可以離開')
    X, y = (104, 318, 532), 100
    for x, t in zip(X, ('途中的路口', '路口 1', '度數是 3 的路口')):
        s.label(x, 10, t, fs=17, fw=700, fill=C.R if t[0] == '度' else C.INK)
    x = X[0]
    _spoke(s, x, y, 205, 'in', 'on', '1')
    _spoke(s, x, y, -25, 'out', 'on', '2')
    _spoke(s, x, y, 155, 'in', 'teal', '3')
    _spoke(s, x, y, 25, 'out', 'teal', '4')
    _node(s, x, y)
    x = X[1]
    _spoke(s, x, y, -25, 'out', 'on', '1')
    _spoke(s, x, y, 155, 'in', 'teal', '2')
    _spoke(s, x, y, 25, 'out', 'teal', '3')
    _spoke(s, x, y, 205, 'in', 'on', '4')
    _node(s, x, y, 1)
    x = X[2]
    _spoke(s, x, y, 205, 'in', 'on', '1')
    _spoke(s, x, y, -25, 'out', 'on', '2')
    _spoke(s, x, y, 155, 'in', 'bad', '3')
    _node(s, x, y, '', 'bad')
    s.mark(x + 78, y + 36, False, r=11)
    for x, a, b, c in zip(X, ('走進來、離開各用 1 條', '最先離開、最後回來是一對', '第 3 條走進來之後'), ('度數 4 = 2 + 2', '度數 4 = 2 + 2', '沒有街道可以離開'), (C.INK3, C.INK3, C.R)):
        s.label(x, 184, a, fs=15, fill=c, fw=500)
        s.label(x, 208, b, fs=15, fill=c, fw=500)
    for x in (211, 425):
        s.line(x, 0, x, 216, stroke=C.LINE, dash='4 5')
    return s


def enter():
    """走進途中的路口時，用掉的街道是奇數；回到路口 1 時是偶數。"""
    s = Scene('度數都是 4 的兩種路口。走進途中的路口時，已經用掉 1 條或 3 條，至少還剩 1 條；回到路口 1 時，已經用掉 2 條或 4 條，用掉 4 條時一條都不剩')
    s.legend(84, 8, [('on', '剛走進來的街道'), ('dim', '先前走過'), ('okfill', '還沒走過')], fs=15, gap=28)
    ANG = [205, -25, 155, 25]
    cases = [('途中的路口', '第 1 次走進來', 1), ('途中的路口', '第 2 次走進來', 3), ('路口 1', '第 1 次回來', 2), ('路口 1', '第 2 次回來', 4)]
    for k, (name, when, used) in enumerate(cases):
        x, y = 76 + k * 158, 138
        start = name == '路口 1'
        # 途中的路口從走進來開始，路口 1 從離開開始
        kinds = ['out', 'in', 'out', 'in'] if start else ['in', 'out', 'in', 'out']
        ang = [-25, 155, 25, 205] if start else ANG
        assert kinds[used - 1] == 'in' and used % 2 == (0 if start else 1)
        for i in range(4):
            if i < used - 1:
                _spoke(s, x, y, ang[i], kinds[i], 'idle', out=66)
            elif i == used - 1:
                _spoke(s, x, y, ang[i], 'in', 'on', out=66)
            else:
                _spoke(s, x, y, ang[i], '', 'ok', out=66)
        left = 4 - used
        _node(s, x, y, 1 if start else '', 'plain' if left else 'bad')
        s.label(x, 62, when, fs=16, fw=700)
        s.label(x, 210, f'用掉 {used} 條', fs=16, fill=C.INK3, fw=500)
        s.label(x, 234, f'還剩 {left} 條', fs=16, fill=C.G if left else C.R, fw=700)
    s.label(155, 264, '途中的路口：用掉的是奇數', fs=16, fw=700, fill=C.V)
    s.label(471, 264, '路口 1：用掉的是偶數', fs=16, fw=700, fill=C.V)
    s.line(313, 44, 313, 272, stroke=C.LINE, dash='4 5')
    return s


def splice():
    """第一圈走完還有街道沒走過，從圈上的路口 3 再走出一圈，接進第一圈。"""
    s = Scene('範例走完第一圈 1→2→3→1 之後還剩 5 條街道，從圈上的路口 3 出發走出第二圈 3→5→4→2→6→3，用第二圈取代第一圈中的路口 3，得到 1 2 3 5 4 2 6 3 1')
    g = s.graph(POS, FIRST + SECOND, directed=True, r=R, fs=18)
    for e in FIRST:
        g.edge(*e).style('on')
    for e in SECOND:
        g.edge(*e).style('teal')
    g[3].style('warm')
    loops = [1, 2, 3, 1], [3, 5, 4, 2, 6, 3]
    assert loops[0] == [1] + [b for _, b in FIRST] and loops[1] == [3] + [b for _, b in SECOND]
    k = loops[0].index(3)
    assert loops[0][:k] + loops[1] + loops[0][k + 1:] == ROUTE
    w, gap, x0 = 40, 6, 112
    at = lambda i: x0 + i * (w + gap)
    y1, y2, y3 = 256, 318, 394
    s.label(x0 - 14, y1 + 18, '第一圈', fs=16, fw=700, anchor='end', fill=C.V)
    s.label(x0 - 14, y2 + 18, '第二圈', fs=16, fw=700, anchor='end', fill=C.T)
    s.label(x0 - 14, y3 + 18, '接合之後', fs=16, fw=700, anchor='end')
    for i, v in enumerate(loops[0]):
        j = i if i <= k else i + len(loops[1]) - 1
        s.cell(at(i if i < k else 2 if i == k else 8), y1, w, 36, v, 'warm' if i == k else 'soft', fs=18)
    for i, v in enumerate(loops[1]):
        s.cell(at(k + i), y2, w, 36, v, 'warm' if v == 3 else 'teal', fs=18)
    for i, v in enumerate(ROUTE):
        s.cell(at(i), y3, w, 36, v, 'soft' if i < k or i > k + 5 else 'warm' if v == 3 else 'teal', fs=18)
    return s


def run():
    """範例推演：堆疊版本的 Hierholzer 演算法。"""
    s = Scene('在範例上用堆疊執行 Hierholzer 演算法：先走 1→2→3→1，在路口 1 無路可走而取出；退到路口 3 時再走 3→5→4→2→6→3，最後全部取出，反轉後得到 1 2 3 5 4 2 6 3 1')
    walk = FIRST + SECOND
    g = s.graph(POS, E, r=R, fs=18, edge='ink')
    w = s.graph(POS, walk, directed=True, r=R)
    order = [(a, b, i) for i, (a, b) in enumerate(zip(ROUTE, ROUTE[1:]), 1)]
    assert sorted((a, b) for a, b, _ in order) == sorted(walk)
    o = s.graph(POS, order, directed=True, r=R, edge='ok', wfs=17)
    for h in (w, o):
        for v in h:
            h[v].hide()
        for a, b in walk:
            h.edge(a, b).hide()
    s.label(POS[1][0], POS[1][1] + 38, '郵局', fs=14, fill=C.MUTED)
    st = s.queue(70, 244, 9, w=42, h=38, gap=6, fs=19)
    path = s.queue(70, 312, 9, w=42, h=38, gap=6, fs=19)
    s.mono(56, 270, 'st', fs=17, fw=600, anchor='end')
    name = s.mono(56, 338, 'path', fs=17, fw=600, anchor='end')
    st.push(1)
    g[1].style('on')
    s.step('圓圈是路口，線是街道，目標是每條街道恰好走一次再回到郵局。`st` 記錄走到目前路口的路線，最右邊就是目前的路口（紫色）；`path` 記錄已經無路可走的路口。')

    def go(u, v, color, ms=520):
        assert st.values()[-1] == u
        g.edge(u, v).hide()
        w.edge(u, v).show().style('on' if color == 'soft' else color)
        g[u].style('plain')
        g[v].style('on')
        st.push(v, style=color)
        s.phase(ms)

    def pop(ms=360):
        """把 st 最右邊的路口移到 path，目前的位置退回前一個路口。"""
        c = st.items[-1][1]
        d = path.push(st.values()[-1], style=c.st)
        target = d.x, d.y
        d.move(c.x, c.y).hide()
        s.phase(30)
        u = st.pop(-1)
        d.show().move(*target)
        g[u].style('plain')
        if len(st):
            g[st.values()[-1]].style('on')
        s.phase(ms)
        return u

    for u, v in FIRST:
        go(u, v, 'soft')
    s.step('每次沿著一條還沒走過的街道往前走，有好幾條時選最先輸入的。依序走過 1 → 2 → 3 → 1（紫色），回到了郵局。')
    g[1].style('bad')
    s.phase(900)
    assert pop() == LOG[CUT][1] == 1
    s.step('路口 1 的兩條街道都走過了，無路可走。把 1 從 `st` 取出，放進 `path`，目前的位置退回前一個路口 3。')
    left = [e for e in E if 3 in e and (e not in FIRST and e[::-1] not in FIRST)]
    assert left == [(3, 5), (3, 6)]
    for e in left:
        g.edge(*e).style('warm')
    s.phase(900)
    for e in left:
        g.edge(*e).style('ink')
    for u, v in SECOND:
        go(u, v, 'teal')
    s.step('路口 3 還有兩條沒走過的街道，從這裡再走出一圈：3 → 5 → 4 → 2 → 6 → 3（青色），路口接在 `st` 的右邊。所有街道都走過了。')
    g[3].style('bad')
    s.phase(900)
    rest = [e[1] for e in LOG[CUT + 1:] if e[0] == 'pop']
    assert rest == [3, 6, 2, 4, 5, 3, 2, 1] and len(st) == len(rest)
    for u in rest:
        assert pop(300) == u
    assert path.values() == PATH and len(st) == 0
    s.step('沒有街道可走，從 `st` 的右邊開始，依序把 3、6、2、4、5、3、2、1 取出並放進 `path`，`st` 空了就結束。')
    cells = [c for _, c in path.items]
    xs = [c.x for c in cells]
    for c, x in zip(cells, xs[::-1]):
        c.move(x)
    name.set(text='反轉')
    s.step('`path` 最先放入的是路線的最後一站，所以要反轉，得到 1 2 3 5 4 2 6 3 1。青色的第二圈剛好接在第一圈的 3 後面。')
    for a, b in walk:
        w.edge(a, b).hide()
        o.edge(a, b).show()
    for c in cells:
        c.style('ok')
    s.step('依照答案的順序替街道標上 1 到 8：每條街道恰好走一次，從郵局出發，也回到郵局。與範例的路線不同，但同樣合法。')
    return s
