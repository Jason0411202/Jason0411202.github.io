from collections import defaultdict

from viz import *

NN, MM = 4, 7

# 一種具體的鋪法：(列, 行, 方向)，H 是往右橫放、V 是往下直放
TILING = [(0, 0, 'H'), (1, 0, 'V'), (3, 0, 'H'), (1, 1, 'H'), (2, 1, 'H'), (0, 2, 'H'), (3, 2, 'H'), (1, 3, 'V'),
          (0, 4, 'V'), (2, 4, 'H'), (3, 4, 'H'), (0, 5, 'H'), (1, 5, 'H'), (2, 6, 'V')]
START = {(i, j): k for i, j, k in TILING}


def _dp(n, m):
    """與 AC 程式相同的逐格轉移，回傳每處理一格之後的 dp。"""
    dp = [0] * (1 << n)
    dp[0] = 1
    hist = [dp]
    for j in range(m):
        for i in range(n):
            ndp = [0] * (1 << n)
            for mask, ways in enumerate(dp):
                if ways:
                    for nxt, _ in _moves(n, m, i, j, mask):
                        ndp[nxt] += ways
            dp = ndp
            hist.append(dp)
    return hist


def _moves(n, m, i, j, mask):
    """目前這格的所有轉移：(新的 mask, 'C' 已覆蓋、'H' 橫放、'V' 直放)。"""
    if mask >> i & 1:
        return [(mask ^ 1 << i, 'C')]
    out = []
    if j + 1 < m:
        out.append((mask | 1 << i, 'H'))
    if i + 1 < n and not mask >> (i + 1) & 1:
        out.append((mask | 1 << (i + 1), 'V'))
    return out


def _partials(n, m, cells):
    """處理 cells 格之後的全部部分鋪法，依 mask 分組。"""
    cur = [(0, ())]
    for k in range(cells):
        j, i = divmod(k, n)
        cur = [(nxt, d + ((i, j, w),) if w != 'C' else d) for mask, d in cur for nxt, w in _moves(n, m, i, j, mask)]
    g = defaultdict(list)
    for mask, d in cur:
        g[mask].append(d)
    return g


HIST = _dp(NN, MM)
SUMS = [HIST[NN * (j + 1)][0] for j in range(MM)]
assert SUMS[-1] == 781 and SUMS == [len(_partials(NN, j + 1, NN * (j + 1))[0]) for j in range(MM)] == [1, 5, 11, 36, 95, 281, 781]


def _domino(g, x, y, sz, i, j, kind, style, pad=5, sw=2):
    fill, stroke, _, _ = STYLES[style]
    w, h = (2, 1) if kind == 'H' else (1, 2)
    return g.rect(x + j * sz + pad, y + i * sz + pad, w * sz - 2 * pad, h * sz - 2 * pad, fill=fill, stroke=stroke, sw=sw, rx=min(10, sz * 0.2))


def _outline(x, y, sz, xs, ext=8):
    """輪廓線：第 r 列的交界在第 xs[r] 行的左緣。每一格的指令數固定，移動時可以平順內插。"""
    d = f'M{num(x + xs[0] * sz)} {num(y - ext)}'
    for r, c in enumerate(xs):
        if r:
            d += f' H{num(x + c * sz)}'
        d += f' V{num(y + (r + 1) * sz + (ext if r == len(xs) - 1 else 0))}'
    return d


class _Tok:
    """寫著 0 或 1 的圓圈，停在某一列第一個還沒處理的格子上。"""

    def __init__(self, g, x, y, sz, r, c, v, rad=None):
        self.x0, self.y0, self.sz = x, y, sz
        rad = rad or sz * 0.27
        self.g = g.g(x + (c + 0.5) * sz, y + (r + 0.5) * sz)
        self.r, self.c = r, c
        self.b = self.g.circle(0, 0, rad, fill=C.WHITE, stroke=C.INK3, sw=1.8)
        self.t = self.g.mono(0, 0, v, fs=round(rad * 1.32), fw=700)
        self.value(v)

    def value(self, v):
        self.v = v
        self.b.set(fill=C.T if v else C.WHITE, stroke=C.T if v else C.INK3)
        self.t.set(text=v, fill=C.WHITE if v else C.INK)
        return self

    def to(self, c):
        self.c = c
        self.g.move(self.x0 + (c + 0.5) * self.sz, self.y0 + (self.r + 0.5) * self.sz)
        return self


def choice():
    """處理順序，以及為什麼一格只有往右與往下兩種放法。"""
    n, m, sz = 4, 5, 52
    cur = (1, 2)
    s = Scene('依照行由左到右、同一行由上到下編號的方格表，處理到第 10 格時，左邊與上面的格子都已經處理過，骨牌只能往右橫放或往下直放')
    for j in range(m):
        s.label((j + 0.5) * sz, -14, f'第 {j} 行', fs=13, fill=C.MUTED)
    for i in range(n):
        s.label(-10, (i + 0.5) * sz, f'第 {i} 列', fs=13, fill=C.MUTED, anchor='end')
    k0 = cur[1] * n + cur[0]
    for j in range(m):
        for i in range(n):
            k = j * n + i
            done, now = k < k0, k == k0
            s.rect(j * sz, i * sz, sz, sz, fill=C.PAPER3 if done else C.VL if now else C.WHITE, stroke=C.LINE2, sw=1.2)
            s.mono((j + 0.5) * sz, (i + 0.5) * sz, k + 1, fs=18, fill=C.MUTED if done else C.V if now else C.INK, fw=700 if now else 500)
    i, j = cur
    s.rect(j * sz + 4, i * sz + 4, 2 * sz - 8, sz - 8, fill='none', stroke=C.T, sw=3, rx=12)
    s.rect(j * sz + 8.5, i * sz + 8.5, sz - 17, 2 * sz - 17, fill='none', stroke=C.O, sw=3, rx=10)
    s.mark(j * sz, (i + 0.5) * sz, False, 9)
    s.mark((j + 0.5) * sz, i * sz, False, 9)
    x = m * sz + 34
    rows = [('rect', C.PAPER3, C.LINE2, '已經處理過，一定已被蓋住'), ('rect', C.VL, C.LINE2, '目前這格'), ('rect', C.WHITE, C.LINE2, '還沒處理'),
            ('line', 'none', C.T, '往右橫放'), ('line', 'none', C.O, '往下直放'), ('mark', None, None, '往左、往上都被蓋住，不能放')]
    s.label(x, 2, '數字是處理的順序', fs=15, anchor='start', fw=600)
    for q, (kind, fill, stroke, txt) in enumerate(rows):
        y = 36 + q * 32
        if kind == 'mark':
            s.mark(x + 10, y, False, 9)
        else:
            s.rect(x, y - 10, 20, 20, fill=fill, stroke=stroke, sw=3 if kind == 'line' else 1.4, rx=5)
        s.label(x + 32, y, txt, fs=15, anchor='start')
    return s


def scan():
    """在範例的方格表上，用一種具體的鋪法示範逐格處理、輪廓線與 mask。"""
    n, m, sz = NN, MM, 52
    s = Scene('4 列 7 行的方格表逐格放下 14 張骨牌：輪廓線每處理一格就往右移一格，每一列第一個還沒處理的格子以 0 或 1 記錄是否已被蓋住，最後輪廓線走出右側，四個位元都是 0')
    x0, y0 = 0, 0
    for j in range(m):
        s.label((j + 0.5) * sz, -24, f'第 {j} 行', fs=13, fill=C.MUTED)
    for i in range(n):
        s.label(-14, (i + 0.5) * sz, f'第 {i} 列', fs=13, fill=C.MUTED, anchor='end')
    cell = {(i, j): s.rect(j * sz, i * sz, sz, sz, fill=C.WHITE, stroke=C.LINE, sw=1.2) for j in range(m) for i in range(n)}
    outside = [s.rect(m * sz, i * sz, sz, sz, fill='none', stroke=C.LINE2, sw=1.2, dash='5 4', op=0) for i in range(n)]
    out_t = s.label((m + 0.5) * sz, -24, '方格外', fs=13, fill=C.MUTED, op=0)
    dom, over = s.g(0, 0), s.g(0, 0)
    focus = over.rect(0, 0, sz - 4, sz - 4, fill='none', stroke=C.V, sw=4, rx=6, op=0)
    xs = [0] * n
    line = over.path(_outline(x0, y0, sz, xs), stroke=C.INK, sw=5, join='round', cap='round')
    tok = [_Tok(over, x0, y0, sz, i, 0, 0) for i in range(n)]
    bx = (m + 1) * sz + 34
    s.mono(bx + 22, -24, 'mask', fs=17, fw=700)
    box = [s.cell(bx, i * sz + 4, 44, 44, 0, 'plain', 20, 6) for i in range(n)]
    for i in range(n):
        s.label(bx + 54, (i + 0.5) * sz, f'第 {i} 列', fs=13, fill=C.MUTED, anchor='start')
    ly = n * sz + 34
    s.rect(0, ly - 8, 16, 16, fill='none', stroke=C.V, sw=3, rx=4)
    s.label(24, ly, '目前這格', fs=14, fill=C.INK3, anchor='start')
    s.legend(24 + tw('目前這格', 14) + 24, ly, [('warm', '剛放下的骨牌'), ('teal', '先前放下的骨牌')], fs=14)
    bits = [0] * n
    covered = set()
    old, marks = [], []

    def look(i, j):
        """開始處理一格：清掉上一格的強調。"""
        for d in old:
            d.set(fill=C.TL, stroke=C.T)
        old.clear()
        for k in marks:
            k.hide()
        marks.clear()
        for b, v in zip(box, bits):
            b.style('teal' if v else 'plain')
        focus.set(x=j * sz + 2, y=i * sz + 2).show()

    def put(i, j):
        """放下這一格的骨牌（若有），更新下面一格的位元。"""
        kind = START.get((i, j))
        assert (kind is None) == ((i, j) in covered) == bool(bits[i])
        if kind is None:
            return
        mask = sum(b << k for k, b in enumerate(bits))
        assert kind in [w for _, w in _moves(n, m, i, j, mask)]
        covered.update({(i, j), (i, j + 1) if kind == 'H' else (i + 1, j)})
        d = _domino(dom, x0, y0, sz, i, j, kind, 'warm', sw=2.4)
        old.append(d)
        if kind == 'V':
            bits[i + 1] = 1
            tok[i + 1].value(1)
            show_bit(i + 1, 1)

    def show_bit(i, v):
        """更新 mask 的一個位元，並以紫框標出這一步改變的位置。"""
        box[i].text(v).style('teal' if v else 'plain')
        box[i].r.set(stroke=C.V, sw=3)

    def wait(i):
        """骨牌已放下，但輪廓線還沒移動：這一列的位元尚待更新。"""
        tok[i].g.hide()
        box[i].text('?').style('on')

    def go(i, j):
        """輪廓線在第 i 列往右移一格，圓圈改看右邊的格子。"""
        xs[i] = j + 1
        line.set(d=_outline(x0, y0, sz, xs))
        cell[i, j].set(fill=C.PAPER3)
        v = int((i, j + 1) in covered)
        bits[i] = v
        tok[i].to(j + 1).value(v).g.show()
        show_bit(i, v)
        assert v == int(START.get((i, j)) == 'H')
        assert all(b == int((r, c) in covered) for r, (b, c) in enumerate(zip(bits, xs)))

    s.step('粗線是輪廓線，左邊是處理過的格子，右邊還沒處理。每一列有一個圓圈，停在第一個還沒處理的格子：0 是還沒被蓋住，1 是已被蓋住。右側的 mask 就是這四個數字。')
    look(0, 0)
    s.phase(900)
    put(0, 0)
    wait(0)
    s.step('處理第 0 列第 0 行（紫框）。圓圈是 0，這一格還沒被蓋住，必須放一張骨牌。這裡先示範橫放，右邊一格也一起被蓋住。')
    go(0, 0)
    s.step('這一格處理完了，輪廓線在第 0 列往右移一格，圓圈也移到右邊的格子。這個格子已經被同一張骨牌蓋住，所以第 0 列的位元是 1。')
    look(1, 0)
    s.phase(900)
    put(1, 0)
    wait(1)
    s.step('處理第 1 列第 0 行，圓圈是 0。這次示範直放，下面一格也一起被蓋住，所以第 2 列的圓圈由 0 變成 1。')
    go(1, 0)
    s.step('輪廓線在第 1 列往右移一格。圓圈移到的格子還沒被任何骨牌蓋住，所以第 1 列的位元是 0。')
    look(2, 0)
    s.phase(1000)
    put(2, 0)
    go(2, 0)
    s.step('處理第 2 列第 0 行。圓圈是 1，這一格已經被上面的骨牌蓋住，不放骨牌，輪廓線直接往右移。右邊的格子還沒被蓋住，位元變成 0。')
    look(3, 0)
    marks.append(over.mark(0.5 * sz, 4 * sz, False, 9))
    s.phase(1000)
    put(3, 0)
    wait(3)
    s.phase(700)
    go(3, 0)
    s.step('處理第 3 列第 0 行。圓圈是 0，但下面已經沒有格子，不能直放，只能橫放。輪廓線移過去之後，右邊的格子已被蓋住，位元是 1。')
    assert bits == [1, 0, 0, 1]
    look(0, 1)
    s.phase(1000)
    put(0, 1)
    go(0, 1)
    s.step('第 0 行處理完，接著從上往下處理第 1 行。第 0 列的圓圈是 1，已經被左邊伸過來的骨牌蓋住，不放骨牌，位元變成 0。')
    look(1, 1)
    s.phase(900)
    put(1, 1)
    wait(1)
    s.phase(700)
    go(1, 1)
    s.step('第 1 列的圓圈是 0，右邊與下面都是空的，橫放、直放都可以。這裡選擇橫放，位元變成 1。')
    look(2, 1)
    marks.append(over.mark(1.5 * sz, 3 * sz, False, 9))
    s.phase(1100)
    assert bits[3] == 1
    put(2, 1)
    wait(2)
    s.phase(700)
    go(2, 1)
    s.step('第 2 列的圓圈是 0，但下面一格的圓圈是 1，已經被蓋住，不能直放，只能橫放，位元變成 1。')
    look(3, 1)
    s.phase(900)
    put(3, 1)
    go(3, 1)
    assert bits == [0, 1, 1, 0]
    s.step('第 3 列的圓圈是 1，不放骨牌，位元變成 0。第 1 行也處理完了，輪廓線又成為一條直線，突出的是第 1、2 列的骨牌。')

    def column(j, ms=420):
        for i in range(n):
            look(i, j)
            put(i, j)
            go(i, j)
            if i < n - 1:
                s.phase(ms)

    column(2)
    assert bits == [1, 0, 0, 1]
    s.step('第 2 行用同樣的規則由上往下處理。處理完時，第 0、3 列的骨牌突出到輪廓線右邊，這兩列的位元是 1。')
    column(3)
    assert bits == [0, 0, 0, 0]
    s.step('第 3 行處理完時，四個位元都是 0。沒有任何骨牌突出到輪廓線右邊，代表前 4 行剛好鋪滿。')
    column(4, 300)
    s.phase(300)
    column(5, 300)
    assert bits == [1, 1, 0, 0]
    s.step('繼續處理第 4、5 行。處理完時，第 0、1 列的骨牌突出到最後一行。')
    for o in outside:
        o.show()
    out_t.show()
    for i in range(2):
        look(i, 6)
        put(i, 6)
        go(i, 6)
        s.phase(400)
    look(2, 6)
    marks.append(over.mark(7 * sz, 2.5 * sz, False, 9))
    s.phase(1000)
    put(2, 6)
    wait(2)
    s.step('最後一行的第 0、1 列已經被蓋住，不放骨牌。第 2 列的圓圈是 0，右邊已經在方格外，不能橫放，只能直放。')
    go(2, 6)
    s.phase(500)
    look(3, 6)
    put(3, 6)
    go(3, 6)
    assert bits == [0, 0, 0, 0] and covered == {(i, j) for i in range(n) for j in range(m)}
    s.phase(700)
    look(3, 6)
    focus.hide()
    for d in dom.kids:
        d.set(fill=C.GL, stroke=C.G)
    s.step('全部處理完，輪廓線走出方格表的右側，圓圈都在方格外。四個位元都是 0，沒有骨牌突出，這就是一種完整的鋪法。')
    return s


def same():
    """突出的格子相同，剩下的區域就相同，所以只需要記錄鋪法數。"""
    n, sz, cells, m = 4, 36, 6, 4
    mask = 0b1100
    group = _partials(NN, MM, cells)[mask]
    assert len(group) == HIST[cells][mask] == 3
    s = Scene('處理完 6 格之後的三種不同鋪法，第 2、3 列都有骨牌突出，第 0、1 列都沒有；輪廓線右邊剩下的白色區域完全相同，所以合併成同一個狀態，鋪法數是 3')
    xs = [2, 2, 1, 1]
    for q, tiles in enumerate(group):
        x = q * (m * sz + 64)
        for j in range(m):
            for i in range(n):
                s.rect(x + j * sz, i * sz, sz, sz, fill=C.PAPER3 if j < xs[i] else C.WHITE, stroke=C.LINE, sw=1.1)
        for i, j, k in tiles:
            _domino(s, x, 0, sz, i, j, k, 'teal', pad=4)
        s.path(_outline(x, 0, sz, xs), stroke=C.INK, sw=4, join='round', cap='round')
        for i in range(n):
            _Tok(s, x, 0, sz, i, xs[i], mask >> i & 1)
        s.label(x + m * sz / 2, -26, f'第 {q + 1} 種', fs=15, fill=C.MUTED)
    w = 3 * m * sz + 2 * 64
    s.brace(0, w, n * sz + 22, '圓圈相同，剩下的白色區域也相同，後面能接的鋪法完全一樣', fs=16, color=C.INK3, fw=600)
    s.label(w / 2, n * sz + 74, f'合併成同一個狀態，只記錄鋪法數：dp[mask] = {len(group)}', fs=16, fill=C.V, fw=700)
    return s


def _mini(s, x, y, sz, rows, cols, xs, bits, sw=4, outside=False):
    """小方格表：xs[r] 是第 r 列第一個還沒處理的行，bits 是各列的圓圈。outside=True 時右邊多畫一行方格外的虛線格。"""
    for r in range(rows):
        for c in range(cols):
            s.rect(x + c * sz, y + r * sz, sz, sz, fill=C.PAPER3 if c < xs[r] else C.WHITE, stroke=C.LINE, sw=1.1)
        if outside:
            s.rect(x + cols * sz, y + r * sz, sz, sz, fill='none', stroke=C.LINE2, sw=1.1, dash='5 4')
    mid = s.g(0, 0)
    s.path(_outline(x, y, sz, xs, ext=7), stroke=C.INK, sw=sw, join='round', cap='round')
    toks = [_Tok(s, x, y, sz, r, xs[r], b) for r, b in enumerate(bits)]
    return mid, toks


def cases():
    """三種轉移：處理前與處理後的輪廓線與位元。"""
    s = Scene('處理第 i 列第 j 行的三種轉移，各畫出處理前與處理後：圓圈是 1 時不放骨牌，位元變成 0；圓圈是 0 時可以橫放，位元變成 1；也可以直放，下一列的位元變成 1')
    sz, dy = 46, 148
    x1, x2, xt = 76, 76 + 3 * 46 + 66, 76 + 6 * 46 + 66 + 34
    s.label(x1 + 1.5 * sz, -50, '處理前', fs=16, fw=700)
    s.label(x2 + 1.5 * sz, -50, '處理後', fs=16, fw=700)
    data = [
        # 處理前第 i、i + 1 列的位元，轉移的種類，說明
        ((1, 0), 'C', '圓圈是 1：不放骨牌', ['右邊的格子還沒被蓋住', '第 i 列的位元 1 → 0']),
        ((0, 0), 'H', '圓圈是 0：橫放', ['右邊的格子一起被蓋住', '第 i 列的位元 0 → 1', '條件：右邊還有一行']),
        ((0, 0), 'V', '圓圈是 0：直放', ['下面的格子一起被蓋住', '第 i+1 列的位元 0 → 1', '第 i 列的位元維持 0', '條件：下面還有一列，且圓圈是 0']),
    ]
    for q, (bits, kind, title, lines) in enumerate(data):
        y = q * dy
        for xx in (x1, x2):
            for c, tx in enumerate(('j-1', 'j', 'j+1')):
                s.mono(xx + (c + 0.5) * sz, y - 20, tx, fs=14, fill=C.MUTED)
        for r, tx in enumerate(('第 i 列', '第 i+1 列')):
            s.label(x1 - 12, y + (r + 0.5) * sz, tx, fs=13, fill=C.MUTED, anchor='end')
        mask = bits[0] | bits[1] << 1
        nxt = dict((w, k) for k, w in _moves(2, 3, 0, 1, mask))[kind]
        after = (nxt & 1, nxt >> 1 & 1)
        m1, _ = _mini(s, x1, y, sz, 2, 3, [1, 1], bits)
        m2, _ = _mini(s, x2, y, sz, 2, 3, [2, 1], after)
        if kind == 'C':
            for g, xx in ((m1, x1), (m2, x2)):
                _domino(g, xx, y, sz, 0, 0, 'H', 'teal')
        else:
            _domino(m2, x2, y, sz, 0, 1, kind, 'warm', sw=2.4)
        s.rect(x1 + sz + 2, y + 2, sz - 4, sz - 4, fill='none', stroke=C.V, sw=3.4, rx=6)
        s.arrow(x1 + 3 * sz + 16, y + sz, x2 - 16, y + sz, stroke=C.MUTED, sw=2.2)
        y0 = y + sz - (len(lines) * 23) / 2
        s.label(xt, y0, title, fs=16, anchor='start', fw=700)
        for k, tx in enumerate(lines):
            s.label(xt, y0 + 24 + k * 23, tx, fs=15, anchor='start', fill=C.O if tx.startswith('條件') else C.INK3)
    assert [k for k, _ in _moves(2, 3, 0, 1, 0b01)] == [0b00] and _moves(2, 3, 0, 1, 0b00) == [(0b01, 'H'), (0b10, 'V')] and [w for _, w in _moves(2, 3, 0, 1, 0b10)] == ['H']
    return s


def count():
    """2 × 2 的方格表：每個狀態記錄鋪法數，走到相同狀態時相加。"""
    n = m = 2
    hist = _dp(n, m)
    assert [{k: v for k, v in enumerate(h) if v} for h in hist] == [{0: 1}, {1: 1, 2: 1}, {3: 1, 0: 1}, {2: 2}, {0: 2}]
    s = Scene('2 列 2 行的方格表逐格處理：第一格橫放與直放分成兩個狀態，處理到第 0 列第 1 行時兩邊走到相同的狀態，鋪法數相加為 2，最後回到全部是 0 的狀態，答案是 2')
    sz = 38
    xk, lane = [0, 132, 264, 398, 562], {'t': 0, 'm': 112, 'b': 224}
    heads = ['開始', '第 0 列第 0 行', '第 1 列第 0 行', '第 0 列第 1 行', '第 1 列第 1 行']
    hd = [s.label(x + sz, -58, '處理完', fs=13, fill=C.FAINT) for k, x in enumerate(xk) if k]
    hh = [s.label(x + sz, -38, t, fs=14, fw=600, fill=C.FAINT if k else C.INK) for k, (x, t) in enumerate(zip(xk, heads))]
    links = s.g(0, 0)
    nodes = {}

    class _Node:
        def __init__(self, k, ln, mask, ways):
            self.k, self.mask, self.x, self.y = k, mask, xk[k], lane[ln]
            j, i = divmod(k, n)
            self.i, self.j = i, j
            self.g = s.g(0, 0)
            xs = [j + 1] * i + [j] * (n - i)
            self.out = j >= 1
            self.mid, _ = _mini(self.g, self.x, self.y, sz, n, m, xs, [mask >> r & 1 for r in range(n)], sw=3.6, outside=k >= 3)
            self.right = self.x + (3 if k >= 3 else 2) * sz
            self.c = self.g.cell(self.x + sz - 32, self.y + 2 * sz + 10, 64, 28, f'{ways} 種', 'okfill', 15, 6)

    def show(k):
        hd[k - 1].set(fill=C.MUTED)
        hh[k].set(fill=C.INK)

    def link(a, b, text):
        y1, y2 = a.y + sz, b.y + sz
        ar = links.arrow(a.right + 7, y1, b.x - 9, y2, stroke=C.V, sw=2.4)
        dx, dy = b.x - a.right - 16, y2 - y1
        r = math.hypot(dx, dy)
        nx, ny = dy / r, -dx / r   # 箭頭的上側
        off = abs(nx) * 15 + abs(ny) * 9 + 6
        lb = links.label((a.right + b.x) / 2 - 1 + nx * off, (y1 + y2) / 2 + ny * off, text, fs=14, fill=C.V, fw=600)
        return ar, lb

    def settle():
        for a, b in done:
            a.set(stroke=C.LINE2)
            b.set(fill=C.MUTED)
        done.clear()
        for x in nodes.values():
            x.c.style('plain')

    done = []

    finals = []

    def go(src, kind, dst, cap, mark=None, after=None):
        a = nodes[src]
        settle()
        f = a.g.rect(a.x + a.j * sz + 2, a.y + a.i * sz + 2, sz - 4, sz - 4, fill='none', stroke=C.V, sw=3.2, rx=5)
        a.c.style('soft')
        mk = a.g.mark(a.x + mark[0] * sz, a.y + mark[1] * sz, False, 8) if mark else None
        s.phase(900)
        nxt = dict((w, x) for x, w in _moves(n, m, a.i, a.j, a.mask))[kind]
        d = _domino(a.mid, a.x, a.y, sz, a.i, a.j, kind, 'warm', pad=4, sw=2.2) if kind != 'C' else None
        ways = ways_of[src]
        k = a.k + 1
        show(k)
        key = (k, nxt)
        text = {'C': '不放', 'H': '橫放', 'V': '直放'}[kind]
        if key in nodes:
            b = nodes[key]
            old = ways_of[key]
            ways_of[key] += ways
            done.append(link(a, b, text))
            s.phase(700)
            b.c.text(f'{ways_of[key]} 種').style('okfill')
        else:
            nodes[key] = b = _Node(k, dst, nxt, ways)
            ways_of[key] = ways
            done.append(link(a, b, text))
        if after:
            s.phase(700)
            after()
        s.step(cap)
        f.hide()
        for q in (d, mk):
            if q:
                q.hide()

    ways_of = {(0, 0): 1}
    nodes[0, 0] = _Node(0, 'm', 0, 1)
    s.step('以 2 × 2 的方格表為例。一開始沒有骨牌，兩個圓圈都是 0，這個狀態有 1 種。下方的數字是鋪法數，也就是 dp[mask]。')
    go((0, 0), 'H', 't', '處理第 0 列第 0 行，圓圈是 0。橫放時，第 0 列的位元變成 1，得到第一個新的狀態，鋪法數是 1。')
    go((0, 0), 'V', 'b', '同一格也可以直放。第 1 列的位元變成 1，得到另一個狀態，鋪法數也是 1。')
    go((1, 1), 'H', 't', '處理第 1 列第 0 行，兩個狀態分開處理。上面的狀態圓圈是 0，已經是最後一列，只能橫放，兩列的位元都是 1。', mark=(0.5, 2))
    go((1, 2), 'C', 'b', '下面的狀態圓圈是 1，已經被蓋住，不放骨牌，位元變成 0。')
    go((2, 3), 'C', 'm', '處理第 0 列第 1 行。上面的狀態圓圈是 1，不放骨牌，位元變成 0，剩下第 1 列的位元是 1。')
    go((2, 0), 'V', 'm', '下面的狀態圓圈是 0，已經是最後一行，只能直放，第 1 列的位元變成 1。兩個來源走到相同的狀態，鋪法數相加，1 + 1 = 2。', mark=(2, 0.5))
    for y, d, tx in ((lane['t'] - 8, ((0, 0, 'H'), (1, 0, 'H')), '兩張橫放'), (lane['b'] + 18, ((0, 0, 'V'), (0, 1, 'V')), '兩張直放')):
        assert d in _partials(n, m, n * m)[0]
        g = s.g(0, 0, op=0)
        for i, j, k in d:
            _domino(g, xk[4], y, sz, i, j, k, 'ok', pad=3)
        g.label(xk[4] + sz, y + 2 * sz + 14, tx, fs=14, fill=C.G, fw=600)
        finals.append(g)
    go((3, 2), 'C', 'm', '處理第 1 列第 1 行，圓圈是 1，不放骨牌。兩個圓圈都在方格外，位元都是 0，鋪法數 2 就是答案，對應右側綠色的兩種鋪法。',
       after=lambda: [g.show() for g in finals])
    return s



def total():
    """範例：每處理完一整行的 dp[0]，就是前幾行剛好鋪滿的鋪法數。"""
    n, m, sz = NN, MM, 62
    s = Scene('範例 4 列 7 行的方格表，每處理完一整行時 dp[0] 的值依序是 1、5、11、36、95、281、781；下方畫出前 2 行剛好鋪滿的 5 種鋪法')
    h = 26
    for j in range(m):
        s.label((j + 0.5) * sz, -34 + 4 * h + 52, f'第 {j} 行', fs=13, fill=C.MUTED)
        for i in range(n):
            s.rect(j * sz, i * h, sz, h, fill=C.PAPER2, stroke=C.LINE, sw=1.1)
    s.mono(-14, -26, 'dp[0]', fs=16, fw=700, anchor='end')
    for j, v in enumerate(SUMS):
        x = (j + 1) * sz
        last = j == m - 1
        s.line(x, -10, x, n * h + 6, stroke=C.G if last else C.INK, sw=4, cap='round')
        s.mono(x, -26, v, fs=19, fw=700, fill=C.G if last else C.INK)
    y = 4 * h + 64
    tiles = _partials(n, 2, 2 * n)[0]
    assert len(tiles) == SUMS[1] == 5
    s.label(-14, y + 52, f'前 2 行鋪滿：{len(tiles)} 種', fs=15, anchor='end', fw=600)
    for q, t in enumerate(tiles):
        x = 14 + q * 88
        for i, j, k in t:
            _domino(s, x, y, 26, i, j, k, 'teal', pad=2.5, sw=1.8)
    return s
