"""1741 Area of Rectangles：掃描線由左往右，相鄰兩個邊界之間被覆蓋的長度不變；長度由線段樹的根節點得到。"""
from viz import C, Scene

RECTS = [(1, 3, 4, 5), (3, 1, 7, 4), (5, 3, 8, 6)]
NAMES = 'ABC'
ANS = 24
YS = sorted({y for r in RECTS for y in (r[1], r[3])})
K = len(YS) - 1  # 單位區間的個數
assert YS == [1, 3, 4, 5, 6]


def _units(i):
    """矩形 i 覆蓋的單位區間 a 到 b，與程式的 lower_bound 相同。"""
    return YS.index(RECTS[i][1]), YS.index(RECTS[i][3]) - 1


def _events():
    """依 x 排序的事件 (x, 矩形編號, 增量)。"""
    ev = []
    for i, (x1, _, x2, _) in enumerate(RECTS):
        ev += [(x1, i, 1), (x2, i, -1)]
    return sorted(ev, key=lambda e: e[0])


def _merge(live):
    """目前穿過的矩形合起來覆蓋的 y 範圍。"""
    out = []
    for lo, hi in sorted((RECTS[i][1], RECTS[i][3]) for i in live):
        if out and lo <= out[-1][1]:
            out[-1][1] = max(out[-1][1], hi)
        else:
            out.append([lo, hi])
    return [tuple(v) for v in out]


class _Cover:
    """與 AC 程式相同的線段樹：counter 是停在節點的矩形數，len 是被覆蓋的長度。"""

    def __init__(self):
        self.counter, self.len, self.rng = {}, {}, {}

        def walk(v, l, r):
            self.rng[v], self.counter[v], self.len[v] = (l, r), 0, 0
            if l < r:
                m = (l + r) // 2
                walk(2 * v, l, m)
                walk(2 * v + 1, m + 1, r)

        walk(1, 0, K - 1)

    def full(self, v):
        l, r = self.rng[v]
        return YS[r + 1] - YS[l]

    def update(self, a, b, d):
        """回傳 (停下的節點, 依遞迴返回的順序重算 len 的節點)。"""
        stop, back = [], []

        def walk(v):
            l, r = self.rng[v]
            if a <= l and r <= b:
                self.counter[v] += d
                assert self.counter[v] >= 0
                stop.append(v)
            else:
                m = (l + r) // 2
                if a <= m:
                    walk(2 * v)
                if b > m:
                    walk(2 * v + 1)
            self.len[v] = self.full(v) if self.counter[v] else 0 if l == r else self.len[2 * v] + self.len[2 * v + 1]
            back.append(v)

        walk(1)
        return stop, back


def _check():
    """線段樹的 len[1]、直接合併的長度、逐格計算的面積三者一致。"""
    t, live, total, last, log = _Cover(), set(), 0, None, []
    for x, i, d in _events():
        if last is not None:
            total += t.len[1] * (x - last)
        t.update(*_units(i), d)
        (live.add if d > 0 else live.discard)(i)
        assert t.len[1] == sum(b - a for a, b in _merge(live)) and len(_merge(live)) <= 1
        log.append(t.len[1])
        last = x
    cells = {(x, y) for x1, y1, x2, y2 in RECTS for x in range(x1, x2) for y in range(y1, y2)}
    assert total == ANS == len(cells) and log == [2, 4, 3, 5, 3, 0]


_check()


def _outline(p, i, style='idle'):
    """矩形的外框，畫在填色的區域上面。"""
    x1, y1, x2, y2 = RECTS[i]
    q = p.poly([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], 'ghost', op=0, sw=2)
    q.look = lambda name: q.p.set(stroke={'idle': C.LINE2, 'on': C.V}[name], sw={'idle': 2, 'on': 2.8}[name])
    q.look(style)
    return q


def _scan(s, p, x, text):
    """掃描線與上方的文字。線往上伸出，下端停在座標軸，不壓到刻度。"""
    line = p.vline(x, 'warm')
    line.set(sw=1.8, y1=p.y - 24, y2=p.y + p.h)
    return line, s.mono(p.at(x, 0)[0], p.y - 36, text, fs=15, fill=C.O, fw=700)


def run():
    s = Scene('掃描線由左往右依序停在範例三個矩形的六個左右邊界，被覆蓋的長度依序是 2、4、3、5、3，五塊區域的面積是 4、4、3、10、3，總和是 24')
    p = s.plane(36, 40, 0, 9, 0, 7, unit=38, uy=35, origin='O')
    ev = _events()
    # 相鄰兩個事件之間的區域，一開始寬度是 0，隨著掃描線變寬
    live, strips = set(), []
    for (x, i, d), (x2, _, _) in zip(ev, ev[1:]):
        (live.add if d > 0 else live.discard)(i)
        (lo, hi), = _merge(live)
        q = p.poly([(x, lo), (x, lo), (x, hi), (x, hi)], 'soft', op=1, sw=1.4).hide()
        q.p.set(stroke=C.VM)
        strips.append((x, x2, lo, hi, q))
    box = [_outline(p, i) for i in range(3)]
    name = [p.label(pt, NAMES[i], side=side, fs=16, mono=True, fw=700, color=C.MUTED, d=5)
            for i, (pt, side) in enumerate((((1.35, 5), 'n'), ((3.4, 1), 's'), ((7.6, 6), 'n')))]
    area = [p.label(pt, '', side='n', d=0, fs=18, mono=True, color=C.G, fw=700) for pt in ((2, 4), (3.5, 2), (4.5, 2), (6, 2), (7.5, 4.5))]
    for n, pt in zip(area, ((2, 4), (3.5, 2), (4.5, 2), (6, 2), (7.5, 4.5))):
        n.set(y=p.at(*pt)[1])
    line, lt = _scan(s, p, 0.5, '掃描線')
    thick = p.seg((0.5, 3), (0.5, 5), 'on', sw=6).hide()

    # 右側與 y 座標對齊的長條：各矩形的 y 範圍，以及合起來的部分
    top, X = p.at(0, 7)[1], [414, 442, 470]
    for i, x in enumerate(X):
        s.mono(x + 10, top - 14, NAMES[i], fs=15, fill=C.MUTED, fw=700)
    s.label(534, top - 14, '合起來', fs=14, fill=C.INK3)
    for x, w in [(x, 20) for x in X] + [(512, 44)]:
        s.rect(x, top, w, p.h, fill=C.PAPER2, stroke='none', sw=0, rx=4)
    lane = [s.rect(x, p.at(0, RECTS[i][3])[1], 20, (RECTS[i][3] - RECTS[i][1]) * p.uy, fill=C.VL, stroke=C.VM, sw=1.4, rx=3).hide() for i, x in enumerate(X)]
    bar = s.cell(512, p.at(0, 5)[1], 44, 2 * p.uy, '', 'on', fs=20, rx=4).hide()
    s.label(588, 116, '寬度 × 長度', fs=14, fill=C.MUTED, anchor='start')
    fm = s.mono(588, 142, '', fs=17, fill=C.INK, anchor='start', fw=700)
    va = s.var(588, 176, 'ans', 0, w=56, h=38, namew=42, style='plain')
    s.step('橙色的掃描線會由左往右移動，三個矩形是 A、B、C。右邊會畫出掃描線穿過哪些矩形，以及合起來被覆蓋的部分。目標是所有矩形蓋住的總面積。')

    def show(live):
        for i in range(3):
            on = i in live
            box[i].look('on' if on else 'idle')
            name[i].set(fill=C.V if on else C.MUTED)
            lane[i].show() if on else lane[i].hide()
        m = _merge(live)
        if m:
            (lo, hi), = m
            bar.move(y=p.at(0, hi)[1]).resize(h=(hi - lo) * p.uy).text(hi - lo).show()
            thick.at((x, lo), (x, hi)).show()
        else:
            bar.hide()
            thick.hide()
        return m[0] if m else None

    side = {1: '左', -1: '右'}
    live, ans = set(), 0
    say = {1: '掃描線上 y 從 3 到 5 的部分被覆蓋，長度是 5 - 3 = 2。',
           3: 'A 是 3 到 5，B 是 1 到 4，合起來是 1 到 5，長度是 4。3 到 4 這一段重疊，只算一次。',
           4: '只剩下 B，被覆蓋的是 1 到 4，長度是 3。',
           5: 'B 是 1 到 4，C 是 3 到 6，合起來是 1 到 6，長度是 5。',
           7: '只剩下 C，被覆蓋的是 3 到 6，長度是 3。'}
    for k, (x, i, d) in enumerate(ev):
        if k:
            # 先由上一個事件移動過來，累加這一段的面積，再處理這個事件
            a, b, lo, hi, q = strips[k - 1]
            q.at([(a, lo), (a, lo), (a, hi), (a, hi)]).show()
            s.phase(30)
            q.at([(a, lo), (b, lo), (b, hi), (a, hi)])
            line.at(b)
            lt.set(x=p.at(b, 0)[0], text=f'x = {b}')
            thick.at((b, lo), (b, hi))
            s.phase(900)
            q.style('ok').p.set(stroke=C.GM, sw=1.4)
            got = (b - a) * (hi - lo)
            area[k - 1].set(text=got)
            fm.set(text=f'{b - a} × {hi - lo} = {got}', fill=C.G)
            va.set(ans + got, 'ok')
            if k == 1:
                cap = f'由 x = {a} 移到 x = {b}，途中沒有碰到任何邊界，被覆蓋的長度一直是 {hi - lo}。寬度是 {b} - {a} = {b - a}，綠色區域的面積是 {b - a} × {hi - lo} = {got}。'
            else:
                cap = f'由 x = {a} 移到 x = {b}，寬度是 {b - a}，被覆蓋的長度一直是 {hi - lo}，面積是 {b - a} × {hi - lo} = {got}，`ans` = {ans} + {got} = {ans + got}。'
            ans += got
            s.step(cap)
        else:
            line.at(x)
            lt.set(x=p.at(x, 0)[0], text=f'x = {x}')
            s.phase(600)
        (live.add if d > 0 else live.discard)(i)
        show(live)
        fm.set(fill=C.FAINT)
        va.set(style='plain')
        if live:
            s.step(f'x = {x} 是 {NAMES[i]} 的{side[d]}邊界，{"加入" if d > 0 else "移除"} {NAMES[i]}。{say[x]}')
    assert ans == ANS and not live
    va.set(style='okfill')
    s.step('x = 8 是 C 的右邊界，移除 C。五塊綠色區域合起來，恰好是三個矩形蓋住的範圍，面積是 4 + 4 + 3 + 10 + 3 = 24，與範例的輸出相同。')
    return s


def units():
    s = Scene('範例的 y 座標排序去重後是 1、3、4、5、6，切出四個單位區間；矩形 A 覆蓋單位區間 1 到 2，B 覆蓋 0 到 1，C 覆蓋 1 到 3')
    p = s.plane(36, 44, 0, 9, 0, 7, unit=33, uy=38, origin='O')
    right = 694
    for k, y in enumerate(YS):
        Y = p.at(0, y)[1]
        s.line(p.x, Y, right, Y, stroke=C.LINE2, sw=1.4, dash='4 4')
        s.mono(350, Y - 11, f'ys[{k}] = {y}', fs=14, fill=C.INK3, anchor='start', fw=600)
    for i in range(3):
        x1, y1, x2, y2 = RECTS[i]
        p.poly([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], 'soft', op=0.55, sw=2)
        p.label(((1.35, 4), (3.6, 2), (7.5, 5))[i], NAMES[i], side='n', d=0, fs=17, mono=True, fw=700, color=C.V)
    s.label(484, 18, '單位區間', fs=15, fill=C.INK, fw=600)
    for k in range(K):
        top, low = p.at(0, YS[k + 1])[1], p.at(0, YS[k])[1]
        s.cell(454, top, 60, low - top, k, 'plain', fs=19, rx=0)
    s.label(622, 18, '每個矩形覆蓋的範圍', fs=15, fill=C.INK, fw=600)
    for i, x in enumerate((556, 604, 652)):
        a, b = _units(i)
        top, low = p.at(0, YS[b + 1])[1], p.at(0, YS[a])[1]
        assert (YS[a], YS[b + 1]) == (RECTS[i][1], RECTS[i][3])
        s.cell(x, top, 36, low - top, NAMES[i], 'soft', fs=18, rx=0)
        for v, name, dy in ((a, 'a', -10), (b, 'b', 13)):
            s.mono(x + 18, p.at(0, 0)[1] + dy, v, fs=16, fill=C.V, fw=700)
            if i == 0:
                s.mono(x - 16, p.at(0, 0)[1] + dy, name, fs=16, fill=C.MUTED, fw=600)
    return s


class _View:
    """線段樹的畫面：每個節點有區間、counter、len 三行。"""

    def __init__(self, s, x, y, n=K, w=84, h=62, gapy=16, fs=13):
        self.q = q = s.segtree(x, y, n, w=w, h=h, gapy=gapy, first=0, tag='rng', index=False)
        self.c, self.l = {}, {}
        for v in q:
            b = q[v]
            b.tag.set(fs=12)
            self.c[v] = b.g.mono(b.w / 2, h * 0.5, 'counter 0', fs=fs, fw=600)
            self.l[v] = b.g.mono(b.w / 2, h * 0.79, 'len 0', fs=fs + 2, fw=700)

    def __getitem__(self, v):
        return self.q[v]

    def put(self, v, counter=None, length=None):
        if counter is not None:
            self.c[v].set(text=f'counter {counter}')
        if length is not None:
            self.l[v].set(text=f'len {length}')

    def look(self, v, style, counter=C.FAINT, length=C.INK):
        self.q[v].style(style)
        self.c[v].set(fill=counter)
        self.l[v].set(fill=length)


def tree():
    s = Scene('範例的六個事件依序更新線段樹：每次更新停在一到兩個節點，再由下往上重算 len，根節點的 len 依序是 2、4、3、5、3、0')
    p = s.plane(30, 40, 0, 9, 0, 7, unit=26, uy=34, origin='O')
    box = [_outline(p, i) for i in range(3)]
    name = [p.label(pt, NAMES[i], side=side, fs=15, mono=True, fw=700, color=C.MUTED, d=5)
            for i, (pt, side) in enumerate((((1.45, 5), 'n'), ((3.5, 1), 's'), ((7.5, 6), 'n')))]
    line, lt = _scan(s, p, 0.6, '掃描線')
    col = [s.cell(284, p.at(0, YS[k + 1])[1], 36, (YS[k + 1] - YS[k]) * p.uy, k, 'plain', fs=17, rx=0) for k in range(K)]
    s.label(302, p.at(0, YS[-1])[1] - 13, '單位區間', fs=13, fill=C.INK3)
    t, g = _Cover(), _View(s, 356, 46)
    for k in range(K):
        s.label(g.q.cx(k), g.q.bottom + 14, f'y = {YS[k]} 到 {YS[k + 1]}', fs=13, fill=C.MUTED)
    head = s.label(g.q.cx(0) - 42, 22, '', fs=16, fill=C.O, anchor='start', fw=700)
    ev = _events()
    y0 = g.q.bottom + 48
    s.mono(g.q.x + 72, y0 + 15, 'len[1]', fs=15, fill=C.MUTED, fw=600, anchor='end')
    s.mono(g.q.x + 72, y0 + 43, 'x', fs=13, fill=C.MUTED, anchor='end')
    log = [s.cell(g.q.x + 84 + k * 45, y0, 40, 30, '', 'ghost', fs=16) for k in range(len(ev))]
    for c, (x, _, _) in zip(log, ev):
        s.mono(c.cx, y0 + 43, x, fs=13, fill=C.MUTED)
    for v in g.q:
        g.look(v, 'plain')
    s.step('左邊的四格是單位區間 0 到 3，右邊線段樹的葉節點依序對應這四格。每個節點記兩個值：`counter` 是停在這裡的矩形數，`len` 是被覆蓋的長度，一開始都是 0。')
    live, seen = set(), []
    say = {1: 'x = 1 加入 A，範圍 1 到 2 拆成 [1, 1] 與 [2, 2] 兩個節點。它們的 `counter` 加 1，整段都被覆蓋，`len` 各是 1。往上相加，根節點是 1 + 1 = 2。',
           3: 'x = 3 加入 B，範圍 0 到 1 恰好是節點 [0, 1]，停在這裡，不再往下。整段都被覆蓋，`len` 直接取整段的長度 4 - 1 = 3，根節點是 3 + 1 = 4。',
           4: 'x = 4 移除 A，停在加入時的同樣兩個節點，`counter` 減回 0，`len` 也變回 0。B 還停在 [0, 1]，那裡仍是整段的 3。根節點是 3 + 0 = 3。',
           5: 'x = 5 加入 C，範圍 1 到 3 拆成 [1, 1] 與 [2, 3]，`len` 是 4 - 3 = 1 與 6 - 4 = 2。B 還停在 [0, 1]，那裡維持 3。根節點是 3 + 2 = 5。',
           7: 'x = 7 移除 B，[0, 1] 的 `counter` 減回 0，沒有矩形停在這裡了，`len` 改由兩個子節點相加，是 0 + 1 = 1。根節點是 1 + 2 = 3。',
           8: 'x = 8 移除 C，所有節點都回到一開始的樣子。下方是每次更新後根節點的 `len`，與掃描動畫中「合起來」的長度相同，依序是 2、4、3、5、3、0。'}
    for k, (x, i, d) in enumerate(ev):
        a, b = _units(i)
        for v in g.q:
            g.look(v, 'soft' if t.counter[v] else 'plain', C.V if t.counter[v] else C.FAINT)
        g.q.trail(g.q, 'idle')
        for c in log[:k]:
            c.style('pale')
        line.at(x)
        lt.set(x=p.at(x, 0)[0], text=f'x = {x}')
        (live.add if d > 0 else live.discard)(i)
        for j in range(3):
            box[j].look('on' if j in live else 'idle')
            name[j].set(fill=C.V if j in live else C.MUTED)
        hot, color = ('warm', C.O) if d > 0 else ('bad', C.R)
        for j, c in enumerate(col):
            c.style(hot if a <= j <= b else 'plain')
        head.set(text=f'{"加入" if d > 0 else "移除"} {NAMES[i]}，單位區間 {a} 到 {b}', fill=color)
        s.phase(700)
        stop, back = t.update(a, b, d)
        for v in stop:
            g.look(v, hot, color, color)
            g.put(v, counter=t.counter[v])
        s.phase(700)
        for v in stop:
            g.put(v, length=t.len[v])
            if not t.counter[v] and 2 * v in g.q:
                g.q.trail([2 * v, 2 * v + 1], 'on')
        s.phase(600)
        for depth in (2, 1):
            for v in back:
                if v not in stop and v.bit_length() == depth:
                    g.put(v, length=t.len[v])
                    g.l[v].set(fill=C.V)
                    if not t.counter[v]:  # 沒有矩形停在這裡，才由子節點相加
                        g.q.trail([2 * v, 2 * v + 1], 'on')
                    if t.len[v] and v == 1:
                        g.l[v].set(fill=C.G)
            s.phase(500)
        seen.append(t.len[1])
        log[k].text(t.len[1]).style('ok')
        if k == len(ev) - 1:
            for c in log:
                c.style('ok')
        s.step(say[x])
    assert seen == [2, 4, 3, 5, 3, 0] and not any(t.counter.values())
    return s


def keep():
    """移除 B 前後，節點 [0, 1] 與它的兩個子節點。"""
    t = _Cover()
    for x, i, d in _events()[:4]:
        t.update(*_units(i), d)
    s = Scene('移除矩形 B 前後的節點 [0, 1]：移除前 counter 是 1，len 是整段的 3；移除後 counter 是 0，len 是兩個子節點的 0 加 1；兩個子節點始終沒有改變')
    kids, w = [(t.counter[v], t.len[v]) for v in (4, 5)], 132
    for q, x0 in enumerate((20, 400)):
        if q:
            stop, _ = t.update(*_units(1), -1)
            assert stop == [2]
        assert [(t.counter[v], t.len[v]) for v in (4, 5)] == kids == [(0, 0), (1, 1)] and t.len[2] == (3, 1)[q]
        g = _View(s, x0, 44, n=2, w=w, h=74, gapy=60, fs=15)
        s.label(x0 + w + 3, 16, ('B 停在 [0, 1] 時', '移除 B 之後')[q], fs=17, fw=700, fill=(C.O, C.G)[q])
        for v, u in ((1, 2), (2, 4), (3, 5)):
            g.put(v, t.counter[u], t.len[u])
            hot = t.counter[u] > 0
            g.look(v, 'soft' if hot else 'plain', C.V if hot else C.FAINT)
        if q:
            g.look(1, 'ok', C.FAINT, C.G)
            for v in (2, 3):
                g.q.link(v).hide()
                x, y = (g[v].cx, g[v].y)
                s.arrow(x, y - 4, x, y - 56, stroke=C.G, sw=2.4)
            s.label(x0 + w + 3, 147, '0 + 1 = 1', fs=16, fw=700, fill=C.G, mono=True)
        else:
            g.look(1, 'warm', C.O, C.O)
            for v in (2, 3):
                g.q.link(v).set(stroke=C.LINE)
            s.label(x0 + w + 3, 147, '整段 4 - 1 = 3', fs=16, fw=700, fill=C.O)
        s.brace(x0, x0 + 2 * w + 6, 260, '', color=C.MUTED)
    s.label((20 + 400 + 2 * w + 6) / 2, 284, '兩邊的子節點完全相同', fs=15, fill=C.INK3, fw=600)
    return s
