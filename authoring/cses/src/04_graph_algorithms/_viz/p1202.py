import heapq

from viz import *

MOD = 10 ** 9 + 7
N, E = 4, [(1, 4, 5), (1, 2, 4), (2, 4, 5), (1, 3, 2), (3, 4, 3)]
KEYS = ('dist', 'ways', 'Min', 'Max')


def _merge(old, via):
    """v 原本的四個值 old 與經由 u 的四個值 via 合併，回傳（新的四個值, 情況）。"""
    if old is None or via[0] < old[0]:
        return via, '換掉'
    if via[0] > old[0]:
        return old, '不變'
    return (old[0], (old[1] + via[1]) % MOD, min(old[2], via[2]), max(old[3], via[3])), '合併'


def _via(card, c):
    """從 u 的四個值與航班價格 c，算出經由 u 抵達 v 的四個值。"""
    return card[0] + c, card[1], card[2] + 1, card[3] + 1


class _Card:
    """一座城市的卡片：由上到下是 dist、ways、Min、Max。"""

    def __init__(self, s, x, y, vals=None, style='plain', w=106, row=23, fs=16):
        self.g = s.g(x, y)
        self.w, self.h = w, row * 4 + 10
        self.box = self.g.rect(0, 0, w, self.h, rx=8)
        self.name = [self.g.mono(10, 5 + row * (k + 0.5), n, fs=fs - 2, fill=C.MUTED, anchor='start') for k, n in enumerate(KEYS)]
        self.val = [self.g.mono(w - 12, 5 + row * (k + 0.5), '', fs=fs, anchor='end', fw=700) for k in range(4)]
        self.vals = None
        self.put(vals)
        self.style(style)

    def put(self, vals, only=None, color=None):
        """填入四個值，only 指定要標上 color 的列。"""
        self.vals = vals
        for k, t in enumerate(self.val):
            t.set(text=('∞' if k == 0 else '-') if vals is None else vals[k])
            t.set(fill=color if color and (only is None or k in only) else C.INK)
        return self

    def style(self, name):
        fill, stroke, _, sw = STYLES[name]
        self.box.set(fill=fill, stroke=stroke, sw=sw)
        for t in self.name:
            t.set(fill=C.FAINT if name == 'dim' else C.MUTED)
        return self


def cases():
    """先算出經由 u 的卡片，再與 v 原本的卡片比較，分成三種情況。"""
    u, c = (7, 3, 2, 4), 2
    via = _via(u, c)
    assert via == (9, 3, 3, 5)
    rows = [((12, 4, 2, 6), '換掉'), ((9, 2, 1, 4), '合併'), ((8, 2, 1, 4), '不變')]
    s = Scene('u 的卡片是 7、3、2、4，搭價格 2 的航班抵達 v 之後是 9、3、3、5。v 原本的價格是 12 時整張換掉；原本也是 9 時合併成 9、5、1、5；原本是 8 時不變')
    X, top, gap = (0, 176, 372), 28, 122

    def heads(y, texts):
        for x, (t, color) in zip(X, texts):
            s.label(x + 53, y, t, fs=16, fw=700, fill=color)

    def notes(y, items):
        for r, t in items:
            s.label(X[2] + 122, y + 5 + 23 * (r + 0.5), t, fs=16, fill=C.O, anchor='start', fw=600)

    # 第一列：由 u 的卡片算出經由 u 的卡片
    heads(6, (('u 的卡片', C.G), ('經由 u 的卡片', C.V)))
    a, b = _Card(s, X[0], top, u, 'ok'), _Card(s, X[1], top, via, 'soft')
    m = top + a.h / 2
    s.arrow(X[0] + 114, m, X[1] - 8, m, stroke=C.INK3, sw=2.2)
    s.label((X[0] + 106 + X[1]) / 2, m - 16, '價格 2', fs=15, fw=600, fill=C.INK3)
    for r, t in enumerate(('7 + 2', '同樣是 3 條', '2 + 1', '4 + 1')):
        s.label(X[1] + 122, top + 5 + 23 * (r + 0.5), t, fs=16, fill=C.O, anchor='start', fw=600)
    y0 = top + b.h + 58
    s.line(-8, y0 - 40, 600, y0 - 40, stroke=C.LINE, dash='4 5')
    heads(y0 - 18, (('v 原本的卡片', C.INK3), ('經由 u 的卡片', C.V), ('v 更新後', C.INK3)))
    for k, (old, want) in enumerate(rows):
        y = y0 + k * gap
        new, kind = _merge(old, via)
        assert kind == want
        _Card(s, X[0], y, old)
        _Card(s, X[1], y, via, 'soft')
        d = _Card(s, X[2], y, new, {'換掉': 'soft', '合併': 'warm', '不變': 'plain'}[kind])
        m = y + d.h / 2
        s.label((X[0] + 106 + X[1]) / 2, y + 17, {'換掉': '>', '合併': '=', '不變': '<'}[kind], fs=22, fw=700, mono=True, fill=C.O)
        s.arrow(X[1] + 122, m, X[2] - 16, m, stroke=C.INK3, sw=2.2)
        if kind == '合併':
            d.put(new, (1, 2, 3), C.O)
            s.label(X[2] + 122, y + 17, '一樣便宜：合併', fs=16, fw=700, anchor='start')
            notes(y, ((1, '2 + 3'), (2, '1 與 3 取 1'), (3, '4 與 5 取 5')))
        else:
            s.label(X[2] + 122, m - 12, {'換掉': '更便宜的路線', '不變': '比原本的貴'}[kind], fs=16, fw=700, anchor='start')
            s.label(X[2] + 122, m + 13, {'換掉': '整張換掉', '不變': '不更新'}[kind], fs=16, fw=600, anchor='start', fill=C.V if kind == '換掉' else C.MUTED)
    return s


def settle():
    """前一座城市的價格一定比較低，因此先取出。"""
    dist, end = {'p': 4, 'q': 7, 'u': 9, 'r': 11}, 9
    s = Scene('城市依最低價格排在數線上：p 是 4、q 是 7、u 是 9、r 是 11。最便宜的路線從 p 或 q 飛到 u，都在 u 的左邊，由左往右取出時會先處理；r 在右邊，經由它抵達 u 至少要 12')
    ax = s.axis(40, 600, 160, 2, 12, name='最低價格')
    s.label(28, 12, '取出的順序：由左往右', fs=16, fw=600, fill=C.INK3, anchor='start')
    s.arrow(200, 12, 290, 12, stroke=C.INK3, sw=2)
    for v, d in dist.items():
        s.cell(ax.at(d) - 21, 139, 42, 42, v, 'on' if v == 'u' else 'dim' if v == 'r' else 'ok', fs=19, rx=21)
        s.mono(ax.at(d), 198, d, fs=17, fw=700, fill=C.V if v == 'u' else C.FAINT if v == 'r' else C.G)
        ax.ticks[d].hide()
    for v, c, b, dx, y in (('p', 5, 104, -2, 132), ('q', 2, 40, -20, 138)):
        assert dist[v] + c == end and c >= 1
        s.arrow(ax.at(dist[v]), 134, ax.at(end) + dx, y, stroke=C.G, sw=2.6, bend=b, head=9)
    s.label(ax.at(6.2), 62, '價格 5', fs=16, fw=600, fill=C.G)
    s.label(ax.at(8) - 10, 134, '價格 2', fs=15, fw=600, fill=C.G)
    s.arrow(ax.at(11), 134, ax.at(9) + 18, 136, stroke=C.R, sw=2.2, bend=-44, head=9, dash='6 5')
    s.label(ax.at(11) + 6, 92, '至少 11 + 1 = 12', fs=16, fw=600, fill=C.R)
    s.brace(ax.at(4) - 21, ax.at(7) + 21, 216, color=C.G)
    s.label((ax.at(4) + ax.at(7)) / 2, 242, '已經取出，也更新過 u', fs=16, fill=C.G, fw=600)
    s.label(ax.at(9), 242, '目前取出', fs=16, fill=C.V, fw=600)
    s.label(ax.at(11), 242, '還沒取出', fs=16, fill=C.MUTED, fw=600)
    return s


def run():
    """範例推演：Dijkstra 加上每座城市的卡片。"""
    s = Scene('在範例的四座城市上執行 Dijkstra，每座城市的卡片記錄 dist、ways、Min、Max。依序取出 1、3、2、4，城市 4 的卡片先是 5、1、1、1，經由 3 合併成 5、2、1、2')
    pos = {1: (130, 180), 2: (296, 76), 3: (296, 284), 4: (462, 180)}
    g = s.graph(pos, E, directed=True, r=22, fs=19, edge='ink', wfs=17)
    at = {1: (0, 129), 2: (326, -28), 3: (326, 286), 4: (492, 129)}
    card = {v: _Card(s, *at[v]) for v in pos}
    card[1].put((0, 1, 0, 0)).style('soft')
    s.label(130, 218, '起點', fs=14, fill=C.MUTED)
    s.label(462, 218, '終點', fs=14, fill=C.MUTED)
    pq = s.queue(136, 412, 3, w=72, h=36, key=lambda v: v, fs=17)
    s.label(122, 424, 'priority_queue', fs=15, anchor='end', fw=600)
    s.label(122, 445, '價格, 城市', fs=14, anchor='end', fill=C.MUTED)
    eq = s.label(394, 437, '', fs=17, fw=700, anchor='start')
    adj = {v: [] for v in pos}
    for a, b, c in E:
        adj[a].append((b, c))
    vals = {1: (0, 1, 0, 0), 2: None, 3: None, 4: None}
    order = []
    pq.push((0, 1), '0, 1')
    s.step('箭頭上的數字是航班價格，目標是算出城市 4 的卡片。卡片由上到下是最低價格、最便宜的路線有幾條、這些路線最少與最多搭幾班。城市 1 是 0、1、0、0，其他城市還沒有路線。')

    def take(cap):
        for v in pos:
            card[v].style('ok' if v in order else 'soft' if vals[v] else 'plain').put(vals[v])
        for a, b, _ in E:
            g.edge(a, b).style('ink')
        eq.set(text='')
        d, u = pq.values()[0]
        pq[0].style('on')
        s.phase(650)
        pq.pop()
        assert d == vals[u][0]
        order.append(u)
        g[u].style('okfill')
        card[u].style('ok')
        s.step(cap)
        return u

    def relax(u, v, cap, want):
        c = dict(adj[u])[v]
        for w in pos:
            card[w].style('ok' if w in order else 'soft' if vals[w] else 'plain').put(vals[w])
        for a, b, _ in E:
            g.edge(a, b).style('ink')
        g.edge(u, v).style('on')
        via, old = _via(vals[u], c), vals[v]
        new, kind = _merge(old, via)
        assert kind == want
        sign = '<' if old is None or via[0] < old[0] else '=' if via[0] == old[0] else '>'
        eq.set(text=f'{vals[u][0]} + {c} {"" if sign == "=" else "= " + str(via[0]) + " "}{sign} {"∞" if old is None else old[0]}：'
               + {'換掉': '更便宜', '合併': '一樣便宜', '不變': '比較貴'}[kind], fill=C.INK3 if kind == '不變' else C.O)
        s.phase(900)
        vals[v] = new
        if kind != '不變':
            card[v].style('warm').put(new, None if kind == '換掉' else [k for k in range(4) if new[k] != old[k]], C.O)
        if kind == '換掉':
            pq.push((new[0], v), f'{new[0]}, {v}')
        s.step(cap)

    u = take('取出價格最低的「0, 1」，城市 1 的卡片確定，標成綠色。接著依輸入順序檢查從它出發的三班航班。')
    relax(u, 4, '航班 1 → 4 的價格是 5：城市 4 還沒有路線，填入價格 5、路線 1 條、最少與最多都是 0 + 1 = 1 班，並放入「5, 4」。', '換掉')
    relax(u, 2, '航班 1 → 2 的價格是 4，城市 2 還沒有路線，同樣填入，並放入「4, 2」。', '換掉')
    relax(u, 3, '航班 1 → 3 的價格是 2，城市 3 還沒有路線，同樣填入，並放入「2, 3」。', '換掉')
    u = take('取出價格最低的「2, 3」，城市 3 的卡片確定。')
    relax(u, 4, '航班 3 → 4 的價格是 3：2 + 3 = 5，與城市 4 目前的 5 相同，兩批路線合併，共 1 + 1 = 2 條。原本的路線搭 1 班，經由 3 要搭 1 + 1 = 2 班，所以最少是 1、最多是 2。', '合併')
    u = take('取出「4, 2」，城市 2 的卡片確定。')
    relax(u, 4, '航班 2 → 4 的價格是 5：4 + 5 = 9，比城市 4 目前的 5 貴，不是最便宜的路線，卡片不變。', '不變')
    u = take('取出「5, 4」，城市 4 的卡片確定。沒有從 4 出發的航班，計算結束。')
    assert order == [1, 3, 2, 4] and vals[4] == (5, 2, 1, 2) and not len(pq)
    for v in pos:
        card[v].style('ok' if v == 4 else 'plain').put(vals[v], None, C.G if v == 4 else None)
    for a, b, _ in E:
        g.edge(a, b).style('dim' if 2 in (a, b) else 'ok')
    g[2].style('dim')
    s.step('城市 4 的卡片由上到下是 5、2、1、2，就是四個問題的答案。圖上的綠色路線 1 → 4 與 1 → 3 → 4 價格都是 5，分別搭 1 班與 2 班。')
    return s
