from itertools import product

from viz import *

N, M, ANS = 4, 3, 24                # 範例
BEAD = (C.INK3, C.O, C.T)           # 珍珠的三種顏色：黑、橙、青
EVERY = list(product(range(M), repeat=N))


def _turn(c, k):
    """旋轉 k 格：位置 i 的珍珠移到位置 (i + k) mod n。"""
    out = [0] * len(c)
    for i, v in enumerate(c):
        out[(i + k) % len(c)] = v
    return tuple(out)


def _groups(n, k):
    """旋轉 k 格時必須同色的位置，每一組依經過的順序排列。"""
    seen, out = set(), []
    for i in range(n):
        g = []
        while i not in seen:
            seen.add(i)
            g.append(i)
            i = (i + k) % n
        if g:
            out.append(g)
    assert len(out) == math.gcd(k, n) and all(len(g) == n // math.gcd(k, n) for g in out)
    return out


def _classes():
    """旋轉後可以互相得到的塗法是同一類，每一類依出現順序排列，第一個當代表。"""
    seen, out = set(), []
    for c in EVERY:
        if c not in seen:
            out.append(list(dict.fromkeys(_turn(c, k) for k in range(N))))
            seen |= set(out[-1])
    assert len(out) == ANS and sum(map(len, out)) == M ** N
    return out


def _spot(n, i, R):
    """n 個位置平均分布在半徑 R 的圓上，位置 0 在最上方，順時針編號。"""
    a = 2 * math.pi * i / n
    return R * math.sin(a), -R * math.cos(a)


def _mini(s, x, y, c, R=13, r=5.6, box=0, fill=C.WHITE, stroke=C.LINE):
    """一種塗法的小圖，box 是外框的邊長。"""
    g = s.g(x, y)
    if box:
        g.rect(-box / 2, -box / 2, box, box, fill=fill, stroke=stroke, sw=1.2, rx=5)
    g.circle(0, 0, R, fill='none', stroke=C.LINE2, sw=1.3)
    for i, v in enumerate(c):
        dx, dy = _spot(len(c), i, R)
        g.circle(dx, dy, r, fill=BEAD[v], stroke=C.WHITE, sw=1.1)
    return g


def count():
    s = Scene('範例的三類塗法各自旋轉 0、1、2、3 格：整圈同色的塗法 4 種旋轉都不變，兩色相間的 2 種塗法各有 2 種旋轉不變，其他的 4 種塗法只有旋轉 0 格不變，每一類合計都是 4 次')
    # 先驗證每一類合計都恰好被數到 n 次
    kinds = _classes()
    assert all(sum(_turn(x, k) == x for x in cls for k in range(N)) == N for cls in kinds)
    assert sorted(map(len, kinds)) == [1] * 3 + [2] * 3 + [4] * 18
    S, GAP, top = 48, 36, 46
    s.label(-16, 25, '旋轉格數', fs=14, fill=C.MUTED, anchor='end')
    for b, c in enumerate(((0, 0, 0, 0), (0, 1, 0, 1), (0, 0, 1, 2))):
        x0 = b * (4 * S + GAP)
        rows = list(dict.fromkeys(_turn(c, k) for k in range(N)))
        same = 0
        s.label(x0 + 2 * S, -4, f'這一類有 {len(rows)} 種塗法', fs=16, fw=700)
        for k in range(N):
            s.mono(x0 + (k + 0.5) * S, 25, k, fs=15, fill=C.MUTED, fw=600)
        for q, r in enumerate(rows):
            for k in range(N):
                x, y, t = x0 + k * S, top + q * S, _turn(r, k)
                if t == r:
                    same += 1
                    s.rect(x + 2, y + 2, S - 4, S - 4, fill=C.GL, stroke=C.G, sw=2, rx=7)
                g = _mini(s, x + S / 2, y + S / 2, t)
                if t != r:
                    g.show(0.38)
        assert same == N
        s.label(x0 + 2 * S, top + 4 * S + 20, f'綠框 {len(rows)} × {same // len(rows)} = {same} 個', fs=16, fw=700, fill=C.G)
    return s


def groups():
    n = 8
    s = Scene('8 個位置圍成一圈：每次前進 3 格時全部連成 1 組，每次前進 6 格時分成 2 組，每次前進 4 格時分成 4 組，組數等於最大公因數')
    looks = (('soft', 'on', C.V), ('teal', 'teal', C.T), ('warm', 'warm', C.O), ('plain', 'ink', C.INK3))
    for b, k in enumerate((3, 6, 4)):
        cx, cy, R = 104 + b * 244, 132, 82
        gs = _groups(n, k)
        pos = {i: (cx + _spot(n, i, R)[0], cy + _spot(n, i, R)[1]) for i in range(n)}
        g = s.graph(pos, [(i, (i + k) % n) for i in range(n)], directed=True, r=18, fs=17, edge='ink')
        for j, grp in enumerate(gs):
            st, est, _ = looks[j]
            for i in grp:
                g[i].style(st)
                g.edge(i, (i + k) % n).style(est).path.set(sw=2.6)
        s.label(cx, 8, f'每次前進 {k} 格', fs=17, fw=700)
        s.label(cx, 256, f'gcd({k}, {n}) = {len(gs)} 組', fs=17, fw=700, fill=C.G)
        s.label(cx, 281, f'每組 {n} / {len(gs)} = {n // len(gs)} 個位置', fs=15, fill=C.INK3)
    assert _groups(8, 6) == [[0, 6, 4, 2], [1, 7, 5, 3]] and _groups(8, 3) == [[0, 3, 6, 1, 4, 7, 2, 5]]
    return s


def run():
    s = Scene('範例 4 顆珍珠、3 種顏色：旋轉 0、1、2、3 格時不變的塗法各有 81、3、9、3 種，總和 96 除以 4 得到 24')
    fixed = [[c for c in EVERY if _turn(c, k) == c] for k in range(N)]
    assert [len(f) for f in fixed] == [81, 3, 9, 3] and sum(map(len, fixed)) == 96 == ANS * N
    CX, CY, R, r = 100, 128, 74, 25
    pos = {i: (CX + _spot(N, i, R)[0], CY + _spot(N, i, R)[1]) for i in range(N)}
    ring = s.g(0, 0, op=1)
    ring.circle(CX, CY, R, fill='none', stroke=C.PAPER3, sw=6)
    layer = {}
    for k in (1, 2, 3):
        bend = {(i, (i + k) % N): {1: -20, 2: 20, 3: 20}[k] for i in range(N)}
        layer[k] = {}
        for i in range(N):
            j = (i + k) % N
            (x1, y1), (x2, y2) = pos[i], pos[j]
            layer[k][i] = ring.graph({i: pos[i], j: pos[j]}, [(i, j)], directed=True, r=r, bend={(i, j): bend[i, j]}, edge='on', names={i: '', j: ''}, style='ghost')
            for v in (i, j):
                layer[k][i][v].hide()
            layer[k][i].edge(i, j).hide()
    node = {i: ring.cell(x - r, y - r, 2 * r, 2 * r, '', 'plain', 22, r) for i, (x, y) in pos.items()}
    for i, (dx, dy) in enumerate(((0, -40), (15, 42), (0, 41), (-15, 42))):     # 左右兩側往外移，避開底圈
        ring.label(pos[i][0] + dx, pos[i][1] + dy, f'位置 {i}', fs=14, fill=C.MUTED)
    dots = [s.circle(*pos[i], 9, fill=C.V, stroke=C.WHITE, sw=2).hide() for i in range(N)]
    # 右側：每一種旋轉一列，列出不變的塗法
    X, WD, ROW, top = 222, 482, 50, 8
    lab, box, minis, cnt = [], [], [], []
    for k in range(N):
        y = top + k * ROW
        box.append(s.rect(X, y, WD, ROW - 6, fill=C.PAPER, stroke=C.PAPER3, sw=1.4, rx=8))
        lab.append(s.label(X + 12, y + 22, f'旋轉 {k} 格', fs=15, anchor='start', fw=600, fill=C.MUTED))
        show = fixed[k] if k else fixed[0][1:9]
        minis.append([_mini(s, X + 104 + q * 38, y + 22, c, R=9.5, r=4.4, box=34).hide() for q, c in enumerate(show)])
        if not k:
            minis[0].append(s.label(X + 104 + 8 * 38 - 4, y + 22, '⋯', fs=20, fill=C.INK3).hide())
        cnt.append(s.label(X + WD - 10, y + 22, f'{len(fixed[k])} 種', fs=17, anchor='end', fw=700).hide())
    total = s.label(X + WD - 206, top + N * ROW + 24, '81 + 3 + 9 + 3 = 96', fs=18, anchor='end', fw=700).hide()
    ans = s.pill(X + WD - 95, top + N * ROW + 24, '96 / 4 = 24 類', 'okfill', fs=18, w=190, h=36).hide()
    reps = s.g(0, 0)
    reps.label(CX, 0, f'{ANS} 類各畫出一種', fs=15, fw=700, fill=C.G)
    for q, cls in enumerate(_classes()):
        _mini(reps, CX - 60 + q % 4 * 40, 36 + q // 4 * 40, cls[0], R=9.5, r=4.4, box=35, fill=C.GL, stroke=C.G)
    reps.hide()

    def focus(k):
        for q in range(N):
            on = q == k
            box[q].set(stroke=C.V if on else C.PAPER3, sw=2 if on else 1.4, fill=C.WHITE if on else C.PAPER)
            lab[q].set(fill=C.V if on else C.INK if q < k else C.MUTED)

    def travel(k):
        """珍珠沿著箭頭移動，箭頭留在畫面上。"""
        for i in range(N):
            node[i].text('').style('plain')
            dots[i].set(cx=pos[i][0], cy=pos[i][1])
        for kk, es in layer.items():
            for i, g in es.items():
                e = g.edge(i, (i + kk) % N)
                e.show() if kk == k else e.hide()
        s.phase(60)
        for d in dots:
            d.show()
        s.phase(200)
        for t in (0.25, 0.5, 0.75, 1):
            for i, d in enumerate(dots):
                x, y = layer[k][i].edge(i, (i + k) % N).at(t) if t < 1 else pos[(i + k) % N]
                d.set(cx=x, cy=y)
            s.phase(230)

    def letters(k):
        for d in dots:
            d.hide()
        for q, grp in enumerate(_groups(N, k)):
            for i in grp:
                node[i].text('ABCD'[q]).style('soft')

    def result(k):
        for m in minis[k]:
            m.show()
        cnt[k].show()

    s.step('左邊是 4 顆珍珠的位置，順時針編號 0 到 3，每顆珍珠可以是黑、橙、青 3 種顏色。右邊要列出每一種旋轉之下保持不變的塗法。')
    focus(0)
    letters(0)
    result(0)
    s.step('旋轉 0 格，每顆珍珠都留在原位。4 個位置各自成為一組，標為 A 到 D，3 × 3 × 3 × 3 = 81 種塗法都不變，右邊只畫出其中 8 種。')
    focus(1)
    travel(1)
    s.step('旋轉 1 格，每顆珍珠沿著箭頭移到下一個位置。旋轉後要與原本相同，每個箭頭兩端的位置就必須同色。')
    letters(1)
    result(1)
    s.step('箭頭 0 → 1 → 2 → 3 → 0 把四個位置連成同一組，都標為 A。同一組必須同色，A 有 3 種顏色可選，所以只有 3 種塗法不變。')
    focus(2)
    travel(2)
    s.step('旋轉 2 格，位置 0 與 2 的珍珠互換，位置 1 與 3 的珍珠互換。所以 0 與 2 必須同色，1 與 3 也必須同色。')
    letters(2)
    result(2)
    s.step('箭頭把位置分成 A、B 兩組。兩組互不影響，各有 3 種顏色可選，共 3 × 3 = 9 種塗法不變。')
    focus(3)
    travel(3)
    letters(3)
    result(3)
    s.step('旋轉 3 格，箭頭是 0 → 3 → 2 → 1 → 0，方向與旋轉 1 格相反，同樣把四個位置連成一組，有 3 種塗法不變。')
    focus(N)
    ring.hide()
    reps.show()
    total.show()
    ans.show()
    for c in cnt:
        c.set(fill=C.G)
    s.step('四種旋轉的不變塗法數加總為 81 + 3 + 9 + 3 = 96，除以旋轉的種數 4，得到 24 類，左邊是每一類的其中一種。答案與範例的輸出相同。')
    return s
