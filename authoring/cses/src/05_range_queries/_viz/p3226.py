from viz import *

X = [2, 5, 1, -2, 3, -1, -7, 1]
QS, OUT = [(2, 4), (2, 5), (6, 7), (4, 8)], [6, 7, 0, 3]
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
    """與 AC 程式相同的遞迴線段樹，另外記下經過與取用的節點、合併的過程。"""

    def __init__(self, x):
        self.n, self.x, self.t = len(x), [0] + list(x), {}
        self._build(1, 1, self.n)

    def _build(self, v, l, r):
        if l == r:
            self.t[v] = _leaf(self.x[l])
            return
        m = (l + r) // 2
        self._build(2 * v, l, m)
        self._build(2 * v + 1, m + 1, r)
        self.t[v] = _combine(self.t[2 * v], self.t[2 * v + 1])

    def query(self, a, b):
        """回傳 (答案, 經過的節點, 取用的節點, 合併)；合併的每一項是 (左段, 右段, 整段)，每段是 (l, r, 值)。"""
        seen, take, merges = [], [], []

        def walk(v, l, r):
            seen.append(v)
            if a <= l and r <= b:
                take.append(v)
                return l, r, self.t[v]
            m = (l + r) // 2
            if b <= m:
                return walk(2 * v, l, m)
            if a > m:
                return walk(2 * v + 1, m + 1, r)
            L = walk(2 * v, l, m)
            R = walk(2 * v + 1, m + 1, r)
            merges.append((L, R, (L[0], R[1], _combine(L[2], R[2]))))
            return merges[-1][2]

        res = walk(1, 1, self.n)
        assert res[2] == _brute(self.x[a:b + 1])
        return res[2], seen, take, merges


def _check():
    t = _Seg(X)
    assert [t.query(a, b)[0][3] for a, b in QS] == OUT
    for a in range(1, 9):
        for b in range(a, 9):
            t.query(a, b)


_check()


def _paint(b, name, cell='plain'):
    """換方塊的樣式；深色底時欄位名稱改成白色。"""
    b.style(name)
    for k in b.g.kids:
        if k.tag == 'text' and k.text in F:
            k.set(fill=C.WHITE if name in DARK else C.MUTED)
    for c in b.f.values():
        c.style(cell)


def run():
    t = _Seg(X)
    s = Scene('範例的四筆查詢 [2, 4]、[2, 5]、[6, 7]、[4, 8]：從根節點往下找出完全落在範圍內的節點，由左到右合併，答案是 6、7、0、3')
    w, gap, top = 74, 5, 50
    q = s.segtree(0, top, 8, w=w, gap=gap, gapy=12, fields=F, fw=33, tag='rng', vals={v: t.t[v] if v < 8 else t.x[v - 7] for v in t.t})
    s.label(0, 15, '查詢', fs=14, fill=C.MUTED, anchor='start')
    chips = []
    for i, (a, b) in enumerate(QS):
        x = 42 + i * 140
        c = s.cell(x, 0, 76, 30, f'[{a}, {b}]', 'dim', 15)
        chips.append((c, s.mono(x + 86, 15, '', fs=17, fw=700, anchor='start', fill=C.G)))
    br = {(a, b): q.brace(a, b, f'查詢 [{a}, {b}]', color=C.V, fw=600).hide() for a, b in QS}
    y0, dy = q.low + 38, 68
    blocks = {}
    for k, l, r in ((0, 2, 4), (1, 2, 5), (0, 6, 7), (0, 4, 8)):
        blocks[l, r, k] = Block(s, q.cx(l) - w / 2, y0 + k * dy, (r - l + 1) * (w + gap) - gap, 58, '', 'plain', 17, 6, f'[{l},{r}]', fields=F, fw=33).hide()
    names = {}
    for key, words, k in (('one', ('合併',), 0), ('a', ('第一次', '合併'), 0), ('b', ('第二次', '合併'), 1)):
        y = y0 + k * dy + 29 - 8.5 * (len(words) - 1)
        names[key] = [s.label(0, y + j * 17, x, fs=13, fill=C.MUTED, anchor='start', op=0) for j, x in enumerate(words)]

    def reset(i):
        for v in q:
            _paint(q[v], 'plain')
        q.trail(q, 'idle')
        for g in list(br.values()) + list(blocks.values()) + sum(names.values(), []):
            g.hide()
        chips[i][0].style('on')
        if i:
            chips[i - 1][0].style('pale')
        br[QS[i]].show()

    def visit(seen, take):
        for v in seen:
            _paint(q[v], 'on' if v in take else 'pale')
        q.trail(seen, 'on')

    def merged(key, name, val, last):
        b = blocks[key]
        b.put(val)
        _paint(b, 'warm', 'warm')
        if last:
            b.f['best'].style('okfill')
        b.show()
        for u in names[name]:
            u.show()

    s.step('範例的 8 個數建成線段樹，左上角是負責的區間，上方是四筆查詢。內部節點記錄四個值；葉節點只寫出元素，`pre`、`suf`、`best` 都是元素與 0 的較大值。')
    # 第一筆 [2, 4]
    reset(0)
    ans, seen, take, ms = t.query(2, 4)
    assert seen == [1, 2, 4, 9, 5] and take == [9, 5]
    visit([1, 2], [])
    s.step('查詢 [2, 4]：根節點 [1, 8] 的左半是 [1, 4]、右半是 [5, 8]，查詢區間只和左半有交集，所以只往左走到 [1, 4]。淺紫色是經過的節點。')
    visit(seen, take)
    s.step('[1, 4] 的兩半都和 [2, 4] 有交集，兩邊都要走。左邊由 [1, 2] 再往右走到 [2, 2]，右邊的 [3, 4] 完全落在範圍內。深紫色的兩個節點直接取用，不再往下。')
    L, R, res = ms[0]
    assert res[:2] == (2, 4) and res[2] == (4, 6, 4, 6) and (L[2][2], R[2][1]) == (5, 1)
    merged((2, 4, 0), 'one', res[2], True)
    chips[0][1].set(text=ans[3])
    s.step(f'由左到右合併成橙色的 [2, 4]。橫跨分界的 `L.suf` + `R.pre` = {L[2][2]} + {R[2][1]} = {L[2][2] + R[2][1]}，比兩段各自的 `best` {L[2][3]} 與 {R[2][3]} 都大，所以 `best` = {res[2][3]}，輸出 {ans[3]}。')
    # 第二筆 [2, 5]
    reset(1)
    ans, seen, take, ms = t.query(2, 5)
    assert take == [9, 5, 12] and seen == [1, 2, 4, 9, 5, 3, 6, 12]
    visit(seen, take)
    s.step('查詢 [2, 5]：根節點的兩半都有交集。左半和上一筆一樣取用 [2, 2] 與 [3, 4]；右半由 [5, 8] 往左走到 [5, 6]，再往左走到 [5, 5]。')
    L, R, res = ms[0]
    assert res[:2] == (2, 4) and res[2] == (4, 6, 4, 6)
    merged((2, 4, 0), 'a', res[2], False)
    s.step('左半的結果由 [2, 2] 與 [3, 4] 合併而成，也就是 [2, 4] 的四個值，與上一筆查詢的結果相同。')
    L, R, res = ms[1]
    assert (L[:2], R[:2], res[:2]) == ((2, 4), (5, 5), (2, 5)) and res[2] == (7, 7, 7, 7) == ans
    _paint(blocks[2, 4, 0], 'pale')
    merged((2, 5, 1), 'b', res[2], True)
    chips[1][1].set(text=ans[3])
    s.step(f'再接上右半的 [5, 5]。[2, 4] 的 `suf` 是 {L[2][2]}，也就是 5、1、-2 的總和；[5, 5] 的 `pre` 是 {R[2][1]}。{L[2][2]} + {R[2][1]} = {res[2][3]}，比兩段各自的 `best` {L[2][3]} 與 {R[2][3]} 都大，輸出 {ans[3]}。')
    # 第三筆 [6, 7]
    reset(2)
    ans, seen, take, ms = t.query(6, 7)
    assert take == [13, 14] and len(ms) == 1 and ans == (-8, 0, 0, 0)
    visit(seen, take)
    merged((6, 7, 0), 'one', ms[0][2][2], True)
    chips[2][1].set(text=ans[3])
    s.step('查詢 [6, 7]：取用 [6, 6] 與 [7, 7]，元素是 -1 與 -7。兩段的 `pre`、`suf`、`best` 都是 0，合併後 `best` 也是 0，代表一個數都不選，輸出 0。')
    # 第四筆 [4, 8]
    reset(3)
    ans, seen, take, ms = t.query(4, 8)
    L, R, res = ms[0]
    assert take == [11, 3] and len(ms) == 1 and res[2] == ans and (L[2][2], R[2][1], R[2][3]) == (0, 3, 3)
    visit(seen, take)
    merged((4, 8, 0), 'one', res[2], True)
    chips[3][1].set(text=ans[3])
    s.step(f'查詢 [4, 8]：取用 [4, 4] 與 [5, 8]。左段的 -2 是負數，`suf` = 0，所以 `L.suf` + `R.pre` = {L[2][2]} + {R[2][1]} = {L[2][2] + R[2][1]}，等於右段的 `best`，輸出 {ans[3]}。')
    return s


def order():
    a = X[1:5]
    L, R = _brute(a[:3]), _brute(a[3:])
    good, bad = _combine(L, R), _combine(R, L)
    assert good[3] == 7 == _brute(a)[3] and bad[3] == 9 and (L[2], R[1]) == (4, 3) and (R[2], L[1]) == (3, 6)
    s = Scene('[2, 4] 在左、[5, 5] 在右合併時選到位置 2 到 5，總和 7；左右對調時選到位置 5、2、3，在陣列中不連續，卻算出 9')
    w, gap, mid = 56, 5, 20
    for k, (title, segs, ok, use, note) in enumerate((
            ('[2, 4] 在左，[5, 5] 在右', ((2, 3, 4), (5,)), True, {2, 3, 4, 5}, '位置 2、3、4、5 連續'),
            ('左右對調', ((5,), (2, 3, 4)), False, {5, 2, 3}, '位置 5、2、3 不連續'))):
        x0 = k * 356
        s.label(x0, 0, title, fs=15, fw=700, anchor='start', fill=C.G if ok else C.R)
        x, ends = x0, []
        for seg in segs:
            x1 = x
            for i in seg:
                on = i in use
                s.cell(x, 22, w, 44, X[i - 1], ('ok' if ok else 'bad') if on else 'idle', 19)
                s.mono(x + w / 2, 80, i, fs=13, fill=C.MUTED)
                x += w + gap
            ends.append((x1, x - gap))
            x += mid - gap
        d = ends[0][1] + mid / 2
        s.line(d, 14, d, 92, stroke=C.INK3, sw=1.6, dash='5 4')
        pick = [ends[0][1] - (w if not ok else 3 * w + 2 * gap), ends[1][0] + (w if ok else 2 * w + gap)]
        lv, rv = (L[2], R[1]) if ok else (R[2], L[1])
        s.brace(pick[0], ends[0][1], 96, f'suf = {lv}', color=C.INK3, mono=True, fs=14)
        s.brace(ends[1][0], pick[1], 96, f'pre = {rv}', color=C.INK3, mono=True, fs=14)
        s.mark(x0 + 11, 152, ok, r=10)
        s.mono(x0 + 32, 152, f'{lv} + {rv} = {lv + rv}', fs=17, fw=700, anchor='start', fill=C.G if ok else C.R)
        s.label(x0 + 136, 152, note, fs=14, anchor='start', fill=C.INK3, fw=500)
    s.line(356 - 28, -8, 356 - 28, 162, stroke=C.LINE, dash='4 5')
    return s
