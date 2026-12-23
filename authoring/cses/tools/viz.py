"""圖解與動畫的產生器：用 Python 描述畫面，輸出靜態 SVG 或逐步動畫。

用法（在 src/<章>/_viz/p<題號>.py）：

    from viz import *

    def scan():                                  # 函式名稱就是圖檔名稱的後半段
        s = Scene('圖的內容描述')                  # 畫布自動貼合內容，內容寬度不超過 720
        row = s.cells(60, 40, ['A', 'T', 'T'])
        s.step('第一步的說明。')                    # 記錄目前畫面，成為動畫的一步
        row[1].style('on')
        s.phase()                                 # 同一步裡的中間畫面，播放時會依序經過
        row[1].move(60, 90)
        s.step('第二步的說明。')
        return s

有呼叫 step() 的 Scene 是動畫，輸出到 _anim/<名稱>.json；沒有的是靜態圖，輸出到 _svg/<名稱>.svg。
畫面狀態一律由程式實際執行演算法算出，不手寫中間值。

播放器是 lessons/cses/cses_player.js：讀取每一步改變的屬性，數字與顏色以補間動畫過渡。
"""
import html
import math
import re
from types import SimpleNamespace

W = 720


class C:
    """配色，與網站的 token 一致。語義：紫＝目前處理、綠＝確定或成立、紅＝衝突或不合法、
    橙＝新增或需要注意的量、青＝第二類、灰＝未處理或已略過。"""
    INK, INK3, MUTED, FAINT = '#0a0a0f', '#3a3a4a', '#6b6b7e', '#a8a8b8'
    WHITE, PAPER, PAPER2, PAPER3 = '#ffffff', '#fafaf8', '#eeede8', '#e4e3dc'
    LINE, LINE2 = '#d4d3cc', '#b9b8ae'
    V, VL, VM = '#7c3aed', '#ede9fe', '#c4b5fd'
    G, GL, GM = '#15803d', '#dcfce7', '#86d9a4'
    R, RL, RM = '#b91c1c', '#fee2e2', '#f2a3a3'
    O, OL, OM = '#c2410c', '#ffedd5', '#fdba74'
    T, TL, TM = '#0f766e', '#ccfbf1', '#7fd8cc'


# 儲存格的樣式：fill、stroke、文字顏色、框線粗細
STYLES = {
    'idle': (C.PAPER, C.LINE, C.INK, 1.2),
    'plain': (C.WHITE, C.LINE, C.INK, 1.2),
    'dim': (C.PAPER2, C.PAPER3, C.FAINT, 1.2),
    'wall': (C.INK3, C.INK3, C.WHITE, 1.2),
    'black': (C.PAPER3, C.LINE2, C.INK, 1.2),
    'on': (C.V, C.V, C.WHITE, 1.6),
    'soft': (C.VL, C.V, C.INK, 1.6),
    'pale': (C.VL, C.VM, C.INK, 1.2),
    'ok': (C.GL, C.G, C.G, 1.6),
    'okfill': (C.G, C.G, C.WHITE, 1.6),
    'bad': (C.RL, C.R, C.R, 1.6),
    'badfill': (C.R, C.R, C.WHITE, 1.6),
    'warm': (C.OL, C.O, C.O, 1.6),
    'warmfill': (C.O, C.O, C.WHITE, 1.6),
    'teal': (C.TL, C.T, C.T, 1.6),
    'tealfill': (C.T, C.T, C.WHITE, 1.6),
    'ghost': ('none', C.LINE2, C.FAINT, 1.2),
}

ALIAS = {'sw': 'stroke-width', 'op': 'opacity', 'fs': 'font-size', 'fw': 'font-weight', 'anchor': 'text-anchor',
         'dash': 'stroke-dasharray', 'cap': 'stroke-linecap', 'join': 'stroke-linejoin', 'ls': 'letter-spacing'}


def num(v):
    """數字輸出成最短的寫法。"""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return str(v)
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def tw(s, fs):
    """估計文字寬度：中日韓全形 1em，其餘 0.6em。"""
    return sum(fs if ord(ch) > 0x2e7f else fs * 0.6 for ch in str(s))


class Node:
    """一個 SVG 元素。以 set() 改屬性，Scene.step() 會記錄當下的狀態。"""
    tight = False  # path 專用：估計範圍時取曲線上的點，不取控制點

    def __init__(self, scene, tag, attrs, text=None, cls=None):
        self.scene, self.tag, self.text, self.cls = scene, tag, text, cls
        self.a, self.kids = {}, []
        self.pos = None  # 群組專用：[x, y]
        self.sc = None   # 群組專用：縮放
        self._put(attrs)
        scene.nodes.append(self)

    def _put(self, attrs):
        for k, v in attrs.items():
            if v is None:
                continue
            self.a[ALIAS.get(k, k).replace('_', '-')] = v

    # ── 建立子元素（群組與場景共用） ──
    def _add(self, tag, text=None, cls=None, **attrs):
        n = Node(self.scene, tag, attrs, text, cls)
        self.kids.append(n)
        return n

    def g(self, x=0, y=0, op=None, scale=None):
        n = self._add('g', op=op)
        n.pos = [x, y]
        n.sc = scale
        return n

    def rect(self, x, y, w, h, fill=C.PAPER, stroke=C.LINE, sw=1.2, rx=0, **kw):
        return self._add('rect', x=x, y=y, width=w, height=h, rx=rx or None, fill=fill, stroke=stroke, sw=sw, **kw)

    def circle(self, cx, cy, r, fill=C.PAPER, stroke=C.LINE, sw=1.2, **kw):
        return self._add('circle', cx=cx, cy=cy, r=r, fill=fill, stroke=stroke, sw=sw, **kw)

    def line(self, x1, y1, x2, y2, stroke=C.LINE2, sw=1.4, **kw):
        return self._add('line', x1=x1, y1=y1, x2=x2, y2=y2, stroke=stroke, sw=sw, **kw)

    def path(self, d, fill='none', stroke=C.INK3, sw=1.4, **kw):
        return self._add('path', d=d, fill=fill, stroke=stroke, sw=sw, **kw)

    def label(self, x, y, text, fs=14, fill=C.INK, anchor='middle', fw=None, mono=False, **kw):
        """文字。y 是文字的垂直中心。mono=True 用等寬字，否則用中文內文字型。"""
        n = self._add('text', text=str(text), cls=None if mono else 's', x=x, y=y + fs * 0.36, fs=fs, fill=fill,
                      anchor=None if anchor == 'start' else anchor, fw=fw, **kw)
        n.fs = fs
        return n

    def mono(self, x, y, text, fs=14, fill=C.INK, anchor='middle', fw=500, **kw):
        return self.label(x, y, text, fs, fill, anchor, fw, mono=True, **kw)

    def arrow(self, x1, y1, x2, y2, stroke=C.INK3, sw=1.6, bend=0, head=7, **kw):
        n = self._add('path', d=arrow_d(x1, y1, x2, y2, bend, head), fill='none', stroke=stroke, sw=sw,
                      cap='round', join='round', **kw)
        n.head = head
        return n

    # ── 複合元件 ──
    def cell(self, x, y, w, h=None, text='', style='idle', fs=None, rx=6):
        return Cell(self, x, y, w, h or w, text, style, fs, rx)

    def cells(self, x, y, values, size=44, gap=6, style='idle', fs=None, h=None, rx=6):
        return [self.cell(x + i * (size + gap), y, size, h or size, v, style, fs, rx) for i, v in enumerate(values)]

    def grid(self, x, y, rows, cols, size=36, gap=0, values=None, style='idle', fs=None, rx=0):
        return [[self.cell(x + c * (size + gap), y + r * (size + gap), size, size,
                           values[r][c] if values else '', style, fs, rx) for c in range(cols)] for r in range(rows)]

    def var(self, x, y, name, value='', w=70, h=34, fs=15, style='soft', namew=None):
        """程式變數：左邊是名稱，右邊的框是值。"""
        return Var(self, x, y, name, value, w, h, fs, style, namew)

    def pointer(self, x, y, text='', up=True, color=C.V, fs=14):
        """指向某一格的三角形，(x, y) 是尖端。up=True 表示三角形在下方往上指。"""
        g = self.g(x, y)
        k = 1 if up else -1
        g.path(f'M0 0 L-6 {10 * k} L6 {10 * k} Z', fill=color, stroke='none', sw=0)
        if text:
            g.t = g.mono(0, 21 * k, text, fs=fs, fill=color, fw=600)
        return g

    def mark(self, x, y, ok=True, r=9):
        """圓形的勾或叉。"""
        g = self.g(x, y)
        color = C.G if ok else C.R
        g.circle(0, 0, r, fill=color, stroke=C.WHITE, sw=1.5)
        k = r / 9
        d = f'M{-4 * k} 0 L{-1 * k} {3.5 * k} L{4.5 * k} {-3.5 * k}' if ok else \
            f'M{-3.4 * k} {-3.4 * k} L{3.4 * k} {3.4 * k} M{3.4 * k} {-3.4 * k} L{-3.4 * k} {3.4 * k}'
        g.path(d, stroke=C.WHITE, sw=2 * k, cap='round', join='round')
        return g

    def brace(self, x1, x2, y, text='', down=True, color=C.MUTED, fs=13, depth=8, mono=False, sw=1.4, fw=None):
        """水平的大括號。down=True 表示在內容下方，文字在括號更下面。"""
        k = 1 if down else -1
        m = (x1 + x2) / 2
        g = self.g(0, 0)
        g.p = g.path(f'M{num(x1)} {num(y)} v{num(depth * k)} H{num(x2)} v{num(-depth * k)}', stroke=color, sw=sw, join='round')
        if text:
            g.t = g.label(m, y + (depth + 12) * k, text, fs=fs, fill=color, mono=mono, fw=fw)
        return g

    def pill(self, x, y, text, style='pale', fs=13, pad=10, h=24, w=None, anchor='middle', mono=False):
        """圓角標籤，(x, y) 是中心（anchor='start' 時 x 是左緣）。"""
        width = w or tw(text, fs) + pad * 2
        left = x if anchor == 'start' else x - width / 2
        c = Cell(self, left, y - h / 2, width, h, text, style, fs, h / 2, mono=mono, fw=600 if mono else 500)
        return c

    # ── 陣列、數線、柱狀圖、容器（類別的說明在檔案後段） ──
    def arr(self, x, y, values, **kw):
        return Arr(self, x, y, values, **kw)

    def ops(self, x, y, items, **kw):
        """右側的操作清單與輸出，用法見 Ops。"""
        return Ops(self, x, y, items, **kw)

    def axis(self, x0, x1, y, lo, hi, **kw):
        return Axis(self, x0, x1, y, lo, hi, **kw)

    def bars(self, x, base, values, **kw):
        return Bars(self, x, base, values, **kw)

    def tray(self, x, y, n, **kw):
        return Tray(self, x, y, n, **kw)

    def queue(self, x, y, n, **kw):
        """queue、priority_queue 或 stack 的內容，用法見 Queue。"""
        return Queue(self, x, y, n, **kw)

    def table(self, x, y, values, **kw):
        return Table(self, x, y, values, **kw)

    def graph(self, pos, edges, **kw):
        return Graph(self, pos, edges, **kw)

    def zone(self, points, d=30, fill=C.TL, stroke=C.TM, sw=1.8, **kw):
        """圈住一群點的圓角底色，例如連通塊。points 是座標清單，要在點與邊之前畫；換一群點用 .set(d=hull(points, d))。"""
        return self.path(hull(points, d), fill=fill, stroke=stroke, sw=sw, join='round', **kw)

    def segtree(self, x, y, n, **kw):
        return SegTree(self, x, y, n, **kw)

    def fenwick(self, x, y, n, **kw):
        return Fenwick(self, x, y, n, **kw)

    def trie(self, words, x=0, y=0, **kw):
        return Trie(self, words, x, y, **kw)

    def strings(self, x, y, rows, **kw):
        return Strings(self, x, y, rows, **kw)

    def plane(self, x, y, x0, x1, y0, y1, **kw):
        """座標平面，用法見 Plane。"""
        return Plane(self, x, y, x0, x1, y0, y1, **kw)

    def legend(self, x, y, items, fs=13, gap=22):
        """圖例：items 是 (樣式, 文字) 的清單，由左到右排成一列，(x, y) 是左緣與垂直中心。"""
        for style, text in items:
            fill, stroke, _, sw = STYLES[style]
            self.rect(x, y - 7, 14, 14, fill=fill, stroke=stroke, sw=sw, rx=3)
            self.label(x + 21, y, text, fs=fs, fill=C.INK3, anchor='start')
            x += 21 + tw(text, fs) + gap

    # ── 改變狀態 ──
    def set(self, text=None, **attrs):
        if text is not None:
            self.text = str(text)
        fs = getattr(self, 'fs', None)
        if fs and 'y' in attrs:
            attrs['y'] = attrs['y'] + fs * 0.36
        self._put(attrs)
        return self

    def move(self, x=None, y=None):
        if x is not None:
            self.pos[0] = x
        if y is not None:
            self.pos[1] = y
        return self

    def scale(self, k):
        self.sc = k
        return self

    def to(self, x1, y1, x2, y2, bend=0):
        """移動箭頭。"""
        self.a['d'] = arrow_d(x1, y1, x2, y2, bend, self.head)
        return self

    def hide(self):
        self.a['opacity'] = 0
        return self

    def show(self, op=1):
        self.a['opacity'] = op
        return self

    # ── 輸出 ──
    def state(self):
        st = {k: num(v) for k, v in self.a.items()}
        if self.pos is not None:
            st['transform'] = f'translate({num(self.pos[0])},{num(self.pos[1])})'
            if self.sc is not None:
                st['transform'] += f' scale({num(self.sc)})'
        if self.text is not None:
            st['#'] = self.text
        return st

    def markup(self, st, keys):
        a = ''
        if self.cls:
            a += f' class="{self.cls}"'
        k = keys.get(id(self))
        if k is not None:
            a += f' data-k="{k}"'
        for name, v in st[id(self)].items():
            if name == '#' or (name == 'opacity' and v == '1' and k is None):
                continue
            a += f' {name}="{html.escape(v)}"'
        inner = html.escape(st[id(self)].get('#', ''), quote=False) + ''.join(c.markup(st, keys) for c in self.kids)
        return f'<{self.tag}{a}>{inner}</{self.tag}>' if inner else f'<{self.tag}{a}/>'


def arrow_d(x1, y1, x2, y2, bend=0, head=7):
    """箭頭的 path：直線或二次曲線，箭頭畫成開放的 V 形，所以不需要 marker 與 id。"""
    if bend:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy) or 1
        qx, qy = mx + dy / L * bend, my - dx / L * bend
        body = f'M{num(x1)} {num(y1)} Q{num(qx)} {num(qy)} {num(x2)} {num(y2)}'
        ang = math.atan2(y2 - qy, x2 - qx)
    else:
        body = f'M{num(x1)} {num(y1)} L{num(x2)} {num(y2)}'
        ang = math.atan2(y2 - y1, x2 - x1)
    if not head:
        return body
    p = [(x2 - head * math.cos(ang + t), y2 - head * math.sin(ang + t)) for t in (0.5, -0.5)]
    return f'{body} M{num(p[0][0])} {num(p[0][1])} L{num(x2)} {num(y2)} L{num(p[1][0])} {num(p[1][1])}'


class Cell:
    """方格加上置中的文字。"""

    def __init__(self, parent, x, y, w, h, text='', style='idle', fs=None, rx=6, mono=True, fw=600):
        self.w, self.h = w, h
        self.g = parent.g(x, y)
        fs = fs or max(12, round(min(w, h) * 0.42))
        fill, stroke, tx, sw = STYLES[style]
        self.r = self.g.rect(0, 0, w, h, fill=fill, stroke=stroke, sw=sw, rx=rx)
        if any(ord(ch) > 0x2e7f for ch in str(text)):
            mono = False
        self.t = self.g.label(w / 2, h / 2, text, fs=fs, fill=tx, fw=fw, mono=mono)
        self.st = style

    @property
    def x(self):
        return self.g.pos[0]

    @property
    def y(self):
        return self.g.pos[1]

    @property
    def cx(self):
        return self.g.pos[0] + self.w / 2

    @property
    def cy(self):
        return self.g.pos[1] + self.h / 2

    def style(self, name, sw=None):
        fill, stroke, tx, w = STYLES[name]
        self.r.set(fill=fill, stroke=stroke, sw=sw or w)
        self.t.set(fill=tx)
        self.st = name
        return self

    def text(self, v):
        self.t.set(text=v)
        return self

    def move(self, x=None, y=None):
        self.g.move(x, y)
        return self

    def resize(self, w=None, h=None):
        """改變大小，左上角不動，文字維持置中。"""
        self.w, self.h = w or self.w, h or self.h
        self.r.set(width=self.w, height=self.h)
        self.t.set(x=self.w / 2, y=self.h / 2)
        return self

    def hide(self):
        self.g.hide()
        return self

    def show(self, op=1):
        self.g.show(op)
        return self


class Var:
    def __init__(self, parent, x, y, name, value, w, h, fs, style, namew):
        self.g = parent.g(x, y)
        nw = namew if namew is not None else tw(name, fs) + 10
        self.name = self.g.mono(nw - 8, h / 2, name, fs=fs, fill=C.MUTED, anchor='end', fw=500)
        self.box = Cell(self.g, nw, 0, w, h, value, style, fs=fs + 2, rx=8)
        self.w = nw + w

    def set(self, value=None, style=None):
        if value is not None:
            self.box.text(value)
        if style:
            self.box.style(style)
        return self

    def hide(self):
        self.g.hide()
        return self

    def show(self):
        self.g.show()
        return self


class Arr:
    """陣列：一列格子，下方標索引。arr[i] 的 i 就是畫面上的索引（從 first 開始），與程式的寫法一致。
    name 是左邊的陣列名稱；index=False 不畫索引。"""

    def __init__(self, parent, x, y, values, size=44, gap=6, h=None, first=1, style='idle', fs=None, index=True, name='', rx=6):
        self.parent, self.x, self.y, self.size, self.gap, self.first, self.h = parent, x, y, size, gap, first, h or size
        self.cells = parent.cells(x, y, values, size, gap, style, fs, h, rx)
        self.index = [parent.mono(c.cx, y + self.h + 12, first + i, fs=13, fill=C.MUTED)
                      for i, c in enumerate(self.cells)] if index else []
        self.low = y + self.h + (24 if index else 5)  # 下方的指標與括號從這裡開始
        if name:
            self.name = parent.mono(x - 12, y + self.h / 2, name, fs=15, fill=C.MUTED, anchor='end')

    def __getitem__(self, i):
        if not self.first <= i < self.first + len(self.cells):
            raise IndexError(i)
        return self.cells[i - self.first]

    def __len__(self):
        return len(self.cells)

    def __iter__(self):
        return iter(self.cells)

    def cx(self, i):
        """第 i 格的水平中心；i 可以超出兩端，用來放還沒進入陣列的指標。"""
        return self.x + (i - self.first) * (self.size + self.gap) + self.size / 2

    def style(self, l, r, name):
        """把第 l 到 r 格都換成同一種樣式。"""
        for i in range(l, r + 1):
            self[i].style(name)

    def pointer(self, i, text='', up=True, color=C.V, fs=14, dy=0):
        """指向第 i 格的指標，up=True 在下方往上指。用 point() 移動。"""
        return self.parent.pointer(self.cx(i), self.low + dy if up else self.y - 5 - dy, text, up, color, fs)

    def point(self, ptr, i):
        ptr.move(self.cx(i))
        return ptr

    def _span(self, l, r, pad):
        return self.cx(l) - self.size / 2 - pad, self.cx(r) + self.size / 2 + pad

    def frame(self, l, r, color=C.V, pad=4, sw=2.6, dash=None):
        """框住第 l 到 r 格的外框（視窗、目前的區段）。用 fit() 改變範圍，l > r 時隱藏。"""
        a, b = self._span(l, max(l, r), pad)
        f = self.parent.rect(a, self.y - pad, b - a, self.h + pad * 2, fill='none', stroke=color, sw=sw, rx=9, dash=dash, op=1)
        f.pad = pad
        return self.fit(f, l, r)

    def fit(self, f, l, r):
        if l > r:
            f.hide()
        else:
            a, b = self._span(l, r, f.pad)
            f.set(x=a, width=b - a).show()
        return f

    def brace(self, l, r, text='', down=True, dy=0, **kw):
        a, b = self._span(l, r, 0)
        return self.parent.brace(a, b, self.low + dy if down else self.y - 6 - dy, text, down, **kw)

    def arc(self, i, j, style='on', **kw):
        """連接第 i 格與第 j 格的弧線，用法見 Arc。"""
        return Arc(self, i, j, style, **kw)


class Arc:
    """陣列上方（up=False 時在下方）連接兩格的弧線，樣式同圖的邊。head 大於 0 時是由第 i 格指向第 j 格的箭頭。
    h 是弧頂的高度，預設隨距離變高；text 寫在弧頂。at(i, j) 移動，style() 換色，text() 換字。"""

    def __init__(self, arr, i, j, style='on', up=True, head=0, h=None, text='', fs=14, dy=0, sw=None, dash=None):
        self.arr, self.up, self.head, self.h, self.dy, self.sw = arr, up, head, h, dy, sw
        self.p = arr.parent.path('M0 0', cap='round', join='round', dash=dash, op=1)
        self.t = arr.parent.mono(0, 0, text, fs=fs, fw=700, op=1, stroke=C.PAPER, sw=5, join='round', paint_order='stroke')
        self.at(i, j)
        self.style(style)

    def at(self, i, j):
        a, d = self.arr, 1 if j > i else -1
        x1, x2 = a.cx(i) + 5 * d, a.cx(j) - 5 * d
        k = self.h or 14 + abs(x2 - x1) * 0.2
        y = a.y - 7 - self.dy if self.up else a.low + self.dy
        up = 1 if self.up else -1
        self.p.set(d=arrow_d(x1, y, x2, y, 2 * k * d * up, self.head))
        self.t.set(x=(x1 + x2) / 2, y=y - up * (k + 11))
        return self

    def style(self, name):
        color, sw = EDGES[name]
        self.p.set(stroke=color, sw=self.sw or min(sw, 2.4))
        self.t.set(fill=color if name not in ('idle', 'dim') else C.MUTED)
        self.st = name
        return self

    def text(self, v):
        self.t.set(text=v)
        return self

    def hide(self):
        self.p.hide()
        self.t.hide()
        return self

    def show(self, op=1):
        self.p.show(op)
        self.t.show(op)
        return self


class Ops:
    """操作清單：每筆操作一格，右邊是輸出。ops[k] 是第 k 筆（從 0 開始）的格子。
    now(k) 把第 k 筆標成目前的操作，更早的標成已處理；out(k, 文字) 寫出那一筆的輸出。"""

    def __init__(self, parent, x, y, items, w=None, h=30, gap=8, fs=15, heads=('操作', '輸出'), style='ok'):
        self.w = w or max(tw(str(v), fs) for v in items) + 24
        self.x, self.y, self.right, self.color = x, y, x + self.w + 14, STYLES[style][1]
        if heads[0]:
            parent.label(x + self.w / 2, y - 15, heads[0], fs=13, fill=C.MUTED)
        if heads[1]:
            parent.label(self.right, y - 15, heads[1], fs=13, fill=C.MUTED, anchor='start')
        self.cells = [parent.cell(x, y + k * (h + gap), self.w, h, v, 'dim', fs) for k, v in enumerate(items)]
        self.outs = [parent.mono(self.right, c.cy, '', fs=fs + 2, fw=700, anchor='start', fill=self.color) for c in self.cells]
        self.low = y + len(items) * (h + gap) - gap

    def __getitem__(self, k):
        return self.cells[k]

    def __len__(self):
        return len(self.cells)

    def now(self, k):
        for i, c in enumerate(self.cells):
            c.style('on' if i == k else 'pale' if i < k else 'dim')
        return self

    def out(self, k, text, color=None):
        self.outs[k].set(text=text, fill=color or self.color)
        return self


class Axis:
    """數線：數值 lo 到 hi 對應座標 x0 到 x1，at(v) 把數值換成 x 座標。
    ticks 是要標的數值（預設每 step 一個），fmt 把數值換成文字，name 是右端的名稱。"""

    def __init__(self, parent, x0, x1, y, lo, hi, step=1, ticks=None, fmt=str, fs=13, name='', color=C.LINE2):
        self.parent, self.x0, self.x1, self.y, self.lo, self.hi = parent, x0, x1, y, lo, hi
        parent.line(x0 - 12, y, x1 + 12, y, stroke=color, sw=2)
        self.ticks = {}
        for v in range(lo, hi + 1, step) if ticks is None else ticks:
            parent.line(self.at(v), y - 4, self.at(v), y + 4, stroke=color, sw=1.6)
            self.ticks[v] = parent.mono(self.at(v), y + 17, fmt(v), fs=fs, fill=C.MUTED)
        if name:
            self.name = parent.label(x1 + 18, y, name, fs=13, fill=C.MUTED, anchor='start')

    def at(self, v):
        return self.x0 + (v - self.lo) / (self.hi - self.lo) * (self.x1 - self.x0)

    def bar(self, a, b, y, text='', style='soft', h=28, fs=14, rx=6):
        """數值 a 到 b 的橫條：區間、一段時間。"""
        return self.parent.cell(self.at(a), y, self.at(b) - self.at(a), h, text, style, fs, rx)

    def vline(self, v, y1, y2, stroke=C.V, sw=2.2, dash=None, **kw):
        """數值 v 的直線。用 slide() 移動。"""
        return self.parent.line(self.at(v), y1, self.at(v), y2, stroke=stroke, sw=sw, dash=dash, **kw)

    def slide(self, line, v):
        return line.set(x1=self.at(v), x2=self.at(v))

    def dot(self, v, y=None, color=C.V, r=6):
        return self.parent.circle(self.at(v), self.y if y is None else y, r, fill=color, stroke=C.WHITE, sw=1.5)


class Bar:
    """一根柱子，底部固定在 base，數值寫在柱頂上方。"""

    def __init__(self, parent, x, base, w, v, unit, style, fs):
        self.x, self.base, self.w, self.unit, self.v = x, base, w, unit, v
        self.r = parent.rect(x, base - v * unit, w, v * unit, rx=3)
        self.t = parent.mono(x + w / 2, base - v * unit - 12, v, fs=fs, fw=600)
        self.style(style)

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def top(self):
        return self.base - self.v * self.unit

    def style(self, name):
        fill, stroke, tx, sw = STYLES[name]
        self.r.set(fill=fill, stroke=stroke, sw=sw)
        self.t.set(fill=stroke if tx == C.WHITE else tx)
        self.st = name
        return self

    def value(self, v, text=None):
        """改變高度；text 是柱頂的文字，預設就是數值。"""
        self.v = v
        self.r.set(y=self.top, height=v * self.unit)
        self.t.set(text=v if text is None else text, y=self.top - 12)
        return self


class Bars:
    """柱狀圖：高度是數值 × unit，base 是底線的 y 座標。bars[i] 的 i 從 first 開始，index=False 不標索引。"""

    def __init__(self, parent, x, base, values, unit=20, w=40, gap=12, first=1, style='idle', fs=16, index=True):
        self.parent, self.x, self.base, self.w, self.gap, self.unit, self.first = parent, x, base, w, gap, unit, first
        self.list = [Bar(parent, x + i * (w + gap), base, w, v, unit, style, fs) for i, v in enumerate(values)]
        self.right = x + len(values) * (w + gap) - gap
        self.floor = parent.line(x - 10, base, self.right + 10, base, stroke=C.LINE2, sw=2)
        self.index = [parent.mono(b.cx, base + 14, first + i, fs=13, fill=C.MUTED)
                      for i, b in enumerate(self.list)] if index else []
        self.low = base + (26 if index else 5)

    def __getitem__(self, i):
        if not self.first <= i < self.first + len(self.list):
            raise IndexError(i)
        return self.list[i - self.first]

    def __len__(self):
        return len(self.list)

    def __iter__(self):
        return iter(self.list)

    def cx(self, i):
        return self.x + (i - self.first) * (self.w + self.gap) + self.w / 2

    def level(self, v, text='', color=C.O, dash='7 5'):
        """數值 v 的水平線，用來表示門檻。回傳群組，.line 是線、.t 是文字；用 raise_to() 移動。"""
        g = self.parent.g(0, self.base - v * self.unit)
        g.line = Node.line(g, self.x - 14, 0, self.right + 14, 0, stroke=color, sw=2.2, dash=dash)
        g.t = Node.mono(g, self.right + 22, 0, text, fs=15, fill=color, anchor='start', fw=700)
        return g

    def raise_to(self, g, v, text=None):
        g.move(y=self.base - v * self.unit)
        if text is not None:
            g.t.set(text=text)
        return g

    def pointer(self, i, text='', color=C.V, fs=14, dy=0):
        """在底線下方往上指的指標。用 point() 移動。"""
        return self.parent.pointer(self.cx(i), self.low + dy, text, True, color, fs)

    def point(self, ptr, i):
        ptr.move(self.cx(i))
        return ptr


class Tray:
    """容器：n 個空位加上外框，slot(k) 是第 k 個空位（從 0 開始）的左上角，搭配 Cell.move(*slot(k)) 使用。
    vertical=True 是開口朝上的堆疊，第 0 個空位在最底下；否則由左到右，title 寫在上方。"""

    def __init__(self, parent, x, y, n, w=44, h=None, gap=6, vertical=False, title='', pad=7, fs=13, color=C.LINE2):
        self.x, self.y, self.n, self.w, self.h, self.gap, self.vertical, self.pad = x, y, n, w, h or w, gap, vertical, pad
        k = n if vertical else 1
        self.width = w + pad * 2 if vertical else n * (w + gap) - gap + pad * 2
        self.height = k * (self.h + gap) - gap + pad * 2
        if vertical:
            self.box = parent.path(f'M{num(x)} {num(y)} v{num(self.height)} h{num(self.width)} v{num(-self.height)}',
                                   fill=C.PAPER2, stroke=color, sw=2, join='round')
        else:
            self.box = parent.rect(x, y, self.width, self.height, fill=C.PAPER2, stroke=color, sw=1.4, rx=10)
        if title:
            self.title = parent.label(x + self.width / 2 if vertical else x, y - 13, title, fs=fs, fill=C.MUTED,
                                      anchor='middle' if vertical else 'start')

    def slot(self, k):
        if self.vertical:
            return self.x + self.pad, self.y + self.height - self.pad - (k + 1) * self.h - k * self.gap
        return self.x + self.pad + k * (self.w + self.gap), self.y + self.pad


class Table:
    """表格或矩陣：t[i, j] 是第 i 列第 j 行，編號從 first 開始（可以是 (列, 行) 兩個不同的起點）。
    rows、cols 是各列、各行的標題，corner 是左上角的文字；bracket=True 時左右加上矩陣的括號。
    gapy 是列與列之間的空隙，要在列之間畫 elbow() 時設大一點。"""

    def __init__(self, parent, x, y, values, w=44, h=38, gap=4, first=1, rows=None, cols=None, corner='', style='idle',
                 fs=17, rx=5, bracket=False, headfs=14, name='', gapy=None):
        self.parent, self.w, self.h, self.gap, self.gapy = parent, w, h, gap, gap if gapy is None else gapy
        self.first = first if isinstance(first, tuple) else (first, first)
        self.nr, self.nc = len(values), len(values[0])
        rows = [str(v) for v in rows] if rows else None
        self.x = x + (max(tw(v, headfs) for v in rows + [corner]) + 12 if rows else 0) + (8 if bracket else 0)
        self.y = y + (headfs + 10 if cols else 0)
        self.right = self.x + self.nc * (w + gap) - gap
        self.bottom = self.y + self.nr * (h + self.gapy) - self.gapy
        self.cells = [[parent.cell(self.x + c * (w + gap), self.y + r * (h + self.gapy), w, h, v, style, fs, rx)
                       for c, v in enumerate(row)] for r, row in enumerate(values)]
        self.rows = [parent.label(self.x - (18 if bracket else 10), c[0].cy, v, fs=headfs, fill=C.MUTED, anchor='end', mono=v.isascii())
                     for c, v in zip(self.cells, rows)] if rows else []
        self.cols = [parent.label(c.cx, self.y - headfs * 0.5 - 7, v, fs=headfs, fill=C.MUTED, mono=str(v).isascii())
                     for c, v in zip(self.cells[0], cols)] if cols else []
        if corner:
            self.corner = parent.label(self.x - (18 if bracket else 10), self.y - headfs * 0.5 - 7, corner, fs=headfs, fill=C.MUTED, anchor='end')
        if bracket:
            a, b, hh = self.y - 3, self.bottom + 3, self.bottom - self.y + 6
            self.brackets = [parent.path(f'M{num(xx + 7 * k)} {num(a)} h{-7 * k} v{num(hh)} h{7 * k}', stroke=C.INK3, sw=1.8, join='round')
                             for xx, k in ((self.x - 7, 1), (self.right + 7, -1))]
        if name:
            self.name = parent.mono((self.x + self.right) / 2, self.bottom + 20, name, fs=16, fw=600)

    def __getitem__(self, ij):
        i, j = ij[0] - self.first[0], ij[1] - self.first[1]
        if not (0 <= i < self.nr and 0 <= j < self.nc):
            raise IndexError(ij)
        return self.cells[i][j]

    def row(self, i):
        return self.cells[i - self.first[0]]

    def col(self, j):
        return [r[j - self.first[1]] for r in self.cells]

    def arrow(self, a, b, stroke=C.V, sw=2, bend=0, inset=0.34, **kw):
        """從格子 a 指向格子 b 的箭頭，a、b 是 (列, 行)。兩端縮進 inset 倍的格子大小。"""
        p, q = self[a], self[b]
        dx, dy = q.cx - p.cx, q.cy - p.cy
        k = min(self.w / abs(dx) if dx else 9, self.h / abs(dy) if dy else 9) * inset
        return self.parent.arrow(p.cx + dx * k, p.cy + dy * k, q.cx - dx * k, q.cy - dy * k, stroke=stroke, sw=sw, bend=bend, **kw)

    def elbow(self, a, b, stroke=C.V, sw=2, head=7, lift=0.5):
        """從上面一列的格子 a 往下，沿著列之間的空隙走到格子 b 上方的箭頭，不會穿過其他格子。
        lift 是水平線在空隙中的高度比例。"""
        p, q = self[a], self[b]
        y1, y2 = p.y + p.h + 1, q.y - 2
        ym = q.y - self.gapy * (1 - lift)
        d = f'M{num(p.cx)} {num(y1)} V{num(ym)} H{num(q.cx)} V{num(y2)} M{num(q.cx - head * 0.6)} {num(y2 - head)} L{num(q.cx)} {num(y2)} L{num(q.cx + head * 0.6)} {num(y2 - head)}'
        return self.parent.path(d, stroke=stroke, sw=sw, cap='round', join='round')

    def frame(self, i1, j1, i2, j2, color=C.V, pad=3, sw=2.6, dash=None):
        """框住左上角 (i1, j1) 到右下角 (i2, j2) 的外框。用 fit() 改變範圍。"""
        f = self.parent.rect(0, 0, 1, 1, fill='none', stroke=color, sw=sw, rx=8, dash=dash, op=1)
        f.pad = pad
        return self.fit(f, i1, j1, i2, j2)

    def fit(self, f, i1, j1, i2, j2):
        a, b = self[i1, j1], self[i2, j2]
        f.set(x=a.x - f.pad, y=a.y - f.pad, width=b.x + b.w - a.x + 2 * f.pad, height=b.y + b.h - a.y + 2 * f.pad).show()
        return f


class Queue:
    """queue、priority_queue 或 stack 的內容：push() 放入、pop() 取出，其餘的自動補位。
    key 不為 None 時依 key 由小到大排列，用來表示 priority_queue；q[k] 是第 k 格，q.values() 是目前的內容。
    取出最前面的一筆用 pop()，取出最後放入的一筆（stack）用 pop(-1)。"""

    def __init__(self, parent, x, y, n, w=44, h=36, gap=6, title='', key=None, style='soft', fs=16, rx=6, **kw):
        self.parent, self.n, self.key, self.style, self.fs, self.rx = parent, n, key, style, fs, rx
        self.tray = parent.tray(x, y, n, w=w, h=h, gap=gap, title=title, **kw)
        self.items = []

    def __len__(self):
        return len(self.items)

    def __getitem__(self, k):
        return self.items[k][1]

    def values(self):
        return [v for v, _ in self.items]

    def _place(self):
        for k, (_, c) in enumerate(self.items):
            c.move(*self.tray.slot(k))

    def push(self, v, text=None, style=None):
        """放入 v，畫面上顯示 text。回傳新的格子。"""
        k = len(self.items)
        if self.key is not None:
            k = sum(self.key(u) <= self.key(v) for u in self.values())
        if len(self.items) == self.n:
            raise ValueError('空位不足')
        c = self.parent.cell(*self.tray.slot(k), self.tray.w, self.tray.h, v if text is None else text, style or self.style, self.fs, self.rx)
        self.items.insert(k, (v, c))
        self._place()
        return c

    def pop(self, k=0):
        """取出第 k 筆並讓格子消失，回傳它的值。"""
        v, c = self.items.pop(k)
        c.hide()
        self._place()
        return v


# 邊的樣式：顏色、粗細
EDGES = {'idle': (C.LINE2, 1.8), 'dim': (C.PAPER3, 1.6), 'ink': (C.INK3, 2), 'on': (C.V, 3.2), 'ok': (C.G, 3.2), 'bad': (C.R, 3.2),
         'warm': (C.O, 3.2), 'teal': (C.T, 3.2)}


class Edge:
    """圖的一條邊。style() 換顏色，text() 換權重，at(t) 是線上的位置（t 從 0 到 1），用來放沿著邊移動的標記。"""

    def __init__(self, parent, p, q, r, directed, bend, text, style, fs, head):
        (x1, y1), (x2, y2) = p, q
        if p == q:
            return self._loop(parent, x1, y1, r, directed, bend or 'up', text, style, fs, head)
        L = math.hypot(x2 - x1, y2 - y1) or 1
        nx, ny = (y2 - y1) / L, -(x2 - x1) / L
        cx, cy = (x1 + x2) / 2 + nx * bend, (y1 + y2) / 2 + ny * bend
        a, b = math.hypot(cx - x1, cy - y1), math.hypot(cx - x2, cy - y2)
        gap = r + (3 if directed else 0)
        self.p = (x1 + (cx - x1) / a * r, y1 + (cy - y1) / a * r)
        self.q = (x2 + (cx - x2) / b * gap, y2 + (cy - y2) / b * gap)
        self.c = (cx, cy)
        sx, sy = self.p
        ex, ey = self.q
        d = f'M{num(sx)} {num(sy)} Q{num(cx)} {num(cy)} {num(ex)} {num(ey)}' if bend else f'M{num(sx)} {num(sy)} L{num(ex)} {num(ey)}'
        if directed:
            ang = math.atan2(ey - cy, ex - cx)
            h = [(ex - head * math.cos(ang + t), ey - head * math.sin(ang + t)) for t in (0.45, -0.45)]
            d += f' M{num(h[0][0])} {num(h[0][1])} L{num(ex)} {num(ey)} L{num(h[1][0])} {num(h[1][1])}'
        self.g = parent.g(0, 0)
        self.path = self.g.path(d, stroke=C.LINE2, sw=1.8, cap='round', join='round')
        self.path.tight = True
        self.box = self.t = None
        if text != '':
            mx, my = self.at(0.5)
            w = tw(text, fs) + 8
            self.box = self.g.rect(mx - w / 2, my - fs * 0.62, w, fs * 1.24, fill=C.PAPER, stroke='none', sw=0, rx=4)
            self.t = self.g.mono(mx, my, text, fs=fs, fw=600)
        self.style(style)

    def _loop(self, parent, x, y, r, directed, side, text, style, fs, head):
        """自環：從點出發再回到自己，side 是環所在的方向。"""
        ux, uy = {'up': (0, -1), 'down': (0, 1), 'left': (-1, 0), 'right': (1, 0)}[side]
        vx, vy = -uy, ux
        rot = lambda a, b: (x + ux * a + vx * b, y + uy * a + vy * b)
        self.p, self.q = rot(r * 0.8, -r * 0.6), rot(r * 0.8 + 2, r * 0.6 + 2)
        c1, c2 = rot(r * 2.7, -r * 1.3), rot(r * 2.7, r * 1.3)
        self.c = rot(r * 3, 0)
        d = f'M{num(self.p[0])} {num(self.p[1])} C{num(c1[0])} {num(c1[1])} {num(c2[0])} {num(c2[1])} {num(self.q[0])} {num(self.q[1])}'
        if directed:
            ang = math.atan2(self.q[1] - c2[1], self.q[0] - c2[0])
            ex, ey = self.q
            h = [(ex - head * math.cos(ang + t), ey - head * math.sin(ang + t)) for t in (0.45, -0.45)]
            d += f' M{num(h[0][0])} {num(h[0][1])} L{num(ex)} {num(ey)} L{num(h[1][0])} {num(h[1][1])}'
        self.g = parent.g(0, 0)
        self.path = self.g.path(d, stroke=C.LINE2, sw=1.8, cap='round', join='round')
        self.path.tight = True
        self.box = self.t = None
        if text != '':
            mx, my = rot(r * 2.2, 0)
            w = tw(text, fs) + 8
            self.box = self.g.rect(mx - w / 2, my - fs * 0.62, w, fs * 1.24, fill=C.PAPER, stroke='none', sw=0, rx=4)
            self.t = self.g.mono(mx, my, text, fs=fs, fw=600)
        self.style(style)

    def at(self, t):
        (a, b), (c, d), (e, f) = self.p, self.c, self.q
        u = 1 - t
        return u * u * a + 2 * u * t * c + t * t * e, u * u * b + 2 * u * t * d + t * t * f

    def style(self, name):
        color, sw = EDGES[name]
        self.path.set(stroke=color, sw=sw)
        if self.t:
            self.t.set(fill=C.FAINT if name == 'dim' else C.INK3 if name in ('idle', 'ink') else color)
        self.st = name
        return self

    def text(self, v):
        self.t.set(text=v)
        return self

    def hide(self):
        self.g.hide()
        return self

    def show(self, op=1):
        self.g.show(op)
        return self


class Graph:
    """圖：pos 是 {點: (x, y)}，edges 是 (a, b) 或 (a, b, 權重) 的清單。
    g[v] 是點（用法與 Cell 相同），g.edge(a, b) 是邊；無向圖的 a、b 可以對調。
    directed=True 畫箭頭，a 到 b 與 b 到 a 都存在時自動彎開；bend={(a, b): 彎曲程度} 另外指定。
    同一對點之間有好幾條邊時自動彎開，第 k 條用 g.edge(a, b, k)；a 等於 b 是自環，bend 填 up、down、left、right 指定方向。
    tag() 在點的旁邊加上文字，例如距離或編號。"""

    def __init__(self, parent, pos, edges, directed=False, r=19, fs=17, style='plain', edge='idle', names=None, bend=None,
                 wfs=15, head=9):
        self.parent, self.pos, self.r, self.directed = parent, dict(pos), r, directed
        pairs = {(e[0], e[1]) for e in edges}
        self.edges, self.multi = {}, {}
        same = [[f for f in edges if (f[0], f[1]) == (e[0], e[1]) or not directed and (f[1], f[0]) == (e[0], e[1])] for e in edges]
        for e, group in zip(edges, same):
            a, b = e[0], e[1]
            k = (bend or {}).get((a, b), 26 if directed and (b, a) in pairs and a != b else 0)
            lst = self.multi.setdefault((a, b) if directed or (b, a) not in self.multi else (b, a), [])
            if len(group) > 1 and a != b:
                k = ((k or 0) if directed and (b, a) in pairs else -32 * (len(group) - 1)) + 64 * len(lst)
                k = k if directed or (a, b) in self.multi else -k
            x = Edge(parent, pos[a], pos[b], r, directed, k, str(e[2]) if len(e) > 2 else '', edge, wfs, head)
            self.edges.setdefault((a, b), x)
            lst.append(x)
        self.nodes = {v: parent.cell(x - r, y - r, 2 * r, 2 * r, (names or {}).get(v, v), style, fs, r) for v, (x, y) in pos.items()}

    def __getitem__(self, v):
        return self.nodes[v]

    def __iter__(self):
        return iter(self.nodes)

    def edge(self, a, b, k=0):
        if (a, b) not in self.multi and not self.directed:
            a, b = b, a
        return self.multi[a, b][k]

    def tag(self, v, text='', side='up', fs=14, color=C.O, mono=True, d=13):
        """點旁邊的文字，side 是 up、down、left、right。用 .set(text=…) 更新。"""
        x, y = self.pos[v]
        dx, dy, anchor = {'up': (0, -1, 'middle'), 'down': (0, 1, 'middle'), 'left': (-1, 0, 'end'), 'right': (1, 0, 'start')}[side]
        return self.parent.label(x + dx * (self.r + 7), y + dy * (self.r + d), text, fs=fs, fill=color, anchor=anchor, fw=600, mono=mono)

    def link(self, a, b, bend=0, style='on', dash='6 5', directed=True, text='', head=9):
        """在兩個點之間另外加一條線，例如 DFS 樹的回邊、新加的邊，回傳 Edge。dash=None 是實線，bend 是彎曲程度。"""
        e = Edge(self.parent, self.pos[a], self.pos[b], self.r, directed, bend, str(text), style, 15, head)
        if dash:
            e.path.set(dash=dash)
        return e

    def token(self, v, r=8, color=C.V):
        """可以在點之間移動的標記，用 .move(*g.pos[v]) 移到點 v。"""
        x, y = self.pos[v]
        g = self.parent.g(x, y)
        g.circle(0, 0, r, fill=color, stroke=C.WHITE, sw=2)
        return g


def rooted(edges, root=1):
    """把無向的樹邊轉成有根樹，回傳 (kids, par)：kids 是 {點: [子節點, …]}，子節點依邊的輸入順序排列，par[root] 是 0。"""
    adj = {root: []}
    for e in edges:
        adj.setdefault(e[0], []).append(e[1])
        adj.setdefault(e[1], []).append(e[0])
    par, kids, order = {root: 0}, {}, [root]
    for v in order:
        kids[v] = [u for u in adj[v] if u != par[v]]
        for u in kids[v]:
            par[u] = v
            order.append(u)
    return kids, par


def tree_pos(kids, root, x=0, y=0, dx=70, dy=74, leaf=None):
    """有根樹的座標，直接交給 graph()：kids 是 {點: [子節點, …]}（沒有子節點的點可以省略）。
    葉子由左到右每隔 dx 排一個，父節點放在第一個與最後一個子節點的正中間，深度每多一層往下 dy。
    x、y 是最左邊的葉子與根的座標；leaf 可以指定某些葉子的 x 座標（{點: x}）。"""
    pos, nxt = {}, [x]

    def walk(v, d):
        ch = kids.get(v, [])
        for u in ch:
            walk(u, d + 1)
        if ch:
            px = (pos[ch[0]][0] + pos[ch[-1]][0]) / 2
        elif leaf and v in leaf:
            px = leaf[v]
        else:
            px = nxt[0]
            nxt[0] += dx
        pos[v] = (px, y + d * dy)

    walk(root, 0)
    return pos


def dfs_low(edges, root=1, start=1, parent=False):
    """無向圖從 root 做 DFS，鄰居依邊的輸入順序檢查，tin 從 start 開始編號。回傳的物件有：
    kids、par（DFS 樹，kids 可以直接交給 tree_pos）、tin、tout（子樹中最大的 tin）、low、order（依 tin 排列的點）、
    back（回邊 (子孫, 祖先)，依走到的順序）。parent=True 時，low 連回到父節點的那條樹邊也計入。"""
    adj = {root: []}
    for k, e in enumerate(edges):
        adj.setdefault(e[0], []).append((e[1], k))
        adj.setdefault(e[1], []).append((e[0], k))
    t, used = SimpleNamespace(kids={}, par={root: 0}, tin={}, tout={}, low={}, order=[], back=[]), set()

    def walk(u):
        t.tin[u] = t.low[u] = start + len(t.order)
        t.order.append(u)
        t.kids[u] = []
        if parent and t.par[u]:
            t.low[u] = t.tin[t.par[u]]
        for v, k in adj[u]:
            if k in used:
                continue
            used.add(k)
            if v in t.tin:
                t.back.append((u, v))
                t.low[u] = min(t.low[u], t.tin[v])
            else:
                t.par[v] = u
                t.kids[u].append(v)
                walk(v)
                t.low[u] = min(t.low[u], t.low[v])
        t.tout[u] = start + len(t.order) - 1

    walk(root)
    return t


class Dsu:
    """並查集，寫法與 AC 程式相同（路徑壓縮、按大小合併），畫圖時用來算出每一步的連通塊。items 是所有的點。"""

    def __init__(self, items):
        self.parent = {v: v for v in items}
        self.sz = dict.fromkeys(self.parent, 1)

    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def unite(self, a, b):
        """合併兩個集合，原本就在同一個集合時回傳 False。"""
        a, b = self.find(a), self.find(b)
        if a == b:
            return False
        if self.sz[a] < self.sz[b]:
            a, b = b, a
        self.parent[b] = a
        self.sz[a] += self.sz[b]
        return True

    def groups(self):
        """目前的連通塊，每一塊是由小到大排列的 tuple。"""
        out = {}
        for v in self.parent:
            out.setdefault(self.find(v), []).append(v)
        return sorted(tuple(sorted(g)) for g in out.values())


def hull(points, d):
    """把一群點包在一起的圓角外框（路徑字串），每個點到外框的距離是 d。圓弧經過正上、正下、正左、正右時都放一個端點，畫布才量得到範圍。"""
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


DARK = {'on', 'okfill', 'badfill', 'warmfill', 'tealfill', 'wall'}  # 底色深、文字用白色的樣式


class Block(Cell):
    """線段樹與 BIT 的節點：方塊，角落的小字是節點編號或負責的區間，內容可以是一個值或並排的幾個欄位。
    b.text(v) 改變值；有欄位時 b.f[名稱] 是該欄位的小方格，b.put([…]) 一次填入全部欄位。"""

    def __init__(self, parent, x, y, w, h, text, style, fs, rx, tag='', side='left', fields=(), fw=40):
        self.tag, self.f = None, {}
        Cell.__init__(self, parent, x, y, w, h, '' if fields else text, style, fs, rx)
        if tag:
            self.t.set(y=h / 2 + 6)
            self.tag = self.g.mono(6 if side == 'left' else w - 6, 9, tag, fs=11, fill=C.MUTED, anchor='start' if side == 'left' else 'end')
        x0 = (w - len(fields) * (fw + 4) + 4) / 2
        for k, name in enumerate(fields):
            self.g.mono(x0 + k * (fw + 4) + fw / 2, h - 34, name, fs=11, fill=C.MUTED)
            self.f[name] = self.g.cell(x0 + k * (fw + 4), h - 27, fw, 22, '', 'plain', 14, 4)
        if fields and text != '':
            self.put(text)
        if style in DARK:
            self.style(style)

    def style(self, name, sw=None):
        Cell.style(self, name, sw)
        if self.tag:
            self.tag.set(fill=C.WHITE if name in DARK else C.FAINT if name == 'dim' else C.MUTED)
        return self

    def put(self, values, style=None):
        """依欄位的順序填入各個值。"""
        for c, v in zip(self.f.values(), values):
            c.text(v)
            if style:
                c.style(style)
        return self


class SegTree:
    """線段樹：每個節點是一個方塊，寬度等於它負責的區間，由上往下是根到葉節點，左右直接對齊陣列的位置。
    t[v] 是編號 v 的節點（用法與 Cell 相同），子節點是 2v 與 2v+1，t.rng[v] 是它負責的 (l, r)。
    區間依 mid = (l + r) / 2 切開，與遞迴的寫法一致；由下往上的寫法先把 n 補到 2 的冪次，編號就會相同。
    vals 是 {節點: 文字}；tag 是角落的小字：'id' 為節點編號、'rng' 為負責的區間、None 不顯示。
    fields 是內部節點的欄位名稱（例如 ('sum', 'pre', 'suf', 'best')），這時 vals 與 put() 給的是各欄位的值，
    葉節點仍然只有一個值。link(v) 是父節點連到 v 的短線；path、cover、leaf 回傳節點編號，方便依演算法上色。"""

    def __init__(self, parent, x, y, n, w=54, h=None, gap=6, gapy=14, first=1, vals=None, style='plain', fs=17, tag='id',
                 index=True, fields=(), fw=40, rx=6):
        self.parent, self.x, self.y, self.n, self.w, self.gap, self.first = parent, x, y, n, w, gap, first
        self.h, self.gapy = h or (58 if fields and tag else 50 if fields else 40 if tag else 34), gapy
        self.rng, self.nodes, self.links = {}, {}, {}

        def walk(v, l, r):
            self.rng[v] = (l, r)
            if l < r:
                m = (l + r) // 2
                walk(2 * v, l, m)
                walk(2 * v + 1, m + 1, r)

        walk(1, first, first + n - 1)
        self.depth = max(self.rng).bit_length() - 1
        self.bottom = self.top(max(self.rng)) + self.h
        self.right = x + n * (w + gap) - gap
        for v, (l, r) in self.rng.items():
            if v > 1:
                m = (self.cx(l) + self.cx(r)) / 2
                self.links[v] = parent.line(m, self.top(v) - gapy, m, self.top(v), stroke=C.LINE2, sw=1.6)
        for v in sorted(self.rng):
            l, r = self.rng[v]
            name = {'id': str(v), 'rng': f'[{l},{r}]'}.get(tag, '')
            self.nodes[v] = Block(parent, self.cx(l) - w / 2, self.top(v), (r - l + 1) * (w + gap) - gap, self.h, (vals or {}).get(v, ''),
                                  style, fs, rx, name, fields=fields if l < r else (), fw=fw)
        self.index = {i: parent.mono(self.cx(i), self.bottom + 13, i, fs=13, fill=C.MUTED) for i in range(first, first + n)} if index else {}
        self.low = self.bottom + (24 if index else 5)

    def __getitem__(self, v):
        return self.nodes[v]

    def __iter__(self):
        return iter(self.nodes)

    def __contains__(self, v):
        return v in self.nodes

    def cx(self, i):
        """位置 i 的水平中心。"""
        return self.x + (i - self.first) * (self.w + self.gap) + self.w / 2

    def top(self, v):
        return self.y + (v.bit_length() - 1) * (self.h + self.gapy)

    def link(self, v):
        return self.links[v]

    def leaf(self, i):
        return self.path(i)[-1]

    def path(self, i):
        """根節點到位置 i 的葉節點，由上往下。"""
        v, out = 1, [1]
        while self.rng[v][0] < self.rng[v][1]:
            v = 2 * v if i <= self.rng[2 * v][1] else 2 * v + 1
            out.append(v)
        return out

    def cover(self, a, b, v=1):
        """恰好拼成 [a, b] 的節點，由左到右。"""
        l, r = self.rng[v]
        if b < l or r < a:
            return []
        return [v] if a <= l and r <= b else self.cover(a, b, 2 * v) + self.cover(a, b, 2 * v + 1)

    def style(self, nodes, name):
        for v in nodes:
            self[v].style(name)

    def trail(self, nodes, name='on'):
        """把這些節點與父節點之間的短線換成某種邊的樣式（EDGES 的名稱）。"""
        for v in nodes:
            if v in self.links:
                self.links[v].set(stroke=EDGES[name][0], sw=EDGES[name][1])

    def pointer(self, i, text='', color=C.V, fs=14, dy=0):
        """在下方指向位置 i 的指標，用 point() 移動。"""
        return self.parent.pointer(self.cx(i), self.low + dy, text, True, color, fs)

    def point(self, ptr, i):
        ptr.move(self.cx(i))
        return ptr

    def brace(self, a, b, text='', dy=0, **kw):
        return self.parent.brace(self.cx(a) - self.w / 2, self.cx(b) + self.w / 2, self.low + dy, text, **kw)


class Fenwick:
    """BIT：bit[k] 是一個方塊，寬度等於它負責的區間 [k - lowbit(k) + 1, k]，右端對齊位置 k；區間長的在上，短的在下。
    b[k] 是方塊（用法與 Cell 相同），low(k) 是 lowbit，query(k) 與 update(k) 依序列出 sum(k)、add(k) 經過的位置。"""

    def __init__(self, parent, x, y, n, w=54, h=None, gap=6, gapy=8, vals=None, style='plain', fs=17, tag='bit[{}]', index=True, rx=6):
        self.parent, self.x, self.y, self.n, self.w, self.gap, self.gapy = parent, x, y, n, w, gap, gapy
        self.h = h or (40 if tag else 34)
        top = n.bit_length() - 1
        self.blocks = {}
        for k in range(1, n + 1):
            low = self.low(k)
            self.blocks[k] = Block(parent, self.cx(k - low + 1) - w / 2, y + (top - low.bit_length() + 1) * (self.h + gapy), low * (w + gap) - gap,
                                   self.h, (vals or {}).get(k, ''), style, fs, rx, tag.format(k) if tag else '', side='right')
        self.bottom = y + (top + 1) * (self.h + gapy) - gapy
        self.right = x + n * (w + gap) - gap
        self.index = {i: parent.mono(self.cx(i), self.bottom + 13, i, fs=13, fill=C.MUTED) for i in range(1, n + 1)} if index else {}

    def __getitem__(self, k):
        return self.blocks[k]

    def __iter__(self):
        return iter(self.blocks)

    def cx(self, i):
        return self.x + (i - 1) * (self.w + self.gap) + self.w / 2

    @staticmethod
    def low(k):
        return k & -k

    def query(self, k):
        out = []
        while k > 0:
            out.append(k)
            k -= k & -k
        return out

    def update(self, k):
        out = []
        while k <= self.n:
            out.append(k)
            k += k & -k
        return out

    def style(self, ks, name):
        for k in ks:
            self[k].style(name)


class Trie:
    """Trie 與 AC 自動機。words 依序插入，節點編號與程式相同：根是 0，新節點的編號是加入前的節點數。
    節點裡寫它代表的字串（根寫「空」），旁邊的小字是節點編號，邊上是字元，結尾節點外面多一圈青色；across=True 時根在左邊、往右加深。
    資料：t.kid[v][ch] 子節點、t.par[v] 父節點、t.str[v] 代表的字串、t.end[i] 第 i 個字串的結尾節點、t.fail[v] 失配指標、
    t.order 由淺到深的 BFS 順序（不含根）、t.go(v, ch) 補齊後的轉移、t.pos[v] 座標。
    畫面：t[v] 是節點（用法與 Cell 相同），t.edge(v) 是父節點連到 v 的邊，t.tag(v, …) 與 Graph 相同，
    t.link(v) 是 v 的失配指標（第一次呼叫時畫出虛線箭頭，之後回傳同一條），bend={v: 彎曲程度} 可以個別調整。
    right 是編號要改放在右邊的節點，避免失配指標壓到編號；ids=False 不畫編號，ring=False 不畫結尾節點的外圈。"""

    def __init__(self, parent, words, x=0, y=0, dx=78, dy=66, across=False, r=20, fs=13, style='plain', ids=True, bend=None,
                 right=(), ring=True):
        self.kid, self.par, self.str, self.end = [{}], [0], [''], []
        for w in words:
            v = 0
            for ch in w:
                if ch not in self.kid[v]:
                    self.kid[v][ch] = len(self.kid)
                    self.kid.append({})
                    self.par.append(v)
                    self.str.append(self.str[v] + ch)
                v = self.kid[v][ch]
            self.end.append(v)
        n = len(self.kid)
        self.fail, self.order = [0] * n, [self.kid[0][c] for c in sorted(self.kid[0])]
        for v in self.order:
            for c in sorted(self.kid[v]):
                u = self.kid[v][c]
                self.fail[u] = self.go(self.fail[v], c)
                self.order.append(u)
        kids = {v: [self.kid[v][c] for c in sorted(self.kid[v])] for v in range(n)}
        pos = tree_pos(kids, 0, y, x, dy, dx) if across else tree_pos(kids, 0, x, y, dx, dy)
        self.pos = {v: (b, a) if across else (a, b) for v, (a, b) in pos.items()}
        self.parent, self.r, self.bend, self.links = parent, r, bend or {}, {}
        self.back = parent.g(0, 0)  # 失配指標畫在節點下面
        self.rings = {v: parent.circle(*self.pos[v], r + 4, fill='none', stroke=C.T, sw=2) for v in set(self.end)} if ring else {}
        self.g = parent.graph(self.pos, [(self.par[v], v, self.str[v][-1]) for v in range(1, n)], r=r, fs=fs, style=style,
                              names={v: self.str[v] or '空' for v in range(n)})
        side = {v: 1 if v in right else -1 for v in self.pos}
        self.ids = {v: parent.mono(a if across else a + side[v] * (r + 7), b - r - 11 if across else b - 9, v, fs=12, fill=C.MUTED,
                                   anchor='middle' if across else 'start' if side[v] > 0 else 'end') for v, (a, b) in self.pos.items()} if ids else {}

    def go(self, v, ch):
        while v and ch not in self.kid[v]:
            v = self.fail[v]
        return self.kid[v].get(ch, 0)

    def __getitem__(self, v):
        return self.g[v]

    def __iter__(self):
        return iter(self.g)

    def __len__(self):
        return len(self.kid)

    def edge(self, v):
        return self.g.edge(self.par[v], v)

    def tag(self, v, text='', **kw):
        return self.g.tag(v, text, **kw)

    def link(self, v, style='warm'):
        if v not in self.links:
            e = Edge(self.back, self.pos[v], self.pos[self.fail[v]], self.r, True, self.bend.get(v, 24), '', style, 13, 8)
            e.path.set(dash='5 4')
            self.links[v] = e
        return self.links[v]


class Strings:
    """一組字串逐列排列，每個字元一格，整列可以搬動，用在排好序的後綴、旋轉表格這類圖。
    f[k] 是第 k 個字串的格子（k 是建立時的順序，與目前排在第幾列無關），f.row[k] 是整列的群組，可以再放其他文字（格子的左上角是 (0, 0)）。
    f.place(order) 重新排列，order[r] 是排在第 r 列的字串；f.cy(r) 是第 r 列的垂直中心，f.right 是最長一列的右緣，f.low 是最後一列的下緣。
    tags 是跟著每一列移動的左側小字（例如後綴的起點），rank=True 在更左邊固定標出名次 0, 1, 2, …，heads 是三欄的標題。"""

    def __init__(self, parent, x, y, rows, size=28, gap=2, gapy=8, tags=None, rank=False, heads=('', '', ''), order=None, style='plain',
                 fs=15, rx=4, tagw=40):
        self.x, self.y, self.size, self.gap, self.h = x, y, size, gap, size + gapy
        self.row = [parent.g(x, y + k * self.h) for k in range(len(rows))]
        self.cells = [g.cells(0, 0, list(w), size, gap, style, fs, rx=rx) for g, w in zip(self.row, rows)]
        self.right = x + max(len(w) for w in rows) * (size + gap) - gap
        self.low = y + len(rows) * self.h - gapy
        tx = x - 22
        self.tags = [g.mono(-22, size / 2, t, fs=fs, fill=C.INK3) for g, t in zip(self.row, tags)] if tags else []
        self.rank = [parent.mono(tx - tagw, self.cy(r), r, fs=fs, fill=C.MUTED) for r in range(len(rows))] if rank else []
        for hx, text, anchor in ((tx - tagw, heads[0], 'middle'), (tx, heads[1], 'middle'), (x, heads[2], 'start')):
            if text:
                parent.label(hx, y - 16, text, fs=13, fill=C.MUTED, anchor=anchor)
        if order:
            self.place(order)

    def __getitem__(self, k):
        return self.cells[k]

    def __len__(self):
        return len(self.cells)

    def cy(self, r):
        return self.y + r * self.h + self.size / 2

    def cx(self, j):
        return self.x + j * (self.size + self.gap) + self.size / 2

    def place(self, order):
        for r, k in enumerate(order):
            self.row[k].move(y=self.y + r * self.h)
        return self

    def style(self, k, l, r, name):
        """第 k 個字串的第 l 到 r 個字元換成同一種樣式。"""
        for c in self.cells[k][l:r + 1]:
            c.style(name)
        return self


DOTS = {'ink': C.INK3, 'on': C.V, 'soft': C.VM, 'ok': C.G, 'bad': C.R, 'warm': C.O, 'teal': C.T, 'dim': C.LINE2, 'open': C.INK3}
SIDES = {'n': (0, -1, 'middle'), 's': (0, 1, 'middle'), 'e': (1, 0, 'start'), 'w': (-1, 0, 'end'),
         'ne': (0.75, -0.8, 'start'), 'nw': (-0.75, -0.8, 'end'), 'se': (0.75, 0.8, 'start'), 'sw': (-0.75, 0.8, 'end')}


class Dot:
    """平面上的點與它的標籤。"""

    def __init__(self, plane, pt, text, side, style, r, fs, mono):
        self.plane, self.r, self.fs = plane, r, fs
        self.g = plane.dots.g(*plane.at(*pt))
        self.c = self.g.circle(0, 0, r, fill=C.INK3, stroke=C.WHITE, sw=1.6)
        self.t = None
        if text != '':
            dx, dy, anchor = SIDES[side]
            d = r + 4
            self.t = self.g.label(dx * d, dy * (d + fs * 0.42), text, fs=fs, anchor=anchor, mono=mono, fw=600 if mono else 500)
        self.style(style)

    def at(self, pt):
        self.g.move(*self.plane.at(*pt))
        return self

    def style(self, name):
        color = DOTS[name]
        self.c.set(fill=C.WHITE if name == 'open' else color, stroke=color if name == 'open' else C.WHITE)
        if self.t:
            self.t.set(fill=C.FAINT if name == 'dim' else C.INK3 if name in ('ink', 'open') else color)
        self.st = name
        return self

    def text(self, v):
        self.t.set(text=v)
        return self

    def hide(self):
        self.g.hide()
        return self

    def show(self, op=1):
        self.g.show(op)
        return self


class Seg:
    """平面上的線段、向量（head 大於 0）或直線（full=True，延伸到繪圖區邊界）。"""

    def __init__(self, plane, a, b, style, head, dash, sw, full, op):
        self.plane, self.head, self.sw, self.full = plane, head, sw, full
        self.p = plane.lines.path('M0 0', cap='round', join='round', dash=dash, op=op)
        self.at(a, b)
        self.style(style)

    def at(self, a, b):
        if self.full:
            a, b = self.plane.clip(a, b)
        self.a, self.b = a, b
        self.p.set(d=arrow_d(*self.plane.at(*a), *self.plane.at(*b), head=self.head))
        return self

    def style(self, name):
        color, sw = EDGES[name]
        self.p.set(stroke=color, sw=self.sw or sw)
        self.st = name
        return self

    def hide(self):
        self.p.hide()
        return self

    def show(self, op=1):
        self.p.show(op)
        return self


class Poly:
    """平面上的多邊形。op 是填色的不透明度，重疊的部分因此看得出來。"""

    def __init__(self, plane, pts, style, op, dash, sw, edge):
        self.plane, self.sw, self.edge = plane, sw, edge
        self.p = plane.fills.path('M0 0', join='round', dash=dash, fill_opacity=op)
        self.at(pts)
        self.style(style)

    def at(self, pts):
        q = [self.plane.at(*p) for p in pts]
        self.pts = pts
        self.p.set(d='M' + ' L'.join(f'{num(x)} {num(y)}' for x, y in q) + ' Z')
        return self

    def style(self, name):
        fill, stroke, _, sw = STYLES[name]
        self.p.set(fill=fill, stroke=stroke if self.edge else 'none', sw=self.sw if self.sw is not None else sw)
        self.st = name
        return self

    def hide(self):
        self.p.hide()
        return self

    def show(self, op=1):
        self.p.show(op)
        return self


class Turn:
    """以 c 為中心，由 a 的方向轉到 b 的方向的弧形箭頭，走較小的一側。r 是畫布上的半徑。"""

    def __init__(self, plane, c, a, b, r, style):
        self.plane, self.r = plane, r
        self.p = plane.lines.path('M0 0', cap='round', join='round')
        self.at(c, a, b)
        self.style(style)

    def at(self, c, a, b):
        (cx, cy), (ax, ay), (bx, by) = (self.plane.at(*q) for q in (c, a, b))
        t0, t1 = math.atan2(ay - cy, ax - cx), math.atan2(by - cy, bx - cx)
        d = (t1 - t0 + math.pi) % (2 * math.pi) - math.pi
        gap = 4 / self.r if abs(d) > 12 / self.r else 0  # 兩端離方向線一點距離，箭頭才看得清楚
        t0, d = t0 + math.copysign(gap, d), d - 2 * math.copysign(gap, d)
        q = [(cx + self.r * math.cos(t0 + d * k / 16), cy + self.r * math.sin(t0 + d * k / 16)) for k in range(17)]
        ang = t0 + d + math.copysign(math.pi / 2 - min(4 / self.r, 0.3), d)
        (x, y), head = q[-1], min(8, abs(d) * self.r * 0.6)
        h = [(x - head * math.cos(ang + t), y - head * math.sin(ang + t)) for t in (0.5, -0.5)]
        self.p.set(d='M' + ' L'.join(f'{num(u)} {num(v)}' for u, v in q)
                     + f' M{num(h[0][0])} {num(h[0][1])} L{num(x)} {num(y)} L{num(h[1][0])} {num(h[1][1])}')
        return self

    def style(self, name):
        color, sw = EDGES[name]
        self.p.set(stroke=color, sw=min(sw, 2.6))
        self.st = name
        return self

    def hide(self):
        self.p.hide()
        return self

    def show(self, op=1):
        self.p.show(op)
        return self


class Plane:
    """座標平面：x 從 x0 到 x1、y 從 y0 到 y1（往上為正）。(x, y) 是繪圖區左上角在畫布上的位置，
    unit 是一單位的長度，uy 另外指定 y 方向。at(a, b) 把座標換成畫布上的位置。
    元素分成三層，由下而上是面、線、點，與建立的先後無關。

        p = s.plane(40, 20, 0, 6, 0, 5, unit=44)
        p.dot((2, 3), 'A', side='ne')      點與標籤；.at((4, 1)) 移動、.style('on') 換色、.text('B') 換標籤
        p.seg((1, 1), (5, 3), 'ink')       線段，樣式同圖的邊；.at(a, b) 移動；p.vec(…) 是有箭頭的向量
        p.line((1, 1), (5, 3), 'dim')      通過兩點的直線，延伸到邊界；p.line(k=-2, b=10) 是 y = -2x + 10
        p.poly([(1, 1), (4, 2), (3, 5)])   多邊形；.at([…]) 變形（頂點數要相同）、.style(name)；edge=False 不畫外框
        p.turn((0, 0), (4, 2), (3, 5))     以第一點為中心，由第二點的方向轉到第三點的弧形箭頭；.at(c, a, b) 移動
        p.rect(1, 3, 4, 5, 'soft', '文字')  矩形，回傳 Cell
        p.vline(3)、p.hline(2)             貫穿繪圖區的掃描線；.at(5) 移動
        p.label((2, 3), '文字', side='n')  說明文字

    step 是格線的間隔，ticks 是要標刻度的間隔（0 代表不標），axes=False 不畫座標軸。
    origin='O' 時，左下角的兩個 0 換成這個名稱（用在 x0 = y0 = 0 的圖）。"""

    def __init__(self, parent, x, y, x0, x1, y0, y1, unit=40, uy=None, step=1, ticks=1, axes=True, names=('x', 'y'), fs=12, origin=''):
        self.parent, self.x, self.y, self.ux, self.uy = parent, x, y, unit, uy or unit
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
        self.w, self.h = (x1 - x0) * self.ux, (y1 - y0) * self.uy
        g = self.base = parent.g(0, 0)
        for v in range(math.ceil(x0), math.floor(x1) + 1, step):
            g.line(self.at(v, 0)[0], y, self.at(v, 0)[0], y + self.h, stroke=C.PAPER3, sw=1)
        for v in range(math.ceil(y0), math.floor(y1) + 1, step):
            g.line(x, self.at(0, v)[1], x + self.w, self.at(0, v)[1], stroke=C.PAPER3, sw=1)
        ox, oy = (0 if x0 <= 0 <= x1 else x0), (0 if y0 <= 0 <= y1 else y0)
        if axes:
            g.line(self.at(ox, 0)[0], y - 8, self.at(ox, 0)[0], y + self.h, stroke=C.LINE2, sw=1.6)
            g.line(x, self.at(0, oy)[1], x + self.w + 8, self.at(0, oy)[1], stroke=C.LINE2, sw=1.6)
            if names[0]:
                g.mono(x + self.w + 16, self.at(0, oy)[1], names[0], fs=fs + 1, fill=C.MUTED)
            if names[1]:
                g.mono(self.at(ox, 0)[0], y - 17, names[1], fs=fs + 1, fill=C.MUTED)
        if ticks:
            for v in range(math.ceil(x0), math.floor(x1) + 1, ticks):
                if v or not origin:
                    g.mono(self.at(v, 0)[0], y + self.h + 13, v, fs=fs, fill=C.MUTED)
            for v in range(math.ceil(y0), math.floor(y1) + 1, ticks):
                if v or not origin:
                    g.mono(x - 9, self.at(0, v)[1], v, fs=fs, fill=C.MUTED, anchor='end')
        if origin:
            g.mono(x - 11, y + self.h + 12, origin, fs=fs + 2, fill=C.INK3, fw=700)
        self.fills, self.lines, self.dots = parent.g(0, 0), parent.g(0, 0), parent.g(0, 0)

    def at(self, a, b):
        return self.x + (a - self.x0) * self.ux, self.y + (self.y1 - b) * self.uy

    def clip(self, a, b):
        """通過 a、b 的直線落在繪圖區內的兩端。"""
        (px, py), (qx, qy) = a, b
        dx, dy, lo, hi = qx - px, qy - py, -math.inf, math.inf
        for d, p, l, r in ((dx, px, self.x0, self.x1), (dy, py, self.y0, self.y1)):
            if d:
                t = sorted(((l - p) / d, (r - p) / d))
                lo, hi = max(lo, t[0]), min(hi, t[1])
        return (px + dx * lo, py + dy * lo), (px + dx * hi, py + dy * hi)

    def dot(self, pt, text='', side='ne', style='ink', r=5, fs=14, mono=True):
        return Dot(self, pt, text, side, style, r, fs, mono)

    def seg(self, a, b, style='ink', head=0, dash=None, sw=None, op=None):
        return Seg(self, a, b, style, head, dash, sw, False, op)

    def vec(self, a, b, style='on', head=9, **kw):
        return self.seg(a, b, style, head=head, **kw)

    def line(self, a=None, b=None, style='idle', k=None, dash=None, sw=None, op=None):
        if k is not None:
            a, b = (0, b), (1, k + b)
        return Seg(self, a, b, style, 0, dash, sw, True, op)

    def poly(self, pts, style='soft', op=0.8, dash=None, sw=None, edge=True):
        return Poly(self, pts, style, op, dash, sw, edge)

    def turn(self, c, a, b, r=26, style='warm'):
        return Turn(self, c, a, b, r, style)

    def rect(self, x1, y1, x2, y2, style='soft', text='', fs=None, rx=0):
        (a, b), (c, d) = self.at(x1, y2), self.at(x2, y1)
        return Cell(self.fills, a, b, c - a, d - b, text, style, fs, rx)

    def _rule(self, v, vertical, style, dash, over):
        color, sw = EDGES[style]
        x, y = self.at(v, v)
        a = (x, self.y - over, x, self.y + self.h + over) if vertical else (self.x - over, y, self.x + self.w + over, y)
        n = self.lines.line(*a, stroke=color, sw=min(sw, 2.4), dash=dash)

        def at(v):
            x, y = self.at(v, v)
            return n.set(x1=x, x2=x) if vertical else n.set(y1=y, y2=y)

        n.at = at
        return n

    def vline(self, v, style='warm', dash=None, over=0):
        return self._rule(v, True, style, dash, over)

    def hline(self, v, style='warm', dash=None, over=0):
        return self._rule(v, False, style, dash, over)

    def label(self, pt, text, side='n', fs=13, color=C.INK3, mono=False, d=8, fw=500):
        dx, dy, anchor = SIDES[side]
        x, y = self.at(*pt)
        return self.dots.label(x + dx * d, y + dy * (d + fs * 0.42), text, fs=fs, fill=color, anchor=anchor, mono=mono, fw=fw)


def path_points(d, tight=False):
    """path 經過的點，用來估計範圍。曲線取控制點，tight=True 時改取曲線上的點。"""
    x = y = 0
    pts = []
    for cmd, args in re.findall(r'([MLHVQCAZmlhvqcaz])([^MLHVQCAZmlhvqcaz]*)', d):
        n = [float(v) for v in re.findall(r'-?\d+(?:\.\d+)?', args)]
        rel, c = cmd.islower(), cmd.upper()
        size = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'Q': 4, 'C': 6, 'A': 7, 'Z': 0}[c]
        for i in range(0, len(n), size or 1):
            a = n[i:i + size]
            ox, oy = (x, y) if rel else (0, 0)
            if c == 'H':
                x = ox + a[0]
            elif c == 'V':
                y = oy + a[0]
            elif c == 'A':
                x, y = ox + a[5], oy + a[6]
            elif tight and size in (4, 6):
                p = [(x, y)] + [(ox + a[j], oy + a[j + 1]) for j in range(0, size, 2)]
                for t in (k / 12 for k in range(1, 12)):
                    q = p
                    while len(q) > 1:
                        q = [tuple(u + (v - u) * t for u, v in zip(*ab)) for ab in zip(q, q[1:])]
                    pts += q
                x, y = p[-1]
            else:
                pts += [(ox + a[j], oy + a[j + 1]) for j in range(0, size, 2)]
                x, y = ox + a[-2], oy + a[-1]
            pts.append((x, y))
    return pts


class Scene(Node):
    """一張圖。label 是給螢幕閱讀器的描述。畫布大小自動貼合內容（含動畫經過的所有位置），
    寬度至少 minw，讓各張圖的文字大小一致。"""

    def __init__(self, label, minw=500):
        self.nodes = []
        self.minw, self.aria = minw, label
        self.snaps, self.caps, self.ends = [], [], []
        self._ms = []
        Node.__init__(self, self, 'svg', {})
        self.nodes.clear()

    def _snap(self, ms):
        self.snaps.append({id(n): n.state() for n in self.nodes})
        self._ms.append(ms)

    def phase(self, ms=None):
        """同一步裡的中間畫面。"""
        if not self.caps:
            raise ValueError('第一步之前不能有 phase()')
        self._snap(ms)

    def step(self, cap, ms=None):
        self._snap(ms)
        self.caps.append(cap)
        self.ends.append(len(self.snaps) - 1)

    @property
    def animated(self):
        return bool(self.caps)

    def _box(self, snaps):
        """所有畫面中看得到的內容的範圍。"""
        xs, ys = [], []

        def walk(n, st, ox, oy, k):
            a = st[id(n)]
            if a.get('opacity') == '0':
                return
            if 'transform' in a:
                m = re.match(r'translate\((.+?),(.+?)\)(?: scale\((.+?)\))?', a['transform'])
                ox, oy = ox + float(m.group(1)) * k, oy + float(m.group(2)) * k
                k *= float(m.group(3) or 1)
            f = lambda name: float(a.get(name, 0))
            pts = []
            if n.tag == 'rect':
                pts = [(f('x'), f('y')), (f('x') + f('width'), f('y') + f('height'))]
            elif n.tag == 'circle':
                pts = [(f('cx') - f('r'), f('cy') - f('r')), (f('cx') + f('r'), f('cy') + f('r'))]
            elif n.tag == 'line':
                pts = [(f('x1'), f('y1')), (f('x2'), f('y2'))]
            elif n.tag == 'path':
                pts = path_points(a['d'], n.tight)
            elif n.tag == 'text' and a.get('#'):
                fs = f('font-size')
                w = tw(a['#'], fs)
                left = f('x') - {'middle': w / 2, 'end': w}.get(a.get('text-anchor'), 0)
                pts = [(left, f('y') - fs * 0.9), (left + w, f('y') + fs * 0.28)]
            for x, y in pts:
                xs.append(ox + x * k)
                ys.append(oy + y * k)
            for c in n.kids:
                walk(c, st, ox, oy, k)

        for st in snaps:
            for c in self.kids:
                walk(c, st, 0, 0, 1)
        x0, x1, y0, y1 = min(xs) - 12, max(xs) + 12, min(ys) - 10, max(ys) + 10
        if x1 - x0 < self.minw:
            m = (x0 + x1) / 2
            x0, x1 = m - self.minw / 2, m + self.minw / 2
        return math.floor(x0), math.floor(y0), math.ceil(x1 - math.floor(x0)), math.ceil(y1 - math.floor(y0))

    def _svg(self, st, keys):
        x, y, w, h = self.box
        if w > 744:
            print(f'  ! 圖太寬（{w}）：{self.aria[:30]}')
        body = ''.join(k.markup(st, keys) for k in self.kids)
        return (f'<svg class="cv" style="--w:{w}" viewBox="{x} {y} {w} {h}" xmlns="http://www.w3.org/2000/svg" '
                f'role="img" aria-label="{html.escape(self.aria)}">{body}</svg>')

    def _fill(self):
        """後來才建立的元素，在它出現之前的畫面裡視為透明。"""
        for st in self.snaps:
            for n in self.nodes:
                if id(n) not in st:
                    first = next(x[id(n)] for x in self.snaps if id(n) in x)
                    st[id(n)] = {**first, 'opacity': '0'}
        for st in self.snaps:
            for n in self.nodes:
                if 'opacity' not in st[id(n)] and any('opacity' in x[id(n)] for x in self.snaps):
                    st[id(n)]['opacity'] = '1'
        self.box = self._box(self.snaps)

    def static(self):
        """靜態圖的 SVG。"""
        st = {id(n): n.state() for n in self.nodes}
        self.box = self._box([st])
        return self._svg(st, {})

    def frames(self):
        """每一步結束時的畫面，用來檢查。"""
        self._fill()
        return [self._svg(self.snaps[i], {}) for i in self.ends]

    def data(self):
        """動畫資料：第一個畫面的 SVG、每一步的說明、每一步依序改變的屬性。"""
        self._fill()
        keys = {}
        for n in self.nodes:
            if any(st[id(n)] != self.snaps[0][id(n)] for st in self.snaps):
                keys[id(n)] = len(keys)
        steps, prev, i = [], self.snaps[0], 0
        for e in self.ends:
            phases = []
            while i <= e:
                cur, d = self.snaps[i], {}
                for n in self.nodes:
                    a, b = prev[id(n)], cur[id(n)]
                    if a != b:
                        diff = {k: v for k, v in b.items() if a.get(k) != v}
                        gone = [k for k in a if k not in b]
                        if gone:
                            raise ValueError(f'屬性不能中途消失：{gone}')
                        late = [k for k in b if k != '#' and k not in self.snaps[0][id(n)]]
                        if late:
                            raise ValueError(f'播放器無法處理中途才出現的屬性，請在建立元素時就給初始值：{late}（{b.get("#", n.tag)}）')
                        d[str(keys[id(n)])] = diff
                if self._ms[i]:
                    d['~'] = self._ms[i]
                if d and (len(d) > 1 or '~' not in d):
                    phases.append(d)
                prev = cur
                i += 1
            steps.append(phases)
        return {'svg': self._svg(self.snaps[0], keys), 'caps': self.caps, 'steps': steps}


# ───────────── 圖表 ─────────────
def log_bars(rows, label='', x0=250, x1=640, lo=0, hi=None, limit=None, rowh=46, top=34):
    """對數刻度的橫條圖。rows 是 (名稱, 數值, 顯示文字, 樣式) 的清單，limit 是 (數值, 文字)。"""
    s = Scene(label)
    hi = hi or math.ceil(max(math.log10(r[1]) for r in rows))
    X = lambda v: x0 + (math.log10(v) - lo) / (hi - lo) * (x1 - x0)
    bottom = top + rowh * len(rows)
    for e in range(lo, hi + 1, 2 if hi - lo > 6 else 1):
        x = x0 + (e - lo) / (hi - lo) * (x1 - x0)
        s.line(x, top - 6, x, bottom, stroke=C.PAPER3, sw=1)
        s.mono(x, bottom + 14, f'10{sup(e)}', fs=12, fill=C.MUTED)
    if limit:
        x = X(limit[0])
        s.line(x, top - 6, x, bottom, stroke=C.R, sw=1.6, dash='5 4')
        s.label(x, top - 18, limit[1], fs=13, fill=C.R, fw=500)
    for i, (name, v, txt, style) in enumerate(rows):
        y = top + i * rowh + 8
        fill, stroke, _, sw = STYLES[style]
        s.label(x0 - 14, y + 14, name, fs=14, anchor='end')
        s.rect(x0, y, max(2, X(v) - x0), 28, fill=fill, stroke=stroke, sw=sw, rx=5)
        s.mono(X(v) + 10, y + 14, txt, fs=14, anchor='start', fw=600)
    return s


SUP = str.maketrans('0123456789-+n()', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺ⁿ⁽⁾')
SUB = str.maketrans('0123456789+-', '₀₁₂₃₄₅₆₇₈₉₊₋')


def sup(v):
    return str(v).translate(SUP)


def sub(v):
    return str(v).translate(SUB)


__all__ = ['Scene', 'C', 'STYLES', 'Cell', 'Node', 'Arr', 'Arc', 'Ops', 'Axis', 'Bar', 'Bars', 'Tray', 'Queue', 'Table', 'Edge', 'EDGES', 'Graph', 'W', 'num', 'tw', 'sup', 'sub', 'log_bars', 'arrow_d', 'rooted', 'tree_pos', 'dfs_low', 'Dsu', 'hull',
           'Block', 'SegTree', 'Fenwick', 'Trie', 'Strings', 'DARK', 'math']
