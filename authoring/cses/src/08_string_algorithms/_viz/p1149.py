"""1149 Distinct Subsequences：每讀入一個字元，就把空字串與所有相異子序列各接上這個字元，取代原本以它結尾的子序列。"""
from itertools import product

from viz import C, Scene

TEXT, WANT = 'aybabtu', 103


def _brute(s):
    """列舉所有選法，收集相異的非空子序列。"""
    return {''.join(ch for ch, k in zip(s, keep) if k) for keep in product((0, 1), repeat=len(s))} - {''}


def _solve(s):
    """AC 程式的步驟：每讀入一個字元之後的 (c, 舊的 total, 舊的 endWith[c], newEnd, 新的 total)。"""
    end, total, log = {}, 0, []
    for i, c in enumerate(s):
        old, new = end.get(c, 0), total + 1
        log.append((c, total, old, new, total - old + new))
        total, end[c] = total - old + new, new
        real = _brute(s[:i + 1])
        assert total == len(real) and all(v == sum(t[-1] == k for t in real) for k, v in end.items())
    return log


def same():
    """aa 的四種選法，其中兩種得到相同的字串。"""
    s = Scene('字串 aa 的四種選法：保留兩個得到 aa，只保留第一個或只保留第二個都得到 a，全部刪除得到空字串')
    size, x, d = 38, 0, 186
    got = []
    for k, keep in enumerate(((1, 1), (1, 0), (0, 1), (0, 0))):
        left = x + k * d
        for j in range(2):
            s.cell(left + j * (size + 6), 0, size, size, 'a', 'soft' if keep[j] else 'ghost', 18)
        t = 'a' * sum(keep)
        got.append(t)
        cx = left + size + 3
        s.arrow(cx, size + 6, cx, size + 30, stroke=C.LINE2, sw=1.8, head=6)
        c = s.pill(cx, size + 48, t or '空字串', {'aa': 'ok', 'a': 'bad', '': 'dim'}[t], fs=16 if t else 14, h=30, pad=14, mono=bool(t))
    assert got == ['aa', 'a', 'a', ''] and len(_brute('aa')) == 2
    a, b = x + d + size + 3, x + 2 * d + size + 3
    s.brace(a, b, size + 72, '同一個字串，只能算一次', color=C.R, fs=14, fw=600)
    return s


def last():
    """以 c 結尾的子序列，最後的 c 都可以改選剛讀入的字元。"""
    t = 'abab'
    s = Scene('讀入 abab 的第 4 個字元 b 之後，子序列 ab 原本選第 1 與第 2 個字元，最後的 b 可以改選第 4 個字元，得到的字串相同')
    size, gap, x = 42, 8, 132
    rows = []
    for y, pick, name in ((0, (1, 2), '原本的選法'), (86, (1, 4), '改選之後')):
        a = s.arr(x, y, list(t), first=1, size=size, gap=gap, fs=19, index=y > 0)
        for i in range(1, 5):
            a[i].style('soft' if i in pick else 'ghost')
        s.label(x - 16, y + size / 2, name, fs=14, fill=C.INK3, anchor='end')
        r = x + 4 * (size + gap)
        s.arrow(r + 4, y + size / 2, r + 34, y + size / 2, stroke=C.LINE2, sw=1.8, head=6)
        word = ''.join(t[i - 1] for i in pick)
        assert word == 'ab'
        s.pill(r + 66, y + size / 2, word, 'ok', fs=17, h=30, pad=14, mono=True)
        rows.append(a)
    a, b = rows
    a[2].style('on')
    b[4].style('on')
    s.arrow(a.cx(2) + 6, size + 5, b.cx(4) - 8, 86 - 6, stroke=C.V, sw=2.2, head=8)
    s.brace(b.cx(1) - size / 2, b.cx(3) + size / 2, 86 + size + 26, '先前讀過的部分', fs=13)
    s.label(b.cx(4) + 4, 86 + size + 46, '剛讀入', fs=13, fill=C.V, fw=600)
    return s


def grow():
    """自訂例子 abab：上排是讀入前的字串，下排是各自接上新字元的結果。"""
    t = 'abab'
    log = _solve(t)
    s = Scene('自訂例子 abab：每讀入一個字元，空字串與所有相異子序列各接上它，取代原本以它結尾的子序列，total 依序是 1、3、6、11')
    top = s.arr(74, 26, list(t), first=1, size=38, gap=6, name='s', fs=18, index=False)
    ptr = top.pointer(1, '讀入', up=False, fs=13).hide()
    ve = {c: s.var(270 + 156 * k, 28, f'endWith[{c}]', 0, w=44, namew=92) for k, c in enumerate('ab')}
    vt = s.var(584, 28, 'total', 0, w=50, namew=52)
    x0, y1, y2, h, fs = 74, 118, 206, 34, 18
    width = lambda n: round(10.8 * n + 24, 1)
    cap = s.label(x0 - 14, y1 + h / 2, '讀入前', fs=14, fill=C.MUTED, anchor='end')
    cap2 = s.label(x0 - 14, y2 + h / 2, '', fs=14, fill=C.O, anchor='end')
    tag = {c: s.label(0, y1 - 15, f'以 {c} 結尾', fs=13, fill=C.MUTED, op=1).hide() for c in 'ab'}
    lines = [s.arrow(0, 0, 0, 1, stroke=C.LINE2, sw=1.8, head=6, op=1).hide() for _ in range(7)]
    empty = s.cell(x0, y1, 44, h, '空', 'ghost', 15, 17)
    group = {'a': [], 'b': []}  # 每一群是 (字串, 膠囊) 的清單
    base = {'a': 'pale', 'b': 'teal'}

    def layout(grow_by=1):
        """上排的位置：每一欄的寬度等於接上新字元之後的寬度。回傳 (字串, 膠囊, 欄的中心)。"""
        cols, x = [('', empty, x0 + 22)], x0 + 44 + 26
        empty.move(x0, y1)
        for c in 'ab':
            left = x
            for w, p in group[c]:
                cw = width(len(w) + grow_by)
                p.move(x + (cw - width(len(w))) / 2, y1).style(base[c])
                cols.append((w, p, x + cw / 2))
                x += cw + 10
            if group[c]:
                tag[c].set(x=max((left + x - 10) / 2, left + 24)).show()
                x += 22
            else:
                tag[c].hide()
        return cols

    layout()
    s.step('自訂例子 abab。開始時沒有任何非空的子序列，`total` 是 0，上排只有空字串。空字串不計入答案，但是可以接上新讀入的字元。')
    text = {
        1: '讀入 a：空字串接上 a，得到 a。以 a 結尾的子序列有 1 個，`endWith[a]` = 1，`total` = 1。',
        2: '讀入 b：空字串與 a 各接上 b，得到 b、ab。`endWith[b]` = 1 + 1 = 2，以 a 結尾的不變，`total` = 1 + 2 = 3。',
        3: '再讀入 a：上排有 3 個子序列與 1 個空字串，各接上 a，得到下排的 a、aa、ba、aba，共 3 + 1 = 4 個。',
        4: '再讀入 b：上排有 6 個子序列與 1 個空字串，各接上 b，下排共 6 + 1 = 7 個，全部以 b 結尾。',
    }
    again = {
        3: '紅色的 a 是原本就以 a 結尾的子序列，下排又出現一次。所以用新的 4 個取代舊的 1 個，`total` = 3 - 1 + 4 = 6。',
        4: '紅色的 b、ab 原本就以 b 結尾，在下排也都出現。用新的 7 個取代舊的 2 個，`total` = 6 - 2 + 7 = 11。',
    }
    for k, (c, was, old, new, total) in enumerate(log, 1):
        if k > 1:
            pc = log[k - 2][0]
            for _, p in group[pc]:
                p.hide()
            group[pc] = fresh
            for a in lines:
                a.hide()
            cap2.set(text='')
            for v in list(ve.values()) + [vt]:
                v.set(style='soft')
        cols = layout()
        for i in range(1, 5):
            top[i].style('on' if i == k else 'pale' if i < k else 'idle')
        ptr.move(top.cx(k)).show()
        s.phase(800)
        assert len(cols) == was + 1 == new
        fresh = []
        for (w, p, cx), a in zip(cols, lines):
            r = w + c
            q = s.cell(cx - width(len(r)) / 2, y2, width(len(r)), h, r, 'warm', fs, 17)
            fresh.append((r, q))
            a.to(cx, y1 + h + 4, cx, y2 - 5).show()
        assert len({r for r, _ in fresh}) == new
        cap2.set(text=f'接上 {c}')
        if not old:
            ve[c].set(new, 'warm')
            vt.set(total, 'warm')
        s.step(text[k])
        if old:
            dup = {w for w, _ in group[c]}
            assert dup <= {r for r, _ in fresh} and len(dup) == old
            for w, p in group[c]:
                p.style('bad')
            for r, q in fresh:
                if r in dup:
                    q.style('bad')
            s.phase(900)
            ve[c].set(new, 'warm')
            vt.set(total, 'warm')
            s.step(again[k])
    for _, p in group['b']:
        p.hide()
    group['b'] = fresh
    for a in lines:
        a.hide()
    cap.set(text='')
    cap2.set(text='')
    empty.hide()
    ptr.hide()
    for v in list(ve.values()) + [vt]:
        v.set(style='soft')
    vt.set(style='okfill')
    for i in range(1, 5):
        top[i].style('pale')
    for c, y in (('a', y1), ('b', y2)):
        x = x0 + 66
        for w, p in group[c]:
            p.move(x, y).style(base[c])
            x += width(len(w)) + 10
        tag[c].set(x=x0 + 20, y=y + h / 2 + 13 * 0.36)
    words = {w for c in 'ab' for w, _ in group[c]}
    assert words == _brute(t) and len(words) == 11 == log[-1][4]
    s.step('讀完 abab：以 a 結尾的有 4 個，以 b 結尾的有 7 個，沒有任何兩個相同，總共 4 + 7 = 11 個相異子序列。')
    return s


def run():
    """範例只記錄個數。"""
    log = _solve(TEXT)
    n = len(TEXT)
    s = Scene('範例 aybabtu：每讀入一個字元，endWith 換成上一個 total 加 1，total 依序是 1、3、7、14、25、51、103')
    size, gap, x = 50, 14, 152
    d = size + gap
    top = s.arr(x, 0, list(TEXT), first=1, size=size, gap=gap, h=40, name='s', fs=19)
    ty = 86
    tot = [s.cell(x + (i - 1) * d, ty, size, 34, 0 if i == 0 else '', 'plain', 16) for i in range(n + 1)]
    s.mono(x - d - 14, ty + 17, 'total', fs=15, fill=C.MUTED, anchor='end')
    letters = sorted(set(TEXT))
    assert letters == ['a', 'b', 't', 'u', 'y']
    ey, bw, bg = 196, 74, 22
    ex = x - d
    box = {c: s.cell(ex + k * (bw + bg), ey, bw, 40, 0, 'plain', 18) for k, c in enumerate(letters)}
    for c in letters:
        s.mono(box[c].cx, ey + 54, c, fs=15, fill=C.MUTED)
    s.mono(ex - 14, ey + 20, 'endWith', fs=15, fill=C.MUTED, anchor='end')
    hop = s.path('M0 0', stroke=C.V, sw=2.2, cap='round', join='round', op=1).hide()
    plus = s.label(0, 0, '+ 1', fs=15, fill=C.V, fw=700, anchor='start', op=1).hide()
    s.step('範例 aybabtu。`total` 這一排是讀完上方字元之後的值，最左邊的 0 是讀入前。最下排是各個字母的 `endWith`，一開始都是 0，沒出現的字母省略。')
    seq = []
    for i, (c, was, old, new, total) in enumerate(log, 1):
        for k in range(1, n + 1):
            top[k].style('on' if k == i else 'pale' if k < i else 'idle')
        for k in range(n + 1):
            tot[k].style('soft' if k == i - 1 else 'plain')
        for b in box.values():
            b.style('plain')
        a, b = tot[i - 1].cx, box[c].cx
        ym = ty + 34 + 28
        hop.set(d=f'M{a} {ty + 37} V{ym} H{b} V{ey - 4} M{b - 5} {ey - 12} L{b} {ey - 4} L{b + 5} {ey - 12}').show()
        plus.set(x=b + 9, y=(ym + ey) / 2 + 3).show()
        box[c].style('bad' if old else 'soft')
        s.phase(800)
        box[c].text(new).style('warm')
        tot[i].text(total).style('warm')
        seq.append(total)
        name = f'`endWith[{c}]`'
        if old:
            s.step(f'讀入第 {i} 個字元 {c}：{name} 由 {old} 換成 {was} + 1 = {new}。`total` 扣掉舊值再加上新值，{was} - {old} + {new} = {total}。')
        elif i < n:
            s.step(f'讀入第 {i} 個字元 {c}：{name} 變成 {was} + 1 = {new}。{c} 第一次出現，沒有舊值要扣，`total` = {was} + {new} = {total}。')
        else:
            tot[i].style('okfill')
            s.step(f'讀入第 {i} 個字元 {c}：{name} 變成 {was} + 1 = {new}，`total` = {was} + {new} = {total}，與範例輸出相同。')
    assert seq == [1, 3, 7, 14, 25, 51, WANT] and sum(e[3] for e in {c: q for q in log for c in q[0]}.values()) == WANT
    return s
