from viz import *

M = [(3, 5), (4, 9), (5, 8)]
SIX = {'A': (1, 4), 'B': (2, 6), 'C': (5, 7), 'D': (3, 9), 'E': (7, 10), 'F': (8, 11)}
by_end = lambda m: (m[1], m[0])


def _choose(movies, key):
    """依指定的順序逐部檢查，與已選的電影都不重疊就選入，回傳檢查順序與選中的電影。"""
    order, got = sorted(movies, key=key), []
    for a, b in order:
        if all(b <= c or a >= d for c, d in got):
            got.append((a, b))
    return order, got


def orders():
    s = Scene('同樣的電影用不同的順序挑選：依開始時間先選 1 到 10，依片長先選 4 到 7，都只能看 1 部；依結束時間都能看 2 部')
    one, two = [(1, 10), (2, 3), (4, 5)], [(1, 5), (6, 10), (4, 7)]
    panels = [[('依開始時間', one, lambda m: m), ('依片長', two, lambda m: (m[1] - m[0], m[0]))],
              [('依結束時間', one, by_end), ('依結束時間', two, by_end)]]
    for r, line in enumerate(panels):
        for c, (title, movies, key) in enumerate(line):
            x, y = 6 + c * 364, 8 + r * 184
            order, got = _choose(movies, key)
            ok = r == 1
            assert len(got) == (2 if ok else 1)
            color = C.G if ok else C.R
            s.label(x, y, title, fs=16, fw=700, anchor='start')
            s.mark(x + 222, y, ok, r=9)
            s.label(x + 238, y, f'能看 {len(got)} 部', fs=15, fw=700, anchor='start', fill=color)
            ax = s.axis(x + 80, x + 314, y + 118, 1, 10, color=C.LINE)
            for k, (a, b) in enumerate(order):
                yy = y + 22 + k * 30
                on = (a, b) in got
                s.label(x, yy + 11, f'{a} 到 {b}', fs=14, anchor='start', fill=C.INK if on else C.MUTED)
                ax.bar(a, b, yy, '', ('ok' if ok else 'bad') if on else 'dim', h=22, rx=4)
    s.line(348, 0, 348, 330, stroke=C.LINE, dash='4 5')
    return s


def run():
    order = sorted(M, key=by_end)
    s = Scene('範例三部電影依結束時間排序後逐部檢查：開始時間不早於 last 就選入並把 last 移到它的結束時間，共選入 2 部')
    y0, h, dy = 14, 30, 44
    row = lambda k: y0 + k * dy
    ya = row(3) + 6
    ax = s.axis(100, 540, ya, 0, 10, name='時間')
    used = s.rect(ax.at(0), y0 - 12, 0, ya - y0 + 8, fill=C.OL, stroke='none', sw=0, op=0)
    films = {}
    for k, (a, b) in enumerate(M):
        g = s.g(0, row(k))
        g.label(12, h / 2, f'{a} 到 {b}', fs=16, anchor='start', fw=500)
        g.c = g.cell(ax.at(a), 0, ax.at(b) - ax.at(a), h, '', 'idle', rx=5)
        g.bad = g.rect(ax.at(a), 0, 0, h, fill=C.RM, stroke=C.R, sw=1.6, rx=5, op=0)
        films[a, b] = g
    line = s.g(ax.at(0), 0, op=0)
    line.line(0, y0 - 14, 0, ya + 4, stroke=C.O, sw=2.8)
    line.circle(0, ya + 17, 13, fill=C.O, stroke=C.O)
    now = line.mono(0, ya + 17, 0, fs=15, fill=C.WHITE, fw=700)
    line.mono(0, ya + 42, 'last', fs=15, fill=C.O, fw=700)
    va = s.var(560, 40, 'ans', 0, w=44, namew=42, style='idle')
    s.step('橫條是每部電影的放映時間，左端開始、右端結束。同一時間只能看一部，目標是選出最多條互不重疊的橫條。')
    for k, m in enumerate(order):
        films[m].move(0, row(k))
    s.phase(700)
    line.set(op=1)
    used.set(op=0.5)
    s.step('依結束時間由早到晚排序，右端越靠左的排在越上面。橙線 `last` 是上一部選中電影的結束時間，一開始是 0。')
    last = ans = 0
    for a, b in order:
        g = films[a, b]
        va.set(style='idle')
        g.c.style('soft')
        s.phase(620)
        if a >= last:
            g.c.style('ok')
            if a == last:
                s.step(f'檢查 {a} 到 {b}：左端恰好在橙線上，上一部在時刻 {last} 結束，這一部在時刻 {a} 開始，可以接著看，選入。')
            else:
                assert last == 0
                s.step(f'檢查 {a} 到 {b}：左端 {a} 在橙線 `last` = {last} 的右邊，之前也還沒有選中任何電影，選入。')
            ans += 1
            last = b
            line.move(ax.at(last))
            now.set(text=last)
            used.set(width=ax.at(last) - ax.at(0))
            va.set(ans, 'warm')
            s.step(f'橙線移到這部電影的右端，`last` 變成 {last}，`ans` 變成 {ans}。' + ('淡橙色的區域是已經用掉的時間。' if ans == 1 else ''))
        else:
            g.bad.set(op=1)
            g.bad.set(width=ax.at(last) - ax.at(a))
            g.c.style('dim')
            s.step(f'檢查 {a} 到 {b}：左端 {a} 在橙線 `last` = {last} 的左邊，紅色的部分與選中的電影重疊，跳過，橙線不動。')
    assert ans == 2 and last == 8
    va.set(style='ok')
    for m, g in films.items():
        if g.c.st == 'ok':
            g.c.style('okfill')
        g.bad.set(op=0)
    s.step('三部都檢查完。選中的是綠色的 3 到 5 與 5 到 8，共 2 部，與範例的輸出相同。')
    return s


def six():
    s = Scene('6 部電影依結束時間由上到下檢查，橙線是當時的 last：A、C、E 在橙線右邊而選入，B、D、F 被橙線切到而跳過')
    names = sorted(SIX, key=lambda k: by_end(SIX[k]))
    assert names == list('ABCDEF')
    y0, h, dy = 10, 26, 42
    ya = y0 + len(names) * dy + 2
    ax = s.axis(116, 556, ya, 0, 11, name='時間')
    last, ans, pts = 0, [], [(0, y0 - 10)]
    for k, name in enumerate(names):
        a, b = SIX[name]
        y = y0 + k * dy
        ok = a >= last
        s.mono(8, y + h / 2, name, fs=17, fw=700, anchor='start')
        s.label(32, y + h / 2, f'{a} 到 {b}', fs=15, anchor='start', fill=C.INK3)
        ax.bar(a, b, y, '', 'ok' if ok else 'dim', h=h, rx=4)
        if not ok:
            s.rect(ax.at(a), y, ax.at(last) - ax.at(a), h, fill=C.RL, stroke=C.R, sw=1.4, rx=4)
        text = f'{a} ≥ {last}，選入' if ok else f'{a} < {last}，跳過'
        s.label(ax.at(11) + 18, y + h / 2, text, fs=15, anchor='start', fw=600, fill=C.G if ok else C.R)
        pts.append((last, y + h + (dy - h) / 2))
        if ok:
            ans.append(name)
            last = b
            pts.append((last, y + h + (dy - h) / 2))
    assert ans == ['A', 'C', 'E']
    s.path('M' + ' L'.join(f'{num(ax.at(v))} {num(y)}' for v, y in pts), stroke=C.O, sw=2.8, join='round')
    s.mono(ax.at(0), y0 - 20, 'last', fs=15, fill=C.O, fw=700)
    return s


def swap():
    s = Scene('把任一種最佳選法的第一部換成最早結束的電影，結束時間不會更晚，所以不影響第二部與之後的電影')
    first, rest, early = (3, 7), [(8, 11), (12, 15)], (1, 5)
    assert early[1] <= first[1] <= rest[0][0]
    U, X0 = 36, 150
    X = lambda v: X0 + (v - 1) * U
    y1, y2, h = 34, 118, 36
    for y, a, b in ((y1, '原本的', '最佳選法'), (y2, '第一部', '換掉之後')):
        s.label(4, y + 8, a, fs=15, fw=600, anchor='start')
        s.label(4, y + 28, b, fs=15, fw=600, anchor='start')
    for y, one, st, text in ((y1, first, 'warm', '第 1 部'), (y2, early, 'ok', '最早結束')):
        s.cell(X(one[0]), y, (one[1] - one[0]) * U, h, text, st, fs=16)
        for k, (a, b) in enumerate(rest):
            s.cell(X(a), y, (b - a) * U, h, f'第 {k + 2} 部', 'plain', fs=16)
    s.line(X(first[1]), y1 - 14, X(first[1]), y2 + h + 14, stroke=C.O, sw=2, dash='6 4')
    s.line(X(early[1]), y1 + h + 6, X(early[1]), y2 + h + 14, stroke=C.G, sw=2, dash='6 4')
    s.arrow(X(first[1]) - 4, (y1 + h + y2) / 2, X(early[1]) + 4, (y1 + h + y2) / 2, stroke=C.G, sw=2.2)
    s.label(X(first[1]) + 12, (y1 + h + y2) / 2, '結束得更早，不會碰到第 2 部', fs=15, fw=600, fill=C.G, anchor='start')
    s.arrow(X0, y2 + h + 34, X(15), y2 + h + 34, stroke=C.LINE2, sw=2)
    s.label(X(15) + 10, y2 + h + 34, '時間', fs=14, fill=C.MUTED, anchor='start')
    return s
