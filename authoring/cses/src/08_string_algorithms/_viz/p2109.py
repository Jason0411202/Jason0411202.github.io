"""2109 Substring Order II：逐字決定答案，每一層把以 P 開頭的子字串切成幾段，用後綴的格數算出每一段的個數。"""
from viz import C, Scene, tw

TEXT, K = 'baabaa', 10
OUT = 'ab'


def _suffix_array(s):
    """AC 程式的倍增法：每一輪先排好第二關鍵字，再依第一關鍵字做穩定的計數排序。"""
    n = len(s)
    sa, rk, size = sorted(range(n), key=lambda p: s[p]), [0] * n, 1
    for a, b in zip(sa, sa[1:]):
        rk[b] = rk[a] + (s[a] < s[b])
    while rk[sa[-1]] < n - 1:
        order = list(range(n - size, n)) + [p - size for p in sa if p >= size]
        counter = [sum(v <= x for v in rk) for x in range(n)]
        for p in reversed(order):
            counter[rk[p]] -= 1
            sa[counter[rk[p]]] = p
        pair = [(rk[p], rk[p + size] if p + size < n else -1) for p in range(n)]
        tmp = [0] * n
        for a, b in zip(sa, sa[1:]):
            tmp[b] = tmp[a] + (pair[a] != pair[b])
        rk, size = tmp, size * 2
    assert sa == sorted(range(n), key=lambda p: s[p:])
    return sa, rk


def _search(s, k):
    """AC 程式逐字決定答案的過程。記錄 (種類, l, r, i, j, d, w, k)，k 是比較之前的值。"""
    n = len(s)
    sa, _ = _suffix_array(s)
    prefix = [0]
    for p in sa:
        prefix.append(prefix[-1] + n - p)
    l, r, d, log = 0, n - 1, 0, []
    while True:
        if d > 0:
            log.append(('self', l, r, l, r + 1, d, r - l + 1, k))
            if k <= r - l + 1:
                break
            k -= r - l + 1
        if n - sa[l] == d:
            l += 1
            log.append(('skip', l, r, l - 1, l, d, 0, k))
        i = l
        while True:
            c = s[sa[i] + d]
            j = next((q for q in range(i, r + 1) if s[sa[q] + d] > c), r + 1)      # upper_bound
            w = prefix[j] - prefix[i] - (j - i) * d
            assert w == sum(n - sa[q] - d for q in range(i, j))
            log.append(('part', l, r, i, j, d, w, k))
            if k <= w:
                l, r = i, j - 1
                break
            k -= w
            i = j
        d += 1
    return sa, log, s[sa[l]:sa[l] + d]


def split():
    """以 a 開頭的 12 個子字串由小到大排成一列，逐層切開。"""
    n = len(TEXT)
    subs = sorted(TEXT[a:b] for a in range(n) for b in range(a + 1, n + 1))
    head = [t for t in subs if t[0] == 'a']
    rest = len(subs) - len(head)
    assert (len(subs), len(head), rest) == (21, 12, 9) and subs[K - 1] == OUT and subs[:len(head)] == head
    s = Scene('baabaa 的 21 個子字串中有 12 個以 a 開頭，由小到大是 4 個 a、5 個以 aa 開頭的、3 個以 ab 開頭的。第 10 小落在以 ab 開頭的第 1 個，也就是 ab 本身')
    x, box = 92, []
    s.label(x - 14, 36, '第幾小', fs=13, fill=C.MUTED, anchor='end')
    s.label(x - 14, 68, '子字串', fs=13, fill=C.MUTED, anchor='end')
    for q, t in enumerate(head, 1):
        w = tw(t, 16) + 15
        hot = q == K
        s.mono(x + w / 2, 36, q, fs=14, fill=C.G if hot else C.MUTED, fw=700 if hot else 500)
        s.cell(x, 53, w, 30, t, 'okfill' if hot else 'plain', fs=16, rx=6)
        box.append((x, x + w))
        x += w + 5
    s.cell(x + 3, 53, 98, 30, f'以 b 開頭 …', 'dim', fs=14, rx=6)
    right = x + 101
    cx = sum(box[K - 1]) / 2

    def bar(a, b, y, text, style, note='', color=C.INK3):
        """第 a 到第 b 小的那一段。"""
        x1, x2 = box[a - 1][0], box[b - 1][1]
        s.cell(x1, y, x2 - x1, 32, text, style, fs=14, rx=6)
        if note:
            s.mono((x1 + x2) / 2, y + 45, note, fs=14, fill=color, fw=600)

    def count(pre):
        return sum(t.startswith(pre) for t in subs), sum(t == pre for t in subs)

    ys = (112, 180, 248)
    s.path(f'M{cx} 84 V{ys[2]}', stroke=C.G, sw=2, dash='5 5')
    a_all, a_self = count('a')
    aa, ab, ab_self = count('aa')[0], *count('ab')
    assert (a_all, a_self, aa, ab, ab_self) == (12, 4, 5, 3, 1) and a_self + aa + ab == a_all and subs[a_self + aa] == 'ab'
    for y, name in zip(ys, ('P 是空字串', 'P = a', 'P = ab')):
        s.label(box[0][0] - 14, y + 16, name, fs=14, fill=C.INK, anchor='end', fw=600)
    k = K
    bar(1, a_all, ys[0], f'以 a 開頭，{a_all} 個', 'on', f'{k} ≤ {a_all}', C.G)
    s.cell(x + 3, ys[0], 98, 32, f'以 b 開頭，{rest} 個', 'dim', fs=13, rx=6)
    bar(1, a_self, ys[1], f'a 本身，{a_self} 個', 'pale', f'{k} - {a_self} = {k - a_self}')
    k -= a_self
    bar(a_self + 1, a_self + aa, ys[1], f'以 aa 開頭，{aa} 個', 'pale', f'{k} - {aa} = {k - aa}')
    k -= aa
    bar(a_self + aa + 1, a_all, ys[1], f'以 ab 開頭，{ab} 個', 'on', f'{k} ≤ {ab}', C.G)
    bar(K, K, ys[2], str(ab_self), 'okfill', f'{k} ≤ {ab_self}', C.G)
    s.label(box[K - 1][0] - 10, ys[2] + 16, f'ab 本身，{ab_self} 個', fs=14, fill=C.G, anchor='end', fw=600)
    bar(K + 1, a_all, ys[2], '以 aba 開頭', 'dim')
    assert right < 720
    return s


def count():
    """一段後綴提供幾個子字串：兩條虛線之間的格數，扣掉每列的前 d 格。"""
    sa, log, _ = _search(TEXT, K)
    n = len(TEXT)
    i, j, d, w = next(e[3:7] for e in log if e[0] == 'part' and e[5] == 1)
    prefix = [sum(n - p for p in sa[:q]) for q in range(n + 1)]
    assert (i, j, d, w) == (1, 3, 1, 5) and w == prefix[j] - prefix[i] - (j - i) * d
    s = Scene('P = a、d = 1 時，名次 1 與 2 的後綴共有 8 - 1 = 7 格，每列的第 1 格是 P 本身，扣掉 2 × 1 = 2 格，剩下 5 格是以 aa 開頭的子字串')
    size, gap = 32, 5
    f = s.strings(108, 58, [TEXT[p:] for p in sa[:j + 1]], size=size, gap=gap, gapy=22, tags=sa[:j + 1], rank=True, heads=('名次', '起點', '後綴'), fs=17, tagw=42)
    lx = f.right + 32
    s.label(lx, 42, '長度', fs=13, fill=C.MUTED)
    for q in range(j + 1):
        inside = i <= q < j
        f.style(q, 0, n, 'dim')
        if inside:
            f.style(q, 0, d - 1, 'warm')
            f.style(q, d, n, 'on')
        s.mono(lx, f.cy(q), n - sa[q], fs=17, fw=600, fill=C.INK if inside else C.MUTED)
    ys = [f.cy(b) - f.h / 2 for b in (i, j)]
    tx = lx + 40
    for b, y in zip((i, j), ys):
        s.line(f.x - 84, y, tx - 12, y, stroke=C.INK3, sw=1.8, dash='7 5')
        s.mono(tx, y, f'prefix[{b}] = {prefix[b]}', fs=16, anchor='start', fw=600)
    mid = sum(ys) / 2
    both = prefix[j] - prefix[i]
    for dy, text, color in ((-23, f'兩條虛線之間：{prefix[j]} - {prefix[i]} = {both} 格', C.INK), (0, f'橙色，P 本身：{j - i} × {d} = {(j - i) * d} 格', C.O),
                            (23, f'紫色，以 aa 開頭：{both} - {(j - i) * d} = {w} 格', C.V)):
        s.label(tx + 18, mid + dy, text, fs=15, anchor='start', fill=color, fw=600)
    return s


def run():
    """範例：在排好序的後綴上縮小範圍。"""
    sa, log, ans = _search(TEXT, K)
    n = len(TEXT)
    assert ans == OUT and sa == [5, 4, 1, 2, 3, 0]
    s = Scene('範例 baabaa、k = 10：以 a 開頭的 12 格包含答案；扣掉 a 本身 4 格，k = 6；排除長度 1 的後綴；扣掉以 aa 開頭的 5 格，k = 1；以 ab 開頭的 3 格包含答案；ab 本身 1 格，答案是 ab')
    size, gap = 34, 5
    d0 = size + gap
    f = s.strings(140, 58, [TEXT[p:] for p in range(n)], size=size, gap=gap, gapy=9, tags=range(n), rank=True, heads=('名次', '起點', '後綴'), order=sa, fs=17, tagw=42)
    ptr = {name: s.mono(0, f.cy(r), name, fs=17, fw=700, fill=C.V) for name, r in (('l', 0), ('r', n - 1))}
    for v, x in zip(ptr.values(), (36, 36)):
        v.set(x=x)
    frame = s.rect(f.x - 4, 0, 10, 10, fill='none', stroke=C.O, sw=2.6, rx=8, op=0)
    vx = 424
    box = {name: s.var(vx + 92 * q, 26, name, v, w=50, h=32, namew=24) for q, (name, v) in enumerate((('P', '空'), ('d', 0), ('k', K)))}
    ty = 92
    for x, name in ((vx + 4, '計數的對象'), (vx + 148, '格數'), (vx + 232, 'k')):
        s.label(x, ty, name, fs=13, fill=C.MUTED, anchor='start' if x == vx + 4 else 'middle', mono=name == 'k')
    rows = []

    def record(name, w, text, ok):
        """右側新增一列記錄。"""
        for a, b, c in rows:
            for v in (a, b, c):
                v.set(fill=C.MUTED)
        y = ty + 28 + 34 * len(rows)
        rows.append((s.label(vx + 4, y, name, fs=15, anchor='start', fw=600, fill=C.INK),
                     s.mono(vx + 148, y, w, fs=16, fw=600, fill=C.V),
                     s.mono(vx + 232, y, text, fs=16, fw=600, fill=C.G if ok else C.V)))

    def bound(l, r):
        ptr['l'].set(y=f.cy(l), x=36 if l != r else 28)
        ptr['r'].set(y=f.cy(r), x=36 if l != r else 44)

    def prefix(l, r, d):
        """橙框：範圍內各列的前 d 格，也就是 P。"""
        frame.set(y=f.cy(l) - size / 2 - 4, width=d * d0 - gap / 2 + 3, height=(r - l) * f.h + size + 8).show()

    for v in box.values():
        v.set(style='soft')
    s.step(f'範例的 {n} 個後綴已經排好。每一格代表從這一列開頭到這一格的子字串，全部 {n * (n + 1) // 2} 格就是全部的子字串，內容相同的各佔一格。要找第 {K} 小的一個。')
    cells, found, counted, P, k = [], False, 0, '', K
    for kind, l, r, i, j, d, w, k0 in log:
        for c in cells:                                  # 上一步扣掉的格子變成淺紫色；答案所在的那一段恢復成白色，繼續細分
            c.style('plain' if found else 'pale')
        cells = []
        assert k == k0
        if kind == 'skip':
            assert n - sa[i] == d
            bound(l, r)
            prefix(l, r, d)
            s.step(f'名次 {i} 的後綴只有 {d} 個字元，後面沒有下一個字元，無法提供更長的子字串。`l` 往下移一列，範圍變成名次 {l} 到 {r}。')
            continue
        if kind == 'self':
            P = TEXT[sa[l]:sa[l] + d]
            bound(l, r)
            prefix(l, r, d)
            box['P'].set(P, 'soft')
            box['d'].set(d)
            for q in range(n):
                if not l <= q <= r and f[sa[q]][0].st == 'plain':
                    f.style(sa[q], 0, n, 'dim')
            s.phase(800)
            cells = [f[sa[q]][d - 1] for q in range(l, r + 1)]
            name, shown = f'{P} 本身', w
        else:
            cells = [c for q in range(i, j) for c in f[sa[q]][d:]]
            name = f'以 {P + TEXT[sa[i] + d]} 開頭'
            parts = [n - sa[q] - d for q in range(i, j)]
            shown = w
        assert len(cells) == w
        for c in cells:
            c.style('on')
        found = k <= w
        record(name, shown, f'{k} ≤ {w}' if found else f'{k} - {w} = {k - w}', found)
        s.phase(900)
        old = k
        if not found:
            k -= w
            counted += w
            box['k'].set(k)
        if kind == 'part':
            c = TEXT[sa[i] + d]
            plus = ' + '.join(map(str, parts))
            total = f'{plus} = {w}' if len(parts) > 1 else str(w)
            where = f'名次 {i} 到 {j - 1}' if j - i > 2 else f'名次 {i} 與 {j - 1}' if j - i == 2 else f'名次 {i}'
            if d == 0:
                cap = f'P 是答案已經確定的開頭，現在是空字串。第一個字元最小的是 {c}，{where} 都以 {c} 開頭，共 {total} 格。{old} 不超過 {w}，答案以 {c} 開頭。'
            elif not found:
                cap = f'依下一個字元分段。{where} 的下一個字元是 {c}，橙框右邊的 {total} 格都以 {P + c} 開頭。{old} 大於 {w}，扣掉之後 k = {k}。'
            else:
                cap = f'下一段的下一個字元是 {c}，只有{where}，橙框右邊的 {total} 格都以 {P + c} 開頭。{old} 不超過 {w}，答案以 {P + c} 開頭。'
        elif not found:
            cap = f'P 延長為 {P}，也就是橙框，範圍縮小為名次 {l} 到 {r}。以 {P} 開頭的子字串中 {P} 本身最小，每列 1 格，共 {w} 格。{old} 大於 {w}，扣掉之後 k = {k}。'
        else:
            for c in cells:
                c.style('okfill')
            frame.set(stroke=C.G)
            box['P'].set(style='ok')
            pale = sum(c.st == 'pale' for row in f.cells for c in row)
            assert (pale, counted) == (K - 1, K - 1)
            assert sorted(TEXT[a:b] for a in range(n) for b in range(a + 1, n + 1))[K - 1] == P == OUT
            cap = f'P 延長為 {P}，範圍只剩名次 {l}。{P} 本身有 {w} 格，{old} 不超過 {w}，答案就是 {P}。淺紫色的 4 + 5 = {counted} 格都比它小，所以它正好是第 {K} 小。'
        s.step(cap)
    return s
