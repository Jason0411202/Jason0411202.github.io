from viz import *

X, OPS, OUT = [1, 2, -3, 5, -1], [(2, 6), (3, 1), (2, -2)], [9, 13, 6]
F = ('sum', 'pre', 'suf', 'best')


def _leaf(x):
    v = max(x, 0)
    return (x, v, v, v)


def _combine(L, R):
    return (L[0] + R[0], max(L[1], L[0] + R[1]), max(R[2], R[0] + L[2]), max(L[3], R[3], L[2] + R[1]))


def _brute(a):
    """直接枚舉，用來核對四個值。"""
    n = len(a)
    pre = max([0] + [sum(a[:i]) for i in range(1, n + 1)])
    suf = max([0] + [sum(a[i:]) for i in range(n)])
    best = max([0] + [sum(a[i:j]) for i in range(n) for j in range(i + 1, n + 1)])
    return (sum(a), pre, suf, best)


class _Seg:
    """與 AC 程式相同的由下往上線段樹。"""

    def __init__(self, x):
        self.sz = 1
        while self.sz < len(x):
            self.sz *= 2
        self.x = x + [0] * (self.sz - len(x))
        self.t = [None] * self.sz + [_leaf(v) for v in self.x]
        for i in range(self.sz - 1, 0, -1):
            self.t[i] = _combine(self.t[2 * i], self.t[2 * i + 1])

    def update(self, k, x):
        i = self.sz + k - 1
        self.x[k - 1], self.t[i], out = x, _leaf(x), [i]
        i //= 2
        while i:
            self.t[i] = _combine(self.t[2 * i], self.t[2 * i + 1])
            out.append(i)
            i //= 2
        return out


def _check():
    t, out = _Seg(list(X)), []
    for k, x in OPS:
        t.update(k, x)
        assert t.t[1] == _brute(t.x)
        out.append(t.t[1][3])
    assert out == OUT


_check()


def _span(a, kind):
    """kind 這個值實際選到的範圍 (l, r)，從 0 起算、含兩端。"""
    n = len(a)
    if kind == 'sum':
        return 0, n - 1
    if kind == 'pre':
        return 0, max(range(n), key=lambda i: sum(a[:i + 1]))
    if kind == 'suf':
        return max(range(n), key=lambda i: sum(a[i:])), n - 1
    return max(((i, j) for i in range(n) for j in range(i, n)), key=lambda p: sum(a[p[0]:p[1] + 1]))


def four():
    a = [-2, 3, -1, 4, -3]
    val = dict(zip(F, _brute(a)))
    assert list(val.values()) == [1, 4, 3, 6]
    s = Scene('一段數 -2、3、-1、4、-3 的四個值：總和 1、最大前綴和 4、最大後綴和 3、最大子陣列和 6')
    x0, w, gap = 0, 62, 6
    cs = s.cells(x0, 0, a, size=w, gap=gap, h=40, fs=18, style='idle')
    name = {'sum': '整段的總和', 'pre': '從左端開始的最大和', 'suf': '到右端結束的最大和', 'best': '任意連續一段的最大和'}
    st = {'sum': 'plain', 'pre': 'soft', 'suf': 'teal', 'best': 'ok'}
    for k, f in enumerate(F):
        l, r = _span(a, f)
        assert sum(a[l:r + 1]) == val[f]
        y = 60 + k * 42
        s.cell(cs[l].x, y, cs[r].x + w - cs[l].x, 30, val[f], st[f], 16)
        s.mono(x0 + 5 * (w + gap) + 14, y + 15, f, fs=15, anchor='start', fw=700)
        s.label(x0 + 5 * (w + gap) + 62, y + 15, name[f], fs=14, anchor='start', fill=C.INK3)
    return s


def merge():
    L, R = [1, 6], [-3, 5]
    a = L + R
    vl, vr, vv = _brute(L), _brute(R), _brute(a)
    assert _combine(vl, vr) == vv == (9, 9, 9, 9)
    s = Scene('左段 1、6 與右段 -3、5 合併：前綴與後綴各有兩種候選，最大子陣列有三種候選，橫跨分界的 1、6、-3、5 總和 9 最大')
    w, gap, mid = 66, 6, 26
    cs = s.cells(0, 0, L, size=w, gap=gap, h=40, fs=18, style='pale') + s.cells(2 * (w + gap) + mid, 0, R, size=w, gap=gap, h=40, fs=18, style='teal')
    X0 = 2 * (w + gap) + (mid - gap) / 2
    bottom = 218
    s.line(X0, -26, X0, bottom, stroke=C.LINE2, sw=1.6, dash='5 5')
    s.label((cs[0].x + cs[1].x + w) / 2, -16, '左段 L', fs=14, fill=C.V, fw=600)
    s.label((cs[2].x + cs[3].x + w) / 2, -16, '右段 R', fs=14, fill=C.T, fw=600)
    px = cs[3].x + w + 34
    tb = s.table(px, -8, [vl, vr, [''] * 4], w=50, h=32, gap=4, cols=F, rows=['L', 'R', '整段'], fs=16, headfs=14)
    for c in tb.row(1):
        c.style('pale')
    for c in tb.row(2):
        c.style('teal')
    bars = []

    def bar(row, l, r, text, style):
        y = 60 + row * 40
        c = s.cell(cs[l].x, y, cs[r].x + w - cs[l].x, 30, text, style, 15)
        bars.append(c)
        return c

    s.step(f'左段是 1、6，右段是 -3、5，右側表格是兩段各自的四個值。右段的最大前綴是 -3、5，總和 {vr[1]}；合併時只使用這八個值，不再看原本的數。')

    def clear():
        for b in bars:
            b.hide()
        bars.clear()

    tb[3, 1].text(vv[0]).style('warm')
    tb[1, 1].style('on')
    tb[2, 1].style('tealfill')
    s.step(f'總和直接相加：{vl[0]} + {vr[0]} = {vv[0]}。')
    tb[1, 1].style('pale'); tb[2, 1].style('teal'); tb[3, 1].style('plain')

    def pick(col, used):
        for i in (1, 2):
            for j in range(1, 5):
                tb[i, j].style({1: 'on', 2: 'tealfill'}[i] if (i, j) in used else {1: 'pale', 2: 'teal'}[i])
        for j in range(1, 5):
            tb[3, j].style('plain')
        tb[3, col].style('warm')

    bar(0, 0, 1, f'L.pre = {vl[1]}', 'pale')
    bar(1, 0, 3, f'L.sum + R.pre = {vl[0]} + {vr[1]} = {vl[0] + vr[1]}', 'ok')
    tb[3, 2].text(vv[1])
    pick(2, {(1, 2), (1, 1), (2, 2)})
    s.step(f'前綴一定從左端開始，只有兩種可能：停在左段內，最大是 `L.pre` = {vl[1]}；或走完整個左段再延伸進右段，最大是 `L.sum` + `R.pre` = {vl[0] + vr[1]}。取較大的 {vv[1]}。')
    clear()
    bar(0, 3, 3, f'{vr[2]}', 'teal')
    bar(1, 0, 3, f'L.suf + R.sum = {vl[2]} + {vr[0]} = {vl[2] + vr[0]}', 'ok')
    tb[3, 3].text(vv[2])
    pick(3, {(2, 3), (2, 1), (1, 3)})
    s.step(f'後綴一定到右端結束，同樣有兩種可能：只在右段內，最大是 `R.suf` = {vr[2]}；或包含整個右段再往左延伸，最大是 `R.sum` + `L.suf` = {vl[2] + vr[0]}。取較大的 {vv[2]}。')
    clear()
    bar(0, 0, 1, f'L.best = {vl[3]}', 'pale')
    bar(1, 3, 3, f'{vr[3]}', 'teal')
    bar(2, 0, 3, f'L.suf + R.pre = {vl[2]} + {vr[1]} = {vl[2] + vr[1]}', 'ok')
    tb[3, 4].text(vv[3])
    pick(4, {(1, 4), (2, 4), (1, 3), (2, 2)})
    s.step(f'最大子陣列有三種可能：完全在左段，`L.best` = {vl[3]}；完全在右段，`R.best` = {vr[3]}；橫跨分界，由左段的一個後綴接上右段的一個前綴，最大是 `L.suf` + `R.pre` = {vl[2] + vr[1]}。取最大的 {vv[3]}。')
    for j in range(1, 5):
        tb[3, j].style('ok')
    return s


def run():
    t = _Seg(list(X))
    s = Scene('範例的三次修改：每次改葉節點後沿著父節點往上重新合併，根節點的 best 依序是 9、13、6')
    q = s.segtree(0, 52, 8, w=74, gap=5, fields=F, fw=33, gapy=12, fs=17,
                  vals={v: t.t[v] if v < 8 else t.x[v - 8] for v in range(1, 16)})
    q.style([14, 15, 13], 'ghost')
    chips = []
    s.label(0, 14, '修改', fs=14, fill=C.MUTED, anchor='start')
    for i, (k, x) in enumerate(OPS):
        c = s.cell(42 + i * 190, 0, 96, 30, f'位置 {k} → {x}', 'dim', 14)
        chips.append((c, s.mono(42 + i * 190 + 106, 15, '', fs=17, fw=700, anchor='start', fill=C.G)))

    def show(v):
        if v < 8:
            q[v].put(t.t[v])
        else:
            q[v].text(t.x[v - 8])

    s.step(f'範例的 5 個數補成 8 個葉節點，灰色的是補上的 0。每個內部節點記錄 `sum`、`pre`、`suf`、`best` 四個值，根節點的 `best` = {t.t[1][3]} 是修改之前的最大子陣列和。')
    for i, (k, x) in enumerate(OPS):
        for v in q:
            q[v].style('ghost' if v in (13, 14, 15) else 'plain')
            for c in q[v].f.values():
                c.style('plain')
        q.trail(q, 'idle')
        if i:
            chips[i - 1][0].style('pale')
        chips[i][0].style('on')
        path = t.update(k, x)
        if i == 0:
            for j, v in enumerate(path):
                for u in path[:j]:
                    q[u].style('pale')
                show(v)
                q[v].style('warm')
                if v < 8:
                    for c in q[v].f.values():
                        c.style('warm')
                    if j:
                        for c in q[path[j - 1]].f.values():
                            c.style('plain')
                    q.trail([2 * v, 2 * v + 1], 'warm')
                if j > 1:
                    q.trail([2 * path[j - 1], 2 * path[j - 1] + 1], 'idle')
                L, R = (t.t[2 * v], t.t[2 * v + 1]) if v < 8 else (None, None)
                if v >= 8:
                    s.step(f'第一次修改：位置 {k} 改成 {x}，先更新葉節點 {v}。它的 `sum`、`pre`、`suf`、`best` 都是 {x}。')
                elif v == 4:
                    s.step(f'往上到節點 {v}，合併節點 {2 * v} 的 {t.x[0]} 與節點 {2 * v + 1} 的 {t.x[1]}，四個值都是 {t.t[v][3]}。')
                elif v == 2:
                    assert L[2] + R[1] == t.t[v][3] == 9
                    s.step(f'往上到節點 {v}，合併節點 {2 * v} 與 {2 * v + 1}。橫跨分界的 `L.suf` + `R.pre` = {L[2]} + {R[1]} = {L[2] + R[1]}，比兩段各自的 `best` {L[3]} 與 {R[3]} 都大。')
                else:
                    chips[i][1].set(text=t.t[1][3])
                    q[v].f['best'].style('ok')
                    s.step(f'往上到根節點，右子節點只有 -1 與補上的 0，`best` 是 {R[3]}，不影響答案。根節點的 `best` = {t.t[1][3]}，也就是 1、6、-3、5 的總和，輸出 {t.t[1][3]}。')
        else:
            for v in path:
                show(v)
                q[v].style('warm')
                for c in q[v].f.values():
                    c.style('warm')
            q.trail(path[:-1], 'warm')
            chips[i][1].set(text=t.t[1][3])
            q[1].f['best'].style('ok')
            l, r = _span(t.x[:5], 'best')
            seq = '、'.join(map(str, t.x[l:r + 1]))
            s.step(f'第{"二三"[i - 1]}次修改：位置 {k} 改成 {x}，重算節點 {"、".join(map(str, path))}。根節點的 `best` = {t.t[1][3]}，也就是 {seq} 的總和，輸出 {t.t[1][3]}。')
    return s
