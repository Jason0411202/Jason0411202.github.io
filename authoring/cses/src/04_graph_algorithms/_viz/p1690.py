from viz import *

N, FLIGHTS, ANSWER = 4, [(1, 2), (1, 3), (2, 3), (3, 2), (2, 4), (3, 4)], 2
MOD = 10 ** 9 + 7


def _solve(n, flights):
    """與 AC 程式相同的位元 DP。回傳（dp, 計算紀錄），紀錄的城市改回題目的編號 1 到 n：
    (mask, 停在 v, prev, [(從 u 飛來, 該狀態的路線數), …], 結果)。"""
    src = [[] for _ in range(n)]
    for a, b in flights:
        src[b - 1].append(a - 1)
    dp, full, log = [[0] * n for _ in range(1 << n)], (1 << n) - 1, []
    dp[1][0] = 1
    for mask in range(1, full + 1):
        if not mask & 1 or (mask >> (n - 1) & 1 and mask != full):
            continue
        for v in range(1, n):
            if mask >> v & 1:
                prev = mask ^ (1 << v)
                assert prev < mask
                dp[mask][v] = sum(dp[prev][u] for u in src[v]) % MOD
                log.append((mask, v + 1, prev, [(u + 1, dp[prev][u]) for u in src[v]], dp[mask][v]))
    return dp, log


DP, LOG = _solve(N, FLIGHTS)
assert DP[-1][N - 1] == ANSWER


def _set(mask):
    """mask 代表的城市，題目的編號。"""
    return [i + 1 for i in range(20) if mask >> i & 1]


def _names(mask):
    return '、'.join(map(str, _set(mask)))


def _city(s, x, y, v, style, r=19, fs=17):
    return s.cell(x - r, y - r, 2 * r, 2 * r, v, style, fs, r)


def state():
    """走過的集合與停在的城市相同，之後的走法就相同。"""
    s = Scene('自訂例子有 6 座城市：1→2→3→4 與 1→3→2→4 走過的城市相同，也都停在城市 4，之後都只剩城市 5 與 6，合併成同一個狀態，記為 2 條')
    routes = [1, 2, 3, 4], [1, 3, 2, 4]
    assert set(routes[0]) == set(routes[1]) and routes[0][-1] == routes[1][-1]
    x0, step = 20, 58
    for k, route in enumerate(routes):
        y = 44 + k * 84
        s.label(x0 - 19, y - 34, f'路線{"一二"[k]}', fs=15, anchor='start', fw=600, fill=C.INK3)
        for i, v in enumerate(route):
            _city(s, x0 + i * step, y, v, 'on' if i == 3 else 'soft')
            if i:
                s.arrow(x0 + (i - 1) * step + 22, y, x0 + i * step - 23, y, stroke=C.INK3, sw=1.8)
        s.arrow(x0 + 3 * step + 26, y, 264, 86 - 14 + 28 * k, stroke=C.V, sw=2.4, head=10)
    s.rect(272, 30, 236, 112, fill=C.WHITE, stroke=C.V, sw=1.8, rx=12)
    for v in range(1, 7):
        _city(s, 298 + (v - 1) * 37, 60, v, 'on' if v == 4 else 'soft' if v in routes[0] else 'ghost', r=15, fs=15)
    s.label(390, 96, '走過 1、2、3、4，停在 4', fs=16, fw=600)
    s.label(390, 122, '共 2 條路線', fs=17, fw=700, fill=C.V)
    s.arrow(516, 86, 552, 86, stroke=C.V, sw=2.4, head=10)
    s.label(560, 74, '之後的走法相同', fs=16, fw=600, anchor='start')
    s.label(560, 100, '只剩 5、6 沒走過', fs=16, fill=C.INK3, anchor='start')
    return s


def step():
    """dp[mask][v] 的最後一步：從每個 u 飛到 v 的路線數相加。"""
    # 自訂例子：城市 1 到 4 之間的航班決定停在 2、3、4 的路線數，再加上飛往 5 的航班
    inner = [(1, 2), (1, 3), (1, 4), (3, 2), (3, 2), (2, 4), (2, 4), (4, 2), (3, 4), (4, 3)]
    into = [(2, 5), (4, 5), (4, 5), (6, 5)]
    n, prev = 7, 0b001111
    dp, _ = _solve(n, inner + into)
    cnt = {u: dp[prev][u - 1] for u in range(1, 7)}
    total = dp[prev | 1 << 4][4]
    assert [cnt[u] for u in (2, 3, 4, 6)] == [3, 2, 4, 0] and total == sum(cnt[u] for u, _ in into) == 11
    terms = ' + '.join(str(cnt[u]) for u, _ in into)
    s = Scene(f'自訂例子：飛到城市 5 之前走過 1、2、3、4，停在 2、3、4 的路線各有 3、2、4 條。城市 2 有 1 班、城市 4 有 2 班飛往 5，城市 3 沒有，城市 6 還沒走過，合計 {terms} = {total} 條')
    s.rect(0, 26, 258, 232, fill=C.PAPER2, stroke=C.LINE2, sw=1.6, rx=16)
    s.label(129, 10, '飛到 5 之前走過的城市', fs=16, fw=700)
    pos = {1: (38, 142), 2: (210, 64), 3: (210, 142), 4: (210, 220), 5: (434, 142), 6: (210, 304)}
    for v, (x, y) in pos.items():
        _city(s, x, y, v, 'on' if v == 5 else 'ghost' if v == 6 else 'soft', r=21, fs=18)
    for u in (2, 3, 4):
        s.label(pos[u][0] - 32, pos[u][1], f'停在 {u}：{cnt[u]} 條', fs=16, anchor='end', fw=600)
    s.label(pos[6][0] - 32, pos[6][1], '還沒走過 6：0 條', fs=16, anchor='end', fill=C.MUTED, fw=500)

    def fly(u, bend, style, t=0.44):
        """從 u 飛往 5 的弧線，弧線上寫這一班航班貢獻的路線數。"""
        (x1, y1), (x2, y2) = pos[u], pos[5]
        color, sw = EDGES[style]
        L = math.hypot(x2 - x1, y2 - y1)
        dx, dy = (x2 - x1) / L, (y2 - y1) / L
        nx, ny = dy, -dx
        k = bend / 60
        a = (x1 + dx * 25 + nx * 6 * k, y1 + dy * 25 + ny * 6 * k)
        b = (x2 - dx * 25 + nx * 12 * k, y2 - dy * 25 + ny * 12 * k)
        s.arrow(*a, *b, stroke=color, sw=sw, bend=bend, head=10)
        qx, qy = (a[0] + b[0]) / 2 + nx * bend, (a[1] + b[1]) / 2 + ny * bend
        mx = (1 - t) ** 2 * a[0] + 2 * t * (1 - t) * qx + t * t * b[0]
        my = (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * qy + t * t * b[1]
        s.rect(mx - 17, my - 12, 34, 24, fill=C.PAPER, stroke='none', sw=0, rx=5)
        s.mono(mx, my, f'+{cnt[u]}', fs=17, fill=color, fw=700)

    fly(2, 0, 'on')
    fly(4, 26, 'on')
    fly(4, -26, 'on')
    fly(6, -44, 'idle')
    s.label(pos[5][0] + 32, 114, '走過 1、2、3、4、5，停在 5', fs=16, anchor='start', fw=600)
    s.label(pos[5][0] + 32, 142, f'{terms} = {total} 條', fs=18, anchor='start', fw=700, fill=C.V)
    return s


def mask():
    """n = 4 時 15 個集合中，哪些需要計算。"""
    s = Scene('n 等於 4 時，0101 代表走過城市 1 與 3。0001 到 1111 共 15 個集合中，不含城市 1 的 7 個、含有城市 4 但還沒走完的 3 個都跳過，需要計算的是 0001、0011、0101、0111、1111')
    s.label(92, 12, '城市', fs=15, anchor='end', fill=C.MUTED)
    for i, b in enumerate('0101'):
        x = 104 + i * 50
        s.mono(x + 22, 12, 4 - i, fs=16, fill=C.MUTED)
        s.cell(x, 28, 44, 42, b, 'soft' if b == '1' else 'ghost', fs=20)
    s.label(322, 38, '走過城市 1 與 3', fs=16, anchor='start', fw=600)
    s.label(322, 62, '轉成十進位是 4 + 1 = 5', fs=16, anchor='start', fill=C.INK3)
    s.line(0, 92, 640, 92, stroke=C.LINE, dash='4 5')
    s.legend(44, 116, [('soft', '需要計算'), ('dim', '不含城市 1，跳過'), ('bad', '含有城市 4 但還沒走完，跳過')], fs=15, gap=26)
    kinds = {'soft': [], 'dim': [], 'bad': []}
    w, h, gap = 72, 42, 8
    for m in range(1, 16):
        kind = 'dim' if not m & 1 else 'bad' if m >> 3 & 1 and m != 15 else 'soft'
        kinds[kind].append(m)
        r, c = divmod(m, 8)
        s.cell(4 + c * (w + gap), 142 + r * (h + 10), w, h, format(m, '04b'), kind, fs=18)
    assert [len(v) for v in kinds.values()] == [5, 7, 3] and kinds['soft'] == sorted({1} | {e[0] for e in LOG})
    assert len(kinds['soft']) == 2 ** (N - 2) + 1
    return s


CARD_W, CARD_H = 118, 106
MINI = {1: (22, 40), 2: (59, 19), 3: (59, 61), 4: (96, 40)}


class _Card:
    """一個狀態：四座城市的小地圖，塗色的是走過的城市，深紫色是停在的城市，下方是路線數。"""

    def __init__(self, s, x, y, m, v, cnt):
        self.x, self.y = x, y
        self.g = s.g(x, y)
        self.r = self.g.rect(0, 0, CARD_W, CARD_H, fill=C.WHITE, stroke=C.LINE2, sw=1.6, rx=12)
        for c, (cx, cy) in MINI.items():
            self.g.cell(cx - 13, cy - 13, 26, 26, c, 'on' if c == v else 'soft' if m >> (c - 1) & 1 else 'ghost', 14, 13)
        self.t = self.g.label(CARD_W / 2, 91, f'{cnt} 條', fs=17, fw=700)
        self.right, self.left = (x + CARD_W + 5, y + CARD_H / 2), (x - 6, y + CARD_H / 2)

    def style(self, name):
        fill, stroke, _, sw = STYLES[name]
        self.r.set(fill=fill, stroke=C.LINE2 if name == 'plain' else stroke, sw=2.4 if name != 'plain' else 1.6)
        self.t.set(fill={'ok': C.G, 'soft': C.V, 'warm': C.O}.get(name, C.INK))
        return self


def run():
    """範例推演：依 mask 由小到大計算每個狀態的路線數。"""
    s = Scene('範例依集合由小到大計算：走過 1、2 停在 2 與走過 1、3 停在 3 各 1 條；走過 1、2、3 停在 2 與停在 3 各 1 條；走過全部城市停在 4 是 1 + 1 = 2 條')
    pos = {1: (24, 76), 2: (118, 22), 3: (118, 130), 4: (212, 76)}
    g = s.graph(pos, FLIGHTS, directed=True, r=19, fs=17, edge='ink')
    # 右上角的計算區：每一班飛往 v 的航班一列
    px, pr = 276, 620
    title = s.label(px, 20, '一開始：走過 1，停在 1', fs=17, anchor='start', fw=700)
    lines = [(s.label(px, 54 + 28 * i, '從 1 飛來', fs=16, anchor='start', fill=C.INK3).hide(),
              s.label(pr, 54 + 28 * i, '0 條', fs=16, anchor='end', fw=700, fill=C.INK3).hide()) for i in range(2)]
    rule = s.line(px, 98 + 2, pr, 98 + 2, stroke=C.LINE2).hide()
    total = s.label(pr, 120, '合計 1 條', fs=17, anchor='end', fw=700, fill=C.V).hide()
    X, top, low = [0, 188, 376, 564], 200, 342
    mid = (top + low) / 2
    place = {(1, 1): (X[0], mid), (3, 2): (X[1], top), (5, 3): (X[1], low), (7, 3): (X[2], top), (7, 2): (X[2], low), (15, 4): (X[3], mid)}
    # 還沒計算的狀態先畫虛線框，上方是集合的二進位與十進位
    head = {}
    for (m, v), (x, y) in place.items():
        s.rect(x, y, CARD_W, CARD_H, fill='none', stroke=C.LINE2, sw=1.4, rx=12, dash='5 5')
        head[m, v] = s.mono(x + CARD_W / 2, y - 13, f'{m:04b} = {m}', fs=14, fill=C.FAINT)
    card = {k: _Card(s, *p, *k, DP[k[0]][k[1] - 1]) for k, p in place.items()}
    # 有路線的轉移才畫箭頭
    link = {}
    for m, v, prev, terms, _ in LOG:
        for u, c in terms:
            if c:
                a, b = card[prev, u], card[m, v]
                (x1, y1), (x2, y2) = a.right, b.left
                ar = s.arrow(x1, y1, x2, y2, stroke=C.V, sw=2.4, head=9).hide()
                # 斜的箭頭成對出現，標籤放在兩個箭頭之間
                if y1 == y2:
                    at = (x1 + x2) / 2, y1 - 13
                else:
                    yc = mid + CARD_H / 2
                    at = (x2 - 15, yc + (26 if y2 > y1 else -26)) if prev == 1 else (x1 + 15, yc + (26 if y2 < y1 else -26))
                lab = s.mono(*at, f'{u}→{v}', fs=14, fill=C.V, fw=700).hide()
                link[prev, u, m, v] = ar, lab
    assert set(place) == {(1, 1)} | {(m, v) for m, v, _, _, c in LOG if c}
    for k, c in card.items():
        if k != (1, 1):
            c.g.hide()
    card[1, 1].style('soft')
    head[1, 1].set(fill=C.INK3)
    s.step('左上角是範例的航班。每張卡片是一個狀態：紫框是走過的城市，深紫色是停在的城市，下方是路線數。最初只走過城市 1，算 1 條。虛線框是還沒計算的狀態。')
    texts = {
        (3, 2): '下一個集合是 0011，停在 2。橙色卡片是來源：從 1 飛來有 1 條。城市 3 還沒走過，從 3 飛來是 0 條。合計 1 條。',
        (5, 3): '下一個集合是 0101，停在 3。從 1 飛來有 1 條；城市 2 還沒走過，從 2 飛來是 0 條。合計 1 條。',
        (7, 2): '下一個集合是 0111，先算停在 2。飛來之前走過 1、3：起點 1 不會再經過，停在 1 的是 0 條；停在 3 的有 1 條。合計 1 條。',
        (7, 3): '同樣是 0111，再算停在 3。飛來之前走過 1、2：停在 1 的是 0 條，停在 2 的有 1 條。合計 1 條。',
        (15, 4): '1001、1011、1101 含有 4 但還沒走完，跳過。最後是 1111，停在 4：從 2 飛來有 1 條，從 3 飛來有 1 條，合計 1 + 1 = 2 條。',
    }
    done = [(1, 1)]
    for m, v, prev, terms, res in LOG:
        if not res:
            assert m == 15 and v < 4      # 走過全部城市卻停在 2 或 3，中途已經經過 4，沒有這種路線
            continue
        for k in done:
            card[k].style('plain')
        for a, b in link.values():
            a.set(stroke=C.LINE2)
            b.set(fill=C.MUTED)
        for a, b in FLIGHTS:
            g.edge(a, b).style('on' if b == v else 'dim')
        for u in g:
            g[u].style('on' if u == v else 'plain')
        title.set(text=f'走過 {_names(m)}，停在 {v}')
        total.hide()
        rule.hide()
        assert len(terms) == 2 and res == sum(c for _, c in terms)
        for (left, right), (u, c) in zip(lines, terms):
            seen = prev >> (u - 1) & 1
            assert seen or c == 0
            left.set(text=f'從 {u} 飛來：走過 {_names(prev)}，停在 {u}' if seen else f'從 {u} 飛來：還沒走過 {u}', fill=C.INK if c else C.FAINT).show()
            right.set(text=f'{c} 條', fill=C.O if c else C.FAINT).show()
            if c:
                card[prev, u].style('warm')
        s.phase(1300)
        for u, c in terms:
            if c:
                ar, lab = link[prev, u, m, v]
                ar.show().set(stroke=C.V)
                lab.show().set(fill=C.V)
        card[m, v].g.show()
        card[m, v].style('soft')
        head[m, v].set(fill=C.INK3)
        rule.show()
        total.set(text=f'合計 {res} 條').show()
        s.step(texts[m, v])
        done.append((m, v))
    for k in done[:-1]:
        card[k].style('plain')
    for a, b in link.values():
        a.set(stroke=C.G)
        b.set(fill=C.G)
    card[15, 4].style('ok')
    total.set(fill=C.G)
    s.step('答案是 `dp[1111][4] = 2`。沿著綠色箭頭，上排是 1 → 2 → 3 → 4，下排是 1 → 3 → 2 → 4，正好 2 條路線。')
    return s
