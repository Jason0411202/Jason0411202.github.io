from viz import *

N = 5
E = [(1, 2), (1, 3), (2, 4), (2, 5), (3, 1), (4, 2)]
SAMPLE = [1, 3, 1, 2, 4, 2, 5]
POS = {3: (40, 128), 1: (190, 128), 2: (340, 128), 5: (490, 128), 4: (340, 20)}
R = 21


def _hierholzer(n, edges):
    """與 AC 程式相同：先檢查入度與出度，再用堆疊走訪，出去的傳送門依輸入順序使用。
    回傳（事件清單, path），度數條件不成立時回傳 None。事件是 ('go', u, v) 或 ('pop', u)。"""
    adj, indeg, outdeg = {v: [] for v in range(1, n + 1)}, dict.fromkeys(range(1, n + 1), 0), dict.fromkeys(range(1, n + 1), 0)
    for a, b in edges:
        adj[a].append(b)
        outdeg[a] += 1
        indeg[b] += 1
    if outdeg[1] - indeg[1] != 1 or indeg[n] - outdeg[n] != 1 or any(indeg[v] != outdeg[v] for v in range(2, n)):
        return None
    ptr, st, path, log = dict.fromkeys(adj, 0), [1], [], []
    while st:
        u = st[-1]
        if ptr[u] < len(adj[u]):
            st.append(adj[u][ptr[u]])
            log.append(('go', u, st[-1]))
            ptr[u] += 1
        else:
            path.append(u)
            st.pop()
            log.append(('pop', u))
    return log, path


LOG, PATH = _hierholzer(N, E)
ROUTE = PATH[::-1]
assert ROUTE == SAMPLE and sorted(zip(ROUTE, ROUTE[1:])) == sorted(E)
CUT = next(i for i, e in enumerate(LOG) if e[0] == 'pop')
FIRST = [e[1:] for e in LOG[:CUT]]                          # 第一次一直走到終點
SECOND = [e[1:] for e in LOG[CUT:] if e[0] == 'go']         # 退回之後再走出的一圈
assert FIRST == [(1, 2), (2, 4), (4, 2), (2, 5)] and SECOND == [(1, 3), (3, 1)]
# 內文提到的無解例子：度數條件成立，但從 1 走不到 2 與 3
assert len(_hierholzer(4, [(1, 4), (2, 3), (3, 2)])[1]) == 2


def _node(s, x, y, name='', style='plain', r=R, fs=18):
    return s.cell(x - r, y - r, 2 * r, 2 * r, name, style, fs, r)


def _spoke(s, x, y, ang, kind, style, r=R, out=78):
    """關卡 (x, y) 旁的一個傳送門，ang 是角度（0 度朝右，正值朝下），kind 是 in（進來）或 out（出去）。"""
    c, d = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    near, far = (x + c * (r + 3), y + d * (r + 3)), (x + c * out, y + d * out)
    color, sw = EDGES[style]
    a, b = (far, near) if kind == 'in' else (near, far)
    s.arrow(*a, *b, stroke=color, sw=sw, head=10)


def degree():
    """途中的關卡進出成對，關卡 1 多一個出去的，關卡 n 多一個進來的。"""
    s = Scene('途中的關卡每次經過都用掉一個進來與一個出去的傳送門，入度等於出度；關卡 1 最先離開，出度比入度多 1；關卡 n 最後抵達，入度比出度多 1')
    X, y = (104, 318, 532), 98
    names = '途中的關卡', '關卡 1（起點）', '關卡 n（終點）'
    spokes = ([(205, 'in', 'on'), (-25, 'out', 'on'), (155, 'in', 'teal'), (25, 'out', 'teal')],
              [(-25, 'out', 'warm'), (155, 'in', 'teal'), (25, 'out', 'teal')],
              [(155, 'in', 'teal'), (25, 'out', 'teal'), (205, 'in', 'warm')])
    notes = '進來與出去兩兩成對', '最先離開，多 1 個出去的', '最後抵達，多 1 個進來的'
    for x, name, sp, note, label in zip(X, names, spokes, notes, ('', 1, 'n')):
        s.label(x, 10, name, fs=17, fw=700)
        for ang, kind, style in sp:
            _spoke(s, x, y, ang, kind, style)
        _node(s, x, y, label)
        i, o = (sum(k == t for _, k, _ in sp) for t in ('in', 'out'))
        warm = i != o
        s.label(x, 180, note, fs=15, fill=C.O if warm else C.INK3, fw=600 if warm else 500)
        s.label(x, 206, f'入度 {i}，出度 {o}', fs=16, fw=700)
    for x in (211, 425):
        s.line(x, 0, x, 214, stroke=C.LINE, dash='4 5')
    return s


def enter():
    """走進三種關卡的當下，出去的傳送門還剩幾個。"""
    s = Scene('走進途中的關卡或回到關卡 1 時，都還剩 1 個沒用過的出口；走進關卡 n 時，唯一的出口已經用過，無路可走')
    s.legend(92, 8, [('on', '剛走進來'), ('dim', '先前用過'), ('okfill', '還沒用過，可以離開')], fs=15, gap=28)
    X, y = (104, 318, 532), 142
    cases = [('走進途中的關卡', '', [(205, 'in', 'idle'), (-25, 'out', 'idle'), (155, 'in', 'on'), (25, 'out', 'ok')]),
             ('回到關卡 1', 1, [(-25, 'out', 'idle'), (155, 'in', 'on'), (25, 'out', 'ok')]),
             ('走進關卡 n', 'n', [(205, 'in', 'idle'), (-25, 'out', 'idle'), (155, 'in', 'on')])]
    for x, (title, label, sp) in zip(X, cases):
        s.label(x, 58, title, fs=17, fw=700)
        for ang, kind, style in sp:
            _spoke(s, x, y, ang, kind, style)
        used_in = sum(k == 'in' for _, k, _ in sp)
        used_out = sum(k == 'out' and st == 'idle' for _, k, st in sp)
        left = sum(st == 'ok' for *_, st in sp)
        assert left == (0 if label == 'n' else 1) and used_in - used_out == (0 if label == 1 else 1)
        _node(s, x, y, label, 'plain' if left else 'bad')
        s.label(x, 222, f'進來 {used_in} 次，離開 {used_out} 次', fs=16, fill=C.INK3, fw=500)
        s.label(x, 248, f'還剩 {left} 個出口' if left else '沒有出口，停在這裡', fs=16, fill=C.G if left else C.R, fw=700)
    for x in (211, 425):
        s.line(x, 42, x, 256, stroke=C.LINE, dash='4 5')
    return s


def run():
    """範例推演：先走到終點，退回時再接上一圈，最後反轉。"""
    s = Scene('在範例上執行：先走 1→2→4→2→5 停在終點，退回關卡 1 之後再走出一圈 1→3→1，取出的順序是 5 2 4 2 1 3 1，反轉後得到 1 3 1 2 4 2 5')
    walk = FIRST + SECOND
    g = s.graph(POS, E, directed=True, r=R, fs=18, edge='ink')
    order = [(a, b, i) for i, (a, b) in enumerate(zip(ROUTE, ROUTE[1:]), 1)]
    o = s.graph(POS, order, directed=True, r=R, edge='ok', wfs=17)
    for v in o:
        o[v].hide()
    for e in E:
        o.edge(*e).hide()
    s.label(POS[1][0], POS[1][1] + 38, '起點', fs=14, fill=C.MUTED)
    s.label(POS[5][0], POS[5][1] + 38, '終點', fs=14, fill=C.MUTED)
    st = s.queue(120, 196, 7, w=44, h=38, gap=6, fs=19)
    path = s.queue(120, 264, 7, w=44, h=38, gap=6, fs=19)
    s.mono(106, 222, 'st', fs=17, fw=600, anchor='end')
    name = s.mono(106, 290, 'path', fs=17, fw=600, anchor='end')
    st.push(1)
    g[1].style('on')
    s.step('圓圈是關卡，箭頭是單向的傳送門，目標是每個傳送門恰好用一次，從 1 走到 5。`st` 記錄走到目前關卡的路線，最右邊就是目前的關卡（紫色）；`path` 記錄已經無路可走的關卡。')

    def go(u, v, color, ms=560):
        assert st.values()[-1] == u
        g.edge(u, v).style('on' if color == 'soft' else color)
        g[u].style('plain')
        g[v].style('on')
        st.push(v, style=color)
        s.phase(ms)

    def pop(ms=420):
        """把 st 最右邊的關卡移到 path，目前的位置退回前一個關卡。"""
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
    s.step('每次沿著一個還沒用過的傳送門往前走，有好幾個時選最先輸入的。依序走過 1 → 2 → 4 → 2 → 5（紫色），抵達終點。')
    g[5].style('bad')
    s.phase(900)
    assert pop() == 5
    s.step('關卡 5 沒有出去的傳送門，無路可走。把 5 從 `st` 取出，放進 `path`，目前的位置退回前一個關卡 2。')
    assert [pop(), pop(), pop()] == [2, 4, 2] and st.values() == [1]
    s.step('關卡 2 與 4 出去的傳送門都用過了，2、4、2 依序取出，退回關卡 1。')
    g.edge(1, 3).style('warm')
    s.phase(900)
    for u, v in SECOND:
        go(u, v, 'teal')
    s.step('關卡 1 還有 1 → 3 沒用過，從這裡再走出一圈：1 → 3 → 1（青色）。所有傳送門都用過了。')
    assert [pop(), pop(), pop()] == [1, 3, 1] and len(st) == 0 and path.values() == PATH
    s.step('關卡 1 與 3 出去的傳送門也都用過了，1、3、1 依序取出，`st` 空了就結束。')
    cells = [c for _, c in path.items]
    keep = [c.st for c in cells]
    assert (PATH[0], PATH[1]) == (5, 2) and (5, 2) not in E and (2, 5) in E
    cells[0].style('bad')
    cells[1].style('bad')
    g.edge(2, 5).style('bad')
    s.step('`path` 是從終點往起點記錄的。若照這個順序走，第一步是 5 → 2，但圖上只有 2 → 5，沒有反方向的傳送門，所以必須反轉。')
    for c, k in zip(cells, keep):
        c.style(k)
    g.edge(2, 5).style('on')
    s.phase(300)
    xs = [c.x for c in cells]
    for c, x in zip(cells, xs[::-1]):
        c.move(x)
    name.set(text='反轉')
    s.phase(900)
    for e in E:
        g.edge(*e).hide()
        o.edge(*e).show()
    for c in cells:
        c.style('ok')
    s.step('反轉之後是 1 3 1 2 4 2 5，與範例相同。箭頭上的數字是使用的順序，1 到 6 各出現一次，從 1 出發，停在 5。')
    return s
