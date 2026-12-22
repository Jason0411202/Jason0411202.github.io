from viz import *

W0, H0 = 3, 5          # 範例：寬 3、高 5


def _options(dp, i, j):
    """寬 i、高 j 的第一刀的所有切法：(方向, k, 第一塊, 第二塊, 總步數)，順序與 AC 程式相同。"""
    out = [('直切', k, (k, j), (i - k, j)) for k in range(1, i // 2 + 1)] + \
          [('橫切', k, (i, k), (i, j - k)) for k in range(1, j // 2 + 1)]
    return [(d, k, p, q, dp[p] + dp[q] + 1) for d, k, p, q in out]


def _solve(a, b):
    dp = {}
    for i in range(1, a + 1):
        for j in range(1, b + 1):
            dp[i, j] = 0 if i == j else min(o[4] for o in _options(dp, i, j))
    return dp


DP = _solve(6, 5)
assert DP[W0, H0] == 3 and DP[6, 5] == 4


def _best(i, j):
    """第一個達到最小值的切法。"""
    return next(o for o in _options(DP, i, j) if o[4] == DP[i, j])


def _cuts(i, j, x=0, y=0):
    """依最佳切法一路切完，依序回傳每一刀 (x1, y1, x2, y2) 與最後的正方形 (x, y, 邊長)，單位是格。"""
    if i == j:
        return [], [(x, y, i)]
    d, k, p, q, _ = _best(i, j)
    line = (x + k, y, x + k, y + j) if d == '直切' else (x, y + k, x + i, y + k)
    a, sa = _cuts(*p, x, y)
    b, sb = _cuts(*q, *((x + k, y) if d == '直切' else (x, y + k)))
    return [line] + a + b, sa + sb


assert len(_cuts(W0, H0)[0]) == 3 and sorted(s for *_, s in _cuts(W0, H0)[1]) == [1, 1, 2, 3]


def _rect(s, x, y, i, j, u, style='plain', lines=(), fs=15):
    """寬 i、高 j 的長方形，虛線是 1 × 1 的格線；lines 是寫在中間的字，一項一行（存在 g.words，切開時可以先收起）。"""
    fill, stroke, tx, sw = STYLES[style]
    g = s.g(x, y, op=1)
    g.words = []
    g.rect(0, 0, i * u, j * u, fill=fill, stroke=stroke, sw=sw)
    grid = C.LINE2 if style in ('plain', 'idle') else stroke
    for k in range(1, i):
        g.line(k * u, 0, k * u, j * u, stroke=grid, sw=0.9, op=0.5, dash='3 4')
    for k in range(1, j):
        g.line(0, k * u, i * u, k * u, stroke=grid, sw=0.9, op=0.5, dash='3 4')
    for q, v in enumerate(lines):
        w = min(tw(v, fs) + 6, i * u - 5)
        cy = j * u / 2 + (q - (len(lines) - 1) / 2) * (fs + 5)
        g.words += [g.rect(i * u / 2 - w / 2, cy - fs * 0.62, w, fs * 1.24, fill=fill, stroke='none', sw=0, op=1),
                    g.label(i * u / 2, cy, v, fs=fs, fill=tx, fw=600, mono=v.isascii(), op=1)]
    return g


def _tokens(s, cx, y, items, fs=17, gap=9):
    """一列文字，items 是 (文字, 顏色)，整列以 cx 置中。"""
    g = s.g(0, 0, op=1)
    x = cx - (sum(tw(v, fs) for v, _ in items) + gap * (len(items) - 1)) / 2
    for v, color in items:
        g.mono(x, y, v, fs=fs, anchor='start', fw=700, fill=color)
        x += tw(v, fs) + gap
    return g


def _sum(s, cx, y, opt, best, fs=17):
    """總步數的算式：兩塊的步數與兩塊同色，紫色的 1 是這一刀。"""
    _, _, p, q, tot = opt
    end = C.G if best else C.INK3
    return _tokens(s, cx, y, [(str(DP[p]), C.O), ('+', C.INK3), (str(DP[q]), C.O if p == q else C.T), ('+', C.INK3), ('1', C.V), ('=', C.INK3), (str(tot), end)], fs)


def _split(s, x, y, i, j, u, opt, gap=12, over=8, fs=15, steps=True):
    """把長方形依 opt 切成兩塊，橙色是第一塊，青色是第二塊（兩塊相同時都用橙色），中間的紫線是這一刀。"""
    d, k, p, q, _ = opt

    def lab(c):
        if not steps:
            return (f'{c[0]}×{c[1]}',)
        return (f'{c[0]}×{c[1]}，{DP[c]} 步',) if c[1] * u < 2 * fs + 12 else (f'{c[0]}×{c[1]}', f'{DP[c]} 步')

    g = s.g(x, y, op=1)
    st = 'warm' if p == q else 'teal'
    _rect(g, 0, 0, *p, u, 'warm', lab(p), fs)
    if d == '直切':
        _rect(g, k * u + gap, 0, *q, u, st, lab(q), fs)
        g.line(k * u + gap / 2, -over, k * u + gap / 2, j * u + over, stroke=C.V, sw=3.2, cap='round')
    else:
        _rect(g, 0, k * u + gap, *q, u, st, lab(q), fs)
        g.line(-over, k * u + gap / 2, i * u + over, k * u + gap / 2, stroke=C.V, sw=3.2, cap='round')
    return g


def first():
    """寬 3、高 5 的三種第一刀，總步數是兩塊各自的步數再加 1。"""
    s = Scene('寬 3、高 5 的長方形有三種第一刀：直切成 1×5 與 2×5 共 8 步，橫切成 3×1 與 3×4 共 6 步，橫切成 3×2 與 3×3 共 3 步，最少是 3 步')
    u, y, x = 40, 42, 0
    opts = _options(DP, W0, H0)
    assert [o[4] for o in opts] == [8, 6, 3]
    for o in opts:
        d, k, p, q, tot = o
        best = tot == DP[W0, H0]
        w = W0 * u + (12 if d == '直切' else 0)
        _split(s, x, y, W0, H0, u, o)
        mid = x + w / 2
        s.label(mid, 6, f'{d} k = {k}', fs=16, fw=700, fill=C.V)
        _sum(s, mid, y + H0 * u + 42, o, best)
        if best:
            s.label(mid + 82, y + H0 * u + 42, '最少', fs=15, fw=700, fill=C.G)
        x += w + 92
    return s


def _tag(s, x, y, v, color=C.V):
    """第幾刀的圓形編號。"""
    return s.cell(x - 11, y - 11, 22, 22, v, 'on' if color == C.V else 'badfill', 14, 11)


def run():
    """逐格填表，右邊畫出目前的長方形與切法；最後依照表格把 3 × 5 真的切完。"""
    s = Scene('逐格計算寬 i、高 j 的長方形的最少步數，每一格枚舉第一刀並取最小值；寬 3、高 5 得到 3，再依照最小值的來源切三刀，得到四個正方形')
    t = s.table(0, 0, [['' for _ in range(H0)] for _ in range(W0)], w=50, h=42, gap=12, gapy=12, style='ghost', fs=19, headfs=15,
                rows=[f'寬 {i}' for i in range(1, W0 + 1)], cols=[f'高 {j}' for j in range(1, H0 + 1)])
    u, gap = 34, 12
    mid, floor = t.right + 122, t.y + 5 * u + gap - 8       # 右圖的中線與底線
    val, held = {}, []

    def base():
        for i in range(1, W0 + 1):
            for j in range(1, H0 + 1):
                t[i, j].style('ok' if i == j else 'plain' if (i, j) in val else 'ghost')

    def clear():
        for g in held:
            g.hide()
        held.clear()
        base()

    def write(i, j, v):
        val[i, j] = v
        t[i, j].text(v)

    def look(i, j, o, hold=0):
        """寬 i、高 j 採用切法 o：右邊畫出切開的兩塊與算式，表格標出對應的兩格；hold 是寫上結果之前停留的時間。"""
        clear()
        d, k, p, q, tot = o
        w, h = i * u + gap * (d == '直切'), j * u + gap * (d == '橫切')
        held.append(_split(s, mid - w / 2, floor - h, i, j, u, o, gap, fs=14, steps=False))
        held.append(s.label(mid, floor + 32, f'寬 {i}、高 {j}：{d} k = {k}', fs=15, fw=600, fill=C.V, op=1))
        held.append(_sum(s, mid, floor + 60, o, tot == DP[i, j]))
        t[p].style('warm')
        if q != p:
            t[q].style('teal')
        t[i, j].style('on')
        if hold:
            s.phase(hold)
        if tot < val.get((i, j), 99):
            write(i, j, tot)

    def fill(cells, hold=760):
        """連續填好幾格，每一格只畫出步數最少的切法。"""
        for n, (i, j) in enumerate(cells):
            if n:
                s.phase(hold)
            look(i, j, _best(i, j))
            assert val[i, j] == DP[i, j]

    for i in range(1, W0 + 1):
        write(i, i, 0)
    base()
    x0, y0 = mid - W0 * u / 2, floor - H0 * u
    held += [_rect(s, x0, y0, W0, H0, u, 'soft'),
             s.label(mid, floor + 20, f'寬 {W0}', fs=15, fill=C.V, fw=600, op=1),
             s.label(x0 - 12, floor - H0 * u / 2, f'高 {H0}', fs=15, fill=C.V, fw=600, anchor='end', op=1),
             t.frame(W0, H0, W0, H0, dash='6 4')]
    s.step('每一格是寬 i、高 j 的長方形切成正方形的最少步數，目標是右邊寬 3、高 5 的長方形。寬與高相等時已經是正方形，步數是 0。')

    look(1, 2, _best(1, 2), 900)
    s.step('寬 1、高 2 只能橫切成兩個 1×1。橙色的格子就是 1×1 的步數 0，兩塊相加再加上這一刀，0 + 0 + 1 = 1。')
    fill([(1, 3), (1, 4), (1, 5)])
    assert [DP[1, j] for j in range(1, 6)] == [0, 1, 2, 3, 4]
    s.step('寬 1 的其他格子相同。畫面是高 5：切下一個橙色的 1×1，剩下青色的 1×4 還要 3 步，所以是 0 + 3 + 1 = 4。')

    look(2, 1, _best(2, 1), 900)
    s.step('輪到寬 2。高 1 只能直切成兩個 1×1，對應的格子在同一行的上方，步數是 0 + 0 + 1 = 1。')
    tries = _options(DP, 2, 3)
    assert [(o[0], o[4]) for o in tries] == [('直切', 5), ('橫切', 2)]
    look(2, 3, tries[0], 900)
    s.step('寬 2、高 3 有兩種第一刀。先試直切：兩塊都是 1×3，各要 2 步，2 + 2 + 1 = 5，暫時記為 5。')
    look(2, 3, tries[1], 900)
    s.step('再試橫切：橙色的 2×1 要 1 步，青色的 2×2 是 0 步，1 + 0 + 1 = 2。比 5 少，改記為 2。')
    fill([(2, 4), (2, 5), (3, 1), (3, 2), (3, 4)])
    s.step('其他格子依序填完，畫面只顯示步數最少的切法。用到的格子都在同一行的上方或同一列的左邊，輪到某一格時都已經算好。')

    tries = _options(DP, W0, H0)
    assert [(o[0], o[1], o[4]) for o in tries] == [('直切', 1, 8), ('橫切', 1, 6), ('橫切', 2, 3)]
    look(W0, H0, tries[0], 900)
    s.step('最後是寬 3、高 5，有三種第一刀。直切 k = 1：1×5 要 4 步，2×5 要 3 步，4 + 3 + 1 = 8，暫時記為 8。')
    look(W0, H0, tries[1], 900)
    s.step('橫切 k = 1：3×1 要 2 步，3×4 要 3 步，2 + 3 + 1 = 6。比 8 少，改記為 6。')
    look(W0, H0, tries[2], 900)
    assert val == {(i, j): DP[i, j] for i in range(1, W0 + 1) for j in range(1, H0 + 1)}
    s.phase(500)
    t[W0, H0].style('okfill')
    s.step('橫切 k = 2：3×2 要 2 步，3×3 是 0 步，2 + 0 + 1 = 3。比 6 少，改記為 3。三種切法都試過了，答案是 3。')

    # 依照每一格最小值的來源，把 3 × 5 真的切完
    clear()
    lines, squares = _cuts(W0, H0)
    assert len(lines) == DP[W0, H0] and sum(q * q for *_, q in squares) == W0 * H0
    x0, y0 = mid - W0 * u / 2, t.y - 8
    pieces = {(0, 0, W0, H0): _rect(s, x0, y0, W0, H0, u, 'soft', (f'{W0}×{H0}',), 14)}
    where = {(0, 0, W0, H0): (x0, y0)}
    todo = [(0, 0, W0, H0)]
    caps = ['依照表格的結果實際切割。3×5 的 3 來自橫切 k = 2，所以第 1 刀分成 3×2 與 3×3。綠色的 3×3 已經是正方形。',
            '3×2 的 2 來自直切 k = 1，所以第 2 刀分成 1×2 與 2×2。2×2 也是正方形。',
            '1×2 的 1 來自橫切 k = 1，第 3 刀分成兩個 1×1。四塊都是正方形，一共 3 刀，與表格的答案相同。']
    for done, (g, cap) in enumerate(zip((46, 28, 12), caps), 1):
        now = x, y, i, j = todo.pop()
        d, k, p, q, _ = _best(i, j)
        px, py = where[now]
        base()
        t[p].style('warm')
        if q != p:
            t[q].style('teal')
        t[i, j].style('on')
        for w in pieces[now].words:
            w.hide()
        if d == '直切':
            ln = s.line(px + k * u, py - 9, px + k * u, py + j * u + 9, stroke=C.V, sw=3.2, cap='round', op=1)
        else:
            ln = s.line(px - 9, py + k * u, px + i * u + 9, py + k * u, stroke=C.V, sw=3.2, cap='round', op=1)
        s.phase(900)
        pieces[now].hide()
        for n, c in enumerate((p, q)):
            dx, dy = (k * n, 0) if d == '直切' else (0, k * n)
            kid = (x + dx, y + dy, *c)
            where[kid] = (px + dx * u, py + dy * u)
            pieces[kid] = _rect(s, *where[kid], *c, u, 'ok' if c[0] == c[1] else 'soft', (f'{c[0]}×{c[1]}',), 14)
            if c[0] != c[1]:
                todo.append(kid)
        s.phase(120)
        # kid 是第二塊，往右或往下移開；紫線停在兩塊的正中間，旁邊標上第幾刀
        qx, qy = where[kid]
        if d == '直切':
            pieces[kid].move(qx + g, qy)
            ln.set(x1=qx + g / 2, x2=qx + g / 2)
            _tag(s, qx + g / 2, py - 21, done)
        else:
            pieces[kid].move(qx, qy + g)
            ln.set(y1=qy + g / 2, y2=qy + g / 2)
            _tag(s, px - 21, qy + g / 2, done)
        if done == len(lines):
            s.phase(700)
            base()
            t[W0, H0].style('okfill')
        s.step(cap)
    assert not todo
    return s


def greedy():
    """寬 6、高 5：每次切下最大的正方形需要 5 刀，最佳切法只要 4 刀。"""
    s = Scene('寬 6、高 5 的長方形：左圖每次切下最大的正方形，先切下 5×5，剩下的 1×5 還要 4 刀，共 5 刀；右圖先橫切成 6×2 與 6×3，再切成三個 2×2 與兩個 3×3，共 4 刀')
    a, b, u, y = 6, 5, 36, 40

    def cut_greedy(i, j, x=0, y=0):
        if i == j:
            return [], [(x, y, i)]
        if i > j:
            ln, sq = cut_greedy(i - j, j, x + j, y)
            return [(x + j, y, x + j, y + j)] + ln, [(x, y, j)] + sq
        ln, sq = cut_greedy(i, j - i, x, y + i)
        return [(x, y + i, x + i, y + i)] + ln, [(x, y, i)] + sq

    for x0, name, (cuts, sqs), color, style in ((0, '每次切下最大的正方形', cut_greedy(a, b), C.R, 'bad'), (316, '最佳切法', _cuts(a, b), C.G, 'ok')):
        n = len(cuts)
        assert n == (5 if color == C.R else DP[a, b] == 4 and 4) and sum(q * q for *_, q in sqs) == a * b
        s.label(x0 + a * u / 2, 0, name, fs=16, fw=700)
        for x, yy, q in sqs:
            s.rect(x0 + x * u, y + yy * u, q * u, q * u, fill=C.PAPER, stroke='none', sw=0)
            if q > 1:
                s.mono(x0 + (x + q / 2) * u, y + (yy + q / 2) * u, f'{q}×{q}', fs=16, fw=600, fill=C.INK3)
        s.rect(x0, y, a * u, b * u, fill='none', stroke=C.INK3, sw=2)
        for m, (x1, y1, x2, y2) in enumerate(cuts, 1):
            s.line(x0 + x1 * u, y + y1 * u, x0 + x2 * u, y + y2 * u, stroke=C.V, sw=3, cap='round')
        for m, (x1, y1, x2, y2) in enumerate(cuts, 1):
            if x1 == x2:
                _tag(s, x0 + x1 * u, y + (y1 * u - 16 if y1 == 0 else y2 * u + 16), m)
            else:
                _tag(s, x0 + (x2 * u + 18 if x1 else -18), y + y1 * u, m)
        s.label(x0 + a * u / 2, y + b * u + 46, f'{n} 刀', fs=18, fw=700, fill=color)
    return s
