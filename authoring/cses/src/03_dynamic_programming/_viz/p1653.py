from itertools import permutations

from viz import *

CAP = 10
WT = [4, 8, 6, 1]
N = len(WT)


def _board(state, w):
    """第 w 重的人在狀態 (趟數, 最後一趟重量) 之後進電梯。"""
    trips, last = state
    return (trips, last + w) if w <= CAP - last else (trips + 1, w)


def _solve():
    """與 AC 程式相同的位元 DP。"""
    dp = [(N + 1, 0)] * (1 << N)
    dp[0] = (1, 0)
    for mask in range(1, 1 << N):
        dp[mask] = min(_board(dp[mask ^ 1 << i], WT[i]) for i in range(N) if mask >> i & 1)
    return dp


DP = _solve()
assert DP[-1] == (2, 9) and DP[0b0111] == (2, 8)


def _trips(order):
    """依序進電梯得到的每一趟。"""
    out = [[]]
    for w in order:
        if w <= CAP - sum(out[-1]):
            out[-1].append(w)
        else:
            out.append([w])
    return out


for _m in range(1 << N):  # 每個子集合都與枚舉所有順序的結果相同
    _g = [WT[i] for i in range(N) if _m >> i & 1]
    assert DP[_m] == min((len(t), sum(t[-1])) for t in map(_trips, permutations(_g)))


def _car(s, x, y, u, parts, h=32, fs=16):
    """一趟電梯：外框的長度是載重上限，parts 是依序進電梯的 (體重, 樣式)。"""
    s.rect(x, y, CAP * u, h, fill=C.WHITE, stroke=C.LINE2, sw=1.4, rx=5)
    out = []
    for w, st in parts:
        out.append(s.cell(x, y, w * u, h, w, st, fs=fs, rx=5))
        x += w * u
    return out


def order():
    """任何一種分法都可以改成依序進電梯，趟數不會變多。"""
    split = [[4], [6], [8, 1]]
    line = [w for t in split for w in t]
    ride = _trips(line)
    assert sorted(line) == sorted(WT) and ride == [[4, 6], [8, 1]] and len(ride) <= len(split)
    s = Scene('把 4 一趟、6 一趟、8 與 1 一趟的分法排成 4、6、8、1 的順序，依規則進電梯時 6 併入第一趟，由 3 趟變成 2 趟')
    u, dx = 18, 204
    st = lambda w: 'ok' if w == 6 else 'soft'
    s.label(0, 0, '一種分法：3 趟', fs=16, fw=700, anchor='start')
    for k, t in enumerate(split):
        _car(s, k * dx, 18, u, [(w, st(w)) for w in t])
        s.label(k * dx + CAP * u / 2, 64, f'第 {k + 1} 趟', fs=13, fill=C.MUTED)
    s.arrow(-20, 34, -20, 118, stroke=C.INK3, sw=1.8, bend=14)
    s.label(0, 102, '同一趟的人相鄰，排成一個順序', fs=16, fw=700, anchor='start')
    x = 0
    for k, t in enumerate(split):
        x0 = x
        for w in t:
            s.cell(x, 120, w * u, 32, w, st(w), fs=16, rx=5)
            x += w * u
        s.brace(x0 + 3, x - 3, 156, f'第 {k + 1} 趟', fs=13, depth=6)
    s.arrow(-20, 138, -20, 236, stroke=C.INK3, sw=1.8, bend=14)
    s.label(0, 206, '依序進電梯，放不下才開新的一趟：2 趟', fs=16, fw=700, anchor='start')
    for k, t in enumerate(ride):
        _car(s, k * dx, 224, u, [(w, st(w)) for w in t])
        s.label(k * dx + CAP * u / 2, 270, f'第 {k + 1} 趟', fs=13, fill=C.MUTED)
    return s


def six():
    """同一群人的六種順序，每一種都化成 (趟數, 最後一趟重量)。"""
    group = (4, 8, 6)
    rows = sorted(((len(t), sum(t[-1])), p, t) for p in permutations(group) for t in [_trips(p)])
    best = rows[0][0]
    assert best == DP[0b0111] == (2, 8) and {r[0] for r in rows} == {(2, 8), (2, 10), (3, 4), (3, 6)}
    s = Scene('體重 4、8、6 的六種進電梯順序：4 6 8 與 6 4 8 是 2 趟而且最後一趟重 8，最好；其餘四種的最後一趟較重，或需要 3 趟')
    u, dy, x0 = 11, 42, 130
    s.label(50, 0, '進電梯的順序', fs=14, fill=C.MUTED)
    s.label(x0 + 167, 0, '每一趟的人，紫色是最後一趟', fs=14, fill=C.MUTED)
    s.label(x0 + 418, 0, '（趟數，重量）', fs=14, fill=C.MUTED)
    s.rect(-10, 17, x0 + 482, dy * 2, fill=C.GL, stroke=C.G, sw=1.6, rx=9, op=0.55)
    for k, (key, p, t) in enumerate(rows):
        y = 24 + k * dy
        s.cells(0, y, p, size=30, gap=5, style='plain', fs=16, h=28)
        for q, trip in enumerate(t):
            _car(s, x0 + q * (CAP * u + 12), y, u, [(w, 'soft' if q == len(t) - 1 else 'dim') for w in trip], h=28, fs=16)
        s.mono(x0 + 418, y + 14, f'({key[0]}, {key[1]})', fs=17, fw=700, fill=C.G if key == best else C.MUTED)
    return s


def keep():
    """趟數優先、其次重量：再加入同一個人，仍然不會比較差。"""
    s = Scene('情況一：A 與 B 都是 2 趟，最後一趟重 8 與 10，加入體重 1 之後 A 是 2 趟、B 是 3 趟。情況二：A 是 2 趟重 8、B 是 3 趟重 4，加入體重 5 之後都是 3 趟，A 重 5、B 重 9')
    u = 16
    xa, xb = 74, 372
    s.label(xa + 80, 0, '目前的最後一趟', fs=14, fill=C.MUTED)
    s.label(xb + 80, 0, '加入之後的最後一趟', fs=14, fill=C.MUTED)
    y = 22
    for title, a, b, w, why in (('情況一：趟數相同，A 較輕，加入體重 1 的人', (2, 8), (2, 10), 1, 'A 少一趟'),
                                ('情況二：A 的趟數較少，加入體重 5 的人', (2, 8), (3, 4), 5, 'A 較輕')):
        assert a < b and _board(a, w) <= _board(b, w)
        s.label(0, y + 6, title, fs=16, fw=700, anchor='start')
        for name, st in (('A', a), ('B', b)):
            y += 28 if name == 'A' else 46
            new = _board(st, w)
            fit = new[0] == st[0]
            s.mono(8, y + 16, name, fs=18, fw=700, fill=C.G if name == 'A' else C.MUTED)
            s.label(xa - 12, y + 16, f'{st[0]} 趟', fs=16, anchor='end')
            _car(s, xa, y, u, [(st[1], 'soft')])
            s.arrow(xa + 170, y + 21, xb - 54, y + 21, stroke=C.INK3, sw=1.8)
            s.label((xa + 170 + xb - 54) / 2, y + 7, '放得下' if fit else '放不下', fs=14, fill=C.G if fit else C.R, fw=600)
            s.label(xb - 12, y + 16, f'{new[0]} 趟', fs=16, anchor='end', fw=700 if new[0] > st[0] else None)
            _car(s, xb, y, u, ([(st[1], 'soft')] if fit else []) + [(w, 'warm')])
        s.label(xb + 176, y - 7, why, fs=16, fw=700, fill=C.G, anchor='start')
        y += 58
    return s


class _State:
    """畫面上的一個狀態：左邊是趟數，右邊的外框是最後一趟，長度是載重上限。"""

    def __init__(self, s, x, y, u, h=32):
        self.s, self.x, self.y, self.u, self.h = s, x, y, u, h
        self.t = s.label(x - 12, y + h / 2, '', fs=16, anchor='end', fw=400)
        self.box = s.rect(x, y, CAP * u, h, fill=C.WHITE, stroke=C.LINE2, sw=1.4, rx=5)

    def put(self, trips, parts):
        x = self.x
        self.t.set(text=f'{trips} 趟')
        self.cells = []
        for w, st in parts:
            self.cells.append(self.s.cell(x, self.y, w * self.u, self.h, w, st, fs=16, rx=5))
            x += w * self.u
        return self


def last():
    """4、8、6 三個人：枚舉最後一個進電梯的人。"""
    mask = 0b0111
    ids = [i for i in range(N) if mask >> i & 1]
    s = Scene('體重 4、8、6 三個人，分別假設最後進電梯的是 4、8、6：由其他兩人最好的結果加入這個人，三種結果是 2 趟重 10、2 趟重 8、2 趟重 10，取 2 趟重 8')
    u, dy, xr, xa, xb = 14, 58, 84, 246, 502
    for x, text in ((22, '最後進'), (xr + 36, '其他人'), (xa + 70, '其他人最好的結果'), (xb + 70, '加入之後')):
        s.label(x, 0, text, fs=14, fill=C.MUTED)
    band = s.rect(-8, 16, xb + 156, 48, fill=C.GL, stroke=C.G, sw=1.6, rx=9, op=0)
    rows = []
    for k, i in enumerate(ids):
        y = 24 + k * dy
        rest = [WT[q] for q in ids if q != i]
        who = s.cell(6, y, 34, 32, WT[i], 'warm', fs=17)
        s.cells(xr, y, rest, size=34, gap=5, style='plain', fs=17, h=32)
        src = _State(s, xa, y, u).put(DP[mask ^ 1 << i][0], [(DP[mask ^ 1 << i][1], 'soft')])
        dst = _State(s, xb, y, u)
        arrow = s.arrow(xa + 150, y + 21, xb - 54, y + 21, stroke=C.INK3, sw=1.8).hide()
        why = s.label((xa + 150 + xb - 54) / 2, y + 7, '', fs=14, fw=600)
        rows.append((i, y, who, src, dst, arrow, why))
    s.step('要算出 4、8、6 三個人最好的結果。最後進電梯的人（橙色）有三種可能，各畫成一列。其他兩人最好的結果已經算好：趟數，以及最後一趟的重量（紫色）。')
    caps = {
        0: '最後進的是 4：其他兩人最好是 2 趟，最後一趟重 6。6 + 4 = 10，沒有超過 10，放得下，得到 2 趟、重 10。',
        1: '最後進的是 8：其他兩人最好是 1 趟，重 10，已經滿了。8 放不下，開新的一趟，得到 2 趟、重 8。',
        2: '最後進的是 6：其他兩人最好是 2 趟，最後一趟重 4。4 + 6 = 10，放得下，得到 2 趟、重 10。',
    }
    res = {}
    for i, y, who, src, dst, arrow, why in rows:
        old = DP[mask ^ 1 << i]
        new = _board(old, WT[i])
        fit = new[0] == old[0]
        res[i] = new
        arrow.show()
        why.set(text='放得下' if fit else '放不下', fill=C.G if fit else C.R)
        fly = s.cell(6, y, 34, 32, WT[i], 'warm', fs=17).hide()
        s.phase(700)
        if fit:
            dst.put(new[0], [(old[1], 'soft')])
        else:
            dst.t.set(text=f'{new[0]} 趟')
        fly.show()
        s.phase(60)
        fly.move(xb + (old[1] * u if fit else 0), y).resize(w=WT[i] * u)
        dst.fly = fly
        s.step(caps[i])
    best = min(res.values())
    assert best == DP[mask] == (2, 8) and [k for k, v in res.items() if v == best] == [1]
    for i, y, who, src, dst, arrow, why in rows:
        if res[i] == best:
            band.set(y=y - 8).show(0.55)
            dst.fly.style('okfill')
            dst.t.set(fill=C.G, fw=700)
        else:
            for c in [dst.fly] + getattr(dst, 'cells', []):
                c.style('dim')
            dst.t.set(fill=C.FAINT)
    s.step('三種結果都是 2 趟，再比較最後一趟的重量：8 比 10 輕，後面的人比較容易放得下。所以這三個人最好的結果是 2 趟、重 8。')
    return s


class _Card:
    """一個子集合：mask、包含的人、最少趟數、最後一趟的重量。"""
    w, h, u = 156, 84, 8

    def __init__(self, s, mask):
        self.mask = mask
        r, c = mask >> 2, mask & 3
        self.g = g = s.g(c * (self.w + 12), r * (self.h + 12))
        self.r = g.rect(0, 0, self.w, self.h, fill=C.PAPER2, stroke=C.PAPER3, sw=1.6, rx=9)
        self.m = g.mono(12, 17, format(mask, f'0{N}b'), fs=14, fill=C.MUTED, anchor='start')
        who = ' '.join(str(WT[i]) for i in range(N) if mask >> i & 1)
        self.p = g.label(self.w - 12, 17, who or '沒有人', fs=17 if who else 14, fw=700 if who else None, anchor='end', mono=bool(who), fill=C.INK if who else C.MUTED)
        self.t = g.label(12, 45, '', fs=16, anchor='start')
        self.box = g.rect(62, 34, CAP * self.u, 22, fill=C.WHITE, stroke=C.LINE2, sw=1.2, rx=4)
        self.bar = g.rect(62, 34, 0, 22, fill=C.VM, stroke='none', sw=0, rx=4)
        self.v = g.mono(62, 45, '', fs=16, fw=700, anchor='middle')
        self.tag = g.label(self.w / 2, 70, '', fs=14, fw=600)

    def put(self, state):
        t, v = state
        self.t.set(text=f'{t} 趟')
        self.bar.set(width=v * self.u)
        wide = v * self.u >= 24
        self.v.set(text=v, x=62 + (v * self.u / 2 if wide else v * self.u + 12))
        return self

    def look(self, name, bar=None):
        fill, stroke = {'todo': (C.PAPER2, C.PAPER3), 'done': (C.WHITE, C.LINE2), 'now': (C.VL, C.V), 'src': (C.TL, C.T),
                        'ok': (C.GL, C.G), 'off': (C.PAPER2, C.PAPER3)}[name]
        self.r.set(fill=fill, stroke=stroke, sw=2.6 if name in ('now', 'ok') else 1.6)
        self.bar.set(fill={'ok': C.GM, 'src': C.TM, 'off': C.PAPER3}.get(name, C.VM))
        ink = C.FAINT if name == 'off' else C.INK
        for t in (self.p, self.t, self.v):
            t.set(fill=ink)
        return self


def run():
    s = Scene('4 個人的 16 個子集合由小到大計算，每張卡片記錄最少趟數與最後一趟的最小重量，全部的人是 2 趟、最後一趟重 9，答案是 2')
    card = [_Card(s, m) for m in range(1 << N)]
    card[0].put(DP[0]).look('done')
    leg = s.g(0, 0, op=1)
    leg.legend(0, 4 * 96 + 8, [('soft', '目前處理'), ('teal', '少一個人的來源'), ('ok', '採用的來源'), ('dim', '還沒計算')], fs=14)
    s.step('每張卡片是一群人：左上是 `mask`，右上是體重。下方是最少趟數與最後一趟的重量，白框的長度是載重 10。沒有人時記成 1 趟、重量 0，灰色的卡片還沒有計算。')

    def clear(done):
        for m in range(done):
            card[m].look('done')
        for c in card:
            c.tag.set(text='')

    def source(m):
        """標出 m 的每個來源與各自提供的結果。"""
        out = {}
        for i in range(N):
            if m >> i & 1:
                q = m ^ 1 << i
                assert q < m
                new = _board(DP[q], WT[i])
                fit = new[0] == DP[q][0]
                card[q].look('src')
                card[q].tag.set(text=f'加入 {WT[i]}：({new[0]}, {new[1]})', fill=C.T)
                out[q] = (new, fit)
        return out

    def solve(m):
        card[m].look('now')
        out = source(m)
        s.phase(900)
        best = min(v for v, _ in out.values())
        assert best == DP[m]
        for q, (v, _) in out.items():
            if v == best:
                card[q].tag.set(fill=C.G)
                card[q].look('ok')
        card[m].put(best)
        return out

    def quick(m):
        """只有一個人，或結果很快就看得出來的子集合。"""
        card[m].look('now')
        s.phase(260)
        card[m].put(DP[m])
        s.phase(320)

    for m in (0b0001, 0b0010):
        quick(m)
    card[0].look('src')
    s.step('依 `mask` 由小到大計算，紫色是目前處理的卡片。0001 與 0010 各只有一個人，從沒有人的卡片（青色）加入，都放得進第一趟。')
    clear(3)
    out = solve(0b0011)
    assert [v for v, _ in out.values()] == [(2, 4), (2, 8)]
    s.step('0011 是 4 與 8，一趟放不下。青色與綠色是少一個人的兩個來源，下方是加入之後的（趟數，重量）。取較輕的 (2, 4)，來源標成綠色。')
    clear(4)
    quick(0b0100)
    card[0b0100].look('done')
    out = solve(0b0101)
    assert [v for v, _ in out.values()] == [(1, 10), (1, 10)]
    s.step('0100 只有 6 一個人，重量 6。接著計算 0101，也就是 4 與 6：不論哪一個人最後進電梯，都恰好裝滿一趟，得到 (1, 10)。')
    clear(6)
    out = solve(0b0110)
    assert [v for v, _ in out.values()] == [(2, 8), (2, 6)]
    s.step('0110 是 8 與 6，一趟放不下。8 最後進電梯得到 (2, 8)，6 最後進電梯得到 (2, 6)。趟數相同，取較輕的 (2, 6)。')
    clear(7)
    out = solve(0b0111)
    assert sorted(v for v, _ in out.values()) == [(2, 8), (2, 10), (2, 10)]
    s.step('0111 是 4、8、6 三個人，三個來源就是上一個動畫的三列。三個結果都是 2 趟，取較輕的 (2, 8)。')
    clear(8)
    for m in range(0b1000, 0b1111):
        quick(m)
    s.step('下面兩列多了體重 1 的人，做法完全相同。例如 1011 是 4、8、1 三個人，最好是 8 與 1 一趟、4 一趟，得到 (2, 4)。')
    clear(15)
    out = solve(0b1111)
    assert sorted(v for v, _ in out.values()) == [(2, 9), (2, 9), (2, 10), (2, 10)]
    s.step('1111 是全部的人，有四個來源，最好的結果是 (2, 9)。最少趟數是 2，這就是答案。')
    clear(16)
    path = [0, 0b0001, 0b0101, 0b0111, 0b1111]
    seq = []
    for a, b in zip(path, path[1:]):
        i = (a ^ b).bit_length() - 1
        assert a < b and _board(DP[a], WT[i]) == DP[b]
        seq.append(WT[i])
        card[a].tag.set(text=f'下一位是 {WT[i]}', fill=C.G)
    assert _trips(seq) == [[4, 6], [8, 1]]
    leg.hide()
    for m in range(16):
        card[m].look('ok' if m in path else 'off')
    s.step('由 1111 往回找來源，可以得到一種最佳的順序 4、6、8、1：4 與 6 一趟，8 與 1 一趟，共 2 趟。')
    return s
