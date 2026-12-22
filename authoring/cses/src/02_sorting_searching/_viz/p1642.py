from bisect import bisect_left
from viz import *

A, X = [3, 2, 5, 8, 1, 3, 2, 3], 15         # 範例
N = len(A)
SUMS = sorted((A[p] + A[q], q, p) for q in range(N) for p in range(q))   # (兩數和, q, p)，與程式的排序相同


def _queries():
    """依程式的順序枚舉 i、j，回傳每次查詢的 (i, j, need, 停在哪一組, 是否成功)。"""
    out = []
    for i in range(N):
        for j in range(i + 1, N):
            need = X - A[i] - A[j]
            t = bisect_left(SUMS, (need, -1, -1))
            hit = SUMS[t][1:] if t < len(SUMS) and SUMS[t][0] == need else None
            ok = hit is not None and hit[0] < i
            out.append((i, j, need, hit, ok))
            if ok:
                return out


def _group(v):
    return [(q, p) for w, q, p in SUMS if w == v]


def split():
    i, j, need, (q, p), ok = _queries()[-1]
    assert ok and A[p] + A[q] + A[i] + A[j] == X and A[p] + A[q] == need
    s = Scene('四個位置 0、1、3、6 拆成前後兩半：後兩個數 8 與 2 決定前兩個數的和必須是 15 減 8 減 2，也就是 5')
    a = s.arr(60, 56, A, size=54, gap=10, first=0, fs=22)
    for k, name, st, color in ((p, 'p', 'teal', C.T), (q, 'q', 'teal', C.T), (i, 'i', 'soft', C.V), (j, 'j', 'soft', C.V)):
        a[k].style(st)
        a.pointer(k, name, up=False, color=color, fs=18, dy=2)
    x0, y, h, U = 60, 214, 46, 33
    at = 0
    for k, st in ((p, 'teal'), (q, 'teal'), (i, 'soft'), (j, 'soft')):
        s.cell(x0 + at * U, y, A[k] * U, h, A[k], st, fs=21, rx=4)
        at += A[k]
    s.line(x0, y - 10, x0, y + h + 10, stroke=C.INK3, sw=2.2)
    xt = x0 + X * U
    s.line(xt, y - 14, xt, y + h + 14, stroke=C.O, sw=2.4, dash='7 5')
    s.mono(xt + 12, y + h / 2, f'x = {X}', fs=17, fill=C.O, fw=700, anchor='start')
    m = x0 + need * U
    s.brace(x0 + 2, m - 3, y - 6, '前兩個數的和', down=False, fs=15, color=C.T, fw=600)
    s.brace(m + 3, xt - 3, y - 6, '後兩個數，先枚舉', down=False, fs=15, color=C.V, fw=600)
    s.brace(x0 + 2, m - 3, y + h + 8, color=C.O, sw=2)
    s.mono(x0, y + h + 36, f'need = {X} - {A[i]} - {A[j]} = {need}', fs=17, fill=C.O, fw=700, anchor='start')
    return s


def first():
    s = Scene('i 等於 3 時的兩次查詢：和為 6 的第一組 q 等於 4，不在 i 的左邊，其餘的 q 更靠右；和為 5 的第一組 q 等於 1，在 i 的左邊，可以直接採用')
    cw, ch = 32, 28
    for k, (need, i, j) in enumerate(((6, 3, 4), (5, 3, 6))):
        assert X - A[i] - A[j] == need
        rows = _group(need)
        assert [q for q, _ in rows] == sorted(q for q, _ in rows)
        ok = rows[0][0] < i
        x0, y0 = 64 + k * 360, 92
        s.label(x0 + 4 * cw, 12, f'和為 {need}：第一組{"符合" if ok else "不符合"}', fs=17, fw=700, fill=C.G if ok else C.R)
        s.label(x0 + 4 * cw, 36, '不必再看其他組' if ok else '下面的 q 更靠右，也都不符合', fs=14, fill=C.INK3)
        hh = len(rows) * ch
        s.rect(x0, y0, i * cw, hh, fill=C.GL, stroke='none', sw=0)
        for c in range(N + 1):
            s.line(x0 + c * cw, y0, x0 + c * cw, y0 + hh, stroke=C.LINE, sw=1)
        for r in range(len(rows) + 1):
            s.line(x0, y0 + r * ch, x0 + N * cw, y0 + r * ch, stroke=C.LINE, sw=1)
        for c in range(N):
            hot = c in (i, j)
            s.mono(x0 + c * cw + cw / 2, y0 - 12, c, fs=14, fill=C.V if hot else C.MUTED, fw=700 if hot else 500)
            if hot:
                s.mono(x0 + c * cw + cw / 2, y0 - 29, 'i' if c == i else 'j', fs=15, fill=C.V, fw=700)
        s.line(x0 + i * cw, y0 - 4, x0 + i * cw, y0 + hh + 6, stroke=C.V, sw=2.6)
        for r, (q, p) in enumerate(rows):
            y = y0 + r * ch
            top = r == 0
            s.mono(x0 - 10, y + ch / 2, f'{{{q},{p}}}', fs=14, anchor='end', fw=700 if top else 500, fill=C.INK if top else C.MUTED)
            s.cell(x0 + p * cw + 2, y + 2, cw - 4, ch - 4, 'p', 'teal' if top else 'plain', fs=15, rx=5)
            s.cell(x0 + q * cw + 2, y + 2, cw - 4, ch - 4, 'q', ('okfill' if ok else 'badfill') if top else 'black', fs=15, rx=5)
        s.label(x0 + i * cw / 2, y0 + hh + 16, 'i 的左邊', fs=13, fill=C.G, fw=600)
    return s


def run():
    qs = _queries()
    s = Scene('範例 3 2 5 8 1 3 2 3 湊出 15：先把兩數和依大小分列排好，再枚舉 i 與 j，每次只看 need 那一列最左邊的一組，最後找到位置 0、1、3、6')
    a = s.arr(30, 46, A, size=48, gap=9, first=0, fs=21)
    lo, hi = 2, max(v for v, _, _ in SUMS)
    y0, dy, cw = 216, 27, 62
    s.label(30, y0 - 15, '和', fs=14, fill=C.MUTED, fw=600, anchor='start')
    s.label(88, y0 - 15, '格子裡是 {q, p}，越右邊 q 越大', fs=14, fill=C.MUTED, anchor='start')
    head = {v: s.cell(20, y0 + (v - lo) * dy, 40, 23, v, 'black', fs=15, rx=4) for v in range(lo, hi + 1)}
    box = {}
    for v in range(lo, hi + 1):
        for k, (q, p) in enumerate(_group(v)):
            box[q, p] = s.cell(72 + k * (cw + 6), y0 + (v - lo) * dy, cw, 23, f'{{{q},{p}}}', 'plain', fs=15, rx=4).hide()
    pi = a.pointer(0, 'i', up=False, fs=17, dy=1).hide()
    pj = a.pointer(1, 'j', up=False, fs=17, dy=1).hide()
    pp = a.pointer(0, 'p', color=C.T, fs=17).hide()
    pq = a.pointer(1, 'q', color=C.T, fs=17).hide()
    f = s.mono(30, y0 - 46, '', fs=18, fill=C.O, fw=700, anchor='start')
    s.step(f'範例的 8 個數，下方是從 0 開始的位置。要找四個位置 p < q < i < j，讓四個數相加等於 {X}。先處理前兩個位置 p 與 q。')
    pp.show()
    pq.show()
    for q in range(1, N):
        for k in range(N):
            a[k].style('teal' if k <= q else 'idle')
        a.point(pq, q)
        s.phase(140)
        for p in range(q):
            box[q, p].show().style('teal')
        s.phase(260)
        for p in range(q):
            box[q, p].style('plain')
    pp.hide()
    pq.hide()
    a.style(0, N - 1, 'idle')
    s.step(f'列出全部 {len(SUMS)} 組兩數和並排序，和相同的在同一列。同一列最左邊的一組 q 最小，越往右 q 越大。')
    skip = [q for q in qs if q[0] < 2]
    assert not any(q[4] for q in skip)
    a.style(0, 1, 'teal')
    a.point(pi, 2).show()
    a[2].style('soft')
    s.step(f'接著枚舉後兩個位置 i 與 j。p 與 q 都要在 i 的左邊，所以 i 至少是 2。i = 0 與 i = 1 的 {len(skip)} 次查詢都失敗，從 i = 2 看起。')
    for i, j, need, hit, ok in qs[len(skip):]:
        a.style(0, N - 1, 'idle')
        for v in head:
            head[v].style('black')
        for c in box.values():
            c.style('plain')
        pp.hide()
        pq.hide()
        a.point(pi, i)
        a.point(pj, j).show()
        a[i].style('soft')
        a[j].style('soft')
        f.set(f'need = {X} - {A[i]} - {A[j]} = {need}')
        s.phase(520)
        head[need].style('warmfill')
        s.phase(420)
        cap = f'i = {i}、j = {j}：`need` = {need}。'
        if hit is None:
            assert not _group(need)
            s.step(cap + f'和為 {need} 的那一列是空的，沒有兩個數相加等於 {need}，查詢失敗。')
            continue
        q, p = hit
        rest = _group(need)[1:]
        assert all(o[0] >= q for o in rest)
        for o in _group(need):
            box[o].style('dim' if o != hit else 'okfill' if ok else 'badfill')
        a.point(pp, p).show()
        a.point(pq, q).show()
        a[p].style('teal')
        a[q].style('ok' if ok else 'bad')
        cap += f'`lower_bound` 停在最左邊的 {{{q}, {p}}}，'
        if ok:
            a[p].style('ok')
            s.step(cap + f'q = {q} 在 i 的左邊，查詢成功，得到四個位置 {p}、{q}、{i}、{j}。')
            break
        why = f'q = {q} 就是 i，同一個數會用兩次' if q == i else f'q = {q} 就是 j，同一個數會用兩次' if q == j else f'q = {q} 在 i 的右邊'
        s.step(cap + why + '，不符合。' + ('右邊的 q 更大，不必再看。' if rest else ''))
    pos = [p + 1, q + 1, i + 1, j + 1]
    vals = [A[p], A[q], A[i], A[j]]
    assert pos == [1, 2, 4, 7] and sum(vals) == X and sum(A[k - 1] for k in (2, 4, 6, 7)) == X
    a[i].style('ok')
    a[j].style('ok')
    head[need].style('ok')
    f.set(' + '.join(map(str, vals)) + f' = {X}', fill=C.G)
    s.label(300, y0 - 46, '輸出 ' + ' '.join(map(str, pos)), fs=18, fill=C.G, fw=700, anchor='start')
    s.step(f'位置各加 1，輸出 1 2 4 7，四個數是 3 + 2 + 8 + 2 = 15。範例輸出的 2 4 6 7 是另一組答案，兩者都正確。')
    return s
