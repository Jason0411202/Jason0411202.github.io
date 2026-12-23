"""3430 Lines and Queries II：每條直線只在 [l, r] 有效，先拆成完全落在範圍內的節點，再從這些節點插入。
對齊的平面與線段樹、標籤的移動方式與 3429 共用。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from viz import *  # noqa: E402
from p3429 import INF, NONE, _at, _tag, _Li, _View, _ask, _cmp, _down, _drop, _place, _settle, _split, _take  # noqa: E402

N = 8  # 位置範圍縮小成 0 到 7
A, B = (1, 2), (0, 4)
OPS = [(A, 1, 3), 3, 4, (B, 1, 5), 3, 4]  # 加入 (直線, l, r) 或查詢 x
OUT = [5, 'NO', 5, 4]


def _walk(a, b, n, v=1, l=0, r=None):
    """addSegment 走過的節點，依序產生 (v, l, r, 情況)，-1 沒有交集、0 部分重疊、1 完全落在 [a, b] 內。"""
    r = n - 1 if r is None else r
    if b < l or r < a:
        yield v, l, r, -1
    elif a <= l and r <= b:
        yield v, l, r, 1
    else:
        m = (l + r) // 2
        yield v, l, r, 0
        yield from _walk(a, b, n, 2 * v, l, m)
        yield from _walk(a, b, n, 2 * v + 1, m + 1, r)


def _cover(a, b, n=N):
    return [e[:3] for e in _walk(a, b, n) if e[3] == 1]


def _check():
    for n in (N, 100001):  # 縮小的範圍與程式真正的範圍，拆出的節點相同
        t, out, used = _Li(n), [], []
        for op in OPS:
            if isinstance(op, tuple):
                ln, a, b = op
                assert [e[1:] for e in _cover(a, b, n)] == {3: [(1, 1), (2, 3)], 5: [(1, 1), (2, 3), (4, 5)]}[b]
                used.append(op)
                for v, l, r in _cover(a, b, n):
                    t.add(ln, v, l, r)
            else:
                best = t.best(op)
                assert best == max([_at(ln, op) for ln, a, b in used if a <= op <= b], default=-INF)
                out.append('NO' if best == -INF else best)
        assert out == OUT
    rng = {(l, r) for op in OPS if isinstance(op, tuple) for _, l, r, _ in _walk(op[1], op[2], 100001)}
    assert {(0, 3), (0, 1), (2, 3), (4, 6), (4, 5), (6, 6)} <= rng  # 內文引用的真正範圍的節點


_check()


def run():
    s = Scene('位置範圍縮小成 0 到 7 的範例操作：y = x + 2 的有效範圍拆成 [1,1] 與 [2,3]，y = 4 的有效範圍拆成 [1,1]、[2,3]、[4,5]，四次查詢輸出 5、NO、5、4')
    t, out = _Li(N), []
    g = _View(s, N, 7, 23, w=52, gap=4, whole=False)
    q = g.q
    g.line(A, (0.37, 3), a=1, b=3, tight=True).line(B, (5.5, 4), a=1, b=5, tight=True)
    g.gone(A, B)
    ops = s.ops(g.right, 0, [f'加入 {_tag(o[0])}，[{o[1]},{o[2]}]' if isinstance(o, tuple) else f'查詢 x = {o}' for o in OPS], w=150, h=26, gap=6, fs=14)
    s.step('上方是平面，下方是負責位置 0 到 7 的線段樹，每個節點在它負責的位置正下方，右側是範例的六筆操作。目前還沒有直線，節點都是空的。')

    def split(k, cap):
        ops.now(k)
        cover = _split(g, *OPS[k])
        assert cover == [e[0] for e in _cover(*OPS[k][1:])]
        s.step(cap)
        return cover

    def add(k, v):
        log = t.add(OPS[k][0], v, *q.rng[v])
        _take(g, v)
        return log

    def ask(k, cap, ghost=None):
        ops.now(k)
        _, best = _ask(g, t, OPS[k])
        out.append('NO' if best == -INF else best)
        ops.out(k, out[-1])
        if ghost:
            ghost()
        s.step(cap)

    # 第 1 筆
    cover = split(0, '加入 y = x + 2，只在 [1,3] 有效。由根節點往下拆：橙框的節點部分重疊，再往下拆；灰色的節點沒有交集，直接返回；橙底的 [1,1]、[2,3] 完全落在 [1,3] 內，停在這裡。')
    for v in cover:
        assert t.add(A, v, *q.rng[v])[0][2:5] == (A, NONE, True)
    _settle(g, A, cover)
    s.step('[1,1] 與 [2,3] 都是空的，y = x + 2 直接留下，標成紫色。第 1 筆操作完成。')
    ask(1, '查詢 x = 3：垂直線穿過的四個節點就是查詢的路徑。其中只有 [2,3] 有直線，3 + 2 = 5，輸出 5。')
    ask(2, '查詢 x = 4：路徑是 [0,7]、[4,7]、[4,5]、[4,4]，四個節點都是空的，代表沒有任何直線在 x = 4 有效，輸出 NO。')
    # 第 4 筆
    split(3, '加入 y = 4，只在 [1,5] 有效，拆成 [1,1]、[2,3]、[4,5]。接著由左到右逐一插入。')
    e, = add(3, 9)
    assert e[4] and _at(B, 1) == 4 and _at(A, 1) == 3
    _cmp(g, *e[:5])
    _drop(g, 9)
    s.step('[1,1]：y = 4 的值 4 高於 y = x + 2 的 3，兩者交換。葉節點只有一個位置，換下的 y = x + 2 在這裡不會再用到，標成紅色並捨棄。')
    log = add(3, 5)
    assert [(e[0], e[1], e[4], e[5]) for e in log[:2]] == [(5, 2, False, -1), (10, 2, True, 0)] and _at(A, 2) == _at(B, 2) == 4
    _cmp(g, *log[0][:5])
    s.step('[2,3]：中點是 m = 2，兩條直線的值都是 4。y = 4 沒有比較高，不交換，y = x + 2 繼續留在這裡，y = 4 要往下放。')
    u = _down(g, 5, -1)
    s.step('y = 4 的斜率 0 小於 y = x + 2 的斜率 1，在 m 的右邊一定較低。灰色的 x = 3 不需要處理，只往左子節點 [2,2] 下放。')
    assert u == log[1][0]
    _place(g, u)
    s.step('[2,2] 是空的，y = 4 留在這裡。')
    assert add(3, 6)[0][2:5] == (B, NONE, True)
    _place(g, 6)
    s.step('[4,5] 也是空的，y = 4 直接留下。第 4 筆操作完成。')

    x, y, *_ = g.spot((3, 4), '4', False)
    ghost = g.p.dot((3, 4), style='dim', r=6).hide(), g._num(x, y, 4, C.MUTED)
    ask(4, '查詢 x = 3：路徑上只有 [2,3] 有直線 y = x + 2，值是 5。y = 4 在 [1,1]、[2,2]、[4,5]，都不在路徑上，它在 x = 3 的值 4 也比較低。輸出 5。', lambda: [c.show() for c in ghost])
    for c in ghost:
        c.hide()
    ask(5, '查詢 x = 4：這次 [4,5] 有直線 y = 4，輸出 4。四個輸出依序是 5、NO、5、4，與範例相同。')
    assert out == OUT and {v: c.line for v, c in g.tok.items()} == {v: ln for v, ln in t.t.items() if ln != NONE}
    return s


def _tree(s, y, w=66, h=46, gapy=16):
    q = s.segtree(0, y, N, w=w, gap=6, h=h, gapy=gapy, first=0, tag='rng', index=False)
    for v in q:
        q[v].tag.set(fs=14, y=14)
    return q


def cover():
    """y = 4 的有效範圍 [1, 5] 拆成節點，三種情況各用一種顏色。"""
    s = Scene('把 y = 4 的有效範圍 [1, 5] 拆成節點：[0, 7]、[0, 3]、[0, 1]、[4, 7] 部分重疊而往下遞迴，[0, 0] 與 [6, 7] 沒有交集，[1, 1]、[2, 3]、[4, 5] 完全落在範圍內而插入直線')
    (ln, a, b), got = OPS[3], {}
    q = _tree(s, 72)
    x1, x2 = q.cx(a) - q.w / 2, q.cx(b) + q.w / 2
    for x in range(N):
        s.mono(q.cx(x), 14, x, fs=15, fill=C.O if a <= x <= b else C.MUTED, fw=700 if a <= x <= b else 500)
    s.cell(x1, 30, x2 - x1, 26, 'y = 4 的有效範圍 [1,5]', 'warm', fs=14, rx=6)
    for v, l, r, case in _walk(a, b, N):
        got[v] = case
        q[v].style({-1: 'dim', 0: 'plain', 1: 'warm'}[case])
        if case == 0:
            q[v].r.set(stroke=C.O, sw=1.8)
        if case == 1:
            s.pill(q[v].cx, q[v].y + 33, _tag(ln), 'warmfill', fs=13, pad=6, h=19, mono=True)
        if v > 1:
            q.link(v).set(stroke=C.O, sw=2.2)
    assert sorted(q.rng[v] for v in got if got[v] == 1) == [(1, 1), (2, 3), (4, 5)]
    for v in q:
        if v not in got:  # 不會走訪的節點
            q[v].style('ghost')
            q[v].tag.set(fill=C.FAINT)
    y = q.bottom + 30
    x = 0
    for case, name, what in ((0, '部分重疊', '往兩個子節點遞迴'), (1, '完全落在範圍內', '呼叫 insert'), (-1, '沒有交集', '直接返回')):
        c = s.cell(x, y - 9, 26, 18, '', {-1: 'dim', 0: 'plain', 1: 'warm'}[case], rx=4)
        if case == 0:
            c.r.set(stroke=C.O, sw=1.8)
        s.label(x + 34, y - 9, name, fs=14, fw=700, anchor='start')
        s.label(x + 34, y + 11, what, fs=14, fill=C.INK3, anchor='start')
        x += {0: 200, 1: 200, -1: 0}[case]
    return s


def path():
    """x 在有效範圍內與不在有效範圍內時，查詢路徑經過的節點。"""
    s = Scene('y = 4 只會放進橙色的節點，這些節點都在位置 1 到 5 的下方：x = 3 的路徑經過 [2, 3]，x = 6 的路徑 [0, 7]、[4, 7]、[6, 7]、[6, 6] 不經過任何橙色的節點')
    ln, a, b = OPS[3]
    U, top = 72, 40
    low = [s.line(0, 0, 0, 1, stroke=c, sw=2.4) for c in (C.V, C.T)]
    p = s.plane(-3, top, -0.5, N - 0.5, 0, 6, unit=U, uy=15, ticks=0, axes=False)
    p.rect(a - 0.5, 0, b + 0.5, 6, 'warm').r.set(stroke='none')
    s.line(p.x, top + p.h, p.x + p.w, top + p.h, stroke=C.LINE2, sw=1.6)
    q = _tree(s, top + p.h + 44)
    start = [e[0] for e in _cover(a, b)]
    hot = set()
    for v in q:
        u = v
        while u and u not in start:
            u //= 2
        if u:
            hot.add(v)
            q[v].style('warmfill' if v in start else 'warm')
            if v not in start:
                q[v].r.set(stroke=C.OM)
                q[v].tag.set(fill=C.MUTED)
    assert all(a <= l and r <= b for l, r in (q.rng[v] for v in hot))
    p.seg((a, 4), (b, 4), 'warm', sw=3.6)
    p.label((4.45, 4), _tag(ln), side='n', fs=14, mono=True, fw=700, color=C.O, d=7)
    for x in range(N):
        s.mono(q.cx(x), top + p.h + 15, x, fs=14, fill=C.MUTED)
    for (x, color, style, head, note), line in zip((
            (3, C.V, 'on', 'x = 3 在有效範圍內', '一定經過 [2,3]'), (6, C.T, 'teal', 'x = 6 不在有效範圍內', '不會經過橙色的節點')), low):
        way = q.path(x)
        assert bool(hot & set(way)) == (a <= x <= b) and [v for v in way if v in start] == ([5] if x == 3 else [])
        p.vline(x, style)
        line.set(x1=q.cx(x), x2=q.cx(x), y1=top + p.h + 25, y2=q.bottom)
        for v in way:
            if v > 1 and abs(q.link(v).a['x1'] - q.cx(x)) < 2:
                q.link(v).hide()
            s.circle(q.cx(x), q[v].y + 34, 6, fill=color, stroke=C.WHITE, sw=1.5)
        s.label(q.cx(x), top - 16, head, fs=14, fw=700, fill=color)
        s.label(q.cx(x), q.bottom + 20, note, fs=14, fw=700, fill=color)
    return s
