"""2176 Counting Bishops：把同色的右上斜線由短到長處理，先放的主教各擋住目前斜線的一格。"""
from itertools import combinations

from viz import C, Scene, num

N, K = 5, 4


def _lens(n, color):
    return sorted(min(s + 1, 2 * n - 1 - s) for s in range(2 * n - 1) if s % 2 == color)


def _dp(n, color):
    """回傳每處理一條斜線之後的 f，第 0 列是還沒處理任何斜線。"""
    f = [1] + [0] * n
    rows = [f[:]]
    for L in _lens(n, color):
        for j in range(n, 0, -1):
            free = L - (j - 1)
            if free > 0:
                f[j] += f[j - 1] * free
        rows.append(f[:])
    return rows


def _brute(n, k, color=None):
    cells = [(r, c) for r in range(n) for c in range(n) if color is None or (r + c) % 2 == color]
    return sum(1 for q in combinations(cells, k)
               if len({r + c for r, c in q}) == k and len({r - c for r, c in q}) == k)


F0, F1 = _dp(N, 0)[-1], _dp(N, 1)[-1]
assert F0 == [1, 13, 46, 46, 8, 0] and F1 == [1, 12, 38, 32, 4, 0]
assert sum(F0[j] * F1[K - j] for j in range(K + 1)) == 2728 == _brute(N, K)
for _n in range(1, 5):
    for _c in (0, 1):
        assert all(_dp(_n, _c)[-1][j] == _brute(_n, j, _c) for j in range(_n + 1))


def _bishop(s, cell, k=1.0):
    """蓋住整格的紫底，中間是白色的主教。"""
    g = s.g(cell.cx, cell.cy)
    g.rect(-cell.w / 2, -cell.h / 2, cell.w, cell.h, fill=C.V, stroke=C.V, sw=1.6, rx=3)
    g.path(f'M0 {num(-13 * k)} C{num(8 * k)} {num(-5 * k)} {num(9 * k)} {num(1 * k)} {num(5 * k)} {num(5 * k)} H{num(-5 * k)} '
           f'C{num(-9 * k)} {num(1 * k)} {num(-8 * k)} {num(-5 * k)} 0 {num(-13 * k)} Z', fill=C.WHITE, stroke='none', sw=0)
    g.rect(-9 * k, 8 * k, 18 * k, 4 * k, fill=C.WHITE, stroke='none', sw=0, rx=2)
    return g


class _Board:
    def __init__(self, s, x, y, z=44, color=None, n=N, index=True):
        self.s, self.z, self.n = s, z, n
        self.c = s.grid(x, y, n, n, size=z - 3, gap=3, style='plain', rx=3)
        self.x, self.y = x, y
        for r in range(n):
            for c in range(n):
                k = (r + c) % 2
                self.c[r][c].style('dim' if color is not None and k != color else 'plain' if k == 0 or color is not None else 'black')
        if index:
            for i in range(n):
                s.mono(x - 13, self.c[i][0].cy, i, fs=13, fill=C.MUTED)
                s.mono(self.c[0][i].cx, y - 12, i, fs=13, fill=C.MUTED)

    def __getitem__(self, rc):
        return self.c[rc[0]][rc[1]]

    def up(self, t):
        """右上斜線 r + c = t 的格子，由左下到右上。"""
        return [(r, t - r) for r in range(self.n - 1, -1, -1) if 0 <= t - r < self.n]

    def down(self, d):
        """右下斜線 r - c = d 的格子，由左上到右下。"""
        return [(r, r - d) for r in range(self.n) if 0 <= r - d < self.n]

    def ray(self, cells, color, sw=3, over=0.3, **kw):
        """穿過整條斜線的線段，兩端各多出 over 格。"""
        a, b = self[cells[0]], self[cells[-1]]
        e = self.z * over
        k = 1 if b.cy >= a.cy else -1
        return self.s.line(a.cx - e, a.cy - k * e, b.cx + e, b.cy + k * e, stroke=color, sw=sw, cap='round', **kw)


def split():
    s = Scene('5 × 5 棋盤依 r + c 的奇偶分成兩色，(2, 1) 的主教所在的兩條斜線全部是同一種顏色；右邊把兩種顏色分開，各自計算')
    z = 38
    b = _Board(s, 16, 60, z)
    assert {(r + c) % 2 for r, c in b.up(3) + b.down(1)} == {1}
    b.ray(b.up(3), C.V)
    b.ray(b.down(1), C.V)
    _bishop(s, b[2, 1], k=0.9)
    s.label(16 + 95, 14, '同一條斜線只有一種顏色', fs=15, fill=C.INK3, fw=700)
    for k in (0, 1):
        x = 16 + 245 * (k + 1) + 10
        q = _Board(s, x, 60, z, color=k)
        cnt = 0
        for r in range(N):
            for c in range(N):
                if (r + c) % 2 == k:
                    q[r, c].text(r + c).style('plain' if k == 0 else 'black')
                    cnt += 1
        s.label(x + 95, 14, f'顏色 {k}：{cnt} 格', fs=15, fill=C.INK3, fw=700)
    s.label(16 + 245 + 10 + 95 + 122, 60 + 5 * z + 22, '格子內是 r + c，同色的奇偶相同', fs=13, fill=C.MUTED)
    return s


def order():
    s = Scene('5 × 5 棋盤顏色 0 的右上斜線由短到長處理：依序放在 (0, 0)、(0, 2)、(4, 2)，每條斜線被擋住的格數恰好等於先前放的主教數，最後一條剩 5 - 3 = 2 格')
    b = _Board(s, 18, 22, 52, color=0)
    seq = [(0, 1), (8, 1), (2, 3), (6, 3), (4, 5)]
    assert sorted(L for _, L in seq) == _lens(N, 0) == [L for _, L in seq]
    o = s.ops(b.x + 5 * 52 + 50, 0, [f'長度 {L}' for _, L in seq], w=92, h=38, gap=10, fs=16, heads=('斜線', '還能放的格數'))
    placed = []

    def show(k):
        """標出第 k 條斜線，回傳還能放的格子。"""
        for r in range(N):
            for c in range(N):
                if (r + c) % 2 == 0 and (r, c) not in placed:
                    b[r, c].style('plain')
        t, L = seq[k]
        cells = b.up(t)
        assert len(cells) == L
        stop = [q for q in cells if q[0] - q[1] in {r - c for r, c in placed}]
        free = [q for q in cells if q not in stop]
        assert len(stop) == len(placed) and len(free) == L - len(placed)
        for q in cells:
            b[q].style('bad' if q in stop else 'ok')
        o.now(k)
        o.out(k, f'{L} - {len(placed)} = {len(free)}', color=C.G if free else C.R)
        return free

    def put(q):
        placed.append(q)
        b.ray(b.down(q[0] - q[1]), C.O, sw=2.6, over=0.36, dash='7 5')
        _bishop(s, b[q])

    s.step('只看顏色 0。右上斜線有 5 條，長度是 1、3、5、3、1。由短到長處理，每條最多放一個主教。右邊記錄還能放的格數。')
    free = show(0)
    s.phase(700)
    assert free == [(0, 0)]
    put((0, 0))
    s.step('長度 1 的 (0, 0)：還沒有主教，1 格都能放。放下之後，橙色虛線是它的右下斜線，經過後面的每一條右上斜線。')
    assert show(1) == []
    s.step('另一條長度 1 的 (4, 4)：被 (0, 0) 的主教擋住（紅色），剩 0 格，不能放。')
    free = show(2)
    assert free == [(2, 0), (0, 2)]
    s.phase(900)
    put((0, 2))
    s.step('長度 3：先前 1 個主教恰好擋住 (1, 1) 這一格，剩 (0, 2) 與 (2, 0) 兩格可以放，這裡放在 (0, 2)。')
    free = show(3)
    assert free == [(4, 2)]
    s.phase(900)
    put((4, 2))
    s.step('另一條長度 3：先前 2 個主教各擋住 1 格，剩 1 格，放在 (4, 2)。')
    free = show(4)
    assert len(free) == 2
    s.step('長度 5：先前 3 個主教各擋住 1 格，三格互不相同，剩 5 - 3 = 2 格。不論前面怎麼放，被擋住的格數都等於主教的個數。')
    return s


def spans():
    s = Scene('三種長度的右上斜線經過的右下斜線編號：長度 1 是 0，長度 3 是 -2、0、2，長度 5 是 -4、-2、0、2、4，短的包含在長的裡面')
    x0, step = 250, 82
    for i, d in enumerate(range(-4, 5, 2)):
        s.mono(x0 + i * step, 14, d, fs=17, fill=C.INK3, fw=700)
    s.label(x0 - 50, 14, '右下斜線的編號 r - c', fs=14, fill=C.MUTED, anchor='end')
    for k, (t, L) in enumerate(((0, 1), (2, 3), (4, 5))):
        y = 58 + k * 46
        ds = sorted(r - (t - r) for r in range(N) if 0 <= t - r < N)
        assert ds == list(range(-(L - 1), L, 2))
        xs = [x0 + (d + 4) / 2 * step for d in ds]
        s.rect(xs[0] - 24, y - 17, xs[-1] - xs[0] + 48, 34, fill=C.VL, stroke=C.VM, sw=1.4, rx=17)
        for d, x in zip(ds, xs):
            s.circle(x, y, 8, fill=C.V, stroke='none', sw=0)
        s.label(x0 - 50, y, f'長度 {L}（r + c = {t}）', fs=15, fill=C.INK3, anchor='end', fw=600)
    for d in (-2, 0, 2):
        x = x0 + (d + 4) / 2 * step
        s.line(x, 58 + (46 if d else 0) + 10, x, 58 + 92 - 10, stroke=C.V, sw=1.6, dash='4 4')
    return s


def wrong():
    s = Scene('先處理長度 5 的斜線時：主教放在 (0, 4)，長度 3 的斜線仍有 3 格可放；放在 (2, 2)，長度 3 的斜線只剩 2 格')
    z = 42
    for k, q in enumerate(((0, 4), (2, 2))):
        x = 18 + k * 330
        b = _Board(s, x, 50, z, color=0)
        d = q[0] - q[1]
        left = 0
        for p in b.up(2):
            hit = p[0] - p[1] == d
            b[p].style('bad' if hit else 'ok')
            left += not hit
        assert left == (3, 2)[k]
        b.ray(b.down(d), C.O, sw=2.6, over=0.36, dash='7 5')
        _bishop(s, b[q])
        s.label(x + 105, 12, f'主教先放在 ({q[0]}, {q[1]})', fs=15, fill=C.INK3, fw=700)
        s.label(x + 105, 50 + 5 * z + 22, f'長度 3 的斜線剩 {left} 格', fs=15, fill=C.G if k == 0 else C.R, fw=700)
    return s


def run():
    rows = _dp(N, 0)
    lens = _lens(N, 0)
    assert rows == [[1, 0, 0, 0, 0, 0], [1, 1, 0, 0, 0, 0], [1, 2, 0, 0, 0, 0], [1, 5, 4, 0, 0, 0], [1, 8, 14, 4, 0, 0], [1, 13, 46, 46, 8, 0]]
    s = Scene('範例 n = 5 的顏色 0：斜線長度 1、1、3、3、5 逐條處理，最後放 0 到 5 個主教的方法數是 1、13、46、46、8、0')
    t = s.table(0, 0, [[''] * 6 for _ in range(6)], w=74, h=42, gap=20, gapy=28, first=(0, 0), style='ghost', fs=19, headfs=15,
                rows=['起點'] + [f'長度 {L}' for L in lens], cols=[f'j = {j}' for j in range(6)])
    for j in range(6):
        t[0, j].text(rows[0][j]).style('plain')
    arrows = []

    def link(i, j):
        L, free = lens[i - 1], lens[i - 1] - (j - 1)
        arrows.append(t.arrow((i - 1, j), (i, j), stroke=C.INK3, inset=0.42))
        a, b = t[i - 1, j - 1], t[i, j]
        arrows.append(s.arrow(a.x + a.w - 6, a.y + a.h + 1, b.x + 8, b.y - 2, stroke=C.V, sw=2.2))
        arrows.append(s.mono(b.x + 9, (a.y + a.h + b.y) / 2 - 3, f'×{free}', fs=15, fill=C.V, fw=700, anchor='start'))
        t[i - 1, j].style('pale')
        t[i - 1, j - 1].style('soft')

    s.step('每一列代表處理完一條斜線之後，放 j 個主教的方法數。還沒處理任何斜線時，只有「放 0 個」1 種方法。')
    caps = {
        1: (1, '長度 1，放第 1 個主教時沒有格子被擋住，有 1 格可放：0 + 1 × 1 = 1。放 0 個永遠只有 1 種。'),
        2: (1, '另一條長度 1。灰色箭頭是這條不放，紫色箭頭是在這條放一個：1 + 1 × 1 = 2。j = 2 時可放的只有 1 - 1 = 0 格，不能放。'),
        3: (2, '長度 3，看 j = 2：先前已有 1 個主教，擋住 1 格，剩 2 格，得到 0 + 2 × 2 = 4。j = 1 是 2 + 1 × 3 = 5。'),
        4: (2, '另一條長度 3，看 j = 2：不放是 4，放是 5 × 2 = 10，合計 14。'),
        5: (3, '長度 5，看 j = 3：不放是 4，放是 14 × (5 - 2) = 42，合計 46。整列就是顏色 0 的結果。'),
    }
    for i in range(1, 6):
        for a in arrows:
            a.hide()
        arrows.clear()
        for q in range(i):
            for j in range(6):
                t[q, j].style('idle')
        j, cap = caps[i]
        L = lens[i - 1]
        assert rows[i][j] == rows[i - 1][j] + rows[i - 1][j - 1] * max(0, L - (j - 1))
        link(i, j)
        t[i, j].style('on')
        s.phase(800)
        for q in range(6):
            t[i, q].text(rows[i][q]).style('on' if q == j else 'plain')
        if i == 5:
            for q in range(6):
                if q != j:
                    t[i, q].style('ok')
        s.step(cap)
    return s


def merge():
    s = Scene('k = 4 的合併：顏色 0 放 j 個、顏色 1 放 4 - j 個，五種分法的方法數相乘再相加，得到 2728')
    w, gap = 92, 26
    tot = 0
    s.label(150, 24, '顏色 0', fs=15, fill=C.INK3, anchor='end', fw=600)
    s.label(150, 104, '顏色 1', fs=15, fill=C.INK3, anchor='end', fw=600)
    s.label(150, 172, '相乘', fs=15, fill=C.INK3, anchor='end', fw=600)
    for j in range(K + 1):
        x = 170 + j * (w + gap)
        s.cell(x, 0, w, 44, F0[j], 'soft', fs=20)
        s.label(x + w / 2, 56, f'放 {j} 個', fs=13, fill=C.MUTED)
        s.cell(x, 80, w, 44, F1[K - j], 'teal', fs=20)
        s.label(x + w / 2, 136, f'放 {K - j} 個', fs=13, fill=C.MUTED)
        p = F0[j] * F1[K - j]
        tot += p
        s.mono(x + w / 2, 172, p, fs=19, fill=C.INK, fw=700)
        if j:
            s.mono(x - gap / 2, 172, '+', fs=18, fill=C.MUTED)
    assert tot == 2728
    s.mono(170 + (5 * w + 4 * gap) / 2, 208, f'= {tot}', fs=20, fill=C.G, fw=700)
    return s
