from viz import *


def _count(n):
    """dp[0..n]：擲出總和 i 的方法數，與 AC 程式相同。"""
    dp = [1] + [0] * n
    for i in range(1, n + 1):
        dp[i] = sum(dp[i - j] for j in range(1, 7) if j <= i)
    return dp


def _ways(n):
    """擲出總和 n 的所有方法，每種方法是點數的 tuple。"""
    if n == 0:
        return [()]
    return [w + (j,) for j in range(1, min(6, n) + 1) for w in _ways(n - j)]


DOTS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
        5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}


def _die(s, x, y, v, size=30, color=C.INK, fill=C.WHITE):
    """一顆點數為 v 的骰子，(x, y) 是左上角。"""
    g = s.g(x, y, op=1)
    g.box = g.rect(0, 0, size, size, fill=fill, stroke=color, sw=1.6, rx=size * 0.22)
    for dx, dy in DOTS[v]:
        g.circle(size / 2 + dx * size * 0.25, size / 2 + dy * size * 0.25, size * 0.105, fill=color)
    return g


def classes():
    """總和 4 的 8 種方法依最後一次的點數分類。"""
    n = 4
    dp = _count(n)
    s = Scene('擲出總和 4 的 8 種方法依最後一次的點數分成四類；拿掉最後一次之後，前面的部分依序是總和 3、2、1、0 的全部方法')
    size, gap, y = 28, 5, 34
    s.label(0, 8, '前面的投擲', fs=14, anchor='start', fill=C.MUTED)
    s.label(168, 8, '最後一次', fs=14, fill=C.V, fw=600)
    s.label(236, 8, '前面的總和', fs=14, anchor='start', fill=C.MUTED)
    s.label(420, 8, '方法數', fs=14, fill=C.MUTED)
    total = 0
    for j in range(1, n + 1):
        ws = [w for w in _ways(n) if w[-1] == j]
        assert len(ws) == dp[n - j] and all(sum(w[:-1]) == n - j for w in ws)
        assert sorted(w[:-1] for w in ws) == sorted(_ways(n - j))
        top = y
        for w in ws:
            k = len(w) - 1
            for q, v in enumerate(w[:-1]):
                _die(s, 146 - (k - q) * (size + gap) - 4, y, v, size, C.INK3)
            if k == 0:
                s.label(136, y + size / 2, '一次都沒擲', fs=13, fill=C.MUTED, anchor='end')
            _die(s, 154, y, j, size, C.V, C.VL)
            y += size + 6
        mid = (top + y - 6) / 2
        s.path(f'M196 {num(top + 2)} h8 V{num(y - 8)} h-8', stroke=C.LINE2, sw=1.6)
        s.label(216, mid, f'{n} − {j} = {n - j}', fs=16, anchor='start', mono=True, fill=C.INK3)
        s.mono(420, mid, f'dp[{n - j}] = {dp[n - j]}', fs=17, fw=600)
        total += dp[n - j]
        y += 10
    s.line(360, y - 4, 480, y - 4, stroke=C.LINE2, sw=1.6)
    s.mono(420, y + 16, f'dp[{n}] = {total}', fs=17, fw=700, fill=C.G)
    assert total == dp[n] == 8
    return s


def run():
    """n = 7 的 dp 陣列，六格的窗口往右移。範例的答案 dp[3] 是其中一格。"""
    n = 7
    dp = _count(n)
    assert dp[3] == 4 and dp[7] == 63
    s = Scene('由小到大計算 dp[1] 到 dp[7]：每一格等於前面六格的總和，不足六格時有幾格加幾格；dp[3] 是範例的答案 4')
    a = s.arr(50, 96, [''] * (n + 1), size=60, gap=12, first=0, h=52, style='ghost', fs=20, name='dp')
    a[0].text(1).style('plain')
    tip = s.label(a.cx(0) - 30, 14, '最後一次擲出', fs=14, anchor='start', fill=C.V).hide()
    dice = [_die(s, 0, 48, j, 32, C.V, C.VL).hide() for j in range(1, 7)]
    way = s.path('M0 0 H0 V0', stroke=C.V, sw=2.2, join='round').hide()
    tipx = s.path('M0 0 l-6 -9 h12 z', fill=C.V, stroke='none', sw=0).hide()
    eq = s.mono((a.cx(0) + a.cx(n)) / 2, 200, '', fs=18, fw=600)
    s.step('第 i 格要填入擲出總和 i 的方法數。第 0 格先填 1，代表一次都還沒擲；其他格由左往右計算。')
    tip.show()
    way.show()
    tipx.show()
    for i in range(1, n + 1):
        lo = max(0, i - 6)
        for j in range(1, 7):
            if i - j >= 0:
                dice[j - 1].move(a.cx(i - j) - 16, 48).show()
            else:
                dice[j - 1].hide()
        way.set(d=f'M{num(a.cx(lo) - 22)} 44 V34 H{num(a.cx(i))} V84')
        tipx.set(d=f'M{num(a.cx(i))} 93 l-6 -10 h12 z')
        tip.set(x=a.cx(lo) - 22)
        for k in range(n + 1):
            a[k].style('soft' if lo <= k < i else 'on' if k == i else ('plain' if k < i else 'ghost'))
        a[i].text('?')
        eq.set(text='')
        s.phase(700)
        parts = [dp[k] for k in range(i - 1, lo - 1, -1)]
        assert sum(parts) == dp[i]
        a[i].text(dp[i]).style('okfill')
        eq.set(text=f'dp[{i}] = ' + ' + '.join(map(str, parts)) + (f' = {dp[i]}' if len(parts) > 1 else ''))
        if i == 1:
            s.step('總和 1：最後一次只能擲出 1 點，拿掉之後是總和 0，因此等於第 0 格的 1。')
        elif i == 2:
            s.step('總和 2：最後一次擲出 1 點時前面是總和 1，擲出 2 點時前面是總和 0，兩格相加得到 2。')
        elif i == 3:
            s.step(f'總和 3：最後一次可以是 1、2、3 點，把前面 3 格相加得到 {dp[i]}，與範例的答案相同。')
        elif i < 6:
            s.step(f'總和 {i}：最後一次可以是 1 到 {i} 點，把前面 {i} 格相加，得到 {dp[i]}。')
        elif i == 6:
            s.step(f'總和 6：六種點數都可能是最後一次，把前面 6 格相加，得到 {dp[i]}。')
        else:
            s.step(f'總和 7：最後一次最多擲出 6 點，只加前面 6 格，第 0 格用不到，得到 {dp[i]}。')
    return s
