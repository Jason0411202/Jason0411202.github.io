from itertools import product

from viz import *

X = [1, 2, 1, 3]
VALS = sorted(set(X))
AT = {v: [i for i, q in enumerate(X) if q == v] for v in VALS}  # 每個數值出現的索引
WAYS = [frozenset(i for i in way if i is not None) for way in product(*[[None] + AT[v] for v in VALS])]
# 直接列舉全部 2^n 種位置的組合，核對挑法恰好是元素互不相同的那些
assert set(WAYS) == {frozenset(i for i in range(4) if m >> i & 1) for m in range(16)
                     if len({X[i] for i in range(4) if m >> i & 1}) == bin(m).count('1')}
assert len(WAYS) == len(set(WAYS)) == 12 and len(WAYS) - 1 == 11


def choices():
    s = Scene('範例每個數值的選項各成一欄：值 1 有不挑、索引 0、索引 2 三格，值 2 與值 3 各有兩格；每欄選一格，共 3 × 2 × 2 = 12 種')
    pick = {1: 2, 2: None, 3: 3}
    x0, w, h, dx, y0 = 40, 118, 38, 176, 34
    pts = []
    for k, v in enumerate(VALS):
        x = x0 + k * dx
        s.label(x + w / 2, 12, f'值 {v}', fs=16, fw=700)
        for j, i in enumerate([None] + AT[v]):
            on = pick[v] == i
            s.cell(x, y0 + j * (h + 6), w, h, '不挑' if i is None else f'索引 {i}', 'on' if on else 'idle', fs=16)
            if on:
                pts.append((x, x + w, y0 + j * (h + 6) + h / 2))
        s.label(x + w / 2, y0 + 3 * (h + 6) + 14, f'{len(AT[v]) + 1} 種', fs=16, fw=700, fill=C.O)
        if k:
            s.mono(x - (dx - w) / 2, y0 + 3 * (h + 6) + 14, '×', fs=18, fw=700, fill=C.O)
    s.label(x0 + 3 * dx - (dx - w) / 2 + 4, y0 + 3 * (h + 6) + 14, f'= {len(WAYS)} 種', fs=17, fw=700, fill=C.O, anchor='start')
    for (_, a, y1), (b, _, y2) in zip(pts, pts[1:]):
        s.line(a, y1, b, y2, stroke=C.V, sw=2.2)
    y = y0 + 3 * (h + 6) + 62
    s.label(x0, y + 24, '挑出的位置', fs=15, anchor='start', fw=500)
    a = s.arr(x0 + dx, y, X, size=48, gap=8, first=0, style='dim')
    got = [i for i in pick.values() if i is not None]
    for i in got:
        a[i].style('soft')
    s.arrow(a.cx(3) + 36, y + 24, a.cx(3) + 66, y + 24, stroke=C.V, sw=2)
    s.label(a.cx(3) + 78, y + 24, '子序列 ' + ' '.join(str(X[i]) for i in sorted(got)), fs=16, fw=700, anchor='start', fill=C.V)
    return s


def run():
    n, srt = len(X), sorted(X)
    s = Scene('範例 1 2 1 3 的挑法由 1 種開始，依序乘上值 1、2、3 的選擇數 3、2、2，變成 3、6、12 種，扣掉空子序列後是 11 種')
    s.label(34, 8, '原本的陣列', fs=14, fill=C.MUTED, anchor='start')
    a = s.arr(34, 28, X, size=44, gap=6, first=0)
    s.label(330, 8, '排序後的 x', fs=14, fill=C.MUTED, anchor='start')
    b = s.arr(330, 28, srt, size=44, gap=6, first=0)
    pi = b.pointer(0, 'i', color=C.V)
    pj = b.pointer(1, 'j', color=C.T).hide()
    f = b.frame(0, 0).hide()
    # 每一組四格是一種挑法：欄是值 1 的三種選擇，列是值 2 與值 3 的選擇
    cw, cg, colw, y0, rowh = 26, 2, 142, 150, 38

    def chip(sel, x, y):
        g = s.g(x, y)
        g.box = g.rect(-4, -4, 4 * cw + 3 * cg + 8, cw + 8, fill=C.WHITE, stroke=C.LINE2, sw=1.2, rx=6)
        g.cs = [g.cell(i * (cw + cg), 0, cw, cw, X[i] if i in sel else '', 'soft' if i in sel else 'dim', fs=16, rx=4) for i in range(n)]
        return g

    chips = {frozenset(): chip(frozenset(), 38, y0)}
    pos = {frozenset(): (0, 0)}
    vc = s.var(520, 152, '選擇數', '', w=56, namew=62, style='idle')
    va = s.var(520, 200, 'ans', 1, w=56, namew=62, style='idle')
    vo = s.var(520, 248, '輸出', 11, w=56, namew=62, style='ok').hide()
    s.step('下方每一組四格是一種挑法，對應原本的四個位置，有顏色的格子代表挑出。一開始還沒有考慮任何數值，只有「什麼都不挑」1 種，所以 `ans` = 1。')
    i, ans, rows = 0, 1, 1
    while i < n:
        j = i
        while j < n and srt[j] == srt[i]:
            j += 1
        v, c = srt[i], j - i
        assert c == len(AT[v])
        # 第一步：找出這一段
        for g in chips.values():
            for q in g.cs:
                if q.st == 'warm':
                    q.style('soft')
        va.set(style='idle')
        vc.set('', 'idle')
        a.style(0, n - 1, 'idle')
        b.style(0, n - 1, 'idle')
        b.style(0, i - 1, 'dim')
        f.hide()
        pj.hide()
        b.point(pi, i)
        b.point(pj, i)
        s.phase(420)
        pj.show()
        for t in range(i, j):
            b[t].style('soft')
            b.point(pj, t + 1)
            s.phase(380)
        b.fit(f, i, j - 1)
        for p in AT[v]:
            a[p].style('soft')
        vc.set(c + 1, 'warm')
        where = '、'.join(f'索引 {p}' for p in AT[v])
        s.step(f'`i` = {i}，`j` 往右走到第一個不同的值，停在 {j}。值 {v} 出現 {j} - {i} = {c} 次，也就是左上的{where}。'
               f'可以不挑，或挑其中一個，共 {c + 1} 種選擇。')
        # 第二步：每種挑法各自複製
        old = dict(pos)
        news = []
        for q, p in enumerate(AT[v], 1):
            for sel, (cx, cy) in old.items():
                t = sel | {p}
                pos[t] = (cx + q, cy) if v == VALS[0] else (cx, cy + rows)
                x1, y1 = 38 + cx * colw, y0 + cy * rowh
                g = chips[t] = chip(sel, x1, y1).hide()
                news.append((g, t, p))
        s.phase(30)
        for g, t, p in news:
            g.show().move(38 + pos[t][0] * colw, y0 + pos[t][1] * rowh)
        s.phase(620)
        for g, t, p in news:
            g.cs[p].style('warm').text(X[p])
        if v != VALS[0]:
            rows *= 2
        prev, ans = ans, ans * (c + 1)
        va.set(ans, 'warm')
        assert ans == len(chips)
        if v == VALS[0]:
            cap = f'原本的 1 種保持不變，代表不挑值 {v}；另外複製兩份，分別挑橙色的索引 0 與索引 2。`ans` = {prev} × {c + 1} = {ans}。'
        else:
            cap = f'原本的 {prev} 種保持不變，代表不挑值 {v}；整批再複製一份，每一種都加挑橙色的索引 {AT[v][0]}。`ans` = {prev} × {c + 1} = {ans}。'
        s.step(cap)
        i = j
    assert set(chips) == set(WAYS) and ans == 12
    for sel, g in chips.items():
        for q in g.cs:
            if q.st != 'dim':
                q.style('ok')
        g.box.set(stroke=C.G if sel else C.R, sw=1.6)
    empty = chips[frozenset()]
    empty.box.set(fill=C.RL)
    s.mark(38 + 4 * cw + 3 * cg + 6, y0 - 4, False, r=9)
    a.style(0, n - 1, 'idle')
    b.style(0, n - 1, 'idle')
    f.hide()
    pi.hide()
    pj.hide()
    vc.set('', 'idle')
    va.set(style='idle')
    vo.show()
    s.step('12 種挑法都列出來了。左上角紅色的那一種什麼都沒挑，是空子序列，題目不計算，所以輸出 12 - 1 = 11。')
    return s
