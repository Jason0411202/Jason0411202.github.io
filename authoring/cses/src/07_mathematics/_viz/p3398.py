from collections import Counter

from viz import *

P = [0, 5, 3, 2, 6, 4, 1, 8, 7]     # 範例的排列，索引從 1 開始
N = len(P) - 1
ROUNDS = [[6, 3, 2, 5, 1, 4, 8, 7], [4, 2, 3, 1, 6, 5, 7, 8], [5, 3, 2, 6, 4, 1, 8, 7], [1, 2, 3, 4, 5, 6, 7, 8]]  # 題目敘述列出的狀態
LENS = [4, 6, 9]                    # 自訂的環長


def _cycles():
    seen, out = set(), []
    for i in range(1, N + 1):
        c = []
        while i not in seen:
            seen.add(i)
            c.append(i)
            i = P[i]
        if c:
            out.append(c)
    return out


def _factor(x):
    out, q = Counter(), 2
    while x > 1:
        while x % q == 0:
            out[q] += 1
            x //= q
        q += 1
    return out


def run():
    s = Scene('範例的 8 個位置連成長度 4、2、2 的三個環，每一回合所有元素沿著箭頭走一格：第 2 回合長度 2 的環回到原位，第 4 回合全部回到原位')
    cyc = _cycles()
    assert cyc == [[1, 5, 4, 6], [2, 3], [7, 8]]
    pos = {1: (70, 56), 5: (214, 56), 4: (214, 186), 6: (70, 186), 2: (336, 121), 3: (456, 121), 7: (560, 121), 8: (680, 121)}
    g = s.graph(pos, [(i, P[i]) for i in range(1, N + 1)], directed=True, r=27, names={v: '' for v in pos}, style='ghost', edge='ink')
    for e in g.edges.values():
        e.hide()
    for v, (x, y) in pos.items():
        s.label(x, y + (41 if v in (4, 6) else -41), f'位置 {v}', fs=14, fill=C.MUTED)
    names = [s.label(x, y, f'環長 {len(c)}', fs=16, fw=700, fill=C.INK3).hide()
             for c, (x, y) in zip(cyc, ((142, 121), (396, 186), (620, 186)))]
    tok = {i: s.cell(pos[i][0] - 18, pos[i][1] - 18, 36, 36, i, 'ok', 18, 18) for i in range(1, N + 1)}
    X = 128
    a = s.arr(X, 268, list(range(1, N + 1)), size=48, gap=9, style='ok', fs=20)
    s.label(X - 16, 292, '陣列', fs=15, anchor='end', fw=600)
    s.label(X - 16, 328, '位置', fs=13, anchor='end', fill=C.MUTED)
    now = s.pill(642, 292, '第 0 回合', 'pale', fs=15, w=104, h=32)
    s.step('圓圈是位置，裡面的數字是目前放在這個位置的元素。一開始元素 i 就在位置 i，下方的陣列是排序好的。綠色代表元素在自己原本的位置。')
    for e in g.edges.values():
        e.show()
    for c in names:
        c.show()
    s.step('從每個位置 i 畫一個箭頭到位置 p_i，例如 1 → 5、5 → 4。8 個位置連成三個環，長度分別是 4、2、2。每一回合，所有元素同時沿著箭頭走一格。')
    where = {i: i for i in range(1, N + 1)}     # 元素 i 目前的位置
    caps = ['每個元素都沿著箭頭離開原本的位置，全部變成橙色。',
            '長度 2 的兩個環走滿一圈，2、3、7、8 回到原本的位置。長度 4 的環只走了半圈，還沒回來。',
            '長度 2 的環又離開原本的位置。長度 4 的環還差一格才走滿一圈。',
            '長度 4 的環走滿一圈，長度 2 的環走滿兩圈。所有元素第一次同時回到原本的位置，答案是 4，與範例的輸出相同。']
    for k in range(1, 5):
        now.text(f'第 {k} 回合')
        for i, v in where.items():
            x, y = g.edge(v, P[v]).at(0.5)
            tok[i].move(x - 18, y - 18).style('soft')
        s.phase(420)
        for i in where:
            where[i] = P[where[i]]
            x, y = pos[where[i]]
            tok[i].move(x - 18, y - 18)
        s.phase(420)
        arr = [0] * N
        for i, v in where.items():
            arr[v - 1] = i
        assert arr == ROUNDS[k - 1]
        last = k == 4
        for i, v in where.items():
            st = ('okfill' if last else 'ok') if i == v else 'warm'
            tok[i].style(st)
            a[v].text(i).style(st)
        for c in cyc:
            assert all(where[i] == i for i in c) == (k % len(c) == 0)
        if last:
            now.style('okfill')
        s.step(f'第 {k} 回合：{caps[k - 1]}')
    return s


def align():
    M = math.lcm(*LENS)
    assert M == 36
    s = Scene('長度 4、6、9 的三個環各自回到原位的回合數：4 的倍數、6 的倍數、9 的倍數，第一個共同的倍數是第 36 回合')
    x0, U, y0, gap = 86, 16, 40, 46
    X = lambda t: x0 + t * U
    s.rect(X(M) - 21, y0 - 22, 42, gap * 2 + 44, fill=C.GL, stroke=C.G, sw=2.2, rx=10)
    for i, L in enumerate(LENS):
        y = y0 + i * gap
        s.label(x0 - 18, y, f'環長 {L}', fs=16, anchor='end', fw=600)
        s.line(x0, y, X(M), y, stroke=C.LINE2, sw=1.8)
        for t in range(M + 1):
            s.line(X(t), y - 4, X(t), y + 4, stroke=C.LINE2, sw=1.2)
        for t in range(L, M + 1, L):
            s.cell(X(t) - 14, y - 14, 28, 28, t, 'okfill' if t == M else 'soft', 14, 14)
    s.label(X(M) + 21, y0 - 36, '三個環同時回到原位', fs=14, fill=C.G, fw=600, anchor='end')
    s.label(x0, y0 - 36, '圓點：這個環的元素回到原位的回合', fs=14, fill=C.V, anchor='start')
    for t in range(1, M):
        assert any(t % L for L in LENS)
    return s


def factor():
    s = Scene('環長 4、2、2 只含質數 2，最多出現兩次，最小公倍數是 4；環長 4、6、9 中質數 2 與質數 3 各最多出現兩次，最小公倍數是 36')
    w, gap, row = 34, 5, 46
    for lens, title, x, cols in (([len(c) for c in _cycles()], '範例的環長', 78, {2: 0}), (LENS, '自訂的環長', 370, {2: 0, 3: 122})):
        fs_ = [_factor(L) for L in lens]
        top = {q: max(f[q] for f in fs_) for q in cols}
        s.label(x - 14, 4, title, fs=16, anchor='start', fw=700)
        for q, dx in cols.items():
            s.label(x + 62 + dx + w + gap / 2, 34, f'質數 {q}', fs=14, fill=C.MUTED)
        for i, (L, f) in enumerate(zip(lens, fs_)):
            y = 52 + i * row
            s.mono(x + 26, y + w / 2, L, fs=20, anchor='end', fw=700)
            s.mono(x + 42, y + w / 2, '=', fs=18, fill=C.MUTED)
            for q, dx in cols.items():
                best = f[q] == top[q]
                for k in range(f[q]):
                    s.cell(x + 62 + dx + k * (w + gap), y, w, w, q, 'ok' if best else 'idle', fs=18)
                if not f[q]:
                    s.mono(x + 62 + dx + w + gap / 2, y + w / 2, '−', fs=18, fill=C.FAINT)
        y = 52 + len(lens) * row + 12
        right = x + 62 + max(cols.values()) + 2 * w + gap
        s.line(x - 14, y - 8, right + 4, y - 8, stroke=C.LINE2, sw=1.6)
        s.label(x + 44, y + w / 2, '取最多', fs=15, anchor='end', fw=600, fill=C.G)
        ans = 1
        for q, dx in cols.items():
            for k in range(top[q]):
                s.cell(x + 62 + dx + k * (w + gap), y, w, w, q, 'okfill', fs=18)
                ans *= q
        assert ans == math.lcm(*lens)
        s.mono(x - 14, y + 62, ' × '.join(str(q) for q in cols for _ in range(top[q])) + f' = {ans}', fs=18, anchor='start', fw=700, fill=C.G)
    s.line(318, 0, 318, 262, stroke=C.LINE, dash='4 5')
    return s
