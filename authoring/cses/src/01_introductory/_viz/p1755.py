from viz import *

SZ, GAP = 46, 10


def _arcs(s, x0, y, n, color=C.LINE2):
    """把左右對稱的兩格用弧線連起來。"""
    out = []
    for i in range(n // 2):
        a, b = x0 + i * (SZ + GAP) + SZ / 2, x0 + (n - 1 - i) * (SZ + GAP) + SZ / 2
        d = 16 + (n // 2 - i) * 11
        out.append(s.path(f'M{num(a)} {num(y)} v{num(d - 6)} q0 6 6 6 H{num(b - 6)} q6 0 6 -6 v{num(-(d - 6))}', stroke=color, sw=1.5))
    return out


def build():
    t = 'AAAACACBA'
    n = len(t)
    s = Scene('把 AAAACACBA 的字母兩兩配對，由外往內填入對稱的位置，落單的 B 放在正中間')
    x0 = 40
    X = lambda i: x0 + i * (SZ + GAP)
    y1, y2 = 20, 130
    slots = [s.cell(X(i), y2, SZ, SZ, '', 'ghost') for i in range(n)]
    arcs = _arcs(s, x0, y2 + SZ + 4, n)
    ls = [(c, s.cell(X(i), y1, SZ, SZ, c, 'idle', fs=20)) for i, c in enumerate(t)]
    s.step('上排是輸入的 9 個字母，下排是要填的 9 格。弧線連起來的兩格左右對稱，必須放同一種字母，只有正中間那一格沒有對象。')
    order = sorted(range(n), key=lambda i: (t[i], i))
    st = {'A': 'soft', 'B': 'warm', 'C': 'teal'}
    pos, x = {}, x0 - 20
    prev = None
    for i in order:
        c = t[i]
        if c != prev and prev is not None:
            x += 34
        pos[i] = x
        x += SZ + 4
        prev = c
    for i in order:
        ls[i][1].move(pos[i]).style(st[t[i]])
    s.phase(800)
    br = []
    for c in 'ABC':
        idx = [i for i in order if t[i] == c]
        k = len(idx)
        br.append(s.brace(pos[idx[0]], pos[idx[-1]] + SZ, y1 + SZ + 6, f'{k} 個', fs=14, color=C.INK3))
    s.step('把相同的字母放在一起：A 有 6 個，配成 3 對；B 有 1 個，落單；C 有 2 個，配成 1 對。')
    k = 0
    half = ''
    for c in 'ABC':
        idx = [i for i in order if t[i] == c]
        for j in range(len(idx) // 2):
            a, b = idx[2 * j], idx[2 * j + 1]
            arcs[k].set(stroke=C.V if c == 'A' else C.T, sw=2.4)
            ls[a][1].move(X(k), y2)
            ls[b][1].move(X(n - 1 - k), y2)
            half += c
            k += 1
            s.phase(620)
        if idx and len(idx) > 1:
            br['ABC'.index(c)].hide()
        if c == 'A':
            s.step('A 的每一對由外往內放：一個放左邊，一個放右邊對稱的位置。')
        elif c == 'C':
            s.step('B 只有一個，配不成對，先略過。C 的一對接著往內放，左右兩邊都填滿了。')
    mid = [i for i in order if t[i] == 'B'][0]
    ls[mid][1].move(X(n // 2), y2)
    br[1].hide()
    s.phase(620)
    s.step('最後剩下正中間那一格，正好放落單的 B。')
    for b in br:
        b.hide()
    for a in arcs:
        a.hide()
    s.brace(X(0), X(3) + SZ, y2 + SZ + 8, 'half', mono=True, fs=16, color=C.V, fw=700)
    s.brace(X(4), X(4) + SZ, y2 + SZ + 8, 'mid', mono=True, fs=16, color=C.O, fw=700)
    s.brace(X(5), X(8) + SZ, y2 + SZ + 8, 'rev', mono=True, fs=16, color=C.V, fw=700)
    s.step('程式只需要記左半邊 `half` = AAAC 與中間 `mid` = B，右半邊 `rev` 是 `half` 反轉的結果。輸出 AAACBCAAA。')
    return s


def nosol():
    s = Scene('AABC 有兩個落單的字母、AABCD 有三個落單的字母，都無法排成迴文')
    for k, (t, slots, left, note) in enumerate([
            ('AABC', ['A', '', '', 'A'], 'BC', '中間兩格必須相同，但只剩 B 與 C'),
            ('AABCD', ['A', '', 'D', '', 'A'], 'BC', 'D 放在正中間之後，這兩格仍然配不起來')]):
        y = 14 + k * 128
        n = len(t)
        s.mono(20, y + 23, t, fs=18, fw=700, anchor='start')
        x0 = 120
        for i, c in enumerate(slots):
            bad = c == ''
            q = s.cell(x0 + i * (SZ + GAP), y, SZ, SZ, c or '?', 'soft' if c == 'A' else 'warm' if c else 'bad', fs=20)
            if bad:
                q.r.set(dash='5 4')
        ar = _arcs(s, x0, y + SZ + 4, n)
        ar[1].set(stroke=C.R, sw=2.4)
        for j, c in enumerate(left):
            s.cell(430 + j * 52, y, 42, 42, c, 'warm', fs=18)
        s.label(430, y + 62, note, fs=14, fill=C.R, anchor='start')
    return s
