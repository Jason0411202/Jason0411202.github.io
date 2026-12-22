from bisect import bisect_left, bisect_right

from viz import *

PROJ = [(2, 4, 4), (3, 6, 6), (6, 8, 2), (5, 7, 3)]  # (開始日, 結束日, 報酬)，依輸入順序
SORTED = sorted(PROJ, key=lambda p: (p[1], p[0], p[2]))
ENDS = [p[1] for p in SORTED]


def _solve(find):
    """dp[0..n] 與每個專案的 j。"""
    dp, js = [0], []
    for a, b, p in SORTED:
        j = find(ENDS, a)
        js.append(j)
        dp.append(max(dp[-1], dp[j] + p))
    return dp, js


DP, JS = _solve(bisect_left)
assert DP == [0, 4, 6, 7, 7] and JS == [0, 0, 1, 1]
for (a, b, p), j in zip(SORTED, JS):
    assert all(e < a for e in ENDS[:j]) and all(e >= a for e in ENDS[j:])


class _Days:
    """以天為單位的時間軸：第 d 天是一整格，專案佔滿開始日到結束日的每一格。"""

    def __init__(self, s, x, y1, y2, first, last, u, fs=14, name='第幾天'):
        self.x, self.first, self.u = x, first, u
        self.y1, self.y2 = y1, y2
        for d in range(first, last + 2):
            s.line(self.left(d), y1, self.left(d), y2, stroke=C.PAPER3, sw=1.2)
        for d in range(first, last + 1):
            s.mono(self.left(d) + u / 2, y2 + 13, d, fs=fs, fill=C.MUTED)
        if name:
            s.label(x - 12, y2 + 13, name, fs=13, fill=C.MUTED, anchor='end')

    def left(self, d):
        return self.x + (d - self.first) * self.u

    def bar(self, s, a, b, y, text, style, h=32, fs=16):
        return s.cell(self.left(a) + 2, y, (b - a + 1) * self.u - 4, h, text, style, fs=fs, rx=6)


def before():
    """依結束日排序後，前面的專案只有銜接得上與重疊兩種。"""
    a, b = 5, 7
    rows = [((2, 4), 'ok', '結束日 4 < 5，可以銜接', C.G), ((3, 6), 'bad', '結束日 6 ≥ 5，重疊', C.R),
            ((a, b), 'soft', '第 i 個專案', C.V), ((8, 9), 'dim', '結束日 9 > 7，排在後面', C.MUTED)]
    assert [r[0][1] for r in rows] == sorted(r[0][1] for r in rows)
    s = Scene('第 i 個專案從第 5 天到第 7 天，依結束日排序：第 2 到 4 天的專案可以銜接，第 3 到 6 天的重疊，第 8 到 9 天的也不重疊，但是結束日較晚，排在第 i 個的後面')
    ax = _Days(s, 74, 0, 188, 1, 9, 44)
    s.line(ax.left(a), -12, ax.left(a), 192, stroke=C.V, sw=2.4, dash='6 4')
    for k, ((u, v), st, text, color) in enumerate(rows):
        y = 8 + k * 46
        ax.bar(s, u, v, y, f'{u} 到 {v}', st)
        s.label(ax.left(10) + 16, y + 16, text, fs=15, anchor='start', fill=color, fw=600)
        assert (st == 'ok') == (v < a) and (st == 'dim') == (v > b)
    s.label(ax.left(a) - 8, -14, '第 5 天開始', fs=14, fill=C.V, fw=600, anchor='end')
    return s


def run():
    n = len(PROJ)
    s = Scene('範例的 4 個專案依結束日排序後逐一考慮：每個專案取不參加與參加的較大值，dp 依序是 4、6、7、7，答案由第 2 到 4 天與第 5 到 7 天的專案得到')
    row = lambda i: 4 + i * 44
    ax = _Days(s, 92, 0, row(n + 1) - 6, 1, 8, 48)
    line = s.line(ax.left(1), -10, ax.left(1), ax.y2 + 2, stroke=C.V, sw=2.4, dash='6 4').hide()
    names = [s.label(ax.x - 12, row(i) + 16, f'第 {i} 個' if i else '沒有專案', fs=14, anchor='end', fw=500, fill=C.INK3 if i else C.MUTED) for i in range(n + 1)]
    for t in names:
        t.hide()
    bars = {p: ax.bar(s, p[0], p[1], row(i), f'報酬 {p[2]}', 'plain') for i, p in enumerate(PROJ, 1)}
    dpx = ax.left(9) + 74
    tags = [s.mono(dpx - 10, row(i) + 16, f'dp[{i}]', fs=15, fill=C.MUTED, anchor='end').hide() for i in range(n + 1)]
    cell = [s.cell(dpx, row(i), 54, 32, '', 'ghost', fs=18).hide() for i in range(n + 1)]
    yt = ax.y2 + 50
    skip = s.label(ax.x, yt, '', fs=16, fw=600, anchor='start')
    take = s.label(ax.x + 212, yt, '', fs=16, fw=600, anchor='start')
    leg = s.g(0, 0, op=1)
    leg.legend(ax.x, yt + 32, [('soft', '目前考慮的專案'), ('ok', '可以銜接'), ('bad', '重疊'), ('dim', '還沒考慮')], fs=14)
    s.step('每一條是一個專案，佔滿進行的每一天，條內是報酬。同一天只能參加一個專案，目標是總報酬最多。目前依輸入的順序排列。')
    for i, p in enumerate(SORTED, 1):
        bars[p].move(y=row(i))
    s.phase(700)
    for q in names + tags + cell:
        q.show()
    cell[0].text(0).style('plain')
    s.step('依結束日由早到晚排序，再由上到下編號。右邊的 `dp[i]` 是只考慮前 i 個專案時的最大報酬，沒有專案時 `dp[0]` = 0。')
    capa = {
        2: '第 2 個專案從第 3 天開始，紫色虛線在這一天的左緣。第 1 個專案到第 4 天才結束，越過虛線，兩者重疊（紅色）。能銜接的有 0 個，j = 0。',
        3: '第 3 個專案從第 5 天開始。第 1 個專案完全在虛線左邊，可以銜接（綠色）；第 2 個專案越過虛線，重疊。能銜接的有 1 個，j = 1。',
        4: '第 4 個專案從第 6 天開始。第 3 個專案第 7 天結束，重疊；第 2 個專案第 6 天結束，這一天兩個專案都在進行，也是重疊。只有第 1 個能銜接，j = 1。',
    }
    capb = {
        1: '紫色是目前考慮的第 1 個專案，前面沒有其他專案。不參加的報酬是 `dp[0]` = 0，參加是 0 + 4 = 4，取較大的 4。',
        2: '不參加時沿用 `dp[1]` = 4；參加時前面不能再選任何專案，報酬是 `dp[0]` + 6 = 6。取較大的 6。',
        3: '不參加時沿用 `dp[2]` = 6；參加時接在前 1 個專案的最佳結果之後，報酬是 `dp[1]` + 3 = 7。取較大的 7。',
        4: '不參加時沿用 `dp[3]` = 7；參加時是 `dp[1]` + 2 = 6。取較大的 7，這個專案不參加比較好。',
    }
    for i, p in enumerate(SORTED, 1):
        a, b, w = p
        j = JS[i - 1]
        for q in cell:
            if q.st in ('ok', 'soft', 'okfill', 'pale'):
                q.style('plain')
        skip.set(text='')
        take.set(text='')
        for q, r in enumerate(SORTED, 1):
            bars[r].style('dim' if q > i else 'soft' if q == i else 'plain')
        ax_x = ax.left(a)
        line.set(x1=ax_x, x2=ax_x)
        if i > 1:  # 第 1 個專案前面沒有其他專案，不需要比較
            line.show()
        cell[i].style('on').text('?')
        s.phase(700)
        for q in range(1, i):
            e = SORTED[q - 1][1]
            bars[SORTED[q - 1]].style('ok' if e < a else 'bad')
            assert (e < a) == (q <= j)
        if i > 1:
            s.step(capa[i])
        no, yes = DP[i - 1], DP[j] + w
        cell[i - 1].style('soft')
        skip.set(text=f'不參加：dp[{i - 1}] = {no}', fill=C.V)
        s.phase(700)
        cell[j].style('ok' if j != i - 1 else 'soft')
        take.set(text=f'參加：dp[{j}] + {w} = {DP[j]} + {w} = {yes}', fill=C.G)
        s.phase(700)
        assert DP[i] == max(no, yes)
        cell[i].text(DP[i]).style('okfill')
        s.step(capb[i])
    # 由答案往回找出參加的專案
    pick, i = [], n
    while i:
        if DP[i] == DP[i - 1]:
            i -= 1
        else:
            pick.insert(0, i)
            i = JS[i - 1]
    assert pick == [1, 3] and sum(SORTED[q - 1][2] for q in pick) == DP[n] == 7
    line.hide()
    leg.hide()
    skip.set(text='')
    take.set(text='4 + 3 = 7', fill=C.G)
    for q, r in enumerate(SORTED, 1):
        bars[r].style('ok' if q in pick else 'dim')
    for c in cell[:-1]:
        c.style('plain')
    s.step('四個專案都考慮完，`dp[4]` = 7 就是答案。這個報酬來自綠色的第 1 個與第 3 個專案，兩者沒有共用任何一天。')
    return s


def equal():
    """結束日等於開始日時，兩種二分搜的差別。"""
    a4, b4, p4 = SORTED[3]
    bad, bj = _solve(bisect_right)
    assert bad[-1] == 8 and bj[3] == 2 and JS[3] == 1 and ENDS[1] == a4 == 6
    s = Scene('考慮第 6 到 8 天的專案：lower_bound 找到索引 1，只接在第 1 個專案之後；upper_bound 找到索引 2，把第 6 天結束的第 2 個專案也算進去，第 6 天同時參加兩個')
    U = 34
    for q, (fn, find, ok) in enumerate((('lower_bound', bisect_left, True), ('upper_bound', bisect_right, False))):
        x = 20 + q * 352
        j = find(ENDS, a4)
        color = C.G if ok else C.R
        s.mono(x, 10, fn, fs=17, fw=700, anchor='start', fill=color)
        e = s.arr(x + 50, 36, ENDS, size=38, gap=6, first=0, style='plain', fs=17, name='ends')
        for k in range(len(ENDS)):
            e[k].style('ok' if k < j and ENDS[k] < a4 else 'badfill' if k < j else 'plain')
        e.pointer(j, f'j = {j}', color=color)
        y = 144
        ax = _Days(s, x, y, y + 84, 1, 8, U, name='')
        last = SORTED[j - 1]
        if not ok:
            s.rect(ax.left(a4), y - 4, U, 92, fill=C.RL, stroke=C.R, sw=1.6, rx=4)
        ax.bar(s, last[0], last[1], y + 6, f'第 {j} 個', 'ok' if ok else 'bad', fs=14)
        ax.bar(s, a4, b4, y + 46, '第 4 個', 'soft', fs=14)
        total = DP[j] + p4
        s.mark(x + 11, y + 130, ok, r=10)
        s.label(x + 30, y + 130, f'{DP[j]} + {p4} = {total}，' + ('兩個專案沒有重疊' if ok else '第 6 天重疊，不合法'), fs=15, anchor='start', fw=600, fill=color)
        if q:
            s.line(x - 38, 0, x - 38, y + 140, stroke=C.LINE, dash='4 5')
    return s
