"""1677 Network Breakdown：故障由後往前加回去，拆開集合變成合併集合。"""
from viz import C, Dsu, Scene, hull

N = 5
EDGES = [(1, 2), (1, 3), (2, 3), (3, 4), (4, 5)]
BREAKS = [(3, 4), (2, 3), (4, 5)]
OUT = [2, 2, 3]
POS = {1: (48, 48), 2: (48, 168), 3: (168, 108), 4: (296, 108), 5: (424, 108)}


def _solve(n, edges, breaks):
    """與 AC 程式相同：先合併沒有故障的連線，再由後往前處理。
    回傳先合併的 (連線, 合併後的塊數)、由後往前的 (i, 連線, 是否合併, 加回後的塊數, 加回後的連通塊) 與答案。"""
    d, comps, keep, log, ans = Dsu(range(1, n + 1)), n, [], [], [0] * len(breaks)
    for e in edges:
        if e not in breaks and d.unite(*e):
            comps -= 1
            keep.append((e, comps))
    start = d.groups()
    for i in range(len(breaks) - 1, -1, -1):
        ans[i] = comps
        ok = d.unite(*breaks[i])
        comps -= ok
        log.append((i, breaks[i], ok, comps, d.groups()))
    return keep, start, log, ans


def _count(n, edges):
    d = Dsu(range(1, n + 1))
    for e in edges:
        d.unite(*e)
    return d.groups()


KEEP, START, LOG, ANS = _solve(N, EDGES, BREAKS)
assert ANS == OUT
STATES = [_count(N, [e for e in EDGES if e not in BREAKS[:k]]) for k in range(len(BREAKS) + 1)]
assert [len(st) for st in STATES] == [1] + OUT and STATES[-1] == START
assert [log[4] for log in LOG] == STATES[-2::-1]


def reverse():
    """同一串狀態，往右看是拆開，往左看是合併。"""
    s = Scene('範例的四個狀態由左到右排列：原本 1 塊，三次故障後依序是 2、2、3 塊。往右是拿掉連線，往左是把連線加回去')
    w, r = 184, 13
    small = {1: (24, 24), 2: (24, 88), 3: (66, 56), 4: (108, 56), 5: (150, 56)}
    y = 74
    for k, groups in enumerate(STATES):
        x = k * w
        pos = {v: (x + a, y + b) for v, (a, b) in small.items()}
        s.label(x + 87, y - 16, '原本' if k == 0 else f'第 {k} 次故障後', fs=15, fw=600)
        for q in groups:
            s.zone([pos[v] for v in q], 20)
        gone = BREAKS[:k]
        g = s.graph(pos, EDGES, r=r, fs=14, edge='ink')
        for e in gone:
            g.edge(*e).path.set(dash='4 4')
            g.edge(*e).style('dim')
        if k:
            g.edge(*BREAKS[k - 1]).style('bad')
        s.label(x + 87, y + 132, f'{len(groups)} 塊', fs=17, fw=700, fill=C.INK if k == 0 else C.G)
    right = 4 * w - 12
    s.arrow(6, 20, right, 20, stroke=C.R, sw=2.2, head=10)
    s.pill(right / 2, 20, '往右：拿掉連線，框會被拆開', 'bad', 15, h=28)
    s.arrow(right, 240, 6, 240, stroke=C.G, sw=2.2, head=10)
    s.pill(right / 2, 240, '往左：加回連線，框只會合併', 'ok', 15, h=28)
    return s


def run():
    """範例推演：先合併沒有故障的連線，再由最後一次故障往回加。"""
    s = Scene('範例先合併沒有故障的 1-2 與 1-3，得到 3 塊；再由後往前記錄答案並加回連線，依序記下 3、2、2，輸出是 2 2 3')
    states = [[(v,) for v in POS]] + [START] + [log[4] for log in LOG]
    blob = {q: s.zone([POS[v] for v in q], 34, op=1 if len(q) == 1 else 0) for q in sorted({q for st in states for q in st}, key=len, reverse=True)}

    def show(st):
        for q, b in blob.items():
            b.show() if q in st else b.hide()

    g = s.graph(POS, EDGES, r=21, fs=18, edge='idle')
    for e in BREAKS:
        g.edge(*e).path.set(dash='6 6')
        g.edge(*e).style('dim')
    comps = s.var(536, 40, 'comps', N, w=62, h=38, fs=18, namew=70)
    s.label(536, 108, '青框的數量', fs=14, fill=C.MUTED, anchor='start')

    x0, y0, w, gap = 220, 268, 100, 14
    arrow = s.arrow(x0, 226, x0 + 3 * w + 2 * gap, 226, stroke=C.FAINT, sw=1.8, head=8)
    s.label(x0 + 3 * w + 2 * gap + 12, 226, '故障發生的順序', fs=14, fill=C.MUTED, anchor='start')
    brk = [s.cell(x0 + k * (w + gap), y0, w, 38, f'{a}-{b}', 'dim', 18) for k, (a, b) in enumerate(BREAKS)]
    ans = [s.cell(x0 + k * (w + gap), y0 + 48, w, 38, '', 'idle', 19) for k in range(len(BREAKS))]
    for k, c in enumerate(brk):
        s.mono(c.cx, y0 - 16, f'i = {k}', fs=15, fill=C.MUTED)
    s.label(x0 - 16, y0 + 19, '故障的連線', fs=15, fill=C.MUTED, anchor='end')
    s.label(x0 - 16, y0 + 67, '故障後的塊數 ans', fs=15, fill=C.MUTED, anchor='end')
    ptr = s.pointer(brk[-1].cx, y0 + 96, '目前的 i')
    ptr.hide()
    s.step('灰色虛線是三條會故障的連線，先全部當作已經故障。一開始每台電腦各自一個青框，`comps` 是 5。下方由左到右是故障的順序。')

    for e, _ in KEEP:
        g.edge(*e).style('ok')
    show(START)
    comps.set(KEEP[-1][1], style='warm')
    s.step('合併不會故障的 1-2 與 1-3，1、2、3 進入同一個框，`comps` 由 5 減到 3。這就是三次故障都發生之後的狀態。')
    ptr.show()
    say = {
        2: ('目前正是第 3 次故障之後的狀態，記錄 `ans[2]` = 3。',
            '把 4-5 加回去，兩個框合併，`comps` 變成 2。畫面退回到第 3 次故障之前，也就是第 2 次故障之後。'),
        1: ('i 往左移一格，目前是第 2 次故障之後的狀態，記錄 `ans[1]` = 2。',
            '把 2-3 加回去。兩端早已經由 1 連通，框沒有改變，`comps` 仍然是 2。'),
        0: ('i 再往左移一格，目前是第 1 次故障之後的狀態，記錄 `ans[0]` = 2。',
            '把 3-4 加回去，回到沒有任何故障的狀態。由左到右讀出 `ans`，輸出就是 2 2 3。'),
    }
    cnt, prev = KEEP[-1][1], [e for e, _ in KEEP]
    for i, e, ok, after, groups in LOG:
        for q in prev:
            g.edge(*q).style('ink')
        ptr.move(brk[i].cx)
        comps.set(style='soft')
        ans[i].text(cnt)
        ans[i].style('warm')
        brk[i].style('on')
        s.step(say[i][0])
        g.edge(*e).path.set(dash='none')
        g.edge(*e).style('ok')
        ans[i].style('ok')
        show(groups)
        comps.set(after, style='warm' if ok else 'soft')
        brk[i].style('pale')
        cnt, prev = after, [e]
        if i == 0:
            for c in ans:
                c.style('okfill')
        s.step(say[i][1])
    return s
