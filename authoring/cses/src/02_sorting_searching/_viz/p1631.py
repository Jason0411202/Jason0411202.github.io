from viz import *
from itertools import accumulate

T = [2, 8, 3]
NAME = ('Kotivalo', 'Justiina')


def _plan(t):
    """構造的時程：回傳 (Kotivalo 的時段, Justiina 的時段)，每個時段是 (開始, 結束, 書的時間)。"""
    big = max(t)
    rest = list(t)
    rest.remove(big)
    k, now = [(0, big, big)], big
    for v in rest:
        k.append((now, now + v, v))
        now += v
    j, now = [], 0
    for v in rest:
        j.append((now, now + v, v))
        now += v
    start = max(now, big)
    j.append((start, start + big, big))
    end = max(k[-1][1], j[-1][1])
    assert end == max(sum(t), 2 * big)
    for a, b, _ in j[:-1]:                      # 同一本書的兩個時段不重疊
        assert any(x == a + big and b <= x for x, _, _ in k[1:])
    assert j[-1][0] >= k[0][1]
    return k, j, end


def bounds():
    big, total = max(T), sum(T)
    s = Scene('兩個下界：一個人讀完範例的三本書要 13；最長的 8 兩人各讀一次而且不能同時讀，要 16')
    U, x0, h = 31, 132, 38
    X = lambda v: x0 + v * U
    s.label(x0 - 14, 20 + h / 2, '任一個人', fs=16, fw=600, anchor='end')
    x = 0
    for v in T:
        s.cell(X(x), 20, v * U, h, v, 'soft' if v == big else 'teal', fs=18, rx=4)
        x += v
    s.brace(X(0), X(total), 20 + h + 6, f'三本都要讀完：sum = {total}', fs=16, color=C.INK3, fw=600)
    y = 132
    for i in range(2):
        s.label(x0 - 14, y + i * 46 + h / 2, NAME[i], fs=16, fw=600, anchor='end')
        s.cell(X(i * big), y + i * 46, big * U, h, big, 'soft', fs=18, rx=4)
        s.cell(X((1 - i) * big), y + i * 46, big * U, h, '', 'ghost', rx=4).r.set(dash='5 4')
    s.line(X(big), y - 8, X(big), y + 92, stroke=C.V, sw=1.8, dash='5 4')
    s.brace(X(0), X(2 * big), y + 98, f'同一本書不能同時讀：2 × Max = {2 * big}', fs=16, color=C.V, fw=600)
    return s


def shift():
    t = [3, 5, 4, 2]
    big = max(t)
    k, j, end = _plan(t)
    assert end == sum(t) == 14 >= 2 * big
    s = Scene('自訂的例子，四本書是 5 3 4 2：Justiina 讀其他三本書的時段都比 Kotivalo 早 5，最長的書則在 Kotivalo 讀完之後才讀，總時間 14')
    U, x0, h, y = 36, 104, 42, (10, 136)
    X = lambda v: x0 + v * U
    s.axis(X(0), X(end), 214, 0, end, ticks=(0, big, sum(t) - big, end), fs=15, name='時間')
    for i, plan in enumerate((k, j)):
        s.label(x0 - 14, y[i] + h / 2, NAME[i], fs=16, fw=600, anchor='end')
        for a, b, v in plan:
            s.cell(X(a), y[i], v * U, h, v, 'soft' if v == big else 'teal', fs=18, rx=4)
    for (a, b, v), (c, d, _) in zip(j[:-1], k[1:]):
        assert c - a == big
        m = (a + b) / 2
        s.arrow(X(m), y[1] - 4, X(m + big), y[0] + h + 6, stroke=C.T, sw=2)
        s.label(X(m + big / 2) + 16, (y[0] + h + y[1]) / 2 + 9, f'晚 {big}', fs=16, fill=C.T, fw=700, anchor='start')
    return s


def run():
    k, j, end = _plan(T)
    big = max(T)
    s = Scene('範例的閱讀時程：Kotivalo 先讀 8 再讀 2 與 3；Justiina 先讀 2 與 3，等到時刻 8 才讀 8，總時間 16')
    U, x0, h, y = 31, 116, 42, (92, 158)
    X = lambda v: x0 + v * U
    s.label(x0 - 14, 30, '三本書', fs=15, fill=C.MUTED, anchor='end')
    x = 0
    for v in T:
        s.cell(X(x), 10, v * U - 6, h - 2, v, 'soft' if v == big else 'teal', fs=18, rx=4)
        x += v
    s.axis(X(0), X(end), 224, 0, end, ticks=(0,), fs=15, name='時間')
    for i in range(2):
        s.label(x0 - 14, y[i] + h / 2, NAME[i], fs=16, fw=600, anchor='end')
        s.line(X(0), y[i] + h, X(end), y[i] + h, stroke=C.PAPER3, sw=1.4)
    s.step(f'上排是三本書，長度是閱讀時間。下方兩條時間軸是兩人的時程，同一本書不能同時出現在兩條上。紫色的 {big} 是最長的書，青色是其他書。')
    ticks = {}

    def tick(v, color=C.MUTED):
        if v not in ticks:
            ticks[v] = s.g(X(v), 224)
            ticks[v].line(0, -4, 0, 4, stroke=C.LINE2, sw=1.6)
            ticks[v].t = ticks[v].mono(0, 18, v, fs=15, fill=color, fw=600)
        return ticks[v]

    def put(i, seg, src):
        """從上排把書放進第 i 條時間軸。"""
        a, b, v = seg
        c = s.cell(X(src), 10, v * U, h, v, 'soft' if v == big else 'teal', fs=18, rx=4).hide()
        s.phase(30)
        c.show()
        c.move(X(a), y[i])
        s.phase(560)
        tick(b)
        return c

    src = {2: 0, 8: 2, 3: 10}
    put(0, k[0], src[big])
    s.step(f'Kotivalo 先讀最長的書，從時刻 0 讀到時刻 {big}。')
    for seg in j[:-1]:
        put(1, seg, src[seg[2]])
    free = j[-2][1]
    s.step(f'同一段時間裡，Justiina 先讀其他的書：先讀 2，再讀 3，在時刻 {free} 讀完。')
    c = s.cell(X(src[big]), 10, big * U, h, big, 'soft', fs=18, rx=4).hide()
    s.phase(30)
    c.show()
    c.move(X(free), y[1])
    s.phase(560)
    bad = [s.rect(X(free), y[i], (big - free) * U, h, fill=C.R, stroke=C.R, sw=1.6, rx=4, op=0.35) for i in range(2)]
    c.style('bad')
    s.step(f'Justiina 只剩最長的書。如果從時刻 {free} 直接開始讀，在紅色的 {free} 到 {big} 之間，兩人會同時讀同一本書，不合法。')
    for e in bad:
        e.hide()
    c.style('soft')
    c.move(X(big))
    wait = s.cell(X(free), y[1], (big - free) * U, h, '等待', 'ghost', fs=15, rx=4)
    wait.r.set(dash='5 4')
    wait.t.set(fill=C.MUTED)
    s.phase(560)
    tick(end)
    s.step(f'所以 Justiina 等到時刻 {big}，Kotivalo 讀完之後才開始，讀到時刻 {big} + {big} = {end}。')
    for seg in k[1:]:
        put(0, seg, src[seg[2]])
    s.step(f'Kotivalo 接著依同樣的順序讀 2 與 3，在時刻 {k[-1][1]} 讀完。這兩本書 Justiina 早就讀完，不會衝突。')
    s.line(X(end), y[0] - 14, X(end), 220, stroke=C.G, sw=2.8)
    ticks[end].t.set(fill=C.G)
    s.label(X(end), y[0] - 28, f'總時間 {end}', fs=16, fill=C.G, fw=700)
    s.step(f'兩人都讀完的時刻是 {end}，恰好是最長的書的兩倍 2 × {big}。已經不可能更短，所以答案是 {end}。')
    return s
