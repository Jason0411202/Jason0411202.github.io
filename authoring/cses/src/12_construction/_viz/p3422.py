"""3422 Third Permutation：a_i 指向 b_i 形成環，把環接成一列，每個數字對應到往後兩格的數字。"""
import math
import random

from viz import C, Scene

A, B = [1, 3, 2, 5, 4], [4, 1, 3, 2, 5]
A7, B7 = [1, 2, 3, 4, 5, 6, 7], [3, 5, 1, 6, 7, 4, 2]


def _solve(a, b):
    """與程式相同：回傳環的清單、s、f、c。"""
    n = len(a)
    nxt = dict(zip(a, b))
    seen, rings = set(), []
    for v in range(1, n + 1):
        ring, u = [], v
        while u not in seen:
            seen.add(u)
            ring.append(u)
            u = nxt[u]
        if ring:
            rings.append(ring)
    s = sum(rings, [])
    f = {s[j]: s[(j + 2) % n] for j in range(n)}
    return nxt, rings, s, f, [f[v] for v in a]


def _check():
    assert _solve(A, B)[2:] == ([1, 4, 5, 2, 3], {1: 5, 4: 2, 5: 3, 2: 1, 3: 4}, [5, 4, 1, 3, 2])
    assert _solve(A7, B7)[1] == [[1, 3], [2, 5, 7], [4, 6]] and _solve(A7, B7)[4] == [2, 7, 5, 1, 4, 3, 6]
    rnd = random.Random(1)
    for _ in range(2000):
        n = rnd.randint(3, 8)
        a, b = (rnd.sample(range(1, n + 1), n) for _ in range(2))
        if any(x == y for x, y in zip(a, b)):
            continue
        c = _solve(a, b)[4]
        assert sorted(c) == list(range(1, n + 1)) and all(z not in (x, y) for x, y, z in zip(a, b, c))


_check()


def _polygon(vs, cx, cy, r, start=-90):
    return {v: (cx + r * math.cos(math.radians(start + 360 * k / len(vs))), cy + r * math.sin(math.radians(start + 360 * k / len(vs))))
            for k, v in enumerate(vs)}


def _ring(s, ring, cx, cy, r, **kw):
    """一個環，依箭頭順序排成順時針。"""
    k = len(ring)
    pos = {ring[0]: (cx - r, cy), ring[1]: (cx + r, cy)} if k == 2 else _polygon(ring, cx, cy, r)
    return s.graph(pos, [(ring[i], ring[(i + 1) % k]) for i in range(k)], directed=True, r=18, fs=17, **kw)


def arrow():
    nxt, rings, *_ = _solve(A, B)
    s = Scene('範例的五個位置各畫一條由 a 指向 b 的箭頭：1 指向 4、3 指向 1、2 指向 3、5 指向 2、4 指向 5，連成一個環')
    s.label(28, 62, 'a', fs=17, fill=C.MUTED, mono=True)
    s.label(28, 152, 'b', fs=17, fill=C.MUTED, mono=True)
    s.label(28, 190, '位置', fs=13, fill=C.MUTED)
    for i, (x, y) in enumerate(zip(A, B)):
        x0 = 60 + i * 64
        on = i == 0
        s.cell(x0, 40, 44, 44, x, 'on' if on else 'plain', fs=20)
        s.cell(x0, 130, 44, 44, y, 'on' if on else 'plain', fs=20)
        s.arrow(x0 + 22, 90, x0 + 22, 124, stroke=C.V if on else C.LINE2, sw=2.6 if on else 2, head=8)
        s.mono(x0 + 22, 190, i + 1, fs=13, fill=C.MUTED)
    s.arrow(396, 107, 440, 107, stroke=C.LINE2, sw=2, head=9)
    g = _ring(s, rings[0], 570, 112, 82)
    g[1].style('on')
    g[4].style('on')
    g.edge(1, 4).style('on')
    return s


def _table(s, x0, y0, n, heads, size=50, gap=8, h=36, step=44):
    rows = []
    for k, t in enumerate(heads):
        rows.append(s.arr(x0, y0 + k * step, [''] * n, size=size, gap=gap, h=h, fs=18, index=False, style='plain'))
        s.label(x0 - 14, y0 + k * step + h / 2, t, fs=14, fill=C.MUTED, anchor='end')
    return rows


def shift():
    nxt, rings, ss, f, c = _solve(A7, B7)
    s = Scene('a = 1 到 7、b = 3 5 1 6 7 4 2 形成三個環，接成一列 1 3 2 5 7 4 6；往後一格有四個數字對應到它指向的數字，往後兩格則全部不同')
    n, x0, size, gap = 7, 140, 50, 11
    rows = _table(s, x0, 146, n, ("s（數字 v）", "v 指向的數字", "對應的 f(v)"), size=size, gap=gap)
    for r in rows:
        for q in r:
            q.style('ghost')
    j = 1
    gs, frames = [], []
    for ring in rings:
        mid = (rows[0].cx(j) + rows[0].cx(j + len(ring) - 1)) / 2
        gs.append(_ring(s, ring, mid, 58, 34 if len(ring) == 2 else 40))
        frames.append(rows[0].frame(j, j + len(ring) - 1, color=C.V, pad=4, sw=2).hide())
        j += len(ring)
    side = s.label(x0 + n * (size + gap) + 8, 252, '', fs=15, fw=700, anchor='start')
    cr = s.arr(x0, 296, [''] * n, size=size, gap=gap, h=36, fs=18, style='idle')
    clab = s.label(x0 - 14, 314, 'c', fs=16, fill=C.MUTED, anchor='end', mono=True, op=1)
    for q in cr:
        q.hide()
    for q in cr.index:
        q.hide()
    clab.hide()
    s.step('a = 1 2 3 4 5 6 7、b = 3 5 1 6 7 4 2，由每個 a_i 畫箭頭指向 b_i，形成三個環：(1 3)、(2 5 7)、(4 6)。')
    for i, v in enumerate(ss, 1):
        rows[0][i].text(v).style('soft')
    for fr in frames:
        fr.show()
    s.step('把每個環沿著箭頭依序寫下，再接成一列 `s`。紫框是一個環。')
    for i, v in enumerate(ss, 1):
        rows[1][i].text(nxt[v]).style('plain')
    s.step('第二列是 v 指向的數字。環內的數字都指向右邊一格，只有環尾 3、7、6 指回環首。f(v) 不能等於同一行上面的兩個數字。')
    bad = 0
    for i, v in enumerate(ss, 1):
        w = ss[i % n]
        rows[2][i].text(w).style('bad' if w == nxt[v] else 'plain')
        if w == nxt[v]:
            rows[1][i].style('bad')
            bad += 1
    assert bad == 4
    side.set(text='往後一格', fill=C.R)
    s.step('先試往後一格：f(v) 取右邊一格的數字，最右邊的從頭取用。紅色四行恰好取到 v 指向的數字，不能使用。')
    for i, v in enumerate(ss, 1):
        assert f[v] not in (v, nxt[v])
        rows[1][i].style('plain')
        rows[2][i].text(f[v]).style('ok')
    side.set(text='往後兩格', fill=C.G)
    s.step('改成往後兩格，每一行的三個數字都不同。最右邊兩個數字超出尾端，從頭取用 1 與 3。')
    for i, v in enumerate(A7, 1):
        cr[i].text(c[i - 1]).style('ok').show()
        cr.index[i - 1].show()
    clab.show()
    for i, v in enumerate(ss, 1):
        rows[2][i].style('on' if v == 5 else 'plain')
        rows[0][i].style('on' if v == 5 else 'soft')
    cr[5].style('on')
    s.step('c_i 是 a_i 對應的數字。例如紫色的 a_5 = 5，f(5) = 4，所以 c_5 = 4。七個位置得到 c = 2 7 5 1 4 3 6。')
    return s


def circle():
    s = Scene('把 s 繞成一圈：左圖 n = 7，環 2 5 7 的環尾 7 往後兩格是 6，環首 2 在往後五格；右圖 n = 4、環長 3，往後兩格剛好回到環首，但剩下的數字只能指向自己')
    ss = _solve(A7, B7)[2]
    for k, (names, ring, title) in enumerate(((ss, [2, 5, 7], 'n = 7，環長 3'), ([1, 2, 3, 4], [1, 2, 3], 'n = 4，環長 3'))):
        cx, cy, r = 170 + k * 380, 140, 92
        s.label(cx, 8, title, fs=16, fw=700, fill=C.INK3)
        s.circle(cx, cy, r, fill='none', stroke=C.PAPER3, sw=6)
        i0 = names.index(ring[-1])
        order = names[i0:] + names[:i0]      # 環尾放在正上方，順時針往後
        pos = _polygon(order, cx, cy, r)
        n = len(names)
        for v in names:
            x, y = pos[v]
            s.cell(x - 19, y - 19, 38, 38, v, 'on' if v == ring[-1] else 'soft' if v in ring else 'plain', fs=18, rx=19)
        t, w = ring[-1], order[2]
        head = ring[0]
        (x1, y1), (x2, y2) = pos[t], pos[head]
        # 環尾指向環首
        d = math.hypot(x2 - x1, y2 - y1)
        s.arrow(x1 + (x2 - x1) * 25 / d, y1 + (y2 - y1) * 25 / d, x2 - (x2 - x1) * 27 / d, y2 - (y2 - y1) * 27 / d, stroke=C.V, sw=2.4, head=9,
                bend=0 if k == 0 else 16)
        # 往後兩格，沿著圓周外側
        for q in range(2):
            a1 = math.radians(-90 + 360 * q / n + 15)
            a2 = math.radians(-90 + 360 * (q + 1) / n - 13)
            R = r + 27
            s.arrow(cx + R * math.cos(a1), cy + R * math.sin(a1), cx + R * math.cos(a2), cy + R * math.sin(a2), stroke=C.O, sw=2.4, head=8,
                    bend=9 if n == 7 else 24)
        if k == 0:
            assert w == 6 and w != head
            s.label(cx, 284, '往後兩格是 6，不是環首 2', fs=15, fill=C.G, fw=700)
        else:
            assert w == head
            s.label(cx, 284, '往後兩格回到環首 1', fs=15, fill=C.R, fw=700)
            x, y = pos[4]
            s.label(cx, 308, '但 4 只能指向自己，與 a_i ≠ b_i 矛盾', fs=14, fill=C.MUTED)
    return s


def run():
    nxt, rings, ss, f, c = _solve(A, B)
    s = Scene('範例推演：五條箭頭形成一個環，s = 1 4 5 2 3，往後兩格得到 f，再把 a 換成對應的數字，得到 c = 5 4 1 3 2')
    n = 5
    x0 = 62
    ra = s.arr(x0, 0, A, size=44, gap=8, h=36, fs=18, index=False, style='plain')
    rb = s.arr(x0, 44, B, size=44, gap=8, h=36, fs=18, index=False, style='plain')
    rc = s.arr(x0, 88, [''] * n, size=44, gap=8, h=36, fs=18, style='ghost')
    for r, t in ((ra, 'a'), (rb, 'b'), (rc, 'c')):
        s.mono(x0 - 16, r[1].cy, t, fs=16, fill=C.MUTED, anchor='end')
    rs = s.arr(x0, 166, [''] * n, size=44, gap=8, h=36, fs=18, index=False, style='ghost')
    rf = s.arr(x0, 210, [''] * n, size=44, gap=8, h=36, fs=18, index=False, style='ghost')
    s.mono(x0 - 16, rs[1].cy, 's', fs=16, fill=C.MUTED, anchor='end')
    s.mono(x0 - 16, rf[1].cy, 'f', fs=16, fill=C.MUTED, anchor='end')
    g = _ring(s, rings[0], 480, 124, 86)
    for v, w in nxt.items():
        g.edge(v, w).hide()
    s.step('範例的 a 與 b。每個位置都有兩個不能使用的數字，c 要填入第三個。右側是數字 1 到 5。')
    for v, w in nxt.items():
        g.edge(v, w).show()
    s.step('由每個 a_i 指向 b_i：1→4、3→1、2→3、5→2、4→5。五個數字連成一個環。')
    for i, v in enumerate(ss, 1):
        rs[i].text(v).style('soft')
        g[v].style('soft')
    g[1].style('on')
    rs[1].style('on')
    s.step('v = 1 還沒走過，從它開始沿著箭頭走完整個環，依序寫入 `s`：1 4 5 2 3。其他數字都已走過，不需要再處理。')
    for i, v in enumerate(ss, 1):
        rs[i].style('plain')
        g[v].style('plain')
        rf[i].text(f[v]).style('warm')
    s.step('每個數字對應到 `s` 中往後兩格的數字：1 對應 5、4 對應 2、5 對應 3；2 與 3 超出尾端，從頭對應到 1 與 4。')
    for i in range(1, n + 1):
        rf[i].style('plain')
        rc[i].text(c[i - 1]).style('ok')
    s.step('把 a = 1 3 2 5 4 的每個數字換成對應的數字，得到 c = 5 4 1 3 2。每一行的三個數字都不同。')
    return s
