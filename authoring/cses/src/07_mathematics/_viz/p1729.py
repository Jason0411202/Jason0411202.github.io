from viz import *

P, N, OUT = (1, 3, 4), 10, 'WLWWWWLWLW'
SIZE, GAP = 48, 10


def _solve():
    """與 AC 程式相同：依 p 的順序檢查，遇到第一個必敗狀態就停止。回傳勝負，以及每個狀態實際檢查過的取法。"""
    win, seen = [False] * (N + 1), [[] for _ in range(N + 1)]
    for i in range(1, N + 1):
        for p in P:
            if p <= i:
                seen[i].append(p)
                if not win[i - p]:
                    win[i] = True
                    break
    assert ''.join('W' if w else 'L' for w in win[1:]) == OUT
    return win, seen


WIN, SEEN = _solve()
CH = ['W' if w else 'L' for w in WIN]


def rule():
    s = Scene('判定剩 5 根與剩 7 根：剩 5 根時取 3 根會留給對手必敗的 2 根，所以必勝；剩 7 根時三種取法都留給對手必勝的狀態，所以必敗')
    for q, i in enumerate((5, 7)):
        x = 14 + q * 372
        ok = WIN[i]
        s.label(x + 38, 10, '輪到自己', fs=14, fill=C.MUTED)
        s.label(x + 244, 10, '取完之後輪到對手', fs=14, fill=C.MUTED)
        s.cell(x, 86, 76, 50, f'{i} 根', 'soft', 18, 8)
        for k, p in enumerate(P):
            y = 32 + k * 60
            good = not WIN[i - p]
            y1 = 111 + (k - 1) * 12
            s.arrow(x + 82, y1, x + 184, y + 22, stroke=C.G if good else C.LINE2, sw=3 if good else 2, head=9)
            s.pill(x + 134, y1 + (y + 22 - y1) * 0.5, f'取 {p} 根', 'ok' if good else 'plain', fs=14, w=62, h=26)
            s.cell(x + 192, y, 62, 44, f'{i - p} 根', 'plain', 17, 8)
            s.cell(x + 260, y, 44, 44, CH[i - p], 'bad' if good else 'ok', 20, 8)
        note = '有一種取法留給對手 L' if ok else '每一種取法都留給對手 W'
        s.label(x + 6, 238, note, fs=15, anchor='start', fw=500, fill=C.INK3)
        s.pill(x + 260, 238, f'{i} 根是 {CH[i]}', 'okfill' if ok else 'badfill', fs=15, w=96, h=30)
        if q:
            s.line(x - 34, 0, x - 34, 254, stroke=C.LINE, dash='4 5')
    assert WIN[5] and not WIN[2] and all(WIN[7 - p] for p in P)
    return s


def _hop(s, a, i, p, y):
    """從第 i 格往上、往左走 p 格、再往下指到第 i - p 格的箭頭。距離越遠畫得越高，箭頭與文字互不交叉。"""
    x1 = a.cx(i) + {1: -14, 3: 2, 4: 15}[p]
    x2 = a.cx(i - p) + (6 if p == 1 else 0)
    yl = y - {1: 20, 3: 54, 4: 88}[p]
    r = 9
    g = s.g(0, 0, op=1)
    g.line_ = g.path(f'M{num(x1)} {num(y)} V{num(yl + r)} Q{num(x1)} {num(yl)} {num(x1 - r)} {num(yl)} H{num(x2 + r)} '
                     f'Q{num(x2)} {num(yl)} {num(x2)} {num(yl + r)} V{num(y)} M{num(x2 - 5)} {num(y - 8)} L{num(x2)} {num(y)} L{num(x2 + 5)} {num(y - 8)}',
                     stroke=C.V, sw=2.6, cap='round', join='round')
    g.t_ = g.label((x1 + x2) / 2, yl - 12, f'取 {p} 根', fs=14, fill=C.V, fw=600)
    return g


def _color(g, hit):
    g.line_.set(stroke=C.G if hit else C.LINE2, sw=3.2 if hit else 2)
    g.t_.set(fill=C.G if hit else C.MUTED)


def run():
    s = Scene('由 0 根到 10 根逐格判定勝負：只要有一條箭頭指到必敗的 L，這一格就是必勝的 W；每條箭頭都指到 W 時是 L')
    x0, y0 = 58, 150
    a = s.arr(x0, y0, [''] * (N + 1), size=SIZE, gap=GAP, first=0, style='ghost', fs=21)
    s.label(x0 - 12, y0 + SIZE + 12, '根數', fs=13, fill=C.MUTED, anchor='end')
    s.legend(x0, 14, [('ok', 'W：輪到的玩家必勝'), ('bad', 'L：輪到的玩家必敗')], fs=14)
    a[0].text('L').style('badfill')
    s.step('每一格是一種剩下的根數，格子裡要填輪到的玩家是 W 還是 L。剩 0 根代表最後一根已被對手取走，所以是 L。其餘的格子由左往右判定。')
    arcs = []
    for i in range(1, N + 1):
        for g in arcs:
            g.hide()
        for j in range(i):
            a[j].style('ok' if WIN[j] else 'bad')
        a[i].text('?').style('on')
        s.phase(380)
        arcs, done = [], []
        for p in SEEN[i]:
            g = _hop(s, a, i, p, y0 - 7).hide()
            s.phase(30)
            g.show()
            s.phase(420)
            hit = not WIN[i - p]
            _color(g, hit)
            if hit:
                a[i - p].style('badfill')
            s.phase(320)
            arcs.append(g)
            done.append(p)
        a[i].text(CH[i]).style('okfill' if WIN[i] else 'badfill')
        lost = [p for p in done if WIN[i - p]]
        if WIN[i]:
            q = done[-1]
            assert not WIN[i - q] and lost == done[:-1]
            head = f'取 {"、".join(map(str, lost))} 根留下的{"都" if len(lost) > 1 else ""}是 W；' if lost else ''
            cap = f'剩 {i} 根：{head}取 {q} 根留下 {i - q} 根，對手面對 L，所以 {i} 根是 W。'
            if i == 1:
                cap += '綠色箭頭就是能把 L 留給對手的取法。'
            elif i == 3:
                cap += '已經找到一種，取 3 根不必再檢查。'
        else:
            rest = '、'.join(str(i - p) for p in done)
            if len(done) == 1:
                cap = f'剩 {i} 根：只能取 {done[0]} 根，留下 {rest} 根，對手面對 W。沒有其他取法，所以 {i} 根是 L。'
            else:
                assert len(done) == 3
                cap = f'剩 {i} 根：取 {"、".join(map(str, done))} 根分別留下 {rest} 根，對手面對的都是 W。沒有綠色箭頭，所以 {i} 根是 L。'
        s.step(cap)
    for g in arcs:
        g.hide()
    for j in range(N + 1):
        a[j].style('ok' if WIN[j] else 'bad')
    a.frame(1, N, color=C.V)
    a.brace(1, N, f'輸出 {OUT}', color=C.V, fs=16, fw=700)
    s.step(f'把 1 到 10 根的結果由左到右接起來，得到 {OUT}，與範例的輸出相同。0 根只是判定的起點，不必輸出。')
    return s


def play():
    s = Scene('從 10 根開始玩一局：先手依序取 1、3、1 根，每次都停在必敗的 9、2、0 根；後手只能停在必勝的 5 根與 1 根，最後由先手取走最後一根')
    x0, y0 = 40, 66
    a = s.arr(x0, y0, CH, size=SIZE, gap=GAP, first=0, fs=21)
    for j in range(N + 1):
        a[j].style('ok' if WIN[j] else 'bad')
    left, moves = N, (1, 4, 3, 1, 1)
    for k, p in enumerate(moves):
        first = k % 2 == 0
        assert p in P and WIN[left] == first and WIN[left - p] != first
        a[left].style('okfill' if WIN[left] else 'badfill')
        x1, x2 = a.cx(left) - 4, a.cx(left - p) + 4
        y = y0 - 7 if first else a.low + 4
        d = -1 if first else 1
        h = 18 + 6 * p
        color = C.V if first else C.T
        s.arrow(x1, y, x2, y, stroke=color, sw=2.6, bend=2 * h * d, head=9).tight = True
        s.label((x1 + x2) / 2, y + d * (h + 13), f'{"①②③④⑤"[k]} {"先手" if first else "後手"}取 {p} 根', fs=15, fill=color, fw=600)
        left -= p
    assert left == 0
    a[0].style('badfill')
    return s
