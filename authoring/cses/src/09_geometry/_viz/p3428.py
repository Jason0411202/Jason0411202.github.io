"""3428 Line Segments Trace II：每條線段先拆成完全落在有效範圍內的節點，再從這些節點加入直線。
對齊的平面與線段樹、標籤的移動方式與 3429 共用。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from viz import *  # noqa: E402
from p3429 import _at, _tag, _Li, _View, _ask, _cmp, _down, _drop, _place, _settle, _split, _take  # noqa: E402

M = 5
SEGS = [(1, 1, 3, 3), (1, 2, 4, 2), (2, 4, 5, 7), (2, 8, 5, 2)]
OUT = [-1, 2, 8, 6, 6, 7]
NONE = (0, -1)  # 每個節點一開始存放 y = -1
NAMES = [(3.27, 3.0), (0.69, 2.0), (4.45, 7.6), (2.5, 8.55)]  # 四條線段的名稱在平面上的位置


def _lines():
    """每條線段換成 (直線, 有效範圍的左端, 右端)。"""
    out = []
    for x1, y1, x2, y2 in SEGS:
        assert (y2 - y1) % (x2 - x1) == 0
        k = (y2 - y1) // (x2 - x1)
        out.append(((k, y1 - k * x1), x1, x2))
    return out


LINES = _lines()


def _cover(a, b, v=1, l=0, r=M):
    """insertSegment 拆出的節點 (v, l, r)。"""
    if b < l or r < a:
        return []
    if a <= l and r <= b:
        return [(v, l, r)]
    m = (l + r) // 2
    return _cover(a, b, 2 * v, l, m) + _cover(a, b, 2 * v + 1, m + 1, r)


def _build(root=()):
    """依序加入四條線段，root 裡的線段改成從根節點直接加入。"""
    t = _Li(M + 1, NONE, ends=True)
    for i, (ln, a, b) in enumerate(LINES):
        for v, l, r in [(1, 0, M)] if i in root else _cover(a, b):
            t.add(ln, v, l, r)
    return t


def _check():
    t = _build()
    for x in range(M + 1):
        assert t.best(x) == OUT[x] == max([_at(ln, x) for ln, a, b in LINES if a <= x <= b], default=-1)
    assert [_build(root=(3,)).best(x) for x in range(M + 1)] == [12, 10, 8, 6, 6, 7]  # 第 4 條線段從根節點加入


_check()


def _frame(s, rest):
    """平面、線段樹與右側的線段清單。rest 是四條線段一開始的顏色。"""
    g = _View(s, M + 1, 9, 17, y0=-1.6, w=78, gap=6, none='y=-1', whole=False, mid='mid')
    base = g.p.seg((-0.5, -1), (M + 0.5, -1), 'idle', sw=1.6, dash='4 4')
    s.mono(g.p.x + g.p.w + 6, g.p.at(0, -1)[1], 'y=-1', fs=13, fill=C.MUTED, anchor='start')
    for (ln, a, b), where in zip(LINES, NAMES):
        g.line(ln, where, a=a, b=b, tight=True, rest=rest)
    ops = s.ops(g.right, 0, [f'{_tag(ln)}，[{a},{b}]' for ln, a, b in LINES], w=136, h=26, gap=6, fs=14, heads=('線段與有效範圍', ''))
    return g, ops


def _edge(g, v, side, row, tail=''):
    """比較兩條直線在節點 v 左端（-1）或右端（1）的值。"""
    keep, nw = g.tok[v].line, g.hand.line
    l, r = g.q.rng[v]
    x = l if side < 0 else r
    g.say(v, row, '左端的值' if side < 0 else '右端的值', _at(nw, x), _at(keep, x), tail)
    if x != (l + r) // 2:
        used = []
        g.mid2.at(x).show()
        g.flag(g.mark2, f'{"l" if side < 0 else "r"} = {x}', x, 'wall')
        for k, ln, other, name, color in ((2, keep, nw, 'on', C.V), (3, nw, keep, 'warm', C.O)):
            g.dots[k].at((x, _at(ln, x))).style(name).show()
            spot = g.spot((x, _at(ln, x)), str(_at(ln, x)), _at(ln, x) > _at(other, x), used)
            used.append(spot)
            g.vals[k].set(x=spot[0], y=spot[1], text=_at(ln, x), fill=color).show()


def run():
    s = Scene('範例的四條線段依序拆成線段樹的節點再加入：[2,2] 最後保留 y = -2x + 12，[3,5] 保留 y = x + 2，y = -2x + 12 往左下放到 [3,4] 換下 y = 2')
    t = _Li(M + 1, NONE, ends=True)
    g, ops = _frame(s, 'dim')
    q = g.q
    s.step('上方是範例的四條線段，下方是線段樹，每個節點在它負責的 x 正下方。節點一開始都存放 y = -1，也就是平面最下面的虛線，低於所有線段。')

    def split(k, want, cap):
        ops.now(k)
        cover = _split(g, *LINES[k])
        assert [q.rng[v] for v in cover] == want == [(l, r) for _, l, r in _cover(*LINES[k][1:])]
        s.step(cap)
        return cover

    def add(k, v):
        """從節點 v 加入第 k 條線段，回傳過程，並讓它的標籤成為正在處理的標籤。"""
        log = t.add(LINES[k][0], v, *q.rng[v])
        _take(g, v)
        return log

    cover = split(0, [(1, 1), (2, 2), (3, 3)], '第 1 條線段 y = x 在 [1,3] 有效。由根節點往下拆：橙框的節點只重疊一部分，再往下拆；灰色的節點沒有重疊，略過；橙底的節點完全落在 [1,3] 內，停在這裡。')
    for v in cover:
        assert t.add(LINES[0][0], v, *q.rng[v]) == [(v, q.rng[v][0], LINES[0][0], NONE, True, 0)]
    _settle(g, LINES[0][0], cover)
    s.step('拆出的 [1,1]、[2,2]、[3,3] 都只存放 y = -1。y = x 在這三個位置的值 1、2、3 都高於 -1，所以換上 y = x，標成紫色。')

    split(1, [(1, 1), (2, 2), (3, 4)], '第 2 條線段 y = 2 在 [1,4] 有效，拆成 [1,1]、[2,2]、[3,4]。接著由左到右逐一處理。')
    (e,) = add(1, 9)
    assert e[4] and e[5] == 0
    _cmp(g, *e[:5])
    _drop(g, 9)
    s.step('[1,1]：y = 2 的值 2 高於 y = x 的 1，兩者交換。葉節點只有一個位置，換下的 y = x 在這裡不會再用到，標成紅色並捨棄。')
    (e,) = add(1, 5)
    assert not e[4] and _at(e[2], 2) == _at(e[3], 2) == 2
    _cmp(g, *e[:5])
    _drop(g, 5)
    s.step('[2,2]：兩條直線的值都是 2，y = 2 沒有比較高，不交換。這裡也是葉節點，y = 2 直接捨棄。')
    log = add(1, 6)
    assert log == [(6, 3, LINES[1][0], NONE, True, 0)]
    _place(g, 6)
    s.step('[3,4] 只存放 y = -1，y = 2 直接留下。第 2 條線段處理完成。')

    split(2, [(2, 2), (3, 5)], '第 3 條線段 y = x + 2 在 [2,5] 有效，拆成 [2,2] 與 [3,5]。')
    (e,) = add(2, 5)
    assert e[4]
    _cmp(g, *e[:5])
    _drop(g, 5)
    s.step('[2,2]：y = x + 2 的值 4 高於 y = x 的 2，兩者交換，換下的 y = x 在葉節點直接捨棄。')
    assert add(2, 3) == [(3, 4, LINES[2][0], NONE, True, 0)]
    _place(g, 3)
    s.step('[3,5] 只存放 y = -1，y = x + 2 直接留下。第 3 條線段處理完成。')

    split(3, [(2, 2), (3, 5)], '第 4 條線段 y = -2x + 12 同樣在 [2,5] 有效，也拆成 [2,2] 與 [3,5]。')
    (e,) = add(3, 5)
    assert e[4]
    _cmp(g, *e[:5])
    _drop(g, 5)
    s.step('[2,2]：y = -2x + 12 的值 8 高於 y = x + 2 的 4，兩者交換，換下的 y = x + 2 在葉節點直接捨棄。')
    a, b = add(3, 3)
    assert a[0] == 3 and not a[4] and a[5] == -1 and b[0] == 6 and b[4] and b[5] == 0
    _cmp(g, *a[:5])
    s.step('[3,5]：中點是 mid = 4，y = -2x + 12 的值 4 低於 y = x + 2 的 6，不交換。y = -2x + 12 在其他位置仍可能較高，接著比較兩端。')
    _edge(g, 3, -1, 1, '往左')
    s.phase(900)
    u = _down(g, 3, -1, slope=False)
    assert u == 6
    s.step('左端是 l = 3，y = -2x + 12 的值 6 高於 y = x + 2 的 5，所以往左子節點 [3,4] 下放。灰色的右半段裡 y = -2x + 12 都較低，不需要處理。')
    _cmp(g, *b[:5])
    s.phase(900)
    _edge(g, 6, -1, 1)
    _edge(g, 6, 1, 2, '捨棄')
    _drop(g, 6)
    s.step('[3,4]：中點是 mid = 3，y = -2x + 12 的值 6 高於 y = 2 的 2，兩者交換。換下的 y = 2 在左端是 2 < 6、右端是 2 < 4，兩端都不較高，直接捨棄。四條線段都加入完成。')
    assert t.t == _build().t and {v: c.line for v, c in g.tok.items()} == t.t
    return s


def query():
    s = Scene('對 x = 0 到 5 逐一查詢處理完的線段樹：垂直線穿過的節點就是路徑，路徑上的最大值依序是 -1、2、8、6、6、7')
    t = _build()
    g, ops = _frame(s, 'soft')
    q = g.q
    ops.now(4)
    for v, ln in t.t.items():
        g.keep(v, g.token(ln, g.inside(v)), 'soft')
    y = q.bottom + 20
    out = [s.cell(q.cx(x) - 30, y, 60, 32, '', 'dim', fs=17) for x in range(M + 1)]
    s.label(g.right, y + 16, '輸出', fs=14, fill=C.MUTED, anchor='start')
    tail = s.line(0, 0, 0, 1, stroke=C.O, sw=2.6, op=0)
    s.step('四條線段都加入之後的線段樹。接著對每個 x 從根節點走到葉節點，計算沿路每條直線在 x 的值，把最大值寫在最下排。')
    caps = [
        '查詢 x = 0：路徑上的四個節點都存放 y = -1，輸出 -1，代表沒有線段經過 x = 0。',
        '查詢 x = 1：路徑上只有 [1,1] 存放線段的直線 y = 2，值是 2，高於 -1，輸出 2。',
        '查詢 x = 2：路徑走到葉節點 [2,2]，它存放 y = -2x + 12，值是 -2 × 2 + 12 = 8，輸出 8。',
        '查詢 x = 3：路徑上有三條線段的直線，由上到下的值是 5、6、3。最大的 6 來自 [3,4] 的 y = -2x + 12，輸出 6。',
        '查詢 x = 4：[3,5] 的 y = x + 2 是 6，[3,4] 的 y = -2x + 12 是 4，輸出 6。',
        '查詢 x = 5：[3,5] 的 y = x + 2 是 7，輸出 7。綠點是每個 x 的最大值，輸出依序是 -1、2、8、6、6、7，與範例相同。',
    ]
    for x, cap in enumerate(caps):
        if x:
            out[x - 1].style('ok')
            tail.hide()
        _, best = _ask(g, t, x)
        assert best == OUT[x]
        leaf = q.leaf(x)
        tail.set(x1=q.cx(x), x2=q.cx(x), y1=q[leaf].y + q[leaf].h, y2=y).show()
        g.p.dot((x, best), style='ok', r=6.5)
        out[x].text(best).style('okfill')
        s.step(cap)
    assert [c.t.text for c in out] == [str(v) for v in OUT]
    return s


def cases():
    """一個節點內比較中點與兩端的三種結果，自訂的例子。"""
    s = Scene('同一個節點 [0, 4] 的三種情況：橙線 y = -2x + 8 只在左端較高而往左下放，y = 2x 只在右端較高而往右下放，y = x 兩端都不較高而捨棄')
    U, uy, top = 40, 15, 44
    keep = (0, 5)
    for k, (nw, title) in enumerate((((-2, 8), '左端較高，往左下放'), ((2, 0), '右端較高，往右下放'), ((1, 0), '兩端都不較高，捨棄'))):
        t = _Li(5, NONE, ends=True)
        t.t[1] = keep
        (_, mid, a, b, swap, go), *_ = t.add(nw)
        assert mid == 2 and (a, b, swap) == (keep, nw, False) and go == (-1, 1, 0)[k]
        x0 = k * 226
        s.label(x0 + 2.5 * U, 12, title, fs=16, fw=700)
        p = s.plane(x0, top, -0.5, 4.5, 0, 9, unit=U, uy=uy, ticks=0, axes=False)
        for lo, hi, off in ((-0.5, 2.5, go >= 0), (2.5, 4.5, go <= 0)):
            if off:
                p.rect(lo, 0, hi, 9, 'dim').r.set(stroke='none')
        if go:
            cross = (keep[1] - nw[1]) / (nw[0] - keep[0])
            end = 0 if go < 0 else 4
            p.poly([(cross, 5), (end, 5), (end, _at(nw, end))], 'warm', op=1, edge=False)
        p.lines.line(x0, top + p.h, x0 + p.w, top + p.h, stroke=C.LINE2, sw=1.6)
        p.vline(mid, 'ink', dash='5 4').set(sw=1.6)
        p.seg((0, 5), (4, 5), 'on', sw=3.6)
        p.seg((0, _at(nw, 0)), (4, _at(nw, 4)), 'warm', sw=3.6)
        y = top + p.h
        for x, name in ((0, 'l'), (2, 'mid'), (4, 'r')):
            X, hot = p.at(x, 0)[0], _at(nw, x) > 5
            for ln, style in ((keep, 'on'), (nw, 'warm')):
                p.dot((x, _at(ln, x)), style=style, r=5.5)
            s.mono(X, y + 14, name, fs=15, fw=700, fill=C.INK3)
            s.cell(X - 19, y + 28, 38, 28, _at(nw, x), 'warmfill' if hot else 'plain', fs=16, rx=5).t.set(fill=C.WHITE if hot else C.O)
            s.cell(X - 19, y + 60, 38, 28, 5, 'plain', fs=16, rx=5).t.set(fill=C.V)
        p.dots.mono(*p.at(*((3.55, 3.1), (0.5, 3.1), (3.1, 1.6))[k]), _tag(nw), fs=14, fw=700, fill=C.O)
        p.dots.mono(*p.at((3.2, 0.8, 0.8)[k], 5.95), _tag(keep), fs=14, fw=700, fill=C.V)
    s.label(-12, top + 9 * uy + 42, '橙線', fs=14, fill=C.O, anchor='end', fw=700)
    s.label(-12, top + 9 * uy + 74, '紫線', fs=14, fill=C.V, anchor='end', fw=700)
    return s


def split():
    """第 4 條線段：左圖從根節點加入，右圖先拆成節點。"""
    s = Scene('第 4 條線段 y = -2x + 12 只在 [2, 5] 有效：左圖從根節點加入，x = 1 的路徑會查到延伸部分的 10；右圖從 [2, 2] 與 [3, 5] 加入，x = 1 的路徑不經過這兩個節點的子樹')
    ln, a, b = LINES[3]
    bad = _Li(M + 1, NONE, ends=True)
    bad.add(ln)
    assert [bad.best(x) for x in (0, 1)] == [12, 10]
    U, uy, top = 54, 11, 44
    for k, (title, color, start) in enumerate((('從根節點直接加入', C.R, [1]), ('先拆成 [2,2] 與 [3,5]', C.G, [e[0] for e in _cover(a, b)]))):
        x0 = k * 370
        s.label(x0 + 3 * U, 12, title, fs=16, fw=700, fill=color)
        low = s.line(0, 0, 0, 1, stroke=C.INK3, sw=1.8, dash='5 4')
        p = s.plane(x0, top, -0.5, 5.5, 0, 13, unit=U, uy=uy, ticks=0, axes=False)
        s.line(x0, top + p.h, x0 + p.w, top + p.h, stroke=C.LINE2, sw=1.6)
        p.rect(a - 0.5, 0, b + 0.5, 13, 'warm').r.set(stroke='none')
        p.vline(1, 'ink', dash='5 4').set(sw=1.8)
        if k == 0:
            p.seg((0, 12), (2, 8), 'bad', sw=2.6, dash='6 5')
            for x in (0, 1):
                p.dot((x, _at(ln, x)), str(_at(ln, x)), 'ne', style='bad', r=6, fs=15)
        p.seg((a, _at(ln, a)), (b, _at(ln, b)), 'warm', sw=3.6)
        p.dots.mono(*p.at(4.45, 6.1), _tag(ln), fs=14, fw=700, fill=C.O)
        for x in range(M + 1):
            s.mono(p.at(x, 0)[0], top + p.h + 13, x, fs=13, fill=C.MUTED)
        q = s.segtree(x0 + 2, top + p.h + 34, M + 1, w=U - 4, gap=4, h=30, gapy=10, first=0, tag='rng', index=False)
        light, edge = ((C.RL, C.RM), (C.OL, C.OM))[k]
        for v in q:  # 淺色是加入的節點底下、直線之後可能下放到的節點
            q[v].tag.set(fs=13, y=15)
            u = v
            while u and u not in start:
                u //= 2
            if v in start:
                q[v].style(('badfill', 'warmfill')[k])
            elif u:
                q[v].r.set(fill=light, stroke=edge)
        X = q.cx(1)
        low.set(x1=X, x2=X, y1=top + p.h + 24, y2=q[q.leaf(1)].y)
        for v in q.path(1)[1:]:
            if abs(q.link(v).a['x1'] - X) < 2:
                q.link(v).hide()
        s.label(x0 + 3 * U, q.bottom + 22, ('線段不經過 x = 1，路徑卻查到 10', 'x = 1 的路徑不經過橙色的節點')[k], fs=14, fill=C.INK3)
    return s
