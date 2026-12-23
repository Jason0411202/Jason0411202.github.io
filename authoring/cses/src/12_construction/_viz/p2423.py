"""2423 Filling Trominos：切成 2×3 與 3×2 的長方形，兩邊都是奇數時加上 9×5 的特殊區塊。"""
from viz import C, Scene

P = ['aabbc', 'adbcc', 'eddff', 'eegfh', 'igghh', 'iijjk', 'lljkk', 'lmnno', 'mmnoo']
OUT = ['AABAAB', 'ABBABB', 'CCACCA', 'CAACAA']      # AC 程式對 4 6 的輸出
VIOLET, TEAL, ORANGE = (C.VL, C.V), (C.TL, C.T), (C.OL, C.O)


def _block(r, c, bh):
    """長方形分成的兩個 L 形，與程式的 block 相同。"""
    if bh == 2:
        return [[(r, c), (r, c + 1), (r + 1, c)], [(r, c + 2), (r + 1, c + 1), (r + 1, c + 2)]]
    return [[(r, c), (r, c + 1), (r + 1, c)], [(r + 1, c + 1), (r + 2, c), (r + 2, c + 1)]]


def _fill(r1, r2, c1, c2, bh, bw):
    return [(bh, _block(r, c, bh)) for r in range(r1, r2, bh) for c in range(c1, c2, bw)]


def _build(h, w):
    """與程式相同的順序，回傳 (種類, [L 形, …]) 的清單，種類是 9（特殊）、3（3×2）或 2（2×3）。"""
    if w % 2 == 0:
        return _fill(0, h, 0, w, 3, 2)
    if h % 2 == 0:
        return _fill(0, h, 0, 3, 2, 3) + _fill(0, h, 3, w, 3, 2)
    sp = [[(i, j) for i in range(9) for j in range(5) if P[i][j] == chr(97 + k)] for k in range(15)]
    return [(9, sp)] + _fill(0, 9, 5, w, 3, 2) + _fill(9, h, 0, 3, 2, 3) + _fill(9, h, 3, w, 3, 2)


def _bad(n, m):
    return n * m % 3 != 0 or n == 1 or m == 1 or (n == 3 and m % 2 == 1) or (m == 3 and n % 2 == 1)


def _pieces(n, m):
    """每個 L 形的三格；n 不是 3 的倍數時先鋪 m×n 再轉置。"""
    if n % 3 == 0:
        return [p for _, ps in _build(n, m) for p in ps]
    return [sorted((j, i) for i, j in p) for _, ps in _build(m, n) for p in ps]


def _letters(n, m, ps):
    """貪心著色，回傳每個 L 形的字母編號與當時周圍已經用掉的字母。"""
    who = {q: k for k, p in enumerate(ps) for q in p}
    got, seen = [], []
    for k, p in enumerate(ps):
        used = set()
        for y, x in p:
            for q in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if q in who and who[q] < k:
                    used.add(got[who[q]])
        seen.append(sorted(used))
        got.append(next(c for c in range(26) if c not in used))
    return got, seen


def _check():
    for n in range(1, 31):
        for m in range(1, 31):
            if _bad(n, m):
                continue
            ps = _pieces(n, m)
            cells = [q for p in ps for q in p]
            assert sorted(cells) == [(i, j) for i in range(n) for j in range(m)]
            for p in ps:
                ys, xs = {y for y, _ in p}, {x for _, x in p}
                assert len(p) == 3 and len(ys) == len(xs) == 2 and max(ys) - min(ys) == max(xs) - min(xs) == 1
            assert max(_letters(n, m, ps)[0]) < 9
    ps = _pieces(4, 6)
    who = {q: k for k, p in enumerate(ps) for q in p}
    got, _ = _letters(4, 6, ps)
    assert [''.join('ABCDEFGHI'[got[who[i, j]]] for j in range(6)) for i in range(4)] == OUT


_check()


def _outline(cells, x, y, u, inset=2.4):
    """一群格子的外框，往內縮 inset。"""
    cs = set(cells)
    nxt = {}
    for i, j in cs:
        for other, a, b in (((i - 1, j), (j, i), (j + 1, i)), ((i, j + 1), (j + 1, i), (j + 1, i + 1)),
                            ((i + 1, j), (j + 1, i + 1), (j, i + 1)), ((i, j - 1), (j, i + 1), (j, i))):
            if other not in cs:
                nxt[a] = b
    start = min(nxt)
    ring, v = [], start
    while True:
        ring.append(v)
        v = nxt[v]
        if v == start:
            break
    pts = []
    for k, q in enumerate(ring):
        a, b = ring[k - 1], ring[(k + 1) % len(ring)]
        d1, d2 = (q[0] - a[0], q[1] - a[1]), (b[0] - q[0], b[1] - q[1])
        if d1 != d2:
            pts.append((x + q[0] * u + inset * (-d1[1] - d2[1]), y + q[1] * u + inset * (d1[0] + d2[0])))
    return 'M' + ' L'.join(f'{round(a, 1)} {round(b, 1)}' for a, b in pts) + ' Z'


def _piece(s, cells, x, y, u, color, sw=2):
    return s.path(_outline(cells, x, y, u), fill=color[0], stroke=color[1], sw=sw, join='round', op=1)


def _board(s, x, y, h, w, u, stroke=C.LINE2):
    for i in range(h):
        for j in range(w):
            s.rect(x + j * u, y + i * u, u, u, fill=C.PAPER, stroke=C.LINE, sw=1)
    return s.rect(x, y, w * u, h * u, fill='none', stroke=stroke, sw=1.6)


def blocks():
    s = Scene('2×3 長方形分成兩個 L 形，上下兩列是 AAB 與 ABB；3×2 長方形分成兩個 L 形，三列是 AA、AB、BB')
    u = 40
    for k, (title, sub_, ps, w, h) in enumerate((
            ('L 形三格骨牌', '占 3 格', [[(0, 0), (1, 0), (1, 1)]], 2, 2),
            ('2×3 長方形', '2 列 3 行，兩個 L 形', _block(0, 0, 2), 3, 2),
            ('3×2 長方形', '3 列 2 行，兩個 L 形', _block(0, 0, 3), 2, 3))):
        cx = 110 + k * 240
        x, y = cx - w * u / 2, 38 + (3 - h) * u / 2
        s.label(cx, 8, title, fs=16, fw=700, fill=C.INK3)
        for q, p in enumerate(ps):
            col = (VIOLET, TEAL)[q]
            _piece(s, p, x, y, u, col, 2.4)
            for i, j in p:
                if k:
                    s.mono(x + (j + .5) * u, y + (i + .5) * u, 'AB'[q], fs=18, fill=col[1], fw=700)
        s.label(cx, 180, sub_, fs=14, fill=C.MUTED)
    return s


def three():
    s = Scene('3 列 5 行的方格：最左邊一行只能由兩個 L 形覆蓋，恰好拼成 3×2；拿掉兩次之後只剩一行，放不下任何 L 形')
    u, x, y = 50, 20, 24
    _board(s, x, y, 3, 5, u)
    fr = s.rect(x - 3, y - 3, u + 6, 3 * u + 6, fill='none', stroke=C.V, sw=2.8, rx=7, op=1)
    pcs = [_piece(s, p, x, y, u, col, 2.4).hide() for p, col in zip(_block(0, 0, 3), (VIOLET, TEAL))]
    far = [_piece(s, p, x, y, u, col, 2.4).hide() for p, col in zip(_block(0, 2, 3), (VIOLET, TEAL))]
    t1 = _piece(s, [(0, 0), (0, 1), (1, 1)], x, y, u, VIOLET, 2.4).hide()
    t2 = _piece(s, [(2, 0), (2, 1), (1, 1)], x, y, u, TEAL, 2.4).hide()
    bad = s.rect(x + u + 3, y + u + 3, u - 6, u - 6, fill=C.RL, stroke=C.R, sw=2.6, rx=4, op=1).hide()
    alone = [s.rect(x + 4 * u + 3, y + i * u + 3, u - 6, u - 6, fill=C.RL, stroke=C.R, sw=2.2, rx=4, op=1).hide() for i in range(3)]
    X = x + 5 * u + 36
    head = s.label(X, y + 28, '', fs=17, fw=700, fill=C.V, anchor='start')
    l1 = s.label(X, y + 62, '', fs=15, fill=C.INK3, anchor='start')
    l2 = s.label(X, y + 88, '', fs=15, fill=C.INK3, anchor='start')

    def note(a, b='', c='', col=C.V):
        head.set(text=a, fill=col)
        l1.set(text=b)
        l2.set(text=c)

    note('先看最左邊一行的 3 格', '碰到這一行的 L 形只占前兩行', '在這一行占 1 格或 2 格')
    s.step('3 列 5 行的方格，紫框是最左邊一行。碰到這一行的 L 形，在這一行占 1 格或 2 格，其餘的格子都在第 2 行。')
    t1.show()
    t2.show()
    bad.show()
    note('3 個 L 形各占 1 格？', '第 2 行需要 2 + 2 + 2 = 6 格', '但第 2 行只有 3 格', C.R)
    s.step('若由 3 個 L 形各占 1 格，每個在第 2 行都要占 2 格，共 6 格，但第 2 行只有 3 格。光是第 1 列與第 3 列的兩個就搶到同一格。')
    for q in (t1, t2, bad):
        q.hide()
    for q in pcs:
        q.show()
    note('恰好 2 個 L 形', '一個占 2 格，一個占 1 格', '第 2 行共 1 + 2 = 3 格')
    s.step('只有 1 個 L 形時，最多蓋住這一行的 2 格，也不夠。所以恰好是 2 個 L 形，合計 6 格，剛好填滿前兩行，拼成 3×2 長方形。')
    for q in pcs:
        q.set(op=.35)
    fr.set(x=x + 2 * u - 3)
    for q in far:
        q.show()
    note('對剩下的部分重複', '剩下 3 列 3 行，理由相同', '最左邊兩行又是一個 3×2')
    s.step('拿掉這個 3×2，剩下 3 列 3 行。同樣的理由再用一次，第 3、4 行也只能是一個 3×2 長方形。')
    for q in far:
        q.set(op=.35)
    fr.set(x=x + 4 * u - 3, stroke=C.R)
    for q in alone:
        q.show()
    note('只剩一行，放不下 L 形', '每次拿掉 2 行', '行數必須是偶數', C.R)
    s.step('最後只剩 1 行，放不下任何 L 形，所以 3 列 5 行無解。每次只能拿掉 2 行，因此行數必須是偶數。')
    return s


def cases():
    s = Scene('兩種直接切開的情況：6 列 4 行全部切成 3×2；6 列 5 行的左邊 3 行切成 2×3，其餘 2 行切成 3×2')
    u = 36
    for k, (h, w, title, l1) in enumerate(((6, 4, 'w 是偶數', '全部切成 3×2'), (6, 5, 'w 是奇數、h 是偶數', '左 3 行切成 2×3，其餘切成 3×2'))):
        x, y = 70 + k * 330, 40
        s.label(x + w * u / 2, 6, title, fs=17, fw=700, fill=C.INK3)
        _board(s, x, y, h, w, u)
        for kind, ps in _build(h, w):
            col = VIOLET if kind == 3 else TEAL
            for p in ps:
                _piece(s, p, x, y, u, col)
            q = [c for p in ps for c in p]
            r0, c0 = min(i for i, _ in q), min(j for _, j in q)
            bw, bh = (2, 3) if kind == 3 else (3, 2)
            s.rect(x + c0 * u, y + r0 * u, bw * u, bh * u, fill='none', stroke=C.INK3, sw=2.6)
        s.label(x - 14, y + h * u / 2, f'{h}', fs=15, fill=C.MUTED, anchor='end', mono=True)
        s.label(x + w * u / 2, y + h * u + 16, f'{w}', fs=15, fill=C.MUTED, mono=True)
        s.label(x + w * u / 2, y + h * u + 44, l1, fs=14, fill=C.MUTED)
    return s


def odd():
    h, w = 15, 7
    parts = _build(h, w)
    s = Scene('15 列 7 行的方格：左上角放 9×5 的特殊鋪法，右邊兩行切成三個 3×2，下方六列左邊切成三個 2×3、右邊切成四個 3×2')
    u, x, y = 25, 60, 30
    _board(s, x, y, h, w, u)
    groups = {'special': [], 'right': [], 'low2': [], 'low3': []}
    for kind, ps in parts:
        r0 = min(i for p in ps for i, _ in p)
        key = 'special' if kind == 9 else 'right' if r0 < 9 else 'low2' if kind == 2 else 'low3'
        groups[key].append((kind, ps))
    draw = {}
    for key, gs in groups.items():
        draw[key] = []
        for kind, ps in gs:
            col = ORANGE if kind == 9 else VIOLET if kind == 3 else TEAL
            draw[key] += [_piece(s, p, x, y, u, col, 1.8).hide() for p in ps]
            q = [c for p in ps for c in p]
            r0, r1 = min(i for i, _ in q), max(i for i, _ in q) + 1
            c0, c1 = min(j for _, j in q), max(j for _, j in q) + 1
            draw[key].append(s.rect(x + c0 * u, y + r0 * u, (c1 - c0) * u, (r1 - r0) * u, fill='none', stroke=C.INK3, sw=2.4, op=1).hide())
    s.label(x - 12, y + 4.5 * u, '9', fs=15, fill=C.MUTED, anchor='end', mono=True)
    s.label(x - 12, y + 12 * u, '6', fs=15, fill=C.MUTED, anchor='end', mono=True)
    s.line(x - 34, y + 9 * u, x, y + 9 * u, stroke=C.LINE2, sw=1.4, dash='4 4')
    s.label(x + 2.5 * u, y - 14, '5', fs=15, fill=C.MUTED, mono=True)
    s.label(x + 6 * u, y - 14, '2', fs=15, fill=C.MUTED, mono=True)
    low = [s.label(x + q * u, y + h * u + 15, v, fs=15, fill=C.MUTED, mono=True, op=1).hide() for q, v in ((1.5, '3'), (5, '4'))]
    X = x + w * u + 50
    rows = [('9×5 特殊鋪法', '15 個 L 形', C.O), ('右邊 9 列 2 行', '3 個 3×2，共 6 個', C.V), ('下方 6 列，左 3 行', '3 個 2×3，共 6 個', C.T), ('下方 6 列，右 4 行', '4 個 3×2，共 8 個', C.V)]
    txt = []
    for k, (a, b, col) in enumerate(rows):
        yy = y + 84 + k * 58
        txt.append((s.label(X, yy, a, fs=16, fw=700, fill=col, anchor='start', op=1).hide(), s.label(X, yy + 22, b, fs=14, fill=C.MUTED, anchor='start', op=1).hide()))
    head = s.label(X, y + 24, '15 × 7 = 105 格，需要 35 個 L 形', fs=16, fw=700, fill=C.INK3, anchor='start')

    def on(key, k):
        for q in draw[key]:
            q.show()
        for q in txt[k]:
            q.show()

    s.step('15 列 7 行共 105 格，是奇數。2×3 與 3×2 都是 6 格，不論怎麼拼面積都是偶數，因此需要一塊面積是奇數的特殊區塊。')
    on('special', 0)
    assert len(groups['special'][0][1]) == 15
    s.step('左上角放 9×5 的特殊鋪法，共 45 格、15 個 L 形。這塊區域無法全部切成 6 格的長方形，要用回溯搜尋找出鋪法。')
    on('right', 1)
    s.step('特殊區塊的右邊是 9 列、7 - 5 = 2 行。9 是 3 的倍數，2 是偶數，切成 3 個 3×2 長方形。')
    on('low2', 2)
    for q in low:
        q.show()
    s.step('下方剩下 15 - 9 = 6 列，是 6 的倍數，與 h 為偶數的情況相同：左邊 3 行切成 3 個 2×3 長方形。')
    on('low3', 3)
    head.set(text='15 + 6 + 6 + 8 = 35 個 L 形', fill=C.G)
    assert sum(len(ps) for _, ps in parts) == 35
    s.step('其餘 7 - 3 = 4 行切成 4 個 3×2 長方形。15 + 6 + 6 + 8 = 35 個 L 形，恰好鋪滿 105 格。')
    return s


def around():
    s = Scene('一個 L 形的外框有 8 條單位邊，每條邊的另一側是一格，最多與 8 個不同的 L 形相鄰')
    u, x, y = 44, 60, 40
    ps = [(0, 0), (1, 0), (1, 1)]
    _piece(s, ps, x, y, u, VIOLET, 2.6)
    k = 0
    for (i, j), sides in (((0, 0), ((-1, 0), (0, 1), (0, -1))), ((1, 1), ((-1, 0), (0, 1), (1, 0))), ((1, 0), ((1, 0), (0, -1)))):
        for di, dj in sides:
            assert (i + di, j + dj) not in ps
            k += 1
            cx, cy = x + (j + .5) * u, y + (i + .5) * u
            s.arrow(cx + dj * u * .28, cy + di * u * .28, cx + dj * u * .78, cy + di * u * .78, stroke=C.O, sw=2.2, head=7)
    assert k == 8
    s.label(x + 3.3 * u, y + .6 * u, '外框有 8 條單位邊', fs=16, fw=700, fill=C.INK3, anchor='start')
    s.label(x + 3.3 * u, y + 1.2 * u, '每條邊最多碰到一個其他的 L 形', fs=15, fill=C.INK3, anchor='start')
    s.label(x + 3.3 * u, y + 1.8 * u, '最多避開 8 個字母，第 9 個一定可用', fs=15, fill=C.O, anchor='start', fw=700)
    return s


def run():
    ps = _pieces(4, 6)
    got, seen = _letters(4, 6, ps)
    COL = [VIOLET, TEAL, ORANGE]
    s = Scene('範例 4×6：先把 6×4 切成四個 3×2 長方形，轉置成 4×6，再依編號為每個 L 形選字母')
    u = 42
    x1, y1 = 30, 34
    x2, y2 = 262, 76
    s.label(x1 + 2 * u, 10, '先鋪 6×4', fs=15, fw=700, fill=C.INK3)
    b1 = _board(s, x1, y1, 6, 4, u)
    first = [p for _, qs in _build(6, 4) for p in qs]
    left = [_piece(s, p, x1, y1, u, VIOLET, 2).hide() for p in first]
    ids1 = [s.mono(x1 + (p[0][1] + .5) * u, y1 + (p[0][0] + .5) * u, k, fs=16, fill=C.V, fw=700, op=1).hide() if k % 2 == 0 else
            s.mono(x1 + (p[2][1] + .5) * u, y1 + (p[2][0] + .5) * u, k, fs=16, fill=C.V, fw=700, op=1).hide() for k, p in enumerate(first)]
    t2 = s.label(x2 + 3 * u, y2 - 24, '轉置成 4×6', fs=15, fw=700, fill=C.INK3, op=1).hide()
    G = s.g(0, 0, op=1)
    for i in range(4):
        for j in range(6):
            G.rect(x2 + j * u, y2 + i * u, u, u, fill=C.PAPER, stroke=C.LINE, sw=1)
    G.rect(x2, y2, 6 * u, 4 * u, fill='none', stroke=C.LINE2, sw=1.6)
    G.hide()
    right = [_piece(s, p, x2, y2, u, (C.WHITE, C.LINE2), 2).hide() for p in ps]
    let = [[s.mono(x2 + (j + .5) * u, y2 + (i + .5) * u, '', fs=17, fill=C.INK, fw=700) for i, j in p] for p in ps]
    X = x2 + 6 * u + 26
    v1 = s.label(X, y2 + 20, '', fs=15, fw=700, fill=C.V, anchor='start')
    v2 = s.label(X, y2 + 48, '', fs=15, fill=C.INK3, anchor='start')
    v3 = s.label(X, y2 + 76, '', fs=15, fill=C.G, anchor='start', fw=700)
    s.step('4 × 6 = 24 是 3 的倍數，也不屬於其他無解的情況。列數 4 不是 3 的倍數，所以先鋪 6 列 4 行，最後再轉置。')
    for q in left + ids1:
        q.show()
    s.step('w = 4 是偶數，全部切成 3×2 長方形，每個長方形分成兩個 L 形。數字是放入的順序，由 0 到 7。')
    t2.show()
    G.show()
    for q in left:
        q.set(op=.4)
    for q in right:
        q.show()
    for k, p in enumerate(ps):
        q = p[0] if k % 2 == 0 else p[2]
        idx = p.index(q)
        let[k][idx].set(text=k, fill=C.MUTED)
    s.step('轉置就是把第 i 列第 j 行換到第 j 列第 i 行，3×2 變成 2×3。數字仍然是 L 形的編號，接下來依編號選字母。')

    def pick(ks):
        for k in ks:
            c = got[k]
            right[k].set(fill=COL[c][0], stroke=COL[c][1])
            for t in let[k]:
                t.set(text='ABC'[c], fill=COL[c][1])

    def info(k):
        names = '、'.join('ABC'[c] for c in seen[k]) or '沒有'
        v1.set(text=f'第 {k} 個 L 形')
        v2.set(text=f'周圍用過：{names}')
        v3.set(text=f'選 {"ABC"[got[k]]}')

    assert got[:2] == [0, 1] and seen[1] == [0]
    pick([0, 1])
    info(1)
    s.step('第 0 個周圍還沒有字母，選 A。第 1 個與它相鄰，A 已經用掉，選下一個字母 B。')
    pick([2])
    info(2)
    assert got[2] == 2 and seen[2] == [0, 1]
    s.step('第 2 個碰到第 0 個的 A 與第 1 個的 B，所以選 C。')
    pick([3])
    info(3)
    assert got[3] == 0 and seen[3] == [1, 2]
    s.step('第 3 個碰到 B 與 C，沒有碰到 A，所以選 A。每次都選第一個沒有被用掉的字母。')
    pick([4, 5, 6, 7])
    assert got[4:] == [0, 1, 2, 0] and seen[4] == [1]
    info(7)
    v1.set(text='')
    v2.set(text='')
    v3.set(text='')
    s.step('其餘四個依同樣的規則選出 A、B、C、A。相鄰的兩格字母相同，恰好代表屬於同一個 L 形，這就是程式的輸出。')
    v1.set(text='4 × 7 = 28', fill=C.R)
    v2.set(text='不是 3 的倍數')
    v3.set(text='NO', fill=C.R)
    s.step('第二筆是 4×7，共 28 格，不是 3 的倍數，直接輸出 `NO`。')
    return s
