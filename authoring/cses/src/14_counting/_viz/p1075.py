"""1075 Counting Permutations：指定某些相鄰事件必定發生，把數字黏成塊，再用排容原理把壞的排列抵消。"""
from itertools import combinations, permutations
from math import comb, factorial

from viz import C, Scene

N = 5


def _events(p):
    """排列 p 中發生的事件：i 與 i+1 相鄰時收進 i。"""
    return {min(a, b) for a, b in zip(p, p[1:]) if abs(a - b) == 1}


def _runs(S):
    """事件編號切成連續的幾段。"""
    out = []
    for e in sorted(S):
        if out and out[-1][-1] == e - 1:
            out[-1].append(e)
        else:
            out.append([e])
    return out


def _blocks(n, S):
    """選中的事件把 1 到 n 黏成的塊。"""
    out = [[1]]
    for i in range(2, n + 1):
        if i - 1 in S:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def _force(n, S):
    return sum(S <= _events(p) for p in permutations(range(1, n + 1)))


def _solve(n):
    """與程式相同，回傳每個 k 的 (各個 b 的值, ways, 這一項) 與答案。"""
    ans, rows = factorial(n), []
    for k in range(1, n):
        parts = [comb(k - 1, b - 1) * comb(n - k, b) * 2 ** b for b in range(1, min(k, n - k) + 1)]
        term = factorial(n - k) * sum(parts)
        ans += -term if k % 2 else term
        rows.append((parts, sum(parts), term))
    return rows, ans


for _n in range(1, 8):
    assert _solve(_n)[1] == sum(not _events(p) for p in permutations(range(1, _n + 1)))
assert _solve(N)[1] == 14
for _S in ({1}, {1, 2}, {1, 3}, {1, 2, 4}, {1, 2, 3, 4}):
    assert _force(N, _S) == factorial(N - len(_S)) * 2 ** len(_runs(_S))


def links():
    n, S = 6, {1, 2, 4}
    B = _blocks(n, S)
    assert B == [[1, 2, 3], [4, 5], [6]] and _force(n, S) == 24 == factorial(3) * 2 ** 2
    s = Scene('n = 6，選中事件 E1、E2、E4，數字黏成 1 2 3、4 5、6 三塊；三塊有 6 種排法，前兩塊各有正反兩種方向，共 24 種排列')
    cols = {1: ('pale', C.V), 4: ('teal', C.T), 6: ('warm', C.O)}
    x0, z, d = 30, 42, 66
    for i in range(1, n):
        on = i in S
        a, b = x0 + (i - 1) * d + z, x0 + i * d
        s.line(a, 64, b, 64, stroke=C.INK if on else C.LINE2, sw=5 if on else 1.6, dash=None if on else '4 4')
        s.label((a + b) / 2, 30, 'E' + '₁₂₃₄₅'[i - 1], fs=16, fill=C.INK if on else C.FAINT, fw=700 if on else 400)
    for q in B:
        for v in q:
            s.cell(x0 + (v - 1) * d, 64 - z / 2, z, z, v, cols[q[0]][0], fs=19)
    for q in B:
        a, b = x0 + (q[0] - 1) * d, x0 + (q[-1] - 1) * d + z
        s.brace(a, b, 92, f'{len(q)} 個數一塊' if len(q) > 1 else '單獨一塊', color=cols[q[0]][1], fs=14)
    x = x0 + n * d + 16
    s.label(x, 36, '3 塊任意排列：3! = 6', fs=16, fill=C.INK3, anchor='start', fw=600)
    s.label(x, 64, '兩塊各有正反方向：2 × 2 = 4', fs=16, fill=C.INK3, anchor='start', fw=600)
    s.label(x, 92, '共 6 × 4 = 24 種', fs=16, fill=C.V, anchor='start', fw=700)
    demo = [[1, 2, 3, 4, 5, 6], [5, 4, 6, 1, 2, 3], [6, 3, 2, 1, 5, 4]]
    s.label(x0, 158, '其中三種：', fs=14, fill=C.MUTED, anchor='start')
    for k, p in enumerate(demo):
        assert S <= _events(p)
        for i, v in enumerate(p):
            q = next(q for q in B if v in q)
            s.cell(x0 + 86 + k * 206 + i * 29, 143, 28, 30, v, cols[q[0]][0], fs=15, rx=3)
    return s


def sign():
    s = Scene('排列 2 1 3 4 5 發生 3 個事件，在 8 個子集合中各被計入一次，1 - 3 + 3 - 1 = 0；排列 2 4 1 5 3 沒有發生事件，只在空集合被計入 1 次')
    bad, good = [2, 1, 3, 4, 5], [2, 4, 1, 5, 3]
    ev = sorted(_events(bad))
    assert ev == [1, 3, 4] and not _events(good)
    name = lambda i: 'E' + '₁₂₃₄₅'[i - 1]
    for k, (p, y) in enumerate(((bad, 30), (good, 214))):
        x = 24
        for i, v in enumerate(p):
            s.cell(x + i * 44, y, 38, 38, v, 'bad' if k == 0 else 'ok', fs=18)
        s.label(x + 107, y - 18, '發生 E₁、E₃、E₄' if k == 0 else '沒有發生任何事件', fs=15, fill=C.R if k == 0 else C.G, fw=700)
        if k == 0:
            for i in range(4):
                if abs(p[i] - p[i + 1]) == 1:
                    s.path(f'M{x + i * 44 + 19} {y + 42} q22 16 44 0', stroke=C.R, sw=2.4)
                    s.label(x + i * 44 + 41, y + 64, name(min(p[i], p[i + 1])), fs=15, fill=C.R, fw=700)
    X = 282
    tot = 0
    for t in range(4):
        x = X + t * 108
        subs = list(combinations(ev, t))
        s.label(x + 48, 12, f'選 {t} 個', fs=14, fill=C.MUTED)
        for i, q in enumerate(subs):
            s.pill(x + 48, 40 + i * 32, '、'.join(name(e) for e in q) if q else '空集合', 'plain' if q else 'pale', fs=14, h=26, w=96)
        c = (-1) ** t * len(subs)
        tot += c
        assert abs(c) == comb(3, t)
        s.mono(x + 48, 146, f'{c:+d}', fs=19, fill=C.V if c > 0 else C.R, fw=700)
    assert tot == 0
    s.line(X, 166, X + 420, 166, stroke=C.LINE2, sw=1.4)
    s.label(X + 210, 186, '+1 - 3 + 3 - 1 = 0，全部抵消', fs=16, fill=C.R, fw=700)
    s.pill(X + 48, 233, '空集合', 'pale', fs=14, h=26, w=96)
    s.label(X + 210, 233, '只有這一項，計入 1 次', fs=16, fill=C.G, fw=700)
    return s


def segments():
    n, k, b = 8, 4, 2
    cut, slots = 1, (1, 3)                    # 前 1 個一段、後 3 個一段，放進第 2 與第 4 個空隙
    S, e, run = [], 0, [cut, k - cut]
    for g in range(n - k):
        if g in slots:
            m = run[slots.index(g)]
            S += list(range(e + 1, e + m + 1))
            e += m
        if g < n - 1 - k:
            e += 1
    assert e == n - 1 and len(S) == k and len(_runs(set(S))) == b and S == [2, 5, 6, 7]
    total = sum(len(_runs(set(q))) == b for q in combinations(range(1, n), k))
    assert total == comb(k - 1, b - 1) * comb(n - k, b) == 18
    s = Scene('n = 8 共 7 個事件，選 4 個分成 2 段：先把選中的 4 個切成 1 與 3 兩段，再放進 3 個沒選中的事件形成的 4 個空隙中的 2 個，得到 E2 與 E5 到 E7')
    z = 38
    head = s.label(14, 12, '', fs=16, fill=C.V, anchor='start', fw=700)
    form = s.label(700, 12, '', fs=16, fill=C.INK3, anchor='end', fw=700)
    # 上排：選中的事件
    X = lambda i: 180 + i * 56
    top = [s.cell(X(i), 38, z, z, '', 'on') for i in range(k)]
    t1 = s.label(14, 57, '選中的 4 個', fs=15, fill=C.V, anchor='start', fw=600)
    gaps = [s.line(X(i) + z + 9, 34, X(i) + z + 9, 80, stroke=C.LINE2, sw=2.4, dash='5 4') for i in range(k - 1)]
    # 下排：沒有選中的事件與空隙
    Y = 124
    G = lambda i: 236 + i * 126
    low = [s.cell(G(i), Y, z, z, '', 'black') for i in range(n - 1 - k)]
    t2 = s.label(14, Y + 19, '沒選中的 3 個', fs=15, fill=C.MUTED, anchor='start', fw=600)
    H = lambda i: G(i) - 88
    hole = [s.rect(H(i) + 6, Y + 1, z - 2, z - 2, fill='none', stroke=C.O, sw=1.8, rx=18, dash='4 4', op=1) for i in range(n - k)]
    num = [s.label(H(i) + 24, Y + 58, f'空隙 {i + 1}', fs=14, fill=C.O, op=1) for i in range(n - k)]
    for q in low + hole + num + [t2]:
        q.hide()
    names = [s.label(0, 0, 'E' + '₁₂₃₄₅₆₇'[i], fs=15, fill=C.MUTED, op=1) for i in range(n - 1)]
    for q in names:
        q.hide()
    P = lambda i: 150 + i * 62
    B = _blocks(n, set(S))
    assert B == [[1], [2, 3], [4], [5, 6, 7, 8]] and len(B) == n - k
    chain = [s.line(P(i) + 1, 184, P(i) + 31, 184, stroke=C.V, sw=5, op=1) for i in range(n - 1) if i + 1 in S]
    numbers = [s.cell(P(i) - 31, 168, 32, 32, i + 1, 'pale' if len(next(q for q in B if i + 1 in q)) > 1 else 'plain', fs=16) for i in range(n)]
    for q in chain + numbers:
        q.hide()
    head.set(text='第一步：把選中的事件切成 2 段')
    s.step('n = 8 共有 7 個事件，要從中選 4 個，並且恰好分成 2 段。先只看選中的 4 個，它們之間有 3 個間隔（虛線）。')
    gaps[cut - 1].set(stroke=C.O)
    for i in range(cut, k):
        top[i].move(X(i) + 22)
    gaps[cut - 1].set(x1=X(cut) + 1, x2=X(cut) + 1)
    for i in range(cut, k - 1):
        gaps[i].set(op=0)
    form.set(text='C(3, 1) = 3 種')
    s.step('從 3 個間隔選 1 個切開，就得到 2 段。這裡切在第 1 個間隔，前段 1 個、後段 3 個。切法共有 C(3, 1) = 3 種。')
    gaps[cut - 1].set(op=0)
    for q in low + hole + num + [t2]:
        q.show()
    head.set(text='第二步：把 2 段放進不同的空隙')
    form.set(text='')
    s.step('再看沒選中的 3 個事件（灰色）。它們的兩端與中間共有 4 個空隙，每一段要放進其中一個空隙。')
    # 把兩段移到空隙
    seq, x = [], 60
    groups = [top[:cut], top[cut:]]
    for g in range(n - k):
        if g in slots:
            for c in groups[slots.index(g)]:
                seq.append((c, True))
        if g < n - 1 - k:
            seq.append((low[g], False))
    for h_, t in ((hole[i], num[i]) for i in slots):
        h_.set(fill=C.OL)
    form.set(text='C(4, 2) = 6 種')
    s.step('從 4 個空隙選 2 個，前段放左邊的、後段放右邊的，共 C(4, 2) = 6 種。這裡選空隙 2 與空隙 4（橙底）。')
    for q in hole + num + [t1, t2]:
        q.hide()
    for i, (c, on) in enumerate(seq):
        c.move(P(i), Y - 40)
        names[i].set(x=P(i) + z / 2, y=Y + 16, fill=C.V if on else C.MUTED).show()
    assert [i + 1 for i, (_, on) in enumerate(seq) if on] == S
    head.set(text='合併後依序編號')
    form.set(text='3 × 6 = 18 種')
    s.step('合併之後由左到右就是 E_1 到 E_7，選中的是 E_2 與 E_5、E_6、E_7。兩段之間一定隔著灰色的事件，所以恰好 2 段，共 3 × 6 = 18 種。')
    for q in chain + numbers:
        q.show()
    head.set(text='選中的事件把數字黏成塊')
    s.step('E_2 把 2、3 黏在一起，E_5 到 E_7 把 5 到 8 黏在一起。8 個數剩下 8 - 4 = 4 塊，其中 2 段各有兩個方向，和前面的規則一致。')
    return s


def _chain(s, x, y, S, color, n=N, d=13):
    """一個子集合的小圖：框內是 n 個數，選中的事件是粗線。"""
    g = s.g(x, y, op=1)
    g.rect(-10, -12, (n - 1) * d + 20, 24, fill=C.WHITE, stroke=C.LINE2, sw=1, rx=6)
    for i in S:
        g.line((i - 1) * d, 0, i * d, 0, stroke=color, sw=5)
    for i in range(n):
        g.circle(i * d, 0, 3.6, fill=color if {i, i + 1} & S else C.WHITE, stroke=color if {i, i + 1} & S else C.MUTED, sw=1.4)
    return g


def run():
    s = Scene('範例 n = 5 的 16 個子集合依事件數 k 與段數 b 分組，五項依序是 +120、-192、+108、-24、+2，總和 14')
    rows, final = _solve(N)
    X0, Y0, H = 44, 46, 58
    for t, x, an in (('k', 12, 'middle'), ('S 的所有選法', X0, 'start'), ('ways', 548, 'middle'), ('(n - k)!', 610, 'middle'), ('這一項', 682, 'middle')):
        s.label(x, 10, t, fs=13, fill=C.MUTED, anchor=an)
    glyph, tag, cols, ways, facts, terms, ks = {}, {}, {1: C.V, 2: C.T}, [], [], [], []
    cnt = 0
    for k in range(N):
        y = Y0 + k * H
        ks.append(s.cell(-4, y - 16, 32, 32, k, 'plain', fs=17))
        x = X0 + 6
        for b in ([0] if k == 0 else range(1, min(k, N - k) + 1)):
            sets = [set(q) for q in combinations(range(1, N), k) if len(_runs(set(q))) == b]
            cnt += len(sets)
            if k:
                assert len(sets) == comb(k - 1, b - 1) * comb(N - k, b)
            glyph[k, b] = [_chain(s, x + 6 + i * 80, y - 8, q, cols.get(b, C.MUTED)) for i, q in enumerate(sets)]
            tag[k, b] = s.label(x - 2, y + 17, f'{len(sets)} 個 × 2{"⁰¹²"[b]} = {len(sets) * 2 ** b}', fs=13, fill=cols.get(b, C.MUTED), anchor='start', fw=600, op=1)
            x += len(sets) * 80
        ways.append(s.mono(548, y, '', fs=17, fw=600))
        facts.append(s.mono(610, y, '', fs=17, fw=600))
        terms.append(s.mono(682, y, '', fs=17, fw=700))
    assert cnt == 2 ** (N - 1)
    for q in tag.values():
        q.hide()
    for (k, b), gs in glyph.items():
        for g in gs:
            g.set(op=.35)
    v = s.var(560, Y0 + N * H - 6, 'ans', '', w=70, style='pale')
    s.legend(X0, Y0 + N * H + 10, [('on', '1 段'), ('tealfill', '2 段')], fs=14)

    def show(k, b):
        for i, c in enumerate(ks):
            c.style('on' if i == k else 'plain')
        for g in glyph[k, b]:
            g.set(op=1)
        tag[k, b].show()

    def close(k, w, term, ans):
        ways[k].set(text=w)
        facts[k].set(text=factorial(N - k))
        terms[k].set(text=f'{"-" if k % 2 else "+"}{term}', fill=C.R if k % 2 else C.G)
        v.set(ans)

    show(0, 0)
    ans = 120
    close(0, 1, 120, ans)
    s.step('n = 5 有 4 個事件，S 共 16 種選法，每個小圖是 5 個數，粗線是選中的事件。k = 0 只有空集合，5 個數任意排列，共 5! = 120 種。')
    caps = {(1, 1): '選 1 個事件一定是 1 段，C(0, 0) × C(4, 1) = 4 種選法，每種有 2 個方向，ways = 8。乘上 4! = 24 得 192，k 是奇數，要減去。',
            (2, 1): '選 2 個事件、連成 1 段：C(1, 0) × C(3, 1) = 3 種選法，各有 2 個方向，合計 6。',
            (2, 2): '分成 2 段：C(1, 1) × C(3, 2) = 3 種選法，各有 2 × 2 = 4 個方向，合計 12。ways = 6 + 12 = 18，乘上 3! 得 108，加上。',
            (3, 1): '選 3 個事件、連成 1 段：C(2, 0) × C(2, 1) = 2 種選法，合計 2 × 2 = 4。',
            (3, 2): '分成 2 段：C(2, 1) × C(2, 2) = 2 種選法，合計 2 × 4 = 8。ways = 4 + 8 = 12，乘上 2! 得 24，減去。',
            (4, 1): '4 個事件全選，只有 1 段，2 個方向就是 1 2 3 4 5 與 5 4 3 2 1。乘上 1! 得 2，加上之後是 14，與範例輸出相同。'}
    for k in range(1, N):
        parts, w, term = rows[k - 1]
        for b in range(1, len(parts) + 1):
            show(k, b)
            assert len(glyph[k, b]) * 2 ** b == parts[b - 1]
            if b == len(parts):
                ans += -term if k % 2 else term
                close(k, w, term, ans)
                if k == N - 1:
                    v.set(ans, 'okfill')
            s.step(caps[k, b])
    assert ans == final == 14 and [r[2] for r in rows] == [192, 108, 24, 2]
    return s
