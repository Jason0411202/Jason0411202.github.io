from viz import *

X = 9
COINS = [2, 3, 5]


def _count():
    """dp[0..X]：湊出金額 s 的方法數，與 AC 程式相同。"""
    dp = [1] + [0] * X
    for s in range(1, X + 1):
        for c in COINS:
            if c > s:
                break
            dp[s] += dp[s - c]
    return dp


def _ways(x):
    """湊出金額 x 的所有方法，每種方法是面額的 tuple，順序不同就是不同的方法。"""
    if x == 0:
        return [()]
    return [w + (c,) for c in COINS if c <= x for w in _ways(x - c)]


DP = _count()
assert DP == [1, 0, 1, 1, 1, 3, 2, 5, 6, 8]


def classes():
    """金額 9 的 8 種方法依最後一枚硬幣分類，長條的每一段是一枚硬幣。"""
    s = Scene('湊出金額 9 的 8 種方法依最後一枚硬幣分成三類；拿掉最後一枚 2、3、5 之後，前面的部分依序是湊出 7、6、4 的全部方法')
    u, h, y = 31, 26, 34
    right = X * u
    s.label(right / 2 - 40, 8, '前面的硬幣', fs=14, fill=C.MUTED)
    s.label(right - 34, 8, '最後一枚', fs=14, fill=C.V, fw=600)
    s.label(right + 28, 8, '前面的總和', fs=14, anchor='start', fill=C.MUTED)
    s.label(right + 206, 8, '方法數', fs=14, fill=C.MUTED)
    total = 0
    for c in COINS:
        ws = sorted((w for w in _ways(X) if w[-1] == c), key=lambda w: (-len(w), w))
        assert sorted(w[:-1] for w in ws) == sorted(_ways(X - c)) and len(ws) == DP[X - c]
        top = y
        for w in ws:
            x = 0
            for k, v in enumerate(w):
                last = k == len(w) - 1
                s.cell(x, y, v * u - 3, h, v, 'soft' if last else 'plain', 16, 5)
                x += v * u
            y += h + 6
        s.path(f'M{right + 8} {top + 1} h8 V{y - 7} h-8', stroke=C.LINE2, sw=1.6)
        mid = (top + y - 6) / 2
        s.mono(right + 30, mid, f'{X} − {c} = {X - c}', fs=16, anchor='start', fill=C.INK3)
        s.mono(right + 206, mid, f'dp[{X - c}] = {DP[X - c]}', fs=17, fw=600)
        total += DP[X - c]
        y += 14
    s.line(right + 146, y - 4, right + 266, y - 4, stroke=C.LINE2, sw=1.6)
    s.mono(right + 206, y + 16, f'dp[{X}] = {total}', fs=17, fw=700, fill=C.G)
    assert total == DP[X] == 8
    return s


def run():
    """金額 0 到 9 逐格計算，來源是左邊第 2、3、5 格。"""
    s = Scene('由小到大計算金額 1 到 9 的方法數：以 2、3、5 當最後一枚時，分別取往左數第 2、3、5 格的值相加，最後一格得到 8')
    a = s.arr(40, 96, [''] * (X + 1), size=54, gap=12, first=0, h=50, style='ghost', fs=20, name='dp')
    a[0].text(DP[0]).style('plain')
    tip = s.label(40, 12, '最後一枚', fs=14, anchor='start', fill=C.V).hide()
    chips = {c: s.cell(a.cx(0) - 15, 50, 30, 30, c, 'soft', 16, 15).hide() for c in COINS}
    drops = {c: s.line(0, 34, 0, 48, stroke=C.V, sw=2.2).hide() for c in COINS}
    way = s.path('M0 0 H0 V0', stroke=C.V, sw=2.2, join='round').hide()
    tipx = s.path('M0 0 l-6 -9 h12 z', fill=C.V, stroke='none', sw=0).hide()
    eq = s.mono((a.cx(0) + a.cx(X)) / 2, 200, '', fs=18, fw=600)
    s.step('第 s 格要填入湊出金額 s 的方法數。第 0 格先填 1，代表一枚硬幣都不用；其他格由左往右計算，答案在第 9 格。')
    for i in range(1, X + 1):
        use = [c for c in COINS if c <= i]
        for c in COINS:
            if c in use:
                chips[c].move(a.cx(i - c) - 15).show()
                drops[c].set(x1=a.cx(i - c), x2=a.cx(i - c)).show()
            else:
                chips[c].hide()
                drops[c].hide()
        if use:
            lo = i - use[-1]
            way.set(d=f'M{num(a.cx(lo))} 34 H{num(a.cx(i))} V84').show()
            tipx.set(d=f'M{num(a.cx(i))} 93 l-6 -10 h12 z').show()
            tip.set(x=a.cx(lo) - 15).show()
        for k in range(X + 1):
            a[k].style('soft' if i - k in use else 'on' if k == i else ('plain' if k < i else 'ghost'))
        a[i].text('?')
        eq.set(text='')
        s.phase(700)
        parts = [DP[i - c] for c in use]
        assert sum(parts) == DP[i]
        a[i].text(DP[i]).style('okfill')
        left = ' + '.join(f'dp[{i - c}]' for c in use)
        eq.set(text=f'dp[{i}] = {left} = ' + (' + '.join(map(str, parts)) + ' = ' if len(parts) > 1 else '') + str(DP[i]) if use else f'dp[{i}] = 0')
        cap = {1: '金額 1：最小的面額 2 也比 1 大，沒有硬幣可以當最後一枚，方法數是 0。',
               2: '金額 2：最後一枚只能是 2，前面是金額 0，也就是第 0 格的 1 種。',
               3: '金額 3：最後一枚是 2 時前面是金額 1，湊不出來，0 種；最後一枚是 3 時前面是金額 0，1 種。相加得到 1。',
               4: '金額 4：最後一枚可以是 2 或 3，5 太大。前面分別是金額 2 與金額 1，1 + 0 = 1 種。',
               5: '金額 5：三種硬幣都可以當最後一枚，前面的金額是 3、2、0，三格相加是 1 + 1 + 1 = 3 種，也就是 3+2、2+3、5。',
               9: '金額 9：前面的金額是 7、6、4，三格相加是 5 + 2 + 1 = 8 種，與範例的輸出相同。'}
        s.step(cap.get(i) or f'金額 {i}：扣掉最後一枚 2、3 或 5，前面的金額是 {i - 2}、{i - 3}、{i - 5}，三格相加是 {" + ".join(map(str, parts))} = {DP[i]} 種。')
    assert sorted(_ways(5)) == [(2, 3), (3, 2), (5,)]
    return s
