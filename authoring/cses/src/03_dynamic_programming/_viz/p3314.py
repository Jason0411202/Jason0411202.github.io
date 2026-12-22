from viz import *

H = [20, 15, 17, 35, 25, 40, 12, 19, 13, 12]


def _near(h):
    """左右兩側第一座更高的山，做法與 AC 程式相同，不存在時是 -1。"""
    n = len(h)
    left, right = [-1] * n, [-1] * n
    for out, seq in ((left, range(n)), (right, range(n - 1, -1, -1))):
        st = []
        for i in seq:
            while st and h[st[-1]] <= h[i]:
                st.pop()
            if st:
                out[i] = st[-1]
            st.append(i)
    return left, right


L, R = _near(H)
assert L == [-1, 0, 0, -1, 3, -1, 5, 5, 7, 8] and R == [3, 2, 3, 5, 5, -1, 7, -1, -1, -1]


def _reach(i):
    """從第 i 座山能直接滑到的所有山。"""
    out = []
    for step in (-1, 1):
        k = i + step
        while 0 <= k < len(H) and H[k] < H[i]:
            out.append(k)
            k += step
    return sorted(out)


def _hills(s, x, base, ids, unit=4, w=40, gap=18, index=True):
    """柱狀圖，高度寫在柱子裡面的底部，讓水平線不會穿過數字。"""
    b = s.bars(x, base, [H[i] for i in ids], unit=unit, w=w, gap=gap, first=ids[0], fs=17, index=index)
    for c in b:
        c.t.set(y=base - 15)
    return b


def _paint(c, name):
    c.style(name)
    c.t.set(fill=STYLES[name][2])


def _glide(s, b, i, j, lift, a=0, z=0, color=C.G):
    """從第 i 座山頂滑到第 j 座山頂的弧線，a、z 是兩端的水平偏移。"""
    x1, y1, x2, y2 = b.cx(i) + a, b[i].top - 5, b.cx(j) + z, b[j].top - 5
    mx, my = (x1 + x2) / 2, min(y1, y2) - lift
    ang = math.atan2(y2 - my, x2 - mx)
    h = [(x2 - 9 * math.cos(ang + t), y2 - 9 * math.sin(ang + t)) for t in (0.5, -0.5)]
    p = s.path(f'M{num(x1)} {num(y1)} Q{num(mx)} {num(my)} {num(x2)} {num(y2)} '
               f'M{num(h[0][0])} {num(h[0][1])} L{num(x2)} {num(y2)} L{num(h[1][0])} {num(h[1][1])}',
               stroke=color, sw=2.4, cap='round', join='round')
    p.tight = True
    return p


def reach():
    """高度 35 的山往左右各能滑到哪裡。"""
    i = 3
    can = _reach(i)
    assert can == [0, 1, 2, 4]
    s = Scene('從高度 35 的山頂往左右畫水平線：左側三座與右側的 25 都在線以下，可以直接滑到；右側的 40 不低於 35，把線擋住，後面的山都滑不到')
    b = _hills(s, 40, 190, range(len(H)))
    for k in range(len(H)):
        _paint(b[k], 'soft' if k == i else 'ok' if k in can else 'bad' if k == 5 else 'dim')
    y = b[i].top
    s.arrow(b[i].x, y, b.x - 22, y, stroke=C.V, sw=2.4, head=9)
    s.arrow(b[i].x + b.w, y, b[5].x - 2, y, stroke=C.V, sw=2.4, head=9)
    s.label(b.x - 22, y - 17, '左側沒有山擋住', fs=14, anchor='start', fill=C.V, fw=600)
    s.label(b[5].x + b.w + 14, b[5].top + 12, '40 ≥ 35，擋住', fs=14, anchor='start', fill=C.R, fw=600)
    s.label(b.x - 22, b.base + 14, '索引', fs=13, anchor='end', fill=C.MUTED)
    s.legend(b.x, b.base + 46, [('soft', '出發的山'), ('ok', '能直接滑到'), ('bad', '擋住的山'), ('dim', '在後面，滑不到')], fs=14)
    return s


def detour():
    """第一步不選最高的 t，可以改走 t 再多造訪一座。"""
    s = Scene('從高度 35 的山 i 出發：直接滑到 17 再到 15，共 3 座；先滑到範圍內最高的 20，再滑到 17 與 15，共 4 座，多造訪一座')
    ids, i, t, k = range(4), 3, 0, 2
    assert max(_reach(i)[:3], key=lambda q: H[q]) == t
    for q, (title, path) in enumerate((('第一步滑到 k', [3, 2, 1]), ('先滑到 t，再滑到 k', [3, 0, 2, 1]))):
        assert all(v in _reach(u) for u, v in zip(path, path[1:]))
        b = _hills(s, 30 + q * 330, 214, ids, w=46, gap=20, index=False)
        ok = q == 1
        s.label(b.x, 12, title, fs=16, fw=700, anchor='start')
        s.label(b.x + 180, 12, f'共 {len(path)} 座', fs=16, fw=700, anchor='start', fill=C.G if ok else C.MUTED)
        for v in ids:
            _paint(b[v], 'soft' if v == i else 'okfill' if ok and v == t else 'ok' if v in path else 'dim')
        for v, name, color in ((t, 't', C.G), (k, 'k', C.INK), (i, 'i', C.V)):
            s.mono(b.cx(v), b.base + 18, name, fs=18, fw=700, fill=color)
        if ok:
            _glide(s, b, 3, 0, 8, -10, -6)
            _glide(s, b, 0, 2, 34, 8, 8)
            _glide(s, b, 2, 1, 26, -8, 4)
        else:
            _glide(s, b, 3, 2, 6, -10, 4)
            _glide(s, b, 2, 1, 26, -10, 4)
            s.line(b.right + 32, 4, b.right + 32, b.base + 28, stroke=C.LINE, dash='4 5')
    return s


def flip():
    """從被選中的 t 往 i 的方向看，第一座更高的山就是 i。"""
    s = Scene('左圖從 20 往右看，越過 15 與 17，第一座更高的山是 35；右圖從 19 往左看，越過 12，第一座更高的山是 40')
    x = 30
    for ids, i, t in ((range(4), 3, 0), (range(5, 10), 5, 7)):
        right = t < i
        assert (R if right else L)[t] == i
        side = [q for q in _reach(i) if (q < i) == right]
        assert H[t] == max(H[q] for q in side)
        b = _hills(s, x, 196, ids, w=44, gap=16)
        for v in ids:
            _paint(b[v], 'soft' if v == i else 'okfill' if v == t else 'idle')
        y = b[t].top
        if right:
            s.arrow(b[t].x + b.w, y, b[i].x - 2, y, stroke=C.G, sw=2.6, head=9)
        else:
            s.arrow(b[t].x, y, b[i].x + b.w + 2, y, stroke=C.G, sw=2.6, head=9)
        s.label(b.x, 12, '從 t 往右看' if right else '從 t 往左看', fs=16, fw=700, anchor='start')
        s.mono(b.x + 106, 12, f'{"R" if right else "L"}[{t}] = {i}', fs=17, fw=700, anchor='start', fill=C.G)
        s.mono(b.cx(t), b.base + 38, 't', fs=18, fw=700, fill=C.G)
        s.mono(b.cx(i), b.base + 38, 'i', fs=18, fw=700, fill=C.V)
        if right:
            s.line(b.right + 36, 4, b.right + 36, b.base + 48, stroke=C.LINE, dash='4 5')
        x = b.right + 72
    return s


def run():
    n = len(H)
    s = Scene('範例的 10 座山依高度由低到高處理：每座山把自己的 dp 加 1 提供給左右第一座更高的山，最後最大的 dp 是 5，路線是 40、35、20、17、15')
    b = _hills(s, 60, 186, range(n))
    yL, yR, yd = b.base + 40, b.base + 63, b.base + 82
    for y, name in ((b.base + 14, '索引'), (yL, 'L'), (yR, 'R'), (yd + 16, 'dp')):
        s.label(b.x - 18, y, name, fs=15 if name.isascii() else 13, anchor='end', fill=C.MUTED, mono=name.isascii(), fw=600 if name.isascii() else None)
    lt = [s.mono(b.cx(i), yL, L[i], fs=16, fill=C.INK3) for i in range(n)]
    rt = [s.mono(b.cx(i), yR, R[i], fs=16, fill=C.INK3) for i in range(n)]
    cell = [s.cell(b[i].x, yd, b.w, 32, 1, 'plain', fs=18) for i in range(n)]
    note = [s.mono(b.cx(i), yd + 46, '', fs=14, fw=700, fill=C.O) for i in range(n)]
    hit = {-1: s.arrow(0, 0, 1, 0, stroke=C.O, sw=2.6, head=9).hide(), 1: s.arrow(0, 0, 1, 0, stroke=C.O, sw=2.6, head=9).hide()}
    miss = {-1: s.line(0, 0, 1, 0, stroke=C.LINE2, sw=2, dash='5 5').hide(), 1: s.line(0, 0, 1, 0, stroke=C.LINE2, sw=2, dash='5 5').hide()}
    leg = s.g(0, 0, op=1)
    leg.legend(b.x, yd + 76, [('soft', '目前處理的山'), ('warm', '兩側第一座更高的山'), ('dim', '處理過的山'), ('ok', '已確定的 dp')], fs=14)
    s.step('每根柱子是一座山。`L` 與 `R` 是左右兩側第一座更高的山的索引，-1 代表沒有。`dp` 是從這座山出發最多能造訪幾座，先設為 1，也就是只有自己。')
    caps = {
        6: '由最矮的 12 開始，先處理索引 6（紫色）。左右兩側第一座更高的山是索引 5 與 7（橙色），都能滑到這裡，兩座的 `dp` 都變成 1 + 1 = 2。',
        9: '索引 9 也是 12。左側第一座更高的山是索引 8，`dp[8]` 變成 1 + 1 = 2；右側沒有山。處理過的山變灰，`dp` 標成綠色，代表已經確定。',
        8: '高度 13 的 `dp` 是 2。左側第一座更高的山是索引 7，`dp[7]` 變成 2 + 1 = 3；右側沒有更高的山。',
        1: '高度 15 的 `dp` 是 1。左右兩側的 20 與 17 都比 15 高，兩座的 `dp` 都變成 1 + 1 = 2。',
        2: '高度 17 的 `dp` 是 2。往左越過較矮的 15，碰到 20；往右碰到 35。兩座的 `dp` 都變成 2 + 1 = 3。',
        7: '高度 19 的 `dp` 是 3。往左越過 12，碰到 40，40 的 `dp` 變成 3 + 1 = 4；右側沒有更高的山。',
        0: '高度 20 的 `dp` 是 3。往右越過 15 與 17，碰到 35，35 的 `dp` 變成 3 + 1 = 4。',
        4: '高度 25 的 `dp` 是 1，只能提供 1 + 1 = 2。兩側的 35 與 40 都已經有更大的 4，維持不變。',
        3: '高度 35 的 `dp` 是 4。往右越過 25，碰到 40，40 的 `dp` 變成 4 + 1 = 5。',
        5: '最高的 40 左右兩側都沒有更高的山，不必更新任何一格。所有的 `dp` 都已確定，最大值是 5。',
    }
    dp, order = [1] * n, sorted(range(n), key=lambda i: H[i])
    assert order == list(caps)
    prev, touched = None, []
    for j in order:
        for d in (-1, 1):
            hit[d].hide()
            miss[d].hide()
        for i in touched:
            _paint(b[i], 'plain')
            cell[i].style('plain')
            note[i].set(text='')
        if prev is not None:
            _paint(b[prev], 'dim')
            cell[prev].style('ok')
            lt[prev].set(fill=C.INK3, fw=500)
            rt[prev].set(fill=C.INK3, fw=500)
        _paint(b[j], 'soft')
        cell[j].style('okfill')
        s.phase(520)
        y, touched, new = b[j].top, [], {}
        for d, to, txt in ((-1, L[j], lt[j]), (1, R[j], rt[j])):
            x1 = b[j].x if d < 0 else b[j].x + b.w
            if to == -1:
                miss[d].set(x1=x1, x2=b.x - 12 if d < 0 else b.right + 12, y1=y, y2=y).show()
                continue
            assert all(H[q] <= H[j] < H[to] for q in range(min(j, to) + 1, max(j, to)))
            hit[d].to(x1, y, b[to].x + b.w + 2 if d < 0 else b[to].x - 2, y).show()
            _paint(b[to], 'warm')
            txt.set(fill=C.O, fw=700)
            touched.append(to)
        s.phase(620)
        for to in touched:
            old, dp[to] = dp[to], max(dp[to], dp[j] + 1)
            if dp[to] > old:
                cell[to].text(dp[to]).style('warm')
                note[to].set(text=f'{old} → {dp[to]}', fill=C.O)
            else:
                cell[to].style('idle')
                note[to].set(text='不變', fill=C.MUTED)
        prev = j
        s.step(caps[j])
    assert dp == [3, 1, 2, 4, 1, 5, 1, 3, 2, 1] and max(dp) == 5
    # 從答案往回走：每一步滑到 L 或 R 是自己、而且 dp 少 1 的山
    path = [dp.index(5)]
    while dp[path[-1]] > 1:
        path.append(next(j for j in range(n) if path[-1] in (L[j], R[j]) and dp[j] == dp[path[-1]] - 1))
    assert [H[i] for i in path] == [40, 35, 20, 17, 15]
    assert all(v in _reach(u) for u, v in zip(path, path[1:]))
    leg.hide()
    for d in (-1, 1):
        hit[d].hide()
        miss[d].hide()
    for i in range(n):
        _paint(b[i], 'ok' if i in path else 'dim')
        cell[i].style('ok' if i in path else 'dim')
        for t in (lt[i], rt[i]):
            t.set(fill=C.FAINT, fw=500)
    cell[path[0]].style('okfill')
    s.phase(300)
    for (u, v), (lift, a, z) in zip(zip(path, path[1:]), ((14, -8, 9), (10, -9, -5), (34, 7, 7), (26, -7, 4))):
        g = _glide(s, b, u, v, lift, a, z).hide()
        s.phase(30)
        g.show()
        s.phase(420)
    s.step('從 `dp` = 5 的 40 出發，每一步都滑到 `dp` 少 1 的山：40 → 35 → 20 → 17 → 15，共造訪 5 座，與範例的答案相同。')
    return s
