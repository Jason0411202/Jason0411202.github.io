from bisect import bisect_left

from viz import *

X, P, ANS = 8, [3, 6, 2], [5, 3, 3]


def _node(s, cx, cy, v, end=False, r=16, fs=16):
    """分隔點：深色是街道兩端，白色是紅綠燈，圓圈內是位置。"""
    c = s.cell(cx - r, cy - r, r * 2, r * 2, v, 'wall' if end else 'plain', fs=fs, rx=r)
    if not end:
        c.r.set(stroke=C.INK3, sw=1.6)
    return c


def direction():
    s = Scene('街道長 12，紅綠燈在 4 與 9。加入 6 會把最長的 5 切成 2 與 3，必須重新找出最長的 4；'
              '移除 6 則把 2 與 3 合併成 5，只需與原本的最大值 4 比較')
    U, end = 25, 12
    few, more = [0, 4, 9, end], [0, 4, 6, 9, end]
    longest = lambda pts: max(b - a for a, b in zip(pts, pts[1:]))
    assert (longest(few), longest(more)) == (5, 4)

    def road(x, y, pts, styles):
        for a, b in zip(pts, pts[1:]):
            s.cell(x + a * U + 15, y - 14, (b - a) * U - 30, 28, b - a, styles.get(a, 'black'), fs=17, rx=5)
        for v in pts:
            _node(s, x + v * U, y, v, v in (0, end), r=13, fs=14 if v < 10 else 13)

    for q in range(2):
        x = 34 + q * 366
        s.label(x - 14, 14, '正向：加入 6' if q == 0 else '倒向：移除 6', fs=16, fw=700, anchor='start')
        road(x, 58, few if q == 0 else more, {4: 'soft'} if q == 0 else {0: 'soft'})
        s.arrow(x + 6 * U, 80, x + 6 * U, 112, stroke=C.INK3, sw=1.8)
        s.label(x + 6 * U + 14, 96, '5 被切成 2 與 3' if q == 0 else '2 與 3 合併成 5', fs=14, anchor='start', fill=C.INK3)
        road(x, 134, more if q == 0 else few, {4: 'warm', 6: 'warm', 0: 'soft'} if q == 0 else {4: 'ok'})
        s.mark(x - 3, 180, q == 1, r=11)
        s.label(x + 16, 180, '最長的 5 不見了，其餘路段要重新比較' if q == 0 else '只需比較新的 5 與原本最長的 4', fs=15, anchor='start',
                fill=C.R if q == 0 else C.G, fw=600)
        if q:
            s.line(x - 40, 6, x - 40, 192, stroke=C.LINE, dash='4 5')
    return s


def run():
    s = Scene('街道長 8，紅綠燈 3、6、2 全部加入後倒著移除：路段只會合併，移除之前的 Max 依序是第 3、2、1 次加入後的答案')
    U, x0, y = 68, 50, 96
    at = lambda v: x0 + v * U
    pts = sorted(P + [0, X])
    bars = {a: s.cell(at(a) + 19, y - 17, (b - a) * U - 38, 34, b - a, 'black', fs=19, rx=5) for a, b in zip(pts, pts[1:])}
    ghost = {}      # 剛移除的紅綠燈原本的位置
    for v in P:
        ghost[v] = s.g(at(v), y).hide()
        ghost[v].circle(0, 0, 14, fill=C.WHITE, stroke=C.R, sw=1.6, dash='3 3')
        ghost[v].mono(0, 0, v, fs=15, fill=C.RM, fw=600)
    node = {v: _node(s, at(v), y, v, v in (0, X)) for v in pts}
    L = s.pointer(at(0), y - 20, 'prv', up=False, color=C.T, fs=15).hide()
    R = s.pointer(at(X), y - 20, 'nxt', up=False, color=C.T, fs=15).hide()
    span = s.brace(at(0), at(X), y + 24, '3 - 0 = 3', color=C.O, fs=16, mono=True, fw=700, sw=1.8).hide()

    cw, gx, tx = 62, 18, 116
    s.label(20, 211, '加入順序', fs=14, fill=C.MUTED, anchor='start')
    s.mono(20 + 28, 263, 'ans', fs=15, fill=C.MUTED)
    for i in range(3):
        s.label(tx + i * (cw + gx) + cw / 2, 176, f'第 {i + 1} 次', fs=14, fill=C.MUTED)
    order = [s.cell(tx + i * (cw + gx), 190, cw, 42, v, 'idle', fs=19) for i, v in enumerate(P)]
    out = [s.cell(tx + i * (cw + gx), 242, cw, 42, '', 'ghost', fs=19) for i in range(3)]
    vm = s.var(420, 216, 'Max', '', w=64, h=42, fs=17, namew=44, style='idle')
    s.step('街道長 8，這是三組紅綠燈全部加入之後的樣子。圓圈是分隔點，深色的 0 與 8 是街道兩端。長條是路段，數字是長度。要從最後加入的往回處理。')

    m = len(pts)
    prv, nxt = [j - 1 for j in range(m)], [j + 1 for j in range(m)]
    seg = {a: b - a for a, b in zip(pts, pts[1:])}      # 目前的路段：左端 → 長度

    def paint():
        for a, d in seg.items():
            bars[a].style('soft' if d == Max else 'black')

    Max = max(seg.values())
    paint()
    vm.set(Max, 'soft')
    s.step(f'先求出全部加入之後的最長路段。四段的長度是 {"、".join(str(d) for d in seg.values())}，最長的是紫色的 {Max}，`Max` = {Max}。')
    ans = [0] * 3
    for i in (2, 1, 0):
        left = [v for v in P[:i + 1]]
        paint()
        L.hide()
        R.hide()
        span.hide()
        for g in ghost.values():
            g.hide()
        vm.set(style='soft')
        order[i].style('soft')
        s.phase(420)
        ans[i] = Max
        fly = s.cell(420 + 44, 216, 62, 42, Max, 'ok', fs=19).hide()
        s.phase(30)
        fly.show()
        s.phase(30)
        fly.move(out[i].x, out[i].y)
        now = '三組紅綠燈都在' if i == 2 else f'只有 {" 和 ".join(map(str, left))}'
        s.step(f'現在街道上{now}，正是第 {i + 1} 次加入之後的樣子。所以目前的 `Max` = {Max} 就是第 {i + 1} 次的答案。')
        if i == 0:
            break
        v = P[i]
        j = bisect_left(pts, v)
        a, b = pts[prv[j]], pts[nxt[j]]
        order[i].style('bad')
        node[v].style('bad')
        s.phase(520)
        L.move(at(a)).show()
        R.move(at(b)).show()
        s.phase(620)
        node[v].hide()
        ghost[v].show()
        bars[v].hide()
        bars[a].resize(w=(b - a) * U - 38).text(b - a).style('warm')
        order[i].style('dim')
        d = seg.pop(v)
        old = seg[a]
        seg[a] = b - a
        assert seg[a] == old + d > max(old, d)
        nxt[prv[j]], prv[nxt[j]] = nxt[j], prv[j]
        s.phase(520)
        span.p.set(d=f'M{num(at(a))} {y + 24} v8 H{num(at(b))} v-8')
        span.t.set(text=f'{b} - {a} = {b - a}', x=(at(a) + at(b)) / 2)
        span.show()
        up, before = b - a > Max, Max
        Max = max(Max, b - a)
        assert Max == max(seg.values())
        if up:
            s.phase(420)
            vm.set(Max, 'warm')
        s.step(f'移除第 {i + 1} 次加入的 {v}。它的左右相鄰分隔點是 {a} 與 {b}，兩段合併成 {b - a}，'
               + (f'比 `Max` = {before} 長，`Max` 更新為 {Max}。' if up else f'沒有比 `Max` = {before} 長，`Max` 不變。'))
    assert ans == ANS
    for c in order:
        c.style('idle')
    paint()
    vm.set(style='idle')
    for a in seg:
        bars[a].style('black')
    s.step(f'三次的答案都記錄完，依照加入的順序輸出 {" ".join(map(str, ans))}，與範例相同。')
    return s


def link():
    pts = sorted(P + [0, X])
    j = pts.index(2)
    s = Scene('五個分隔點 0、2、3、6、8 的雙向鏈結串列：移除索引 1 的 2 之後，nxt[0] 由 1 改成 2，prv[2] 由 1 改成 0，左右兩邊直接相連')
    size, gap, x0 = 46, 66, 128
    left = lambda i: x0 + i * (size + gap)
    mid = lambda i: left(i) + size / 2
    for q, (y, title) in enumerate(((44, '移除 2 之前'), (228, '移除 2 之後'))):
        s.label(20, y + size / 2, title, fs=15, fw=700, anchor='start')
        for i, v in enumerate(pts):
            c = _node(s, mid(i), y + size / 2, v, v in (0, X), r=size / 2, fs=19)
            if q and i == j:
                c.style('ghost')
        for i in range(len(pts) - 1):
            if q and i in (j - 1, j):
                continue
            a, b = left(i) + size + 6, left(i + 1) - 6
            s.arrow(a, y + size / 2 - 8, b, y + size / 2 - 8, stroke=C.V, sw=2)
            s.arrow(b, y + size / 2 + 8, a, y + size / 2 + 8, stroke=C.T, sw=2)
    y = 44
    s.label(20, y + size + 18, 's 的索引', fs=13, fill=C.MUTED, anchor='start')
    for i in range(len(pts)):
        s.mono(mid(i), y + size + 18, i, fs=14, fill=C.MUTED)
    s.mono((mid(0) + mid(1)) / 2, y - 14, f'nxt[{j - 1}] = {j}', fs=15, fill=C.V, fw=600)
    s.mono((mid(1) + mid(2)) / 2, y + size + 40, f'prv[{j + 1}] = {j}', fs=15, fill=C.T, fw=600)
    s.line((mid(1) + mid(2)) / 2, y + size / 2 + 14, (mid(1) + mid(2)) / 2, y + size + 30, stroke=C.TM, sw=1.2, dash='3 3')
    s.line((mid(0) + mid(1)) / 2, y - 5, (mid(0) + mid(1)) / 2, y + size / 2 - 14, stroke=C.VM, sw=1.2, dash='3 3')
    s.line(20, 150, mid(4) + size / 2, 150, stroke=C.LINE, dash='4 5')
    y = 228
    s.arrow(mid(j - 1) + 8, y - 5, mid(j + 1) - 8, y - 5, stroke=C.V, sw=2.6, bend=44, head=9)
    s.arrow(mid(j + 1) - 8, y + size + 5, mid(j - 1) + 8, y + size + 5, stroke=C.T, sw=2.6, bend=44, head=9)
    s.mono(mid(j), y - 42, f'nxt[{j - 1}] = {j + 1}', fs=15, fill=C.V, fw=700)
    s.mono(mid(j), y + size + 42, f'prv[{j + 1}] = {j - 1}', fs=15, fill=C.T, fw=700)
    return s
