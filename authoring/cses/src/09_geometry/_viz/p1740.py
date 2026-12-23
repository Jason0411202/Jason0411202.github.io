"""1740 Intersection Points：垂直的掃描線由左往右，右側是每個 y 座標上進行中的水平線段數量。"""
from viz import C, Scene

SEGS = [(2, 3, 7, 3), (3, 1, 3, 5), (6, 2, 6, 6)]
OFFSET = 1000001


def _events(segs):
    """與程式相同：水平線段加入、移除各一個事件，垂直線段一個查詢事件，依 x 排序。"""
    ev = []
    for i, (x1, y1, x2, y2) in enumerate(segs):
        if y1 == y2:
            ev += [(x1, 1, y1, y2, i), (x2, -1, y1, y2, i)]
        else:
            ev.append((x1, 0, y1, y2, i))
    return sorted(ev, key=lambda e: e[0])


def _sweep(segs, stop=None):
    """回傳 (答案, 每個 y 的計數)；stop 是掃描線停下來的 x（該處的事件也處理完）。"""
    cnt, ans = {}, 0
    for x, t, a, b, _ in _events(segs):
        if stop is not None and x > stop:
            break
        if t:
            cnt[a] = cnt.get(a, 0) + t
        else:
            ans += sum(v for y, v in cnt.items() if a <= y <= b)
    return ans, cnt


class _Count:
    """右側的一排計數格，與平面的 y 座標對齊。"""

    def __init__(self, s, p, x, lo, hi, title='進行中的數量'):
        self.s, self.p, self.x, self.lo, self.hi = s, p, x, lo, hi
        self.h = p.uy * 0.76
        self.c = {y: s.cell(x, p.at(0, y)[1] - self.h / 2, 44, self.h, 0, 'plain', fs=16) for y in range(lo, hi + 1)}
        self.bg = s.rect(x - 6, 0, 56, 10, fill='none', stroke=C.O, sw=2.4, rx=9).hide()
        s.label(x + 22, p.at(0, hi + 1)[1] + 2, title, fs=14, fill=C.INK3)
        for c in self.c.values():
            c.t.set(fill=C.FAINT)

    def set(self, y, v, style=None):
        self.c[y].text(v).style(style or ('pale' if v else 'plain'))
        self.c[y].t.set(fill=C.V if v else C.FAINT)

    def range(self, a, b):
        """橙框圍住 y 座標 a 到 b。"""
        top, low = self.p.at(0, b)[1] - self.h / 2 - 5, self.p.at(0, a)[1] + self.h / 2 + 5
        self.bg.set(y=top, height=low - top).show()
        return (top + low) / 2


def stop():
    H = [(1, 6, 8, 6), (2, 5, 4, 5), (3, 4, 9, 4), (6, 3, 9, 3), (0, 1, 7, 1)]
    Vx, lo, hi = 5, 2, 7
    hit, cnt = _sweep(H + [(Vx, lo, Vx, hi)], Vx)
    assert hit == 2 and [cnt.get(y, 0) for y in range(1, 8)] == [1, 0, 0, 1, 0, 1, 0]
    s = Scene('自訂的五條水平線段，掃描線停在 x = 5：已經結束與還沒開始的線段不計入，進行中的線段有三條，其中 y 座標落在 2 到 7 的有兩條')
    p = s.plane(40, 34, 0, 9, 0, 8, unit=44, uy=37, origin='O')
    p.vline(Vx, 'warm', over=8).set(sw=1.6)
    note = {1: ('已經移除', 'n'), 3: ('還沒加入', 'n'), 4: ('進行中，但不在 y 的範圍內', 'n')}
    for i, (x1, y, x2, _) in enumerate(H):
        live = x1 <= Vx <= x2
        inside = live and lo <= y <= hi
        p.seg((x1, y), (x2, y), 'on' if live else 'idle', sw=None if live else 2.4, dash=None if live else '5 4')
        if i in note:
            t, side = note[i]
            p.label(((x1 + x2) / 2 if i != 4 else 2.35, y), t, side=side, fs=13, color=C.V if live else C.MUTED, d=6)
    p.seg((Vx, lo), (Vx, hi), 'warm', sw=5.5)
    for inside_y in (4, 6):
        p.dot((Vx, inside_y), style='ok', r=7)
    s.label(p.at(Vx, 0)[0], p.y - 18, '掃描線 x = 5', fs=14, fill=C.O, fw=600)
    k = _Count(s, p, 506, 1, 7)
    for y in range(1, 8):
        k.set(y, cnt.get(y, 0))
    for y in (4, 6):
        k.set(y, cnt[y], 'ok')
        k.c[y].t.set(fill=C.G)
    m = k.range(lo, hi)
    s.label(k.x + 62, m - 12, '查詢 y = 2 到 7', fs=14, fill=C.O, anchor='start', fw=600)
    s.label(k.x + 62, m + 12, f'總和是 {hit}', fs=15, fill=C.G, anchor='start', fw=700)
    return s


def run():
    s = Scene('範例的三條線段：掃描線依序停在 x = 2、3、6、7，加入 y = 3 的水平線段，兩次查詢各得到 1 個交點，最後移除水平線段，答案是 2')
    p = s.plane(40, 34, 0, 8, 0, 7, unit=46, uy=38, origin='O')
    seg = [p.seg((x1, y1), (x2, y2), 'idle', sw=3.2) for x1, y1, x2, y2 in SEGS]
    line = p.vline(0, 'warm', over=8)
    line.set(sw=1.6, op=0)
    lt = s.mono(p.at(0, 0)[0], p.y - 18, '', fs=15, fill=C.O, fw=700, op=0)
    k = _Count(s, p, 470, 1, 6)
    va = s.var(560, p.y + p.h / 2 - 20, 'ans', 0, w=52, h=38, namew=44, style='plain')
    s.step('左邊是範例的三條線段，水平的一條在 y = 3。右邊每一格對應一個 y 座標，記錄掃描線目前碰到幾條水平線段，一開始都是 0。')
    cnt, ans = {y: 0 for y in range(1, 7)}, 0
    cap = {
        2: '掃描線停在 x = 2，這是水平線段的左端點。把它加入，y = 3 的格子由 0 變成 1。',
        3: 'x = 3 是垂直線段，y 從 1 到 5。橙框內 5 格的總和是 1，代表有 1 個交點，`ans` = 0 + 1 = 1。',
        6: 'x = 6 是另一條垂直線段，y 從 2 到 6。水平線段還在進行中，橙框的總和是 1，`ans` = 1 + 1 = 2。',
        7: 'x = 7 是水平線段的右端點。把它移除，y = 3 的格子變回 0。所有事件都處理完，答案是 2，與範例的輸出相同。',
    }
    for x, t, a, b, i in _events(SEGS):
        for y in cnt:
            k.set(y, cnt[y])
        k.bg.hide()
        va.set(style='plain')
        for j, g in enumerate(seg):
            if SEGS[j][1] != SEGS[j][3] and SEGS[j][0] < x:
                g.style('dim')
                g.p.set(sw=3.2)
        line.at(x).show()
        lt.set(x=p.at(x, 0)[0], text=f'x = {x}').show()
        s.phase(560)
        if t:
            cnt[a] += t
            seg[i].style('on' if t > 0 else 'dim')
            k.set(a, cnt[a], 'on' if t > 0 else 'bad')
            k.c[a].t.set(fill=C.WHITE if t > 0 else C.R)
            if t < 0:
                va.set(style='okfill')
        else:
            seg[i].style('warm')
            seg[i].p.set(sw=5.5)
            k.range(a, b)
            s.phase(420)
            got = sum(cnt[y] for y in cnt if a <= y <= b)
            assert got == sum(1 for h in SEGS if h[1] == h[3] and h[0] <= x <= h[2] and a <= h[1] <= b)
            for y in cnt:
                if a <= y <= b and cnt[y]:
                    k.set(y, cnt[y], 'ok')
                    k.c[y].t.set(fill=C.G)
                    p.dot((x, y), style='ok', r=7)
            ans += got
            va.set(ans, 'ok')
        s.step(cap[x])
    assert ans == 2 == _sweep(SEGS)[0]
    return s
