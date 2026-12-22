from itertools import combinations

from viz import *

G = ['AACA', 'BABC', 'ABDA', 'AACA']
N = len(G)
OUT = 'AAABACA'


def _solve(drop=()):
    """逐條斜線處理，回傳每條斜線的 (候選格子, 最小字母, 最佳格子)。drop 是要故意捨棄的最佳格子，用來做錯誤的示範。"""
    best = [(0, 0)]
    out = [(best, G[0][0], best)]
    for d in range(1, 2 * N - 1):
        cand = sorted({(r + dr, c + dc) for r, c in best for dr, dc in ((0, 1), (1, 0)) if r + dr < N and c + dc < N})
        low = min(G[r][c] for r, c in cand)
        best = [p for p in cand if G[p[0]][p[1]] == low and p not in drop]
        assert all(r + c == d for r, c in cand)
        out.append((cand, low, best))
    return out


def _paths():
    for downs in combinations(range(2 * N - 2), N - 1):
        r = c = 0
        p = [(0, 0)]
        for k in range(2 * N - 2):
            r, c = (r + 1, c) if k in downs else (r, c + 1)
            p.append((r, c))
        yield p


def _word(p):
    return ''.join(G[r][c] for r, c in p)


STEPS = _solve()
ANS = ''.join(low for _, low, _ in STEPS)
assert ANS == OUT == min(map(_word, _paths()))
BEST_PATH = [p for p in _paths() if _word(p) == ANS]
assert len(BEST_PATH) == 1


def _board(s, x, y, size=50, gap=18, fs=22, style='plain', heads=True):
    t = s.table(x, y, [list(row) for row in G], w=size, h=size, gap=gap, first=(0, 0), fs=fs, headfs=15, style=style, rx=8,
                rows=list(range(N)) if heads else None, cols=list(range(N)) if heads else None)
    return t


def _diag(d):
    return [(r, d - r) for r in range(N) if 0 <= d - r < N]


def _band(s, t, d, color=C.PAPER2, sw=74):
    """斜線的底色：沿著 r + c = d 的格子畫一條粗線。"""
    a, b = _diag(d)[0], _diag(d)[-1]
    return s.line(t[a].cx + 0.1, t[a].cy, t[b].cx, t[b].cy, stroke=color, sw=sw, cap='round')


def _slots(s, x, y, word, size=40, gap=6, style='plain', index=True):
    out = [s.cell(x + k * (size + gap), y, size, size, ch, style, 20, 6) for k, ch in enumerate(word)]
    if index:
        for k, c in enumerate(out):
            s.label(c.cx, y + size + 14, k, fs=14, fill=C.MUTED, mono=True)
    return out


def diag():
    """每走一步恰好前進到下一條斜線，所以第 d 個字元一定來自第 d 條斜線。"""
    path = [(0, 0), (0, 1), (1, 1), (1, 2), (2, 2), (3, 2), (3, 3)]
    assert path in list(_paths()) and all(r + c == d for d, (r, c) in enumerate(path))
    s = Scene('方格的每一格標出列與行相加的數字，相同數字的格子排成一條斜線；一條由左上走到右下的路徑依序經過第 0 到第 6 條斜線，各取一個字母組成字串')
    under = s.g(0, 0)
    t = _board(s, 0, 24)
    s.label(t.x - 10, t.y - 14, '列 \\ 行', fs=13, fill=C.MUTED, anchor='end')
    for d in range(2 * N - 1):
        _band(under, t, d, C.PAPER3 if d % 2 else C.PAPER2, sw=(t.w + t.gap) / 2 ** 0.5)
    for r in range(N):
        for c in range(N):
            s.mono(t[r, c].x + 9, t[r, c].y + 9, r + c, fs=13, fill=C.MUTED)
    for p, q in zip(path, path[1:]):
        t.arrow(p, q, inset=0.54, sw=2.4)
    for p in path:
        t[p].style('soft')
    x = t.right + 62
    s.label(x, t.y + 16, '每一格左上角的數字是 r + c', fs=15, anchor='start')
    s.label(x, t.y + 42, '數字相同的格子在同一條斜線上', fs=15, anchor='start')
    y = t.y + 118
    s.label(x, y - 20, '紫色路徑得到的字串', fs=15, anchor='start', fw=600)
    _slots(s, x, y, _word(path), style='soft')
    s.label(x + 3 * 46 + 20, y + 40 + 38, '第 d 個字元來自第 d 條斜線', fs=15, fill=C.MUTED)
    return s


def cut():
    """第一個不同的位置已經決定大小，後面接上什麼都不會改變。"""
    s = Scene('比較兩個字串：走到第 0 列第 1 行得到 AA，走到第 1 列第 0 行得到 AB。第 1 個字元 A 小於 B，後面的字元不論是什麼都不會改變大小')
    a, b = G[0][0] + G[0][1], G[0][0] + G[1][0]
    assert a < b and a[0] == b[0]
    x, size, gap = 128, 42, 6
    rows = [(0, (0, 1), a), (62, (1, 0), b)]
    lines = []
    for y, p, w in rows:
        s.label(x - 16, y + size / 2, f'經過 ({p[0]}, {p[1]})', fs=16, anchor='end')
        lines.append([s.cell(x + k * (size + gap), y, size, size, w[k] if k < len(w) else '?', 'plain' if k < len(w) else 'dim', 20, 6) for k in range(2 * N - 1)])
    lines[0][1].style('ok')
    lines[1][1].style('bad')
    for k, c in enumerate(lines[0]):
        s.mono(c.cx, -14, k, fs=14, fill=C.MUTED)
    s.label(x - 16, -14, '第幾個字元', fs=14, fill=C.MUTED, anchor='end')
    s.label(lines[0][1].cx, 62 + size + 18, 'A < B', fs=16, fw=700)
    s.brace(lines[1][2].x, lines[1][6].x + size, 62 + size + 8, '接上什麼字母都不改變大小', fs=15, down=True)
    s.mark(lines[0][6].x + size + 24, size / 2, True, 10)
    s.mark(lines[1][6].x + size + 24, 62 + size / 2, False, 10)
    return s


def run():
    """範例：逐條斜線保留字母最小的候選格子。"""
    s = Scene('範例的方格：由左上角開始逐條斜線推進，第 1 到第 6 條斜線留下的字母依序是 A、A、B、A、C、A，其中第 3 條斜線的兩個 B 都保留，得到 AAABACA')
    under = s.g(0, 0)
    t = _board(s, 0, 24)
    s.label(t.x - 10, t.y - 14, '列 \\ 行', fs=13, fill=C.MUTED, anchor='end')
    band = _band(under, t, 0)
    x = t.right + 62
    title = s.label(x, t.y + 14, '第 0 條斜線', fs=17, anchor='start', fw=700)
    info = s.label(x, t.y + 42, '起點的字母是 A', fs=16, anchor='start')
    y = t.y + 104
    s.label(x, y - 20, '答案字串', fs=15, anchor='start', fw=600)
    slots = _slots(s, x, y, [''] * (2 * N - 1))
    s.legend(x, y + 96, [('okfill', '最佳格子'), ('ok', '前面斜線的最佳格子')], fs=14, gap=18)
    s.legend(x, y + 122, [('bad', '這一步淘汰'), ('dim', '不再考慮')], fs=14, gap=18)
    t[0, 0].style('okfill')
    slots[0].text(ANS[0]).style('okfill')
    s.step('每格一個字母，右邊要由第 0 位開始逐位寫出答案。綠色是最佳格子，代表走到這一格能得到目前為止最小的字串，一開始只有左上角。')
    out = set()
    for d in range(1, 2 * N - 1):
        cand, low, best = STEPS[d]
        prev = STEPS[d - 1][2]
        slots[d - 1].style('ok')
        for p in prev:
            t[p].style('ok')
        for p in _diag(d):
            t[p].style('soft' if p in cand else 'dim')
        a, b = _diag(d)[0], _diag(d)[-1]
        band.set(x1=t[a].cx + 0.1, y1=t[a].cy, x2=t[b].cx, y2=t[b].cy)
        ar = [t.arrow(p, q, inset=0.54, sw=2.4) for p in prev for q in cand if abs(p[0] - q[0]) + abs(p[1] - q[1]) == 1]
        title.set(text=f'第 {d} 條斜線')
        letters = '、'.join(G[r][c] for r, c in cand)
        info.set(text=f'候選字母：{letters}')
        slots[d].style('on').text('?')
        s.phase(1100)
        for p in cand:
            t[p].style('okfill' if p in best else 'bad')
        info.set(text=f'候選字母：{letters}，最小是 {low}' if len(cand) > 1 else f'候選字母只有 {low}')
        slots[d].text(low).style('okfill')
        s.step(CAPS[d])
        for q in ar:
            q.hide()
        for p in cand:
            if p not in best:
                t[p].style('dim')
                out.add(p)
    band.hide()
    for r in range(N):
        for c in range(N):
            t[r, c].style('okfill' if (r, c) in BEST_PATH[0] else 'dim')
    for p, q in zip(BEST_PATH[0], BEST_PATH[0][1:]):
        t.arrow(p, q, stroke=C.G, inset=0.54, sw=3)
    title.set(text='走到右下角')
    info.set(text=f'答案是 {ANS}')
    slots[-1].style('ok')
    for c in slots:
        c.style('okfill')
    s.step(f'第 6 條斜線只有右下角一格，處理完就結束，答案是 {ANS}。綠色箭頭是能得到這個字串的路徑。')
    return s


CAPS = {
    1: '左上角往右是 A，往下是 B。答案的第 1 個字元要盡量小，留下 A，淘汰 B。',
    2: '從 (0, 1) 能走到 C 與 A，留下 A。灰色的 (2, 0) 也是 A，但只能從已淘汰的 (1, 0) 走到，不是候選格子。',
    3: '從 (1, 1) 往右與往下都是 B，兩格得到的字串相同，都是最佳格子，兩格都保留。',
    4: '從兩個最佳格子出發，候選字母是 C、D、A。最小的 A 在 (3, 1)，只有從 (2, 1) 往下才走得到。',
    5: '(3, 1) 已經在最下面一列，只能往右走到 C。(2, 3) 雖然是 A，卻只能從已淘汰的格子走到，不是候選格子。',
    6: '從 (3, 2) 往右走到右下角，接上最後一個字母 A。',
}
assert STEPS[2][0] == [(0, 2), (1, 1)] and G[2][0] == 'A'
assert STEPS[3][2] == [(1, 2), (2, 1)] and STEPS[4][2] == [(3, 1)] and STEPS[5][0] == [(3, 2)] and G[2][3] == 'A'


def tie():
    """範例第 3 條斜線的兩個 B 只留一個，會錯過後面的 A。"""
    s = Scene('左圖只保留第 1 列第 2 行的 B，第 4 條斜線只能接上 C，得到 AAABCAA；右圖兩個 B 都保留，可以從第 2 列第 1 行往下接到 A，得到 AAABACA')
    for k, (name, drop, ok) in enumerate((('只保留 (1, 2)', ((2, 1),), False), ('兩個 B 都保留', (), True))):
        steps = _solve(drop)
        word = ''.join(low for _, low, _ in steps)
        g = s.g(k * 352, 0)
        t = _board(g, 0, 30, size=44, gap=16, fs=20)
        mid = (t.x + t.right) / 2
        g.label(mid, 6, name, fs=17, fw=700, fill=C.G if ok else C.R)
        for r in range(N):
            for c in range(N):
                t[r, c].style('dim' if r + c < 5 else 'plain')
        for d in range(4):
            for p in steps[d][2]:
                t[p].style('ok')
        cand, low, best = steps[4]
        for p in steps[3][2]:
            for q in cand:
                if abs(p[0] - q[0]) + abs(p[1] - q[1]) == 1:
                    t.arrow(p, q, inset=0.54, sw=2.4)
        for p in cand:
            t[p].style('soft')
        for p in best:
            t[p].style('okfill' if ok else 'badfill')
        if drop:
            m = t[drop[0]]
            g.mark(m.x + m.w - 2, m.y + 2, False, 9)
        size, gap = 33, 5
        x0 = mid - (7 * size + 6 * gap) / 2
        y = t.bottom + 46
        g.label(mid, y - 20, '得到的字串', fs=15, fill=C.MUTED)
        for i, ch in enumerate(word):
            g.cell(x0 + i * (size + gap), y, size, size, ch, ('okfill' if ok else 'badfill') if i == 4 else 'plain', 18, 5)
        assert (word == ANS) == ok and word[:4] == ANS[:4] and word[4] != ANS[4] or ok
    return s


def best():
    """程式中的 best 與 letter：以列編號對應斜線上的格子。"""
    d = 4
    prev = STEPS[d - 1][2]
    s = Scene('以第 4 條斜線示範一維陣列 best 與 letter：best 的 0 1 1 0 記錄第 3 條斜線的最佳格子，第 r 列的上方格子查 best[r-1]、左方格子查 best[r]，得到 letter 為 0 C D A，最後 best 更新成 0 0 0 1')
    under = s.g(0, 0)
    t = _board(s, 0, 24, size=48, gap=18)
    s.label(t.x - 10, t.y - 14, '列 \\ 行', fs=13, fill=C.MUTED, anchor='end')
    band = _band(under, t, d - 1, sw=70)
    for r in range(N):
        for c in range(N):
            t[r, c].style('dim' if r + c < d - 1 else 'plain')
    for p in _diag(d - 1):
        t[p].style('okfill' if p in prev else 'dim')
    out = s.cell(t.right + 18, t.y, 48, 48, '', 'ghost', 15, 8)
    out.r.set(dash='5 4')
    out.hide()
    out_t = s.label(out.cx, t.y - 14, '方格外', fs=13, fill=C.MUTED, op=0)
    flag = [int((r, d - 1 - r) in prev) for r in range(N)]
    xb, xl = out.x + 48 + 44, out.x + 48 + 44 + 48 + 74
    nb = s.mono(xb + 24, t.y - 30, 'best', fs=17, fw=700)
    sb = s.label(xb + 24, t.y - 11, f'第 {d - 1} 條斜線', fs=13, fill=C.MUTED)
    B_ = [s.cell(xb, t[r, 0].y, 48, 48, flag[r], 'ok' if flag[r] else 'plain', 20, 8) for r in range(N)]
    nl = s.mono(xl + 24, t.y - 30, 'letter', fs=17, fw=700, op=0)
    sl = s.label(xl + 24, t.y - 11, f'第 {d} 條斜線', fs=13, fill=C.MUTED, op=0)
    L_ = [s.cell(xl, t[r, 0].y, 48, 48, 0, 'plain', 20, 8).hide() for r in range(N)]
    s.step('綠色是第 3 條斜線的最佳格子。每一列最多只有一格在這條斜線上，因此用一維陣列 best 記錄：最佳格子在第 1、2 列，best[1] 與 best[2] 是 1。')
    a, b = _diag(d)[0], _diag(d)[-1]
    band.set(x1=t[a].cx, y1=t[a].cy, x2=t[b].cx, y2=t[b].cy)
    for p in _diag(d):
        t[p].style('soft')
    for p in prev:
        t[p].style('ok')
    out.show()
    out_t.show()
    nl.show()
    sl.show()
    for c in L_:
        c.show()
    lo, hi = max(0, d - N + 1), min(d, N - 1)
    assert [r for r, _ in _diag(d)] == list(range(lo, hi + 1)) == [1, 2, 3]
    s.step('接著處理第 4 條斜線的紫色格子，滿足 r + c = 4。第 0 列要對應第 4 行，已經在方格外，所以 r 從 1 開始，到 3 為止。letter 先全部填 0。')
    letter = [0] * N
    why = {1: '格子 (1, 3)：上方格子在第 0 列，best[0] 是 0；左方格子在第 1 列，best[1] 是 1。只要有一個是 1 就是候選格子，把 C 記到 letter[1]。',
           2: '格子 (2, 2)：上方格子在第 1 列，看 best[1]；左方格子在第 2 列，看 best[2]。兩個都是 1，把 D 記到 letter[2]。',
           3: '格子 (3, 1)：上方格子在第 2 列，best[2] 是 1；左方格子在第 3 列，best[3] 是 0。是候選格子，把 A 記到 letter[3]。'}
    for r in range(lo, hi + 1):
        c = d - r
        t[r, c].style('on')
        L_[r].style('on').text('?')
        src = [(p, q) for p, q in (((r - 1, c), r - 1), ((r, c - 1), r)) if p[0] >= 0 and p[1] >= 0]
        ar = [t.arrow(p, (r, c), inset=0.54, sw=2.4, stroke=C.G if flag[q] else C.LINE2) for p, q in src]
        ln = []
        for p, q in src:
            B_[q].style('okfill' if flag[q] else 'soft')
            ln.append(s.arrow(B_[q].x + 52, B_[q].cy, L_[r].x - 6, L_[r].cy, stroke=C.G if flag[q] else C.LINE2, sw=2.4))
        s.phase(900)
        assert any(flag[q] for _, q in src)
        letter[r] = G[r][c]
        L_[r].text(letter[r]).style('soft')
        s.step(why[r])
        for q in ar + ln:
            q.hide()
        t[r, c].style('soft')
        for _, q in src:
            B_[q].style('ok' if flag[q] else 'plain')
    low = min(x for x in letter if x)
    new = [int(x == low) for x in letter]
    assert low == STEPS[d][1] and [r for r in range(N) if new[r]] == [p[0] for p in STEPS[d][2]] and letter == [0, 'C', 'D', 'A']
    for r in range(N):
        L_[r].style('okfill' if new[r] else 'plain')
    ln = [s.arrow(L_[r].x - 6, L_[r].cy, B_[r].x + 52, B_[r].cy, stroke=C.G if new[r] else C.LINE2, sw=2.4) for r in range(N)]
    s.phase(900)
    sb.set(text=f'第 {d} 條斜線')
    for r in range(N):
        B_[r].text(new[r]).style('okfill' if new[r] else 'plain')
    for p in prev:
        t[p].style('dim')
    for p in _diag(d):
        t[p].style('okfill' if new[p[0]] else 'dim')
    s.step('整條斜線看完後，最小的字母是 A。letter[r] 等於 A 的列，best[r] 改成 1，其餘改成 0。不是候選格子的列是 0，不會等於任何字母。')
    return s
