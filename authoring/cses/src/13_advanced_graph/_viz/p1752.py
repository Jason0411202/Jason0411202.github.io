"""1752 Creating Offices：由下往上合併子樹，兩側最近的辦公室相距不足 d 時，移除離根較近的一間。"""
from itertools import combinations

from viz import C, Scene, hull, rooted

N, D = 5, 3
EDGES = [(1, 2), (2, 3), (3, 4), (3, 5)]
OUT = [1, 4]


class _Tree:
    """與 AC 程式相同的合併。log 依序是 ('leaf', v, 0) 或 ('merge', u, v, cur, w, t, x, 移除的城市, 新的 cur, 新的 w)。"""

    def __init__(self, edges, d, root=1):
        self.kids, self.par = rooted(edges, root)
        self.d, self.root, self.log = d, root, []
        self.near, self.who, self.office = {}, {}, dict.fromkeys(self.kids, False)
        self._dfs(root)
        self.ans = sorted(v for v in self.office if self.office[v])

    def _dfs(self, u):
        self.office[u] = True
        cur, w = 0, u
        for v in self.kids[u]:
            self._dfs(v)
            t, x, old = self.near[v] + 1, self.who[v], (cur, w)
            gone = None
            if cur + t < self.d:
                if cur < t:
                    gone, cur, w = w, t, x
                else:
                    gone = x
                self.office[gone] = False
            elif t < cur:
                cur, w = t, x
            self.log.append(('merge', u, v, *old, t, x, gone, cur, w))
        self.near[u], self.who[u] = cur, w
        if not self.kids[u]:
            self.log.append(('leaf', u, 0))

    def path(self, a, b):
        up = lambda v: [v] + (up(self.par[v]) if self.par[v] else [])
        p, q = up(a), up(b)
        while len(p) > 1 and len(q) > 1 and p[-2] == q[-2]:
            p.pop()
            q.pop()
        return p + q[-2::-1]

    def dist(self, a, b):
        return len(self.path(a, b)) - 1

    def best(self, part=None):
        """枚舉所有選法：(最多的數量, 數量最多時最近一間到根的最大距離)。part 限定只能選哪些點。"""
        part = sorted(part or self.kids)
        for k in range(len(part), 0, -1):
            ok = [c for c in combinations(part, k) if all(self.dist(a, b) >= self.d for a, b in combinations(c, 2))]
            if ok:
                return k, max(min(self.dist(self.root, v) for v in c) for c in ok)


S = _Tree(EDGES, D)
assert S.ans == OUT and (len(S.ans), S.near[1]) == S.best()
assert all(_Tree(EDGES, d).best() == (len(_Tree(EDGES, d).ans), _Tree(EDGES, d).near[1]) for d in (1, 2, 3, 4, 5))

# 自訂的例子：u 往下有三條鏈，長度 2（末端 w）、5（末端 y）、3（起點 v、末端 x），d = 7
LEFT = ['u', 'a1', 'w', 'b1', 'b2', 'b3', 'b4', 'y']
RIGHT = ['v', 'c2', 'x']
T = _Tree([('u', 'a1'), ('a1', 'w'), ('u', 'b1'), ('b1', 'b2'), ('b2', 'b3'), ('b3', 'b4'), ('b4', 'y'), ('u', 'v'), ('v', 'c2'), ('c2', 'x')], 7, 'u')
assert T.log[-1] == ('merge', 'u', 'v', 2, 'w', 3, 'x', 'w', 3, 'x') and T.ans == ['x', 'y']
assert T.best(LEFT) == (2, 2) and T.best(RIGHT) == (1, 3) and T.best() == (2, 3) == (len(T.ans), T.near['u'])


def _paint(g, t, office, gone=(), bad=(), good=()):
    """青色是選中的辦公室，灰色是被移除的，紅色是衝突的兩間與兩者之間的路線，綠色是確認不衝突的兩間。"""
    for v in g:
        g[v].style('badfill' if v in bad else 'okfill' if v in good else 'tealfill' if v in office else 'dim' if v in gone else 'plain')
    road = {}
    for pair, st in ((bad, 'bad'), (good, 'ok')):
        if pair:
            p = t.path(*pair)
            road |= {frozenset(e): st for e in zip(p, p[1:])}
    for e in g.edges:
        g.edge(*e).style(road.get(frozenset(e), 'idle'))


def outside():
    """子樹外的城市只需要看離根最近的那一間。"""
    d = 4
    t = _Tree([('o', 'm'), ('m', 'v'), ('v', 'a'), ('v', 'p'), ('p', 'q'), ('q', 'b')], d, 'o')
    near, far = t.dist('o', 'a'), t.dist('o', 'b')
    assert (t.dist('o', 'v'), t.dist('v', 'a'), t.dist('v', 'b'), near, far) == (2, 1, 3, 3, 5) and near < d <= far and t.dist('a', 'b') >= d
    s = Scene('d = 4：子樹外的城市 o 到根 v 有 2 條道路，到子樹內兩間辦公室的距離是 2 + 1 = 3 與 2 + 3 = 5，只與最近的一間衝突')
    y = lambda k: 30 + 58 * k
    pos = {'o': (150, y(0)), 'm': (150, y(1)), 'v': (150, y(2)), 'a': (96, y(3)), 'p': (204, y(3)), 'q': (204, y(4)), 'b': (204, y(5))}
    s.zone([pos[v] for v in 'vapqb'], 34, fill=C.PAPER2, stroke=C.LINE2)
    g = s.graph(pos, [(t.par[v], v) for v in 'mvapqb'], r=18, fs=17, names=dict.fromkeys('mpq', ''))
    for v, st in (('o', 'on'), ('a', 'badfill'), ('b', 'tealfill')):
        g[v].style(st)
    for a, b, st in (('o', 'm', 'on'), ('m', 'v', 'on'), ('v', 'a', 'bad'), ('v', 'p', 'teal'), ('p', 'q', 'teal'), ('q', 'b', 'teal')):
        g.edge(a, b).style(st)
    s.label(186, y(1), '2 條道路', fs=15, fill=C.V, fw=600, anchor='start')
    s.label(58, y(2.25), '1 條', fs=15, fill=C.R, fw=600)
    s.label(262, y(4), '3 條', fs=15, fill=C.T, fw=600)
    s.label(96, y(5) + 6, 'v 的子樹', fs=15, fill=C.MUTED)
    s.mono(350, y(0), f'd = {d}', fs=18, fw=700, anchor='start')
    s.label(350, y(1.8), 'o 到最近的一間 a', fs=16, anchor='start')
    s.mono(350, y(1.8) + 26, f'2 + 1 = {near} < {d}，衝突', fs=18, fw=700, fill=C.R, anchor='start')
    s.label(350, y(3.6), 'o 到較遠的一間 b', fs=16, anchor='start')
    s.mono(350, y(3.6) + 26, f'2 + 3 = {far} ≥ {d}，不衝突', fs=18, fw=700, fill=C.T, anchor='start')
    return s


def run():
    """範例：四次合併，三次衝突都移除離根較近的一間。"""
    s = Scene('範例 d = 3 的樹由下往上合併：城市 3、5、2 因為衝突被移除，最後留下城市 1 與 4，兩者相距 3，答案是 2 間')
    pos = {1: (150, 34), 2: (150, 104), 3: (150, 174), 4: (90, 244), 5: (210, 244)}
    g = s.graph(pos, EDGES, r=20, fs=18)
    tag = {v: s.mono(x + (-33 if v == 4 else 33), y, '', fs=15, fw=600, fill=C.INK3, anchor='end' if v == 4 else 'start') for v, (x, y) in pos.items()}
    ring = s.g(*pos[4], op=0)
    ring.circle(0, 0, 26, fill='none', stroke=C.V, sw=3.2)
    s.mono(386, 6, f'd = {D}', fs=18, fw=700, anchor='start')
    s.label(386, 44, '已合併的部分', fs=14, fill=C.MUTED, anchor='start')
    side = s.label(386, 122, '子節點的子樹', fs=14, fill=C.MUTED, anchor='start')
    box = {n: s.var(386 + 110 * (k % 2), 58 + 78 * (k // 2), n, '', w=50, h=38, namew=38, style='plain') for k, n in enumerate(('cur', 'w', 't', 'x'))}
    line = s.mono(386, 210, '', fs=18, fw=700, anchor='start')
    word = s.label(386, 240, '', fs=17, fw=600, anchor='start')
    office, gone = set(), set()

    def put(**kw):
        for n, v in kw.items():
            new = box[n].box.t.text != str(v)
            box[n].set(v, 'warm' if new and v != '' else 'plain')

    def say(text='', note='', color=C.INK):
        line.set(text=text, fill=color)
        word.set(text=note, fill=color)

    def finish(u):
        for v in tag:
            tag[v].set(fill=C.INK3)
        tag[u].set(text=f'nearest = {S.near[u]}', fill=C.O)

    s.step('範例的樹，d = 3，以城市 1 為根，由下往上處理。青色是目前選中的辦公室，灰色是被移除的城市，紫色外圈是正在處理的城市。')
    caps = {4: '城市 4 沒有子節點，選自己當辦公室。節點旁的 `nearest` 是到子樹內最近辦公室的距離，這裡是 0。',
            (3, 4): ('處理城市 3，先暫時選自己，`cur` 是 0。子節點 4 的辦公室到城市 3 的距離 `t` 是 0 + 1 = 1。兩間相距 0 + 1 = 1，小於 3，衝突。',
                     '移除離城市 3 較近的一間，也就是城市 3 自己。留下城市 4，`cur` 變成 1。'),
            (3, 5): ('合併下一個子節點 5，它也選了自己，`t` 是 0 + 1 = 1。城市 4 與 5 相距 1 + 1 = 2，小於 3，衝突。',
                     '兩間到城市 3 的距離相同，移除哪一間都可以，程式移除城市 5。城市 3 的子節點都合併完，`nearest[3]` 是 1。'),
            (2, 3): ('處理城市 2，先暫時選自己，`cur` 是 0。子節點 3 的 `nearest` 是 1，所以 `t` 是 1 + 1 = 2。兩間相距 0 + 2 = 2，小於 3，衝突。',
                     '移除離城市 2 較近的一間，也就是城市 2 自己。留下城市 4，`nearest[2]` 是 2。'),
            (1, 2): ('處理城市 1，先暫時選自己，`cur` 是 0。`t` 是 2 + 1 = 3。兩間相距 0 + 3 = 3，沒有小於 3，全部保留。最近的是城市 1，`nearest[1]` 是 0。',)}
    for ev in S.log:
        if ev[0] == 'leaf':
            v = ev[1]
            office.add(v)
            ring.move(*pos[v]).show()
            _paint(g, S, office, gone)
            finish(v)
            if v in caps:
                s.step(caps[v])
            else:
                put(t='', x='')
                say()
                side.set(text=f'子節點 {v} 的子樹')
                s.phase(700)
            continue
        _, u, v, c0, w0, t0, x0, cut, c1, w1 = ev
        ring.move(*pos[u])
        if v == S.kids[u][0]:
            office.add(u)
            put(t='', x='', cur='', w='')
        side.set(text=f'子節點 {v} 的子樹')
        say()
        put(cur=c0, w=w0)
        for q in tag:
            tag[q].set(fill=C.O if q == v else C.INK3)
        _paint(g, S, office, gone)
        s.phase(700)
        put(cur=c0, w=w0, t=t0, x=x0)
        s.phase(700)
        assert S.dist(w0, x0) == c0 + t0
        text = f'cur + t = {c0} + {t0} = {c0 + t0}'
        if cut:
            _paint(g, S, office, gone, bad=(w0, x0))
            say(f'{text} < {D}', '衝突', C.R)
            s.step(caps[u, v][0])
            office.discard(cut)
            gone.add(cut)
            _paint(g, S, office, gone)
            tag[v].set(fill=C.INK3)
            word.set(text=f'移除較近的城市 {cut}' if c0 != t0 else f'距離相同，移除城市 {cut}')
        else:
            _paint(g, S, office, gone, good=(w0, x0))
            say(f'{text} ≥ {D}', '不衝突，全部保留', C.G)
        put(cur=c1, w=w1, t=t0, x=x0)
        if v == S.kids[u][-1]:
            finish(u)
        s.step(caps[u, v][-1])
    ring.hide()
    for q in tag:
        tag[q].set(fill=C.INK3)
    put(cur='', w='', t='', x='')
    side.set(text='子節點的子樹')
    say('2 間：城市 1、4', '兩者相距 3 條道路', C.G)
    assert office == set(OUT) and S.dist(*OUT) == 3
    _paint(g, S, office, gone, good=OUT)
    s.step('所有城市都處理完，仍被選中的是城市 1 與 4，答案是 2 間。兩者之間有 3 條道路，符合 d = 3 的限制。')
    return s


def _place(x, y, dy, cols):
    """自訂例子的位置：垂直位置是到 u 的距離，cols 是 y 所在的鏈、w 所在的鏈、u、右側的鏈的水平位置。"""
    a, b, c, r = cols
    col = dict.fromkeys(['b1', 'b2', 'b3', 'b4', 'y'], a) | dict.fromkeys(['a1', 'w'], b) | {'u': c} | dict.fromkeys(RIGHT, r)
    return {v: (x + col[v], y + dy * T.dist('u', v)) for v in col}


SMALL = {v: '' for v in ('a1', 'b1', 'b2', 'b3', 'b4', 'c2')}


def safe():
    """移除較近的一間之後，為什麼剩下的辦公室不會有新的衝突。"""
    s = Scene('自訂的例子 d = 7：左側的 w 距 u 為 2、y 距 u 為 5，右側的 x 距 u 為 3。移除 w 之後，y 與 x 相距 8，不會衝突')
    d, y0, dy = T.d, 44, 54
    pos = _place(0, y0, dy, (112, 200, 262, 356))
    for part, extra in ((LEFT, [(262, y0 + 2 * dy)]), (RIGHT, [(402, y0 + dy), (402, y0 + 3 * dy)])):  # extra 讓底色容得下旁邊的文字
        s.zone([pos[v] for v in part] + extra, 28, fill=C.PAPER2, stroke=C.LINE2)
    band = s.rect(80, y0 - 22, 212, 4 * dy + 44, fill=C.OL, stroke=C.OM, sw=1.6, rx=12, op=0)
    s.label(8, y0 - 34, '到 u 的距離', fs=14, fill=C.MUTED, anchor='start')
    for k in range(6):
        s.line(48, y0 + k * dy, 430 if k < 4 else 160, y0 + k * dy, stroke=C.LINE2, sw=1.2, dash='3 5')
        s.mono(30, y0 + k * dy, k, fs=15, fill=C.MUTED)
    g = s.graph(pos, [(T.par[v], v) for v in pos if v != 'u'], r=17, fs=17, names=SMALL)
    s.label(226, y0 + 5 * dy, '已合併的部分', fs=15, fill=C.MUTED)
    s.label(379, y0 + 3 * dy + 46, 'v 的子樹', fs=15, fill=C.MUTED)
    r, far, t = (T.dist('u', v) for v in 'wyx')
    assert (r, far, t) == (2, 5, 3) and r <= t and r + t < d and far >= d - r and far + t >= d and T.dist('w', 'y') >= d
    rs = [s.mono(pos[v][0] + 23, pos[v][1] - 13, txt, fs=16, fw=700, fill=C.R, anchor='start').hide()
          for v, txt in (('w', f'r = {r}'), ('x', f's = {t}'))]
    s.mono(462, y0, f'd = {d}', fs=18, fw=700, anchor='start')
    lines = [(s.label(462, y0 + 62 + 84 * k, '', fs=16, anchor='start'), s.mono(462, y0 + 88 + 84 * k, '', fs=18, fw=700, anchor='start')) for k in range(3)]

    def write(k, head, text, color=C.INK):
        lines[k][0].set(text=head)
        lines[k][1].set(text=text, fill=color)

    office = set('wyx')
    _paint(g, T, office)
    s.step('自訂的例子，d = 7，正要合併 v 的子樹。越往下離 u 越遠，左側的刻度是到 u 的距離。青色是目前的三間辦公室，灰底是合併的兩側。')
    _paint(g, T, office, bad='wx')
    for x in rs:
        x.show()
    write(0, 'w 與 x 相距', f'r + s = {r} + {t} = {r + t} < {d}', C.R)
    s.step('兩側最近的辦公室是 w 與 x，到 u 的距離是 r = 2 與 s = 3。兩側之間的路線都經過 u，所以相距 2 + 3 = 5，小於 7，衝突。')
    office.remove('w')
    _paint(g, T, office, 'w')
    rs[1].set(fill=C.T)
    s.step('移除離 u 較近的 w，r 是它原本到 u 的距離。左側還有一間 y，接著要確認 y 與 x 不會衝突。')
    for e in zip(T.path('y', 'w'), T.path('y', 'w')[1:]):
        g.edge(*e).style('warm')
    write(1, 'y 到 u 至少', f'd − r = {d} − {r} = {d - r}', C.O)
    s.step('w 與 y 原本能同時保留，所以相距至少 7。由 y 走到 u 再走到 w，也就至少要經過 7 條道路。u 到 w 占 2 條，y 到 u 至少有 7 − 2 = 5 條。')
    band.show()
    _paint(g, T, office, 'w', good='yx')
    write(2, 'y 與 x 相距至少', f'{d - r} + {t} = {d - r + t} ≥ {d}', C.G)
    assert not [v for v in office if v in LEFT and T.dist('u', v) < d - r]
    s.step('橙色範圍是左側到 u 不滿 5 的位置，這裡已經沒有辦公室。x 到 u 是 3，所以兩側的辦公室相距至少 5 + 3 = 8，不小於 7，沒有新的衝突。')
    band.hide()
    _paint(g, T, office, 'w')
    g['x'].style('okfill')
    for e in zip(T.path('u', 'x'), T.path('u', 'x')[1:]):
        g.edge(*e).style('ok')
    for k in (1, 2):
        write(k, '', '')
    rs[0].hide()
    assert T.near['u'] == max(r, t) and T.who['u'] == 'x'
    write(0, '合併後最近的是 x', f'cur = max({r}, {t}) = {T.near["u"]}', C.G)
    s.step('y 到 u 至少是 5，比 x 的 3 遠，所以合併後最近的辦公室是 x。新的 `cur` 是 3，也就是原本兩個距離 2 與 3 中較大的一個。')
    return s


def best():
    """兩側選滿或少一間的三種情況。"""
    s = Scene('自訂的例子 d = 7：兩側都選滿是 3 間，但是最近的兩間相距 5，必定衝突；只有左側選滿時最近距離是 2，只有右側選滿時是 3')
    d, (p, near), (q, t) = T.d, T.best(LEFT), T.best(RIGHT)
    plans = [('兩側都選滿', 'wyx', f'{p} + {q} = {p + q} 間'), ('左側選滿，右側少一間', 'wy', f'{p} + {q - 1} = {p + q - 1} 間'), ('左側少一間，右側選滿', 'yx', f'{p - 1} + {q} = {p + q - 1} 間')]
    for k, (name, office, count) in enumerate(plans):
        x = 240 * k
        ok = all(T.dist(a, b) >= d for a, b in combinations(office, 2))
        assert ok == (k > 0) and len(office) == int(count.split()[4])
        s.label(x + 115, 12, name, fs=16, fw=700)
        s.mono(x + 115, 38, count, fs=16, fw=600, fill=C.INK3)
        pos = _place(x, 78, 34, (46, 92, 124, 186))
        for part in (LEFT, RIGHT):
            s.zone([pos[v] for v in part], 19, fill=C.PAPER2, stroke=C.LINE, sw=1.4)
        g = s.graph(pos, [(T.par[v], v) for v in pos if v != 'u'], r=12, fs=14, names=SMALL)
        first = min(office, key=lambda v: T.dist('u', v))
        dist = T.dist('u', first)
        _paint(g, T, office, bad='wx' if k == 0 else '')
        if k:
            g[first].style('okfill' if k == 2 else 'warmfill')
            for e in zip(T.path('u', first), T.path('u', first)[1:]):
                g.edge(*e).style('ok' if k == 2 else 'warm')
        note, color = [(f'{near} + {t} = {near + t} < {d}，衝突', C.R), (f'最近的 {first} 距 u 為 {dist}', C.O), (f'最近的 {first} 距 u 為 {dist}', C.G)][k]
        s.label(x + 115, 78 + 34 * 5 + 42, note, fs=16, fw=700, fill=color)
    assert (len(plans[2][1]), 3) == T.best()
    for x in (235, 475):
        s.line(x, 0, x, 296, stroke=C.LINE, sw=1.2)
    return s
