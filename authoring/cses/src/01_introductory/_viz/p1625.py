from viz import *

DESC = '??????R??????U??????????????????????????LD????D?'
PATH = 'DRURRRRRDDDLUULDDDLLDRRRURDDLLLLLUUURRUULDLLDDDD'
STEP = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
SZ = 40


def _board(s, x0, y0, sz=SZ, index=True):
    n = 7
    s.rect(x0 - 5, y0 - 5, n * sz + 10, n * sz + 10, fill='none', stroke=C.INK3, sw=9, rx=3)
    if index:
        for i in range(n):
            s.mono(x0 + (i + .5) * sz, y0 - 20, i + 1, fs=12, fill=C.MUTED)
            s.mono(x0 - 20, y0 + (i + .5) * sz, i + 1, fs=12, fill=C.MUTED)
    g = [[s.cell(x0 + c * sz + 1, y0 + r * sz + 1, sz - 2, sz - 2, '', 'plain', fs=14, rx=3) for c in range(n)] for r in range(n)]
    at = lambda r, c: g[r - 1][c - 1]
    P = lambda r, c: (x0 + (c - .5) * sz, y0 + (r - .5) * sz)
    return at, P


def _line(pts):
    return 'M' + ' L'.join(f'{num(x)} {num(y)}' for x, y in pts)


def path():
    assert len(PATH) == 48 and all(a == '?' or a == b for a, b in zip(DESC, PATH))
    s = Scene('符合範例描述的一條路徑：從左上角出發，走 48 步，經過全部 49 格，最後停在左下角')
    x0, y0 = 40, 40
    at, P = _board(s, x0, y0)
    r = c = 1
    pts = [(1, 1)]
    for ch in PATH:
        r, c = r + STEP[ch][0], c + STEP[ch][1]
        assert 1 <= r <= 7 and 1 <= c <= 7 and (r, c) not in pts
        pts.append((r, c))
    assert len(pts) == 49 and pts[-1] == (7, 1)
    at(1, 1).style('pale')
    at(7, 1).style('ok')
    s.label(P(7, 1)[0], y0 + 7 * SZ + 24, '終點', fs=13, fill=C.G, fw=600)
    seg = [s.line(*P(*pts[i]), *P(*pts[i + 1]), stroke=C.V, sw=5, cap='round', op=0) for i in range(48)]
    tok = s.circle(*P(1, 1), 10, fill=C.V, stroke=C.WHITE, sw=2)
    dx, dy = 372, 74
    s.label(dx, 44, '描述的 48 個字元，每個字元是一步', fs=14, anchor='start', fw=600)
    D = []
    for i, ch in enumerate(DESC):
        D.append(s.cell(dx + (i % 12) * 27, dy + (i // 12) * 34, 25, 30, ch, 'idle' if ch == '?' else 'warm', fs=15, rx=4))
        if ch == '?':
            D[-1].t.set(fill=C.FAINT)
    info = s.label(dx, dy + 158, '走了 0 步，經過 1 格', fs=16, anchor='start', fw=600)
    s.label(dx, dy + 190, '橙色是指定方向，? 可以是任何方向', fs=14, anchor='start', fill=C.MUTED)
    s.step('從左上角出發，每一步對應描述的一個字元。範例的描述只指定了 5 步的方向，其餘 43 步都是 ?。')
    for i in range(48):
        seg[i].show()
        x, y = P(*pts[i + 1])
        tok.set(cx=x, cy=y)
        D[i].style('soft' if DESC[i] == '?' else 'warmfill').text(PATH[i])
        info.set(text=f'走了 {i + 1} 步，經過 {i + 2} 格')
        if i == 6:
            s.step('走到第 7 步時，描述是 R，只能往右走。前 6 步都是 ?，方向不受限制，這裡取其中一種走法。')
        elif i < 47:
            s.phase(110)
    s.step('48 步走完，經過 49 格，剛好是全部的 7×7 格，每一格恰好一次，並且停在左下角。範例共有 201 條這樣的路徑。')
    return s


def early():
    s = Scene('第 6 步就走到左下角，其餘 42 格都還沒走過')
    x0, y0, sz = 40, 24, 30
    at, P = _board(s, x0, y0, sz, index=False)
    for r in range(1, 8):
        at(r, 1).style('wall' if r < 7 else 'bad').text(r - 1)
    s.path(_line([P(r, 1) for r in range(1, 8)]), stroke='none', sw=0)
    s.label(290, 86, '第 6 步就走到終點', fs=16, anchor='start', fw=700, fill=C.R)
    s.label(290, 116, '還有 49 - 7 = 42 格沒有走過', fs=15, anchor='start')
    s.label(290, 142, '終點不能再離開，所以這條路徑一定失敗', fs=15, anchor='start')
    return s


def _flood(at, start, walls):
    """回傳由 start 出發可到的格子，依距離分層。"""
    seen, layers, cur = {start}, [], [start]
    while cur:
        layers.append(cur)
        nxt = []
        for r, c in cur:
            for dr, dc in STEP.values():
                q = (r + dr, c + dc)
                if 1 <= q[0] <= 7 and 1 <= q[1] <= 7 and q not in walls and q not in seen:
                    seen.add(q)
                    nxt.append(q)
        cur = nxt
    return layers


def _pruned(walk, cur):
    """目前位置 cur 是否符合剪枝二或剪枝三，回傳 2、3 或 0。"""
    W = lambda r, c: not (1 <= r <= 7 and 1 <= c <= 7) or (r, c) in walk
    r, c = cur
    if W(r - 1, c) and W(r + 1, c) and not W(r, c - 1) and not W(r, c + 1):
        return 2
    if W(r, c - 1) and W(r, c + 1) and not W(r - 1, c) and not W(r + 1, c):
        return 2
    for a in (-1, 1):
        for b in (-1, 1):
            if W(r + a, c + b) and not W(r + a, c) and not W(r, c + b):
                return 3
    return 0


def _walkto(s, at, walk):
    for i, (r, c) in enumerate(walk[:-1]):
        at(r, c).style('wall').text(i)
    r, c = walk[-1]
    at(r, c).style('on').text(len(walk) - 1)


def split_straight():
    walk = [(1, 1), (1, 2), (1, 3), (1, 4)] + [(r, 4) for r in range(2, 8)]
    for i in range(1, len(walk)):
        assert (_pruned(walk[:i], walk[i]) == 2) == (i == len(walk) - 1)
    s = Scene('走到第 7 列第 4 行時上下都是牆、左右都還沒走過，剩下的格子被切成左邊 18 格與右邊 21 格')
    x0, y0 = 40, 40
    at, P = _board(s, x0, y0)
    tx = 372
    t = [s.label(tx, 62 + i * 30, '', fs=15, anchor='start', fw=600) for i in range(5)]
    _walkto(s, at, walk)
    s.step('數字是走到該格時的步數，紫色是目前的位置。走過的格子與外圍的邊界都是牆，畫成深色。')
    up = s.rect(P(6, 4)[0] - SZ / 2 + 1, P(6, 4)[1] - SZ / 2 + 1, SZ - 2, SZ - 2, fill='none', stroke=C.R, sw=3.5, rx=3)
    dn = s.line(P(7, 4)[0] - SZ / 2, y0 + 7 * SZ + 5, P(7, 4)[0] + SZ / 2, y0 + 7 * SZ + 5, stroke=C.R, sw=9)
    at(7, 3).style('teal')
    at(7, 5).style('warm')
    t[0].set(text='上、下：都是牆', fill=C.R)
    t[1].set(text='左、右：都還沒走過', fill=C.INK)
    s.step('目前位置的上方是走過的格子，下方是外圍的邊界，上下都是牆。左右兩格卻都還沒走過。這就是剪枝二的條件。')
    top = y0 - 5
    bot = y0 + 7 * SZ + 5
    left = x0 - 5
    pts = [(P(1, 1)[0], top)] + [P(*q) for q in walk] + [(P(7, 4)[0], bot), (left, bot), (left, top)]
    ring = s.path(_line(pts) + ' Z', stroke=C.R, sw=4.5, join='round', op=0)
    for q in walk:
        at(*q).text('')
    ring.show()
    t[2].set(text='紅線：牆與目前這格圍成一圈', fill=C.R)
    s.step('路線從緊貼邊界的左上角出發，一格接一格相連，所以走過的格子與外圍的邊界連成一片。再加上目前這格，就圍成一圈。')
    L = _flood(at, (7, 3), set(walk))
    R = _flood(at, (7, 5), set(walk))
    assert sum(map(len, L)) == 18 and sum(map(len, R)) == 21
    for i in range(max(len(L), len(R))):
        for q in (L[i] if i < len(L) else []):
            at(*q).style('teal')
        for q in (R[i] if i < len(R) else []):
            at(*q).style('warm')
        s.phase(170)
    t[3].set(text='左邊 18 格', fill=C.T)
    t[4].set(text='右邊 21 格', fill=C.O)
    s.step('左邊那格在圈內，右邊那格在圈外，兩塊互不相通。往左走，右邊的 21 格就走不到；往右走，左邊的 18 格就走不到。直接返回。')
    return s


def split_corner():
    walk = [(1, 1), (1, 2), (1, 3), (2, 3), (2, 2), (2, 1), (3, 1), (4, 1), (5, 1), (5, 2), (5, 3), (5, 4), (4, 4), (3, 4)]
    for a, b in zip(walk, walk[1:]):
        assert abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
    for i in range(1, len(walk)):
        assert (_pruned(walk[:i], walk[i]) == 3) == (i == len(walk) - 1), i
    s = Scene('走到第 3 列第 4 行時左上角的格子已經走過，夾在中間的兩格都還沒走過，剩下的格子被切成圈內 4 格與圈外 31 格')
    x0, y0 = 40, 40
    at, P = _board(s, x0, y0)
    tx = 372
    t = [s.label(tx, 62 + i * 30, '', fs=15, anchor='start', fw=600) for i in range(5)]
    _walkto(s, at, walk)
    s.step('另一條路線走到第 3 列第 4 行。上下兩格與左右兩格都不是同時為牆，剪枝二不會發現問題。')
    x, y = P(2, 3)
    s.rect(x - SZ / 2 + 1, y - SZ / 2 + 1, SZ - 2, SZ - 2, fill='none', stroke=C.R, sw=3.5, rx=3)
    at(3, 3).style('teal')
    at(2, 4).style('warm')
    t[0].set(text='斜對角：走過了，是牆', fill=C.R)
    t[1].set(text='夾在中間的兩格：都還沒走過', fill=C.INK)
    s.step('但是左上方斜對角的格子已經走過，夾在兩者之間的兩格（青色與橙色）卻都還沒走過。這就是剪枝三的條件。')
    loop = [P(*q) for q in walk[3:]]
    ring = s.path(_line(loop) + ' Z', stroke=C.R, sw=4.5, join='round', op=0)
    for q in walk:
        at(*q).text('')
    ring.show()
    t[2].set(text='紅線：走過的格子圍成一圈', fill=C.R)
    s.step('沿著走過的格子，可以從斜對角那格一路連到目前這格。斜對角那格與目前這格又在角落相碰，所以圍成一圈。')
    A = _flood(at, (3, 3), set(walk))
    B = _flood(at, (2, 4), set(walk))
    assert sum(map(len, A)) == 4 and sum(map(len, B)) == 31
    for i in range(max(len(A), len(B))):
        for q in (A[i] if i < len(A) else []):
            at(*q).style('teal')
        for q in (B[i] if i < len(B) else []):
            at(*q).style('warm')
        s.phase(170)
    t[3].set(text='圈內 4 格', fill=C.T)
    t[4].set(text='圈外 31 格', fill=C.O)
    s.step('夾在中間的兩格，一格在圈內，一格在圈外。路線只能往上下左右走，不能斜著穿過角落，所以兩塊互不相通，直接返回。')
    return s


def cost():
    return log_bars([('只有剪枝一', 10944913053, '約 109 億次', 'bad'),
                     ('剪枝一、二', 46816433, '約 4700 萬次', 'warm'),
                     ('剪枝一、二、三', 14412922, '約 1400 萬次', 'ok')],
                    '描述全部為 ? 時 dfs 的呼叫次數，對數刻度', x0=150, x1=590, hi=11)


def sentinel():
    n, sz = 9, 32
    s = Scene('9×9 的 vis 陣列，最外圈預先標記為走過，7×7 的格子放在 vis[1][1] 到 vis[7][7]')
    x0, y0 = 40, 30
    for i in range(n):
        s.mono(x0 + (i + .5) * sz, y0 - 13, i, fs=12, fill=C.MUTED)
        s.mono(x0 - 14, y0 + (i + .5) * sz, i, fs=12, fill=C.MUTED)
    for r in range(n):
        for c in range(n):
            w = r in (0, 8) or c in (0, 8)
            st = 'wall' if w else 'on' if (r, c) == (1, 1) else 'okfill' if (r, c) == (7, 1) else 'plain'
            s.cell(x0 + c * sz + 1, y0 + r * sz + 1, sz - 2, sz - 2, '', st, rx=3)
    x = 372
    for i, (st, a, b) in enumerate([('on', '起點 vis[1][1]', '程式從 dfs(1, 1, 0) 開始'), ('okfill', '終點 vis[7][1]', '以 r == 7 && c == 1 判斷'),
                                    ('wall', '最外圈的哨兵', '預先標記為走過，當作牆壁')]):
        y = 60 + i * 72
        s.cell(x, y, 28, 28, '', st, rx=4)
        s.label(x + 40, y + 6, a, fs=15, anchor='start', fw=700)
        s.label(x + 40, y + 28, b, fs=14, anchor='start', fill=C.MUTED)
    return s
