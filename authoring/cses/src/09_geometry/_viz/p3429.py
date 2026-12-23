"""3429 Lines and Queries I：上方是直線，下方是李超線段樹，每個節點正好在它負責的位置下方。

3428 與 3430 也使用這裡的 _Li（與 AC 程式相同的線段樹）、_View（對齊的平面與線段樹）與 _split（拆出有效範圍內的節點）。"""
from viz import *

INF = math.inf
NONE = (0, -INF)  # 空節點的直線，對應程式的 a = 0、b = LLONG_MIN
OPS = [(1, 1, 2), (2, 1), (2, 3), (1, 0, 4), (2, 1), (2, 3)]
OUT = [3, 5, 4, 5]
MORE = [(-1, 9), (0, 7)]  # 接在範例之後的自訂直線
INKS = {'soft': (C.VM, C.V), 'on': (C.V, C.V), 'warm': (C.O, C.O), 'ok': (C.G, C.G), 'bad': (C.R, C.R), 'dim': (C.LINE2, C.MUTED)}  # 直線與名稱的顏色


def _at(line, x):
    return line[0] * x + line[1]


def _name(line):
    a, b = line
    if a == 0:
        return str(b)
    return {1: '', -1: '-'}.get(a, str(a)) + 'x' + (f' + {b}' if b > 0 else f' - {-b}' if b else '')


def _tag(line):
    """節點裡的寫法：省略空格，才放得進最窄的葉節點。"""
    return 'y=' + _name(line).replace(' ', '')


def _plug(line, x):
    """把 x 代入直線的算式，例如 1 + 2 = 3。"""
    a, b = line
    if a == 0:
        return str(b)
    head = {1: f'{x}', -1: f'-{x}'}.get(a, f'{a}·{x}')
    return head + (f' + {b}' if b > 0 else f' - {-b}' if b else '') + (f' = {_at(line, x)}' if b or abs(a) != 1 else '')


class _Li:
    """與 AC 程式相同的李超線段樹，負責位置 0 到 n-1。none 是空節點存放的直線。
    ends=False 以斜率決定下放的方向（3429、3430），ends=True 比較兩端點的值（3428）。"""

    def __init__(self, n, none=NONE, ends=False):
        self.n, self.none, self.ends, self.t = n, none, ends, {}

    def get(self, v):
        return self.t.get(v, self.none)

    def insert(self, nw, v=1, l=0, r=None):
        """依序產生經過的節點 (v, 中點, 留下的直線, 較低的直線, 是否交換, 方向)，方向 -1 往左、1 往右、0 結束。"""
        r = self.n - 1 if r is None else r
        while True:
            m = (l + r) // 2
            swap = _at(nw, m) > _at(self.get(v), m)
            if swap:
                self.t[v], nw = nw, self.get(v)
            keep = self.get(v)
            if l == r:
                go = 0
            elif self.ends:
                go = -1 if _at(nw, l) > _at(keep, l) else 1 if _at(nw, r) > _at(keep, r) else 0
            else:
                go = 0 if nw[0] == keep[0] else -1 if nw[0] < keep[0] else 1
            yield v, m, keep, nw, swap, go
            if not go:
                return
            v, l, r = (2 * v, l, m) if go < 0 else (2 * v + 1, m + 1, r)

    def add(self, nw, v=1, l=0, r=None):
        return list(self.insert(nw, v, l, r))

    def query(self, x):
        """沿路的節點、直線與它在 x 的值。"""
        v, l, r, out = 1, 0, self.n - 1, []
        while True:
            out.append((v, self.get(v), _at(self.get(v), x)))
            if l == r:
                return out
            m = (l + r) // 2
            v, l, r = (2 * v, l, m) if x <= m else (2 * v + 1, m + 1, r)

    def best(self, x):
        return max(val for _, _, val in self.query(x))


def _check():
    for n in (8, 100001):
        t, out = _Li(n), []
        for op in OPS:
            if op[0] == 1:
                t.add(op[1:])
            else:
                out.append(t.best(op[1]))
        assert out == OUT
        if n > 8:  # 內文引用的真正範圍：根節點與它的左子節點
            assert (n - 1) // 2 == 50000 and _at((1, 2), 50000) == 50002
            assert t.t == {1: (1, 2), 2: (0, 4)}


_check()


class _View:
    """上方的平面與下方的線段樹共用同一組直行：位置 i 的格線正好通過節點負責的位置 i。
    直線以圓角標籤表示，停在節點內代表被節點保留，停在節點上方代表正在處理。"""

    def __init__(self, s, n, y1, uy, y0=0, w=54, gap=4, h=40, gapy=26, none='空', whole=True, mid='m'):
        """whole=True 時整條直線都換成目前的顏色（3429）；False 時只有節點範圍內的一段換色（只在一段範圍有效的直線）。"""
        self.s, self.n, self.h, self.gapy, self.y1, self.whole, self.midname = s, n, h, gapy, y1, whole, mid
        self.top = (y1 - y0) * uy + 58
        self.low = s.line(0, 0, 0, 10, stroke=C.O, sw=2.6, op=0)  # 查詢線在線段樹的部分，畫在節點後面
        self.p = p = s.plane(-gap / 2, 0, -0.5, n - 0.5, y0, y1, unit=w + gap, uy=uy, axes=False)
        s.line(p.x, -6, p.x, p.y + p.h, stroke=C.LINE2, sw=1.6)
        s.line(p.x, p.at(0, 0)[1], p.x + p.w + 6, p.at(0, 0)[1], stroke=C.LINE2, sw=1.6)
        s.mono(p.x, -16, 'y', fs=13, fill=C.MUTED)
        s.mono(p.x + p.w + 14, p.at(0, 0)[1], 'x', fs=13, fill=C.MUTED)
        self.zone, self.band, self.off = [p.rect(0, y0, 1, y1, k) for k in ('warm', 'pale', 'dim')]  # 有效範圍、節點範圍、不可能較高的一半
        for c in (self.zone, self.band, self.off):
            c.r.set(stroke='none')
            c.hide()
        self.mid, self.mid2 = [p.vline(0, 'ink', dash='5 4').set(sw=1.6, op=0) for _ in range(2)]
        self.up = p.vline(0, 'warm')
        self.up.set(sw=2.6, op=0)
        self.q = q = s.segtree(0, self.top, n, w=w, gap=gap, h=h, gapy=gapy, first=0, tag='rng', index=False)
        for v in q:
            q[v].tag.set(fs=12)
        self.empty = {v: s.label(q[v].cx, q[v].y + h - 13, none, fs=13, fill=C.FAINT, mono=none.isascii(), op=1) for v in q}
        self.mark, self.mark2 = [s.cell(0, p.y + p.h + 3, 56, 21, '', 'wall', fs=14, rx=10).hide() for _ in range(2)]
        self.lines, self.names, self.seen, self.tok, self.hand = {}, {}, set(), {}, None
        self.rest, self.wait, self.bin, self.now = {}, {}, [], None  # 平時的顏色、等待處理的標籤、剛捨棄的標籤、正在加入的直線
        self.hot = [p.seg((0, 0), (1, 0), k, sw=4.6).hide() for k in ('on', 'warm')]
        self.dots = [p.dot((0, 0), style=k, r=6.5).hide() for k in ('on', 'warm') * 2]  # 前兩個在中點，後兩個在端點
        self.vals = [self._num() for _ in range(4)]
        self.pins = [p.dot((0, 0), style='on', r=6.5).hide() for _ in range(4)]  # 查詢時路徑上的值
        self.right = q.right + 30
        self.level = [s.mono(self.right, self.top + k * (h + gapy) + h / 2, '', fs=15, fw=700, anchor='start', fill=C.INK3, op=0)
                      for k in range(q.depth + 1)]
        self.head = s.label(self.right, self.top - 16, '', fs=13, fill=C.MUTED, anchor='start', op=0)
        self.notes = [(s.label(self.right, 0, '', fs=13, fill=C.MUTED, anchor='start', op=0),
                       *[s.mono(self.right, 0, '', fs=16, fw=700, anchor='start', fill=c, op=0) for c in (C.O, C.INK3, C.V)],
                       s.label(self.right, 0, '', fs=14, fw=700, fill=C.INK3, anchor='start', op=0)) for _ in range(3)]

    def _num(self, x=0, y=0, text='', color=C.V, op=0):
        """有底色描邊的數字，寫在圓點旁邊。"""
        return self.p.dots.mono(x, y, text, fs=15, fw=700, fill=color, op=op, stroke=C.PAPER, sw=4, join='round', paint_order='stroke')

    # ── 直線 ──
    def line(self, ln, where, side='', a=None, b=None, tight=False, rest='soft'):
        """在平面上畫出直線 ln（只畫 a 到 b）。where 是名稱的位置：給 (x, y) 時是文字的中心，給 x 時放在線的 side 側。
        tight=True 時名稱省略空格，rest 是沒有特別指定時的顏色。"""
        a, b = 0 if a is None else a, self.n - 1 if b is None else b
        self.lines[ln] = self.p.seg((a, _at(ln, a)), (b, _at(ln, b)), 'idle', sw=2.2, op=1)
        self.p.lines.kids.insert(0, self.p.lines.kids.pop())  # 畫在節點範圍內的粗線與垂直線後面
        x, y = self.p.at(*where) if isinstance(where, tuple) else self.p.at(where, _at(ln, where))
        t = self.names[ln] = self.p.dots.mono(x, y + {'n': -13, 's': 13}.get(side, 0), _tag(ln) if tight else f'y = {_name(ln)}', fs=14, fw=700, fill=INKS[rest][1],
                                              op=1, stroke=C.PAPER, sw=4, join='round', paint_order='stroke')
        t.mid = (x, y + {'n': -13, 's': 13}.get(side, 0))
        self.lines[ln].p.set(stroke=INKS[rest][0])
        self.seen.add(ln)
        self.rest[ln] = rest
        return self

    def look(self, **kw):
        """kw 是 {樣式: 直線清單}，其餘用平時的顏色：保留在樹上的直線是淺紫色。顏色與節點裡的標籤相同。"""
        style = {ln: k for k, v in kw.items() for ln in v}
        for ln, g in self.lines.items():
            line, text = INKS[style.get(ln, self.rest[ln])]
            g.p.set(stroke=line)
            self.names[ln].set(fill=text)

    def gone(self, *lns):
        for ln in lns:
            self.lines[ln].hide()
            self.names[ln].hide()
            self.seen.discard(ln)

    def back(self, *lns):
        for ln in lns:
            self.lines[ln].show()
            self.names[ln].show()
            self.seen.add(ln)

    def spot(self, pt, text, up, avoid=()):
        """圓點 pt 旁邊放得下數字的位置：避開所有直線、名稱、垂直線與其他數字，up 決定先找上方或下方，None 代表都可以。"""
        X, Y = self.p.at(*pt)
        hw, hh = tw(text, 15) / 2 + 1, 6.5
        pts = [(X, self.p.y + k) for k in range(0, int(self.p.h) + 1, 3)]
        for ln in self.seen:
            (a, b), (c, d) = self.p.at(*self.lines[ln].a), self.p.at(*self.lines[ln].b)
            pts += [(a + (c - a) * k / 200, b + (d - b) * k / 200) for k in range(201)]
        boxes = [(*self.names[ln].mid, tw(self.names[ln].text, 14) / 2, 6) for ln in self.seen] + list(avoid)

        def room(x, y):
            far = min(math.hypot(max(abs(px - x) - hw, 0), max(abs(py - y) - hh, 0)) for px, py in pts)
            return min([far] + [max(abs(bx - x) - hw - bw, abs(by - y) - hh - bh) for bx, by, bw, bh in boxes])

        best = None
        for r in range(15, 27):
            for deg in range(0, 360, 10):
                x, y = X + r * math.cos(math.radians(deg)), Y - r * math.sin(math.radians(deg))
                if not self.p.y + 6 < y < self.p.y + self.p.h - 6:
                    continue
                score = min(room(x, y), 5) * 3 - r * 0.4 - (0 if up is None or (y < Y) == up else 3)
                if best is None or score > best[0] + 1e-9:
                    best = score, x, y
        return best[1], best[2], hw, hh

    # ── 直線的標籤 ──
    def above(self, v):
        return self.q[v].cx, self.q[v].y - self.gapy / 2

    def inside(self, v):
        return self.q[v].cx, self.q[v].y + self.h - 13

    def token(self, ln, xy, style='warmfill'):
        t = self.s.pill(*xy, _tag(ln), style, fs=13, pad=6, h=20, mono=True)
        t.line = ln
        return t

    def go(self, t, xy):
        t.move(xy[0] - t.w / 2, xy[1] - t.h / 2)

    def keep(self, v, t, style='on'):
        """標籤 t 放進節點 v。"""
        self.tok[v] = t
        self.go(t, self.inside(v))
        t.style(style)
        self.empty[v].hide()

    def calm(self):
        """上一步的顏色全部恢復。"""
        for v, b in self.q.nodes.items():
            b.style('plain')
        for t in self.tok.values():
            t.style('soft')
        for x in self.level + [self.head, self.zone, self.band, self.mark, self.up, self.low, self.mid]:
            x.hide()
        self.hush()
        for k in self.q.links.values():
            k.show()
        self.look()

    def say(self, v, row, name, a, b, tail=''):
        """在節點 v 的右側寫出比較的結果，橙色是正在處理的直線，紫色是留在節點的直線。row 是第幾行，從 0 開始。"""
        y, x = self.q[v].y + 9 + 23 * row, self.right
        for k, (t, text) in enumerate(zip(self.notes[row], (name, a, '<' if a < b else '>' if a > b else '=', b, tail))):
            t.set(text=text, x=x, y=y).show()
            x = x + 62 if k == 0 else x + tw(text, t.fs) + (7 if k < 3 else 10)  # 兩行的數字上下對齊

    def hush(self):
        """上一個節點的比較與剛捨棄的標籤全部隱藏。"""
        for x in [t for row in self.notes for t in row] + self.hot + self.dots + self.vals + self.pins + self.bin + [self.off, self.mid2, self.mark2]:
            x.hide()
        self.bin.clear()

    def flag(self, c, text, x, style):
        """刻度列上的標籤，標出位置 x 的意義。"""
        c.resize(w=tw(text, 14) + 14)
        c.text(text).style(style).move(x=self.q.cx(x) - c.w / 2)
        c.show()

    # ── 一個節點內的比較 ──
    def focus(self, v, mark=True):
        """節點 v 負責的直行塗成淺紫色，並標出中點。"""
        l, r = self.q.rng[v]
        for u, c in self.q.nodes.items():
            c.style('plain')
        for c in self.tok.values():
            c.style('soft')
        self.zone.hide()
        self.hush()
        b = self.q[v]
        self.band.move(x=b.x)
        self.band.resize(w=b.w)
        self.band.show()
        b.style('soft', sw=2.4)
        if mark:
            m = (l + r) // 2
            self.mid.at(m)
            self.mid.show()
            self.flag(self.mark, f'{self.midname} = {m}', m, 'wall')

    def pair(self, v, keep=None, nw=None, label=True):
        """粗線是兩條直線在節點 v 範圍內的一段，紫色是留在節點的，橙色是正在處理的，圓點是中點的值。"""
        l, r = self.q.rng[v]
        m, used = (l + r) // 2, []
        for k, ln in enumerate((keep, nw)):
            hot, dot, val = self.hot[k], self.dots[k], self.vals[k]
            if ln is None:
                hot.hide()
                dot.hide()
                val.hide()
                continue
            hot.at((l, _at(ln, l)), (r, _at(ln, r))).style(('on', 'warm')[k]).show()
            dot.at((m, _at(ln, m))).style(('on', 'warm')[k]).show()
            dot.c.set(r=10 if k == 0 and nw and _at(nw, m) == _at(ln, m) else 6.5)  # 兩個值相同時，紫色畫成外圈
            if not label:
                val.hide()
                continue
            other = (nw, keep)[k]
            up = other is None or (_at(ln, m), -k) > (_at(other, m), k - 1)
            spot = self.spot((m, _at(ln, m)), str(_at(ln, m)), up, used)
            used.append(spot)
            val.set(x=spot[0], y=spot[1], text=_at(ln, m), fill=(C.V, C.O)[k]).show()

    def paint(self, keep=None, nw=None):
        """整條直線的顏色：keep 留在節點，nw 正在處理。"""
        if self.whole:
            self.look(on=[keep], warm=[nw])
        else:
            self.look(warm=[self.now])

    def lose(self, v, side):
        """節點 v 的左半段（-1）或右半段（1）不可能勝出，塗成灰色。"""
        l, r = self.q.rng[v]
        m = (l + r) // 2
        a, b = (l, m) if side < 0 else (m + 1, r)
        x0 = self.q.cx(a) - self.q.w / 2
        self.off.move(x=x0)
        self.off.resize(w=self.q.cx(b) + self.q.w / 2 - x0)
        self.off.show()

    # ── 查詢 ──
    def ray(self, x):
        """通過位置 x 的橙線，由平面一直畫到葉節點。"""
        path = self.q.path(x)
        self.up.at(x)
        self.up.show()
        X = self.q.cx(x)
        self.low.set(x1=X, x2=X, y1=self.p.y + self.p.h + 24, y2=self.q[path[-1]].y).show()
        self.flag(self.mark, f'x = {x}', x, 'warmfill')
        for v in path:
            self.q[v].style('warm')
            if v > 1 and abs(self.q.link(v).a['x1'] - X) < 2:
                self.q.link(v).hide()  # 與垂直線重疊的連線
        return path

    def read(self, x, tree):
        """列出路徑上每一層的值，回傳最大值。"""
        res = tree.query(x)
        best = max(val for _, _, val in res)
        self.head.set(text=f'代入 x = {x} 的值').show()
        for t, (v, ln, val) in zip(self.level, res):
            none = ln == tree.none
            t.set(text=('空' if val == -INF else val) if none else _plug(ln, x), fill=C.FAINT if none else C.G if val == best else C.INK3).show()
        return res, best


def _cmp(g, v, m, keep, nw, swap):
    """節點 v 已有直線時比較中點：較高的留在節點，較低的停在節點上方，成為接著要處理的直線。"""
    s, new, old = g.s, g.hand, g.tok[v]
    g.focus(v)
    old.style('on')
    g.paint(old.line, new.line)
    g.pair(v, old.line, new.line)
    g.say(v, 0, '中點的值', _at(new.line, m), _at(old.line, m))
    if swap:
        s.phase(1000)
        g.keep(v, new)
        g.go(old, g.above(v))
        old.style('warmfill')
        g.hand = old
        g.paint(new.line, old.line)
        g.pair(v, new.line, old.line)
        g.say(v, 0, '中點的值', _at(old.line, m), _at(new.line, m))
    assert (g.tok[v].line, g.hand.line) == (keep, nw)


def _down(g, v, go, slope=True):
    """較低的直線往一側下放：先把不可能較高的那一半塗灰，再把標籤移到子節點上方。"""
    g.lose(v, -go)
    if slope:
        g.say(v, 1, '斜率', g.hand.line[0], g.tok[v].line[0], '往左' if go < 0 else '往右')
    g.s.phase(700)
    u = 2 * v if go < 0 else 2 * v + 1
    g.go(g.hand, g.above(u))
    return u


def _place(g, v):
    """節點 v 沒有真正的直線，正在處理的直線直接留下。"""
    ln = g.hand.line
    g.focus(v)
    g.paint(None, ln)
    g.pair(v, None, ln, label=False)
    g.s.phase(620)
    g.keep(v, g.hand)
    g.paint(ln, None)
    g.pair(v, ln, None, label=False)
    g.hand = None


def _drop(g, v):
    """手上的直線在節點 v 捨棄：標籤與節點範圍內的一段變成紅色，下一步開始時消失。"""
    g.s.phase(700)
    g.hand.style('badfill')
    g.bin.append(g.hand)
    g.hand = None
    g.hot[1].style('bad')
    for k in (1, 3):
        g.dots[k].style('bad')
        g.vals[k].set(fill=C.R)


def _split(g, ln, a, b):
    """只在 [a, b] 有效的直線：由根節點往下拆，每個完全落在範圍內的節點上方停一份標籤，依序處理。
    白底橙框的節點只重疊一部分，橙底的節點完全落在範圍內，灰底的節點沒有交集。"""
    s, q = g.s, g.q
    g.calm()
    g.back(ln)
    g.now = ln
    g.rest[ln] = 'soft'
    g.look(warm=[ln])
    g.zone.move(x=q.cx(a) - q.w / 2 - q.gap / 2)
    g.zone.resize(w=(b - a + 1) * (q.w + q.gap))
    g.zone.show()
    cover = q.cover(a, b)
    toks = [g.token(ln, g.above(1)) for _ in cover]
    s.phase(700)
    for v in q:
        l, r = q.rng[v]
        if r < a or b < l:
            q[v].style('dim')
            if v in g.tok:
                g.tok[v].style('dim')
        elif not (a <= l and r <= b):
            q[v].r.set(stroke=C.O, sw=1.8)
    s.phase(800)
    for v, t in zip(cover, toks):
        q[v].style('warm')
        g.go(t, g.above(v))
        t.style('warm')
    g.wait = dict(zip(cover, toks))
    return cover


def _take(g, v):
    """輪到拆出的節點 v。"""
    g.hand = g.wait.pop(v)
    g.hand.style('warmfill')


def _settle(g, ln, nodes):
    """拆出的 nodes 都沒有真正的直線，正在加入的直線 ln 同時留下。"""
    for v in g.q:
        g.q[v].style('plain')
    g.zone.hide()
    for v, pin in zip(nodes, g.pins):
        m = sum(g.q.rng[v]) // 2
        g.keep(v, g.wait.pop(v))
        g.q[v].style('soft', sw=2.4)
        pin.at((m, _at(ln, m))).style('on').show()
    g.look(on=[ln])


def _ask(g, tree, x):
    """查詢：垂直線穿過的節點就是路徑，圓點是路徑上的直線在 x 的值，綠色是最大的一個。"""
    g.calm()
    path = g.ray(x)
    g.s.phase(620)
    res, best = g.read(x, tree)
    assert [v for v, _, _ in res] == path
    on = [(v, ln) for v, ln, val in res if ln != tree.none]
    top = next((v for v, ln, val in res if val == best and ln != tree.none), None)
    off = [ln for v, ln in tree.t.items() if v not in path and ln not in [e[1] for e in on]]
    g.look(on=[ln for v, ln in on if v != top], ok=[ln for v, ln in on if v == top], dim=off)
    for d, (v, ln) in zip(g.pins, sorted(on, key=lambda e: e[0] == top)):
        d.at((x, _at(ln, x))).style('ok' if v == top else 'on').show()
    for v, c in g.tok.items():
        c.style('okfill' if v == top else 'soft' if v in path else 'dim')
    return res, best


def side():
    """較低的直線往哪一側：左圖斜率較小，右圖斜率較大。兩組都是動畫中真正發生的比較。"""
    s = Scene('根節點 [0, 7] 的兩種情況：左圖較低的 y = 4 斜率比 y = x + 2 小，中點右邊的差距 1、2、3、4、5 越來越大，只往左；右圖較低的 y = x + 2 斜率比 y = -x + 9 大，左邊的差距越來越大，只往右')
    U, top, m = 40, 58, 3
    for k, (keep, low) in enumerate((((1, 2), (0, 4)), ((-1, 9), (1, 2)))):
        gap = [_at(keep, x) - _at(low, x) for x in range(8)]
        go = -1 if low[0] < keep[0] else 1
        lose = range(m, 8) if go < 0 else range(m, -1, -1)
        assert gap[m] > 0 and all(gap[a] < gap[b] for a, b in zip(lose, list(lose)[1:])) and min(gap) < 0
        x0 = k * 366
        s.label(x0 + 4 * U, 10, f'橙線在 m 較低，斜率也較{"小" if go < 0 else "大"}'.replace('也較大', '較大'), fs=16, fw=700)
        s.label(x0 + 4 * U, 33, f'斜率 {low[0]} {"<" if go < 0 else ">"} {keep[0]}', fs=15, fw=500, fill=C.INK3)
        p = s.plane(x0, top, -0.5, 7.5, 0, 10, unit=U, uy=20, ticks=0, axes=False)
        a, b = (3.5, 7.5) if go < 0 else (-0.5, 3.5)
        p.rect(a, 0, b, 10, 'dim').r.set(stroke='none')
        cross = (keep[1] - low[1]) / (low[0] - keep[0])
        end = 0 if go < 0 else 7
        p.poly([(cross, _at(low, cross)), (end, _at(keep, end)), (end, _at(low, end))], 'warm', op=1, edge=False)
        s.line(x0, top + p.h, x0 + p.w, top + p.h, stroke=C.LINE2, sw=1.6)
        p.vline(m, 'ink', dash='5 4').set(sw=1.6)
        for x in lose:
            y1, y2 = _at(low, x), _at(keep, x)
            p.seg((x, y1), (x, y2), 'ink', sw=2)
            t = p.label((x, (y1 + y2) / 2), gap[x], side='e' if go < 0 else 'w', fs=15, mono=True, fw=700, d=6)
            t.set(stroke=C.PAPER2 if x != m else C.PAPER, sw=4, join='round', paint_order='stroke')
        p.seg((0, _at(keep, 0)), (7, _at(keep, 7)), 'on', sw=3.6)
        p.seg((0, _at(low, 0)), (7, _at(low, 7)), 'warm', sw=3.6)
        for x in range(8):
            s.mono(p.at(x, 0)[0], top + p.h + 14, x, fs=13, fill=C.MUTED)
        s.cell(p.at(m, 0)[0] - 28, top + p.h + 4, 56, 21, 'm = 3', 'wall', fs=14, rx=10)
        for ln, color, (x, sd, anchor) in ((keep, C.V, ((5.15, 'n', 'end'), (7, 's', 'end'))[k]), (low, C.O, ((7, 's', 'end'), (6.3, 'n', 'end'))[k])):
            p.label((x, _at(ln, x)), f'y = {_name(ln)}', side=sd, fs=14, mono=True, fw=700, color=color, d=9).set(anchor=anchor)
        y = top + p.h + 40
        root = s.cell(x0 + 2, y, 8 * U - 4, 34, '', 'soft', rx=6)
        s.mono(x0 + 9, y + 10, '[0,7]', fs=12, fill=C.MUTED, anchor='start')
        s.pill(root.cx, y + 18, _tag(keep), 'on', fs=14, pad=7, h=22, mono=True)
        yy = y + 78
        for j, name in enumerate(('[0,3]', '[4,7]')):
            hit = (j == 0) == (go < 0)
            c = s.cell(x0 + 2 + j * 4 * U, yy, 4 * U - 4, 34, '', 'plain' if hit else 'dim', rx=6)
            s.mono(c.x + 7, yy + 10, name, fs=12, fill=C.MUTED if hit else C.FAINT, anchor='start')
            if hit:
                s.arrow(root.cx + go * 16, y + 38, c.cx - go * 46, yy - 20, stroke=C.O, sw=2.2)
                s.pill(c.cx, yy - 14, _tag(low), 'warmfill', fs=14, pad=7, h=22, mono=True)
            else:
                s.label(c.cx, yy - 16, '橙線在這一半都較低', fs=13, fill=C.MUTED)
    return s


def run():
    s = Scene('位置範圍縮小成 0 到 7 的範例操作：上方是直線，下方是對齊的李超線段樹，加入 y = x + 2 與 y = 4，四次查詢輸出 3、5、4、5')
    t, out = _Li(8), []
    g = _View(s, 8, 10, 17)
    A, B = (1, 2), (0, 4)
    g.line(A, (0.22, 1.1)).line(B, 4.35, 's')
    g.gone(A, B)
    ops = s.ops(g.right, 0, [f'加入 y = {_name(o[1:])}' if o[0] == 1 else f'查詢 x = {o[1]}' for o in OPS], w=136, h=26, gap=6, fs=14)
    g.focus(5, mark=False)
    s.step('上方是平面，下方是線段樹，右側是範例的六筆操作。節點左上角是它負責的範圍，例如淺紫色的 [2,3] 就在位置 2、3 的正下方。目前還沒有直線，節點都是空的。')

    def ask(k, cap):
        x = OPS[k][1]
        ops.now(k)
        res, best = _ask(g, t, x)
        out.append(best)
        ops.out(k, best)
        s.step(cap)

    # 第 1 筆
    ops.now(0)
    log = t.add(A)
    assert [e[0] for e in log] == [1, 2] and log[0][4]
    g.back(A)
    g.hand = g.token(A, g.above(1))
    _place(g, 1)
    s.step('加入 y = x + 2，由根節點 [0,7] 開始。節點是空的，直線直接留在這裡。橙色是正在處理的直線，留在節點之後變成紫色。')
    ask(1, '查詢 x = 1：垂直線穿過的四個節點，就是從根走到葉節點 [1,1] 的路徑。路徑上只有根節點有直線，1 + 2 = 3，輸出 3。')
    ask(2, '查詢 x = 3：路徑改成 [0,7]、[0,3]、[2,3]、[3,3]。同樣只有根節點有直線，3 + 2 = 5，輸出 5。')
    # 第 4 筆
    g.calm()
    ops.now(3)
    log = t.add(B)
    assert [(e[0], e[4], e[5]) for e in log] == [(1, False, -1), (2, True, 0)]
    g.back(B)
    g.hand = g.token(B, g.above(1))
    v, m, keep, nw, swap, go = log[0]
    _cmp(g, v, m, keep, nw, swap)
    s.step('加入 y = 4。根節點的中點是 m = 3，y = 4 的值是 4，低於 y = x + 2 的 5。較高的 y = x + 2 留在根節點，較低的 y = 4 要往下放。')
    u = _down(g, v, go)
    s.step('y = 4 的斜率 0 小於 y = x + 2 的斜率 1，由 m 往右走只會落後更多。灰色的右半段不可能較高，所以只往左子節點 [0,3] 下放。')
    assert u == log[1][0]
    _place(g, u)
    s.step('[0,3] 還是空的，y = 4 留在這裡，加入完成。')
    ask(4, '查詢 x = 1：路徑上現在有兩條直線，y = x + 2 的值是 3，y = 4 的值是 4。較大的是 4，輸出 4。')
    ask(5, '查詢 x = 3：路徑上同樣是這兩條直線，y = x + 2 的值 5 較大，輸出 5。四個輸出依序是 3、5、4、5，與範例相同。')
    assert out == OUT
    return s


def push():
    s = Scene('接在範例之後加入自訂的 y = -x + 9 與 y = 7：每一層把較低的直線往一側下放，最後查詢 x = 6，路徑上的最大值 8 就是四條直線的最大值')
    t = _Li(8)
    A, B, D, E = (1, 2), (0, 4), *MORE
    for ln in (A, B):
        t.add(ln)
    g = _View(s, 8, 10, 17)
    g.line(A, (0.22, 1.1)).line(B, 4.35, 's').line(D, (6.83, 1.1)).line(E, 4, 'n')
    g.gone(D, E)
    for v, ln in t.t.items():
        g.keep(v, g.token(ln, g.inside(v)), 'soft')
    g.look()
    ops = s.ops(g.right, 0, ['加入 y = -x + 9', '加入 y = 7', '查詢 x = 6'], w=136, h=26, gap=6, fs=14)
    s.step('範例處理完的狀態：根節點保留 y = x + 2，[0,3] 保留 y = 4。接著加入自訂的兩條直線，再查詢一次。')
    log = t.add(D)
    assert [(e[0], e[4], e[5]) for e in log[:2]] == [(1, True, 1), (3, True, -1)]
    ops.now(0)
    g.back(D)
    g.hand = g.token(D, g.above(1))
    _cmp(g, *log[0][:5])
    s.step('加入 y = -x + 9：在 m = 3 的值 6 高於 y = x + 2 的 5，兩者交換。y = -x + 9 留在根節點，換下的 y = x + 2 繼續處理。')
    u = _down(g, 1, log[0][5])
    s.step('y = x + 2 的斜率 1 大於 -1，由 m 往左走只會落後更多。灰色的左半段不可能較高，所以只往右子節點 [4,7] 下放。')
    _place(g, u)
    s.step('[4,7] 是空的，y = x + 2 留在這裡，加入完成。')
    log = t.add(E)
    assert [(e[0], e[4], e[5]) for e in log] == [(1, True, -1), (2, True, 1), (5, True, 0)]
    g.calm()
    ops.now(1)
    g.back(E)
    g.hand = g.token(E, g.above(1))
    _cmp(g, *log[0][:5])
    s.step('加入 y = 7：在 m = 3 的值 7 高於 y = -x + 9 的 6，兩者交換，換下的 y = -x + 9 繼續處理。')
    u = _down(g, 1, log[0][5])
    s.step('y = -x + 9 的斜率 -1 小於 0，灰色的右半段不可能較高，只往左子節點 [0,3] 下放。')
    _cmp(g, *log[1][:5])
    s.step('[0,3] 已有直線，再比較一次。中點是 m = 1，y = -x + 9 的值 8 高於 4，兩者交換，這次換下的是 y = 4。')
    u = _down(g, u, log[1][5])
    s.step('y = 4 的斜率 0 大於 -1，灰色的左半段不可能較高，只往右子節點 [2,3] 下放。')
    _place(g, u)
    s.step('[2,3] 是空的，y = 4 留在這裡，加入完成。每一層只往一側走，所以最多走到葉節點為止。')
    ops.now(2)
    res, best = _ask(g, t, 6)
    assert best == 8 == max(_at(ln, 6) for ln in (A, B, D, E))
    ops.out(2, best)
    for ln in (B, D):
        g.p.dot((6, _at(ln, 6)), style='dim', r=6)
        x, y, *_ = g.spot((6, _at(ln, 6)), str(_at(ln, 6)), ln == B)
        g._num(x, y, _at(ln, 6), C.MUTED, op=1)
    s.step('查詢 x = 6：路徑上的兩條直線，值是 7 與 8，輸出 8。灰色的兩條不在路徑上，在 x = 6 的值是 4 與 3，都比較低。')
    assert all(t.best(x) == max(_at(ln, x) for ln in (A, B, D, E)) for x in range(8))
    return s
