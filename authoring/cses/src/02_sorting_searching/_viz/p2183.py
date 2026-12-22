from viz import *

COIN = sorted([2, 9, 1, 2, 7])


def join():
    base = 3
    s = Scene('原本湊得出 0 到 3。再加一枚面額 2、4、5 的硬幣，整段分別移到 2 到 5、4 到 7、5 到 8；面額 5 時空出 4')
    w, gap, x0, row = 42, 9, 132, 60
    X = lambda v: x0 + v * (w + gap)
    s.rect(X(base + 1) - 6, -9, w + 12, 4 * row + 0, fill=C.OL, stroke=C.OM, sw=1.4, rx=10)
    s.mono(X(base + 1) + w / 2, -24, 'sum + 1', fs=15, fill=C.O, fw=700)

    def line(y, a, b, style, title, note='', color=C.INK, miss=None):
        for v in range(9):
            on = a <= v <= b
            s.cell(X(v), y, w, w, v, 'badfill' if v == miss else style if on else 'ok' if v <= base else 'ghost', fs=17)
        s.label(x0 - 16, y + w / 2, title, fs=15, fw=600, anchor='end')
        if note:
            s.label(X(8) + w + 18, y + w / 2, note, fs=15, fw=700, fill=color, anchor='start')

    line(0, 0, base, 'ok', '原本湊得出')
    for k, (x, note) in enumerate(((2, '重疊'), (4, '恰好相接'), (5, '空出 4')), 1):
        ok = x <= base + 1
        assert ok == (set(range(base + x + 1)) <= set(range(base + 1)) | set(range(x, base + x + 1)))
        line(k * row, x, x + base, 'teal', f'加上面額 {x}', note, C.G if ok else C.R, None if ok else base + 1)
    return s


def gap():
    done, rest = [c for c in COIN if c <= 5], [c for c in COIN if c > 5]
    top = sum(done)
    assert done == [1, 2, 2] and rest == [7, 9] and top == 5
    s = Scene('只用 1、2、2 最多湊到 5，用到 7 或 9 就至少是 7，所以兩種選法都湊不出 6')
    w, gp, x0 = 42, 5, 30
    X = lambda v: x0 + v * (w + gp)
    for v in range(13):
        s.cell(X(v), 76, w, w, v, 'ok' if v <= top else 'badfill' if v == top + 1 else 'teal', fs=17)
    s.arrow(X(12) + w + 8, 97, X(12) + w + 44, 97, stroke=C.T, sw=2)
    s.brace(X(0), X(top) + w, 68, '只用這三枚：最多 5', down=False, color=C.G, fs=16, fw=600)
    s.brace(X(7), X(12) + w, 68, '用到其中一枚：至少 7', down=False, color=C.T, fs=16, fw=600)
    for coins, mid, style in ((done, (X(0) + X(top) + w) / 2, 'ok'), (rest, (X(7) + X(12) + w) / 2, 'teal')):
        for k, c in enumerate(coins):
            _coin(s, mid + (k - (len(coins) - 1) / 2) * 48, 4, c, style)
    s.label(X(6) + w / 2, 142, '兩邊都到不了 6', fs=16, fill=C.R, fw=700)
    return s


def _coin(s, x, y, v, style, r=19):
    g = s.g(x, y)
    g.c = g.circle(0, 0, r)
    g.t = g.mono(0, 0, v, fs=17, fw=700)
    return _paint(g, style)


def _paint(g, style):
    fill, stroke, tx, sw = STYLES[style]
    g.c.set(fill=fill, stroke=stroke, sw=sw)
    g.t.set(fill=tx)
    return g


def run():
    s = Scene('範例的面額排序後是 1 2 2 7 9：綠色範圍依序擴大成 0 到 1、0 到 3、0 到 5，加入 7 時空出 6，答案是 6')
    w, gp, x0, y0, y1, last = 40, 4, 24, 132, 204, 12
    X = lambda v: x0 + v * (w + gp)
    s.label(x0, 14, '硬幣', fs=15, fill=C.MUTED, anchor='start')
    coin = [_coin(s, x0 + 72 + i * 54, 14, c, 'idle', r=21) for i, c in enumerate(COIN)]
    vs = s.var(X(last) + w - 176, -4, 'sum', 0, w=52, h=36, namew=40, fs=16)
    s.label(x0, y0 - 56, '湊得出的總和', fs=15, fill=C.MUTED, anchor='start')
    cells = [s.cell(X(v), y0, w, w, v, 'ok' if v == 0 else 'ghost', fs=16) for v in range(last + 1)]
    limit = s.pointer(X(1) + w / 2, y0 - 5, 'sum + 1', up=False, color=C.O, fs=15)
    note = s.label(x0, y1 + w + 22, '', fs=15, fill=C.V, anchor='start', fw=600)
    s.step('上排是由小到大排好的硬幣。下排每一格是一個總和，綠色代表湊得出。一枚都不選時總和是 0，所以一開始只有 0 是綠色，`sum` = 0。橙色標出下一格 `sum` + 1。')
    total, reach = 0, {0}
    for i, x in enumerate(COIN):
        _paint(coin[i], 'on')
        s.phase(420)
        copy = [s.cell(X(v), y0, w, w, f'{v}+{x}', 'soft', fs=14).hide() for v in range(total + 1)]
        s.phase(30)
        for c in copy:
            c.show()
            c.move(y=y1)
        s.phase(520)
        for v, c in enumerate(copy):
            c.move(X(v + x))
        note.set(text=f'每個總和都加上 {x}，整段右移 {x} 格')
        s.phase(700)
        n0, n1 = x, total + x
        if x <= total + 1:
            how = '恰好接在綠色的後面' if x == total + 1 else f'與綠色重疊在 {x} 到 {total}'
            seg = f'{n0} 到 {n1}' if n0 < n1 else f'{n0}'
            src = f'0 到 {total}' if total else '0'
            s.step(f'加入面額 {x}。把綠色的 {src} 複製一份，每個總和都加上 {x}，也就是整段右移 {x} 格，得到 {seg}，{how}。')
            for c in copy:
                c.move(y=y0)
            s.phase(480)
            for c in copy:
                c.hide()
            reach |= {v + x for v in reach}
            total += x
            assert reach == set(range(total + 1))
            for v in range(total + 1):
                cells[v].style('ok')
            vs.set(total)
            limit.move(X(total + 1) + w / 2)
            note.set(text='')
            _paint(coin[i], 'ok')
            s.step(f'合併之後，綠色是連續的 0 到 {total}，`sum` = {total}。下一枚的面額不超過 `sum` + 1 = {total + 1}，才接得上。')
        else:
            cells[total + 1].style('badfill')
            for v in range(total + 2, last + 1):
                cells[v].style('ghost')
            s.step(f'加入面額 {x}，整段右移之後是 {n0} 到 {n1}。起點 {x} 在橙色標記的右邊，超過 `sum` + 1 = {total + 1}，中間空出 {total + 1}。')
            for c in copy:
                c.style('dim')
            note.set(text='')
            _paint(coin[i], 'dim')
            for j in range(i + 1, len(COIN)):
                _paint(coin[j], 'dim')
            ans = total + 1
            break
    assert ans == 6
    limit.hide()
    s.pill(X(ans) + w / 2, y0 - 22, '答案', 'okfill', fs=15, h=28)
    s.step(f'後面的硬幣更大，只要用到 7 或 9，總和就至少是 7；不用它們，最多只有 5。{ans} 永遠湊不出來，答案是 {ans}。')
    return s
